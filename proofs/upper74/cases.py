"""Necessary inequalities at size 74. No inherited certificate is changed."""
from itertools import combinations_with_replacement, product
from ends import Model, parent, require
from models import bounds, HOLES

D = 66
HOLES[D] = (0, 4, 6, 8, 14, 20, 26, 32, 40)


def profiles():
    sides = []
    for low in range(9):
        for end in range(low, 9):
            third = 0 if low > 6 else 1 if end > 6 else 2
            for b, a in combinations_with_replacement(range(third+1), 2):
                sides.append((low, end, b, a))
    for x, y in combinations_with_replacement(sides, 2):
        p = sum(r-l+int(b == 1)+int(a == 1) for l, r, b, a in (x, y))
        if p < 11:
            continue
        if x[0] == y[0] == 0 or all(t[2] and t[0] <= 1 for t in (x, y)):
            continue
        if any(s[0] == 0 and s[2] and t[0] <= 1 for s, t in ((x, y), (y, x))):
            continue
        if p <= 13 and any(l > 4 or r < 4 for l, r, b, a in (x, y)):
            continue
        if p <= 12 and any(r == 8 or (r == 7 and b != 0) for l, r, b, a in (x, y)):
            continue
        yield p, x, y


class System(Model):
    def __init__(self, p, x, y):
        # Use only the weaker P=14 rows for P=13 before imposing the actual
        # bounds. In particular there is no unconditional h <= delta at P=13.
        super().__init__(14 if p == 13 else p, x, y, D)
        self.p = p
        self.le(15*self.holes, self.tau)
        if p == 13:
            self.le(self.holes, 8)
            for v, o in self.both:
                self.le(12, v.y[0])
                self.le(v.y[0], v.lam+v.M+v.N+1)
                self.le(v.y[0], v.S-v.lam+o.M+o.N+2)
                bonus = self.tau-self.holes if v.state[2] == 1 else 0
                self.le(self.M+v.X+16+bonus, v.d)

    def windows(self, widths):
        if self.p == 15:
            # Call only after proving full support. There is no border loss.
            require(self.centered and widths == [1, 1], 'fifteen widths')
            for v, o in self.both:
                v.width = v.a-v.N
                yield v.width-v.d+1
                yield v.width-o.S
                for i, state in v.state.items():
                    if state == 0:
                        yield v.Z[i]+v.a
            return
        yield from super().windows(widths)
        for v, o in self.both:
            yield v.width-o.S+15

    def refine(self):
        """Rank tangents and two ways of trimming the sumset D+D."""
        le, d = self.le, self.d
        for v, o in self.both:
            v.r = bounds.var('r'+v.name)
            le(v.r, v.R)
            for k in range(11, 47):
                le(k*v.r-k*(k-1)//2+v.R-v.r, v.L0)
            tails = v.S+o.S-v.L0-o.L0
            le(2*self.K, tails+4*d+13-(v.M-v.R))
            le(2*self.K, tails+4*d+8-(v.M-v.N+o.M-o.N))
            keys = ('M', 'N', 'B', 'A', 'R')
            for i, key in enumerate(keys):
                for j, other in enumerate(keys):
                    x, y = getattr(v, key), getattr(o, other)
                    le(self.K, self.M+x+y+1+(i*(i+1)+j*(j+1))//2)
                    h = i+j
                    le(self.K, 2*(x+y)+1+d*h-h*(h-1)//2)
        le(self.s.r+self.t.r, 57)
        le(57, self.s.r+self.t.r)


def chain(v):
    return sorted(i for i in v.z if type(i) is int)


def orders(w):
    def positions(v):
        choices = range(len(chain(v))+1)
        if 'b' in v.z:
            require('a' in v.z, 'beta alone')
            return list(combinations_with_replacement(choices, 2))
        if 'a' in v.z:
            return [(None, j) for j in choices]
        return [(None, None)]
    return product(positions(w.s), positions(w.t))


def insert(w, v, key, k):
    native = chain(v)
    center = v.Z[key]
    if k:
        w.le(v.Z[native[k-1]], center)
    if k < len(native):
        w.le(center, v.Z[native[k]]-1)
    loss = bounds.var('E'+key+v.name)
    for h, j in enumerate(native):
        if j == 0:
            continue
        x = center-v.Z[j] if h < k else v.Z[j]-center
        w.le(bounds.var('F')-x, loss)
        w.le(v.z[j]+v.z[key]+bounds.var('F')-x, 2*w.d)


def place(w, positions):
    """Take one independent leaf per extra translate. Trim only shielded prefixes."""
    for (v, o), (beta, alpha) in zip(w.both, positions):
        native = chain(v)
        order = native.copy()
        for key, k in (('a', alpha), ('b', beta)):
            if k is not None:
                insert(w, v, key, k)
                order.insert(k, key)
        edges = sum(bounds.var('e'+str(j)+v.name) for j in native if j != 0)
        leaves = sum(bounds.var('E'+key+v.name) for key in ('a', 'b') if key in v.z)
        w.le(sum(v.z.values())+edges+leaves, w.K+(len(v.z)-1)*w.d)
        for sign in (1, -1):
            u = v if sign == 1 else o
            oriented = order[::sign]
            for i, j in enumerate(oriented):
                part = oriented[:i+1]
                if type(j) is not int and 0 in part:
                    continue
                for a, key in enumerate(('M', 'N', 'B', 'A', 'R')):
                    t = sign*v.Z[j]+getattr(u, key)+(u.M if j == 0 else 0)
                    e = a*len(part)+(a*(a-1)//2 if 0 in part else 0)
                    w.le(sum(v.z[r] for r in part), t+(v.width if sign == 1 else v.S+1)+e)
