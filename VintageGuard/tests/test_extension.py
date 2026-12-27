"""Partition tests independent of the covering optimizer."""

import unittest, sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from guard import compare, risk, joint_minimum
from extended_audit import forced, components, load, MODELS


def star(n):
    x = list(map(str, range(1, n + 1)))
    A = ["win", *x, "miss"]
    B = ["miss", *x[1:], x[0], "win"]
    rank = lambda r: {x: i for i, x in enumerate(r, 1)}
    old = {x: int(x == "win") for x in A}
    new = {x: int(x != "miss") for x in A}
    return rank(A), rank(B), old, new, x


class Extension(unittest.TestCase):
    def test_constant_local_unbounded_global(self):
        for n in [2, 3, 4, 5, 6, 10, 16, 32, 80]:
            a, b, y, z, x = star(n)
            r, group, _ = compare(a, b, y, z, range(1, n + 2))
            self.assertEqual(group, set(x))
            self.assertEqual(max(q["need"] for q in r), 1)
            self.assertEqual(forced(r)["peak_bound"], n)
            self.assertTrue(all(q["m0"] == q["m1"] == q["protected"] == 1 for q in r))
            for k in range(2, n + 1):
                self.assertEqual(compare(a, b, y, z, [k])[1], {"1", str(k)})

    def test_partition_visibility(self):
        for n in range(2, 6):
            a, b, y, z, x = star(n)
            for assignment in product(range(3), repeat=n):
                batch = dict(zip(x, assignment))

                def safe(visible):
                    actual = {i: (z if i in batch and visible[batch[i]] else y)[i] for i in a}
                    return all(
                        sum(actual[i] * ((a[i] <= k) - (b[i] <= k)) for i in a) > 0
                        for k in range(1, n + 2)
                    )

                self.assertEqual(
                    all(safe(state) for state in product((0, 1), repeat=3)),
                    len(set(assignment)) == 1,
                )

    def test_bad_inputs(self):
        a, b, y, z, x = star(3)
        for wrong in [{"1": 1.0}, {"1": True}]:
            with self.assertRaises(ValueError):
                compare(a | wrong, b, y, z, [1])
        with self.assertRaises(ValueError):
            compare(a, b, y, z, [2.5])
        with self.assertRaises(ValueError):
            compare(*[{"a b": 1} for i in range(4)], [1])
        self.assertEqual(joint_minimum(iter([(frozenset("xy"), 2)])), set("xy"))
        self.assertEqual(
            components([("a", "b"), ("c", "d"), ("d", "a"), ("e", "f")]), [list("abcd"), list("ef")]
        )

    def test_rank_compression(self):
        f = load("frozen")
        s = load("scored")
        self.assertEqual(len(f), 32)
        self.assertEqual(set(f), set(s))
        for key, group in s.items():
            for m in MODELS:
                by_score = sorted(group, key=lambda x: f[key][x][m])
                self.assertEqual([group[x][m] for x in by_score], list(range(1, len(group) + 1)))

    def test_long_path(self):
        self.assertEqual(risk(1, 1100, 1100).denominator, 1101)
