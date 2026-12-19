"""Run the edit-distance experiments and write raw CSV files.

Usage:
    python run_experiments.py --config pilot --out results/pilot
    python run_experiments.py --config full  --out results/full

E1  time + exact counts + correctness for five DP strategies (and RapidFuzz as an external reference)
E1m peak traced memory in separate runs
E2  naive recursion: exact call counts and time for tiny n (state-space explosion without memoisation)
E3  similarity sweep: share of states evaluated by the match-shortcut memo as the edit rate varies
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

import rapidfuzz
from rapidfuzz.distance import Levenshtein

import edbench
from edbench.algorithms import ALGORITHMS, naive
from edbench.measure import memory_run, time_run
from edbench.workloads import FAMILIES, make_pair, mutate, rand_str

FAM_INDEX = {f: i + 1 for i, f in enumerate(FAMILIES)}
FAM_INDEX.update({"naive": 20, "sweep": 21})


def reference(a, b):
    return Levenshtein.distance(a, b), {}


RUNNERS = dict(ALGORITHMS)
RUNNERS["rapidfuzz_ref"] = reference

CONFIGS = {
    "pilot": {"exponents": [6, 7, 8, 9, 10], "time_trials": 5, "mem_trials": 2, "cap_s": 3.0,
              "naive_n": list(range(1, 10)), "naive_trials": 3,
              "sweep_n": 256, "sweep_rho": [0.0, 0.01, 0.05, 0.2, 0.5], "sweep_trials": 5},
    "full": {"exponents": [6, 7, 8, 9, 10, 11], "time_trials": 20, "mem_trials": 5, "cap_s": 5.0,
             "naive_n": list(range(1, 12)), "naive_trials": 5,
             "sweep_n": 512, "sweep_rho": [0.0, 0.0025, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0], "sweep_trials": 30},
}


def seed_of(fam, exp, trial):
    return 6262026 * 10**6 + FAM_INDEX[fam] * 10**4 + exp * 100 + trial


def environment(name, cfg):
    def sh(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=60, shell=True).stdout.strip()
        except Exception as e:  # noqa: BLE001
            return f"unavailable ({e})"
    cpu = sh('powershell -NoProfile -Command "(Get-CimInstance Win32_Processor).Name"') if os.name == "nt" else platform.processor()
    ram = sh('powershell -NoProfile -Command "[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)"') if os.name == "nt" else ""
    return {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "config_name": name, "config": cfg,
            "python": sys.version, "implementation": platform.python_implementation(), "platform": platform.platform(),
            "cpu": cpu, "ram_gb": ram, "edbench_version": edbench.__version__, "rapidfuzz": rapidfuzz.__version__,
            "recursion_limit_initial": sys.getrecursionlimit(),
            "git_commit": sh("git rev-parse HEAD"), "git_dirty": bool(sh("git status --porcelain")),
            "timer": "time.perf_counter_ns", "gc_during_timing": "disabled",
            "seed_formula": "6262026*10^6 + family_index*10^4 + exponent*100 + trial", "family_index": FAM_INDEX}


class Writer:
    def __init__(self, path, header):
        self.f = open(path, "w", newline="", encoding="utf-8"); self.w = csv.writer(self.f); self.h = header
        self.w.writerow(header)

    def row(self, d):
        self.w.writerow([d.get(k, "") for k in self.h]); self.f.flush()


def run_e1(cfg, out, log):
    tw = Writer(out / "time_raw.csv", ["family", "exponent", "n", "trial", "seed", "algorithm", "time_ns", "distance",
                                       "correct", "states", "calls", "cells"])
    caps = Writer(out / "caps.csv", ["family", "algorithm", "last_exponent", "last_median_s", "predicted_next_s", "reason"])
    feasible = {}
    for fam in FAMILIES:
        active = set(RUNNERS)
        last = {}
        exps = cfg["exponents"]
        for i, e in enumerate(exps):
            n = 2 ** e
            wa, wb = make_pair(fam, n, random.Random(seed_of(fam, e, 99)))
            for a in active:
                RUNNERS[a](wa, wb)          # untimed warm-up
            times = {a: [] for a in active}
            for t in range(cfg["time_trials"]):
                seed = seed_of(fam, e, t)
                x, y = make_pair(fam, n, random.Random(seed))
                ref = Levenshtein.distance(x, y)
                order = sorted(active); random.Random(seed + 1).shuffle(order)
                for a in order:
                    ns, (d, info) = time_run(RUNNERS[a], x, y)
                    times[a].append(ns)
                    tw.row({"family": fam, "exponent": e, "n": n, "trial": t, "seed": seed, "algorithm": a, "time_ns": ns,
                            "distance": d, "correct": int(d == ref), "states": info.get("states", ""),
                            "calls": info.get("calls", ""), "cells": info.get("cells", "")})
                    del info
            feasible[f"{fam}:{e}"] = sorted(active)
            if i + 1 < len(exps):
                for a in sorted(active):
                    med = statistics.median(times[a]) / 1e9
                    growth = max(med / last[a], 4.0) if a in last and last[a] > 0 else 4.0
                    pred = med * growth
                    last[a] = med
                    if pred > cfg["cap_s"] and a != "rapidfuzz_ref":
                        caps.row({"family": fam, "algorithm": a, "last_exponent": e, "last_median_s": round(med, 4),
                                  "predicted_next_s": round(pred, 3),
                                  "reason": f"predicted median at n=2^{exps[i+1]} exceeds cap {cfg['cap_s']} s"})
                        active.discard(a)
            log(f"E1 {fam} n=2^{e} done; next {sorted(active)}")
    json.dump(feasible, open(out / "feasible_sizes.json", "w"), indent=1)
    return feasible


def run_e1m(cfg, out, feasible, log):
    mw = Writer(out / "memory_raw.csv", ["family", "exponent", "n", "trial", "seed", "algorithm", "peak_bytes", "correct"])
    for key, algs in feasible.items():
        fam, e = key.split(":"); e = int(e); n = 2 ** e
        for t in range(cfg["mem_trials"]):
            seed = seed_of(fam, e, t)
            x, y = make_pair(fam, n, random.Random(seed))
            ref = Levenshtein.distance(x, y)
            for a in algs:
                if a == "rapidfuzz_ref":
                    continue
                b, (d, info) = memory_run(RUNNERS[a], x, y)
                del info
                mw.row({"family": fam, "exponent": e, "n": n, "trial": t, "seed": seed, "algorithm": a,
                        "peak_bytes": b, "correct": int(d == ref)})
        log(f"E1m {key} done")


def run_e2(cfg, out, log):
    w = Writer(out / "naive_raw.csv", ["n", "trial", "seed", "time_ns", "calls", "distance", "correct"])
    for n in cfg["naive_n"]:
        for t in range(cfg["naive_trials"]):
            seed = seed_of("naive", n, t)
            x, y = make_pair("rand4", n, random.Random(seed))
            ns, (d, info) = time_run(naive, x, y)
            w.row({"n": n, "trial": t, "seed": seed, "time_ns": ns, "calls": info["calls"], "distance": d,
                   "correct": int(d == Levenshtein.distance(x, y))})
        log(f"E2 n={n} done")


def run_e3(cfg, out, log):
    w = Writer(out / "sweep_raw.csv", ["rho", "n", "trial", "seed", "algorithm", "time_ns", "distance", "correct",
                                       "states", "calls", "cells", "edits_applied"])
    n = cfg["sweep_n"]
    for k, rho in enumerate(cfg["sweep_rho"]):
        for t in range(cfg["sweep_trials"]):
            seed = seed_of("sweep", k, t)
            rng = random.Random(seed)
            x = rand_str(n, 4, rng)
            edits = round(rho * n)
            y = mutate(x, edits, rng)
            ref = Levenshtein.distance(x, y)
            for a in ("memo_shortcut", "memo", "tab", "two_row"):
                ns, (d, info) = time_run(RUNNERS[a], x, y)
                w.row({"rho": rho, "n": n, "trial": t, "seed": seed, "algorithm": a, "time_ns": ns, "distance": d,
                       "correct": int(d == ref), "states": info.get("states", ""), "calls": info.get("calls", ""),
                       "cells": info.get("cells", ""), "edits_applied": edits})
                del info
        log(f"E3 rho={rho} done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=list(CONFIGS), default="pilot")
    ap.add_argument("--out", default=None)
    ap.add_argument("--only", default="E1,E2,E3")
    args = ap.parse_args()
    cfg = CONFIGS[args.config]
    out = Path(args.out or f"results/{args.config}"); out.mkdir(parents=True, exist_ok=True)
    logf = open(out / "run_log.txt", "a", encoding="utf-8")

    def log(msg):
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True); logf.write(line + "\n"); logf.flush()

    env = environment(args.config, cfg)
    json.dump(env, open(out / "environment.json", "w"), indent=1)
    t0 = time.time()
    only = args.only.split(",")
    if "E1" in only:
        feas = run_e1(cfg, out, log)
        run_e1m(cfg, out, feas, log)
    if "E2" in only:
        run_e2(cfg, out, log)
    if "E3" in only:
        run_e3(cfg, out, log)
    env["wall_clock_s"] = round(time.time() - t0, 1)
    env["recursion_limit_final"] = sys.getrecursionlimit()
    json.dump(env, open(out / "environment.json", "w"), indent=1)
    log(f"finished in {env['wall_clock_s']} s")


if __name__ == "__main__":
    main()
