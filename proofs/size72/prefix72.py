"""Prefix arithmetic at d=64. The dense tests for smaller b are in the earlier steps."""
from rows import HOLES, require

D = 64
from models import old
from arith import dense_odd

HOLES[D] = (2, 4, 8, 12, 16, 20, 28, 36, 44)

M = D-9
BASE = old.f(M)-1


def sparse(j, x):
    """j=14 denotes no late mark. Otherwise assume x_j >= x at the last mark."""
    total = old.f(14)+8 if j == 14 else 2*old.f(j-1)+2*(j-5)
    for i in range(j+1, M+1):
        lo = max(min(i, 43)+max(i-43, 0)//2, x+(i-j)//2)
        for a in (*range(21, 37), 39, 41, 43):
            if j < a <= i:
                lo = max(lo, 2*((a+1)//2)+4+(i-a)//2)
        total += min(lo, max(i-1, (3*i-8)//2))
    return total


def continuation():
    cap = 24*D+77
    floors = [min(sparse(j, x) for j in marks)
              for x, marks in [(0, range(14, 34)), (48, range(34, 39)),
                               (56, range(39, 55)), (0, [55])]]
    require(min(floors) > cap, 'last mark')
    print('No start, four floors:', *floors)
    widths, jumps, last = [], [], []

    def grow(i, size, start):
        for j in range(i+1, M+1):
            if j == M:
                # If x_55 jumps, remove it and four larger points on its side.
                a = D-5
                lower = old.f(a-9)-6*a+8+5*(size-2*D)
                last.append(lower)
            else:
                jumps.append(old.f(j-1)+2*j-22+(M+1-j)*size)
            size += (j+1)//2 if start == 8 else start+(j-i)//2
        widths.append(size)

    for i in range(15, 44):
        b = (i+1)//2
        for start in ([8, 9] if i == 15 else [i-1]):
            grow(i, 65 if start == 8 else 2*b-1+(i-b)*(i-b+1)//2, start)
    for i in range(34, 55):
        k = (i-1)//2
        limit = 47 if i < 39 else 55
        require(3*k > limit and limit//2 <= 2*min(k, 23)-1, 'forced parity')
        # Only the first group needs the dense lemma. With more than 23
        # points start on 23 of them and then append the remaining points.
        half = 2*min(k, 23)-1+(k-23 if k > 23 else 0)+k*(k+1)//2
        grow(i, 2*half-limit, i-1)
    width, jump = min(widths), min(jumps)
    require(jump > cap and min(last) > 18*D+85, 'first jump')
    require(width >= old.f(M), 'width')
    print('Five-point lower bound:', min(last))
    two = old.f(M-2)-6*(D-2)+8+2*width-4*D+2
    one = old.f(M-1)+2*M-22-6*(D-1)+8+width+3*M+16-2*D
    require(min(one, two) > 18*D+85, 'long tail')
    print(f'n=72 jump={jump} width={width} two={two} one={one}')


def short():
    q, length, cap = 33, 46, 20*D+93
    bound = old.lower(M, 11, lambda j: min(j, q)+max(0, j-q)//2)
    require(bound > cap, 'sparse short prefix')
    limits = []
    for i in range(1, q+1):
        x = next(x for x in range(1, 65)
                 if old.lower(M, i+1, lambda j: x+(j-i)//2) > cap)
        limits.append(x-1)
    jump = min(old.extend(M, i, length, cap)[1] for i in range(1, 27))
    hits = skipped = nodes = border = 0
    holes = [0]*10

    def visit(i, last, twice, bits, mass, sparse_tail):
        nonlocal hits, skipped, nodes, border, jump
        nodes += 1
        if old.run(bits, length):
            hits += 1
            left = M-i
            extra = left*last+(left+int(twice))**2//4
            count = bits.bit_count()
            # Check late hits before rejecting any prefix by its projected mass.
            if i >= 27:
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
            for p in range(9, 19):
                if count+extra <= (p+2)*D+93:
                    holes[p-9] = max(holes[p-9], h)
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
    require(tuple(holes) == (0, *HOLES[D]), 'hole table')
    require(jump > cap and border <= 18, 'prefix extension')
    print('Order caps:', *limits)
    print(f'Short runs: lower={bound} nodes={nodes} hits={hits} skipped={skipped} jump={jump}')
    print(f'Hole caps 9..18 (border={border} for 9..14):', *holes)


def spacing():
    tri = lambda n: n*(n+1)//2
    require(BASE+1-2*D-8 > 8*D+85, 'small P')
    upper = 14*D+85+4*D+13-old.f(M-1)+HOLES[D][4]
    require(upper < old.f(M)-36, 'border extension')
    ranks = []
    for p, holes in zip(range(9, 15), (0, *HOLES[D][:5]), strict=True):
        G = p*D+85
        rank = min(r for r in range(1, M)
                   if tri(r)+tri(M-r) <= G+2*D+7+holes)
        ranks.append(rank)
        if p <= 12:
            gap = BASE+M-2-(D+1)-(p-2)*D-84-3
            require(tri(rank+4)+1 >= gap == 45+64*(12-p), 'spacing')
            require(BASE+2*M+3-p*D-84 >= 12, 'leading source')
        if p <= 10:
            require(tri(rank+4) >= 4*D+8+G-old.f(M)+18, 'short windows')
            require(BASE-18-D*p > 110-8-20+28+18-p, 'small P short window')
    excess = min(i*i//4+(56-i)*(i*i//4+2)+(55-i)**2//4-BASE for i in range(1, M+1))
    require(excess == M, 'first gap')
    print(f'Largest inner point <= {upper} for P<=14, first gap cost >= {excess}')
    print('Ranks 9..14:', *ranks)


def numerical():
    print('Dense odd nodes 21,22:', dense_odd(21), dense_odd(22))
    continuation()
    short()
    spacing()
