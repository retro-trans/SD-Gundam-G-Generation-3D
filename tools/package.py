from game import *
from cpk import h,table
from zipfile import ZipFile,ZIP_DEFLATED
import bsdiff4
def digest(p):
 d=hashlib.sha256()
 with p.open('rb') as f:
  for buf in iter(lambda:f.read(1<<22),b''):d.update(buf)
 return d.hexdigest()
folder=root/'output/0.8.0'
out=folder/'romfs/data.cpk'
code=folder/'code.ips'
meta=dict(source='ab02381246969198c6f6bcc44b2d7d862f364eca803c4342d0cc81c4bd00a933',result=digest(out),code=digest(code),entries=[])
parts={'code.ips':code.read_bytes(),'apply.py':Path('tools/apply.py').read_bytes()}
for notice in Path('tools/fusion12').rglob('*.txt'):
 parts['FusionPixel/'+notice.relative_to('tools/fusion12').as_posix()]=notice.read_bytes()
s=Path('tools/cpk.py').read_text()
parts['codec.py']='import struct\n'+s[s.index('def unpack'):s.index('def data')]+s[s.index('def pack'):]
with out.open('rb') as g:
 g.seek(2048);rows=list(table(g.read(h['TocSize']),16))
 for k,a in files.items():
  row=rows[a['ID']]
  pos=a['FileOffset']+2048
  assert row['FileOffset']==a['FileOffset']
  g.seek(pos);payload=g.read(row['FileSize'])
  if payload==read(k):continue
  assert payload!=b''
  t=2143+28*a['ID']
  diff=bsdiff4.diff(data(k),unpack(payload))
  assert bsdiff4.patch(data(k),diff)==unpack(payload)
  parts[f'{t}.diff']=diff
  meta['entries'].append([pos,a['FileSize'],t,payload.startswith(b'CRILAYLA')])
parts['manifest.json']=json.dumps(meta)
parts['README.txt']='SD Gundam G Generation 3D English v0.8.0\nExtract this ZIP to a fresh directory. Python 3.8+ required.\npython apply.py "path/to/game.3ds" --write\nCopy the generated 0004000000071A00 folder into Azahar load/mods or Luma luma/titles with game patching enabled. Hardware untested. Back up saves first.\nSource SHA-256 '+meta['source']
print(len(meta['entries']),meta['entries'][:2],meta['result'])
if '--write' in sys.argv:
 with ZipFile(root/'output/GG3D-English-0.8.0.zip','w',ZIP_DEFLATED) as z:
  for k,b in parts.items():z.writestr(k,b)
