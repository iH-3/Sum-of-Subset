"""Check the interface inequalities. No LP discovery, no global theorem by script."""
from pathlib import Path
import sys, gzip, json, math, hashlib, itertools
repo=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(repo/'verification/upper80'))
import model, profiles, structure_arithmetic, verify_ap_units, low_slack
from endpoint_schedule import tri as T, need
def get(path):return json.loads((repo/path).read_bytes())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def check():
    progress=get('results/2026-10-23/upper80_progress/normal.json')
    second=get('results/2026-10-23/upper80_progress/optimized.json')
    need(digest(progress['checks'])==progress['finite_digest']==second['finite_digest']==digest(second['checks']),'profile receipts')
    density=progress['checks']['density']
    need(density['status']=='PASS_DENSITY_BETA_0_TO_24' and
         [(x['beta'],x['sets']) for x in density['bases']]==[(i,math.comb(2*i+2,i+2)) for i in range(25)],'base counts')
    # Explicit replay of the synchronous vector implications. The much larger 
    # lower-rank density census is inherited and tallied, not rerun.
    pr=profiles.verify()
    need(pr==progress['checks']['profiles'],'profiles')
    ar=structure_arithmetic.verify()
    need(ar==get('results/2026-10-24/upper80_research/lemmas_normal.json')['checks']['structure_arithmetic'],'structure')
    ap=verify_ap_units.verify()
    small=low_slack.verify()
    # A rank-eight AP smaller side with non-AP partner costs at most 27 above baseline.
    need(70+8-51==27<T(8) and 21+8-52<0,'small boundary')
    # Without assuming plentiful signs. Crude bound F0 <= 24d+77, e=d-8.
    for e in range(65,74):
        q=max(x for x in range(e) if x%2==(e-1)%2 and x*x<=96*e+1073-e*e)
        need((e-1-q)//2>=5,'opposite pairs and both signs')
    pf={(x['h'],x['r']):x for x in json.loads(gzip.decompress((repo/'data/upper80_profiles.json.gz').read_bytes()))}
    def mu(r,h):return pf[h,r]['mu'] if r>=15 else r-3
    def rho(r,h):return max(structure_arithmetic.f(r),mu(r,h)+2-2*r)
    # Use only the elementary rho bound for the new arguments.
    diff=[];badmass=[];paired=[];pre=[]
    for a in range(9,33):
        b=64-a;k=32-a;I=k*k;O=646-I
        U=T(a)+a-2;V=T(b)+b-2
        need(V>=U and (a>=29 or O-structure_arithmetic.f(a)-structure_arithmetic.f(b)<V-2),'larger inverse failure')
        # If kappa>=v-2 it meets the two-sided high threshold independently of u.
        if a>=29:
            high=next(x for x in ar['high_kappa'] if x['a']==a)
            need(high['threshold']<=V-2,'high-kappa test without u condition')
        diff.append(rho(a,49)+rho(b,49)+49-O)
        if a<=14:need(43-2*I+96<0,'small pre-lattice')
        else:
            f=structure_arithmetic.f
            need(-9-2*I+96-2*(f(a-1)+f(b-1))<0,'ordinary predecessors')
            need(T(a-2)+T(b-2)-4>O,'two AP predecessors')
            for r,s in ((a,b),(b,a)):
                Z=5+I+f(s-1)
                if Z<=48:
                    h=max(h for h in profiles.HS if h<=Z)
                    pre.append(T(r-2)-2+rho(s,h)+Z-O)
        for r,s in ((a,b),(b,a)):
            if s<15:
                need(T(r)>O+16+48,'large opposite side')
                continue
            need(T(r)+r-3>=49,'other side forced to have at least 49 holes')
            badmass.append(I+T(r)+2*(r-3)+mu(s,49))
        paired.append((mu(a,15)+mu(b,15)+I,mu(a,17)+mu(b,17)+I))
        need(b-I<=32,'rank correction')
    need(min(diff)>0 and min(pre)>0,'strict pre-grid')
    need(min(badmass)>496+4*48,'both masses exceed H')
    need(min(x for x,y in paired)>=394 and min(y for x,y in paired)>=434,'high holes')
    # The large-hole width needs a floor on mu itself (not just I+mu).
    bare=min(mu(a,15)+mu(64-a,15) for a in range(9,33))
    need(bare>=352,'unweighted high-hole floor')
    widths=[]
    for z in range(49):
        cmin,umin=(73,58) if z<=14 else (0,bare)
        if z<=14:need(4*z<154,'j=0 impossible before localization')
        left=560+2*umin+cmin-4*z
        right=687+4*z-cmin
        need(left>right and z<154,'central interval and final j=0 exclusion')
        widths.append((left,right,left-right))
        if z>=17:need(min(y for x,y in paired)+z>423,'high-hole exclusion')
        if 15<=z<=16:
            delta=423-min(x for x,y in paired)-z
            need(delta<=14 and delta<73 and z<=32 and 423+z<2*T(21),'low slack entry')
    # Validate the cutoff for positive and zero holes, including j=6.
    need(7*73>496 and 6*73+58+2>496,'j cutoff')
    return dict(status='PASS_BRIDGE_ARITHMETIC_ONLY',old_density_base_total=density['boundary_sets'],
                profiles_replayed=pr['claims'],progression=ap,low_slack=small['cases'],
                min_pregrid_49_excess=min(diff),min_single_AP_predecessor_excess=min(pre),
                min_short_mass_cost=min(badmass),max_allowed_cost=496+192,high_mu=bare,
                min_I_mu_15=min(x for x,y in paired),min_I_mu_17=min(y for x,y in paired),
                low_worst=widths[14],high_worst=widths[48])
if __name__=='__main__':print(json.dumps(check(),indent=2))
