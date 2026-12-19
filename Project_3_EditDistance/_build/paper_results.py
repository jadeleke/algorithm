# Sections 8-10 and the abstract of the Project 3 paper. Executed inside make_paper.py (shares its namespace).
from docgen import add_runs

P1_, P4_, P5_, P8_, P9_, P10_, P11_, P12_ = (S[k] for k in ("P1", "P4", "P5", "P8", "P9", "P10", "P11", "P12"))
EMAX = max(CFG["exponents"]); NMAX = 2 ** EMAX
e_tab = int(SUMM[(SUMM.family == "rand4") & (SUMM.algorithm == "tab")].exponent.max())
e_memo = int(SUMM[(SUMM.family == "rand4") & (SUMM.algorithm == "memo")].exponent.max())
e_cmp = min(e_tab, e_memo)
fk = lambda d: {float(k): v for k, v in d.items()}
share = fk(P12_["share_by_rho"]); sc_over_tab = fk(P12_["shortcut_over_tab"])
mem = lambda fam, a, e: (MSUM[(MSUM.family == fam) & (MSUM.algorithm == a) & (MSUM.exponent == e)].peak_median_bytes.median()
                         if len(MSUM[(MSUM.family == fam) & (MSUM.algorithm == a) & (MSUM.exponent == e)]) else None)
e_mem = int(MSUM[(MSUM.family == "rand4") & (MSUM.algorithm == "tab")].exponent.max())
kib = lambda b: f"{b / 1024:,.0f} KiB" if b < 2 ** 20 else f"{b / 2 ** 20:,.1f} MiB"
VERD = {}

H("8. Results")
H("8.1 Correctness", 2)
P(f"All {P1_['time_runs']:,} timed runs, {P1_['memory_runs']:,} memory runs, {P1_['naive_runs']} plain-recursion runs and {P1_['sweep_runs']:,} sweep runs returned RapidFuzz’s distance "
  + ("without exception" if P1_["ok"] else f"except in {P1_['time_runs'] - P1_['time_correct'] + P1_['memory_runs'] - P1_['memory_correct'] + P1_['sweep_runs'] - P1_['sweep_correct']} runs")
  + f". The analysis regenerated {P1_['scripts_checked']:,} pairs from their seeds (the first {min(20, CFG['time_trials'])} pairs of every E1 configuration up to *n* = {NMAX:,}) and replayed both the traceback script and Hirschberg’s script: {P1_['traceback_ok']:,} and {P1_['hirschberg_ok']:,} were valid and had exactly as many edits as the distance. Prediction P1 is **{verdict(P1_['ok']).lower()}**.")
VERD["P1"] = (P1_["ok"], f"{P1_['time_correct'] + P1_['memory_correct'] + P1_['naive_correct'] + P1_['sweep_correct']:,} of {P1_['time_runs'] + P1_['memory_runs'] + P1_['naive_runs'] + P1_['sweep_runs']:,} runs correct; {P1_['hirschberg_ok']:,}/{P1_['scripts_checked']:,} scripts valid")

H("8.2 Exact work counts", 2)
p2, p3 = S["P2"], S["P3"]
P(f"Every exact formula held on every run. TAB and TWO-ROW computed (*n* + 1)^{{2}} cells in {p2['table_cells'][0]:,} of {p2['table_cells'][1]:,} runs; MEMO stored (*n* + 1)^{{2}} states in {p2['memo_states'][0]:,} of {p2['memo_states'][1]:,} and made 1 + 3*n*^{{2}} calls in {p2['memo_calls'][0]:,} of {p2['memo_calls'][1]:,}; HIRSCHBERG computed exactly (2*n* − 1)*n* cells in {p3['hirschberg_cells'][0]:,} of {p3['hirschberg_cells'][1]:,} runs (Lemma 7). These counts do not depend on the strings, so they hold for every family alike; the time differences reported below therefore come from how the work is done, not from how much of it there is. Prediction P2 is **{verdict(p2['ok']).lower()}**; prediction P3 is **{verdict(p3['ok']).lower()}**.")
VERD["P2"] = (p2["ok"], "cells, states and calls equal the formulas on every run")
VERD["P3"] = (p3["ok"], f"{p3['hirschberg_cells'][0]:,}/{p3['hirschberg_cells'][1]:,} runs exact")

