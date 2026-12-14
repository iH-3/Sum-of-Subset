"""Standard-library reconstruction rules for source geometry certificates."""
from fractions import Fraction as Q
from math import lcm,gcd
from functools import lru_cache
import uniform_system as u
m=u.m

def integral_row(row,b,label):
    den=lcm(*(Q(x).denominator for x in [*row.values(),b]))
    rr={k:int(v*den) for k,v in row.items() if v};bb=int(b*den);g=gcd(*rr.values(),bb) or 1
    return {k:v//g for k,v in rr.items()},bb//g,label

def clip_rows(name,typ,lo,hi,Z,klo,khi,exact_extrema=False,core_order=False):
    s=name[-1];o='t' if s=='s' else 's'
    C=Z[name] if typ=='l' else m.add((1,{'S'+s:1}),(-1,Z[name]));cs=0 if typ=='l' else 1
    p,n=(s,o) if typ=='l' else (o,s)
    def loc(i,upper):
        if i<=4:return {'R'+n:-1,'ecba'[i-1]+n:-1},0
        if i>=70:return {'R'+p:1,'abce'[i-70]+p:1},0
        if exact_extrema and i==5:return {'R'+n:-1},0
        if exact_extrema and i==69:return {'R'+p:1},0
        if core_order and i in [6,7]:return {'coreR'+str(i-5)+n:-1},0
        if core_order and i in [67,68]:return {'coreR'+str(69-i)+p:1},0
        row={'rank_k':-1 if n=='t' else 1};constant=i-37
        if upper:
            if i>37+(klo if n=='t' else -khi):row['t'+p]=Q(1,70-i)
        elif i<37+(khi if n=='t' else -klo):row['t'+n]=-Q(1,i-4)
        return row,constant
    row,c=loc(hi+1,True)
    out=[integral_row(m.add((-1,C),(-1,row)),cs+c-1,'actual survivor')]
    if lo:
        row,c=loc(lo,False);out.append(integral_row(m.add((1,C),(1,row)),-cs-c,'actual removed'))
    return out

def monotone_rows(ret,Z):
    out=[]
    for s in 'st':
        for chain in (m.CHAIN,('beta','alpha','H','O')):
            active=[n+s for n in chain if n+s in ret]
            for a,b in zip(active,active[1:]):
                gap=m.add((1,Z[b]),(-1,Z[a]))
                for row in ({'l'+b:1,'l'+a:-1},{'u'+a:1,'u'+b:-1}):
                    out.extend([(row,0,'clipping order'),(m.add((-1,row),(-1,gap)),0,'clipping Lipschitz')])
    return out

def ordered_clip_rows(a,b,Z):
    """Clipping counts are monotone and 1-Lipschitz in an integer shift."""
    gap=m.add((1,Z[b]),(-1,Z[a]));out=[]
    for row in ({'l'+b:1,'l'+a:-1},{'u'+a:1,'u'+b:-1}):
        out.extend([(row,0,'proved order clipping'),(m.add((-1,row),(-1,gap)),0,'proved order clipping Lipschitz')])
    return out

def fixed_core_offset(forms,Z,label,source):
    """Return the assigned point in the single canonical core E."""
    offset=m.add((1,forms[label]),(-1,Z[source]))
    return offset if source.endswith('s') else {k:-v for k,v in offset.items()}

def tail_overlap_guards(gap,side,offset):
    other='t' if side=='s' else 's'
    shifted=m.add((1,{'R'+side:1,offset+side:1}),(-1,gap))
    return [(m.add((-1,shifted),(-1,{'R'+other:1})),0),
            (m.add((1,shifted),(-1,{'R'+side:1})),0)]

def fixed_overlap_rows(ret,e):
    """Fixed slots already covered by ordinary resources are unavailable."""
    out=[(m.add((1,{'ells':1,'ellt':1,'fixed_overlap':1,'delta':-1}),
                (1,{'D'+n:1 for n in ret})),-e,'overlapping fixed slots and native loss'),
         ({'LS':1,'LT':1,'fixed_overlap':1,'delta':-1},-e,'overlapping fixed slots and union loss')]
    for s in 'st':
        out.append(({'S'+s:1,'K':-1,'fixed_overlap':1,'hole_W':-1},
                    73*sum(n.endswith(s) for n in ret)+84-e,'overlapping fixed slots physical capacity'))
    return out

def leading_core_interval(s,removed=0):
    """An integer interval guaranteed inside the translated E+E."""
    o='t' if s=='s' else 's'
    radius='R' if removed==0 else 'coreR'+str(removed)
    deviation='x' if removed==0 else 'taildev'+str(removed)
    holes={deviation+'s':1,deviation+'t':1}
    lam={'d'+s:1,'M'+s:-2,'X'+s:-2,'g'+s:-1}
    return (m.add((1,lam),(-2,{radius+o:1}),(2,holes)),
            m.add((1,lam),(2,{radius+s:1}),(-2,holes)))

def clip_density_rows(name,typ,lo,hi,Z,klo,khi,core_order=False):
    """Use integer interval capacity between a known rank and the threshold.

    The old endpoint rows have already been cleared to primitive integers,
    so build them at the affine level by recovering their positive scale
    from the coefficient of the center. A fresh temporary center avoids
    cancellation against an order statistic.
    """
    marker='density_center';zz={name:{marker:1}}
    # For upper clipping C=S-Z; replacing Z by the marker leaves the
    # marker coefficient positive. Lower clipping has it negative.
    endpoints=clip_rows(name,typ,lo,hi,zz,klo,khi,True,core_order)
    out=[]
    for index,(row,rhs,label) in enumerate(endpoints):
        row=dict(row);coefficient=row.pop(marker);scale=abs(coefficient)
        row=m.add((1,row),(coefficient,Z[name]))
        row[typ+name]=row.get(typ+name,0)+(-scale if index==0 else scale)
        rhs+=(-hi*scale if index==0 else lo*scale)
        out.append((row,rhs,'integer clipping interval capacity'))
    return out

def leading_clip_density_rows(s,hi,klo,khi,core_order=False):
    """Both embedded source copies lose at most the leading loss ell."""
    o='t' if s=='s' else 's'
    lam={'d'+s:1,'M'+s:-2,'X'+s:-2,'g'+s:-1};name='anchor'+s;out=[]
    centers=[m.add((1,lam),(1,{'M'+s:1})),m.add((1,lam),(-1,{'M'+o:1}))]
    for center in centers:
        for typ in 'lu':
            row,rhs,label=clip_density_rows(name,typ,0,hi,{name:center},klo,khi,core_order)[0]
            row=dict(row);coefficient=row.pop(typ+name)
            row['ell'+s]=row.get('ell'+s,0)+coefficient
            out.append((row,rhs,'embedded source integer interval capacity'))
    return out

def inner_clip_rows(name,typ,lo,hi,Z,klo,khi):
    """Interior order bounds after subtracting the three known top deviations."""
    s=name[-1];o='t' if s=='s' else 's'
    C=Z[name] if typ=='l' else m.add((1,{'S'+s:1}),(-1,Z[name]))
    sigma=0 if typ=='l' else 1;p,n=(s,o) if typ=='l' else (o,s);out=[]
    def remainder(side):return {'t'+side:1,'x'+side:-1,'taildev1'+side:-1,'taildev2'+side:-1}
    for upper,i in [(True,hi+1),(False,lo)]:
        if not 8<=i<=66:continue
        row={'rank_k':-1 if n=='t' else 1};constant=i-37
        if upper and i>37+(klo if n=='t' else -khi):row=m.add((1,row),(Q(1,67-i),remainder(p)))
        if not upper and i<37+(khi if n=='t' else -klo):row=m.add((1,row),(-Q(1,i-7),remainder(n)))
        if upper:
            base=m.add((-1,C),(-1,row));bound=sigma+constant-1
            out.append(integral_row(base,bound,'inner mass survivor'))
            out.append(integral_row(m.add((1,base),(-1,{typ+name:1})),bound-hi,'inner mass survivor capacity'))
        else:
            base=m.add((1,C),(1,row));bound=-sigma-constant
            out.append(integral_row(base,bound,'inner mass removed'))
            out.append(integral_row(m.add((1,base),(1,{typ+name:1})),bound+lo,'inner mass removed capacity'))
    return out

def exact_source_points(name,typ,klo,khi,core_order=False):
    """Known actual ranks in D, or in its reflection for upper clipping."""
    s=name[-1];o='t' if s=='s' else 's';p,n=(s,o) if typ=='l' else (o,s)
    out={i:{'R'+n:-1,'ecba'[i-1]+n:-1} for i in range(1,5)}
    out.update({i:{'R'+p:1,'abce'[i-70]+p:1} for i in range(70,74)})
    out.update({5:{'R'+n:-1},69:{'R'+p:1}})
    if core_order:out.update({6:{'coreR1'+n:-1},7:{'coreR2'+n:-1},67:{'coreR2'+p:1},68:{'coreR1'+p:1}})
    if klo==khi:out[37+(klo if n=='t' else -klo)]={}
    return out

def inverse_clip_rows(name,typ,index,direction,Z,klo,khi,core_order=False):
    """Necessary integer rows under the opposite clipping-count hypothesis.

    Negating any one row refutes that hypothesis.  The hypothetical
    range is [index,72] for an upper conclusion, [0,index-1] for lower.
    """
    lo,hi=(index,72) if direction=='upper' else (0,index-1)
    out=clip_rows(name,typ,lo,hi,Z,klo,khi,True,core_order)
    out+=clip_density_rows(name,typ,lo,hi,Z,klo,khi,core_order)
    if core_order:out+=inner_clip_rows(name,typ,lo,hi,Z,klo,khi)
    return out

def source_tails(s):
    o='t' if s=='s' else 's';out={}
    for off in 'abce':
        out['positive_'+off]={'R'+s:1,off+s:1}
        out['negative_'+off]={'R'+o:-1,off+o:-1}
    return out

def fringe_pairs(s):
    from itertools import combinations_with_replacement
    return {a+b:m.add((1,{a+s:1}),(1,{b+s:1}),(-1,{'e'+s:1}))
            for a,b in combinations_with_replacement('abc',2)}

def fringe_threshold_rows(s,lower):
    """Integer interval capacities of the inner four-tail pair sums."""
    rows=[]
    for threshold,terms,rhs in [(5,{'c':-2},4),(6,{'b':-1,'c':-1},5),
                               (8,{'b':-2},7),(8,{'a':-1,'c':-1},7),
                               (9,{'a':-1,'b':-1},8),(10,{'a':-2},9)]:
        if lower>=threshold:
            row={'e'+s:1,'B'+s:1};row.update({k+s:v for k,v in terms.items()})
            rows.append((row,rhs,'integer four-tail threshold'))
    return rows

def positive_side_mass_rows():
    # Main positive-hole entry: h_v >= z >= w = 2W and, for
    # each primitive non-AP core, mu_v >= r_v-3. Thus tau_v>=r_v-3+2W.
    return [({'ts':-1,'rank_k':-1,'hole_W':2},-29,'positive side core mass'),
            ({'tt':-1,'rank_k':1,'hole_W':2},-29,'positive side core mass')]

def positive_h5_mass_row(s):
    return {'t'+s:-1,'rank_k':-3 if s=='s' else 3,'hole_W':2},-85,'five-hole individual mass'

def positive_prefix_mass_row(s,removed):
    row={'t'+s:-1,'x'+s:1,'rank_k':-1 if s=='s' else 1}
    for i in range(1,removed):row['taildev'+str(i)+s]=1
    return row,removed-31,'positive incomplete core prefix mass'

def positive_prefix_mass_license(j,s,removed,klo,khi,Whi):
    if s not in ('s','t') or removed not in (1,2,3):return False
    for k in range(klo,khi+1):
        q=32+(-k if s=='s' else k)-removed
        if q<2 or 496-73*j+2*Whi-k*k>q*(q-1)//2:return False
    return True

def hulls(ret,Z,s,split_leading=False):
    o='t' if s=='s' else 's';lam=m.add((1,{'d'+s:1}),(-2,{'M'+s:1,'X'+s:1}),(-1,{'g'+s:1}))
    if split_leading:
        out=[('leading_core',m.add((1,lam),(-2,{'R'+o:1})),m.add((1,lam),(2,{'R'+s:1})))]
        for label,t in source_tails(s).items():
            out.append(('leading_tail_'+label,m.add((1,lam),(1,t),(-1,{'R'+o:1})),m.add((1,lam),(1,t),(1,{'R'+s:1}))))
    else:out=[('leading',m.add((1,lam),(-2,{'M'+o:1})),m.add((1,lam),(2,{'M'+s:1})))]
    for name in ret:
        if name.endswith(s):out.append((name,m.add((1,Z[name]),(-1,{'R'+o:1})),m.add((1,Z[name]),(1,{'R'+s:1}))))
    return out

def candidates(ret,Z,forms,s,split_leading=False,trim=False):
    o='t' if s=='s' else 's';raw={k:f for k,f in forms.items() if ('+' if s=='s' else '-') in k}
    for name in ret:
        if not name.endswith(s):continue
        for off in 'abce':
            raw[name+'_tail_positive_'+off]=m.add((1,Z[name]),(1,{'R'+s:1,off+s:1}))
            raw[name+'_tail_negative_'+off]=m.add((1,Z[name]),(-1,{'R'+o:1,off+o:1}))
        if trim:
            raw[name+'_outer_core_positive']=m.add((1,Z[name]),(1,{'R'+s:1}))
            raw[name+'_outer_core_negative']=m.add((1,Z[name]),(-1,{'R'+o:1}))
    if split_leading:
        from itertools import combinations_with_replacement
        lam=m.add((1,{'d'+s:1}),(-2,{'M'+s:1,'X'+s:1}),(-1,{'g'+s:1}));tails=source_tails(s)
        if trim:tails.update(positive_outer_core={'R'+s:1},negative_outer_core={'R'+o:-1})
        for a,b in combinations_with_replacement(tails,2):raw['leading_pair_'+a+'_'+b]=m.add((1,lam),(1,tails[a]),(1,tails[b]))
    seen=set();out={}
    for name,row in raw.items():
        signature=tuple(sorted((k,v) for k,v in row.items() if v))
        if signature not in seen:seen.add(signature);out[name]=row
    return out

def gap_hulls(ret,Z,s,mode):
    """Affine hulls; trim1 separates the actual two outer core points."""
    if mode=='trim2':
        o='t' if s=='s' else 's';rp={'coreR2'+s:1};rn={'coreR2'+o:1}
        lam=m.add((1,{'d'+s:1}),(-2,{'M'+s:1,'X'+s:1}),(-1,{'g'+s:1}))
        out=[('leading_inner_core2',(m.add((1,lam),(-2,rn)),0),(m.add((1,lam),(2,rp)),0))]
        tails=trim2_tails(s)
        for label,t in tails.items():out.append(('leading_tail_'+label,(m.add((1,lam),(1,t),(-1,rn)),0),(m.add((1,lam),(1,t),(1,rp)),0)))
        for name in ret:
            if name.endswith(s):out.append((name,(m.add((1,Z[name]),(-1,rn)),0),(m.add((1,Z[name]),(1,rp)),0)))
        return out
    if mode!='trim1':return [(n,(lo,0),(hi,0)) for n,lo,hi in hulls(ret,Z,s,mode=='core')]
    o='t' if s=='s' else 's'
    radius=lambda v:{'R'+v:1,'t'+v:1,'x'+v:-2}
    rp,rn=radius(s),radius(o)
    lam=m.add((1,{'d'+s:1}),(-2,{'M'+s:1,'X'+s:1}),(-1,{'g'+s:1}))
    out=[('leading_inner_core',(m.add((1,lam),(-2,rn)),2),(m.add((1,lam),(2,rp)),-2))]
    tails=source_tails(s);tails.update(positive_outer_core={'R'+s:1},negative_outer_core={'R'+o:-1})
    for label,t in tails.items():
        out.append(('leading_tail_'+label,(m.add((1,lam),(1,t),(-1,rn)),1),(m.add((1,lam),(1,t),(1,rp)),-1)))
    for name in ret:
        if name.endswith(s):out.append((name,(m.add((1,Z[name]),(-1,rn)),1),(m.add((1,Z[name]),(1,rp)),-1)))
    return out

def gap_candidates(ret,Z,forms,s,mode):
    if mode=='trim2':
        from itertools import combinations_with_replacement
        o='t' if s=='s' else 's';raw=candidates(ret,Z,forms,s,False,True)
        for name in ret:
            if name.endswith(s):
                raw[name+'_second_core_positive']=m.add((1,Z[name]),(1,{'coreR1'+s:1}))
                raw[name+'_second_core_negative']=m.add((1,Z[name]),(-1,{'coreR1'+o:1}))
        lam=m.add((1,{'d'+s:1}),(-2,{'M'+s:1,'X'+s:1}),(-1,{'g'+s:1}));tails=trim2_tails(s)
        for a,b in combinations_with_replacement(tails,2):raw['leading_pair_'+a+'_'+b]=m.add((1,lam),(1,tails[a]),(1,tails[b]))
        return raw
    return candidates(ret,Z,forms,s,mode!='full',mode=='trim1')

def trim2_tails(s):
    o='t' if s=='s' else 's';tails=source_tails(s)
    tails.update(positive_outer_core={'R'+s:1},negative_outer_core={'R'+o:-1},positive_second_core={'coreR1'+s:1},negative_second_core={'coreR1'+o:-1})
    return tails

def core_order_rows(klo,khi):
    """Actual second/third largest core elements and deviations."""
    names=[];rows=[];eqs=[]
    for s,sgn,cap in [('s',-1,32-klo),('t',1,32+khi)]:
        for i in [1,2]:
            d='taildev'+str(i)+s;r='coreR'+str(i)+s;names.extend([d,r])
            eqs.append(({r:1,d:-1,'rank_k':-sgn},32-i,'core order coordinate'))
        rows.extend([
            ({'taildev1'+s:1,'x'+s:-1},0,'core deviations monotone'),
            ({'taildev2'+s:1,'taildev1'+s:-1},0,'core deviations monotone'),
            ({'x'+s:1,'taildev1'+s:1,'taildev2'+s:1,'t'+s:-1},0,'core top deviation mass'),
            ({'t'+s:1,'x'+s:-1,'taildev1'+s:-1,'taildev2'+s:-(cap-2)},0,'core remaining deviation mass')])
    return names,rows,eqs

def core_order_truncation_rows():
    rows=[]
    for s in 'st':
        for i in [1,2]:
            dev='taildev'+str(i)+s
            rows.append(({'phicore'+s:1,dev:-1},i,'actual core truncation'))
            rows.append(({'phisource'+s:1,dev:-1},4+i,'actual source truncation'))
            for b in range(1,11):rows.append(({'chi'+str(b)+s:1,dev:-1},b*(4+i),'actual weighted source truncation'))
    return rows

def core_weighted_staircase_rows():
    """Use the actual core mass in each weighted source truncation."""
    rows=[]
    for s in 'st':
        for b in range(2,11):
            for q in range(1,25):
                rows.append(({f'chi{b}'+s:q,'t'+s:-1},4*b*q+b*q*(q-1)//2,'core weighted staircase'))
                rows.append(({f'chi{b}'+s:q,'t'+s:-1,'x'+s:1},4*b*q+b*q*(q+1)//2,'core weighted maximum removed'))
    return rows

def source_cover_data(trim2=False):
    """Three interval hulls plus the 55 pairs of ten actual outer points."""
    rp={'Rs':1,'ts':1,'xs':-2};rn={'Rt':1,'tt':1,'xt':-2}
    intervals=[
        ((m.add((-1,{'Rt':1,'ct':1}),(-1,rn)),1),(m.add((1,{'Rs':1,'cs':1}),(1,rp)),-1)),
        ((m.add((-1,{'Mt':1}),(-1,rn)),1),(m.add((-1,{'Mt':1}),(1,rp)),-1)),
        ((m.add((1,{'Ms':1}),(-1,rn)),1),(m.add((1,{'Ms':1}),(1,rp)),-1))]
    tails=source_tails('s');tails.update(positive_outer_core={'Rs':1},negative_outer_core={'Rt':-1})
    if trim2:
        rp={'coreR2s':1};rn={'coreR2t':1};tails=trim2_tails('s')
        intervals=[
            ((m.add((-1,{'Rt':1,'ct':1}),(-1,rn)),0),(m.add((1,{'Rs':1,'cs':1}),(1,rp)),0)),
            ((m.add((-1,{'Mt':1}),(-1,rn)),0),(m.add((-1,{'Mt':1}),(1,rp)),0)),
            ((m.add((1,{'Ms':1}),(-1,rn)),0),(m.add((1,{'Ms':1}),(1,rp)),0))]
    from itertools import combinations_with_replacement
    pairs={};seen=set()
    for a,b in combinations_with_replacement(tails,2):
        row=m.add((1,tails[a]),(1,tails[b]));key=tuple(sorted((k,v) for k,v in row.items() if v))
        if key not in seen:seen.add(key);pairs[a+'|'+b]=row
    bound={'K':1,'Rs':-4,'Rt':-4,'ts':-3,'tt':-3,'xs':6,'xt':6,'cs':-1,'ct':-1}
    if trim2:bound={'K':1,'Rs':-1,'Rt':-1,'cs':-1,'ct':-1,'coreR2s':-3,'coreR2t':-3}
    return intervals,pairs,bound

def source_window_data(s,trim2=False):
    o='t' if s=='s' else 's';rp={'R'+s:1,'t'+s:1,'x'+s:-2};rn={'R'+o:1,'t'+o:1,'x'+o:-2}
    windows=[
        ((m.add((1,{'R'+s:1,'c'+s:1}),(1,rp)),-1),(m.add((1,{'M'+s:1}),(-1,rn)),1)),
        ((m.add((1,{'M'+s:1}),(1,rp)),-1),({'M'+s:1,'R'+s:1},1)),
        (({'M'+o:-1,'R'+o:-1},-1),(m.add((-1,{'M'+o:1}),(-1,rn)),1))]
    tails=source_tails(s);tails.update(positive_outer_core={'R'+s:1},negative_outer_core={'R'+o:-1})
    if trim2:
        rp={'coreR2'+s:1};rn={'coreR2'+o:1};tails=trim2_tails(s)
        windows=[
            ((m.add((1,{'R'+s:1,'c'+s:1}),(1,rp)),0),(m.add((1,{'M'+s:1}),(-1,rn)),0)),
            ((m.add((1,{'M'+s:1}),(1,rp)),0),({'M'+s:1,'R'+s:1},1)),
            (({'M'+o:-1,'R'+o:-1},-1),(m.add((-1,{'M'+o:1}),(-1,rn)),0))]
    from itertools import combinations_with_replacement
    pairs={};seen=set()
    for a,b in combinations_with_replacement(tails,2):
        row=m.add((1,tails[a]),(1,tails[b]));key=tuple(sorted((k,v) for k,v in row.items() if v))
        if key not in seen:seen.add(key);pairs[a+'|'+b]=row
    bound={'K':1,'M'+o:-1,'R'+s:-3,'R'+o:-2,'t'+s:-2,'t'+o:-2,'x'+s:4,'x'+o:4,'c'+s:-1,'B'+s:-1,'B'+o:-1}
    if trim2:bound={'K':1,'M'+o:-1,'R'+s:-1,'c'+s:-1,'coreR2'+s:-2,'coreR2'+o:-2,'B'+s:-1,'B'+o:-1}
    return windows,pairs,bound

def capacity(names,pairs):
    index={v:i for i,v in enumerate(names)};neighbors=[0]*len(names)
    for a,b in pairs:
        i,j=index[a],index[b];neighbors[i]|=1<<j;neighbors[j]|=1<<i
    @lru_cache(None)
    def alpha(mask):
        if not mask:return 0
        isolated=sum(1<<i for i in range(len(names)) if mask>>i&1 and not neighbors[i]&mask)
        if isolated:return isolated.bit_count()+alpha(mask^isolated)
        i=max((i for i in range(len(names)) if mask>>i&1),key=lambda i:(neighbors[i]&mask).bit_count())
        rest=mask^(1<<i)
        return max(alpha(rest),1+alpha(rest&~neighbors[i]))
    return alpha((1<<len(names))-1)

def sumset_row(j,h,k,l,removed_mask=0):
    def loc(s,i,removed):
        if i<0:
            row={'rank_k':-1 if s=='s' else 1}
            if removed:row.update({'t'+s:Q(1,-i),'x'+s:-Q(1,-i)})
            else:row['t'+s]=Q(1,1-i)
            return row,32+i
        row={'R'+s:1}
        if i:row['abce'[i-1]+s]=1
        return row,0
    points=[loc(s,i,bool(removed_mask>>pos&1)) for pos,(s,i) in enumerate([('s',j),('s',h),('t',k),('t',l)])]
    row=m.add((1,{'K':1}),*[(-1,r) for r,c in points]);size=65+j+k;tail=8-j-k;outer=8-h-l
    return integral_row(row,1+outer*size+tail*(tail+1)//2+sum(c for r,c in points),'source inward sumset')

def local_endpoints(st,Z,ret,j,positive,e,bounds,plane_getter):
    klo,khi=bounds['rank_k'];wlo,whi=bounds['hole_W'];out=[]
    def append(pos,s,clip,lo,hi,typ):
        o='t' if s=='s' else 's';side=s if typ=='l' else o;rank=32-klo if side=='s' else 32+khi
        for joint in [False,True]:
            args=(rank,j,klo*klo-2*whi,e,lo,hi,58+4*wlo if joint and positive else 0)
            for kc,dc,tc,ec,rhs in plane_getter(args):
                row=m.add((-ec if typ=='l' else ec,pos),(kc-ec,{clip:1}),(dc,{'delta':1}),
                    (tc,{'ts':1,'tt':1} if joint else {'t'+side:1}),(ec if side=='s' else -ec,{'rank_k':1}))
                if typ=='u':row=m.add((1,row),(-ec,{'S'+s:1}))
                out.append((row,rhs-ec*(37 if typ=='l' else 36),'local endpoint plane'))
    for name in ret:
        for typ in 'lu':
            lo,hi=bounds[typ+name];append(Z[name],name[-1],typ+name,lo,hi,typ)
    for s,o in [('s','t'),('t','s')]:
        lo,hi=bounds.get('ell'+s,(0,None))
        if hi is None or hi>72:continue
        lam=m.add((1,{'d'+s:1}),(-2,{'M'+s:1,'X'+s:1}),(-1,{'g'+s:1}))
        for pos in [m.add((1,lam),(1,{'M'+s:1})),m.add((1,lam),(-1,{'M'+o:1}))]:
            for typ in 'lu':append(pos,s,'ell'+s,0,hi,typ)
    return out
