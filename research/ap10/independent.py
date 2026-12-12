"""Combinatorial and arithmetic checks independent of the affine search."""
from itertools import combinations_with_replacement as multisets
def require(condition,reason):
    if not condition:raise ValueError(reason)
def T(i):
    return i*(i+1)//2

def checks():
    # Distinct named singleton letters Y and a wildcard standing for C.
    # The four comparison letters may be separate actual grid points.
    for g in range(1,10):
        # A comparison letter in C is instantiated as a special singleton.
        # The wildcard accounts for the remaining points of C.
        for mask in range(8):
            v=bin(mask).count("1")
            if g!=4-v and mask:continue
            if not mask and g<4:continue
            alphabet=list(range(11+v))
            wild=g+v
            grid={3-i for i in range(3) if mask>>i&1}|{wild}
            ys=[i for i in alphabet if i not in grid]
            require(len(ys)==10 and 0 in ys,(g,mask))
            must={w for w in multisets(alphabet,4) if any(i<j for j,i in enumerate(w))}
            inventory=[(0,0,x,y) for x,y in multisets(alphabet,2)]
            inventory += [(i,1,1,x) for i in (0,1) for x in alphabet if x!=0]
            inventory += [(0,1,2,2),(0,2,2,2),(1,1,2,2),(1,2,2,2),(2,2,2,2)]
            require(must==set(inventory) and len(must)==len(inventory),('classification',g,mask))
            counts=[sum(all(z in ys for z in w[2:]) for w in inventory[:len(alphabet)*(len(alphabet)+1)//2]),2*len(ys[1:]),5]
            require(sum(counts)==78,'singleton count')
    # All inequalities below are quadratics/linear with positive forward
    # differences beyond the first m. The proof gives bounds for the infinite tail.
    for m in range(62,118):
        cap=27*m+155
        require(T(m-18)>14*m+79 and T(m-9)>14*m+79,'extreme ranks')
        require(3*((m-6)**2-4)>4*cap and (m-1)**2>2*cap,'cosets')
        for v in range(2,7):
            t=m-v
            for b in range(v+2 if v>=4 else 3, v+3):
                l=10-b
                require(l>=2,'external maxima')
                u=8*m-6+(2*l+3)*(m+b)+l*(l+1)+4*(l-1)+11
                require(2*u<t*t,('half step',m,v,b))
            if v>=4:continue
            for r in range(1,t):
                s=t-1-r
                B=1+T(r)+T(s)
                require(2*B+(v-1)*(2*r+1)>cap and 3*B-2*(r+1)>cap,'extra cosets')
                require(r*r+(s+1)**2+1+2*v*r>cap,'odd progressions')
                require(2*(B+(1+v)*(r+1))>cap and 3*B>cap,'continuous support')
    A=set(range(-31,32))|{e*z for z in (93,155,217,713) for e in (1,-1)}
    V={0}
    for x in A: V|={v+x for v in V}
    two={x+y for x in A for y in A}
    four={x+y for x in two for y in two}
    require(len(A)==71 and V==set(range(-1674,1675)) and V<=four,'example')
    print('OK: comparison words, numerical inequalities, 3349 targets')
if __name__=='__main__':checks()
