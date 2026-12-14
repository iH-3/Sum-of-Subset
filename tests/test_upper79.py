"""Keep the size-79 frontier separate from the size-80 exclusion."""
import contextlib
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
HERE = ROOT / 'proofs' / 'upper79'


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


with patch.dict(sys.modules):
    bounds = sys.modules['bounds'] = load(HERE / 'bounds.py')
    prefix = sys.modules['prefix'] = load(HERE / 'prefix.py')
    sys.modules['low'] = load(HERE / 'low.py')
    check = load(HERE / 'check.py')


class Upper79Tests(unittest.TestCase):
    def test_step_and_typeset_tables(self):
        with tempfile.TemporaryDirectory() as cwd:
            output = subprocess.check_output(
                [sys.executable, '-I', '-B', '-S', str(ROOT/'verify.py'), 'upper79'],
                cwd=cwd, encoding='utf-8')
        self.assertEqual(output, (HERE/'result.txt').read_text(encoding='utf-8'))
        self.assertTrue(output.endswith('PASS_UPPER79_STEP\n'))
        paper = (HERE/'proof.tex').read_text(encoding='utf-8')
        data = json.loads((HERE/'cert.json').read_bytes())
        for left, right in zip(check.verify(data, 72), check.verify(data, 71)):
            self.assertIn('&'.join(map(str, (*left, right[-1]))), paper)
        for line in output.splitlines():
            if 'open:' in line:
                for code in line.split('open:')[1].split():
                    self.assertIn(code, paper)

    def test_independent_profile_inventory(self):
        # Direct monotone 8-tuples, with no indexing by cut positions.
        sides = []
        for chain in itertools.combinations_with_replacement(range(3), 8):
            for b, a in itertools.combinations_with_replacement(range(chain[6]+1), 2):
                side = chain + (b, a)
                if side.count(1) >= 5:
                    sides.append(side)
        profiles = set()
        for x, y in itertools.product(sides, repeat=2):
            p = (x+y).count(1)
            if p < 15 or x[0] == y[0] == 1:
                continue
            if x[1] == y[1] == x[8] == y[8] == 1:
                continue
            if x[0] == x[8] == y[1] == 1 or y[0] == y[8] == x[1] == 1:
                continue
            pair = sorted((z[:8].count(0), 8-z[:8].count(2), *z[8:]) for z in (x, y))
            profiles.add((p, *pair))
        self.assertEqual(profiles, set(bounds.profiles()))

    def test_corrupted_weight_or_inventory(self):
        data = json.loads((HERE/'cert.json').read_bytes())
        with self.assertRaisesRegex(ValueError, 'inventory'):
            check.verify(data[:-1], 72)
        row = data[0][-1]
        with self.assertRaisesRegex(ValueError, 'row index'):
            check.contradiction([{}], [[-1, 1]])
        row[0][1] = 0
        with self.assertRaisesRegex(ValueError, 'weight'):
            check.verify(data, 71)
        row[0][1] = 10**9
        with self.assertRaisesRegex(ValueError, 'combination'):
            check.verify(data, 72)
        for invalid in ({'': 0}, {'': 1, 'x': -1}):
            with self.assertRaisesRegex(ValueError, 'combination'):
                check.contradiction([invalid], [[0, 1]])

    def test_open_cases_cannot_be_counted_as_proved(self):
        records = json.loads((HERE/'low.json').read_bytes())
        self.assertEqual(len(check.verify_remaining(records)), 5)
        open_row = next(r for r in records if r[-1] is None)
        open_row[-1] = []
        with self.assertRaisesRegex(ValueError, 'combination'):
            check.verify_remaining(records)
        open_row[-1] = None
        next(r for r in records if r[-1])[-1] = None
        with self.assertRaisesRegex(ValueError, 'remaining cases'):
            check.verify_remaining(records)

    def test_run_detection_and_mass_floor(self):
        for bits in range(1 << 10):
            for size in range(1, 12):
                self.assertEqual(bool(prefix.run(bits, size)), '1'*size in bin(bits))
        for m in range(64):
            for u in (0, 1):
                self.assertEqual(sum((i+u)//2 for i in range(1, m+1)), (m+u)**2//4)

    def test_long_dispatch_includes_historical_replay(self):
        project = load(ROOT/'verify.py')
        seen = []
        with patch.object(project, 'run_script', lambda *a, **k: seen.append(a)), \
             patch.object(project, 'lattice', lambda scope: seen.append(scope)), \
             patch.object(project, 'certified_step', lambda path: seen.append(path.name)), \
             contextlib.redirect_stdout(io.StringIO()) as stream:
            project.main(['replay', 'upper79'])
        self.assertEqual(seen, [(ROOT/'proofs/upper80/replay.py', 'full'),
                                'check', 'coverage', 'upper79'])
        self.assertIn('PASS_UPPER79_FULL', stream.getvalue())
