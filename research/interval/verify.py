"""Independent inventory and execution driver. Python 3.9+, g++ or clang++."""
import csv, itertools, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASE = Path(__file__).resolve().parent
def T(n):
    return n*(n+1)//2

def cases():
    for d in range(64,102):
        for r in range(d//2,d):
            s=d-1-r
            for e in range(3 if d<72 else 11):
                for u in range(e+1):
                    v=e-u
                    if r==s and u<v:
                        continue
                    if T(r)>12*d+2*e+54:
                        continue
                    if not (20<=s<=r<=60):
                        raise ValueError((r,s,u,v))
                    yield r,s,u,v

def prefix():
    n=0
    for k in range(6):
        for omitted in itertools.combinations(range(1,17),k):
            bits=1
            t=0
            for i in range(1,17):
                if i not in omitted:
                    bits|=bits<<i
                    t+=i
            if t-21<17 or not all(bits>>i&1 for i in range(11,t-10)):
                raise ValueError(omitted)
            n+=1
    print('Dense prefix cases',n)

def run(c):
    p=subprocess.run([str(exe),*map(str,c)],text=True,capture_output=True)
    if p.returncode:
        print('FAILED',c,p.returncode,p.stdout,p.stderr,flush=True)
        return None
    row=tuple(map(int,p.stdout.strip().split(',')))
    if len(row)!=8 or row[:4]!=c[:4] or (row[6]>0)!=(len(c)==5):
        raise ValueError((c,row))
    return row

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as wd:
        exe=Path(wd)/('cover.exe' if os.name=='nt' else 'cover')
        subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-O3',str(BASE/'cover.cpp'),'-o',str(exe)],check=True)
        if not run((31,31,0,0,'control')):
            sys.exit('Control failed')
        prefix()
        all_cases=list(cases())
        print('Inventory',len(all_cases),flush=True)
        with ThreadPoolExecutor(int(os.environ.get('JOBS','4'))) as pool:
            rows=list(pool.map(run,all_cases))
        if None in rows:
            sys.exit('Not certified')
        with open('replay.csv','w',newline='') as f:
            writer=csv.writer(f)
            writer.writerow('r s u v first_paths path_pairs survivors pivots'.split())
            writer.writerows(rows)
        print('PASS',len(rows),'cases,',sum(x[5] for x in rows),'path pairs, 0 survivors')
