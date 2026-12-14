"""Count assignments beyond a cut. Use exactly the three cases left at size 75."""
from itertools import combinations_with_replacement
from pathlib import Path
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'upper75'
sys.path.insert(0, str(PARENT))
spec = importlib.util.spec_from_file_location('check75', PARENT/'check.py')
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
from models import Model, require, verify_sum


def apply_batches(w, actions):
    for h, banned in actions:
        require(type(h) is int and h in (0, 1), 'direction')
        live = parent.batch(w, w.both[h][0], banned)
        w.kept[h] = sorted(live)


def inherit(data):
    # Verify all earlier guards, all cuts and all 72 order branches first.
    parent.frontier(data)
    for p, x, y, (widths, _), start, _, more, _, leaves in data:
        for i, j, actions, end, _ in leaves:
            if end is not None:
                continue
            w = Model(p, x, y, 67)
            w.kept = [None, None]
            list(w.windows(widths))
            w.extend()
            apply_batches(w, start)
            w.clip()
            w.clip_blocks()
            apply_batches(w, more)
            w.le(w.holes, 0)
            for (v, o), k in zip(w.both, (i, j)):
                if k is not None:
                    w.insert_alpha(v, k)
                v.pos = k
            apply_batches(w, actions)
            yield (p, i, j), w


def ordered(v):
    chain = sorted(i for i in v.z if type(i) is int)
    require('b' not in v.z and ('a' in v.z) == (v.pos is not None), 'chain')
    if v.pos is not None:
        require(type(v.pos) is int and 0 <= v.pos <= len(chain), 'alpha')
        chain.insert(v.pos, 'a')
    return chain


def threshold(w, h, sign, i, key):
    """Return the excess to cover and the individual offsets beyond the threshold."""
    require(type(h) is int and h in (0, 1) and type(sign) is int and sign in (-1, 1), 'direction')
    v, o = w.both[h]
    u = v if sign == 1 else o
    chain = ordered(v)[::sign]
    require((type(i) is int or i == 'a') and i in chain, 'endpoint')
    require(key in ('R', 'A', 'B', 'N', 'M'), 'depth')
    # If alpha is the final endpoint of a block containing the leading term,
    # the latter could protrude. Require the endpoint to be a native center.
    pos = chain.index(i)
    before = chain[:pos+1]
    require(i != 'a' or 0 not in before, 'unshielded leading term')
    t = sign*v.Z[i]+getattr(u, key)+(u.M if i == 0 else 0)
    demand = (v.S if sign == 1 else v.width-1)-t
    excess = demand-sum(v.z[j] for j in chain[pos+1:])
    points = [sign*v.pool[r] for r in w.kept[h]]
    tail = (u.A, u.B, u.N, u.M)
    for j in before:
        if j == 0:
            points.extend(sign*v.lam+a+b for a, b in combinations_with_replacement(tail, 2))
        else:
            points.extend(sign*v.Z[j]+x for x in tail)
    return excess, [x-t for x in points]


def add_cut(w, entry):
    h, sign, i, key, excluded = entry
    excess, offsets = threshold(w, h, sign, i, key)
    prev = -1
    for j, proof in excluded:
        require(type(j) is int and prev < j < len(offsets), 'point index')
        if proof:
            verify_sum(w.rows+[1-offsets[j]], proof)
        else:
            require(all(a <= 0 for a in offsets[j].values()), 'unproved sign')
        prev = j
    cap = len(offsets)-len(excluded)
    w.le(excess, cap)
    return cap


def alpha_prefix(w):
    # In position 1 alpha is between -3 and -2. These two prefixes
    # also include the leading term and end at a positive native center.
    for v, o in w.both:
        require(v.pos == 1, 'prefix position')
        chain = ordered(v)
        for i, x, depth in ((2, v.N, 1), (1, v.B, 2)):
            part = chain[:chain.index(i)+1]
            cap = depth*len(part)+depth*(depth-1)//2
            w.le(sum(v.z[j] for j in part), v.Z[i]+x+v.width+cap)


def verify(data, certs):
    cases = list(inherit(data))
    require([r[:3] for r in certs] == [list(desc) for desc, _ in cases], 'size 75 inventory')
    for (desc, w), (_, _, _, steps, proof) in zip(cases, certs):
        if desc == (14, 1, 1):
            alpha_prefix(w)
        caps = [add_cut(w, r) for r in steps]
        gap = verify_sum(w.rows, proof, opposite=False)
        yield (*desc, caps, sum(len(r[-1]) for r in steps), gap)


def read():
    return json.loads((PARENT/'frontier.json').read_bytes())


if __name__ == '__main__':
    for r in verify(read(), json.loads((HERE/'size75.json').read_bytes())):
        print(r)
    print('PASS_UPPER74_STEP')
