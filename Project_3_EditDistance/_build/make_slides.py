"""Build the Project 3 defence deck (13 slides, speaker notes). Run make_paper.py first (it writes verdicts.json).
Usage: python make_slides.py <results_run_dir> <output_dir> <theory_fig_dir>"""
import json
import sys
from pathlib import Path

import pandas as pd
from pptx.util import Cm

from litdata import BY_KEY
from slidekit import Deck, NAVY, TEAL, CORAL

RUN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); TFIG = Path(sys.argv[3])
A = RUN / "analysis"; F = RUN / "figures"
S = json.load(open(A / "summary.json")); V = json.load(open(A / "verdicts.json", encoding="utf-8"))
ENV = json.load(open(RUN / "environment.json")); CFG = ENV["config"]
SUMM = pd.read_csv(A / "time_summary.csv"); MSUM = pd.read_csv(A / "memory_summary.csv")
NSUP = sum(v["ok"] for v in V.values())
P1, P4, P5, P8, P9, P10, P12 = (S[k] for k in ("P1", "P4", "P5", "P8", "P9", "P10", "P12"))
NMAX = 2 ** max(CFG["exponents"])
share = {float(k): v for k, v in P12["share_by_rho"].items()}
sc_tab = {float(k): v for k, v in P12["shortcut_over_tab"].items()}


def med(fam, a, e):
    r = SUMM[(SUMM.family == fam) & (SUMM.algorithm == a) & (SUMM.exponent == e)]
    return None if r.empty else float(r.t_median_ms.iloc[0])


def mem(fam, a, e):
    r = MSUM[(MSUM.family == fam) & (MSUM.algorithm == a) & (MSUM.exponent == e)]
    return None if r.empty else float(r.peak_median_bytes.iloc[0])


ms = lambda x: "capped" if x is None else (f"{x * 1000:.0f} µs" if x < 1 else f"{x:.3g} ms" if x < 1000 else f"{x / 1000:.2f} s")
kib = lambda b: "—" if b is None else (f"{b / 1024:,.0f} KiB" if b < 2 ** 20 else f"{b / 2 ** 20:,.1f} MiB")
e = int(SUMM[(SUMM.family == "rand4") & (SUMM.algorithm == "tab")].exponent.max())
em = int(MSUM[(MSUM.family == "rand4") & (MSUM.algorithm == "tab")].exponent.max())

D = Deck("CICS 723  •  Dynamic programming for edit distance in Python  •  Adeleke Joseph")

# 1
D.title_slide("Memoisation, Tabulation and Space Reduction for Edit Distance", "Correctness, exact work counts and empirical performance in Python",
              ["Adeleke Joseph  •  Student ID: 2627600012", "PhD [programme]  •  CICS 723: Advanced Data Structures and Algorithms",
               "Ghana Communication Technology University", "[Presentation date]"],
              "Good [morning/afternoon]. My name is Adeleke Joseph. My project takes the classic dynamic programme for edit distance and compares five ways of evaluating it: "
              "top-down memoisation, memoisation with a shortcut, bottom-up tabulation, two-row tabulation and Hirschberg's linear-space algorithm, in theory and in Python. (≈ 30 s)")

# 2
s = D.slide("Problem, research question and objectives",
            "Edit distance is the minimum number of insertions, deletions and substitutions turning one string into another: kitten to sitting is 3. "
            "It is the standard two-dimensional dynamic programme, and textbooks offer several ways to evaluate it. CLRS says top-down and bottom-up have the same asymptotic time, "
            "bottom-up has better constant factors, and top-down wins only when it skips subproblems. My question asks how big those differences are in Python and when, if ever, top-down pays. (≈ 1 min)",
            "Week 6: dynamic programming")
D.textbox(s, Cm(1.5), Cm(3.2), Cm(30.5), Cm(4.4), [
    "**Research question.** How do top-down memoisation, bottom-up tabulation and space-reduced tabulation compare for edit distance in Python in time, peak memory, subproblems evaluated and correctness, how does this depend on length, alphabet and similarity, and how closely do measurements follow the bounds?"], size=18, bullets=False)
D.callout(s, Cm(1.5), Cm(8), Cm(9.6), Cm(8.4), "O1  Theory", ["Correctness proofs", "Exact counts: cells, states, calls", "Own: Delannoy formula, Hirschberg (2m − 1)n", "12 predictions"], NAVY, 17)
D.callout(s, Cm(12.0), Cm(8), Cm(9.6), Cm(8.4), "O2  Measurement", ["5 strategies, 246 tests", f"7 string families, n up to {NMAX:,}", "Plain recursion; similarity sweep", "RapidFuzz as oracle"], TEAL, 17)
D.callout(s, Cm(22.5), Cm(8), Cm(9.8), Cm(8.4), "O3  Comparison", ["Predictions fixed before the run", "Each with a criterion", "Failures reported as failures"], CORAL, 17)

