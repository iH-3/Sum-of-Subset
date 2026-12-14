"""New exact inventory and actual-set controls for the compact model."""
from pathlib import Path
from itertools import combinations_with_replacement
from random import Random
import sys,json
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'verification/upper80'))
import full_cover as fc,model as m
out=ROOT/'results/2026-10-25/upper80/compact_trimmed_controls.json'
if out.exists():print('REUSE_COMPLETED_COMPACT_TRIMMED_CONTROLS');raise SystemExit()
# A group multiset is independent of the nested outer/source catalogue.
actual={};points=[*fc.tails(),*fc.outer()]
for selected in combinations_with_replacement(range(17),4):
 q=selected.count(0);centre=m.add(*[(1,points[i-1]) for i in selected if i])
 a=m.add((1,centre),(-q,{'Rt':1}));b=m.add((1,centre),(q,{'Rs':1}))
 actual[selected]=(a,b)
seen=set()
for root,child in fc.leaves():
 outer=fc.roots()[root];tails=fc.children(root)[child] if child>=0 else ();q=4-len(outer)-len(tails)
 selected=tuple(sorted([0]*q+[1+i for i in tails]+[9+i for i in outer]));m.need(selected not in seen,'Unique compact group multiset');seen.add(selected)
 for a,b in zip(actual[selected],fc.interval(root,child)):m.need(all(v==0 for v in m.add((1,a),(-1,b)).values()),'Exact compact/catalogue affine endpoints')
m.need(seen==set(actual) and len(seen)==4845,'Complete compact group inventory')
rng=Random(80261025);checks=0;improvements=0
for trial in range(120):
 sides=[];ranks=[]
 for side in range(2):
  rank=rng.randrange(10,23);core=sorted(rng.sample(range(1,rank+20),rank));offsets=sorted(rng.sample(range(1,130),4));sides.append(core+[core[-1]+x for x in offsets]);ranks.append(rank)
 D={0,*sides[0],*(-x for x in sides[1])};K=len({a+b for a in D for b in D});previous=None
 for keep in range(9):
  cap=1
  for values,rank in zip(sides,ranks):
   bulk=values[rank-keep-1];M=values[-1];peeled=values[rank-keep:]
   cap+=M+bulk+sum(a+b>M+bulk for a,b in combinations_with_replacement(peeled,2))
  m.need(K<=cap,'Complete physical removed-point upper bound')
  if previous is not None and cap<previous:improvements+=1
  previous=cap;checks+=1
result=dict(status='PASS_NEW_COMPACT_AND_TRIMMED_IDENTITIES',group_multisets=len(seen),actual_sources=120,source_capacities=checks,strict_successive_improvements=improvements,global_upper_bound_certified=False)
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
