"""Phase 1: research proposal for Project 3 (Word). Usage: python make_proposal.py <out.docx>"""
import sys

from docgen import new_document, para, bullet, hanging, table, NAVY
from litdata import BY_KEY

OUT = sys.argv[1]
S = 10
J = "justify"
doc = new_document(body_size=S, margins_cm=1.9, header_text="CICS 723 Research Proposal, Project 3 (v1.0)")

p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Research Proposal for Approval: Project 3**", size=13, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Date: 10 December 2026   |   Version 1.0", size=8.5, align="center", after=6)

doc.add_heading("1. Working title and course topic", level=1)
para(doc, "**Working title:** *Memoisation, Tabulation and Space Reduction for Edit Distance: Correctness, Exact Work Counts and Empirical Performance of Five Dynamic-Programming Strategies in Python.*", align=J)
para(doc, "**Course topic:** Week 6, Dynamic programming (“compare memoisation, tabulation and space reduction on one problem”). Edit distance was chosen because it has a classic two-dimensional recurrence, a known quadratic lower bound under a standard conjecture, a linear-space alignment algorithm, and an obvious practical use (spelling correction, `diff`, DNA comparison).", align=J)

doc.add_heading("2. Problem definition", level=1)
para(doc, "The study addresses the Levenshtein (1966) edit distance with unit costs (Wagner & Fischer, 1974; Cormen et al., 2009, Problem 15-5).", align=J, after=2)
bullet(doc, "**Input:** two strings *a* = *a*_{1}…*a*_{m} and *b* = *b*_{1}…*b*_{n} over a finite alphabet Σ.")
bullet(doc, "**Output:** the edit distance *D*(*a*, *b*), the minimum number of single-character insertions, deletions and substitutions that turn *a* into *b*; for the alignment-producing strategies, also one optimal edit script.")
bullet(doc, "**Recurrence:** *D*(*i*, 0) = *i*, *D*(0, *j*) = *j*, and *D*(*i*, *j*) = min{*D*(*i* − 1, *j*) + 1, *D*(*i*, *j* − 1) + 1, *D*(*i* − 1, *j* − 1) + [*a*_{i} ≠ *b*_{j}]}; the answer is *D*(*m*, *n*).")
bullet(doc, "**Constraints:** sequential, in-memory CPython; every strategy written in pure Python with the standard library only.")
bullet(doc, "**Correctness condition:** every distance must equal the one computed by the compiled RapidFuzz library (Bachmann, 2025), used as an independent oracle; on tiny inputs also by plain recursion and by exhaustive comparison of all binary strings up to length 4. Every edit script returned must transform *a* into *b* and have exactly *D*(*a*, *b*) non-match operations.")

doc.add_heading("3. Research question and measurable objectives", level=1)
para(doc, "**Research question.** How do top-down memoisation, bottom-up tabulation and space-reduced tabulation compare for computing edit distance in Python, in running time, peak memory, the number of subproblems evaluated and correctness, how does this depend on string length, alphabet size and the similarity of the two strings, and how closely do the measurements follow the Θ(*mn*) time and Θ(*mn*), Θ(min(*m*, *n*)) and Θ(*m* + *n*) space bounds?", align=J)
bullet(doc, "**O1 Correctness:** verify all five strategies against the oracle on 100% of experimental inputs; verify every edit script.")
bullet(doc, "**O2 Measurement:** for seven string-pair families and lengths *n* = 2^{6}..2^{11}, record median time with interquartile range (IQR), peak traced memory and exact work counts (table cells, memo states, recursive calls) over at least 20 independent pairs per configuration; measure plain recursion for *n* ≤ 11; sweep the edit rate between two strings.")
bullet(doc, "**O3 Theory–evidence alignment:** compare log–log growth exponents and exact counts with the closed forms derived in the theoretical analysis, and explain divergences (recursion and dictionary overhead in CPython, memory allocation, C-level library code).")

