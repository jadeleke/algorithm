"""Phase 2: literature review (Word), literature matrix (xlsx) and verification log (csv) for Project 3.
Usage: python make_litreview.py <02_Literature_Review folder>"""
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from docgen import new_document, para, bullet, hanging, table, NAVY
from litdata import SOURCES, apa_list

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
J = "justify"
doc = new_document(body_size=11, margins_cm=2.3, header_text="CICS 723 Literature Review, Project 3 (v1.0)")
p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Edit Distance by Dynamic Programming: Origins, Evaluation Strategies, Space Reduction and Limits**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Phase 2 literature review for the term project *Memoisation, Tabulation and Space Reduction for Edit Distance*", size=10, align="center", italic=True, after=2)
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Version 1.0, 10 December 2026", size=9, align="center", after=10)
H = lambda t, l=1: doc.add_heading(t, level=l)
P = lambda t: para(doc, t, align=J, after=6)

H("1. Purpose and scope")
P("This review sets out what is known about computing the edit distance between two strings by dynamic programming, and identifies the claims the project examines. The project compares five ways of evaluating the same recurrence: top-down memoisation with and without a shortcut for matching characters, bottom-up tabulation of the full table, tabulation with two rows, and Hirschberg’s linear-space divide and conquer. The review is thematic. It starts with the problem and its origins, then covers dynamic programming as a design method and the textbook treatment of top-down and bottom-up evaluation, the reduction of space, algorithms whose cost depends on how similar the strings are, faster and bit-parallel algorithms, conditional lower bounds, and finally the experimental methodology that governs how the measurements are made.")

H("2. Search and verification method")
P("Sources were found from the chapter notes and Problem 15-5 of Cormen et al. (2009), from the survey by Navarro (2001), and from recent work on fine-grained lower bounds presented at STOC and FOCS. Bibliographic searches used the Crossref metadata service. Inclusion required a peer-reviewed paper, a canonical monograph or textbook, or official documentation used only for implementation facts.")
P("Every reference was checked before it was cited. Each DOI was resolved against Crossref on 10 December 2026 and its title, authors, year, venue, volume, issue and pages were compared with the citation. The Python documentation pages and the RapidFuzz repository were checked by loading the page; RapidFuzz’s author and version were taken from the installed package’s metadata. Two residual caveats are recorded in the verification log: Levenshtein (1966) has no DOI, so its volume and pages come from standard catalogue records, and the Bellman (1957) entry was matched against Crossref’s record of the 2010 Princeton reprint. No source that failed verification is cited.")

H("3. The problem and its origins")
P("Levenshtein (1966) defined the distance between two binary words as the least number of deletions, insertions and reversals (substitutions) that turn one into the other, in the context of codes that correct such errors. Two years earlier Damerau (1964) had observed, in a study of spelling errors, that most misspellings are a single insertion, deletion, substitution or transposition of adjacent letters. The measure with the first three operations at unit cost is the *Levenshtein* or *edit* distance studied here; adding transpositions gives the Damerau–Levenshtein distance, which this project leaves out.")
P("The algorithm for computing the distance was found several times over in different fields, a history surveyed by Kruskal (1983). In molecular biology, Needleman and Wunsch (1970) aligned two protein sequences by filling a two-dimensional table of partial scores, each entry computed from its three neighbours. In computer science, Wagner and Fischer (1974) stated the string-to-string correction problem, gave the recurrence *D*(*i*, *j*) = min{*D*(*i* − 1, *j*) + 1, *D*(*i*, *j* − 1) + 1, *D*(*i* − 1, *j* − 1) + [*a*_{i} ≠ *b*_{j}]} over prefixes, and showed how to fill the table in O(*mn*) time and recover an optimal sequence of edits by tracing back through it. Sellers (1974) showed that with suitable costs the distance is a metric on strings, which justifies the symmetry and triangle-inequality checks used in the project’s tests. Gusfield (1997) gives the standard modern textbook account of all of these.")

