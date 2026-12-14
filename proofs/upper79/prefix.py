"""Short runs in subset sums of E, and the resulting bound on missing integers."""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def f(i):
    return 1 + (i + 1)**2 // 4


def lower(m, k, bounds, diagonal=False):
    """Start before step k. Propagate any last mark, or no later mark."""
    total = f(k-1) + (2*k-22 if diagonal else 0)
    for j in range(k, m+1):
        reset = 2*f(j-1) + (2*(j-5) if diagonal else 0)
        total = min(reset, total + min(bounds(j), max(j-1, (3*j-8)//2)))
    return total


def run(bits, n):
    """A set bit in the result starts a run of n occupied positions."""
    while n > 1:
        bits &= bits >> (n//2)
        n -= n//2
    return bits


def dense(m):
    n = 2*m - 1

    def visit(left, start, bits):
        # Every completion keeps this entire interval.
        if left <= m-6 and run(bits, n):
            return 1
        require(left > 0, 'missing dense run')
        return 1 + sum(visit(left-1, x+1, bits | bits << x)
                       for x in range(start, n-left+2))

    return visit(m, 1, 1)


def extend(m, i, width, cap, forced=False):
    """Least final width and least lower bound if there were a first jump."""
    jump = []
    for j in range(i+1, m+1):
        jump.append(f(j-1) + (m+1-j)*width)
        width += i-1 + (j-i)//2 if forced else (j+1)//2
    require(min(jump) > cap, 'possible jump')
    return width, min(jump)


def stage_one(d):
    m = d-9
    cap = 18*d + 85 + 6*d - 8
    limit = 38 if d == 72 else 41
    bound = lower(m, 15, lambda j: min(j, limit) + max(0, j-limit)//2, True)
    require(bound > cap, 'dense position')
    widths = []
    for i in range(15, limit+1):
        b = (i+1)//2
        widths.append(extend(m, i, 2*b-1 + (i-b)*(i-b+1)//2, cap, i > 15))
    W, jump = map(min, zip(*widths))
    tail = f(m-1) - 6*(d-1) + 8 + W - 2*d
    require(tail > 18*d + 85, 'large tail')
    print(f'n={d+8} dense={bound}, jump={jump}, W={W}, tail={tail}')


def stage_two(d):
    m = d-9
    cap = 18*d + 85 + 2*d + 8
    bound = lower(m, 11, lambda j: min(j, 23) + max(0, j-23)//2)
    require(bound > cap, 'even prefix')
    limits = [0]
    for i in range(1, 24):
        x = next(x for x in range(1, 65) if lower(m, i+1, lambda j: x + (j-i)//2) > cap)
        limits.append(x-1)
    jump = min(extend(m, i, 40, cap)[1] for i in range(1, 24))

    nodes = hits = skipped = 0
    worst = [0]*8
    borders = {13: 0, 14: 0}

    def visit(seq, bits, mass):
        nonlocal nodes, hits, skipped
        nodes += 1
        i = len(seq)
        last = seq[-1] if i else 0
        repeated = i >= 2 and seq[-2] == last
        if run(bits, 40):
            hits += 1
            count = bits.bit_count()
            n = m-i
            minimum = count + n*last + (n+int(repeated))**2//4
            for k in range(8):
                if minimum <= d*(11+k) + 85 + 2*d + 8:
                    worst[k] = max(worst[k], mass+1-count)
            if d == 71 and minimum <= 1229:
                vacant = ((1 << (mass//2+1))-1) & ~bits
                border = vacant.bit_length()
                require(mass+1-2*border >= 40, 'central interval')
                for p in (13, 14):
                    if minimum <= d*p+85+2*d+8:
                        borders[p] = max(borders[p], border)
            return
        if i == 23:
            require(all(seq[j-1] >= j for j in range(11, 24)), 'unresolved prefix')
            skipped += 1
            return
        for x in range(max(1, last+int(repeated)), limits[i+1]+1):
            visit(seq+(x,), bits | bits << x, mass+x)

    visit((), 1, 0)
    require(worst[5] <= 16 and worst[7] <= 30, 'missing-value budget')
    print('Order caps:', *limits[1:])
    print(f'Short runs: lower={bound}, nodes={nodes}, hits={hits}, skipped={skipped}, jump={jump}')
    print('Hole caps for 11..18:', *worst)
    if d == 71:
        require(borders[13] <= 5 and borders[14] <= 8, 'central borders')
        print('Central borders for 13,14:', borders[13], borders[14])
    return worst


def prefixes():
    print('Dense subsets 8..21, nodes:', sum(dense(b) for b in range(8, 22)))
    for d in (72, 71):
        stage_one(d)
        holes = stage_two(d)
        if d == 71:
            require(all(x <= cap for x, cap in zip(holes[1:4], (2, 4, 8))), 'low holes')


if __name__ == '__main__':
    prefixes()
