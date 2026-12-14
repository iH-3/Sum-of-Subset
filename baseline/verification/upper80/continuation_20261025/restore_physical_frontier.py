"""Restore frozen new-model inputs/logs only; never start a solve or replay."""
from pathlib import Path
import argparse,base64,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[3]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('destination',type=Path);ap.add_argument('--packet',type=Path,default=ROOT/'data/upper80_physical_frontier_20261025.json.gz');args=ap.parse_args()
 packet=json.loads(gzip.decompress(args.packet.read_bytes()))
 if packet['format']!='upper80-physical-frontier-v1' or packet['global_upper_bound_certified'] is not False:raise ValueError('Diagnostic packet scope')
 args.destination.mkdir(parents=True,exist_ok=True)
 for f in packet['files']:
  name=Path(f['name'])
  if name.is_absolute() or '..' in name.parts:raise ValueError('Unsafe relative frontier name')
  data=base64.b64decode(f['data'],validate=True)
  if hashlib.sha256(data).hexdigest()!=f['sha256']:raise ValueError('Frozen file identity')
  target=args.destination/name;target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():
   if target.read_bytes()!=data:raise ValueError('Refuse to replace a different checkpoint: '+str(target))
  else:target.write_bytes(data)
 print(json.dumps(dict(status='RESTORED_PHYSICAL_FRONTIER_WITHOUT_COMPUTATION',files=len(packet['files']),destination=str(args.destination))))
if __name__=='__main__':main()
