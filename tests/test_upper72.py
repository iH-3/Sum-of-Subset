"""Cross-check the size-73 finish without band counts or assumed full subset sums."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]/'proofs/upper72'
with patch.dict(sys.modules), patch.object(sys, 'path', sys.path[:]):
    spec = importlib.util.spec_from_file_location('upper72', HERE/'check.py')
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    import finish72 as finish


def triples():
    # Allow every opposite outer point independently and ignore lambda at first.
    outer = [*range(95, 109), *range(162, 175), *range(229, 241)]
    for a, b, c in product(range(95, 109), range(162, 175), range(229, 241)):
        if not (61 <= b-a <= 71 and 63 <= c-b <= 70):
            continue
        t = (a, b, c)
        possible = {x+y for x in t for y in t}
        possible.update(x-y for x in t for y in outer if x >= y)
        need = ((1 << (c+24))-1) & ~sum(1 << x for x in possible)
        yield t, need


def reference():
    # Choose the 32 retained elements, in reverse order to match the orientation
    # used when the production code chooses the three deleted elements.
    sides = [x for x in combinations(range(1, 36), 32) if sum(x) <= 545]
    tests = list(triples())

    def choices(d, pairs):
        # Offset all the sums by 70. The three shifts are independent unions.
        bits = sum(1 << (x+70) for x in d)
        shifts = {x: bits << x for x in range(95, 241)}
        for (a, b, c), need in tests:
            if not ((need << 70) & ~(pairs | shifts[a] | shifts[b] | shifts[c])):
                yield a, b, c

    def ends(side, xyz, sums):
        for lam in range(264, 282):
            u = sum(side)-lam
            if 23 <= u-xyz[-1] <= 33 and all(x in sums for x in range(u+1)):
                yield side+xyz+(lam+sum(xyz),)

    for s, t in combinations_with_replacement(reversed(sides), 2):
        d = {0, *s, *(-x for x in t)}
        dd = {x+y for x in d for y in d}
        left = list(choices(d, sum(1 << (x+70) for x in dd)))
        if not left:
            continue
        right = choices({-x for x in d}, sum(1 << (70-x) for x in dd))
        for i, j in product(left, right):
            inner = d.union(i, (-x for x in j))
            sums = {x+y for x in inner for y in inner}
            yield from product(ends(s, i, sums), ends(t, j, {-x for x in sums}))


def direct(pos, neg):
    # Translate all subset sums by the total negative magnitude. For four
    # summands add the original set four times, shifting each by max(neg).
    subsets = 1
    for x in pos+neg:
        subsets |= subsets << x
    a = (0,)+pos+tuple(-x for x in neg)
    support = 1
    for _ in range(4):
        new = 0
        for x in a:
            new |= support << (x+max(neg))
        support = new
    return (subsets & ~(support >> (4*max(neg)-sum(neg)))).bit_count()


class Upper72Tests(unittest.TestCase):
    def test_whole_box_and_subset_sums(self):
        expected = sorted(reference())
        self.assertEqual(len(expected), 845)
        self.assertEqual(sorted(finish.candidates(Counter())), expected)
        counts = []
        for s, t in expected:
            n = direct(s, t)
            self.assertEqual(finish.missing(s, t), n)
            counts.append(n)
        self.assertEqual(min(counts), 4)
        good = (*range(1, 32), 93, 155, 217, 713)
        self.assertEqual(direct(good, good), 0)
        self.assertEqual(finish.missing(good, good), 0)

    def test_wrong_endpoint_and_missing_guard(self):
        w = check.previous.fresh((12, (3, 6, 0, 0), (3, 6, 0, 0)))
        check.initialize(w)
        with self.assertRaisesRegex(ValueError, 'window'):
            check.window(w.s, w.t, '4Z')
        with self.assertRaisesRegex(ValueError, 'cut depth'):
            check.cut(w, 0, 'U', 0, 3, 'C', 'R')
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.apply(w, [[0, '4N', 2, 4, 'C', 'R'], [], []])
        with self.assertRaisesRegex(ValueError, 'label index'):
            check.apply(w, [[0, 'U', 0, 3, 'M', 'R'], [], [[-1, 0, []]]])

    def test_fourth_translate(self):
        w = check.previous.fresh((12, (3, 6, 0, 0), (3, 6, 0, 0)))
        check.initialize(w)
        for v, o in w.both:
            centers, end, points = check.window(v, o, '4R')
            self.assertEqual(centers, [v.a, v.b, v.c, o.L-2*o.c])
            self.assertEqual(end, o.L-o.c-o.b-o.R-1)
            self.assertEqual(len(points), 16+84-4)
            self.assertEqual(len(check.window(v, o, '3R')[2]), 16+84)
            self.assertEqual(len(check.window(v, o, 'U')[2]), 16)

    def test_windows_on_asymmetric_integer_set(self):
        from types import SimpleNamespace

        def side(d, a, b, c, big):
            tail = dict(zip(check.KEYS, reversed(d)))
            return SimpleNamespace(**tail, r=len(d)-4, a=a, b=b, c=c, L=big,
                                   h=c-b, S=sum(d), lam=big-a-b-c, inner=d,
                                   outer=[a, b, c, big])

        s = side([*range(1, 32), 34], 98, 163, 230, 760)
        t = side([*range(1, 31), 33, 35], 103, 166, 234, 774)
        w = SimpleNamespace(both=[(s, t), (t, s)])
        check.initialize(w)
        self.assertLessEqual(max(check.prerequisites(w)), 0)
        for v, o in w.both:
            self.assertLess(3*v.c, v.L)
            self.assertLess(v.uend, v.L-o.c)
            d = {0, *v.inner, *(-x for x in o.inner)}
            a = d.union(v.outer, (-x for x in o.outer))
            pairs = {x+y for x in a for y in a}
            four = {x+y for x in pairs for y in pairs}
            for end in ['U']+[k+y for k in '34' for y in check.KEYS]:
                centers, high, values = check.window(v, o, end)
                listed = set(values) | {x+y for x in d for y in d}
                listed.update(z+x for z in centers for x in d)
                for x in range(v.M+1, high+1):
                    target = 2*v.L+x if end == 'U' else x-2*o.L
                    if target in four:
                        self.assertIn(x, listed, (end, x))
