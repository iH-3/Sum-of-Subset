"""Check the independent research packages without compiling or replaying the search."""
import argparse
import csv
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "baseline"


def need(value, label):
    if not value:
        raise ValueError(label)


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def package_hashes(package):
    required = {"README.md", "cover.cpp", "independent.py", "proof.md", "reference.csv",
                "verify.py", package.name + ".tex", package.name + ".pdf"}
    if package.name == "ap10":
        required.update(("probes.py", "probes.json"))
    seen = set()
    for line in (package / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ")
        need(name in required and name not in seen, f"Unknown or repeated entry: {name}")
        need(hashlib.sha256((package / name).read_bytes()).hexdigest() == digest,
             f"Changed input: {package.name}/{name}")
        seen.add(name)
    need(seen == required, f"Missing entries: {sorted(required - seen)}")


def interval_rows(path, expected):
    with path.open(newline="", encoding="ascii") as stream:
        reader = csv.reader(stream)
        need(next(reader) == "r s u v first_paths path_pairs survivors pivots".split(), "CSV header")
        rows = [tuple(map(int, row)) for row in reader]
    need(all(len(row) == 8 and min(row) >= 0 and row[6] == 0 for row in rows), "Invalid row")
    need(sorted(row[:4] for row in rows) == sorted(expected), "Missing, repeated or unknown case")
    return len(rows), sum(row[5] for row in rows)


def candidates():
    probes = load(HERE / "ap10/probes.py")
    saved = json.loads((HERE / "ap10/probes.json").read_bytes())
    need(len(saved) == 2 and probes.extract(BASE) == saved, "Candidate inputs or results differ")
    for entry in saved:
        print(entry["path"], json.dumps(entry["result"]))
    print("Both fail the original inclusion. No root closure.")


def inventory():
    for name in ("ap10", "interval"):
        package_hashes(HERE / name)
    directory = HERE / "interval"
    load(directory / "independent.py").check()
    driver = load(directory / "verify.py")
    driver.prefix()
    counts = interval_rows(directory / "reference.csv", driver.cases())
    need(counts == (7803, 78820), "Interval totals")
    print("Interval inventory:", counts, flush=True)
    subprocess.run([sys.executable, "-E", "-s", "-S", "-B", "-X", "utf8",
                    "verify.py", "--inventory"], cwd=HERE / "ap10", check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", action="store_true")
    if not parser.parse_args().candidates:
        inventory()
    candidates()
