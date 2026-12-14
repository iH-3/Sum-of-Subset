"""Close the three profiles left by upper74. Only integer arithmetic is used."""
from collections import Counter
from copy import deepcopy
from itertools import combinations_with_replacement as multisets
from pathlib import Path
import gzip
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'upper74'
sys.path.insert(0, str(PARENT))
spec = importlib.util.spec_from_file_location('check74', PARENT / 'check.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
from ends import ordered, require, verify_sum

RANKS = {12: ('<=27', '=28'), 13: ('<=27', '=28', '=29', '>=30'), 14: ('<=28',)}
KEYS = ('M', 'N', 'B', 'A', 'R')


def inherit():
    # Replay the complete parent profile inventory, including the window
    # and order guards. The short command relies on the written prefix lemmas.
    survivors = []
    previous.verify74(previous.read74(), survivors)
    require(sorted(w.p for w in survivors) == sorted(RANKS), 'parent inventory')
    for w in sorted(survivors, key=lambda x: x.p):
        w.le(w.tau, previous.REMAINING[w.p][-1])
        w.le(131, w.K)
        for h, (v, _) in enumerate(w.both):
            long = w.p == 14 or (w.p == 13 and h == 1)
            expected = (['a'] if long else []) + list(range(-3, 4))
            require(ordered(v) == expected, 'inherited order')
            require(v.width == (v.a if long else v.M) - v.N, 'inherited window')
        yield w


def above(v, key):
    require(key in KEYS, 'tail key')
    return [getattr(v, k) for k in KEYS[:KEYS.index(key)]]


def window(w, h, key):
    """Rebuild all fixed sources when the left endpoint changes."""
    require(type(h) is int and h in (0, 1), 'direction')
    require(key in KEYS[1:], 'width')
    v, o = w.both[h]
    width = v.width + v.N - getattr(v, key)
    if key == 'N':
        return v, o, width, [v.pool[j] for j in w.kept[h]]
    tail = above(v, key)
    digits = [v.c, v.b, v.a] + tail
    points = v.pool[:55]
    for i, j, k in multisets(range(len(digits)), 3):
        if j >= 1 and k >= 2:
            points.append(digits[i] + digits[j] + digits[k] - v.c - v.b - v.a)
    for i, state in v.state.items():
        if state == 0:
            points.extend(v.Z[i] + x for x in tail)
    return v, o, width, points


def interval(w, h, key, i, j, left, right):
    """Bound the points strictly between two cuts in a target window."""
    v, o, width, points = window(w, h, key)
    chain = ordered(v)
    require(type(i) is int and type(j) is int and 0 <= i <= j <= len(chain), 'split')
    require(0 not in chain[i:j], 'leading source in middle')
    guards = [] if key == 'N' else [width + 1 - v.d]

    def side(block, u, sign, kind):
        edge = -width if sign == 1 else -v.S - 1
        require(kind in (*KEYS, 'C'), 'cut kind')
        if not block:
            return edge, 0
        last = block[-1]
        center = sign * v.Z[last]
        if kind == 'C':
            require(type(last) is int and sign * last > 0, 'center cut')
            gap = (None, u.X, u.g, u.h)[sign * last]
            guards.append(u.R - gap)
            limit, cost = center, u.r + 4
            block = block[:-1]
        else:
            require(last != 'a' or 0 not in block, 'unshielded leading source')
            limit = center + getattr(u, kind) + (u.M if last == 0 else 0)
            cost = 0
        guards.append(edge - limit)
        tail = (u.A, u.B, u.N, u.M)
        for z in block:
            if z == 0:
                points.extend(v.lam + sign * (x + y) for x, y in multisets(tail, 2))
            else:
                points.extend(v.Z[z] + sign * x for x in tail)
        return limit, cost

    low, c = side(chain[:i], v, 1, left)
    minus_high, d = side(chain[j:][::-1], o, -1, right)
    demand = -minus_high - low - 1 - c - d - 66 * (j - i)
    return demand, guards, [(x - low, -minus_high - x) for x in points]


def exceptional(u, key):
    """Possible excesses over M+Y among pairs with both entries above Y."""
    return [x + y - u.M - getattr(u, key) for x, y in multisets(above(u, key), 2)]


def pair_bound(w, a, b):
    extra = exceptional(w.s, a) + exceptional(w.t, b)
    span = w.M + getattr(w.s, a) + getattr(w.t, b) + 1
    return w.K - span, [], [(x,) for x in extra]


def whole(w, h, key, trim=None):
    v, o, width, points = window(w, h, key)
    demand = v.S + width - 6 * 66
    guards = [width + 1 - v.d]
    if trim is None:
        return demand - w.K, guards, [(x + width, v.S + 1 - x) for x in points]
    a, b = trim
    x, y = v.M + getattr(v, a), o.M + getattr(o, b)
    # Pay for the whole closed central interval once, including any fixed
    # labels that lie there. No density assumption on D+D is needed.
    offsets = [(q + width, v.S + 1 - q, q - v.lam - x, v.lam - q - y) for q in points]
    offsets.extend((z,) for z in exceptional(v, a) + exceptional(o, b))
    return demand - x - y - 1, guards, offsets


def rule(w, args):
    tag = args[0]
    if type(tag) is int:
        return interval(w, *args)
    require(w.p == 12, 'six ordinary sources required')
    if tag == 'K':
        return pair_bound(w, *args[1:])
    if tag == 'T':
        h, key = args[1:]
        return whole(w, h, key)
    require(tag == 'W', 'rule')
    _, h, key, a, b = args
    require(a in KEYS and b in KEYS, 'central cut')
    return whole(w, h, key, (a, b))


def prove(w, q, proof):
    require(type(proof) is list, 'proof list')
    if proof:
        verify_sum(w.rows + [1 - q], proof)
    else:
        require(all(c <= 0 for c in q.values()), 'unproved sign')


def apply(w, step):
    args, prerequisites, exclusions = step
    demand, guards, offsets = rule(w, args)
    require(len(guards) == len(prerequisites), 'guard count')
    for q, proof in zip(guards, prerequisites):
        prove(w, q, proof)
    last = -1
    for k, side, proof in exclusions:
        require(type(k) is int and last < k < len(offsets), 'point index')
        z = offsets[k]
        require(type(side) is int and 0 <= side < min(len(z), 3), 'side')
        if side == 2:
            require(len(z) == 4 and len(proof) == 2, 'two central bounds')
            prove(w, z[2], proof[0])
            prove(w, z[3], proof[1])
        else:
            prove(w, z[side], proof)
        last = k
    w.le(demand, len(offsets) - len(exclusions))


def restrict(w, rank):
    r = w.s.r
    if rank in ('<=27', '<=28'):
        w.le(r, int(rank[2:]))
    elif rank == '>=30':
        w.le(30, r)
    else:
        require(rank in ('=28', '=29'), 'rank')
        w.le(r, int(rank[1:]))
        w.le(int(rank[1:]), r)


def read(p):
    return json.loads(gzip.decompress((HERE / f'case{p}.json.gz').read_bytes()))


def verify(w, data):
    shared, branches = data
    require(tuple(x[0] for x in branches) == RANKS[w.p], 'rank inventory')
    totals = Counter()

    def run(model, steps):
        for step in steps:
            apply(model, step)
            tag = step[0][0]
            totals['I' if type(tag) is int else tag] += 1
            totals['excluded'] += len(step[2])

    run(w, shared)
    leaves = []
    for rank, steps, proof in branches:
        child = deepcopy(w)
        restrict(child, rank)
        run(child, steps)
        gap = verify_sum(child.rows, proof, opposite=False)
        leaves.append((rank, len(steps), gap))
    return len(shared), totals, leaves


if __name__ == '__main__':
    for model in inherit():
        p = model.p
        shared, counts, leaves = verify(model, read(p))
        print(f'P={p} shared={shared}', *(f'{k}={counts[k]}' for k in ('I', 'K', 'T', 'W', 'excluded')))
        for rank, n, gap in leaves:
            print(f'P={p} r{rank} additional={n} constant={gap}')
    print('PASS_UPPER73_STEP')
