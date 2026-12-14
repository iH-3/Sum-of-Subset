"""Concrete regression for clipped source copies inside the leading sumset."""
import json,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from exact_geometry import leading_clip_density_rows
from verify_easy_certificates import need

def verify():
    rng=random.Random(803);cases=rows=0
    for rank in (7,14,25,29,31,32):
        for trial in range(6):
            point={};sources={}
            for s,n in [('s',rank),('t',64-rank)]:
                core=sorted(rng.sample(range(1,n+10),n));R=core[-1]
                tails=[R+x for x in sorted(rng.sample(range(1,55),4))]
                sources[s]=core+tails
                point.update({'R'+s:R,'M'+s:tails[-1],'S'+s:sum(core+tails),'t'+s:sum(core)-n*(n+1)//2,'x'+s:R-n,'X'+s:1,'g'+s:1})
                for i in (1,2):point['coreR'+str(i)+s]=core[-i-1]
                for name,x in zip('abce',tails):point[name+s]=x-R
            point['rank_k']=32-rank
            for s,o in [('s','t'),('t','s')]:
                D=[0,*sources[s],*[-x for x in sources[o]]];DD={x+y for x in D for y in D};S=point['S'+s]
                for endpoint in (1+2*point['M'+o],S-2*point['M'+s]):
                    for delta in (-30,-10,-1,0,1,10,30):
                        lam=endpoint+delta;ell=sum(not 1<=lam+x<=S for x in DD)
                        if ell>72:continue
                        point['d'+s]=lam+2*(point['M'+s]+point['X'+s])+point['g'+s];point['ell'+s]=ell
                        for center in (lam+point['M'+s],lam-point['M'+o]):
                            need(sum(not 1<=center+x<=S for x in D)<=ell,'embedded copy loss domination')
                        for hi in {ell,min(72,ell+5),72}:
                            for row,bound,label in leading_clip_density_rows(s,hi,0,25,True):
                                need(sum(v*point[k] for k,v in row.items())<=bound,'embedded clipping density');rows+=1
                        cases+=1
    need(cases>500,'adequate actual leading samples')
    return dict(status='PASS_LEADING_DENSITY_REGRESSION_NOT_GLOBAL_PROOF',cases=cases,rows=rows)

if __name__=='__main__':print(json.dumps(verify(),indent=2))
