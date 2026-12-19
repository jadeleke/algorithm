"""Seeded synthetic workload generators (integer keys).

Every generator takes the size ``n`` and a seed, and builds its own ``random.Random(seed)``
instance, so a (distribution, n, seed) triple always reproduces the same list.
"""
from __future__ import annotations

import math
import random

NEARLY_SORTED_FRACTION = 0.01   # ceil(0.01 n) random transpositions
DUPLICATE_DISTINCT_VALUES = 10  # keys drawn uniformly from {0, ..., 9}


def random_permutation(n: int, seed: int) -> list[int]:
    """Uniformly random permutation of 0..n-1 (distinct keys)."""
    a = list(range(n))
    random.Random(seed).shuffle(a)
    return a


def sorted_input(n: int, seed: int) -> list[int]:
    return list(range(n))


def reverse_sorted(n: int, seed: int) -> list[int]:
    return list(range(n - 1, -1, -1))


def nearly_sorted(n: int, seed: int) -> list[int]:
    """Sorted 0..n-1 after ceil(0.01 n) transpositions of uniformly chosen index pairs."""
    a = list(range(n))
    rng = random.Random(seed)
    for _ in range(math.ceil(NEARLY_SORTED_FRACTION * n)):
        i, j = rng.randrange(n), rng.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a


def duplicate_heavy(n: int, seed: int) -> list[int]:
    """n keys drawn independently and uniformly from {0, ..., 9}."""
    rng = random.Random(seed)
    return [rng.randrange(DUPLICATE_DISTINCT_VALUES) for _ in range(n)]


DISTRIBUTIONS = {
    "random": random_permutation,
    "sorted": sorted_input,
    "reverse": reverse_sorted,
    "nearly_sorted": nearly_sorted,
    "duplicates": duplicate_heavy,
}
