from game import *
from font import metrics
from collections import Counter
src=json.loads((root/'source/scripts.json').read_text('utf8'))
def width(s):return sum(metrics[ord(c)-32][1] for c in s)
def wrap(s,limit=256):
 # Choose balanced breaks, preferring punctuation and avoiding orphans.
 words=s.split(' ')
 best={0:(0,[])}
 for j in range(1,len(words)+1):
  choices=[]
  for i in range(j-1,-1,-1):
   line=' '.join(words[i:j]);w=width(line)
   if w>limit:break
   cost,lines=best[i]
   choices.append((cost+100000+(limit-w)**2-(4500 if line.endswith(('.','!','?',',')) else 0),lines+[line]))
  best[j]=min(choices)
 return best[len(words)][1]
def batch(n,write):
 path=root/'source'/('map'+n+'.txt')
 keys=[k for k in src if k.startswith(n+'/')]
 if not path.exists():
  for key in keys:print(key[5:8] if key.endswith('/0') else '',src[key]['jp'].replace('\\n',''))
  return
 lines=path.read_text('utf8').splitlines()
 assert len(lines)==len(keys),(n,len(lines),len(keys))
 obj={}
 for k,line in zip(keys,lines):
  assert line and line.isascii() and line.count('%')==src[k]['jp'].count('%'),(k,line)
  v=src[k];name=k.rsplit('/',1)[0]
  a=obj.setdefault(name,dict(sha=sha(data(v['path'])),lines=[]))
  if '%' in line:
   left,right=line.split('%')
   out=wrap(left.rstrip())+wrap('%'+right.lstrip())
  else:out=wrap(line)
  if v['jp'].endswith('\\n'):out.append('')
  assert len(out)<=3 and len('\n'.join(out))<128,(k,out)
  a['lines'].append('\\n'.join(out))
 for name,entry in obj.items():
  k='suzuki/mapscript/'+name+'.bin'
  b=data(k)
  raw=edit(b,entry['lines'],True)
  assert len(raw)<=((files[k]['FileSize']+2047)//2048)*2048,k
 print(n,len(keys),next(iter(obj.values()))['lines'][0])
 if write:
  (root/f'translation/en/{n}.en.json').write_text(json.dumps(obj,indent=1))
  completed={i for f in (root/'translation/en').glob('[0-9]*.en.json') for i in json.loads(f.read_text())}
  pending=[k for k in src if k.rsplit('/',1)[0] not in completed]
  print(len(pending),'pending',pending[:1])
  Path('docs/pending_maps.json').write_text(json.dumps(pending))
if __name__=='__main__':
 for n in sys.argv[1:]:
  if n.isdigit():batch(n,'--write' in sys.argv)
