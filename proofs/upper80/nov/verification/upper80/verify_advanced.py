"""Independent integer replay of advanced conditional geometry trees.

Uses no floating point arithmetic, optimizer, or asserted LP status.
Global structural applicability is a separate proof obligation.
"""
from pathlib import Path
from collections import Counter
from fractions import Fraction as Q
import json,sys,copy,hashlib
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from packet_io import packet_bytes
import uniform_system as u
import exact_geometry as geo
from verify_easy_certificates import need,consequence
from verify_bulk import replay,ex
m=u.m
CHECKED=set()
REFLECTION_CHECKED={}
REFLECTION_SOURCE=None

def proof(step,rows,eqs,target,b):
    cert=step['certificate'];lhs=Counter();rhs=0;seen=set();den=cert['denominator']
    need(type(den) is int and den>0,'proof denominator')
    need(all(type(v) is int for v in target.values()) and type(b) is int,'integer target')
    for kind,i,w in cert['weights']:
        need(kind in ('r','e') and type(i) is int and type(w) is int and w!=0,'proof syntax')
        need((kind,i) not in seen and (kind=='e' or w>0),'proof sign');seen.add((kind,i))
        source=rows if kind=='r' else eqs;need(0<=i<len(source),'proof index')
        row,bb,_=source[i];need(type(bb) is int and all(type(v) is int for v in row.values()),'integer premise')
        rhs+=w*bb
        for k,v in row.items():lhs[k]+=w*v
    for k,v in target.items():lhs[k]-=den*v
    need(all(v>=0 for v in lhs.values()),'proof residual')
    need(type(step['rounded']) is bool,'rounding syntax')
    need(rhs<den*(b+1) if step['rounded'] else rhs<=den*b,'proof bound')

def validated_plane(args,table):
    key=','.join(map(str,args));need(key in table,'missing local plane');pp=table[key]
    stamp=(key,tuple(tuple(p) for p in pp))
    if stamp in CHECKED:return pp
    rank,j,excess,e,lo,hi,minimum=args;cap=496-73*j-excess;vertices=[]
    for clip in range(lo,min(hi,cap-e-minimum)+1):
        for de,ta in [(e+clip,minimum),(cap-minimum,minimum),(e+clip,cap-e-clip)]:
            error=(Q(0) if clip<=68-rank else Q(ta,69-clip)) if clip<69 else Q(651-73*j-excess-de)
            vertices.append((clip,de,ta,error))
    for p in pp:
        need(len(p)==5 and all(type(v) is int for v in p) and p[3]>0,'local plane syntax')
        need(p[0]<=p[3] and p[2]<=0,'endpoint relaxation monotonicity')
        need(vertices and all(sum(a*b for a,b in zip(p[:4],v))<=p[4] for v in vertices),'local plane vertex')
    CHECKED.add(stamp);return pp

def initialize(base,st,table):
    state=replay(base,st,table,require_closed=False,return_state=True)
    need(3 not in st.values(),'integer rules require full alignment')
    state.update(st=st,j=base['j'],positive=base['positive'])
    state['bounds']={'rank_k':(0,state['kmax']),'hole_W':(1,7) if base['positive'] else (0,0)}
    for n in state['ret']:
        for typ in 'lu':state['bounds'][typ+n]=(0,72)
    state['bounds'].update(ells=(0,None),ellt=(0,None))
    state['known']={(tuple(sorted((k,v) for k,v in r.items() if v)),b) for r,b,_ in state['rows']}
    return state

