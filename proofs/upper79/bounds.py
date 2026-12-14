"""Integer affine inequalities for hull and active counts at sizes 79 and 80."""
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


def profiles():
    """Retain a center when its interval hull meets the target. Include equality."""
    sides = []
    for low in range(9):
        for end in range(low, 9):
            H = 0 if low > 6 else 1 if end > 6 else 2
            for alpha in range(H+1):
                for beta in range(alpha+1):
                    sides.append((low, end, beta, alpha))
    for s, t in combinations_with_replacement(sorted(sides), 2):
        p = sum(x[1]-x[0] + x[2:].count(1) for x in (s, t))
        if p < 15:
            continue
        # Incompatible non-low centers. The first two entries on the chain are P, C5.
        if s[0] == t[0] == 0:
            continue
        if all(x[2] == 1 and x[0] <= 1 for x in (s, t)):
            continue
        if any(x[0] == 0 and x[2] == 1 and y[0] <= 1 for x, y in ((s, t), (t, s))):
            continue
        yield p, s, t


class Side:
    def __init__(self, suffix, profile):
        low, end, beta, alpha = profile
        self.name = suffix
        for key in ('R', 'A', 'B', 'N', 'M', 'X', 'g', 'h', 'd', 'w', 'f', 'L0'):
            setattr(self, key, var(key + suffix))
        self.S = self.L0 + self.A + self.B + self.N + self.M
        self.u = self.A + self.B - 2*self.R
        self.a = self.M + self.X
        self.b = self.a + self.g
        self.c = self.b + self.h
        self.L = self.c + self.d
        self.outer = [self.a, self.b, self.c, self.L]
        self.lam = self.d - self.a - self.b
        self.state = {i: 0 if j < low else 1 if j < end else 2
                      for j, i in enumerate((-4, -3, -2, -1, 1, 2, 3, 4))}
        self.state.update(b=beta, a=alpha)

    def setup(self, o):
        offsets = [-x for x in reversed(o.outer)] + [0] + self.outer
        self.Z = {i: self.lam + x for i, x in zip(range(-4, 5), offsets)}
        self.Z.update(b=self.h-self.a-self.d, a=self.h-self.a)
        self.y = {i: var('y'+str(i)+self.name) for i in self.Z
                  if i == 0 or self.state[i] == 1}


def system(s, t, d, w, *, low=False):
    """Each returned row is an affine form required to be <= 0."""
    s, t = Side('s', s), Side('t', t)
    s.setup(t)
    t.setup(s)
    K = var('K')
    M = s.M + t.M
    R = s.R + t.R
    rows = []

    def le(x, y):
        rows.append(as_form(x-y))

    le(d-9, R)
    le((d-8)**2//4, s.L0+t.L0)
    le(s.w+t.w, w)
    le(s.f+t.f, 76 if low else 84)
    if low:
        if d != 71 or w not in (4, 8):
            raise ValueError('low profile outside its scope')
        le(992+R-62, s.L0+t.L0)
    # Remove the two extreme points before counting pair sums.
    le(2*K, 2*(R+s.N+t.N+2*d) + s.u+t.u+8)
    for v, o in ((s, t), (t, s)):
        for gap in (v.R, v.A-v.R, v.B-v.A, v.N-v.B, v.M-v.N, v.X, v.g, v.h, v.d):
            le(1, gap)
        y, Z, state = v.y, v.Z, v.state
        le(v.f, 51 if low else 55)
        if low:
            le(M+v.X+(108 if w == 4 else 33), v.d)
            le(31, y[0])
            le(2*K, 2*(R+v.M+o.N+72)+v.u+o.u+12)
            le(y[0], v.lam+v.M+v.N+1)
            le(y[0], v.S-v.lam+o.M+o.N+2)
        le(v.S-v.w, sum(y.values()) + v.f)
        le(y[0], K)
        for i, st in state.items():
            if st == 0:
                le(Z[i]+v.M, 0)
            elif st == 2:
                le(v.S+o.M+1, Z[i])
            else:
                le(1, Z[i]+v.M)
                le(Z[i], v.S+o.M)
                le(y[i], d)
                le(y[i], Z[i]+v.M)
                le(y[i], v.S-Z[i]+o.M+1)

        # The indicated open interval can use only the 55 fixed sources.
        if 3 in y and (4 in y or 'b' in y):
            le(v.d, M+56+v.w)

        # A block contains at least one retained ordinary center. The leading
        # source may contribute zero, including when its own hull misses.
        chain = [i for i in range(-4, 5) if i in y]
        for index, a in enumerate(chain):
            lo = Z[a] - (2 if a == 0 else 1)*o.M
            for b in chain[index+1:]:
                hi = Z[b] + (2 if b == 0 else 1)*v.M
                total = sum(y[i] for i in chain if a <= i <= b)
                le(total, hi-lo+1)
                if low:
                    # Here active native indices are contiguous through zero.
                    extra = 4*(b-a+1) + (6 if a <= 0 <= b else 0)
                    le(total, hi-lo+1-M+R+2*extra)
                    if a <= 0 <= b:
                        le(total, hi-v.M+v.R+extra)
                        le(total, v.S-lo+1-o.M+o.R+extra)
                le(total, hi)
                le(total, v.S-lo+1)

        # Separate pair bounds. No addition of overlap losses.
        edges = [(0, 1, v.X), (1, 2, v.g), (2, 3, v.h), (3, 4, v.d),
                 (0, -1, o.X), (-1, -2, o.g), (-2, -3, o.h), (-3, -4, o.d),
                 ('b', 'a', v.d), ('a', 3, v.d)]
        for i, j, x in edges:
            if i in y and j in y:
                le(y[i]+y[j], (K if i == 0 else d)+d-(2*d-17)+R+x)
    return rows


def remaining_profiles():
    """At size 79, after the spacing argument, use the earlier l,n,beta,alpha convention."""
    sides = [(l, n, b, a) for l in range(5) for n in range(4)
             for b in range(3) for a in range(b, 3)
             if n < 3 or (b == 0 and a <= 1)]
    for s, t in combinations_with_replacement(sides, 2):
        p = sum(l+n+int(b == 1)+int(a == 1) for l, n, b, a in (s, t))
        if p in (13, 14) and s[0]+t[0] <= 7:
            yield p, s, t


def low_rows(p, s, t):
    """Translate the profile to the low-count, non-high-count convention before building."""
    left, right = ((4-l, 4+n, b, a) for l, n, b, a in (s, t))
    return system(left, right, 71, {13: 4, 14: 8}[p], low=True)
