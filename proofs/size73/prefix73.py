"""Prefix arithmetic at d=65. The dense tests for smaller b are in the earlier steps."""
from rows import D, HOLES, require
from models import old
from arith import dense_odd

M = D-9
BASE = old.f(M)-1


def sparse(j, x):
    """j=14 denotes no late mark. Otherwise assume x_j >= x at the last mark."""
    total = old.f(14)+8 if j == 14 else 2*old.f(j-1)+2*(j-5)
    for i in range(j+1, M+1):
        lo = max(min(i, 41)+max(i-41, 0)//2, x+(i-j)//2)
        for a in (*range(21, 37), 39):
            if j < a <= i:
                lo = max(lo, 2*((a+1)//2)+4+(i-a)//2)
        total += min(lo, max(i-1, (3*i-8)//2))
    return total


def continuation():
    cap = 24*D+77
    early = min(sparse(j, 0) for j in range(14, 39))
    late = min(sparse(j, 48) for j in range(39, M+1))
    require(min(early, late) > cap, 'last mark')
    # At a remaining mark there are at least 38 multiples of g, all <= 47.
    require(3*19 > 47 and 2*(48//2) > 47, 'forced parity and mark limit')
    half = 2*19-1+19*20//2
    bridge = 2*half-47
    require(47//2 <= 2*19-1 and bridge > 47, 'even group')
    print(f'No start: early={early} late={late} half={half} bridge={bridge}')
    widths, jumps = [], []

    def grow(i, size, start):
        for j in range(i+1, M+1):
            jumps.append(old.f(j-1)+2*j-22+(M+1-j)*size)
            size += (j+1)//2 if start == 8 else start+(j-i)//2
        widths.append(size)

    for i in range(15, 42):
        b = (i+1)//2
        for start in ([8, 9] if i == 15 else [i-1]):
            grow(i, 65 if start == 8 else 2*b-1+(i-b)*(i-b+1)//2, start)
    for i in range(39, 48):
        grow(i, bridge, i-1)
    width, jump = min(widths), min(jumps)
    require(jump > cap and width >= old.f(M), 'continuation')
    two = old.f(M-2)-6*(D-2)+8+2*width-4*D+2
    one = old.f(M-1)+2*M-22-6*(D-1)+8+width+3*M+16-2*D
    require(min(one, two) > 18*D+85, 'long tail')
    print(f'n=73 jump={jump} width={width} two={two} one={one}')


def short():
    q, length, cap = 31, 45, 20*D+93
    bound = old.lower(M, 11, lambda j: min(j, q)+max(0, j-q)//2)
    require(bound > cap, 'sparse short prefix')
    limits = []
    for i in range(1, q+1):
        x = next(x for x in range(1, 65)
                 if old.lower(M, i+1, lambda j: x+(j-i)//2) > cap)
        limits.append(x-1)
    jump = min(old.extend(M, i, length, cap)[1] for i in range(1, 29))
    hits = skipped = nodes = border = 0
    holes = [0]*9

    def visit(i, last, twice, bits, mass, sparse_tail):
        nonlocal hits, skipped, nodes, border, jump
        nodes += 1
        if old.run(bits, length):
            hits += 1
            left = M-i
            extra = left*last+(left+int(twice))**2//4
            count = bits.bit_count()
            # Check late hits before rejecting any prefix by its projected mass.
            if i >= 29:
                size, support = length, count
                for j in range(i+1, M+1):
                    jump = min(jump, support+(M+1-j)*size)
                    growth = last+(j-i+int(twice))//2
                    size += growth
                    support += growth
            if count+extra > cap:
                return
            h = mass+1-count
            require(14*h <= mass+extra-BASE, 'hole cost')
            for p in range(10, 19):
                if count+extra <= (p+2)*D+93:
                    holes[p-10] = max(holes[p-10], h)
            if count+extra <= 16*D+93:
                b = (((1 << (mass//2+1))-1) & ~bits).bit_length()
                require(mass+1-2*b >= length, 'central run')
                border = max(border, b)
        elif i == q:
            require(sparse_tail, 'short prefix unresolved')
            skipped += 1
        else:
            for x in range(last+int(twice), limits[i]+1):
                visit(i+1, x, x == last and i > 0, bits | bits << x, mass+x,
                      sparse_tail and (i < 10 or x >= i+1))

    visit(0, 1, False, 1, 0, True)
    require(tuple(holes) == HOLES[D] and border <= 16 and jump > cap, 'budgets')
    print('Order caps:', *limits)
    print(f'Short runs: lower={bound} nodes={nodes} hits={hits} skipped={skipped} jump={jump}')
    print(f'Hole caps 10..18 (border={border} for 10..14):', *holes)


def spacing():
    tri = lambda n: n*(n+1)//2
    require(BASE+1-2*D-8 > 9*D+85, 'small P')
    upper = 14*D+85+4*D+13-old.f(M-1)+HOLES[D][4]
    require(upper < old.f(M)-32, 'border extension')
    ranks = []
    for p in range(10, 15):
        G = p*D+85
        rank = min(r for r in range(1, M)
                   if tri(r)+tri(M-r) <= G+2*D+7+HOLES[D][p-10])
        ranks.append(rank)
        if p <= 12:
            gap = BASE+M-2-(D+1)-(p-2)*D-84-3
            require(tri(rank+4)+1 >= gap == 63+65*(12-p), 'spacing')
            require(BASE+2*M+3-p*D-84 >= 12, 'leading source')
        if p == 10:
            require(tri(rank+4) >= 4*D+8+G-old.f(M)+16, 'short windows')
            require(BASE-18-D*p > 110-8-20+28+18-p, 'P=10')
    excess = min(i*i//4+(57-i)*(i*i//4+2)+(56-i)**2//4-BASE for i in range(1, M+1))
    require(excess == 56, 'first gap')
    print(f'Largest inner point <= {upper} for P<=14, first gap cost >= {excess}')
    print('Ranks 10..14:', *ranks)


def numerical():
    print('Dense odd nodes 20:', dense_odd(20))
    continuation()
    short()
    spacing()
