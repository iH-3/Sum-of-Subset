"""Cross-check the bound by fixing the diagonal deduction before optimizing."""
import itertools
import radius as r


def alternate(c, charge):
    # For each cap b, take the last value u zero, one or two times.
    # Dropped prefixes appear as initial states, never in a recursive update.
    best = {}
    for b in (range(65) if charge else (64,)):
        prev = {0:-c}
        for x in range(1,68):
            cur = {}
            for j in range(min(64,2*x)+1):
                if 3*j-4*x-1 > b:
                    continue
                scores = []
                def add(i):
                    return x-c*min(x, max(i-1, 3*i//2-4))
                def seed(i):
                    return (i*x-2*sum(a//2 for a in range(i-1))
                            -2*c*(1+i*i//4))
                if j in prev:
                    scores.append(prev[j])
                if j-1 in prev:
                    scores.append(prev[j-1]+add(j))
                if j-2 in prev:
                    scores.append(prev[j-2]+add(j-1)+add(j))
                if 2 <= j <= 2*(x//2)+1:
                    scores.append(seed(j))
                if 3 <= j <= 2*(x//2)+2:
                    scores.append(seed(j-1)+add(j))
                if scores:
                    cur[j] = max(scores)
                    if j >= 4 and (x == (j-2 if j<16 else j+3)):
                        val = cur[j] - b*charge
                        best[j] = max(best.get(j,val),val)
            prev = cur
    return best


def check_pairs():
    # Finite regression for the short sumset lemma; the paper proves all orders.
    total = 0
    for h in range(3,11):
        def shift(S,t):
            return ((S<<t) | (S>>(h-t))) & ((1<<h)-1)
        for a,b in itertools.combinations(range(1,h),2):
            if a+b == h:
                continue
            for S in range(1,1<<h):
                T = S | shift(S,a)
                U = T | shift(T,b)
                if all(shift(U,t)!=U for t in range(1,h)):
                    total += 1
                    r.require(U.bit_count() >= S.bit_count()+3, (h,a,b,S))
    return total


def main():
    count = check_pairs()
    for args in ((2,2),(1,0),(2,0)):
        r.require(alternate(*args) == r.envelope(*args), ("independent envelope",args))
    print("PASS: three independent tables (61 columns each),", count, "aperiodic controls")


if __name__ == "__main__":
    main()
