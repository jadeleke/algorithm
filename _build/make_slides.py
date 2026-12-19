"""Build the 15-slide defence deck with speaker notes (Phase 7). Numbers come from paperdata.Results.

Usage: python make_slides.py <results_run_dir> <output_dir> <theory_fig_dir>
"""
import math
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Cm, Pt, Emu

from paperdata import Results, ALG_SHORT, DIST_SHORT

R = Results(Path(sys.argv[1]))
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
TFIG = Path(sys.argv[3])
d, e, cfg, NMAX = R.d, R.env, R.cfg, R.nmax
c1q, c1r = d["C1"]["quick_sort"], d["C1"]["randomized_quick_sort"]

NAVY = RGBColor(0x1F, 0x38, 0x64)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
CORAL = RGBColor(0xE7, 0x6F, 0x51)
GREY = RGBColor(0x55, 0x5F, 0x6D)
LIGHT = RGBColor(0xEE, 0xF2, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Cm(33.867), Cm(19.05)
W, Hh = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
count = {"n": 0}


def _run(p, text, size, bold=False, color=None, italic=False, font=FONT):
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic; r.font.name = font
    if color is not None:
        r.font.color.rgb = color
    return r


def rich(p, text, size, color=GREY, base_bold=False):
    """Very small markup: **bold** segments."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if part:
            _run(p, part, size, bold=base_bold or (i % 2 == 1), color=NAVY if i % 2 == 1 else color)


def textbox(slide, x, y, w, h, lines, size=18, color=GREY, bullets=True, spacing=6, anchor=MSO_ANCHOR.TOP, align=None):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Cm(0.2)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        lvl = 0
        if line.startswith("  - "):
            lvl, line = 1, line[4:]
        if bullets and line:
            rich(p, ("•  " if lvl == 0 else "–  ") + line, size - 2 * lvl, color)
        else:
            rich(p, line, size - 2 * lvl, color)
        p.space_after = Pt(spacing)
        if lvl:
            p.level = 1
        if align:
            p.alignment = align
    return tb


def new_slide(title, notes, kicker=None):
    count["n"] += 1
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Cm(2.6))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    tb = s.shapes.add_textbox(Cm(1.2), Cm(0.35), W - Cm(6), Cm(2))
    tf = tb.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    _run(tf.paragraphs[0], title, 28, True, WHITE)
    if kicker:
        kb = s.shapes.add_textbox(W - Cm(9.5), Cm(0.6), Cm(8.5), Cm(1.4))
        kp = kb.text_frame.paragraphs[0]; kp.alignment = PP_ALIGN.RIGHT
        _run(kp, kicker, 13, False, RGBColor(0xBF, 0xD7, 0xEA))
    ft = s.shapes.add_textbox(Cm(1.2), Hh - Cm(1.1), W - Cm(2.4), Cm(0.8))
    fp = ft.text_frame.paragraphs[0]
    _run(fp, f"CICS 723  •  Merge Sort vs Quick Sort in Python  •  Adeleke Joseph", 10, color=GREY)
    np_ = s.shapes.add_textbox(W - Cm(3), Hh - Cm(1.1), Cm(2), Cm(0.8))
    pp = np_.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
    _run(pp, str(count["n"]), 10, color=GREY)
    s.notes_slide.notes_text_frame.text = notes
    return s


def picture(slide, path, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(path), x, y, width=w, height=h)


def callout(slide, x, y, w, h, title, body, color=TEAL, size=15):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    box.adjustments[0] = 0.08
    box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.color.rgb = color; box.line.width = Pt(1.5)
    tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Cm(0.4); tf.margin_top = Cm(0.25)
    _run(tf.paragraphs[0], title, size + 2, True, color)
    tf.paragraphs[0].alignment = PP_ALIGN.LEFT
    for line in body:
        p = tf.add_paragraph(); rich(p, line, size, GREY); p.space_before = Pt(6); p.alignment = PP_ALIGN.LEFT
    return box


def grid_table(slide, x, y, w, rows, col_w, size=13, header_fill=NAVY, row_h=Cm(0.9)):
    shp = slide.shapes.add_table(len(rows), len(rows[0]), x, y, w, row_h * len(rows))
    t = shp.table
    for j, cw in enumerate(col_w):
        t.columns[j].width = cw
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ""
            p = c.text_frame.paragraphs[0]
            color = WHITE if i == 0 else GREY
            if i > 0 and val in ("Supported", "Not supported"):
                color = TEAL if val == "Supported" else CORAL
            _run(p, str(val), size, bold=(i == 0 or val in ("Supported", "Not supported")), color=color)
            c.margin_left = c.margin_right = Cm(0.15); c.margin_top = c.margin_bottom = Cm(0.05)
            c.fill.solid()
            c.fill.fore_color.rgb = header_fill if i == 0 else (LIGHT if i % 2 == 0 else WHITE)
    return t


pct = lambda x: f"{100 * x:.1f}%"
sl = lambda t: f"{t[0]:.2f}"

# 1 ---------------------------------------------------------------- title
count["n"] += 1
s = prs.slides.add_slide(BLANK)
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Hh); bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(2), Cm(9.6), Cm(6), Cm(0.18)); acc.fill.solid(); acc.fill.fore_color.rgb = TEAL; acc.line.fill.background()
tb = s.shapes.add_textbox(Cm(2), Cm(3), W - Cm(4), Cm(6.4)); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.BOTTOM
_run(tf.paragraphs[0], "A Comparative Analysis of Merge Sort and Quick Sort", 36, True, WHITE)
p = tf.add_paragraph(); _run(p, "Theoretical complexity and empirical performance in Python", 22, False, RGBColor(0xBF, 0xD7, 0xEA))
tb = s.shapes.add_textbox(Cm(2), Cm(10.3), W - Cm(4), Cm(6)); tf = tb.text_frame; tf.word_wrap = True
for i, line in enumerate(["Adeleke Joseph  •  Student ID: 2627600012", "PhD [programme]  •  CICS 723: Advanced Data Structures and Algorithms",
                          "Ghana Communication Technology University", "[Presentation date]"]):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); _run(p, line, 17, i == 0, WHITE); p.space_after = Pt(6)
s.notes_slide.notes_text_frame.text = (
    "Good [morning/afternoon]. My name is Adeleke Joseph. My project compares Merge Sort and Quick Sort, "
    "including a randomised Quick Sort, in two ways: what the theory says, and what actually happens when the three algorithms are run in Python. "
    "The talk takes about 15 minutes. I will cover the question, the algorithms and their proofs, the complexity results, "
    "the experiment, the results, and what they do and do not show. (≈ 30 s)")

# 2 ---------------------------------------------------------------- problem & RQ
s = new_slide("Problem, research question and objectives",
              "Merge Sort is Theta(n lg n) on every input. Quick Sort is Theta(n lg n) on average but Theta(n squared) in the worst case, yet textbooks call it the best practical choice. "
              "That claim is about compiled code. In Python every comparison goes through the interpreter, so it is an open question whether the theoretical ranking and the asymptotic differences survive. "
              "My research question is on the slide. The three objectives are: prove and analyse, implement and measure, then compare the two honestly. "
              "The contribution is a careful replication, not a new algorithm: every prediction was registered before the experiment, and failures are reported. (≈ 1 min)",
              "Week 1: analysis and experiments")
textbox(s, Cm(1.5), Cm(3.2), Cm(30.5), Cm(4.2), [
    "**Research question.** How do input size and distribution affect the execution time, peak memory, comparison count and correctness of Merge Sort, deterministic Quick Sort and randomised Quick Sort in Python, and how far do the results agree with theory?"], size=20, bullets=False)
callout(s, Cm(1.5), Cm(7.8), Cm(9.6), Cm(8.6), "O1  Theory", ["Pseudocode from CLRS", "Correctness proofs (loop invariants)", "Exact comparison counts, time and space bounds"], NAVY, 18)
callout(s, Cm(12.0), Cm(7.8), Cm(9.6), Cm(8.6), "O2  Measurement", ["Tested Python implementation", "5 input families, n = 256 … " + f"{NMAX:,}", f"{cfg['time_trials']} inputs per configuration", "Time, memory, comparisons measured separately"], TEAL, 18)
callout(s, Cm(22.5), Cm(7.8), Cm(9.8), Cm(8.6), "O3  Comparison", ["8 predictions registered before running", "Each tested by a stated criterion", "Failures reported as failures", "Contribution: careful, reproducible replication"], CORAL, 18)

# 3 ---------------------------------------------------------------- related work & assumptions
s = new_slide("Related work and assumptions",
              "Briefly: Hoare invented Quick Sort; Sedgewick gave the exact average count 2(n+1)H_n minus 4n; Rösler and McDiarmid–Hayward showed the count is tightly concentrated. "
              "Sedgewick 1977 and Bentley–McIlroy showed that equal keys and pivot choice decide whether Quick Sort degrades; McIlroy built an adversary. "
              "On real machines, caches and branch prediction matter, which is why dual-pivot Quick Sort wins despite more comparisons. "
              "Methodology papers tell us to pre-register, include adversarial inputs, report variation and keep raw data. "
              "My assumptions are on the right; the most important is A1: all comparisons use less-or-equal, which makes counting exact. (≈ 1 min)")
textbox(s, Cm(1.5), Cm(3.2), Cm(17.5), Cm(14.5), [
    "**Analysis:** Hoare (1962); Sedgewick (1977a): E[C] = 2(n+1)Hₙ − 4n; Flajolet & Golin (1994): Merge Sort exact average",
    "**Concentration:** Rösler (1991); McDiarmid & Hayward (1996)",
    "**Pivots & equal keys:** Singleton (1969); Sedgewick (1977b); Bentley & McIlroy (1993); McIlroy (1999) adversary; Musser (1997) introsort",
    "**Hardware effects:** LaMarca & Ladner (1999) caches; Kaligosi & Sanders (2006) branches; Wild et al. (2015) dual pivot",
    "**Method:** Johnson (2002); McGeoch (2012); Georges et al. (2007); Kalibera & Jones (2013)",
    "**Gap:** a transparent, exactly checkable bridge from theorem to CPython measurement"], size=17, spacing=9)
callout(s, Cm(20), Cm(3.4), Cm(12.3), Cm(13.6), "Model and assumptions", [
    "Comparison model; RAM model for time (CLRS §8.1, §2.2)",
    "**A1** keys compared only with ≤ → exact counts",
    "**A2** seeded Mersenne Twister ≈ uniform pivots",
    "**A3** 8-byte references, integers shared",
    "**A4** CPython time ∝ bytecode + allocation (working assumption, tested in discussion)",
    "Expected-case results assume **distinct keys**"], NAVY, 16)

# 4 ---------------------------------------------------------------- algorithms
s = new_slide("Algorithms and design choices",
              "Both algorithms come straight from CLRS. Merge Sort splits, recurses and merges; the merge is the only place keys are compared. I removed the sentinels so every counted comparison involves two real keys. "
              "Quick Sort uses Lomuto partition with the last element as pivot; the randomised version first swaps a random element into the last position. "
              "One deliberate change: the code recurses on the smaller side and loops on the larger side, CLRS Problem 7-4. That performs exactly the same partitions, so comparisons are unchanged, "
              "but the stack depth is at most floor(lg n)+1. Without it, sorted input of a few thousand keys would hit Python's recursion limit of 1,000. (≈ 1 min 15 s)")
mono = ["MERGE(A,p,q,r):  L=A[p..q]; R=A[q+1..r]",
        "  while both non-empty:",
        "    if L[i] ≤ R[j]: take L[i] else take R[j]",
        "  copy the remainder (no comparisons)",
        "",
        "PARTITION(A,p,r):  x = A[r]; i = p−1",
        "  for j = p..r−1:",
        "    if A[j] ≤ x: i += 1; swap A[i], A[j]",
        "  swap A[i+1], A[r]; return i+1",
        "",
        "QUICKSORT(A,p,r):  while p < r:",
        "  q = PARTITION(A,p,r)   # or random pivot",
        "  recurse on smaller side; loop on larger"]
box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(1.5), Cm(3.3), Cm(16.5), Cm(13.8)); box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.fill.background()
tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.margin_left = Cm(0.5)
for i, line in enumerate(mono):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); _run(p, line or " ", 15, color=NAVY, font="Consolas")
    p.alignment = PP_ALIGN.LEFT
textbox(s, Cm(19), Cm(3.3), Cm(13.3), Cm(14), [
    "**Merge Sort** – CLRS §2.3, sentinel-free merge: only genuine key comparisons are counted",
    "**Quick Sort** – CLRS §7.1 Lomuto partition, last-element pivot",
    "**Randomised QS** – CLRS §7.3: swap a uniformly random element into A[r] first",
    "**Smaller-side recursion** (CLRS Prob. 7-4): same partitions and comparisons; stack ≤ ⌊lg n⌋ + 1",
    "Lists of references; Merge Sort copies references by slicing, Quick Sort swaps in place"], size=18, spacing=10)

# 5 ---------------------------------------------------------------- correctness
s = new_slide("Correctness: loop invariants",
              "Correctness rests on two loop invariants, both following CLRS. For MERGE: the output prefix always holds the smallest keys seen so far, in order. For PARTITION: the array is split into a less-or-equal region, a greater region and the unprocessed part, with the pivot parked at the end. "
              "Each is initialised trivially, maintained by one step, and at termination gives what we need. Then strong induction on the subarray size proves both sorts correct, for every pivot sequence, so randomisation does not affect correctness. "
              "Merge Sort is stable because ties take from the left run; Quick Sort is not, and the test suite has a concrete counter-example. (≈ 1 min 15 s)")
callout(s, Cm(1.5), Cm(3.3), Cm(15.2), Cm(8.4), "MERGE invariant (CLRS p. 32)", [
    "Before each iteration, A[p..k−1] holds the k−p smallest keys of L ∪ R in order; L[i], R[j] are the smallest uncopied",
    "**Init:** empty prefix", "**Maint:** the smaller head extends the prefix", "**Term:** the remainder is sorted and no smaller"], NAVY, 16)
callout(s, Cm(17.2), Cm(3.3), Cm(15.1), Cm(8.4), "PARTITION invariant (CLRS p. 171)", [
    "A[p..i] ≤ x,  A[i+1..j−1] > x,  A[r] = x",
    "**Init:** both regions empty", "**Maint:** A[j] joins one region (swap if ≤ x)",
    "**Term:** final swap puts x at q: ≤ left, > right"], TEAL, 16)
textbox(s, Cm(1.5), Cm(12.1), Cm(30.8), Cm(5.5), [
    "**Theorems 1–2:** strong induction on subarray length ⇒ both sorts correct for **every** pivot sequence (so randomised QS is correct with probability 1)",
    "**Stability:** Merge Sort stable (ties taken from L); Quick Sort not stable (counter-example in tests)",
    "**Stack bound:** each recursive call gets ≤ half the subarray ⇒ depth ≤ ⌊lg n⌋ + 1"], size=16)

# 6 ---------------------------------------------------------------- complexity
s = new_slide("Complexity and pre-registered predictions",
              "Merge Sort's recurrence gives Theta(n lg n) on every input. For powers of two the comparison count lies between n/2 lg n and n lg n minus n plus 1, and sorted or reverse input hits the lower end exactly. "
              "Deterministic Quick Sort on sorted or reverse input makes exactly n(n−1)/2 comparisons. Randomised Quick Sort expects 2(n+1)H_n minus 4n, about 1.39 n lg n, for every input order, but only with distinct keys: with ten distinct values Lomuto partitioning needs at least about 0.05 n squared comparisons whatever pivots are drawn. "
              "These gave eight predictions, each with a test fixed in advance. (≈ 1 min 15 s)")
grid_table(s, Cm(1.5), Cm(3.3), Cm(30.8), [
    ["", "Merge Sort", "Quick Sort (last pivot)", "Randomised Quick Sort"],
    ["Time", "Θ(n lg n) every input", "Θ(n²) on ordered input", "Θ(n lg n) expected, any order*"],
    ["Comparisons", "(n/2)lg n … n lg n − n + 1", "n(n−1)/2 sorted/reverse", "2(n+1)Hₙ − 4n ≈ 1.39 n lg n*"],
    ["Extra space", "Θ(n) ≈ 8n bytes", "O(1) + stack ≤ ⌊lg n⌋+1", "O(1) + stack ≤ ⌊lg n⌋+1"],
    ["Duplicates (10 values)", "unaffected", "≥ Σ c(c−1)/2 ≈ 0.05n²", "≥ Σ c(c−1)/2 ≈ 0.05n²"],
], [Cm(6), Cm(7.6), Cm(8.2), Cm(9)], size=14, row_h=Cm(1.0))
textbox(s, Cm(1.5), Cm(8.9), Cm(30.8), Cm(1), ["*distinct keys; expectation over the algorithm's own pivot choices"], size=13, bullets=False)
textbox(s, Cm(1.5), Cm(10.0), Cm(15.2), Cm(7.5), [
    "**M1** Merge Sort count in [(n/2)lg n, n lg n − n + 1]",
    "**M2** Merge Sort memory ≈ 8n bytes",
    "**Q1** n(n−1)/2 exactly; slope ≈ 2; near-quadratic on nearly sorted",
    "**Q2** deterministic ≈ randomised on random input"], size=16)
textbox(s, Cm(17.0), Cm(10.0), Cm(15.3), Cm(7.5), [
    "**Q3** Quick Sort memory O(1)",
    "**R1** within ±3% of 2(n+1)Hₙ − 4n for n ≥ 2¹²",
    "**D1** ≥ 0.05n² comparisons on duplicates",
    "**C1** Quick Sort faster on random input (CLRS p. 170)"], size=16)

# 7 ---------------------------------------------------------------- implementation & tests
s = new_slide("Python implementation and tests",
              "The code is a small Git-versioned package. Each concern is in its own module: algorithms, workloads, counting, theory and measurement. "
              "Comparisons are counted by wrapping each key in an object whose less-or-equal method increments a counter; any other operator raises an error, so an algorithm that used < would fail the tests. "
              "There are 156 pytest tests, including an exhaustive oracle on every permutation of up to seven elements, a 20,000-key worst case, and exact equality with every closed form. "
              "Python's sorted() is only the oracle and a reference line, not a competitor. (≈ 1 min)")
textbox(s, Cm(1.5), Cm(3.3), Cm(15.5), Cm(14), [
    "Package **sortbench** " + f"v{e['sortbench_version']} (Git commit {e['git_commit'][:7]})",
    "  - algorithms · workloads · counting · theory · measure",
    "  - run_experiments.py → raw CSVs; analyse_results.py → statistics + figures",
    "**Exact counting:** CountedKey.__le__ increments a counter; any other operator raises TypeError",
    "Own transcription of CLRS pseudocode; no external sorting code",
    "sorted() = correctness oracle and reference line only"], size=18)
callout(s, Cm(18), Cm(3.3), Cm(14.3), Cm(10.8), "156 pytest tests – all pass", [
    "Edge cases: empty, 1, 2, all-equal, negatives",
    "Exhaustive oracle: all permutations n ≤ 7",
    "300-input fuzzing per algorithm",
    "Stability + non-stability witness",
    "20,000-key worst case: no RecursionError",
    "Exact closed forms; expected count via Fractions",
    "Workloads reproducible from seeds"], TEAL, 17)

# 8 ---------------------------------------------------------------- experimental design
s = new_slide("Experimental design",
              f"Five input families: random as the average case, sorted and reverse as the classic worst case for a last-element pivot, nearly sorted with one percent random swaps, and duplicate-heavy with only ten distinct values. "
              f"Sizes are powers of two from 256 to {NMAX:,}. Each configuration has {cfg['time_trials']} independent seeded inputs. "
              "Time, comparisons and memory are measured in separate passes so instrumentation never slows the timing. Each timed call gets a fresh copy, garbage collection is off during the call, there is a warm-up, and algorithm order is shuffled. "
              f"Quadratic configurations would take hours, so a configuration stops when its predicted next median exceeds {cfg['cap_seconds']:.0f} seconds; the reason is logged, not hidden. "
              "A pilot with three trials checked feasibility first. (≈ 1 min 15 s)")
grid_table(s, Cm(1.5), Cm(3.3), Cm(15.5), [
    ["Family", "Generator"],
    ["Random", "seeded shuffle of 0..n−1"],
    ["Sorted / Reverse", "0..n−1 / n−1..0"],
    ["Nearly sorted", "⌈0.01n⌉ random swaps"],
    ["Duplicates", "uniform keys 0–9"],
], [Cm(5.5), Cm(10)], size=14, row_h=Cm(1.0))
textbox(s, Cm(1.5), Cm(9.2), Cm(15.5), Cm(8.5), [
    f"n = 2⁸ … 2¹⁸ ({R.nmin} … {NMAX:,})",
    f"{cfg['time_trials']} inputs (time, comparisons); {cfg['mem_trials']} (memory)",
    "Seeds recorded for every input and pivot stream",
    f"Cap: stop if predicted next median > {cfg['cap_seconds']:.0f} s (logged)"], size=17)
callout(s, Cm(18), Cm(3.3), Cm(14.3), Cm(10.2), "Four separate passes", [
    "**Time:** perf_counter_ns, fresh copy, GC off, warm-up, shuffled order",
    "**Comparisons:** exact, CountedKey",
    "**Memory:** tracemalloc peak − baseline",
    f"**Depth:** sys.setprofile at n = {cfg['depth_n']:,}",
    "Every output checked against sorted()",
    "Medians, IQR, bootstrap 95% CI; log–log slopes"], NAVY, 17)

# 9 ---------------------------------------------------------------- time
s = new_slide("Results: execution time",
              f"Every run sorted correctly. On random input, both Quick Sorts had a lower median than Merge Sort at every size. For deterministic Quick Sort the IQRs never overlapped, so my pre-registered criterion was met; for randomised Quick Sort they overlapped at {len(c1r['overlap_ns'])} sizes, so strictly it was not met, although a paired per-input comparison favours Quick Sort at every size. At {NMAX:,} Merge Sort took {c1q['speed_nmax']:.2f} times as long as deterministic Quick Sort. "
              f"On sorted and reverse input, deterministic Quick Sort is the steep orange line: slope about 2, so it was capped at {R.cap_of('quick_sort','sorted') or 'the cap'}. "
              "Randomised Quick Sort and Merge Sort did not care about presortedness. With ten distinct keys, both Quick Sorts became quadratic. "
              f"Python's built-in sorted(), written in C, was about {d['py_ratio_nmax']:.0f} times faster than my Merge Sort: it is a reference, not a competitor. (≈ 1 min 30 s)")
picture(s, R.fig / "R1_time_vs_n.png", Cm(1.0), Cm(2.9), h=Cm(15.0))
callout(s, Cm(25.6), Cm(3.2), Cm(7.3), Cm(10.5), "Key numbers", [
    f"**{R.corr['time_runs']:,}** timed runs, all correct",
    f"Random input: both QS lower median at **{c1q['faster']}/{c1q['sizes']}** sizes",
    f"IQRs disjoint: det. **{c1q['no_overlap']}/11**, rand. **{c1r['no_overlap']}/11**",
    f"n = {NMAX:,}: MS / QS = **{c1q['speed_nmax']:.2f}×**",
    f"QS sorted slope **{d['Q1_sorted_slope'][0]:.2f}**",
    f"Duplicates slopes **{d['D1_slopes']['quick_sort'][0]:.2f}**, **{d['D1_slopes']['randomized_quick_sort'][0]:.2f}**"], CORAL, 16)

# 10 --------------------------------------------------------------- comparisons
s = new_slide("Results: comparison counts",
              f"Comparison counts are exact, so they test the theory without timing noise. All {d['Q1_exact_match']} runs with a deterministic prediction matched it exactly, and every Merge Sort run was inside its bounds. "
              f"The chart shows randomised Quick Sort divided by 2(n+1)H_n minus 4n: on random, sorted, reverse and nearly sorted input the means lie between {d['R1_ratio_lo']:.3f} and {d['R1_ratio_hi']:.3f}. Input order no longer matters. "
              f"On duplicates no run fell below the exact Lomuto lower bound; the minimum C over n squared was {d['D1_min_c_n2']:.3f}. "
              f"The surprise: deterministic Quick Sort on nearly sorted input had a comparison slope of only {d['Q1n_cmp_slope'][0]:.2f}, not 2. I predicted near-quadratic, and that prediction failed. (≈ 1 min 30 s)")
picture(s, R.fig / "R3_expected_comparisons_ratio.png", Cm(0.8), Cm(3.4), w=Cm(18.5))
callout(s, Cm(19.8), Cm(3.2), Cm(13.0), Cm(11.0), "What the counts show", [
    f"**Exact:** {d['Q1_exact_match']}/{d['Q1_exact_runs']} deterministic predictions matched; all {R.exact['mergesort_runs_total']} Merge Sort runs within bounds",
    f"**Expected:** randomised QS mean / theory = **{d['R1_ratio_lo']:.3f}–{d['R1_ratio_hi']:.3f}** (n ≥ 4,096, distinct keys)",
    f"**Q2:** deterministic vs randomised on random input – CI contains 0 at {d['Q2_null']}/{d['Q2_sizes']} sizes",
    f"**Duplicates:** min C/n² = {d['D1_min_c_n2']:.3f}; 0 lower-bound violations",
    f"**Nearly sorted (det. QS):** slope **{d['Q1n_cmp_slope'][0]:.2f}**, CV up to {d['Q1n_cv_range'][1]:.0f}% → not quadratic"], TEAL, 15)

# 11 --------------------------------------------------------------- memory
qs_depth = int(R.depth[R.depth.algorithm != 'merge_sort'].max_recursion_depth.max())
ms_depth = int(R.depth[R.depth.algorithm == 'merge_sort'].max_recursion_depth.max())
s = new_slide("Results: memory and recursion depth",
              f"Memory behaved exactly as predicted. Merge Sort's peak traced allocation is a straight line: {d['M2_bpe_lo']:.2f} bytes per element at {NMAX:,}, i.e. one list of 8-byte references, and the same for every distribution. "
              f"Quick Sort never exceeded about {d['Q3_max_peak']:,.0f} bytes, roughly {d['Q3_ratio']:,.0f} times less at the largest size. "
              f"Recursion depth at n = {cfg['depth_n']:,} was {ms_depth} for Merge Sort and at most {qs_depth} for Quick Sort, inside the floor(lg n)+1 bound. "
              "Caveat: tracemalloc sees only Python heap allocations, not the C stack or resident memory. (≈ 1 min)")
picture(s, R.fig / "R5_memory.png", Cm(1.0), Cm(3.0), w=Cm(22))
callout(s, Cm(23.5), Cm(3.2), Cm(9.3), Cm(11.5), "Memory", [
    f"Merge Sort: **{d['M2_bpe_lo']:.2f} B/element** at n = {NMAX:,} (all families)",
    f"Quick Sort: ≤ **{d['Q3_max_peak']:,.0f} B** in every configuration",
    f"Ratio at n = {NMAX:,}: **{d['Q3_ratio']:,.0f}×**",
    f"Depth at n = {cfg['depth_n']:,}: MS {ms_depth}, QS ≤ {qs_depth} (bound {int(math.log2(cfg['depth_n'])) + 1})",
    "tracemalloc = traced heap, not RSS"], NAVY, 16)

# 12 --------------------------------------------------------------- theory vs evidence
_oks = [d["M1_ok"], d["M2_ok"], d["Q1_ok"], d["Q1n_quadratic"], d["Q2_ok"], d["Q3_ok"], d["R1_ok"], d["D1_ok"], c1q["ok"], c1r["ok"]]
_failed = [n for n, ok in zip(["M1", "M2", "Q1 ordered", "Q1 nearly sorted", "Q2", "Q3", "R1", "D1", "C1 deterministic", "C1 randomised"], _oks) if not ok]
s = new_slide("Interpretation: theory versus evidence",
              f"{sum(_oks)} of the {len(_oks)} tests were supported; not supported: {', '.join(_failed) or 'none'}. The exact counts confirm the implementations are faithful to the analysed algorithms; that is not a proof, the proofs are the theory. "
              f"Time slopes reproduce the classes: about 1.1 for n lg n and 2 for quadratic. But constant factors are set by CPython: Merge Sort makes fewer comparisons yet is slower, about {d['ns_per_cmp']['merge_sort']:.0f} ns per comparison against {d['ns_per_cmp']['quick_sort']:.0f} for Quick Sort, because slicing, copying and function calls are not counted by the model. "
              "For nearly sorted input my reasoning was too coarse. A plausible explanation, not proven: about 2% of positions are displaced, so the last element is the maximum only for runs of about 50 elements, and the cost behaves like n lg n with a large, variable constant. "
              "It predicts that a fixed number of swaps would be quadratic – a testable next step. (≈ 1 min 30 s)")
nsq = d["Q1n_quadratic"]
v = lambda ok: "Supported" if ok else "Not supported"
grid_table(s, Cm(1.5), Cm(3.2), Cm(17.5), [
    ["Prediction", "Outcome"],
    ["M1 Merge Sort count bounds", v(d["M1_ok"])],
    ["M2 ≈ 8n bytes", v(d["M2_ok"])],
    ["Q1 n(n−1)/2 on ordered input", v(d["Q1_ok"])],
    ["Q1 near-quadratic, nearly sorted", v(nsq)],
    ["Q2 det. ≈ randomised", v(d["Q2_ok"])],
    ["Q3 Quick Sort O(1) memory", v(d["Q3_ok"])],
    ["R1 within ±3% of theory", v(d["R1_ok"])],
    ["D1 ≥ 0.05n² on duplicates", v(d["D1_ok"])],
    ["C1 det. QS faster (random input)", v(c1q["ok"])],
    ["C1 rand. QS faster (random input)", v(c1r["ok"])],
], [Cm(11.5), Cm(6)], size=14, row_h=Cm(1.27))
textbox(s, Cm(19.8), Cm(3.3), Cm(12.6), Cm(14.5), [
    "**Counts:** exact agreement ⇒ code is faithful to the analysed algorithm (evidence, not proof)",
    "**Time:** slopes ≈ 1.1 vs ≈ 2 reproduce the classes",
    f"**Constants:** MS {d['ns_per_cmp']['merge_sort']:.0f} ns vs QS {d['ns_per_cmp']['quick_sort']:.0f} ns per comparison – slicing, copying, calls are invisible to the model",
    "**Randomisation** removes order sensitivity, **not** the duplicate problem (theorem assumes distinct keys)",
    "**Failed prediction:** displaced keys break peeling runs; post-hoc explanation, to be tested"], size=16)

# 13 --------------------------------------------------------------- limitations
s = new_slide("Limitations, threats to validity and integrity",
              "One laptop, one interpreter, integer keys: the asymptotic classes and exact counts would carry over to other settings, but the constant factors and possibly the Merge versus Quick ranking would not, for example in C or with expensive string comparisons. "
              f"Laptop timing noise is real; I mitigated it but cannot remove it. The median relative IQR was {pct(d['rel_iqr_median'])}. "
              f"Memory used {cfg['mem_trials']} inputs instead of 20, a documented deviation. Capped configurations have at most six sizes. "
              "On integrity: all raw data, seeds and scripts are submitted, nothing was discarded, the failed prediction is reported, and the explanation for it is labelled as interpretation. (≈ 1 min)")
callout(s, Cm(1.5), Cm(3.3), Cm(15.2), Cm(13.8), "Threats to validity", [
    "**External:** one machine, CPython 3.15, int keys; constants and ranking may change elsewhere",
    f"**Internal:** OS noise; median relative IQR {pct(d['rel_iqr_median'])} (n ≥ 4,096)",
    "**Construct:** comparisons ≠ time ≠ RSS; reported separately",
    f"**Protocol deviation:** memory {cfg['mem_trials']} inputs, not 20",
    "**Caps:** quadratic configurations ≤ 6 sizes"], CORAL, 18)
callout(s, Cm(17.2), Cm(3.3), Cm(15.1), Cm(13.8), "Responsible research practice", [
    "Predictions and tests fixed before the full run",
    "Raw CSVs, seeds, environment record, scripts all submitted",
    "No runs removed; failures reported",
    "Interpretations labelled as such",
    "Algorithms credited to CLRS; no copied code",
    "AI use: Claude (Anthropic) helped draft code and text; references, tests and numbers checked [DRAFT: check GCTU policy]"], TEAL, 18)

# 14 --------------------------------------------------------------- conclusion
s = new_slide("Conclusion and future research",
              "To answer the research question: correctness never depended on size or distribution. Comparison counts followed theory exactly where it is exact and closely where it gives a mean, and distribution mattered only where theory says it should. "
              "Time reproduced the asymptotic classes, but constants come from CPython, which is why Quick Sort won on random input despite more comparisons. Memory separated the algorithms cleanly. "
              "Practically: randomised Quick Sort combines speed with insensitivity to order but not to duplicates; Merge Sort is the predictable choice at the cost of linear memory. "
              "The next step comes from my failed prediction: derive and test the cost of last-pivot Quick Sort with k random swaps, k fixed versus k proportional to n; and add three-way partitioning for duplicates. Thank you – I welcome your questions. (≈ 1 min)")
textbox(s, Cm(1.5), Cm(3.3), Cm(19), Cm(14), [
    "**Correctness:** unaffected by size or distribution",
    "**Comparisons:** exact where theory is exact; within a few % where it predicts a mean",
    "**Time:** classes visible (slopes ≈ 1.1 / ≈ 2); constants set by CPython – QS beats MS on random input " + f"({c1q['speed_range'][0]:.1f}–{c1q['speed_range'][1]:.1f}×) despite more comparisons",
    f"**Memory:** MS ≈ 8 B/element vs QS ≈ 1 KB",
    "**Randomised QS:** fast and order-insensitive, but not duplicate-safe (Lomuto)"], size=20, spacing=10)
callout(s, Cm(21.5), Cm(3.3), Cm(10.8), Cm(13.8), "Next research question", [
    "What is the expected comparison count of last-pivot Quick Sort on sorted input with **k random transpositions**, as a function of n and k?",
    "Test: k fixed vs k ∝ n",
    "Then: 3-way partitioning on the duplicate family"], NAVY, 18)

# 15 --------------------------------------------------------------- references
s = new_slide("Selected references",
              "These are the main sources; the full APA list of 32 references is in the paper. All DOIs were checked against Crossref. I am happy to take questions.")
from litdata import SOURCES
_src = {k[0]: k[1] for k in SOURCES}
refs = [_src[k].replace("*", "") for k in ["Bentley1993", "Cormen2009", "Flajolet1994", "Hoare1962", "Johnson2002",
                                           "Kalibera2013", "McDiarmid1996", "McGeoch2012", "Sedgewick1977a",
                                           "Sedgewick1977b", "Wild2015"]]
textbox(s, Cm(1.5), Cm(3.2), Cm(30.8), Cm(14.5), refs, size=14, bullets=False, spacing=5)

name = "CICS723_Presentation_MergeSort_QuickSort.pptx"
prs.save(OUT / name)
print("saved", OUT / name, "slides:", len(prs.slides))
