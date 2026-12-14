"""Standard-library exact replay of fixed-label proof traces.

The inventory explicitly includes unproved roots. Never reports N<=80.
"""
from pathlib import Path
import sys,json,hashlib
from collections import Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import uniform_system as u

def need(ok,msg):
    if not ok:raise ValueError(msg)

def consequence(cert,rows,eqs,target=None,strict=True):
    lhs=Counter();rhs=0;seen=set();den=cert['denominator']
    need(type(den) is int and den>0,'denominator')
    for kind,i,w in cert['weights']:
        need(kind in ('r','e') and type(i) is int and type(w) is int and w!=0,'syntax')
        need((kind,i) not in seen and (kind=='e' or w>0),'sign/duplicate');seen.add((kind,i))
        source=rows if kind=='r' else eqs;need(0<=i<len(source),'index')
        row,b,label=source[i]
        need(type(b) is int and all(type(c) is int for c in row.values()),'integer source')
        rhs+=w*b
        for k,v in row.items():lhs[k]+=w*v
    for k,v in (target or {}).items():lhs[k]-=den*v
    need(all(v>=0 for v in lhs.values()) and (rhs<0 if strict else rhs<=0),'invalid consequence')
    return -rhs

def replay(rec):
    st=list(u.m.patterns(rec['j']))[rec['index']]
    (names,rows,eqs),edges,ret,Z,forms,kmax=u.build(st,rec['j'],rec['positive'])
    low=set();high=set();credit=0;closed=False
    for step in rec['trace']:
        need(not closed,'step after final')
        kind=step['kind']
        if kind in ('low','high'):
            name=step['label'];need(name in forms and name not in low|high,'label')
            if kind=='low':
                row=forms[name];consequence(step['certificate'],rows,eqs,row,False)
                rows.append((row,0,'proved LOW'));low.add(name)
            else:
                row=u.m.add((-1,forms[name]),(1,{'Ss' if '+' in name else 'St':1}))
                consequence(step['certificate'],rows,eqs,row,True)
                rows.append((row,0 if 3 in st.values() else -1,'proved HIGH'));high.add(name)
        elif kind=='credit':
            value=len(low)+len(high)-sum(bool(set(g)&low) for g in u.m.GROUPS)
            need(step['value']==value and value>credit,'unproved credit');credit=value
            rows.append((u.m.add((1,{'ells':1,'ellt':1}),(1,{'D'+n:1 for n in ret}),(-1,{'delta':1})),-credit,'proved credit'))
            rows.append(({'LS':1,'LT':1,'delta':-1},-credit,'proved block credit'))
        else:
            need(kind=='final','unknown proof step');consequence(step['certificate'],rows,eqs);closed=True
    need(closed,'no terminal contradiction')
    return len(rec['trace'])

def main():
    raw=(HERE/'easy_exact.json').read_bytes();packet=json.loads(raw)
    expected={(j,i,p) for j in [1,2] for p in [False,True] for i,st in enumerate(u.m.patterns(j))}
    seen=set();steps=0
    for rec in packet['records']:
        key=(rec['j'],rec['index'],rec['positive']);need(key in expected and key not in seen,'root');seen.add(key)
        steps+=replay(rec)
    unproved=set()
    for item in packet['open']:
        key=tuple(item);need(key in expected and key not in seen|unproved,'open inventory');unproved.add(key)
    need(seen|unproved==expected,'incomplete inventory')
    result=dict(status='PASS_PARTIAL_CONDITIONAL_TRACES_NOT_UPPER80',closed_roots=len(seen),unproved_roots=len(unproved),proof_steps=steps,
        sha256=hashlib.sha256(raw).hexdigest())
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
