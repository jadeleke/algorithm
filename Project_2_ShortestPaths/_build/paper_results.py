# Sections 8-10 and the abstract of the Project 2 paper. Executed inside make_paper.py (shares its namespace).
from docgen import add_runs

P1_, P2_, P3_, P4_, P5_, P6_, P7_, P8_, P9_, P10_, P11_, P12_ = (S[f"P{i}"] for i in range(1, 13))
P12_["ok"] = bool(P12_["dk_slower_everywhere"] and P12_["lazy_more_memory_ge12"])
NEG = S["neg_family_dijkstra"]
fk = lambda d: {int(k): v for k, v in d.items()}
ERR = fk(P4_["error_rate_by_H"]); WF = fk(P4_["wrong_frac_by_H"])
FMAX = {k: v for k, v in S["feasible_max_exp"].items()}
VERD = {}
kib = lambda b: f"{b / 1024:,.0f} KiB" if b < 2 ** 20 else f"{b / 2 ** 20:,.1f} MiB"


def med(fam, a, e):
    r = tm(fam, a, e)
    return None if r is None else float(r.t_median_ms)


def memv(fam, a, e):
    r = MSUM[(MSUM.family == fam) & (MSUM.algorithm == a) & (MSUM.exponent == e)]
    return None if r.empty else float(r.peak_median_bytes.iloc[0])


H("8. Results")
H("8.1 Correctness and negative cycles", 2)
P(f"On graphs without negative arcs all six algorithms matched the oracle on all {P1_['nonneg_runs']:,} timed runs" +
  ("" if P1_["nonneg_runs"] == P1_["nonneg_correct"] else f" except {P1_['nonneg_runs'] - P1_['nonneg_correct']}") +
  f". On graphs with negative arcs the three Bellman–Ford variants matched on {P1_['neg_bf_correct']:,} of {P1_['neg_bf_runs']:,} E1 runs and {P1_['sweep_bf_correct']:,} of {P1_['sweep_bf_runs']:,} sweep runs, and no algorithm ever reported a negative cycle where there was none. P1 is **{verdict(P1_['ok']).lower()}**.")
VERD["P1"] = (P1_["ok"], f"{P1_['nonneg_correct']:,}/{P1_['nonneg_runs']:,} non-negative; {P1_['neg_bf_correct'] + P1_['sweep_bf_correct']:,}/{P1_['neg_bf_runs'] + P1_['sweep_bf_runs']:,} BF on negative")
P(f"On the {len(CFG['negcyc_exps']) * CFG['negcyc_trials']:,} graphs with a planted negative cycle (E3) the Bellman–Ford variants detected {P3_['bf_detected']:,} of {P3_['bf_instances']:,} cycle instances and Dijkstra detected {P3_['dijkstra_detected']}; the oracle confirmed every cycle. P3 is **{verdict(P3_['ok']).lower()}**. " +
  "BF-FIFO found the cycle much sooner than BF-CLRS, which must finish all *n* − 1 passes before its final check: " +
  "; ".join(f"*n* = 2^{{{e}}}: " + ", ".join(f"{SHORT.get(a, a)} {ms(v)}" for a, v in sorted(d.items()) if a in ("bellman_ford", "bellman_ford_fifo")) for e, d in P3_["fifo_vs_clrs_time"].items()) + ".")
VERD["P3"] = (P3_["ok"], f"BF {P3_['bf_detected']:,}/{P3_['bf_instances']:,}; Dijkstra {P3_['dijkstra_detected']}")

