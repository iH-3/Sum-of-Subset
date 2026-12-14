"""Exact interpolation and activity-catalogue audit; no optimizer imports."""
import sys,json,hashlib,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(HERE))
import uniform_system as u
from verify_easy_certificates import need

def verify():
    spec=importlib.util.spec_from_file_location('retained_activity81',ROOT/'verification/upper81/model.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    counts=[];representatives=[];actual=0
    for j in range(1,7):
        full=list(u.m.patterns(j));partial=list(u.m.partial_patterns(j))
        need(full==list(old.patterns(j)) and partial==list(old.partial_patterns(j)),'retained activity catalogue')
        counts.append([j,len(full),len(partial)])
        representatives.append((j,full[0]))
        if partial:representatives.append((j,partial[0]))
        for positive in ([False,True] if j<6 else [False]):
            for k in range(26):
                for W in (range(1,8) if positive else [0]):
                    if k*k+(58+4*W if positive else 0)<=496-73*j+2*W:
                        actual+=len(full)+len(partial)
    need(u.m.residue_patterns()==old.residue_patterns(),'residue catalogue')
    n=0;rows_checked=0
    for j,st in representatives:
        for positive in ([False,True] if j<6 else [False]):
            (_,rr,ee),*rest=u.build(st,j,positive);kmax=rest[-1]
            for k in range(kmax+1):
                for W in (range(1,8) if positive else [0]):
                    if k*k+(58+4*W if positive else 0)>496-73*j+2*W:continue
                    _,direct_rows,direct_eqs=u.m.build(st,j,32-k,None,w=2*W)
                    point={'rank_k':k,'rank_I':k*k,'hole_W':W}
                    for uniform,direct in [(rr,direct_rows),(ee,direct_eqs)]:
                        for (r,b,label),(ar,ab,alabel) in zip(uniform,direct):
                            body={x:v for x,v in r.items() if x not in point and v}
                            need(body=={x:2*v for x,v in ar.items() if v},'interpolation coefficients')
                            need(b-sum(r.get(x,0)*v for x,v in point.items())==2*ab and label==alabel,'interpolation right-hand side')
                            rows_checked+=1
                    n+=1
    return dict(status='PASS_EXACT_PARAMETERIZATION',catalogue=counts,actual_parameter_roots=actual,
                representative_parameter_systems=n,rows_checked=rows_checked)

if __name__=='__main__':
    result=verify();result['sha256']=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()
    (HERE/'parameterization_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
