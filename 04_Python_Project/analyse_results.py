"""Summarise raw experiment CSVs and draw the figures.

Usage:  python analyse_results.py results/full
Writes  <dir>/analysis/*.csv and <dir>/figures/*.png. Every number is computed from the raw CSVs.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sortbench import theory

RES = Path(sys.argv[1] if len(sys.argv) > 1 else "results/full")
AN = RES / "analysis"; AN.mkdir(exist_ok=True)
FG = RES / "figures"; FG.mkdir(exist_ok=True)
BOOT = 2000
RNG = np.random.default_rng(723)

ALG_LABEL = {"merge_sort": "Merge Sort", "quick_sort": "Quick Sort (last-element pivot)",
             "randomized_quick_sort": "Randomised Quick Sort", "python_sorted": "Python sorted() (reference)"}
ALG_COLOR = {"merge_sort": "#1F3864", "quick_sort": "#E76F51", "randomized_quick_sort": "#2A9D8F",
             "python_sorted": "#8D99AE"}
DIST_ORDER = ["random", "sorted", "reverse", "nearly_sorted", "duplicates"]
DIST_LABEL = {"random": "Random permutation", "sorted": "Sorted", "reverse": "Reverse-sorted",
              "nearly_sorted": "Nearly sorted (1% swaps)", "duplicates": "Duplicate-heavy (10 values)"}
ALGS = ["merge_sort", "quick_sort", "randomized_quick_sort"]
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 100})


def boot_ci(x: np.ndarray, stat=np.median, b=BOOT) -> tuple[float, float]:
    if len(x) < 2:
        return float("nan"), float("nan")
    idx = RNG.integers(0, len(x), size=(b, len(x)))
    s = stat(x[idx], axis=1)
    return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))


def summarise(df: pd.DataFrame, col: str, stat_mean=False) -> pd.DataFrame:
    rows = []
    for (a, d, n), g in df.groupby(["algorithm", "distribution", "n"]):
        x = g[col].to_numpy(dtype=float)
        lo, hi = boot_ci(x, np.mean if stat_mean else np.median)
        rows.append(dict(algorithm=a, distribution=d, n=n, trials=len(x), median=np.median(x),
                         q1=np.percentile(x, 25), q3=np.percentile(x, 75), mean=x.mean(),
                         sd=x.std(ddof=1) if len(x) > 1 else 0.0, min=x.min(), max=x.max(),
                         ci95_low=lo, ci95_high=hi, all_correct=bool(g["correct"].all())))
    out = pd.DataFrame(rows)
    out["iqr"] = out["q3"] - out["q1"]
    return out.sort_values(["distribution", "algorithm", "n"])


def loglog_slope(n: np.ndarray, y: np.ndarray) -> tuple[float, float, float, int]:
    """OLS slope of log y on log n with a 95% t-interval half-width; returns (slope, lo, hi, k)."""
    x, z = np.log(n), np.log(y)
    k = len(x)
    if k < 3:
        return float("nan"), float("nan"), float("nan"), k
    A = np.vstack([x, np.ones(k)]).T
    coef, res, *_ = np.linalg.lstsq(A, z, rcond=None)
    resid = z - A @ coef
    s2 = resid @ resid / (k - 2)
    se = math.sqrt(s2 / ((x - x.mean()) ** 2).sum())
    tcrit = {1: 12.71, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}.get(k - 2, 2.0)
    return float(coef[0]), float(coef[0] - tcrit * se), float(coef[0] + tcrit * se), k


def main() -> None:
    t = pd.read_csv(RES / "time_raw.csv")
    c = pd.read_csv(RES / "comparisons_raw.csv")
    m = pd.read_csv(RES / "memory_raw.csv")
    t["time_s"] = t["time_ns"] / 1e9
    env = json.loads((RES / "environment.json").read_text())

    integrity = {
        "time_runs": int(len(t)), "time_incorrect": int((~t["correct"]).sum()),
        "comparison_runs": int(len(c)), "comparison_incorrect": int((~c["correct"]).sum()),
        "memory_runs": int(len(m)), "memory_incorrect": int((~m["correct"]).sum()),
    }
    (AN / "correctness_summary.json").write_text(json.dumps(integrity, indent=2))

    st = summarise(t, "time_s"); st.to_csv(AN / "summary_time.csv", index=False)
    sc = summarise(c, "comparisons", stat_mean=True)
    sm = summarise(m, "peak_bytes"); sm["bytes_per_element"] = sm["median"] / sm["n"]
    sm.to_csv(AN / "summary_memory.csv", index=False)

    # ------------------------------------------------ theory comparison for comparison counts
    def predicted(row):
        a, d, n = row.algorithm, row.distribution, int(row.n)
        if a == "merge_sort":
            if d == "sorted": return theory.mergesort_comparisons_sorted(n)
            if d == "reverse": return theory.mergesort_comparisons_reverse(n)
            return np.nan
        if a == "quick_sort" and d in ("sorted", "reverse"):
            return theory.quicksort_worst_comparisons(n)
        if d in ("random",) or (a == "randomized_quick_sort" and d in ("sorted", "reverse", "nearly_sorted")):
            return theory.quicksort_expected_comparisons(n)
        return np.nan
    sc["predicted"] = sc.apply(predicted, axis=1)
    sc["mean_over_predicted"] = sc["mean"] / sc["predicted"]
    sc["ci_ratio_low"] = sc["ci95_low"] / sc["predicted"]
    sc["ci_ratio_high"] = sc["ci95_high"] / sc["predicted"]
    sc["c_over_nlgn"] = sc["mean"] / (sc["n"] * np.log2(sc["n"]))
    sc["c_over_n2"] = sc["mean"] / sc["n"] ** 2
    sc["mergesort_lower_pow2"] = (sc["n"] // 2) * np.log2(sc["n"])
    sc["mergesort_upper_pow2"] = sc["n"] * np.log2(sc["n"]) - sc["n"] + 1
    sc["cv_percent"] = 100 * sc["sd"] / sc["mean"]
    sc.to_csv(AN / "summary_comparisons.csv", index=False)

    # exact-equality checks on deterministic cases
    exact = []
    for _, r in c.iterrows():
        pass
    chk = c.copy()
    chk["pred"] = [predicted(type("R", (), dict(algorithm=a, distribution=d, n=n))())
                   for a, d, n in zip(chk.algorithm, chk.distribution, chk.n)]
    det = chk[((chk.algorithm == "quick_sort") & chk.distribution.isin(["sorted", "reverse"])) |
              ((chk.algorithm == "merge_sort") & chk.distribution.isin(["sorted", "reverse"]))]
    ms = chk[chk.algorithm == "merge_sort"]
    lo = (ms.n // 2) * np.log2(ms.n); hi = ms.n * np.log2(ms.n) - ms.n + 1
    dup = chk[(chk.distribution == "duplicates") & chk.algorithm.isin(["quick_sort", "randomized_quick_sort"])]
    exact_checks = {
        "deterministic_exact_runs": int(len(det)),
        "deterministic_exact_matches": int((det.comparisons == det.pred).sum()),
        "mergesort_runs_in_pow2_bounds": int(((ms.comparisons >= lo) & (ms.comparisons <= hi)).sum()),
        "mergesort_runs_total": int(len(ms)),
        "duplicates_quicksort_min_c_over_n2": float((dup.comparisons / dup.n ** 2).min()) if len(dup) else None,
    }
    # exact lower bound sum_v c_v(c_v-1)/2 for each duplicate input (regenerated from the seed)
    from sortbench.workloads import duplicate_heavy
    from collections import Counter
    viol = 0
    for _, r in dup.iterrows():
        cnt = Counter(duplicate_heavy(int(r.n), int(r.data_seed)))
        lb = sum(v * (v - 1) // 2 for v in cnt.values())
        if r.comparisons < lb: viol += 1
    exact_checks["duplicates_lower_bound_violations"] = viol
    exact_checks["duplicates_runs_checked"] = int(len(dup))
    (AN / "exact_checks.json").write_text(json.dumps(exact_checks, indent=2))

    # ------------------------------------------------ growth exponents (time and comparisons)
    rows = []
    for (a, d), g in st.groupby(["algorithm", "distribution"]):
        g = g[g.n >= 1024]
        s, l, h, k = loglog_slope(g.n.to_numpy(float), g["median"].to_numpy(float))
        gc_ = sc[(sc.algorithm == a) & (sc.distribution == d) & (sc.n >= 1024)]
        s2, l2, h2, k2 = loglog_slope(gc_.n.to_numpy(float), gc_["mean"].to_numpy(float)) if len(gc_) else (np.nan,) * 4
        rows.append(dict(algorithm=a, distribution=d, sizes_used=k, n_min=int(g.n.min()) if k else None,
                         n_max=int(g.n.max()) if k else None, time_slope=s, time_slope_ci_low=l,
                         time_slope_ci_high=h, comparison_slope=s2, comparison_slope_ci_low=l2,
                         comparison_slope_ci_high=h2))
    gr = pd.DataFrame(rows); gr.to_csv(AN / "growth_exponents.csv", index=False)

    # ------------------------------------------------ C1: Quick Sort vs Merge Sort on random input
    rows = []
    r = st[st.distribution == "random"]
    for n, g in r.groupby("n"):
        gm = g.set_index("algorithm")
        if "merge_sort" not in gm.index: continue
        for q in ("quick_sort", "randomized_quick_sort"):
            if q not in gm.index: continue
            rows.append(dict(n=n, quick_variant=q, merge_median=gm.loc["merge_sort", "median"],
                             quick_median=gm.loc[q, "median"],
                             speedup_merge_over_quick=gm.loc["merge_sort", "median"] / gm.loc[q, "median"],
                             iqr_overlap=not (gm.loc[q, "q3"] < gm.loc["merge_sort", "q1"] or
                                              gm.loc["merge_sort", "q3"] < gm.loc[q, "q1"]),
                             quick_faster=gm.loc[q, "median"] < gm.loc["merge_sort", "median"]))
    c1 = pd.DataFrame(rows); c1.to_csv(AN / "claim_C1_random_input.csv", index=False)

    # paired per-trial ratio (same input) for C1 robustness
    piv = t[t.distribution == "random"].pivot_table(index=["n", "trial"], columns="algorithm", values="time_s")
    pr = []
    for n, g in piv.groupby(level=0):
        for q in ("quick_sort", "randomized_quick_sort"):
            ratio = (g["merge_sort"] / g[q]).to_numpy()
            lo_, hi_ = boot_ci(ratio)
            pr.append(dict(n=n, quick_variant=q, median_paired_ratio_merge_over_quick=np.median(ratio),
                           ci95_low=lo_, ci95_high=hi_, share_trials_quick_faster=float((ratio > 1).mean())))
    pd.DataFrame(pr).to_csv(AN / "claim_C1_paired_ratios.csv", index=False)

    # Q2: deterministic vs randomised Quick Sort comparisons on random input
    q2 = []
    for n, g in c[c.distribution == "random"].groupby("n"):
        a = g[g.algorithm == "quick_sort"].comparisons.to_numpy(float)
        b = g[g.algorithm == "randomized_quick_sort"].comparisons.to_numpy(float)
        diff = RNG.choice(a, (BOOT, len(a))).mean(1) - RNG.choice(b, (BOOT, len(b))).mean(1)
        q2.append(dict(n=n, det_mean=a.mean(), rand_mean=b.mean(), predicted=theory.quicksort_expected_comparisons(n),
                       diff_mean=a.mean() - b.mean(), diff_ci95_low=np.percentile(diff, 2.5),
                       diff_ci95_high=np.percentile(diff, 97.5)))
    pd.DataFrame(q2).to_csv(AN / "claim_Q2_det_vs_rand_random_input.csv", index=False)

    # reference: python sorted()
    st[st.algorithm == "python_sorted"].to_csv(AN / "reference_python_sorted.csv", index=False)
    if (RES / "caps.csv").exists():
        pd.read_csv(RES / "caps.csv").to_csv(AN / "capped_configurations.csv", index=False)
    if (RES / "depth_raw.csv").exists():
        pd.read_csv(RES / "depth_raw.csv").to_csv(AN / "recursion_depth.csv", index=False)

    figures(st, sc, sm, env)
    print(json.dumps(integrity), json.dumps(exact_checks))
    print(gr.to_string(index=False))


def _panel_grid():
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.6))
    return fig, axes.ravel()


def figures(st, sc, sm, env):
    foot = f"CPython {env['python'].split()[0]}, {env['cpu']}\n{env['os'][:30]}; medians with IQR bars"
    # F1: time vs n
    fig, ax = _panel_grid()
    for i, d in enumerate(DIST_ORDER):
        a = ax[i]
        for alg in ALGS + ["python_sorted"]:
            g = st[(st.distribution == d) & (st.algorithm == alg)]
            if g.empty: continue
            a.errorbar(g.n, g["median"], yerr=[g["median"] - g.q1, g.q3 - g["median"]], marker="o", ms=3,
                       lw=1.2, capsize=2, color=ALG_COLOR[alg], ls="--" if alg == "python_sorted" else "-",
                       label=ALG_LABEL[alg])
        a.set_xscale("log", base=2); a.set_yscale("log")
        a.set_title(DIST_LABEL[d]); a.set_xlabel("input size n"); a.set_ylabel("median time (s)")
    ax[5].axis("off"); h, l = ax[0].get_legend_handles_labels(); ax[5].legend(h, l, loc="center", fontsize=9)
    ax[5].text(0.5, 0.05, foot, ha="center", fontsize=7, transform=ax[5].transAxes, wrap=True)
    fig.suptitle("Figure R1. Execution time versus input size (log–log)", fontsize=11)
    fig.tight_layout(); fig.savefig(FG / "R1_time_vs_n.png", dpi=200); plt.close(fig)

    # F2: comparisons / (n lg n)
    fig, ax = _panel_grid()
    for i, d in enumerate(DIST_ORDER):
        a = ax[i]
        for alg in ALGS:
            g = sc[(sc.distribution == d) & (sc.algorithm == alg)]
            if g.empty: continue
            a.plot(g.n, g.c_over_nlgn, marker="o", ms=3, color=ALG_COLOR[alg], label=ALG_LABEL[alg])
        ns = np.array(sorted(sc[sc.distribution == d].n.unique()), float)
        a.plot(ns, [theory.quicksort_expected_comparisons(int(n)) / (n * math.log2(n)) for n in ns], "k:", lw=1,
               label="2(n+1)H_n − 4n (theory)")
        a.plot(ns, (ns - ns + 1) - 1 / np.log2(ns) + 1 / (ns * np.log2(ns)), color="#1F3864", ls=":", lw=1,
               label="n lg n − n + 1 (Merge Sort worst)")
        a.plot(ns, ns * 0 + 0.5, color="#1F3864", ls="-.", lw=0.8, label="(n/2) lg n (Merge Sort best)")
        a.set_xscale("log", base=2); a.set_yscale("log")
        a.set_title(DIST_LABEL[d]); a.set_xlabel("input size n"); a.set_ylabel("mean comparisons / (n lg n)")
    ax[5].axis("off"); h, l = ax[0].get_legend_handles_labels(); ax[5].legend(h, l, loc="center", fontsize=8.5)
    fig.suptitle("Figure R2. Key comparisons normalised by n lg n (exact counts)", fontsize=11)
    fig.tight_layout(); fig.savefig(FG / "R2_comparisons_normalised.png", dpi=200); plt.close(fig)

    # F3: observed / predicted for expected-case predictions
    fig, a = plt.subplots(figsize=(7.5, 4.2))
    sel = sc[(sc.algorithm == "randomized_quick_sort") & sc.distribution.isin(["random", "sorted", "reverse", "nearly_sorted"])]
    for j, d in enumerate(["random", "sorted", "reverse", "nearly_sorted"]):
        g = sel[sel.distribution == d]
        x = g.n * (1 + 0.04 * (j - 1.5))
        a.errorbar(x, g.mean_over_predicted, yerr=[g.mean_over_predicted - g.ci_ratio_low, g.ci_ratio_high - g.mean_over_predicted],
                   marker="o", ms=3.5, capsize=2, lw=1, label=f"Randomised QS, {DIST_LABEL[d]}")
    g = sc[(sc.algorithm == "quick_sort") & (sc.distribution == "random")]
    a.errorbar(g.n * 1.1, g.mean_over_predicted, yerr=[g.mean_over_predicted - g.ci_ratio_low, g.ci_ratio_high - g.mean_over_predicted],
               marker="s", ms=3.5, capsize=2, lw=1, color=ALG_COLOR["quick_sort"], label="Deterministic QS, random permutation")
    a.axhline(1, color="k", lw=0.8); a.axhspan(0.97, 1.03, color="#2A9D8F", alpha=0.1, label="±3% band (pre-registered)")
    a.set_xscale("log", base=2); a.set_xlabel("input size n"); a.set_ylabel("mean observed / 2(n+1)H_n − 4n")
    a.set_title("Figure R3. Observed versus predicted expected comparisons (95% bootstrap CIs)", fontsize=10)
    a.legend(fontsize=7.5); fig.tight_layout(); fig.savefig(FG / "R3_expected_comparisons_ratio.png", dpi=200); plt.close(fig)

    # F4: quadratic cases C / n^2
    fig, a = plt.subplots(figsize=(7.5, 4.2))
    for alg, d, mk in [("quick_sort", "sorted", "o"), ("quick_sort", "reverse", "s"), ("quick_sort", "nearly_sorted", "^"),
                       ("quick_sort", "duplicates", "D"), ("randomized_quick_sort", "duplicates", "v")]:
        g = sc[(sc.algorithm == alg) & (sc.distribution == d)]
        a.plot(g.n, g.c_over_n2, marker=mk, ms=4, lw=1, color=ALG_COLOR[alg], label=f"{ALG_LABEL[alg]}, {DIST_LABEL[d]}")
    a.axhline(0.5, color="k", ls=":", lw=1, label="n(n−1)/2 → 0.5 n²")
    a.axhline(0.05, color="k", ls="--", lw=1, label="≈ n²/(2·10) lower bound (10 values)")
    a.set_xscale("log", base=2); a.set_yscale("log"); a.set_xlabel("input size n"); a.set_ylabel("mean comparisons / n²")
    a.set_title("Figure R4. Quadratic regimes: comparisons divided by n²", fontsize=10)
    a.legend(fontsize=7); fig.tight_layout(); fig.savefig(FG / "R4_quadratic_regimes.png", dpi=200); plt.close(fig)

    # F5: memory
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for alg in ALGS:
        for d in DIST_ORDER:
            g = sm[(sm.algorithm == alg) & (sm.distribution == d)]
            if g.empty: continue
            ax[0].plot(g.n, g["median"].clip(lower=1), marker="o", ms=2.5, lw=0.9, color=ALG_COLOR[alg],
                       alpha=0.85, label=ALG_LABEL[alg] if d == "random" else None)
            if alg == "merge_sort":
                ax[1].plot(g.n, g.bytes_per_element, marker="o", ms=3, lw=1, label=DIST_LABEL[d])
    ax[0].set_xscale("log", base=2); ax[0].set_yscale("log"); ax[0].set_xlabel("input size n")
    ax[0].set_ylabel("median peak traced memory (bytes)"); ax[0].set_title("Peak traced allocation (all distributions)")
    ax[0].legend(fontsize=8)
    ax[1].axhline(8, color="k", ls=":", lw=1, label="8 bytes per element (prediction)")
    ax[1].set_xscale("log", base=2); ax[1].set_xlabel("input size n"); ax[1].set_ylabel("bytes per element")
    ax[1].set_title("Merge Sort: peak bytes per element"); ax[1].legend(fontsize=7.5)
    fig.suptitle("Figure R5. Peak memory traced by tracemalloc during sorting", fontsize=11)
    fig.tight_layout(); fig.savefig(FG / "R5_memory.png", dpi=200); plt.close(fig)

    # F6: normalised time ns per (n lg n) on random input
    fig, a = plt.subplots(figsize=(7.5, 4))
    for alg in ALGS + ["python_sorted"]:
        g = st[(st.distribution == "random") & (st.algorithm == alg)]
        a.plot(g.n, 1e9 * g["median"] / (g.n * np.log2(g.n)), marker="o", ms=3, color=ALG_COLOR[alg],
               ls="--" if alg == "python_sorted" else "-", label=ALG_LABEL[alg])
    a.set_xscale("log", base=2); a.set_xlabel("input size n"); a.set_ylabel("median time / (n lg n)  [ns]")
    a.set_title("Figure R6. Time per n lg n on random permutations (constant factors)", fontsize=10)
    a.legend(fontsize=8); fig.tight_layout(); fig.savefig(FG / "R6_time_per_nlgn_random.png", dpi=200); plt.close(fig)

    # F7: relative time at a common size across distributions
    n0 = 4096
    g = st[(st.n == n0) & st.algorithm.isin(ALGS + ["python_sorted"])]
    fig, a = plt.subplots(figsize=(8, 3.8))
    w = 0.2
    for k, alg in enumerate(ALGS + ["python_sorted"]):
        vals = [g[(g.distribution == d) & (g.algorithm == alg)]["median"].mean() * 1e3 for d in DIST_ORDER]
        a.bar(np.arange(5) + (k - 1.5) * w, vals, w, color=ALG_COLOR[alg], label=ALG_LABEL[alg])
    a.set_xticks(range(5)); a.set_xticklabels([DIST_LABEL[d] for d in DIST_ORDER], fontsize=8)
    a.set_yscale("log"); a.set_ylabel("median time (ms)")
    a.set_title(f"Figure R7. Median time at n = {n0:,} by input distribution (log scale)", fontsize=10)
    a.legend(fontsize=7.5); fig.tight_layout(); fig.savefig(FG / "R7_distribution_effect_n4096.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    main()
