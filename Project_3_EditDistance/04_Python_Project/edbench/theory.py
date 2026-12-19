"""Exact counts predicted by the theoretical analysis."""
from __future__ import annotations

import math
from functools import lru_cache


def table_cells(m: int, n: int) -> int:
    return (m + 1) * (n + 1)


def memo_calls_full(m: int, n: int) -> int:
    """Full-recurrence memoisation evaluates every state; each interior state makes 3 calls."""
    return 1 + 3 * m * n


def naive_calls(m: int, n: int) -> int:
    """C(i, j) = 1 if i == 0 or j == 0, else 1 + C(i-1, j) + C(i, j-1) + C(i-1, j-1)."""
    C = [[1] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            C[i][j] = 1 + C[i - 1][j] + C[i][j - 1] + C[i - 1][j - 1]
    return C[m][n]


DELANNOY_RATE = 3 + 2 * math.sqrt(2)   # limit of the ratio of consecutive central values, ~5.828 (observed numerically)


def delannoy(m: int, n: int) -> int:
    """Delannoy number: lattice paths from (0,0) to (m,n) with steps (1,0), (0,1), (1,1)."""
    D = [[1] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            D[i][j] = D[i - 1][j] + D[i][j - 1] + D[i - 1][j - 1]
    return D[m][n]


def naive_calls_closed(m: int, n: int) -> int:
    """Own lemma: C(m, n) = (3 * Delannoy(m, n) - 1) / 2, because C + 1/2 satisfies the Delannoy
    recurrence with boundary value 3/2."""
    return (3 * delannoy(m, n) - 1) // 2


def hirschberg_cells_pow2(m: int, n: int) -> int:
    """Own lemma: for m a power of two and n >= 1, ``hirschberg`` computes exactly (2m - 1) n cells.
    Each internal level computes (rows at that level) x n cells: m n (1 + 1/2 + ... + 2/m) = 2mn - 2n,
    and the one-row leaves partition b, adding n."""
    assert m > 0 and m & (m - 1) == 0
    return (2 * m - 1) * n if n else 0


def hirschberg_cells_bound(m: int, n: int) -> int:
    """Upper bound on the cells computed by ``hirschberg`` (own derivation).
    Each recursion level partitions b, and a node at depth d has at most ceil(m / 2^d) rows, so a level
    computes at most ceil(m / 2^d) * n cells; summing ceil(m/2^d) <= m/2^d + 1 over the <= ceil(lg m)
    levels with >= 2 rows gives 2mn + n*ceil(lg m); the one-row leaves add at most n more.
    For m a power of two the ceilings vanish and the bound is 2mn + n."""
    if m == 0 or n == 0:
        return 0
    return n * (2 * m + math.ceil(math.log2(m)) + 1) if m > 1 else n
