from game import *
def groups():
 for k in files:
  if ('/comment/' in k or '/text/' in k) and k.endswith('.bin'):yield k
def parse(b):
 n,=struct.unpack_from('<I',b)
 p=4+n*8
 for i in range(n):
  attr,size=struct.unpack_from('<II',b,4+i*8)
  raw=b[p:p+size]
  assert raw[-2:]==b';\0' and b'\0' not in raw[:-2]
  yield dict(id=i,offset=p,attr=attr,sha=sha(raw),jp=raw[:-2].decode('cp932'))
  p+=size
 assert p==len(b)
def rebuild(b,edits):
 rows=list(parse(b))
 assert edits.keys()<={str(r['id']) for r in rows}
 out=bytearray(b[:4+len(rows)*8])
 for r in rows:
  s=edits.get(str(r['id']),r['jp'])
  raw=s.encode('cp932')+b';\0'
  if s!=r['jp']:
   assert s.count('\r\n')==r['jp'].count('\r\n') and s.endswith('\r\n')==r['jp'].endswith('\r\n')
  struct.pack_into('<I',out,8+8*r['id'],len(raw))
  out+=raw
 assert [r['jp'] for r in parse(out)]==[edits.get(str(r['id']),r['jp']) for r in rows]
 return bytes(out)
if __name__=='__main__':
 obj={};counts={}
 for k in groups():
  b=data(k);rows=list(parse(b))
  assert rebuild(b,{})==b
  print(k,len(rows),sum(not x['jp'].strip() for x in rows))
  obj[k]=dict(sha=sha(b),rows=rows)
  counts[k]=dict(total=len(rows),blank=[r['id'] for r in rows if not r['jp'].strip()],pending=[r['id'] for r in rows if r['jp'].strip()])
 if '--write' in sys.argv:
  (root/'source/blocks.json').write_text(json.dumps(obj,indent=1,ensure_ascii=False),'utf8')
  Path('docs/blocks.json').write_text(json.dumps(counts,indent=1))
