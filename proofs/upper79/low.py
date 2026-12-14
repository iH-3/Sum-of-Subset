"""The 79-element lower end. Verify which fixed losses persist past zero."""
from itertools import combinations_with_replacement

from bounds import var
from prefix import require


def groups():
    labels = {}
    for v, o in (('s', 't'), ('t', 's')):
        def tail(z):
            a = var('a'+z)
            b = a+var('g'+z)
            c = b+var('h'+z)
            return [c+var('d'+z), c, b, a]

        L, c, b, a = tail(v)
        Z = [0, L, c, b, a] + [-x for x in tail(o)]
        for i, j in combinations_with_replacement(range(1, 9), 2):
            labels[v+'C'+str(i)+str(j)] = L-c-b-a+Z[i]+Z[j]
        for i in range(2, 9):
            labels[v+'U'+str(i)] = c-b-a+Z[i]
            labels[v+'V'+str(i)] = 2*c-b-a-L+Z[i]
        for i, z in enumerate((b-a, 2*b-c-a, c+b-L-a, 2*b-L-a, 3*b-L-c-a), 1):
            labels[v+'F'+str(i)] = z

    pairs = ['sC25 tC25', 'sC58 tC58', 'sU6 tU6', 'sV6 tV6']
    one_side = ['sC77 sF4', 'sC15 sF1 tC55', 'sC26 tC57 tV4', 'sC35 sV3 tC46',
                'sC36 sU4 tU5', 'sC45 sV8 tC67', 'sC56 sV2 tC66', 'sC68 sU3 tV5']
    templates = pairs + one_side + [g.translate(str.maketrans('st', 'ts')) for g in one_side]
    used = {v+'C1'+str(i) for v in 'st' for i in range(1, 5)}
    require(len(labels) == 110 and used <= labels.keys(), 'fixed labels')
    for template in templates:
        names = template.split()
        for name in names:
            require(name not in used, 'repeated label')
            used.add(name)
        # Sum after adding a_v to each occurrence on side v.
        row = sum(labels[k]+var('a'+k[0]) for k in names)
        require(all(c <= 0 for c in row.values()), 'extended fixed loss')
    require(len(templates) == 20, 'fixed groups')


def verify_low():
    groups()
    tri = lambda x: x*(x+1)//2
    ranks = [r for r in range(1, 62) if tri(r)+tri(62-r) <= 1088]
    require(min(ranks) == 22, 'low rank')
    # 4d+13=297 for d=71, hence M_o <= 296+937+2-T_r-T_(61-r).
    margin = min(tri(r+4)+tri(r)+tri(61-r)-1235 for r in ranks)
    require(margin == 149 and tri(26) > 236, 'endpoint or extension')
    for p, w, rank, lead, gap in ((12, 2, 22, 179, 181), (13, 4, 18, 106, 108),
                                  (14, 8, 16, 31, 33)):
        G = 71*p+85
        ranks = [r for r in range(1, 62) if tri(r)+tri(62-r) <= G+149+w]
        require(min(ranks) == rank, 'rank')
        if p in (13, 14):
            center = min(tri(r+4) - 292 - G + tri(r) + tri(62-r) + 1 - w for r in ranks)
            require(center == (109 if p == 13 else 34), 'central overlap')
        if p <= 13:
            room = min(tri(r+4)+tri(r)+tri(61-r)-G-296-w for r in ranks)
            require(room == (149 if p == 12 else 61), 'hull for p<=13')
        require(992+62+68-1-4-w-71*p-84 == lead, 'leading contribution')
        require(992+62-2-72-w-71*(p-2)-84-3 == gap, 'outer spacing')
        require(tri(rank+4) >= gap > 22+w, 'high or retained')
    target = 992-18-2*2
    capacity = 12*71+110-8-20+2*14+6
    require(target == 970 and capacity == 968, 'extended capacity')
    print(f'n=79 p<=12 groups=20 margin={margin} targets={target} capacity={capacity}')
