"""Necessary conditions for n=76 and n=75. Use the parent arithmetic unchanged."""
from itertools import combinations_with_replacement
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'upper76'))
from previous import bounds, require, verify_sum
from prefixes import old
from systems import labels

var = bounds.var
# Columns P = 10,...,18
HOLES = {68: (0, 2, 4, 6, 12, 16, 22, 28, 32), 67: (0, 2, 4, 8, 12, 18, 24, 32, 40)}


def profiles(d):
    """All profiles, including those where the leading source misses."""
    sides = []
    for low in range(9):
        for end in range(low, 9):
            state3 = 0 if low > 6 else 1 if end > 6 else 2
            for alpha in range(state3+1):
                for beta in range(alpha+1):
                    sides.append((low, end, beta, alpha))
    for s, t in combinations_with_replacement(sorted(sides), 2):
        p = sum(x[1]-x[0] + x[2:].count(1) for x in (s, t))
        if p < 12 or s[0] == t[0] == 0:
            continue
        if all(x[2] != 0 and x[0] <= 1 for x in (s, t)):
            continue
        if any(x[0] == 0 and x[2] != 0 and y[0] <= 1 for x, y in ((s, t), (t, s))):
            continue
        if p <= 13 and any(l > 4 or r < 4 for l, r, b, a in (s, t)):
            continue
        if p <= 13 and any(r == 8 or (r == 7 and b != 0) for l, r, b, a in (s, t)):
            continue
        yield p, s, t


def code(s):
    low, end, b, a = s
    return (4-low, end-4, b, a)


class Model:
    def __init__(self, p, x, y, d):
        self.p, self.d = p, d
        m = d-9
        self.rows = bounds.system(x, y, d, HOLES[d][p-10])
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
        le((16 if d == 68 else 14)*self.holes, self.tau)
        le(R-m, self.tau)
        le(u.f+v.f, 84-4*int(x[1] < 8)-4*int(y[1] < 8))
        tails = u.S+v.S-u.L0-v.L0
        le(2*K, tails+2*d+8)
        le(2*K, tails+u.M-u.N+v.M-v.N+18)
        le(2*K, 2*(R+M+1)+u.u+v.u+16)
        self.centered = all(l <= 4 <= r for l, r, b, a in (x, y))
        for v, o in self.both:
            le(2*K, 2*(R+v.M+o.N+d+1)+v.u+o.u+12)
            le(v.f, 51 if v.state[4] == 2 else 55)
            if p <= 13:
                le(12, v.y[0])
                le(v.y[0], v.lam+v.M+v.N+1)
                le(v.y[0], v.S-v.lam+o.M+o.N+2)
            if p <= 13:
                if v.state[3] == 1:
                    le(v.h, v.d)
                gap = (d-8)**2//4+m-2-(d+1)-(p-2)*d-84-3
                le(M+v.X+gap+(self.tau-self.holes if v.state[2] == 1 else 0), v.d)
            v.pool = labels(v, o)
            if self.centered:
                self.blocks(v, o, v.y, (4,))

    def le(self, x, y):
        self.rows.append(bounds.as_form(x-y))

    def blocks(self, v, o, counts, depths):
        chain = [i for i in range(-4, 5) if i in counts]
        for a in depths:
            key = ('M', 'N', 'B', 'A', 'R')[a]
            for index, i in enumerate(chain):
                lo = v.Z[i]-getattr(o, key)-(o.M if i == 0 else 0)
                for j in chain[index:]:
                    hi = v.Z[j]+getattr(v, key)+(v.M if j == 0 else 0)
                    total = sum(counts[q] for q in range(i, j+1))
                    e = a*(j-i+1)+(a*(a-1)//2 if i <= 0 <= j else 0)
                    self.le(total, hi-lo+1+2*e)

    def windows(self, widths):
        require(self.centered and self.p <= 14, 'window scope')
        require(len(widths) == 2 and all(type(x) is int and x in (0, 1) for x in widths),
                'widths')
        for (v, o), long in zip(self.both, widths):
            v.width = (v.a if long else v.M)-v.N
            yield v.width-v.d+1
            yield v.width-o.S+14
            if long:
                for i, state in v.state.items():
                    if state == 0:
                        yield v.Z[i]+v.a

    def extend(self):
        """Only after guards. Charge all overlaps along a tree with vertex 0."""
        require(self.p <= 13 or all(-1 in v.y for v, o in self.both), "leading upper endpoint")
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
            self.blocks(v, o, z, range(1, 5))

    def clip_guards(self):
        for v, _ in self.both:
            for i, z in v.z.items():
                yield (11 if i == 0 else 5)-z

    def clip(self):
        """Only when each translate still meets the target after a one-sided trim."""
        for v, o in self.both:
            for a, key in enumerate(('N', 'B', 'A', 'R'), 1):
                x, y = getattr(v, key), getattr(o, key)
                for i, z in v.z.items():
                    if i != 0:
                        self.le(z, v.Z[i]+x+v.width+a)
                        self.le(z, v.S-v.Z[i]+y+1+a)
                    else:
                        self.le(z, v.lam+v.M+x+v.width+a*(a+1)//2)
                        self.le(z, v.S-v.lam+o.M+y+1+a*(a+1)//2)

    def clip_blocks(self):
        """One-sided bounds for a whole numeric block, after clip_guards."""
        for v, o in self.both:
            chain = [j for j in range(-4, 5) if j in v.z]
            for a, key in enumerate(('M', 'N', 'B', 'A', 'R')):
                for pos, i in enumerate(chain):
                    lo = v.Z[i]-getattr(o, key)-(o.M if i == 0 else 0)
                    for j in chain[pos+1:]:
                        hi = v.Z[j]+getattr(v, key)+(v.M if j == 0 else 0)
                        total = sum(v.z[q] for q in range(i, j+1))
                        e = a*(j-i+1)+(a*(a-1)//2 if i <= 0 <= j else 0)
                        self.le(total, v.S-lo+1+e)
                        self.le(total, hi+v.width+e)

    @staticmethod
    def chain(v):
        require('a' in v.z and 'b' not in v.z, 'alpha only')
        return [j for j in range(-4, 5) if j in v.z]

    def insert_alpha(self, v, k):
        """Place alpha after k numeric centers. Ties go after the equal center."""
        chain = self.chain(v)
        alpha = v.Z['a']
        if k:
            self.le(v.Z[chain[k-1]], alpha)
        if k < len(chain):
            self.le(alpha, v.Z[chain[k]]-1)
        loss = var('Ea'+v.name)
        for h, j in enumerate(chain):
            if j == 0:
                continue
            x = alpha-v.Z[j] if h < k else v.Z[j]-alpha
            self.le(var('F')-x, loss)
            self.le(v.z[j]+v.z['a']+var('F')-x, 2*self.d)
        # Attach a single leaf, taking just the largest available overlap.
        edges = sum(var('e'+str(j)+v.name) for j in chain if j != 0)
        self.le(sum(v.z.values())+edges+loss, self.K+len(chain)*self.d)
