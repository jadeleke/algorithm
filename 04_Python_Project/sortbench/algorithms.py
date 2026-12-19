"""Sorting algorithms compared in the CICS 723 study.

All three algorithms are the student's own Python transcriptions of the pseudocode in
Cormen, Leiserson, Rivest & Stein (2009), *Introduction to Algorithms* (3rd ed.):

* ``merge_sort``          -- MERGE-SORT / MERGE, Section 2.3 (pp. 29-37), written without the
                             sentinel values used by CLRS so that only genuine key comparisons occur
                             (CLRS Exercise 2.3-2 describes this variant).
* ``quick_sort``          -- QUICKSORT with Lomuto PARTITION, Section 7.1 (pp. 170-173),
                             pivot = last element of the subarray.
* ``randomized_quick_sort`` -- RANDOMIZED-QUICKSORT, Section 7.3 (pp. 179-180).

Both Quick Sort variants replace the second recursive call by a loop and always recurse on the
smaller partition (the technique of CLRS Problem 7-4(c) and Sedgewick, 1978). This bounds the
recursion depth by floor(lg n) + 1, so CPython's default recursion limit (1000) is never reached,
while the sequence of PARTITION calls -- and therefore every key comparison -- is unchanged.

Design rule used throughout: the ONLY operation applied to two keys is ``<=``.
This lets ``counting.CountedKey`` count key comparisons exactly by wrapping the keys, so the
*same* code is used for timing (plain ints) and for counting (wrapped ints).

All functions sort the list ``a`` in place and return ``None``.
"""
from __future__ import annotations

import random
from typing import Any, MutableSequence

__all__ = ["merge_sort", "quick_sort", "randomized_quick_sort", "ALGORITHMS"]


# --------------------------------------------------------------------------- Merge Sort
def _merge(a: MutableSequence[Any], p: int, q: int, r: int) -> None:
    """CLRS MERGE(A, p, q, r) without sentinels: merges sorted a[p..q] and a[q+1..r].

    Loop invariant (CLRS p. 32, adapted): at the start of each iteration, a[p..k-1] holds the
    k-p smallest elements of L and R in sorted order, and L[i], R[j] are the smallest elements
    of their arrays not yet copied back.
    """
    left = a[p:q + 1]          # L[1..n1]  (Theta(n1) auxiliary storage)
    right = a[q + 1:r + 1]     # R[1..n2]
    n1, n2 = len(left), len(right)
    i = j = 0
    k = p
    while i < n1 and j < n2:
        if left[i] <= right[j]:        # one key comparison; '<=' keeps the sort stable
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1
        k += 1
    # one input is exhausted: copy the remainder of the other (no comparisons needed)
    while i < n1:
        a[k] = left[i]; i += 1; k += 1
    while j < n2:
        a[k] = right[j]; j += 1; k += 1


def _merge_sort(a: MutableSequence[Any], p: int, r: int) -> None:
    if p < r:
        q = (p + r) // 2
        _merge_sort(a, p, q)
        _merge_sort(a, q + 1, r)
        _merge(a, p, q, r)


def merge_sort(a: MutableSequence[Any], rng: random.Random | None = None) -> None:
    """Top-down Merge Sort (CLRS Section 2.3). Stable; Theta(n lg n) time; Theta(n) extra space."""
    _merge_sort(a, 0, len(a) - 1)


# --------------------------------------------------------------------------- Quick Sort
def _partition(a: MutableSequence[Any], p: int, r: int) -> int:
    """CLRS PARTITION (Lomuto) with pivot x = a[r]; returns the pivot's final index q.

    Loop invariant (CLRS p. 171): at the start of each iteration of the for loop,
    every element in a[p..i] is <= x, every element in a[i+1..j-1] is > x, and a[r] = x.
    Exactly r - p key comparisons are made.
    """
    x = a[r]
    i = p - 1
    for j in range(p, r):
        if a[j] <= x:                  # the only key comparison in Quick Sort
            i += 1
            a[i], a[j] = a[j], a[i]
    a[i + 1], a[r] = a[r], a[i + 1]
    return i + 1


def _randomized_partition(a: MutableSequence[Any], p: int, r: int, rng: random.Random) -> int:
    """CLRS RANDOMIZED-PARTITION: swap a uniformly random element of a[p..r] into a[r]."""
    k = rng.randint(p, r)
    a[r], a[k] = a[k], a[r]
    return _partition(a, p, r)


def _quick_sort(a: MutableSequence[Any], p: int, r: int, rng: random.Random | None) -> None:
    """QUICKSORT / RANDOMIZED-QUICKSORT with smaller-side recursion (CLRS Problem 7-4(c))."""
    while p < r:
        q = _partition(a, p, r) if rng is None else _randomized_partition(a, p, r, rng)
        if q - p < r - q:              # left part is smaller: recurse on it, iterate on right
            _quick_sort(a, p, q - 1, rng)
            p = q + 1
        else:                          # right part is smaller (or equal): recurse on it
            _quick_sort(a, q + 1, r, rng)
            r = q - 1


def quick_sort(a: MutableSequence[Any], rng: random.Random | None = None) -> None:
    """Deterministic Quick Sort: Lomuto partition, last element as pivot. ``rng`` is ignored."""
    _quick_sort(a, 0, len(a) - 1, None)


def randomized_quick_sort(a: MutableSequence[Any], rng: random.Random | None = None) -> None:
    """Randomised-pivot Quick Sort (CLRS Section 7.3). Pass a seeded ``random.Random`` for
    reproducibility; a fresh unseeded generator is used if none is supplied."""
    _quick_sort(a, 0, len(a) - 1, rng if rng is not None else random.Random())


ALGORITHMS = {
    "merge_sort": merge_sort,
    "quick_sort": quick_sort,
    "randomized_quick_sort": randomized_quick_sort,
}
