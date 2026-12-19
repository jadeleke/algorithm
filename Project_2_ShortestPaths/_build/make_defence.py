"""Oral defence study guide for Project 2 (Word). Run make_paper.py first (verdicts.json).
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
SUMM = pd.read_csv(A / "time_summary.csv")
NSUP = sum(v["ok"] for v in V.values()); FAILED = [k for k, v in V.items() if not v["ok"]]
NEG = S["neg_family_dijkstra"]; ERR = {int(k): v for k, v in S["P4"]["error_rate_by_H"].items()}
P1, P2, P3, P11, P12 = S["P1"], S["P2"], S["P3"], S["P11"], S["P12"]
NMAX = 2 ** max(max(v) for v in CFG["families"].values())
J = "justify"
doc = new_document(body_size=10.5, margins_cm=2.2, header_text="CICS 723 Project 2: Oral Defence Study Guide")
P = lambda t: para(doc, t, align=J, after=5)
H = lambda t, l=1: doc.add_heading(t, level=l)


def med(fam, a, e):
    r = SUMM[(SUMM.family == fam) & (SUMM.algorithm == a) & (SUMM.exponent == e)]
    return None if r.empty else float(r.t_median_ms.iloc[0])


ms = lambda x: "capped" if x is None else (f"{x:.3g} ms" if x < 1000 else f"{x / 1000:.2f} s")
e = max(int(x) for x in SUMM[SUMM.family == "rand"].exponent.unique())
dk = [r["dk_over_lazy_time"] for r in P12["rows"]]

p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Oral Defence Study Guide**", size=16, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Dijkstra’s Algorithm versus Bellman–Ford in Python: Correctness Boundaries, Operation Counts and Empirical Performance", size=10.5, align="center", italic=True, after=2)
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012", size=9, align="center", after=8)
P("**How to use this guide.** Read the plain-language explainer first if any idea feels unfamiliar. Then practise the two-minute summary aloud until you can give it without notes. For each question below, cover the answer, answer aloud, and compare. The answers are written to be explained in your own words, not memorised. Every number comes from the analysis files of the final run. If you are asked something not covered here, use this structure: what the theory says, what I measured, and what the study does not show.")

H("1. Two-minute summary")
P(f"I compared Dijkstra’s algorithm and the Bellman–Ford algorithm for single-source shortest paths, in three implementations each, in theory and in Python. Dijkstra settles vertices greedily and needs non-negative weights; Bellman–Ford keeps relaxing every arc, handles negative weights and detects negative cycles, but costs up to *n* × *m*. From Cormen et al. (2009) and my own lemmas I proved correctness, derived exact counts, such as (*n* − 1)*m* arc checks for the textbook Bellman–Ford and at most *h* + 1 passes for the early-stopping version, where *h* is the hop depth, and showed that on graphs without negative cycles Dijkstra’s errors are always overestimates. I fixed twelve predictions before the experiment, then measured {S['counts']['graphs_time']:,} seeded graphs from five families of up to {NMAX:,} vertices, a sweep over the share of negative arcs, and graphs with planted negative cycles, checking every run against SciPy. Correctness followed the theory exactly: all algorithms were right on non-negative graphs, Dijkstra was wrong on {NEG['wrong_instances']:,} of {NEG['instances']:,} runs with about 16% negative arcs and always too high, and Bellman–Ford found every negative cycle. Every exact count matched. Heap Dijkstra was fastest, about {ms(med('rand', 'dijkstra_lazy', e))} on {2 ** e:,}-vertex random graphs, and the textbook Bellman–Ford hit the time cap early, but the early-stopping and queue-based versions were far closer than *nm* suggests because hop depth, not *n*, drives their work. {NSUP} of 12 predictions were supported" + (f"; {', '.join(FAILED)} {'was' if len(FAILED) == 1 else 'were'} not, and I explain why." if FAILED else "."))

H("2. Key numbers")
table(doc, ["Quantity", "Value"], [
    ["Families; sizes", f"rand, grid, dense, neg, chain; n up to {NMAX:,}; {CFG['time_trials']} graphs per size"],
    ["Runs correct (non-negative)", f"{P1['nonneg_correct']:,} / {P1['nonneg_runs']:,}"],
    ["Dijkstra wrong on neg family", f"{NEG['wrong_instances']:,} / {NEG['instances']:,} runs; median {100 * NEG['wrong_vertex_frac_median']:.1f}% of vertices wrong"],
    ["Smallest signed Dijkstra error", f"{P2['neg_family_min_signed']} (neg), {P2['sweep_min_signed']} (sweep): always > 0"],
    ["Sweep error rate", "; ".join(f"H = {h}: {100 * ERR[h]:.0f}%" for h in (0, 1, 10, 100, max(ERR)) if h in ERR)],
    ["Negative cycles detected", f"BF {P3['bf_detected']}/{P3['bf_instances']}; Dijkstra {P3['dijkstra_detected']}"],
    [f"Median time, rand n = {2 ** e:,}", ", ".join(f"{n_} {ms(med('rand', k, e))}" for n_, k in (("D-LAZY", "dijkstra_lazy"), ("BF-FIFO", "bellman_ford_fifo"), ("BF-EARLY", "bellman_ford_early")))],
    ["D-DK / D-LAZY time", f"{min(dk):.2f}–{max(dk):.2f}"],
    ["Caps", f"{len(S['caps'])} configurations stopped at the 5 s rule: " + "; ".join(f"{c['algorithm']} on {c['family']} after 2^{int(c['last_exponent'])}" for c in S["caps"])],
    ["Predictions", f"{NSUP} of 12 supported" + (f"; not supported: {', '.join(FAILED)}" if FAILED else "")],
], [5.0, 11.6], size=9)

QA = []
q = lambda c, qq, a: QA.append((c, qq, a))
q("A. Scope", "What is your research question and why does it matter?",
  "How Dijkstra and Bellman–Ford compare in Python in correctness, exact operation counts, time and memory, how that depends on graph structure and negative weights, and how well the theory predicts it. It matters because the choice between them is a real engineering decision (routing, arbitrage detection, Johnson’s algorithm), and the textbook comparison is stated for an abstract machine; in Python, what runs in C and how early an algorithm can stop change the picture.")
q("A. Scope", "What is your contribution? Isn’t this textbook material?",
  "It is a careful comparative replication, which the course guide allows. The contributions are: own lemmas (early stopping, the pass bound min(n − 1, h + 1), soundness and completeness of the FIFO cycle counter, and that Dijkstra’s errors are overestimates); exact counts tested by equality on every run; a dose–response sweep relating the share of negative arcs to Dijkstra’s errors; and predictions fixed before the run, with failures reported.")
q("A. Scope", "Why six implementations instead of two?",
  "Because ‘Dijkstra’ and ‘Bellman–Ford’ each name a family. The textbook versions are the theory’s object, but no one uses textbook Bellman–Ford in practice, and the priority queue decides Dijkstra’s cost. Three of each let me separate algorithmic effects from implementation effects.")
q("B. Algorithms", "Explain relaxation and the two properties your proofs use.",
  "RELAX(u, v) lowers v.d to u.d + w(u, v) if that is smaller. The upper-bound property: v.d is never below the true distance and never changes once equal. The path-relaxation property: if the arcs of a shortest path are relaxed in order, with anything in between, the last vertex gets the right label. Both are in CLRS §24.5.")
q("B. Algorithms", "Prove Bellman–Ford correct in one minute.",
  "A shortest simple path has at most n − 1 arcs. Pass i relaxes every arc, including the i-th arc of that path, after the earlier ones were relaxed in earlier passes, so by path relaxation all labels are correct after n − 1 passes. If a negative cycle is reachable and the final check passed on all its arcs, adding v.d ≤ u.d + w(u, v) around the cycle gives 0 ≤ w(cycle) < 0, a contradiction.")
q("B. Algorithms", "Why is stopping after a quiet pass safe? (Lemma 3)",
  "A pass with no change certifies the triangle inequality on every arc. The summation argument then rules out reachable negative cycles, and induction along any shortest path shows v.d ≤ δ(s, v); with the upper-bound property that gives equality.")
q("B. Algorithms", "What is hop depth and why does it matter? (Lemma 4)",
  "h is the largest number of arcs on any shortest path (choosing the shortest path with fewest arcs for each vertex). After pass i every vertex whose shortest path has at most i arcs is final, so pass h + 1 changes nothing and BF-EARLY stops after at most min(n − 1, h + 1) passes. On random sparse graphs h is small, so BF-EARLY is fast; on grids h ≈ 2√n; on the reverse chain h = n − 1.")
q("B. Algorithms", "How does BF-FIFO detect a negative cycle, and why is that sound?",
  "Each vertex carries cnt[v], the number of arcs of the walk that produced its current label. If cnt[v] reaches n, that walk repeats a vertex, and the later visit lowered that vertex’s label, so the loop between visits has negative weight: sound. If a negative cycle is reachable the queue never empties and labels keep falling; there are only finitely many walks with fewer than n arcs, so the counter must eventually reach n: complete.")
q("B. Algorithms", "Where exactly does Dijkstra’s proof need non-negative weights?",
  "In CLRS Theorem 24.6, at one step: the first unsettled vertex y on a shortest path to the vertex u being settled satisfies δ(s, y) ≤ δ(s, u) because the rest of the path from y to u has non-negative weight. With a negative arc later on the path, that inequality fails and u can be settled with too large a label. My four-vertex example shows it.")
q("B. Algorithms", "Why are Dijkstra’s errors always overestimates? (Corollary 7)",
  "Every finite label is the weight of a real walk from s (Lemma 1, by induction on relaxations), and with no negative cycle the shortest walk weight is δ(s, v). So v.d ≥ δ(s, v) always. Dijkstra never reports a route that does not exist; it reports a real one that is not the shortest. " +
  f"In the experiment the smallest signed error was {P2['neg_family_min_signed']} on the neg family and {P2['sweep_min_signed']} in the sweep.")
q("B. Algorithms", "How did you generate negative arcs without negative cycles?",
  "Johnson’s potential trick in reverse: draw h(v) uniformly from 0..H and set w′(u, v) = w(u, v) + h(u) − h(v). Around any cycle the h terms cancel, so every cycle keeps its original positive weight (Lemma 8). Arcs going ‘uphill’ in h become cheaper, some negative. I derived the exact probability of a negative arc from the triangular distribution of h(u) − h(v): 16.34% at H = 100, and the measured shares matched.")
q("C. Complexity", "State the running times and where they come from.",
  "BF-CLRS Θ(nm): n − 1 passes over m arcs, exactly (n − 1)m checks. BF-EARLY O(nm) worst case but (h + 1)m on a graph of hop depth h. BF-FIFO O(nm), in practice about (h + 1) rounds of scans. Dijkstra with a binary heap O((n + m) lg n): each vertex extracted once, each arc relaxed once, each heap operation O(lg n). Array Dijkstra O(n² + m): n scans of an n-array.")
q("C. Complexity", "Why did you predict log–log slopes rather than times?",
  "Because absolute times depend on the machine, but how time scales with n is what the asymptotic bound predicts. A slope of about 1 means doubling n doubles time; about 2 means it quadruples. I fitted log₂(median time) against log₂ n and required the 95% bootstrap interval to lie inside the predicted range.")
q("C. Complexity", "Lazy deletion lets the heap hold up to m entries. Does that change the bound?",
  "No: a heap of size up to m costs O(lg m) per operation and lg m ≤ 2 lg n for simple graphs, so it is still O(m lg n). It can change memory: up to 1 + m tuples instead of n entries. I predicted D-LAZY would therefore use more peak memory, but on my sparse graphs it used less, because few stale entries accumulate in practice while D-DK allocates its heap and index arrays for all n vertices. That part of P12 failed, and I report it.")
q("D. Experiment", "Why these graph families?",
  "Each isolates something: rand is the sparse average case; grid has large hop depth, hard for pass-based Bellman–Ford; dense has m ≈ n²/4, where the array Dijkstra should win in theory; neg has negative arcs but no negative cycles; the reversed chain is the adversarial case for Bellman–Ford. The sweep varies one dial, H, and the planted cycles test detection.")
q("D. Experiment", "How do you know your answers are right?",
  "Every run is compared with SciPy’s compiled shortest_path (Dijkstra for non-negative graphs, Johnson otherwise), which also detects negative cycles independently. The 123 unit tests also check CLRS worked examples, brute force on tiny graphs and hundreds of random graphs against the oracle.")
q("D. Experiment", "Why separate runs for time, memory and counts?",
  "Instruments change what they measure: tracemalloc slows allocation heavily, and counters add work. Timing runs use the same code with counters arranged to stay out of inner loops; the ablation measured the remaining overhead. Memory comes from separate runs on the same regenerated graphs.")
q("D. Experiment", "What is the cap and does it bias anything?",
  f"After each size the runner predicts the next median from the growth so far; if it exceeds {CFG['cap_s']:.0f} s, that configuration stops and the reason is logged. Only the slow configurations were stopped, so their curves are shorter, and some slopes could not be estimated. Nothing is hidden: caps.csv and the paper list every stop.")
q("D. Experiment", "How do you control noise?",
  f"Garbage collector off during each timed call, one warm-up call per algorithm, the order of algorithms shuffled per graph, {CFG['time_trials']} graphs per size, medians with IQR and bootstrap intervals. Noise on a desktop operating system cannot be removed entirely; it is listed as a threat.")
q("E. Results", "Which result surprised you most?",
  "How close the practical Bellman–Ford variants came to Dijkstra on random graphs. The bounds say nm against m lg n, but BF-EARLY and BF-FIFO only need about hop-depth-many rounds, and the hop depth of random sparse graphs grows slowly. The second surprise is how steep Dijkstra’s error curve is: a few per cent of negative arcs is already enough to break most graphs.")
q("E. Results", "Does your experiment confirm the textbook claim that Dijkstra is faster?",
  f"Against the textbook Bellman–Ford, yes, by orders of magnitude; it hit the cap at small sizes. Against the practical variants, D-LAZY had the lower median in {P11['lazy_faster']} of {P11['comparisons']} comparisons, with non-overlapping IQRs in {P11['no_overlap']}. So the claim holds, but its margin depends on which Bellman–Ford you mean.")
q("E. Results", "Why was the textbook DECREASE-KEY heap slower than heapq?",
  f"Language, not algorithm. D-DK does fewer heap operations, but each is Python bytecode, while heapq’s push and pop run in C. The ratio was {min(dk):.2f}–{max(dk):.2f}. In a compiled language the comparison could reverse; I state that this result is about CPython.")
if FAILED:
    q("E. Results", f"Prediction{'s' if len(FAILED) > 1 else ''} {', '.join(FAILED)} failed. Doesn’t that weaken your study?",
      "No. The predictions were fixed before the run with explicit criteria, so a failure is informative. " + " ".join(f"{k} ({V[k]['text']}): {V[k]['evidence']}." for k in FAILED) + " The paper explains each failure and does not change the criterion afterwards.")
q("F. Validity", "What are the main threats to validity?",
  "Internal: timing noise and counter overhead (measured by ablation). Construct: synthetic graphs with integer weights 1–100; real road networks differ. External: one machine, one CPython version, n up to 2^16. Conclusion: capped curves rest on fewer sizes.")
q("F. Validity", "Could someone reproduce your results?",
  "Yes. Every graph is regenerated from a recorded seed (5242026·10⁶ + family·10⁴ + exponent·100 + trial). The environment record lists Python, packages, CPU and git commit; the README gives the three commands; the raw CSVs are in the ZIP.")
q("F. Validity", "Did you use AI, and how did you make sure the work is yours?",
  "[Answer honestly, matching your AI-use declaration. For example: an AI assistant helped draft code and text; I checked the derivations, ran the tests and experiments on my machine, verified each reference against its DOI, and every number in the paper is generated by script from the raw data.]")
q("G. Extensions", "What would you do next?",
  "Road networks and real graphs; Johnson’s algorithm, which uses Bellman–Ford once and then Dijkstra from every vertex; a compiled implementation to separate algorithm from interpreter; and a comparison with the 2025 result of Duan et al. that breaks the sorting barrier for directed shortest paths.")
q("G. Extensions", "When would you use each algorithm in practice?",
  "Non-negative weights: Dijkstra with a binary heap (heapq with lazy deletion in Python). Negative weights possible: a queue-based Bellman–Ford with a cycle counter, or Johnson’s reweighting if many sources are needed. Never the textbook n − 1-pass version except for teaching.")

cat = None
H("3. Likely questions and model answers")
for c, qq, a in QA:
    if c != cat:
        H(c, 2); cat = c
    para(doc, f"**Q. {qq}**", align=J, after=2)
    para(doc, a, align=J, after=7, indent_cm=0.5)

H("4. Defence tips")
for t in ["Open with the research question and the one-sentence answer; details come when asked.",
          "When a number is asked for, give it with its unit and where it comes from (paper section or file).",
          "If you do not know, say what the theory implies, what you measured, and that the rest is outside the study.",
          "Point to the predictions table: it shows what was fixed in advance and what failed.",
          "Keep the counterexample figure ready: it explains Dijkstra’s failure in thirty seconds."]:
    bullet(doc, t)

doc.core_properties.title = "CICS 723 Project 2 oral defence study guide"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P2_Oral_Defence_Study_Guide.docx")
print("saved defence guide;", len(QA), "questions")
