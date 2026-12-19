"""Correctness tests. Oracles: SciPy csgraph (compiled, independent) and brute-force path enumeration."""
import math
import random

import pytest

from spbench import generators as G
from spbench.algorithms import ALGORITHMS, BELLMANS, DIJKSTRAS, IndexedMinHeap, bellman_ford_early_plain, \
    dijkstra_lazy_plain
from spbench.graph import Graph
from spbench.oracle import brute_force_distances, scipy_distances
from spbench.theory import bf_clrs_checks, chain_counts, dijkstra_scans

ALL = list(ALGORITHMS)


def check_tree(g, res, s=0):
    """Predecessor consistency: every reached v != s has an arc pred[v]->v with d[v] = d[pred] + w."""
    w = {(u, v): ww for u, v, ww in g.edges}
    for v in range(g.n):
        if v == s or res.dist[v] == math.inf:
            continue
        p = res.pred[v]
        assert p >= 0
        assert res.dist[v] == res.dist[p] + w[(p, v)]


# ------------------------------------------------------------------ edge cases
@pytest.mark.parametrize("alg", ALL)
def test_single_vertex(alg):
    r = ALGORITHMS[alg](Graph.from_edges(1, []), 0)
    assert r.dist == [0] and r.pred == [-1] and not r.neg_cycle


@pytest.mark.parametrize("alg", ALL)
def test_no_edges(alg):
    r = ALGORITHMS[alg](Graph.from_edges(4, []), 0)
    assert r.dist == [0, math.inf, math.inf, math.inf]


@pytest.mark.parametrize("alg", ALL)
def test_unreachable_and_zero_weights(alg):
    g = Graph.from_edges(5, [(0, 1, 0), (1, 2, 0), (2, 1, 3), (3, 4, 1)])
    r = ALGORITHMS[alg](g, 0)
    assert r.dist == [0, 0, 0, math.inf, math.inf]
    check_tree(g, r)


@pytest.mark.parametrize("alg", ALL)
def test_clrs_figure_24_6(alg):
    # CLRS Figure 24.6 (Dijkstra example): s=0, t=1, x=2, y=3, z=4
    e = [(0, 1, 10), (0, 3, 5), (1, 2, 1), (1, 3, 2), (2, 4, 4), (3, 1, 3), (3, 2, 9), (3, 4, 2), (4, 0, 7), (4, 2, 6)]
    r = ALGORITHMS[alg](Graph.from_edges(5, e), 0)
    assert r.dist == [0, 8, 9, 5, 7]


@pytest.mark.parametrize("alg", BELLMANS)
def test_clrs_figure_24_4_negative(alg):
    # CLRS Figure 24.4 (Bellman-Ford example): s=0, t=1, x=2, y=3, z=4
    e = [(0, 1, 6), (0, 3, 7), (1, 2, 5), (1, 3, 8), (1, 4, -4), (2, 1, -2), (3, 2, -3), (3, 4, 9), (4, 0, 2), (4, 2, 7)]
    r = ALGORITHMS[alg](Graph.from_edges(5, e), 0)
    assert r.dist == [0, 2, 4, 7, -2] and not r.neg_cycle


@pytest.mark.parametrize("alg", BELLMANS)
def test_negative_cycle_detected(alg):
    g = Graph.from_edges(4, [(0, 1, 1), (1, 2, -1), (2, 3, -1), (3, 1, 1)])
    assert ALGORITHMS[alg](g, 0).neg_cycle


@pytest.mark.parametrize("alg", BELLMANS)
def test_unreachable_negative_cycle_ignored(alg):
    g = Graph.from_edges(5, [(0, 1, 2), (2, 3, -5), (3, 2, 1), (3, 4, 1)])
    r = ALGORITHMS[alg](g, 0)
    assert not r.neg_cycle and r.dist[:2] == [0, 2] and r.dist[2] == math.inf


def test_dijkstra_fails_on_negative_arc():
    # 0->1 (1), 0->2 (3), 2->1 (-3), 1->3 (1): Dijkstra settles 1 with label 1, then 2 lowers it to 0 but
    # never rescans 1, so d[3] stays 2 instead of 1. Bellman-Ford gets 1.
    g = Graph.from_edges(4, [(0, 1, 1), (0, 2, 3), (2, 1, -3), (1, 3, 1)])
    for a in DIJKSTRAS:
        assert ALGORITHMS[a](g, 0).dist[3] == 2
    for a in BELLMANS:
        assert ALGORITHMS[a](g, 0).dist == [0, 0, 3, 1]


