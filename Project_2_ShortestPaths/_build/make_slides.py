"""Build the Project 2 defence deck (14 slides, speaker notes). Run make_paper.py first (it writes verdicts.json).
Usage: python make_slides.py <results_run_dir> <output_dir> <theory_fig_dir>"""
import json
import sys
from pathlib import Path

import pandas as pd
from pptx.util import Cm

from slidekit import Deck, NAVY, TEAL, CORAL

RUN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); TFIG = Path(sys.argv[3])
A = RUN / "analysis"; F = RUN / "figures"
S = json.load(open(A / "summary.json")); V = json.load(open(A / "verdicts.json", encoding="utf-8"))
ENV = json.load(open(RUN / "environment.json")); CFG = ENV["config"]
SUMM = pd.read_csv(A / "time_summary.csv")
NSUP = sum(v["ok"] for v in V.values())
NEG = S["neg_family_dijkstra"]; ERR = {int(k): v for k, v in S["P4"]["error_rate_by_H"].items()}
P1, P3, P11, P12 = S["P1"], S["P3"], S["P11"], S["P12"]
NMAX = 2 ** max(max(v) for v in CFG["families"].values())


def med(fam, a, e):
    r = SUMM[(SUMM.family == fam) & (SUMM.algorithm == a) & (SUMM.exponent == e)]
    return None if r.empty else float(r.t_median_ms.iloc[0])


def ms(x):
    return "capped" if x is None else (f"{x:.3g} ms" if x < 1000 else f"{x / 1000:.2f} s")


D = Deck("CICS 723  •  Dijkstra vs Bellman–Ford in Python  •  Adeleke Joseph")
W = D.W

# 1
D.title_slide("Dijkstra’s Algorithm versus Bellman–Ford in Python", "Correctness boundaries, operation counts and empirical performance",
              ["Adeleke Joseph  •  Student ID: 2627600012", "PhD [programme]  •  CICS 723: Advanced Data Structures and Algorithms",
               "Ghana Communication Technology University", "[Presentation date]"],
              "Good [morning/afternoon]. My name is Adeleke Joseph. My project compares the two classic single-source shortest-path algorithms, Dijkstra and Bellman–Ford, "
              "in three implementations each, both in theory and in Python. I will cover the question, the algorithms and proofs, the predictions, the experiment, the results and what they mean. (≈ 30 s)")

# 2
s = D.slide("Problem, research question and objectives",
            "The problem: from one source, find the cheapest route to every vertex. Dijkstra is fast but assumes no negative weights. Bellman–Ford allows negative weights and detects negative cycles, "
            "but its worst case is n times m. The textbook says a good Dijkstra is faster. My question asks where exactly each is correct, how their work and time compare in Python, and how well the theory predicts that. "
            "Three objectives: theory, measurement, honest comparison. (≈ 1 min)", "Week 5: shortest paths")
D.textbox(s, Cm(1.5), Cm(3.2), Cm(30.5), Cm(4.4), [
    "**Research question.** How do Dijkstra’s algorithm and the Bellman–Ford algorithm compare in Python in correctness, exact operation counts, running time and memory, how does this depend on graph structure and on negative weights, and how closely does the measured behaviour follow the theory?"], size=19, bullets=False)
D.callout(s, Cm(1.5), Cm(8), Cm(9.6), Cm(8.4), "O1  Theory", ["CLRS pseudocode, correctness proofs", "Own lemmas: early stop, pass bound, FIFO detection, overestimates", "Exact counts → 12 predictions"], NAVY, 17)
D.callout(s, Cm(12.0), Cm(8), Cm(9.6), Cm(8.4), "O2  Measurement", ["6 implementations, 123 tests", f"5 graph families, n up to {NMAX:,}", "Negative-arc sweep, negative cycles", "Time, memory, counts separately"], TEAL, 17)
D.callout(s, Cm(22.5), Cm(8), Cm(9.8), Cm(8.4), "O3  Comparison", ["Predictions fixed before the run", "Each with a stated criterion", "Failures reported as failures"], CORAL, 17)

# 3
s = D.slide("Six implementations, one operation: RELAX",
            "Every algorithm only changes labels by relaxation: if going through u is cheaper, update v. They differ only in the order of relaxations. "
            "Three Bellman–Ford variants: the textbook n minus 1 passes; early stopping after a quiet pass; and a FIFO queue that only rescans vertices whose label dropped, with a counter for negative cycles. "
            "Three Dijkstra variants differ in the priority queue: heapq with lazy deletion, a hand-written indexed heap with DECREASE-KEY as in CLRS, and a plain array. (≈ 1 min 15 s)")
