"""Cross-check two frozen source trees, replay digests, and the actual proof inventory.
This is not a rerun of the 4,654 proof roots. See last_root.py and nov/verification/upper80/check.py.
"""
import ast, collections, gc, gzip, hashlib, itertools, json, sys
from pathlib import Path
repo,nov=(Path(v).resolve() for v in sys.argv[1:3])
rv=repo/'verification/upper80'
nv=nov/'verification/upper80'
sys.path.insert(0,str(rv))
import model
need=model.need
def read(path):return json.loads(path.read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
main_sha='df8511579988f89593eb4721cf8ae21693d6dea1'
base='8594ce625131c7fb931d4c1e20f72050054e8b71269ff640dec03b6a49fe4160'
finite='0809bc3ea5626e427c178296c2bdf29d0ad99b7afefea396ffc64b5bc1815e25'
manifest='3cbac9b380fa77587516f98f3c2f3d0ac1da9d3153a17b968792e5bfd06b9593'
def pin():
    path=nov/'data/upper80_sources.json'
    need(sha(path.read_bytes())==manifest,'November source pin')
    m=read(path); pins={x['path']:x['sha256'] for x in m['files']}
    need(len(pins)==len(m['files'])==234,'sources')
    for k,h in pins.items():need(sha((nov/k).read_bytes())==h,k)
    old=read(nov/'data/upper81_sources.json')['files']
    for x in old:need(pins[x['path']]==x['sha256'],'baseline inclusion')
    for name in ('normal','optimized'):
        saved=read(repo/('results/2026-10-21/upper81/'+name+'.json'))
        need(saved['status']=='PASS_COMPLETE_FINITE_REPLAY' and saved['finite_digest']==base and
             saved['source_manifest_sha256']==pins['data/upper81_sources.json'],'repository baseline')
        out=nov/'results/2026-11-01/upper80'
        report=read(out/('complete_'+name+'.json'))
        need(report['status']=='PASS_COMPLETE_FINITE_REPLAY'+('_WITH_RETRIED_CONTROLS' if name=='normal' else ''),'completion')
        need(report['source_manifest_sha256']==manifest,'source pin')
        detail={p.stem:read(p) for p in (out/('complete_'+name+'_details')).glob('*.json')}
        need(set(detail)==set(m['required_checks']),'all tasks')
        need(detail.pop('baseline81')['finite_digest']==report['baseline_finite_digest']==base,'inherited')
        need(digest(detail)==finite==report['finite_digest'],'mathematical replay digest')
        need(detail['coverage']==report['coverage'] and not detail['coverage']['remaining'],'reported coverage')
    return detail
def core(path):
    # The only accepted differences are the docstring, memoization of
    # fixed_forms, disabled alpha/ownerless branches and their pure predicates.
    tree=ast.parse(path.read_bytes())
    tree.body=tree.body[1:]
    for node in tree.body:
        if not isinstance(node,ast.FunctionDef):continue
        if node.name=='fixed_forms':
            need(all(ast.unparse(d)=='lru_cache(None)' for d in node.decorator_list),'cache')
            node.decorator_list=[]
        if node.name!='base_build':continue
        kept=[]
        for s in node.body:
            if isinstance(s,ast.Assign) and ast.unparse(s.targets[0]) in ('alpha_family','ownerless'):
                if ast.unparse(s.targets[0])=='ownerless':need(ast.unparse(s.value)=='is_ownerless(st)','predicate')
                else:need(not any(isinstance(x,ast.Call) and ast.unparse(x.func) not in ('all','sorted') for x in ast.walk(s)),'alpha predicate')
                continue
            if isinstance(s,ast.If) and ast.unparse(s.test) in ('False and ownerless','False and alpha_family','alpha_family'):
                if ast.unparse(s.test)=='alpha_family':need(b'alpha_family=(False and ' in path.read_bytes(),'disabled alpha')
                need(not s.orelse,'disabled arm');continue
            kept.append(s)
        node.body=kept
    return ast.dump(tree)
def minors():
    A=((1,0,0),(0,1,0),(0,0,1),(1,1,1),(1,-1,-1),(1,-2,-2))
    def det(rows):
        if not rows:return 1
        return sum((-1)**i*x*det([row[:i]+row[i+1:] for row in rows[1:]]) for i,x in enumerate(rows[0]))
    sizes={abs(det([[row[i] for i in cols] for row in rows])) for d in range(1,4)
           for cols in itertools.combinations(range(3),d) for rows in itertools.combinations(A,d)}
    need(sizes=={0,1,2,3} and len(model.residue_patterns())==24,'partial integrality')
def key(r):return r['j'],r['index'],r['positive']
def run():
    detail=pin();minors()
    need(core(rv/'model.py')==core(nv/'model.py'),'active model AST')
    need((repo/'verification/upper83_progress.py').read_bytes()==(nov/'verification/upper83_progress.py').read_bytes(),'fixed labels')
    expected=set();patterns={};counts=[];actual=0
    for j in range(1,7):
        full=list(model.patterns(j));part=list(model.partial_patterns(j));p=full+part
        need(len({tuple(sorted(s.items())) for s in p})==len(p),'duplicate pattern')
        patterns[j]=p;counts.append([j,len(full),len(part)])
        for positive in (False,True):
            pts=[(k,w) for k in range(26) for w in (range(2,15,2) if positive else [0])
                 if k*k+73*j+(58+2*w if positive else 0)<=496+w]
            if not pts:continue
            actual+=len(pts)*len(p)
            expected.update((j,i,positive) for i in range(len(p)))
    need(counts==detail['parameterization']['catalogue'] and actual==140874 and len(expected)==4654,'domain')
    hashes=detail['coverage']['hashes']
    def load(name):
        raw=gzip.decompress((nv/(name+'.json.gz')).read_bytes())
        need(sha(raw)==hashes[name+'.json'],'proof hash')
        return json.loads(raw)
    def subtract(packet,pending):
        done=[key(r) for r in packet['records']]
        later=list(map(tuple,packet['open']+packet.get('failed',[])))
        need(set(done+later)==pending and len(done+later)==len(pending),'partition')
        return len(done),set(later)
    easy,later=subtract(load('all_base_exact'),expected)
    bulk,later=subtract(load('bulk_exact'),later)
    extras=[];adv=load('advanced_complete');stats=collections.Counter();calls=[];kinds=collections.Counter()
    def walk(t,k,source=False):
        need('open' not in t,'open leaf')
        kinds.update(x['kind'] for x in t['trace'])
        if 'children' in t:
            need('final' not in t and 'reflection' not in t and len(t['children'])==2 and 'split' in t,'split')
            stats['splits']+=1
            for child in t['children']:walk(child,k)
        elif 'final' in t:
            need('reflection' not in t,'leaf');stats['direct']+=1
        else:
            ref=t['reflection']
            need(k==(5,256,False) and ref['source_root']==[5,268,False] and ref['source_sha256']==hashes['advanced_alpha_source.json'],'reference')
            calls.append(k)
    for r in adv['records']:
        k=key(r);need(k in later,'advanced inventory')
        later.remove(k)
        if 'bulk' in r:
            b=r['bulk']
            need(key(b)==k and b['trace'][-1]['kind']=='final','bulk key alignment')
            extras.append(k);stats['direct']+=1
        else:
            need(key(r['base'])==k and 3 not in patterns[k[0]][k[1]].values(),'advanced root')
            walk(r['tree'],k)
    need(not later and [easy,bulk,len(adv['records'])]==[4298,338,18],'complete partition')
    need(stats=={'direct':2696,'splits':2684} and len(calls)==6,'leaf census')
    del adv,r;gc.collect()
    refl,=load('advanced_alpha_source')['records']
    need(key(refl)==key(refl['base'])==(5,268,False),'reflection origin')
    need({k[:-1]+('s' if k[-1]=='t' else 't'):v for k,v in patterns[5][256].items()}==patterns[5][268],'mirrored labels')
    def separate(t):
        need('open' not in t and 'reflection' not in t,'recursive reflection')
        if 'final' in t:return 1
        need(len(t['children'])==2,'source tree');return sum(map(separate,t['children']))
    need(separate(refl['tree'])==551,'reference leaves')
    return dict(status='PASS_LINK_AND_INVENTORY_ONLY',main=main_sha,manifest=manifest,baseline81=base,finite=finite,
        source_files=234,active_model_match=True,counts=counts,parameter_points=actual,roots=len(expected),
        base_roots=easy,bulk_roots=bulk,advanced_roots=18,embedded_bulk=extras,direct=easy+bulk+stats['direct'],reflections=len(calls),
        reflection_source_leaves=551,advanced_steps=dict(kinds))
print(json.dumps(run(),indent=2))