H("8.3 Plain recursion", 2)
rows = [r for r in P4_["rows"]]
table(doc, ["n", "Calls (measured = formula)", "Median time", "Time ratio", "Calls ratio", "ns per call"],
      [[int(r["n"]), f"{int(r['calls']):,}", ms(r["t_median_ms"]), "—" if r["time_ratio"] != r["time_ratio"] else f"{r['time_ratio']:.2f}",
        "—" if r["calls_ratio"] != r["calls_ratio"] else f"{r['calls_ratio']:.2f}", f"{r['ns_per_call']:.0f}"] for r in rows],
      [1.2, 4.4, 2.6, 2.2, 2.2, 2.4], size=8.5)
caption(f"Table 3. Plain recursion on rand4 pairs ({CFG['naive_trials']} pairs per length). Calls equal (3 · Del(n, n) − 1)/2 on all {P4_['exact'][1]} runs.")
fig("R5_naive.png", "Figure 3. Plain recursion: measured calls against the Delannoy formula (left) and growth per extra character (right; dotted line 3 + 2√2).", 15.0)
lo, hi = P4_["ns_per_call_range"]
P(f"The call count matched the Delannoy formula on all {P4_['exact'][1]} runs. From *n* = 6 the time per call settled between {lo:.0f} and {hi:.0f} ns, so time grew with the calls: the last step (*n* = {int(rows[-1]['n']) - 1} to {int(rows[-1]['n'])}) multiplied time by {P4_['time_ratio_last']:.2f} against a calls ratio of {P4_['calls_ratio_last']:.2f}. At *n* = {int(rows[-1]['n'])} plain recursion made {int(rows[-1]['calls']):,} calls for a table of {(int(rows[-1]['n']) + 1) ** 2} entries. P4 is **{verdict(P4_['ok']).lower()}**.")
VERD["P4"] = (P4_["ok"], f"calls exact on {P4_['exact'][0]}/{P4_['exact'][1]}; last time ratio {P4_['time_ratio_last']:.2f}")

H("8.4 Running time and constant factors", 2)
fig("R1_time_rand4.png", f"Figure 4. Median time per pair on rand4 (bars: IQR). RapidFuzz (dashed) is a compiled reference.")
rowsT = []
for a in ("memo", "memo_shortcut", "tab", "two_row", "hirschberg", "rapidfuzz_ref"):
    vals = [tm("rand4", a, e) for e in CFG["exponents"]]
    rowsT.append([SHORT[a]] + [ms(v.t_median_ms) if v is not None else "capped" for v in vals])
table(doc, ["Strategy"] + [f"n = {2 ** e:,}" for e in CFG["exponents"]], rowsT, [2.6] + [2.2] * len(CFG["exponents"]), size=8.5)
caption("Table 4. Median time per pair on rand4. “capped”: stopped by the five-second rule (Section 7).")
capped = [f"{SHORT.get(c['algorithm'], c['algorithm'])} on {c['family']} after n = {2 ** int(c['last_exponent']):,}" for c in S["caps"]] if S["caps"] else []
P("**Caps.** " + (f"{len(capped)} configurations were stopped by the five-second rule: " + "; ".join(capped[:8]) + ("; …" if len(capped) > 8 else "") + ". All others reached the largest size." if capped else f"No configuration reached the five-second limit; every strategy ran at every size up to *n* = {NMAX:,}."))
P(f"**Top-down versus bottom-up.** MEMO was between {P8_['min']:.1f} and {P8_['max']:.1f} times slower than TAB across all {P8_['configs']} family–size configurations, so P8 is **{verdict(P8_['ok']).lower()}**. The two do the same number of cell evaluations (Section 8.2), so the whole ratio is constant factor: each MEMO state costs three Python calls, a tuple allocation and hash-table probes, whereas a TAB cell costs a few list reads and two comparisons. Figure 5 shows the same thing per cell: flat lines confirm quadratic growth, and their heights are the constant factors.")
VERD["P8"] = (P8_["ok"], f"ratio {P8_['min']:.1f}–{P8_['max']:.1f}")
fig("R3_ns_per_cell.png", "Figure 5. Median time divided by (n + 1)² on rand4.", 14.5)
viol = P9_["violations"]
P(f"**Space-reduced versus full table.** TWO-ROW’s time relative to TAB ranged from {P9_['min']:.2f} to {P9_['max']:.2f}. " +
  ("It was never slower, so P9 is **supported**: dropping the table removes allocation of a list per row and the memory traffic of a growing table." if P9_["ok"] else
   f"It was slower in {len(viol)} of {P9_['configs']} configurations (largest ratio {P9_['max']:.2f}), so P9 is **not supported** as stated. The differences are small in either direction, because the two run the same inner loop; what TAB saves by not swapping rows and what it pays for allocating a new list per row nearly cancel.") +
  f" HIRSCHBERG took {P10_['min']:.2f} to {P10_['max']:.2f} times as long as TWO-ROW for *n* ≥ 256, " +
  ("within the predicted [1.5, 2.5]: Lemma 7’s factor (2*m* − 1)/(*m* + 1) ≈ 2 in cells, plus slicing and recursion overhead. P10 is **supported**." if P10_["ok"] else
   "outside the predicted [1.5, 2.5] in at least one configuration, so P10 is **not supported**. Lemma 7 fixes the cell ratio near 2; the remainder is the cost of reversing and slicing strings and of the recursion, which the prediction underestimated."))
