"""Levenshtein edit distance by five dynamic-programming strategies (own code).

Problem: given strings a (length m) and b (length n), the minimum number of single-character
insertions, deletions and substitutions turning a into b (Levenshtein, 1966; Wagner & Fischer, 1974).
Recurrence (Wagner & Fischer, 1974; CLRS Problem 15-5 with unit costs):

    D(i, 0) = i,  D(0, j) = j,
    D(i, j) = min( D(i-1, j) + 1,  D(i, j-1) + 1,  D(i-1, j-1) + [a_i != b_j] )

Strategies
----------
naive           plain recursion, no reuse (exponential; tiny inputs only)
memo            top-down recursion with a dict memo, full recurrence at every state
memo_shortcut   top-down, but when a_i == b_j it returns D(i-1, j-1) directly (Lemma 1 of the
                theoretical analysis: this is always optimal for unit costs), so it may skip states
tab             bottom-up tabulation of the full (m+1) x (n+1) table (keeps the table, so an
                alignment can be traced back)
two_row         bottom-up with two rows of length min(m, n) + 1: distance only, O(min(m, n)) space
hirschberg      Hirschberg's (1975) divide and conquer: an optimal alignment in O(m + n) space

Each function returns (distance, info) where info holds exact operation counts. Counts are derived
outside inner loops (e.g. cells = (m+1)(n+1)) so they cost nothing in timed runs.
"""
from __future__ import annotations

import sys


# ------------------------------------------------------------------------------------------ naive
def naive(a: str, b: str):
    calls = 0

    def D(i, j):
        nonlocal calls
        calls += 1
        if i == 0:
            return j
        if j == 0:
            return i
        return min(D(i - 1, j) + 1, D(i, j - 1) + 1, D(i - 1, j - 1) + (a[i - 1] != b[j - 1]))

    d = D(len(a), len(b))
    return d, {"calls": calls}


# ------------------------------------------------------------------------------------------- memo
def _ensure_recursion(depth: int):
    need = depth + 200
    if sys.getrecursionlimit() < need:
        sys.setrecursionlimit(need)


def memo(a: str, b: str):
    """Top-down memoisation (Michie, 1968; CLRS Sec. 15.3), full recurrence. Recursion depth <= m + n + 1."""
    m, n = len(a), len(b)
    _ensure_recursion(m + n + 2)
    M = {}

    def D(i, j):
        key = (i, j)
        if key in M:
            return M[key]
        if i == 0:
            r = j
        elif j == 0:
            r = i
        else:
            r = min(D(i - 1, j) + 1, D(i, j - 1) + 1, D(i - 1, j - 1) + (a[i - 1] != b[j - 1]))
        M[key] = r
        return r

    d = D(m, n)
    inner = sum(1 for (i, j) in M if i and j)
    return d, {"states": len(M), "calls": 1 + 3 * inner}


def memo_shortcut(a: str, b: str):
    """Top-down memoisation with the match shortcut: if a_i == b_j then D(i, j) = D(i-1, j-1)."""
    m, n = len(a), len(b)
    _ensure_recursion(m + n + 2)
    M = {}

    def D(i, j):
        key = (i, j)
        if key in M:
            return M[key]
        if i == 0:
            r = j
        elif j == 0:
            r = i
        elif a[i - 1] == b[j - 1]:
            r = D(i - 1, j - 1)
        else:
            r = 1 + min(D(i - 1, j), D(i, j - 1), D(i - 1, j - 1))
        M[key] = r
        return r

    d = D(m, n)
    calls = 1
    for (i, j) in M:
        if i and j:
            calls += 1 if a[i - 1] == b[j - 1] else 3
    return d, {"states": len(M), "calls": calls}


# -------------------------------------------------------------------------------------------- tab
def tab(a: str, b: str):
    """Bottom-up tabulation of the whole table (Wagner & Fischer, 1974). Returns the table in info so
    that ``traceback`` can recover an alignment; Theta(mn) time and space."""
    m, n = len(a), len(b)
    T = [list(range(n + 1))]
    prev = T[0]
    for i in range(1, m + 1):
        ai = a[i - 1]
        cur = [i] + [0] * n
        for j in range(1, n + 1):
            x = prev[j] + 1
            y = cur[j - 1] + 1
            z = prev[j - 1] + (ai != b[j - 1])
            if y < x:
                x = y
            if z < x:
                x = z
            cur[j] = x
        T.append(cur)
        prev = cur
    return T[m][n], {"cells": (m + 1) * (n + 1), "table": T}


