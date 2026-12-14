"""Regressions for the 76-element exclusion and the 75-element interval reduction."""
from contextlib import redirect_stdout
import importlib.util
import io
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'proofs'/'upper75'


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with patch.dict(sys.modules), patch.object(sys, 'path', [str(HERE), *sys.path]):
    check = load(HERE/'check.py')
    cores = load(HERE/'cores.py')


def case(d, action):
    return next((check.Model(p, x, y, d), sol) for p, x, y, sol in check.read(d)
                if sol and any(k == action for k, z in sol[1]))


class Upper75Tests(unittest.TestCase):
    def test_cli_and_tables(self):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.check_output(
                [sys.executable, '-I', '-S', '-B', str(ROOT/'verify.py'), 'upper75'],
                cwd=cwd, encoding='utf-8')
        self.assertEqual(result, (HERE/'result.txt').read_text(encoding='utf-8'))
        self.assertTrue(result.endswith('PASS_UPPER75_STEP\n'))
        self.assertIn('SIZE75_REMAINING=2', result)
        paper = (HERE/'proof.tex').read_text(encoding='utf-8')
        for line in result.splitlines():
            if line.startswith(('12 ', '13 ', '14 ')):
                row = line.split()
                if row[-2] == '0' and row[1] in ('117', '45', '160'):
                    row.pop(-2)
                self.assertIn('&'.join(row), paper)

    def test_inventory_from_monotone_words(self):
        # Enumerate states, with 0=low, 1=retained and 2=high. Do not assume
        # a centered block at P=14. Non-low includes high in the three tests.
        sides = [c+(b, a) for c in itertools.combinations_with_replacement(range(3), 8)
                 for b, a in itertools.combinations_with_replacement(range(3), 2)
                 if a <= c[6]]
        cases = set()
        for x, y in itertools.combinations_with_replacement(sides, 2):
            p = (x+y).count(1)
            if p < 12:
                continue
            groups = [(x[0], y[0]), (x[1], y[1], x[8], y[8]),
                      (x[0], x[8], y[1]), (y[0], y[8], x[1])]
            if any(all(g) for g in groups):
                continue
            if p <= 13 and any(z[3] == 2 or z[4] == 0 or z[7] != 2 or
                               (z[6] == 1 and z[8] != 0) for z in (x, y)):
                continue
            pair = sorted((z[:8].count(0), 8-z[:8].count(2), *z[8:]) for z in (x, y))
            cases.add((p, *pair))
        self.assertEqual(len(cases), 470)
        for d in (68, 67):
            self.assertEqual(cases, set(check.profiles(d)))

    def test_open_profiles_are_exact(self):
        data = check.read(67)
        data[0][-1] = None
        with self.assertRaisesRegex(ValueError, 'unexpected open'):
            check.verify(67, data)
        with self.assertRaisesRegex(ValueError, 'inventory'):
            check.verify(68, check.read(68)[:-1])

    def test_guards_and_weights(self):
        w, sol = case(68, 'clip')
        sol[0][1].pop()
        with self.assertRaisesRegex(ValueError, 'guard count'):
            check.replay(w, sol)
        w, sol = case(68, 'pairs')
        sol[1][-1][1][0][-1][1] = 0
        with self.assertRaisesRegex(ValueError, 'weight'):
            check.replay(w, sol)

    def test_pair_losses_are_disjoint(self):
        for d in (68, 67):
            w, sol = case(d, 'pairs')
            pairs = sol[1][-1][1][1]
            pairs.append(pairs[0])
            with self.assertRaisesRegex(ValueError, 'duplicate endpoint'):
                check.replay(w, sol)
        w, sol = case(68, 'pairs')
        _, i, _, _, _ = sol[1][-1][1][1][0]
        self.assertEqual(i, 15)
        sol[1][-1][1][1][0][1] = 0  # already removed by the last batch
        with self.assertRaisesRegex(ValueError, 'inactive endpoint'):
            check.replay(w, sol)

    def test_every_position_including_last(self):
        w, sol = case(67, 'split')
        sol[1][-1][1].pop()
        with self.assertRaisesRegex(ValueError, 'split inventory'):
            check.replay(w, sol)
        data = json.loads((HERE/'frontier.json').read_bytes())
        data[0][-1].pop()
        with patch.dict(sys.modules, cores=cores), self.assertRaisesRegex(ValueError, 'order inventory'):
            check.frontier(data)

    def test_full_interval_needs_all_eight_outer_guards(self):
        data = json.loads((HERE/'frontier.json').read_bytes())
        data[0][-1][0][-1].pop()
        with patch.dict(sys.modules, cores=cores), self.assertRaisesRegex(ValueError, 'guard count'):
            check.frontier(data)

    def test_partitions_and_support(self):
        for cap, count in ((11, 4911), (16, 47155), (22, 481319)):
            self.assertEqual(cores.core_count(cap), count)
            self.assertEqual(sum(1 for _ in cores.cores(cap)), count)
        small = set(cores.cores(11))
        self.assertEqual(len(small), 4911)
        for x, y in small:
            self.assertEqual(len(set(x))+len(set(y)), 58)
            self.assertLessEqual(sum(x)+sum(y), 881)
            bits = 1
            for z in x+y:
                bits |= bits << z
            self.assertEqual(bits+1, 1 << (sum(x)+sum(y)+1))

    def test_complete_replay_order(self):
        app = load(ROOT/'verify.py')
        steps = []
        with patch.object(app, 'run_script', lambda *a, **k: steps.append(a)), \
             patch.object(app, 'lattice', lambda scope: steps.append(scope)), \
             patch.object(app, 'certified_step', lambda path: steps.append(path.name)), \
             redirect_stdout(io.StringIO()) as output:
            app.main(['replay', 'upper75'])
        self.assertEqual(steps, [(ROOT/'proofs/upper80/replay.py', 'full'),
                                 'check', 'coverage', 'upper79', 'upper76', 'upper75'])
        self.assertIn('PASS_UPPER75_FULL', output.getvalue())
