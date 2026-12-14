"""The new finite systems for sizes 77 and 78. See proof.tex for all row derivations."""
from itertools import combinations_with_replacement
from previous import bounds, require

var = bounds.var
HOLES = {70: (0, 2, 6, 8, 14, 20, 28, 32), 69: (2, 4, 6, 10, 14, 20, 28, 32)}
BORDER = {70: 8, 69: 11}


def profiles(d):
    # For d=69 and P=14, neither the highest center nor beta has
    # been eliminated. Generate that inventory separately.
    if d == 69:
        full = [(l, n, b, a) for l in range(5) for n in range(5)
                for b in range(3) for a in range(b, 3)
                if n < 3 or a <= 1]
        for s, t in combinations_with_replacement(full, 2):
            if sum(l+n+int(b == 1)+int(a == 1) for l, n, b, a in (s, t)) != 14:
                continue
            if s[0]+t[0] == 8 or all(x[0] >= 3 and x[2] == 1 for x in (s, t)):
                continue
            if any(x[0] == 4 and x[2] == 1 and y[0] >= 3 for x, y in ((s, t), (t, s))):
                continue
            yield 14, s, t
    allowed = (12, 13, 14) if d == 70 else (12, 13)
    sides = [(l, n, b, a) for l in range(5) for n in range(4)
             for b in range(3) for a in range(b, 3)
             if n < 3 or (b == 0 and a <= 1)]
    for s, t in combinations_with_replacement(sides, 2):
        p = sum(l+n+int(b == 1)+int(a == 1) for l, n, b, a in (s, t))
        if p in allowed and s[0]+t[0] <= 7:
            yield p, s, t