D.code(s, Cm(1.5), Cm(3.3), Cm(15.5), Cm(13.6), [
    "RELAX(u, v):  if u.d + w(u,v) < v.d:", "                 v.d = u.d + w(u,v); v.pi = u", "",
    "BELLMAN-FORD:  repeat n-1 times:", "                 RELAX every arc", "               check every arc once more", "",
    "DIJKSTRA:  while Q not empty:", "             u = EXTRACT-MIN(Q); settle u", "             RELAX every arc out of u"], 15)
D.table(s, Cm(17.8), Cm(3.5), Cm(14.6), [
    ["Name", "What it is", "Bound"],
    ["BF-CLRS", "Textbook, n − 1 passes", "Θ(nm)"],
    ["BF-EARLY", "Stop after a quiet pass", "O(nm), Ω(m)"],
    ["BF-FIFO", "Queue + cycle counter", "O(nm)"],
    ["D-LAZY", "heapq, lazy deletion", "O(m lg n)"],
    ["D-DK", "Indexed heap, DECREASE-KEY", "O(m lg n)"],
    ["D-ARR", "Array scan for the minimum", "O(n²)"]], [Cm(3.0), Cm(7.6), Cm(4.0)], 14, Cm(1.25))

# 4
s = D.slide("Correctness: where each algorithm is right",
            "Bellman–Ford is correct because a shortest path has at most n minus 1 arcs and each pass fixes one more arc of every path; the extra check finds negative cycles. "
            "My lemmas: a quiet pass proves the labels final; passes are at most the hop depth plus one; and the FIFO counter reaches n exactly when a negative cycle exists. "
            "Dijkstra's proof uses non-negativity at one step. The four-vertex example shows the failure: vertex 1 is settled too early. "
            "Corollary 7: every label is the cost of a real walk, so Dijkstra's errors are always overestimates. (≈ 1 min 30 s)")
D.picture(s, TFIG / "T2_counterexample.png", Cm(1.3), Cm(3.4), w=Cm(14.5))
D.textbox(s, Cm(16.5), Cm(3.3), Cm(16), Cm(14), [
    "**Theorem 2** (CLRS 24.4): BF correct after n − 1 passes; detects reachable negative cycles",
    "**Lemma 3**: a pass with no change ⇒ labels final, no negative cycle",
    "**Lemma 4**: BF-EARLY passes ≤ min(n − 1, h + 1), h = hop depth",
    "**Lemma 5**: FIFO counter cnt[v] ≥ n ⇔ negative cycle",
    "**Theorem 6** (CLRS 24.6): Dijkstra correct if all w ≥ 0",
    "**Corollary 7**: without negative cycles, Dijkstra’s errors are **overestimates**",
    "**Lemma 8**: w + h(u) − h(v) never creates a negative cycle"], size=16, spacing=8)

# 5
s = D.slide("Method: families, protocol and 12 predictions",
            "Five graph families target different cases: random sparse, grids with large hop depth, dense graphs, random graphs with negative arcs made by potentials, and a reverse chain that is adversarial for Bellman–Ford. "
            "Plus a sweep over the share of negative arcs and graphs with a planted negative cycle. Twenty seeded graphs per size, shuffled order, garbage collector off, separate memory runs, a five-second cap, and every run checked against SciPy. "
            "Twelve predictions with criteria were fixed before the confirmatory run. (≈ 1 min 15 s)")
D.textbox(s, Cm(1.5), Cm(3.3), Cm(15.5), Cm(14), [
    "**rand**: m = 4n random arcs", "**grid**: √n × √n, hop depth ≈ 2√n", "**dense**: G(n, 0.25)", "**neg**: rand + potentials, ≈ 16% negative arcs",
    "**chain**: reversed path, worst case for BF", f"**sweep**: H = 0 … 1000, {CFG['sweep_trials']} graphs each", f"**negcyc**: planted −1 cycle",
    f"{CFG['time_trials']} graphs per size; seeds recorded; oracle = SciPy"], size=16, spacing=6)
D.table(s, Cm(17.5), Cm(3.4), Cm(15), [["#", "Prediction (fixed in advance)"]] + [[k, V[k]["text"]] for k in list(V)[:12]], [Cm(1.4), Cm(13.6)], 11, Cm(1.05))

