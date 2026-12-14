"""Exact replay of the necessary conditions at cardinality 72."""
from collections import Counter
from copy import deepcopy
from itertools import product
import importlib.util
import json
import lzma
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
spec = importlib.util.spec_from_file_location('outer72', HERE.parent/'upper72/check.py')
outer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(outer)
old = outer.previous
from prefix72 import numerical
from ends import require, verify_sum
from rows import profiles, orders
from windows72 import gap
from finish72 import missing


def read(name):
    with lzma.open(HERE/f'{name}.json.xz', 'rt', encoding='ascii') as f:
        return json.load(f)


def primary():
    inventory = list(profiles())
    require(Counter(p for p, x, y in inventory) == old.TOTALS, 'total profiles')
    stats = {p: Counter() for p in old.TOTALS}
    roots = {}
    for group in range(11, 16):
        data = read(f'profiles{group}')
        expected = [desc for desc in inventory if min(desc[0], 15) == group]
        require([row[:3] for row in data] == [[p, list(x), list(y)] for p, x, y in expected],
                'profile inventory')
        for desc, (_, _, _, actions, proof, children) in zip(expected, data):
            p, x, y = desc
            c = stats[p]
            w = old.steps(old.fresh(desc, 64), actions, c)
            if proof is not None:
                require(children is None, 'ambiguous profile')
                verify_sum(w.rows, proof, opposite=False)
                c['extra' if actions else 'direct'] += 1
                continue
            require(hasattr(w.s, 'z') and all(w.kept), 'order prerequisites')
            choices = list(orders(w))
            require([row[0] for row in children] == [[list(q) for q in pos] for pos in choices],
                    'order inventory')
            c['split'] += 1
            for pos, (_, record, final) in zip(choices, children):
                child = deepcopy(w)
                old.arrange(child, pos)
                child = old.steps(child, record, c, pos)
                c['orders'] += 1
                if final is not None:
                    verify_sum(child.rows, final, opposite=False)
                else:
                    suffix = ''.join('x' if i is None else str(i) for pair in pos for i in pair)
                    key = f'{p}_' + old.parent.name(x, y).replace('/', '_') + '_' + suffix
                    require(key not in roots, 'duplicate order')
                    roots[key] = (child, pos)
                    c['roots'] += 1
    return stats, roots


FIELDS = ('M', 'N', 'R', 'X', 'g', 'h', 'lam', 'a', 'b', 'c', 'L', 'S', 'L0')
DIRECT = (
    ((26, 26), (28, 28), (29, 29), (30, 30), (31, 31), (73, 73), (353, 353),
     (139, 140), (203, 205), (268, 269), (827, 830)),
    ((29, 29), (29, 29), (30, 30), (31, 31), (32, 32), (33, 33), (435, 436),
     (97, 98), (161, 163), (225, 226), (785, 788)),
)


def prerequisites(w):
    # The central interval may be missing up to 18 positions at either end.
    for q in old.parent.outer_goals(w):
        yield q+36
    for v, o in w.both:
        top = v.kap+o.h-o.R-1
        yield from (v.c+1-v.kap, top-2*o.L+4*o.c+1, top-v.L+o.c+1,
                    -v.uend, v.uend-v.L+o.c+1)
    for v, o in w.both:
        yield 2*v.c+v.M-v.L


def rule(w, args):
    tag, *rest = args
    if tag == 's':
        return old.rule(w, rest)
    if tag == 'g':
        return gap(w, rest)
    require(tag == 'd' and w.high_ends and w.d == 64, 'high ends unavailable')
    return outer.cut(w, *rest, general=True)


def limits(w, variables, boxes, proofs):
    goals = []
    for q, (lo, hi) in zip(variables, boxes, strict=True):
        require(type(lo) is type(hi) is int and lo <= hi, 'integer bounds')
        goals.extend((lo-q, q-hi))
    old.guards(w, goals, proofs)


