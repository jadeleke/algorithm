"""Closed-form comparison counts used as theoretical predictions (derivations in Phase 3)."""
from __future__ import annotations

import math
from fractions import Fraction


def harmonic(n: int) -> float:
    return math.fsum(1.0 / k for k in range(1, n + 1))


def quicksort_expected_comparisons(n: int) -> float:
    """Expected comparisons of randomised Quick Sort (and of deterministic Quick Sort on a
    uniformly random permutation), distinct keys: 2(n+1)H_n - 4n.
    Closed form of CLRS eq. (7.4) sum_{i<j} 2/(j-i+1)."""
    if n < 2:
        return 0.0
    return 2 * (n + 1) * harmonic(n) - 4 * n


def quicksort_expected_exact(n: int) -> Fraction:
    """Exact rational value of CLRS's double sum (for verification on small n)."""
    return sum((Fraction(2, j - i + 1) for i in range(1, n) for j in range(i + 1, n + 1)), Fraction(0))


def quicksort_worst_comparisons(n: int) -> int:
    """Lomuto Quick Sort on sorted, reverse-sorted or all-equal input: n(n-1)/2."""
    return n * (n - 1) // 2


def mergesort_best_comparisons_pow2(n: int) -> int:
    """Best case for n = 2^k (e.g. sorted input): (n/2) lg n."""
    k = n.bit_length() - 1
    assert n == 1 << k, "closed form stated for powers of two"
    return (n // 2) * k


def mergesort_worst_comparisons_pow2(n: int) -> int:
    """Worst case for n = 2^k: n lg n - n + 1."""
    k = n.bit_length() - 1
    assert n == 1 << k, "closed form stated for powers of two"
    return n * k - n + 1


def mergesort_comparisons_sorted(n: int) -> int:
    """Exact count of the non-sentinel MERGE-SORT on already-sorted input, any n.
    MERGE-SORT splits at q = floor((p+r)/2), so the left part has ceil(n/2) elements; on sorted
    input every left element is copied before any right element, so MERGE makes exactly
    n1 = ceil(n/2) comparisons: C(n) = C(ceil(n/2)) + C(floor(n/2)) + ceil(n/2)."""
    if n < 2:
        return 0
    lo, hi = n // 2, n - n // 2
    return mergesort_comparisons_sorted(hi) + mergesort_comparisons_sorted(lo) + hi


def mergesort_comparisons_reverse(n: int) -> int:
    """Exact count on reverse-sorted input: every element of the right half is copied first,
    so each merge makes n2 = floor(n/2) comparisons -- the same recurrence as sorted input
    except that the right half has floor(n/2) elements; for n = 2^k both equal (n/2) lg n."""
    if n < 2:
        return 0
    lo, hi = n // 2, n - n // 2
    return mergesort_comparisons_reverse(hi) + mergesort_comparisons_reverse(lo) + lo