# 6
s = D.slide("Result 1: correctness boundaries",
            f"All six algorithms were correct on all {P1['nonneg_runs']:,} non-negative runs, and all Bellman–Ford variants on all negative runs. "
            f"With about 16 percent negative arcs, Dijkstra was wrong on {NEG['wrong_instances']:,} of {NEG['instances']:,} runs, and every wrong label was too high, as Corollary 7 says. "
            f"The sweep shows how quickly this happens: at H = 0 or 1 no errors; at H = 100 {100 * ERR[100]:.0f} percent of graphs had a wrong label. "
            f"Bellman–Ford detected {P3['bf_detected']} of {P3['bf_instances']} negative cycles; Dijkstra none. (≈ 1 min 30 s)")
D.picture(s, F / "R6_sweep_errors.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.callout(s, Cm(20.8), Cm(3.4), Cm(11.6), Cm(13.6), "What we saw", [
    f"**{P1['nonneg_correct']:,}/{P1['nonneg_runs']:,}** non-negative runs correct",
    f"Dijkstra wrong on **{NEG['wrong_instances']:,}/{NEG['instances']:,}** neg runs",
    "Every Dijkstra error an **overestimate**",
    f"H = 100: **{100 * ERR[100]:.0f}%** of graphs wrong",
    f"Negative cycles: BF **{P3['bf_detected']}/{P3['bf_instances']}**, Dijkstra **{P3['dijkstra_detected']}**"], TEAL, 16)

# 7
s = D.slide("Result 2: exact counts and hop depth",
            "Every count I could predict exactly matched on every run: n minus 1 times m checks for the textbook Bellman–Ford, Dijkstra's arc scans, and all chain counts. "
            "The pass bound held on every graph. The figure is the key to the timing results: on random graphs BF-EARLY needs only a few dozen passes, because shortest paths have few arcs; "
            "on grids it grows like square root of n, and on the chain like n. Hop depth, not n, decides Bellman–Ford's real cost. (≈ 1 min)")
D.picture(s, F / "R7_passes.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.callout(s, Cm(20.8), Cm(3.4), Cm(11.6), Cm(13.6), "Exact on every run", [
    f"(n − 1)m checks: **{S['P6']['bf_clrs_rows']:,}** BF-CLRS runs",
    f"Chain counts: **{S['P7']['rows_checked']:,}** runs",
    f"Pass bound: **{S['P8']['ok_count']:,}/{S['P8']['instances']:,}** graphs",
    "Passes track **h**, not n"], NAVY, 16)

# 8
e = max(int(x) for x in SUMM[SUMM.family == "rand"].exponent.unique())
s = D.slide("Result 3: running time",
            f"On random sparse graphs heap Dijkstra was the fastest: about {ms(med('rand', 'dijkstra_lazy', e))} at n = {2 ** e:,}. "
            "The textbook Bellman–Ford hit the five-second cap at small sizes, exactly as n times m predicts. "
            f"But the practical variants were much closer: BF-FIFO {ms(med('rand', 'bellman_ford_fifo', e))} and BF-EARLY {ms(med('rand', 'bellman_ford_early', e))}. "
            "So the textbook ranking holds against the textbook algorithm, but the practical gap is far smaller than the bounds suggest. (≈ 1 min 30 s)")
D.picture(s, F / "R1_time_rand.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.table(s, Cm(20.8), Cm(3.6), Cm(11.6), [["Algorithm", f"n = {2 ** e:,}"]] + [[a, ms(med("rand", k, e))] for a, k in
        (("D-LAZY", "dijkstra_lazy"), ("D-DK", "dijkstra_indexed"), ("D-ARR", "dijkstra_array"), ("BF-FIFO", "bellman_ford_fifo"),
         ("BF-EARLY", "bellman_ford_early"), ("BF-CLRS", "bellman_ford"))], [Cm(5.6), Cm(6.0)], 15, Cm(1.2))
D.textbox(s, Cm(20.8), Cm(12.6), Cm(11.6), Cm(4.5), [f"D-LAZY beat every BF variant in **{P11['lazy_faster']}/{P11['comparisons']}** comparisons (non-overlapping IQRs: {P11['no_overlap']})"], size=15, bullets=False)

# 9
rows12 = P12["rows"]
s = D.slide("Result 4: heaps, density and language effects",
            "The textbook indexed heap with DECREASE-KEY was slower than heapq with lazy deletion in 31 of 34 configurations, and level only on dense graphs, because heapq runs in C. "
            "I predicted lazy deletion would cost more memory; on sparse graphs it did not, because few stale entries accumulate. On dense graphs the RAM model favours the array version; the figure shows what happened in Python. "
            "These results are about CPython as much as about the algorithms, and I say so in the paper. (≈ 1 min)")
