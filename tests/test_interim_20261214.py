"""Check the interim report against the fixed proof tables and small independent counts."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/2026-12-14"
TEX = (REPORT / "interim.tex").read_text(encoding="utf-8")
RESULT = (ROOT / "proofs/upper74/result.txt").read_text(encoding="utf-8")


def triangle(n):
    return n * (n + 1) // 2


def side_counts():
    """Count distinct positive terms by direct subset DP instead of partitions."""
    # With k terms and excess <= 23, the last term is at most k + 23.
    counts = [[0] * 24 for _ in range(58)]
    counts[0][0] = 1
    for x in range(1, 57 + 23 + 1):
        for k in range(min(57, x), 0, -1):
            # Including x as the k-th term adds x - k to the excess.
            for total in range(x - k, 24):
                counts[k][total] += counts[k - 1][total - (x - k)]
    return counts


class InterimReportTests(unittest.TestCase):
    def test_size74_profiles_and_orders(self):
        rows = [list(map(int, line.split())) for line in RESULT.splitlines() if line[0].isdigit()]
        self.assertEqual([row[0] for row in rows], list(range(11, 19)))
        for row in rows:
            self.assertIn("&".join(map(str, row)) + r"\\", TEX)
        totals = [sum(col) for col in zip(*rows)][1:]
        self.assertIn("合计&" + "&".join(map(str, totals)) + r"\\", TEX)
        total, direct, extra, split, orders, unresolved = totals
        self.assertEqual(total, direct + extra + split)
        self.assertEqual((total - unresolved, orders - unresolved), (959, 420))
        remaining = re.findall(r"OPEN n=74 P=(\d+) (\d+/\d+) tau<=(\d+) ordered_cores=(\d+)", RESULT)
        self.assertEqual(len(remaining), unresolved)
        for p, code, cap, count in remaining:
            pos = ",".join("0" if side.endswith("1") else "-" for side in code.split("/"))
            self.assertIn(f"{p}&${code}$&${pos}$&{cap}&{count}" + r"\\", TEX)

    def test_rank_counts_and_forced_intervals(self):
        counts = side_counts()
        totals = [0, 0]
        caps = (17, 23)
        for r in range(24, 29):
            s = 57 - r
            row = [f"${r},{s}$"]
            for j, h in enumerate(caps):
                budget = 841 + h - triangle(r) - triangle(s)
                pairs = sum(counts[r][a] * counts[s][b]
                            for a in range(budget + 1) for b in range(budget - a + 1))
                totals[j] += pairs
                row.extend([str(budget) if budget >= 0 else f"${budget}$", str(pairs)])
            self.assertIn("&".join(row) + r"\\", TEX)
        self.assertIn(f"单向合计&&{totals[0]}&&{totals[1]}" + r"\\", TEX)
        for h, n in zip(caps, totals):
            self.assertIn(f"tau<={h} ordered_cores={2*n} ", RESULT)
            ranks = [r for r in range(58) if triangle(r) + triangle(57 - r) <= 841 + h]
            # Omitting i <= r costs at least r+1-i. Extending the last point
            # to x >= r costs at least x-r.
            budgets = {r: 841 + h - triangle(r) - triangle(57 - r) for r in ranks}
            low = min(r - b for r, b in budgets.items())
            high = max(r + b for r, b in budgets.items())
            self.assertIn(rf"{h}&{min(ranks)}\le r\le{max(ranks)}&"
                          rf"\rng{{-{low}}}{{{low}}}\subseteq E\subseteq\rng{{-{high}}}{{{high}}}", TEX)

    def test_full_coverage_and_interior_counterexample(self):
        for radius, outer, extent, missing in [
                (31, (93, 155, 217, 713), 1674, set()),
                (25, (75, 125, 225, 600), 1350, set(range(1001, 1025)))]:
            a = set(range(-radius, radius + 1)) | set(outer) | {-x for x in outer}
            sums = {0}
            for x in a:
                sums |= {x + s for s in sums}
            pairs = {x + y for x in a for y in a}
            four = {x + y for x in pairs for y in pairs}
            self.assertEqual(sums, set(range(-extent, extent + 1)))
            self.assertEqual(sums - four, missing | {-x for x in missing})
