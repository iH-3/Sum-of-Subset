"""Regression and independent support tests for the size-73 classification."""
from collections import Counter
from itertools import islice
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'proofs/size73'
with patch.dict(sys.modules), patch.object(sys, 'path', sys.path[:]):
    spec = importlib.util.spec_from_file_location('size73', HERE/'check.py')
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    import symmetric as sym


class Size73Tests(unittest.TestCase):
    def test_six_remaining_ranks(self):
        # Rebuild all rows, including both the range and the middle certificates.
        stats, remaining = check.verify()
        self.assertEqual(remaining, [(12, 27, 15), (12, 28, 22), (13, 27, 16),
                                     (13, 28, 23), (14, 27, 12), (14, 28, 23)])
        self.assertEqual(sum(check.TOTALS.values()), 986)
        self.assertEqual(sum(c['orders'] for c in stats.values()), 423)
        self.assertEqual(sum(c['ranks'] for c in stats.values()), 14)
        self.assertEqual(sum(c['conditional'] for c in stats.values()), 187)
        receipt = (HERE/'result.txt').read_text(encoding='utf-8')
        for p, r, cap in remaining:
            self.assertIn(f"OPEN P={p} {check.PATTERNS[p]} r={r} tau<={cap} ", receipt)

    def test_wrong_order_and_broken_combination(self):
        data = check.read(12)
        p, x, y, steps, proof, children = next(row for row in data if row[-1] is not None)
        with self.assertRaisesRegex(ValueError, 'order inventory'):
            check.verify_case((p, x, y), steps, proof, children[:-1], Counter(), [])
        p, x, y, steps, proof, children = next(row for row in data if not row[3])
        proof[0][1] = 0
        with self.assertRaisesRegex(ValueError, 'weight'):
            check.verify_case((p, x, y), steps, proof, children, Counter(), [])

    def test_conditional_guards(self):
        w = check.fresh((12, (1, 7, 0, 0), (1, 7, 0, 0)))
        args = ['K', 'N', 'N']
        with self.assertRaisesRegex(ValueError, 'demand threshold'):
            check.conditional(w, [args, [], [], 2])
        with self.assertRaisesRegex(ValueError, 'unproved sign'):
            check.conditional(w, [args, [], [[0, []]], 2])
        with self.assertRaisesRegex(ValueError, 'candidate index'):
            check.conditional(w, [args, [], [[2, []]], 2])

    def test_symmetric_middle_by_direct_addition(self):
        for p, limits in sym.LIMITS.items():
            # Include noninterval cores and gaps between the inner tail points.
            for pos, d, dd, k in islice(sym.inner(limits), 0, 17000, 2701):
                m = pos[-1]
                inner = {0, *pos, *(-t for t in pos)}
                self.assertEqual(d, sum(1 << (t+m) for t in inner))
                pairs = {x+y for x in inner for y in inner}
                self.assertEqual(k, len(pairs))
                self.assertEqual(dd, sum(1 << t for t in pairs if t >= 0))
                x, g, h = (l[0] for l in limits[5:8])
                a, b, c = m+x, m+x+g, m+x+g+h
                block = inner | {a, b, c, -a, -b, -c}
                sums = {i+j for i in block for j in block}
                expected = sum(1 << t for t in sums if t >= 0)
                self.assertEqual(sym.radii(d, dd, m, x, g, h), expected)

    def test_direct_interval_and_partition_count(self):
        good = (*range(1, 32), 93, 155, 217, 713)
        self.assertTrue(sym.covers(good))
        self.assertFalse(sym.covers((*range(1, 33), 99, 165, 231, 759)))
        # Count partitions of at most eleven by their part multiplicities.
        dp = [1]+[0]*11
        for i in range(1, 12):
            for n in range(i, 12):
                dp[n] += dp[n-i]
        cores = list(sym.cores(28, 11, 11))
        self.assertEqual(len(set(cores)), sum(dp))
        self.assertEqual(len(cores), sum(dp))
        self.assertTrue(all(sum(x) <= 417 and sorted(set(x)) == list(x) for x in cores))
