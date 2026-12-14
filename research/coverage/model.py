"""Integer rows for the proof of p >= 15 in an 80-element feasible set.

See proof.tex for the derivations. Row ordering is part of the certificate format.
"""
from itertools import combinations_with_replacement


class Form(dict):
    """Sparse integer affine form. The empty key holds the constant."""

    def __add__(self, y):
        z = Form(self)
        for k, v in as_form(y).items():
            z[k] = z.get(k, 0) + v
            if not z[k]:
                del z[k]
        return z
    __radd__ = __add__

    def __neg__(self):
        return Form({k: -v for k, v in self.items()})

    def __sub__(self, y):
        return self + -y

    def __rsub__(self, y):
        return -self + y

    def __mul__(self, n):
        return Form({k: v * n for k, v in self.items() if v * n})
    __rmul__ = __mul__


def as_form(x):
    return Form({'': x} if x else {}) if isinstance(x, int) else x


def var(k):
    return Form({k: 1})


def tri(j):
    return j * (j + 1) // 2


def cases(p):
    """Canonical profiles (left count, right count, beta, alpha). States 0/1/2 mean low/active/high."""

    parts = [(l, r, b, a) for l in range(5) for r in range(4) for b in range(3) for a in range(b, 3) if r < 3 or (b == 0 and a <= 1)]
    for s, t in combinations_with_replacement(parts, 2):
        if s[0] + t[0] <= 7 and sum((x[0] + x[1] + x[2:].count(1) for x in (s, t))) == p:
            yield (s, t)


class Side:
    """One orientation. A, B, N, M are the four inner tail magnitudes. L0 is the mass in E."""

    def __init__(self, v, key):
        self.v = v
        self.l, self.n, self.bs, self.as_ = key
        self.vr = lambda k: var(k + v)
        for k in 'r R A B N M X g h d L0'.split():
            setattr(self, k, self.vr(k))
        self.S = self.L0 + self.A + self.B + self.N + self.M
        self.a = self.M + self.X
        self.b = self.a + self.g
        self.c = self.b + self.h
        self.L = self.c + self.d
        self.lam = self.d - self.b - self.a
        self.U = self.d - self.a
        self.H = self.U + self.h
        self.alpha = self.h - self.a
        self.beta = self.alpha - self.d
        self.O = self.H + self.d
        self.u = self.A + self.B - 2 * self.R
        self.j = self.M - self.N
        self.lead = self.vr('y0')
        self.f = self.vr('f')

    def setup(self, o):
        self.own = [self.a, self.b, self.c, self.L]
        self.opp = [o.a, o.b, o.c, o.L]
        self.chain = [self.lam - z for z in self.opp[:self.l][::-1]] + [self.lam] + [self.lam + z for z in self.own[:self.n]]
        self.centers = {i - self.l: z for i, z in enumerate(self.chain)}
        if self.as_ == 1:
            self.centers['a'] = self.alpha
        if self.bs == 1:
            self.centers['b'] = self.beta
        self.y = {i: self.vr('y' + str(i)) for i in self.centers}
        self.verts = [self.M, self.N, self.B, self.A, self.R]


