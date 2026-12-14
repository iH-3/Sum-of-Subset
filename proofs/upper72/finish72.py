"""Exhaust the common integer box for both sides, allowing asymmetry."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product

# S, a, b, c, b-a, c-b, lambda, U-c. Each endpoint is proved in check.boxes.
LIMITS = ((528, 545), (95, 108), (162, 174), (229, 240),
          (61, 71), (63, 70), (264, 281), (23, 33))
(S0, S1), (A0, A1), (B0, B1), (C0, C1), (G0, G1), (H0, H1), (L0, L1), (E0, E1) = LIMITS


def interval(lo, hi):
    return (1 << (hi+1))-(1 << lo)


# Only b-a' and c-b' can fill the first band, and c-a' the second.
NEAR = interval(B0-A1, B1-A0) | interval(C0-B1, C1-B0)
FAR = interval(C0-A1, C1-A0)


def sides():
    for removed in combinations(range(1, 36), 3):
        side = tuple(x for x in range(1, 36) if x not in removed)
        if S0 <= sum(side) <= S1:
            yield side


def masks(s, t):
    # D has offset 35. For D+D discard negative sums only.
    d = (1 << 35) | sum(1 << (35+x) for x in s) | sum(1 << (35-x) for x in t)
    dd = d
    for x in s:
        dd |= d << x
    for x in t:
        dd |= d >> x
    return d, dd >> 35


def options(s, t):
    d, dd = masks(s, t)
    mass = sum(s)
    for a in range(A0, A1+1):
        first = dd | (d << (a-35)) | (1 << (2*a))
        for b in range(max(B0, a+G0), min(B1, a+G1)+1):
            second = first | (d << (b-35)) | (1 << (a+b))
            for c in range(max(C0, b+H0, mass-L1-E1), min(C1, b+H1, mass-L0-E0)+1):
                bits = second | (d << (c-35))
                gaps = interval(0, max(c+E0, mass-L1)) & ~bits
                if gaps & ~(NEAR | FAR) or (gaps & NEAR).bit_count() > 2 or (gaps & FAR).bit_count() > 1:
                    continue
                yield a, b, c, bits


def extremes(mass, one, other):
    a, b, c, bits = one
    u, v = other[:2]
    bits |= (1 << (b-u)) | (1 << (c-u)) | (1 << (c-v))
    radius = (bits ^ (bits+1)).bit_length()-2
    low = max(L0, mass-radius, mass-c-E1)
    high = min(L1, mass-c-E0)
    return range(a+b+c+low, a+b+c+high+1)


def candidates(stats):
    pool = list(sides())
    stats['sides'] = len(pool)
    for s, t in combinations_with_replacement(pool, 2):
        stats['inner'] += 1
        left = list(options(s, t))
        if not left:
            continue
        right = list(options(t, s))
        if not right:
            continue
        stats['joint'] += 1
        for i, j in product(left, right):
            stats['triples'] += 1
            pos = extremes(sum(s), i, j)
            neg = extremes(sum(t), j, i)
            if not pos or not neg:
                continue
            stats['paired'] += 1
            for x, y in product(pos, neg):
                yield s+i[:3]+(x,), t+j[:3]+(y,)


def missing(pos, neg):
    # Compute (A+A)+(A+A) with offset 4*max(neg).
    a = {0, *pos, *(-z for z in neg)}
    two = {u+v for u in a for v in a}
    offset = 2*max(neg)
    bits = sum(1 << (x+offset) for x in two)
    four = 0
    for x in two:
        four |= bits << (x+offset)
    length = sum(pos)+sum(neg)+1
    return length - ((four >> (2*offset-sum(neg))) & interval(0, length-1)).bit_count()


def finish():
    stats = Counter()
    best = None
    for pos, neg in candidates(stats):
        stats['direct'] += 1
        holes = missing(pos, neg)
        if holes == 0:
            raise ValueError(('unexcluded set', pos, neg))
        best = holes if best is None else min(best, holes)
    keys = ('sides', 'inner', 'joint', 'triples', 'paired', 'direct')
    print(*keys, 'min_missing')
    print(*(stats[k] for k in keys), best)
