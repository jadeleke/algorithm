"""Directed weighted graph in the two forms the algorithms need.

* ``adj[u]``  : list of ``(v, w)`` pairs, used by Dijkstra and by the FIFO Bellman-Ford variant.
* ``edges``   : list of ``(u, v, w)`` triples in a fixed order, used by the pass-based Bellman-Ford variants.
  The order is part of the workload (it changes how many passes Bellman-Ford needs) and is recorded.

Vertices are the integers 0..n-1. Parallel edges and self-loops are never generated.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Graph:
    n: int
    edges: list = field(default_factory=list)   # (u, v, w) in BF processing order
    adj: list = field(default_factory=list)     # adj[u] = [(v, w), ...]
    name: str = ""

    @classmethod
    def from_edges(cls, n: int, edges, name: str = "") -> "Graph":
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
        return cls(n=n, edges=list(edges), adj=adj, name=name)

    @property
    def m(self) -> int:
        return len(self.edges)

    def min_weight(self):
        return min((w for _, _, w in self.edges), default=0)

    def negative_fraction(self) -> float:
        return sum(1 for _, _, w in self.edges if w < 0) / self.m if self.m else 0.0

    def reachable(self, s: int = 0) -> list[bool]:
        seen = [False] * self.n
        seen[s] = True
        stack = [s]
        while stack:
            u = stack.pop()
            for v, _ in self.adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        return seen