# ------------------------------------------------------------------ indexed heap
def test_indexed_heap_orders_and_decreases():
    rng = random.Random(1)
    key = [rng.randint(0, 1000) for _ in range(200)]
    h = IndexedMinHeap(range(200), key)
    for v in rng.sample(range(200), 60):
        key[v] -= rng.randint(0, 500)
        h.decrease_key(v)
    out = [key[h.extract_min()] for _ in range(200)]
    assert out == sorted(key)


# ------------------------------------------------------------------ oracle agreement on generated families
FAMS_NONNEG = [("rand", 64), ("rand", 300), ("grid", 64), ("grid", 289), ("dense", 60)]


@pytest.mark.parametrize("fam,n", FAMS_NONNEG)
@pytest.mark.parametrize("seed", range(5))
def test_all_agree_with_scipy_nonnegative(fam, n, seed):
    g = G.FAMILIES[fam](n, random.Random(seed))
    ref = scipy_distances(g)
    for a in ALL:
        r = ALGORITHMS[a](g, 0)
        assert r.dist == ref, a
        assert not r.neg_cycle
        check_tree(g, r)


@pytest.mark.parametrize("seed", range(10))
def test_bellmans_agree_with_scipy_negative(seed):
    g = G.negative(200, random.Random(seed), H=100)
    assert g.negative_fraction() > 0
    ref = scipy_distances(g)
    assert ref is not None
    for a in BELLMANS:
        r = ALGORITHMS[a](g, 0)
        assert r.dist == ref and not r.neg_cycle
        check_tree(g, r)


@pytest.mark.parametrize("seed", range(10))
def test_negcyc_generator_and_detection(seed):
    g = G.with_negative_cycle(150, random.Random(seed), H=100)
    assert scipy_distances(g) is None
    for a in BELLMANS:
        assert ALGORITHMS[a](g, 0).neg_cycle


@pytest.mark.parametrize("seed", range(30))
def test_brute_force_tiny(seed):
    rng = random.Random(seed)
    g = G.negative(7, rng, H=30, degree=2)
    ref = brute_force_distances(g)
    assert scipy_distances(g) == ref
    for a in BELLMANS:
        assert ALGORITHMS[a](g, 0).dist == ref
    gp = G.rand_sparse(7, rng, degree=2)
    refp = brute_force_distances(gp)
    for a in ALL:
        assert ALGORITHMS[a](gp, 0).dist == refp


def test_reweighting_preserves_cycle_weights():
    rng = random.Random(5)
    g = G.negative(50, rng, H=100)
    w = {(u, v): ww for u, v, ww in g.edges}
    # any 2-cycle u->v->u has the weight of the original pair (>= 2) whatever the potentials
    for (u, v), ww in w.items():
        if (v, u) in w:
            assert ww + w[(v, u)] >= 2


# ------------------------------------------------------------------ exact counts
@pytest.mark.parametrize("n", [2, 3, 10, 64, 200])
def test_chain_exact_counts(n):
    g = G.chain_reverse(n)
    pred = chain_counts(n)
    for a, exp in pred.items():
        c = ALGORITHMS[a](g, 0).counts
        for k, v in exp.items():
            assert c[k] == v, (a, k)


@pytest.mark.parametrize("seed", range(3))
def test_bf_clrs_checks_formula(seed):
    g = G.rand_sparse(100, random.Random(seed))
    r = ALGORITHMS["bellman_ford"](g, 0)
    assert r.counts["checks"] == bf_clrs_checks(g.n, g.m) and r.counts["final_checks"] == g.m


@pytest.mark.parametrize("fam", ["rand", "grid"])
def test_dijkstra_scans_formula(fam):
    g = G.FAMILIES[fam](256, random.Random(3))
    for a in DIJKSTRAS:
        assert ALGORITHMS[a](g, 0).counts["scans"] == dijkstra_scans(g)


def test_plain_copies_match():
    g = G.rand_sparse(300, random.Random(9))
    assert dijkstra_lazy_plain(g, 0) == ALGORITHMS["dijkstra_lazy"](g, 0).dist
    assert bellman_ford_early_plain(g, 0) == ALGORITHMS["bellman_ford_early"](g, 0).dist


def test_generators_are_deterministic_and_simple():
    for fam, n in [("rand", 100), ("grid", 100), ("dense", 40), ("neg", 100), ("negcyc", 100), ("chain", 50)]:
        a = G.FAMILIES[fam](n, random.Random(42))
        b = G.FAMILIES[fam](n, random.Random(42))
        assert a.edges == b.edges
        pairs = [(u, v) for u, v, _ in a.edges]
        assert len(pairs) == len(set(pairs))
        assert all(u != v for u, v in pairs)
