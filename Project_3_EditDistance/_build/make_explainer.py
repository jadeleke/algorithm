"""Plain-language explainer of Project 3 for a beginner (Word).
Usage: python make_explainer.py <results_run_dir> <output_dir> <theory_fig_dir>"""
import json
import sys
from pathlib import Path

import pandas as pd

from docgen import new_document, para, bullet, table, figure, code_block, NAVY

RUN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); TFIG = Path(sys.argv[3])
A = RUN / "analysis"
S = json.load(open(A / "summary.json"))
SUMM = pd.read_csv(A / "time_summary.csv")
MSUM = pd.read_csv(A / "memory_summary.csv")
J = "justify"
doc = new_document(body_size=11, margins_cm=2.4, header_text="CICS 723 Project 3: Plain-Language Explainer")
P = lambda t: para(doc, t, align=J, after=6)
H = lambda t, l=1: doc.add_heading(t, level=l)
B = lambda t: bullet(doc, t)
SAY = lambda t: para(doc, f"*Say it in the defence:* “{t}”", align=J, after=8)


def tm(fam, alg, e):
    r = SUMM[(SUMM.family == fam) & (SUMM.algorithm == alg) & (SUMM.exponent == e)]
    return None if r.empty else float(r.t_median_ms.iloc[0])


def mm(fam, alg, e):
    r = MSUM[(MSUM.family == fam) & (MSUM.algorithm == alg) & (MSUM.exponent == e)]
    return None if r.empty else float(r.peak_median_bytes.iloc[0])


