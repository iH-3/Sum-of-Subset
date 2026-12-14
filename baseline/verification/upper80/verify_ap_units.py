"""Check the finite rank inequalities in reports/upper80_progression_reduction.md."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from endpoint_schedule import check, need, tri
from structure_arithmetic import f
from model import partial_patterns

RECEIPT = HERE.parents[1] / "results/2026-10-24/upper80_research/lemmas_normal.json"


def verify():
    arithmetic = json.loads(RECEIPT.read_bytes())["checks"]["structure_arithmetic"]
    schedule = {(s["r"], s["R"]): s for s in arithmetic["schedules"]}
    ap_table = {s["a"]: s for s in arithmetic["AP"]}
    checked_schedules = set()

    def radius(rank, cap):
        row = schedule[rank, cap]
        check(row)
        checked_schedules.add((rank, cap))
        return row["H"]

    larger = []
    triples = []
    for r in range(9, 56):
        t = 64 - r
        imbalance = (32 - r) ** 2
        omega = 646 - imbalance
        floor_ap = -8 if r <= 12 else -2 if r == 13 else 0
        kmax = omega - floor_ap - f(t)
        m = tri(r)
        vmin = tri(t) + t - 2
        need(kmax < 3*m, "At most three classes")
        if kmax < m:
            continue
        if r > 32:
            larger.append(t)
        need(m + tri(t-2) + 2 - 2*t + floor_ap > omega, "Single exceptional generator")
        need(3*tri(t-2) - tri(t) + 4 - 2*t + floor_ap > omega, "Two exceptions")
        h = radius(t, omega - floor_ap - m)
        divisor_cap = 1 + kmax // (vmin - 1)
        need(divisor_cap <= 2 and m + 1 > divisor_cap, "Reverse residue bound")
        need(divisor_cap*(h + 1) <= m + 1, "No gap on a single class")
        need(h < m and vmin - 2*h - 2 >= 3, "Filled parity fibres")
        if kmax >= 2*m:
            triples.append(r)
            ht = radius(t, omega - floor_ap - 2*m)
            need(divisor_cap == 1 and vmin - 2*ht - 2 >= 3, "Three-class unit and joins")
            need(-9-2*imbalance+2*ht+(16 if r <= 14 else 0) < 0, "Three-class inner peeling")
            need(floor_ap+f(t)+2*m+136-3*ht > omega, "Three-class contradiction")
        if r > 32:
            need(omega-floor_ap-m < tri(t-2)-2, "Non-progression predecessor")
            need(-9-2*imbalance+2*h-2*f(t-1) < 0, "Larger progression inner peeling")
            need(4*h < 154 and m+imbalance > 423+4*h, "Larger progression mass contradiction")
            continue
        row = ap_table[r]
        w = row["Wmax"] + 2
        def mass(odd_count):
            evens = t - odd_count
            return m + 1 + evens*(evens+1) + odd_count*w + odd_count*(odd_count-1) - w - tri(t)
        need(min(mass(n) for n in range(2,t+1)) > omega-floor_ap+2*t-2, "Odd generator bound")
        z = row["Wmax"]-1
        pred = f(t-1) if omega-floor_ap-m < tri(t-2)-2 else 0
        need(-9-2*imbalance+2*min(z,h)-2*pred+(16 if r<=14 else 0) < 0, "Parity inner peeling")
        need(2*m+tri(t)-2*z > t+655+4*z-imbalance, "Parity central interval propagates")
        need(z <= 20 and 4*z < 154, "All-active exclusion")
        need(omega-floor_ap-f(t)-m-136+3*z < 219, "At most two empty units")
        need(423+z-imbalance-m-f(t) <= 110 and 350+z-imbalance-m-f(t) <= 40, "Parity small slack")
    need(larger == [31,30] and triples == list(range(10,23)), "Oriented rank inventory")
    for j in (1, 2):
        need(next(partial_patterns(j), None) is None, "Low-slack catalogue has no partially integral pattern")
    for a in range(9,33):
        b = 64-a
        need((32-a)**2+tri(a) >= 352, "Mass of a nonprimitive side")
        need(tri(b)+2*(tri(a)-1) > 654, "Two progression steps")
    return {"progression_ranks_checked": 47, "three_class_ranks": triples,
            "larger_progression_exceptional_ranks": larger, "endpoint_schedules_used": len(checked_schedules)}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
