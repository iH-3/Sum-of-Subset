"""Independent coverage checks for the last two windows and their intersection."""
from collections import Counter
import importlib.util
from itertools import combinations, product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]/'proofs/upper71'
with patch.dict(sys.modules), patch.object(sys, 'path', sys.path[:]):
    spec = importlib.util.spec_from_file_location('upper71', HERE/'check.py')
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)


def independent_gaps():
    # Choose T directly. Start with every element of [1,m] available to J.
    # Delete all except m and the ones whose removal uncovers some target.
    stats = [0]*5
    for t in combinations(range(1, 36), 32):
        excess = sum(t[:-1])-496
        if excess > 9:
            continue
        stats[0] += 1
        for m in range(max(41, 34+excess), 52):
            stats[1] += 1
            for a, b, c in product(range(96, 105), range(160, 165), range(224, 230)):
                if not (60 <= b-a <= 65 and 64 <= c-b <= 65):
                    continue
                if b-a <= 63 and (t[-1] >= 34 or a < 64+t[-1]):
                    continue
                stats[2] += 1
                fixed = {a+x for x in t} | {b+x for x in t} | {2*a}
                missing = (set(range(a+1, b)) | set(range(b+1, c)))-fixed
                required = {m}
                for i, z in enumerate((b, c)):
                    # Both gaps exceed m, so each missing point has at
                    # most one possible preimage in the large side.
                    required.update(z-x for x in missing if x < z)
                    missing = {x for x in missing if x > z}
                    if max(required) > m or len(required) > 31:
                        break
                    stats[i+3] += 1
    return tuple(stats)


def example():
    def side(d, a, b, c, L):
        return SimpleNamespace(**dict(zip(check.DEPTHS, reversed(d))), r=len(d)-4,
                               a=a, b=b, c=c, L=L, S=sum(d), lam=L-a-b-c, h=c-b,
                               outer=[a, b, c, L], inner=d)

    s = side([*range(1, 31), 45], 109, 173, 237, 762)
    t = side([*range(1, 32), 33], 96, 160, 224, 749)
    w = SimpleNamespace(both=((s, t), (t, s)), s=s, t=t)
    check.prior.outer.initialize(w)
    return w


class Upper71Tests(unittest.TestCase):
    def test_last_two_gaps(self):
        counts = independent_gaps()
        self.assertEqual(counts, (94, 982, 22396, 4720, 0))
        self.assertEqual(check.check_gaps(), counts)

    def test_joint_window_against_fourfold_sumset(self):
        w = example()
        for h, (v, o) in enumerate(w.both):
            self.assertGreaterEqual(v.L, 3*v.c)
            self.assertLess(v.uend, v.L-o.c)
            self.assertGreater(v.kap, v.c)
            self.assertLess(v.kap+o.h-o.R-1, min(2*o.L-4*o.c, v.L-o.c))
            d = {0, *v.inner, *(-x for x in o.inner)}
            a = d.union(v.outer, (-x for x in o.outer))
            pairs = {x+y for x in a for y in a}
            four = {x+y for x in pairs for y in pairs}
            for mode, key in [(0, 'N'), *product((3, 4), check.DEPTHS)]:
                zs, hi, ps = check.window(v, o, mode, key)
                base = {x+y for x in d for y in d} | {x for x, extra in ps if not extra}
                base.update(z+x for z in zs[:3] for x in d)
                other = {x for x, extra in ps if extra}
                other.update(z+x for z in zs[3:] for x in d)
                actual = set()
                for x in range(v.M+1, hi+1):
                    if x <= v.uend and 2*v.L+x not in four:
                        continue
                    if mode and 2*o.L-x not in four:
                        continue
                    self.assertTrue(x in base or (x > v.uend and x in other))
                    actual.add(x)
                for i in range(len(zs)+1):
                    for j in range(i, len(zs)+1):
                        for left, right in product(('C', 'N', 'R'), repeat=2):
                            if not i and left == 'C':
                                continue
                            q, gs, positions = check.cut(w, [h, mode, key, i, j, left, right])
                            if any(g > 0 for g in gs):
                                continue
                            # First fixed label is always the difference of the two extremes.
                            low = v.L-o.L-positions[0][0]
                            high = v.L-o.L+positions[0][1]-1
                            count = sum(low < x <= high for x in actual)
                            capacity = high-low-q+sum(min(p) > 0 for p in positions)
                            self.assertLessEqual(count, capacity, (h, mode, key, i, j, left, right))

    def test_invalid_inventory_and_exclusion(self):
        with self.assertRaisesRegex(ValueError, 'root inventory'):
            check.finish([])
        w = check.prior.old.fresh((12, (1, 7, 0, 0), (1, 7, 0, 0)), 64)
        check.prior.outer.initialize(w)
        with self.assertRaisesRegex(ValueError, 'smaller maximum inventory'):
            check.branch(w, 0, 36, [[], None, []], Counter(), [])
        with self.assertRaisesRegex(ValueError, 'exclusion type'):
            check.apply(w, [[[0, 4, 'N', 0, 4, 'N', 'R'], [], [[0, 2, []]]]], Counter())
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.apply(w, [[[1, 0, 'N', 1, 3, 'C', 'N'], [], []]], Counter())
        with self.assertRaisesRegex(ValueError, 'cut indices'):
            check.cut(w, [0, 3, 'A', 2, 4, 'R', 'C'])

    def test_first_bad_certificate_row(self):
        w = check.prior.old.fresh((12, (1, 7, 0, 0), (1, 7, 0, 0)), 64)
        check.prior.outer.initialize(w)
        bad = [[0, 3, 'N', 0, 3, 'M', 'R'], [], [[0, 0, [[0, 1]]]]]
        with self.assertRaisesRegex(ValueError, 'opposite'):
            check.apply(w, [bad], Counter())

    def test_extensions_of_the_69_point_set(self):
        def sums(x, y):
            return {a+b for a in x for b in y}

        b = set(range(-31, 32)).union({93, -93, 155, -155, 217, -217})
        twice = sums(b, b)
        self.assertEqual({x for x in twice if x > 248}, {310, 372, 434})
        self.assertEqual({x for x in sums(twice, b) if x > 465}, {527, 589, 651})
        subset = {0}
        for x in b:
            subset |= {s+x for s in subset}
        self.assertEqual(subset, set(range(-961, 962)))
        # Exact half-integer lattice. Include near misses and the three
        # exceptional values at which 466 - s belongs to B+B.
        ends = [1424, 1425, 1426, 1427, 1428, 1429, 1430, 1552, 1676, 1800]
        for p, q in product(ends, repeat=2):
            a = {2*x for x in b}.union({p, -q})
            actual = {0}
            for x in a:
                actual |= {s+x for s in actual}
            four = {0}
            for _ in range(4):
                four = sums(four, a)
            good = p in (1426, 1428) and q in (1426, 1428)
            self.assertEqual(actual <= four, good, (p, q))
            if good:
                self.assertEqual(len(actual), 1923+(p+q)//2)
