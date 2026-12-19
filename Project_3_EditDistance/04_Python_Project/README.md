# edbench: memoisation, tabulation and space reduction for edit distance in CPython

CICS 723 (Advanced Data Structures and Algorithms) term project, Project 3.
Student: Adeleke Joseph (ID 2627600012).

The package computes the Levenshtein edit distance (unit-cost insertions, deletions and substitutions)
with five dynamic-programming strategies, counts their work exactly, and measures them on seeded string pairs.

| Name in code | Short name | What it is | Space |
|---|---|---|---|
| `naive` | NAIVE | Plain recursion on the recurrence (exponential; tiny inputs only) | Θ(m + n) stack |
| `memo` | MEMO | Top-down recursion with a dictionary memo, full recurrence | Θ(mn) |
| `memo_shortcut` | MEMO-SC | MEMO, but a matching pair returns the diagonal value directly | Θ(states visited) |
| `tab` | TAB | Bottom-up full table (Wagner & Fischer, 1974) + `traceback` for an edit script | Θ(mn) |
| `two_row` | TWO-ROW | Bottom-up with two rows of length min(m, n) + 1 (distance only) | Θ(min(m, n)) |
| `hirschberg` | HIRSCHBERG | Hirschberg's (1975) divide and conquer: optimal edit script in linear space | Θ(m + n) |

RapidFuzz (`rapidfuzz.distance.Levenshtein.distance`, compiled) is the correctness oracle and a timed reference line.

## Layout

```
edbench/            package
  algorithms.py     the strategies, traceback, script checker
  workloads.py      seeded pair families: rand2, rand4, rand26, sim1, sim10, ident, disjoint; mutate()
  theory.py         exact formulas used as test oracles (cells, memo calls, naive calls via Delannoy numbers,
                    Hirschberg cells)
  measure.py        timing (perf_counter_ns, GC off) and memory (tracemalloc) wrappers
tests/test_edbench.py   tests: known values, exhaustive binary strings, RapidFuzz agreement, unequal lengths,
                        valid optimal scripts, exact counts, deep recursion
run_experiments.py  E1 time/counts, E1m memory, E2 naive recursion, E3 similarity sweep
analyse_results.py  summaries, prediction checks P1-P12, figures
results/            pilot, full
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

Every pair is generated from a seed stored in the raw CSV:
`seed = 6262026·10⁶ + family_index·10⁴ + exponent·100 + trial` (the sweep uses the index of ρ in place of the exponent).
`environment.json` records the Python and RapidFuzz versions, CPU, RAM, git commit and the full configuration.

## Measurement notes

* Times are per call, `time.perf_counter_ns`, garbage collector disabled, one untimed warm-up call per configuration,
  strategy order shuffled per pair.
* Memory is measured in separate runs with `tracemalloc` (peak traced bytes during the call).
* A strategy stops at a family once its predicted next median exceeds the cap (5 s); every stop is logged in `caps.csv`.
* Work counts are derived from the finished table or memo, so counting adds nothing to the timed inner loops.
* The top-down strategies recurse to depth m + n; the recursion limit is raised automatically.
