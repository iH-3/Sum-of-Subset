"""Necessary integer conditions at sizes 73 and 72. Keep the older profile tables intact."""
from itertools import combinations_with_replacement, product
from cases import chain, insert, orders, place
from ends import Model, require
from models import bounds, HOLES

D = 65
HOLES[D] = (2, 4, 6, 10, 16, 20, 28, 32, 40)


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
        if p <= 12 and any(l > 4 or r < 4 for l, r, b, a in (x, y)):
            continue
        if p <= 12 and any(r == 8 or (r == 7 and b != 0) for l, r, b, a in (x, y)):
            continue
        yield p, x, y


class System(Model):
    def __init__(self, p, x, y, d=D):
        require(d in (64, 65), 'inner size')
        self.border = 16 if d == 65 else 18
        # At P=13 omit the spacing and positive leading-count assumptions.
        super().__init__(14 if p == 13 else p, x, y, d)
        self.p = p
        if p == 13:
            self.le(self.holes, HOLES[d][3])
        self.le(2*d-1, self.K)
        self.kept = [None, None]
        self.pattern = (p, x, y)

    def windows(self, widths):
        require(self.centered, 'window centering')
        for (v, o), long in zip(self.both, widths):
            v.width = (v.a if long else v.M)-v.N
            yield v.width-v.d+1
            yield v.width-o.S+(self.border if self.p <= 14 else 0)
            if long:
                for i, state in v.state.items():
                    if state == 0:
                        yield v.Z[i]+v.a

    def refine(self):
        """Rank tangents and two ways of trimming the sumset D+D."""
        le, d = self.le, self.d
        for v, o in self.both:
            v.r = bounds.var('r'+v.name)
            le(v.r, v.R)
            for k in range(1, 56):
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
        le(self.s.r+self.t.r, d-9)
        le(d-9, self.s.r+self.t.r)


def locate(w, positions):
    for (v, o), (beta, alpha) in zip(w.both, positions):
        for key, k in (('a', alpha), ('b', beta)):
            if k is not None:
                insert(w, v, key, k)
        native = chain(v)
        edges = sum(bounds.var('e'+str(j)+v.name) for j in native if j != 0)
        leaves = sum(bounds.var('E'+key+v.name) for key in ('a', 'b') if key in v.z)
        w.le(sum(v.z.values())+edges+leaves, w.K+(len(v.z)-1)*w.d)
