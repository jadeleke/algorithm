"""Correctness tests. Python's built-in sorted() is the oracle throughout."""
import random
import sys

import pytest

from sortbench.algorithms import ALGORITHMS, merge_sort, quick_sort, randomized_quick_sort
from sortbench.counting import CountedKey, ComparisonCounter, count_comparisons
from sortbench import theory
from sortbench.workloads import DISTRIBUTIONS

ALGS = list(ALGORITHMS.items())


def run(fn, data, seed=0):
    a = list(data)
    fn(a, random.Random(seed))
    return a


EDGE_CASES = {
    "empty": [],
    "single": [5],
    "two_sorted": [1, 2],
    "two_reversed": [2, 1],
    "all_equal": [7] * 50,
    "negatives": [3, -1, -7, 0, 2, -1, 10, -100],
    "sorted": list(range(100)),
    "reversed": list(range(100, 0, -1)),
    "two_values": [1, 0] * 30,
    "large_ints": [2**70, -2**65, 0, 2**70, 1],
}


@pytest.mark.parametrize("name,fn", ALGS)
@pytest.mark.parametrize("case", list(EDGE_CASES))
def test_edge_cases_match_oracle(name, fn, case):
    data = EDGE_CASES[case]
    assert run(fn, data) == sorted(data)


@pytest.mark.parametrize("name,fn", ALGS)
def test_small_instance_oracle_exhaustive(name, fn):
    """Small-instance oracle: every list over {0,1,2} of length <= 6 (1,093 inputs)."""
    from itertools import product
    for n in range(7):
        for t in product(range(3), repeat=n):
            assert run(fn, t) == sorted(t), t


@pytest.mark.parametrize("name,fn", ALGS)
@pytest.mark.parametrize("dist", list(DISTRIBUTIONS))
def test_workloads_match_oracle(name, fn, dist):
    for n in (0, 1, 2, 3, 17, 256, 1000):
        for seed in range(3):
            data = DISTRIBUTIONS[dist](n, seed)
            assert run(fn, data, seed) == sorted(data)


@pytest.mark.parametrize("name,fn", ALGS)
def test_random_fuzz(name, fn):
    rng = random.Random(12345)
    for _ in range(200):
        n = rng.randrange(0, 300)
        data = [rng.randrange(-50, 50) for _ in range(n)]
        assert run(fn, data, rng.randrange(10**6)) == sorted(data)


def test_merge_sort_is_stable():
    rng = random.Random(1)
    recs = [(rng.randrange(5), i) for i in range(500)]
    keys = [_Rec(k, i) for k, i in recs]
    merge_sort(keys)
    assert [(r.k, r.i) for r in keys] == sorted(recs, key=lambda t: t[0])  # sorted() is stable


def test_quick_sort_is_not_stable_witness():
    """A concrete witness that Lomuto Quick Sort is not stable (documented property)."""
    keys = [_Rec(1, 0), _Rec(1, 1), _Rec(0, 2)]
    quick_sort(keys)
    assert [r.i for r in keys] != [2, 0, 1]


class _Rec:
    __slots__ = ("k", "i")

    def __init__(self, k, i):
        self.k, self.i = k, i

    def __le__(self, other):
        return self.k <= other.k


@pytest.mark.parametrize("dist", ["sorted", "reverse"])
def test_deep_worst_case_no_recursion_error(dist):
    """Deterministic Quick Sort on 20,000 ordered keys: depth would be ~n without
    smaller-side recursion and exceed CPython's limit; it must complete."""
    n = 20_000
    assert n > sys.getrecursionlimit()
    data = DISTRIBUTIONS[dist](n, 0)
    a = list(data)
    quick_sort(a)
    assert a == sorted(data)


def test_counted_key_rejects_other_operators():
    c = ComparisonCounter()
    with pytest.raises(TypeError):
        _ = CountedKey(1, c) < CountedKey(2, c)


# ------------------------------------------------------------- exact theoretical counts
@pytest.mark.parametrize("n", [1, 2, 10, 100, 1000])
@pytest.mark.parametrize("dist", ["sorted", "reverse"])
def test_quicksort_ordered_input_is_n_choose_2(n, dist):
    cmp, out = count_comparisons(quick_sort, DISTRIBUTIONS[dist](n, 0))
    assert cmp == theory.quicksort_worst_comparisons(n)
    assert out == sorted(out)


@pytest.mark.parametrize("fn", [quick_sort, randomized_quick_sort])
def test_quicksort_all_equal_is_n_choose_2(fn):
    n = 500
    cmp, _ = count_comparisons(fn, [3] * n, random.Random(0))
    assert cmp == theory.quicksort_worst_comparisons(n)


@pytest.mark.parametrize("k", range(1, 12))
def test_mergesort_pow2_sorted_and_reverse(k):
    n = 2 ** k
    c_sorted, _ = count_comparisons(merge_sort, list(range(n)))
    c_rev, _ = count_comparisons(merge_sort, list(range(n, 0, -1)))
    assert c_sorted == c_rev == theory.mergesort_best_comparisons_pow2(n)


@pytest.mark.parametrize("n", list(range(0, 70)) + [1000, 1023, 1025])
def test_mergesort_sorted_recurrences_any_n(n):
    assert count_comparisons(merge_sort, list(range(n)))[0] == theory.mergesort_comparisons_sorted(n)
    assert count_comparisons(merge_sort, list(range(n, 0, -1)))[0] == theory.mergesort_comparisons_reverse(n)


def test_mergesort_within_pow2_bounds_on_random():
    rng = random.Random(7)
    for k in range(2, 12):
        n = 2 ** k
        for _ in range(5):
            data = list(range(n)); rng.shuffle(data)
            c, _ = count_comparisons(merge_sort, data)
            assert theory.mergesort_best_comparisons_pow2(n) <= c <= theory.mergesort_worst_comparisons_pow2(n)


def test_expected_comparisons_closed_form():
    for n in (2, 3, 5, 10, 40):
        assert abs(float(theory.quicksort_expected_exact(n)) - theory.quicksort_expected_comparisons(n)) < 1e-9


def test_randomized_quicksort_mean_close_to_expectation():
    """Statistical sanity check: mean over 400 runs within 3% of 2(n+1)H_n - 4n."""
    n, runs = 200, 400
    rng = random.Random(2024)
    total = 0
    for _ in range(runs):
        total += count_comparisons(randomized_quick_sort, list(range(n)), rng)[0]
    assert abs(total / runs / theory.quicksort_expected_comparisons(n) - 1) < 0.03


def test_workloads_are_reproducible_and_well_formed():
    for name, gen in DISTRIBUTIONS.items():
        assert gen(500, 42) == gen(500, 42)
        assert len(gen(500, 42)) == 500
    assert sorted(DISTRIBUTIONS["random"](300, 1)) == list(range(300))
    assert set(DISTRIBUTIONS["duplicates"](1000, 1)) <= set(range(10))
