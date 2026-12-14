"""Check the archived integer point and exhibit subset sums outside its four-sum set."""
import argparse
import base64
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "verification/upper80"))
import full_cover
import physical_core
from model import need

RESULTS = ROOT / "results/2026-10-25/upper80"


def saved_model(candidate):
    packet = ROOT / "data/upper80_physical_frontier_20261025.json.gz"
    with gzip.open(packet, "rt", encoding="utf8") as source:
        files = json.load(source)["files"]
    entry, = (item for item in files if item["name"] == "physical_core_mip_input.json")
    raw = base64.b64decode(entry["data"], validate=True)
    digest = hashlib.sha256(raw).hexdigest()
    need(digest == entry["sha256"] == candidate["input_sha256"], "Model identity")
    return json.loads(raw, parse_float=Decimal)


def verify_integer_point(model, point):
    names = set(model["names"])
    need(len(names) == len(model["names"]), "Duplicate variable")
    need(names == point.keys() == model["bounds"].keys() == model["integral"].keys(),
         "Model and point must use the same coordinates")
    for name, value in point.items():
        lower, upper = model["bounds"][name]
        need(type(value) is int and lower <= value <= upper, f"Integer box for {name}")
    for index, (row, lower, upper) in enumerate(model["rows"]):
        value = sum(coefficient * point[name] for name, coefficient in row.items())
        need(lower <= value <= upper, f"Violated model row {index}")


def actual_sets(point):
    def evaluate(row):
        return sum(value * point[key] for key, value in row.items())

    source = {0}
    weighted = []
    for side, sign, padded in (("s", 1, 32), ("t", -1, 44)):
        rank = 32 - sign * point["rank_k"]
        defects = [point[f"defect_{side}_{q}"] for q in range(padded)]
        offsets = [point[letter + side] for letter in "abce"]
        core = physical_core.realize(rank, defects)
        need(max(core) == point["R" + side], "Saved core maximum")
        source.update(sign * x for x in core)
        for weight in range(1, 11):
            actual = physical_core.quantities(rank, defects, offsets, weight)["chi"]
            relaxed = point[f"chi{weight}{side}"]
            if actual != relaxed:
                weighted.append(dict(side=side, weight=weight, actual=actual, relaxed=relaxed))
    source.update(evaluate(row) for row in full_cover.tails())
    elements = source | {evaluate(row) for row in full_cover.outer()}
    need(len(source) == 73 and len(elements) == 81, "Sizes of reconstructed sets")
    return source, elements, weighted


def check_interval(elements, left, right):
    """Test the source and four-sum claims independently using the actual elements."""
    need(0 <= left <= right, "Nonempty interval of nonnegative targets")
    subset_bits = 1
    for value in sorted(x for x in elements if x > 0):
        subset_bits |= subset_bits << value
    pairs = {a + b for a in elements for b in elements}
    for target in range(left, right + 1):
        need((subset_bits >> target) & 1, f"No positive subset sums to {target}")
        need(all(target - pair not in pairs for pair in pairs), f"Found four-sum {target}")
    return dict(first=left, last=right, count=right - left + 1)


def saved_point(candidate):
    # Only the resulting integers enter the feasibility proof.
    return {name: round(value) for name, value in candidate["point"].items()}


def audit():
    candidate = json.loads((RESULTS / "physical_core_mip.json").read_text(), parse_float=Decimal)
    model = saved_model(candidate)
    point = saved_point(candidate)
    verify_integer_point(model, point)
    source, elements, weighted = actual_sets(point)
    gap = check_interval(elements, 2219, 2267)
    # Filling the entire core interval can only create additional sums.
    hull = elements | set(range(-point["Rt"], point["Rs"] + 1))
    check_interval(hull, gap["first"], gap["last"])
    actual_k = len({a + b for a in source for b in source})
    need(point["K"] > actual_k, "Expected the archived countermodel to overstate K")

    guarded = json.loads((RESULTS / "guarded_realization_mip.json").read_text(), parse_float=Decimal)
    _, later_elements, _ = actual_sets(saved_point(guarded))
    later_gap = check_interval(later_elements, 3166, 3185)
    return dict(status="PASS_EXACT_NEW_INTEGER_CANDIDATE_ROWS", variables=len(point),
                rows=len(model["rows"]), violations=0, weighted_relaxation_gaps=weighted,
                original_subset_sum_condition_satisfied=(gap["count"] == 0),
                missing_subset_sums=gap, required_K=point["K"], actual_source_K=actual_k,
                last_feasible_guarded_point_missing_subset_sums=later_gap,
                global_upper_bound_certified=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write an additional copy of the result")
    args = parser.parse_args()
    result = json.dumps(audit(), indent=2)
    if args.output:
        args.output.write_text(result + "\n", encoding="utf8")
    print(result)
