"""Integer replay of the size-76 exclusion and the partial size-75 classification."""
import json
from copy import deepcopy
from itertools import product
from collections import Counter

from models import HERE, Model, profiles, code, require, verify_sum
from arith import dense_odd, first_pass, second_pass, spacing


TOTALS = {12: 134, 13: 50, 14: 162, 15: 77, 16: 34, 17: 11, 18: 2}
OPEN = {68: [], 67: [(13, '3300/3301'), (14, '3301/3301')]}


def read(d):
    return json.loads((HERE / f'size{d+8}.json').read_bytes())


def name(x, y):
    return '/'.join(''.join(map(str, code(z))) for z in (x, y))


def guards(w, goals, proofs):
    goals = list(goals)
    require(len(goals) == len(proofs), 'guard count')
    for q, proof in zip(goals, proofs):
        verify_sum(w.rows+[1-q], proof)


def batch(w, v, entries):
    # The current batch always starts with the original pool.
    live = set(range(len(v.pool)))
    prev = -1
    for i, side, proof in entries:
        require(type(i) is int and prev < i < len(v.pool), 'slot index')
        require(type(side) is int and side in (0, 1), 'direction')
        x = v.pool[i]
        verify_sum(w.rows+[x-v.S if side else 1-x-v.width], proof)
        live.remove(i)
        prev = i
    w.le(v.k, len(live))
    return live


def matching(w, live, data):
    need, pairs = data
    demand = w.s.k+w.t.k
    per_side, required = (30, 56) if w.d == 68 else (24, 48)
    verify_sum(w.rows+[demand-(required-1)], need)
    used = set()
    for left, i, right, j, proof in pairs:
        for a, b in ((left, i), (right, j)):
            require(type(a) is int and a in (0, 1) and type(b) is int and b in live[a],
                    'inactive endpoint')
            require((a, b) not in used, 'duplicate endpoint')
            used.add((a, b))
        u, v = (w.s, w.t)[left], (w.s, w.t)[right]
        x, y = u.pool[i], v.pool[j]
        assume = [1-u.width-x, x-u.S, 1-v.width-y, y-v.S]
        verify_sum(w.rows+assume, proof, opposite=False)
        require(proof[-1][0] >= len(w.rows), 'pair assumptions')
    cap = sum(map(len, live))-len(pairs)
    require(list(map(len, live)) == [per_side]*2 and cap < required, 'matching totals')
    w.le(demand, cap)


def split(w, entries, stat):
    # Each child starts from the same parent, never from a sibling.
    choices = [range(len(w.chain(v))+1) for v, o in w.both]
    require([(i, j) for i, j, _, _ in entries] == list(product(*choices)), 'split inventory')
    for i, j, actions, end in entries:
        require(type(i) is int and type(j) is int, 'position')
        child = deepcopy(w)
        child.insert_alpha(child.s, i)
        child.insert_alpha(child.t, j)
        for a, data in actions:
            require(type(a) is int and a in (0, 1), 'child side')
            batch(child, (child.s, child.t)[a], data)
            stat['slots'] += len(data)
        verify_sum(child.rows, end, opposite=False)
        stat['leaves'] += 1


def replay(w, sol):
    start, steps, end = sol
    stat = Counter()
    if start == []:
        require(steps == [], 'missing windows')
        stat['direct'] += 1
    else:
        widths, proofs = start
        guards(w, w.windows(widths), proofs)
        w.extend()
        stat['extended'] += 1
        stat['guards'] += len(proofs)
        clipped = False
        live = [set(), set()]
        for n, (action, entries) in enumerate(steps):
            if action == 'clip':
                require(not clipped, 'duplicate clip')
                guards(w, w.clip_guards(), entries)
                stat['guards'] += len(entries)
                w.clip()
                clipped = True
            elif action == 'blocks':
                require(clipped and entries == [], 'clip prerequisite')
                w.clip_blocks()
            elif action == 'split':
                require(n == len(steps)-1 and end == [], 'split scope')
                split(w, entries, stat)
                return stat
            elif action == 'pairs':
                require(n == len(steps)-1, 'matching scope')
                matching(w, live, entries)
                stat['pairs'] += len(entries[1])
            else:
                require(type(action) is int and action in (0, 1), 'side')
                live[action] = batch(w, (w.s, w.t)[action], entries)
                stat['slots'] += len(entries)
    verify_sum(w.rows, end, opposite=False)
    return stat


