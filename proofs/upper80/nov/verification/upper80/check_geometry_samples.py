"""Independent concrete-set regression checks; not a universal proof."""
import random,sys,json
from itertools import combinations_with_replacement
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import exact_geometry as g
from verify_easy_certificates import need

def main():
    rng=random.Random(81);cases=0;inequalities=0;clips=0;orderedclips=0;densityclips=0;innerclips=0;positionclips=0
    for r in [7,12,14,15,25,29,31,32]:
        for _ in range(3):
            ranks={'s':r,'t':64-r};core={};tails={};point={'rank_k':32-r}
            for s,n in ranks.items():
                core[s]=([*range(1,n),n+3] if _==0 else sorted(rng.sample(range(1,n+22),n)));R=core[s][-1]
                offs=sorted(rng.sample(range(1,25),4));tails[s]=[R+x for x in offs]
                point.update({'R'+s:R,'M'+s:tails[s][-1],'t'+s:sum(core[s])-n*(n+1)//2,'S'+s:sum(core[s])+sum(tails[s]),'x'+s:R-n})
                point.update({off+s:v for off,v in zip('abce',offs)})
                for i in [1,2]:
                    point['coreR'+str(i)+s]=core[s][-i-1]
                    point['taildev'+str(i)+s]=core[s][-i-1]-(n-i)
                point['B'+s]=len({a+b for a in offs for b in offs if a+b>offs[-1]})
                for tag,A in [('core',core[s]),('source',core[s]+tails[s])]:
                    point['phi'+tag+s]=min([len(A)]+[x-i+len(A)-i for i,x in enumerate(A,1)])
                A=core[s]+tails[s]
                for weight in range(1,11):point['chi'+str(weight)+s]=min([weight*len(A)]+[x-i+weight*(len(A)-i) for i,x in enumerate(A,1)])
                point.update({name+s:rng.randint(1,1000) for name in ['X','g','h','d']})
            D=[0,*core['s'],*tails['s'],*[-x for x in core['t']],*[-x for x in tails['t']]]
            point['K']=len({x+y for x in D for y in D});value=lambda row:sum(c*point[k] for k,c in row.items())
            for s in 'st':
                exclusions=sum(value(row)<=0 for row in g.fringe_pairs(s).values())
                need(point['B'+s]<=10-exclusions,'six inner pairs control actual tail fringe')
            _,orderrows,ordereqs=g.core_order_rows(32-r,32-r)
            for row,b,_ in orderrows:need(value(row)<=b,'actual core order mass')
            for row,b,_ in ordereqs:need(value(row)==b,'actual core order coordinate')
            for row,b,_ in g.core_order_truncation_rows():need(value(row)<=b,'one actual order truncation for every block weight')
            for row,b,_ in g.core_weighted_staircase_rows():need(value(row)<=b,'core weighted staircase with actual source truncation')
            cover,pairs,bound=g.source_cover_data()
            cover=[(value(lo)+lc,value(hi)+hc) for (lo,lc),(hi,hc) in cover]
            values=[value(f) for f in pairs.values()];inside=lambda x:any(lo<=x<=hi for lo,hi in cover)
            need(all(inside(x) or x in values for x in {a+b for a in D for b in D}),'three-interval source cover')
            need(value(bound)<=sum(not inside(x) for x in values)-3,'three-interval source cardinality')
            for s in 'st':
                windows,pairs,bound=g.source_window_data(s)
                total=sum(sum(value(br)+bc<value(f)<value(cr)+cc for f in pairs.values()) for (br,bc),(cr,cc) in windows)
                need(value(bound)<=total-2,'two-interval source fringe windows')
                windows,pairs,bound=g.source_window_data(s,True)
                total=sum(sum(value(br)+bc<value(f)<value(cr)+cc for f in pairs.values()) for (br,bc),(cr,cc) in windows)
                need(value(bound)<=total+2,'twice-trimmed source fringe windows')
            cover,pairs,bound=g.source_cover_data(True)
            cover=[(value(lo)+lc,value(hi)+hc) for (lo,lc),(hi,hc) in cover]
            vals=[value(f) for f in pairs.values()];inside=lambda x:any(lo<=x<=hi for lo,hi in cover)
            need(all(inside(x) or x in vals for x in {a+b for a in D for b in D}),'twice-trimmed source cover')
            need(value(bound)<=sum(not inside(x) for x in vals)+3,'twice-trimmed source cardinality')
            pp=list(combinations_with_replacement(range(-5,5),2))
            for j,h in pp:
                for k,l in pp:
                    row,b,label=g.sumset_row(j,h,k,l);need(value(row)<=b,'concrete inward source sumset');inequalities+=1
                    mask=sum(1<<pos for pos,i in enumerate((j,h,k,l)) if i<0)
                    row,b,label=g.sumset_row(j,h,k,l,mask);need(value(row)<=b,'maximum-removed inward source sumset');inequalities+=1
            for s in 'st':
                o='t' if s=='s' else 's';source=D if s=='s' else [-x for x in D]
                lam=point['d'+s]-2*(point['M'+s]+point['X'+s])-point['g'+s]
                hulls=g.hulls([],{},s,True);candidates=g.candidates([],{}, {},s,True)
                intervals=[(value(lo),value(hi)) for name,lo,hi in hulls];fixed={value(f) for f in candidates.values()}
                need(all(z in fixed or any(lo<=z<=hi for lo,hi in intervals) for z in {lam+x+y for x in source for y in source}),'leading source decomposition')
                hulls=g.gap_hulls([],{},s,'trim1');candidates=g.gap_candidates([],{}, {},s,'trim1')
                intervals=[(value(lo)+lc,value(hi)+hc) for name,(lo,lc),(hi,hc) in hulls];fixed={value(f) for f in candidates.values()}
                need(all(z in fixed or any(lo<=z<=hi for lo,hi in intervals) for z in {lam+x+y for x in source for y in source}),'trimmed leading decomposition')
                hulls=g.gap_hulls([],{},s,'trim2');candidates=g.gap_candidates([],{}, {},s,'trim2')
                intervals=[(value(lo)+lc,value(hi)+hc) for name,(lo,lc),(hi,hc) in hulls];fixed={value(f) for f in candidates.values()}
                need(all(z in fixed or any(lo<=z<=hi for lo,hi in intervals) for z in {lam+x+y for x in source for y in source}),'twice-trimmed leading decomposition')
                offsets=[point['R'+o]+1,-point['R'+s],point['S'+s]+point['R'+o]+1,point['S'+s]-point['R'+s]]
                for i in [1,2]:
                    offsets += [point['coreR'+str(i)+o]+1,-point['coreR'+str(i)+s],point['S'+s]+point['coreR'+str(i)+o]+1,point['S'+s]-point['coreR'+str(i)+s]]
                for off in 'abce':
                    negative_tail=point['R'+o]+point[off+o];positive_tail=point['R'+s]+point[off+s]
                    offsets += [negative_tail,negative_tail+1,point['S'+s]-positive_tail,point['S'+s]-positive_tail+1]
                offsets += [rng.randint(1-point['M'+s],point['S'+s]+point['M'+o]) for _ in range(8)]
                for first,second in zip(sorted(offsets),sorted(offsets)[1:]):
                    a,b='first'+s,'second'+s
                    for name,offset in [(a,first),(b,second)]:
                        point[name]=offset
                        point['l'+name]=sum(offset+x<=0 for x in source)
                        point['u'+name]=sum(offset+x>point['S'+s] for x in source)
                    for row,rhs,label in g.ordered_clip_rows(a,b,{a:{a:1},b:{b:1}}):
                        need(value(row)<=rhs,'proved order clips on actual translated source');orderedclips+=1
                for offset in offsets:
                    point['test_Z']=offset;name='test'+s
                    for typ,count in [('l',sum(offset+x<=0 for x in source)),('u',sum(offset+x>point['S'+s] for x in source))]:
                        need(0<=count<=72,'retained hull clips')
                        point[typ+name]=count
                        ordered=sorted(source if typ=='l' else [-x for x in source])
                        center=offset if typ=='l' else point['S'+s]-offset;threshold=1 if typ=='l' else 0
                        for krange in [(0,25),(32-r,32-r)]:
                            for i,row in g.exact_source_points(name,typ,*krange,True).items():
                                need(value(row)==ordered[i-1],'actual rank used in inverse clipping')
                                if center+value(row)>=threshold:need(count<=i-1,'surviving source point bounds clips above')
                                else:need(count>=i,'removed source point bounds clips below')
                                positionclips+=1
                        for row,b,label in g.clip_rows(name,typ,count,count,{name:{'test_Z':1}},0,25,True):
                            need(value(row)<=b,'actual source order statistic');clips+=1
                        for row,b,label in g.clip_rows(name,typ,count,count,{name:{'test_Z':1}},0,25,True,True):
                            need(value(row)<=b,'actual second/third source order statistic');clips+=1
                        for lo,hi in [(0,72),(max(0,count-3),min(72,count+4)),(count,count)]:
                            for row,b,label in g.clip_density_rows(name,typ,lo,hi,{name:{'test_Z':1}},0,25,True):
                                need(value(row)<=b,'integer clipping interval capacity');densityclips+=1
                            for row,b,label in g.inner_clip_rows(name,typ,lo,hi,{name:{'test_Z':1}},0,25):
                                need(value(row)<=b,'interior clipping with three top deviations subtracted');innerclips+=1
            cases+=1
    positivecases=0;h5cases=0;prefixcases=0
    for rank in range(7,33):
        for W in [1,2,3]:
            point={'rank_k':32-rank,'hole_W':W}
            for side,n in [('s',rank),('t',64-rank)]:
                X=([1,*range(3,n+2)] if W==1 else list(range(W+1,n+W+1)))
                bits=1
                for x in X:bits|=bits<<x
                h=sum(X)+1-bits.bit_count();need(h>=2*W,'positive test has required actual holes')
                point['t'+side]=sum(X)-n*(n+1)//2
                point['x'+side]=X[-1]-n
                for i in (1,2):point['taildev'+str(i)+side]=X[-i-1]-(n-i)
            for row,b,label in g.positive_side_mass_rows():need(sum(v*point[k] for k,v in row.items())<=b,'individual positive core mass')
            if W>=3:
                for side,n in [('s',rank),('t',64-rank)]:
                    if 18<=n<=38:
                        row,b,label=g.positive_h5_mass_row(side);need(sum(v*point[k] for k,v in row.items())<=b,'H5 individual core mass');h5cases+=1
            for side,n in [('s',rank),('t',64-rank)]:
                for removed in (1,2,3):
                    q=n-removed
                    if point['t'+side]<=q*(q-1)//2:
                        row,b,label=g.positive_prefix_mass_row(side,removed)
                        need(sum(v*point[k] for k,v in row.items())<=b,'positive incomplete-prefix mass');prefixcases+=1
            positivecases+=1
    result=dict(status='PASS_CONCRETE_GEOMETRY_REGRESSIONS_ONLY',sets=cases,inward_rows=inequalities,clip_rows=clips,ordered_clip_rows=orderedclips,clip_density_rows=densityclips,inner_clip_mass_rows=innerclips,position_clip_checks=positionclips,source_covers=cases,positive_side_mass_cases=positivecases,h5_side_mass_cases=h5cases,positive_prefix_mass_cases=prefixcases)
    print(json.dumps(result,indent=2));(HERE/'geometry_samples.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
