# Reproducibility record

Study: *A Comparative Analysis of Merge Sort and Quick Sort Algorithms* (CICS 723).

## Environment (from `raw/environment.json`)

| Item | Value |
|---|---|
| Run started (UTC) | 2026-12-05T11:33:15+00:00 |
| Python | CPython 3.15.1 (tags/v3.15.1:c37e74c, Oct 21 2026, 06:24:08) [MSC v.1951 64 bit (AMD64)] |
| Executable | `python.exe` in the project virtual environment |
| OS | Windows-11-10.0.26300-SP0 (AMD64) |
| CPU | AMD Ryzen 7 4800H with Radeon Graphics, 16 logical CPUs |
| Timer | `time.perf_counter_ns`, resolution 1e-07 s |
| Recursion limit | 1000 (unchanged) |
| Packages | numpy 2.5.5, pandas 3.1.2, matplotlib 3.11.2, pytest 9.2.0 |
| Code | sortbench 1.0.0, git commit `b71bdd287581f9af0e128d8fd67258b990048da9` (uncommitted changes present at run time) |

## Configuration

- Sizes: n = 2^k for k = 8…18
- Trials per configuration: 20 (time), 20 (comparisons), 5 (memory)
- Recursion depth measured at n = 4096
- Cap: a configuration stops when its predicted next median time exceeds 4.0 s

## Seeds

- Base seed: 7232026
- `data_seed = base_seed * 1_000_000 + family_index * 10_000 + k * 100 + trial`. The family index follows the order random, sorted, reverse, nearly_sorted, duplicates.
- `pivot_seed = data_seed + 500_000_003` (randomised Quick Sort only)
- Every row of every raw CSV stores its `data_seed` and `pivot_seed`.

## Measurement method

1. **Time.** A single call is timed with `perf_counter_ns` on a fresh copy of the input, with GC disabled during the call. There is one untimed warm-up per configuration, and algorithm order is shuffled per trial. `sorted()` is timed as a reference.
2. **Comparisons.** Exact counts come from `CountedKey.__le__`, in separate runs.
3. **Memory.** `tracemalloc` peak minus baseline, in separate runs.
4. **Recursion depth.** `sys.setprofile`, counting nested algorithm frames.

Every output was compared with `sorted()` of the original input, and only correct runs count as measurements. There were no incorrect runs.

## Capped configurations

| Algorithm | Distribution | First n not run | Reason |
|---|---|---|---|
| quick_sort | sorted | 16,384 | predicted median 11.60s > cap 4.0s |
| quick_sort | reverse | 16,384 | predicted median 8.27s > cap 4.0s |
| quick_sort | duplicates | 32,768 | predicted median 4.14s > cap 4.0s |
| randomized_quick_sort | duplicates | 65,536 | predicted median 16.93s > cap 4.0s |

## Raw files

| File | Rows | SHA-256 (first 16 hex) |
|---|---|---|
| raw/caps.csv | 4 | `2b724f54740bc62d` |
| raw/comparisons_raw.csv | 2,960 | `a1d4c903bfac2459` |
| raw/depth_raw.csv | 15 | `5e343ee53dd67931` |
| raw/memory_raw.csv | 740 | `d9e37c7a85f850dd` |
| raw/time_raw.csv | 4,060 | `c3146296dfe32683` |

## How to reproduce

```
cd 04_Python_Project
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python run_experiments.py --config full --out results/full
python analyse_results.py results/full
```

Absolute times depend on the machine. Comparison counts are deterministic given the seeds and should reproduce exactly.

`pilot_raw/` holds the pilot run (3 trials). It was used only to check feasibility and the cap rule, and it is not reported in the paper.
