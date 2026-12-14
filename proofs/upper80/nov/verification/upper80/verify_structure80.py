"""Exact scalar checks for the size-81 working structural reduction.

Passing verifies the recorded arithmetic, not the unencoded analytic
implications. The companion written proof must supply those implications.
"""
import json,sys,hashlib
from pathlib import Path
from fractions import Fraction as Q
from math import gcd
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from verify_research import need,T,profile

def f(r):return -8 if r<=12 else -1 if r==13 else r-14 if r<=16 else r-5
def ap(r):return -8 if r<=12 else -2 if r==13 else 0
def cap(r,R):
    out=R+2*r-2
    for g in range(2,11):
        if R<(g-1)*(r-14):out=min(out,R+4*g-2+2*(R//(g-1)))
    return out

def main():
    extra=json.loads((HERE/'structural_witnesses.json').read_text());ep={};pf={}
    for c in extra['endpoints']+[x['claim'] for x in json.loads((HERE/'endpoint_profiles.json').read_text())]:
        r,R=c['r'],c['rho_cap'];need(c['mu_cap']==cap(r,R),'endpoint mass cap')
        profile(r,c['mu_cap'],c['H']+1,c['branches'],False);ep[r,R]=c
        beta=c['H']//2
        need(c['H']==2*beta and r-1>=(beta+5 if beta<=10 else 2*beta+5),'terminal dense prefix rank')
        need(T(r-1)+1-5*beta>r,'terminal dense prefix overlap')
    for c in extra['profiles']+json.loads((HERE/'enhanced_profiles.json').read_text()):
        r,h=c['r'],c['h'];profile(r,c['mu']-1,h,c['branches'],True)
        need(c['rho']==c['mu']+2-2*r,'profile elementary defect')
        if 'flexible_rho' in c:need(cap(r,c['flexible_rho']-1)<c['mu'],'profile flexible defect')
        pf[h,r]=c
    def endpoint(r,R):need((r,R) in ep,('missing endpoint',r,R));return ep[r,R]
    checks={}
    need(96*65+1073-65**2==3088 and 54**2<=3088<56**2 and (64-54)//2==5,'opposite pairs')
    need(1+T(65)>24*81+77 and 1+T(64)>24*73+77,'both signs')
    need(25**2<=662<26**2,'initial ranks')
    need(1057>282+646+16,'outer pregrid comparison')
    need(4*73-10-1057+646==-129 and 1056+662-132==1586,'second layer constants')
    need(68+1586//2==861 and 1056-861-2*646==-1097,'width constants')
    inverse=[];large=[]
    for a in range(9,33):
        b=64-a;I=(32-a)**2;O=646-I;K=O-f(a)-f(b);U=T(a)+a-2;V=T(b)+b-2
        need(1+T(a)+T(b)==1057+I and 22*73+97-1057-I==O,'structural constants')
        if K>=V-2:
            need(a in [31,32],'large inverse directions')
            Hs=[];caps=[]
            for r,s in [(a,b),(b,a)]:
                c=endpoint(r,O-(V-2)-f(s));Hs.append(c['H']);caps.append(c['mu_cap'])
                need(2*(T(r)+r-3)>O,'large inverse at most two residue classes')
            need(K>sum(Hs),'large inverse equal scales')
            for i,(r,s) in enumerate([(a,b),(b,a)]):
                need(T(r)+r-3-2*Hs[i]>2*(s+caps[1-i]+Hs[1-i]),'large inverse unequal-unit propagation')
            need(V-2+136-3*max(Hs)+f(a)+f(b)>O,'large inverse post-grid')
            large.append(dict(a=a,H=Hs))
        c=endpoint(b,O-T(a)+2-(a-3)-f(a));H=c['H']
        KK=min(K,V-3) if a==31 else K
        if a<=29:need(min(V-1-KK,V-KK-4*H-5,V-KK-2*H-4,U-H-2)>0,('standard inverse repair',a))
        elif a<=31:
            need(KK<V-1 and 2*V-6*H-8>KK and U>H+2,('one-gap repair',a))
            need(KK+2-T(a)<T(a-2),('one-gap final overlap',a))
        if a<=28:need(-9-2*I+2*H+(16 if a<=14 else 0)<0,('failed inverse pregrid',a))
        elif a<=31:need(KK+2-T(a)<T(a-2),('strengthened pregrid',a))
        cc=O-f(a)-f(b)-T(a)-a+3-136+3*H
        need(cc<=180 and 4*H<154,('nonprimitive interface',a))
        if cc>=73:
            need(H<=20 and T(b)+b-3-2*H>b+582+4*H-I,('nonprimitive propagation',a))
        inverse.append(dict(a=a,H=H,cap=cc))
    need([x['a'] for x in large]==[31,32] and max(x['cap'] for x in inverse)==146,'inverse census')
    checks['inverse']=inverse;checks['larger_inverse']=large
    # Strict simultaneous inverse: license the strengthened first layer
    # before invoking its common-grid consequences.
    overlap=[];ap_predecessors=[];nonap_predecessors=[]
    def defect_floor(h,r):
        bounds=[f(r)]
        if h>=5 and 18<=r<=38:bounds.append(3*r-25)
        bounds.extend(c.get('flexible_rho',c['rho']) for (hh,rr),c in pf.items() if rr==r and hh<=h)
        return max(bounds)
    for a in range(8,15):
        b=64-a;I=(32-a)**2;O=646-I
        need(-9-2*I+2*(O-f(a)-f(b))+16<0,'small pregrid')
    for r in range(15,50):
        s=64-r;I=(r-32)**2;O=646-I;Z=5+I;rq=defect_floor(Z,s)
        split=T(r-2)-2;base=split+rq+Z-O;non=base+r-4+f(r-1)
        if base<=0:
            ap_predecessors.append(r)
            raw=-791+4*s+3*O-T(r-2)-3*split-2*rq
            need(raw<0,('nonprimitive predecessor raw layer',r))
            kcap=O-split-rq
            need(kcap<T(r-1) and kcap<T(s),('primitive AP predecessor intervals',r))
        if non<=0:
            nonap_predecessors.append(r);need(29<=r<=34,'nonAP predecessor range')
        overlap.append(dict(r=r,AP_margin=base,nonAP_margin=non))
    need(set(ap_predecessors)<=set(range(26,36)) and set(nonap_predecessors)<=set(range(29,35)),'predecessor census')
    refined=[]
    for r in range(29,35):
        s=64-r;I=(r-32)**2;O=646-I;Z=5+I
        Ry=(O-Z-f(s)-T(r-2)+2)//2;Rq=O-Z-T(r-2)+2-(r-4)-f(r-1)
        Y=endpoint(r-1,Ry);A=endpoint(s,Rq);HY,HQ=Y['H'],A['H']
        need(T(r-1)+r-4-2*HY>s+A['mu_cap']+HQ,('predecessor source propagation',r))
        kcap=O-(T(r-2)-2+r-4+f(r-1))-f(s)
        need(kcap<T(s)-2*HY,('predecessor final join',r))
        if r in [29,30]:
            h=13 if r==29 else 9;y=pf[h,r-1];q=pf[h,s]
            my=y['mu'];ry=y.get('flexible_rho',y['rho']);rq=q.get('flexible_rho',q['rho'])
        else:my=3*(r-1)-11;ry=3*(r-1)-25;rq=3*s-25
        margin=T(r-2)-2+my+ry+rq+Z-O;need(margin>0,('predecessor hole contradiction',r))
        refined.append(dict(r=r,YH=HY,QH=HQ,margin=margin))
    need([x['margin'] for x in refined]==[126,42,12,43,79,120],'refined overlap margins')
    checks['pregrid_overlap']=overlap;checks['refined_predecessors']=refined
    # AP-side branches, including every admissible odd-generator count.
    three=[];larger=[];odd=[];aprows=[]
    for a in range(7,33):
        b=64-a;I=(32-a)**2;O=646-I;rp=ap(a)
        need(O-rp-f(b)<3*T(a),('AP at most three classes',a))
        need(2*(T(b)+b-3)>O-rp,('AP reverse primitivity',a))
        need(T(a)+T(b-2)+2-2*b+rp>O,('AP single offscale',a))
        need(3*T(b-2)-T(b)+4-2*b>O-rp,('AP double offscale',a))
        if O-rp-f(b)>=2*T(a):
            c=endpoint(b,O-2*T(a)-rp);H=c['H']
            need(T(b)+b-3>O-rp and O-2*T(a)-rp-f(b)-136+3*H<0,('AP three-class terminal',a))
            need(-9-2*I+2*H+(16 if a<=14 else 0)<0,('AP three-class pregrid',a))
            need(endpoint(b,O-T(a)-rp)['H']<T(a),('AP parity no clipping',a));three.append(a)
        if a<=29:need(O-f(a)<T(b),('large AP one class',a))
        else:
            need(O-f(a)<2*T(b) and O-rp<2*T(a),('large AP two classes',a))
            need(T(b)+T(a-2)+2-2*a>O and 2*(T(a)+a-3)>O,('large AP offscale',a))
            c=endpoint(a,O-T(b));H=c['H'];need(O-T(b)-f(a)-136+3*H<0,('large AP terminal',a))
            need(cap(a,O-T(b))<T(a-2) and O-T(b)-f(a)+2*b-2<T(b-2),('large AP final overlap',a));larger.append(a)
        mass=min(T(a)+1+(b-t)*(b-t+1)+23*t+t*(t-1)-23-T(b) for t in range(2,b+1))
        odd.append(mass-(O+2*b-2-rp));need(odd[-1]>0,('AP odd tail',a))
        half=O-T(a)-136+60-f(b)-rp;nonprim=O-136-T(a)-rp
        need(half<=180 and nonprim<=180,('AP interface cap',a))
        need(O-rp-f(b)-(T(b)+b-3)-136<0,('oneclass large primitivity',a))
        need(2*T(a)+T(b)-40>b+655+80-I,('parity source propagation',a))
        if a<=28:need(-9-2*I+40+(16 if a<=14 else 0)<0,('parity pregrid',a))
        else:
            need(cap(b,O-T(a)-rp)<T(b-2) and O-T(a)-f(b)+2*a-2<T(a-2),('parity final overlap',a))
        aprows.append(dict(a=a,half_cap=half,oneclass_cap=nonprim))
    need(three==list(range(10,23)) and larger==[30,31,32] and min(odd)==3,'AP exceptional census')
    checks['AP']=aprows;checks['odd_margin']=min(odd)
    # Both AP: residue lower bounds are checked without non-AP floors.
    pairs=[]
    for a in range(7,33):
        b=64-a;O=646-(32-a)**2;K=O-ap(a)-ap(b)
        need(T(a)*T(b)>K,'both AP unsaturated residues')
        for p in range(1,K//T(a)+2):
            for q in range(1,K//T(b)+2):
                if gcd(p,q)>1 or max((p-1)*T(a),(q-1)*T(b))>K or p==q==1:continue
                need(min(p,q)==1 and p<=T(b)+1 and q<=T(a)+1,'both AP interval sum')
                cc=O-ap(a)-ap(b)-max((p-1)*T(a),(q-1)*T(b))-136
                need(cc<=180,'both AP exceptional interface');pairs.append((a,p,q,cc))
    need(len(pairs)==51 and max(x[3] for x in pairs)==158,'both AP census');checks['both_AP']=pairs
    # Small-rank endpoint witnesses after common-grid establishment.
    small=[]
    for a in range(8,15):
        b=64-a;I=(32-a)**2;O=646-I;c=endpoint(b,O-f(a)-46);H=c['H'];width=T(b)+b-3-2*H
        if a<=9:need(max(46,136-2*H)+f(a)+f(b)>O,'small ranks impossible')
        else:
            cc=O-f(a)-f(b)-136+2*H
            need(width>b+655+4*H-I and 4*H<154,('small-rank source width',a))
            if a<=11:need(cc<73,'small ranks j0')
            if a<=13:need(H<=14,'small rank low holes')
        if a==14:need(pf[15,14]['rho']+pf[15,50]['rho']+46>O,'rank14 high-hole exclusion')
        small.append(dict(a=a,H=H))
    checks['small']=small
    # Low-hole individual widths; the bounded and tail bands are separately
    # replayed in verify_research.py.
    coremin=min(T(r)+2*(r-3)+pf[49,64-r]['mu']+(r-32)**2 for r in range(15,50))
    need(coremin>496+56,'low-hole individual cores');need(676+73-56>704-73+56,'low-hole propagation')
    checks['low_hole_core_mass']=coremin
    need(496//73==6 and (496-58-2)//73==5 and 180//73==2,'finite j ranges')
    need(2*(64+8)+10==154,'all-nonempty lower bound')
    for w in range(0,21,2):
        tau=58+2*w if w else 0
        need(3*73-212-w+tau>0,'j3 leading actual hit')
        need(tau+3>Q(3,2)*w,'j2 leading below contradiction')
        if w:need(min(T(a)+64-a-3 for a in range(7,33))+w>=58+2*w,'parity exceptional positive mass')
    result=dict(status='PASS_RECORDED_STRUCTURAL_ARITHMETIC_NOT_GLOBAL_PROOF',checks=checks,
        remaining='Analytic applicability and pre-grid final-overlap case audit remain separate obligations.')
    raw=json.dumps(result,sort_keys=True,separators=(',',':')).encode();result['sha256']=hashlib.sha256(raw).hexdigest()
    (HERE/'structure80_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
