"""Cross-check the closing report against the archive and exact arithmetic."""
from collections import Counter
import importlib.util
from itertools import product
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / 'reports/final'
SPEC = importlib.util.spec_from_file_location('reader', FINAL / 'reader.py')
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)
TEX = (FINAL / 'report.tex').read_text(encoding='utf8')
PAGES = TEX.split(r'\newpage')
INDEX = (FINAL / 'README.md').read_text(encoding='utf8')


def supports(points):
    sums = {0}
    for x in sorted(points):
        sums |= {x + y for y in sums}
    pairs = {x + y for x in points for y in points}
    return sums, {u + v for u in pairs for v in pairs}


def record(name):
    return (ROOT / 'proofs' / name / 'result.txt').read_text(encoding='utf8')


class FinalReportTests(unittest.TestCase):
    def test_catalogue_and_ranges(self):
        rows = reader.inventory()
        self.assertEqual(sum(int(r['pages']) for r in rows), 797)
        self.assertEqual(len(PAGES), reader.FRONT)
        self.assertEqual(re.findall(r'\\head\{(\d+)\}', TEX),
                         [f'{i:02}' for i in range(1, reader.FRONT + 1)])
        offsets = {}
        for row, a, b, start in reader.chapters(rows):
            offsets[row['id']] = (start + 1, start + b - a)
        self.assertEqual(len(offsets), 38)
        self.assertEqual(offsets['F07'], (359, 367))
        for row in rows:
            code = row['id']
            span = '–'.join(map(str, offsets[code])) if code in offsets else '未收录'
            self.assertIn(f"| {code} | [{row['title']}](../../{row['path']}) | "
                          f"{row['pages']} | {span}", INDEX)
        for group in reader.GROUPS:
            ids = [i for i in offsets if i.startswith(group)]
            self.assertIn(f'{offsets[ids[0]][0]}--{offsets[ids[-1]][1]}&{ids[0]}--{ids[-1]}&',
                          PAGES[15])

    def test_report_references(self):
        self.assertIn(reader.PREFIX, TEX)
        for path in re.findall(r'\\src\{([^}]+)\}', TEX):
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).is_file())
        for page in re.findall(r'\\go\{(\d+)\}', TEX):
            self.assertIn(r'\head{' + page + '}', PAGES[int(page) - 1])

    def test_pre_report_snapshot(self):
        if not (ROOT / '.git').exists() or not shutil.which('git'):
            self.skipTest('Source archive without Git history')
        if subprocess.run(['git', 'cat-file', '-e', reader.REV], cwd=ROOT).returncode:
            self.skipTest('Historical tree unavailable in shallow checkout')
        paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', reader.REV],
                                        cwd=ROOT, encoding='utf8').splitlines()
        self.assertEqual({p for p in paths if p.endswith('.pdf')},
                         {row['path'] for row in reader.inventory()})
        self.assertEqual(len(paths), 1407)
        parts = Counter(p.split('/')[0] if '/' in p else 'root' for p in paths)
        self.assertEqual(parts, dict(baseline=1132, proofs=208, research=44,
                                     tests=12, reports=4, root=7))
        for number in [len(paths), *parts.values()]:
            self.assertIn(f' {number} 个', PAGES[15])

    def test_early_catalogues(self):
        old = json.loads((ROOT / 'baseline/results/2026-10-21/upper81/normal_details/coverage.json').read_bytes())
        general = ROOT / 'proofs/upper80/general'
        new = json.loads((general / 'catalogue.json').read_bytes())
        self.assertIn(f"82&{old['parameter_roots']}&{old['uniform_roots']}&", PAGES[4])
        self.assertIn(f"81&{new['parameter_points']}&{new['roots']}&", PAGES[4])
        self.assertEqual(sum(new[k] for k in ('base_roots', 'bulk_roots', 'advanced_roots')),
                         new['roots'])
        root = json.loads((general / 'root.json').read_bytes())
        counts = root['counts']
        self.assertIn(f"{counts['splits']} 次二分和 {counts['leaves']} 个叶", PAGES[4])
        self.assertEqual(root['initial_ranks'], [0, 14])

    def test_intermediate_exclusions(self):
        bounds = re.findall(r'^n=79 .*needed=(\d+) cap=(\d+)', record('upper76'), re.M)
        self.assertEqual(len(bounds), 5)
        for label, values in zip(('所需下限', '可用上限', '不足'),
                                 (*zip(*bounds), [int(x)-int(y) for x, y in bounds])):
            self.assertIn(label + '&' + '&'.join(map(str, values)) + r'\\', PAGES[6])
        counts = record('upper72').splitlines()[-2].split()
        self.assertEqual(re.findall(r'^(\d+)&', PAGES[7], re.M), counts[:-1])
        self.assertEqual(int(counts[-1]), 4)

    def test_four_roots_and_terminal_counts(self):
        before = re.findall(r'OPEN P=(\d+) r=(\d+),(\d+) tau<=(\d+) full_interval=required'
                            r'\ns (\S+) .*\nt (\S+) ', record('size72'))
        after = record('upper71').splitlines()
        self.assertEqual(len(before), 4)
        totals = [0] * 4
        for i, (p, r, t, tau, smax, tmax) in enumerate(before, 1):
            self.assertRegex(PAGES[8], rf'(?m)^{p}&\d+/\d+&\$\({r},{t}\)\$&{tau}&'
                             + smax.replace('..', '--') + '&' + tmax.replace('..', '--'))
            line = list(map(int, after[i].split()))
            self.assertEqual(line[:2], [int(p), int(r)])
            values = [sum(line[3:6]), line[6], line[8], line[9]]
            self.assertIn('&'.join(map(str, line[:2] + values)) + r'\\', PAGES[10])
            totals = [x + y for x, y in zip(totals, values)]
        self.assertIn('合计}&' + '&'.join(map(str, totals)) + r'\\', PAGES[10])
        n, pairs, count, covered, both = map(int, after[-2].split())
        for k in (n, pairs, count, covered):
            self.assertIn(f' {k} ', PAGES[14])
        self.assertEqual(both, 0)

    def test_extremal_examples(self):
        base = set(range(-31, 32)) | {93, -93, 155, -155, 217, -217}
        for p, q in product((713, 714), repeat=2):
            sums, four = supports(base | {p, -q})
            self.assertLessEqual(sums, four)
            self.assertEqual(sums, set(range(-q - 961, p + 962)))
            self.assertIn(rf'{p}&$-{q}$&$\rng{{{min(sums)}}}{{{max(sums)}}}$&'
                          rf'{len(sums)}&{len(four)}\\', PAGES[12])

    def test_endpoint_only_counterexample(self):
        points = set(range(-25, 26)) | {75, -75, 125, -125, 225, -225, 600, -600}
        sums, four = supports(points)
        self.assertEqual(sums - four, {s*i for i in range(1001, 1025) for s in (-1, 1)})
        self.assertIn(r'\pm1001,\ldots,\pm1024', PAGES[13])
        self.assertIn(f'共 {len(sums - four)} 个值', PAGES[13])
