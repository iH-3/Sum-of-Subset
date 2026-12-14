"""Standalone local verification, Python 3.10+. Uses no network or solver."""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys
here=Path(__file__).resolve().parent
root=here.parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def need(c,msg):
    if not c:raise ValueError(msg)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--files-only',action='store_true',help='check distributed inputs and outputs only')
    parser.add_argument('--full',action='store_true',help='also replay frozen November certificates and inherited checks')
    args=parser.parse_args()
    need(not(args.files_only and args.full),'choose one mode')
    need(sys.version_info>=(3,10),'Python >=3.10')
    pins=json.loads((root/'SHA256.json').read_bytes())
    for filename,digest in pins.items():
        need(sha(root/filename)==digest,'file mismatch: '+filename)
    print('PASS_FILE_INTEGRITY',len(pins),flush=True)
    if args.files_only:return
    flags=[sys.executable,'-I','-S','-B']
    for name,receipt,dirs in [('bridge','bridge',['repo']),('catalogue','catalogue',['repo','nov']),('last_root','root',['repo','nov'])]:
        print('Checking',name,flush=True)
        data=subprocess.check_output([*flags,str(here/(name+'.py')),*dirs],cwd=root)
        got=json.loads(data)
        need(got==json.loads((here/(receipt+'.json')).read_bytes()),'receipt mismatch: '+receipt)
        print(got['result' if name=='last_root' else 'status'],flush=True)
    if args.full:
        dest=root/'replay-local.json'
        need(not dest.exists() and not (root/'replay-local_details').exists(),'use a fresh directory for --full')
        subprocess.run([*flags,'-O',str(root/'nov/verification/upper80/check.py'),'--output',str(dest)],cwd=root/'nov',check=True)
        run=json.loads(dest.read_bytes())
        archived=json.loads((here/'catalogue.json').read_bytes())
        need(run['status']=='PASS_COMPLETE_FINITE_REPLAY' and run['finite_digest']==archived['finite']
             and run['baseline_finite_digest']==archived['baseline81'],'full result')
        print('PASS_INHERITED_FINITE_REPLAY')
    print('Written mathematical arguments are required separately.')
if __name__=='__main__':main()