H("8.2 Dijkstra with negative arcs", 2)
P(f"On the `neg` family, where about {100 * NEG['neg_share_mean']:.1f}% of arcs are negative (theory {100 * NEG['neg_share_theory']:.2f}%), the Dijkstra realisations returned at least one wrong label on {NEG['wrong_instances']:,} of {NEG['instances']:,} runs. When wrong, the median share of wrong vertices was {100 * NEG['wrong_vertex_frac_median']:.1f}% (maximum {100 * NEG['wrong_vertex_frac_max']:.1f}%). " +
  (f"Every one of the wrong labels examined was an overestimate: the smallest signed error (reported minus true) was {P2_['neg_family_min_signed']:g} on the `neg` family and {P2_['sweep_min_signed']:g} in the sweep, across {P2_['neg_family_instances_with_error'] + P2_['sweep_instances_with_error']:,} graphs with errors. " if P2_["ok"] and P2_["neg_family_min_signed"] is not None else
   f"The signed errors had minimum {P2_['neg_family_min_signed']} (neg) and {P2_['sweep_min_signed']} (sweep). ") +
  f"P2 is **{verdict(P2_['ok']).lower()}**, as Corollary 7 requires.")
VERD["P2"] = (P2_["ok"], f"min signed error {P2_['neg_family_min_signed']:g} / {P2_['sweep_min_signed']:g}" if P2_["neg_family_min_signed"] is not None and P2_["sweep_min_signed"] is not None else "no errors observed")
fig("R6_sweep_errors.png", f"Figure 2. Sweep (n = 2^{CFG['sweep_exp']}, {CFG['sweep_trials']} graphs per H): share of negative arcs (measured and exact) and share of graphs on which D-LAZY returned a wrong label.", 15.0)
hs = sorted(ERR)
table(doc, ["H"] + [str(h) for h in hs],
      [["Negative arcs (exact)"] + [pct(r["theory"]) for r in sorted(P5_["rows"], key=lambda r: r["H"])],
       ["Negative arcs (measured)"] + [pct(r["measured"]) for r in sorted(P5_["rows"], key=lambda r: r["H"])],
       ["Graphs with a wrong label"] + [pct(ERR[h]) for h in hs],
       ["Wrong vertices (mean)"] + [pct(WF[h]) for h in hs]],
      [3.6] + [12.4 / len(hs)] * len(hs), size=7)
caption("Table 3. Sweep: the share of negative arcs and Dijkstra’s errors as the potential range H grows.")
first = min((h for h in hs if ERR[h] > 0), default=None)
P(f"The dose–response is steep (Figure 2, Table 3). With *H* ≤ 1 no arc can be negative and Dijkstra was always right. " +
  (f"Errors appeared from *H* = {first} ({pct(ERR[first])} of graphs) " if first is not None else "") +
  f"and reached {pct(ERR[100])} of graphs at *H* = 100 and {pct(ERR[max(hs)])} at *H* = {max(hs)}. " +
  f"P4 is **{verdict(P4_['ok']).lower()}**" + ("." if P4_["ok"] else ": " + ("errors occurred at H ≤ 1" if not P4_["zero_at_H_le_1"] else
      "the error rate rose steeply and then saturated, so by the strict criterion it failed to rise monotonically up to H = 100 (" + ", ".join(f"*H* = {h}: {pct(ERR[h])}" for h in hs if 20 <= h <= 100) +
      "). The dips are within the sampling error of 100 graphs; the prediction did not anticipate saturation below H = 100") + ".") +
  f" The measured share of negative arcs agreed with the exact probability within three standard errors at " + f"{sum(r['ok'] for r in P5_['rows'])} of {len(P5_['rows'])} values of *H*, so P5 is **{verdict(P5_['ok']).lower()}**.")
