"""Regression checks for the repository layout and the two proof scopes."""
import csv
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "baseline"
PYTHON = [sys.executable, "-I", "-S", "-B", "-X", "utf8"]


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RepositoryTests(unittest.TestCase):
    def cli(self, *args, code=0):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run([*PYTHON, str(ROOT / "verify.py"), *args],
                                    cwd=cwd, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return result

    def test_default_matches_baseline_from_another_directory(self):
        old = subprocess.check_output([*PYTHON, "verification/check_status.py"], cwd=BASE)
        status = json.loads(self.cli().stdout)
        self.assertEqual(json.loads(old), status)
        self.assertEqual(status["construction"]["identities_checked"], 3349)
        self.assertEqual(status["archived_upper81"]["written_upper_bound"], 81)
        self.assertFalse(status["fresh_upper_bound_arithmetic_replay"])
        research = status["size81_research"]
        self.assertEqual(research["open_roots"], [[4, 142, 0]])
        self.assertFalse(research["global_upper_bound_certified"])
        self.assertFalse(research["structural_applicability_certified"])

    def test_git_snapshot(self):
        if not (ROOT / ".git").exists() or not shutil.which("git"):
            self.skipTest("No Git metadata in exported source")
        tree = subprocess.check_output(["git", "rev-parse", "HEAD:baseline"], cwd=ROOT, text=True)
        self.assertEqual(tree.strip(), "09005c24a7470c3f267fe14d1b7157e1ee74e20e")
        subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "baseline"], cwd=ROOT, check=True)

    def test_local_document_links(self):
        docs = [*ROOT.glob("*.md"), *(ROOT / "proofs").glob("*.md"),
                *(ROOT / "research").rglob("*.md")]
        for doc in docs:
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith(("https://", "http://", "#")):
                    continue
                target = (doc.parent / link.split("#")[0]).resolve()
                with self.subTest(doc=doc.name, link=link):
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists(), str(target))
                    line = re.search(r"#L(\d+)$", link)
                    if line:
                        self.assertLessEqual(int(line[1]), len(target.read_bytes().splitlines()))

    def test_signed_rationals_and_negative_result(self):
        self.assertTrue(json.loads(self.cli("set", "-1/2", "0", "1/2").stdout)["feasible"])
        result = json.loads(self.cli("set", "1", code=1).stdout)
        self.assertFalse(result["feasible"])
        self.assertEqual(result["first_missing"], "0")
        self.cli("set", "2/4", "1/2", code=2)
        self.cli("set", "1/0", code=2)

    def test_changed_construction_is_rejected(self):
        exact = load(BASE / "verification/exact.py")
        cert = json.loads((BASE / "data/construction71.json").read_bytes())
        cert["representations"][0]["terms"][0] = 0
        with self.assertRaisesRegex(exact.VerificationError, "False sum identity"):
            exact.check_certificate(cert)

    def test_interval_inventory_rejects_bad_rows(self):
        check = load(ROOT / "research/check.py")
        with (ROOT / "research/interval/reference.csv").open(newline="") as f:
            reader = csv.reader(f)
            header, a, b = next(reader), next(reader), next(reader)
        expected = [tuple(map(int, x[:4])) for x in (a, b)]
        survivor = b.copy()
        survivor[6] = "1"
        with tempfile.TemporaryDirectory() as cwd:
            path = Path(cwd) / "sample.csv"
            for rows in ([a], [a, a], [a, survivor]):
                with path.open("w", newline="") as out:
                    csv.writer(out).writerows([header, *rows])
                with self.assertRaises(ValueError):
                    check.interval_rows(path, expected)

    def test_package_tampering_is_rejected(self):
        check = load(ROOT / "research/check.py")
        with tempfile.TemporaryDirectory() as cwd:
            path = Path(cwd) / "ap10"
            shutil.copytree(ROOT / "research/ap10", path)
            check.package_hashes(path)
            (path / "cover.cpp").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Changed input"):
                check.package_hashes(path)

    def test_replay_dispatch_is_isolated(self):
        from unittest.mock import patch
        project = load(ROOT / "verify.py")
        with tempfile.TemporaryDirectory() as cwd, patch.object(project, "WORK", Path(cwd)), \
                patch.object(project, "run_script") as run:
            project.main(["replay", "interval"])
            first = run.call_args.kwargs["cwd"]
            project.main(["replay", "interval"])
            self.assertNotEqual(first, run.call_args.kwargs["cwd"])
            self.assertEqual(first.parent, Path(cwd))
            project.main(["replay", "ap10"])
            self.assertEqual(run.call_args.args[0], ROOT / "research/ap10/verify.py")

            def incomplete(script, flag, output):
                self.assertEqual(script, BASE / "verification/upper81/check.py")
                self.assertEqual(flag, "--output")
                output.write_text('{"status":"PASS_NEW_FINITE_CHECKS_ONLY"}', encoding="utf-8")

            run.side_effect = incomplete
            with self.assertRaisesRegex(ValueError, "full upper-81"):
                project.main(["replay", "upper81"])


if __name__ == "__main__":
    unittest.main()
