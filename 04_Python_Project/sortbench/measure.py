"""Measurement primitives. Timing, memory tracing and comparison counting are separate
functions and are always executed in separate runs, so no instrumentation contaminates timing."""
from __future__ import annotations

import gc
import random
import sys
import time
import tracemalloc
from typing import Callable, Sequence

from .counting import count_comparisons


def time_run(fn: Callable, data: Sequence, pivot_seed: int) -> tuple[int, bool]:
    """Wall-clock time (ns) of one sort of a fresh copy of ``data``; GC disabled while timing.
    The copy and the RNG construction happen outside the timed region. Returns (ns, correct)."""
    a = list(data)
    rng = random.Random(pivot_seed)
    gc_was_enabled = gc.isenabled()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        fn(a, rng)
        t1 = time.perf_counter_ns()
    finally:
        if gc_was_enabled:
            gc.enable()
    return t1 - t0, a == sorted(data)


def time_builtin_sorted(data: Sequence) -> tuple[int, bool]:
    """External reference: CPython's sorted() (TimSort in C). Not a like-for-like competitor."""
    a = list(data)
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        out = sorted(a)
        t1 = time.perf_counter_ns()
    finally:
        gc.enable()
    return t1 - t0, True


def memory_run(fn: Callable, data: Sequence, pivot_seed: int) -> tuple[int, bool]:
    """Peak bytes of Python-heap allocations traced by tracemalloc *during the sort only*
    (input copy and RNG are allocated before tracing starts). Excludes interpreter C-stack frames."""
    a = list(data)
    rng = random.Random(pivot_seed)
    gc.collect()
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        base, _ = tracemalloc.get_traced_memory()
        fn(a, rng)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak - base, a == sorted(data)


def comparison_run(fn: Callable, data: Sequence, pivot_seed: int) -> tuple[int, bool]:
    """Exact key-comparison count (keys wrapped in CountedKey)."""
    count, out = count_comparisons(fn, data, random.Random(pivot_seed))
    return count, out == sorted(data)


def depth_run(fn: Callable, data: Sequence, pivot_seed: int,
              names=("_merge_sort", "_quick_sort")) -> int:
    """Maximum simultaneous depth of the recursive helper (diagnostic; uses sys.setprofile)."""
    depth = 0
    max_depth = 0

    def prof(frame, event, arg):
        nonlocal depth, max_depth
        if frame.f_code.co_name in names:
            if event == "call":
                depth += 1
                if depth > max_depth:
                    max_depth = depth
            elif event == "return":
                depth -= 1

    a = list(data)
    rng = random.Random(pivot_seed)
    sys.setprofile(prof)
    try:
        fn(a, rng)
    finally:
        sys.setprofile(None)
    return max_depth
