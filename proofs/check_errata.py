"""Supplementary checks for df85115. Read the immutable baseline."""
import gzip
import json
from pathlib import Path
from itertools import combinations_with_replacement

def check(ok, label):
    if not ok:
        raise ValueError(label)

def tri(r):
    return r*(r+1)//2

for d, base, budget, constant in [(75,1123,624,-209),(74,1090,635,-169),(73,1057,646,-129)]:
    check(4*d-10+budget-base == constant, "outer constant")

# At rank eight the small support may have negative defect.
cap = 646-(32-8)**2 - (-8) - (56-5)
check(cap == 27 and cap < tri(8) and cap < tri(8)+8-4, "rank eight")
path = Path(__file__).resolve().parents[1]/"baseline/data/upper80_rank_gap.json.gz"
with gzip.open(path) as stream:
    p = json.load(stream)["rank_five_relaxation_point"]
check(p["rank_k"] == 5 and p["rank_I"] == 25, "point")
D = {0}
for side, sign in [("s",1),("t",-1)]:
    r = 32-sign*p["rank_k"]
    R = p["R"+side]
    check(R-r == p["x"+side] == p["t"+side], "core rigidity")
    offsets = [p[x+side] for x in "abce"]
    values = list(range(1,r))+[R]+[R+x for x in offsets]
    check(sum(values)==p["S"+side] and max(values)==p["M"+side], "source")
    D.update(sign*x for x in values)
    B = {x+y for x,y in combinations_with_replacement(offsets,2) if x+y>offsets[-1]}
    check(len(B)==4 and p["B"+side]==5, "fringe mismatch")
sums = {x+y for x in D for y in D}
check(len(D)==73 and len(sums)==306 and p["K"]==326, "K mismatch")
u,v = (p["R"+s]+p["b"+s] for s in "st")
bound = p["Mt"]+3*v+4*u+13
check(len(sums)<=bound==318<p["K"], "interval capacity")
print("rank8 cap",cap,"K actual",len(sums),"upper",bound,"model",p["K"])
print("Only the archived point is rejected here. No rank or root closure.")