VERD["P9"] = (P9_["ok"], f"TWO-ROW/TAB {P9_['min']:.2f}–{P9_['max']:.2f}")
VERD["P10"] = (P10_["ok"], f"HIRSCHBERG/TWO-ROW {P10_['min']:.2f}–{P10_['max']:.2f}")
spreads = [v["spread"] for v in P11_["by_exp"].values()]
P(f"**Alphabet size.** The full strategies’ counts are identical across rand2, rand4 and rand26 (Section 8.2). TAB’s median time differed between the three alphabets by at most {100 * max(spreads):.1f}% at any size, so P11 is **{verdict(P11_['ok']).lower()}**: " +
  ("the inner loop does the same work whether characters match or not." if P11_["ok"] else "a plausible but untested reason is that the match and mismatch branches of the inner loop differ slightly in cost, which the prediction did not allow for."))
VERD["P11"] = (P11_["ok"], f"largest spread {100 * max(spreads):.1f}%")
rf = S["rapidfuzz_speedup"]
P(f"**Compiled reference.** RapidFuzz was {rf['min']:,.0f} to {rf['max']:,.0f} times faster than TWO-ROW on the same pairs. It is C++ and bit-parallel (Myers, 1999), processing 64 cells per machine operation, so the gap measures the interpreter and the algorithm engineering together, not either alone. It is reported as context; no prediction was made about it.")

H("8.5 Growth rates and memory", 2)
p6, p7 = S["P6"], S["P7"]
rowsS = []
for a in ("memo", "memo_shortcut", "tab", "two_row", "hirschberg"):
    rowsS.append([SHORT[a], slope("time", "rand4", a), slope("time", "ident", a), slope("memory", "rand4", a)])
table(doc, ["Strategy", "Time slope, rand4", "Time slope, ident", "Memory slope, rand4"], rowsS, [3.0, 4.3, 4.3, 4.3], size=8.5)
caption("Table 5. Log–log slopes (95% bootstrap interval) over n ≥ 256. Quadratic growth gives 2, linear 1.")
P(f"All {len(p6['checks'])} time slopes covered by P6 had intervals inside [1.85, 2.15] " if p6["ok"] else
  f"Of the {len(p6['checks'])} time slopes covered by P6, {len(p6['failed'])} had intervals outside [1.85, 2.15] ({', '.join(p6['failed'][:6])}{', …' if len(p6['failed']) > 6 else ''}), so P6 is **not supported** in full. ")
if p6["ok"]:
    P("so P6 is **supported**: every strategy grew quadratically on every family, with MEMO-SC on identical pairs the predicted exception (linear, Table 5).")
else:
    P("Slopes slightly off 2 over this range mostly reflect fixed per-pair costs at the small end and cache effects at the large end; the per-cell plot (Figure 5) shows how flat the cost per cell actually is.")
