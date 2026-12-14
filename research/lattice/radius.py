"""Exact integer checks for the unconditional radius bound, 72 <= n <= 81."""


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def f(k):
    return 1 + (k+1)**2 // 4


def rate(i):
    """Uniform lower bound in a large modulus, except a single off-grid point."""
    return max(i-1, (3*i-8)//2)


def w(i):
    return i-1 if i < 16 else i+4


def loss(k):
    return 5 if k >= 14 else 7


def certify_steps():
    for i in range(2, 65):
        require(w(i) <= rate(i), "working threshold")
        for h in range(2, i+1):
            require(h * max(3, i-2*h+1) >= rate(i), ("periodic",i,h))
        if i >= 5:
            require(1 + i-2 + max(0, (i-2-4+1)//2) >= rate(i), ("aperiodic", i))
    for k in range(65):
        for a in range(k+1):
            b = k-a
            cost = 1 + sum(2 if r >= 6 else 3 for r in (a,b))
            require(1 + a*(a+1)//2 + b*(b+1)//2 - cost >= f(k)-loss(k),
                    ("diagonals",k,a))


def put(table, key, val):
    if key not in table or table[key] < val:
        table[key] = val


def penalty(i,x):
    return max(0,3*i-4*x-1)


def restart(j,x,c):
    # Among j generators all but one are multiples of an integer >= 2.
    # Two copies per value. Relative to x the deficits include 0,0,2,2,...
    return j*x - 2*((j-2)**2//4) - 2*c*f(j-1)


def normal(i,x,c):
    return x - c*min(x,rate(i))


def envelope(c=2, charge=2):
    # States hold an upper bound for S_i - c F_i. b is a guaranteed
    # lower bound for d - Delta(D) from prefixes AFTER the last restart.
    old = {(0,0):-c}
    answers = {}
    for x in range(1,w(64)):
        new = old.copy()
        for (i,b), score in old.items():
            for j in range(i+1,min(i+2,64)+1):
                score += normal(j,x,c)
                b = max(b,penalty(j,x))
                put(new,(j,b),score)
        for j in range(2,min(64, 1+2*(x//2))+1):
            score = restart(j,x,c)
            b = penalty(j,x)
            put(new,(j,b),score)
            # A second copy of the current value is allowed after the jump.
            if j < 64:
                put(new,(j+1,max(b,penalty(j+1,x))),score+normal(j+1,x,c))
        old = new
        for (i,b),score in old.items():
            if i >= 4 and x == w(i)-1:
                put(answers,i,score-charge*b)
    require(set(answers) == set(range(4,65)), "missing prefix")
    return answers


def row(n, bounds):
    m = n-17
    d = n-8
    C = 24*d+77
    # No slow step at all, or a last slow step which doubles a support.
    first = 1+sum(w(i) for i in range(1,m+1))-C
    def ceiling(j):
        return 22*d+77+2*(d-1-j+loss(j))
    jump = min(2*f(k-1) + sum(w(i) for i in range(k+1,m+1)) - ceiling(k-1)
               for k in range(1,m+1))
    sep = min(2*f(k) + sum(w(i) for i in range(k+1,m)) - ceiling(k)
              for k in range(4,m))
    require(min(first,jump,sep)>0, ("failed structural margin",n,first,jump,sep))
    choices = [(w(m)-1,m)]
    for k in range(4,m):
        choices.append((C+1 + bounds[k] - sum(w(i) for i in range(k+1,m)), k))
    R,k = max(choices)
    return n,first,jump,sep,k,R


def mass(n, bounds, holes, gaps):
    m, d = n-17, n-8
    C = 24*d+77
    choices = []
    for k in range(4,m+1):
        if f(k)+sum(w(i) for i in range(k+1,m+1)) > C:
            continue
        R = C+1+bounds[k]-sum(w(i) for i in range(k+1,m)) if k<m else 0
        A = -gaps[k]-1
        for t in range(int(k<m),m-k+1):
            h = holes[k]+1
            if t > 1:
                high = min(C-(t*A+1)//2, (C+(t-1)*R)//t)
                if high < f(k):
                    continue
                h = min(h,high-A)
            if h < 0:
                continue
            by_values = k*(w(k)-1) - (k-1)**2//4 + (m-k)*R
            U = min(C-1+(t+1)*h, by_values)
            choices.append((U,k,t))
    E,_,_ = max(choices)
    q = 4 if d < 67 else 3
    a = d-8
    require((q-2)*(2*a-1) + q*((a-4)**2//4-11) > 16*a+72+18*d+85, "packing")
    return E, (q-1)*E, (2*q-2)*E


def rows():
    certify_steps()
    bounds, holes, gaps = envelope(), envelope(1,0), envelope(2,0)
    return [row(n,bounds) + mass(n,bounds,holes,gaps) for n in range(72,82)]


def main():
    print("n  all_fast  last_jump  separation  worst_k  radius_E  mass_E  radius_D  mass_D")
    for record in rows():
        print("%2d %9d %10d %11d %8d %9d %7d %9d %7d" % record)


if __name__ == "__main__":
    main()
