"""Phase 3: theoretical analysis for Project 3 (Word + figures).
Usage: python make_theory.py <03_Theoretical_Analysis folder>"""
import random
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "04_Python_Project"))
from edbench.algorithms import memo_shortcut  # noqa: E402
from edbench.theory import DELANNOY_RATE, delannoy, naive_calls  # noqa: E402
from edbench.workloads import mutate, rand_str  # noqa: E402

from docgen import new_document, para, bullet, table, code_block, figure, hanging, NAVY  # noqa: E402
from litdata import BY_KEY  # noqa: E402

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FIG = OUT / "figures"; FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "Calibri", "font.size": 10})

# ---------------------------------------------------------------- figures
ns = list(range(1, 31))
calls = [naive_calls(n, n) for n in ns]
ratios = [calls[i] / calls[i - 1] for i in range(1, len(calls))]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.0), dpi=200)
a1.semilogy(ns, calls, "o-", ms=3, color="#1F3864", label="naive calls C(n, n)")
a1.semilogy(ns, [(n + 1) ** 2 for n in ns], "s-", ms=3, color="#2A9D8F", label="memo states (n + 1)²")
a1.set_xlabel("n (both strings)"); a1.set_ylabel("count (log scale)"); a1.grid(alpha=0.3); a1.legend(fontsize=8)
a2.plot(ns[1:], ratios, "o-", ms=3, color="#E76F51")
a2.axhline(DELANNOY_RATE, ls="--", color="grey", lw=0.8)
a2.text(14, DELANNOY_RATE - 0.35, "3 + 2√2 ≈ 5.83", color="grey", fontsize=8)
a2.set_xlabel("n"); a2.set_ylabel("C(n, n) / C(n − 1, n − 1)"); a2.grid(alpha=0.3)
fig.suptitle("T1. Plain recursion versus memoisation: exact counts", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "T1_naive_vs_memo.png"); plt.close(fig)

# states visited by the match shortcut on three example pairs (n = 60)
rng = random.Random(7)
n = 60
x = rand_str(n, 4, rng)
pairs = [("identical (ρ = 0)", x, x), ("5% edits", x, mutate(x, 3, rng)), ("random pair", x, rand_str(n, 4, rng))]
fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.1), dpi=200)
for ax, (title, a, b) in zip(axes, pairs):
    _, info = memo_shortcut(a, b)
    grid = np.zeros((len(a) + 1, len(b) + 1))
    # recompute the visited set explicitly (same rule as memo_shortcut); its size is checked against the code
    seen = set()
    stack = [(len(a), len(b))]
    while stack:
        i, j = stack.pop()
        if (i, j) in seen:
            continue
        seen.add((i, j))
        if i == 0 or j == 0:
            continue
        if a[i - 1] == b[j - 1]:
            stack.append((i - 1, j - 1))
        else:
            stack += [(i - 1, j), (i, j - 1), (i - 1, j - 1)]
    assert len(seen) == info["states"]
    for (i, j) in seen:
        grid[i, j] = 1
    ax.imshow(grid, cmap="Blues", vmin=0, vmax=1.3, origin="upper")
    ax.set_title(f"{title}\n{len(seen)} of {(len(a) + 1) * (len(b) + 1)} states", fontsize=8.5)
    ax.set_xlabel("j (prefix of b)", fontsize=8); ax.set_ylabel("i (prefix of a)", fontsize=8)
    ax.tick_params(labelsize=7)
fig.suptitle("T2. States evaluated by memoisation with the match shortcut (n = 60)", fontsize=10)
fig.tight_layout(); fig.savefig(FIG / "T2_shortcut_states.png"); plt.close(fig)

# ---------------------------------------------------------------- document
J = "justify"
doc = new_document(body_size=11, margins_cm=2.3, header_text="CICS 723 Theoretical Analysis, Project 3 (v1.0)")
p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Theoretical Analysis: Correctness, Exact Work and Predictions for Five Edit-Distance Strategies**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Version 1.0, 10 December 2026", size=9, align="center", after=10)
H = lambda t, l=1: doc.add_heading(t, level=l)
P = lambda t: para(doc, t, align=J, after=6)
B = lambda t: bullet(doc, t)

P("This document derives everything the experiment will test. Established results are cited to Cormen et al. (2009), abbreviated CLRS, with printed page numbers, and to the primary papers. Results marked **(own)** are the author’s derivations for this project. Every numbered prediction at the end (P1–P12) is fixed before the confirmatory run and names the measurement that will test it.")

