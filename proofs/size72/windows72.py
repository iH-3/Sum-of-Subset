"""Split the two extreme points off D before counting in a window."""
from itertools import combinations_with_replacement as pairs

from cuts import above
from ends import require


def sources(w, h):
    v, o = w.both[h]
    points = [v.pool[k] for k in w.kept[h]]
    centers = [(v.Z[k], False) for k in v.order]
    i = v.order.index(0)
    centers[i:i+1] = [(v.lam-o.M, False), (v.lam, True), (v.lam+v.M, False)]
    points.extend((v.lam+2*v.M, v.lam-2*o.M, v.lam+v.M-o.M))
    points.extend(v.Z[k]+x for k in v.order if k != 0 for x in (v.M, -o.M))
    return centers, points


def gap(w, args):
    h, i, j, a, b = args
    require(type(h) is int and h in (0, 1) and w.d == 64, 'direction')
    v, o = w.both[h]
    centers, points = sources(w, h)
    require(type(i) is type(j) is int and 0 <= i <= j <= len(centers), 'split')
    require(all(k in ('N', 'B', 'A', 'R') for k in (a, b)), 'depth')
    guards = []

    def bound(block, u, sign, key):
        edge = -v.width if sign == 1 else -v.S-1
        if not block:
            return edge
        x, double = block[-1]
        limit = sign*x+getattr(u, key)+(u.N if double else 0)
        guards.append(edge-limit)
        # Only these checks order the endpoints. The new centers themselves
        # need not be sorted relative to the old ones.
        tail = above(u, key)[1:]
        for p, dd in block:
            if dd or p != x:
                guards.append(sign*p+(u.N if dd else 0)+getattr(u, key)-limit)
            values = (x+y for x, y in pairs(tail, 2)) if dd else tail
            points.extend(p+sign*t for t in values)
        return limit

    low = bound(centers[:i], v, 1, a)
    high = -bound(centers[j:][::-1], o, -1, b)
    cost = sum(2*(v.N+o.N)+1 if dd else w.d-2 for _, dd in centers[i:j])
    return high-low-1-cost-v.w, guards, [(x-low, high-x) for x in points]
