"""Supplemental controls. Run locally with python -S -B controls.py."""
from check_route import prefix_dp, require, sumset, support
from math import gcd
from random import Random
rnd=Random(19648)
# Validate the envelope formula with the reverse recurrence (value descending).
for k in range(4,64):
    D={0:0}
    for v in range(k-2,0,-1):
        D={j:max(D[j-w]+sum(v-2*min(v,i-1) for i in range(k-j+1,k-j+w+1))
                        for w in range(3) if j-w in D) for j in range(min(k,2*(k-1-v))+1)}
    require(D[k]==prefix_dp(k),('dp',k))
def odd(Y):
    a,b={0},set()
    for y in Y:
        a,b=a|{x+y for x in b},b|{x+y for x in a}
    return b
def pick(k,lo,hi,step):
    return rnd.sample(range(lo,hi,step),k)
for t in range(3,9):
 for p in range((t+1)//2,min(4,t)+1):
  q=t-p
  for _ in range(350):
    r,s=rnd.randint(1,9),rnd.randint(1,9)
    E=set(pick(r,2,rnd.randint(26,300),2)+[-i for i in pick(s,2,rnd.randint(26,300),2)]+[0])
    Y=pick(p,max(E)+1,max(E)+100,2)+[-i for i in pick(q,-min(E)+1,-min(E)+100,2)]
    Z=Y[1:]+[-Y[0]]
    loss=(p*r if p<=2 else 0)+(q*s if q<=2 else 0)+((p-1)*r if p<=3 else 0)+(q*s if q<=1 else 0)+((2*p-1)*s if q==0 else 0)
    bonus=2*(1+min(r,s)) if t==8 else 0
    got=0
    for U in [Y,Z]:
        subset=odd(U)
        got+=len({z for z in sumset(E,subset) if min(subset)<=z<=max(subset)})
    require(got>=2*len(sumset(E,Y))-len(E)-loss+bonus,(E,Y,got))
for k in range(2,15):
 for _ in range(500):
    xs=sorted([u//2 for u in rnd.sample(range(2,60),k)])
    if gcd(*xs)==1:
        require(len(support(xs))>=1+sum(min(x,i) for i,x in enumerate(xs)),xs)
print('All controls passed.')
