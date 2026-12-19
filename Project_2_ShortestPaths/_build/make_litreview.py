"""Phase 2: literature review (Word), literature matrix (xlsx) and verification log (csv) for Project 2.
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
doc = new_document(body_size=11, margins_cm=2.3, header_text="CICS 723 Literature Review, Project 2 (v1.0)")
p = para(doc, "Ghana Communication Technology University  |  CICS 723: Advanced Data Structures and Algorithms (PhD)", size=9, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
p = para(doc, "**Single-Source Shortest Paths: Dijkstra, Bellman–Ford and the Evidence on Their Practice**", size=15, align="center", after=2)
for r in p.runs: r.font.color.rgb = NAVY
para(doc, "Phase 2 literature review for the term project *Dijkstra's Algorithm versus Bellman–Ford on Sparse Directed Graphs*", size=10, align="center", italic=True, after=2)
para(doc, "Student: Adeleke Joseph   |   Student ID: 2627600012   |   Version 1.0, 10 December 2026", size=9, align="center", after=10)
H = lambda t, l=1: doc.add_heading(t, level=l)
P = lambda t: para(doc, t, align=J, after=6)

H("1. Purpose and scope")
P("This review sets out what is known about the two classical single-source shortest-path methods compared in the project, Dijkstra's label-setting algorithm and the Bellman–Ford label-correcting algorithm, and identifies the claims the project examines. Following the assignment guide, it compares primary sources, identifies the design decisions under study, and grounds the later correctness, complexity and experimental sections. The review is thematic. It starts with the origins of the two methods and their textbook analysis, moves to the role of the priority queue and to engineered variants of Bellman–Ford, then to negative weights and recent theoretical advances, and ends with the experimental literature that governs how the measurements are collected and interpreted.")

H("2. Search and verification method")
P("Sources were found from three starting points: the chapter notes of Cormen et al. (2009, Ch. 24), the experimental shortest-path literature that grew from the DIMACS implementation challenges, and recent theoretical work on shortest paths presented at FOCS and STOC. Bibliographic searches used the Crossref metadata service. Inclusion required a peer-reviewed paper, a canonical monograph or textbook, an archival technical report from the original author, or official documentation used only for implementation facts.")
P("Every reference was checked before it was cited. Each DOI was resolved against Crossref on 10 December 2026 and its title, authors, year, venue, volume, issue and pages were compared with the citation. The RAND report by Ford (1956) and the Python documentation pages were checked by loading the publisher's page. Three residual caveats are recorded in the verification log: the editors and series volume of Bast et al. (2016) and the editor of Schrijver (2012) are not in Crossref, and the book by Mehlhorn and Sanders (2008) has no author field there; these details come from standard catalogue knowledge and should be re-checked against the publisher pages. No source that failed verification is cited.")

H("3. Origins")
P("The shortest-path problem was solved several times over in the 1950s. Schrijver (2012) traces the parallel contributions of Ford, Bellman, Moore, Dijkstra and others, and shows that the field's two families of methods were both in place by the end of that decade. Ford (1956), in a RAND report on network flows, described the basic correction step: whenever the label of a node plus the length of an arc is smaller than the label at the arc's head, lower the head's label. This operation is now called *relaxation* and is the common core of every algorithm in this study (Cormen et al., 2009, pp. 648–650). Bellman (1958) cast the routing problem as a system of functional equations, *f*_{i} = min_{j}(*t*_{ij} + *f*_{j}), and solved it by successive approximation, proving convergence in a bounded number of rounds. Repeating Ford's correction over all arcs in rounds until nothing changes is the algorithm now called Bellman–Ford.")
P("Dijkstra (1959), in a three-page note, gave a different strategy for non-negative lengths. Nodes are moved one at a time into a set whose distances are final, always choosing the unfinished node with the smallest tentative distance. Because no arc is negative, a node's distance can never fall after it is chosen, so each arc needs to be examined only once. The note also contains a minimum spanning tree method; it says nothing about data structures, and the running time it implies, quadratic in the number of nodes, corresponds to the array implementation measured here. The contrast between the two papers is the contrast the project studies: Bellman's method makes no assumption about signs and pays with repeated passes, whereas Dijkstra's method relies on non-negativity to examine each arc once.")

H("4. Textbook analysis")
P("Cormen et al. (2009, Ch. 24) give the formulation used throughout the project. They define shortest-path weights δ(*s*, *v*), explain why negative-weight cycles make them undefined, and build both algorithms on INITIALIZE-SINGLE-SOURCE and RELAX. Five properties of relaxation (triangle inequality, upper bound, no-path, convergence and path relaxation) are stated on p. 650 and proved in §24.5 (pp. 671–676). BELLMAN-FORD (§24.1, pp. 651–655) makes |*V*| − 1 passes over the edges and then checks every edge once more; Lemma 24.2 shows that the labels are correct after the passes when no negative cycle is reachable, and Theorem 24.4 shows that the final check returns FALSE exactly when one is. The running time is Θ(*VE*). DIJKSTRA (§24.3, pp. 658–662) is proved correct by a loop invariant (Theorem 24.6) that explicitly uses *w* ≥ 0, and its running time depends on the min-priority queue: O(*V*^{2}) with an array, O((*V* + *E*) lg *V*) with a binary heap, and O(*V* lg *V* + *E*) with a Fibonacci heap (p. 662). The authors add that, with a good implementation, Dijkstra runs faster than Bellman–Ford (p. 658). This is the practical claim the project tests, together with the theory behind it.")
P("Two secondary textbooks were used to cross-check this account. Tarjan (1983) presents both methods as instances of a general *labelling and scanning* framework: Dijkstra scans each vertex once in order of its label, while label-correcting methods may scan a vertex many times in some other order, such as first-in first-out. This view explains the queue-based Bellman–Ford variant included here, which scans only vertices whose labels have just dropped. Mehlhorn and Sanders (2008) discuss the same algorithms with attention to implementation, including the choice of priority queue and the practice of inserting duplicate entries instead of decreasing keys.")

H("5. The priority queue inside Dijkstra's algorithm")
P("Because Dijkstra's algorithm performs |*V*| EXTRACT-MIN and up to |*E*| DECREASE-KEY operations, its cost is largely the cost of its priority queue. Fredman and Tarjan (1987) introduced Fibonacci heaps, whose amortised O(1) DECREASE-KEY gives the O(*E* + *V* log *V*) bound that is optimal for comparison-based algorithms that must output vertices in distance order. Dial (1969) took the opposite route for small integer weights, replacing the heap with an array of buckets indexed by distance. More recently, Haeupler et al. (2024) proved that Dijkstra's algorithm with a carefully designed heap is *universally optimal* for ordering vertices by distance, meaning that it is as fast as any algorithm on every graph structure, not only in the worst case. Their result locates the remaining room for improvement entirely in the heap.")
P("Empirical work has repeatedly found that the theoretically best heap is not the fastest one. Larkin et al. (2014) benchmarked a wide range of priority queues and found that simple implicit heaps stored in arrays are generally competitive with, and often faster than, structures with better amortised bounds; a heap's theoretical bound was a poor predictor of its measured speed. Python's standard library follows that advice: `heapq` provides an array-based binary heap without DECREASE-KEY, and its documentation recommends marking superseded entries and skipping them when they surface (Python Software Foundation, n.d.-a). The project therefore compares three priority queues inside the same Dijkstra loop: `heapq` with lazy deletion, a pure-Python indexed binary heap with true DECREASE-KEY following CLRS §6.5, and the array of Dijkstra's original note. In CPython the comparison has an extra twist that the cited studies do not cover: `heapq` is implemented in C, whereas the indexed heap runs as interpreted bytecode.")

H("6. Engineering Bellman–Ford")
P("The Θ(*VE*) bound of the textbook algorithm is pessimistic for most inputs, and a long line of work reduces the number of passes or the work per pass without changing the worst case. The simplest improvement stops as soon as a pass changes no label, which is correct because every arc then satisfies the triangle inequality. Yen (1970) alternated forward and backward vertex orders, roughly halving the number of passes in the worst case (Cormen et al., 2009, Problem 24-1). Bannister and Eppstein (2012) showed that choosing the vertex order at random within Yen's scheme lowers the expected number of passes by a further constant factor. Goldberg and Radzik (1993) ordered each pass by a topological sort of the arcs that can currently be relaxed, keeping the O(*VE*) bound while often performing far fewer scans. Queue-based variants avoid passes altogether by rescanning only vertices whose labels have changed; the first-in first-out version keeps the O(*VE*) bound because the queue can be divided into rounds that each behave like one pass.")
P("The largest experimental comparison of these methods is that of Cherkassky et al. (1996). They implemented many label-setting and label-correcting codes, including Dijkstra with several heaps and buckets, FIFO Bellman–Ford and the Goldberg–Radzik algorithm, and ran them on generated families such as square and elongated grids, random graphs and specially constructed hard instances. Their main conclusions bear directly on this project: no single code was best on every family; the behaviour of label-correcting methods depended strongly on graph structure, with some families making them dramatically slower than Dijkstra and others making them competitive; and simple implementations were often surprisingly strong. The project borrows the grid and random families, adds an adversarial chain whose arc order forces pass-based Bellman–Ford to its worst case, and asks whether these conclusions, drawn from C code, carry over to Python.")

H("7. Negative weights")
H("7.1 Why Dijkstra fails, and why the obvious fix is costly", 2)
P("Dijkstra's correctness proof needs non-negative weights at exactly one point: when the vertex *u* with the smallest tentative label is extracted, no path through still-unsettled vertices can be shorter, because extending a path never decreases its weight (Cormen et al., 2009, Theorem 24.6). With a negative arc this step fails, and the textbook algorithm, which never re-processes a settled vertex, can return wrong distances. Johnson (1973) studied what happens if Dijkstra-style algorithms are instead allowed to re-examine vertices whose labels drop after they were chosen. Without negative cycles such a variant does return correct answers, but Johnson showed that its running time can grow exponentially in the worst case. The textbook algorithm is therefore fast but unreliable under negative weights, and the obvious repair is reliable but loses Dijkstra's guarantees. The project measures the first half of this trade-off directly: how often, and by how much, the textbook algorithm is wrong as negative arcs become more common.")
H("7.2 Generating negative weights without negative cycles", 2)
P("A controlled experiment needs graphs with negative arcs but no negative cycles, otherwise shortest paths are undefined. Johnson (1977) showed how to *remove* negative weights: with vertex potentials *h*, the reweighted lengths *w*′(*u*, *v*) = *w*(*u*, *v*) + *h*(*u*) − *h*(*v*) change every path from *s* to *t* by the same constant *h*(*s*) − *h*(*t*) and leave every cycle's weight unchanged, so shortest paths are preserved; choosing *h* as the Bellman–Ford distances makes all weights non-negative. The project applies the same transformation in reverse. Starting from positive weights and random potentials in {0, …, *H*}, it produces arcs that are negative with a probability that grows with *H*, while every cycle keeps its original positive weight. This gives a single parameter, *H*, that controls how much a graph violates Dijkstra's precondition, which is exactly the 'effect of a parameter' that the guide asks experiments to vary.")
H("7.3 Recent theory", 2)
P("For decades Bellman–Ford's O(*VE*) bound was the best known for arbitrary real weights, and scaling algorithms such as Goldberg's (1995) O(√*V* *E* log *N*) method improved on it only for integer weights bounded below by −*N*. Two recent results changed this. Bernstein et al. (2022) gave a randomised algorithm for negative integer weights running in near-linear time, and Fineman (2024) gave the first strongly polynomial algorithm for real weights that beats O(*VE*), with running time Õ(*mn*^{8/9}). For non-negative weights, Thorup (1999) had already shown that undirected graphs with integer weights can be solved in linear time, and Duan et al. (2025) recently broke the 'sorting barrier' for directed graphs with real weights in the comparison–addition model, achieving O(*m* log^{2/3} *n*). These results do not change what a course-scale Python study can measure, since their constant factors and complexity of implementation are large, but they show that both textbook bounds analysed here describe particular algorithms, not the limits of the problem. They are discussed as context and future work.")

H("8. Experimental methodology")
P("The experimental-algorithmics literature defines the standards the project's evidence must meet. Johnson (2002) recommends stating questions before running experiments, including adversarial as well as typical instances, reporting machine and implementation details, and avoiding conclusions that go beyond the instances tested. McGeoch (2012) advocates measuring machine-independent operation counts alongside time and using pilot studies to choose parameters, which the project does by counting arc scans, relaxations, heap operations and passes. Georges et al. (2007) and Kalibera and Jones (2013) show that performance comparisons in managed runtimes need repeated measurements with dispersion and confidence intervals rather than single or best runs, and Mytkowicz et al. (2009) show that seemingly irrelevant details of the set-up can bias results, which motivates randomising algorithm order per trial and recording the environment. The memory metric is defined by `tracemalloc` (Python Software Foundation, n.d.-b), which records Python-level allocations only. Finally, Bast et al. (2016) note that real road networks are sparse, nearly planar and have long shortest paths in terms of hops; the grid family is a simple synthetic stand-in for that structure, not a substitute for real data.")

H("9. Synthesis: the gap and the claims examined")
P("The theory of both algorithms is settled, and the project claims no theoretical novelty. The review nevertheless identifies four points on which a careful course-level study can add evidence. First, the textbook makes a practical claim, that a well-implemented Dijkstra beats Bellman–Ford on non-negative graphs, whose evidence comes from compiled code; the experimental literature (Cherkassky et al., 1996) shows that the gap depends heavily on graph family and on which Bellman–Ford variant is used. Second, the role of DECREASE-KEY is contested in practice (Larkin et al., 2014), and CPython adds an asymmetry between C-accelerated and interpreted heaps that has not been examined. Third, Dijkstra's failure under negative weights is usually presented as a single counterexample; how often it fails, and how the failure rate depends on the share of negative arcs, is rarely quantified. Fourth, exact operation counts, such as (|*V*| − 1)|*E*| checks for textbook Bellman–Ford or *n* − 1 passes on an adversarial chain, allow theory to be tested exactly, independently of timing noise.")
P("Within the sources reviewed, no study was found that compares textbook, early-terminating and FIFO Bellman–Ford with three priority-queue versions of Dijkstra in CPython, on non-negative, negative and negative-cycle graphs generated under a single controlled parameter, with correctness checked against an independent compiled oracle and with operation counts, memory and time measured separately. This is a gap in replication and evaluation, not in theory. It supports the claims fixed in the proposal:")
bullet(doc, "**C1** (preconditions): correct answers where preconditions hold, measurable Dijkstra failure where they do not, and certain negative-cycle detection by Bellman–Ford (Dijkstra, 1959; Bellman, 1958; Johnson, 1973; Cormen et al., 2009).")
bullet(doc, "**C2** (growth rates): *n* lg *n* growth for heap Dijkstra and quadratic growth for textbook Bellman–Ford and array Dijkstra on sparse graphs (Cormen et al., 2009; Fredman & Tarjan, 1987).")
bullet(doc, "**C3** (practical ranking): the textbook's claim that Dijkstra is faster, tested against the engineered Bellman–Ford variants that Cherkassky et al. (1996) found competitive.")
bullet(doc, "**C4** (Bellman–Ford engineering): pass counts governed by the hop depth of shortest paths, hence family-dependent (Yen, 1970; Goldberg & Radzik, 1993; Bannister & Eppstein, 2012).")
bullet(doc, "**C5** (priority queues): DECREASE-KEY versus lazy deletion and array scanning (Dial, 1969; Larkin et al., 2014; Haeupler et al., 2024).")

H("10. Map of relevant sections in Cormen et al. (2009)")
para(doc, "Printed page numbers of the third edition (in the supplied PDF, PDF page = printed page + 21).", size=9.5, italic=True, after=4)
table(doc, ["Topic", "Location", "Used for"], [
    ["Shortest-paths problem, negative cycles, representation", "Ch. 24 introduction, pp. 643–650", "Problem model, assumptions"],
    ["INITIALIZE-SINGLE-SOURCE, RELAX; properties of relaxation", "pp. 648–650", "Common core; property list"],
    ["BELLMAN-FORD; Lemma 24.2; Theorem 24.4", "§24.1, pp. 651–655", "BF-CLRS, correctness, cycle detection"],
    ["DIJKSTRA; Theorem 24.6; Corollary 24.7; running time", "§24.3, pp. 658–662", "Three Dijkstra variants, analysis"],
    ["Proofs of the relaxation properties (Lemmas 24.10–24.17)", "§24.5, pp. 671–676", "Correctness arguments"],
    ["Yen's improvement", "Problem 24-1, p. 678", "Bellman–Ford engineering (discussion)"],
    ["Min-priority queues, HEAP-DECREASE-KEY, MIN-HEAP-INSERT", "§6.5, pp. 162–165", "Indexed binary heap"],
    ["Johnson's reweighting", "§25.3", "Negative-weight generator (in reverse)"],
], [6.6, 4.4, 5.6], size=9)

H("References")
for ref in apa_list():
    hanging(doc, ref, size=10)
doc.core_properties.title = "CICS 723 Project 2 Literature Review"
doc.core_properties.author = "Adeleke Joseph"
doc.save(OUT / "CICS723_P2_Literature_Review.docx")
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
wb.save(OUT / "CICS723_P2_Literature_Matrix.xlsx")

with open(OUT / "Reference_Verification_Log.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["Key", "Identifier", "Verification result", "Date"])
    for s in sorted(SOURCES, key=lambda s: s["key"]):
        w.writerow([s["key"], s["id"], s["verification"], "2026-12-10"])
print("saved matrix and log:", len(SOURCES), "sources")
