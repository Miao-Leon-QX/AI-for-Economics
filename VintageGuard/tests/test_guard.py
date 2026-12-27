"""Direct state enumeration without reusing the two-cover reduction."""

import sys, random, unittest, csv
from itertools import combinations, product, permutations, accumulate
from pathlib import Path
from fractions import Fraction

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from guard import compare, greedy, risk, joint_minimum


def subsets(s):
    return (set(t) for i in range(len(s) + 1) for t in combinations(sorted(s), i))


def valid(bundle, a, b, old, new, ks):
    changed = {x for x in a if old[x] != new[x]}

    def margin(k, s):
        return sum(((a[x] <= k) - (b[x] <= k)) * (new[x] if x in s else old[x]) for x in a)

    for k in ks:
        m = margin(k, set())
        if m * margin(k, changed) <= 0:
            continue
        for s in subsets(changed - bundle):
            if m * margin(k, s) <= 0 or m * margin(k, s | bundle) <= 0:
                return False
    return True


class Guard(unittest.TestCase):
    def test_direct(self):
        rng = random.Random(1701)
        for iteration in range(300):
            n = rng.randint(3, 8)
            keys = [str(i) for i in range(n)]
            ks = range(1, n)

            def ranks():
                return dict(zip(keys, rng.sample(range(1, n + 1), n)))

            def outcomes():
                return dict(zip(keys, rng.choices([0, 1], k=n)))

            old, new = outcomes(), outcomes()
            a, b, c = ranks(), ranks(), ranks()
            changed = {x for x in keys if old[x] != new[x]}
            args = [(a, b, old, new, ks), (a, c, old, new, ks)]
            rows = []
            for arg in args:
                scores, bundle, cs = compare(*arg)
                opt = next(u for u in subsets(changed) if valid(u, *arg))
                self.assertEqual(len(bundle), len(opt))
                self.assertTrue(valid(bundle, *arg))
                rows += cs
                for score in scores:
                    if score["eligible"]:
                        self.assertEqual(
                            2 * score["floor"],
                            abs(score["m0"]) + abs(score["m1"]) - score["p"] - score["n"],
                        )
            together = joint_minimum(rows)
            opt = next(u for u in subsets(changed) if all(valid(u, *r) for r in args))
            self.assertEqual(len(together), len(opt))
            self.assertTrue(all(valid(together, *r) for r in args))

    def test_random_order(self):
        for p, n in product(range(4), repeat=2):
            seqs = set(permutations([1] * p + [-1] * n))
            for m in range(1, 5):
                num = sum(min(accumulate(s, initial=m)) <= 0 for s in seqs)
                self.assertEqual(risk(m, p, n), Fraction(num, len(seqs)))

    def test_input_and_ties(self):
        a = {"a": 1, "b": 2}
        b = {"a": 2, "b": 1}
        y = {"a": 0, "b": 0}
        self.assertFalse(compare(a, b, y, y, [1])[0][0]["eligible"])
        with self.assertRaises(ValueError):
            compare(a, b, y, {"a": 2, "b": 0}, [1])
        with self.assertRaises(ValueError):
            greedy({"x": (1, 2)}, {2: 1})

    def test_two_examples(self):
        with (root / "data" / "rank_panel.csv").open() as f:
            data = list(csv.DictReader(f))

        def column(t, name):
            return {
                r["iso3"]: int(r[name])
                for r in data
                if int(r["target"]) == t and r["threshold"] == "0"
            }

        a, b, o, n = [column(2021, c) for c in ["forest", "logit", "y2023", "y2024"]]
        rows, bun, _ = compare(a, b, o, n, range(1, len(a)))
        self.assertEqual(bun, {"BDI", "GNQ", "LBR", "TLS"})
        self.assertEqual(rows[21]["floor"], -1)
        self.assertEqual(rows[21]["uniform_flip"], 1 / 6)
        self.assertTrue(valid(bun, a, b, o, n, [22]))

        def diff(v):
            return sum(
                ((int(r["forest"]) <= 40) - (int(r["mean5"]) <= 40)) * int(r[f"y{v}"])
                for r in data
                if r["target"] == "2020" and r["threshold"] == "0"
            )

        self.assertEqual([diff(i) for i in range(2022, 2027)], [2, 0, -1, 0, 1])


if __name__ == "__main__":
    unittest.main()
