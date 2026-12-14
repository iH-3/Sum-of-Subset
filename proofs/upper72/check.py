"""Eliminate all six size-73 branches. Every certificate uses integer arithmetic."""
from collections import Counter
from copy import deepcopy
from itertools import combinations_with_replacement, product
from pathlib import Path
import gzip
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from finish72 import LIMITS, finish

spec = importlib.util.spec_from_file_location('previous73', HERE.parent/'size73/check.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
from ends import require, verify_sum
from cuts import prove

KEYS = ('M', 'N', 'B', 'A', 'R')
LARGE = {12: (32, 36, 40, 47, 62, 77, 92, 107), 13: (32, 36, 40, 47, 70),
         14: (32, 36, 40, 47, 70)}


def inherit():
    leaves = []
    previous.verify(leaves)
    require(sorted((w.p, r) for w, r, cap in leaves) ==
            list(product((12, 13, 14), (27, 28))), 'parent inventory')
    return sorted(leaves, key=lambda leaf: (leaf[0].p, leaf[1]))


def initialize(w):
    """Coordinates and fixed labels shared by both target directions."""
    for v, o in w.both:
        v.kap = o.L-2*o.c
        v.uend = v.S-v.lam
        v.fixed = [v.L-o.L]
        v.fixed.extend(x+y for x, y in combinations_with_replacement(v.outer[:3], 2))
        v.fixed.extend(x-y for x in v.outer[:3] for y in o.outer[:3])


def prerequisites(w):
    for v, o in w.both:
        top = v.kap+o.h-o.R-1
        yield v.c+1-v.kap
        yield top-2*o.L+4*o.c+1
        yield top-v.L+o.c+1
        yield top-v.kap-v.a+1


def window(v, o, end, *, general=False):
    """Cover x with 2L_v+x, or with 2L_o-x in the opposite direction."""
    points = v.fixed.copy()
    centers = [v.a, v.b, v.c]
    if end == 'U':
        if general:
            points.extend(x+y+z-v.L for x, y, z in combinations_with_replacement(v.outer[:3], 3))
        return centers, v.uend, points
    require(type(end) is str and len(end) == 2 and end[0] in '34' and end[1] in KEYS,
            'window')
    y = getattr(o, end[1])
    tail = [getattr(o, k) for k in KEYS[:KEYS.index(end[1])]]
    hi = v.kap-y-1
    if end[0] == '4':
        centers.append(v.kap)
        hi += o.h
    digits = [o.c, o.b, o.a]+tail
    for i, j, k in combinations_with_replacement(range(len(digits)), 3):
        if end[0] == '4' and j == 0 and k >= 3:
            continue  # c_o+c_o plus a point of D_o already gives the fourth translate.
        points.append(o.L-digits[i]-digits[j]-digits[k])
    if general and end[0] == '4':
        points.extend(v.kap+x for x in v.outer)
    return centers, hi, points


def cut(w, h, end, i, j, left, right, *, general=False):
    require(type(h) is int and h in (0, 1), 'direction')
    v, o = w.both[h]
    centers, hi, points = window(v, o, end, general=general)
    n = len(centers)
    require(type(i) is type(j) is int and 0 <= i <= j <= n, 'split')
    require(left in (*KEYS, 'C') and right in (*KEYS, 'C') and (i or left != 'C'),
            'cut depth')
    if i == 0:
        lo = v.M+getattr(v, left)
        tail = [getattr(v, k) for k in KEYS[:KEYS.index(left)]]
    else:
        lo = centers[i-1]+(0 if left == 'C' else getattr(v, left))
        tail = [v.M, v.N, v.B, v.A]
    points.extend(x+y for x, y in combinations_with_replacement(tail, 2))

    guards = []
    if j < n:
        last = centers[j]-(0 if right == 'C' else getattr(o, right))-1
        guards.append(last-hi)
        hi = last
    cost = 0
    for k, z in enumerate(centers):
        if k < i:
            if left == 'C' and k == i-1:
                cost += v.r+4
                guards.append((v.M if k == 0 else centers[k-1])+v.R-z)
            else:
                points.extend(z+x for x in (v.M, v.N, v.B, v.A))
        elif k < j:
            cost += 56 if general else 57
            points.extend(z+x for x in (v.M, v.N, v.B, v.A, -o.M, -o.N, -o.B, -o.A))
        elif right == 'C' and k == j:
            cost += o.r+4
            if j+1 < n:
                guards.append(o.R+z-centers[j+1])
        else:
            points.extend(z-x for x in (o.M, o.N, o.B, o.A))
    return hi-lo-cost-(w.holes if general else 0), guards, [(x-lo, hi+1-x) for x in points]


def apply(w, entry):
    args, guards, excluded = entry
    demand, goals, offsets = cut(w, *args)
    previous.guards(w, goals, guards)
    last = -1
    for k, side, proof in excluded:
        require(type(k) is int and last < k < len(offsets), 'label index')
        require(type(side) is int and side in (0, 1), 'endpoint')
        prove(w, offsets[k][side], proof)
        last = k
    w.le(demand, len(offsets)-len(excluded))


def boxes(w):
    for v, o in w.both:
        params = (v.S, v.a, v.b, v.c, v.g, v.h, v.lam, v.uend-v.c)
        for q, (lo, hi) in zip(params, LIMITS, strict=True):
            yield lo-q
            yield q-hi


def branches(p):
    return list(product(range(2 if p == 13 else 1), LARGE[p]))


def restrict(w, h, group):
    v, o = w.both[h]
    w.le(o.M+h, v.M)
    if group == 32:
        w.le(v.M, 35)
        return
    w.le(group, v.M)
    starts = LARGE[w.p]
    index = starts.index(group)
    if index+1 < len(starts):
        w.le(v.M, starts[index+1]-1)
    elif w.p == 12:
        w.le(v.M, 121)


def read(p, r):
    with gzip.open(HERE/f'p{p}r{r}.json.gz', 'rt', encoding='ascii') as f:
        return json.load(f)


def verify(w, rank, data):
    p, r, guards, shared, proof, upper, children = data
    require((p, r) == (w.p, rank), 'profile')
    initialize(w)
    previous.guards(w, prerequisites(w), guards)
    counts = Counter()

    def replay(model, steps):
        for step in steps:
            apply(model, step)
            counts[step[0][1][0]] += 1

    replay(w, shared)
    if r == 27:
        require(not children and upper is None, 'rank 27')
        verify_sum(w.rows, proof, opposite=False)
    else:
        require(r == 28 and proof is None, 'rank 28')
        if p == 12:
            previous.guards(w, [v.M-121 for v, o in w.both], upper)
        else:
            require(upper is None, 'unused bound')
        require([(x[0], x[1]) for x in children] == branches(p), 'branch inventory')
        for h, group, steps, final in children:
            child = deepcopy(w)
            restrict(child, h, group)
            replay(child, steps)
            if group == 32:
                previous.guards(child, boxes(child), final)
                counts['boxes'] += 1
            else:
                verify_sum(child.rows, final, opposite=False)
    return [p, r, len(shared), len(children), *(counts[k] for k in ('U', '3', '4', 'boxes'))]


if __name__ == '__main__':
    print('P r shared branches forward three four boxes')
    for w, r, _ in inherit():
        print(*verify(w, r, read(w.p, r)))
    print('PASS_SIZE73_BOXES')
    finish()
    print('PASS_UPPER72_STEP')
