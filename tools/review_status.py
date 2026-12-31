"""Compare the reviewed script baseline with current source, draft and built text."""
import argparse,hashlib,json
from pathlib import Path
def stamp(text):
 return hashlib.sha256(text.encode('utf8')).hexdigest()
parser=argparse.ArgumentParser()
parser.add_argument('--record',nargs='+',help='explicit map numbers after manual review')
args=parser.parse_args()
p=Path('docs/script_review.json')
review=json.loads(p.read_text()) if p.exists() else {}
original=json.loads(Path('work/source/scripts.json').read_text('utf8'))
report=json.loads(Path('docs/coverage.json').read_text())
target={}
for f in Path('work/translation/en').glob('??.en.json'):
 for k,v in json.loads(f.read_text()).items():
  for i,t in enumerate(v['lines']):
   target[k+'/'+str(i)]=t
assert target.keys()==original.keys()
current={k:[original[k]['sha'],stamp(t)] for k,t in sorted(target.items())}
pending=[k for k,t in target.items() if report['scripts'].get(k,{}).get('text')!=t or report['scripts'][k]['sha']!=original[k]['sha']]
if args.record:
 assert not pending, pending[:10]
 for m in args.record:
  rows={k:v for k,v in current.items() if k.startswith(m+'/')}
  assert rows,m
  review.update(rows)
 p.write_text(json.dumps(dict(sorted(review.items())),indent=1))
changed=[k for k in sorted(set(current)|set(review)) if current.get(k)!=review.get(k)]
print(report['version'],len(current),'entries,',len(set(k[:2] for k in current)),'maps')
print('Needs review',len(changed),changed[:15],'Build mismatches',len(pending),pending[:15])
if changed or pending:raise SystemExit(1)
