"""Finite regression of the universal integer-interval four-tail argument."""
from itertools import combinations
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from exact_geometry import fringe_threshold_rows
from verify_easy_certificates import need

def verify():
    cases=rows=0
    for a,b,c,e in combinations(range(1,31),4):
        B=len({x+y for x in (a,b,c,e) for y in (a,b,c,e) if x+y>e})
        point=dict(as_=a,bs=b,cs=c,es=e,Bs=B);point['as']=point.pop('as_')
        for lower in (5,6,8,9,10):
            if B<lower:continue
            for row,rhs,label in fringe_threshold_rows('s',lower):
                need(sum(value*point[name] for name,value in row.items())<=rhs,'four-tail interval capacity');rows+=1
        cases+=1
    need(cases==27405,'quartet census')
    return dict(status='PASS_TAIL_THRESHOLD_REGRESSION_NOT_GLOBAL_PROOF',quartets=cases,rows=rows)

if __name__=='__main__':print(json.dumps(verify(),indent=2))