H("4. Dynamic programming and its two evaluation orders")
P("Bellman (1957) introduced dynamic programming as a method for problems whose optimal solutions are built from optimal solutions to subproblems. Michie (1968) introduced “memo functions”: functions that remember the results of earlier calls and return the stored value instead of recomputing it, which is the origin of the term *memoisation*. Cormen et al. (2009, Ch. 15) present both ideas as two ways of implementing the same dynamic programme. In the *top-down* method a recursive procedure is memoised; in the *bottom-up* method subproblems are solved in an order that guarantees their own subproblems are already solved (p. 365). They note that the two approaches have the same asymptotic running time “except in unusual circumstances where the top-down approach does not actually recurse to examine all possible subproblems”, and that the bottom-up approach often has much better constant factors because it has less procedure-call overhead (p. 365). They identify the two properties that make dynamic programming applicable, optimal substructure and overlapping subproblems (§15.3, pp. 378–389), and treat the longest common subsequence (LCS) problem, which is closely related to edit distance, in §15.4 (pp. 390–396). Problem 15-5 (pp. 406–408) poses edit distance itself, with general operation costs.")
P("These two remarks of Cormen et al. are the textbook claims the project tests most directly. In CPython both effects are large: a function call costs far more than an arithmetic step, and a dictionary used as a memo costs far more per entry than a list. At the same time, edit distance offers exactly the “unusual circumstance” in which the top-down method can skip subproblems. When *a*_{i} = *b*_{j}, taking the diagonal is always optimal for unit costs (a lemma proved in the project’s theoretical analysis), so a memoised recursion that uses this shortcut need not evaluate the other two neighbours, and on very similar strings it visits only a thin band of the table. Python’s standard library offers memoisation as a decorator (`functools.cache` and `lru_cache`; Python Software Foundation, n.d.-a), but the project uses an explicit dictionary so that the number of states can be counted exactly. The top-down versions recurse to a depth of up to *m* + *n*, beyond Python’s default recursion limit for long strings, so the limit is raised explicitly (Python Software Foundation, n.d.-b).")

H("5. Reducing space")
P("The full table needs Θ(*mn*) space, which for two strings of a million characters is impractical. If only the distance is needed, each row depends only on the previous row, so two rows suffice; Cormen et al. (2009, p. 396 and Exercise 15.4-4) make the same observation for LCS, noting that the reduction “works if we need only the length” and not the subsequence itself. Hirschberg (1975) showed that an optimal LCS, not just its length, can be found in linear space and still in quadratic time. His method computes the last row of scores for the top half of the first string against the whole second string, and the last row of the bottom half in reverse; the column where their sum is smallest is where an optimal alignment crosses the middle row, and the two halves are solved recursively. Because each level of the recursion handles half as many rows of the first string while partitioning the second, the total work is at most about twice that of one full pass. Myers and Miller (1988) extended the method to alignment with affine gap costs, which shows that the technique is not tied to unit costs. The project measures both reductions: two-row tabulation for the distance, and Hirschberg’s method for an optimal edit script.")

H("6. Algorithms whose cost depends on similarity")
P("The Θ(*mn*) bound is pessimistic when the two strings are similar. Ukkonen (1985a) showed that only a diagonal band of the table whose width depends on the distance *d* needs to be computed, giving O(*d* · min(*m*, *n*)) time, and Ukkonen (1985b) showed how to compute only the active part of each column when searching for a pattern with at most *k* differences. Myers (1986) gave a greedy O(*ND*) algorithm for the shortest edit script with insertions and deletions, where *D* is the size of the script; it is the basis of the Unix `diff` tool. Landau and Vishkin (1989) followed each diagonal with constant-time longest-common-extension queries to obtain O(*kn*) time for *k* differences. Hirschberg (1977) had earlier given LCS algorithms whose cost depends on the length of the answer. Together these results show that matching characters can be skipped in bulk, which is the theoretical reason to expect the match-shortcut memoisation to evaluate far fewer states on similar strings. The project measures how the fraction of states evaluated changes as the edit rate between two strings grows from zero to complete dissimilarity, a quantity these papers bound but do not tabulate for a memoised recursion.")