doc.add_heading("4. Expected contribution and claims to be examined", level=1)
para(doc, "No new algorithm is proposed. The project is a **reproducible comparative evaluation** of the standard ways to implement one dynamic programme, in a modern interpreted language. It contributes a tested, instrumented and seeded Python artefact; exact formulas for the work of each strategy, checked on every run; and evidence on which textbook advice survives in CPython. The claims below are fixed before the confirmatory run.", align=J, after=2)
bullet(doc, "**C1 (correctness and exact work).** All five strategies return the oracle’s distance on every input. Tabulation and the two-row variant evaluate exactly (*m* + 1)(*n* + 1) cells; full memoisation reaches exactly (*m* + 1)(*n* + 1) states with 1 + 3*mn* calls; Hirschberg computes fewer than 2*mn* + *n* cells when *m* is a power of two; plain recursion makes a number of calls that grows by a factor approaching 3 + 2√2 ≈ 5.83 per unit increase of *n*.")
bullet(doc, "**C2 (growth rates).** Time for memoisation, tabulation, two-row and Hirschberg grows quadratically: log–log slope in [1.85, 2.15] for every family. Peak memory grows quadratically for full tabulation and memoisation and linearly for two-row and Hirschberg.")
bullet(doc, "**C3 (constant factors).** Cormen et al. (2009, p. 365) note that the two approaches have the same asymptotic running time “except in unusual circumstances where the top-down approach does not actually recurse to examine all possible subproblems”, and that the bottom-up approach often has much better constant factors because it has less procedure-call overhead. *Prediction:* full memoisation is slower than tabulation at every size by a factor of at least 2; two-row is at least as fast as full tabulation; Hirschberg costs between 1.5 and 2.5 times two-row (it computes about twice as many cells).")
bullet(doc, "**C4 (similarity-sensitive work).** When *a*_{i} = *b*_{j} the diagonal choice is always optimal (own lemma), so memoisation that uses this shortcut evaluates only the states it needs, which is the “unusual circumstance” of CLRS p. 365. *Prediction:* on identical strings it evaluates exactly *n* + 1 states (linear); on strings with no common character it evaluates all states; between these, the share of states evaluated rises with the edit rate. Whether this makes it faster than tabulation on similar strings is tested; on random strings it is not expected to.")
bullet(doc, "**C5 (alphabet size).** Work counts of the full strategies do not depend on the alphabet; any effect of alphabet size on time is a constant-factor effect only.")
para(doc, "**Evidence for or against.** A growth claim is supported if the 95% interval of the fitted slope lies inside the stated range; an exact-count claim only if equality holds on every run; a ranking claim only if it holds at every tested size with non-overlapping IQRs. Otherwise the claim is reported as not supported.", align=J)

doc.add_heading("5. Algorithms, baselines and theoretical guarantees", level=1)
table(doc, ["Strategy (source)", "Time", "Space", "Output"], [
    ["**NAIVE:** plain recursion on the recurrence", "Exponential, Θ(5.83^{n}) calls up to polynomial factors", "Θ(*m* + *n*) stack", "Distance"],
    ["**MEMO:** top-down with a dictionary (Michie, 1968; CLRS §15.3)", "Θ(*mn*)", "Θ(*mn*) memo + Θ(*m* + *n*) stack", "Distance"],
    ["**MEMO-SC:** MEMO with the match shortcut (own)", "O(*mn*); Θ(*n*) on identical strings", "As MEMO, only states reached", "Distance"],
    ["**TAB:** bottom-up full table (Wagner & Fischer, 1974)", "Θ(*mn*)", "Θ(*mn*)", "Distance + script (traceback)"],
    ["**TWO-ROW:** two rows of length min(*m*, *n*) + 1 (CLRS p. 396, Exercise 15.4-4)", "Θ(*mn*)", "Θ(min(*m*, *n*))", "Distance"],
    ["**HIRSCHBERG:** divide and conquer (Hirschberg, 1975)", "Θ(*mn*), < 2*mn* + *n* cells", "Θ(*m* + *n*)", "Distance + script"],
    ["**Oracle:** RapidFuzz `Levenshtein.distance` (compiled, bit-parallel)", "Timed as reference only", "n/a", "Distance"],
], [6.0, 4.0, 3.9, 3.3], size=8.5)