def balanced_reflection(state,step):
    """Only the frozen, nonrecursive 5/268/0 lemma may be reflected."""
    global REFLECTION_SOURCE
    need(state['j']==5 and state['positive'] is False,'zero-hole five-missing reflection')
    need(tuple(state['bounds']['rank_k'])==(0,0),'balanced ranks for reflection')
    need(step['source_root']==[5,268,False],'fixed reflection source root')
    target_st=list(m.patterns(5))[268]
    mirrored={name[:-1]+('t' if name[-1]=='s' else 's'):v for name,v in state['st'].items()}
    need(mirrored==target_st,'reflected activity pattern')
    if REFLECTION_SOURCE is None:
        raw=packet_bytes(HERE/'advanced_alpha_source.json')
        REFLECTION_SOURCE=(hashlib.sha256(raw).hexdigest(),json.loads(raw))
    sha,packet=REFLECTION_SOURCE
    need(step['source_sha256']==sha,'reflection source checksum')
    if sha in REFLECTION_CHECKED:return
    need(len(packet['records'])==1,'one reflection source root');rec=packet['records'][0]
    need([rec['j'],rec['index'],rec['positive']]==[5,268,False],'reflection source identity')
    need(all(rec['base'][k]==rec[k] for k in ['j','index','positive']),'reflection base identity')
    def no_reference(node):
        need('reflection' not in node,'nonrecursive reflection source')
        for child in node.get('children',[]):no_reference(child)
    no_reference(rec['tree'])
    source=initialize(rec['base'],target_st,packet['planes'])
    ok,steps,leaves=tree_replay(source,rec['tree'],packet['planes'])
    need(ok,'complete reflected source proof')
    REFLECTION_CHECKED[sha]=dict(root=[5,268,False],steps=steps,leaves=leaves)

def append(state,row,b,label,dedupe=True):
    key=tuple(sorted((k,v) for k,v in row.items() if v)),b
    if dedupe and key in state['known']:return
    state['known'].add(key);state['rows'].append((row,b,label))

def clone_state(state):
    # Premise entries are immutable after insertion: replay only appends
    # rows/equalities. Copy their containers, while independently copying
    # every mutable piece of branch metadata (bounds, labels, edges, etc.).
    # The deduplication index contains only tuples of immutable names and
    # integer coefficients, so its set container is also sufficient.
    return {key:value.copy() if key in ('rows','eqs','known') else copy.deepcopy(value)
            for key,value in state.items()}