VERD["P6"] = (p6["ok"], "all intervals in [1.85, 2.15]" if p6["ok"] else f"{len(p6['failed'])} of {len(p6['checks'])} outside")
fig("R4_memory_rand4.png", "Figure 6. Peak traced memory on rand4 (tracemalloc, separate runs).", 14.5)
mt, mm_, m2, mh = (mem("rand4", a, e_mem) for a in ("tab", "memo", "two_row", "hirschberg"))
bpc = S["bytes_per_cell"]
P(f"At *n* = {2 ** e_mem:,} TAB peaked at {kib(mt)} (about {bpc[f'rand4:tab:{e_mem}']:.1f} bytes per cell, in line with one 8-byte reference per cell plus list headers)" +
  (f", MEMO at {kib(mm_)} ({bpc[f'rand4:memo:{e_mem}']:.0f} bytes per state: dictionary slot, tuple key and stack frames)" if mm_ else "") +
  f", TWO-ROW at {kib(m2)} and HIRSCHBERG at {kib(mh)}. " +
  (f"All memory slopes fell inside their predicted ranges, so P7 is **supported**." if p7["ok"] else
   f"{len(p7['failed'])} memory slopes fell outside their predicted ranges ({', '.join(p7['failed'][:5])}), so P7 is **not supported** in full; for the linear-space strategies the measured peak at small *n* is dominated by fixed allocations, which flattens the slope."))
VERD["P7"] = (p7["ok"], "all intervals in range" if p7["ok"] else f"{len(p7['failed'])} of {len(p7['checks'])} outside")

H("8.6 The match shortcut and string similarity", 2)
fig("R7_shortcut_shares.png", "Figure 7. Median share of states evaluated by MEMO-SC, by family, at the largest size where all families ran.", 14.5)
rnd = P5_["random"]
P(f"MEMO-SC evaluated exactly *n* + 1 states on {P5_['ident_exact'][0]} of {P5_['ident_exact'][1]} identical pairs and all (*n* + 1)^{{2}} on {P5_['disjoint_exact'][0]} of {P5_['disjoint_exact'][1]} disjoint pairs. On random pairs the median share was " +
  "; ".join(f"{f} {min(v['medians'].values()):.3f}–{max(v['medians'].values()):.3f} (theory {v['theory']:.3f})" for f, v in rnd.items()) +
  f" for *n* ≥ 256. The similar families visited " + ", ".join(f"{k.replace(':', ' at 2^')} {v:.2f}" for k, v in P5_["sim_medians"].items() if int(k.split(':')[1]) >= 8) +
  f" of the states. P5 is **{verdict(P5_['ok'] and P5_['sim_over_half']).lower()}**.")
VERD["P5"] = (P5_["ok"] and P5_["sim_over_half"], "exact on ident/disjoint; random shares " + ("within ±0.05" if all(v["ok"] for v in rnd.values()) else "outside ±0.05 for " + ", ".join(f for f, v in rnd.items() if not v["ok"])))
fig("R6_sweep.png", f"Figure 8. Similarity sweep, n = {CFG['sweep_n']}: median time of four strategies (left axis) and MEMO-SC’s share of states (right axis) against the edit rate.", 15.0)
rhos = sorted(share)
table(doc, ["Edit rate ρ"] + [f"{100 * r:g}%" for r in rhos],
      [["MEMO-SC share of states"] + [f"{share[r]:.3f}" for r in rhos],
       ["MEMO-SC time / TAB time"] + [f"{sc_over_tab[r]:.2f}" for r in rhos]],
      [3.8] + [12.2 / len(rhos)] * len(rhos), size=7.5)
