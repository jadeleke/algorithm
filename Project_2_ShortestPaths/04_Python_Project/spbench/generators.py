"""Seeded workload generators. Every function takes a ``random.Random`` instance; nothing uses global state.

Families
--------
rand    sparse random digraph: m = d*n distinct ordered pairs (u != v), weights uniform in 1..wmax
grid    k x k grid (n = k*k), an arc in each direction between 4-neighbours, weights uniform in 1..wmax
dense   G(n, p) digraph (Gilbert, 1959): each ordered pair is an arc with probability p, weights 1..wmax
neg     `rand` reweighted with vertex potentials h(v) ~ U{0..H}: w'(u,v) = w(u,v) + h(u) - h(v).
        Every cycle keeps its original (positive) weight, so no negative cycle can arise, while some arcs
        become negative (the reweighting idea of Johnson, 1977, used in reverse).
negcyc  `neg` plus a 3-cycle of total weight -1 on vertices reachable from the source.
chain   path 0 -> 1 -> ... -> n-1 with unit weights, edge list in reverse order (adversarial for
        pass-based Bellman-Ford: exactly one new vertex is settled per pass).

The edge list order used by pass-based Bellman-Ford is a uniformly random shuffle, except for `chain`.
"""
from __future__ import annotations

import math
import random

from .graph import Graph


def _shuffle_edges(edges, rng: random.Random):
    rng.shuffle(edges)
    return edges


def rand_sparse(n: int, rng: random.Random, degree: int = 4, wmax: int = 100) -> Graph:
    m = min(degree * n, n * (n - 1))
    pairs = set()
    while len(pairs) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        if u != v:
            pairs.add((u, v))
    edges = [(u, v, rng.randint(1, wmax)) for (u, v) in sorted(pairs)]
    return Graph.from_edges(n, _shuffle_edges(edges, rng), name="rand")


def grid(n: int, rng: random.Random, wmax: int = 100) -> Graph:
    k = math.isqrt(n)
    if k * k != n:
        raise ValueError("grid needs a square number of vertices")
    edges = []
    for r in range(k):
        for c in range(k):
            u = r * k + c
            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < k and 0 <= cc < k:
                    edges.append((u, rr * k + cc, rng.randint(1, wmax)))
    return Graph.from_edges(n, _shuffle_edges(edges, rng), name="grid")


def dense(n: int, rng: random.Random, p: float = 0.25, wmax: int = 100) -> Graph:
    edges = [(u, v, rng.randint(1, wmax)) for u in range(n) for v in range(n)
             if u != v and rng.random() < p]
    return Graph.from_edges(n, _shuffle_edges(edges, rng), name="dense")


def negative(n: int, rng: random.Random, H: int = 100, degree: int = 4, wmax: int = 100) -> Graph:
    g = rand_sparse(n, rng, degree=degree, wmax=wmax)
    h = [rng.randint(0, H) for _ in range(n)]
    edges = [(u, v, w + h[u] - h[v]) for (u, v, w) in g.edges]
    return Graph.from_edges(n, edges, name="neg")


def with_negative_cycle(n: int, rng: random.Random, H: int = 100, degree: int = 4, wmax: int = 100) -> Graph:
    """`negative` plus a directed 3-cycle a->b->c->a of total weight -1, with a reachable from 0."""
    g = negative(n, rng, H=H, degree=degree, wmax=wmax)
    reach = [v for v, ok in enumerate(g.reachable(0)) if ok and v != 0]
    a = rng.choice(reach) if reach else 0          # a is reachable from the source, so the cycle is too
    b, c = rng.sample([v for v in range(n) if v != a], 2)
    cyc = {(a, b), (b, c), (c, a)}
    edges = [e for e in g.edges if (e[0], e[1]) not in cyc]
    # insert the cycle arcs at random positions so that their processing order is not special
    for e in ((a, b, 1), (b, c, 1), (c, a, -3)):
        edges.insert(rng.randrange(len(edges) + 1), e)
    return Graph.from_edges(n, edges, name="negcyc")


def chain_reverse(n: int, rng: random.Random | None = None) -> Graph:
    edges = [(i, i + 1, 1) for i in range(n - 2, -1, -1)]
    return Graph.from_edges(n, edges, name="chain")


FAMILIES = {
    "rand": rand_sparse,
    "grid": grid,
    "dense": dense,
    "neg": negative,
    "negcyc": with_negative_cycle,
    "chain": chain_reverse,
}
