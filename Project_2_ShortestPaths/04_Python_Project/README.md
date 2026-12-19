# spbench: Dijkstra versus Bellman–Ford in CPython

CICS 723 (Advanced Data Structures and Algorithms) term project, Project 2.
Student: Adeleke Joseph (ID 2627600012).

The package implements six single-source shortest-path algorithms with instrumented operation counters,
graph generators with known properties, an independent oracle, and a seeded experiment driver.

| Name in code | Short name | What it is |
|---|---|---|
| `dijkstra_lazy` | D-LAZY | Dijkstra with `heapq` and lazy deletion (stale entries skipped) |
| `dijkstra_indexed` | D-DK | Dijkstra with a hand-written indexed binary heap and DECREASE-KEY (CLRS §6.5) |
| `dijkstra_array` | D-ARR | Dijkstra with a linear scan for the minimum, O(n²) |
| `bellman_ford` | BF-CLRS | BELLMAN-FORD exactly as CLRS p. 651: n − 1 full passes, then a cycle check |
| `bellman_ford_early` | BF-EARLY | Same, but stops after the first pass that changes no label |
| `bellman_ford_fifo` | BF-FIFO | Queue-based Bellman–Ford with a per-vertex arc counter for cycle detection |

## Layout

```
spbench/            package
  graph.py          Graph dataclass (arc list + adjacency lists)
  generators.py     rand, grid, dense, neg (potential reweighting), negative-cycle, reverse chain
  algorithms.py     the six algorithms + uncounted copies used for the counter-overhead ablation
  oracle.py         SciPy csgraph reference distances; brute force for tiny graphs
  measure.py        timing (perf_counter_ns, GC off) and memory (tracemalloc) wrappers
  theory.py         exact formulas used as test oracles (chain counts, CLRS checks, negative-arc probability)
tests/test_spbench.py   123 tests (CLRS figures, counterexample, agreement with SciPy, exact counts)
run_experiments.py  experiment driver (E1 time, E1m memory, E2 sweep, E3 negative cycles, E4 ablation)
analyse_results.py  summaries, prediction checks P1–P12, figures R1–R9
results/            pilot_v0 (first pilot), pilot, full (confirmatory run)
```

## Reproduce

Python 3.11 or newer (results were produced with CPython 3.15.1 on Windows 11).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
python run_experiments.py --config pilot --out results/pilot
python run_experiments.py --config full --out results/full
python analyse_results.py results/full
```

Every graph is generated from a seed stored in the raw CSV, so any single run can be repeated:
`seed = 5242026·10⁶ + family_index·10⁴ + experiment·100 + trial` (sweep seeds add `H·1000`).
`environment.json` records the Python, NumPy and SciPy versions, CPU, RAM, git commit and the full configuration.

## Measurement notes

* Times are per call, `time.perf_counter_ns`, garbage collector disabled, one warm-up call, algorithm order shuffled per trial.
* Memory is measured in separate runs with `tracemalloc` (peak traced bytes during the call; the graph is built before tracing).
* An algorithm stops at a family once its predicted next median exceeds the cap (5 s); every stop is logged in `caps.csv`.
* Correctness is checked on every run against SciPy (`scipy.sparse.csgraph.shortest_path`, Dijkstra or Johnson).
* Operation counters cost about 10% (BF-EARLY) and 3% (D-LAZY) of run time; see the ablation (E4).
