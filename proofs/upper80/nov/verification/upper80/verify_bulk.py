"""Independent standard-library replay of the conditional uniform proof packets.

Reports missing/open models explicitly. It does not prove structural
applicability or report an improved global bound.
"""
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter
import sys,json,hashlib,importlib.util
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import uniform_system as u
from verify_easy_certificates import consequence,need
spec=importlib.util.spec_from_file_location('bulk_forest_checker81',ROOT/'verification/upper81/exact.py')
ex=importlib.util.module_from_spec(spec);spec.loader.exec_module(ex)
CHECKED=set()

def plane_rows(st,Z,j,e,positive,kmax,table):
    out=[]
    for name,status in st.items():
        if status!=1:continue
        s=name[-1];o='t' if s=='s' else 's'
        for typ in 'lu':
            side=s if typ=='l' else o;rank=32 if side=='s' else 32+kmax
            for joint in [False,True]:
                excess=-14 if positive else 0;minimum=62 if joint and positive else 0
                args=(rank,j,excess,e,0,72,minimum);key=','.join(map(str,args))
                need(key in table,'missing plane table');pp=table[key]
                stamp=(key,tuple(tuple(p) for p in pp))
                if stamp not in CHECKED:
                    cap=496-73*j-excess;vertices=[]
                    for clip in range(0,min(72,cap-e-minimum)+1):
                        for de,ta in [(e+clip,minimum),(cap-minimum,minimum),(e+clip,cap-e-clip)]:
                            error=(Q(0) if clip<=68-rank else Q(ta,69-clip)) if clip<69 else Q(651-73*j-excess-de)
                            vertices.append((clip,de,ta,error))
                    for p in pp:
                        need(len(p)==5 and all(type(v) is int for v in p) and p[3]>0,'plane syntax')
                        need(p[0]<=p[3] and p[2]<=0,'endpoint relaxation monotonicity')
                        need(vertices and all(sum(a*b for a,b in zip(p[:4],v))<=p[4] for v in vertices),'plane vertex failure')
                    CHECKED.add(stamp)
                for kc,dc,tc,ec,rhs in pp:
                    row=u.m.add((-ec if typ=='l' else ec,Z[name]),(kc-ec,{typ+name:1}),(dc,{'delta':1}),
                        (tc,{'ts':1,'tt':1} if joint else {'t'+side:1}),(ec if side=='s' else -ec,{'rank_k':1}))
                    if typ=='u':row=u.m.add((1,row),(-ec,{'S'+s:1}))
                    out.append((row,rhs-ec*(37 if typ=='l' else 36),'exact endpoint plane'))
    return out

def replay(rec,st,table,require_closed=True,return_state=False,initial=None):
    (names,rows,eqs),edges,ret,Z,forms,kmax=initial if initial is not None else u.build(st,rec['j'],rec['positive'])
    low=set();high=set();e=0;constants={};closed=False
    for step in rec['trace']:
        need(not closed,'step after final');kind=step['kind']
        if kind=='endpoints':
            need(step['e']==e,'unproved endpoint credit')
            rows.extend(plane_rows(st,Z,rec['j'],e,rec['positive'],kmax,table))
        elif kind in ('low','high'):
            name=step['label'];need(name in forms and name not in low|high,'fixed label')
            if kind=='low':
                row=forms[name];consequence(step['certificate'],rows,eqs,row,False)
                rows.append((row,0,'proved LOW'));low.add(name)
            else:
                row=u.m.add((-1,forms[name]),(1,{'Ss' if '+' in name else 'St':1}))
                consequence(step['certificate'],rows,eqs,row,True)
                rows.append((row,0 if 3 in st.values() else -1,'proved HIGH'));high.add(name)
        elif kind=='credit':
            ee=len(low)+len(high)-sum(bool(set(g)&low) for g in u.m.GROUPS)
            need(step['value']==ee and ee>e,'credit count');e=ee
            rows.append((u.m.add((1,{'ells':1,'ellt':1}),(1,{'D'+n:1 for n in ret}),(-1,{'delta':1})),-e,'proved credit'))
            rows.append(({'LS':1,'LT':1,'delta':-1},-e,'proved block credit'))
        elif kind=='forest':
            need(step['e']==e,'forest credit');cc={int(i):v for i,v in step['constants'].items()}
            need(all(constants.get(i,0)>=v for i,v in cc.items()),'unproved forest constant')
            rows.append(ex.forest(edges,ret,step['edges'],step['roots'],e,cc))
        elif kind=='compression':
            i,k,source=step['edge'],step['k'],step['source']
            need(type(i) is int and 0<=i<len(edges) and type(k) is int and 0<=k<12 and source in ('core','source'),'compression syntax')
            target=u.m.add((1,{'ts':1,'tt':1} if source=='core' else {'TD':1}),(-k-1,edges[i][2]))
            consequence(step['certificate'],rows,eqs,target)
            constants[i]=max(constants.get(i,0),(65 if source=='core' else 73)-k)
            rows.append((target,-1,'proved compression'))
        else:
            need(kind=='final','unknown step');consequence(step['certificate'],rows,eqs);closed=True
    need(closed if require_closed else not closed,'incorrect terminal state')
    if return_state:return dict(names=names,rows=rows,eqs=eqs,edges=edges,ret=ret,Z=Z,forms=forms,kmax=kmax,low=low,high=high,e=e,constants=constants)
    return len(rec['trace'])

def main():
    patterns={j:[*u.m.patterns(j),*u.m.partial_patterns(j)] for j in range(1,7)}
    expected={(j,i,p) for j in range(1,7) for p in ([False,True] if j<6 else [False]) for i in range(len(patterns[j]))}
    need(len(expected)==4654,'root catalogue census')
    from packet_io import packet_bytes
    braw=packet_bytes(HERE/'all_base_exact.json');base=json.loads(braw);closed=set();steps=0;inventory=set()
    for rec in base['records']:
        key=rec['j'],rec['index'],rec['positive'];need(key in expected and key not in inventory,'base root');inventory.add(key)
        (names,rows,eqs),*_=u.build(patterns[rec['j']][rec['index']],rec['j'],rec['positive'])
        consequence(rec['certificate'],rows,eqs);closed.add(key);steps+=1
    base_open=set()
    for item in base['open']+base['failed']:
        key=tuple(item);need(key in expected and key not in inventory,'base open inventory');inventory.add(key);base_open.add(key)
    praw=packet_bytes(HERE/'bulk_exact.json');packet=json.loads(praw);proved=set()
    for rec in packet['records']:
        key=rec['j'],rec['index'],rec['positive'];need(key in base_open and key not in proved,'bulk root');proved.add(key)
        steps+=replay(rec,patterns[rec['j']][rec['index']],packet['planes'])
    pending=set()
    for item in packet['open']:
        key=tuple(item);need(key in base_open and key not in proved|pending,'bulk open inventory');pending.add(key)
    closed|=proved
    result=dict(status='PASS_PARTIAL_EXACT_MODELS_NOT_UPPER80',catalogue_roots=4654,base_inventory_complete=inventory==expected,
        base_certificates=len(base['records']),bulk_certificates=len(proved),closed_roots=len(closed),remaining_roots=len(expected-closed),steps=steps,
        base_sha256=hashlib.sha256(braw).hexdigest(),bulk_sha256=hashlib.sha256(praw).hexdigest())
    print(json.dumps(result,indent=2));(HERE/'bulk_verification.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