H("7. Faster algorithms and their limits")
P("Masek and Paterson (1980) used the Four Russians technique to compute edit distance in O(*n*^{2}/log *n*) time for a fixed finite alphabet, still the best worst-case improvement over the quadratic bound. Myers (1999) encoded each column of the table as bit vectors so that a whole column is updated with a constant number of word operations, giving O(⌈*m*/*w*⌉*n*) time on a machine with *w*-bit words. This bit-parallel approach is what makes modern libraries fast: RapidFuzz (Bachmann, 2025), used in the project as the correctness oracle and as a compiled reference line, computes the unit-cost distance with a bit-parallel recurrence of this kind, which can be read in its pure-Python fallback module. Navarro (2001) surveys these and many other methods, including automata and filtering, with experimental comparisons.")
P("Whether a truly subquadratic algorithm exists was settled conditionally by Backurs and Indyk (2018; conference version 2015): an algorithm running in O(*n*^{2−ε}) time for some ε > 0 would refute the Strong Exponential Time Hypothesis. Abboud et al. (2015) extended such bounds to LCS and related measures, and Bringmann and Künnemann (2015) showed that they hold even for binary strings. Quadratic time is therefore the practical target, and the project accordingly compares strategies that all do Θ(*mn*) work and differ in constant factors, memory and the subproblems they actually visit. The binary alphabet is included as a workload because these results show that a small alphabet does not make the problem easier in the worst case.")

H("8. Experimental methodology")
P("D. S. Johnson (2002) recommends stating questions before running experiments, including adversarial as well as typical instances, reporting machine and implementation details, and avoiding conclusions that go beyond the instances tested. McGeoch (2012) advocates measuring machine-independent operation counts alongside time, which the project does by counting table cells, memo states and recursive calls exactly. Georges et al. (2007) and Kalibera and Jones (2013) show that performance comparisons in managed runtimes need repeated measurements with dispersion and confidence intervals rather than single or best runs, and Mytkowicz et al. (2009) show that apparently irrelevant details of the set-up can bias results, which motivates randomising the order of strategies per trial and recording the environment. The memory metric is defined by `tracemalloc` (Python Software Foundation, n.d.-c), which records Python-level allocations only.")

H("9. Synthesis: the gap and the claims examined")
P("The theory of edit distance is settled at the level relevant to this project, and the project claims no theoretical novelty. The review nevertheless identifies three points on which a careful course-level study can add evidence. First, the textbook claims about top-down versus bottom-up evaluation (equal asymptotics, better constants bottom-up, unless top-down skips subproblems) are stated generally; how large the constant-factor gap is in an interpreted language, and whether skipping subproblems ever pays for the recursion, is an empirical question. Second, the space reductions trade memory for recomputation: two rows give the distance only, and Hirschberg’s method doubles the work to recover a script; the size of these trade-offs in CPython has not been measured in the sources reviewed. Third, the similarity-sensitive results of Ukkonen, Myers and Landau and Vishkin bound the work on similar strings, and the project measures the corresponding effect for a simple memoised recursion. Exact formulas for cells, states and calls allow theory to be tested exactly, independently of timing noise.")
P("Within the sources reviewed, no study was found that compares memoisation, tabulation, two-row tabulation and Hirschberg’s method for edit distance in CPython across alphabet sizes and similarity levels, with exact work counts checked on every run and correctness checked against an independent compiled oracle. This is a gap in replication and evaluation, not in theory. It supports the claims fixed in the proposal:")
bullet(doc, "**C1** (correctness and exact work): all strategies agree with the oracle; cells, states and calls equal their closed forms (Wagner & Fischer, 1974; Cormen et al., 2009).")
bullet(doc, "**C2** (growth rates): quadratic time for all strategies; quadratic memory for the full table and memo, linear for two-row and Hirschberg (Hirschberg, 1975).")
bullet(doc, "**C3** (constant factors): bottom-up faster than top-down; Hirschberg about twice the cost of two-row (Cormen et al., 2009, p. 365).")
bullet(doc, "**C4** (similarity-sensitive work): the match shortcut evaluates far fewer states on similar strings (Ukkonen, 1985a; Myers, 1986; Landau & Vishkin, 1989).")
bullet(doc, "**C5** (alphabet size): no effect on the work of the full strategies; small alphabets are not easier (Bringmann & Künnemann, 2015).")