VERD["P4"] = (P4_["ok"], f"0 at H ≤ 1; {pct(ERR[100])} at H = 100")
VERD["P5"] = (P5_["ok"], f"{sum(r['ok'] for r in P5_['rows'])}/{len(P5_['rows'])} within 3 SE")
fs_ = list(S["sweep_fifo_scans"].values()); ep_ = list(S["sweep_early_passes"].values())
bfw_ = SW[SW.algorithm == "bellman_ford_fifo"].sort_values("H")
P(f"Negative arcs did not make Bellman–Ford do more work. Across the sweep, median BF-FIFO arc scans stayed between {min(fs_):,.0f} and {max(fs_):,.0f} and BF-EARLY needed {min(ep_):.0f} to {max(ep_):.0f} passes, because the potentials change arc weights but not the number of arcs on shortest paths. Its median time still rose by {100 * (bfw_.t_median_ms.iloc[-1] / bfw_.t_median_ms.iloc[0] - 1):.0f}% from *H* = {int(bfw_.H.iloc[0])} to *H* = {int(bfw_.H.iloc[-1])}; a plausible, untested explanation is that larger and negative labels fall outside CPython’s cache of small integers, so each new label allocates an integer object.")

H("8.3 Exact operation counts", 2)
P(f"BF-CLRS made exactly (*n* − 1)*m* arc checks in all {P6_['bf_clrs_rows']:,} runs, and Dijkstra’s arc scans equalled the sum of out-degrees of reachable vertices on {P6_['dijkstra_scan_instances']:,} non-negative graphs regenerated for the check" +
  f"; P6 is **{verdict(P6_['ok']).lower()}**. On the reverse chain every count of Section 6 held exactly for BF-CLRS, BF-EARLY, BF-FIFO and D-LAZY ({P7_['rows_checked']:,} runs), so P7 is **{verdict(P7_['ok']).lower()}**. The pass bound of Lemma 4 held on {P8_['ok_count']:,} of {P8_['instances']:,} graphs whose hop depth was computed from the oracle’s shortest-path tree (all families up to *n* = 2^{{{P8_['max_exp_checked']}}}); P8 is **{verdict(P8_['ok']).lower()}**.")
VERD["P6"] = (P6_["ok"], f"{P6_['bf_clrs_rows']:,} BF-CLRS runs exact")
VERD["P7"] = (P7_["ok"], f"{P7_['rows_checked']:,} chain runs exact")
VERD["P8"] = (P8_["ok"], f"{P8_['ok_count']:,}/{P8_['instances']:,} within bound")
hdt = HD[HD.family.isin(["rand", "grid"])].sort_values(["family", "exponent"])
table(doc, ["Family", "n", "Hop depth h (median)", "BF-EARLY passes (median)", "Bound h + 1 (median)"],
      [[r.family, f"{2 ** int(r.exponent):,}", f"{r.hop_median:.0f}", f"{r.passes_median:.0f}", f"{r.bound_median:.0f}"] for r in hdt.itertuples()],
      [2.0, 2.4, 3.8, 3.8, 3.8], size=8.5)
caption("Table 4. Hop depth and BF-EARLY passes. Passes track h, not n.")
fig("R7_passes.png", "Figure 3. BF-EARLY passes against n by family: almost flat on random graphs, growing like √n on grids and like n on the reverse chain.", 14.5)
rr = hdt[hdt.family == "rand"].iloc[-1]; gg = hdt[hdt.family == "grid"].iloc[-1]
P(f"Table 4 and Figure 3 make the hop-depth argument concrete. On random sparse graphs the hop depth grew roughly logarithmically, and at *n* = {2 ** int(rr.exponent):,} BF-EARLY needed a median of {rr.passes_median:.0f} passes against *n* − 1 = {2 ** int(rr.exponent) - 1:,} for BF-CLRS. On grids the hop depth grew like √*n* ({gg.hop_median:.0f} at *n* = {2 ** int(gg.exponent):,}), and on the reverse chain it is *n* − 1 by construction. Passes were typically well below *h* + 1, because a shuffled arc order often carries a label several hops forward within one pass. This is the main reason the practical Bellman–Ford variants are far faster than their worst-case bound.")