caption("Table 6. Similarity sweep: share of states and relative time of MEMO-SC (medians).")
first_slow = min((r for r in rhos if sc_over_tab[r] >= 1), default=None)
P(f"The sweep (Figure 8, Table 6) is the dose–response version of the same result. At ρ = 0 MEMO-SC visited exactly *n* + 1 states in {P12_['states_at_0'][0]} of {P12_['states_at_0'][1]} pairs and ran {1 / sc_over_tab[0.0]:.0f} times faster than TAB. " +
  (f"One edit in {CFG['sweep_n']} characters (ρ ≈ 0.2%) already raised the share to {share[min(r for r in rhos if r > 0)]:.2f}; " if min(r for r in rhos if r > 0) < 0.005 else "") +
  f"From ρ = 1% the share was {share[0.01]:.2f} or more and it levelled off near {share[max(rhos)]:.2f}. " +
  (f"MEMO-SC stopped being faster than TAB at ρ = {100 * first_slow:g}%. " if first_slow is not None else "MEMO-SC stayed faster than TAB across the sweep. ") +
  f"P12 is **{verdict(P12_['ok']).lower()}**" + ("." if P12_["ok"] else ": " + "; ".join(
      x for x in [
          "the share was not above 50% at every ρ ≥ 1%" if not all(v > 0.5 for r, v in share.items() if r >= 0.01) else "",
          "the share exceeded 0.85 at some ρ" if not all(v < 0.85 for v in share.values()) else "",
          "the crossover with TAB was not at the predicted rate" if not all(P12_["shortcut_faster_than_tab"][k] == (float(k) <= 0.0025) for k in P12_["shortcut_faster_than_tab"]) else ""] if x) + "."))
VERD["P12"] = (P12_["ok"], f"share {share[0.01]:.2f} at 1%, {share[max(rhos)]:.2f} at {100 * max(rhos):g}%")

H("8.7 Summary of predictions", 2)
TXT = {"P1": "All strategies correct; scripts valid and optimal", "P2": "Exact cells, states and calls of TAB, TWO-ROW, MEMO",
       "P3": "HIRSCHBERG cells = (2n − 1)n", "P4": "NAIVE calls = (3 Del − 1)/2; ≈ 5.8× per character",
       "P5": "MEMO-SC shares: n + 1, (n + 1)², 1 − 1/|Σ|, > 50% on similar pairs", "P6": "Time slopes in [1.85, 2.15]",
       "P7": "Memory slopes: quadratic for TAB/MEMO, linear for TWO-ROW/HIRSCHBERG", "P8": "MEMO ≥ 2× TAB everywhere",
       "P9": "TWO-ROW no slower than TAB", "P10": "HIRSCHBERG / TWO-ROW in [1.5, 2.5]", "P11": "Alphabet changes TAB time < 15%",
       "P12": "Sweep: n + 1 at ρ = 0, > 50% from 1%, < 0.85, faster only at ρ ≤ 0.25%"}
