"""Reject deliberate corruptions at the actual exact-verifier interfaces."""
import json,copy,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from packet_io import packet_bytes,packet_exists
from verify_advanced import need,proof,validated_plane,initialize,step_replay,tree_replay,append,m,balanced_reflection
from verify_easy_certificates import consequence
from verify_model_coverage import check_keys

def verify():
    rejected=[]
    def reject(label,fn):
        try:fn()
        except (ValueError,KeyError,TypeError,IndexError):rejected.append(label)
        else:raise ValueError('invalid mutation accepted: '+label)
    reject('negative Farkas multiplier',lambda:consequence(dict(weights=[['r',0,-1]],denominator=1),[({'x':1},-1,'r')],[]))
    reject('negative Farkas residual',lambda:consequence(dict(weights=[['r',0,1]],denominator=1),[({'x':-1},-1,'r')],[]))
    reject('zero contradiction',lambda:consequence(dict(weights=[['r',0,1]],denominator=1),[({'x':1},0,'r')],[]))
    reject('non-strict integer rounding',lambda:proof(dict(certificate=dict(weights=[['r',0,1]],denominator=1),rounded=True),[({'x':1},1,'r')],[],{'x':1},0))
    keys={(1,0,False),(1,1,False)}
    reject('missing catalogue root',lambda:check_keys([(1,0,False)],keys))
    reject('duplicate catalogue root',lambda:check_keys([*keys,(1,0,False)],keys))
    complete=HERE/'advanced_complete.json'
    packet=json.loads(packet_bytes(complete if packet_exists(complete) else HERE/'advanced_tail.json'))
    rec=next(r for r in packet['records'] if r['index']==219 and not r['positive'])
    st=[*m.patterns(rec['j']),*m.partial_patterns(rec['j'])][rec['index']]
    state=initialize(rec['base'],st,packet['planes'])
    need('children' in rec['tree'],'expected actual branch tree')
    bad=copy.deepcopy(rec['tree']);bad['children'].pop()
    reject('missing complementary branch',lambda:tree_replay(copy.deepcopy(state),bad,packet['planes']))
    packet=json.loads(packet_bytes(complete if packet_exists(complete) else HERE/'advanced_zero_misc.json'))
    rec=next(r for r in packet['records'] if r['index']==266)
    st=list(m.patterns(rec['j']))[rec['index']]
    state=initialize(rec['base'],st,packet['planes'])
    found={}
    def scan(s,node):
        for step in node['trace']:
            if step['kind']=='gap' and 'gap' not in found:found['gap']=(copy.deepcopy(s),copy.deepcopy(step))
            step_replay(s,step,packet['planes'])
            if 'gap' in found:return
        if 'children' in node:
            for i,child in enumerate(node['children']):
                sub=copy.deepcopy(s);r=node['split']['row'];b=node['split']['cut']
                append(sub,r if i==0 else {k:-v for k,v in r.items()},b if i==0 else -b-1,'split',False)
                scan(sub,child)
                if 'gap' in found:return
    scan(copy.deepcopy(state),rec['tree']);need('gap' in found,'expected gap proof')
    s,gap=found['gap'];step_replay(copy.deepcopy(s),gap,packet['planes'])
    bad=copy.deepcopy(gap);bad['hulls'].pop()
    reject('missing leading/core hull',lambda:step_replay(copy.deepcopy(s),bad,packet['planes']))
    bad=copy.deepcopy(gap);bad['capacity']+=1
    reject('incorrect independent-set capacity',lambda:step_replay(copy.deepcopy(s),bad,packet['planes']))
    import exact_geometry as geo
    invname=state['ret'][0];ikl,ikh=state['bounds']['rank_k']
    inv=dict(kind='inverse_clip',name=invname,typ='l',index=10,direction='upper',which=0,klo=ikl,khi=ikh,core_order=False,certificate=dict(weights=[],denominator=1),rounded=False)
    inverse_state=copy.deepcopy(state)
    rr,bb,_=geo.inverse_clip_rows(invname,'l',10,'upper',state['Z'],ikl,ikh,False)[0]
    premise_index=len(inverse_state['rows']);append(inverse_state,{k:-v for k,v in rr.items()},-bb-1,'conditional inverse clipping fixture',False)
    valid_inverse=dict(inv,certificate=dict(weights=[['r',premise_index,1]],denominator=1))
    step_replay(inverse_state,valid_inverse,packet['planes'])
    need(inverse_state['bounds']['l'+invname][1]==9,'valid inverse clip updates actual count bound')
    reject('inverse clip with invalid threshold',lambda:step_replay(copy.deepcopy(state),dict(inv,index=0),packet['planes']))
    reject('inverse clip with nonexistent necessary row',lambda:step_replay(copy.deepcopy(state),dict(inv,which=99),packet['planes']))
    reject('inverse clip with unavailable actual order',lambda:step_replay(copy.deepcopy(state),dict(inv,core_order=True),packet['planes']))
    reject('inverse clip with changed rank interval',lambda:step_replay(copy.deepcopy(state),dict(inv,khi=ikh+1),packet['planes']))
    for which,(rr,bb,_) in enumerate(geo.inverse_clip_rows(invname,'l',10,'upper',state['Z'],ikl,ikh,False)):
        if any(v<0 for v in rr.values()) or -bb-1<0:
            reject('inverse clip without strict refutation',lambda:step_replay(copy.deepcopy(state),dict(inv,which=which),packet['planes']));break
    else:raise ValueError('expected nontrivial inverse clipping row')
    # Exercise the tail forest interface with explicit conditional guard
    # premises. This fixture is not a catalogue-root proof.
    tail_state=copy.deepcopy(state);edge=0;aa,bb,gg=tail_state['edges'][edge]
    need(aa.startswith('L') and bb in tail_state['ret'],'leading edge fixture')
    def tail_premise(row,bound):
        i=len(tail_state['rows']);append(tail_state,row,bound,'conditional tail forest fixture',False)
        return dict(certificate=dict(weights=[['r',i,1]],denominator=1),rounded=False)
    direction=tail_premise({k:-v for k,v in gg.items()},0)
    tail_items=[]
    for side in ('s','t'):
        tail_items.append(dict(side=side,offset='a',proofs=[tail_premise(row,bound) for row,bound in geo.tail_overlap_guards(gg,side,'a')]))
    tail_credit=dict(edge=edge,direction=direction,items=tail_items)
    tail_step=dict(kind='tail_forest',edges=[edge],roots=[n for n in tail_state['ret'] if n!=bb],constants={},e=tail_state['e'],overlap=False,credits=[tail_credit])
    step_replay(copy.deepcopy(tail_state),tail_step,packet['planes'])
    reject('tail forest missing component root',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,roots=[]),packet['planes']))
    reject('tail forest duplicated edge credit',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,credits=[tail_credit,tail_credit]),packet['planes']))
    reject('tail forest double-counts compression and tail overlap',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,constants={edge:0}),packet['planes']))
    reject('tail forest duplicated tail point',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,credits=[dict(tail_credit,items=[tail_items[0],tail_items[0]])]),packet['planes']))
    reject('tail forest missing containment guard',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,credits=[dict(tail_credit,items=[dict(tail_items[0],proofs=tail_items[0]['proofs'][:1])])]),packet['planes']))
    reject('tail forest invented tail point',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,credits=[dict(tail_credit,items=[dict(tail_items[0],offset='z')])]),packet['planes']))
    reject('tail forest overlap count without definition',lambda:step_replay(copy.deepcopy(tail_state),dict(tail_step,overlap=True),packet['planes']))
    candidates=geo.candidates(s['ret'],s['Z'],s['forms'],gap['side'],gap.get('decomposition')=='core')
    for i,item in enumerate(gap['outside']):
        br,bc=gap['B'];cr,cc=gap['C'];f=candidates[item['name']]
        row,b=(m.add((1,f),(-1,br)),bc) if item['direction']=='left' else (m.add((1,cr),(-1,f)),-cc)
        if any(v>0 for v in row.values()) or b<0:
            bad=copy.deepcopy(gap);bad['outside'][i]['certificate']['weights']=[]
            reject('unproved candidate exclusion',lambda:step_replay(copy.deepcopy(s),bad,packet['planes']));break
    else:raise ValueError('expected a nontrivial candidate exclusion')
    args=(32,5,0,0,0,72,0);key=','.join(map(str,args))
    reject('invalid endpoint vertex',lambda:validated_plane(args,{key:[[0,0,0,1,-1]]}))
    reject('nonmonotone endpoint relaxation',lambda:validated_plane(args,{key:[[2,0,0,1,10**9]]}))
    lo,hi=state['bounds']['rank_k']
    reject('unlicensed core order rank',lambda:step_replay(copy.deepcopy(state),dict(kind='core_order',klo=lo+1,khi=hi),packet['planes']))
    reject('source windows before core order introduction',lambda:step_replay(copy.deepcopy(state),dict(kind='source_windows',trim2=True,side='s'),packet['planes']))
    order_state=copy.deepcopy(state);order=dict(kind='core_order',klo=lo,khi=hi)
    step_replay(order_state,order,packet['planes'])
    reject('duplicate core order introduction',lambda:step_replay(copy.deepcopy(order_state),order,packet['planes']))
    setup=dict(kind='fixed_overlap_setup',e=state['e'])
    overlap_state=copy.deepcopy(state);step_replay(overlap_state,setup,packet['planes'])
    reject('duplicate fixed overlap definition',lambda:step_replay(copy.deepcopy(overlap_state),setup,packet['planes']))
    reject('fixed overlap with invented fixed credit',lambda:step_replay(copy.deepcopy(state),dict(setup,e=state['e']+1),packet['planes']))
    chosen_source=state['ret'][0];side=chosen_source[-1]
    label=next(k for k in state['forms'] if ('+' if side=='s' else '-') in k)
    empty_proof=dict(certificate=dict(weights=[],denominator=1),rounded=False)
    assignment=dict(label=label,source=chosen_source,proofs=[empty_proof]*4)
    assigned=dict(kind='core_fixed_overlap',items=[assignment],order=[],count=1)
    reject('core fixed credit without defined overlap',lambda:step_replay(copy.deepcopy(state),assigned,packet['planes']))
    reject('unproved positive fixed-core assignment',lambda:step_replay(copy.deepcopy(overlap_state),assigned,packet['planes']))
    reject('fixed core assignment on a different side',lambda:step_replay(copy.deepcopy(overlap_state),dict(assigned,items=[dict(assignment,label=next(k for k in state['forms'] if ('-' if side=='s' else '+') in k))]),packet['planes']))
    reject('missing distinct-offset order',lambda:step_replay(copy.deepcopy(overlap_state),dict(assigned,items=[assignment,assignment],count=2),packet['planes']))
    reject('wrong shared-hole assignment count',lambda:step_replay(copy.deepcopy(overlap_state),dict(assigned,count=2),packet['planes']))
    lead_assignment=dict(label=label,proofs=[empty_proof]*4)
    leading_assigned=dict(kind='leading_fixed_overlap',items=[lead_assignment],count=1)
    reject('leading fixed credit without defined overlap',lambda:step_replay(copy.deepcopy(state),leading_assigned,packet['planes']))
    reject('unproved fixed label inside dense leading interval',lambda:step_replay(copy.deepcopy(overlap_state),leading_assigned,packet['planes']))
    reject('wrong dense leading label count',lambda:step_replay(copy.deepcopy(overlap_state),dict(leading_assigned,count=2),packet['planes']))
    reject('missing dense leading containment proof',lambda:step_replay(copy.deepcopy(overlap_state),dict(leading_assigned,items=[dict(lead_assignment,proofs=[empty_proof]*3)]),packet['planes']))
    reject('leading interval with unavailable trimmed core',lambda:step_replay(copy.deepcopy(overlap_state),dict(leading_assigned,items=[dict(lead_assignment,removed=2)]),packet['planes']))
    reject('leading interval with unsupported trim depth',lambda:step_replay(copy.deepcopy(overlap_state),dict(leading_assigned,items=[dict(lead_assignment,removed=3)]),packet['planes']))
    overlap_ep=dict(kind='overlap_endpoints',e=state['e'],lower=1,bounds=state['bounds'],**empty_proof)
    reject('overlap endpoints without defined count',lambda:step_replay(copy.deepcopy(state),overlap_ep,packet['planes']))
    reject('overlap endpoints without proved positive credit',lambda:step_replay(copy.deepcopy(overlap_state),overlap_ep,packet['planes']))
    reject('overlap endpoints with invented baseline credit',lambda:step_replay(copy.deepcopy(overlap_state),dict(overlap_ep,e=state['e']+1),packet['planes']))
    wrong_bounds=copy.deepcopy(state['bounds']);wrong_bounds['rank_k']=(0,0)
    reject('overlap endpoints with invented localization',lambda:step_replay(copy.deepcopy(overlap_state),dict(overlap_ep,bounds=wrong_bounds),packet['planes']))
    reject('forest overlap without defined actual count',lambda:step_replay(copy.deepcopy(state),dict(kind='forest',edges=[],roots=state['ret'],constants={},e=state['e'],overlap=True),packet['planes']))
    cc=geo.gap_candidates(s['ret'],s['Z'],s['forms'],gap['side'],gap.get('decomposition','full'))
    a,b=list(cc)[:2];need(cc[a]!=cc[b],'distinct candidate mutation')
    bad=copy.deepcopy(gap);bad['duplicates']=[dict(name=a,representative=b,proofs=[dict(certificate=dict(weights=[],denominator=1),rounded=False)]*2)]
    reject('unproved candidate identity',lambda:step_replay(copy.deepcopy(s),bad,packet['planes']))
    _,source_candidates,_=geo.source_cover_data(True)
    ca,cb=next((a,b) for a in source_candidates for b in source_candidates if a!=b and source_candidates[a]!=source_candidates[b])
    fake_duplicates=[dict(name=ca,representative=cb,proofs=[dict(certificate=dict(weights=[],denominator=1),rounded=False)]*2)]
    reject('unproved source-cover candidate identity',lambda:step_replay(copy.deepcopy(order_state),dict(kind='source_cover',trim2=True,guards=[],duplicates=fake_duplicates),packet['planes']))
    _,window_candidates,_=geo.source_window_data('s',True)
    ca,cb=next((a,b) for a in window_candidates for b in window_candidates if a!=b and window_candidates[a]!=window_candidates[b])
    fake_window_duplicates=[dict(name=ca,representative=cb,proofs=[dict(certificate=dict(weights=[],denominator=1),rounded=False)]*2)]
    reject('unproved source-window candidate identity',lambda:step_replay(copy.deepcopy(order_state),dict(kind='source_windows',trim2=True,side='s',duplicates=fake_window_duplicates),packet['planes']))
    a,b=next((a,b) for a in state['ret'] for b in state['ret'] if a!=b and a[-1]==b[-1] and not any(x==a and y==b for x,y,g in state['edges']))
    reject('clipping monotonicity without proved center order',lambda:step_replay(copy.deepcopy(state),dict(kind='edge_clips',first=a,second=b),packet['planes']))
    a,b=next((a,b) for a in state['ret'] for b in state['ret'] if a[-1]!=b[-1])
    reject('clipping monotonicity for different physical sources',lambda:step_replay(copy.deepcopy(state),dict(kind='edge_clips',first=a,second=b),packet['planes']))
    reject('forest edge between different physical sources',lambda:step_replay(copy.deepcopy(state),dict(kind='edge',first=a,second=b),packet['planes']))
    inactive=next(name for name in state['Z'] if name not in state['ret'])
    reject('forest edge to an inactive translate',lambda:step_replay(copy.deepcopy(state),dict(kind='edge',first=a,second=inactive),packet['planes']))
    def normalized(row):return {k:v for k,v in row.items() if v}
    a,b=next((a,b) for a,b,g in state['edges'] if a in state['ret'] and b in state['ret'] and normalized(g)==normalized(m.add((1,state['Z'][a]),(-1,state['Z'][b]))))
    need(any(v>0 for v in m.add((1,state['Z'][a]),(-1,state['Z'][b])).values()),'nontrivial reversed native edge')
    reject('native forest orientation is not center order',lambda:step_replay(copy.deepcopy(state),dict(kind='edge_clips',first=a,second=b,certificate=dict(weights=[],denominator=1),rounded=False),packet['planes']))
    reject('unproved four-tail pair exclusion',lambda:step_replay(copy.deepcopy(state),dict(kind='tail_fringe',side='s',bound=9,excluded=[dict(name='aa',certificate=dict(weights=[],denominator=1),rounded=False)]),packet['planes']))
    reject('wrong four-tail fringe count',lambda:step_replay(copy.deepcopy(state),dict(kind='tail_fringe',side='s',bound=9,excluded=[]),packet['planes']))
    reject('nonexistent inner tail pair',lambda:step_replay(copy.deepcopy(state),dict(kind='tail_fringe',side='s',bound=9,excluded=[dict(name='ee')]),packet['planes']))
    reject('tail threshold without actual fringe lower bound',lambda:step_replay(copy.deepcopy(state),dict(kind='tail_threshold',side='s',lower=10,certificate=dict(weights=[],denominator=1),rounded=False),packet['planes']))
    reject('nonexistent tail threshold',lambda:step_replay(copy.deepcopy(state),dict(kind='tail_threshold',side='s',lower=7),packet['planes']))
    reject('invalid tail threshold side',lambda:step_replay(copy.deepcopy(state),dict(kind='tail_threshold',side='x',lower=5),packet['planes']))
    name=state['ret'][0];klo,khi=state['bounds']['rank_k']
    density=dict(kind='clip_density',name=name,typ='l',lo=0,hi=72,klo=klo,khi=khi,core_order=False)
    reject('clip density with invented count localization',lambda:step_replay(copy.deepcopy(state),dict(density,lo=1),packet['planes']))
    reject('clip density on a virtual leading root',lambda:step_replay(copy.deepcopy(state),dict(density,name='Ls'),packet['planes']))
    reject('clip density with unavailable inner order statistics',lambda:step_replay(copy.deepcopy(state),dict(density,core_order=True),packet['planes']))
    inner={k:v for k,v in density.items() if k!='core_order'};inner['kind']='clip_inner_mass'
    reject('inner clip mass without introduced top deviations',lambda:step_replay(copy.deepcopy(state),inner,packet['planes']))
    reject('inner clip mass with invented clipping interval',lambda:step_replay(copy.deepcopy(order_state),dict(inner,hi=71),packet['planes']))
    position=dict(kind='position_clip',name=name,typ='l',index=5,direction='upper',klo=klo,khi=khi,core_order=False,**empty_proof)
    reject('unproved ordered point gives no clipping bound',lambda:step_replay(copy.deepcopy(state),position,packet['planes']))
    reject('inverse clipping on an unknown source rank',lambda:step_replay(copy.deepcopy(state),dict(position,index=8),packet['planes']))
    reject('inverse clipping zero rank without fixed core rank',lambda:step_replay(copy.deepcopy(state),dict(position,index=37),packet['planes']))
    reject('inverse clipping without actual inner core points',lambda:step_replay(copy.deepcopy(state),dict(position,index=6,core_order=True),packet['planes']))
    reject('inverse clipping on a virtual leading root',lambda:step_replay(copy.deepcopy(state),dict(position,name='Ls'),packet['planes']))
    reject('inverse clipping with invented rank localization',lambda:step_replay(copy.deepcopy(state),dict(position,khi=khi-1),packet['planes']))
    lead=dict(kind='leading_density',side='s',hi=72,klo=klo,khi=khi,core_order=False)
    reject('leading density without a proved loss cap',lambda:step_replay(copy.deepcopy(state),lead,packet['planes']))
    leadstate=copy.deepcopy(state);leadstate['bounds']['ells']=(0,73)
    reject('leading density when an embedded source can miss',lambda:step_replay(leadstate,dict(lead,hi=73),packet['planes']))
    need(state['positive'] is False,'zero-hole control state')
    reject('individual positive mass at zero-hole entry',lambda:step_replay(copy.deepcopy(state),dict(kind='positive_side_mass'),packet['planes']))
    h5state=copy.deepcopy(state);h5state['positive']=True;h5state['bounds']['hole_W']=(1,7);h5state['bounds']['rank_k']=(0,6)
    reject('H5 mass without enough holes',lambda:step_replay(copy.deepcopy(h5state),dict(kind='positive_h5_mass',side='s',klo=0,khi=6,Wlo=1),packet['planes']))
    h5state['bounds']['hole_W']=(3,7);h5state['bounds']['rank_k']=(0,7)
    reject('H5 mass beyond proved rank range',lambda:step_replay(copy.deepcopy(h5state),dict(kind='positive_h5_mass',side='t',klo=0,khi=7,Wlo=3),packet['planes']))
    reject('H5 mass with invented rank localization',lambda:step_replay(copy.deepcopy(h5state),dict(kind='positive_h5_mass',side='t',klo=0,khi=6,Wlo=3),packet['planes']))
    prefixstate=copy.deepcopy(order_state);prefixstate['positive']=True;prefixstate['j']=1;prefixstate['bounds']['rank_k']=(0,0);prefixstate['bounds']['hole_W']=(1,7)
    reject('prefix mass when a late first gap is possible',lambda:step_replay(copy.deepcopy(prefixstate),dict(kind='positive_prefix_mass',side='s',removed=3,klo=0,khi=0,Whi=7),packet['planes']))
    reject('prefix mass with invented hole upper bound',lambda:step_replay(copy.deepcopy(prefixstate),dict(kind='positive_prefix_mass',side='s',removed=3,klo=0,khi=0,Whi=1),packet['planes']))
    reject('prefix mass with unavailable fourth deviation',lambda:step_replay(copy.deepcopy(prefixstate),dict(kind='positive_prefix_mass',side='s',removed=4,klo=0,khi=0,Whi=7),packet['planes']))
    refstep=dict(source_root=[5,268,False],source_sha256='0'*64)
    reject('reflection without balanced ranks',lambda:balanced_reflection(copy.deepcopy(state),refstep))
    refstate=copy.deepcopy(state);refstate['bounds']['rank_k']=(0,0)
    reject('reflection with wrong activity pattern',lambda:balanced_reflection(copy.deepcopy(refstate),refstep))
    refstate['st']=list(m.patterns(5))[256]
    reject('reflection with wrong source checksum',lambda:balanced_reflection(copy.deepcopy(refstate),refstep))
    reject('reflection with different or cyclic source root',lambda:balanced_reflection(copy.deepcopy(refstate),dict(refstep,source_root=[5,256,False])))
    reject('reflection terminal also marked open',lambda:tree_replay(copy.deepcopy(refstate),dict(trace=[],reflection=refstep,open=True),packet['planes']))
    return dict(status='PASS_NEGATIVE_CONTROLS',rejected=rejected)

if __name__=='__main__':
    result=verify();(HERE/'negative_controls_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