def verify(d, data):
    expected = list(profiles(d))
    require([r[:3] for r in data] == [[p, list(x), list(y)] for p, x, y in expected],
            'inventory')
    require(Counter(p for p, x, y in expected) == TOTALS, 'counts')
    unresolved = [(p, name(x, y)) for (p, x, y), r in zip(expected, data) if r[3] is None]
    require(unresolved == OPEN[d], 'unexpected open profile')
    counts = {p: Counter() for p in TOTALS}
    for (p, x, y), (_, _, _, sol) in zip(expected, data):
        if sol is None:
            counts[p]['open'] += 1
        else:
            # Construct the system only from the independently generated profile.
            counts[p].update(replay(Model(p, x, y, d), sol))
    require(sum(c['pairs'] for c in counts.values()) == (6 if d == 68 else 1), 'pair count')
    return [(p, *(c[k] for k in ('direct', 'extended', 'guards', 'slots', 'pairs', 'leaves', 'open')))
            for p, c in counts.items()]


BOUNDS = {(None, 0): (11, 4911), (0, 0): (22, 481319), (1, 1): (16, 47155)}


def outer_goals(w):
    mass = w.s.S+w.t.S
    for i in range(4):
        for v, o in w.both:
            yield v.outer[i]-mass-1
        mass = mass+w.s.outer[i]+w.t.outer[i]


def batches(w, actions):
    for a, entries in actions:
        require(type(a) is int and a in (0, 1), 'frontier side')
        batch(w, w.both[a][0], entries)


def frontier(data):
    """Check the two nulls without treating a surviving order as an exclusion."""
    from cores import core_count
    expected = [(p, x, y) for p, x, y in profiles(67) if (p, name(x, y)) in OPEN[67]]
    require([r[:3] for r in data] == [[p, list(x), list(y)] for p, x, y in expected],
            'frontier inventory')
    require(min(i*i//4+(59-i)*(i*i//4+2)+(58-i)**2//4-870
                for i in range(1, 59)) == 58, 'first gap')
    results = []
    for (p, x, y), row in zip(expected, data):
        _, _, _, (widths, initial), start, clip, more, mass, leaves = row
        w = Model(p, x, y, 67)
        guards(w, w.windows(widths), initial)
        w.extend()
        batches(w, start)
        guards(w, w.clip_guards(), clip)
        w.clip()
        w.clip_blocks()
        batches(w, more)
        verify_sum(w.rows+[31-w.tau], mass)
        # A gap in the core would require tau >= 58, and all eight inner tails join.
        w.le(w.holes, 0)
        choices = [range(len(w.chain(v))+1) if 'a' in v.z else [None] for v, o in w.both]
        require([(r[0], r[1]) for r in leaves] == list(product(*choices)), 'order inventory')
        for i, j, actions, end, proofs in leaves:
            u = deepcopy(w)
            for (v, o), k in zip(u.both, (i, j)):
                if k is not None:
                    require(type(k) is int, 'order')
                    u.insert_alpha(v, k)
            batches(u, actions)
            if end is not None:
                require(not proofs, 'unexpected endpoint proof')
                verify_sum(u.rows, end, opposite=False)
                continue
            require((i, j) in BOUNDS, 'unresolved order')
            cap, count = BOUNDS[i, j]
            guards(u, [u.tau-cap, *outer_goals(u)], proofs)
            require(core_count(cap) == count, 'core count')
            results.append((p, i, j, cap, count))
    require([(i, j) for p, i, j, _, _ in results] == list(BOUNDS), 'remaining orders')
    return results


if __name__ == '__main__':
    print('Dense odd nodes:', *[dense_odd(b) for b in range(11, 17)])
    for d in (68, 67):
        first_pass(d)
        second_pass(d)
        spacing(d)
        print('P direct extended guards slots pairs leaves open')
        for row in verify(d, read(d)):
            print(*row)
        if d == 68:
            print('SIZE76_EXCLUDED=470 matching=30+30-6=54 needed>=56')
        else:
            for p, desc in sorted(OPEN[d]):
                print(f'OPEN n=75 P={p} {desc}')
            print(f'SIZE75_REMAINING={len(OPEN[d])}')
    for p, i, j, cap, count in frontier(json.loads((HERE/'frontier.json').read_bytes())):
        print(f'P={p} positions=({i},{j}) tau<={cap} ordered_cores={count} full_interval=required')
    print('PASS_UPPER75_STEP')
