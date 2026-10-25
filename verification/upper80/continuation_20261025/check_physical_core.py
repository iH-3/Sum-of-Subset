"""New exhaustive actual-set controls; never invokes old suites/searches."""
from pathlib import Path
import sys,json,itertools
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'verification/upper80'))
import physical_core as pc,model as m
out=ROOT/'results/2026-10-25/upper80/physical_core_controls.json'
if out.exists():print('REUSE_COMPLETED_PHYSICAL_CORE_CONTROLS');raise SystemExit()
sets=checks=sentinels=0
for rank in range(1,9):
 for core in itertools.combinations(range(1,rank+5),rank):
  defects=[core[rank-q-1]-(rank-q) for q in range(rank)]+[0]*5
  phi=min([rank,*[x+rank-2*i for i,x in enumerate(core,1)]])
  sentinels+=phi==rank
  for offsets in ([1,2,3,4],[1,3,5,11],[4,7,9,20]):
   source=[*core,*[core[-1]+x for x in offsets]];n=len(source)
   for weight in (1,2,3,7,10):
    actual=min([weight*n,*[weight*(n-i)+x-i for i,x in enumerate(source,1)]])
    q=pc.quantities(rank,defects,list(offsets),weight)
    m.need(q['core']==list(core) and q['tau']==sum(core)-rank*(rank+1)//2 and q['xi']==core[-1]-rank,'Actual core reconstruction')
    m.need(q['phi']==phi and q['source_phi']==min([n,*[x+n-2*i for i,x in enumerate(source,1)]]),'Actual canonical minima')
    m.need(q['chi']==actual,'Common core weighted truncation')
    checks+=1
  sets+=1
rejected=0
for args in [(0,[],[1,2,3,4],1),(2,[0,1],[1,2,3,4],1),(2,[2,-1],[1,2,3,4],1),(2,[2,1,1],[1,2,3,4],1),(2,[2,1],[1,1,3,4],1),(2,[2,1],[1,2,3,4],True)]:
 try:pc.quantities(*args)
 except ValueError:rejected+=1
 else:raise ValueError('Accepted malformed physical core')
result=dict(status='PASS_NEW_PHYSICAL_CORE_IDENTITIES',actual_cores=sets,weighted_checks=checks,sentinel_cores=sentinels,rejected=rejected,global_upper_bound_certified=False)
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