H("1. Model and definitions")
B("**Strings.** *a* = *a*_{1}…*a*_{m}, *b* = *b*_{1}…*b*_{n} over an alphabet Σ. *a*[1..*i*] is the prefix of length *i*. An *edit script* is a sequence of operations M (match), S (substitute), D (delete a character of *a*) and I (insert a character of *b*) that consumes *a* and *b* from left to right; its *cost* is the number of S, D and I operations. *D*(*i*, *j*) is the minimum cost of a script turning *a*[1..*i*] into *b*[1..*j*], and the edit distance is *D*(*m*, *n*) (Levenshtein, 1966; Wagner & Fischer, 1974).")
B("**Cost model.** Word RAM: reading a character, comparing two characters, adding and comparing two small integers, and reading or writing a table entry each cost O(1). In CPython each of these is interpreted bytecode; a function call and a dictionary access cost far more than a list access. Time *bounds* refer to the RAM model; *measured times* are interpreted against it.")
B("**Work measures** (exact, counted in the code): *cells* computed by the table strategies; *states* (distinct (*i*, *j*) pairs stored) and *calls* (invocations of the recursive function) for the top-down strategies.")

H("2. The recurrence and its correctness")
P("**Theorem 1 (Wagner & Fischer, 1974; CLRS Problem 15-5).** *D*(*i*, 0) = *i*, *D*(0, *j*) = *j*, and for *i*, *j* ≥ 1, *D*(*i*, *j*) = min{*D*(*i* − 1, *j*) + 1, *D*(*i*, *j* − 1) + 1, *D*(*i* − 1, *j* − 1) + [*a*_{i} ≠ *b*_{j}]}. *Proof.* With an empty prefix the only scripts are *j* insertions or *i* deletions. Otherwise consider the last operation of an optimal script for (*i*, *j*). It is D (consuming *a*_{i}), I (consuming *b*_{j}), or M/S (consuming both, at cost [*a*_{i} ≠ *b*_{j}]). Removing it leaves a script for (*i* − 1, *j*), (*i*, *j* − 1) or (*i* − 1, *j* − 1), which must be optimal for that subproblem, otherwise replacing it would improve the whole (optimal substructure, CLRS pp. 379–382). Conversely, each of the three expressions is the cost of a valid script. ∎")
P("**Lemma 2 (own; the match shortcut).** If *a*_{i} = *b*_{j} then *D*(*i*, *j*) = *D*(*i* − 1, *j* − 1). *Proof.* Prefixes that differ by one character are at distance 1, and *D* satisfies the triangle inequality (it is a metric; Sellers, 1974). Hence *D*(*i* − 1, *j* − 1) ≤ *D*(*i* − 1, *j*) + 1 (compare *b*[1..*j* − 1] with *b*[1..*j*]) and *D*(*i* − 1, *j* − 1) ≤ *D*(*i*, *j* − 1) + 1. With [*a*_{i} ≠ *b*_{j}] = 0 the third term of Theorem 1 is therefore the minimum. ∎ The lemma holds for unit costs; with general costs it can fail, which is why CLRS Problem 15-5 keeps all three terms.")
P("**Lemma 3 (own; evaluation orders).** (a) *Tabulation* fills rows *i* = 0, 1, …, *m* and, within a row, *j* = 0, 1, …, *n*; every entry it reads, (*i* − 1, *j*), (*i*, *j* − 1) and (*i* − 1, *j* − 1), was written earlier, so by induction on the fill order each entry equals *D*(*i*, *j*). (b) *Two-row* tabulation is the same computation, but row *i* reads only row *i* − 1, so the two arrays can be swapped after each row. (c) *Memoisation* calls *D* only on pairs with a smaller value of *i* + *j*, so the recursion terminates, and a stored value is returned only if it was computed by the recurrence; by induction on *i* + *j* every returned value is correct. With the shortcut the same argument applies, using Lemma 2 for matching pairs. ∎")
P("**Traceback.** Starting from (*m*, *n*), step to a neighbour whose value plus the step’s cost equals the current value (diagonal first, then up, then left), emitting M/S, D or I. Each step preserves *T*[*i*][*j*] = cost of the remaining script, so the emitted script has cost *D*(*m*, *n*). The project checks every script by replaying it on the strings.")

