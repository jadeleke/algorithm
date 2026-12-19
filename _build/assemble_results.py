"""Copy the full run into 05_Experimental_Results and write the reproducibility record.

Usage: python assemble_results.py <project_root> <results_run_dir> <pilot_dir>
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT, RUN, PILOT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT = ROOT / "05_Experimental_Results"
for sub in ("raw", "analysis", "figures", "pilot_raw"):
    (OUT / sub).mkdir(parents=True, exist_ok=True)
for f in RUN.glob("*.*"):
    shutil.copy(f, OUT / "raw" / f.name)
for f in (RUN / "analysis").glob("*"):
    shutil.copy(f, OUT / "analysis" / f.name)
for f in (RUN / "figures").glob("*.png"):
    shutil.copy(f, OUT / "figures" / f.name)
for f in PILOT.glob("*.*"):
    shutil.copy(f, OUT / "pilot_raw" / f.name)
log = RUN.parent / "full_log.txt"
if log.exists():
    shutil.copy(log, OUT / "raw" / "run_log.txt")

env = json.loads((RUN / "environment.json").read_text())
cfg = env["config"]
caps = pd.read_csv(RUN / "caps.csv")
caps_md = ("| Algorithm | Distribution | First n not run | Reason |\n|---|---|---|---|\n" +
           "\n".join(f"| {r.algorithm} | {r.distribution} | {int(r.first_n_not_run):,} | {r.reason} |" for r in caps.itertuples())) if len(caps) else "None"
sha = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()[:16] for f in sorted((OUT / "raw").glob("*.csv"))}
rows = {f.name: sum(1 for _ in open(f, encoding="utf-8")) - 1 for f in sorted((OUT / "raw").glob("*.csv"))}

md = f"""# Reproducibility record

Study: *A Comparative Analysis of Merge Sort and Quick Sort Algorithms* (CICS 723).

## Environment (from `raw/environment.json`)

| Item | Value |
|---|---|
| Run started (UTC) | {env['timestamp_utc']} |
| Python | {env['implementation']} {env['python']} |
| Executable | `{Path(env['executable']).name}` in the project virtual environment |
| OS | {env['os']} ({env['machine']}) |
| CPU | {env['cpu']}, {env['logical_cpus']} logical CPUs |
| Timer | `{env['timer']}`, resolution {env['timer_resolution_s']} s |
| Recursion limit | {env['recursion_limit']} (unchanged) |
| Packages | {', '.join(f'{k} {v}' for k, v in env['packages'].items())} |
| Code | sortbench {env['sortbench_version']}, git commit `{env['git_commit']}`{' (uncommitted changes present at run time)' if env.get('git_dirty') else ''} |

## Configuration

- Sizes: n = 2^k for k = {cfg['exponents'][0]}…{cfg['exponents'][-1]}
- Trials per configuration: {cfg['time_trials']} (time), {cfg['cmp_trials']} (comparisons), {cfg['mem_trials']} (memory)
- Recursion depth measured at n = {cfg['depth_n']}
- Cap: a configuration stops when its predicted next median time exceeds {cfg['cap_seconds']} s

## Seeds

- Base seed: {env['base_seed']}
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

{caps_md}

## Raw files

| File | Rows | SHA-256 (first 16 hex) |
|---|---|---|
""" + "\n".join(f"| raw/{k} | {rows[k]:,} | `{v}` |" for k, v in sha.items()) + f"""

## How to reproduce

```
cd 04_Python_Project
python -m venv .venv && .venv\\Scripts\\activate
pip install -r requirements.txt
python -m pytest -q
python run_experiments.py --config full --out results/full
python analyse_results.py results/full
```

Absolute times depend on the machine. Comparison counts are deterministic given the seeds and should reproduce exactly.

`pilot_raw/` holds the pilot run (3 trials). It was used only to check feasibility and the cap rule, and it is not reported in the paper.
"""
(OUT / "Reproducibility_Record.md").write_text(md, encoding="utf-8")
print("assembled", OUT)
