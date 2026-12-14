"""Check the construction, archived upper-81 replay, and partial size-81 inventory.

This read-only check uses the standard library. For fresh upper-bound certificate
arithmetic use verification/upper81/check.py. No solver is started here.
"""
import gzip
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from exact import check_certificate, family, require

sys.path.insert(0, str(HERE / "upper80"))
import model as size81


def read_json(path):
    return json.loads(path.read_bytes())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_sources(path):
    manifest = read_json(path)
    seen = set()
    for entry in manifest["files"]:
        name = entry["path"]
        relative = Path(name)
        require(not relative.is_absolute() and ".." not in relative.parts and name not in seen,
                f"Invalid or repeated source in {path.name}: {name}")
        require(sha256(ROOT / relative) == entry["sha256"], f"Changed source: {name}")
        seen.add(name)
    return manifest


def construction():
    data = read_json(ROOT / "data/construction71.json")
    require(sorted(data["A"]) == list(family(31)), "Unexpected 71-element construction")
    return check_certificate(data)


def upper81_receipts():
    path = ROOT / "data/upper81_sources.json"
    manifest = check_sources(path)
    directory = ROOT / "results/2026-10-21/upper81"
    details = directory / "normal_details"
    checks = set(manifest["required_checks"])
    require({p.stem for p in details.glob("*.json")} == checks, "Replay detail inventory")
    baseline = read_json(details / "baseline82.json")
    require(baseline["status"] == "PASS_COMPLETE_FINITE_REPLAY" and baseline["written_upper_bound"] == 82
            and baseline["source_manifest_sha256"] == sha256(ROOT / "data/upper82_global_sources.json"),
            "Missing upper-82 baseline")
    finite = {key: read_json(details / (key + ".json")) for key in checks - {"baseline82"}}
    encoded = json.dumps(finite, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(encoded).hexdigest()
    for optimization, filename in enumerate(("normal.json", "optimized.json")):
        receipt = read_json(directory / filename)
        require(receipt["status"] == "PASS_COMPLETE_FINITE_REPLAY" and receipt["written_upper_bound"] == 81
                and receipt["optimization"] == optimization and receipt["finite_digest"] == digest
                and receipt["source_manifest_sha256"] == sha256(path)
                and receipt["source_files"] == len(manifest["files"])
                and receipt["baseline_finite_digest"] == baseline["finite_digest"]
                and receipt["coverage"] == finite["coverage"] and receipt["controls"] == finite["controls"],
                f"Inconsistent upper-81 receipt: {filename}")
    return {"written_upper_bound": 81, "source_files": len(manifest["files"]), "finite_digest": digest}


def root_inventory():
    """Index actual pattern dictionaries, then reconcile the nine open IDs with later closures."""
    catalogue = {}
    for j in range(1, 7):
        patterns = [*size81.patterns(j), *size81.partial_patterns(j)]
        for index, pattern in enumerate(patterns):
            for positive in ((0,) if j == 6 else (0, 1)):
                key = (j, tuple(sorted(pattern.items())), positive)
                require(key not in catalogue, "Duplicate generated pattern")
                catalogue[key] = (j, index, positive)

    with gzip.open(ROOT / "data/upper80_partial_research.json.gz") as stream:
        packet = json.load(stream)
    require(packet["format"] == "upper80-partial-research-v1" and packet["global_upper_bound_certified"] is False,
            "Unexpected initial packet scope")
    seen, remaining = set(), set()
    for group in ("records", "branches", "open"):
        for row in packet[group]:
            root = catalogue[(row["j"], tuple(sorted(row["st"].items())), row["positive"])]
            require(root not in seen, f"Repeated initial root: {root}")
            seen.add(root)
            if group == "open":
                require(root[1] == row["i"], f"Incorrect open pattern index: {root}")
                remaining.add(root)
    require(len(seen) == len(catalogue), "Incomplete base catalogue")

    research = ROOT / "results/2026-10-24/upper80_research"
    base = read_json(research / "partial_normal.json")
    require(base == read_json(research / "partial_optimized.json")
            and base["status"] == "PASS_PARTIAL_RESEARCH_REPLAY"
            and base["global_upper_bound_certified"] is False and base["structural_applicability_certified"] is False
            and (base["uniform_roots"], base["closed_roots"], base["open_roots"]) ==
                (len(seen), len(seen) - len(remaining), len(remaining)), "Base replay counts")
    listed = [(r["j"], r["pattern_index"], int(r["positive"])) for r in base["open_inventory"]]
    require(len(listed) == len(remaining) and set(listed) == remaining, "Base open inventory")
    directory = ROOT / "results/2026-10-24/upper80_extended_windows"
    stages = (
        ("closure_receipt", "extended_windows", "PASS_INCREMENTAL_EXTENDED_WINDOWS"),
        ("gap_packet_receipt", "extreme_gap_closure", "PASS_COMPLETE_EXTREME_GAP_ROOT"),
        ("canonical_positive_packet_receipt", "canonical_positive_closure", "PASS_COMPLETE_CANONICAL_POSITIVE_ROOT"),
        ("canonical_minimizer_packet_receipt", "canonical_minimizer_closure", "PASS_COMPLETE_CANONICAL_MINIMIZER_ROOT"),
    )
    for filename, packet_name, status in stages:
        receipt = read_json(directory / (filename + ".json"))
        bundle = ROOT / "data" / f"upper80_{packet_name}_20261024.json.gz"
        require(receipt["status"] == status and receipt["packet_sha256"] == sha256(bundle)
                and receipt["global_upper_bound_certified"] is False and receipt["structural_applicability_certified"] is False,
                f"Unmatched research receipt: {filename}")
        if "newly_closed_original_roots" in receipt:
            closed = receipt["newly_closed_original_roots"]
            counts = receipt["closed_original_roots"], receipt["open_original_roots"]
        else:
            require(receipt["closed"] is True, f"Unclosed root: {filename}")
            closed = [receipt["root"]]
            counts = receipt["original_roots_closed"], receipt["original_roots_open"]
        for root in closed:
            require(tuple(root) in remaining, f"Unknown or already counted closure: {root}")
            remaining.remove(tuple(root))
        require(counts == (len(seen) - len(remaining), len(remaining)), f"Incorrect total: {filename}")
        if "remaining_roots" in receipt:
            require(sorted(map(tuple, receipt["remaining_roots"])) == sorted(remaining), f"Open list: {filename}")

    latest = ROOT / "results/2026-10-25/upper80"
    ledger = read_json(latest / "recovery_ledger.json")
    physical = read_json(latest / "physical_frontier_receipt.json")
    require(physical["packet_sha256"] == sha256(ROOT / "data/upper80_physical_frontier_20261025.json.gz")
            and physical["ledger"]["global_upper_bound_certified"] is False
            and physical["ledger"]["structural_applicability_certified"] is False
            and ledger["global_upper_bound_certified"] is False
            and ledger["original_roots_closed"] == physical["ledger"]["original_roots_closed"] == len(seen) - len(remaining)
            and ledger["remaining_roots"] == physical["ledger"]["remaining_original_roots"] == sorted(map(list, remaining)),
            "Recovery ledger disagrees with full-root receipts")
    return {"original_roots": len(seen), "closed_by_archived_receipts": len(seen) - len(remaining),
            "open_roots": sorted(remaining), "structural_applicability_certified": False,
            "global_upper_bound_certified": False}


def main():
    bound = upper81_receipts()
    sources = check_sources(ROOT / "data/upper80_progress_sources.json")
    result = {"construction": construction(), "archived_upper81": bound,
              "size81_research_source_files": len(sources["files"]), "size81_research": root_inventory(),
              "fresh_upper_bound_arithmetic_replay": False}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
