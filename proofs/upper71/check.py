"""Exact certificates closing the four size-72 cases. No optimization is used."""
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
import importlib.util
from io import StringIO
from itertools import combinations_with_replacement as multisets
import json
import lzma
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from finish71 import check_gaps, goals

spec = importlib.util.spec_from_file_location('prior72', HERE.parent/'size72/check.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
from ends import require, verify_sum
from cuts import above, prove

ROOTS = ((12, 27), (13, 27), (13, 28), (14, 27))
LARGE = (35, 36, 44, 52, 60, 68, 76, 84, 92, 100)
SMALL = (32, 34, 36, 38, 40)
DEPTHS = ('M', 'N', 'B', 'A', 'R')


def inherit():
    # The output of the old verifier is checked too. The new proof consumes
    # its actual row systems, never the printed ranges or a saved solver state.
    output = StringIO()
    with redirect_stdout(output):
        leaves = prior.verify(*prior.primary())
    require((prior.HERE/'result.txt').read_text(encoding='utf-8').endswith(output.getvalue()),
            'parent replay')
    return leaves


def window(v, o, mode, key):
    """Points marked U are available only at x > U_v."""
    require(type(mode) is int and mode in (0, 3, 4) and key in DEPTHS, 'window')
    centers = [v.a, v.b, v.c]
    points = [(x, False) for x in v.fixed]
    if mode == 0:
        require(key == 'N', 'unused depth')
        return centers, v.uend, points
    end = v.kap-getattr(o, key)-1
    if mode == 4:
        centers.append(v.kap)
        end += o.h
    digits = [o.c, o.b, o.a] + above(o, key)
    for i, j, k in multisets(range(len(digits)), 3):
        if mode == 4 and j == 0 and k >= 3:
            continue
        points.append((o.L-digits[i]-digits[j]-digits[k], True))
    if mode == 4:
        points.extend((v.kap+x, True) for x in v.outer)
    return centers, end, points


def cut(w, args):
    h, mode, key, i, j, left, right = args
    require(type(h) is int and h in (0, 1), 'direction')
    v, o = w.both[h]
    zs, hi, ps = window(v, o, mode, key)
    n = len(zs)
    require(type(i) is type(j) is int and 0 <= i <= j <= n, 'cut indices')
    require(left in (*DEPTHS, 'C') and right in (*DEPTHS, 'C') and (i or left != 'C'),
            'cut depth')
    guards = []
    if i == 0:
        lo = v.M+getattr(v, left)
    else:
        lo = zs[i-1]+(0 if left == 'C' else getattr(v, left))
    if j < n:
        new = zs[j]-(0 if right == 'C' else getattr(o, right))-1
        guards.append(new-hi)
        hi = new

    limit = 'R' if left == 'C' else left
    if left == 'C':
        guards.append(v.M+v.R-lo)
    ps.extend((x+y, False) for x, y in multisets(above(v, limit), 2))
    cost = 0
    for k, z in enumerate(zs):
        if k < i:
            if left == 'C' and k == i-1:
                cost += v.r+4
                if k:
                    guards.append(zs[k-1]+v.R-z)
                continue
            offsets = above(v, limit)
        elif k >= j:
            if right == 'C' and k == j:
                cost += o.r+4
                if k+1 < n:
                    guards.append(o.R+z-zs[k+1])
                continue
            offsets = [-x for x in above(o, 'R' if right == 'C' else right)]
        else:
            cost += 56
            offsets = above(v, 'R') + [-x for x in above(o, 'R')]
        ps.extend((z+x, k == 3) for x in offsets)

    return hi-lo-cost, guards, [(x-lo, hi+1-x, x-v.uend) if extra else (x-lo, hi+1-x)
                                for x, extra in ps]


def apply(w, steps, stats):
    for args, guards, exclusions in steps:
        demand, goals_, offsets = cut(w, args)
        prior.old.guards(w, goals_, guards)
        last = -1
        for k, side, proof in exclusions:
            require(type(k) is int and last < k < len(offsets), 'label index')
            require(type(side) is int and 0 <= side < len(offsets[k]), 'exclusion type')
            prove(w, offsets[k][side], proof)
            stats['joint'] += int(side == 2)
            last = k
        w.le(demand, len(offsets)-len(exclusions))
        stats[args[1]] += 1


def close(w, node, stats):
    steps, proof = node
    apply(w, steps, stats)
    verify_sum(w.rows, proof, opposite=False)
    stats['closed'] += 1


def restrict(w, h, start):
    """The first interval has no lower endpoint and the last has no upper endpoint."""
    v, o = w.both[h]
    w.le(o.M+h, v.M)
    if start == 35:
        w.le(v.M, 35)
    else:
        w.le(start, v.M)
        if start != 100:
            w.le(v.M, start+7)


def branch(w, h, start, node, stats, final):
    restrict(w, h, start)
    if len(node) == 2:
        close(w, node, stats)
        return
    steps, proof, children = node
    require(proof is None and len(children) == len(SMALL), 'smaller maximum inventory')
    apply(w, steps, stats)
    for low, entry in zip(SMALL, children, strict=True):
        u = deepcopy(w)
        other = u.both[h][1]
        if low > 32:
            u.le(low, other.M)
        if low < 40:
            u.le(other.M, low+1)
        stats['small'] += 1
        if len(entry) == 2:
            close(u, entry, stats)
        else:
            more, proof, bounds = entry
            require(proof is None and h == 0 and w.p in (12, 13), 'gap lemma scope')
            apply(u, more, stats)
            prior.old.guards(u, goals(u), bounds)
            final.append((w.p, start, low))
            stats['gaps'] += 1


def verify(w, rank, boxes, data):
    require(w.d == 64 and w.high_ends and boxes[0][1] < 55, 'parent conditions')
    special, req, shared, orientation, reverse, groups = data
    stats, final = Counter(), []
    # The parent proves completeness first for E, then for D and A.
    for v, o in w.both:
        w.le(v.w, 0)
    if w.p == 14:
        # Before proving L_s >= 3c_s use the old, more permissive rules.
        u = deepcopy(w)
        u.le(u.s.L+1, 3*u.s.c)
        steps, proof = special
        for entry in steps:
            prior.old.apply(u, entry, prior.rule)
        verify_sum(u.rows, proof, opposite=False)
        stats['early'] = len(steps)
        w.le(3*w.s.c, w.s.L)
    else:
        require(special is None, 'extra preliminary split')
    prior.old.guards(w, [3*v.c-v.L for v, o in w.both], req)
    apply(w, shared, stats)
    h = int(rank == 28)
    v, o = w.both[h]
    if (w.p, rank) in ((13, 28), (14, 27)):
        require(reverse is None, 'unexpected reverse')
        prior.old.guards(w, [o.M+h-v.M], orientation)
    else:
        require(h == 0 and orientation is None, 'orientation')
        u = deepcopy(w)
        u.le(u.s.M+1, u.t.M)
        close(u, reverse, stats)
    require(len(groups) == len(LARGE), 'larger maximum inventory')
    for start, node in zip(LARGE, groups, strict=True):
        branch(deepcopy(w), h, start, node, stats, final)
    return stats, final


def read(p, rank):
    with lzma.open(HERE/f'p{p}r{rank}.json.xz', 'rt', encoding='ascii') as f:
        return json.load(f)


def finish(leaves):
    require(sorted((w.p, r) for w, r, boxes in leaves) == list(ROOTS), 'root inventory')
    print('P rank early U T3 T4 joint smaller closed gaps')
    total = []
    for w, r, boxes in sorted(leaves, key=lambda t: (t[0].p, t[1])):
        stats, final = verify(w, r, boxes, read(w.p, r))
        total.extend(final)
        print(w.p, r, *(stats[k] for k in ('early', 0, 3, 4, 'joint', 'small', 'closed', 'gaps')))
    require(total == [(12, 36, 32), (12, 44, 32), (13, 44, 34)], 'terminal inventory')
    print('PASS_SIZE72_ENDS')
    print('T maxima tuples first_gap both_gaps')
    print(*check_gaps())
    print('PASS_UPPER71_STEP')


if __name__ == '__main__':
    if sys.argv[1:] == ['--with-size72']:
        prior.numerical()
        finish(prior.verify(*prior.primary()))
    else:
        require(len(sys.argv) == 1, 'unknown option')
        finish(inherit())