def high(s, t, d):
    rows = bounds.system(s, t, d, 32)
    rows.append(16*(var('ws')+var('wt'))+(d-8)**2//4-var('L0s')-var('L0t'))
    return rows


class System:
    """Start with the positive targets, then add guarded extended intervals."""

    def __init__(self, p, s, t, d):
        self.p, self.d = p, d
        m = d-9
        wide = d == 69 and p == 14
        x, y = ((4-l, 4+n, b, a) for l, n, b, a in (s, t))
        self.rows = bounds.system(x, y, d, HOLES[d][p-11])
        u, v = self.s, self.t = bounds.Side('s', x), bounds.Side('t', y)
        u.setup(v)
        v.setup(u)
        self.both = ((u, v), (v, u))
        self.K = K = var('K')
        self.tau = u.L0+v.L0-(d-8)**2//4
        self.holes = u.w+v.w
        self.M = M = u.M+v.M
        self.R = R = u.R+v.R
        le = self.le
        le(16*self.holes, self.tau)
        le(R-m, self.tau)
        le(u.f+v.f, 84-4*int(s[1] < 4)-4*int(t[1] < 4))
        tails = u.S+v.S-u.L0-v.L0
        le(2*K, tails+2*d+8)
        le(2*K, tails+u.M-u.N+v.M-v.N+18)
        le(2*K, 2*(R+M+1)+u.u+v.u+16)
        for v, o in self.both:
            le(2*K, 2*(R+v.M+o.N+d+1)+v.u+o.u+12)
            le(v.f, 51 if v.state[4] == 2 else 55)
            le(3 if wide else 12, v.y[0])
            le(v.y[0], v.lam+v.M+v.N+1)
            le(v.y[0], v.S-v.lam+o.M+o.N+2)
            bonus = self.tau-self.holes if v.state[2] == 1 else 0
            if not wide:
                le(M+v.X+(22 if d == 70 else 3)+d*(14-p)+bonus, v.d)
                if v.state[3] == 1:
                    le(v.h, v.d)
            # Four deletions per end. At most ten values per end of the
            # leading sumset suffice for the two separate one-sided bounds.
            chain = [i for i in range(-4, 5) if i in v.y]
            for index, i in enumerate(chain):
                for j in chain[index+1:]:
                    lo = v.Z[i]-o.R-(o.M if i == 0 else 0)
                    hi = v.Z[j]+v.R+(v.M if j == 0 else 0)
                    total = sum(v.y[q] for q in range(i, j+1))
                    e = 4*(j-i+1)+(6 if i <= 0 <= j else 0)
                    le(total, hi-lo+1+2*e)
                    if not wide and i <= 0 <= j:
                        le(total, hi+e)
                        le(total, v.S-lo+1+e)
            v.long = p == 14 or (p == 13 and v is self.t)
            v.width = (v.a if v.long else v.M)-v.N
            v.pool = labels(v, o)

    def le(self, x, y):
        self.rows.append(bounds.as_form(x-y))

    def guards(self):
        for v, o in self.both:
            if self.d == 69 and self.p == 14:
                yield 'delta'+v.name, v.width-v.d+1
            yield 'end'+v.name, v.width-o.S+BORDER[self.d]
            if v.long:
                for i, st in v.state.items():
                    if st == 0:
                        yield 'low'+str(i)+v.name, v.Z[i]+v.a

    def extend(self):
        """Only after guards. Charge all overlaps along a tree with vertex 0."""
        le = self.le
        d, m = self.d, self.d-9
        K, F = self.K, var('F')
        le(2*d-1-self.M, F)
        for k in range(1, 13):
            le(k*(m+2-k)-self.tau, k*F)
            le(k*(m-k)+self.R-m-self.tau, k*F)
        for v, o in self.both:
            for k, key in enumerate(('M', 'N', 'B', 'A', 'R')):
                le(2*d-1-4*k-getattr(v, key)-getattr(o, key), F)
            z = v.z = {i: var('z'+str(i)+v.name) for i in v.y}
            v.k = var('k'+v.name)
            le(v.S+v.width-v.w, v.k+sum(z.values()))
            le(v.f, v.k)
            le(v.k, len(v.pool)-4*int(v.state[4] == 2))
            for i in z:
                le(v.y[i], z[i])
                if i == 0:
                    le(z[0], K)
                    le(z[0], v.lam+2*v.M+v.width)
                else:
                    le(z[i], d)
                    le(z[i], v.S-v.Z[i]+o.M+1)
                    le(z[i], v.Z[i]+v.M+v.width)
                    le(z[i], v.Z[i]+v.N+v.width+1)
            losses = []
            for i, j, x in [(0, 1, v.X), (1, 2, v.g), (2, 3, v.h),
                            (0, -1, o.X), (-1, -2, o.g), (-2, -3, o.h),
                            (3, 4, v.d), (-3, -4, o.d)]:
                if j in z:
                    cost = var('e'+str(j)+v.name)
                    le(F-x, cost)
                    le(z[i]+z[j]+cost, (K if i == 0 else d)+d)
                    losses.append(cost)
            chain = [i for i in range(-4, 5) if i in z]
            require(len(chain) == 1+len(losses), 'missing edge')
            le(sum(losses)+sum(z[i] for i in chain), K+d*len(losses))
            if d == 69 and self.p == 14:
                for a, key in enumerate(('N', 'B', 'A', 'R'), 1):
                    for index, i in enumerate(chain):
                        lo = v.Z[i]-getattr(o, key)-(o.M if i == 0 else 0)
                        for j in chain[index:]:
                            hi = v.Z[j]+getattr(v, key)+(v.M if j == 0 else 0)
                            total = sum(z[q] for q in range(i, j+1))
                            e = a*(j-i+1)+(a*(a-1)//2 if i <= 0 <= j else 0)
                            le(total, hi-lo+1+2*e)


def labels(v, o):
    """Old 55, new 14 in multiset order, then the maximum in each low source."""
    C = [0, *reversed(v.outer), *(-x for x in reversed(o.outer))]
    L, c, b, a = C[1:5]
    pool = [v.lam+C[i]+C[j] for i, j in combinations_with_replacement(range(1, 9), 2)]
    pool += [v.Z[z]+C[i] for z in ('a', 'b') for i in range(2, 9)]
    pool += [b-a, 2*b-c-a, c+b-L-a, 2*b-L-a, 3*b-L-c-a]
    tail = [c, b, a, v.M]
    pool += [tail[i]+tail[j]+tail[k]-c-b-a
             for i, j, k in combinations_with_replacement(range(4), 3)
             if j >= 1 and k >= 2]
    pool += [v.Z[i]+v.M for i in v.state if v.state[i] == 0]
    return pool
