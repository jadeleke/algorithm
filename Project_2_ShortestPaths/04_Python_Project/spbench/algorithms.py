"""Single-source shortest-path algorithms (own code; pseudocode sources given per function).

Every function has the signature ``f(g, s) -> SPResult`` and never mutates the graph.
Operation counters are kept out of inner loops wherever the count can be derived exactly (a Bellman-Ford
pass always examines all |E| arcs, so checks = passes * |E|; a settled or dequeued vertex examines all
its out-arcs, so scans += len(adj[u])). Only successful relaxations and heap operations are counted inline. The remaining timing overhead is measured
separately against the uncounted copies at the end of this module (``*_plain``).

Common conventions
------------------
* ``dist[v]`` is ``math.inf`` for vertices not reached; ``pred[v]`` is -1 for the source and unreached vertices.
* Dijkstra variants follow CLRS semantics (Cormen et al., 2009, Sec. 24.3): a vertex is *settled* once
  extracted and is never re-processed. RELAX is applied to every outgoing arc, so with a negative arc
  the label of an already-settled vertex can still drop, but the change is not propagated. This is the
  behaviour whose failure under negative weights the experiments measure. All three Dijkstra variants
  stop when the smallest remaining key is infinite (the remaining vertices are unreachable).
* Dijkstra cannot detect negative cycles; its ``neg_cycle`` field is always ``False``.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from heapq import heappop, heappush

INF = math.inf


@dataclass
class SPResult:
    dist: list
    pred: list
    neg_cycle: bool = False
    counts: dict = field(default_factory=dict)


# ----------------------------------------------------------------------------------------- Dijkstra
def dijkstra_lazy(g, s: int = 0) -> SPResult:
    """Dijkstra with Python's ``heapq`` binary heap and *lazy deletion*: no DECREASE-KEY; an improved
    vertex is pushed again and stale entries are skipped when popped. Heap holds at most 1 + #relaxations
    entries. O((V + E) lg V) for non-negative weights (heap size O(E), lg E = O(lg V))."""
    n, adj = g.n, g.adj
    dist = [INF] * n
    pred = [-1] * n
    done = [False] * n
    dist[s] = 0
    heap = [(0, s)]
    pushes, pops, stale, scans, relax = 1, 0, 0, 0, 0
    while heap:
        du, u = heappop(heap)
        pops += 1
        if done[u]:
            stale += 1
            continue
        done[u] = True
        du = dist[u]
        au = adj[u]
        scans += len(au)
        for v, w in au:
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                relax += 1
                if not done[v]:
                    heappush(heap, (nd, v))
                    pushes += 1
    return SPResult(dist, pred, False, {"scans": scans, "relax": relax, "pushes": pushes,
                                        "pops": pops, "stale": stale, "settled": sum(done)})


class IndexedMinHeap:
    """Binary min-heap over vertex ids with a position index, supporting DECREASE-KEY in O(lg n)
    (CLRS Sec. 6.5, MIN-HEAP variants). Keys live in the caller's ``key`` list."""

    __slots__ = ("h", "pos", "key", "swaps")

    def __init__(self, items, key):
        self.h = list(items)
        self.key = key
        self.pos = [-1] * len(key)
        for i, v in enumerate(self.h):
            self.pos[v] = i
        self.swaps = 0
        for i in range(len(self.h) // 2 - 1, -1, -1):
            self._down(i)

    def __len__(self):
        return len(self.h)

    def __contains__(self, v):
        return self.pos[v] >= 0

    def _up(self, i):
        h, pos, key = self.h, self.pos, self.key
        v = h[i]
        kv = key[v]
        while i > 0:
            p = (i - 1) >> 1
            u = h[p]
            if key[u] <= kv:
                break
            h[i] = u
            pos[u] = i
            i = p
            self.swaps += 1
        h[i] = v
        pos[v] = i

    def _down(self, i):
        h, pos, key = self.h, self.pos, self.key
        n = len(h)
        v = h[i]
        kv = key[v]
        while True:
            c = 2 * i + 1
            if c >= n:
                break
            if c + 1 < n and key[h[c + 1]] < key[h[c]]:
                c += 1
            u = h[c]
            if key[u] >= kv:
                break
            h[i] = u
            pos[u] = i
            i = c
            self.swaps += 1
        h[i] = v
        pos[v] = i

    def extract_min(self):
        h, pos = self.h, self.pos
        top = h[0]
        last = h.pop()
        pos[top] = -1
        if h:
            h[0] = last
            pos[last] = 0
            self._down(0)
        return top

    def peek(self):
        return self.h[0]

    def decrease_key(self, v):
        self._up(self.pos[v])


def dijkstra_indexed(g, s: int = 0) -> SPResult:
    """CLRS DIJKSTRA (Sec. 24.3) with Q an indexed binary min-heap holding all V vertices initially
    and DECREASE-KEY on every successful relaxation of a queued vertex. O((V + E) lg V); heap size <= V.
    Pure Python (no C-accelerated heap)."""
    n, adj = g.n, g.adj
    dist = [INF] * n
    pred = [-1] * n
    dist[s] = 0
    order = [s] + [v for v in range(n) if v != s]
    Q = IndexedMinHeap(order, dist)
    extracts, dks, scans, relax = 0, 0, 0, 0
    settled = 0
    while len(Q):
        u = Q.peek()
        if dist[u] == INF:
            break
        Q.extract_min()
        extracts += 1
        settled += 1
        du = dist[u]
        au = adj[u]
        scans += len(au)
        for v, w in au:
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                relax += 1
                if Q.pos[v] >= 0:
                    Q.decrease_key(v)
                    dks += 1
    return SPResult(dist, pred, False, {"scans": scans, "relax": relax, "extracts": extracts,
                                        "decrease_keys": dks, "heap_swaps": Q.swaps, "settled": settled})


def dijkstra_array(g, s: int = 0) -> SPResult:
    """CLRS DIJKSTRA with Q kept as an unordered array: EXTRACT-MIN is a linear scan (O(V)) and
    DECREASE-KEY is an O(1) label update, giving O(V^2 + E) = O(V^2) (Cormen et al., 2009, p. 662)."""
    n, adj = g.n, g.adj
    dist = [INF] * n
    pred = [-1] * n
    done = [False] * n
    dist[s] = 0
    scans, relax, extracts, scan_steps = 0, 0, 0, 0
    for _ in range(n):
        u, best = -1, INF
        for x in range(n):
            if not done[x] and dist[x] < best:
                best = dist[x]
                u = x
        scan_steps += n
        if u < 0:
            break
        done[u] = True
        extracts += 1
        au = adj[u]
        scans += len(au)
        for v, w in au:
            nd = best + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                relax += 1
    return SPResult(dist, pred, False, {"scans": scans, "relax": relax, "extracts": extracts,
                                        "scan_steps": scan_steps, "settled": extracts})


# ------------------------------------------------------------------------------------ Bellman-Ford
def bellman_ford(g, s: int = 0) -> SPResult:
    """CLRS BELLMAN-FORD (Sec. 24.1): exactly |V|-1 passes over the edge list, then one checking pass
    that stops at the first violated edge. Theta(VE) relaxation attempts on every input."""
    n, edges = g.n, g.edges
    dist = [INF] * n
    pred = [-1] * n
    dist[s] = 0
    relax = 0
    for _ in range(n - 1):
        for u, v, w in edges:
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                relax += 1
    neg = False
    final = 0
    for u, v, w in edges:
        final += 1
        if dist[u] + w < dist[v]:
            neg = True
            break
    return SPResult(dist, pred, neg, {"checks": max(n - 1, 0) * len(edges), "relax": relax, "passes": max(n - 1, 0),
                                      "final_checks": final})


def bellman_ford_early(g, s: int = 0) -> SPResult:
    """BELLMAN-FORD with early termination: stop as soon as a whole pass changes no label (then every edge
    satisfies the triangle inequality, so the labels are final and no negative cycle is reachable).
    If all |V|-1 passes change something, the CLRS checking pass decides. Worst case Theta(VE), best Theta(E)."""
    n, edges = g.n, g.edges
    dist = [INF] * n
    pred = [-1] * n
    dist[s] = 0
    relax, passes = 0, 0
    stable = n <= 1
    for _ in range(n - 1):
        passes += 1
        changed = False
        for u, v, w in edges:
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                relax += 1
                changed = True
        if not changed:
            stable = True
            break
    neg = False
    final = 0
    if not stable:
        for u, v, w in edges:
            final += 1
            if dist[u] + w < dist[v]:
                neg = True
                break
    return SPResult(dist, pred, neg, {"checks": passes * len(edges), "relax": relax, "passes": passes,
                                      "final_checks": final})


def bellman_ford_fifo(g, s: int = 0) -> SPResult:
    """Queue-based Bellman-Ford (FIFO label-correcting method; Bellman, 1958; Cherkassky et al., 1996).
    Only vertices whose label dropped are rescanned. ``cnt[v]`` is the number of arcs of the walk that
    witnesses the current label of v; cnt[v] >= |V| proves a reachable negative cycle (proof in the
    theoretical analysis). Worst case O(VE)."""
    n, adj = g.n, g.adj
    dist = [INF] * n
    pred = [-1] * n
    cnt = [0] * n
    inq = [False] * n
    dist[s] = 0
    q = deque([s])
    inq[s] = True
    scans, relax, enq = 0, 0, 1
    neg = False
    while q and not neg:
        u = q.popleft()
        inq[u] = False
        du = dist[u]
        au = adj[u]
        scans += len(au)
        for v, w in au:
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                relax += 1
                cnt[v] = cnt[u] + 1
                if cnt[v] >= n:
                    neg = True
                    break
                if not inq[v]:
                    inq[v] = True
                    q.append(v)
                    enq += 1
    return SPResult(dist, pred, neg, {"scans": scans, "relax": relax, "enqueues": enq})


ALGORITHMS = {
    "dijkstra_lazy": dijkstra_lazy,
    "dijkstra_indexed": dijkstra_indexed,
    "dijkstra_array": dijkstra_array,
    "bellman_ford": bellman_ford,
    "bellman_ford_early": bellman_ford_early,
    "bellman_ford_fifo": bellman_ford_fifo,
}
DIJKSTRAS = ("dijkstra_lazy", "dijkstra_indexed", "dijkstra_array")
BELLMANS = ("bellman_ford", "bellman_ford_early", "bellman_ford_fifo")


# ----------------------------------------------------- uncounted copies (counter-overhead ablation only)
def dijkstra_lazy_plain(g, s: int = 0):
    n, adj = g.n, g.adj
    dist = [INF] * n
    done = [False] * n
    dist[s] = 0
    heap = [(0, s)]
    while heap:
        _, u = heappop(heap)
        if done[u]:
            continue
        done[u] = True
        du = dist[u]
        for v, w in adj[u]:
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                if not done[v]:
                    heappush(heap, (nd, v))
    return dist


def bellman_ford_early_plain(g, s: int = 0):
    n, edges = g.n, g.edges
    dist = [INF] * n
    dist[s] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                changed = True
        if not changed:
            break
    return dist