H("8.4 Running time", 2)
fig("R1_time_rand.png", "Figure 4. Median time on random sparse graphs (m = 4n; bars: IQR). BF-CLRS and D-ARR stop where the five-second cap applied.")
sizes = sorted(SUMM[SUMM.family == "rand"].exponent.unique())
show = [e for e in sizes if e % 2 == 0 or e == max(sizes)]
rowsT = [[SHORT[a]] + [ms(med("rand", a, e)) if med("rand", a, e) is not None else "capped" for e in show] for a in ALGS]
table(doc, ["Algorithm"] + [f"2^{{{e}}}" for e in show], rowsT, [2.4] + [13.6 / len(show)] * len(show), size=8)
caption("Table 5. Median time per graph on rand by n. “capped”: stopped by the five-second rule.")
caps_txt = "; ".join(f"{SHORT.get(c['algorithm'], c['algorithm'])} on {c['family']} after *n* = 2^{{{int(c['last_exponent'])}}} (predicted {float(c['predicted_next_s']):.0f} s)" for c in S["caps"])
P(f"**Caps.** {len(S['caps'])} configurations stopped at the five-second rule: {caps_txt}. All other configurations reached the largest size of their family.")
e10 = [r for r in P11_["fifo_rows"]]
P(f"**Ranking (P11).** D-LAZY had a lower median than every Bellman–Ford variant in {P11_['lazy_faster']} of {P11_['comparisons']} comparisons on rand and grid at *n* ≥ 2^{{10}}, and the IQRs did not overlap in {P11_['no_overlap']}. " +
  ("P11 is **supported**: the textbook statement that a good Dijkstra beats Bellman–Ford (Cormen et al., 2009, p. 658) held for every variant, not only the textbook one." if P11_["ok"] else
   "P11 is **not supported** in full. Against BF-CLRS the gap was enormous, but BF-FIFO came close or won in some configurations: " +
   "; ".join(f"{r['family']} 2^{{{r['exponent']}}}: BF-FIFO/D-LAZY = {r['ratio']:.2f}" for r in e10[:6]) + ". On these graphs BF-FIFO scans few arcs more than once, and its inner loop is a plain deque, while D-LAZY pays for tuple allocation and heap operations."))
VERD["P11"] = (P11_["ok"], f"{P11_['no_overlap']}/{P11_['comparisons']} non-overlapping")
for fam_, fn, cap_ in (("grid", "R2_time_grid.png", "Figure 5. Median time on grids (large hop depth)."),
                       ("neg", "R4_time_neg.png", "Figure 6. Median time on graphs with negative arcs (Dijkstra’s times shown although its answers may be wrong).")):
    fig(fn, cap_, 14.5)
fig("R3_time_dense.png", "Figure 7. Median time on dense graphs G(n, 0.25).", 14.5)
dense = P12_["dense"]
if dense:
    last = dense[-1]
    P(f"**Dense graphs.** At *n* = 2^{{{last['exponent']}}} D-ARR took {ms(last['arr_ms'])}, D-LAZY {ms(last['lazy_ms'])} and D-DK {ms(last['dk_ms'])}. " +
      ("The RAM model’s preference for the array on dense graphs was borne out: Θ(*n*^{2}) with a trivial inner loop beat Θ(*m* lg *n*) heap work." if last["arr_ms"] < min(last["lazy_ms"], last["dk_ms"]) else
       "The RAM model favours the array here, but in CPython it lost: its EXTRACT-MIN is a Python loop over *n* entries, whereas D-LAZY’s heap operations run in C and most of the *m* relaxations fail cheaply."))
