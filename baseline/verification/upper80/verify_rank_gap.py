"""Exact rank exclusion for physical realizations of the last size-81 root."""
import gzip
from itertools import combinations_with_replacement, islice
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exact
import model
import record_pool

DATA = HERE.parents[1] / "data"
ONE = {"ONE": 1}
EXCESS = {"K": 1, "Ms": -1, "Mt": -1, "ONE": -73}


def combine(*terms):
    return {key: value for key, value in model.add(*terms).items() if value}


def checked_bounds(stage, rows, eqs):
    bounds = {}
    for item in stage["bounds"]:
        form, upper = item["form"], item["upper"]
        permitted = {"ONE", "rank_k", "K"}
        permitted.update(prefix + side for prefix in ("M", "R", "x", "t", "a", "b", "c")
                         for side in ("s", "t"))
        model.need(form.keys() <= permitted and all(type(v) is int for v in form.values()),
                   "The bounded expression must be integer-valued")
        model.need(type(upper) is int, "Integer bound")
        # The exact rational inequality is strict at the next integer.
        target = combine((1, form), (-(upper + 1), ONE))
        exact.check(item["certificate"], rows, eqs, target, strict=True)
        key = tuple(sorted(form.items()))
        model.need(key not in bounds, "Repeated linear bound")
        bounds[key] = upper

    def upper_bound(form):
        return bounds[tuple(sorted(form.items()))]

    return upper_bound


def side_cap(side, rank, upper):
    """Bound the positive two-sum count minus M and the number of positive elements."""
    def variable(name):
        return {name + side: 1}

    maximum, radius = variable("M"), variable("R")
    excess, last = variable("t"), variable("x")
    mass = upper(excess)
    peak = upper(last)
    remaining_mass = upper(combine((1, excess), (-1, last)))
    core_upper = []
    for i in range(1, rank + 1):
        bounds = [i + peak, i + mass // (rank - i + 1)]
        if i < rank:
            bounds.append(i + remaining_mass // (rank - i))
        core_upper.append(min(bounds))

    min_maximum = -upper(combine((-1, maximum)))
    twice_core = upper(combine((2, radius), (-1, maximum)))
    pair_upper = []
    for i, j in combinations_with_replacement(range(rank), 2):
        pair_upper.append(min(core_upper[i] + core_upper[j] - min_maximum,
                              twice_core - (rank - 1 - i) - (rank - 1 - j)))
    tails = [combine((1, radius), (1, variable(name))) for name in "abc"]
    for tail in tails:
        relative = upper(combine((1, tail), (-1, maximum)))
        joint = upper(combine((1, radius), (1, tail), (-1, maximum)))
        for i, bound in enumerate(core_upper):
            pair_upper.append(min(bound + relative, joint - (rank - 1 - i)))
    for x, y in combinations_with_replacement(tails, 2):
        pair_upper.append(upper(combine((1, x), (1, y), (-1, maximum))))

    # Below M+q charge the entire interval. Above it, pairs containing M
    # need a positive partner >q. The other pairs use the table above.
    return min((q + sum(x > q for x in core_upper) + sum(x > q for x in pair_upper) - rank, q)
               for q in range(rank + peak + 1))


def verify(packet):
    model.need(packet["schema"] == "upper80-rank-gap-v1", "Rank certificate schema")
    stages = packet["steps"]
    model.need([s["name"] for s in stages] ==
               ["full root", "rank six", "fringe bound", "fringe bound", "interior hole"],
               "Rank proof coverage")
    archive = record_pool.read_gzip(DATA / "upper80_last_root_incremental_frontier_20261024.json.gz")
    entry, = (x for x in archive["checkpoints"] if x["name"] == "j4_zero_robust_source_joint_resume")
    record = entry["checkpoint"]["record"]
    pattern = next(islice(model.patterns(4), 142, None))
    model.need(record["st"] == pattern and record["j"] == 4 and record["positive"] is False
               and not record.get("limits"), "Unrestricted zero-hole root (4,142,0)")
    # Reconstruct the inequalities from the original proof trace. No frozen
    # numeric model, user-supplied row array, or solver status is an axiom.
    rows, eqs = exact.replay(record, require_closed=False, return_system=True)
    # Record why the inequality used at rank six cannot be reused at rank five.
    point = packet["rank_five_relaxation_point"]
    model.need(set(point) == set(entry["checkpoint"]["names"])
               and all(type(v) is int and v >= 0 for v in point.values()), "Integral rank-five point")
    model.need(point["ONE"] == 1 and point["rank_k"] == 5 and point["rank_I"] == 25,
               "Rank-five normalization")
    def evaluate(form):
        return sum(point[name] * coefficient for name, coefficient in form.items())
    model.need(all(evaluate(form) <= rhs for form, rhs, _ in rows), "Rank-five inequalities")
    model.need(all(evaluate(form) == rhs for form, rhs, _ in eqs), "Rank-five equalities")
    model.need(evaluate(EXCESS) == 0, "Zero excess in the rank-five relaxation")

    upper = checked_bounds(stages[0], rows, eqs)
    model.need(upper({"rank_k": 1}) == 6, "Higher ranks excluded")
    eqs.extend([({"rank_k": 1}, 6, "rank six"), ({"rank_I": 1}, 36, "squared rank")])
    upper = checked_bounds(stages[1], rows, eqs)
    negative_excess = combine((-1, EXCESS))
    model.need(upper(negative_excess) == -1, "Positive integer excess")
    rows.append((negative_excess, -1, "integer lower bound"))

    rounds = []
    for stage in stages[2:4]:
        upper = checked_bounds(stage, rows, eqs)
        left, right = side_cap("s", 26, upper), side_cap("t", 38, upper)
        cap = left[0] + right[0]
        rows.append((EXCESS, cap, "two-sum fringe capacity"))
        rounds.append({"s": left, "t": right, "excess_upper": cap})
    model.need(rounds[-1]["excess_upper"] == 1, "Last unit of capacity")

    upper = checked_bounds(stages[4], rows, eqs)
    # M_s-43 is positive and cannot be M_s plus a source element.
    model.need(upper({"Mt": -1}) <= -44 and upper({"Rt": 1, "ct": 1}) <= 42,
               "The opposite source skips magnitude 43")
    model.need(upper({"Ms": -1}) <= -234, "Positive test position")
    model.need(upper({"Rs": 2, "cs": 1, "bs": 1}) <= 190 and
               upper({"Ms": 1, "Rs": -2, "cs": -2}) <= 0,
               "All other positive pairs miss the test position")
    # The missing integer falls inside the interval charged in every s cap.
    model.need(rounds[-1]["excess_upper"] - 1 < 1, "Contradiction with the lower bound")
    return {"root": [4, 142, 0], "physical_rank_k_upper": 5, "rank_six_rounds": rounds,
            "rank_five_relaxation_excess": 0, "global_upper_bound_certified": False}


if __name__ == "__main__":
    with gzip.open(DATA / "upper80_rank_gap.json.gz", "rt", encoding="utf8") as stream:
        print(json.dumps(verify(json.load(stream)), indent=2))
