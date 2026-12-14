"""Independent standard-library replay of the new finite research claims.

PASS here does NOT mean N<=80. It checks density, profile inference, the H5
extension arithmetic, and conditional high-hole scalar consequences only.
"""
from pathlib import Path
from itertools import combinations
from fractions import Fraction
import json,hashlib,copy

HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def T(r):return r*(r+1)//2

def density10():
    total=0
    for prefix in combinations(range(1,23),12):
        xs=prefix+(23,);bits=1
        for x in xs:bits|=bits<<x
        S=sum(xs);holes=[x for x in range(S+1) if not(bits>>x&1)]
        lower=[x for x in holes if 2*x<S]
        need(len(lower)<=10 and all(1<=x<=20 for x in lower),'beta10 lower holes')
        need(holes==sorted(lower+[S-x for x in lower]),'beta10 central support')
        total+=1
    need(total==646646,'beta10 exhaustive family')
    # At every inductive step r>=14, the minimum old total joins the
    # two guaranteed central intervals. The difference then increases.
    need(T(13)-(14+5*10+1)>0,'beta10 induction base inequality')
    return total

def profile(r,cap,h,branches,enhanced):
    need([x['k'] for x in branches]==[None,*range(3,r)],'profile branch coverage')
    count=0;extras=0
    for br in branches:
        k=br['k'];start=4 if k is None else k+1;D=cap-r+(3 if k is None else k)
        initial=[0]*(r-start+1)
        if k is not None:initial[0]=T(k)-k-1
        states=br['states']
        need(br['start']==start and br['D']==D and states[0]==initial,'profile initial state')
        for before,after in zip(states,states[1:]):
            need(sum(before)<=D and len(before)==len(after)==len(initial),'profile dimensions/budget')
            for p,(old,new) in enumerate(zip(before,after)):
                need(type(new) is int and new>=old,'profile monotonicity')
                if new==old:continue
                i=start+p;b=new
                need(i>=b+5 if b<=10 else i>=2*b+5,'density/inverse threshold')
                need(T(i)>=6*b,'improved bridge span')
                basic=2*b<h
                strengthened=enhanced and h>=15 and b<=9 and 14<=i<=38 and 8*i-44+r-i+sum(before[p+1:])>cap
                need(basic or strengthened,'hole exclusion license')
                extras+=not basic
                for j in range(i+1,r+1):
                    U=D-sum(before)+before[j-start]
                    need(T(j-2)-1>U,'strict first offscale threshold')
                    need(T(j-1)-5*b>j+U+1,'strict improved bridge threshold')
                count+=1
        need(sum(states[-1])>D,'strict terminal contradiction')
    return count,extras

def dense_h5():
    minima={r:[10**9,10**9] for r in range(14,39)}
    total=0;accepted=0
    for q in range(10):
        for mask in range(1<<(2*q)):
            l=mask.bit_count()
            if l>q:continue
            total+=1;dp=[False]*(2*q+1);dp[0]=True
            low=[]
            for x in range(1,2*q+1):
                if mask>>(x-1)&1:low.append(x);continue
                for z in range(2*q,x-1,-1):dp[z]|=dp[z-x]
            holes=sum(not x for x in dp)
            if holes<3:continue
            accepted+=1
            for r in minima:
                M=r+q;tail=q-l
                if M-tail<=2*q:continue
                deleted=set(low)|set(range(M-tail,M))
                values=[x for x in range(1,M+1) if x not in deleted]
                need(len(values)==r and values[-1]==M,'compressed dense family')
                mu=sum(values)-T(r)-2*holes
                rho=mu+2-2*(q+1+(M%2==0))
                minima[r][0]=min(minima[r][0],mu);minima[r][1]=min(minima[r][1],rho)
    need(total==207861 and accepted==72752,'H5 exhaustive low patterns')
    for r,(mu,rho) in minima.items():need(mu>=3*r-11 and rho>=3*r-25,'H5 dense bound')
    source=json.loads((HERE/'low_hole_dense.json').read_text())
    need(all(minima[r]==[source['rows'][str(r)]['mu'],source['rows'][str(r)]['rho']] for r in minima),'independent H5 minima')
    # Complete finite ranges in the analytic last-small-increment proof.
    margins=[]
    for r in range(18,39):
        need(10*(r-13)>=3*r-11 and 8*(r-13)-8>=3*r-25,'H5 no-small-increment branch')
        for j in range(14,r):
            for ycap in (10*j-7*r-2,8*j-5*r-16):
                need(T(j-1)>ycap,'H5 scale one')
                for m in range(j,r):
                    v=T(m)-45-(m+1+ycap);need(v>0,'H5 endpoint propagation');margins.append(v)
    return dict(patterns=total,accepted=accepted,minimum_bridge_margin=min(margins))

