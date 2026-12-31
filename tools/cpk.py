import struct,collections
from pathlib import Path
def table(b,o):
 assert b[o:o+4]==b'@UTF'
 rows,s,d,_,n,w,count=struct.unpack_from('>4IHHI',b,o+8)
 s+=o+8
 def string(i):return b[s+i:b.index(b'\0',s+i)].decode('cp932')
 def field(t,p):
  fmt='>'+['B','b','H','h','I','i','Q','q','f','d','I','Q'][t&15]
  v=struct.unpack_from(fmt,b,p)[0]
  return (string(v) if t&15==10 else v),p+struct.calcsize(fmt)
 p=o+32
 cols=[]
 for i in range(n):
  t,k=struct.unpack_from('>BI',b,p);p+=5
  v=None
  if t>>4==3:v,p=field(t,p)
  cols.append((string(k),t,v))
 for i in range(count):
  p=o+8+rows+i*w
  a={}
  for k,t,v in cols:
   if t>>4==5:v,p=field(t,p)
   a[k]=v
  yield a
cpk=Path('work/source/data.cpk')
f=cpk.open('rb')
h=next(table(f.read(2048),16))
if __name__=='__main__':print(h)
f.seek(h['TocOffset'])
toc=list(table(f.read(h['TocSize']),16))
files={a['DirName']+'/'+a['FileName']:a for a in toc}
def read(k):
 a=files[k];f.seek(2048+a['FileOffset']);return f.read(a['FileSize'])
if __name__=='__main__':
 print(toc[:2],len(files))
 print(collections.Counter(Path(k).suffix for k in files).most_common(30))
 print(collections.Counter(k.split('/')[0] for k in files).most_common(30))
 print([k for k in files if any(x in k.lower() for x in ('font','msg','text','menu'))][:20])
def unpack(b):
 if not b.startswith(b'CRILAYLA'):return b
 size,off=struct.unpack_from('<II',b,8)
 out=bytearray()
 p=16+off
 acc=bits=0
 def get(n):
  nonlocal acc,bits,p
  while bits<n:
   p-=1
   assert p>=16
   acc=acc*256+b[p];bits+=8
  bits-=n
  v=acc>>bits;acc&=(1<<bits)-1
  return v
 while len(out)<size:
  if not get(1):out.append(get(8));continue
  dist=get(13)+3
  length=3
  n=2
  while True:
   v=get(n);length+=v
   if v!=(1<<n)-1:break
   n={2:3,3:5,5:8,8:8}[n]
  for _ in range(length):out.append(out[-dist])
 assert len(out)==size
 return b[16+off:16+off+256]+out[::-1]
def data(k):
 b=unpack(read(k));assert len(b)==files[k]['ExtractSize'];return b
def pack(raw):
 if len(raw)<256:return raw
 b=raw[256:][::-1];p=0;stream=bytearray();acc=bits=0
 def emit(v,n):
  nonlocal acc,bits
  acc=(acc<<n)|v;bits+=n
  while bits>=8:
   bits-=8;stream.append(acc>>bits);acc&=(1<<bits)-1
 while p<len(b):
  start=max(0,p-8194);best=2;dist=0
  while p+best<len(b):
   j=b.rfind(b[p:p+best+1],start,p+best-2)
   if j<0:break
   dist=p-j;best+=1
   while p+best<len(b) and b[p+best]==b[p+best-dist]:best+=1
  if not dist:emit(b[p],9);p+=1;continue
  emit(8192+dist-3,14);p+=best;v=best-3;n=2
  while True:
   limit=(1<<n)-1
   emit(min(v,limit),n)
   if v<limit:break
   v-=limit;n={2:3,3:5,5:8,8:8}[n]
 emit(0,(-bits)%8)
 stream.extend(bytes((-len(stream))%4))
 out=b'CRILAYLA'+struct.pack('<II',len(b),len(stream))+stream[::-1]+raw[:256]
 assert unpack(out)==raw
 return out if len(out)<len(raw) else raw
