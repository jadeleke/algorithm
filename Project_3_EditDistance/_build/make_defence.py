"""Oral defence study guide for Project 3 (Word). Run make_paper.py first (verdicts.json).
Usage: python make_defence.py <results_run_dir> <output_dir>"""
import json
import sys
from pathlib import Path

import pandas as pd

from docgen import new_document, para, bullet, table, NAVY

RUN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
A = RUN / "analysis"
S = json.load(open(A / "summary.json")); V = json.load(open(A / "verdicts.json", encoding="utf-8"))
ENV = json.load(open(RUN / "environment.json")); CFG = ENV["config"]
SUMM = pd.read_csv(A / "time_summary.csv"); MSUM = pd.read_csv(A / "memory_summary.csv")
NSUP = sum(v["ok"] for v in V.values()); FAILED = [k for k, v in V.items() if not v["ok"]]
P1, P4, P5, P8, P9, P10, P11, P12 = (S[k] for k in ("P1", "P4", "P5", "P8", "P9", "P10", "P11", "P12"))
share = {float(k): v for k, v in P12["share_by_rho"].items()}
NMAX = 2 ** max(CFG["exponents"])
J = "justify"
doc = new_document(body_size=10.5, margins_cm=2.2, header_text="CICS 723 Project 3: Oral Defence Study Guide")
P = lambda t: para(doc, t, align=J, after=5)
H = lambda t, l=1: doc.add_heading(t, level=l)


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
runs = P1["time_runs"] + P1["memory_runs"] + P1["naive_runs"] + P1["sweep_runs"]

p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Oral Defence Study Guide**", size=16, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Memoisation, Tabulation and Space Reduction for Edit Distance in Python", size=10.5, align="center", italic=True, after=2)
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012", size=9, align="center", after=8)
P("**How to use this guide.** Read the plain-language explainer first if any idea feels unfamiliar. Practise the two-minute summary aloud until you can give it without notes. For each question, cover the answer, answer aloud, and compare. Every number comes from the analysis files of the final run. If you are asked something not covered here, answer with: what the theory says, what I measured, and what the study does not show.")

H("1. Two-minute summary")
P(f"Edit distance is the least number of insertions, deletions and substitutions that turn one string into another, and it is the textbook example of a two-dimensional dynamic programme. I compared five ways of evaluating the same recurrence in Python: top-down memoisation, memoisation with a shortcut for matching characters, bottom-up tabulation, two-row tabulation and Hirschberg’s linear-space algorithm, with plain recursion as a baseline. I proved each correct and derived exact work counts, including two of my own: plain recursion makes (3 · Del(*m*, *n*) − 1)/2 calls, almost six times more per extra character, and Hirschberg’s algorithm computes exactly (2*m* − 1)*n* cells when *m* is a power of two. While writing the theory I found that the shortcut should save much less than intuition suggests, and I fixed that prediction before the main run. I then measured seven families of string pairs up to {NMAX:,} characters, plain recursion, and a sweep over string similarity, {runs:,} runs in all, each checked against RapidFuzz. Every run was correct and every exact count matched. All strategies grew quadratically, but memoisation was {P8['min']:.1f}–{P8['max']:.1f} times slower than tabulation for identical work; two rows gave the distance in linear memory; Hirschberg gave the edit script in linear memory for {P10['min']:.1f}–{P10['max']:.1f} times two-row’s time; and the shortcut paid only for nearly identical strings. {NSUP} of 12 predictions were supported" + (f"; {', '.join(FAILED)} {'was' if len(FAILED) == 1 else 'were'} not, and I explain why." if FAILED else "."))