H("10. Map of relevant sections in Cormen et al. (2009)")
para(doc, "Printed page numbers of the third edition (in the supplied PDF, PDF page = printed page + 21).", size=9.5, italic=True, after=4)
table(doc, ["Topic", "Location", "Used for"], [
    ["Top-down with memoisation versus bottom-up; constant factors", "§15.1, p. 365", "Claim C3; the two evaluation orders"],
    ["Elements of dynamic programming: optimal substructure, overlapping subproblems", "§15.3, pp. 378–389", "Correctness argument; the recurrence"],
    ["Memoisation", "§15.3, pp. 387–388", "MEMO strategies"],
    ["Longest common subsequence; LCS-LENGTH; PRINT-LCS", "§15.4, pp. 390–396", "Closely related problem; traceback"],
    ["Two rows suffice for the length (Exercise 15.4-4)", "p. 396", "TWO-ROW strategy"],
    ["Edit distance (general costs)", "Problem 15-5, pp. 406–408", "Problem statement"],
], [7.2, 4.0, 5.4], size=9)

H("References")
for ref in apa_list():
    hanging(doc, ref, size=10)
doc.core_properties.title = "CICS 723 Project 3 Literature Review"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P3_Literature_Review.docx")
print("saved review")

# ------------------------------------------------------------------ matrix
NAVYX, ZEBRA = "1F3864", "EEF2F8"
thin = Side(style="thin", color="C9D1E0"); BD = Border(left=thin, right=thin, top=thin, bottom=thin)
wb = Workbook(); ws = wb.active; ws.title = "Literature Matrix"
hdr = ["#", "Key", "APA 7 reference", "Type", "Theme", "Key contribution", "Use in this study", "DOI / ISBN / URL", "Verification (10 Dec 2026)"]
ws.append(hdr)
for i, s in enumerate(sorted(SOURCES, key=lambda s: (s["theme"], s["key"])), 1):
    ws.append([i, s["key"], s["apa"].replace("*", ""), s["kind"], s["theme"], s["contribution"], s["use"], s["id"], s["verification"]])
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVYX)
    c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = BD
for r, row in enumerate(ws.iter_rows(min_row=2)):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = BD
        if r % 2: c.fill = PatternFill("solid", fgColor=ZEBRA)
for i, w in enumerate([4, 22, 60, 18, 24, 55, 45, 30, 40]):
    ws.column_dimensions[chr(65 + i)].width = w
ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
ws2 = wb.create_sheet("Themes"); ws2.append(["Theme", "Sources", "Count"])
th = {}
for s in SOURCES: th.setdefault(s["theme"], []).append(s["key"])
for t, ks in sorted(th.items()): ws2.append([t, "; ".join(sorted(ks)), len(ks)])
for c in ws2[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=NAVYX)
ws2.column_dimensions["A"].width = 34; ws2.column_dimensions["B"].width = 90
wb.save(OUT / "CICS723_P3_Literature_Matrix.xlsx")

with open(OUT / "Reference_Verification_Log.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["Key", "Identifier", "Verification result", "Date"])
    for s in sorted(SOURCES, key=lambda s: s["key"]):
        w.writerow([s["key"], s["id"], s["verification"], "2026-12-10"])
print("saved matrix and log:", len(SOURCES), "sources")
