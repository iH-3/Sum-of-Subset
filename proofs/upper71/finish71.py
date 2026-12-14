"""An independent finite check of the two adjacent gaps in the final lemma."""
from itertools import combinations, product

# Common bounds for the three terminal cases. D has 31 positive points and
# 32 negative points. Work in the reflected orientation for the last step.
MS = (41, 51)
MT = (32, 35)
MIN_A = 96
B = (160, 164)
G = (60, 65)
H = (64, 65)


def goals(w):
    s, t = w.s, w.t
    yield from (MS[0]-s.M, s.M-MS[1], MT[0]-t.M, t.M-MT[1],
                t.S-t.M-505, t.S-t.M-s.M-462,
                109-s.a, 173-s.b, MIN_A-t.a, B[0]-t.b, t.b-B[1],
                t.c-229, t.L-s.L-96, G[0]-t.g, t.g-G[1],
                H[0]-t.h, t.h-H[1], t.c-t.uend)
    if w.p == 12:
        yield from (t.M-33, 64-t.X)
    else:
        yield 64-t.g


def inclusive(bounds):
    return range(bounds[0], bounds[1]+1)


def right_sides():
    """Generate T from its complement below its maximum, in increasing order."""
    for m in inclusive(MT):
        for absent in combinations(range(1, m), m-32):
            t = set(range(1, m+1)).difference(absent)
            if sum(t)-m <= 505:
                yield t


def demands(t, a, g, h):
    # If an integer x in an open gap is not in T, its reflection across
    # the gap must belong to J. The second gap also allows the point 2a.
    left = {g-x for x in range(1, g) if x not in t}
    right = {h-x for x in range(1, h) if x not in t and x != a-g}
    return left, right


def check_gaps():
    counts = [0, 0, 0, 0, 0]
    for t in right_sides():
        counts[0] += 1
        for m in inclusive(MS):
            if sum(t)-max(t) > 462+m:
                continue
            # Verify that c_t - a_s, if in the first gap, is accounted for.
            if not set(range(1, 22)).issubset(t):
                raise ValueError('missing initial point')
            counts[1] += 1
            for b, g, h in product(inclusive(B), inclusive(G), inclusive(H)):
                a = b-g
                if a < MIN_A or (g < 64 and (max(t) > 33 or a-max(t) < 64)):
                    continue
                counts[2] += 1
                first, second = demands(t, a, g, h)
                if len(first | {m}) > 31 or max(first, default=0) > m:
                    continue
                counts[3] += 1
                needed = first | second | {m}
                if len(needed) <= 31 and max(needed) <= m:
                    counts[4] += 1
                    raise ValueError(('unresolved gaps', sorted(t), m, a, g, h, sorted(needed)))
    if not all(counts[:4]):
        raise ValueError('empty inventory')
    return tuple(counts)
