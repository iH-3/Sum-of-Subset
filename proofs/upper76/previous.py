"""Verify window endpoints for the five remaining profiles and the final counts."""
from collections import Counter
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'upper79'
spec = importlib.util.spec_from_file_location('bounds79', PREVIOUS / 'bounds.py')
bounds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bounds)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def profiles():
    # The parent step checks the full inventory, including the five nulls.
    raw = json.loads((PREVIOUS / 'low.json').read_bytes())
    cases = [(p, s, t) for p, s, t, proof in raw if proof is None]
    codes = [(p, ''.join(map(str, s)), ''.join(map(str, t))) for p, s, t in cases]
    require(codes == [(13, '2301', '3211'), (13, '2301', '3301'),
                      (13, '3201', '3301'), (13, '3300', '3301'),
                      (14, '3301', '3301')], 'parent profiles')
    return cases


def guards(p, s, t):
    # Each returned form q is integral. Its certificate rules out q >= 1.
    def side(name, code):
        left, right, beta, alpha = code
        return bounds.Side(name, (4-left, 4+right, beta, alpha))

    x, y = side('s', s), side('t', t)
    x.setup(y)
    y.setup(x)
    for v, o in ((x, y), (y, x)):
        long = p == 14 or v is y
        width = (v.a if long else v.M) - v.N
        yield 'P' + v.name, v.Z[-4] + v.a
        if v.state['b'] == 0:
            yield 'V3' + v.name, v.Z['b'] + v.b + width
        if long:
            yield 'end' + v.name, width-o.S+(5 if p == 13 else 8)


def verify_sum(rows, terms, *, opposite=True):
    combined = Counter()
    prev = -1
    for i, weight in terms:
        require(type(i) is int and prev < i < len(rows), 'row index')
        require(type(weight) is int and weight > 0, 'weight')
        for name, c in rows[i].items():
            combined[name] += c*weight
        prev = i
    require(not opposite or prev == len(rows)-1, 'missing opposite inequality')
    require(combined[''] > 0 and all(c >= 0 for c in combined.values()), 'combination')
    return combined['']


def counts(p, s, t):
    # Each side contributes 55 old and at most 14 new labels. Each low
    # translate contributes at most one, and a low beta contributes none.
    low_beta = sum(code[2] == 0 for code in (s, t))
    high_H = sum(code[1] == 2 for code in (s, t))
    require(all(code[0] >= 2 and code[1] >= 2 for code in (s, t)), 'neighbors')
    require(t[0] == 3 and t[3] == 1, 'long window')
    low = 20-p-2  # upper bound, since both O are high
    available = 2*(55+14) + low - 2*(4+4+3) - 8*low_beta - 3*high_H - 2
    needed = 992-18-71*p + (63-4 if p == 13 else 124)
    require(needed > available, 'capacity')
    return needed, available


def arithmetic():
    tri = lambda i: i*(i+1)//2
    require(min(tri(r)+tri(62-r) for r in range(16, 47)) == 992, 'mass')
    for r in range(16, 47):
        tau = tri(r)+tri(62-r)-992
        if tau < 24:
            for i in range(1, r+1):
                require(tau + (r-i+1)*(tri(i-1)+2-i) >= 24, 'small excess')
    require(2*60+24//2-8 >= 124, 'large excess')


def verify(data):
    arithmetic()
    expected = profiles()
    require([r[:3] for r in data] == [[p, s, t] for p, s, t in expected], 'inventory')
    result = []
    for p, s, t, proofs in data:
        rows = bounds.low_rows(p, s, t)
        targets = list(guards(p, s, t))
        require([name for name, _ in proofs] == [name for name, _ in targets], 'guards')
        gaps = [verify_sum(rows+[1-q], terms) for (_, q), (_, terms) in zip(targets, proofs)]
        code = '/'.join(''.join(map(str, v)) for v in (s, t))
        result.append((p, code, len(gaps), min(gaps), *counts(p, s, t)))
    return result


if __name__ == '__main__':
    results = verify(json.loads((HERE/'size79.json').read_bytes()))
    for p, code, n, gap, needed, cap in results:
        print(f'p={p} {code} guards={n} min_constant={gap} needed={needed} cap={cap}')
    print('PASS_UPPER78_STEP')