p = para(doc, "**Edit Distance Explained Simply: Five Ways to Fill One Table, and What the Experiment Found**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "A beginner’s companion to the Project 3 term paper  |  Adeleke Joseph (2627600012)", size=9.5, align="center", italic=True, after=10)
P("This note explains the project without assuming a background in algorithms. Read it first, then the oral defence study guide, then the paper. Each section ends with a one-line sentence you can use in the defence.")

H("1. The problem: how different are two words?")
P("Take *kitten* and *sitting*. You can turn one into the other with three single-letter edits: change k to s (*sitten*), change e to i (*sittin*), and add g at the end (*sitting*). You cannot do it in two. The **edit distance** is this smallest number of edits, where an edit is inserting one letter, deleting one letter or replacing one letter. Spell-checkers use it to suggest words, `diff` uses a close relative to compare files, and biologists use the same idea to compare DNA.")
SAY("The edit distance is the minimum number of single-character insertions, deletions and substitutions that turn one string into the other.")

H("2. The key idea: answer small questions first")
P("Write *D*(*i*, *j*) for the distance between the first *i* letters of *a* and the first *j* letters of *b*. Look at the last letters. Either the last letter of *a* is deleted, or the last letter of *b* is inserted, or the two last letters are lined up (free if they are equal, one edit if not). So")
para(doc, "*D*(*i*, *j*) = smallest of { *D*(*i* − 1, *j*) + 1,  *D*(*i*, *j* − 1) + 1,  *D*(*i* − 1, *j* − 1) + (0 if the letters match, else 1) }", align="center", after=6)
P("with *D*(*i*, 0) = *i* (delete everything) and *D*(0, *j*) = *j* (insert everything). The big question is answered from three slightly smaller questions. That is **dynamic programming**: break a problem into overlapping smaller problems, solve each once, and reuse the answers. All the answers fit in a table with (*m* + 1) rows and (*n* + 1) columns.")
table(doc, ["", "", "s", "i", "t", "t", "i", "n", "g"], [
    ["", "0", "1", "2", "3", "4", "5", "6", "7"],
    ["k", "1", "1", "2", "3", "4", "5", "6", "7"],
    ["i", "2", "2", "1", "2", "3", "4", "5", "6"],
    ["t", "3", "3", "2", "1", "2", "3", "4", "5"],
    ["t", "4", "4", "3", "2", "1", "2", "3", "4"],
    ["e", "5", "5", "4", "3", "2", "2", "3", "4"],
    ["n", "6", "6", "5", "4", "3", "3", "2", "**3**"],
], [1.0] * 9, size=9)
para(doc, "The table for *kitten* (rows) and *sitting* (columns). Each entry is computed from the entries above, to the left and diagonally above-left. The answer, 3, is in the bottom-right corner.", size=9, align="center", italic=True, after=8)
SAY("Edit distance has optimal substructure and overlapping subproblems, so one table of (m + 1)(n + 1) entries solves it in quadratic time.")

H("3. Five ways to fill the same table")
table(doc, ["Name", "How it works, in plain words", "Memory"], [
    ["NAIVE", "Just call the formula recursively, never remembering anything. The same small questions get asked again and again.", "Tiny, but time explodes"],
    ["MEMO (top-down)", "Same recursion, but write each answer in a notebook (a Python dictionary) the first time; next time, look it up.", "Whole table, plus the notebook overhead"],
    ["MEMO-SC", "MEMO, plus a shortcut: if the two letters match, just take the diagonal answer without asking the other two questions.", "Only the entries it visits"],
    ["TAB (bottom-up)", "Fill the table row by row, left to right, so everything needed is always ready. Keep the table to trace back the edits.", "Whole table"],
    ["TWO-ROW", "TAB, but keep only the previous row and the current row. Gives the number, not the list of edits.", "Two rows"],
    ["HIRSCHBERG", "Find where the best edit list crosses the middle row using two TWO-ROW passes, then solve the two halves the same way.", "A few rows"],
], [2.8, 10.4, 3.2], size=9)
P("**Why the shortcut is allowed.** If the two last letters match, lining them up for free is never worse than the other options, because dropping one letter from a string can change its distance to another string by at most one. The paper proves this as Lemma 2.")
P("**Hirschberg’s trick.** Any list of edits has to “cross” the middle letter of *a* somewhere in *b*. The forward pass gives the cost of the top half for every possible crossing point; a pass on the reversed strings gives the cost of the bottom half. Add them, pick the cheapest crossing point, and solve the two halves separately. Each level of this recursion does half the work of the level above, so the total is just under twice one pass: exactly (2*m* − 1)*n* cells when *m* is a power of two, which the experiment confirmed on every run.")
SAY("Top-down and bottom-up compute the same table; they differ in order, overhead and what they store. Two rows give the distance; Hirschberg gives the edits too, in linear space, for about twice the work.")

H("4. Why plain recursion is hopeless")
figure(doc, TFIG / "T1_naive_vs_memo.png", "Calls made by plain recursion (exact) compared with the entries of the table.", 15.0)
P("Without a notebook, the recursion asks the same questions many times. The number of calls follows a neat formula (Lemma 5 of the paper, using Delannoy numbers, which count paths on a grid). Each extra letter multiplies the work by almost six. For two strings of 11 letters plain recursion already makes millions of calls, while the table has only 144 entries.")
nv = S["P4"]
SAY(f"Plain recursion’s calls grow by about 5.8 times per extra character; memoisation turns that into (n + 1)² states. My measured time ratio at the last step was {nv['time_ratio_last']:.1f}.")

H("5. The surprise: skipping matches saves less than you think")
figure(doc, TFIG / "T2_shortcut_states.png", "Dark cells are the table entries MEMO-SC actually computes.", 15.0)
P("You might expect that for two nearly identical strings, the shortcut would only walk down the diagonal plus a narrow strip around a few edits. It does not. When letters do not match, the recursion asks all three neighbours, including the ones beside the diagonal. Beside the diagonal, letters only match by chance, so those calls mismatch too and spread over most of the table. The edit nearest the end decides how much gets explored. For identical strings the shortcut is brilliant (just *n* + 1 entries); with a few edits it already computes most of the table; for random strings it skips roughly the share of matching letter pairs (about 1/4 for DNA letters).")
SAY("The shortcut only saves work along runs of matches; at a mismatch the recursion explores off the diagonal, where matches are rare, so on most inputs it still visits most of the table.")

H("6. What the experiment found, in plain words")
p1 = S["P1"]
P(f"**Correctness.** Every one of the {p1['time_runs']:,} timed runs, {p1['memory_runs']:,} memory runs, {p1['naive_runs']} plain-recursion runs and {p1['sweep_runs']:,} sweep runs gave the same distance as the independent RapidFuzz library, and all {p1['scripts_checked']:,} edit lists checked were valid and optimal. Every exact formula for the work matched on every run.")
e = max(int(x) for x in SUMM[(SUMM.family == "rand4") & (SUMM.algorithm == "tab")].exponent.unique())
em = max(int(x) for x in SUMM[(SUMM.family == "rand4") & (SUMM.algorithm == "memo")].exponent.unique())
p8 = S["P8"]
P(f"**Top-down versus bottom-up.** MEMO was between {p8['min']:.1f} and {p8['max']:.1f} times slower than TAB, depending on size and family. The textbook says bottom-up has “much better constant factors”; in Python the gap is large because a function call and a dictionary lookup cost far more than reading a list.")
t2, tt, th = tm("rand4", "two_row", e), tm("rand4", "tab", e), tm("rand4", "hirschberg", e)
rf = tm("rand4", "rapidfuzz_ref", e)
P(f"**Space reduction.** For two random DNA-like strings of {2 ** e:,} letters, TAB took about {tt:.0f} ms, TWO-ROW {t2:.0f} ms and HIRSCHBERG {th:.0f} ms. Memory tells the real story: " +
  (f"TAB peaked at about {mm('rand4', 'tab', e) / 2 ** 20:.1f} MB, TWO-ROW at about {mm('rand4', 'two_row', e) / 1024:.0f} KB. " if mm('rand4', 'tab', e) and mm('rand4', 'two_row', e) else "") +
  "So two rows give the same number for a tiny fraction of the memory, and Hirschberg gets the full list of edits in small memory for roughly twice the time.")
P(f"**The compiled library.** RapidFuzz needed about {rf * 1000:.0f} µs for the same pairs, thousands of times faster, because it is written in C++ and processes 64 table cells at once with bit operations. That is a reference line, not a fair competitor.")
P("**What this means.** All strategies do quadratic work, as theory says, and the growth curves had the predicted slopes. What separates them in Python is the constant factor (calls and dictionaries are expensive) and memory (whole table versus a few rows), and, for the shortcut, the shape of the input.")

H("7. Words to know")
table(doc, ["Term", "Meaning"], [
    ["Dynamic programming", "Solving a problem from the answers to smaller overlapping problems, each solved once"],
    ["Memoisation (top-down)", "Recursion that stores each answer the first time it is computed"],
    ["Tabulation (bottom-up)", "Filling the table in an order where every needed answer is already there"],
    ["State / cell", "One entry (i, j) of the table"],
    ["Traceback", "Walking back through the table to list the actual edits"],
    ["Oracle", "Independent trusted answer (RapidFuzz) used to check every run"],
    ["Log–log slope", "How fast a quantity grows: about 2 means doubling n quadruples it"],
    ["Median, IQR", "Middle value of the repeated runs, and the range of the middle half"],
], [4.6, 11.8], size=9)

doc.core_properties.title = "CICS 723 Project 3 plain-language explainer"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P3_Plain_Language_Explainer.docx")
print("saved explainer")