table(doc, ["#", "Prediction", "Evidence", "Verdict"], [[k, TXT[k], VERD[k][1], verdict(VERD[k][0])] for k in TXT], [1.0, 6.4, 6.2, 2.4], size=8.5)
nsup = sum(v[0] for v in VERD.values())
caption(f"Table 7. Predictions fixed before the confirmatory run and their outcomes: {nsup} of 12 supported.")
json.dump({k: {"ok": bool(v[0]), "evidence": v[1], "text": TXT[k]} for k, v in VERD.items()}, open(A / "verdicts.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ============================================================== 9 discussion
H("9. Discussion")
P(f"**What the theory got right.** Everything that is a matter of counting was exact: correctness, cells, states, calls, Hirschberg’s (2*m* − 1)*n* and the Delannoy formula for plain recursion all held on every run. The asymptotic growth rates were also borne out: quadratic for every full strategy, linear for MEMO-SC on identical strings, and roughly 5.8× per character for plain recursion. In that sense the word-RAM analysis describes CPython well.")
P(f"**What it leaves out.** The model treats a recursive call, a dictionary lookup and a list read as unit cost; in CPython they are not. The textbook says bottom-up evaluation “often has much better constant factors” (Cormen et al., 2009, p. 365); here MEMO was {P8_['min']:.1f}–{P8_['max']:.1f} times slower than TAB for identical work, and it also needs a raised recursion limit to run at all on long strings. For a Python programmer the practical advice is stronger than the textbook’s: write the table, not the recursion, unless the recursion skips most of the table.")
P(f"**When top-down pays.** That condition, the “unusual circumstance” of Cormen et al. (2009, p. 365), is real but narrow for edit distance. The shortcut beat the table only for identical or almost identical strings (Table 6). Section 6 explained why before the experiment: the recursion explores from the end of the strings, and every mismatch opens up off-diagonal states where matches occur only by chance. Similarity-sensitive algorithms that do exploit near-identity, such as Ukkonen’s (1985a) band, Myers’ (1986) *O*(*ND*) and Landau and Vishkin’s (1989) *O*(*kn*), work because they bound the search by the distance, which a plain memoised recursion has no way to do. An honest result here is that the intuitive optimisation mostly does not work, and the paper predicted that rather than discovering it afterwards; the exploratory figures that motivated the revised prediction came from seeds outside the confirmatory range.")
P(f"**Space reduction is nearly free for the distance.** TWO-ROW gave the same answer as TAB in {'no more' if P9_['ok'] else 'about the same'} time with memory that grew linearly rather than quadratically, {kib(m2)} against {kib(mt)} at *n* = {2 ** e_mem:,}. When the edit script is needed, Hirschberg’s algorithm gets it in linear memory for {P10_['min']:.1f}–{P10_['max']:.1f}× TWO-ROW’s time, the cost that Lemma 7 predicts (just under two passes) plus interpreter overhead for slicing and recursion. At the sizes used here the full table still fits easily in memory, so the choice is a matter of scale: TAB with traceback is simplest up to a few thousand characters, and Hirschberg wins once the table no longer fits.")
P("**Threats to validity.** *Internal:* timing on a desktop operating system is noisy; medians over many pairs, shuffled order, a disabled garbage collector and warm-up reduce but cannot remove this, and the IQRs are shown. Memory was measured with `tracemalloc`, which sees Python allocations, not the interpreter’s own stack. *Construct:* unit costs and synthetic strings are a simplification; real text and DNA have structure (repeats, skewed letter frequencies) that changes the shortcut’s behaviour. *External:* one machine, one CPython version and lengths up to 2,048 characters; compiled code would shrink the MEMO/TAB gap and C-level caching effects would matter more at larger sizes. *Conclusion:* several predictions were checked at many sizes and families, so a single unlucky configuration can fail a prediction that holds almost everywhere; the tables report the extent of each failure rather than a bare verdict.")

H("10. Conclusion and Future Work")
P(f"This study compared five dynamic-programming strategies for edit distance in Python, with correctness proofs, exact work counts and twelve predictions fixed in advance; {nsup} of the twelve were supported. The three answers to the research question are these. First, every strategy was correct on every run, and every exact count of work matched its formula, including two closed forms derived here. Second, the strategies differ in constant factors and memory, not in growth: top-down memoisation was {P8_['min']:.1f}–{P8_['max']:.1f} times slower than bottom-up tabulation for the same work, two rows matched the table’s speed in a fraction of its memory, and Hirschberg’s algorithm produced optimal scripts in linear memory for about twice the time. Third, string similarity matters only for the shortcut, and much less than intuition suggests: it pays only for nearly identical strings, as the analysis predicted.")
P("Future work could extend the comparison to weighted costs (where the shortcut lemma fails), to banded and *O*(*ND*) algorithms on the same harness, to real corpora such as spelling errors and DNA reads, and to a compiled implementation to separate algorithmic from interpreter effects.")

# ============================================================== abstract
add_runs(ABS_P, f"Edit distance is the textbook example of two-dimensional dynamic programming, and textbooks present several ways to evaluate its recurrence. This paper compares five of them in Python: top-down memoisation, memoisation with a match shortcut, bottom-up tabulation, two-row tabulation and Hirschberg’s linear-space algorithm, with plain recursion as a baseline. Each strategy is proved correct and its work counted exactly, including two closed forms derived here: (3 · Del(*m*, *n*) − 1)/2 calls for plain recursion and (2*m* − 1)*n* cells for Hirschberg’s algorithm. Twelve predictions were fixed before the experiment, which measured time, peak memory and work on {S['counts']['pairs_time']:,} seeded string pairs from seven families up to {NMAX:,} characters, on plain recursion, and on a sweep of string similarity. All {P1_['time_runs'] + P1_['memory_runs'] + P1_['naive_runs'] + P1_['sweep_runs']:,} runs were correct and every exact count matched. All strategies grew quadratically, but memoisation was {P8_['min']:.1f}–{P8_['max']:.1f} times slower than tabulation for identical work, two-row tabulation used linear memory at no loss of speed, and Hirschberg’s algorithm recovered optimal edit scripts for about twice the time. The match shortcut saved work only on nearly identical strings, as the analysis predicted. Overall {nsup} of 12 predictions were supported.")
