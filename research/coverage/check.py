"""Verify the p=12 count and the exact p=13,14 contradictions. Standard library only."""
import json
from collections import Counter
from itertools import combinations_with_replacement, product
from pathlib import Path

from model import System, cases, clip, extra, fixed, hard, more, tri, window

HERE = Path(__file__).resolve().parent
ORDERS = ((0, 0), (0, 1), (1, 1))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def preliminary():
    # Rank, endpoint, leading and top-spacing estimates on pp. 2-3.
    for p in (12, 13, 14):
        w = 2 * (p - 11)
        cap = 72 * p + 85
        ranks = [r for r in range(1, 63) if tri(r) + tri(63 - r) <= cap + 151 + w]
        require(min(ranks) == (23, 20, 17)[p-12], "rank")
        margins = []
        for r in ranks:
            max_other = 300 + cap + w - tri(r) - tri(62 - r)
            require(max_other <= tri(r+4), "opposite endpoint")
            margins.append(tri(r+4) - max_other + 63-r+3)
        require(min(margins) == (226, 134, 60)[p-12] and min(margins) >= 55,
                "overlapping windows are complete")
        leading = 1024 + 2*63 - 1 - 4 - w - 72*p - 84
        spacing = 1024 + 63 - 2 - 73 - w - 72*(p-2) - 84 - 3
        require(leading >= 47 and spacing == (203, 129, 55)[p-12], "leading")
        require(tri(min(ranks)+4) >= spacing > 44+w, "top gap")

    # The only small third offsets for which 2B <= u+8 is insufficient.
    for c in (3, 4):
        for a in range(1, c):
            for b in range(a+1, c):
                for e in range(c+1, 2*c+1):
                    B = len({i+j for i, j in combinations_with_replacement((a,b,c,e), 2)
                             if i+j > e})
                    require(2*B <= a+b+c+3, "fringe")
    # A non-exceeding representation has a forced L, then three of c,b,a,M.
    rows = [x for x in combinations_with_replacement(range(5), 4)
            if x[0] == 0 and all(x[i] >= i for i in range(4))]
    sample = System(13, next(cases(13))).s
    tail = [sample.L, sample.c, sample.b, sample.a, sample.M]
    values = [sum(tail[i] for i in row) - sum(tail[:4]) for row in rows]
    require(len(fixed(sample)) == 55 and len(rows) == 14 and values == more(sample),
            "extended inventory")
    lower = 1024 - 2 - 18
    upper = 72*12 + 2*(55-4+len(rows)) + 18-12
    require((lower, upper) == (1004, 1000), "p=12 contradiction")
    require(1024 - 6 - 18 - 13*72 - 57 == 7, "seven assignments")
    print(f"p=12: lower {lower}, upper {upper}, margin {lower-upper}")


def inventory(p):
    # Second construction from the nine remaining states on each side.
    choices = []
    for left in product((0, 1), repeat=4):
        if left != tuple(sorted(left)):
            continue
        for right in product((1, 2), repeat=3):
            if right != tuple(sorted(right)):
                continue
            for beta, alpha in product(range(3), repeat=2):
                if beta <= alpha <= right[2] and not (beta == right[2] == 1):
                    choices.append(((sum(left), right.count(1), beta, alpha),
                                    (left+right+(beta, alpha)).count(1)))
    return sorted({tuple(sorted((x, y))) for x, i in choices for y, j in choices
                   if i+j == p and min(x[0], y[0]) < 4})


def contradiction(rows, cert):
    """Each row is <= 0. The combined constant must be positive, all slopes >= 0."""
    require(type(cert) is list and cert, "missing combination")
    total = Counter()
    last = -1
    for i, weight in cert:
        require(type(i) is int and last < i < len(rows), "bad row index")
        require(type(weight) is int and weight > 0, "bad weight")
        for name, value in rows[i].items():
            total[name] += weight * value
        last = i
    require(total[""] > 0 and min(total.values()) >= 0, "invalid integer combination")


def replay(p, key, proof, stats, order=None):
    w = System(p, key)
    if set(proof) == {"order"}:
        require(order is None and len(proof["order"]) == 3 and
                p == 14 and key == ((3,3,0,1),)*2, "incomplete order split")
        for st, child in zip(ORDERS, proof["order"]):
            replay(p, key, child, stats, st)
        return
    if "steps" not in proof:
        require(set(proof) == {"end"} and order is None, "unexpected direct proof")
        stats["direct"] += 1
    else:
        require(set(proof) == {"steps", "end"}, "unexpected proof format")
        extra(w)
        if order is not None:
            hard(w, order)
        clipped = False
        caps = [100, 100]
        trace = []
        for step in proof["steps"]:
            if step == "clip":
                require(not clipped and order is not None and sum(caps) <= 57,
                        "unlicensed clipping")
                clipped = True
                clip(w)
                continue
            side, k, drops = step
            require(type(side) is int and side in (0, 1) and type(k) is int, "window")
            require(k == 0 or (clipped and k in (4,5,6)), "unlicensed gap")
            labels, lo, hi, expr = window(w, side, k)
            used = set()
            for i, direction, cert in drops:
                require(type(i) is int and 0 <= i < len(labels) and i not in used,
                        "invalid or repeated label")
                require(direction in ("L", "H"), "unknown exclusion")
                # Append the negation of the claimed strict exclusion.
                negation = lo - labels[i] if direction == "L" else labels[i] - hi
                contradiction(w.rows + [negation], cert)
                used.add(i)
                stats["exclusions"] += 1
            limit = len(labels) - len(used)
            w.le(expr, limit)
            if k == 0:
                caps[side] = min(caps[side], limit)
            trace.append(("E" if not k else "G"+str(k)) + "st"[side] + "=" + str(limit))
        profile = "/".join("".join(map(str, part)) for part in key)
        print(" ", profile, order if order is not None else "", *trace)
    contradiction(w.rows, proof["end"])
    stats["leaves"] += 1


def verify(data):
    expect = [(p,key) for p in (13,14) for key in cases(p)]
    require(len(data) == len(expect) == 95, "incomplete inventory")
    for p, count in ((13,72), (14,23)):
        keys = list(cases(p))
        require(keys == inventory(p) and len(keys) == count, "profile mismatch")
    stats = Counter()
    for (p, key), (number, profile, proof) in zip(expect, data):
        require(number == p and key == tuple(map(tuple, profile)), "wrong profile order")
        replay(p, key, proof, stats)
    return stats


def main():
    preliminary()
    stats = verify(json.loads((HERE / "cert.json").read_bytes()))
    print("p=13: 72 profiles. p=14: 23 profiles.")
    print(f"{stats['direct']} direct, {stats['leaves']} total leaves, "
          f"{stats['exclusions']} checked label exclusions.")
    print("PASS_COVERAGE_12_14")


if __name__ == "__main__":
    main()
