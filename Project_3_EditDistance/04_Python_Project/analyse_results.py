"""Summaries, prediction checks P1-P12 and figures from the raw CSV files.

Usage: python analyse_results.py results/full [--script-check-max-exp 11 --script-check-trials 20]

Writes results/<run>/analysis/*.csv, analysis/summary.json and results/<run>/figures/R*.png.
Edit scripts (traceback and Hirschberg) are re-generated from the stored seeds and replayed on the strings.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from edbench.algorithms import apply_script, hirschberg, tab, traceback
from edbench.theory import DELANNOY_RATE, hirschberg_cells_pow2, memo_calls_full, naive_calls_closed, table_cells
from edbench.workloads import make_pair

ALGS = ["memo", "memo_shortcut", "tab", "two_row", "hirschberg", "rapidfuzz_ref"]
SHORT = {"memo": "MEMO", "memo_shortcut": "MEMO-SC", "tab": "TAB", "two_row": "TWO-ROW", "hirschberg": "HIRSCHBERG",
         "rapidfuzz_ref": "RapidFuzz (C++)"}
COL = {"memo": "#E76F51", "memo_shortcut": "#F4A261", "tab": "#1F3864", "two_row": "#2A9D8F", "hirschberg": "#9B5DE5",
       "rapidfuzz_ref": "#8C8C8C"}
MARK = {"memo": "o", "memo_shortcut": "D", "tab": "s", "two_row": "^", "hirschberg": "v", "rapidfuzz_ref": "x"}
SIGMA = {"rand2": 2, "rand4": 4, "rand26": 26}
RNG = np.random.default_rng(20261210)
plt.rcParams.update({"font.family": "Calibri", "font.size": 10})


def q(x, p):
    return float(np.percentile(x, p))


def boot_median_ci(x, reps=2000):
    x = np.asarray(x, float)
    meds = np.median(RNG.choice(x, size=(reps, len(x)), replace=True), axis=1)
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def slope_ci(d, col, min_exp, reps=1000):
    d = d[d.exponent >= min_exp]
    exps = sorted(d.exponent.unique())
    if len(exps) < 3:
        return None
    groups = [d[d.exponent == e][col].to_numpy(float) for e in exps]
    x = np.array(exps, float)
    b = float(np.polyfit(x, np.log2([np.median(g) for g in groups]), 1)[0])
    bs = [np.polyfit(x, np.log2([np.median(RNG.choice(g, len(g))) for g in groups]), 1)[0] for _ in range(reps)]
    return b, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), [int(e) for e in exps]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--script-check-max-exp", type=int, default=11)
    ap.add_argument("--script-check-trials", type=int, default=20)
    args = ap.parse_args()
    raw = Path(args.run)
    A = raw / "analysis"; A.mkdir(exist_ok=True)
    F = raw / "figures"; F.mkdir(exist_ok=True)
    env = json.load(open(raw / "environment.json"))
    t = pd.read_csv(raw / "time_raw.csv")
    m = pd.read_csv(raw / "memory_raw.csv")
    nv = pd.read_csv(raw / "naive_raw.csv")
    sw = pd.read_csv(raw / "sweep_raw.csv")
    caps = pd.read_csv(raw / "caps.csv")
    S = {"env": {k: env.get(k) for k in ("timestamp_utc", "python", "platform", "cpu", "ram_gb", "edbench_version",
                                         "rapidfuzz", "git_commit", "git_dirty", "wall_clock_s")}, "config": env["config"]}

    # ------------------------------------------------------------ summaries
    g = t.groupby(["family", "exponent", "n", "algorithm"])
    summ = g.agg(trials=("time_ns", "size"), t_median_ms=("time_ns", lambda x: np.median(x) / 1e6),
                 t_q1_ms=("time_ns", lambda x: q(x, 25) / 1e6), t_q3_ms=("time_ns", lambda x: q(x, 75) / 1e6),
                 t_mean_ms=("time_ns", lambda x: np.mean(x) / 1e6), t_sd_ms=("time_ns", lambda x: np.std(x, ddof=1) / 1e6),
                 correct_rate=("correct", "mean"), states_median=("states", "median"), calls_median=("calls", "median"),
                 cells_median=("cells", "median"), distance_median=("distance", "median")).reset_index()
    cis = g.time_ns.apply(lambda x: boot_median_ci(x)).reset_index(name="ci")
    summ["t_ci_lo_ms"] = [c[0] / 1e6 for c in cis.ci]; summ["t_ci_hi_ms"] = [c[1] / 1e6 for c in cis.ci]
    summ["ns_per_cell"] = summ.t_median_ms * 1e6 / (summ.n + 1) ** 2
    summ.to_csv(A / "time_summary.csv", index=False)
    msum = m.groupby(["family", "exponent", "n", "algorithm"]).agg(
        trials=("peak_bytes", "size"), peak_median_bytes=("peak_bytes", "median"),
        peak_q1=("peak_bytes", lambda x: q(x, 25)), peak_q3=("peak_bytes", lambda x: q(x, 75)),
        correct_rate=("correct", "mean")).reset_index()
    msum["bytes_per_cell"] = msum.peak_median_bytes / (msum.n + 1) ** 2
    msum.to_csv(A / "memory_summary.csv", index=False)

    def tm(fam, alg, e):
        r = summ[(summ.family == fam) & (summ.algorithm == alg) & (summ.exponent == e)]
        return None if r.empty else r.iloc[0]

    # ------------------------------------------------------------ P1 correctness + scripts
    sc_rows = []
    for (fam, e), grp in t[t.exponent <= args.script_check_max_exp].groupby(["family", "exponent"]):
        for tr in sorted(grp.trial.unique())[: args.script_check_trials]:
            seed = int(grp[grp.trial == tr].seed.iloc[0])
            a, b = make_pair(fam, int(2 ** e), random.Random(seed))
            d, info = tab(a, b)
            ops = traceback(a, b, info["table"]); del info
            dh, ih = hirschberg(a, b)
            sc_rows.append({"family": fam, "exponent": int(e), "trial": int(tr),
                            "traceback_ok": int(apply_script(a, b, ops) and sum(o != "M" for o in ops) == d),
                            "hirschberg_ok": int(apply_script(a, b, ih["ops"]) and dh == d)})
    sc = pd.DataFrame(sc_rows); sc.to_csv(A / "script_checks.csv", index=False)
    S["P1"] = {"time_runs": int(len(t)), "time_correct": int(t.correct.sum()), "memory_runs": int(len(m)),
               "memory_correct": int(m.correct.sum()), "naive_runs": int(len(nv)), "naive_correct": int(nv.correct.sum()),
               "sweep_runs": int(len(sw)), "sweep_correct": int(sw.correct.sum()),
               "scripts_checked": int(len(sc)), "traceback_ok": int(sc.traceback_ok.sum()), "hirschberg_ok": int(sc.hirschberg_ok.sum())}
    p1 = S["P1"]
    p1["ok"] = (p1["time_runs"] == p1["time_correct"] and p1["memory_runs"] == p1["memory_correct"] and p1["naive_runs"] == p1["naive_correct"]
                and p1["sweep_runs"] == p1["sweep_correct"] and p1["scripts_checked"] == p1["traceback_ok"] == p1["hirschberg_ok"])

    # ------------------------------------------------------------ P2, P3 exact counts
    def eq(df, col, fn):
        exp = [fn(int(r.n)) for r in df.itertuples()]
        return int(sum(int(v) == x for v, x in zip(df[col], exp))), int(len(df))

    tb = t[t.algorithm.isin(["tab", "two_row"])]
    me = t[t.algorithm == "memo"]
    hs = t[t.algorithm == "hirschberg"]
    c1 = eq(tb, "cells", lambda n: table_cells(n, n)); c2 = eq(me, "states", lambda n: table_cells(n, n)); c3 = eq(me, "calls", lambda n: memo_calls_full(n, n))
    c4 = eq(hs, "cells", lambda n: hirschberg_cells_pow2(n, n))
    S["P2"] = {"table_cells": c1, "memo_states": c2, "memo_calls": c3, "ok": c1[0] == c1[1] and c2[0] == c2[1] and c3[0] == c3[1]}
    S["P3"] = {"hirschberg_cells": c4, "ok": c4[0] == c4[1]}

    # ------------------------------------------------------------ P4 naive
    nvs = nv.groupby("n").agg(trials=("time_ns", "size"), t_median_ms=("time_ns", lambda x: np.median(x) / 1e6),
                              calls=("calls", "median")).reset_index()
    nvs["calls_formula"] = [naive_calls_closed(int(k), int(k)) for k in nvs.n]
    nvs["ns_per_call"] = nvs.t_median_ms * 1e6 / nvs.calls
    nvs["time_ratio"] = nvs.t_median_ms / nvs.t_median_ms.shift(1)
    nvs["calls_ratio"] = nvs.calls / nvs.calls.shift(1)
    nvs.to_csv(A / "naive_summary.csv", index=False)
    exact = int(sum(int(r.calls) == naive_calls_closed(int(r.n), int(r.n)) for r in nv.itertuples()))
    big = nvs[nvs.n >= 6]
    S["P4"] = {"exact": [exact, int(len(nv))], "time_ratio_last": float(nvs.time_ratio.iloc[-1]),
               "calls_ratio_last": float(nvs.calls_ratio.iloc[-1]), "ns_per_call_range": [float(big.ns_per_call.min()), float(big.ns_per_call.max())],
               "rows": nvs.to_dict("records"), "ok": exact == len(nv) and 4.8 <= float(nvs.time_ratio.iloc[-1]) <= 6.8}

    # ------------------------------------------------------------ P5 shortcut shares
    sct = t[t.algorithm == "memo_shortcut"].copy()
    sct["share"] = sct.states / (sct.n + 1) ** 2
    shs = sct.groupby(["family", "exponent"]).agg(share_median=("share", "median"), share_q1=("share", lambda x: q(x, 25)),
                                                 share_q3=("share", lambda x: q(x, 75))).reset_index()
    shs.to_csv(A / "shortcut_shares.csv", index=False)
    ident = sct[sct.family == "ident"]; disj = sct[sct.family == "disjoint"]
    rnd = {}
    for fam, sg in SIGMA.items():
        d = shs[(shs.family == fam) & (shs.exponent >= 8)]
        rnd[fam] = {"theory": 1 - 1 / sg, "medians": {int(r.exponent): float(r.share_median) for r in d.itertuples()},
                    "ok": bool((abs(d.share_median - (1 - 1 / sg)) <= 0.05).all())}
    simv = shs[shs.family.isin(["sim1", "sim10"])]
    S["P5"] = {"ident_exact": [int((ident.states == ident.n + 1).sum()), int(len(ident))],
               "disjoint_exact": [int((disj.states == (disj.n + 1) ** 2).sum()), int(len(disj))],
               "random": rnd, "sim_medians": {f"{r.family}:{int(r.exponent)}": float(r.share_median) for r in simv.itertuples()},
               "sim_over_half": bool((simv[simv.exponent >= 8].share_median > 0.5).all())}
    S["P5"]["ok"] = (S["P5"]["ident_exact"][0] == S["P5"]["ident_exact"][1] and S["P5"]["disjoint_exact"][0] == S["P5"]["disjoint_exact"][1]
                     and all(v["ok"] for v in rnd.values()))

    # ------------------------------------------------------------ P6, P7 slopes
    rows = []
    for (fam, a), d in t.groupby(["family", "algorithm"]):
        r = slope_ci(d, "time_ns", 8)
        if r:
            rows.append({"metric": "time", "family": fam, "algorithm": a, "slope": r[0], "lo": r[1], "hi": r[2], "exponents": r[3]})
    for (fam, a), d in m.groupby(["family", "algorithm"]):
        r = slope_ci(d, "peak_bytes", 8)
        if r:
            rows.append({"metric": "memory", "family": fam, "algorithm": a, "slope": r[0], "lo": r[1], "hi": r[2], "exponents": r[3]})
    sl = pd.DataFrame(rows); sl.to_csv(A / "loglog_slopes.csv", index=False)

    def inside(r, lo, hi):
        return bool(lo <= r.lo and r.hi <= hi)
    p6 = {f"{r.family}:{r.algorithm}": inside(r, 1.85, 2.15) for r in sl[(sl.metric == "time")].itertuples()
          if r.algorithm in ("memo", "tab", "two_row", "hirschberg") or (r.algorithm == "memo_shortcut" and r.family != "ident")}
    p7 = {}
    for r in sl[sl.metric == "memory"].itertuples():
        if r.algorithm in ("tab", "memo"):
            p7[f"{r.family}:{r.algorithm}"] = inside(r, 1.85, 2.15)
        elif r.algorithm in ("two_row", "hirschberg"):
            p7[f"{r.family}:{r.algorithm}"] = inside(r, 0.8, 1.2)
    S["P6"] = {"checks": p6, "ok": all(p6.values()), "failed": [k for k, v in p6.items() if not v]}
    S["P7"] = {"checks": p7, "ok": all(p7.values()), "failed": [k for k, v in p7.items() if not v]}
    S["slopes"] = {f"{r.metric}:{r.family}:{r.algorithm}": [r.slope, r.lo, r.hi, list(r.exponents)] for r in sl.itertuples()}

    # ------------------------------------------------------------ P8-P11 ratios
    rat = []
    for fam in sorted(t.family.unique()):
        for e in sorted(t[t.family == fam].exponent.unique()):
            T, M_, R2, Hh, SC, RF = (tm(fam, a, e) for a in ("tab", "memo", "two_row", "hirschberg", "memo_shortcut", "rapidfuzz_ref"))
            rec = {"family": fam, "exponent": int(e)}
            if T is not None and M_ is not None:
                rec["memo_over_tab"] = float(M_.t_median_ms / T.t_median_ms)
            if T is not None and R2 is not None:
                rec["tworow_over_tab"] = float(R2.t_median_ms / T.t_median_ms)
            if Hh is not None and R2 is not None:
                rec["hirsch_over_tworow"] = float(Hh.t_median_ms / R2.t_median_ms)
            if SC is not None and T is not None:
                rec["shortcut_over_tab"] = float(SC.t_median_ms / T.t_median_ms)
            if RF is not None and R2 is not None:
                rec["tworow_over_rapidfuzz"] = float(R2.t_median_ms / RF.t_median_ms)
            rat.append(rec)
    ratd = pd.DataFrame(rat); ratd.to_csv(A / "time_ratios.csv", index=False)
    p8 = ratd.dropna(subset=["memo_over_tab"])
    S["P8"] = {"min": float(p8.memo_over_tab.min()), "max": float(p8.memo_over_tab.max()), "configs": int(len(p8)),
               "ok": bool((p8.memo_over_tab >= 2).all())}
    p9 = ratd.dropna(subset=["tworow_over_tab"])
    S["P9"] = {"min": float(p9.tworow_over_tab.min()), "max": float(p9.tworow_over_tab.max()), "configs": int(len(p9)),
               "violations": p9[p9.tworow_over_tab > 1][["family", "exponent", "tworow_over_tab"]].to_dict("records"),
               "ok": bool((p9.tworow_over_tab <= 1).all())}
    p10 = ratd.dropna(subset=["hirsch_over_tworow"]); p10 = p10[p10.exponent >= 8]
    S["P10"] = {"min": float(p10.hirsch_over_tworow.min()), "max": float(p10.hirsch_over_tworow.max()), "configs": int(len(p10)),
                "ok": bool(((p10.hirsch_over_tworow >= 1.5) & (p10.hirsch_over_tworow <= 2.5)).all())}
    p11 = {}
    for e in sorted(t.exponent.unique()):
        v = [tm(f, "tab", e) for f in SIGMA]
        if all(x is not None for x in v):
            ts = [x.t_median_ms for x in v]
            p11[int(e)] = {"rand2": ts[0], "rand4": ts[1], "rand26": ts[2], "spread": float(max(ts) / min(ts) - 1)}
    S["P11"] = {"by_exp": p11, "ok": all(r["spread"] < 0.15 for r in p11.values())}
    S["rapidfuzz_speedup"] = {"min": float(ratd.tworow_over_rapidfuzz.min()), "max": float(ratd.tworow_over_rapidfuzz.max())}

    # ------------------------------------------------------------ P12 sweep
    sws =sw.groupby(["rho", "algorithm"]).agg(trials=("time_ns", "size"), t_median_ms=("time_ns", lambda x: np.median(x) / 1e6),
                                              t_q1_ms=("time_ns", lambda x: q(x, 25) / 1e6), t_q3_ms=("time_ns", lambda x: q(x, 75) / 1e6),
                                              states_median=("states", "median"), distance_median=("distance", "median"),
                                              correct=("correct", "mean")).reset_index()
    sc_sw = sw[sw.algorithm == "memo_shortcut"].copy()
    fs = sw[sw.algorithm == "memo"][["rho", "trial", "states"]].rename(columns={"states": "full"})
    sc_sw = sc_sw.merge(fs, on=["rho", "trial"])
    sc_sw["share"] = sc_sw.states / sc_sw.full
    shr = sc_sw.groupby("rho").share.agg(["median", lambda x: q(x, 25), lambda x: q(x, 75)]).reset_index()
    shr.columns = ["rho", "share_median", "share_q1", "share_q3"]
    sws = sws.merge(shr, on="rho", how="left")
    sws.to_csv(A / "sweep_summary.csv", index=False)
    tabt = sws[sws.algorithm == "tab"].set_index("rho").t_median_ms
    sct_ = sws[sws.algorithm == "memo_shortcut"].set_index("rho")
    faster = {float(r): bool(sct_.t_median_ms[r] < tabt[r]) for r in sct_.index}
    n_sw = int(sw.n.iloc[0])
    S["P12"] = {"share_by_rho": {float(r): float(v) for r, v in zip(shr.rho, shr.share_median)},
                "states_at_0": [int((sc_sw[sc_sw.rho == 0].states == n_sw + 1).sum()), int((sc_sw.rho == 0).sum())],
                "shortcut_faster_than_tab": faster,
                "shortcut_over_tab": {float(r): float(sct_.t_median_ms[r] / tabt[r]) for r in sct_.index}}
    shm = S["P12"]["share_by_rho"]
    S["P12"]["ok"] = (S["P12"]["states_at_0"][0] == S["P12"]["states_at_0"][1]
                      and all(v > 0.5 for r, v in shm.items() if r >= 0.01) and all(v < 0.85 for v in shm.values())
                      and all(faster[r] == (r <= 0.0025) for r in faster))

    S["caps"] = caps.to_dict("records")
    S["counts"] = {"time_runs": int(len(t)), "memory_runs": int(len(m)), "naive_runs": int(len(nv)), "sweep_runs": int(len(sw)),
                   "pairs_time": int(len(t[["family", "exponent", "trial"]].drop_duplicates()))}
    S["medians"] = {f"{r.family}:{r.algorithm}:{int(r.exponent)}": float(r.t_median_ms) for r in summ.itertuples()}
    S["mem_medians"] = {f"{r.family}:{r.algorithm}:{int(r.exponent)}": float(r.peak_median_bytes) for r in msum.itertuples()}
    S["bytes_per_cell"] = {f"{r.family}:{r.algorithm}:{int(r.exponent)}": float(r.bytes_per_cell) for r in msum.itertuples()}
    S["max_exp"] = {f"{f}:{a}": int(t[(t.family == f) & (t.algorithm == a)].exponent.max()) for f in t.family.unique()
                    for a in ALGS if len(t[(t.family == f) & (t.algorithm == a)])}
    json.dump(S, open(A / "summary.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    # ------------------------------------------------------------ figures
    def time_fig(fam, fname, title):
        fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=200)
        for a in ALGS:
            d = summ[(summ.family == fam) & (summ.algorithm == a)].sort_values("n")
            if len(d):
                ax.errorbar(d.n, d.t_median_ms, yerr=[d.t_median_ms - d.t_q1_ms, d.t_q3_ms - d.t_median_ms], marker=MARK[a],
                            color=COL[a], label=SHORT[a], capsize=2, lw=1.4, ms=4, ls="--" if a == "rapidfuzz_ref" else "-")
        ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.grid(alpha=0.3, which="both")
        ax.set_xlabel("String length n (log scale)"); ax.set_ylabel("Median time per pair (ms, log scale)")
        ax.set_title(title, fontsize=10); ax.legend(fontsize=8, ncol=2)
        fig.tight_layout(); fig.savefig(F / fname); plt.close(fig)

    time_fig("rand4", "R1_time_rand4.png", "R1. Running time on random DNA-like pairs (|Σ| = 4); bars = IQR")
    time_fig("ident", "R2_time_ident.png", "R2. Running time on identical pairs (best case for MEMO-SC)")

    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    for a in ("memo", "memo_shortcut", "tab", "two_row", "hirschberg"):
        d = summ[(summ.family == "rand4") & (summ.algorithm == a)].sort_values("n")
        ax.plot(d.n, d.ns_per_cell, marker=MARK[a], color=COL[a], label=SHORT[a])
    ax.set_xscale("log", base=2); ax.set_xlabel("n (log scale)"); ax.set_ylabel("Median time / (n + 1)²  (ns per table cell)")
    ax.set_title("R3. Cost per table cell on rand4: flat = quadratic growth; height = constant factor", fontsize=10)
    ax.grid(alpha=0.3); ax.legend(fontsize=8, ncol=2)
    fig.tight_layout(); fig.savefig(F / "R3_ns_per_cell.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    for a in ("memo", "memo_shortcut", "tab", "two_row", "hirschberg"):
        d = msum[(msum.family == "rand4") & (msum.algorithm == a)].sort_values("n")
        if len(d):
            ax.plot(d.n, d.peak_median_bytes / 1024, marker=MARK[a], color=COL[a], label=SHORT[a])
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.grid(alpha=0.3, which="both")
    ax.set_xlabel("n (log scale)"); ax.set_ylabel("Peak traced memory (KiB, log scale)")
    ax.set_title("R4. Peak working memory on rand4 (tracemalloc)", fontsize=10); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(F / "R4_memory_rand4.png"); plt.close(fig)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.2), dpi=200)
    a1.semilogy(nvs.n, nvs.calls, "o-", color="#1F3864", label="measured calls")
    a1.semilogy(nvs.n, nvs.calls_formula, "x", color="#E76F51", label="(3·Del(n, n) − 1)/2")
    a1.set_xlabel("n"); a1.set_ylabel("calls (log)"); a1.legend(fontsize=8); a1.grid(alpha=0.3)
    a2.plot(nvs.n[1:], nvs.time_ratio[1:], "o-", color="#2A9D8F", label="time ratio")
    a2.plot(nvs.n[1:], nvs.calls_ratio[1:], "x--", color="#1F3864", label="calls ratio")
    a2.axhline(DELANNOY_RATE, ls=":", color="grey"); a2.set_xlabel("n"); a2.set_ylabel("ratio to n − 1"); a2.legend(fontsize=8); a2.grid(alpha=0.3)
    fig.suptitle("R5. Plain recursion: exact calls and growth per extra character", fontsize=10)
    fig.tight_layout(); fig.savefig(F / "R5_naive.png"); plt.close(fig)

    fig, ax1 = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    rhos = sorted(sw.rho.unique()); xs = [max(r, 0.001) for r in rhos]
    for a in ("memo", "memo_shortcut", "tab", "two_row"):
        d = sws[sws.algorithm == a].sort_values("rho")
        ax1.plot(xs, d.t_median_ms, marker=MARK[a], color=COL[a], label=f"{SHORT[a]} time")
    ax1.set_xscale("log"); ax1.set_yscale("log"); ax1.set_xlabel("Edit rate ρ (log; ρ = 0 plotted at 0.001)")
    ax1.set_ylabel("Median time (ms, log)"); ax1.grid(alpha=0.3, which="both")
    ax2 = ax1.twinx()
    d = sws[sws.algorithm == "memo_shortcut"].sort_values("rho")
    ax2.plot(xs, d.share_median, ls=":", marker=".", color="black", label="MEMO-SC share of states")
    ax2.set_ylim(0, 1.05); ax2.set_ylabel("Share of states evaluated")
    h1, l1 = ax1.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, fontsize=7.5, loc="center right")
    ax1.set_title(f"R6. Similarity sweep (n = {n_sw}): work and time of MEMO-SC versus the edit rate", fontsize=10)
    fig.tight_layout(); fig.savefig(F / "R6_sweep.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=200)
    fams = ["ident", "sim1", "sim10", "rand2", "rand4", "rand26", "disjoint"]
    e0 = max(e for e in shs.exponent.unique() if all(len(shs[(shs.family == f) & (shs.exponent == e)]) for f in fams))
    vals = [float(shs[(shs.family == f) & (shs.exponent == e0)].share_median.iloc[0]) for f in fams]
    ax.bar(fams, vals, color=["#2A9D8F"] * 3 + ["#1F3864"] * 3 + ["#E76F51"])
    for i, f in enumerate(fams):
        if f in SIGMA:
            ax.plot([i - 0.4, i + 0.4], [1 - 1 / SIGMA[f]] * 2, color="#F4A261", lw=2)
        ax.text(i, vals[i] + 0.02, f"{vals[i]:.2f}", ha="center", fontsize=8)
    ax.set_ylim(0, 1.1); ax.set_ylabel("Median share of (n + 1)² states")
    ax.set_title(f"R7. States evaluated by MEMO-SC by family (n = 2^{e0}); orange = 1 − 1/|Σ|", fontsize=10)
    fig.tight_layout(); fig.savefig(F / "R7_shortcut_shares.png"); plt.close(fig)
    print("analysis written to", A)


if __name__ == "__main__":
    main()