# 3
s = D.slide("One recurrence, five evaluation strategies",
            "All five strategies evaluate the same recurrence: the distance of two prefixes is the minimum of three smaller cases. MEMO is the recursion with a dictionary. "
            "MEMO-SC adds a shortcut: when the last characters match, take the diagonal directly; Lemma 2 proves that is always optimal with unit costs. TAB fills the table row by row; "
            "TWO-ROW keeps only two rows; HIRSCHBERG finds where an optimal script crosses the middle row and recurses, so it recovers the script in linear space. (≈ 1 min 15 s)")
D.code(s, Cm(1.5), Cm(3.3), Cm(15.5), Cm(13.6), [
    "D(i,0) = i     D(0,j) = j", "", "D(i,j) = min( D(i-1,j)   + 1,", "              D(i,j-1)   + 1,", "              D(i-1,j-1) + [a_i != b_j] )", "",
    "Lemma 2: a_i = b_j  =>  D(i,j) = D(i-1,j-1)", "", "Table of (m+1)(n+1) entries; answer D(m,n)"], 15)
D.table(s, Cm(17.8), Cm(3.5), Cm(14.6), [
    ["Strategy", "How", "Space"],
    ["MEMO", "Recursion + dictionary", "Θ(mn)"],
    ["MEMO-SC", "MEMO + match shortcut", "Θ(states)"],
    ["TAB", "Row by row + traceback", "Θ(mn)"],
    ["TWO-ROW", "Two rows, distance only", "Θ(min(m,n))"],
    ["HIRSCHBERG", "Divide at middle row", "Θ(m + n)"],
    ["NAIVE", "Recursion, no memory", "Θ(m + n)"]], [Cm(3.6), Cm(7.0), Cm(4.0)], 14, Cm(1.25))

# 4
s = D.slide("Correctness and exact work",
            "Correctness follows from optimal substructure: the last operation of an optimal script leaves an optimal script for a smaller pair. Each evaluation order only reads entries already computed. "
            "Lemma 2, the shortcut, follows from the triangle inequality. Hirschberg's split is correct because every script crosses the middle row somewhere. "
            "Two exact counts are my own: plain recursion makes three times a Delannoy number minus one, over two, calls, almost six times more per extra character; and Hirschberg computes exactly 2m minus 1 times n cells. (≈ 1 min 30 s)")
D.picture(s, TFIG / "T1_naive_vs_memo.png", Cm(1.2), Cm(3.3), w=Cm(17.5))
D.textbox(s, Cm(19.2), Cm(3.3), Cm(13.4), Cm(14), [
    "**Theorem 1** (Wagner & Fischer): recurrence is correct",
    "**Lemma 2**: match ⇒ take the diagonal (unit costs)",
    "**Theorem 4** (Hirschberg): split at the best crossing point",
    "**Lemma 5**: NAIVE calls = (3·Del(m, n) − 1)/2, ≈ 5.8× per char",
    "**Lemma 6**: MEMO states (m+1)(n+1), calls 1 + 3mn",
    "**Lemma 7**: HIRSCHBERG cells = (2m − 1)n, m = 2^k"], size=16, spacing=8)

# 5
s = D.slide("Why the shortcut saves little: a prediction made in advance",
            "Before the main run I expected the shortcut to visit only a band around the diagonal for similar strings, like Ukkonen's banded algorithm. A small exploratory computation showed that is wrong, so I revised the prediction before the confirmatory run and say so openly. "
            "At a mismatch the recursion calls all three neighbours, including the off-diagonal ones, where characters match only by chance, so the exploration spreads over most of the table. The edit nearest the end decides how much is explored. (≈ 1 min 15 s)")
D.picture(s, TFIG / "T2_shortcut_states.png", Cm(1.2), Cm(3.3), w=Cm(19.5))
D.callout(s, Cm(21.3), Cm(3.4), Cm(11.1), Cm(13.6), "Prediction P5 / P12", [
    "Identical: exactly **n + 1** states", "Disjoint alphabets: all **(n + 1)²**", "Random: share ≈ **1 − 1/|Σ|**",
    "One edit near the end already opens most of the table", "Faster than TAB only for near-identical strings"], NAVY, 15)