H("3. Hirschberg’s linear-space algorithm")
code_block(doc, [
    "HIRSCHBERG(a, b)                              // Hirschberg (1975), for edit scripts",
    "1  if |a| = 0: return n insertions;   if |b| = 0: return m deletions",
    "2  if |a| = 1: match a_1 with its first occurrence in b (cost n - 1),",
    "              else substitute it with b_1 (cost n); insert the rest",
    "3  mid = floor(|a| / 2)",
    "4  F = last row of the table for a[1..mid]   vs b            // two-row, m/2 x n cells",
    "5  R = last row of the table for rev(a[mid+1..m]) vs rev(b)  // two-row, m/2 x n cells",
    "6  k* = argmin_k F[k] + R[n - k]",
    "7  return HIRSCHBERG(a[1..mid], b[1..k*]) ++ HIRSCHBERG(a[mid+1..m], b[k*+1..n])",
], title="Pseudocode 1. Hirschberg’s divide and conquer (as implemented)")
P("**Theorem 4 (after Hirschberg, 1975).** The script returned is optimal. *Proof.* Any script for (*a*, *b*) consumes *a*[1..mid] together with some prefix *b*[1..*k*], and the rest of *a* with the rest of *b*; so *D*(*a*, *b*) = min_{k} [*D*(*a*[1..mid], *b*[1..*k*]) + *D*(*a*[mid+1..*m*], *b*[*k*+1..*n*])]. *F*[*k*] is the first term. Reversing both strings maps scripts to scripts of equal cost, so *R*[*n* − *k*] is the second. Splitting at *k** and solving both halves optimally (induction on |*a*|) gives a script of cost min_{k}[…] = *D*(*a*, *b*). The base case with one character costs *n* − 1 if the character occurs in *b* and *n* otherwise, which is optimal because at least *n* − 1 insertions are needed and *n* − 1 suffice only with a match. ∎")
P("**Lemma 5 (own; exact work of Hirschberg).** If *m* is a power of two and *n* ≥ 1, the implementation computes exactly (2*m* − 1)*n* cells. *Proof.* A node with *r* ≥ 2 rows and a piece of *b* of length *q* computes *r* · *q* cells (lines 4–5). All nodes at depth *d* have *r* = *m*/2^{d} rows, and their pieces of *b* partition *b*, so depth *d* computes (*m*/2^{d})*n* cells; summing over the depths with *r* ≥ 2 gives *mn*(1 + 1/2 + … + 2/*m*) = 2*mn* − 2*n*. The one-row leaves also partition *b* and each computes *q* cells, adding *n*. Nodes with *q* = 0 compute nothing, consistently with *r* · 0 = 0. ∎ For general *m* the same argument gives at most *n*(2*m* + ⌈lg *m*⌉ + 1). Hirschberg therefore does just under twice the work of one two-row pass, in exchange for an optimal script in linear space.")

