"""New global physical-tail capacities and compact complete four-sum slots.

Starts from the saved base realization, reuses every guarded recipe and new
target from the earlier diagnostic, and adds the stronger count constraints.
Numerical MIP output is discovery only, not a proof of N<=80.
"""
from pathlib import Path
from itertools import combinations_with_replacement
import sys,json,gzip,time,math,hashlib
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'verification/upper80'))
import numpy as np
from scipy.sparse import csr_matrix
from scipy.optimize import milp,Bounds,LinearConstraint
import full_cover as fc,averaged_source as av,model as m
folder=ROOT/'.work/upper80/next81';out=ROOT/'results/2026-10-25/upper80/compact_trimmed_mip.json'
if out.exists():print('REUSE_FINISHED_COMPACT_TRIMMED_DIAGNOSTIC');raise SystemExit()
f=json.loads((folder/'physical_core_mip_input.json').read_text());names=f['names'];rows=f['rows'];bounds=f['bounds'];integral=f['integral'];truth={}
prior=json.loads((ROOT/'results/2026-10-25/upper80/guarded_realization_mip.json').read_text());start=time.monotonic()
def extrema(a):return [sum(v*bounds[n][int((v>0)==u)] for n,v in a.items()) for u in (False,True)]
def row(a,b,eq=False):rows.append((a,b if eq else -math.inf,b))
def variable(prefix,lo=0,hi=1):
 n=prefix+str(len(names));names.append(n);bounds[n]=[lo,hi];integral[n]=True;return n
def imply(a,b,y):
 M=max(0,math.ceil(extrema(a)[1]-b));row(m.add((1,a),(M,{y:1})),b+M)
def condition(a):
 a={k:v for k,v in a.items() if v};d=math.gcd(*(abs(v) for v in a.values())) or 1;a={k:v//d for k,v in a.items()};lo,hi=extrema(a)
 if hi<=0:return True
 if lo>0:return False
 key=tuple(sorted(a.items()))
 if key not in truth:
  y=variable('guard_');truth[key]=y;imply(a,0,y);M=max(0,math.ceil(1-lo));row(m.add((-1,a),(-M,{y:1})),-1)
 return truth[key]
for proof in prior['recipes']:
 (a,b,_),guards=av.derive(proof);conditions=set()
 for g in guards:
  y=condition(g)
  if y is False:break
  if y is not True:conditions.add(y)
 else:
  M=max(0,math.ceil(extrema(a)[1]-b));row(m.add((1,a),(M,{y:1 for y in conditions})),b+M*len(conditions))
# New complete source count: below the two extreme thresholds charge one
# central hull; every remaining sum is a pair of physically removed points.
counts=[]
for keep in range(1,9):
 body={'K':1,'Ms':-1,'Mt':-1};selectors=[]
 for side,sign in [('s',-1),('t',1)]:
  bulk={'ONE':32-keep,'rank_k':sign,f'defect_{side}_{keep}':1};body=m.add((1,body),(-1,bulk))
  points=[{'ONE':32-q,'rank_k':sign,f'defect_{side}_{q}':1} for q in range(keep)]+[{'R'+side:1,off+side:1} for off in 'abce']
  for i,j in combinations_with_replacement(range(len(points)),2):
   # Selected pair must lie strictly above M+bulk. Different pairs may
   # coincide: overcounting is allowed and preserves this upper bound.
   guard=m.add((1,{'M'+side:1}),(1,bulk),(1,{'ONE':1}),(-1,points[i]),(-1,points[j]))
   if extrema(guard)[0]>0:continue
   y=variable('tail_count_');imply(guard,0,y);selectors.append(y)
 body=m.add((1,body),(-1,{y:1 for y in selectors}));row(body,1);counts.append(dict(keep=keep,pairs=len(selectors)))
# Exactly the same 4845-leaf envelope, encoded by four unordered slots.
# Every slot is either one point from a core hull or an actual known point.
known=[*fc.tails(),*fc.outer()];shift=math.ceil(max(abs(z) for a in known for z in extrema(a)))+1
for target in prior['targets']:
 values=[];last=None
 for slot in range(4):
  value=variable('slot_value_',0,2*shift);values.append(value);choices=[variable('slot_choice_') for _ in range(17)];row({y:1 for y in choices},1,True)
  if last is not None:row(m.add((1,{y:i for i,y in enumerate(last)}),(-1,{y:i for i,y in enumerate(choices)})),0)
  last=choices
  imply({value:-1,'Rt':-1},-shift,choices[0]);imply({value:1,'Rs':-1},shift,choices[0])
  for a,y in zip(known,choices[1:]):
   imply(m.add((1,{value:1}),(-1,a)),shift,y);imply(m.add((-1,{value:1}),(1,a)),-shift,y)
 row(m.add((1,{v:1 for v in values}),(-1,target['target'])),4*shift,True)
ids={n:i for i,n in enumerate(names)};rr=[];cc=[];vv=[];lo=[];hi=[]
for i,(a,l,u) in enumerate(rows):
 scale=max([1,*map(abs,a.values())]);lo.append(l/scale);hi.append(u/scale)
 for n,v in a.items():
  if v:rr.append(i);cc.append(ids[n]);vv.append(v/scale)
A=csr_matrix((vv,(rr,cc)),shape=(len(rows),len(names)))
form=dict(names=names,rows=rows,bounds=bounds,integral=integral,trimmed_counts=counts,targets=prior['targets'],recipes=prior['recipes']);raw=json.dumps(form,separators=(',',':')).encode();(folder/'compact_trimmed_input.json.gz').write_bytes(gzip.compress(raw,mtime=0))
print('NEW_GLOBAL_TRIMMED_COMPACT_MODEL',len(names),len(rows),'counts',counts,flush=True)
res=milp(np.zeros(len(names)),integrality=np.array([integral[n] for n in names],int),bounds=Bounds([bounds[n][0] for n in names],[bounds[n][1] for n in names]),constraints=LinearConstraint(A,np.array(lo),np.array(hi)),options={'time_limit':180,'mip_rel_gap':0,'presolve':True,'disp':True})
result=dict(status=int(res.status),message=res.message,point=None if res.x is None else dict(zip(names,map(float,res.x))),variables=len(names),rows=len(rows),input_sha256=hashlib.sha256(raw).hexdigest(),seconds=time.monotonic()-start,diagnostic_only=True,global_upper_bound_certified=False)
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='point'}),flush=True)