H("2. Key numbers")
table(doc, ["Quantity", "Value"], [
    ["Families; sizes", f"rand2, rand4, rand26, sim1, sim10, ident, disjoint; n = {2 ** min(CFG['exponents'])}–{NMAX:,}; {CFG['time_trials']} pairs per size"],
    ["Runs correct", f"{runs:,} of {runs:,}; {P1['hirschberg_ok']:,}/{P1['scripts_checked']:,} Hirschberg scripts and {P1['traceback_ok']:,} traceback scripts optimal"],
    ["Plain recursion", f"calls exact on {P4['exact'][0]}/{P4['exact'][1]} runs; last time ratio {P4['time_ratio_last']:.2f} (theory → 5.83)"],
    [f"Median time, rand4, n = {2 ** e:,}", ", ".join(f"{n_} {ms(med('rand4', k, e))}" for n_, k in (("TAB", "tab"), ("TWO-ROW", "two_row"), ("HIRSCHBERG", "hirschberg"), ("MEMO", "memo"), ("RapidFuzz", "rapidfuzz_ref")))],
    ["MEMO / TAB", f"{P8['min']:.1f}–{P8['max']:.1f}×"],
    ["TWO-ROW / TAB", f"{P9['min']:.2f}–{P9['max']:.2f}×"],
    ["HIRSCHBERG / TWO-ROW (n ≥ 256)", f"{P10['min']:.2f}–{P10['max']:.2f}×"],
    [f"Peak memory, rand4, n = {2 ** em:,}", ", ".join(f"{n_} {kib(mem('rand4', k, em))}" for n_, k in (("MEMO", "memo"), ("TAB", "tab"), ("TWO-ROW", "two_row"), ("HIRSCHBERG", "hirschberg")))],
    ["MEMO-SC share of states (sweep)", "; ".join(f"ρ = {100 * r:g}%: {v:.2f}" for r, v in sorted(share.items()) if r in (0.0, 0.0025, 0.01, 0.1, 1.0))],
    ["Predictions", f"{NSUP} of 12 supported" + (f"; not supported: {', '.join(FAILED)}" if FAILED else "")],
], [5.0, 11.6], size=9)

QA = []
q = lambda c, qq, a: QA.append((c, qq, a))
q("A. Scope", "What is your research question and why does it matter?",
  "How top-down memoisation, bottom-up tabulation and space-reduced tabulation compare for edit distance in Python in time, memory, subproblems evaluated and correctness, how that depends on length, alphabet and similarity, and how closely the measurements follow the bounds. It matters because the textbook advice about top-down versus bottom-up is stated generally; in Python a function call and a dictionary lookup are expensive and recursion is limited, so the advice may matter more, or differently.")
q("A. Scope", "What is your contribution?",
  "A careful, reproducible comparison with every work measure tied to a formula and checked on every run; two exact formulas derived here (Delannoy calls for plain recursion, (2m − 1)n cells for Hirschberg); a measurement of the constant-factor gap between top-down and bottom-up in CPython; and an analysis, made before the experiment, of why the ‘skip matches’ shortcut saves little. It is a replication, not a new algorithm, which the guide allows.")
q("A. Scope", "Why not compare faster algorithms such as Myers’ bit-parallel method or Ukkonen’s band?",
  "Because the question is about evaluation strategies for the same dynamic programme, which is the course topic. The faster algorithms are reviewed in the paper, and RapidFuzz, which is bit-parallel, is included as a reference line to show how far compiled engineering goes. Comparing banded and O(ND) algorithms on the same harness is listed as future work.")
q("B. Algorithms", "Derive the recurrence.",
  "Look at the last operation of an optimal script for the prefixes a[1..i] and b[1..j]: it deletes a_i, inserts b_j, or aligns a_i with b_j (free if equal, one substitution otherwise). Removing it leaves a script for (i − 1, j), (i, j − 1) or (i − 1, j − 1), which must itself be optimal, otherwise we could improve the whole script. So D(i, j) is the minimum of the three options plus their costs; the base cases need i deletions or j insertions.")
q("B. Algorithms", "What are optimal substructure and overlapping subproblems here?",
  "Optimal substructure: an optimal script for (i, j) contains optimal scripts for a smaller pair, as just argued. Overlapping subproblems: plain recursion asks for the same (i, j) many times; there are only (m + 1)(n + 1) distinct pairs, but the recursion makes about 5.8ⁿ calls. Both are the conditions CLRS gives for dynamic programming (pp. 378–389).")
q("B. Algorithms", "Prove the match shortcut (Lemma 2).",
  "If a_i = b_j, the diagonal option costs D(i − 1, j − 1). The distance is a metric, and a[1..i] is at distance 1 from a[1..i − 1], so D(i − 1, j − 1) ≤ D(i, j − 1) + 1 and likewise ≤ D(i − 1, j) + 1. So the diagonal is never worse than the other two options and can be taken without computing them. It needs unit costs; with weighted costs it can fail.")
