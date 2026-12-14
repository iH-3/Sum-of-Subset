"""Sizes 78 and 77. The dense-subset tests for 8..21 are already in the preceding step."""
import importlib.util
from previous import PREVIOUS, require
from systems import HOLES, BORDER

spec = importlib.util.spec_from_file_location('prefix79', PREVIOUS/'prefix.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


def dense_step(d):
    m = d-9
    q = 43 if d == 70 else 46
    last = (q+1)//2
    cap = 24*d+77
    bound = old.lower(m, 15, lambda j: min(j, q)+max(0, j-q)//2, True)
    require(bound > cap, 'dense prefix')
    nodes = old.dense(last)
    # If x15=8, the full initial interval has width at least 65.
    widths = [old.extend(m, 15, 65, cap)]
    # If x15>=9 use the smaller seed and stronger growth.
    size, jumps = 43, []
    for j in range(16, m+1):
        jumps.append(old.f(j-1)+(m+1-j)*size)
        size += 9+(j-15)//2
    widths.append((size, min(jumps)))
    for i in range(16, q+1):
        b = (i+1)//2
        widths.append(old.extend(m, i, 2*b-1+(i-b)*(i-b+1)//2, cap, True))
    W, jump = map(min, zip(*widths))
    # At d=69 retain the diagonal savings from the 60-point core
    # left after deleting a long tail and peeling twice.
    saving = 0 if d == 70 else 2*m-22
    tail = old.f(m-1)+saving-6*(d-1)+8+W-2*d
    require(jump > cap and W >= old.f(m) and tail > 18*d+85, 'width or tail')
    print(f'b={last} nodes={nodes} dense={bound} jump={jump} W={W} tail={tail}')


def short_step(d):
    m = d-9
    cap = 20*d+93
    bound = old.lower(m, 11, lambda j: min(j, 25)+max(0, j-25)//2)
    require(bound > cap, 'sparse prefix')
    limits = [0]
    for i in range(1, 26):
        x = next(x for x in range(1, 65)
                 if old.lower(m, i+1, lambda j: x+(j-i)//2) > cap)
        limits.append(x-1)
    jump = min(old.extend(m, i, 40, cap)[1] for i in range(1, 26))
    hits = skipped = nodes = border = 0
    holes = [0]*8
    minimum = {}

    def visit(seq, bits, mass):
        nonlocal hits, skipped, nodes, border
        nodes += 1
        i = len(seq)
        last = seq[-1] if i else 0
        twice = i >= 2 and seq[-2] == last
        if old.run(bits, 40):
            hits += 1
            remaining = m-i
            extra = remaining*last+(remaining+int(twice))**2//4
            count = bits.bit_count()
            if count+extra > cap:
                return
            h = mass+1-count
            excess = mass+extra+1-old.f(m)
            require(16*h <= excess, 'hole cost')
            minimum[h] = min(minimum.get(h, excess), excess)
            for p in range(11, 19):
                if count+extra <= (p+2)*d+93:
                    holes[p-11] = max(holes[p-11], h)
            if count+extra <= 16*d+93:
                b = (((1 << (mass//2+1))-1) & ~bits).bit_length()
                require(mass+1-2*b >= 40, 'central run')
                border = max(border, b)
            return
        if i == 25:
            require(all(seq[j-1] >= j for j in range(11, 26)), 'unresolved prefix')
            skipped += 1
            return
        for x in range(max(1, last+int(twice)), limits[i+1]+1):
            visit(seq+(x,), bits | bits << x, mass+x)

    visit((), 1, 0)
    require(tuple(holes) == HOLES[d] and border <= BORDER[d], 'budgets')
    print('Order caps:', *limits[1:])
    print(f'Short runs: lower={bound} nodes={nodes} hits={hits} skipped={skipped} jump={jump}')
    print(f'Hole caps for 11..18 (border={border} for 11..14):', *holes)
    print('Prefix holes/minimum excess:', *[f'{h}/{minimum[h]}' for h in sorted(minimum)])


if __name__ == '__main__':
    for d in (70, 69):
        dense_step(d)
        short_step(d)
