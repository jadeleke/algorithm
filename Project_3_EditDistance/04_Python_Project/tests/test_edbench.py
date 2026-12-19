"""Correctness tests. Oracle: RapidFuzz's compiled Levenshtein distance; naive recursion on tiny inputs."""
import itertools
import random

import pytest
from rapidfuzz.distance import Levenshtein

from edbench.algorithms import ALGORITHMS, apply_script, hirschberg, memo, memo_shortcut, naive, tab, traceback, two_row
from edbench.theory import (hirschberg_cells_bound, hirschberg_cells_pow2, memo_calls_full, naive_calls,
                            naive_calls_closed, table_cells)
from edbench.workloads import FAMILIES, make_pair, mutate

ALL = list(ALGORITHMS)
KNOWN = [("", "", 0), ("", "abc", 3), ("abc", "", 3), ("a", "a", 0), ("a", "b", 1), ("kitten", "sitting", 3),
         ("flaw", "lawn", 2), ("intention", "execution", 5), ("abc", "cba", 2), ("ACGT", "TGCA", 4),
         ("sunday", "saturday", 3)]


@pytest.mark.parametrize("a,b,d", KNOWN)
@pytest.mark.parametrize("alg", ALL)
def test_known_values(alg, a, b, d):
    assert ALGORITHMS[alg](a, b)[0] == d


@pytest.mark.parametrize("a,b,d", KNOWN)
def test_naive_known(a, b, d):
    assert naive(a, b)[0] == d


def test_exhaustive_tiny_binary():
    words = ["".join(p) for k in range(5) for p in itertools.product("ab", repeat=k)]
    for a in words:
        for b in words:
            ref = Levenshtein.distance(a, b)
            assert naive(a, b)[0] == ref
            for alg in ALL:
                assert ALGORITHMS[alg](a, b)[0] == ref, (alg, a, b)


@pytest.mark.parametrize("fam", FAMILIES)
@pytest.mark.parametrize("n", [1, 7, 64, 300])
@pytest.mark.parametrize("seed", range(3))
def test_agree_with_rapidfuzz(fam, n, seed):
    a, b = make_pair(fam, n, random.Random(seed))
    ref = Levenshtein.distance(a, b)
    for alg in ALL:
        assert ALGORITHMS[alg](a, b)[0] == ref, alg


@pytest.mark.parametrize("seed", range(20))
def test_unequal_lengths(seed):
    rng = random.Random(seed)
    a = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 120)))
    b = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 120)))
    ref = Levenshtein.distance(a, b)
    for alg in ALL:
        assert ALGORITHMS[alg](a, b)[0] == ref
    dh, ih = hirschberg(a, b)
    assert apply_script(a, b, ih["ops"]) and ih["cells"] <= hirschberg_cells_bound(len(a), len(b))
    assert memo_shortcut(a, b)[1]["states"] <= memo(a, b)[1]["states"]


@pytest.mark.parametrize("seed", range(20))
def test_alignments_valid_and_optimal(seed):
    rng = random.Random(seed)
    a, b = make_pair(rng.choice(FAMILIES), rng.randint(1, 150), rng)
    d, info = tab(a, b)
    ops = traceback(a, b, info["table"])
    assert apply_script(a, b, ops) and sum(o != "M" for o in ops) == d
    dh, ih = hirschberg(a, b)
    assert dh == d and apply_script(a, b, ih["ops"])
    assert ih["cells"] <= hirschberg_cells_bound(len(a), len(b))


@pytest.mark.parametrize("m,n", [(0, 0), (1, 5), (5, 1), (13, 17), (40, 40)])
def test_exact_counts(m, n):
    rng = random.Random(m * 100 + n)
    a = "".join(rng.choice("ACGT") for _ in range(m))
    b = "".join(rng.choice("ACGT") for _ in range(n))
    assert tab(a, b)[1]["cells"] == table_cells(m, n)
    assert two_row(a, b)[1]["cells"] == table_cells(m, n)
    info = memo(a, b)[1]
    assert info["states"] == (table_cells(m, n) if m and n else 1)
    assert info["calls"] == memo_calls_full(m, n)


def test_memo_full_counts_square():
    # Full recurrence: every one of the (n+1)^2 states is reached, and each interior state makes 3 calls
    for n in [1, 2, 5, 20, 60]:
        a, b = make_pair("rand4", n, random.Random(n))
        info = memo(a, b)[1]
        assert info["states"] == table_cells(n, n)
        assert info["calls"] == memo_calls_full(n, n)


def test_shortcut_identical_and_disjoint():
    for n in [1, 10, 100]:
        a, b = make_pair("ident", n, random.Random(n))
        info = memo_shortcut(a, b)[1]
        assert info["states"] == n + 1 and info["calls"] == n + 1
        a, b = make_pair("disjoint", n, random.Random(n))
        full = memo(a, b)[1]["states"]
        assert memo_shortcut(a, b)[1]["states"] == full


@pytest.mark.parametrize("m,n", [(0, 3), (2, 2), (3, 4), (6, 6), (7, 5)])
def test_naive_call_formula(m, n):
    a = "".join(random.Random(1).choice("AB") for _ in range(m))
    b = "".join(random.Random(2).choice("AB") for _ in range(n))
    assert naive(a, b)[1]["calls"] == naive_calls(m, n)


@pytest.mark.parametrize("m,n", [(0, 0), (1, 1), (2, 2), (3, 5), (6, 4), (9, 9)])
def test_naive_closed_form(m, n):
    assert naive_calls(m, n) == naive_calls_closed(m, n)


@pytest.mark.parametrize("fam", FAMILIES)
@pytest.mark.parametrize("k", [0, 1, 3, 6, 8])
def test_hirschberg_exact_cells_pow2(fam, k):
    n = 2 ** k
    a, b = make_pair(fam, n, random.Random(k))
    assert hirschberg(a, b)[1]["cells"] == hirschberg_cells_pow2(n, n)


def test_mutate_respects_budget():
    rng = random.Random(3)
    for _ in range(50):
        a = "".join(rng.choice("ACGT") for _ in range(rng.randint(5, 80)))
        k = rng.randint(0, 10)
        assert Levenshtein.distance(a, mutate(a, k, rng)) <= k


def test_generators_deterministic():
    for fam in FAMILIES:
        assert make_pair(fam, 50, random.Random(9)) == make_pair(fam, 50, random.Random(9))
        a, b = make_pair(fam, 50, random.Random(9))
        assert len(a) == len(b) == 50


def test_deep_recursion_memo():
    a, b = make_pair("rand4", 1500, random.Random(1))
    assert memo_shortcut(a, b)[0] == Levenshtein.distance(a, b)