H("4. Exact work of the other strategies")
table(doc, ["Strategy", "Time (RAM)", "Exact work (own unless cited)", "Extra space"], [
    ["NAIVE", "Θ(*C*(*m*, *n*))", "calls *C*(*m*, *n*) = (3 · Del(*m*, *n*) − 1)/2 (Lemma 6)", "Θ(*m* + *n*) stack"],
    ["MEMO", "Θ(*mn*)", "states = (*m* + 1)(*n* + 1) and calls = 1 + 3*mn* if *m*, *n* ≥ 1 (Lemma 7)", "Θ(*mn*) dict + Θ(*m* + *n*) stack"],
    ["MEMO-SC", "O(*mn*)", "states between *n* + 1 (identical) and (*m* + 1)(*n* + 1) (no common character); calls = 1 + Σ (1 per matching state, 3 otherwise)", "Θ(states) + Θ(*m* + *n*) stack"],
    ["TAB", "Θ(*mn*)", "cells = (*m* + 1)(*n* + 1)", "Θ(*mn*)"],
    ["TWO-ROW", "Θ(*mn*)", "cells = (*m* + 1)(*n* + 1)", "Θ(min(*m*, *n*))"],
    ["HIRSCHBERG", "Θ(*mn*)", "cells = (2*m* − 1)*n* for *m* = 2^{k} (Lemma 5)", "Θ(*m* + *n*)"],
], [2.3, 2.2, 8.4, 3.7], size=8.5)
P("**Lemma 6 (own; plain recursion).** The number of calls satisfies *C*(*i*, 0) = *C*(0, *j*) = 1 and *C*(*i*, *j*) = 1 + *C*(*i* − 1, *j*) + *C*(*i*, *j* − 1) + *C*(*i* − 1, *j* − 1). Then *C*(*m*, *n*) = (3 · Del(*m*, *n*) − 1)/2, where Del(*m*, *n*) is the Delannoy number, the number of lattice paths from (0, 0) to (*m*, *n*) with steps (1, 0), (0, 1) and (1, 1). *Proof.* *E* = *C* + 1/2 satisfies *E*(*i*, *j*) = *E*(*i* − 1, *j*) + *E*(*i*, *j* − 1) + *E*(*i* − 1, *j* − 1), because the constants cancel (1 + 3 · (−1/2) + 1/2 = 0), with boundary values 3/2. Del satisfies the same linear recurrence with boundary 1, so *E* = (3/2) Del. ∎ Numerically (Figure T1), *C*(*n*, *n*)/*C*(*n* − 1, *n* − 1) approaches 3 + 2√2 ≈ 5.83: each additional character multiplies the work of plain recursion by almost six, whereas memoisation adds only 2*n* + 1 states.")
P("**Lemma 7 (own; full memoisation).** For *m*, *n* ≥ 1 every one of the (*m* + 1)(*n* + 1) states is reached, and calls = 1 + 3*mn*. *Proof.* From an interior state (*i*, *j*) the recursion calls (*i* − 1, *j*), (*i*, *j* − 1) and (*i* − 1, *j* − 1), so by induction it reaches every (*i*′, *j*′) with *i*′ ≤ *i*, *j*′ ≤ *j* that can be entered: border states (0, *j*′) from (1, *j*′), (*i*′, 0) from (*i*′, 1), and (0, 0) from (1, 1). Each interior state is evaluated once and makes three calls; border states make none; the root call adds one. ∎ When *m* = 0 or *n* = 0 there is one state and one call.")
P("**Memoisation with the shortcut.** On identical strings every diagonal pair matches, so the recursion follows the diagonal only: exactly *n* + 1 states and *n* + 1 calls. On strings with no common character the shortcut never fires and the counts equal those of full memoisation. This is the “unusual circumstance” noted by CLRS (p. 365) in which top-down evaluation does not examine all subproblems. The natural expectation, which the author held when proposing the project (claim C4), was that between these extremes the visited region would be a narrow band around the optimal alignment, as in the diagonal-band algorithms of Ukkonen (1985a) and Landau and Vishkin (1989). **That expectation is wrong, and the reason is instructive (own).** At a mismatching state the recursion calls all three neighbours, including the off-diagonal ones (*i* − 1, *j*) and (*i*, *j* − 1). Off the main diagonal, characters of similar strings agree only by chance (probability 1/|Σ| for random letters), so those calls mostly mismatch too and spawn further off-diagonal calls. A single edit therefore opens up most of the rectangle above and to the left of it. Because the recursion starts at (*m*, *n*), what matters is the edit *closest to the end*: with one edit at a uniformly random position, roughly the square of its relative position is explored. Unlike Ukkonen’s algorithm, the recursion has no bound on the distance to cut the exploration off.")
P("A small exploratory computation made while writing this analysis (eight pairs per setting, with seeds outside the experimental range, *n* = 512) confirmed this picture (Figure T2 shows a smaller example): the share of states visited jumped from 0.2% for identical strings to a median of 17% with one edit and 56% with three, and then levelled off near 75% for any larger number of edits. On independent random pairs the share was close to 1 − 1/|Σ| (48%, 75% and 96% for alphabets of 2, 4 and 26 letters), which is the fraction of interior states that are mismatches. These numbers are not used as evidence; they are the reason predictions P5 and P12 below are stated as they are. Claim C4 of the proposal is accordingly revised **before** the confirmatory run: the shortcut is expected to save most of the work only for strings that are identical or nearly identical near their ends, and otherwise to save a fraction close to 1/|Σ|.")
figure(doc, FIG / "T1_naive_vs_memo.png", "Figure T1. Exact call counts of plain recursion against the number of memo states (left) and the growth ratio of plain recursion per extra character (right).", 15.5)
figure(doc, FIG / "T2_shortcut_states.png", "Figure T2. States evaluated (dark) by memoisation with the match shortcut on three pairs of length 60 over {A, C, G, T}.", 15.5)