def main():
    density=density10();end=json.loads((HERE/'endpoint_profiles.json').read_text())
    need([x['a'] for x in end]==list(range(9,33)),'endpoint directions')
    upgrades=extras=0
    for rec in end:
        c=rec['claim'];r=c['r'];R=c['rho_cap']
        bound=R+2*r-2
        for g in range(2,11):
            if R<(g-1)*(r-14):bound=min(bound,R+4*g-2+2*(R//(g-1)))
        need(bound==c['mu_cap'],'flexible inverse mass cap')
        u,x=profile(r,bound,c['H']+1,c['branches'],False);upgrades+=u;extras+=x
    claims=json.loads((HERE/'enhanced_profiles.json').read_text())
    need([(x['h'],x['r']) for x in claims]==[(h,r) for h in (15,17,21,49) for r in range(15,50)],'enhanced profile coverage')
    for c in claims:
        need(c['rho']==c['mu']+2-2*c['r'],'elementary paired defect floor')
        u,x=profile(c['r'],c['mu']-1,c['h'],c['branches'],True);upgrades+=u;extras+=x
    bad=copy.deepcopy(claims[0]);bad['branches'].pop()
    try:profile(bad['r'],bad['mu']-1,bad['h'],bad['branches'],True)
    except ValueError:pass
    else:raise ValueError('coverage negative control accepted')
    h5=dense_h5();pf={(c['h'],c['r']):c for c in claims};bands=[]
    for h,hi in [(15,16),(17,20),(21,48)]:
        mu=min(pf[h,r]['mu']+pf[h,64-r]['mu'] for r in range(15,50));rho=mu-124
        Hcap=646-rho-136+4*hi
        coremin=min(T(r)+(r-32)**2 for r in range(15,50))
        width=-1097+3*73+Fraction(3,2)*(mu+rho)-3*hi
        need(coremin>Hcap and width>0 and mu+h>423,'conditional bounded high-hole exclusion')
        bands.append(dict(h=[h,hi],mu=mu,rho=rho,Hcap=Hcap,width=str(width)))
    tail=[]
    for r in range(15,50):
        s=64-r;I=(r-32)**2;mu=pf[49,r]['mu']+pf[49,s]['mu'];rho=mu-124
        zmax=646-I-73-rho
        for o in (r,s):
            lower=o+4+(pf[49,o]['mu']+zmax+o-1)//o
            margin=-1097+4*I+3*73+Fraction(3,2)*(mu+rho)-3*zmax+lower
            need(margin>0,'conditional unbounded-hole width');tail.append(margin)
    result=dict(status='PASS_NEW_LEMMAS_ONLY_NOT_UPPER80',beta10_sets=density,
                endpoint_directions=len(end),enhanced_profiles=len(claims),upgrades=upgrades,
                finite_H15_upgrades=extras,H5=h5,high_hole_bands=bands,tail_width_margin=str(min(tail)),
                remaining='No complete size-81 structural reduction, finite catalogue coverage, or exact LP certificates.')
    raw=json.dumps(result,sort_keys=True,separators=(',',':')).encode();result['sha256']=hashlib.sha256(raw).hexdigest()
    (HERE/'verification.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
