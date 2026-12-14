"""Independent checks on three descents, including the order of deductions."""
from contextlib import redirect_stdout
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
HERE = ROOT / 'proofs' / 'upper76'


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


with patch.dict(sys.modules):
    for name in ('previous', 'systems', 'prefixes'):
        sys.modules[name] = load(HERE / (name+'.py'))
    check = load(HERE/'check.py')


class Upper76Tests(unittest.TestCase):
    def test_step_from_another_directory(self):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.check_output(
                [sys.executable, '-I', '-S', '-B', str(ROOT/'verify.py'), 'upper76'],
                cwd=cwd, encoding='utf-8')
        self.assertEqual(result, (HERE/'result.txt').read_text(encoding='utf-8'))
        self.assertIn('PASS_UPPER78_STEP\n', result)
        self.assertIn('PASS_UPPER77_STEP\n', result)
        self.assertTrue(result.endswith('PASS_UPPER76_STEP\n'))
        paper = (HERE/'proof.tex').read_text(encoding='utf-8')
        for row in check.previous.verify(check.read('size79.json')):
            self.assertIn('&'.join(map(str, (*row, row[-2]-row[-1]))), paper)
        for n in (78, 77):
            for row in check.verify_low(check.read(f'low{n}.json'), n-8):
                p, count, ext, guards, slots = row
                self.assertIn(f'{p}&{count-ext}&{ext}&{guards}&{slots}&0', paper)

    def test_independent_low_inventory(self):
        # Enumerate monotone states directly on the two halves of the chain.
        sides = []
        for left in itertools.combinations_with_replacement((0, 1), 4):
            for right in itertools.combinations_with_replacement((1, 2), 3):
                for b, a in itertools.combinations_with_replacement((0, 1, 2), 2):
                    if right[2] == 1 and (b or a == 2):
                        continue
                    sides.append((left.count(1), right.count(1), b, a))
        cases = set()
        for s, t in itertools.combinations_with_replacement(sorted(sides), 2):
            p = sum(x[0]+x[1]+x[2:].count(1) for x in (s, t))
            if 12 <= p <= 14 and not s[0] == t[0] == 4:
                cases.add((p, s, t))
        self.assertEqual(cases, set(check.profiles(70)))

    def test_wider_fourteen_inventory(self):
        # At n=77 even a retained fourth center must be considered.
        cases = {x for x in check.profiles(70) if x[0] < 14}
        seq = [c+(b, a) for c in itertools.combinations_with_replacement(range(3), 8)
               if c[3] != 2 and c[4] != 0
               for b, a in itertools.combinations_with_replacement(range(c[6]+1), 2)]
        for x, y in itertools.combinations_with_replacement(seq, 2):
            if (x+y).count(1) != 14:
                continue
            forbidden = [(x[0], y[0]), (x[8], y[8], x[1], y[1]),
                         (x[0], x[8], y[1]), (y[0], y[8], x[1])]
            if any(set(z) == {1} for z in forbidden):
                continue
            pair = sorted((z[:4].count(1), z[4:8].count(1), *z[8:]) for z in (x, y))
            cases.add((14, *pair))
        self.assertEqual(cases, set(check.profiles(69)))

    def test_last_profile_caps_replace_instead_of_accumulating(self):
        p, s, t, guards, steps, end = next(r for r in check.read('low77.json') if len(r[4]) == 3)
        self.assertEqual((p, s, t), (14, [3, 3, 0, 1], [3, 3, 0, 1]))
        system = check.System(p, s, t, 69)
        check.replay(system, guards, steps, end)
        self.assertEqual(system.rows[-3:], [{'ks': 1, '': -40}, {'kt': 1, '': -36},
                                           {'ks': 1, '': -33}])
        with self.assertRaises(ValueError):
            check.replay(check.System(p, s, t, 69), guards, steps[:2], end)

    def test_incomplete_or_forged_certificates(self):
        with self.assertRaisesRegex(ValueError, 'high inventory'):
            check.verify_high(check.read('high78.json')[1:], 70)
        with self.assertRaisesRegex(ValueError, 'low inventory'):
            check.verify_low(check.read('low78.json')[:-1], 70)
        data = check.read('size79.json')
        data[0][-1][0][-1].pop()
        with self.assertRaisesRegex(ValueError, 'missing opposite'):
            check.previous.verify(data)
        for row, terms, cause in [({'': 1}, [[0, True]], 'weight'),
                                  ({'': 1}, [[-1, 1]], 'row index'),
                                  ({'': 0}, [[0, 1]], 'combination'),
                                  ({'': 1, 'x': -1}, [[0, 1]], 'combination')]:
            with self.assertRaisesRegex(ValueError, cause):
                check.verify_sum([row], terms)

    def test_extension_needs_guards_and_distinct_slots(self):
        p, s, t, guards, steps, end = next(r for r in check.read('low78.json') if len(r[4]) == 2)
        for incomplete in ([], guards[:-1]):
            with self.assertRaisesRegex(ValueError, 'guard'):
                check.replay(check.System(p, s, t, 70), incomplete, steps, end)
        first = steps[0][0]
        with self.assertRaisesRegex(ValueError, 'slot index'):
            check.replay(check.System(p, s, t, 70), guards, [[first, first]], end)
        with self.assertRaisesRegex(ValueError, 'direction'):
            check.replay(check.System(p, s, t, 70), guards, [[[first[0], 2, first[2]]]], end)

    def test_intersection_floor_on_small_cores(self):
        # Directly compare the two mass bounds with actual intersections.
        sides = [s for k in range(1, 5) for s in itertools.combinations(range(1, 7), k)]
        for s, t in itertools.product(sides, repeat=2):
            core = {0, *s, *(-x for x in t)}
            m = len(s)+len(t)
            tau = sum(s)+sum(t)-(m+1)**2//4
            radius = max(s)+max(t)
            floor = min(x+len(core.intersection(y+x for y in core))
                        for x in range(radius+2))
            for k in range(1, min(len(s), len(t))+1):
                self.assertGreaterEqual(k*floor, k*(m+2-k)-tau)
                self.assertGreaterEqual(k*floor, k*(m-k)+radius-m-tau)

    def test_complete_replay_order(self):
        app = load(ROOT/'verify.py')
        steps = []
        with patch.object(app, 'run_script', lambda *a, **k: steps.append(a)), \
             patch.object(app, 'lattice', lambda scope: steps.append(scope)), \
             patch.object(app, 'certified_step', lambda path: steps.append(path.name)), \
             redirect_stdout(io.StringIO()) as output:
            app.main(['replay', 'upper76'])
        self.assertEqual(steps, [(ROOT/'proofs/upper80/replay.py', 'full'),
                                 'check', 'coverage', 'upper79', 'upper76'])
        self.assertIn('PASS_UPPER76_FULL', output.getvalue())
