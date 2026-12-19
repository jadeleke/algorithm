"""Plain-language explainer of Project 2 for a beginner (Word).
Usage: python make_explainer.py <results_run_dir> <output_dir> <theory_fig_dir>"""
import json
import sys
from pathlib import Path

import pandas as pd

from docgen import new_document, para, bullet, table, figure, NAVY

RUN = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True); TFIG = Path(sys.argv[3])
A = RUN / "analysis"
S = json.load(open(A / "summary.json"))
SUMM = pd.read_csv(A / "time_summary.csv")
J = "justify"
doc = new_document(body_size=11, margins_cm=2.4, header_text="CICS 723 Project 2: Plain-Language Explainer")
P = lambda t: para(doc, t, align=J, after=6)
H = lambda t, l=1: doc.add_heading(t, level=l)
B = lambda t: bullet(doc, t)


def tm(fam, alg, e):
    r = SUMM[(SUMM.family == fam) & (SUMM.algorithm == alg) & (SUMM.exponent == e)]
    return None if r.empty else float(r.t_median_ms.iloc[0])


p = para(doc, "**Shortest Paths Explained Simply: Dijkstra, Bellman–Ford and What the Experiment Found**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "A beginner’s companion to the Project 2 term paper  |  Adeleke Joseph (2627600012)", size=9.5, align="center", italic=True, after=10)
P("This note explains the project without assuming a background in algorithms. Read it first, then the oral defence study guide, then the paper. Each section ends with a one-line “say it in the defence” sentence you can use when asked.")

H("1. The problem in one picture")
P("Think of a map of towns joined by one-way roads. Each road has a number on it: the cost of driving it (minutes, kilometres or money). You start in one town, called the **source**. For every other town you want the **cheapest total cost** of getting there, and the route that achieves it. That is the *single-source shortest-path* problem. In computing, towns are **vertices**, roads are **arcs** (directed edges), and the numbers are **weights**. We write *n* for the number of towns and *m* for the number of roads.")
P("Usually the weights are positive. Sometimes a road can have a **negative** weight, for example a road that pays you a refund, or a currency exchange that gains money. Negative roads are allowed, but a **negative cycle** (a loop of roads you could drive round forever, getting cheaper each time) makes the question meaningless, because there is then no cheapest route.")
para(doc, "*Say it in the defence:* “Given a weighted directed graph and a source, find the cheapest path cost to every vertex, or report a negative cycle if one can be reached.”", align=J, after=8)

H("2. The one move every algorithm makes: relaxation")
P("Every algorithm keeps a **best-known cost** for each town, written *d*[*v*]. At the start the source has 0 and every other town has ∞ (unknown). The only way a cost ever changes is a step called **relaxing** a road (*u* → *v*): “if going to *u* and then taking this road is cheaper than the best-known cost of *v*, update *v*.” In symbols: if *d*[*u*] + *w*(*u*, *v*) < *d*[*v*], set *d*[*v*] = *d*[*u*] + *w*(*u*, *v*) and remember that *v*’s best route comes from *u*.")
P("Two facts about relaxation do most of the work in the proofs. First, *d*[*v*] is always the cost of some real route, so it can never be *below* the true cheapest cost (the **upper-bound property**). Second, if the roads of a cheapest route are relaxed in the order they appear on the route, the last town ends up with the right cost (the **path-relaxation property**). The algorithms differ only in *which roads they relax, and in what order*.")
para(doc, "*Say it in the defence:* “All six implementations only ever change labels by relaxation; they differ in the order of relaxations.”", align=J, after=8)

H("3. Bellman–Ford: patient and general")
P("Bellman–Ford relaxes **every road**, in a fixed order, over and over. One sweep over all roads is a **pass**. A cheapest route never needs more than *n* − 1 roads, and each pass pushes correct costs at least one road further along every cheapest route, so after *n* − 1 passes every cost is correct. Then one extra check over all roads asks: “can anything still get cheaper?” If yes, there must be a negative cycle, and the algorithm says so. This is why Bellman–Ford handles negative weights: it never assumes a cost is final.")
P("The price is time: (*n* − 1) × *m* road checks, which grows like *n*^{2} on sparse maps. Two practical versions do less. **BF-EARLY** stops as soon as a pass changes nothing (nothing changing proves everything is final). **BF-FIFO** keeps a queue of towns whose cost just dropped and only re-examines roads leaving those towns; it detects a negative cycle by noticing that some best route has grown to *n* or more roads, which is only possible if it goes round a loop that keeps lowering the cost.")
para(doc, "*Say it in the defence:* “Bellman–Ford is correct for any weights because it keeps relaxing until nothing can improve; the textbook version always does n − 1 passes, the practical versions stop early.”", align=J, after=8)

H("4. Dijkstra: fast but needs non-negative roads")
P("Dijkstra’s algorithm is greedy. It keeps a set of **settled** towns whose costs are final. At each step it picks the unsettled town with the smallest best-known cost, declares it settled, and relaxes the roads leaving it. The key argument: if every road costs zero or more, no detour through an unsettled town can be cheaper, because unsettled towns already cost at least as much and roads can only add. So the picked town really is final, and each road is examined only once. That makes Dijkstra fast.")
P("Picking the smallest cost quickly needs a **priority queue**. The project tests three: a plain list scanned every time (**D-ARR**, about *n*^{2} work), Python’s built-in `heapq` with “lazy deletion” (**D-LAZY**: when a cost drops, push a new entry and ignore the old one when it surfaces), and a hand-written heap that can lower an entry in place (**D-DK**, the textbook DECREASE-KEY design). With a heap, the work grows like (*n* + *m*) lg *n*, much slower than Bellman–Ford’s *n* × *m*.")
para(doc, "*Say it in the defence:* “Dijkstra settles vertices in order of distance; the proof needs non-negative weights at exactly one step: a path can’t get cheaper by going further.”", align=J, after=8)

H("5. Why Dijkstra goes wrong with a negative road")
figure(doc, TFIG / "T2_counterexample.png", "The four-town example from the project (also a unit test in the code).", 11.5)
P("In the example, Dijkstra settles town 1 at cost 1 and then town 3 at cost 2. Later it reaches town 2 (cost 3) and finds the road 2 → 1 with weight −3, which would make town 1 cost 0 and town 3 cost 1. But towns 1 and 3 are already settled, and Dijkstra never looks at a settled town again, so it reports 2 for town 3 when the truth is 1.")
P("The project proved a useful extra fact (Corollary 7 in the paper): on a map with negative roads but no negative cycle, Dijkstra’s wrong answers are always **too high**, never too low. The reason is the upper-bound property: every reported cost is the cost of a real route, so it cannot be cheaper than the cheapest one. The experiment checked this on every wrong answer.")
neg = S["neg_family_dijkstra"]
P(f"**How often does it go wrong?** On the main test family with negative roads (about {100 * neg['neg_share_mean']:.0f}% of roads negative, no negative cycles), Dijkstra gave at least one wrong distance on {neg['wrong_instances']} of {neg['instances']} maps; typically {100 * neg['wrong_vertex_frac_median']:.0f}% of the towns were wrong. A separate experiment turned up the share of negative roads gradually with a single dial *H* (see Section 7).")
para(doc, "*Say it in the defence:* “Dijkstra never revisits a settled vertex, so a later negative arc cannot correct it; its errors are always overestimates.”", align=J, after=8)

H("6. How the project made negative roads without negative cycles")
P("To test negative weights fairly the maps must have negative roads but **no** negative cycle. The trick (from Johnson, 1977, used in reverse) is to give every town a random “height” *h* between 0 and *H*, and change each road’s weight to *w* + *h*(start) − *h*(end). Going round any loop, the heights cancel out, so every loop keeps its original positive cost: no negative cycle can appear. But individual roads that go “uphill” become cheaper and some become negative. The bigger *H*, the more negative roads; the exact expected share was calculated in advance (16.3% at *H* = 100) and matched the measurement.")

H("7. What the experiment found, in plain words")
p1, p3 = S["P1"], S["P3"]
P(f"**Correctness.** All six algorithms gave exactly the oracle’s answer on all {p1['nonneg_runs']:,} timed runs with non-negative weights, and the three Bellman–Ford versions were right on every run with negative weights. On the 150 maps with a hidden negative cycle, every Bellman–Ford run detected it ({p3['bf_detected']} of {p3['bf_instances']} runs); Dijkstra detected {p3['dijkstra_detected']}, as theory says it cannot.")
err = S["P4"]["error_rate_by_H"]
hs = sorted(int(k) for k in err)
P("**Dijkstra versus the share of negative roads.** " + "; ".join(f"*H* = {h}: {100 * err[str(h)]:.0f}% of maps wrong" for h in hs if h in (0, 1, 10, 50, 100, 1000)) + ". With no or almost no negative roads it is always right, and errors become common quickly as negative roads appear.")
e = max(int(x) for x in SUMM[SUMM.family == "rand"].exponent.unique())
L, F_, EA = tm("rand", "dijkstra_lazy", e), tm("rand", "bellman_ford_fifo", e), tm("rand", "bellman_ford_early", e)
P(f"**Speed.** On random sparse maps with {2 ** e:,} towns, the `heapq` Dijkstra took about {L:.0f} ms, the queue-based Bellman–Ford {F_:.0f} ms and the early-stopping Bellman–Ford {EA:.0f} ms; the textbook Bellman–Ford was so slow that it was stopped at much smaller sizes by the 5-second cap. So the textbook claim “a good Dijkstra beats Bellman–Ford” held against the textbook Bellman–Ford by a huge margin, but the practical Bellman–Ford versions are much closer than the theory’s *n* × *m* suggests, because on these maps cheapest routes use few roads and the algorithms stop early.")
d12 = S["P12"]
P(f"**Which priority queue?** The textbook DECREASE-KEY heap was slower than `heapq` with lazy deletion on every sparse map size (it was only level with it on the dense maps), because `heapq` is written in C while the hand-written heap runs in Python. I had predicted that lazy deletion would cost more memory because its heap keeps stale entries; on these sparse maps that was wrong, because few stale entries pile up while the textbook heap allocates its arrays for every town up front.")
P("**What this means.** Theory predicted correctness and every exact count perfectly. Growth rates were roughly right but several grew faster than the formulas said, probably because memory access gets slower as the data outgrow the processor’s caches; the paper reports these as failed predictions. But which program is faster in Python depends on more than the big-O formula: how much work runs in C, how early an algorithm can stop, and how long the cheapest routes are in roads.")

H("8. The proofs in plain language")
table(doc, ["Result", "What it says", "Why it is true (one line)"], [
    ["Theorem 2 (CLRS 24.4)", "Bellman–Ford is right after n − 1 passes and detects negative cycles", "Cheapest routes have ≤ n − 1 roads and each pass fixes one more road of every route"],
    ["Lemma 3", "Stopping after a quiet pass is safe", "If no road can improve anything, every cost already satisfies the triangle inequality"],
    ["Lemma 4", "Passes ≤ (most roads on any cheapest route) + 1", "Each pass fixes one more road along every cheapest route"],
    ["Lemma 5", "The FIFO counter finds a cycle exactly when one exists", "A route of n roads must repeat a town, and the repeat only happened because the loop was negative"],
    ["Theorem 6 (CLRS 24.6)", "Dijkstra is right when no road is negative", "Going further can’t make a route cheaper, so the smallest unsettled cost is final"],
    ["Corollary 7", "Dijkstra’s errors are overestimates", "Every reported cost is the cost of a real route"],
    ["Lemma 8", "The generator never makes a negative cycle", "Heights cancel around any loop"],
], [3.2, 5.8, 7.4], size=9)

H("9. Words to know")
table(doc, ["Term", "Meaning"], [
    ["Vertex, arc, weight", "Town, one-way road, cost of the road"],
    ["Source", "The starting vertex (vertex 0 here)"],
    ["Relaxation", "Checking whether a road gives a cheaper way to its end, and updating if so"],
    ["Pass", "One sweep of Bellman–Ford over every road"],
    ["Priority queue / heap", "A structure that hands back the smallest item quickly"],
    ["DECREASE-KEY", "Lowering an item’s priority inside the heap; `heapq` does not have it"],
    ["Lazy deletion", "Pushing a new copy instead of lowering, and skipping old copies later"],
    ["Hop depth h", "Most roads on any cheapest route; it decides how many passes Bellman–Ford needs"],
    ["Oracle", "Independent trusted answer (SciPy, written in C) used to check every run"],
    ["Log–log slope", "How fast time grows: about 1 means doubling n doubles time, about 2 means it quadruples"],
    ["Median, IQR", "Middle value of the 20 runs, and the range of the middle half"],
], [4.2, 12.2], size=9)

doc.core_properties.title = "CICS 723 Project 2 plain-language explainer"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P2_Plain_Language_Explainer.docx")
print("saved explainer")
