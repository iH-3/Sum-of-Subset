"""Replay the size-73 inventory, including all order and rank branches."""
from collections import Counter
from copy import deepcopy
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'upper74')]
from ends import parent, require, verify_sum
from rows import System, chain, locate, orders, place, profiles
from cuts import apply, prove, rule
from prefix73 import numerical
from symmetric import verify_ranges, search

TOTALS = dict(zip(range(11, 19), (269, 134, 297, 162, 77, 34, 11, 2)))
PATTERNS = {12: '3300/3300', 13: '3300/3301', 14: '3301/3301'}


def guards(w, goals, proofs):
    goals = list(goals)
    require(len(goals) == len(proofs), 'guard count')
    for q, proof in zip(goals, proofs):
        prove(w, q, proof)


def batch(w, h, entries, positive):
    require(type(h) is int and h in (0, 1), 'direction')
    v = w.both[h][0]
    width = 0 if positive else v.width
    live = set(range(55 if positive else len(v.pool)))
    last = -1
    for i, side, proof in entries:
        require(type(i) is int and last < i and i in live, 'label index')
        require(type(side) is int and side in (0, 1), 'endpoint')
        x = v.pool[i]
        prove(w, 1+v.S-x if side else x+width, proof)
        live.remove(i)
        last = i
    w.le(v.f if positive else v.k, len(live))
    if not positive:
        w.kept[h] = sorted(live)


def fresh(desc, d=65):
    w = System(*desc, d=d)
    w.refine()
    w.full = w.clipped = w.leading = False
    return w


def arrange(w, pos):
    (place if w.clipped else locate)(w, pos)
    for (v, o), (beta, alpha) in zip(w.both, pos):
        v.order = chain(v)
        if alpha is not None:
            v.order.insert(alpha, 'a')
        if beta is not None:
            v.order.insert(beta, 'b')


def extend(w, widths, proofs, pos, renew):
    require(len(widths) == 2 and all(type(k) is int and k in (0, 1) for k in widths),
            'width choices')
    require(w.p <= 14 or w.full, 'border')
    require(w.p <= 12 or w.leading or all(-1 in v.y for v, o in w.both), 'leading source')
    # Renewal carries only conditions on the original set. No old allocation
    # variable or old capacity bound is used in the new window.
    if renew:
        require(pos is not None and w.p == 13 and all(-1 in v.y for v, o in w.both),
                'renewal scope')
        new = fresh(w.pattern, w.d)
    else:
        require(not hasattr(w.s, 'z') and pos is None, 'duplicate window')
        new = w
    guards(w, new.windows(widths), proofs)
    new.extend()
    if renew:
        arrange(new, pos)
    return new


def steps(w, data, stats, pos=None):
    for tag, *args in data:
        if tag in ('P', 'B'):
            require(tag == 'P' or hasattr(w.s, 'z'), 'window required')
            batch(w, *args, positive=tag == 'P')
        elif tag == 'lead':
            guards(w, (1-v.y[0] for v, o in w.both), *args)
            w.leading = True
        elif tag == 'F':
            guards(w, [w.tau-(w.d-10)], *args)
            w.le(w.holes, 0)
            w.full = True
        elif tag in ('W', 'swap'):
            w = extend(w, *args, pos, tag == 'swap')
        elif tag == 'C':
            require(hasattr(w.s, 'z') and not w.clipped, 'clipping scope')
            guards(w, w.clip_guards(), *args)
            w.clip()
            w.clip_blocks()
            w.clipped = True
            if pos is not None:
                place(w, pos)
        else:
            require(tag == 'I' and pos is not None and w.p <= 14 and all(w.kept), 'cut scope')
            apply(w, *args)
            stats['cuts'] += 1
    return w


def conditional(w, step, make_rule=rule):
    args, prerequisites, exclusions, a = step
    demand, goals, points = make_rule(w, args)
    guards(w, goals, prerequisites)
    require(type(a) is int and 1 <= a and len(points)-len(exclusions) < a, 'demand threshold')
    last = -1
    for k, proof in exclusions:
        require(type(k) is int and last < k < len(points), 'candidate index')
        offsets = points[k]
        require(len(offsets) in (1, 2), 'simple candidate')
        if proof:
            verify_sum(w.rows + [a-demand] + [1-q for q in offsets], proof, opposite=False)
        else:
            require(any(all(c <= 0 for c in q.values()) for q in offsets), 'unproved sign')
        last = k
    w.le(demand, a-1)


