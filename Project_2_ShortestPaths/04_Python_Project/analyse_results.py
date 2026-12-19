"""Summaries, theory checks and figures from the raw CSV files.

Usage: python analyse_results.py results/full [--extra-max-exp 14]

Writes results/<run>/analysis/*.csv, analysis/summary.json and results/<run>/figures/R*.png.
The 'extra checks' regenerate graphs from their stored seeds to test predictions that need the graph
itself (sign of Dijkstra's errors, hop-depth bound on Bellman-Ford passes, Dijkstra arc-scan formula).
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import deque
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from run_experiments import make_graph
from spbench.algorithms import ALGORITHMS
from spbench.oracle import scipy_distances
from spbench.theory import chain_counts, dijkstra_scans, negative_arc_probability

ALGS = ["dijkstra_lazy", "dijkstra_indexed", "dijkstra_array", "bellman_ford", "bellman_ford_early", "bellman_ford_fifo"]
SHORT = {"dijkstra_lazy": "D-LAZY", "dijkstra_indexed": "D-DK", "dijkstra_array": "D-ARR",
         "bellman_ford": "BF-CLRS", "bellman_ford_early": "BF-EARLY", "bellman_ford_fifo": "BF-FIFO"}
COL = {"dijkstra_lazy": "#1F3864", "dijkstra_indexed": "#2A9D8F", "dijkstra_array": "#8AB17D",
       "bellman_ford": "#E76F51", "bellman_ford_early": "#F4A261", "bellman_ford_fifo": "#9B5DE5"}
MARK = {"dijkstra_lazy": "o", "dijkstra_indexed": "s", "dijkstra_array": "^", "bellman_ford": "v",
        "bellman_ford_early": "D", "bellman_ford_fifo": "P"}
FAMNAME = {"rand": "random sparse (m = 4n)", "grid": "grid", "dense": "dense G(n, 0.25)",
           "neg": "random sparse with negative arcs (H = 100)", "chain": "reverse-ordered chain"}
RNG = np.random.default_rng(20261210)
plt.rcParams.update({"font.family": "Calibri", "font.size": 10})


def q(x, p):
    return float(np.percentile(x, p))


def boot_median_ci(x, reps=2000):
    x = np.asarray(x, float)
    meds = np.median(RNG.choice(x, size=(reps, len(x)), replace=True), axis=1)
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def slope_ci(df_alg, min_exp, reps=1000):
    """OLS slope of log2(median time) on log2(n) over sizes >= 2^min_exp; bootstrap over trials."""
    d = df_alg[df_alg.exponent >= min_exp]
    exps = sorted(d.exponent.unique())
    if len(exps) < 3:
        return None
    groups = [d[d.exponent == e].time_ns.to_numpy(float) for e in exps]
    x = np.array(exps, float)
    y = np.log2([np.median(g) for g in groups])
    b = float(np.polyfit(x, y, 1)[0])
    bs = []
    for _ in range(reps):
        yy = np.log2([np.median(RNG.choice(g, len(g))) for g in groups])
        bs.append(np.polyfit(x, yy, 1)[0])
    return b, float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)), [int(e) for e in exps]


def hop_depth(g, dist):
    """Largest over reachable v of the least number of arcs on a shortest s-v path (tight-arc DAG BFS)."""
    n = g.n
    indeg = [0] * n
    tight = [[] for _ in range(n)]
    for u, v, w in g.edges:
        if math.isfinite(dist[u]) and dist[u] + w == dist[v]:
            tight[u].append(v); indeg[v] += 1
    hop = [math.inf] * n
    hop[0] = 0
    dq = deque(v for v in range(n) if indeg[v] == 0 and math.isfinite(dist[v]))
    order = []
    while dq:
        u = dq.popleft(); order.append(u)
        for v in tight[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                dq.append(v)
    for u in order:
        if math.isfinite(hop[u]):
            for v in tight[u]:
                if hop[u] + 1 < hop[v]:
                    hop[v] = hop[u] + 1
    return max(h for h in hop if math.isfinite(h))


def extra_checks(raw: Path, t: pd.DataFrame, sw: pd.DataFrame, max_exp: int, A: Path):
    rows = []
    # (a) Bellman-Ford early passes vs hop depth; Dijkstra scans formula; Dijkstra error signs (neg family)
    keys = t[(t.family.isin(["rand", "grid", "neg"])) & (t.exponent <= max_exp)][["family", "exponent", "n", "trial", "seed"]].drop_duplicates()
    for _, k in keys.iterrows():
        g = make_graph(k.family, int(k.n), int(k.seed))
        ref = scipy_distances(g)
        h = hop_depth(g, ref)
        sub = t[(t.family == k.family) & (t.exponent == k.exponent) & (t.trial == k.trial)]
        rec = {"family": k.family, "exponent": int(k.exponent), "trial": int(k.trial), "hop_depth": h}
        be = sub[sub.algorithm == "bellman_ford_early"]
        if len(be):
            rec["bf_early_passes"] = int(be.passes.iloc[0])
            rec["pass_bound"] = min(int(k.n) - 1, h + 1)
            rec["pass_bound_ok"] = int(rec["bf_early_passes"] <= rec["pass_bound"])
        if k.family != "neg":
            exp_scans = dijkstra_scans(g)
            rec["dijkstra_scans_ok"] = int(all(int(r.scans) == exp_scans for _, r in sub[sub.algorithm.str.startswith("dijkstra")].iterrows()))
        else:
            mins = []
            for a in ("dijkstra_lazy", "dijkstra_indexed", "dijkstra_array"):
                if a in set(sub.algorithm):
                    d = ALGORITHMS[a](g, 0).dist
                    diffs = [x - y for x, y in zip(d, ref) if x != y]
                    if diffs:
                        mins.append(min(diffs))
            rec["dijkstra_min_signed_error"] = min(mins) if mins else ""
        rows.append(rec)
    ex = pd.DataFrame(rows)
    ex.to_csv(A / "extra_checks.csv", index=False)
    # (b) sweep: signs of Dijkstra errors
    srows = []
    for _, k in sw[sw.algorithm == "dijkstra_lazy"].iterrows():
        if k.n_wrong > 0:
            g = make_graph("sweep", int(k.n), int(k.seed), H=int(k.H))
            ref = scipy_distances(g)
            for a in ("dijkstra_lazy", "dijkstra_indexed"):
                d = ALGORITHMS[a](g, 0).dist
                diffs = [x - y for x, y in zip(d, ref) if x != y]
                if diffs:
                    srows.append({"H": int(k.H), "trial": int(k.trial), "algorithm": a, "min_signed_error": min(diffs),
                                  "max_signed_error": max(diffs)})
    sx = pd.DataFrame(srows)
    sx.to_csv(A / "sweep_error_signs.csv", index=False)
    return ex, sx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--extra-max-exp", type=int, default=14)
    args = ap.parse_args()
    raw = Path(args.run)
    A = raw / "analysis"; A.mkdir(exist_ok=True)
    F = raw / "figures"; F.mkdir(exist_ok=True)
    env = json.load(open(raw / "environment.json"))
    t = pd.read_csv(raw / "time_raw.csv")
    m = pd.read_csv(raw / "memory_raw.csv")
    sw = pd.read_csv(raw / "sweep_raw.csv")
    nc = pd.read_csv(raw / "negcycle_raw.csv")
    ab = pd.read_csv(raw / "ablation_raw.csv")
    caps = pd.read_csv(raw / "caps.csv")
    S = {"env": {k: env[k] for k in ("timestamp_utc", "python", "platform", "cpu", "ram_gb", "spbench_version",
                                     "numpy", "scipy", "git_commit", "git_dirty", "wall_clock_s") if k in env},
         "config": env["config"]}

    # ------------------------------------------------------------ summary table
    g = t.groupby(["family", "exponent", "n", "algorithm"])
    summ = g.agg(trials=("time_ns", "size"), m_median=("m", "median"),
                 t_median_ms=("time_ns", lambda x: np.median(x) / 1e6), t_q1_ms=("time_ns", lambda x: q(x, 25) / 1e6),
                 t_q3_ms=("time_ns", lambda x: q(x, 75) / 1e6), t_mean_ms=("time_ns", lambda x: np.mean(x) / 1e6),
                 t_sd_ms=("time_ns", lambda x: np.std(x, ddof=1) / 1e6), correct_rate=("correct", "mean"),
                 relax_median=("relax", "median"), scans_median=("scans", "median"), passes_median=("passes", "median"),
                 checks_median=("checks", "median"), pushes_median=("pushes", "median"),
                 decrease_keys_median=("decrease_keys", "median"), heap_swaps_median=("heap_swaps", "median"),
                 enqueues_median=("enqueues", "median")).reset_index()
    cis = g.time_ns.apply(lambda x: boot_median_ci(x)).reset_index(name="ci")
    summ["t_ci_lo_ms"] = [c[0] / 1e6 for c in cis.ci]; summ["t_ci_hi_ms"] = [c[1] / 1e6 for c in cis.ci]
    summ.to_csv(A / "time_summary.csv", index=False)
    msum = m.groupby(["family", "exponent", "n", "algorithm"]).agg(
        trials=("peak_bytes", "size"), peak_median_bytes=("peak_bytes", "median"),
        peak_q1=("peak_bytes", lambda x: q(x, 25)), peak_q3=("peak_bytes", lambda x: q(x, 75)),
        correct_rate=("correct", "mean")).reset_index()
    msum["bytes_per_vertex"] = msum.peak_median_bytes / msum.n
    msum.to_csv(A / "memory_summary.csv", index=False)

    def tm(fam, alg, e):
        r = summ[(summ.family == fam) & (summ.algorithm == alg) & (summ.exponent == e)]
        return None if r.empty else r.iloc[0]

    # ------------------------------------------------------------ correctness
    cor = t.groupby(["family", "algorithm"]).agg(runs=("correct", "size"), correct=("correct", "sum"),
                                                  neg_flagged=("neg_cycle", "sum")).reset_index()
    cor.to_csv(A / "correctness_by_family.csv", index=False)
    nonneg = t[t.family != "neg"]
    S["P1"] = {"nonneg_runs": int(len(nonneg)), "nonneg_correct": int(nonneg.correct.sum()),
               "neg_bf_runs": int(len(t[(t.family == "neg") & t.algorithm.str.startswith("bellman")])),
               "neg_bf_correct": int(t[(t.family == "neg") & t.algorithm.str.startswith("bellman")].correct.sum()),
               "sweep_bf_runs": int(len(sw[sw.algorithm.str.startswith("bellman")])),
               "sweep_bf_correct": int(sw[sw.algorithm.str.startswith("bellman")].correct.sum()),
               "memory_runs": int(len(m)), "memory_correct_nonneg": int(m[m.family != "neg"].correct.sum()),
               "memory_runs_nonneg": int(len(m[m.family != "neg"])),
               "false_cycle_flags": int(t.neg_cycle.sum() + 0)}
    S["P1"]["ok"] = (S["P1"]["nonneg_runs"] == S["P1"]["nonneg_correct"] and S["P1"]["neg_bf_runs"] == S["P1"]["neg_bf_correct"]
                     and S["P1"]["sweep_bf_runs"] == S["P1"]["sweep_bf_correct"] and S["P1"]["false_cycle_flags"] == 0)
    negd = t[(t.family == "neg") & t.algorithm.str.startswith("dijkstra")].copy()
    negd["wrong_frac"] = negd.n_wrong / negd.reachable
    nd = negd.groupby(["exponent", "n", "algorithm"]).agg(instances=("correct", "size"), instance_error_rate=("correct", lambda x: 1 - x.mean()),
                                                          wrong_vertex_frac_median=("wrong_frac", "median"),
                                                          max_abs_err_median=("max_abs_err", "median")).reset_index()
    nd.to_csv(A / "dijkstra_negative_family_errors.csv", index=False)
    S["neg_family_dijkstra"] = {"instances": int(len(negd)), "wrong_instances": int((negd.correct == 0).sum()),
                                "wrong_vertex_frac_median": float(negd.wrong_frac.median()),
                                "wrong_vertex_frac_max": float(negd.wrong_frac.max()),
                                "neg_share_mean": float(t[t.family == "neg"].neg_fraction.mean()),
                                "neg_share_theory": negative_arc_probability(100)}

    # ------------------------------------------------------------ sweep (P4, P5)
    sw["wrong_frac"] = sw.n_wrong / sw.reachable
    ss = sw.groupby(["H", "algorithm"]).agg(trials=("correct", "size"), correct_rate=("correct", "mean"),
                                           wrong_frac_mean=("wrong_frac", "mean"), neg_share=("neg_fraction", "mean"),
                                           scans_median=("scans", "median"), passes_median=("passes", "median"),
                                           relax_median=("relax", "median"),
                                           t_median_ms=("time_ns", lambda x: np.median(x) / 1e6)).reset_index()
    ss["instance_error_rate"] = 1 - ss.correct_rate
    ss["neg_share_theory"] = [negative_arc_probability(int(h)) for h in ss.H]
    ss.to_csv(A / "sweep_summary.csv", index=False)
    dl = ss[ss.algorithm == "dijkstra_lazy"].sort_values("H")
    err = dict(zip(dl.H.astype(int), dl.instance_error_rate))
    upto100 = [err[h] for h in sorted(err) if h <= 100]
    S["P4"] = {"error_rate_by_H": {int(k): float(v) for k, v in err.items()},
               "zero_at_H_le_1": all(err[h] == 0 for h in err if h <= 1),
               "nondecreasing_to_100": all(b >= a for a, b in zip(upto100, upto100[1:])),
               "wrong_frac_by_H": {int(h): float(v) for h, v in zip(dl.H, dl.wrong_frac_mean)}}
    S["P4"]["ok"] = S["P4"]["zero_at_H_le_1"] and S["P4"]["nondecreasing_to_100"]
    # P5: measured neg share within sampling error (3 SE of the mean over trials)
    p5 = []
    for H, grp in sw[sw.algorithm == "dijkstra_lazy"].groupby("H"):
        th = negative_arc_probability(int(H)); mu = grp.neg_fraction.mean()
        se = grp.neg_fraction.std(ddof=1) / math.sqrt(len(grp)) if len(grp) > 1 else 0
        p5.append({"H": int(H), "measured": float(mu), "theory": th, "se": float(se),
                   "ok": bool(abs(mu - th) <= max(3 * se, 1e-12))})
    S["P5"] = {"rows": p5, "ok": all(r["ok"] for r in p5)}
    bfw = ss[ss.algorithm == "bellman_ford_fifo"].sort_values("H")
    S["sweep_fifo_scans"] = {int(h): float(v) for h, v in zip(bfw.H, bfw.scans_median)}
    bfe = ss[ss.algorithm == "bellman_ford_early"].sort_values("H")
    S["sweep_early_passes"] = {int(h): float(v) for h, v in zip(bfe.H, bfe.passes_median)}

    # ------------------------------------------------------------ negative cycles (P3)
    ncs = nc.groupby(["exponent", "algorithm"]).agg(instances=("detected", "size"), detected=("detected", "sum"),
                                                    oracle=("oracle_detects", "sum"),
                                                    t_median_ms=("time_ns", lambda x: np.median(x) / 1e6)).reset_index()
    ncs.to_csv(A / "negcycle_summary.csv", index=False)
    bfc = ncs[ncs.algorithm.str.startswith("bellman")]
    S["P3"] = {"bf_instances": int(bfc.instances.sum()), "bf_detected": int(bfc.detected.sum()),
               "dijkstra_detected": int(ncs[ncs.algorithm == "dijkstra_lazy"].detected.sum()),
               "oracle_all": bool((nc.oracle_detects == 1).all()),
               "fifo_vs_clrs_time": {int(e): {a: float(ncs[(ncs.exponent == e) & (ncs.algorithm == a)].t_median_ms.iloc[0])
                                               for a in set(ncs[ncs.exponent == e].algorithm)} for e in sorted(ncs.exponent.unique())}}
    S["P3"]["ok"] = S["P3"]["bf_instances"] == S["P3"]["bf_detected"] and S["P3"]["dijkstra_detected"] == 0

    # ------------------------------------------------------------ exact counts (P6, P7)
    bfc_rows = t[t.algorithm == "bellman_ford"]
    p6a = bool(((bfc_rows.checks == (bfc_rows.n - 1) * bfc_rows.m)).all())
    ch = t[t.family == "chain"]
    p7_fail = []
    for _, r in ch.iterrows():
        exp = chain_counts(int(r.n)).get(r.algorithm)
        if exp:
            for k, v in exp.items():
                if int(r[k]) != v:
                    p7_fail.append((r.algorithm, int(r.n), k, int(r[k]), v))
    S["P7"] = {"rows_checked": int(ch.algorithm.isin(["bellman_ford", "bellman_ford_early", "bellman_ford_fifo", "dijkstra_lazy"]).sum()),
               "failures": p7_fail[:10], "ok": len(p7_fail) == 0}

    ex, sx = extra_checks(raw, t, sw, args.extra_max_exp, A)
    S["P6"] = {"bf_clrs_rows": int(len(bfc_rows)), "bf_clrs_formula_ok": p6a,
               "dijkstra_scan_instances": int(ex.dijkstra_scans_ok.notna().sum()),
               "dijkstra_scan_ok": int(ex.dijkstra_scans_ok.fillna(1).astype(int).sum() == len(ex))}
    S["P6"]["ok"] = p6a and bool(S["P6"]["dijkstra_scan_ok"])
    pb = ex.dropna(subset=["pass_bound_ok"])
    hd = ex.groupby(["family", "exponent"]).agg(hop_median=("hop_depth", "median"), passes_median=("bf_early_passes", "median"),
                                               bound_median=("pass_bound", "median")).reset_index()
    hd.to_csv(A / "hop_depth_vs_passes.csv", index=False)
    S["P8"] = {"instances": int(len(pb)), "ok_count": int(pb.pass_bound_ok.sum()), "ok": bool(pb.pass_bound_ok.all()),
               "max_exp_checked": args.extra_max_exp,
               "table": [{k: (float(v) if not isinstance(v, str) else v) for k, v in r.items()} for r in hd.to_dict("records")]}
    signs = list(ex.dijkstra_min_signed_error.dropna()) if "dijkstra_min_signed_error" in ex else []
    signs = [float(x) for x in signs if x != ""]
    sw_min = float(sx.min_signed_error.min()) if len(sx) else None
    S["P2"] = {"neg_family_instances_with_error": len(signs), "neg_family_min_signed": min(signs) if signs else None,
               "sweep_instances_with_error": int(len(sx)), "sweep_min_signed": sw_min,
               "ok": (not signs or min(signs) > 0) and (sw_min is None or sw_min > 0)}

    # ------------------------------------------------------------ slopes (P9, P10)
    slopes = []
    for (fam, alg), d in t.groupby(["family", "algorithm"]):
        min_exp = 10 if fam in ("rand", "neg", "grid") else 8
        r = slope_ci(d, min_exp)
        if r:
            slopes.append({"family": fam, "algorithm": alg, "slope": r[0], "lo": r[1], "hi": r[2], "exponents": r[3]})
    sl = pd.DataFrame(slopes); sl.to_csv(A / "loglog_slopes.csv", index=False)

    def slp(fam, alg):
        r = sl[(sl.family == fam) & (sl.algorithm == alg)]
        return None if r.empty else (float(r.slope.iloc[0]), float(r.lo.iloc[0]), float(r.hi.iloc[0]), list(r.exponents.iloc[0]))
    S["slopes"] = {f"{f}:{a}": slp(f, a) for f in t.family.unique() for a in ALGS if slp(f, a)}

    def inside(s, lo, hi):
        return s is not None and lo <= s[1] and s[2] <= hi
    p9 = {}
    for fam in ("rand", "grid", "neg"):
        for a in ("dijkstra_lazy", "dijkstra_indexed"):
            p9[f"{fam}:{a}"] = inside(slp(fam, a), 1.0, 1.25)
    for fam in ("rand", "grid", "neg", "chain"):
        for a in ("bellman_ford", "dijkstra_array"):
            s = slp(fam, a)
            if s:
                p9[f"{fam}:{a}"] = inside(s, 1.85, 2.15)
    S["P9"] = {"checks": p9, "ok": all(p9.values())}
    S["P10"] = {"grid": slp("grid", "bellman_ford_early"), "rand": slp("rand", "bellman_ford_early"),
                "grid_ok": inside(slp("grid", "bellman_ford_early"), 1.3, 1.7),
                "rand_ok": inside(slp("rand", "bellman_ford_early"), 1.0, 1.3)}
    S["P10"]["ok"] = S["P10"]["grid_ok"] and S["P10"]["rand_ok"]

    # ------------------------------------------------------------ ranking (P11), heaps (P12)
    p11 = []
    for fam in ("rand", "grid"):
        for e in sorted(t[(t.family == fam) & (t.exponent >= 10)].exponent.unique()):
            L = tm(fam, "dijkstra_lazy", e)
            for b in ("bellman_ford", "bellman_ford_early", "bellman_ford_fifo"):
                B = tm(fam, b, e)
                if B is None or L is None:
                    continue
                p11.append({"family": fam, "exponent": int(e), "rival": b, "lazy_ms": float(L.t_median_ms), "rival_ms": float(B.t_median_ms),
                            "ratio": float(B.t_median_ms / L.t_median_ms), "lazy_faster": bool(L.t_median_ms < B.t_median_ms),
                            "no_overlap": bool(L.t_q3_ms < B.t_q1_ms)})
    p11d = pd.DataFrame(p11); p11d.to_csv(A / "ranking_lazy_vs_bf.csv", index=False)
    S["P11"] = {"comparisons": int(len(p11d)), "lazy_faster": int(p11d.lazy_faster.sum()), "no_overlap": int(p11d.no_overlap.sum()),
                "fifo_rows": p11d[p11d.rival == "bellman_ford_fifo"].to_dict("records"),
                "ok": bool(p11d.no_overlap.all())}
    p12 = []
    for fam in sorted(t.family.unique()):
        for e in sorted(t[t.family == fam].exponent.unique()):
            L, D = tm(fam, "dijkstra_lazy", e), tm(fam, "dijkstra_indexed", e)
            if L is not None and D is not None:
                ml = msum[(msum.family == fam) & (msum.exponent == e) & (msum.algorithm == "dijkstra_lazy")]
                md = msum[(msum.family == fam) & (msum.exponent == e) & (msum.algorithm == "dijkstra_indexed")]
                p12.append({"family": fam, "exponent": int(e), "dk_over_lazy_time": float(D.t_median_ms / L.t_median_ms),
                            "lazy_mem": float(ml.peak_median_bytes.iloc[0]) if len(ml) else None,
                            "dk_mem": float(md.peak_median_bytes.iloc[0]) if len(md) else None,
                            "pushes_over_n": float(L.pushes_median / (2 ** e))})
    p12d = pd.DataFrame(p12); p12d.to_csv(A / "heaps_lazy_vs_indexed.csv", index=False)
    S["P12"] = {"rows": p12d.to_dict("records"),
                "dk_slower_everywhere": bool((p12d.dk_over_lazy_time > 1).all()),
                "lazy_more_memory_ge12": bool(all((r["lazy_mem"] or 0) > (r["dk_mem"] or 0) for r in p12 if r["exponent"] >= 12 and r["family"] in ("rand", "grid", "neg"))),
                "dense": [{"exponent": int(e), "arr_ms": float(tm("dense", "dijkstra_array", e).t_median_ms),
                           "lazy_ms": float(tm("dense", "dijkstra_lazy", e).t_median_ms),
                           "dk_ms": float(tm("dense", "dijkstra_indexed", e).t_median_ms)}
                          for e in sorted(t[t.family == "dense"].exponent.unique())
                          if tm("dense", "dijkstra_array", e) is not None and tm("dense", "dijkstra_lazy", e) is not None]}

    # ------------------------------------------------------------ ablation
    abr = {}
    for a, grp in ab.groupby("algorithm"):
        c = grp[grp.variant == "counted"].time_ns.to_numpy(float); p = grp[grp.variant == "plain"].time_ns.to_numpy(float)
        reps = [np.median(RNG.choice(c, len(c))) / np.median(RNG.choice(p, len(p))) for _ in range(2000)]
        abr[a] = {"overhead": float(np.median(c) / np.median(p) - 1), "lo": float(np.percentile(reps, 2.5) - 1),
                  "hi": float(np.percentile(reps, 97.5) - 1), "trials": int(len(c))}
    S["ablation"] = abr
    S["caps"] = caps.to_dict("records")
    S["feasible_max_exp"] = {f"{f}:{a}": int(t[(t.family == f) & (t.algorithm == a)].exponent.max()) for f in t.family.unique()
                             for a in ALGS if len(t[(t.family == f) & (t.algorithm == a)])}
    S["counts"] = {"time_runs": int(len(t)), "memory_runs": int(len(m)), "sweep_runs": int(len(sw)),
                   "negcycle_runs": int(len(nc)), "ablation_runs": int(len(ab)),
                   "graphs_time": int(len(t[["family", "exponent", "trial"]].drop_duplicates()))}
    # medians at the largest common sizes for quick reference
    S["medians"] = {f"{r.family}:{r.algorithm}:{int(r.exponent)}": float(r.t_median_ms) for r in summ.itertuples()}
    S["mem_medians"] = {f"{r.family}:{r.algorithm}:{int(r.exponent)}": float(r.peak_median_bytes) for r in msum.itertuples()}
    S["passes"] = {f"{r.family}:{int(r.exponent)}": float(r.passes_median) for r in summ[summ.algorithm == "bellman_ford_early"].itertuples()}
    json.dump(S, open(A / "summary.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))

    # ------------------------------------------------------------ figures
    def time_fig(fam, fname, title):
        fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=200)
        for a in ALGS:
            d = summ[(summ.family == fam) & (summ.algorithm == a)].sort_values("n")
            if d.empty:
                continue
            ax.errorbar(d.n, d.t_median_ms, yerr=[d.t_median_ms - d.t_q1_ms, d.t_q3_ms - d.t_median_ms], marker=MARK[a],
                        color=COL[a], label=SHORT[a], capsize=2, lw=1.4, ms=4)
        ax.set_xscale("log", base=2); ax.set_yscale("log")
        ax.set_xlabel("Number of vertices n (log scale)"); ax.set_ylabel("Median time per run (ms, log scale)")
        ax.set_title(title, fontsize=10); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8, ncol=2)
        fig.tight_layout(); fig.savefig(F / fname); plt.close(fig)

    time_fig("rand", "R1_time_rand.png", "R1. Running time on random sparse graphs (m = 4n); bars = IQR")
    time_fig("grid", "R2_time_grid.png", "R2. Running time on grid graphs; bars = IQR")
    time_fig("dense", "R3_time_dense.png", "R3. Running time on dense graphs G(n, 0.25); bars = IQR")
    time_fig("neg", "R4_time_neg.png", "R4. Running time with negative arcs (H = 100); Dijkstra answers often wrong")
    time_fig("chain", "R5_time_chain.png", "R5. Running time on the reverse-ordered chain (adversarial for pass-based BF)")

    fig, ax1 = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    for a, mk, c in (("dijkstra_lazy", "o", "#1F3864"), ("dijkstra_indexed", "s", "#2A9D8F")):
        d = ss[ss.algorithm == a].sort_values("H")
        ax1.plot([max(h, 0.5) for h in d.H], d.instance_error_rate * 100, marker=mk, color=c, label=f"{SHORT[a]}: instances with ≥1 wrong distance")
    d = ss[ss.algorithm == "dijkstra_lazy"].sort_values("H")
    ax1.plot([max(h, 0.5) for h in d.H], d.wrong_frac_mean * 100, marker="x", ls="--", color="#E76F51", label="D-LAZY: mean % of reachable vertices wrong")
    ax1.plot([max(h, 0.5) for h in d.H], d.neg_share * 100, marker=".", ls=":", color="grey", label="% of arcs negative (measured)")
    ax1.set_xscale("log"); ax1.set_xlabel("Potential range H (log scale; H = 0 plotted at 0.5)"); ax1.set_ylabel("Percent")
    ax1.set_title(f"R6. Dijkstra outside its precondition (n = {int(sw.n.iloc[0])}, {int(ss.trials.iloc[0])} graphs per H)", fontsize=10)
    ax1.grid(alpha=0.3); ax1.legend(fontsize=7.5)
    fig.tight_layout(); fig.savefig(F / "R6_sweep_errors.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    for fam, mk, c in (("rand", "o", "#1F3864"), ("grid", "s", "#E76F51"), ("neg", "^", "#2A9D8F"), ("dense", "D", "#8AB17D")):
        d = summ[(summ.family == fam) & (summ.algorithm == "bellman_ford_early")].sort_values("n")
        ax.plot(d.n, d.passes_median, marker=mk, color=c, label=f"BF-EARLY passes, {fam}")
        h = hd[hd.family == fam].sort_values("exponent")
        if len(h):
            ax.plot(2.0 ** h.exponent, h.hop_median + 1, ls=":", color=c, label=f"bound h + 1, {fam}")
    nn = np.array(sorted(summ[summ.family == "grid"].n.unique()), float)
    ax.plot(nn, 2 * (np.sqrt(nn) - 1), color="grey", lw=0.8, ls="--", label="2(√n − 1): grid corner distance in hops")
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_xlabel("n (log scale)"); ax.set_ylabel("Passes (median, log scale)")
    ax.set_title("R7. Bellman–Ford passes versus the hop-depth bound", fontsize=10); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(F / "R7_passes.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
    for a in ALGS:
        d = msum[(msum.family == "rand") & (msum.algorithm == a)].sort_values("n")
        if len(d):
            ax.plot(d.n, d.bytes_per_vertex, marker=MARK[a], color=COL[a], label=SHORT[a])
    ax.set_xscale("log", base=2); ax.set_xlabel("n (log scale)"); ax.set_ylabel("Peak traced bytes per vertex (median)")
    ax.set_title("R8. Peak working memory on random sparse graphs (tracemalloc)", fontsize=10); ax.grid(alpha=0.3); ax.legend(fontsize=8, ncol=2)
    fig.tight_layout(); fig.savefig(F / "R8_memory_rand.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=200)
    d = summ[(summ.family == "rand")]
    for a in ("dijkstra_lazy", "dijkstra_indexed", "bellman_ford_early", "bellman_ford_fifo"):
        x = d[d.algorithm == a].sort_values("n")
        ax.plot(x.n, x.t_median_ms * 1e6 / (x.n * np.log2(x.n)), marker=MARK[a], color=COL[a], label=SHORT[a])
    ax.set_xscale("log", base=2); ax.set_xlabel("n (log scale)"); ax.set_ylabel("Time / (n lg n)  (ns)")
    ax.set_title("R9. Normalised time on random sparse graphs: flat = n lg n growth", fontsize=10); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(F / "R9_normalised_rand.png"); plt.close(fig)
    print("analysis written to", A)


if __name__ == "__main__":
    main()