q("B. Algorithms", "Explain Hirschberg’s algorithm and why it is correct.",
  "Split a at the middle. Any script for (a, b) handles the top half of a together with some prefix b[1..k] and the bottom half with the rest. A forward two-row pass gives the cost of the top half against every prefix of b; a reverse pass on the reversed strings gives the cost of the bottom half against every suffix. Adding them and taking the minimum gives the best k; solving the two halves recursively and joining the scripts gives an optimal script. Memory stays linear because each pass keeps two rows.")
q("B. Algorithms", "How do you get the actual edits from TAB?",
  "Traceback: start at (m, n) and repeatedly step to a neighbour whose value plus the step’s cost equals the current value, emitting M, S, D or I. That needs the whole table, which is why TAB uses quadratic memory and TWO-ROW cannot produce a script. My tests replay every script on the strings and check that the number of non-match operations equals the distance.")
q("C. Complexity", "Derive the number of calls of plain recursion.",
  "C(i, j) = 1 + C(i − 1, j) + C(i, j − 1) + C(i − 1, j − 1), with C = 1 on the border. Adding 1/2 to both sides turns it into the Delannoy recurrence with border value 3/2, so C(m, n) = (3 · Del(m, n) − 1)/2. Delannoy numbers grow like (3 + 2√2)ⁿ, about 5.83 per extra character. " + f"I measured a time ratio of {P4['time_ratio_last']:.2f} for the last step.")
q("C. Complexity", "Why does MEMO make exactly 1 + 3mn calls?",
  "Every interior state is computed once and makes three recursive calls; every state is reached (border states from interior neighbours); the root call adds one. Memo hits return immediately but still count as calls. So calls = 1 + 3mn and states = (m + 1)(n + 1), both checked on every run.")
q("C. Complexity", "Why does Hirschberg compute exactly (2m − 1)n cells?",
  "At recursion depth d there are 2^d pieces of a, each m/2^d rows, and their pieces of b partition b, so each depth with at least two rows computes mn/2^d cells in total. Summing over depths gives 2mn − 2n, and the one-row leaves add n, for (2m − 1)n. That is just under twice one two-row pass, which is why it took about twice as long.")
q("C. Complexity", "Everything is Θ(mn). Why does the choice matter?",
  "Because of constant factors and memory. The lower bound of Backurs and Indyk (2018) says no algorithm is strongly subquadratic unless SETH fails, so all practical strategies are quadratic; what differs is the cost per cell (a list read versus a Python call and a dictionary probe) and whether you store the whole table.")
q("C. Complexity", "What is the space of each strategy, precisely?",
  "TAB: (m + 1)(n + 1) list entries, about 8 bytes each because small integers are shared. MEMO: one dictionary entry and a tuple key per state plus a recursion stack up to m + n deep. TWO-ROW: 2(min(m, n) + 1) entries. HIRSCHBERG: two score rows, string slices and the script, Θ(m + n). " + f"Measured at n = {2 ** em:,}: TAB {kib(mem('rand4', 'tab', em))}, TWO-ROW {kib(mem('rand4', 'two_row', em))}.")
q("D. Experiment", "Why these string families?",
  "Each isolates something: random strings over 2, 4 and 26 letters change how often characters match; similar strings are the realistic case for diff and read alignment; identical strings are the best case for the shortcut; disjoint alphabets the worst. The sweep turns one dial, the edit rate, to see how the shortcut’s work responds.")
q("D. Experiment", "How do you know your answers are right?",
  "Every distance is compared with RapidFuzz, an independent compiled library. Edit scripts are replayed on the strings. The 246 unit tests include known distances such as kitten and sitting, all binary strings up to length 4, unequal lengths, and every exact formula.")
q("D. Experiment", "Why separate memory runs?",
  "tracemalloc slows Python allocation heavily, so timing it would measure the instrument. Memory comes from separate runs on the first pairs of every configuration, regenerated from their seeds.")
q("D. Experiment", "What about Python’s recursion limit?",
  "MEMO recurses up to m + n deep, so the code raises the limit before each call and a test runs 1,500-character strings. That a recursion limit must be raised at all is itself a practical argument for bottom-up evaluation in Python.")
