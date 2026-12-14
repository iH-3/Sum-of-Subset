"""Exact finite arithmetic for the proof route, Python 3.10+, no dependencies.
This program does not enumerate all feasible sets or validate the old descent.
"""
from itertools import combinations_with_replacement, product
from math import comb

def require(ok, what):
    if not ok:
        raise ArithmeticError(what)

def T(i):
    return i*(i+1)//2

def f(i):
    return 1+(i+1)**2//4

def extreme():
    # Score of each of the 110 fixed labels in the eight gap coordinates.
    labels={}
    for col in range(8):
        gap=[int(j==col) for j in range(8)]
        P,Q=([sum(gap[i:start+4]) for i in range(start,start+4)] for start in [0,4])
        for sign,X,Y in [('+',P,Q),('-',Q,P)]:
            L,c,b,a=X
            tail=X+[-i for i in Y]
            lam=L-c-b-a
            alpha=c-b-a
            beta=alpha+c-L
            def put(name,v):
                labels.setdefault(sign+name,[]).append(v)
            for i,j in combinations_with_replacement(range(8),2):
                put('C%d%d'%(i+1,j+1),lam+tail[i]+tail[j])
            for i in range(1,8):
                put('U%d'%(i+1),alpha+tail[i])
                put('V%d'%(i+1),beta+tail[i])
            for i,v in enumerate((b-a,2*b-c-a,c+b-L-a,2*b-L-a,3*b-L-c-a),1):
                put('F%d'%i,v)
    require(len(labels)==110 and all(len(x)==8 for x in labels.values()),'label inventory')
    # Templates from the appendix of main@df85115 reports/research_report.tex
    fixed=['+C25 -C25','+C58 -C58','+U6 -U6','+V6 -V6']
    mirrors=['+C48 +F3','+C77 +F4','+C15 +F1 -C55','+C26 -C57 -V4',
             '+C35 +V3 -C46','+C36 +U4 -U5','+C44 +U8 +F5',
             '+C45 +V8 -C67','+C47 +V7 +F2','+C56 +V2 -C66','+C68 +U3 -V5']
    groups=fixed+mirrors+[s.translate(str.maketrans('+-','-+')) for s in mirrors]
    used=set()
    for group in groups:
        names=group.split()
        for name in names:
            require(name not in used,group)
            used.add(name)
        coeff=[sum(t) for t in zip(*(labels[n] for n in names))]
        require(max(coeff)<=0 and min(coeff)<0,group)
    require(len(groups)==26,'fixed losses')
    high = {sign+'C1'+str(i) for sign in '+-' for i in range(1,5)}
    require(high <= labels.keys() and not high & used,'separate high labels')
    return len(labels)-len(groups)+1

