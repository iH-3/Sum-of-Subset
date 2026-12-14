"""Concrete regression of clipping-threshold contraposition, not a theorem."""
import json
import random
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import exact_geometry as g


def main():
    rng=random.Random(81001);checks=0;refutations=0;cases=0
    for r in (7,15,31,32):
        for excess in (0,1,10):
            core={};tails={};point={'rank_k':32-r}
            for side,n in [('s',r),('t',64-r)]:
                X=list(range(1,n+1)) if excess==0 else sorted(rng.sample(range(1,n+excess+1),n))
                offsets=sorted(rng.sample(range(1,25),4));core[side]=X;tails[side]=[X[-1]+v for v in offsets]
                point.update({'R'+side:X[-1],'x'+side:X[-1]-n,'t'+side:sum(X)-n*(n+1)//2,'M'+side:tails[side][-1],'S'+side:sum(X)+sum(tails[side])})
                point.update({v+side:x for v,x in zip('abce',offsets)})
                for j in (1,2):
                    point['coreR'+str(j)+side]=X[-j-1]
                    point['taildev'+str(j)+side]=X[-j-1]-(n-j)
            D=sorted([0,*core['s'],*tails['s'],*[-x for x in core['t']],*[-x for x in tails['t']]])
            for side in 'st':
                source=D if side=='s' else [-x for x in D];name='test'+side
                for offset in [1-max(source),point['S'+side]-min(source),0,point['S'+side],*[rng.randint(1-max(source),point['S'+side]-min(source)) for _ in range(4)]]:
                    point['center']=offset
                    for typ,count in [('l',sum(offset+x<=0 for x in source)),('u',sum(offset+x>point['S'+side] for x in source))]:
                        point[typ+name]=count
                        for i in sorted({1,4,5,7,36,37,66,68,69,72,max(1,min(72,count)),max(1,min(72,count+1))}):
                            for direction in ('upper','lower'):
                                for krange in ((0,25),(32-r,32-r)):
                                    for row,b,_ in g.inverse_clip_rows(name,typ,i,direction,{name:{'center':1}},*krange,True):
                                        value=sum(v*point[k] for k,v in row.items())
                                        hypothesis=count>=i if direction=='upper' else count<=i-1
                                        if hypothesis and value>b:raise ValueError('invalid necessary clipping row')
                                        if value>=b+1:
                                            refutations+=1
                                            if (count>i-1 if direction=='upper' else count<i):raise ValueError('invalid inverse clipping conclusion')
                                        checks+=1
            cases+=1
    result=dict(status='PASS_CONCRETE_INVERSE_CLIPPING_ONLY',sets=cases,rows=checks,strict_refutations=refutations)
    print(json.dumps(result,indent=2));(HERE/'inverse_clip_samples.json').write_text(json.dumps(result,indent=2))


if __name__=='__main__':main()
