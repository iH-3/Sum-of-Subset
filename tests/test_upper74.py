"""Regressions for the 75-element exclusion and the partial size-74 classification."""
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
import importlib.util
import io
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'proofs'/'upper74'


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with patch.dict(sys.modules), patch.object(sys, 'path', [str(HERE), *sys.path]):
    check = load(HERE/'check.py')
    ends = check.ends
    cores = sys.modules['cores74']
    inherited = list(ends.inherit(ends.read()))


def case(action, p=None):
    return next(((k, x, y), steps, proof) for k, x, y, steps, proof in check.read74()
                if (p is None or k == p) and any(a == action for a, _ in steps))


class Upper74Tests(unittest.TestCase):
    def test_cli_and_paper(self):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.check_output(
                [sys.executable, '-I', '-S', '-B', str(ROOT/'verify.py'), 'upper74'],
                cwd=cwd, encoding='utf-8')
        self.assertEqual(result, (HERE/'result.txt').read_text(encoding='utf-8'))
        self.assertIn('PASS_UPPER74_STEP\n', result)
        self.assertTrue(result.endswith('PASS_SIZE74_REDUCTION\n'))
        self.assertEqual(result.count('OPEN n=74'), 3)
        paper = (HERE/'proof.tex').read_text(encoding='utf-8')
        for line in result.splitlines():
            if line[0].isdigit():
                self.assertIn('&'.join(line.split()), paper)

    def test_all_three_parent_cases(self):
        data = check.read('size75.json')
        self.assertEqual([x for x, w in inherited], [(13, None, 0), (14, 0, 0), (14, 1, 1)])
        self.assertEqual(sum(bool(proof) for row in data for cut in row[3]
                             for i, proof in cut[4]), 463)
        with patch.object(ends, 'inherit', return_value=deepcopy(inherited)):
            with self.assertRaisesRegex(ValueError, 'size 75 inventory'):
                list(ends.verify([], data[:-1]))
        data[-1][-1][0][1] = 0
        with patch.object(ends, 'inherit', return_value=deepcopy(inherited)):
            with self.assertRaisesRegex(ValueError, 'weight'):
                list(ends.verify([], data))

    def test_threshold_point_checks(self):
        w = deepcopy(inherited[0][1])
        cut = check.read('size75.json')[0][3][0]
        excluded = cut[-1]
        excluded.insert(0, excluded[0])
        with self.assertRaisesRegex(ValueError, 'point index'):
            ends.add_cut(w, cut)
        excluded.pop(0)
        _, offsets = ends.threshold(w, *cut[:4])
        entry = next(r for r in excluded if max(offsets[r[0]].values(), default=0) > 0)
        entry[1] = []
        with self.assertRaisesRegex(ValueError, 'unproved sign'):
            ends.add_cut(w, cut)
        with self.assertRaisesRegex(ValueError, 'unshielded'):
            ends.threshold(w, 1, -1, 'a', 'R')
        with self.assertRaisesRegex(ValueError, 'prefix position'):
            ends.alpha_prefix(w)

    def test_monotone_words(self):
        sides = [c+(b, a) for c in itertools.combinations_with_replacement(range(3), 8)
                 for b, a in itertools.combinations_with_replacement(range(3), 2)
                 if a <= c[6]]
        cases = set()
        for x, y in itertools.combinations_with_replacement(sides, 2):
            p = (x+y).count(1)
            if p < 11:
                continue
            groups = [(x[0], y[0]), (x[1], y[1], x[8], y[8]),
                      (x[0], x[8], y[1]), (y[0], y[8], x[1])]
            if any(all(g) for g in groups):
                continue
            if p <= 13 and any(z[3] == 2 or z[4] == 0 for z in (x, y)):
                continue
            if p <= 12 and any(z[7] != 2 or (z[6] == 1 and z[8] != 0) for z in (x, y)):
                continue
            pair = sorted((z[:8].count(0), 8-z[:8].count(2), *z[8:]) for z in (x, y))
            cases.add((p, *pair))
        self.assertEqual(len(cases), 962)
        self.assertEqual(cases, set(check.profiles()))
        with self.assertRaisesRegex(ValueError, 'size 74 inventory'):
            check.verify74(check.read74()[:-1])

    def test_window_prerequisites(self):
        desc, steps, proof = case('renew')
        next(v for a, v in steps if a == 'renew')[1].pop()
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.verify_case(desc, steps, proof, Counter())
        desc, steps, proof = case('windows', 15)
        with self.assertRaisesRegex(ValueError, 'full support prerequisite'):
            check.verify_case(desc, [(a, v) for a, v in steps if a != 'full'], proof, Counter())

    def test_positions_and_outer_guards(self):
        desc, steps, proof = case('orders', 14)
        children = steps[-1][1]
        last = children.pop()
        with self.assertRaisesRegex(ValueError, 'position inventory'):
            check.verify_case(desc, steps, proof, Counter())
        children.append(last)
        next(row[3] for row in children if row[3] is not None)[1].pop()
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.verify_case(desc, steps, proof, Counter())

    def test_mass_only_counts(self):
        for cap, count in ((17, 78758), (23, 751436)):
            self.assertEqual(cores.count(cap), count)
            self.assertEqual(sum(1 for _ in cores.cores(cap)), count)
        with self.assertRaisesRegex(ValueError, 'budget'):
            cores.count(24)

    def test_complete_replay_order(self):
        app = load(ROOT/'verify.py')
        steps = []
        with patch.object(app, 'run_script', lambda *a, **k: steps.append(a)), \
             patch.object(app, 'lattice', lambda scope: steps.append(scope)), \
             patch.object(app, 'certified_step', lambda path: steps.append(path.name)), \
             redirect_stdout(io.StringIO()) as output:
            app.main(['replay', 'upper74'])
        self.assertEqual(steps, [(ROOT/'proofs/upper80/replay.py', 'full'),
                                 'check', 'coverage', 'upper79', 'upper76', 'upper75', 'upper74'])
        self.assertIn('PASS_UPPER74_FULL', output.getvalue())