fig("R5_time_chain.png", "Figure 8. Median time on the reverse chain, the adversarial case for pass-based Bellman–Ford.", 14.5)
dkr = P12_["rows"]; dk_fast = [r for r in dkr if r["dk_over_lazy_time"] <= 1]
big = [r for r in dkr if r["exponent"] >= 12 and r["family"] in ("rand", "grid", "neg") and r["lazy_mem"] and r["dk_mem"]]
lazy_more = sum(r["lazy_mem"] > r["dk_mem"] for r in big)
P(f"**Heaps (P12).** D-DK took {min(r['dk_over_lazy_time'] for r in dkr):.2f} to {max(r['dk_over_lazy_time'] for r in dkr):.2f} times as long as D-LAZY. It was slower in {len(dkr) - len(dk_fast)} of {len(dkr)} configurations" +
  (f"; the exceptions were " + ", ".join(f"{r['family']} 2^{{{r['exponent']}}}" for r in dk_fast) + ", where most relaxations fail and both heaps see few operations." if dk_fast else ".") +
  " The textbook DECREASE-KEY heap does fewer heap operations, but each runs in Python, while `heapq` runs in C. " +
  f"The memory part of the prediction was wrong: D-LAZY used more peak memory than D-DK in only {lazy_more} of {len(big)} sparse configurations at *n* ≥ 2^{{12}}. On sparse graphs few stale entries accumulate, whereas D-DK’s heap, position index and key arrays are allocated for all *n* vertices up front. P12 is **{verdict(P12_['ok']).lower()}**.")
VERD["P12"] = (P12_["ok"], f"D-DK/D-LAZY {min(r['dk_over_lazy_time'] for r in P12_['rows']):.2f}–{max(r['dk_over_lazy_time'] for r in P12_['rows']):.2f}")

H("8.5 Growth rates and memory", 2)
rowsS = [[SHORT[a], slope("rand", a), slope("grid", a), slope("neg", a), slope("chain", a)] for a in ALGS]
table(doc, ["Algorithm", "rand", "grid", "neg", "chain"], rowsS, [2.4, 3.4, 3.4, 3.4, 3.4], size=8)
caption("Table 6. Log–log time slopes (95% bootstrap interval) over n ≥ 2^{10} (chain: n ≥ 2^8). n/a: fewer than three sizes before the cap.")
p9fail = [k for k, v in P9_["checks"].items() if not v]
P(f"P9 checked {len(P9_['checks'])} slopes with at least three sizes. " + ("All lay inside their predicted ranges, so P9 is **supported**." if P9_["ok"] else
  f"{len(p9fail)} did not ({', '.join(p9fail)}), so P9 is **not supported** in full.") +
  " BF-CLRS on rand and neg was capped after two sizes at *n* ≥ 2^{10}, so its slope there could not be estimated; on the chain and grid it was. " +
  (f"BF-EARLY’s slope was {P10_['grid'][0]:.2f} on grids and {P10_['rand'][0]:.2f} on random graphs; " if P10_["grid"] and P10_["rand"] else "") +
  f"P10 is **{verdict(P10_['ok']).lower()}**.")
VERD["P9"] = (P9_["ok"], "all in range" if P9_["ok"] else f"{len(p9fail)} of {len(P9_['checks'])} outside")
VERD["P10"] = (P10_["ok"], (f"grid {P10_['grid'][0]:.2f}, rand {P10_['rand'][0]:.2f}" if P10_["grid"] and P10_["rand"] else "slope not estimable"))
fig("R9_normalised_rand.png", "Figure 9. Time divided by n log₂ n on rand: flat lines indicate n log n growth.", 14.5)
fig("R8_memory_rand.png", "Figure 10. Peak traced memory on rand (tracemalloc, separate runs).", 14.5)
em = int(MSUM[(MSUM.family == "rand") & (MSUM.algorithm == "dijkstra_lazy")].exponent.max())
mv = {a: memv("rand", a, em) for a in ALGS}
P(f"Memory grew linearly for every algorithm. At *n* = 2^{{{em}}} the medians were " + ", ".join(f"{SHORT[a]} {kib(v)}" for a, v in mv.items() if v) + ".")