doc.add_heading("6. Proofs and complexity analysis to be provided", level=1)
bullet(doc, "**Correctness:** optimal substructure and the recurrence (induction on *i* + *j*); correctness of each evaluation order (every subproblem is available when needed); the match-shortcut lemma; correctness of traceback; correctness of Hirschberg’s split (an optimal path crosses the middle row at a column minimising the sum of forward and reverse scores).")
bullet(doc, "**Complexity:** exact cell and state counts; the call count of full memoisation; a recurrence and growth rate for plain recursion; the Hirschberg cell bound by a halving argument; space of each strategy, including the recursion stack.")
para(doc, "Established results will be cited; the student’s own derivations will be marked as such and kept separate from measurements.", align=J)

doc.add_heading("7. Workloads, metrics and experimental protocol", level=1)
para(doc, "**Families** (seeded `random.Random`; every seed recorded): random pairs over alphabets of size 2, 4 and 26 (**rand2**, **rand4**, **rand26**); **sim1** and **sim10**, a random DNA-like string and a copy with 1% or 10% random edits (trimmed or padded to equal length); **ident**, two equal strings; **disjoint**, two strings with no common character. Sizes *n* = 2^{6}..2^{11} (equal lengths), plain recursion for *n* = 1..11, and a **similarity sweep** at *n* = 512 with edit rates ρ ∈ {0, 0.25%, 0.5%, 1%, 2%, 5%, 10%, 20%, 50%, 100%} (30 pairs each).", align=J)
para(doc, "**Metrics:** time (`time.perf_counter_ns`, garbage collector off during the call); peak traced memory (`tracemalloc`, separate runs); exact work counts; correctness against the oracle. Counts are derived outside inner loops so they cost nothing in timed runs. **Protocol:** fresh pair per trial; one untimed warm-up per configuration; strategy order shuffled per trial; at least 20 trials (5 for memory); a pre-declared 5 s cap on the predicted median at the next size, with every cap logged; medians, IQRs, bootstrap 95% intervals and log–log regression; all raw CSV files kept. Environment: the same Windows 11 laptop and CPython 3.15.1 virtual environment as Projects 1 and 2, recorded automatically.", align=J)

doc.add_heading("8. Tools, risks, assumptions and anticipated limitations", level=1)
para(doc, "**Tools:** Python 3.15, pytest, `time`, `tracemalloc`, NumPy, pandas, Matplotlib, RapidFuzz (oracle and reference only), Git; Microsoft Word and PowerPoint for documents.", align=J)
table(doc, ["Risk", "Mitigation"], [
    ["Deep recursion in the top-down strategies (depth up to *m* + *n*)", "Raise the recursion limit explicitly and test a 1,500-character case"],
    ["Quadratic memory of the memo dictionary exhausts RAM at large *n*", "Pilot-based size ladder and the 5 s cap; memory measured separately"],
    ["Counting slows the code being measured", "Counts derived from the final table or memo, not inside inner loops"],
    ["Comparison with compiled RapidFuzz is unfair", "RapidFuzz is a correctness oracle and a reference line only, never a competitor"],
    ["Timing noise", "Repeated trials, medians and IQRs, GC off, randomised order, environment record"],
], [6.2, 11.0], size=8.5)
para(doc, "**Assumptions:** unit costs; strings of equal length in the main experiment (unequal lengths are covered by the tests and the sweep); the Mersenne Twister generator is adequate for workload generation. **Limitations:** synthetic strings only; one machine; `tracemalloc` sees Python-heap allocations only; bit-parallel and Four-Russians algorithms are discussed but not implemented.", align=J)

doc.add_heading("Initial bibliography (APA 7th edition)", level=1)
for k in ["Bachmann (2025)", "Cormen et al. (2009)", "Hirschberg (1975)", "Johnson, D. S. (2002)", "Levenshtein (1966)",
          "McGeoch (2012)", "Michie (1968)", "Navarro (2001)", "Ukkonen (1985a)", "Wagner & Fischer (1974)"]:
    hanging(doc, BY_KEY[k]["apa"], size=8.5)
para(doc, "DOIs checked against Crossref and URLs checked on 10 December 2026. Full verification follows in Phase 2.", size=8, italic=True)

doc.core_properties.title = "CICS 723 Research Proposal: Edit distance by dynamic programming"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT)
print("saved", OUT)