# 6
s = D.slide("Method",
            f"Seven families of string pairs: random over 2, 4 and 26 letters, similar pairs with 1 and 10 percent edits, identical, and disjoint alphabets. Lengths 64 to {NMAX:,}, {CFG['time_trials']} pairs per size, every strategy on every pair in shuffled order, "
            "garbage collector off, warm-up, separate memory runs with tracemalloc, a five-second cap, and every distance checked against RapidFuzz. Plain recursion was run on tiny strings, and a sweep varied the edit rate at n equals 512. Twelve predictions were fixed beforehand. (≈ 1 min)")
D.textbox(s, Cm(1.5), Cm(3.3), Cm(15.5), Cm(14), [
    "**rand2 / rand4 / rand26**: random, |Σ| = 2, 4, 26", "**sim1 / sim10**: copy with 1% / 10% edits", "**ident**: equal strings (best case for MEMO-SC)",
    "**disjoint**: no common character (worst case)", f"**E2**: plain recursion, n = 1–{max(CFG['naive_n'])}", f"**E3 sweep**: n = {CFG['sweep_n']}, ρ = 0 … 100%",
    f"{CFG['time_trials']} pairs per size; seeds recorded; oracle RapidFuzz"], size=16, spacing=6)
D.table(s, Cm(17.5), Cm(3.4), Cm(15), [["#", "Prediction (fixed in advance)"]] + [[k, v["text"]] for k, v in V.items()], [Cm(1.4), Cm(13.6)], 11, Cm(1.05))

# 7
s = D.slide("Result 1: correctness and exact counts",
            f"Every one of {P1['time_runs'] + P1['memory_runs'] + P1['naive_runs'] + P1['sweep_runs']:,} runs returned RapidFuzz's distance, and all {P1['scripts_checked']:,} edit scripts replayed correctly with exactly the optimal number of edits. "
            "Every exact count matched on every run: table cells, memo states and calls, Hirschberg's 2m minus 1 times n, and the Delannoy formula for plain recursion. "
            f"Plain recursion's time grew by {P4['time_ratio_last']:.1f} times for the last extra character. (≈ 1 min)")
D.picture(s, F / "R5_naive.png", Cm(1.2), Cm(3.3), w=Cm(19))
D.callout(s, Cm(20.8), Cm(3.4), Cm(11.6), Cm(13.6), "Exact on every run", [
    f"**{P1['time_correct'] + P1['memory_correct'] + P1['naive_correct'] + P1['sweep_correct']:,}** runs correct",
    f"**{P1['hirschberg_ok']:,}/{P1['scripts_checked']:,}** Hirschberg scripts optimal",
    "Cells, states, calls = formulas", f"NAIVE: **{P4['exact'][0]}/{P4['exact'][1]}** Delannoy-exact",
    f"Last step: time × **{P4['time_ratio_last']:.2f}**, calls × **{P4['calls_ratio_last']:.2f}**"], TEAL, 15)

# 8
s = D.slide("Result 2: constant factors, not growth",
            f"All strategies grew quadratically. The difference is the constant factor: MEMO was {P8['min']:.1f} to {P8['max']:.1f} times slower than TAB for exactly the same number of cells, "
            "because every state costs three Python calls, a tuple and dictionary probes. TWO-ROW matched TAB's speed. Hirschberg took about twice TWO-ROW's time, as Lemma 7 predicts. "
            "RapidFuzz, compiled and bit-parallel, is a reference line, thousands of times faster. (≈ 1 min 30 s)")
D.picture(s, F / "R1_time_rand4.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.table(s, Cm(20.8), Cm(3.6), Cm(11.6), [["Strategy", f"n = {2 ** e:,}"]] + [[n_, ms(med("rand4", k, e))] for n_, k in
        (("TAB", "tab"), ("TWO-ROW", "two_row"), ("HIRSCHBERG", "hirschberg"), ("MEMO", "memo"), ("MEMO-SC", "memo_shortcut"), ("RapidFuzz", "rapidfuzz_ref"))], [Cm(5.6), Cm(6.0)], 15, Cm(1.2))
D.textbox(s, Cm(20.8), Cm(12.6), Cm(11.6), Cm(4.5), [f"MEMO / TAB: **{P8['min']:.1f}–{P8['max']:.1f}×**;  HIRSCHBERG / TWO-ROW: **{P10['min']:.2f}–{P10['max']:.2f}×**"], size=15, bullets=False)

