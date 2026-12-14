"""Replay the size 75 exclusion, then the incomplete size 74 classification."""
from collections import Counter
from copy import deepcopy
import json

import ends
from ends import HERE, parent, verify_sum, require
from cases import System, place, profiles, orders
from numbers74 import numerical
from cores74 import count

TOTALS = {11: 269, 12: 134, 13: 273, 14: 162, 15: 77, 16: 34, 17: 11, 18: 2}
REMAINING = {
    12: ('3300/3300', ((None, None), (None, None)), 17, 17),
    13: ('3300/3301', ((None, None), (None, 0)), 29, 17),
    14: ('3301/3301', ((None, 0), (None, 0)), 49, 23)
}


def read(name):
    return json.loads((HERE/name).read_bytes())


def read74():
    data = []
    for group in range(11, 16):
        section = read(f'cases{group}.json')
        require(all(min(15, r[0]) == group for r in section), 'shard')
        data.extend(section)
    return sorted(data, key=lambda r: (r[1], r[2]))


def verify75(data):
    for p, i, j, caps, excluded, gap in ends.verify(ends.read(), data):
        print(f'n=75 P={p} positions=({i},{j}) caps={caps} points={excluded} constant={gap}')
    print('PASS_UPPER74_STEP')


def guard_order(w, code, positions, record):
    require(w.p in REMAINING, 'unresolved P')
    expected, order, before, cap = REMAINING[w.p]
    require(code == expected and positions == order, 'unexpected survivor')
    bound, proofs = record
    require(type(bound) is int and bound == before, 'mass threshold')
    parent.guards(w, [w.tau-bound, *parent.outer_goals(w)], proofs)
    for (v, o), (beta, alpha) in zip(w.both, positions):
        v.pos = alpha
    if w.p == 12:
        return 0
    cuts, new, proof = read(f'ends{w.p}.json')
    require(type(new) is int and new == cap, 'final mass threshold')
    for cut in cuts:
        ends.add_cut(w, cut)
    verify_sum(w.rows+[1+new-w.tau], proof)
    return len(cuts)


def verify_orders(w, code, children, stats, survivors=None):
    expected = list(orders(w))
    require([row[0] for row in children] == [[list(pair) for pair in ij] for ij in expected],
            'position inventory')
    stats['split'] += 1
    for positions, (_, steps, proof, survivor) in zip(expected, children):
        child = deepcopy(w)
        place(child, positions)
        ends.apply_batches(child, steps)
        stats['orders'] += 1
        if proof is not None:
            require(survivor is None, 'ambiguous leaf')
            verify_sum(child.rows, proof, opposite=False)
        else:
            require(survivor is not None, 'missing leaf proof')
            stats['cuts'] += guard_order(child, code, positions, survivor)
            if survivors is not None:
                survivors.append(child)
            stats['open'] += 1


def verify_case(desc, steps, proof, stats, survivors=None):
    w = System(*desc)
    w.kept = [None, None]
    refined = full = extended = clipped = False
    for n, (action, record) in enumerate(steps):
        if action == 'refine':
            require(not refined and record == [], 'duplicate refinement')
            w.refine()
            refined = True
        elif action == 'full':
            require(not full, 'duplicate interval')
            verify_sum(w.rows+[57-w.tau], record)
            w.le(w.holes, 0)
            full = True
        elif action in ('windows', 'renew'):
            require(w.p != 15 or full, 'full support prerequisite')
            widths, guards = record
            if action == 'renew':
                # The old counts may establish new guards but not constrain
                # the new assignments. Discard all old assignment deductions.
                require(extended and refined and not full and w.p == 13, 'renewal')
                fresh = System(*desc)
                fresh.refine()
                parent.guards(w, fresh.windows(widths), guards)
                w = fresh
                w.kept = [None, None]
                clipped = False
            else:
                require(not extended, 'duplicate windows')
                parent.guards(w, w.windows(widths), guards)
            w.extend()
            extended = True
        elif action == 'clip':
            require(extended and not clipped, 'clip scope')
            parent.guards(w, w.clip_guards(), record)
            w.clip()
            w.clip_blocks()
            clipped = True
        elif action == 'orders':
            require(extended and clipped and full and all(x is not None for x in w.kept),
                    'order prerequisites')
            require(n == len(steps)-1 and proof == [], 'split ending')
            verify_orders(w, parent.name(*desc[1:]), record, stats, survivors)
            return
        else:
            require(extended, 'batch scope')
            ends.apply_batches(w, [(action, record)])
    verify_sum(w.rows, proof, opposite=False)
    stats['extra' if steps else 'direct'] += 1


def verify74(data, survivors=None):
    inventory = list(profiles())
    require([r[:3] for r in data] == [[p, list(x), list(y)] for p, x, y in inventory],
            'size 74 inventory')
    require(Counter(p for p, x, y in inventory) == TOTALS, 'totals')
    stats = {p: Counter() for p in TOTALS}
    for desc, (_, _, _, steps, proof) in zip(inventory, data):
        verify_case(desc, steps, proof, stats[desc[0]], survivors)
    for p, row in stats.items():
        require(row['open'] == int(p in REMAINING), 'remaining positions')
    return [(p, TOTALS[p], *(c[k] for k in ('direct', 'extra', 'split', 'orders', 'open')))
            for p, c in stats.items()]


if __name__ == '__main__':
    verify75(read('size75.json'))
    numerical()
    print('P total direct extra split orders open')
    for row in verify74(read74()):
        print(*row)
    for p, (code, _, before, cap) in REMAINING.items():
        print(f'OPEN n=74 P={p} {code} tau<={cap} ordered_cores={count(cap)} full_interval=required')
    print('PASS_SIZE74_REDUCTION')