def step_replay(state,step,table):
    rows,eqs=state['rows'],state['eqs'];Z,ret=state['Z'],state['ret'];kind=step['kind'];bounds=state['bounds']
    def add(row,b,label='derived'):append(state,row,b,label)
    def prove(p,row,b):proof(p,rows,eqs,row,b)
    def deduplicate(candidates,records):
        candidates=candidates.copy()
        for item in records:
            name,rep=item['name'],item['representative']
            need(name in candidates and rep in candidates and name!=rep and len(item['proofs'])==2,'source candidate identity')
            row=m.add((1,candidates[name]),(-1,candidates[rep]))
            prove(item['proofs'][0],row,0);prove(item['proofs'][1],{k:-v for k,v in row.items()},0)
            del candidates[name]
        return candidates
    if kind=='inequality':
        row,b=step['row'],step['bound'];need(set(row)<=set(state['names']),'derived variables');prove(step,row,b);add(row,b)
    elif kind=='tail_fringe':
        s=step['side'];need(s in ('s','t'),'fringe side');pairs=geo.fringe_pairs(s);seen=set()
        for item in step['excluded']:
            name=item['name'];need(name in pairs and name not in seen,'distinct fringe pair');seen.add(name)
            prove(item,pairs[name],0)
        bound=10-len(seen);need(step['bound']==bound,'fringe capacity');add({'B'+s:1},bound)
    elif kind=='positive_side_mass':
        need(state['positive'] is True,'positive-hole main entry for individual core mass')
        for row,b,label in geo.positive_side_mass_rows():add(row,b,label)
    elif kind=='tail_threshold':
        s,lower=step['side'],step['lower']
        need(s in ('s','t') and type(lower) is int and lower in (5,6,8,9,10),'four-tail threshold syntax')
        prove(step,{'B'+s:-1},-lower)
        for row,b,label in geo.fringe_threshold_rows(s,lower):add(row,b,label)
    elif kind=='positive_h5_mass':
        s=step['side'];need(s in ('s','t') and state['positive'] is True,'positive H5 side')
        klo,khi=bounds['rank_k'];Wlo=bounds['hole_W'][0]
        need((step['klo'],step['khi'],step['Wlo'])==(klo,khi,Wlo) and Wlo>=3,'positive H5 hole license')
        lowrank,highrank=(32-khi,32-klo) if s=='s' else (32+klo,32+khi)
        need(18<=lowrank<=highrank<=38,'positive H5 rank license')
        row,b,label=geo.positive_h5_mass_row(s);add(row,b,label)
    elif kind=='positive_prefix_mass':
        need(state['positive'] is True and 'coreR1s' in state['names'],'positive actual-core prefix')
        s,removed=step['side'],step['removed'];klo,khi=bounds['rank_k'];Whi=bounds['hole_W'][1]
        need((step['klo'],step['khi'],step['Whi'])==(klo,khi,Whi),'positive prefix bounds')
        need(type(removed) is int and geo.positive_prefix_mass_license(state['j'],s,removed,klo,khi,Whi),'positive prefix mass license')
        row,b,label=geo.positive_prefix_mass_row(s,removed);add(row,b,label)
    elif kind=='core_order':
        klo,khi=bounds['rank_k'];need((step['klo'],step['khi'])==(klo,khi),'core order rank range')
        names,newrows,neweqs=geo.core_order_rows(klo,khi)
        need(not set(names)&set(state['names']),'fresh core order variables')
        state['names']=state['names']+names
        for row,b,label in newrows:add(row,b,label)
        state['eqs'].extend(neweqs)
    elif kind=='core_order_truncation':
        need('coreR1s' in state['names'],'actual core order truncation')
        for row,b,label in geo.core_order_truncation_rows():add(row,b,label)
    elif kind=='core_weighted_staircase':
        for row,b,label in geo.core_weighted_staircase_rows():add(row,b,label)
    elif kind=='fixed_overlap_setup':
        need('fixed_overlap' not in state['names'] and step['e']==state['e'],'fresh fixed overlap count')
        state['names'].append('fixed_overlap');add({'fixed_overlap':1},110)
        for row,b,label in geo.fixed_overlap_rows(ret,state['e']):add(row,b,label)
    elif kind=='core_fixed_overlap':
        need('fixed_overlap' in state['names'],'defined actual fixed overlap count')
        items=step['items'];need(items and type(step['count']) is int and step['count']==len(items),'fixed overlap assignment count')
        need(len(step['order'])==len(items)-1,'complete canonical offset order')
        seen=set();offsets=[]
        for item in items:
            label,name=item['label'],item['source']
            need(label in state['forms'] and label not in seen and name in ret,'distinct fixed label and retained source');seen.add(label)
            s=name[-1];need(('+' if s=='s' else '-') in label and len(item['proofs'])==4,'fixed assignment physical side')
            f=state['forms'][label];offset=geo.fixed_core_offset(state['forms'],Z,label,name);offsets.append(offset)
            guards=[({k:-v for k,v in f.items()},-1),(m.add((1,f),(-1,{'S'+s:1})),0),
                    (m.add((-1,offset),(-1,{'Rt':1})),0),(m.add((1,offset),(-1,{'Rs':1})),0)]
            for p,(row,b) in zip(item['proofs'],guards):prove(p,row,b)
        for p,a,b in zip(step['order'],offsets,offsets[1:]):prove(p,m.add((1,a),(-1,b)),-1)
        add({'fixed_overlap':-1,'xs':-1,'xt':-1},-len(items))
    elif kind=='leading_fixed_overlap':
        need('fixed_overlap' in state['names'],'defined leading/fixed overlap count')
        items=step['items'];need(items and type(step['count']) is int and step['count']==len(items),'leading fixed assignment count')
        seen=set()
        for item in items:
            label=item['label'];need(label in state['forms'] and label not in seen and len(item['proofs'])==4,'distinct leading-covered fixed label');seen.add(label)
            removed=item.get('removed',0)
            need(type(removed) is int and removed in (0,1,2) and (removed==0 or 'coreR1s' in state['names']),'actual trimmed core for leading interval')
            s='s' if '+' in label else 't';f=state['forms'][label];lo,hi=geo.leading_core_interval(s,removed)
            guards=[({k:-v for k,v in f.items()},-1),(m.add((1,f),(-1,{'S'+s:1})),0),
                    (m.add((1,lo),(-1,f)),0),(m.add((1,f),(-1,hi)),0)]
            for p,(row,b) in zip(item['proofs'],guards):prove(p,row,b)
        add({'fixed_overlap':-1},-len(items))
    elif kind=='overlap_endpoints':
        lower=step['lower'];need('fixed_overlap' in state['names'] and type(lower) is int and lower>=1,'actual positive fixed overlap credit')
        need(step['e']==state['e'] and {k:tuple(v) for k,v in step['bounds'].items()}==bounds,'overlap endpoint current premises')
        prove(step,{'fixed_overlap':-1},-lower)
        getter=lambda args:validated_plane(args,table)
        for row,b,label in geo.local_endpoints(state['st'],Z,ret,state['j'],state['positive'],state['e']+lower,bounds,getter):add(row,b,label)
    elif kind=='position_clip':
        name,typ,i=step['name'],step['typ'],step['index'];direction=step['direction'];core_order=step['core_order']
        need(name in ret and typ in ('l','u') and type(i) is int and direction in ('upper','lower'),'ordered-point clipping syntax')
        klo,khi=bounds['rank_k'];need((step['klo'],step['khi'])==(klo,khi),'ordered-point clipping ranks')
        need(type(core_order) is bool and (not core_order or 'coreR1s' in state['names']),'ordered-point actual core ranks')
        points=geo.exact_source_points(name,typ,klo,khi,core_order);need(i in points,'known actual source order statistic')
        s=name[-1];sigma=0 if typ=='l' else 1;C=Z[name] if typ=='l' else m.add((1,{'S'+s:1}),(-1,Z[name]))
        pos=m.add((1,C),(1,points[i]));variable=typ+name;lo,hi=bounds[variable]
        if direction=='upper':
            need(i-1<hi,'strict ordered-point upper update');prove(step,{k:-v for k,v in pos.items()},sigma-1)
            hi=i-1;add({variable:1},hi)
        else:
            need(i>lo,'strict ordered-point lower update');prove(step,pos,-sigma)
            lo=i;add({variable:-1},-lo)
        bounds[variable]=(lo,hi)
    elif kind=='inverse_clip':
        name,typ,i=step['name'],step['typ'],step['index'];direction=step['direction'];core_order=step['core_order'];which=step['which']
        need(name in ret and typ in ('l','u') and type(i) is int and 1<=i<=72 and direction in ('upper','lower'),'inverse clipping syntax')
        klo,khi=bounds['rank_k'];need((step['klo'],step['khi'])==(klo,khi),'inverse clipping current rank range')
        need(type(core_order) is bool and (not core_order or 'coreR1s' in state['names']),'inverse clipping actual order license')
        necessary=geo.inverse_clip_rows(name,typ,i,direction,Z,klo,khi,core_order)
        need(type(which) is int and 0<=which<len(necessary),'inverse clipping necessary row')
        row,b,_=necessary[which];prove(step,{k:-v for k,v in row.items()},-b-1)
        variable=typ+name;lo,hi=bounds[variable]
        if direction=='upper':
            need(i-1<hi,'strict inverse upper update');hi=i-1;add({variable:1},hi)
        else:
            need(i>lo,'strict inverse lower update');lo=i;add({variable:-1},-lo)
        bounds[variable]=(lo,hi)
    elif kind=='refutation':
        row,b=step['row'],step['bound'];need(type(b) is int and all(type(v) is int for v in row.values()) and set(row)<=set(state['names']),'integer refutation target')
        sub=clone_state(state);append(sub,{k:-v for k,v in row.items()},-b-1,'negated integer consequence',False)
        for item in step['trace']:step_replay(sub,item,table)
        consequence(step['certificate'],sub['rows'],sub['eqs']);add(row,b)
    elif kind=='bound':
        name=step['variable'];need(name in bounds,'bound variable');lo,hi=bounds[name];b=step['value']
        need(type(b) is int,'bound integer');upper=step['direction']=='upper';need(upper or step['direction']=='lower','bound direction')
        need((hi is None or b<hi) if upper else b>lo,'bound progress')
        row={name:1 if upper else -1};rhs=b if upper else -b;prove(step,row,rhs);add(row,rhs)
        bounds[name]=(lo,b) if upper else (b,hi)
    elif kind=='rank_geometry':
        lo,hi=bounds['rank_k'];need((step['lo'],step['hi'])==(lo,hi),'rank bounds')
        add({'rank_I':1,'rank_k':-lo-hi},-lo*hi)
        for s,cap in [('s',32-lo),('t',32+hi)]:add({'t'+s:1,'x'+s:-cap},0)
        if 'coreR1s' in state['names']:
            for row,b,label in geo.core_order_rows(lo,hi)[1]:
                if label=='core remaining deviation mass':add(row,b,label)
    elif kind=='clip_geometry':
        name,typ=step['name'],step['typ'];need(name in ret and typ in 'lu','clip name')
        lo,hi=bounds[typ+name];klo,khi=bounds['rank_k'];need((lo,hi,klo,khi)==(step['lo'],step['hi'],step['klo'],step['khi']),'clip bounds')
        need(type(step.get('exact_extrema',False)) is bool,'clip extrema mode')
        core_order=step.get('core_order',False);need(type(core_order) is bool and (not core_order or 'coreR1s' in state['names']),'clip core order')
        for row,b,label in geo.clip_rows(name,typ,lo,hi,Z,klo,khi,step.get('exact_extrema',False),core_order):add(row,b,label)
    elif kind=='local_endpoints':
        bb={k:tuple(v) for k,v in step['bounds'].items()};need(bb==bounds and step['e']==state['e'],'endpoint bounds')
        for row,b,label in geo.local_endpoints(state['st'],Z,ret,state['j'],state['positive'],state['e'],bounds,lambda args:validated_plane(args,table)):add(row,b,label)
    elif kind=='clip_density':
        name,typ=step['name'],step['typ'];need(name in ret and typ in ('l','u'),'clip density source')
        lo,hi=bounds[typ+name];klo,khi=bounds['rank_k']
        need((lo,hi,klo,khi)==(step['lo'],step['hi'],step['klo'],step['khi']),'clip density proved bounds')
        core_order=step['core_order'];need(type(core_order) is bool and (not core_order or 'coreR1s' in state['names']),'clip density core order')
        for row,b,label in geo.clip_density_rows(name,typ,lo,hi,Z,klo,khi,core_order):add(row,b,label)
    elif kind=='leading_density':
        s=step['side'];need(s in ('s','t'),'leading density side')
        hi=bounds['ell'+s][1];klo,khi=bounds['rank_k']
        need(type(hi) is int and 0<=hi<=72 and (hi,klo,khi)==(step['hi'],step['klo'],step['khi']),'embedded source hit license')
        core_order=step['core_order'];need(type(core_order) is bool and (not core_order or 'coreR1s' in state['names']),'leading density core order')
        for row,b,label in geo.leading_clip_density_rows(s,hi,klo,khi,core_order):add(row,b,label)
    elif kind=='clip_inner_mass':
        name,typ=step['name'],step['typ'];need(name in ret and typ in ('l','u') and 'coreR1s' in state['names'],'inner clipping source and actual top deviations')
        lo,hi=bounds[typ+name];klo,khi=bounds['rank_k']
        need((lo,hi,klo,khi)==(step['lo'],step['hi'],step['klo'],step['khi']),'inner clipping proved bounds')
        for row,b,label in geo.inner_clip_rows(name,typ,lo,hi,Z,klo,khi):add(row,b,label)
    elif kind in ('fixed_low','fixed_high'):
        label=step['label'];need(label in state['forms'] and label not in state['low']|state['high'],'fixed label')
        if kind=='fixed_low':row=state['forms'][label];b=0;state['low'].add(label)
        else:row=m.add((-1,state['forms'][label]),(1,{'Ss' if '+' in label else 'St':1}));b=-1;state['high'].add(label)
        prove(step,row,b);add(row,b)
    elif kind=='credit':
        ee=len(state['low'])+len(state['high'])-sum(bool(set(g)&state['low']) for g in m.GROUPS)
        need(step['value']==ee and ee>state['e'],'credit');state['e']=ee
        add(m.add((1,{'ells':1,'ellt':1}),(1,{'D'+n:1 for n in ret}),(-1,{'delta':1})),-ee)
        add({'LS':1,'LT':1,'delta':-1},-ee)
        if 'fixed_overlap' in state['names']:
            for row,b,label in geo.fixed_overlap_rows(ret,ee):add(row,b,label)
    elif kind=='forest':
        need(step['e']==state['e'],'forest credit');cc={int(i):v for i,v in step['constants'].items()}
        need(all(state['constants'].get(i,0)>=v for i,v in cc.items()),'forest constants')
        row,b,label=ex.forest(state['edges'],ret,step['edges'],step['roots'],state['e'],cc)
        overlap=step.get('overlap',False);need(type(overlap) is bool and (not overlap or 'fixed_overlap' in state['names']),'forest fixed overlap license')
        if overlap:row=m.add((1,row),(1,{'fixed_overlap':1}))
        append(state,row,b,label,False)
    elif kind=='tail_forest':
        need(step['e']==state['e'],'tail forest fixed credit');cc={int(i):v for i,v in step['constants'].items()}
        need(all(state['constants'].get(i,0)>=v for i,v in cc.items()),'tail forest compression constants')
        row,b,label=ex.forest(state['edges'],ret,step['edges'],step['roots'],state['e'],cc)
        overlap=step['overlap'];need(type(overlap) is bool and (not overlap or 'fixed_overlap' in state['names']),'tail forest overlap count license')
        if overlap:row=m.add((1,row),(1,{'fixed_overlap':1}))
        seen=set();need(step['credits'],'tail forest has tail credits')
        for credit in step['credits']:
            i=credit['edge'];need(type(i) is int and i in step['edges'] and i not in seen and i not in cc,'distinct uncompressed tail forest edge');seen.add(i)
            gap=state['edges'][i][2];prove(credit['direction'],{k:-v for k,v in gap.items()},0)
            selected=set();sides=set();need(credit['items'],'nonempty tail overlap witness')
            for item in credit['items']:
                s,o=item['side'],item['offset'];need(s in ('s','t') and o in ('a','b','c','e') and (s,o) not in selected and len(item['proofs'])==2,'distinct tail overlap witness');selected.add((s,o));sides.add(s)
                for p,(guard,rhs) in zip(item['proofs'],geo.tail_overlap_guards(gap,s,o)):prove(p,guard,rhs)
            row=m.add((1,row),(-1,{'FD':1}),(1,gap),(-len(sides),{'xs':1,'xt':1}));b-=len(selected)
        add(row,b,'tail-core overlap rooted forest')
    elif kind=='integer_compression':
        i,k,source=step['edge'],step['k'],step['source'];need(type(i) is int and 0<=i<len(state['edges']) and type(k) is int and 0<=k<12 and source in ('core','source'),'compression')
        row=m.add((1,{'ts':1,'tt':1} if source=='core' else {'TD':1}),(-k-1,state['edges'][i][2]))
        prove(step,row,-1);state['constants'][i]=(65 if source=='core' else 73)-k;add(row,-1)
    elif kind=='sumset':
        j,h,k,l=step['indices'];need(all(type(v) is int and -5<=v<=4 for v in (j,h,k,l)) and j<=h and k<=l,'sumset indices')
        mask=step.get('removed_mask',0);need(type(mask) is int and 0<=mask<16 and all(i<0 or not(mask>>pos&1) for pos,i in enumerate((j,h,k,l))),'removed-maximum mask')
        row,b,label=geo.sumset_row(j,h,k,l,mask);add(row,b,label)
    elif kind=='source_cover':
        trim2=step.get('trim2',False);need(type(trim2) is bool and (not trim2 or 'coreR1s' in state['names']),'source cover core order')
        need(len(step['guards']) in (0,2),'source cover guards')
        for s,p in zip('st',step['guards']):prove(p,{'t'+s:1,'x'+s:-2,'c'+s:-1},1)
        intervals,pairs,bound=geo.source_cover_data(trim2);seen=set()
        pairs=deduplicate(pairs,step.get('duplicates',[]))
        for item in step['inside']:
            name,i=item['name'],item['interval'];need(name in pairs and name not in seen and type(i) is int and 0<=i<3 and len(item['proofs'])==2,'source cover pair');seen.add(name)
            (lo,lc),(hi,hc)=intervals[i];f=pairs[name]
            prove(item['proofs'][0],m.add((1,lo),(-1,f)),-lc);prove(item['proofs'][1],m.add((1,f),(-1,hi)),hc)
        count=len(pairs)-len(seen);need(step['remaining']==count,'source cover count');add(bound,count+(3 if trim2 else -3))
    elif kind=='source_windows':
        trim2=step.get('trim2',False);need(type(trim2) is bool and (not trim2 or 'coreR1s' in state['names']),'source window core order')
        s=step['side'];need(s in 'st','source window side');windows,candidates,bound=geo.source_window_data(s,trim2)
        candidates=deduplicate(candidates,step.get('duplicates',[]))
        need(len(step['windows'])==len(windows),'source window coverage');total=0
        for item,((br,bc),(cr,cc)) in zip(step['windows'],windows):
            if 'empty' in item:
                prove(item['empty'],m.add((1,cr),(-1,br)),1+bc-cc);need(item['capacity']==0,'empty window capacity');continue
            eligible=candidates.copy()
            for p in item['outside']:
                name=p['name'];need(name in eligible and p['direction'] in ('left','right'),'source window candidate');f=eligible.pop(name)
                row,b=(m.add((1,f),(-1,br)),bc) if p['direction']=='left' else (m.add((1,cr),(-1,f)),-cc);prove(p,row,b)
            edges=[];seen=set()
            for p in item['pairs']:
                a,b=p['first'],p['second'];need(a in eligible and b in eligible and a!=b and frozenset((a,b)) not in seen,'source window edge');seen.add(frozenset((a,b)))
                prove(p,m.add((1,cr),(-1,br),(-1,eligible[a]),(1,eligible[b])),1-cc+bc);edges.append((a,b))
            cap=geo.capacity(list(eligible),edges);need(cap==item['capacity'],'source window independent set');total+=cap
        need(total==step['total'],'source window total');add(bound,total+(2 if trim2 else -2))
    elif kind=='monotone':
        for row,b,label in geo.monotone_rows(ret,Z):add(row,b,label)
    elif kind=='edge_clips':
        a,b=step['first'],step['second']
        need(a in ret and b in ret and a!=b and a[-1]==b[-1],'same source ordered clips')
        # A forest edge may be traversed toward a smaller center.  Its
        # orientation is not evidence for the required order.
        prove(step,m.add((1,Z[a]),(-1,Z[b])),0)
        for row,rhs,label in geo.ordered_clip_rows(a,b,Z):add(row,rhs,label)
    elif kind=='owner_coarse':
        s=step['side'];need(s in 'st' and m.is_ownerless(state['st']),'owner pattern')
        prove(step,{'d'+s:-1,'Ms':1,'Mt':1,'hole_W':1},-57)
        add({'h'+s:1,'Ms':-1,'Mt':-1,'hole_W':-1},56)
    elif kind=='owner_inventory':
        need(m.is_ownerless(state['st']),'owner inventory pattern');stage=step['stage']
        if stage=='initial':
            need(len(step['guards'])==4,'all owner guards');i=0
            for s,o in [('s','t'),('t','s')]:
                for row in [{'d'+s:-1,'h'+s:1,'X'+s:1},{'d'+o:-1,'h'+s:1}]:prove(step['guards'][i],row,-1);i+=1
            state['owner_initial']=True
            for s,o in [('s','t'),('t','s')]:
                add({'h'+s:1,'Ms':-1,'Mt':-1,'hole_W':-1},11)
                add({'h'+s:1,'R'+s:-1,'M'+o:-1,'hole_W':-1},37)
        else:
            need(state.get('owner_initial') and stage in ('final','hit'),'owner initial license');s=step['side'];need(s in 'st' and len(step['guards'])==2,'owner final guards')
            for p,row in zip(step['guards'],[{'d'+s:-1,'h'+s:1,'e'+s:1},{'d'+s:-1,'X'+s:1,'e'+s:1,'g'+s:1,'h'+s:1}]):prove(p,row,-1)
            o='t' if s=='s' else 's'
            if stage=='final':add({'h'+s:1,'R'+s:-1,'M'+o:-1,'hole_W':-1},30)
            else:prove(step['hit'],{'uH'+s:1},68);add({'h'+s:1,'Rs':-1,'Rt':-1,'hole_W':-1},31)
    elif kind=='edge':
        a,b=step['first'],step['second'];need(a in ret and b in ret and a!=b and a[-1]==b[-1] and not any(x==a and y==b for x,y,g in state['edges']),'retained same-source edge syntax')
        row=m.add((1,Z[a]),(-1,Z[b]));prove(step,row,0);state['edges'].append((a,b,{k:-v for k,v in row.items()}))
        if step.get('constraint'):add(row,0)
    elif kind=='gap':
        s=step['side'];need(s in 'st','gap side');br,bc=step['B'];cr,cc=step['C']
        need(all(type(v) is int for v in [*br.values(),*cr.values(),bc,cc]),'integer gap')
        need(set(br)|set(cr)<=set(state['names']),'gap variables')
        need(len(step['guards'])==2,'gap guards')
        for p,(row,b) in zip(step['guards'],[(m.add((-1,br)),bc),(m.add((1,cr),(-1,{'S'+s:1})),1-cc)]):prove(p,row,b)
        mode=step.get('decomposition','full');need(mode in ('full','core','trim1','trim2'),'leading decomposition')
        if mode=='trim2':need('coreR1s' in state['names'],'core order introduced')
        hulls=geo.gap_hulls(ret,Z,s,mode);need(len(step['hulls'])==len(hulls),'all hulls')
        for p,(name,(lo,lc),(hi,hc)) in zip(step['hulls'],hulls):
            need(p['name']==name and p['direction'] in ('left','right'),'hull name')
            row,b=(m.add((1,hi),(-1,br)),bc-hc) if p['direction']=='left' else (m.add((1,cr),(-1,lo)),lc-cc);prove(p,row,b)
        eligible=geo.gap_candidates(ret,Z,state['forms'],s,mode)
        for item in step.get('duplicates',[]):
            name,rep=item['name'],item['representative']
            need(name in eligible and rep in eligible and name!=rep and len(item['proofs'])==2,'duplicate candidate')
            row=m.add((1,eligible[name]),(-1,eligible[rep]))
            prove(item['proofs'][0],row,0);prove(item['proofs'][1],{k:-v for k,v in row.items()},0)
            del eligible[name]
        for p in step['outside']:
            name=p['name'];need(name in eligible and p['direction'] in ('left','right'),'candidate name');f=eligible.pop(name)
            row,b=(m.add((1,f),(-1,br)),bc) if p['direction']=='left' else (m.add((1,cr),(-1,f)),-cc);prove(p,row,b)
        pairs=[];seen=set()
        for p in step['pairs']:
            a,b=p['first'],p['second'];need(a in eligible and b in eligible and a!=b and frozenset((a,b)) not in seen,'candidate pair');seen.add(frozenset((a,b)))
            prove(p,m.add((1,cr),(-1,br),(-1,eligible[a]),(1,eligible[b])),1-cc+bc);pairs.append((a,b))
        cap=geo.capacity(list(eligible),pairs);need(cap==step['capacity'],'gap capacity')
        add(m.add((1,cr),(-1,br),(-1,{'hole_W':1})),cap+1-cc+bc)
    else:raise ValueError('unknown advanced step '+kind)

