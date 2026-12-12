"""No external Python packages. See README.md for usage."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv,sys,subprocess,tempfile,os
from independent import checks,require
ROOT=Path(__file__).resolve().parent
def T(i):
    return i*(i+1)//2
def size(p):
    r,s,b=p[:3]
    return r+s+11+bin(max(b,0)).count("1")
def keys():
    for b in range(-1,8):
        v=bin(max(b,0)).count("1")
        for m in range(62,118):
            for r in range(1,m-v-1):
                s=m-1-v-r
                if b<0:
                    if r<s or T(r+1)>14*m+77:continue
                elif max(T(r+v+2),T(s))>14*m+77:continue
                yield (r,s,b)
def reference():
    with (ROOT/'reference.csv').open() as f:
        reader=csv.reader(f)
        require(next(reader)=='r s pattern initial first_paths path_pairs survivors pivots'.split(),'header')
        data=[tuple(map(int,row)) for row in reader]
    require(all(len(row)==8 and row[3] in (0,1) and min(row[4:])>=0 and row[6]==0 for row in data),'rows')
    require(sorted(row[:3] for row in data)==sorted(keys()),'rank inventory')
    require(len(data)==5419 and sum(row[5] for row in data)==239722,'reference totals')
    return data
def execute(row):
    p=subprocess.run([str(exe),*map(str,row[:4])]+(['control'] if len(row)==4 else []),
                     capture_output=True,text=True)
    require(p.returncode==0,(row,p.returncode,p.stderr,p.stdout))
    ans=tuple(map(int,p.stdout.strip().split(',')))
    require(len(ans)==8 and ans[:4]==row[:4] and min(ans[4:])>=0,(row,ans))
    if len(row)==4:
        require(ans[6]==1,('positive control',row,ans))
    else:
        require(ans[6]==0,('survivor',row,ans))
        require(ans==row,('trace mismatch',row,ans))
    return ans
if __name__=='__main__':
    checks()
    rows=reference()
    print('Inventory OK. Reference rows are not an infeasibility proof.',flush=True)
    if sys.argv[1:]==['--inventory']:sys.exit(0)
    if sys.argv[1:]==['--sample']:
        # Cover all nine position types as well as both changes of search order.
        pick={(31,30,-1),(31,31,-1),(31,37,0),(32,37,0),(29,32,0)}
        for b in range(-1,8):
            group=[z for z in rows if size(z)==81 and z[2]==b]
            pick.add(max(group,key=lambda z:z[-1])[:3])
        rows=[row for row in rows if row[:3] in pick]
    elif len(sys.argv)>1:sys.exit('usage: python verify.py [--inventory|--sample]')
    if os.name!='nt':
        import resource
        a,b=resource.getrlimit(resource.RLIMIT_STACK)
        if a!=resource.RLIM_INFINITY and a<64*1024**2:
            resource.setrlimit(resource.RLIMIT_STACK,(64*1024**2,b))
    with tempfile.TemporaryDirectory() as wd:
        exe=Path(wd)/('cover.exe' if os.name=='nt' else 'cover')
        flags=['-Wl,--stack,67108864'] if os.name=='nt' else []
        subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17',*flags,str(ROOT/'cover.cpp'),'-o',str(exe)],check=True)
        for x in [(30,30,-1,0),(29,31,0,0)]:
            print('Control OK',execute(x),flush=True)
        with ThreadPoolExecutor(int(os.environ.get('JOBS','4'))) as pool:
            res=list(pool.map(execute,sorted(rows,key=lambda z:-z[-1])))
        print('FULL REPLAY OK' if len(res)==5419 else 'SAMPLE ONLY',len(res),'rows,',sum(z[5] for z in res),'path pairs, no survivors')
