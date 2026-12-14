"""Replay ONLY the missing zero-hole root, using the repository's own raw rows.
Run: python -I -S -B last_root.py /path/to/baseline /path/to/november
"""
import collections, hashlib, itertools, gzip, json, sys
from pathlib import Path
def need(ok,why):
    if not ok: raise ValueError(why)
def sha(b):
    return hashlib.sha256(b).hexdigest()
repo, november = (Path(p).resolve() for p in sys.argv[1:3])
rv=repo/'verification/upper80'
nv=november/'verification/upper80'
sys.path.insert(0,str(rv))
import model, record_pool
sys.path.insert(0,str(nv))
import verify_advanced as V
import verify_owner_inventory
need(V.u.m is model and Path(model.__file__).resolve()==rv/'model.py','wrong model')
with gzip.open(repo/'data/upper80_last_root_incremental_frontier_20261024.json.gz') as f:
    ctl,=(x['checkpoint']['record'] for x in record_pool.unpack(json.load(f))['checkpoints'] if x['name']=='j4_zero_robust_source_joint_resume')
st=next(itertools.islice(model.patterns(4),142,None))
need(st==ctl['st'] and ctl['j']==4 and ctl['positive'] is False and not ctl.get('limits'),'wrong root domain')
need(model.is_ownerless(st) and 3 not in st.values(),'integrality')
with gzip.open(nv/'advanced_complete.json.gz') as f:raw=f.read()
h=sha(raw)
need(h=='9da78858ea7e321d4d8c953204eadb4b76fe30a9f823993ae9402eb585c2b155','wrong source')
pack=json.loads(raw);del raw
rec,=(r for r in pack['records'] if (r['j'],r['index'],r['positive'])==(4,142,False))
planes=pack['planes'];del pack
need(all(rec['base'][k]==rec[k] for k in ('j','index','positive')),'base shape')
need(verify_owner_inventory.verify()['certificates']==136,'slot inventory')
state=V.initialize(rec['base'],st,planes)
need(state['bounds']['rank_k']==(0,14) and state['bounds']['hole_W']==(0,0),'ranges')
counts=collections.Counter();kinds=collections.Counter();slacks=[]
def visit(n,tree,depth=0):
    counts['nodes']+=1
    counts['depth']=max(counts['depth'],depth)
    for step in tree['trace']:
        V.step_replay(n,step,planes)
        kinds[step['kind']]+=1
    need(not {'open','reflection'}.intersection(tree),'disallowed terminal')
    if 'final' in tree:
        need('children' not in tree and 'split' not in tree,'ambiguous leaf')
        margin=V.consequence(tree['final'],n['rows'],n['eqs'])
        need(margin>0,'nonpositive margin')
        slacks.append(margin);counts['leaves']+=1
        return
    need(len(tree['children'])==2,'missing child')
    counts['splits']+=1
    row=tree['split']['row'];cut=tree['split']['cut']
    need(type(cut) is int and set(row)<=set(n['names']) and all(type(c) is int for c in row.values()),'split')
    for child,d in zip(tree['children'],[1,-1]):
        sub=V.clone_state(n)
        V.append(sub,{k:d*v for k,v in row.items()},cut if d==1 else -cut-1,'integer split',False)
        visit(sub,child,depth+1)
initial_rank=state['bounds']['rank_k']
visit(state,rec['tree'])
need(counts['leaves']==1319 and counts['splits']==1318,'tree inventory')
print(json.dumps(dict(result='PASS_ROOT_4_142_ZERO_ONLY',raw_model_sha256=sha((rv/'model.py').read_bytes()),
                     trace_sha256=h,pattern=st,initial_ranks=initial_rank,ranks=state['bounds']['rank_k'],counts=counts,
                     kinds=kinds,min_unscaled_margin=min(slacks),tree_steps_and_terminals=sum(kinds.values())+len(slacks)),indent=2))
