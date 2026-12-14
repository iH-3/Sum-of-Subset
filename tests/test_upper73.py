"""Independent checks of the extended windows and the final certificates."""
from copy import deepcopy
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'proofs/upper73'
with patch.dict(sys.modules), patch.object(sys, 'path', sys.path[:]):
    spec = importlib.util.spec_from_file_location('check73', HERE / 'check.py')
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)


class Upper73Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = {w.p: w for w in check.inherit()}

    def test_seven_leaves_and_written_table(self):
        paper = (HERE / 'proof.tex').read_text(encoding='utf-8')
        receipt = (HERE / 'result.txt').read_text(encoding='utf-8')
        self.assertEqual(receipt.count(' constant='), 7)
        for p, w in self.models.items():
            n, c, leaves = check.verify(deepcopy(w), check.read(p))
            row = [p, n, c['I'], c['K'], c['T'], c['W'], c['excluded']]
            self.assertIn('&'.join(map(str, row)), paper)
            for rank, cuts, gap in leaves:
                self.assertIn(f'P={p} r{rank} additional={cuts} constant={gap}', receipt)
                self.assertIn(f'&{cuts}&{gap}', paper)

    def test_endpoint_example(self):
        w = self.models[12]
        step = check.read(12)[0][0]
        demand, guards, offsets = check.rule(w, step[0])
        self.assertEqual(demand, w.s.S - w.s.Z[3] - w.s.r - 4)
        self.assertEqual((len(guards), len(offsets), len(step[2])), (2, 54, 45))
        self.assertEqual(sorted(set(range(54)) - {k for k, _, _ in step[2]}),
                         [4, 8, 43, 44, 45, 48, 49, 52, 53])

    def test_omissions_and_wrong_branch(self):
        w = deepcopy(self.models[13])
        shared, branches = check.read(13)
        with self.assertRaisesRegex(ValueError, 'rank inventory'):
            check.verify(w, [shared, branches[:-1]])
        with self.assertRaisesRegex(ValueError, 'six ordinary'):
            check.rule(w, ['T', 0, 'R'])
        with self.assertRaisesRegex(ValueError, 'leading source'):
            check.interval(w, 0, 'N', 0, 7, 'R', 'R')
        with self.assertRaisesRegex(ValueError, 'center cut'):
            check.interval(w, 0, 'N', 4, 4, 'C', 'R')

    def test_lost_guard_duplicate_and_corruption(self):
        w = deepcopy(self.models[12])
        step = check.read(12)[0][0]
        guard = step[1].pop()
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.apply(w, step)
        step[1].append(guard)
        step[2].insert(0, step[2][0])
        with self.assertRaisesRegex(ValueError, 'point index'):
            check.apply(w, step)
        step[2].pop(0)
        step[1][0][0][1] = 0
        with self.assertRaisesRegex(ValueError, 'weight'):
            check.apply(w, step)

    def test_central_discounts_need_both_bounds(self):
        w = deepcopy(self.models[12])
        a, b = check.read(12)
        for step in a:
            check.apply(w, step)
        rank, steps, _ = next(row for row in b if any(
            d == 2 for step in row[1] for _, d, _ in step[2]))
        check.restrict(w, rank)
        for step in steps:
            pair = next((p for _, d, p in step[2] if d == 2), None)
            if pair is not None:
                self.assertEqual(step[0][0], 'W')
                pair.pop()
                with self.assertRaisesRegex(ValueError, 'two central'):
                    check.apply(w, step)
                return
            check.apply(w, step)
        self.fail('missing central discount')

    def test_four_sum_sources_by_direct_addition(self):
        # The examples need only satisfy the local order/width hypotheses.
        # Compare the entire window with (A+A)+(A+A) without assuming feasibility.
        for p, h in [(12, 64), (13, 66), (14, 68)]:
            w = deepcopy(self.models[p])
            d = set(range(-33, 33))
            a, b, c = 98, 164, 164 + h
            delta = a + b + 264
            outer = {a, b, c, c + delta}
            full = d | outer | {-x for x in outer}
            two = {x + y for x in full for y in full}
            four = {x + y for x in two for y in two}
            values = {}
            for suffix, m in [('s', 32), ('t', 33)]:
                params = dict(M=m, N=m-1, B=m-2, A=m-3, R=m-4, X=a-m, g=b-a, h=h, d=delta)
                values.update({k+suffix: x for k, x in params.items()})

            def ev(q):
                return sum(c * (values[k] if k else 1) for k, c in q.items())

            for direction, sign in enumerate((1, -1)):
                side = {sign*x for x in d}
                v = w.both[direction][0]
                # These artificial examples do not satisfy the parent's LP.
                w.kept[direction] = list(range(len(v.pool)))
                for key in 'NBAR':
                    _, _, width, fixed = check.window(w, direction, key)
                    self.assertLess(ev(width), delta)
                    band = set(range(1-ev(width), 1+sum(x for x in side if x > 0)))
                    proposed = {ev(q) for q in fixed}
                    proposed.update(264+x+y for x in side for y in side)
                    proposed.update(ev(v.Z[i])+x for i in v.z if i != 0 for x in side)
                    actual = {sign*x-sum(outer) for x in four}
                    self.assertEqual(actual & band, proposed & band, (p, direction, key))
