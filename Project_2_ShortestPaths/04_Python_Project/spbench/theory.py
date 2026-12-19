"""Exact operation counts predicted by the analysis (see the theoretical-analysis document)."""
from __future__ import annotations


def bf_clrs_checks(n: int, m: int) -> int:
    """CLRS BELLMAN-FORD main loop: (|V|-1)|E| relaxation attempts, on every input."""
    return max(n - 1, 0) * m


def chain_counts(n: int) -> dict:
    """Reverse-ordered chain 0->1->...->n-1 (m = n-1 unit arcs), source 0."""
    m = n - 1
    return {
        "bellman_ford": {"checks": (n - 1) * m, "final_checks": m, "relax": n - 1},
        "bellman_ford_early": {"checks": (n - 1) * m, "final_checks": m, "relax": n - 1, "passes": n - 1},
        "bellman_ford_fifo": {"scans": m, "relax": n - 1, "enqueues": n},
        "dijkstra_lazy": {"scans": m, "relax": n - 1, "pushes": n, "pops": n},
    }


def dijkstra_scans(g, s: int = 0) -> int:
    """For non-negative weights each reachable vertex is settled once and scans its out-arcs once."""
    reach = g.reachable(s)
    return sum(len(g.adj[u]) for u in range(g.n) if reach[u])


def negative_arc_probability(H: int, wmax: int = 100) -> float:
    """P(w + h(u) - h(v) < 0) for w ~ U{1..wmax} and independent h(u), h(v) ~ U{0..H}.
    This is the expected fraction of negative arcs in the `neg` family (u != v always)."""
    from fractions import Fraction
    total = Fraction(0)
    pd = {}
    for a in range(H + 1):            # D = h(u) - h(v) has a triangular distribution on -H..H
        for b in range(H + 1):
            pd[a - b] = pd.get(a - b, 0) + 1
    for d, c in pd.items():
        # number of w in 1..wmax with w < -d
        k = max(0, min(wmax, -d - 1))
        total += Fraction(c * k, (H + 1) ** 2 * wmax)
    return float(total)


def dense_expected_arcs(n: int, p: float) -> float:
    return p * n * (n - 1)