class System:
    """All variables are nonnegative. Use one row per inequality with left side at most zero."""

    def __init__(self, p, key):
        self.key = key
        self.p = p
        self.rows = []
        self.w = 2 * (p - 11)
        s, t = self.s, self.t = (Side('s', key[0]), Side('t', key[1]))
        s.setup(t)
        t.setup(s)
        self.both = ((s, t), (t, s))
        self.K = K = var('K')
        self.R = R = s.R + t.R
        self.M = M = s.M + t.M
        self.T = T = s.S + t.S
        delta = 2 * K + 72 * p + 84 + self.w - T
        self.le(s.r + t.r, 63)
        self.le(63, s.r + t.r)
        self.le(1024, s.L0 + t.L0)
        self.le(143, K)
        self.le(K * 2 + 873, T + 1)
        self.le(0, delta)
        self.le(s.f + t.f, 76)
        self.le(T - self.w, s.f + t.f + sum(s.y.values()) + sum(t.y.values()))
        self.le(2 * K, s.A + s.B + s.M + s.N + t.A + t.B + t.M + t.N + 152)
        for v, o in self.both:
            self.build(v, o)

    def le(self, x, y):
        self.rows.append(as_form(x - y))

    def build(self, v, o):
        le = self.le
        K = self.K
        le(1, v.r)
        le(v.r, v.R)
        for i in range(14, 50):
            le((i + 1) * v.r - tri(i) + v.R - v.r, v.L0)
        for x, y in zip(v.verts, v.verts[1:]):
            le(y + 1, x)
        for gap in (v.X, v.g, v.h, v.d):
            le(1, gap)
        le(v.f, 51)
        le(v.S - self.w, sum(v.y.values()) + v.f)
        le(1, v.lead)
        le(v.lead, K)
        le(v.lead, v.lam + 2 * v.M)
        le(v.lead, v.S - v.lam + 2 * o.M + 1)
        le(v.lead, v.lam + v.M + v.N + 1)
        le(v.lead, v.S - v.lam + o.M + o.N + 2)
        for i, x in enumerate(v.opp):
            if i >= v.l:
                le(v.lam - x + v.M, 0)
        for i, x in enumerate(v.own):
            if i >= v.n:
                le(v.S + o.M + 1, v.lam + x)
        for st, z in ((v.as_, v.alpha), (v.bs, v.beta)):
            if st == 0:
                le(z + v.M, 0)
            if st == 2:
                le(v.S + o.M + 1, z)
        for i, z in v.centers.items():
            if i == 0:
                continue
            y = v.y[i]
            le(1, z + v.M)
            le(z, v.S + o.M)
            le(y, 72)
            le(y, z + v.M)
            le(y, v.S - z + o.M + 1)
        # Complete two-sum hull, then a hull after deleting i+j extrema.
        for i in range(5):
            for j in range(5):
                le(K, self.M + v.verts[i] + o.verts[j] + 1 + tri(i) + tri(j))
                le(K, 2 * (v.verts[i] + o.verts[j]) + 1 + 72 * (i + j) - tri(i + j - 1))
        le(2 * K, 2 * (self.M + self.R + 1) + v.u + o.u + 16)
        le(2 * K, 2 * (self.M + self.R + 1) + v.u + o.u + v.N - v.R + o.N - o.R + 6)
        le(2 * K, 2 * (self.R + v.N + o.N + 1 + 143) + v.u + o.u + 8)
        le(2 * K, 2 * (self.R + v.M + o.N + 73) + v.u + o.u + 12)
        # Every consecutive block of the native chain, with j points trimmed at each end.
        for j in range(5):
            x, y = (v.verts[j], o.verts[j])
            for a in range(-v.l, v.n + 1):
                tot = 0
                for b in range(a, v.n + 1):
                    tot += v.y[b]
                    if b == a:
                        continue
                    high = v.centers[b] + x + (v.M if b == 0 else 0)
                    low = v.centers[a] - y - (o.M if a == 0 else 0)
                    ex = j * (b - a + 1) + (tri(j) - j if a <= 0 <= b else 0)
                    le(tot, high - low + 1 + 2 * ex)
                    if not j or a <= 0 <= b:
                        le(tot, high + ex)
                        le(tot, v.S - low + 1 + ex)


def fixed(v):
    """The 55 original labelled constant sources, before removing any unusable values."""

    tail = v.own + [-i for i in v.opp]
    L, c, b, a = v.own[::-1]
    return [v.lam + x + y for x, y in combinations_with_replacement(tail, 2)] + [z + x for z in [v.alpha, v.beta] for x in tail if x != v.L] + [b - a, 2 * b - c - a, c + b - L - a, 2 * b - L - a, 3 * b - L - c - a]


def more(v):
    """The extra 14 labels below the four positive extremes, including equality."""

    tail = [v.c, v.b, v.a, v.M]
    return [sum((tail[i] for i in row)) - v.c - v.b - v.a for row in combinations_with_replacement(range(4), 3) if row[1] >= 1 and row[2] >= 2]


def extra(w):
    """Count the same assignments on the longer target intervals, including low translates at M."""

    for v, o in w.both:
        le = w.le
        le(w.M + v.X + (125 if w.p == 13 else 55), v.d)
        v.low = 4 - v.l + int(v.bs == 0) + int(v.as_ == 0)
        v.z = {i: v.vr('z' + str(i)) for i in v.y}
        v.f2 = v.vr('k')
        le(v.f, v.f2)
        for i, z in v.centers.items():
            le(v.y[i], v.z[i])
            le(v.z[i], w.K if i == 0 else 72)
            if i == 0:
                le(v.z[0], v.lam + 2 * v.M + v.j)
            else:
                le(v.z[i], v.S - z + o.M + 1)
                le(v.z[i], z + v.M + v.j)
                le(v.z[i], z + v.M + 1)
        le(v.f2, 65 + v.low)
        le(v.S + v.j - w.w, v.f2 + sum(v.z.values()))
        if v.n == 3 and v.as_ == 1:
            v.pair = (3, 'a')
        elif v.bs == 1 and v.as_ == 1 and (v.n >= 2):
            v.pair = ('a', 'b')
        else:
            v.pair = None
        for i, j, X in [(0, 1, v.X), (1, 2, v.g), (2, 3, v.h), (0, -1, o.X), (-1, -2, o.g), (-2, -3, o.h)]:
            if j not in v.z:
                continue
            for k in range(5):
                le(v.z[i] + v.z[j], (w.K if i == 0 else 72) + v.verts[k] + o.verts[k] + 1 + 4 * k + X - 72)
        if v.pair:
            Y, B = v.pair
            v.t = v.centers[Y] - v.U
            le(v.t, w.M + 44 + w.w)
    w.le(w.T + w.s.j + w.t.j - w.w, w.s.f2 + w.t.f2 + sum(w.s.z.values()) + sum(w.t.z.values()))


