"""Seeded string-pair generators. Each returns (a, b) with len(a) == len(b) == n unless stated.

Families
--------
rand2, rand4, rand26   independent uniform strings over alphabets of size 2, 4 and 26
sim1, sim10            a uniform over 4 letters; b = a after round(rho*n) random edits (rho = 1% or 10%),
                       each edit an equally likely substitution, insertion or deletion; b is then
                       truncated or padded with random letters to length n so both strings have length n
ident                  b == a (uniform over 4 letters): best case for the match shortcut
disjoint               a over 'ACGT', b over 'WXYZ': no character ever matches (worst case for the shortcut)
"""
from __future__ import annotations

import random
import string

ALPH = {2: "AB", 4: "ACGT", 26: string.ascii_uppercase}


def rand_str(n: int, sigma: int, rng: random.Random) -> str:
    al = ALPH[sigma]
    return "".join(rng.choice(al) for _ in range(n))


def mutate(a: str, k: int, rng: random.Random, alphabet: str = "ACGT") -> str:
    s = list(a)
    for _ in range(k):
        op = rng.randrange(3)
        if op == 0 and s:                                  # substitution (to a different letter)
            i = rng.randrange(len(s))
            s[i] = rng.choice([c for c in alphabet if c != s[i]])
        elif op == 1:                                      # insertion
            s.insert(rng.randrange(len(s) + 1), rng.choice(alphabet))
        elif s:                                            # deletion
            del s[rng.randrange(len(s))]
    return "".join(s)


def make_pair(family: str, n: int, rng: random.Random):
    if family.startswith("rand"):
        sigma = int(family[4:])
        return rand_str(n, sigma, rng), rand_str(n, sigma, rng)
    if family in ("sim1", "sim10"):
        rho = 0.01 if family == "sim1" else 0.10
        a = rand_str(n, 4, rng)
        b = mutate(a, max(1, round(rho * n)), rng)
        if len(b) > n:
            b = b[:n]
        while len(b) < n:
            b += rng.choice("ACGT")
        return a, b
    if family == "ident":
        a = rand_str(n, 4, rng)
        return a, a
    if family == "disjoint":
        return rand_str(n, 4, rng), "".join(rng.choice("WXYZ") for _ in range(n))
    raise ValueError(family)


FAMILIES = ["rand2", "rand4", "rand26", "sim1", "sim10", "ident", "disjoint"]