def tree_replay(state,node,table):
    count=0
    for step in node['trace']:step_replay(state,step,table);count+=1
    if 'reflection' in node:
        need(not any(k in node for k in ('children','open','final')),'reflection terminal syntax')
        balanced_reflection(state,node['reflection']);return True,count+1,1
    if 'final' in node:
        need('children' not in node and 'open' not in node,'terminal syntax');consequence(node['final'],state['rows'],state['eqs']);return True,count+1,1
    if node.get('open'):need('children' not in node,'open syntax');return False,count,1
    split=node['split'];row,b=split['row'],split['cut'];need(type(b) is int and all(type(v) is int for v in row.values()) and set(row)<=set(state['names']),'integer split')
    need(len(node['children'])==2,'both integer branches');closed=True;leaves=0
    for direction,child in enumerate(node['children']):
        sub=clone_state(state);rr=row if direction==0 else {k:-v for k,v in row.items()};bb=b if direction==0 else -b-1
        append(sub,rr,bb,'integer split',False);ok,n,l=tree_replay(sub,child,table);closed&=ok;count+=n;leaves+=l
    return closed,count,leaves

def main():
    from verify_owner_inventory import verify as verify_inventory
    inventory=verify_inventory()
    path=HERE/(sys.argv[1] if len(sys.argv)>1 else 'advanced_exact.json')
    raw=packet_bytes(path);packet=json.loads(raw);out=[];seen=set()
    for rec in packet['records']:
        key=rec['j'],rec['index'],rec['positive'];need(key not in seen,'duplicate root');seen.add(key)
        st=[*m.patterns(rec['j']),*m.partial_patterns(rec['j'])][rec['index']]
        if 'bulk' in rec:steps=replay(rec['bulk'],st,packet['planes']);closed=True;leaves=1
        elif rec.get('unsupported_partial'):closed=False;steps=0;leaves=1
        else:
            need(all(rec['base'][k]==rec[k] for k in ['j','index','positive']),'base identity')
            state=initialize(rec['base'],st,packet['planes']);closed,steps,leaves=tree_replay(state,rec['tree'],packet['planes'])
        out.append(dict(root=key,closed=closed,steps=steps,leaves=leaves));print('REPLAY',out[-1],flush=True)
    result=dict(status='PASS_CONDITIONAL_ADVANCED_TRACES_NOT_UPPER80',records=out,owner_inventory=inventory,sha256=hashlib.sha256(raw).hexdigest(),reflection_sources=REFLECTION_CHECKED)
    path.with_name(path.stem+'_verification.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
