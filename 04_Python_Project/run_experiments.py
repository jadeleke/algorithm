"""Run the CICS 723 sorting experiments and write raw CSV files.

Usage (from the project folder, inside the virtual environment):
    python run_experiments.py --config pilot --out results/pilot
    python run_experiments.py --config full  --out results/full

Each metric is measured in its own pass (time, then comparisons, then memory, then depth).
Every run's output is checked against sorted(); a mismatch is recorded, never dropped.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import random
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from sortbench import __version__
from sortbench.algorithms import ALGORITHMS
from sortbench.measure import (comparison_run, depth_run, memory_run, time_builtin_sorted,
                               time_run)
from sortbench.workloads import DISTRIBUTIONS

CONFIGS = {
    # pilot: small trial counts to find feasible sizes and caps
    "pilot": dict(exponents=list(range(8, 19)), time_trials=3, cmp_trials=3, mem_trials=2,
                  cap_seconds=4.0, depth_n=4096),
    # full: the pre-registered protocol (>= 20 independent inputs for time and comparisons).
    # The cap stays at 4.0 s (as in the pilot) so quadratic configurations keep six sizes (2^8..2^13)
    # for slope estimation; memory uses 5 trials because tracemalloc peaks barely vary (pilot).
    "full": dict(exponents=list(range(8, 19)), time_trials=20, cmp_trials=20, mem_trials=5,
                 cap_seconds=4.0, depth_n=4096),
}
BASE_SEED = 723_2026


def data_seed(dist_idx: int, exponent: int, trial: int) -> int:
    return BASE_SEED * 1_000_000 + dist_idx * 10_000 + exponent * 100 + trial


def pivot_seed(dseed: int) -> int:
    return dseed + 500_000_003


def environment_record(cfg_name: str, cfg: dict) -> dict:
    def run(cmd):
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception as exc:  # pragma: no cover
            return f"unavailable ({exc})"
    cpu = run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"]) \
        if os.name == "nt" else platform.processor()
    pkgs = {}
    for mod in ("numpy", "pandas", "matplotlib", "pytest"):
        try:
            pkgs[mod] = __import__(mod).__version__
        except Exception:
            pkgs[mod] = "not installed"
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config_name": cfg_name, "config": cfg, "base_seed": BASE_SEED,
        "sortbench_version": __version__,
        "git_commit": run(["git", "rev-parse", "HEAD"]),
        "git_dirty": bool(run(["git", "status", "--porcelain"])),
        "python": sys.version, "implementation": platform.python_implementation(),
        "executable": sys.executable, "os": platform.platform(), "machine": platform.machine(),
        "cpu": cpu, "logical_cpus": os.cpu_count(), "recursion_limit": sys.getrecursionlimit(),
        "timer": "time.perf_counter_ns", "timer_resolution_s": time.get_clock_info("perf_counter").resolution,
        "packages": pkgs,
    }


class Writer:
    def __init__(self, path: Path, header: list[str]):
        self.fh = open(path, "w", newline="", encoding="utf-8")
        self.w = csv.writer(self.fh)
        self.w.writerow(header)

    def row(self, *vals):
        self.w.writerow(vals)
        self.fh.flush()

    def close(self):
        self.fh.close()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=CONFIGS, default="pilot")
    ap.add_argument("--out", default=None)
    ap.add_argument("--max-exponent", type=int, default=None)
    args = ap.parse_args()
    cfg = dict(CONFIGS[args.config])
    if args.max_exponent:
        cfg["exponents"] = [e for e in cfg["exponents"] if e <= args.max_exponent]
    out = Path(args.out or f"results/{args.config}")
    out.mkdir(parents=True, exist_ok=True)
    env = environment_record(args.config, cfg)
    (out / "environment.json").write_text(json.dumps(env, indent=2))
    print(json.dumps({k: env[k] for k in ("python", "cpu", "git_commit")}, indent=1), flush=True)

    order_rng = random.Random(BASE_SEED)
    algs = list(ALGORITHMS)
    dists = list(DISTRIBUTIONS)
    t_start = time.time()

    # ------------------------------------------------------------------ pass 1: timing
    tw = Writer(out / "time_raw.csv", ["algorithm", "distribution", "n", "trial", "data_seed",
                                        "pivot_seed", "time_ns", "correct"])
    cw = Writer(out / "caps.csv", ["algorithm", "distribution", "first_n_not_run", "reason"])
    feasible: dict[tuple[str, str], list[int]] = {(a, d): [] for a in algs for d in dists}
    medians: dict[tuple[str, str], list[float]] = {(a, d): [] for a in algs for d in dists}
    capped: set[tuple[str, str]] = set()
    for di, dist in enumerate(dists):
        for e in cfg["exponents"]:
            n = 2 ** e
            active = []
            for alg in algs:
                key = (alg, dist)
                if key in capped:
                    continue
                m = medians[key]
                if len(m) >= 2:   # predict next median from the last observed growth ratio
                    predicted = m[-1] * max(m[-1] / m[-2], 2.0)
                    if predicted > cfg["cap_seconds"]:
                        capped.add(key)
                        cw.row(alg, dist, n, f"predicted median {predicted:.2f}s > cap {cfg['cap_seconds']}s")
                        continue
                active.append(alg)
            if not active:
                continue
            warm = DISTRIBUTIONS[dist](n, data_seed(di, e, 999))
            for alg in active:                          # one untimed warm-up per configuration
                time_run(ALGORITHMS[alg], warm, 1)
            samples = {a: [] for a in active}
            for trial in range(cfg["time_trials"]):
                ds = data_seed(di, e, trial)
                data = DISTRIBUTIONS[dist](n, ds)
                order = active + ["python_sorted"]
                order_rng.shuffle(order)               # randomised execution order
                for alg in order:
                    if alg == "python_sorted":
                        ns, ok = time_builtin_sorted(data)
                    else:
                        ns, ok = time_run(ALGORITHMS[alg], data, pivot_seed(ds))
                        samples[alg].append(ns / 1e9)
                    tw.row(alg, dist, n, trial, ds, pivot_seed(ds), ns, ok)
                    if not ok:
                        print(f"!! INCORRECT OUTPUT {alg} {dist} n={n} trial={trial}", flush=True)
            for alg in active:
                med = statistics.median(samples[alg])
                medians[(alg, dist)].append(med)
                feasible[(alg, dist)].append(n)
                print(f"[time] {dist:13s} n={n:>7} {alg:22s} median={med:9.4f}s "
                      f"({time.time() - t_start:7.0f}s elapsed)", flush=True)
    tw.close(); cw.close()
    (out / "feasible_sizes.json").write_text(json.dumps({f"{a}|{d}": v for (a, d), v in feasible.items()}, indent=1))

    # ------------------------------------------------------------------ pass 2: comparisons
    kw = Writer(out / "comparisons_raw.csv", ["algorithm", "distribution", "n", "trial", "data_seed",
                                               "pivot_seed", "comparisons", "correct"])
    for di, dist in enumerate(dists):
        for alg in algs:
            for n in feasible[(alg, dist)]:
                e = n.bit_length() - 1
                for trial in range(cfg["cmp_trials"]):
                    ds = data_seed(di, e, trial)
                    c, ok = comparison_run(ALGORITHMS[alg], DISTRIBUTIONS[dist](n, ds), pivot_seed(ds))
                    kw.row(alg, dist, n, trial, ds, pivot_seed(ds), c, ok)
            print(f"[cmp ] {dist:13s} {alg:22s} done ({time.time() - t_start:7.0f}s)", flush=True)
    kw.close()

    # ------------------------------------------------------------------ pass 3: memory
    mw = Writer(out / "memory_raw.csv", ["algorithm", "distribution", "n", "trial", "data_seed",
                                          "pivot_seed", "peak_bytes", "correct"])
    for di, dist in enumerate(dists):
        for alg in algs:
            for n in feasible[(alg, dist)]:
                e = n.bit_length() - 1
                for trial in range(cfg["mem_trials"]):
                    ds = data_seed(di, e, trial)
                    b, ok = memory_run(ALGORITHMS[alg], DISTRIBUTIONS[dist](n, ds), pivot_seed(ds))
                    mw.row(alg, dist, n, trial, ds, pivot_seed(ds), b, ok)
            print(f"[mem ] {dist:13s} {alg:22s} done ({time.time() - t_start:7.0f}s)", flush=True)
    mw.close()

    # ------------------------------------------------------------------ pass 4: depth (diagnostic)
    dw = Writer(out / "depth_raw.csv", ["algorithm", "distribution", "n", "max_recursion_depth"])
    n = cfg["depth_n"]
    for di, dist in enumerate(dists):
        ds = data_seed(di, n.bit_length() - 1, 0)
        data = DISTRIBUTIONS[dist](n, ds)
        for alg in algs:
            dw.row(alg, dist, n, depth_run(ALGORITHMS[alg], data, pivot_seed(ds)))
    dw.close()
    env["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    env["total_seconds"] = round(time.time() - t_start, 1)
    (out / "environment.json").write_text(json.dumps(env, indent=2))
    print(f"done in {env['total_seconds']}s -> {out}", flush=True)


if __name__ == "__main__":
    main()
