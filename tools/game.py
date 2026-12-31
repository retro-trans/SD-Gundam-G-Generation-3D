import re,json,hashlib,sys,shutil,struct
from pathlib import Path
from cpk import files,cpk,data,read,unpack
root=Path('work')
def sha(b):return hashlib.sha256(b).hexdigest()
def records(b):
 end=0
 for m in re.finditer(rb'[\x1d\x24][\x02-\xff]',b):
  p=m.start();q=p+2+b[p+1]
  if p<end or b[q-1:q]!=b'\0' or b'\0' in b[p+2:q-1]:continue
  marker=b[q-2]==37
  if not marker and not (b[p]==29 and b[q:q+2]==b'\x04\x1e'):continue
  end=q
  yield p,q,b[p+2:q-1-marker].decode('cp932')
def edit(b,lines,relocate=False):
 out=bytearray();last=0;deltas=[]
 rec=list(records(b))
 assert len(lines)==len(rec)
 for (p,q,jp),s in zip(rec,lines):
  assert s.count('%')==jp.count('%')
  raw=s.encode('cp932')+(b'%\0' if b[q-2]==37 else b'\0')
  assert len(raw)<256 and b'\0' not in raw[:-1]
  out+=b[last:p+1]+bytes([len(raw)])+raw
  last=q;deltas.append((q,len(out)-q))
 out+=b[last:]
 if relocate:
  def pos(t):return t+max((x for x in deltas if x[0]<=t),default=(0,0))[1]
  masked=bytearray(b)
  for a,z,_ in rec:masked[a:z]=b'@'*(z-a)
  for m in re.finditer(rb'(?:\x06.\0\0\0[\x00\x01]|\x0e.\0\0\0|\x07)(..[\x00][\x00])',masked,re.S):
   t=struct.unpack('<I',m[1])[0]
   if not 0<t<=len(b):continue
   assert all(not a<t<z for a,z,_ in rec)
   struct.pack_into('<I',out,pos(m.start(1)),pos(t))
 assert [r[2] for r in records(out)]==lines
 return bytes(out)
def inventory(write):
 rows={};stats={};miss={}
 for k in files:
  if not (k.startswith('suzuki/mapscript/') and k.endswith('.bin')):continue
  b=data(k);a=list(records(b))
  unmatched=b.count(b'%\0')-sum(b[q-2]==37 for p,q,s in a)
  if unmatched:miss[k]=unmatched
  assert edit(b,[x[2] for x in a])==b
  group=k.split('/')[2];stats[group]=stats.get(group,0)+len(a)
  for i,(p,q,s) in enumerate(a):
   rows[k[17:-4]+'/'+str(i)]=dict(path=k,offset=p,jp=s,sha=sha(b[p:q]))
 print(len(rows),len(miss),list(rows.items())[:1],stats)
 if write:
  for name,obj in [('scripts',rows),('unresolved',miss),('toc',files)]:
   (root/f'source/{name}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
def build(write):
 changes=[]
 for path in sorted((root/'translation/en').glob('*.en.json')):
  if path.name in ("code.en.json","credits.en.json"):continue
  for name,entry in json.loads(path.read_text('utf8')).items():
   from database import replace,pack
   if 'blocks' in entry:
    from blocks import rebuild
    k=name;b=data(k);lines=entry['blocks']
    assert sha(b)==entry['sha']
    assert all("%" not in text for text in lines.values()), (name, "Use full-width percent in display strings")
    new=rebuild(b,lines);payload=pack(new)
   elif 'edits' in entry:
    k=name;b=data(k);lines=entry['edits']
    assert sha(b)==entry['sha']
    assert all("%" not in text for text in lines.values()), (name, "Use full-width percent in display strings")
    new=replace(b,lines)
    payload=pack(new)
   else:
    k='suzuki/mapscript/'+name+'.bin'
    b=data(k);assert sha(b)==entry['sha']
    lines=entry['lines']
    new=edit(b,lines,True)
    payload=new
   a=files[k];p=2048+a['FileOffset'];n=len(payload)
   assert n<=((a['FileSize']+2047)//2048)*2048
   print(name,len(lines),len(b),n,next(iter(lines.values())) if isinstance(lines,dict) else lines[0])
   changes.extend([(2064+8+63+28*a['ID']+8,struct.pack('>II',n,len(new))),(p,payload)])
 import labels
 for name in json.loads((root/'ui_labels.json').read_text()):
  k=labels.path(name)
  new=labels.make(name);payload=pack(new);a=files[k]
  assert len(payload)<=a['FileSize']
  changes.extend([(2064+8+63+28*a['ID']+8,struct.pack('>II',len(payload),len(new))),(2048+a['FileOffset'],payload)])
 from font import converted
 k='framework/font/font16a.bcfnt'
 new=converted()
 a=files[k];payload=pack(new)
 print('font',len(payload),a['FileSize'])
 assert len(payload)<=a['FileSize']
 changes.extend([(2064+8+63+28*a['ID']+8,struct.pack('>II',len(payload),len(new))),(2048+a['FileOffset'],payload)])
 if write:
  out=root/'output/0.8.0/romfs/data.cpk';out.parent.mkdir(parents=True,exist_ok=True)
  if out.exists():out.unlink()
  shutil.copyfile(cpk,out)
  with out.open('r+b') as g:
   for p,b in changes:g.seek(p);g.write(b)
  from cpk import table,h
  with out.open('rb') as g:
   g.seek(2048);toc=list(table(g.read(h['TocSize']),16))
   for (_,sizes),(p,b) in zip(changes[::2],changes[1::2]):
    a=next(a for a in toc if a['FileOffset']+2048==p)
    assert a['FileSize']==len(b) and a['ExtractSize']==len(unpack(b))
    g.seek(p);assert unpack(g.read(len(b)))==unpack(b)
  print('Verified',out)
if __name__=='__main__':
 (inventory if 'inventory' in sys.argv else build)('--write' in sys.argv)
