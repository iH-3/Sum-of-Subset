"""Check three descents. All weights and coefficients are integers."""
from collections import Counter
import json

import previous
from previous import HERE, bounds, require, verify_sum
from prefixes import dense_step, short_step, old
from systems import high, profiles, System, HOLES, BORDER


def read(name):
    return json.loads((HERE/name).read_bytes())


def numerical(d):
    tri = lambda i: i*(i+1)//2
    m = d-9
    base = old.f(m)-1
    border = BORDER[d]
    require(old.f(m)-(2*d+8) > 10*d+85, 'at most ten')
    require(14*d+85+4*d+13-old.f(m-1)+HOLES[d][3] < old.f(m)-2*border, 'central run')
    # If the third offset equals 3 the first two must be 1, 2.
    # At a fourth offset >= 6 only pairs using that offset can exceed it.
    for last in (4, 5, 6):
        offsets = (1, 2, 3, last)
        require(len({x+y for x in offsets for y in offsets if x+y > last}) == 4,
                'fourth offset')
    for p in range(11, 15):
        G = p*d+85
        w = HOLES[d][p-11]
        rank = min(r for r in range(1, m) if tri(r)+tri(m-r) <= G+2*d+7+w)
        require(rank >= 12, 'small rank')
        lead = base+2*m+6-5-p*d-84  # tau >= w
        if d == 69 and p == 14:
            require(lead+2 >= 3, 'wide profile')
            continue
        gap = base+m-2-(d+1)-(p-2)*d-84-3
        require(lead >= 12 and gap == (22 if d == 70 else 3)+d*(14-p), 'spacing')
        require(tri(rank+4)+1 >= gap >= 22, 'upper center high')
        if p == 11:
            require(tri(rank+4) >= 4*d+8+G-old.f(m)+border, 'short window')
            need = base-18-11*d-w
            cap = 110-8+28+7
            require(need > cap, 'eleven')
            print(f'n={d+8} P=11 needed={need} cap={cap}')


def verify_high(data, d):
    expected = [[p, list(s), list(t)] for p, s, t in bounds.profiles()]
    require([r[:3] for r in data] == expected, 'high inventory')
    counts = Counter()
    for p, s, t, end in data:
        verify_sum(high(s, t, d), end, opposite=False)
        counts[p] += 1
    require(counts == {15: 78, 16: 34, 17: 11, 18: 2}, 'high counts')
    return counts


def replay(w, guards, steps, end):
    """Prove all prerequisites before they may be used. Exclusions within a batch
    are independent; the second side may use the first side's improved count."""
    if not guards:
        require(not steps, 'extension without guards')
    else:
        goals = list(w.guards())
        require([k for k, _ in guards] == [k for k, _ in goals], 'guard inventory')
        for (_, q), (_, cert) in zip(goals, guards):
            verify_sum(w.rows+[1-q], cert)
        w.extend()
        require(len(steps) <= 4, 'too many batches')
        # Each cap replaces the initial pool size minus exclusions in THIS
        # batch. An exclusion repeated in a later batch never counts twice.
        for (v, _), batch in zip(w.both*2, steps):
            previous_i = -1
            for i, direction, cert in batch:
                require(type(i) is int and previous_i < i < len(v.pool), 'slot index')
                require(type(direction) is int and direction in (0, 1), 'direction')
                x = v.pool[i]
                opposite = 1-v.width-x if direction == 0 else x-v.S
                verify_sum(w.rows+[opposite], cert)
                previous_i = i
            w.le(v.k, len(v.pool)-len(batch))
    return verify_sum(w.rows, end, opposite=False)


def verify_low(data, d):
    expected = [[p, list(s), list(t)] for p, s, t in profiles(d)]
    require([r[:3] for r in data] == expected, 'low inventory')
    counts, extended, guards, excluded = (Counter() for _ in range(4))
    for p, s, t, conditions, steps, end in data:
        replay(System(p, s, t, d), conditions, steps, end)
        counts[p] += 1
        extended[p] += int(bool(conditions))
        guards[p] += len(conditions)
        excluded[p] += sum(map(len, steps))
    require(counts == {12: 173, 13: 72, 14: 23 if d == 70 else 160}, 'low counts')
    return [(p, counts[p], extended[p], guards[p], excluded[p]) for p in sorted(counts)]


def main():
    results = previous.verify(read('size79.json'))
    for p, code, n, gap, need, cap in results:
        print(f'n=79 p={p} {code} guards={n} min_constant={gap} needed={need} cap={cap}')
    print('PASS_UPPER78_STEP')
    for d in (70, 69):
        n = d+8
        dense_step(d)
        short_step(d)
        numerical(d)
        for p, count in sorted(verify_high(read(f'high{n}.json'), d).items()):
            print(f'n={n} P={p} profiles={count} direct={count}')
        for p, count, extra, guards, excluded in verify_low(read(f'low{n}.json'), d):
            print(f'n={n} P={p} profiles={count} extended={extra} guards={guards} excluded={excluded}')
        print(f'PASS_UPPER{n-1}_STEP')


if __name__ == '__main__':
    main()
