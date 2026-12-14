"""Concrete regression for shared core holes and fixed-slot overlap credit.

Random sets need not satisfy the original subset-sum condition. We check
the universal union-capacity statement from which the necessary rows follow.
"""
import json,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exact_geometry as geo
from verify_easy_certificates import need
m=geo.m

def verify():
    rng=random.Random(81080);cases=assignments=positive_assignments=0;best=0;leading_labels=0;central_points=0
    # Centers and fixed forms do not depend on the selected activity pattern.
    m.DISABLE_PLANES=True;m.build(list(m.patterns(5))[256],5,32)
    Z=m.build.last_Z;forms=m.fixed_forms()
    for rank in [7,14,25,29,31,32]:
        for trial in range(80):
            point={};core={};sides={}
            for s,n in [('s',rank),('t',64-rank)]:
                if trial%3==0:core[s]=list(range(1,n+1))
                elif trial%3==1:core[s]=list(range(1,n))+[n+rng.randrange(1,8)]
                else:core[s]=sorted(rng.sample(range(1,n+14),n))
                R=core[s][-1];offs=sorted(rng.sample(range(1,75),4));sides[s]=core[s]+[R+x for x in offs]
                point.update({'R'+s:R,'M'+s:sides[s][-1],'S'+s:sum(sides[s]),'x'+s:R-n})
                for i in (1,2):
                    point['coreR'+str(i)+s]=core[s][-i-1]
                    point['taildev'+str(i)+s]=core[s][-i-1]-(n-i)
                point.update({o+s:x for o,x in zip('abce',offs)})
                point.update({'X'+s:rng.randrange(1,160),'g'+s:rng.randrange(1,160),
                              'h'+s:rng.randrange(1,160),'d'+s:rng.randrange(50,1000)})
            val=lambda row:sum(c*point[k] for k,c in row.items())
            E={0,*core['s'],*[-x for x in core['t']]}
            D={0,*sides['s'],*[-x for x in sides['t']]};DD={x+y for x in D for y in D}
            holecount=point['xs']+point['xt']
            need(len(E)==65 and point['Rs']+point['Rt']+1-len(E)==holecount,'one canonical core hole count')
            ret=[];unions={};ordinary={};fixed={};low=set();high=set();overlap=set();base=2*len(DD)+84
            for s,o in [('s','t'),('t','s')]:
                source=D if s=='s' else {-x for x in D};S=point['S'+s]
                inside=lambda x:1<=x<=S
                lam=point['d'+s]-2*(point['M'+s]+point['X'+s])-point['g'+s]
                leading={lam+(x if s=='s' else -x) for x in DD};point['ell'+s]=sum(not inside(x) for x in leading)
                dense_intervals=[geo.leading_core_interval(s,i) for i in (0,1,2)]
                for lo,hi in dense_intervals:
                    for x in range(val(lo),val(hi)+1):need(x in leading,'dense core-sumset interval');central_points+=1
                ordinary[s]=set();unions[s]={x for x in leading if inside(x)};ns=0
                for name in Z:
                    if not name.endswith(s):continue
                    translated={val(Z[name])+x for x in source}
                    if min(translated)>S or max(translated)<1:continue
                    ret.append(name);ns+=1;hit={x for x in translated if inside(x)}
                    point['D'+name]=73-len(hit);ordinary[s]|=hit;unions[s]|=hit
                base+=73*ns;point['L'+s.upper()]=len(DD)+73*ns-len(unions[s])
                fixed[s]=set()
                for label,f in forms.items():
                    if ('+' if s=='s' else '-') not in label:continue
                    x=val(f)
                    if x<=0:low.add(label)
                    elif x>S:high.add(label)
                    else:
                        fixed[s].add(x)
                        if x in unions[s]:overlap.add(label)
                        if any(val(lo)<=x<=val(hi) for lo,hi in dense_intervals):leading_labels+=1
            e=len(low)+len(high)-sum(bool(set(g)&low) for g in m.GROUPS)
            O=len(overlap);point['fixed_overlap']=O
            total=sum(len(unions[s]|fixed[s]) for s in 'st');point['delta']=base-total
            for row,b,label in geo.fixed_overlap_rows(ret,e)[:2]:need(val(row)<=b,'actual fixed/resource union loss')
            need(total<=base-point['LS']-point['LT']-e-O,'fixed overlap union capacity')
            choices=[]
            for label,f in forms.items():
                if label in low|high:continue
                s='s' if '+' in label else 't'
                for name in ret:
                    if not name.endswith(s):continue
                    offset=val(geo.fixed_core_offset(forms,Z,label,name))
                    if -point['Rt']<=offset<=point['Rs']:choices.append((offset,label,name))
            used_labels=set();used_offsets=set();q=0
            for offset,label,name in sorted(choices):
                if label in used_labels or offset in used_offsets:continue
                used_labels.add(label);used_offsets.add(offset);q+=1
            need(q-holecount<=O,'shared core holes for distinct assigned offsets')
            assignments+=q;positive_assignments+=q>holecount;best=max(best,q-holecount);cases+=1
    need(cases==480 and assignments>500 and positive_assignments>30,'nonvacuous fixed-overlap sample')
    return dict(status='PASS_FIXED_OVERLAP_GEOMETRY_NOT_GLOBAL_PROOF',sets=cases,assigned_labels=assignments,
                positive_credit_cases=positive_assignments,maximum_sample_credit=best,
                leading_covered_labels=leading_labels,guaranteed_core_sum_points=central_points)

if __name__=='__main__':print(json.dumps(verify(),indent=2))
