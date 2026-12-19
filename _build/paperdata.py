"""Load the analysed experiment results and derive every number quoted in the paper, slides and defence guide.

Nothing here is typed by hand: each value is read from results/<run>/analysis/*.csv|json produced by
04_Python_Project/analyse_results.py from the raw CSVs.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

ALGS = ["merge_sort", "quick_sort", "randomized_quick_sort"]
DISTS = ["random", "sorted", "reverse", "nearly_sorted", "duplicates"]
ALG_SHORT = {"merge_sort": "Merge Sort", "quick_sort": "Quick Sort", "randomized_quick_sort": "Randomised QS",
             "python_sorted": "sorted()"}
DIST_SHORT = {"random": "Random", "sorted": "Sorted", "reverse": "Reverse", "nearly_sorted": "Nearly sorted",
              "duplicates": "Duplicates"}


def pow2(n: int) -> str:
    k = int(round(math.log2(n)))
    return f"2^{{{k}}}" if 2 ** k == n else f"{n:,}"


class Results:
    def __init__(self, run_dir: Path):
        self.run = Path(run_dir)
        a = self.run / "analysis"
        self.fig = self.run / "figures"
        self.env = json.loads((self.run / "environment.json").read_text())
        self.corr = json.loads((a / "correctness_summary.json").read_text())
        self.exact = json.loads((a / "exact_checks.json").read_text())
        self.st = pd.read_csv(a / "summary_time.csv")
        self.sc = pd.read_csv(a / "summary_comparisons.csv")
        self.sm = pd.read_csv(a / "summary_memory.csv")
        self.gr = pd.read_csv(a / "growth_exponents.csv")
        self.c1 = pd.read_csv(a / "claim_C1_random_input.csv")
        self.c1p = pd.read_csv(a / "claim_C1_paired_ratios.csv")
        self.q2 = pd.read_csv(a / "claim_Q2_det_vs_rand_random_input.csv")
        self.caps = pd.read_csv(a / "capped_configurations.csv") if (a / "capped_configurations.csv").exists() else pd.DataFrame()
        self.depth = pd.read_csv(a / "recursion_depth.csv")
        self.cfg = self.env["config"]
        self.nmax = 2 ** max(self.cfg["exponents"])
        self.nmin = 2 ** min(self.cfg["exponents"])
        self._derive()

    # ---------------------------------------------------------------- lookups
    def t(self, alg, dist, n, col="median"):
        g = self.st[(self.st.algorithm == alg) & (self.st.distribution == dist) & (self.st.n == n)]
        return None if g.empty else float(g[col].iloc[0])

    def c(self, alg, dist, n, col="mean"):
        g = self.sc[(self.sc.algorithm == alg) & (self.sc.distribution == dist) & (self.sc.n == n)]
        return None if g.empty else float(g[col].iloc[0])

    def m(self, alg, dist, n, col="median"):
        g = self.sm[(self.sm.algorithm == alg) & (self.sm.distribution == dist) & (self.sm.n == n)]
        return None if g.empty else float(g[col].iloc[0])

    def slope(self, alg, dist, kind="time"):
        g = self.gr[(self.gr.algorithm == alg) & (self.gr.distribution == dist)].iloc[0]
        kind = "comparison" if kind.startswith("comparison") else kind
        return (float(g[f"{kind}_slope"]), float(g[f"{kind}_slope_ci_low"]), float(g[f"{kind}_slope_ci_high"]),
                int(g.sizes_used), int(g.n_min), int(g.n_max))

    def maxn(self, alg, dist):
        g = self.st[(self.st.algorithm == alg) & (self.st.distribution == dist)]
        return int(g.n.max())

    def cap_of(self, alg, dist):
        if self.caps.empty:
            return None
        g = self.caps[(self.caps.algorithm == alg) & (self.caps.distribution == dist)]
        return None if g.empty else int(g.first_n_not_run.iloc[0])

    # ---------------------------------------------------------------- verdicts
    def _derive(self):
        d = {}
        ex, sc, sm = self.exact, self.sc, self.sm
        nmax = self.nmax
        # M1
        d["M1_ok"] = ex["mergesort_runs_in_pow2_bounds"] == ex["mergesort_runs_total"]
        ms_rand = sc[(sc.algorithm == "merge_sort") & (sc.distribution == "random")]
        d["ms_rand_frac_lo"] = float(((ms_rand["mean"] - ms_rand.mergesort_lower_pow2) /
                                      (ms_rand.mergesort_upper_pow2 - ms_rand.mergesort_lower_pow2)).min())
        d["ms_rand_frac_hi"] = float(((ms_rand["mean"] - ms_rand.mergesort_lower_pow2) /
                                      (ms_rand.mergesort_upper_pow2 - ms_rand.mergesort_lower_pow2)).max())
        # M2
        msb = sm[(sm.algorithm == "merge_sort") & (sm.n == nmax)].bytes_per_element
        d["M2_bpe_lo"], d["M2_bpe_hi"] = float(msb.min()), float(msb.max())
        msb_small = sm[(sm.algorithm == "merge_sort") & (sm.n == self.nmin)].bytes_per_element
        d["M2_bpe_small"] = float(msb_small.max())
        d["M2_ok"] = abs(d["M2_bpe_hi"] - 8) < 0.5 and abs(d["M2_bpe_lo"] - 8) < 0.5
        # Q1
        d["Q1_exact_runs"], d["Q1_exact_match"] = ex["deterministic_exact_runs"], ex["deterministic_exact_matches"]
        d["Q1_sorted_slope"] = self.slope("quick_sort", "sorted")
        d["Q1_reverse_slope"] = self.slope("quick_sort", "reverse")
        d["Q1_ok"] = d["Q1_exact_runs"] == d["Q1_exact_match"]
        ns = self.slope("quick_sort", "nearly_sorted", "comparisons")
        d["Q1n_cmp_slope"] = ns
        d["Q1n_time_slope"] = self.slope("quick_sort", "nearly_sorted", "time")
        d["Q1n_quadratic"] = ns[1] > 1.7  # pre-registered "close to quadratic"
        nsq = sc[(sc.algorithm == "quick_sort") & (sc.distribution == "nearly_sorted")]
        d["Q1n_c_over_n"] = (nsq["mean"] / nsq.n).tolist()
        d["Q1n_ns"] = nsq.n.astype(int).tolist()
        d["Q1n_cv_range"] = (float(nsq.cv_percent.min()), float(nsq.cv_percent.max()))
        d["Q1n_c_over_nlgn_range"] = (float(nsq.c_over_nlgn.min()), float(nsq.c_over_nlgn.max()))
        # Q2
        q2 = self.q2.copy()
        q2["ci_has_0"] = (q2.diff_ci95_low <= 0) & (q2.diff_ci95_high >= 0)
        d["Q2_sizes"], d["Q2_null"] = len(q2), int(q2.ci_has_0.sum())
        q2["rel"] = q2.diff_mean / q2.predicted
        d["Q2_max_rel"] = float(q2.rel.abs().max())
        d["Q2_ok"] = d["Q2_null"] >= d["Q2_sizes"] - 1
        # Q3
        qs = sm[sm.algorithm.isin(["quick_sort", "randomized_quick_sort"])]
        d["Q3_max_peak"] = float(qs["median"].max())
        d["Q3_ms_at_nmax"] = float(sm[(sm.algorithm == "merge_sort") & (sm.n == nmax)]["median"].median())
        qsn = qs[qs.n == nmax]
        d["Q3_qs_at_nmax"] = float(qsn["median"].max()) if len(qsn) else float("nan")
        d["Q3_ratio"] = d["Q3_ms_at_nmax"] / d["Q3_qs_at_nmax"]
        d["Q3_ok"] = d["Q3_ratio"] > 100
        # R1
        r = sc[(sc.algorithm == "randomized_quick_sort") & sc.distribution.isin(["random", "sorted", "reverse", "nearly_sorted"]) & (sc.n >= 4096)]
        d["R1_ratio_lo"], d["R1_ratio_hi"] = float(r.mean_over_predicted.min()), float(r.mean_over_predicted.max())
        d["R1_ci_lo"], d["R1_ci_hi"] = float(r.ci_ratio_low.min()), float(r.ci_ratio_high.max())
        d["R1_cells"] = len(r)
        d["R1_ok"] = d["R1_ratio_lo"] >= 0.97 and d["R1_ratio_hi"] <= 1.03
        d["R1_slopes"] = {k: self.slope("randomized_quick_sort", k) for k in ["random", "sorted", "reverse", "nearly_sorted"]}
        rr = sc[(sc.algorithm == "randomized_quick_sort") & (sc.distribution == "random") & (sc.n == nmax)]
        d["R1_cv_nmax"] = float(rr.cv_percent.iloc[0]) if len(rr) else float("nan")
        # D1
        d["D1_min_c_n2"] = ex["duplicates_quicksort_min_c_over_n2"]
        d["D1_lb_viol"], d["D1_lb_runs"] = ex["duplicates_lower_bound_violations"], ex["duplicates_runs_checked"]
        d["D1_slopes"] = {a: self.slope(a, "duplicates") for a in ["quick_sort", "randomized_quick_sort"]}
        d["D1_cmp_slopes"] = {a: self.slope(a, "duplicates", "comparisons") for a in ["quick_sort", "randomized_quick_sort"]}
        d["D1_ok"] = d["D1_min_c_n2"] >= 0.045 and d["D1_lb_viol"] == 0
        msd, msr = self.c("merge_sort", "duplicates", nmax, "c_over_nlgn"), self.c("merge_sort", "random", nmax, "c_over_nlgn")
        d["D1_ms_dup_vs_rand"] = (msd, msr)
        # C1
        out = {}
        for q in ["quick_sort", "randomized_quick_sort"]:
            g = self.c1[self.c1.quick_variant == q]
            gp = self.c1p[self.c1p.quick_variant == q]
            out[q] = dict(sizes=len(g), faster=int(g.quick_faster.sum()), no_overlap=int((~g.iqr_overlap).sum()),
                          first_faster=int(g[g.quick_faster].n.min()) if g.quick_faster.any() else None,
                          slower_ns=g[~g.quick_faster].n.astype(int).tolist(),
                          overlap_ns=g[g.iqr_overlap].n.astype(int).tolist(),
                          speed_nmax=float(g[g.n == nmax].speedup_merge_over_quick.iloc[0]),
                          paired_nmax=float(gp[gp.n == nmax].median_paired_ratio_merge_over_quick.iloc[0]),
                          paired_ci=(float(gp[gp.n == nmax].ci95_low.iloc[0]), float(gp[gp.n == nmax].ci95_high.iloc[0])),
                          share_nmax=float(gp[gp.n == nmax].share_trials_quick_faster.iloc[0]),
                          speed_range=(float(g.speedup_merge_over_quick.min()), float(g.speedup_merge_over_quick.max())))
            out[q]["ok"] = out[q]["faster"] == out[q]["sizes"] and out[q]["no_overlap"] == out[q]["sizes"]
            out[q]["paired_ci_above1"] = int((gp.ci95_low > 1).sum())
            out[q]["paired_min_lo"] = float(gp.ci95_low.min())
            out[q]["share_min"] = float(gp.share_trials_quick_faster.min())
        d["C1"] = out
        # baseline sorted()
        d["py_ratio_nmax"] = self.t("merge_sort", "random", nmax) / self.t("python_sorted", "random", nmax)
        d["py_ratio_qs_nmax"] = self.t("quick_sort", "random", nmax) / self.t("python_sorted", "random", nmax)
        # presortedness effect on the n lg n algorithms (time relative to random input, at nmax)
        d["presort_ratio"] = {a: {k: (self.t(a, k, nmax) or float("nan")) / self.t(a, "random", nmax)
                                  for k in ["sorted", "reverse", "nearly_sorted", "duplicates"]}
                              for a in ["merge_sort", "randomized_quick_sort"]}
        # time per n lg n on random input
        stn = self.st[(self.st.distribution == "random")].copy()
        stn["ns_per"] = 1e9 * stn["median"] / (stn.n * stn.n.map(math.log2))
        d["ns_per_nlgn"] = {a: (float(stn[(stn.algorithm == a) & (stn.n == 1024)].ns_per.iloc[0]),
                                float(stn[(stn.algorithm == a) & (stn.n == nmax)].ns_per.iloc[0])) for a in ALGS + ["python_sorted"]}
        # time per comparison on random input at nmax
        d["ns_per_cmp"] = {a: 1e9 * self.t(a, "random", nmax) / self.c(a, "random", nmax) for a in ALGS}
        # variability
        rel_iqr = self.st[self.st.algorithm.isin(ALGS)].copy()
        rel_iqr["rel"] = rel_iqr.iqr / rel_iqr["median"]
        big = rel_iqr[rel_iqr.n >= 4096]
        d["rel_iqr_median"] = float(big.rel.median())
        d["rel_iqr_max"] = float(big.rel.max())
        worst = big.sort_values("rel").iloc[-1]
        d["rel_iqr_worst"] = (worst.algorithm, worst.distribution, int(worst.n))
        # depth
        self.d = d

    # ---------------------------------------------------------------- formatting
    @staticmethod
    def ms(x):
        if x is None or (isinstance(x, float) and math.isnan(x)):
            return "—"
        v = x * 1e3
        if v >= 100:
            return f"{v:,.0f}"
        if v >= 10:
            return f"{v:.1f}"
        if v >= 1:
            return f"{v:.2f}"
        return f"{v:.3f}"

    def time_cell(self, alg, dist, n):
        v = self.t(alg, dist, n)
        if v is None:
            cap = self.cap_of(alg, dist)
            return "capped" if cap is not None and n >= cap else "—"
        return self.ms(v)

    def env_line(self):
        e = self.env
        return (f"CPython {e['python'].split()[0]} ({e['implementation']}), {e['os']}, {e['cpu']} "
                f"({e['logical_cpus']} logical CPUs); NumPy {e['packages']['numpy']}, pandas {e['packages']['pandas']}, "
                f"Matplotlib {e['packages']['matplotlib']}, pytest {e['packages']['pytest']}")
