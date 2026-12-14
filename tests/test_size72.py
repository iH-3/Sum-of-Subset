"""Independent subset sums, four-term sums, split windows and branch guards."""
import importlib.util
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]/'proofs/size72'
with patch.dict(sys.modules), patch.object(sys, 'path', sys.path[:]):
    spec = importlib.util.spec_from_file_location('size72', HERE/'check.py')
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    from windows72 import sources


def actual(s, t):
    # Every subset can be encoded by complementing the negative choices.
    subsets = 1
    for x in s+t:
        subsets |= subsets << x
    a = (0,)+s+tuple(-x for x in t)
    four = 1
    for _ in range(4):
        bits = 0
        for x in a:
            bits |= four << (x+t[-1])
        four = bits
    return (subsets & ~(four >> (4*t[-1]-sum(t)))).bit_count()


class Size72Tests(unittest.TestCase):
    def test_unbalanced_box(self):
        candidates = set(check.candidates())
        left = product(range(139, 141), range(203, 206), (268, 269), range(827, 831))
        right = list(product((97, 98), range(161, 164), (225, 226), range(785, 789)))
        best = 10**6
        for a, b in product(left, right):
            s = (*range(1, 26), 28, 29, 30, 31, 73, *a)
            t = (*range(1, 34), *b)
            candidates.remove((s, t))
            n = actual(s, t)
            self.assertEqual(check.missing(s, t), n)
            best = min(best, n)
        self.assertFalse(candidates)
        self.assertEqual(best, 39)

    def test_coverage_after_splitting_extremes(self):
        def side(points):
            return SimpleNamespace(**dict(zip(check.outer.KEYS, reversed(points))),
                                   S=sum(points), width=50, w=0, pool=[7, 31], lam=170,
                                   order=[-1, 0, 1], Z={-1: 33, 0: 170, 1: 256})

        a, b = [*range(1, 29), 30, 51, 90], [*range(1, 31), 34, 46]
        s, t = side(a), side(b)
        w = SimpleNamespace(d=64, both=[(s, t), (t, s)], kept=[[0, 1], [0, 1]])
        d = {0, *a, *(-x for x in b)}
        for h, (v, o) in enumerate(w.both):
            if h:
                d = {-x for x in d}
            centers, labels = sources(w, h)
            targets = set(v.pool) | {v.lam+x+y for x in d for y in d}
            targets.update(v.Z[k]+x for x in d for k in (-1, 1))
            inner = d-{v.M, -o.M}
            rebuilt = set(labels)
            for z, dd in centers:
                rebuilt.update(z+x+y for x in inner for y in (inner if dd else [0]))
            self.assertEqual(targets, rebuilt)
            count = 0
            for i in range(len(centers)+1):
                for j in range(i, len(centers)+1):
                    for x, y in product('NBAR', repeat=2):
                        q, guards, points = check.gap(w, [h, i, j, x, y])
                        if any(g > 0 for g in guards):
                            continue
                        lo, hi = labels[0]-points[0][0], labels[0]+points[0][1]
                        hits = sum(lo < z < hi for z in targets)
                        bound = hi-lo-1-q+sum(min(pair) > 0 for pair in points)
                        self.assertLessEqual(hits, bound)
                        count += 1
            self.assertGreater(count, 100)

    def test_partition_and_prerequisites(self):
        w = check.old.fresh((12, (1, 7, 0, 0), (1, 7, 0, 0)), 64)
        w.reflect = w.high_ends = False
        with self.assertRaisesRegex(ValueError, 'nonconsecutive'):
            check.partition(w, 's', [], [[None, 73, []], [75, None, []]])
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.partition(w, 'r', [], [[None, 27, []]])
        w.reflect = True
        check.partition(w, 'r', [], [[None, 27, []]])
        with self.assertRaisesRegex(ValueError, 'high ends'):
            check.rule(w, ['d', 0, 'U', 0, 3, 'M', 'R'])
        check.outer.initialize(w)
        self.assertEqual(len(list(check.prerequisites(w))), 20)
        for v, o in w.both:
            for key, extra in [('U', 10), ('3A', 0), ('4R', 4)]:
                original = check.outer.window(v, o, key)[2]
                extended = check.outer.window(v, o, key, general=True)[2]
                self.assertEqual(len(extended), len(original)+extra)
                self.assertEqual(original, extended[:len(original)])