H("8.6 Counter overhead (ablation)", 2)
ab = S["ablation"]
P("Uncounted copies of D-LAZY and BF-EARLY were timed against the instrumented versions on the same graphs: " +
  "; ".join(f"{SHORT.get(a, a)} overhead {100 * v['overhead']:.1f}% (95% CI {100 * v['lo']:.1f} to {100 * v['hi']:.1f}%, {v['trials']} graphs)" for a, v in ab.items()) +
  ". The counters therefore slow D-LAZY more than BF-EARLY, so the timed comparisons slightly favour Bellman–Ford. Correcting D-LAZY by its overhead would not change the two configurations where BF-FIFO was faster (ratios 0.83–0.85, a gap larger than 10%), and it would only widen Dijkstra’s lead elsewhere. BF-FIFO’s own counter overhead was not measured; it adds one increment per scanned vertex and one per successful relaxation, so its overhead is likely between the two measured values.")

H("8.7 Summary of predictions", 2)
TXT = {"P1": "All correct on non-negative graphs; BF correct on negative graphs", "P2": "Dijkstra’s errors are overestimates",
       "P3": "BF detects every negative cycle; Dijkstra none", "P4": "Dijkstra error rate 0 at H ≤ 1, rising to H = 100",
       "P5": "Negative-arc share equals exact probability", "P6": "(n − 1)m checks; Dijkstra scans = reachable out-degree",
       "P7": "Exact chain counts", "P8": "BF-EARLY passes ≤ min(n − 1, h + 1)", "P9": "Sparse slopes: heap Dijkstra 1–1.25, BF-CLRS/D-ARR ≈ 2",
       "P10": "BF-EARLY slope: grid 1.3–1.7, rand 1.0–1.3", "P11": "D-LAZY faster than every BF variant (n ≥ 2^10)",
       "P12": "D-DK slower than D-LAZY; D-LAZY more memory at n ≥ 2^12"}