def candidates():
    # r_s=26 and L0_s=R_s+T_25 force the bottom 25 points.
    # r_t=R_t=29 already forces all 29 magnitudes.
    inner = ((*range(1, 26), *range(28, 32), 73), tuple(range(1, 34)))
    for row, d in zip(DIRECT, inner):
        r = len(d)-4
        require(row[:6] == tuple((k, k) for k in (r, *d[-5:])), 'fixed inner points')
        require(row[6][1] == sum(d[:r]) or r == d[r-1], 'unique minimum')
        require(d[r-1]+r*(r-1)//2 == sum(d[:r]), 'inner mass')
    for z in product(*(range(a, b+1) for row in DIRECT for a, b in row[-4:])):
        yield inner[0]+z[:4], inner[1]+z[4:]


def direct(w, proofs, c):
    keys = ('r', 'R', 'A', 'B', 'N', 'M', 'L0', 'a', 'b', 'c', 'L')
    limits(w, (getattr(v, k) for v, o in w.both for k in keys), DIRECT[0]+DIRECT[1], proofs)
    best = None
    for s, t in candidates():
        # Check completeness by appending magnitudes to the initial {0}.
        mass = 0
        for x in sorted(s+t):
            require(1 <= x <= mass+1, 'incomplete subset sums')
            mass += x
        holes = missing(s, t)
        require(holes > 0, 'feasible set')
        c['sets'] += 1
        best = holes if best is None else min(best, holes)
    require(best is not None, 'empty box')
    c['minimum'] = best


def partition(w, key, proofs, children):
    require(key in ('r', 's', 't') and children, 'branch type')
    q = {'r': w.s.r, 's': w.s.M, 't': w.t.M}[key]
    for i, (lo, hi, _) in enumerate(children):
        require((type(lo) is int or (lo is None and i == 0)) and
                (type(hi) is int or (hi is None and i == len(children)-1)), 'endpoints')
        require(lo is None or hi is None or lo <= hi, 'empty range')
        require(i == 0 or lo == children[i-1][1]+1, 'nonconsecutive ranges')
    lo, hi = children[0][0], children[-1][1]
    goals = [] if lo is None else [lo-q]
    if hi is not None and not (key == 'r' and w.reflect and hi == 27):
        goals.append(q-hi)
    old.guards(w, goals, proofs)
    return q


def walk(w, node, c, remaining, rank=None):
    steps, (tag, *args) = node
    for step in steps:
        if len(step) == 4:
            old.conditional(w, step, rule)
            c['conditional'] += 1
        else:
            old.apply(w, step, rule)
        c[step[0][0]] += 1
    if tag == 'no':
        proof, = args
        verify_sum(w.rows, proof, opposite=False)
        c['closed'] += 1
    elif tag == 'direct':
        direct(w, *args, c)
    elif tag == 'box':
        boxes, proofs = args
        require(w.high_ends and rank in (27, 28), 'box scope')
        variables = [w.tau] + [getattr(v, k) for v, o in w.both for k in FIELDS]
        limits(w, variables, boxes, proofs)
        require(boxes[0][1] <= 49, 'mass')
        remaining.append((w, rank, boxes))
        c['open'] += 1
    else:
        require(tag == 'split', 'node')
        key, proofs, children = args
        require((key == 'r') == (rank is None), 'rank first')
        q = partition(w, key, proofs, children)
        for lo, hi, child in children:
            u = deepcopy(w)
            if key == 'r':
                require(hi is not None and (lo is None or lo == hi), 'rank interval')
                u.le(q, hi)
                if lo is not None:
                    u.le(lo, q)
                c['ranks'] += 1
            else:
                if lo is not None:
                    u.le(lo, q)
                if hi is not None:
                    u.le(q, hi)
                c['subcases'] += 1
            walk(u, child, c, remaining, lo if key == 'r' else rank)


def verify(stats, roots):
    print('P total direct extra split orders cuts roots')
    for p, c in stats.items():
        print(p, old.TOTALS[p], *(c[k] for k in ('direct', 'extra', 'split', 'orders', 'cuts', 'roots')))
    remaining = []
    print('order ranks subcases s g d conditional closed sets minimum open')
    for name, (w, pos) in sorted(roots.items()):
        proofs, tree = read(name)
        require(w.p <= 14 and all(w.kept), 'window scope')
        w.reflect = w.pattern[1] == w.pattern[2] and pos[0] == pos[1]
        w.high_ends = proofs is not None
        if w.high_ends:
            require(w.p in old.PATTERNS and old.parent.name(*w.pattern[1:]) == old.PATTERNS[w.p],
                    'high end profile')
            for (v, o), (beta, alpha) in zip(w.both, pos):
                require(beta is None and alpha in (None, 0), 'high end order')
            outer.initialize(w)
            old.guards(w, prerequisites(w), proofs)
        c = Counter()
        walk(w, tree, c, remaining)
        print(name, *(c[k] for k in ('ranks', 'subcases', 's', 'g', 'd', 'conditional',
                                      'closed', 'sets', 'minimum', 'open')))
    require(sorted((w.p, r) for w, r, _ in remaining) == [(12, 27), (13, 27), (13, 28), (14, 27)],
            'remaining cases')
    print('Side bounds:', *FIELDS)
    for w, r, boxes in sorted(remaining, key=lambda t: (t[0].p, t[1])):
        p = w.p
        print(f'OPEN P={p} r={r},{55-r} tau<={boxes[0][1]} full_interval=required')
        for i, side in enumerate('st'):
            start = 1+i*len(FIELDS)
            print(side, *(f'{a}..{b}' for a, b in boxes[start:start+len(FIELDS)]))
    print('PASS_SIZE72_REDUCTION')
    return remaining


if __name__ == '__main__':
    numerical()
    verify(*primary())
