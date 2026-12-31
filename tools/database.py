from cpk import *
import json,sys,hashlib
def pointers(b):
 w,n,o,p,t=struct.unpack_from('<5I',b)
 assert p==o+w*n and o==20+4*t
 cols=struct.unpack_from('<%dI'%t,b,20)
 for i in range(n):
  for j,c in enumerate(cols):
   loc=o+i*w+c
   start=p+struct.unpack_from('<I',b,loc)[0]
   yield f'{i}.{j}',loc,p,b[start:b.index(0,start)].decode('cp932')
def replace(b,edits):
 out=bytearray(b[:struct.unpack_from('<I',b,12)[0]])
 seen={}
 for key,loc,p,s in pointers(b):
  struct.pack_into('<I',out,loc,len(out)-p)
  seen[key]=edits.get(key,s)
  out+=seen[key].encode('cp932')+b'\0'
 assert edits.keys()<=seen.keys()
 assert {i:s for i,_,_,s in pointers(out)}==seen
 return bytes(out)
def tables():
 for k in files:
  if (k.startswith('nakazawa/gallery/profile/sort/') or k=='iwata/dummy/location.bin' or k.startswith('common/database/general/') or k.endswith(('map_msg.bin','unit_piece.bin','vod_condition.bin'))) and k.endswith('.bin'):
   b=data(k)
   if struct.unpack_from('<I',b,16)[0]:
    yield k,b
if __name__=='__main__':
 inventory={}
 for k,b in tables():
  assert replace(b,{})==b,k
  rows={i:s for i,_,_,s in pointers(b)}
  print(k,len(rows),list(rows.values())[:1],len(pack(b)),files[k]['FileSize'])
  inventory[k]=dict(sha=hashlib.sha256(b).hexdigest(),rows=rows)
 if '--write' in sys.argv:Path('work/source/tables.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=1),'utf8')

