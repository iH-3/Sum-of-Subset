"""Rebuild the full hull inventory and check one positive combination per profile."""
from collections import Counter
from itertools import combinations_with_replacement
import json
from pathlib import Path

from bounds import profiles, system, remaining_profiles, low_rows
from prefix import require, prefixes
from low import verify_low


def fringe():
    # u>=8 and c>=2*b are immediate (at most six and three sums, respectively).
    for a in range(1, 8):
        for b in range(a+1, 8-a):
            for c in range(b+1, 2*b):
                pi = {x+y for x, y in combinations_with_replacement((a, b, c), 2)
                      if x+y > c}
                require(2*len(pi) <= a+b+4, 'fringe')


def contradiction(rows, terms):
    total = Counter()
    previous = -1
    for index, weight in terms:
        require(type(index) is int and previous < index < len(rows), 'row index')
        require(type(weight) is int and weight > 0, 'weight')
        for name, coefficient in rows[index].items():
            total[name] += coefficient*weight
        previous = index
    require(total[''] > 0 and all(q >= 0 for q in total.values()), 'invalid combination')
    return total['']


def verify(records, d):
    expected = list(profiles())
    require([[p, list(s), list(t)] for p, s, t in expected] ==
            [record[:3] for record in records], 'profile inventory')
    counts, sizes, margins = Counter(), Counter(), {}
    for p, s, t, terms in records:
        gap = contradiction(system(s, t, d, 16 if p <= 16 else 30), terms)
        counts[p] += 1
        sizes[p] += len(terms)
        margins[p] = min(margins.get(p, gap), gap)
    require(counts == {15: 78, 16: 34, 17: 11, 18: 2}, 'counts')
    return [(p, counts[p], sizes[p], margins[p]) for p in sorted(counts)]


def verify_remaining(records):
    expected = [[p, list(s), list(t)] for p, s, t in remaining_profiles()]
    require([r[:3] for r in records] == expected, 'low inventory')
    require(Counter(r[0] for r in records) == {13: 72, 14: 23}, 'low counts')
    open_cases = []
    for p, s, t, terms in records:
        if terms is None:
            code = '/'.join(''.join(map(str, side)) for side in (s, t))
            open_cases.append((p, code))
        else:
            contradiction(low_rows(p, s, t), terms)
    require(open_cases == [(13, '2301/3211'), (13, '2301/3301'), (13, '3201/3301'),
                           (13, '3300/3301'), (14, '3301/3301')], 'remaining cases')
    return open_cases


if __name__ == '__main__':
    prefixes()
    fringe()
    verify_low()
    records = json.loads(Path(__file__).with_name('cert.json').read_bytes())
    for d in (72, 71):
        for p, count, terms, gap in verify(records, d):
            print(f'n={d+8} P={p} profiles={count} terms={terms} min_constant={gap}')
    pending = verify_remaining(json.loads(Path(__file__).with_name('low.json').read_bytes()))
    for p in (13, 14):
        print(f'n=79 p={p} open:', *(k for i, k in pending if p == i))
    print('PASS_UPPER79_STEP')
