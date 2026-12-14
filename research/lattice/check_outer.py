"""Exact finite steps of the outer-integrality and 80-point proofs.

Python 3.10+, standard library. No historical certificate search.
"""
from itertools import combinations, combinations_with_replacement as multisets, product
from math import comb


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def tri(k):
    return k * (k + 1) // 2


def f(k):
    return 1 + (k + 1)**2 // 4


def rise(j):
    return max(j - 1, (3*j - 8)//2)


def prefix_floor(m, i, x):
    # If x_i >= x, either there is no mark later, or we start at
    # the last such mark. Repeated absolute values occur at most twice.
    lower = f(i)
    for j in range(i + 1, m + 1):
        normal = lower + min(x + (j-i)//2, rise(j))
        lower = min(normal, 2*f(j-1))
    return lower


def dense_floor(m):
    # A prefix of length 24 also gives a diagonal deduction. It is
    # carried on ordinary steps and discarded on restarting at a mark.
    score = f(24)+28
    for j in range(25,m+1):
        score = min(score+min(25+(j-25)//2,rise(j)),2*f(j-1))
    return score


def consecutive(mask, length):
    # Bit i survives iff i through i+length-1 were all set.
    size = 1
    while 2*size <= length:
        mask &= mask >> size
        size *= 2
    return bool(mask & (mask >> (length-size)))


def seed():
    count = 0
    for sub in combinations(range(1, 25), 13):
        mask = 1
        for x in sub:
            mask |= mask << x
        need(consecutive(mask, 92), ("seed", sub))
        count += 1
    need(count == comb(24, 13) == 2496144, "seed inventory")
    # Use only 91 points in the subsequent inequalities.
    need(91 + f(12)-1 == 133 and 133+f(48)-f(25) == 564, "interval extension")
    return count


def fringe():
    # For u>=11 the trivial 6 and 10 suffice for the excess and
    # 2*pi-u. For 2*B-u use u>=12. Larger c are handled in the paper.
    worst = [-100]*3
    for u in range(3, 12):
        for a in range(1, (u+1)//2):
            b = u-a
            if a >= b:
                continue
            for c in range(b+1, 2*b+1):
                p = len({x+y for x, y in multisets((a,b,c), 2) if x+y>c})
                for e in range(c+1, 2*c+1):
                    B = len({x+y for x, y in multisets((a,b,c,e), 2) if x+y>e})
                    need(p <= u, "triple fringe")
                    worst = [max(x,y) for x,y in zip(worst,(2*p-u,2*B-u,p+B-u))]
    need(worst == [4,8,5], ("fringe",worst))
    return worst


def high_counts(omit):
    # Positions 0..3 denote L,c,b,a, and 4..7 the opposite magnitudes.
    # A missing tail slot is bounded by M. The target has three
    # remaining positive tails and one M. Only strict excess matters.
    base = [i for i in range(4) if i != omit]
    def exceeds(row):
        return any(sum(i<=j for i in row)>sum(i<=j for i in base) for j in range(4))
    return [tuple(row for row in multisets(range(8), k) if exceeds(row))
            for k in (2,3,4)]


def shifted():
    # One-sided case. Remove a, b, or c respectively. Ignore the
    # residue tests except for the obligatory exclusions in the paper.
    counts = []
    for j in (3,2,1):
        pairs, triples, labels = high_counts(j)
        expected = ((0,0),) if j>1 else ((0,0),(0,1),(1,1))
        need(pairs == expected, ("two inner terms", j))
        if j>1:
            eligible = [t for t in triples if not (t[:2]==(0,0) and t[2]>j)
                        and t != (0,1,2)]
        else:
            eligible = [t for t in triples if sum(i<=1 for i in t) % 2 == 1]
        counts.append((len(eligible), j+1, len(labels)))
    need(counts == [(6,4,69),(9,3,89),(6,2,117)], ("shift",counts))
    return counts


def fixed_half(p, q):
    total = 0
    for side, opposite in ((p,q),(q,p)):
        L,c,b,a = side
        tail = side + tuple(-x for x in opposite)
        alpha, beta = c-b-a, 2*c-b-a-L
        labels = [x+y for x,y in multisets(tail,2)]
        labels += [v+t for v in (alpha,beta) for t in tail[1:]]
        labels += [b-a,2*b-c-a,c+b-L-a,2*b-L-a,3*b-L-c-a]
        need(len(labels)==55, "fixed inventory")
        total += sum(x%2==0 for x in labels)
    return total


def two_sides():
    q = (0,0,1,1)
    fixed = []
    for pair in combinations(range(4),2):
        p = tuple(int(i in pair) for i in range(4))
        fixed.append(fixed_half(p,q))
        _, triples, labels = high_counts(3)
        flags = q+p
        def odd(row):
            return sum(flags[i] for i in row)%2
        need(sum(map(odd,triples))==4 and sum(map(odd,labels))==32,
             ("half-class shift",pair))
    need(fixed == [58,59,59,59,59,58], ("halves",fixed))
    return fixed


def support(seq):
    s = {0}
    for x in seq:
        s |= {a+x for a in s}
    return s


def sharp_example(d):
    r,s = (d-9)//2,(d-8)//2
    D = [0]
    for sign,k in ((1,r),(-1,s)):
        D.extend(sign*i for i in range(1,k+4))
        D.append(sign*(k+d+1))
    K = len({a+b for a in D for b in D})
    need(len(set(D))==d and K==4*d-7 and
         len(support(D))-2*K==f(d-9)-2*d-8, ("sharp",d))


def row(d):
    m = d-9
    B = f(m)-2*d-8
    H = max(B-1,10*d+67,1093 if d==72 else 0)
    C = H+6*d-8
    margin = [dense_floor(m)-C, prefix_floor(m,48,125)-C]
    margin.append(f(m-1)+564-C)
    width = 564+f(m)-f(48)
    large = f(m-1)-6*(d-1)+8+width-2*d-H
    one = f(d-3)-1-(12*d+157)
    rank = min(1+tri(r-4)+tri(d-5-r)-2*d-8-10*d-60
               for r in range(5,d-5) if tri(r-1)<=4*d+32)
    checks = [*margin, large, one, rank, (d-4)**2//4-11-12*d-111,
              f(d-1)-14*d-111, B-8*d-111, B-9*d-67, 4*d+32-(3*d+69)+1]
    need(min(checks)>0, ("margin",d,checks))
    sharp_example(d)
    return d+8, B, C, *margin, large, one, rank


def short_prefix():
    # p, x_11 bound, holes, radius of E, radius of D
    cases = [(11,6,0,36,185),(12,7,2,110,259),(13,8,4,184,333),(14,10,6,258,407)]
    for p,t,holes,R,M in cases:
        G = 72*p+85
        cap = G+152
        need(prefix_floor(63,11,t+1)>cap, ("short prefix",p))
        need(cap+holes-f(62)==R and G+holes+301-f(62)==M, ("radius",p))
        count, worst, kept = 0, 0, 0
        patterns = set()
        for counts in product(range(3),repeat=t):
            if sum(counts)!=11:
                continue
            seq = [i for i,n in enumerate(counts,1) for _ in range(n)]
            mask = 1
            for x in seq:
                mask |= mask << x
            need(consecutive(mask,37), ("short run",seq))
            count += 1
            # Holes in the lower half and their reflections are the only
            # holes. Extending the central interval cannot add new ones.
            low = tuple(i for i in range(sum(seq)//2+1) if not (mask>>i)&1)
            width = sum(seq)+1-2*(low[-1]+1 if low else 0)
            need(width>=37 and mask.bit_length()-mask.bit_count()==2*len(low),
                 ("central interval",seq))
            full = int(seq[-1] == seq[-2])
            min_mass = sum(seq) + sum(seq[-1]+(j+full)//2 for j in range(1,53))
            if min_mass > cap+2*len(low)-1:
                continue
            kept += 1
            patterns.add(low)
            worst = max(worst,2*len(low))
        need(kept==[1,27,445,2420][p-11], ("mass filter",p))
        need(len(patterns)==[1,2,6,20][p-11], ("low holes",p))
        if p==12:
            need(patterns=={(),(1,)}, "12-translate holes")
        need(worst==holes and count==[6,77,504,8350][p-11], ("short table",p))
        need(37+f(25)-f(11)>=124 and 37+f(48)-f(11)>=564, "extension")
        print("p=%d  x11<=%d  rows=%d  kept=%d  holes<=%d  E<=%d  D<=%d" % (p,t,count,kept,worst,R,M))


def endpoint():
    # Non-negative slack <=4. r=rank in E. Theta>=148 and h<=7.
    need(11*72+85==877 and 877+2*72+8==1029, "80 cap")
    need(all(tri(r)+tri(63-r)>1028 for r in range(64) if r not in range(30,34)),
         "80 core ranks")
    need(2*72+1+10-148==7 and 2*72+1+32-148==29, "h and U")
    need(148-18==130 and 63-7+1==57, "jumps")
    # Conservative bounds, keeping C_s,C_t symbolic with positive
    # coefficients. M_v=R_v+c_v+j_v. Compare with S_v.
    high = 2*30+6*30+4*3+3*3+3*130+2*57+12-tri(33)-4-29
    joint = 4*63+4*6+5*130+2*57+18-1028-29
    need(high>0 and joint>0, ("high labels",high,joint))
    return high,joint


def main():
    print("Thirteen-term seeds:",seed(),"fringe maxima:",fringe())
    print("Shifted capacities:",shifted(),"fixed half classes:",two_sides())
    print(" n    B     C   x25   x48   last   tail   one   both")
    for d in range(64,74):
        print("%2d %4d %5d %5d %5d %6d %6d %5d %6d" % row(d))
    short_prefix()
    print("80-point high-label margins:", endpoint())
    print("PASS_OUTER_ARITHMETIC")


if __name__ == "__main__":
    main()
