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
from unittest.mock import patch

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

    def test_baseline_from_another_directory(self):
        old = subprocess.check_output([*PYTHON, "verification/check_status.py"], cwd=BASE)
        status = json.loads(self.cli("baseline").stdout)
        self.assertEqual(json.loads(old), status)
        self.assertEqual(status["construction"]["identities_checked"], 3349)
        self.assertEqual(status["archived_upper81"]["written_upper_bound"], 81)
        self.assertFalse(status["fresh_upper_bound_arithmetic_replay"])
        research = status["size81_research"]
        self.assertEqual(research["open_roots"], [[4, 142, 0]])
        self.assertFalse(research["global_upper_bound_certified"])
        self.assertFalse(research["structural_applicability_certified"])

    def test_default_separates_written_bounds_and_receipts(self):
        status = json.loads(self.cli().stdout)
        self.assertEqual(status["written_bounds"], [71, 71])
        self.assertEqual(status["upper71"]["sizes_excluded"], [72])
        self.assertFalse(status["upper71"]["new_step_replayed_in_status"])
        self.assertEqual(status["upper71"]["size72_rank_cases_closed"],
                         status["size72"]["remaining_rank_cases"])
        self.assertEqual(status["upper71"]["size72_remaining"], 0)
        self.assertEqual(status["size72"]["remaining_rank_cases"], 4)
        self.assertEqual(status["size72"]["nonzero_sign_counts_up_to_reflection"], [35, 36])
        self.assertFalse(status["size72"]["new_step_replayed_in_status"])
        self.assertFalse(status["upper72"]["new_step_replayed_in_status"])
        self.assertEqual(status["upper72"]["sizes_excluded"], [73])
        self.assertEqual(status["upper72"]["size73_rank_cases_closed"],
                         status["size73"]["remaining_rank_cases"])
        self.assertEqual(status["upper72"]["size73_remaining"], 0)
        self.assertFalse(status["upper73"]["new_step_replayed_in_status"])
        self.assertEqual(status["upper73"]["sizes_excluded"], [74])
        self.assertEqual(status["upper73"]["rank_cases"], 7)
        self.assertEqual(status["upper73"]["size74_profiles_closed"],
                         list(status["upper74"]["size74_profiles_remaining"]))
        self.assertFalse(status["upper74"]["new_step_replayed_in_status"])
        self.assertEqual(status["upper74"]["size74_profiles_remaining"],
                         {"3300/3300": 17, "3300/3301": 17, "3301/3301": 23})
        self.assertFalse(status["upper75"]["new_step_replayed_in_status"])
        self.assertEqual(status["upper75"]["size75_profiles_remaining"],
                         ["3300/3301", "3301/3301"])
        self.assertFalse(status["upper79"]["new_step_replayed_in_status"])
        self.assertFalse(status["upper76"]["new_step_replayed_in_status"])
        self.assertEqual(status["upper76"]["sizes_excluded"], [79, 78, 77])
        self.assertEqual(status["upper79"]["size79_profiles_passed_to_upper76"],
                         status["upper76"]["size79_profiles_closed"])
        self.assertFalse(status["written_reduction_machine_checked"])
        self.assertFalse(status["fresh_upper_bound_arithmetic_replay"])
        new = status["upper80"]
        self.assertEqual(new["inherited_digest"], status["archived_upper81"]["finite_digest"])
        self.assertEqual(new["archived_roots_closed"], 4654)
        self.assertEqual(new["archived_open_roots"], [])
        self.assertEqual(new["archived_negative_controls"], 84)
        self.assertEqual(new["december_replay_scope"], "PASS_NEW_FINITE_CHECKS_ONLY")
        self.assertEqual(status["historical_size81_research"]["open_roots"], [[4, 142, 0]])

    def test_fragments_and_receipts_fail_closed(self):
        driver = load(ROOT / "proofs/upper80/replay.py")
        with tempfile.TemporaryDirectory() as cwd, patch.object(driver, "HERE", Path(cwd)):
            with self.assertRaisesRegex(ValueError, "fragment"):
                driver.parts_data()
        with patch.object(driver, "parts_data", return_value=b"wrong"):
            with self.assertRaisesRegex(ValueError, "Changed input"):
                driver.stage()
        original = driver.read
        def modified(path):
            obj = original(path)
            if path.name == "finite-replay.json":
                obj["written_upper_bound"] = 80
            return obj
        with patch.object(driver, "read", side_effect=modified):
            with self.assertRaisesRegex(ValueError, "partial receipt"):
                driver.stage()

    def test_lattice_rows_match_paper(self):
        path = ROOT / "research/lattice"
        table = load(path / "radius.py").rows()
        self.assertEqual([r[0] for r in table], list(range(72, 82)))
        self.assertEqual(table[0][1:4], (73, 1, 1))
        self.assertEqual(table[8][5:], (698, 3230, 6460, 12920))
        paper = (path / "proof.tex").read_text(encoding="utf-8")
        for n, *_, radius, mass, outer, total in table:
            self.assertIn(f"{n}&{radius}&{mass}&{outer}&{total}", paper)

    def test_outer_proof_tables(self):
        folder = ROOT / "research/lattice"
        result = self.cli("outer").stdout
        self.assertIn("PASS_OUTER_ARITHMETIC", result)
        paper = (folder / "outer.tex").read_text(encoding="utf-8")
        expected = (folder / "outer.txt").read_text(encoding="utf-8")
        self.assertTrue(result.endswith(expected))
        rows = [line.split() for line in expected.splitlines()
                if re.fullmatch(r"\s*\d+(?:\s+\d+){8}", line)]
        self.assertEqual([int(r[0]) for r in rows], list(range(72, 82)))
        for row in rows:
            self.assertIn("&".join(row[:6]+row[7:]), paper)
        cases80 = [s for s in expected.splitlines() if s.startswith("p=")]
        self.assertEqual(len(cases80), 4)
        for line in cases80:
            p, x, cases, kept, h, E, D = map(int, re.findall(r"[<]?=(\d+)", line))
            cap = 72*p+85
            self.assertIn(f"{p}&{cap}&{cap+152}&{x}&{cases}&{kept}&{h}&{E}&{D}", paper)

    def test_outer_thresholds_and_intervals(self):
        outer = load(ROOT / "research/lattice/check_outer.py")
        for length in (1, 2, 11, 37, 64, 91, 92):
            self.assertTrue(outer.consecutive(((1<<length)-1)<<13, length))
            self.assertFalse(outer.consecutive(((1<<length)-1) ^ (1<<(length//2)), length))
        # Expand all possible last marks, without the forward recurrence.
        for m in range(55,65):
            def tail(first):
                return sum(min(25+(i-25)//2, max(i-1, (3*i-8)//2))
                           for i in range(first,m+1))
            direct = min([185+tail(25)] + [2*(1+j*j//4)+tail(j+1)
                                          for j in range(25,m+1)])
            self.assertEqual(outer.dense_floor(m), direct)
        self.assertEqual(outer.row(72)[1:4], (873,1517,4))
        self.assertEqual(outer.endpoint(), (183,1))

    def test_git_snapshot(self):
        if not (ROOT / ".git").exists() or not shutil.which("git"):
            self.skipTest("No Git metadata in exported source")
        tree = subprocess.check_output(["git", "rev-parse", "HEAD:baseline"], cwd=ROOT, text=True)
        self.assertEqual(tree.strip(), "09005c24a7470c3f267fe14d1b7157e1ee74e20e")
        subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "baseline"], cwd=ROOT, check=True)

    def test_local_document_links(self):
        docs = [*ROOT.glob("*.md"), *(ROOT / "reports").rglob("*.md"),
                *(ROOT / "proofs").glob("*.md"),
                *(ROOT / "proofs").glob("*/README.md"), *(ROOT / "research").rglob("*.md")]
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
        project = load(ROOT / "verify.py")
        with tempfile.TemporaryDirectory() as cwd, patch.object(project, "WORK", Path(cwd)), \
                patch.object(project, "run_script") as run:
            for target, mode in (("upper80", "full"), ("interface80", "interface"), ("finite80", "finite")):
                project.main(["replay", target])
                run.assert_called_with(ROOT / "proofs/upper80/replay.py", mode, cwd=ROOT)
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