def coarse(d,t,q):
    a=d-t
    return (q-2)*(2*a-1)+q*((a-4)**2//4-11)-2*t*a-t*(t+1)-18*d-85

def planar(m,h):
    cap=24*(m+9)+77
    extra=sum(m-2*j*h-2 for j in range(1,5)) if h<=4 else 0
    return 1+T(m)-m*(h-1)//2+(f(h)-1-h)*(m-h+1)+extra-cap

def parity(d,t,p,r):
    q=t-p
    s=d-9-r
    # X consists of E and 4-p,4-q other points on the two sides.
    a=r+4-p
    b=s+4-q
    take=max(4-b,min(2,a))
    u,v=a-take,b-(4-take)
    require(min(u,v)>=0 and u+v==d-t-5,'rank')
    # Original layers (p,q), then reflected one (p-1,q+1).
    # Only q original negative singletons are demanded on the second layer.
    loss=(p*r if p<=2 else 0)+(q*s if q<=2 else 0)
    loss+=((p-1)*r if p-1<=2 else 0)+(q*s if q+1<=2 else 0)
    if q==0:
        loss+=(2*p-1)*s
    bonus=2*(1+min(r,s)) if t==8 else 0
    return (2*(T(u)+T(v)-11)-2-2*t*(8-t)-(d-8)-loss+bonus
            -t*(t+1)-18*d-85)

def prefix_dp(k):
    # Maximize the sum of x_i - 2 min(x_i, i-1). At most two of each value.
    old={0:0}
    for x in range(1,k-1):
        new={}
        for j,z in old.items():
            for count in range(min(2,k-j)+1):
                if count:
                    z+=x-2*min(x,j+count-1)
                if j+count not in new or z>new[j+count]:
                    new[j+count]=z
        old=new
    return old[k]

def check_dp():
    # Independent small controls by unordered enumeration.
    for k in range(4,11):
        opt=max(sum(x-2*min(x,i) for i,x in enumerate(seq))
                for seq in combinations_with_replacement(range(1,k-1),k)
                if all(seq[j]<seq[j+2] for j in range(k-2)))
        require(opt==prefix_dp(k),('prefix',k))

def support(A):
    F={0}
    for x in A:
        F|={t+x for t in F}
    return F

def sumset(X,Y):
    return {x+y for x in X for y in Y}

def control(m):
    A=set(range(-m,m+1))|{s*j*m for s,j in product((-1,1),(3,5,7,23))}
    D=set(range(-m,m+1))
    O=A-D
    F=support(D)
    G=support(O)
    full=sumset(F,G)
    AA=sumset(A,A)
    missing=full-sumset(AA,AA)
    # Evaluate the section test by grouping equal outer sums.
    V={0}
    sets=[V]
    for _ in range(4):
        V=sumset(V,D)
        sets.append(V)
    union=set()
    for j in range(5):
        offsets={sum(c) for c in combinations_with_replacement(sorted(O),j)}
        union|=sumset(offsets,sets[4-j])
    require(union==sumset(AA,AA) and full==support(A),'section identity')
    via={g+z for g in G for z in F if g+z not in union}
    require(via==missing and len(missing)==(0 if m==31 else 32),'control')
    return len(A),len(full),len(missing)

def interior_control():
    D=set(range(-25,26))
    Y={s*j for j,s in product((75,125,225,600),(-1,1))}
    A=D|Y
    P=sumset(A,A)
    covered=sumset(P,P)
    actual=support(A)
    Q=sum(y for y in Y if y>0)
    outer_targets={s*(Q+z) for s in [-1,1] for z in support(D) if z>0}
    require(len(A)==59 and Q==1025 and len(outer_targets)==650,'interior setup')
    require(outer_targets<=covered,'outermost test')
    require(actual==set(range(-1350,1351)),'complete subset sums')
    require(actual-covered=={s*j for s in [-1,1] for j in range(1001,1025)},'interior')
    return len(A),len(actual),len(actual-covered)

def main():
    require(extreme()==85,'constant')
    check_dp()
    print('110 labels, 26 disjoint negative groups. Prefix DP controls passed.')
    print('n  d  plane  q>=t+1  q>=4  q=3,t<=7  q=3,t=8  q2,t<=2  q2,t>=3')
    count=0
    per_t={t:[] for t in range(3,9)}
    for d in range(64,74):
        m=d-9
        require(1+T(m)>22*d+115,'signs')
        par=[]
        for t in range(3,9):
            for p in range((t+1)//2,min(t,4)+1):
                for r in range(1,m):
                    z=parity(d,t,p,r)
                    par.append(z)
                    per_t[t].append(z)
                    count+=1
        margins=(min(planar(m,h) for h in range(1,m-1)),
                 min(coarse(d,t,t+1) for t in range(1,10)),
                 min(coarse(d,t,4) for t in range(1,9)),
                 min(coarse(d,t,3) for t in range(1,8)),
                 coarse(d,8,3)+8*(d-8)-2,
                 min(coarse(d,t,2) for t in (1,2)), min(par))
        require(min(margins)>0,(d,margins))
        print(d+8,d,*[str(x).rjust(i) for x,i in zip(margins,(5,7,6,8,8,8,8))])
    print('Parity cases:',count,'minimum margins by t:',{t:min(z) for t,z in per_t.items()})
    print('Controls (n, subset sums, missing):',control(31),interior_control(),control(32))
    print('PASS. Scope: finite arithmetic and controls, no global bound improvement.')
if __name__=='__main__':
    main()
