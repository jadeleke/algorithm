"""Measurement primitives. Timing and memory tracing run separately so tracing never slows a timed run."""
from __future__ import annotations

import gc
import time
import tracemalloc


def time_run(fn, g, s: int = 0):
    """Wall-clock nanoseconds of one call, garbage collector disabled during the call. Returns (ns, result)."""
    was = gc.isenabled()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        res = fn(g, s)
        t1 = time.perf_counter_ns()
    finally:
        if was:
            gc.enable()
    return t1 - t0, res


def memory_run(fn, g, s: int = 0):
    """Peak bytes of Python-heap allocations made *during* the call (tracemalloc peak minus baseline).
    The graph already exists before tracing starts, so only the algorithm's own working storage
    (labels, heaps, queues, result lists) is counted."""
    gc.collect()
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        base, _ = tracemalloc.get_traced_memory()
        res = fn(g, s)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak - base, res
