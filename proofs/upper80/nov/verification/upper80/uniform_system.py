"""Standard-library reconstruction of conditional uniform size-81 rows.

Structural applicability is a separate, still incomplete proof obligation.
"""
from fractions import Fraction as Q
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'upper80'))
import model as m

def interpolate(samples,positive):
    if len({len(s) for s in samples})!=1:raise ValueError('row count changed')
    out=[]
    for entries in zip(*samples):
        row,b0,label=entries[0]
        if not all(a==row and lab==label for a,b,lab in entries):raise ValueError('row inventory changed')
        b1,b2,b3=[x[1] for x in entries[1:]]
        ci=Q(b2-2*b1+b0,2);ck=b1-b0-ci;cw=b3-b0
        body=m.add((2,row),(-int(2*ck),{'rank_k':1}),(-int(2*ci),{'rank_I':1}),(-2*cw,{'hole_W':1}))
        out.append((body,2*b0-(2*cw if positive else 0),label))
    return out

def build(st,j,positive=False):
    m.DISABLE_PLANES=True
    w0=2 if positive else 0
    samples=[m.build(st,j,r,None,w=w) for r,w in ((32,w0),(31,w0),(30,w0),(32,w0+2))]
    if not positive:
        names,rows,eqs=samples[-1];samples[-1]=(names,[row for row in rows if row[2]!='positive core floor'],eqs)
    rows=interpolate([x[1] for x in samples],positive);eqs=interpolate([x[2] for x in samples],positive)
    kmax=min(25,math.isqrt(max(0,496-73*j-(60 if positive else 0))))
    rows += [({'rank_k':1},kmax,'parameter rank range'),({'rank_I':1,'rank_k':-kmax},0,'parameter rank chord')]
    for q in range(25):rows.append(({'rank_k':2*q+1,'rank_I':-1},q*(q+1),'parameter integer tangent'))
    if positive:rows += [({'hole_W':-1},-1,'positive holes'),({'hole_W':1},7,'hole cap')]
    else:eqs.append(({'hole_W':1},0,'zero holes'))
    for s in 'st':
        rows.append(({'t'+s:1,'x'+s:-(32 if s=='s' else 32+kmax)},0,'maximum bounds mass'))
        for off,c in [('c',-2),('b',0),('a',2)]:rows.append(({'phisource'+s:1,'x'+s:-1,off+s:-1},c,'tail phi'))
        for b in range(1,11):
            for removed,off in [(1,'c'),(2,'b'),(3,'a')]:rows.append(({'chi'+str(b)+s:1,'x'+s:-1,off+s:-1},b*removed-(4-removed),'tail chi'))
            rows.append(({'chi'+str(b)+s:1,'x'+s:-1},4*b,'block maximum'))
            rows.append(({'chi'+str(b)+s:1,'phicore'+s:-b},4*b,'block truncation'))
    names=sorted({k for row,b,label in rows+eqs for k in row})
    return (names,rows,eqs),list(m.build.last_edges),list(m.build.last_retained),dict(m.build.last_Z),m.fixed_forms(),kmax
