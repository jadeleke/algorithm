"""Exact key-comparison counting by key wrapping.

The algorithms in ``algorithms.py`` compare keys only with ``<=``. Wrapping every key in
``CountedKey`` therefore routes every key comparison through ``__le__``, where it is counted.
Because the identical algorithm code runs on wrapped and plain keys, the count is exact and
the timing runs (on plain ints) carry no instrumentation overhead.
"""
from __future__ import annotations

from typing import Callable, Sequence


class ComparisonCounter:
    __slots__ = ("count",)

    def __init__(self) -> None:
        self.count = 0


class CountedKey:
    """A key wrapper whose only supported comparison is ``<=`` (any other raises)."""
    __slots__ = ("value", "counter")

    def __init__(self, value, counter: ComparisonCounter) -> None:
        self.value = value
        self.counter = counter

    def __le__(self, other: "CountedKey") -> bool:
        self.counter.count += 1
        return self.value <= other.value

    # Guard rails: if an algorithm ever used another operator, counting would be incomplete.
    def _forbidden(self, other):  # pragma: no cover - exercised only on misuse
        raise TypeError("only '<=' may be used to compare keys in sortbench algorithms")

    __lt__ = __gt__ = __ge__ = _forbidden

    def __repr__(self) -> str:  # pragma: no cover
        return f"CountedKey({self.value!r})"


def count_comparisons(sort_fn: Callable, data: Sequence, rng=None) -> tuple[int, list]:
    """Run ``sort_fn`` on wrapped copies of ``data``; return (comparisons, sorted plain values)."""
    counter = ComparisonCounter()
    wrapped = [CountedKey(v, counter) for v in data]
    sort_fn(wrapped, rng)
    return counter.count, [w.value for w in wrapped]
