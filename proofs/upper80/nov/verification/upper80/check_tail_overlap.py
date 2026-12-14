"""Concrete checks of disjoint tail/core witnesses and rooted union losses."""
import json,random,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from verify_easy_certificates import need

def main():
    rng=random.Random(81002);cases=tests=forests=0
    for r in (7,14,31,32):
        for trial in range(30):
            cores={};tails={}
            for side,n in [('s',r),('t',64-r)]:
                X=list(range(1,n+1)) if trial%3==0 else sorted(rng.sample(range(1,n+1+trial%8),n))
                cores[side]=X;tails[side]=[X[-1]+v for v in sorted(rng.sample(range(1,110),4))]
            E={0,*cores['s'],*[-x for x in cores['t']]};D=E|set(tails['s'])|{-x for x in tails['t']}
            Rs,Rt=cores['s'][-1],cores['t'][-1];h=Rs+Rt+1-len(E)
            def lower(gap):
                positive=[t for t in tails['s'] if -Rt<=t-gap<=Rs]
                negative=[-t for t in tails['t'] if -Rt<=-t+gap<=Rs]
                hits_positive={t for t in positive if t-gap in E}
                hits_negative={t+gap for t in negative if t+gap in E}
                need(not hits_positive&hits_negative,'two witness groups are disjoint')
                need(len(hits_positive)>=len(positive)-h and len(hits_negative)>=len(negative)-h,'at most one failure per hole in each group')
                groups=bool(positive)+bool(negative);q=len(positive)+len(negative)-groups*h
                need(hits_positive|hits_negative<=D&{x+gap for x in D},'actual source intersection witnesses')
                need(len(D&{x+gap for x in D})>=q,'tail/core overlap lower bound')
                return q
            for gap in range(0,180):lower(gap);tests+=1
            DD={x+y for x in D for y in D}
            for _ in range(12):
                # The root is a full leading resource; its first edge
                # uses one actual embedded D anchor. Later edges form a chain.
                lam=rng.randrange(-200,100);anchor=rng.choice(sorted(D));gaps=[rng.randrange(1,150) for _ in range(4)]
                centers=[];center=lam+anchor
                for gap in gaps:center+=gap;centers.append(center)
                S=rng.randrange(50,900);leading={lam+x for x in DD};target=lambda A:{x for x in A if 1<=x<=S}
                union=target(leading)
                for center in centers:union|=target({center+x for x in D})
                ell=len(leading)-len(target(leading));loss=len(DD)+4*73-len(union)
                need(loss>=ell+sum(lower(gap) for gap in gaps),'rooted forest may sum tail/core overlap lower bounds')
                forests+=1
            cases+=1
    result=dict(status='PASS_CONCRETE_TAIL_CORE_OVERLAPS_ONLY',sets=cases,gaps=tests,rooted_forests=forests)
    print(json.dumps(result,indent=2));(HERE/'tail_overlap_samples.json').write_text(json.dumps(result,indent=2))

if __name__=='__main__':main()
