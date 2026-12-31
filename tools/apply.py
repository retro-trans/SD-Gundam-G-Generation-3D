"""Apply the English overlay to a verified Japanese cartridge image."""
import sys,hashlib,json,bz2,struct
from pathlib import Path
from io import BytesIO
from codec import unpack,pack
here=Path(__file__).resolve().parent
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(4194304),b''):h.update(block)
 return h.hexdigest()
def num(b):
 n=int.from_bytes(b,'little')
 return -(n-(1<<63)) if n>>63 else n
def bspatch(b,d):
 assert d[:8]==b'BSDIFF40'
 x,y,size=[num(d[i:i+8]) for i in (8,16,24)]
 c,a,e=[BytesIO(bz2.decompress(v)) for v in (d[32:32+x],d[32+x:32+x+y],d[32+x+y:])]
 out=bytearray();p=0
 while len(out)<size:
  n,m,r=[num(c.read(8)) for _ in range(3)]
  assert n>=0 and m>=0 and n+m>0
  out.extend((v+(b[p+i] if 0<=p+i<len(b) else 0))&255 for i,v in enumerate(a.read(n)))
  out.extend(e.read(m));p+=n+r
 assert len(out)==size
 return bytes(out)
def main():
 if not __debug__:raise SystemExit('Run Python without -O.')
 src=Path(sys.argv[1]);meta=json.loads((here/'manifest.json').read_text())
 if digest(src)!=meta['source']:raise SystemExit('Source SHA-256 mismatch. No output written.')
 dest=here/'0004000000071A00'
 if dest.exists():raise SystemExit('Output exists. Extract the patch into a fresh folder.')
 print('Creating',dest)
 if '--write' not in sys.argv:return
 (dest/'romfs').mkdir(parents=True)
 out=dest/'romfs/data.cpk'
 with src.open('rb') as f,out.open('w+b') as g:
  f.seek(0x11c4000)
  for p in range(0,824113008,4194304):g.write(f.read(min(4194304,824113008-p)))
  for pos,n,t,compressed in meta['entries']:
   g.seek(pos)
   b=bspatch(unpack(g.read(n)),(here/f'{t}.diff').read_bytes())
   payload=pack(b) if compressed else b
   assert len(payload)<=((n+2047)//2048)*2048
   g.seek(t);g.write(struct.pack('>II',len(payload),len(b)))
   g.seek(pos);g.write(payload)
 if digest(out)!=meta['result']:raise SystemExit('Output mismatch. Do not install.')
 assert digest(here/'code.ips')==meta['code']
 (dest/'code.ips').write_bytes((here/'code.ips').read_bytes())
 print('Verified',meta['result'])
if __name__=='__main__':main()
