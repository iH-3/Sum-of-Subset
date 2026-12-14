"""Replay only the retained size-independent owner-gap inventory.

The old size-82 numerical guard bounds are deliberately not used.
Every new application carries its own exact guard certificates.
"""
import json,sys,importlib.util,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(HERE))
import uniform_system as u
from verify_easy_certificates import need
spec=importlib.util.spec_from_file_location('retained_generic_owner_geometry',ROOT/'verification/upper81/geometry.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)

def verify():
    raw=(ROOT/'data/upper82_global_gap_inventory.json').read_bytes();packet=json.loads(raw)
    full={'C+33','C+34','C+44','C+15','C+26','C+27','C+28','U+2','U+3','V+2'}
    initial=full|{'U+4'};final=initial-{'U+3','U+4','V+2'};keep={'full':full,'core_initial':initial,'core_final':final}
    expected={(kind,label) for kind in keep for label in u.m.fixed_forms() if '+' in label and label not in keep[kind]}
    seen=set();margins=[]
    for rec in packet['records']:
        key=rec['kind'],rec['label'];need(key in expected and key not in seen,'owner generic inventory');seen.add(key)
        margins.append(g.evaluate(rec['certificate'],g.gap_system(*key)))
    need(seen==expected and len(seen)==136,'complete owner generic inventory')
    need(len(full)==10 and len(initial)+12+4+10==37 and len(final)+8+4+10==30,'owner finite candidate counts')
    return dict(status='PASS_GENERIC_OWNER_INVENTORY',certificates=len(seen),minimum_margin=min(margins),sha256=hashlib.sha256(raw).hexdigest())
if __name__=='__main__':print(json.dumps(verify(),indent=2))