D.picture(s, F / "R3_time_dense.png", Cm(1.2), Cm(3.2), w=Cm(19))
D.callout(s, Cm(20.8), Cm(3.4), Cm(11.6), Cm(13.6), "Priority queues", [
    f"D-DK / D-LAZY time: **{min(r['dk_over_lazy_time'] for r in rows12):.2f}–{max(r['dk_over_lazy_time'] for r in rows12):.2f}×**",
    "heapq is C; the indexed heap is Python",
    "Predicted: lazy heap needs more memory. **Not so** on sparse graphs",
    "Use **heapq + settled set** in Python"], CORAL, 16)

# 10
s = D.slide(f"Predictions: {NSUP} of 12 supported",
            "Here is the full scorecard. Correctness, exact counts and the overestimate property were supported without exception. "
            "Where a prediction failed, the slide and paper give the evidence and the reason; I fixed the criteria in advance and did not change them. (≈ 1 min)")
D.table(s, Cm(1.5), Cm(3.2), Cm(30.8), [["#", "Prediction", "Evidence", "Verdict"]] +
        [[k, v["text"], v["evidence"], "Supported" if v["ok"] else "Not supported"] for k, v in V.items()],
        [Cm(1.4), Cm(13.4), Cm(11.0), Cm(5.0)], 11, Cm(1.1))

# 11
s = D.slide("Discussion and threats to validity",
            "Three points. First, the correctness boundary is sharp: there is no safe 'slightly negative' regime for Dijkstra. Second, exact counts held, but time grew faster than the RAM model predicts, probably because memory access slows as data outgrow the caches, and the ranking also depends on hop depth and on what runs in C. "
            "Third, a practical message: use Dijkstra with heapq when weights are non-negative; otherwise a queue-based Bellman–Ford is far better than the textbook one. "
            "Threats: timing noise, synthetic graphs, one machine and one Python version, and the cap truncating the slowest curves. (≈ 1 min 15 s)")
D.callout(s, Cm(1.5), Cm(3.4), Cm(15), Cm(13.6), "What it means", [
    "Dijkstra is **unsafe with any negative arcs**, but errs upwards", "Counts exact; **time grew faster** than the RAM model (likely caches)",
    "Textbook ranking holds; the **margin** depends on variant and language", "Python: heapq + lazy deletion; BF-FIFO for negative weights"], TEAL, 16)
D.callout(s, Cm(17.3), Cm(3.4), Cm(15), Cm(13.6), "Threats to validity", [
    "**Internal:** OS timing noise (medians, shuffling, warm-up)", "**Construct:** synthetic graphs, integer weights 1–100",
    "**External:** one machine, one CPython version", "**Conclusion:** capped curves have fewer sizes"], CORAL, 16)

# 12
s = D.slide("Conclusion and future work",
            "To conclude: correctness followed the proofs exactly, every exact count matched, Dijkstra's errors were always overestimates, and heap Dijkstra was fastest, "
            "but the practical Bellman–Ford variants were much closer than the worst case suggests because hop depth drives their work. "
            "Future work: real road networks, Johnson's algorithm, a compiled implementation, and the new sorting-barrier result of Duan and colleagues. Thank you; I welcome your questions. (≈ 1 min)")
D.textbox(s, Cm(1.5), Cm(3.4), Cm(30.5), Cm(9), [
    "Correctness followed the proofs exactly; Dijkstra’s errors were always **overestimates**",
    "Every exact count matched: (n − 1)m checks, chain counts, pass bound",
    "Heap Dijkstra fastest; BF-EARLY / BF-FIFO far closer than Θ(nm) suggests (**hop depth**)",
    "In Python, `heapq` with lazy deletion beats the textbook DECREASE-KEY heap",
    f"**{NSUP} of 12** pre-registered predictions supported"], size=19, spacing=10)
D.callout(s, Cm(1.5), Cm(12.6), Cm(30.8), Cm(4.4), "Future work", ["Road networks and real graphs  •  Johnson’s reweighting  •  compiled implementation  •  Duan et al. (2025) sorting-barrier algorithm"], NAVY, 16)

# 13
s = D.slide("Key references",
            "These are the main sources; the paper has the full verified list in APA 7 style. I am happy to take questions. ")
from litdata import BY_KEY
D.textbox(s, Cm(1.5), Cm(3.3), Cm(30.8), Cm(14), [BY_KEY[k]["apa"].replace("*", "") for k in (
    "Bellman (1958)", "Cherkassky et al. (1996)", "Cormen et al. (2009)", "Dijkstra (1959)", "Duan et al. (2025)",
    "Fredman & Tarjan (1987)", "Johnson, D. B. (1977)", "Virtanen et al. (2020)")], size=12, spacing=5)

D.save(OUT / "CICS723_2627600012_Slides_ShortestPaths.pptx")
print("slides:", D.n)
