"""Audit the new saved integer countermodel to the relaxation, not old proofs."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'verification/upper80'))
import physical_core as pc,model as m
out=ROOT/'results/2026-10-25/upper80/physical_candidate_audit.json'
if out.exists():print('REUSE_COMPLETED_PHYSICAL_CANDIDATE_AUDIT');raise SystemExit()
f=json.loads((ROOT/'.work/upper80/next81/physical_core_mip_input.json').read_text());p=json.loads((ROOT/'results/2026-10-25/upper80/physical_core_mip.json').read_text())['point'];p={k:round(v) for k,v in p.items()}
for a,l,u in f['rows']:m.need(l<=sum(p[k]*c for k,c in a.items())<=u,'Exact saved candidate row')
D={0};weighted=[]
for side,sign in [('s',1),('t',-1)]:
 r=32-sign*p['rank_k'];ds=[p[f'defect_{side}_{q}'] for q in range(32 if side=='s' else 44)];offs=[p[k+side] for k in 'abce']
 for w in range(1,11):
  actual=pc.quantities(r,ds,offs,w)['chi'];value=p['chi'+str(w)+side]
  if actual!=value:weighted.append(dict(side=side,weight=w,actual=actual,relaxed=value))
 D.update(sign*x for x in pc.realize(r,ds));D.update(sign*(p['R'+side]+x) for x in offs)
result=dict(status='PASS_EXACT_NEW_INTEGER_CANDIDATE_ROWS',rows=len(f['rows']),violations=0,weighted_relaxation_gaps=weighted,original_subset_sum_condition_satisfied=False,required_K=p['K'],actual_source_K=len({a+b for a in D for b in D}),global_upper_bound_certified=False)
m.need(result['required_K']>result['actual_source_K'],'Saved relaxation is not a source realization of K')
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
