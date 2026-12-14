"""Prefix estimates for d=68,67 and the two small convex-hull counts."""
from models import old, require, HOLES


def dense_odd(b):
    # At least one odd summand is essential at this higher threshold.
    n = 2*b+3

    def visit(left, start, bits, odd):
        if left <= b-6 and old.run(bits, n):
            return 1
        if not left:
            require(not odd, 'short dense subset with odd summand')
            return 1
        return 1+sum(visit(left-1, x+1, bits | bits << x, odd or x % 2)
                     for x in range(start, n-left+2))

    return visit(b, 1, 1, False)


def strengthened(m):
    def tail(first):
        total = 0
        for i in range(first, m+1):
            lo = min(i, 46)+max(i-46, 0)//2
            for j in range(max(first, 21), min(32, i)+1):
                lo = max(lo, j+4+(i-j)//2)
            total += min(lo, max(i-1, (3*i-8)//2))
        return total

    return min([old.f(14)+8+tail(15)] +
               [2*old.f(j-1)+2*(j-5)+tail(j+1) for j in range(15, m+1)])


def first_pass(d):
    m = d-9
    cap = 24*d+77
    floor = strengthened(m)
    require(floor > cap, 'possible sparse core')
    widths, jumps = [], []
    for i in range(15, 47):
        b = (i+1)//2
        for case in ([8, 9] if i == 15 else [i-1]):
            size = 65 if case == 8 else 2*b-1+(i-b)*(i-b+1)//2
            for j in range(i+1, m+1):
                jumps.append(old.f(j-1)+2*j-22+(m+1-j)*size)
                size += (j+1)//2 if case == 8 else case+(j-i)//2
            widths.append(size)
    W = min(widths)
    require(min(jumps) > cap and W >= old.f(m), 'continuation')
    two = old.f(m-2)-6*(d-2)+8+2*W-4*d+2
    one = old.f(m-1)+2*m-22-6*(d-1)+8+W+7-2*d
    require(min(one, two) > 18*d+85, 'long tail')
    print(f'n={d+8} sparse={floor} jump={min(jumps)} width={W} two={two} one={one}')


def second_pass(d):
    m = d-9
    q, length, rate = (26, 40, 16) if d == 68 else (28, 41, 14)
    cap = 20*d+93
    bound = old.lower(m, 11, lambda j: min(j, q)+max(0, j-q)//2)
    require(bound > cap, 'short prefix')
    limits = [0]
    for i in range(1, q+1):
        x = next(x for x in range(1, 65)
                 if old.lower(m, i+1, lambda j: x+(j-i)//2) > cap)
        limits.append(x-1)
    jump = min(old.extend(m, i, length, cap)[1] for i in range(1, q+1))
    hits = skipped = nodes = border = 0
    holes = [0]*9

    def visit(seq, bits, mass):
        nonlocal hits, skipped, nodes, border
        nodes += 1
        i = len(seq)
        last = seq[-1] if i else 0
        twice = i >= 2 and seq[-2] == last
        if old.run(bits, length):
            hits += 1
            remaining = m-i
            extra = remaining*last+(remaining+int(twice))**2//4
            count = bits.bit_count()
            if count+extra > cap:
                return
            h = mass+1-count
            require(rate*h <= mass+extra+1-old.f(m), 'hole cost')
            for p in range(10, 19):
                if count+extra <= (p+2)*d+93:
                    holes[p-10] = max(holes[p-10], h)
            if count+extra <= 16*d+93:
                b = (((1 << (mass//2+1))-1) & ~bits).bit_length()
                require(mass+1-2*b >= length, 'central run')
                border = max(border, b)
            return
        if i == q:
            require(all(seq[j-1] >= j for j in range(11, q+1)), 'unresolved prefix')
            skipped += 1
            return
        for x in range(max(1, last+int(twice)), limits[i+1]+1):
            visit(seq+(x,), bits | bits << x, mass+x)

    visit((), 1, 0)
    require(tuple(holes) == HOLES[d] and border <= 14, 'budgets')
    print('Order caps:', *limits[1:])
    print(f'Short runs: lower={bound} nodes={nodes} hits={hits} skipped={skipped} jump={jump}')
    print(f'Hole caps 10..18 (border={border} for 10..14):', *holes)


def spacing(d):
    m = d-9
    base = old.f(m)-1
    tri = lambda r: r*(r+1)//2
    require(base+1-2*d-8 > 9*d+85, 'at most nine')
    require(14*d+85+4*d+13-old.f(m-1)+HOLES[d][4] < old.f(m)-28, 'tail extension')
    ranks = []
    for p in range(10, 15):
        G = p*d+85
        rank = min(r for r in range(1, m)
                   if tri(r)+tri(m-r) <= G+2*d+7+HOLES[d][p-10])
        ranks.append(rank)
        require(rank >= 12, 'twelve intersection bounds')
        if p <= 13:
            gap = base+m-2-(d+1)-(p-2)*d-84-3
            require(tri(rank+4)+1 >= gap >= 22, 'spacing')
            require(base+2*m+3-p*d-84 >= 12, 'leading source')
        if p <= 11:
            require(tri(rank+4) >= 4*d+8+G-old.f(m)+14, 'short window')
            needed = base-18-p*d
            capacity = 110-8-20+28+18-p
            if needed <= capacity:
                require((d, p, needed, capacity) == (67, 11, 115, 117), 'shortfall')
                require(4*d+8+G-old.f(m) == 227 and 2*(m+1-2) > 227//2, 'four losses')
    print('Ranks 10..14:', *ranks)


if __name__ == '__main__':
    print('Dense odd nodes:', *[dense_odd(b) for b in range(11, 17)])
    for size in (68, 67):
        first_pass(size)
        second_pass(size)
        spacing(size)
