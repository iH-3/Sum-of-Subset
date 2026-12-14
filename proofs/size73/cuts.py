"""Two cuts, whole windows and exceptional pairs. All endpoints are integral."""
from itertools import combinations_with_replacement as multisets
from ends import require, verify_sum

KEYS = ('M', 'N', 'B', 'A', 'R')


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
    chain = v.order
    require(type(i) is int and type(j) is int and 0 <= i <= j <= len(chain), 'split')
    require(0 not in chain[i:j], 'leading source in middle')
    guards = [] if key == 'N' else [width + 1 - v.d, width - o.S + w.border]

    def side(block, u, sign, kind):
        edge = -width if sign == 1 else -v.S - 1
        require(kind in (*KEYS, 'C'), 'cut kind')
        if not block:
            return edge, 0
        last = block[-1]
        center = sign * v.Z[last]
        if kind == 'C':
            require(type(last) is int and sign * last > 0, 'center cut')
            for z in block[:-1]:
                guards.append(sign * v.Z[z] + u.R + (u.M if z == 0 else 0) - center)
            limit, cost = center, u.r + 4
            block = block[:-1]
        else:
            require(type(last) is int or 0 not in block, 'unshielded leading source')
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
    demand = -minus_high - low - 1 - c - d - v.w
    demand -= sum(v.z[k] for k in chain[i:j]) if key == 'N' else w.d * (j - i)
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
    demand = v.S + width - (len(v.z) - 1) * w.d - v.w
    guards = [width + 1 - v.d, width - o.S + w.border]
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


def apply(w, step, make_rule=rule):
    args, prerequisites, exclusions = step
    demand, guards, offsets = make_rule(w, args)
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
