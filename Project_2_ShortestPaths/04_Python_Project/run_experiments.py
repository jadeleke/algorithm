"""Run the shortest-path experiments and write raw CSV files.

Usage:
    python run_experiments.py --config pilot --out results/pilot
    python run_experiments.py --config full  --out results/full

Experiments (all seeded; seeds are stored in every row):
  E1  performance: time, operation counts and correctness for six algorithms on five graph families
  E1m memory: tracemalloc peak in separate runs (fewer trials)
  E2  parameter sweep: potential range H (fraction of negative arcs) at fixed n; Dijkstra error, BF work
  E3  negative cycles: detection by the three Bellman-Ford variants
  E4  counter-overhead ablation: counted vs uncounted copies of two algorithms
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy
import scipy

import spbench
from spbench import generators as G
from spbench.algorithms import ALGORITHMS, BELLMANS, DIJKSTRAS, bellman_ford_early_plain, dijkstra_lazy_plain
from spbench.measure import memory_run, time_run
from spbench.oracle import scipy_distances

FAM_INDEX = {"rand": 1, "grid": 2, "dense": 3, "neg": 4, "chain": 5, "negcyc": 6, "sweep": 7, "ablation": 8}

CONFIGS = {
    "pilot": {
        "families": {"rand": [8, 10, 12, 14], "grid": [8, 10, 12, 14], "dense": [7, 9], "neg": [8, 10, 12], "chain": [8, 10, 12]},
        "time_trials": 5, "mem_trials": 2, "cap_s": 3.0,
        "sweep_exp": 10, "sweep_H": [0, 10, 100, 1000], "sweep_trials": 10,
        "negcyc_exps": [8, 10], "negcyc_trials": 10,
        "ablation_exp": 12, "ablation_trials": 5,
    },
    "full": {
        "families": {"rand": list(range(8, 17)), "grid": [8, 10, 12, 14, 16], "dense": list(range(7, 12)),
                     "neg": list(range(8, 17)), "chain": list(range(8, 14))},
        "time_trials": 20, "mem_trials": 5, "cap_s": 5.0,
        "sweep_exp": 10, "sweep_H": [0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000], "sweep_trials": 100,
        "negcyc_exps": [8, 10, 12], "negcyc_trials": 50,
        "ablation_exp": 14, "ablation_trials": 30,
    },
}
NEG_H = 100   # potential range for family `neg`
DENSE_P = 0.25


def seed_of(fam: str, exp: int, trial: int) -> int:
    return 5242026 * 10**6 + FAM_INDEX[fam] * 10**4 + exp * 100 + trial


def make_graph(fam: str, n: int, seed: int, H: int = NEG_H):
    rng = random.Random(seed)
    if fam == "dense":
        return G.dense(n, rng, p=DENSE_P)
    if fam in ("neg", "sweep"):
        return G.negative(n, rng, H=H)
    if fam == "negcyc":
        return G.with_negative_cycle(n, rng, H=NEG_H)
    return G.FAMILIES[fam](n, rng)


def error_stats(dist, ref):
    wrong = [abs(a - b) for a, b in zip(dist, ref) if a != b]
    finite = [abs(a - b) for a, b in zip(dist, ref) if a != b and math.isfinite(a) and math.isfinite(b)]
    return len(wrong), (max(finite) if finite else 0)


def environment(cfg_name, cfg):
    def sh(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=True).stdout.strip()
        except Exception as e:  # noqa: BLE001
            return f"unavailable ({e})"
    cpu = sh('powershell -NoProfile -Command "(Get-CimInstance Win32_Processor).Name"') if os.name == "nt" else platform.processor()
    ram = sh('powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)"') if os.name == "nt" else ""
    return {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config_name": cfg_name, "config": cfg, "neg_H": NEG_H, "dense_p": DENSE_P,
        "python": sys.version, "implementation": platform.python_implementation(),
        "platform": platform.platform(), "machine": platform.machine(), "cpu": cpu, "ram_gb": ram,
        "spbench_version": spbench.__version__, "numpy": numpy.__version__, "scipy": scipy.__version__,
        "git_commit": sh("git rev-parse HEAD"), "git_dirty": bool(sh("git status --porcelain")),
        "timer": "time.perf_counter_ns", "gc_during_timing": "disabled",
        "seed_formula": "5242026*10^6 + family_index*10^4 + exponent*100 + trial",
        "family_index": FAM_INDEX,
    }


class Writer:
    def __init__(self, path: Path, header):
        self.f = open(path, "w", newline="", encoding="utf-8")
        self.w = csv.writer(self.f)
        self.w.writerow(header)
        self.header = header

    def row(self, d):
        self.w.writerow([d.get(k, "") for k in self.header])
        self.f.flush()


COUNT_KEYS = ["scans", "relax", "pushes", "pops", "stale", "extracts", "decrease_keys", "heap_swaps", "scan_steps",
              "checks", "final_checks", "passes", "enqueues", "settled"]


def run_e1(cfg, out: Path, log):
    tw = Writer(out / "time_raw.csv", ["family", "exponent", "n", "m", "trial", "seed", "algorithm", "time_ns",
                                       "correct", "neg_cycle", "n_wrong", "max_abs_err", "neg_fraction", "reachable"] + COUNT_KEYS)
    caps = Writer(out / "caps.csv", ["family", "algorithm", "last_exponent", "last_median_s", "predicted_next_s", "reason"])
    feasible = {}
    for fam, exps in cfg["families"].items():
        active = set(ALGORITHMS)
        last_med = {}
        for i, e in enumerate(exps):
            n = 2 ** e
            if not active:
                break
            # warm-up on an extra graph (trial 99), untimed
            gw = make_graph(fam, n, seed_of(fam, e, 99))
            for a in active:
                ALGORITHMS[a](gw, 0)
            times = {a: [] for a in active}
            for t in range(cfg["time_trials"]):
                seed = seed_of(fam, e, t)
                g = make_graph(fam, n, seed)
                ref = scipy_distances(g)
                reach = sum(g.reachable(0))
                order = sorted(active)
                random.Random(seed + 1).shuffle(order)
                for a in order:
                    ns, r = time_run(ALGORITHMS[a], g, 0)
                    nw, me = error_stats(r.dist, ref)
                    times[a].append(ns)
                    row = {"family": fam, "exponent": e, "n": n, "m": g.m, "trial": t, "seed": seed, "algorithm": a,
                           "time_ns": ns, "correct": int(nw == 0), "neg_cycle": int(r.neg_cycle), "n_wrong": nw,
                           "max_abs_err": me, "neg_fraction": round(g.negative_fraction(), 6), "reachable": reach}
                    row.update(r.counts)
                    tw.row(row)
            feasible[f"{fam}:{e}"] = sorted(active)
            # caps: predict next median
            if i + 1 < len(exps):
                n_next = 2 ** exps[i + 1]
                for a in sorted(active):
                    med = statistics.median(times[a]) / 1e9
                    if a in last_med and last_med[a][1] > 0:
                        growth = max(med / last_med[a][1], n_next / n)
                    else:
                        growth = max(2.0, n_next / n) * (n_next / n if a in ("bellman_ford", "dijkstra_array") else 1)
                    pred = med * growth
                    last_med[a] = (e, med)
                    if pred > cfg["cap_s"]:
                        caps.row({"family": fam, "algorithm": a, "last_exponent": e, "last_median_s": round(med, 4),
                                  "predicted_next_s": round(pred, 3), "reason": f"predicted median at n=2^{exps[i+1]} exceeds cap {cfg['cap_s']} s"})
                        active.discard(a)
            log(f"E1 {fam} n=2^{e} done; active next: {sorted(active)}")
    json.dump(feasible, open(out / "feasible_sizes.json", "w"), indent=1)
    return feasible


def run_e1m(cfg, out: Path, feasible, log):
    mw = Writer(out / "memory_raw.csv", ["family", "exponent", "n", "m", "trial", "seed", "algorithm", "peak_bytes", "correct"])
    for key, algs in feasible.items():
        fam, e = key.split(":"); e = int(e); n = 2 ** e
        for t in range(cfg["mem_trials"]):
            seed = seed_of(fam, e, t)
            g = make_graph(fam, n, seed)
            ref = scipy_distances(g)
            for a in algs:
                b, r = memory_run(ALGORITHMS[a], g, 0)
                mw.row({"family": fam, "exponent": e, "n": n, "m": g.m, "trial": t, "seed": seed, "algorithm": a,
                        "peak_bytes": b, "correct": int(r.dist == ref)})
        log(f"E1m {key} done")


def run_e2(cfg, out: Path, log):
    sw = Writer(out / "sweep_raw.csv", ["H", "n", "m", "trial", "seed", "algorithm", "time_ns", "correct", "n_wrong",
                                        "max_abs_err", "neg_fraction", "reachable"] + COUNT_KEYS)
    e = cfg["sweep_exp"]; n = 2 ** e
    for H in cfg["sweep_H"]:
        for t in range(cfg["sweep_trials"]):
            seed = seed_of("sweep", e, t) + H * 1000
            g = make_graph("sweep", n, seed, H=H)
            ref = scipy_distances(g)
            reach = sum(g.reachable(0))
            for a in DIJKSTRAS[:2] + BELLMANS[1:]:
                ns, r = time_run(ALGORITHMS[a], g, 0)
                nw, me = error_stats(r.dist, ref)
                row = {"H": H, "n": n, "m": g.m, "trial": t, "seed": seed, "algorithm": a, "time_ns": ns,
                       "correct": int(nw == 0), "n_wrong": nw, "max_abs_err": me,
                       "neg_fraction": round(g.negative_fraction(), 6), "reachable": reach}
                row.update(r.counts)
                sw.row(row)
        log(f"E2 H={H} done")


def run_e3(cfg, out: Path, log):
    cw = Writer(out / "negcycle_raw.csv", ["exponent", "n", "m", "trial", "seed", "algorithm", "time_ns", "detected",
                                           "oracle_detects"] + COUNT_KEYS)
    for e in cfg["negcyc_exps"]:
        n = 2 ** e
        for t in range(cfg["negcyc_trials"]):
            seed = seed_of("negcyc", e, t)
            g = make_graph("negcyc", n, seed)
            oracle = scipy_distances(g) is None
            for a in ("dijkstra_lazy",) + BELLMANS:
                if a == "bellman_ford" and n * g.m > 3e7:
                    continue
                ns, r = time_run(ALGORITHMS[a], g, 0)
                row = {"exponent": e, "n": n, "m": g.m, "trial": t, "seed": seed, "algorithm": a, "time_ns": ns,
                       "detected": int(r.neg_cycle), "oracle_detects": int(oracle)}
                row.update(r.counts)
                cw.row(row)
        log(f"E3 n=2^{e} done")


def run_e4(cfg, out: Path, log):
    aw = Writer(out / "ablation_raw.csv", ["n", "trial", "seed", "algorithm", "variant", "time_ns"])
    e = cfg["ablation_exp"]; n = 2 ** e
    pairs = {"dijkstra_lazy": (ALGORITHMS["dijkstra_lazy"], dijkstra_lazy_plain),
             "bellman_ford_early": (ALGORITHMS["bellman_ford_early"], bellman_ford_early_plain)}
    for t in range(cfg["ablation_trials"]):
        seed = seed_of("ablation", e, t)
        g = make_graph("rand", n, seed)
        jobs = [(a, v, f) for a, (fc, fp) in pairs.items() for v, f in (("counted", fc), ("plain", fp))]
        random.Random(seed).shuffle(jobs)
        for a, v, f in jobs:
            ns, _ = time_run(f, g, 0)
            aw.row({"n": n, "trial": t, "seed": seed, "algorithm": a, "variant": v, "time_ns": ns})
    log("E4 done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=list(CONFIGS), default="pilot")
    ap.add_argument("--out", default=None)
    ap.add_argument("--only", default="E1,E2,E3,E4")
    args = ap.parse_args()
    cfg = CONFIGS[args.config]
    out = Path(args.out or f"results/{args.config}")
    out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run_log.txt", "a", encoding="utf-8")

    def log(msg):
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        logf.write(line + "\n"); logf.flush()

    env = environment(args.config, cfg)
    json.dump(env, open(out / "environment.json", "w"), indent=1)
    t0 = time.time()
    only = args.only.split(",")
    if "E1" in only:
        feasible = run_e1(cfg, out, log)
        run_e1m(cfg, out, feasible, log)
    if "E2" in only:
        run_e2(cfg, out, log)
    if "E3" in only:
        run_e3(cfg, out, log)
    if "E4" in only:
        run_e4(cfg, out, log)
    env["wall_clock_s"] = round(time.time() - t0, 1)
    json.dump(env, open(out / "environment.json", "w"), indent=1)
    log(f"finished in {env['wall_clock_s']} s")


if __name__ == "__main__":
    main()