# 9
s = D.slide("Result 3: memory",
            f"Memory is where the strategies really separate. At n equals {2 ** em:,}, TAB needed {kib(mem('rand4', 'tab', em))}, TWO-ROW {kib(mem('rand4', 'two_row', em))} and HIRSCHBERG {kib(mem('rand4', 'hirschberg', em))}. "
            "The full table grows quadratically, the space-reduced strategies linearly. MEMO needs several times TAB's memory per state, for dictionary entries and tuple keys. "
            "So two rows give the distance at no loss of speed, and Hirschberg gives the script in linear memory for about twice the time. (≈ 1 min)")
D.picture(s, F / "R4_memory_rand4.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.table(s, Cm(20.8), Cm(3.6), Cm(11.6), [["Strategy", f"peak, n = {2 ** em:,}"]] + [[n_, kib(mem("rand4", k, em))] for n_, k in
        (("MEMO", "memo"), ("TAB", "tab"), ("TWO-ROW", "two_row"), ("HIRSCHBERG", "hirschberg"))], [Cm(5.6), Cm(6.0)], 15, Cm(1.2))

# 10
rhos = sorted(share)
s = D.slide("Result 4: similarity and the shortcut",
            f"The sweep confirms the analysis. With identical strings the shortcut visits n plus 1 states and is far faster than TAB. "
            f"From an edit rate of 1 percent it already visits {share[0.01]:.0%} of the table, levelling off near {share[max(rhos)]:.0%}, and it is slower than TAB again. "
            f"On random pairs it visits about 1 minus 1 over the alphabet size. Top-down pays only in the unusual case of nearly identical strings. (≈ 1 min 15 s)")
D.picture(s, F / "R6_sweep.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.table(s, Cm(20.8), Cm(3.6), Cm(11.6), [["ρ", "share", "SC / TAB"]] + [[f"{100 * r:g}%", f"{share[r]:.2f}", f"{sc_tab[r]:.2f}"] for r in rhos],
        [Cm(3.2), Cm(4.0), Cm(4.4)], 12, Cm(0.95))

# 11
s = D.slide(f"Predictions: {NSUP} of 12 supported",
            "Here is the full scorecard, with the evidence for each verdict. The criteria were fixed before the run and not changed afterwards; where a prediction failed, the paper says by how much and why. (≈ 1 min)")
D.table(s, Cm(1.5), Cm(3.2), Cm(30.8), [["#", "Prediction", "Evidence", "Verdict"]] +
        [[k, v["text"], v["evidence"], "Supported" if v["ok"] else "Not supported"] for k, v in V.items()],
        [Cm(1.4), Cm(13.4), Cm(11.0), Cm(5.0)], 11, Cm(1.1))

# 12
s = D.slide("Discussion, threats and conclusion",
            "Theory described the work exactly, and the growth rates. What it leaves out is the cost of a call and a dictionary in CPython, which makes bottom-up the clear choice in Python. "
            "Top-down's 'unusual circumstance' is real but narrow for edit distance. Threats: timing noise, synthetic strings, unit costs, one machine and one Python version. "
            "Future work: weighted costs, banded and O(ND) algorithms, real text and DNA, and compiled code. Thank you; I welcome your questions. (≈ 1 min 30 s)")
D.callout(s, Cm(1.5), Cm(3.4), Cm(15), Cm(13.6), "Conclusions", [
    "All strategies correct; **every exact count** matched", f"Same growth; MEMO **{P8['min']:.1f}–{P8['max']:.1f}×** slower than TAB",
    "TWO-ROW: same speed, **linear memory**", "HIRSCHBERG: script in linear memory, **≈ 2×** time",
    "Shortcut pays only for **near-identical** strings", f"**{NSUP}/12** predictions supported"], TEAL, 15)
D.callout(s, Cm(17.3), Cm(3.4), Cm(15), Cm(13.6), "Threats and future work", [
    "**Internal:** OS timing noise (medians, shuffling, warm-up)", "**Construct:** unit costs; synthetic strings",
    "**External:** one machine, one CPython; n ≤ 2,048", "**Next:** weighted costs, banded / O(ND), real corpora, compiled code"], CORAL, 15)

# 13
s = D.slide("Key references", "These are the main sources; the paper has the full verified list in APA 7 style. I am happy to take questions.")
D.textbox(s, Cm(1.5), Cm(3.3), Cm(30.8), Cm(14), [BY_KEY[k]["apa"].replace("*", "") for k in (
    "Backurs & Indyk (2018)", "Cormen et al. (2009)", "Hirschberg (1975)", "Levenshtein (1966)", "Michie (1968)",
    "Myers (1999)", "Ukkonen (1985a)", "Wagner & Fischer (1974)")], size=12, spacing=5)

D.save(OUT / "CICS723_2627600012_Slides_EditDistance.pptx")
print("slides:", D.n)
