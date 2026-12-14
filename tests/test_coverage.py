"""Positive replay, negative controls, and checks against actual finite sets."""
import importlib.util
import itertools
import json
from collections import Counter
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "coverage"


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


model = module("model")
with patch.dict(sys.modules, {"model": model}):
    checker = module("check")


def data():
    return json.loads((HERE / "cert.json").read_bytes())


class CoverageTests(unittest.TestCase):
    def test_coverage_cli(self):
        with tempfile.TemporaryDirectory() as cwd:
            output = subprocess.check_output(
                [sys.executable, "-I", "-S", "-B", str(ROOT / "verify.py"), "coverage"],
                cwd=cwd, encoding="utf-8")
        self.assertEqual(output, (HERE / "result.txt").read_text(encoding="utf-8"))
        self.assertIn("90 direct, 97 total leaves, 958 checked label exclusions.", output)
        self.assertTrue(output.endswith("PASS_COVERAGE_12_14\n"))
        tex = (HERE / "proof.tex").read_text(encoding="utf-8")
        for row in ("13&72&68&4&72", "14&23&22&1&25"):
            self.assertIn(row, tex)

    def test_missing_profile_and_modified_combination(self):
        rows = data()
        with self.assertRaisesRegex(ValueError, "inventory"):
            checker.verify(rows[:-1])
        cert = rows[0][2]["end"]
        cert[0][1] += 10000
        with self.assertRaisesRegex(ValueError, "combination"):
            checker.verify(rows)
        cert[0][1] = -1
        with self.assertRaisesRegex(ValueError, "weight"):
            checker.verify(rows)
        cert.pop(0)
        with self.assertRaisesRegex(ValueError, "combination"):
            checker.verify(rows)

    def test_unlicensed_clip_and_duplicate_exclusion(self):
        rows = data()
        p, key, proof = next(row for row in rows if "order" in row[2])
        key = tuple(map(tuple, key))
        incomplete = {"order": proof["order"][:-1]}
        with self.assertRaisesRegex(ValueError, "incomplete order"):
            checker.replay(p, key, incomplete, Counter())
        steps = proof["order"][0]["steps"]
        steps.insert(0, "clip")
        with self.assertRaisesRegex(ValueError, "unlicensed clipping"):
            checker.replay(p, key, proof, Counter())
        steps.pop(0)
        drops = steps[0][2]
        drops.insert(1, drops[0])
        with self.assertRaisesRegex(ValueError, "repeated label"):
            checker.replay(p, key, proof, Counter())

    def test_extended_inventory_on_explicit_sumsets(self):
        # No feasibility hypothesis. Every four-sum in the specified window
        # must occur in the relaxed inventory whenever d > j.
        rng = random.Random(1480)
        sample = model.System(13, next(model.cases(13)))
        for _ in range(36):
            D = set(rng.sample(range(1, 27), 7)) | {0}
            D.update(-x for x in rng.sample(range(1, 30), 8))
            values = {}
            for v, sign in ((sample.s, 1), (sample.t, -1)):
                M, N = sorted((sign*x for x in D), reverse=True)[:2]
                parts = dict(M=M, N=N, X=rng.randint(1, 24), g=rng.randint(1, 24),
                             h=rng.randint(1, 35), d=M-N+rng.randint(1, 80))
                values.update({k+v.v: z for k, z in parts.items()})

            def ev(expr):
                return sum(q*(values[k] if k else 1) for k, q in expr.items())

            outside = list(map(ev, sample.s.own)) + [-ev(x) for x in sample.t.own]
            A = D.union(outside)
            pairs = {x+y for x in A for y in A}
            all_sums = {x+y for x in pairs for y in pairs}
            for v, sign in ((sample.s, 1), (sample.t, -1)):
                U = {sign*x for x in D}
                lo, hi = 1-ev(v.j), sum(x for x in U if x > 0)
                Q = sum(map(ev, v.own))
                required = {sign*x-Q for x in all_sums if lo <= sign*x-Q <= hi}
                covered = {ev(v.lam)+x+y for x in U for y in U}
                covered.update(map(ev, model.fixed(v) + model.more(v)))
                centers = [ev(v.alpha), ev(v.beta)] + [ev(v.lam)+sign*x for x in outside]
                for center in centers:
                    if 1-max(U) <= center <= hi-min(U):
                        covered.update(center+x for x in U)
                    elif center < 1-max(U):
                        covered.add(center+max(U))
                self.assertFalse(required-covered)