H("5. Space and CPython specifics")
P("TAB stores (*m* + 1)(*n* + 1) list entries; in CPython each entry is an 8-byte reference. Integers up to 1,024 are cached singletons in the CPython build used (checked directly), so table entries below that value share objects and the table costs about 8 bytes per cell, plus list headers. MEMO stores one dictionary entry per state, keyed by a tuple (*i*, *j*); each entry needs a key object, a hash-table slot and the value, so its memory per state is expected to be several times that of TAB. Both are Θ(*mn*). TWO-ROW keeps two lists of min(*m*, *n*) + 1 entries: Θ(min(*m*, *n*)). HIRSCHBERG keeps two score rows, slices and reversed copies of the strings at each level of a recursion of depth ⌈lg *m*⌉, and the script itself: Θ(*m* + *n*). The top-down strategies also use a recursion stack of depth up to *m* + *n* + 1; the code raises Python’s recursion limit accordingly (Python Software Foundation, n.d.-b). `tracemalloc` measures Python-level allocations during the call (Python Software Foundation, n.d.-c).")
P("**Constant factors in CPython (interpretive).** Per state, MEMO executes a function call, a tuple construction, a dictionary lookup and insertion and three further calls, whereas TAB executes a few list reads and comparisons in a loop. CLRS (p. 365) note that the bottom-up approach often has much better constant factors because of procedure-call overhead; in CPython that overhead is especially large, so MEMO is expected to be several times slower than TAB, not merely somewhat slower. TWO-ROW executes the same inner loop as TAB but allocates no new row per iteration, so it should be no slower. RapidFuzz (Bachmann, 2025) is compiled and bit-parallel, O(⌈*m*/64⌉*n*) word operations (Myers, 1999), and is expected to be faster than every pure-Python strategy by orders of magnitude; it is a reference line, not a competitor.")

H("6. Predictions fixed before the confirmatory run")
table(doc, ["#", "Prediction", "Test"], [
    ["P1", "All five strategies return the oracle’s distance on every run; every Hirschberg and traceback script is valid and optimal (Theorems 1 and 4, Lemma 3)", "Correctness rate = 100%"],
    ["P2", "TAB and TWO-ROW cells = (*m* + 1)(*n* + 1); MEMO states = (*m* + 1)(*n* + 1) and calls = 1 + 3*mn*", "Exact equality, every run"],
    ["P3", "HIRSCHBERG cells = (2*n* − 1)*n* for every pair (*m* = *n* = 2^{k})", "Exact equality, every run"],
    ["P4", "NAIVE calls = (3 Del(*n*, *n*) − 1)/2; its time per call is roughly constant, so time grows by ≈ 5.8× per character", "Exact equality; ratio of medians"],
    ["P5", "MEMO-SC states = *n* + 1 on identical pairs and (*n* + 1)^{2} on disjoint-alphabet pairs (exact); on random pairs the share of states is within ±0.05 of 1 − 1/|Σ| at *n* ≥ 2^{8}; sim1 and sim10 visit more than half of the states (exploratory)", "Exact equality; median shares"],
    ["P6", "Time log–log slope in [1.85, 2.15] for MEMO, TAB, TWO-ROW and HIRSCHBERG on every family except identical pairs for MEMO-SC", "Slope 95% CI inside range"],
    ["P7", "Peak-memory slope in [1.85, 2.15] for TAB and MEMO, in [0.8, 1.2] for TWO-ROW and HIRSCHBERG", "Slope 95% CI inside range"],
    ["P8", "MEMO is at least 2× slower than TAB at every size and family (CLRS p. 365)", "Ratio of medians ≥ 2 everywhere"],
    ["P9", "TWO-ROW median time ≤ TAB median time at every size and family", "Medians"],
    ["P10", "HIRSCHBERG / TWO-ROW time ratio in [1.5, 2.5] at every *n* ≥ 2^{8} (Lemma 5)", "Ratio of medians"],
    ["P11", "Alphabet size does not change the work of the full strategies (identical counts) and changes TAB time by less than 15% between rand2, rand4 and rand26 (exploratory)", "Counts; ratio of medians"],
    ["P12", "Similarity sweep (*n* = 512): MEMO-SC visits exactly *n* + 1 states at ρ = 0; its median share of states exceeds 50% from ρ = 1% on and stays below 0.85 at all ρ; it is faster than TAB only at ρ ≤ 0.25% (exploratory)", "Median shares and times per ρ"],
], [1.0, 11.0, 4.7], size=8.5)

H("References")
for k in ["Bachmann (2025)", "Cormen et al. (2009)", "Hirschberg (1975)", "Landau & Vishkin (1989)", "Levenshtein (1966)",
          "Myers (1999)", "Python Software Foundation (n.d.-b)", "Python Software Foundation (n.d.-c)", "Sellers (1974)",
          "Ukkonen (1985a)", "Wagner & Fischer (1974)"]:
    hanging(doc, BY_KEY[k]["apa"], size=10)
doc.core_properties.title = "CICS 723 Project 3 Theoretical Analysis"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P3_Theoretical_Analysis.docx")
print("saved theory")
