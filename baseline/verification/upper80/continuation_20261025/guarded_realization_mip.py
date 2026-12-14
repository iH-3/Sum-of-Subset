"""Resume a saved physical realization with NEW guarded capacities/targets.

All outputs are discovery diagnostics, never accepted as finite certificates.
No old solve is repeated: the first cuts use the saved feasible point.
"""
from pathlib import Path
import sys,json,math,time,hashlib,gzip
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'verification/upper80'))
import numpy as np
from scipy.sparse import csr_matrix
from scipy.optimize import milp,Bounds,LinearConstraint
import model as m,full_cover as fc,averaged_source as av
folder=ROOT/'.work/upper80/next81';out=ROOT/'results/2026-10-25/upper80/guarded_realization_mip.json'
if out.exists():print('REUSE_FINISHED_GUARDED_REALIZATION',flush=True);raise SystemExit()
f=json.loads((folder/'physical_core_mip_input.json').read_text());names=f['names'];rows=f['rows'];bounds=f['bounds'];integral=f['integral']
point=json.loads((ROOT/'results/2026-10-25/upper80/physical_core_mip.json').read_text())['point'];point={n:round(v) for n,v in point.items()}
recipes=[];targets=[];truth={};used={tuple(sorted((k,v) for k,v in p['target'].items() if v)) for p in json.loads((folder/'j4_zero_robust_source_joint_resume.json').read_text())['probes']};cutkeys=set();start=time.monotonic();cycles=[]
def extrema(a):return [sum(v*bounds[n][int((v>0)==upper)] for n,v in a.items()) for upper in (False,True)]
def row(a,b,eq=False):rows.append((a,b if eq else -math.inf,b))
def binary(prefix):
 n=prefix+str(len(names));names.append(n);bounds[n]=[0,1];integral[n]=True;return n
def imply(a,b,y):
 M=max(0,math.ceil(extrema(a)[1]-b));row(m.add((1,a),(M,{y:1})),b+M)
def canonical(a):
 a={k:v for k,v in a.items() if v};d=math.gcd(*(abs(v) for v in a.values())) or 1;return {k:v//d for k,v in a.items()}
def condition(a):
 a=canonical(a);lo,hi=extrema(a)
 if hi<=0:return True
 if lo>0:return False
 key=tuple(sorted(a.items()))
 if key not in truth:
  y=binary('guard_');truth[key]=y;imply(a,0,y)
  # y=0 forces the integer complement a>=1.
  M=max(0,math.ceil(1-lo));row(m.add((-1,a),(-M,{y:1})),-1)
 return truth[key]
def capacity(proof):
 (a,b,_),guards=av.derive(proof);key=json.dumps(proof,sort_keys=True)
 if key in cutkeys:return False
 conditions=set()
 for g in guards:
  y=condition(g)
  if y is False:return False
  if y is not True:conditions.add(y)
 cutkeys.add(key);M=max(0,math.ceil(extrema(a)[1]-b))
 row(m.add((1,a),(M,{y:1 for y in conditions})),b+M*len(conditions));recipes.append(proof);return True
def target(t,om,sm):
 options=[];seen=set()
 for node in fc.leaves():
  gs=[canonical(g) for g in fc.containment(t,node,1)]
  if any(extrema(g)[0]>0 for g in gs):continue
  gs=[g for g in gs if extrema(g)[1]>0];key=tuple(tuple(sorted(g.items())) for g in gs)
  if key in seen:continue
  seen.add(key);options.append((node,gs))
  if not gs:return False
 choices=[]
 for node,gs in options:
  y=binary('new_target_');choices.append(y)
  for g in gs:imply(g,0,y)
 row({y:1 for y in choices},1,True);targets.append(dict(outer_mask=int(om),source_mask=int(sm),target=t,components=len(options)));used.add(tuple(sorted((k,v) for k,v in t.items() if v)));return True
def solve(seconds):
 ids={n:i for i,n in enumerate(names)};rr=[];cc=[];vv=[];lo=[];hi=[]
 for i,(a,l,u) in enumerate(rows):
  scale=max([1,*map(abs,a.values())]);lo.append(l/scale);hi.append(u/scale)
  for n,v in a.items():
   if v:rr.append(i);cc.append(ids[n]);vv.append(v/scale)
 A=csr_matrix((vv,(rr,cc)),shape=(len(rows),len(names)))
 return milp(np.zeros(len(names)),integrality=np.array([integral[n] for n in names],int),bounds=Bounds([bounds[n][0] for n in names],[bounds[n][1] for n in names]),constraints=LinearConstraint(A,np.array(lo),np.array(hi)),options={'time_limit':seconds,'mip_rel_gap':0,'presolve':True})
status='cycle_budget'
for cycle in range(30):
 ev=lambda a:sum(v*point[k] for k,v in a.items());added=0
 for keep in range(1,5):
  proof,intervals,masses,clusters=av.recipe(point,keep);proof['nonempty_hulls']=True
  for inds in clusters:
   lo=min((intervals[i][0] for i in inds),key=ev);hi=max((intervals[i][1] for i in inds),key=ev)
   if sum(ev(masses[i]) for i in inds)<=ev(hi)-ev(lo)+12:proof['groups'].extend(dict(components=[i],mass=True) for i in inds)
   else:proof['groups'].append(dict(components=inds,lower=lo,upper=hi))
  (a,b,_),guards=av.derive(proof)
  if ev(a)>b+1e-6:
   if any(ev(g)>1e-6 for g in guards):raise ValueError('Unlicensed discovery point')
   added+=capacity(proof)
 # Distinct new target only; no replay or propagation of old target searches.
 candidates=fc.known_candidate(point,used)
 if candidates:
  _,om,sm,t=candidates[0];added+=target(t,om,sm)
 if not added:status='SAT_STRONGER_RELAXATION';break
 remaining=180-(time.monotonic()-start)
 if remaining<=0:status='time_budget';break
 print('NEW_GUARDED_CYCLE',cycle,'new',added,'sources',len(recipes),'targets',len(targets),'variables',len(names),flush=True)
 res=solve(remaining);item=dict(cycle=cycle,status=int(res.status),message=res.message,elapsed=time.monotonic()-start);cycles.append(item);print(json.dumps(item),flush=True)
 snapshot=dict(status='progress',recipes=recipes,targets=targets,cycles=cycles,point=point,diagnostic_only=True,global_upper_bound_certified=False)
 (folder/'guarded_realization_progress.json.gz').write_bytes(gzip.compress(json.dumps(snapshot).encode(),mtime=0))
 if res.status==2:status='BOUNDED_MIP_INFEASIBLE_DISCOVERY';point=None;break
 if res.x is None:status='unknown:'+res.message;break
 point={n:int(round(v)) if integral[n] else float(v) for n,v in zip(names,res.x)}
 if res.status!=0:status='time_budget_with_incumbent';break
finalinput=dict(names=names,rows=rows,bounds=bounds,integral=integral);raw=json.dumps(finalinput,separators=(',',':')).encode();(folder/'guarded_realization_final_input.json.gz').write_bytes(gzip.compress(raw,mtime=0))
result=dict(point_scope="last feasible model before the final newly added constraints" if status.startswith("unknown:") else "saved incumbent",status=status,recipes=recipes,targets=targets,cycles=cycles,point=point,seconds=time.monotonic()-start,input_sha256=hashlib.sha256(raw).hexdigest(),diagnostic_only=True,global_upper_bound_certified=False)
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('recipes','targets','point','cycles')}),flush=True)
