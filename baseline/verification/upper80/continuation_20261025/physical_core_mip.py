"""Discovery only: a common integer core realizes every truncation quantity.

No infeasibility from this floating-point optimizer is a proof certificate.
Saved premises are consumed directly, without repeating old searches/replays.
"""
from pathlib import Path
import sys,json,time,math,hashlib
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'verification/upper80'))
import numpy as np
from scipy.sparse import csr_matrix
from scipy.optimize import milp,Bounds,LinearConstraint
import scipy.optimize._highspy._core as hc
import full_cover as fc,exact,model as m,modular
folder=ROOT/'.work/upper80/next81';output=ROOT/'results/2026-10-25/upper80/physical_core_mip.json'
if output.exists():print('REUSE_FINISHED_PHYSICAL_CORE_DIAGNOSTIC',flush=True);raise SystemExit()
p=json.loads((folder/'j4_zero_robust_source_joint_resume.json').read_text());names=list(p['names']);oldnames=list(names)
rows=[];seen=set();bounds={n:[0.,math.inf] for n in names};integral={n:n in modular.INTEGER_NAMES for n in names}
def row(a,b,equality=False):
 divisor=math.gcd(abs(b),*(abs(v) for v in a.values())) or 1
 a={k:v//divisor for k,v in a.items() if v};b//=divisor;key=(equality,tuple(sorted(a.items())),b)
 if key in seen:return
 seen.add(key);rows.append((a,b if equality else -math.inf,b))
for a,b,label in p['system_rows']:row(a,b)
for a,b,label in p['system_eqs']:row(a,b,True)
def matrix():
 ids={n:i for i,n in enumerate(names)};rr=[];cc=[];vv=[];lo=[];hi=[]
 for i,(a,l,u) in enumerate(rows):
  scale=max([1,*map(abs,a.values())]);lo.append(l/scale);hi.append(u/scale)
  for n,v in a.items():rr.append(i);cc.append(ids[n]);vv.append(v/scale)
 return csr_matrix((vv,(rr,cc)),shape=(len(rows),len(names))),np.array(lo),np.array(hi)
A,lo,hi=matrix();h=hc._Highs();h.setOptionValue('output_flag',False);h.setOptionValue('threads',1);h.setOptionValue('solver','simplex')
lp=hc.HighsLp();lp.num_col_=len(names);lp.num_row_=len(rows);lp.col_cost_=np.zeros(len(names));lp.col_lower_=np.zeros(len(names));lp.col_upper_=np.full(len(names),np.inf);lp.row_lower_=lo;lp.row_upper_=hi
lp.a_matrix_.format_=hc.MatrixFormat.kRowwise;lp.a_matrix_.start_=A.indptr;lp.a_matrix_.index_=A.indices;lp.a_matrix_.value_=A.data;h.passModel(lp)
start=time.monotonic();upper={}
for i,n in enumerate(names):
 if i:h.changeColCost(i-1,0)
 h.changeColCost(i,-1);h.run()
 if h.getModelStatus()!=hc.HighsModelStatus.kOptimal:raise ValueError('Unbounded physical premise '+n)
 # These discovered bounds are not certified; all downstream output is diagnostic.
 upper[n]=math.ceil(h.getSolution().col_value[i]+1e-6)+1;bounds[n][1]=upper[n]
print('NEW_BOUNDS',len(upper),'seconds',round(time.monotonic()-start,2),flush=True)
def variable(n,hi,integer=True):
 names.append(n);bounds[n]=[0.,float(hi)];integral[n]=integer;return n
def select(prefix,count):
 out=[variable(prefix+str(i),1) for i in range(count)];row({n:1 for n in out},1,True);return out
def implication(a,b,selector):
 # Numerically discovered finite box; independently certify bounds before proof use.
 big=max(0,math.ceil(sum(v*bounds[n][int(v>0)] for n,v in a.items())-b))
 row(m.add((1,a),(big,{selector:1})),b+big)
ks=select('choose_rank_',13)
row(m.add((1,{'rank_k':1}),(-1,{n:i for i,n in enumerate(ks)})),0,True)
row(m.add((1,{'rank_I':1}),(-1,{n:i*i for i,n in enumerate(ks)})),0,True)
for side,sign in [('s',-1),('t',1)]:
 ds=[variable('defect_'+side+'_'+str(q),162) for q in range(44 if side=='t' else 32)]
 for q,n in enumerate(ds):
  row(m.add((1,{n:1}),(-162,{b:1 for k,b in enumerate(ks) if q<32+sign*k})),0)
  if q+1<len(ds):row({ds[q+1]:1,n:-1},0)
 row(m.add((1,{'t'+side:1}),(-1,{n:1 for n in ds})),0,True)
 row({'x'+side:1,ds[0]:-1},0,True)
 phi='phicore'+side
 candidates=[({'rank_k':sign},32)]+[({n:1},q) for q,n in enumerate(ds)]
 choices=select('min_core_'+side+'_',len(candidates))
 for (a,b),chosen in zip(candidates,choices):
  row(m.add((1,{phi:1}),(-1,a)),b)
  implication(m.add((1,a),(-1,{phi:1})),-b,chosen)
 # The minimum on the four appended points and the same actual core.
 source_candidates=[({'phicore'+side:1},4)]+[({'x'+side:1,off+side:1},c) for off,c in [('a',2),('b',0),('c',-2),('e',-4)]]
 choices=select('min_source_'+side+'_',5)
 for (a,b),chosen in zip(source_candidates,choices):
  row(m.add((1,{'phisource'+side:1}),(-1,a)),b)
  implication(m.add((1,a),(-1,{'phisource'+side:1})),-b,chosen)
 for weight in range(2,11):
  chi='chi'+str(weight)+side
  for q,n in enumerate(ds):row({chi:1,n:-1},weight*(q+4))
  for off,q in [('e',0),('c',1),('b',2),('a',3)]:row({chi:1,'x'+side:-1,off+side:-1},weight*q+q-4)
 for count,choice in zip(range(4,11),select('fringe_'+side+'_',7)):
  implication({'B'+side:1},count,choice);implication({'B'+side:-1},-count,choice)
  for a,b,_ in exact.quartet_rows(side,count):implication(a,b,choice)
for pi,probe in enumerate(p['probes']):
 for node,choice in zip(probe['nodes'],select('target_'+str(pi)+'_',len(probe['nodes']))):
  for guard in fc.containment(probe['target'],tuple(node),probe['width']):implication(guard,0,choice)
A,lo,hi=matrix();form=dict(names=names,rows=rows,bounds=bounds,integral=integral,premise_record=p['record']['$record'],diagnostic_only=True)
raw=json.dumps(form,separators=(',',':'));(folder/'physical_core_mip_input.json').write_text(raw)
print('NEW_PHYSICAL_CORE_MODEL',len(names),len(rows),'elapsed',round(time.monotonic()-start,2),flush=True)
res=milp(np.zeros(len(names)),integrality=np.array([integral[n] for n in names],int),bounds=Bounds([bounds[n][0] for n in names],[bounds[n][1] for n in names]),constraints=LinearConstraint(A,lo,hi),options={'time_limit':180,'mip_rel_gap':0,'presolve':True,'disp':True})
point=None if res.x is None else dict(zip(names,map(float,res.x)))
result=dict(status=int(res.status),message=res.message,point=point,variables=len(names),rows=len(rows),input_sha256=hashlib.sha256(raw.encode()).hexdigest(),premise_record=p['record']['$record'],seconds=time.monotonic()-start,diagnostic_only=True,global_upper_bound_certified=False)
output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='point'}),flush=True)