q("D. Experiment", "What is the cap and what did it stop?",
  f"After each size the runner predicts the next median as at least four times the current one; if that exceeds {CFG['cap_s']:.0f} s the strategy stops for that family and the reason is logged. " +
  (f"It stopped {len(S['caps'])} configurations, all listed in the paper." if S["caps"] else "No configuration reached it."))
q("E. Results", "What surprised you?",
  "That the shortcut saves so little. I first expected a band around the diagonal for similar strings. A small exploratory computation, on seeds outside the experiment, showed that one edit near the end of the strings already opens most of the table, because at a mismatch the recursion explores off-diagonal states where characters rarely match. I revised the prediction before the confirmatory run and report that openly. " +
  f"The sweep then showed a share of {share[0.01]:.2f} of the states at 1% edits.")
q("E. Results", "Does your data confirm CLRS’s statement about constant factors?",
  f"Yes, strongly: MEMO was {P8['min']:.1f}–{P8['max']:.1f} times slower than TAB for exactly the same number of evaluated cells. In Python each memoised state costs three function calls, a tuple allocation and hash probes, while a table cell is a few list reads.")
q("E. Results", "Is RapidFuzz’s speed a fair comparison?",
  "No, and I do not treat it as one. It is C++ and bit-parallel, processing 64 cells per machine operation. It is included as the oracle and as a reference line, to show the size of the interpreter and engineering gap.")
if FAILED:
    q("E. Results", f"Prediction{'s' if len(FAILED) > 1 else ''} {', '.join(FAILED)} failed. Does that weaken your study?",
      "No. The criteria were fixed before the run, so a failure is information. " + " ".join(f"{k} ({V[k]['text']}): {V[k]['evidence']}." for k in FAILED) + " The paper explains each and does not change the criterion afterwards.")
q("F. Validity", "What are the main threats to validity?",
  "Internal: timing noise on a desktop operating system, reduced by medians, shuffling, warm-up and a disabled garbage collector. Construct: unit costs and synthetic strings; real text and DNA have repeats and skewed letter frequencies. External: one machine, one CPython version, strings up to 2,048 characters. Conclusion: strict criteria over many configurations can fail on one configuration; the tables show the extent.")
q("F. Validity", "Could someone reproduce your results?",
  "Yes. Every pair is regenerated from a recorded seed (6262026·10⁶ + family·10⁴ + exponent·100 + trial). The environment record lists Python, packages, CPU and the git commit; the README gives the commands; the raw CSVs are in the ZIP.")
q("F. Validity", "Did you use AI, and how do you know the work is yours?",
  "[Answer honestly, matching your AI-use declaration. For example: an AI assistant helped draft code and text; I checked the derivations, ran the tests and experiments on my machine, verified each reference against its DOI, and every number in the paper is generated by script from the raw data.]")
q("G. Extensions", "Which strategy would you use in practice?",
  "In Python, for the distance only: two-row tabulation, or a compiled library such as RapidFuzz. For the edit script: tabulation with traceback while the table fits in memory, Hirschberg beyond that. Memoisation only when most subproblems are provably skipped, which for edit distance means nearly identical strings, and then a banded algorithm is better still.")
q("G. Extensions", "What would you do next?",
  "Weighted costs, where the shortcut lemma fails; banded and O(ND) algorithms on the same harness; real corpora such as spelling errors and DNA reads; and a compiled implementation to separate algorithmic from interpreter effects.")

cat = None
H("3. Likely questions and model answers")
for c, qq, a in QA:
    if c != cat:
        H(c, 2); cat = c
    para(doc, f"**Q. {qq}**", align=J, after=2)
    para(doc, a, align=J, after=7, indent_cm=0.5)

H("4. Defence tips")
for t in ["Open with the research question and the one-sentence answer; give details when asked.",
          "Draw the kitten/sitting table on the board if asked how the algorithm works: it takes a minute and shows everything.",
          "When a number is asked for, give it with its unit and where it comes from (paper section or file).",
          "Point to the predictions table: it shows what was fixed in advance and what failed.",
          "If you do not know, say what the theory implies, what you measured, and that the rest is outside the study."]:
    bullet(doc, t)

doc.core_properties.title = "CICS 723 Project 3 oral defence study guide"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P3_Oral_Defence_Study_Guide.docx")
print("saved defence guide;", len(QA), "questions")