def traceback(a: str, b: str, T):
    """Recover one optimal edit script from a full table: list of ops ('M','S','D','I')."""
    i, j = len(a), len(b)
    ops = []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and T[i][j] == T[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            ops.append("M" if a[i - 1] == b[j - 1] else "S"); i -= 1; j -= 1
        elif i > 0 and T[i][j] == T[i - 1][j] + 1:
            ops.append("D"); i -= 1
        else:
            ops.append("I"); j -= 1
    ops.reverse()
    return ops


# ---------------------------------------------------------------------------------------- two_row
def two_row(a: str, b: str):
    """Two rows of length min(m, n) + 1 (distance only). Same inner loop as ``tab``."""
    if len(b) > len(a):
        a, b = b, a                       # make b the shorter string (rows indexed by b)
    m, n = len(a), len(b)
    prev = list(range(n + 1))
    cur = [0] * (n + 1)
    for i in range(1, m + 1):
        ai = a[i - 1]
        cur[0] = i
        for j in range(1, n + 1):
            x = prev[j] + 1
            y = cur[j - 1] + 1
            z = prev[j - 1] + (ai != b[j - 1])
            if y < x:
                x = y
            if z < x:
                x = z
            cur[j] = x
        prev, cur = cur, prev
    return prev[n], {"cells": (m + 1) * (n + 1)}


def _last_row(a: str, b: str):
    """Last row of the DP table for a vs b, two-row style; returns (row, cells computed)."""
    n = len(b)
    prev = list(range(n + 1))
    cur = [0] * (n + 1)
    for i in range(1, len(a) + 1):
        ai = a[i - 1]
        cur[0] = i
        for j in range(1, n + 1):
            x = prev[j] + 1
            y = cur[j - 1] + 1
            z = prev[j - 1] + (ai != b[j - 1])
            if y < x:
                x = y
            if z < x:
                x = z
            cur[j] = x
        prev, cur = cur, prev
    return prev, len(a) * n


# -------------------------------------------------------------------------------------- hirschberg
def hirschberg(a: str, b: str):
    """Hirschberg (1975) divide and conquer for an optimal edit script in linear space.
    Split a at its middle; the best split column of b minimises forward(a_top, b[:k]) +
    reverse(a_bottom, b[k:]); recurse on both halves. Recursion depth O(log m)."""
    cells = 0

    def rec(a, b):
        nonlocal cells
        m, n = len(a), len(b)
        if m == 0:
            return ["I"] * n
        if n == 0:
            return ["D"] * m
        if m == 1:
            # one character of a against b: match it if possible, otherwise substitute (or delete if n == 0)
            ch = a[0]
            k = b.find(ch)
            cells += n
            if k >= 0:
                return ["I"] * k + ["M"] + ["I"] * (n - k - 1)
            return ["S"] + ["I"] * (n - 1)
        mid = m // 2
        top, c1 = _last_row(a[:mid], b)
        bot, c2 = _last_row(a[mid:][::-1], b[::-1])
        cells += c1 + c2
        best_k, best = 0, None
        for k in range(n + 1):
            v = top[k] + bot[n - k]
            if best is None or v < best:
                best, best_k = v, k
        return rec(a[:mid], b[:best_k]) + rec(a[mid:], b[best_k:])

    ops = rec(a, b)
    dist = sum(1 for o in ops if o != "M")
    return dist, {"cells": cells, "ops": ops}


def apply_script(a: str, b: str, ops) -> bool:
    """Check that an edit script turns a into b (M/S consume one char of each, D of a, I of b)."""
    i = j = 0
    for o in ops:
        if o == "M":
            if a[i] != b[j]:
                return False
            i += 1; j += 1
        elif o == "S":
            i += 1; j += 1
        elif o == "D":
            i += 1
        elif o == "I":
            j += 1
        else:
            return False
    return i == len(a) and j == len(b)


ALGORITHMS = {
    "memo": memo,
    "memo_shortcut": memo_shortcut,
    "tab": tab,
    "two_row": two_row,
    "hirschberg": hirschberg,
}
