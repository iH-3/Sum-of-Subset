"""Measure the strength of the progression test on two archived failed 81-point candidates."""
import json,sys,hashlib
from decimal import Decimal
from pathlib import Path
def longest(A):
    best=(1,0,0)
    for a in A:
        for b in A:
            if b<=a or 2*a-b in A:continue
            d=b-a
            t=2
            while a+d*t in A:t+=1
            best=max(best,(t,a,d))
    return best
def measure(A):
    V={0}
    for a in A:V|={a+x for x in V}
    P={x+y for x in A for y in A}
    F={x+y for x in P for y in P}
    return dict(n=len(A),longest=list(longest(A)),missing=len(V-F),first=min(V-F),last=max(V-F))
def extract(root):
    sys.path.insert(0,str(root/'verification/upper80/continuation_20261025'))
    from check_physical_candidate import actual_sets,saved_point
    records=[]
    for name in ('physical_core_mip','guarded_realization_mip'):
        path='results/2026-10-25/upper80/'+name+'.json'
        data=(root/path).read_bytes()
        _,A,_=actual_sets(saved_point(json.loads(data,parse_float=Decimal)))
        records.append(dict(path=path,sha256=hashlib.sha256(data).hexdigest(),A=sorted(A),result=measure(A)))
    return records
if __name__=='__main__':
    if len(sys.argv)>1:print(json.dumps(extract(Path(sys.argv[1]).resolve()),indent=2))
    else:
        for row in json.loads(Path(__file__).with_name('probes.json').read_text()):
            z=measure(set(row['A']))
            if z!=row['result']:raise ValueError(row['path'])
            print(row['path'],z)
