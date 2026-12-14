"""Exact sign-symmetric case. Bit zero of a nonnegative support represents 0."""
from pathlib import Path
import json

from ends import require
from cuts import prove

HERE = Path(__file__).resolve().parent
# R, A', B, N, M, X, g, h, lambda, S-lambda-c (inclusive).
LIMITS = {
    12: ((28, 39), (29, 40), (30, 45), (31, 47), (32, 108),
         (63, 94), (55, 79), (53, 77), (264, 301), (21, 35)),
    14: ((28, 34), (29, 35), (30, 36), (31, 42), (33, 109),
         (55, 72), (62, 74), (64, 73), (264, 282), (19, 35)),
}


def verify_ranges(w, cap):
    """Only impose equalities on original geometric parameters, never on allocations."""
    v, o = w.s, w.t
    for key in ('L0', 'R', 'A', 'B', 'N', 'M', 'X', 'g', 'h', 'd'):
        x, y = getattr(v, key), getattr(o, key)
        w.le(x, y)
        w.le(y, x)
    require(cap <= 23, 'symmetric core budget')
    params = [v.R, v.A, v.B, v.N, v.M, v.X, v.g, v.h, v.lam, v.S-v.lam-v.c]
    proofs = json.loads((HERE/'ranges.json').read_bytes())[str(w.p)]
    require(len(proofs) == 2*len(params), 'symmetric guard count')
    for i, (q, (lo, hi)) in enumerate(zip(params, LIMITS[w.p])):
        prove(w, lo-q, proofs[2*i])
        prove(w, q-hi, proofs[2*i+1])
    require(len(w.kept[0]) == (24 if w.p == 12 else 28), 'symmetric labels')
    for k in (4, 12, 19, 25):
        require(k in w.kept[0], 'missing central label')
        q = v.pool[k]-v.lam
        require(q.get('', 0) == 0 and all(q.get(t+'s', 0)+q.get(t+'t', 0) == 0
                                          for t in ('M', 'X', 'g', 'h', 'd'))
                and all(t in ('Ms', 'Mt', 'Xs', 'Xt', 'gs', 'gt', 'hs', 'ht', 'ds', 'dt')
                        for t in q if t), 'central identity')


def cores(n, budget, high):
    """Increasing positive elements i+e_i, generated from the largest down."""
    if not n:
        yield ()
        return
    for e in range(min(high, budget)+1):
        for first in cores(n-1, budget-e, e):
            yield first+(n+e,)


def radii(d, dd, m, x, g, h):
    """Return the nonnegative half of (D union {+-a,+-b,+-c}) added to itself."""
    a = m+x
    b, c = a+g, a+g+h
    common = dd | (d << x) | (d << (x+g)) | (d << (x+g+h))
    return add_pairs(common, a, b, c, g, h)


def add_pairs(common, a, b, c, g, h):
    return (common | (1 << g) | (1 << h) | (1 << (g+h)) |
            (1 << (2*a)) | (1 << (a+b)) | (1 << (a+c)) |
            (1 << (2*b)) | (1 << (b+c)) | (1 << (2*c)))


def covers(positive):
    """Directly compare the full interval with (A+A)+(A+A), using symmetry."""
    a = (0,)+positive+tuple(-x for x in positive)
    pairs = {x+y for x in a for y in a}
    offset = 2*positive[-1]
    two = sum(1 << (t+offset) for t in pairs)
    four = 0
    for t in pairs:
        four |= two << (t+offset)
    mask = (1 << (sum(positive)+1))-1
    return (four >> (2*offset)) & mask == mask


def inner(limits):
    """Yield D's positive part, centered D bitmap, nonnegative D+D and its size."""
    (_, rmax), (_, amax), (_, bmax), (_, nmax), (mmin, mmax) = limits[:5]
    for e in cores(28, 11, rmax-28):
        r = e[-1]
        base = sum((1 << (x+r)) | (1 << (r-x)) for x in e) | (1 << r)
        pairs = base
        for x in e:
            pairs |= (base << x) | (base >> x)
        for a in range(e[-1]+1, amax+1):
            for b in range(a+1, bmax+1):
                for n in range(b+1, nmax+1):
                    d, dd = base << (n-r), pairs << (n-r)
                    for t in (a, b, n):
                        d |= (1 << (n+t)) | (1 << (n-t))
                        dd |= (d << t) | (d >> t)
                    dd >>= n
                    for m in range(max(n+1, mmin), mmax+1):
                        points = (d << (m-n)) | 1 | (1 << (2*m))
                        sums = dd | points
                        yield e+(a, b, n, m), points, sums, 2*sums.bit_count()-1


def search(p):
    limits = LIMITS[p]
    (xmin, xmax), (gmin, gmax), (hmin, hmax), (lmin, lmax), (umin, umax) = limits[5:]
    # Neither 4C nor L+3C reaches 2L. Three or more occurrences of L overshoot.
    require(gmax+2*hmax < lmin, 'one outer digit')
    require(limits[4][1]+xmax+gmax+hmax+umax < lmin+2*(limits[4][0]+xmin)+gmin,
            'three outer digits')
    bases = triples = intervals = candidates = 0
    for pos, d, dd, k in inner(limits):
        n, m = pos[-2:]
        s = sum(pos)
        # Remove four duplicate central labels. For P=14 allow all of alpha+D.
        slack = k+(410 if p == 12 else 479)-s-(m-n)
        if slack < (0 if p == 12 else xmin):
            continue
        bases += 1
        for x in range(xmin, xmax+1 if p == 12 else min(xmax, slack)+1):
            losses = (slack if p == 12 else slack-x)//2
            need = (k+1)//2-losses
            first = dd | (d << x)
            if first.bit_count() < need+65:
                continue
            a = m+x
            for g in range(gmin, gmax+1):
                second = first | (d << (x+g))
                if second.bit_count() < need+130:
                    continue
                b = a+g
                low = hmin if p == 12 else max(hmin, x+1)
                high = min(hmax, s-lmin-umin-b, x if p == 12 else hmax)
                for h in range(low, high+1):
                    common = second | (d << (x+g+h))
                    if common.bit_count() < need+195:
                        continue
                    triples += 1
                    c = b+h
                    full = add_pairs(common, a, b, c, g, h)
                    radius = (full ^ (full+1)).bit_length()-2
                    if radius < c+umin:
                        continue
                    intervals += 1
                    for lam in range(max(lmin, s-radius, s-c-umax), min(lmax, s-c-umin)+1):
                        candidates += 1
                        require(not covers(pos+(a, b, c, lam+a+b+c)), 'feasible symmetric set')
    return bases, triples, intervals, candidates