table(doc, ["#", "Prediction", "Evidence", "Verdict"], [[k, TXT[k], VERD[k][1], verdict(VERD[k][0])] for k in TXT], [1.0, 6.4, 6.2, 2.4], size=8.5)
nsup = sum(v[0] for v in VERD.values())
caption(f"Table 7. Predictions fixed before the confirmatory run and their outcomes: {nsup} of 12 supported.")
json.dump({k: {"ok": bool(v[0]), "evidence": v[1], "text": TXT[k]} for k, v in VERD.items()}, open(A / "verdicts.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ============================================================== 9 discussion
H("9. Discussion")
P("**Correctness boundaries.** The results draw the boundary between the algorithms exactly where the proofs put it. Dijkstra was always right without negative arcs and frequently wrong with them, while every Bellman–Ford variant was always right and always detected negative cycles. Two results sharpen the textbook picture. First, Dijkstra’s errors were never underestimates (Corollary 7): it reports real but non-shortest routes, which matters in applications where an overestimate is safe and an underestimate is not. Second, the sweep shows that the risk is not proportional to the share of negative arcs: once a few per cent of arcs are negative, most graphs produce at least one wrong label, so there is no “slightly negative” regime in which Dijkstra is safe.")
P(f"**Theory versus measured time.** Exact counts held everywhere, and growth rates mostly followed the bounds. The ranking, however, depended on more than the bounds. BF-CLRS really is Θ(*nm*) and was the slowest by orders of magnitude, which is why it hit the cap at modest sizes. The practical variants are bounded by hop depth, not *n*: on random sparse graphs the number of passes grew only from about 7 to 13 over a 64-fold increase in *n*. Their time nevertheless grew faster than passes × *m* (slopes near 1.3–1.5 on random graphs and 2.0 for BF-EARLY on grids, above the predicted ranges), so the cost per arc check rose with *n*. A likely explanation, not tested here, is the memory hierarchy: the shuffled arc list makes label reads jump randomly through memory, and once the lists exceed the processor caches each access costs more. The RAM model has no notion of this, so P10 failed although the pass counts behaved as Lemma 4 predicts. The textbook’s comparison “with a good implementation” (Cormen et al., 2009, p. 658) is therefore true against the algorithm in the book, but the margin against a queue-based Bellman–Ford in Python is much smaller than *nm* versus *m* lg *n* suggests, in line with Cherkassky et al.’s (1996) observation that performance depends strongly on the graph family.")
P("**Language effects.** Two results are about CPython rather than algorithms. The textbook indexed heap with DECREASE-KEY lost to `heapq` with lazy deletion on every sparse family, because `heapq` runs in C; in a compiled language the comparison could come out differently. And the array-based Dijkstra’s Θ(*n*^{2}) loop runs in Python, which shapes the dense-graph comparison. A Python programmer should use `heapq` with lazy deletion and keep a settled set.")
P("**Threats to validity.** *Internal:* timing noise on a desktop operating system is reduced by medians, shuffled order, warm-up and a disabled garbage collector but not removed; counters add the overhead measured in Section 8.6. *Construct:* integer weights in a narrow range and synthetic families; road networks have small hop depth per area but large diameters, and other potentials would create negative arcs differently. *External:* one machine and one CPython version; sizes up to 2^{16} vertices. *Conclusion:* the cap truncates the slowest curves, so their slopes rest on fewer sizes; this is reported per configuration.")

H("10. Conclusion and Future Work")
P(f"This study compared six single-source shortest-path implementations, three of Dijkstra’s algorithm and three of Bellman–Ford, with proofs, exact operation counts and twelve predictions fixed before the experiment; {nsup} of the twelve were supported. Correctness followed the theory exactly: Dijkstra was correct on every non-negative graph and wrong on most graphs with even a few per cent of negative arcs, always by overestimating, and every Bellman–Ford variant was correct and detected every negative cycle. Exact counts, including (*n* − 1)*m* checks for the textbook Bellman–Ford and the pass bound min(*n* − 1, *h* + 1), held on every run. For speed, heap-based Dijkstra beat the textbook Bellman–Ford by orders of magnitude, but the early-stopping and queue-based variants were far closer than the worst-case bounds suggest, because hop depth, not *n*, determines their work. In Python, `heapq` with lazy deletion was the best priority queue.")
P("Future work could add road networks and other real graphs, Johnson’s reweighting as a combined method, a compiled implementation to separate algorithmic from interpreter effects, and the recent sorting-barrier results for directed graphs (Duan et al., 2025) as a theoretical comparison.")
CITED |= {"Cherkassky et al. (1996)", "Duan et al. (2025)"}

add_runs(ABS_P, f"Dijkstra’s algorithm and the Bellman–Ford algorithm solve the single-source shortest-path problem under different assumptions: Dijkstra needs non-negative weights, Bellman–Ford tolerates negative weights and detects negative cycles but has a much higher worst-case cost. This paper compares six Python implementations, Dijkstra with a lazy-deletion binary heap, an indexed DECREASE-KEY heap and an array, and Bellman–Ford in the textbook, early-stopping and queue-based forms, on correctness, exact operation counts, running time and memory. Correctness proofs and exact counts are derived from Cormen et al. (2009) and extended with own lemmas, including that Dijkstra’s errors on graphs without negative cycles are always overestimates. Twelve predictions were fixed before measuring {S['counts']['graphs_time']:,} seeded graphs from five families of up to {2 ** max(max(v) for v in CFG['families'].values()):,} vertices, a sweep over the share of negative arcs and graphs with planted negative cycles. Correctness followed the theory exactly, every exact count matched, and Dijkstra’s errors were always overestimates. Heap-based Dijkstra was fastest overall, but early-stopping and queue-based Bellman–Ford were far closer than the worst-case bounds suggest, because their work depends on the hop depth of shortest paths. {nsup} of the 12 predictions were supported; the failures concern growth rates that exceeded the RAM-model predictions as graphs grew, a saturating rather than rising error curve, the memory cost of lazy deletion and one size range where queue-based Bellman–Ford beat Dijkstra.")
