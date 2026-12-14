"""Exact common witnesses for an ordered positive integer core.

These identities do not assert that a necessary-system solution is an
original subset-sum example. They describe physical truncation quantities.
"""
import model as m

def realize(rank,defects):
    m.need(type(rank) is int and rank>=1,'Positive integral core rank')
    m.need(type(defects) is list and len(defects)>=rank and all(type(d) is int and d>=0 for d in defects),'Nonnegative integer reverse defects')
    m.need(all(a>=b for a,b in zip(defects,defects[1:])),'Reverse defects are nonincreasing')
    m.need(all(d==0 for d in defects[rank:]),'Inactive reverse defects vanish')
    return [i+defects[rank-i] for i in range(1,rank+1)]

def quantities(rank,defects,offsets,weight):
    core=realize(rank,defects)
    m.need(type(offsets) is list and len(offsets)==4 and all(type(x) is int for x in offsets) and 0<offsets[0]<offsets[1]<offsets[2]<offsets[3],'Four ordered positive source offsets')
    m.need(type(weight) is int and weight>=1,'Positive integral block weight')
    xi=defects[0];phi=min(rank,*(q+d for q,d in enumerate(defects)))
    a,b,c,e=offsets
    source_phi=min(phi+4,xi+a+2,xi+b,xi+c-2,xi+e-4)
    chi=min(weight*(rank+4),*(weight*(q+4)+d for q,d in enumerate(defects)),
            xi+e-4,weight+xi+c-3,2*weight+xi+b-2,3*weight+xi+a-1)
    return dict(core=core,tau=sum(defects),xi=xi,phi=phi,source_phi=source_phi,chi=chi)
