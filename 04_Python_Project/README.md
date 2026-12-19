# sortbench: Merge Sort vs Quick Sort in Python

Code for the CICS 723 term project *A Comparative Analysis of Merge Sort and Quick Sort Algorithms: Theoretical Complexity and Empirical Performance Evaluation Using Python*.

The package implements three algorithms, generates five input distributions reproducibly, counts key comparisons exactly, and measures time, peak memory and recursion depth separately.

| Algorithm | Function | Source of the pseudocode |
|---|---|---|
| Merge Sort | `sortbench.algorithms.merge_sort` | Cormen et al. (2009), §2.3.1 MERGE-SORT, written without sentinels |
| Quick Sort, last-element pivot | `sortbench.algorithms.quick_sort` | Cormen et al. (2009), §7.1 Lomuto PARTITION |
| Randomised Quick Sort | `sortbench.algorithms.randomized_quick_sort` | Cormen et al. (2009), §7.3 RANDOMIZED-PARTITION |

Both Quick Sorts recurse on the smaller partition and loop on the larger one (Cormen et al., 2009, Problem 7-4). Partitioning is unchanged, so comparison counts are unchanged, but the recursion depth is at most ⌊lg n⌋ + 1. This lets the deterministic version run its Θ(n²) worst case without raising `RecursionError` and without raising Python's recursion limit.

Every algorithm compares keys only with `<=`. That is how `CountedKey` in `sortbench/counting.py` counts comparisons exactly.

## Layout

```
sortbench/
  algorithms.py   the three sorts
  counting.py     exact comparison counting (CountedKey wraps each key)
  workloads.py    random, sorted, reverse, nearly_sorted (1% swaps), duplicates (keys 0-9)
  theory.py       closed forms: 2(n+1)H_n - 4n, n(n-1)/2, Merge Sort best/worst/sorted/reverse
  measure.py      time_run, memory_run (tracemalloc), comparison_run, depth_run
tests/test_sortbench.py   156 tests; Python's sorted() is the oracle
run_experiments.py        runs the experiment and writes raw CSVs
analyse_results.py        summary statistics, theory checks and figures from the raw CSVs
```

## Setup

You need Python 3.11 or later. The recorded runs used CPython 3.15.1 on Windows 11.

```
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

## Run the tests

```
python -m pytest -q
```

## Reproduce the experiment

```
python run_experiments.py --config pilot --out results/pilot   # about 10 minutes
python run_experiments.py --config full  --out results/full    # about 1 hour on the recorded machine
python analyse_results.py results/full
```

`--max-exponent K` limits sizes to n ≤ 2^K for a quick check.

The experiment runs four passes, so that instrumentation never contaminates timing:

1. **Time.** `perf_counter_ns`, garbage collector disabled during the call, fresh copy of the input every trial, one untimed warm-up per configuration, algorithm order shuffled per trial. Python's built-in `sorted()` is timed as a reference only.
2. **Comparisons.** Exact counts via `CountedKey`, in separate runs.
3. **Memory.** `tracemalloc` peak minus baseline, in separate runs, because tracing slows execution.
4. **Recursion depth.** Measured with `sys.setprofile` at one size.

**Seeds.** Every input is generated from:

- `data_seed = 7232026·10^6 + dist_idx·10^4 + exponent·100 + trial`
- the randomised pivot stream uses `pivot_seed = data_seed + 500000003`

Any single run can be regenerated from the seeds stored in each CSV row.

**Caps.** A quadratic configuration would take hours at large n. After each size, the runner predicts the next median from the last growth ratio, using a factor of at least 2. If that prediction is above the configured cap, it stops that configuration and writes the reason to `caps.csv`. A capped configuration is reported as capped, never as a missing or failed result.

## Outputs

| Location | Files |
|---|---|
| `results/<run>/` | `environment.json`, `time_raw.csv`, `comparisons_raw.csv`, `memory_raw.csv`, `depth_raw.csv`, `caps.csv`, `feasible_sizes.json` |
| `results/<run>/analysis/` | Summary CSVs (median, IQR, mean, SD, bootstrap 95% CI), observed/predicted ratios, log–log slopes with 95% intervals, claim tables, correctness and exact-formula checks |
| `results/<run>/figures/` | Figures R1–R7 |

## Limitations

- Times are for CPython on one laptop. Interpreter overhead dominates constant factors, so absolute times and the Merge Sort vs Quick Sort ratio may differ in compiled languages or on other hardware.
- `tracemalloc` sees only Python-level allocations. It measures auxiliary allocation by the algorithm, not resident set size.
- Inputs are lists of Python `int`s; other key types change constant factors.

## Attribution

The algorithms are transcriptions of the CLRS pseudocode cited above. The smaller-side recursion follows CLRS Problem 7-4. No third-party sorting code was copied. All other code was written for this project with AI assistance.

Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to algorithms* (3rd ed.). MIT Press.
