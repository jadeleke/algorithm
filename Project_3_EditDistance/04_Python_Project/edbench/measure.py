"""Measurement primitives: timing and memory tracing in separate runs."""
from __future__ import annotations

import gc
import time
import tracemalloc


def time_run(fn, a, b):
    was = gc.isenabled()
    gc.disable()
    try:
        t0 = time.perf_counter_ns()
        res = fn(a, b)
        t1 = time.perf_counter_ns()
    finally:
        if was:
            gc.enable()
    return t1 - t0, res


def memory_run(fn, a, b):
    """Peak Python-heap bytes allocated during the call (tracemalloc peak minus baseline).
    Note: the full table / memo dictionary is still referenced at the end of the call, so it is counted."""
    gc.collect()
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        base, _ = tracemalloc.get_traced_memory()
        res = fn(a, b)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak - base, res