def extended_slots(v):
    """Every slot counted separately, including coincident affine values."""

    lows = [v.lam - x + v.M for x in v.opp[v.l:]] + [z + v.M for st, z in ((v.bs, v.beta), (v.as_, v.alpha)) if st == 0]
    return fixed(v) + more(v) + lows


def arm(w):
    """Simultaneous overlap bounds along the two chains rooted at the leading sumset."""

    for v, o in w.both:
        le = w.le
        F = var('F')
        for k in range(5):
            le(143 - 4 * k - v.verts[k] - o.verts[k], F)
        for k in range(1, 13):
            le(k * (65 - k) - (v.L0 + o.L0 - 1024), k * F)
        for i, X in [(1, v.X), (2, v.g), (3, v.h), (-1, o.X), (-2, o.g), (-3, o.h)]:
            t = v.vr('e' + str(i))
            le(F - X, t)
        for i in range(4):
            for j in range(4):
                le(sum((v.vr('e' + str(t)) for t in range(-j, i + 1) if t)) + sum((v.z[t] for t in range(-j, i + 1))), w.K + 72 * (i + j))
        for k in range(1, 6):
            le(k * (64 - 2) - k * (k - 1) + v.R + o.R - 63 - (v.L0 + o.L0 - 1024), k * F)


def branch(w, states):
    """Split on the order of C5 and alpha, putting equality in state 1."""

    le = w.le
    for (v, o), state in zip(w.both, states):
        z = v.z
        C = v.centers[-3]
        a = v.alpha
        if state:
            le(C, a)
            E = a
        else:
            le(a + 1, C)
            E = C
        le(z[-3] + z['a'], E + v.M + 2)
        le(v.y[-3] + v.y['a'], E + v.M)
        for j in range(5):
            le(z[-3] + z['a'], E - (C if state else a) + v.verts[j] + o.verts[j] + 1 + 4 * j)


def hard(w, states):
    """Refine only the symmetric profile. Include the next two core magnitudes on each side."""

    if w.key != ((3, 3, 0, 1),) * 2 or w.p != 14:
        raise ValueError('order branch outside its scope')
    branch(w, states)
    arm(w)
    for v, o in w.both:
        v.verts.extend([v.vr('R1'), v.vr('R2')])
        for k in (1, 2):
            w.le(v.verts[4 + k] + 1, v.verts[3 + k])
            w.le(v.r - k, v.verts[4 + k])
            for r in range(18, 49):
                w.le(sum(v.verts[4:5 + k]) + (r + 1) * (v.r - k - 1) - tri(r), v.L0)


def clip(w):
    """The caller must prove at least seven assignments per ordinary translate first."""

    for v, o in w.both:
        for i in (3, 'a', -3, 1, -1, 2, -2):
            for k in (4, 5, 6):
                w.le(v.z[i], v.centers[i] + v.verts[k] + v.j + k)
                w.le(v.z[i], v.S - v.centers[i] + o.verts[k] + 1 + k)


def window(w, side, k):
    """Return labelled candidates, inclusive endpoints, and the expression bounded by the count."""

    v, o = w.both[side]
    if k == 0:
        return (extended_slots(v), 1 - v.j, v.S, v.f2)
    if k not in (4, 5, 6):
        raise ValueError('gap index')
    a = v.U + v.verts[k]
    b = v.H - o.verts[k]
    high = [v.lam + x + y for x, y in combinations_with_replacement(v.verts[:k], 2)]
    high += [z + x for z in (v.centers[1], v.U, v.alpha) for x in v.verts[:k]]
    high += [v.H - x for x in o.verts[:k]]
    return (fixed(v) + high, a + 1, b - 1, b - a - 1 - w.w)
