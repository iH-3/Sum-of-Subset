"""Combine independently replayed conditional packets without omissions.

Even complete matrix coverage is not by itself the arbitrary-set theorem.
"""
import json,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from packet_io import packet_bytes,packet_exists
import uniform_system as u
from verify_easy_certificates import need,consequence
from verify_bulk import replay
from verify_advanced import initialize,tree_replay,REFLECTION_CHECKED
from verify_owner_inventory import verify as owner_inventory

def check_keys(keys,expected,complete=True):
    need(len(keys)==len(set(keys)),'duplicate catalogue key')
    need(set(keys)<=expected,'unexpected catalogue key')
    if complete:need(set(keys)==expected,'missing catalogue key')
    return set(keys)

def main():
    patterns={j:[*u.m.patterns(j),*u.m.partial_patterns(j)] for j in range(1,7)}
    expected={(j,i,p) for j in range(1,7) for p in ([False,True] if j<6 else [False]) for i in range(len(patterns[j]))}
    need(len(expected)==4654,'model catalogue');seen=set();closed=set();hashes={};stats={}
    def read(name):
        raw=packet_bytes(HERE/name);hashes[name]=hashlib.sha256(raw).hexdigest();return json.loads(raw)
    base=read('all_base_exact.json');baseopen=set()
    check_keys([(r['j'],r['index'],r['positive']) for r in base['records']]+[tuple(k) for k in base['open']+base['failed']],expected)
    for rec in base['records']:
        key=rec['j'],rec['index'],rec['positive'];need(key in expected and key not in seen,'base inventory');seen.add(key)
        (_,rows,eqs),*_=u.build(patterns[key[0]][key[1]],key[0],key[2]);consequence(rec['certificate'],rows,eqs);closed.add(key)
    for item in base['open']+base['failed']:
        key=tuple(item);need(key in expected and key not in seen,'base open inventory');seen.add(key);baseopen.add(key)
    need(seen==expected,'complete base inventory');stats['base']=len(closed);seen=set()
    bulk=read('bulk_exact.json')
    check_keys([(r['j'],r['index'],r['positive']) for r in bulk['records']]+[tuple(k) for k in bulk['open']],baseopen)
    for rec in bulk['records']:
        key=rec['j'],rec['index'],rec['positive'];need(key in baseopen and key not in seen,'bulk inventory');seen.add(key)
        replay(rec,patterns[key[0]][key[1]],bulk['planes']);closed.add(key)
    pending=set()
    for item in bulk['open']:
        key=tuple(item);need(key in baseopen and key not in seen,'bulk open inventory');seen.add(key);pending.add(key)
    need(seen==baseopen,'complete bulk inventory');stats['bulk']=len(bulk['records']);seen=set();stats['advanced']=0
    owner=owner_inventory()
    advanced_names=['advanced_complete.json'] if packet_exists(HERE/'advanced_complete.json') else ['advanced_exact.json','advanced_tail.json']
    for name in advanced_names:
        if not packet_exists(HERE/name):continue
        packet=read(name)
        for rec in packet['records']:
            key=rec['j'],rec['index'],rec['positive'];need(key in pending and key not in seen,'advanced inventory');seen.add(key)
            st=patterns[key[0]][key[1]]
            if 'bulk' in rec:replay(rec['bulk'],st,packet['planes']);ok=True
            elif rec.get('unsupported_partial'):ok=False
            else:
                need(all(rec['base'][k]==rec[k] for k in ['j','index','positive']),'advanced base identity')
                state=initialize(rec['base'],st,packet['planes']);ok,steps,leaves=tree_replay(state,rec['tree'],packet['planes'])
            if ok:closed.add(key);stats['advanced']+=1
            print('ADVANCED COVERAGE',key,ok,flush=True)
    if REFLECTION_CHECKED:
        reference_sha=hashlib.sha256(packet_bytes(HERE/'advanced_alpha_source.json')).hexdigest()
        need(reference_sha in REFLECTION_CHECKED,'unchanged reflected proof source');hashes['advanced_alpha_source.json']=reference_sha
    result=dict(status='PASS_ALL_CONDITIONAL_MODELS_NOT_GLOBAL_THEOREM' if closed==expected else 'PASS_PARTIAL_CONDITIONAL_MODELS',
        catalogue=4654,closed=len(closed),remaining=sorted(expected-closed),statistics=stats,hashes=hashes,owner_inventory=owner,
        reflection_sources=REFLECTION_CHECKED,remaining_analytic_obligation='Structural applicability of every model and all inherited analytic lemmas.')
    (HERE/'model_coverage_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    if '--require-complete' in sys.argv:need(closed==expected,'conditional model catalogue is still incomplete')
if __name__=='__main__':main()