def middle(w, rank):
    """Bounds for recovering the inner two-fold sumset from the two high ends."""
    proofs = json.loads((HERE/'middle.json').read_bytes())[f'{w.p}/{rank}']
    goals = []
    for v, o in w.both:
        u = v.S-v.lam
        goals.extend([v.g+2*v.h-v.lam+1, u-v.L+o.c+1, v.c+7-u, v.c-o.L+1])
    guards(w, goals, proofs)


def ranks(w, data, stats, remaining, survivors=None):
    require(w.p in PATTERNS and parent.name(*w.pattern[1:]) == PATTERNS[w.p], 'rank profile')
    for h, (v, o) in enumerate(w.both):
        extra = w.p == 14 or (h == 1 and w.p == 13)
        require(v.order == (['a'] if extra else [])+list(range(-3, 4)), 'rank order')
        require(v.width == (v.a if extra else v.M)-v.N, 'rank width')
    upper, branches = data
    last = 30 if w.p == 13 else 28
    if w.p == 13:
        prove(w, w.s.r-last, upper)
    else:
        require(upper is None, 'reflection')
    require([row[0] for row in branches] == list(range(25, last+1)), 'rank inventory')
    for r, cuts, extra, proof, goal in branches:
        child = deepcopy(w)
        child.le(child.s.r, r)
        if r != 25:
            child.le(r, child.s.r)
        for entry in cuts:
            apply(child, entry)
        for entry in extra:
            conditional(child, entry)
        stats['cuts'] += len(cuts)
        stats['conditional'] += len(extra)
        stats['ranks'] += 1
        if proof is not None:
            require(goal is None, 'ambiguous rank')
            verify_sum(child.rows, proof, opposite=False)
        else:
            cap, proofs = goal
            require(r in (27, 28) and type(cap) is int and 0 <= cap <= 23, 'mass goal')
            guards(child, [child.tau-cap, *parent.outer_goals(child)], proofs)
            middle(child, r)
            if r == 28 and w.p in (12, 14):
                verify_ranges(deepcopy(child), cap)
            if survivors is not None:
                survivors.append((child, r, cap))
            remaining.append((w.p, r, cap))
            stats['open'] += 1


def verify_case(desc, actions, proof, children, stats, remaining, survivors=None):
    w = steps(fresh(desc), actions, stats)
    if proof is not None:
        require(children is None, 'ambiguous profile')
        verify_sum(w.rows, proof, opposite=False)
        stats['extra' if actions else 'direct'] += 1
        return
    require(hasattr(w.s, 'z') and all(w.kept), 'order prerequisites')
    choices = list(orders(w))
    require([row[0] for row in children] == [[list(p) for p in pos] for pos in choices],
            'order inventory')
    stats['split'] += 1
    for pos, (_, record, final, data) in zip(choices, children):
        child = deepcopy(w)
        arrange(child, pos)
        child = steps(child, record, stats, pos)
        stats['orders'] += 1
        if final is not None:
            require(data is None, 'ambiguous order')
            verify_sum(child.rows, final, opposite=False)
        else:
            ranks(child, data, stats, remaining, survivors)


def read(group):
    with gzip.open(HERE/f'cases{group}.json.gz', 'rt', encoding='ascii') as f:
        return json.load(f)


def verify(survivors=None):
    inventory = list(profiles())
    require(Counter(p for p, x, y in inventory) == TOTALS, 'total profiles')
    stats = {p: Counter() for p in TOTALS}
    remaining = []
    for group in range(11, 16):
        data = read(group)
        expected = [desc for desc in inventory if min(desc[0], 15) == group]
        require([row[:3] for row in data] == [[p, list(x), list(y)] for p, x, y in expected],
                'profile inventory')
        for desc, row in zip(expected, data):
            verify_case(desc, *row[3:], stats[desc[0]], remaining, survivors)
    require(sorted((p, r) for p, r, _ in remaining) ==
            [(p, r) for p in PATTERNS for r in (27, 28)], 'remaining inventory')
    return stats, sorted(remaining)


if __name__ == '__main__':
    numerical()
    totals, leaves = verify()
    print('P total direct extra split orders cuts conditional ranks open')
    for p, c in totals.items():
        print(p, TOTALS[p], *(c[k] for k in ('direct', 'extra', 'split', 'orders', 'cuts',
                                            'conditional', 'ranks', 'open')))
    for p, r, cap in leaves:
        print(f'OPEN P={p} {PATTERNS[p]} r={r} tau<={cap} full_interval=required')
    print('PASS_SIZE73_REDUCTION')
    for p in (12, 14):
        counts = search(p)
        print(f"SIGNED P={p} inner triples intervals direct", *counts)
    print("PASS_SYMMETRIC71")
