"""Standard-library replay of all source-only exceptional model roots."""
import json,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from packet_io import packet_bytes
import uniform_system as u
from verify_bulk import replay
from verify_easy_certificates import need

def system(st,j):
    (names,rows,eqs),edges,ret,Z,forms,kmax=u.build(st,j,True)
    skip={'positive core floor','parameter rank range','parameter rank chord','positive holes','hole cap','maximum bounds mass'}
    rows=[x for x in rows if x[2] not in skip]
    rows += [({'rank_k':1},25,'exception rank range'),({'rank_I':1,'rank_k':-25},0,'exception rank chord'),
             ({'hole_W':1},10,'exception hole cap'),({'delta':1},180-73*j,'exception slack cap')]
    return (names,rows,eqs),edges,ret,Z,forms,kmax

def main():
    raw=packet_bytes(HERE/'exceptions_exact.json');packet=json.loads(raw);seen=set();steps=0
    expected={(j,i) for j in [1,2] for i,st in enumerate(u.m.patterns(j))}
    for rec in packet['records']:
        key=rec['j'],rec['index'];need(key in expected and key not in seen,'exception catalogue');seen.add(key)
        st=list(u.m.patterns(rec['j']))[rec['index']]
        steps+=replay(rec,st,{},initial=system(st,rec['j']))
    pending={tuple(x) for x in packet['open']};need(not pending&seen and seen|pending==expected,'exception inventory')
    result=dict(status='PASS_CONDITIONAL_EXCEPTION_MODELS_NOT_UPPER80',closed=len(seen),open=len(pending),steps=steps,sha256=hashlib.sha256(raw).hexdigest())
    print(json.dumps(result,indent=2));(HERE/'exceptions_verification.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
