"""Trusted reference results, independent of the code under test.

* ``scipy_distances`` : SciPy's compiled csgraph routines (Virtanen et al., 2020). Dijkstra for
  non-negative graphs, Johnson's algorithm otherwise; a reachable negative cycle raises
  ``NegativeCycleError`` and is reported as ``None``.
* ``brute_force_distances`` : exhaustive enumeration of simple paths, for tiny graphs in the tests.

SciPy treats *explicit* stored zeros in a sparse matrix as arcs, but the COO->CSR conversion can drop
them, so zero-weight arcs are encoded with a tiny sentinel and mapped back (see ``_to_csr``).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.sparse import csr_array
from scipy.sparse.csgraph import NegativeCycleError, shortest_path

_ZERO = 1e-300  # stands in for a zero-weight arc; far below integer resolution, removed after solving


def _to_csr(g):
    rows = np.fromiter((u for u, _, _ in g.edges), dtype=np.int64, count=g.m)
    cols = np.fromiter((v for _, v, _ in g.edges), dtype=np.int64, count=g.m)
    data = np.fromiter((float(w) if w != 0 else _ZERO for _, _, w in g.edges), dtype=np.float64, count=g.m)
    return csr_array((data, (rows, cols)), shape=(g.n, g.n))


def scipy_distances(g, s: int = 0):
    """Distances from s as a list (math.inf if unreachable), or None if a negative cycle is reachable."""
    A = _to_csr(g)
    method = "D" if g.min_weight() >= 0 else "J"
    try:
        d = shortest_path(A, method=method, directed=True, indices=s)
    except NegativeCycleError:
        return None
    out = []
    for x in d:
        if math.isinf(x):
            out.append(math.inf)
        else:
            out.append(int(round(x)))  # weights are integers; sentinel contributions vanish on rounding
    return out


def brute_force_distances(g, s: int = 0):
    """Minimum over all simple paths (valid when no negative cycle is reachable). Exponential: n <= 8."""
    best = [math.inf] * g.n
    best[s] = 0
    on_path = [False] * g.n

    def dfs(u, cost):
        on_path[u] = True
        for v, w in g.adj[u]:
            if not on_path[v]:
                c = cost + w
                if c < best[v]:
                    best[v] = c
                dfs(v, c)
        on_path[u] = False

    dfs(s, 0)
    return best
