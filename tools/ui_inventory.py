from labels import *
from PIL import ImageDraw
import hashlib,sys
from collections import Counter

def audit():
 from cpk import table,h,read
 coverage=json.loads(Path('docs/coverage.json').read_text())
 edited={path(n):len(rows) for n,rows in coverage['textures'].items()}
 seen=set()
 report={}
 with (root/'output'/coverage['version']/'romfs/data.cpk').open('rb') as g:
  g.seek(2048)
  toc=list(table(g.read(h['TocSize']),16))
  for key,a in files.items():
   if not key.endswith('.bctex'):continue
   row=toc[a['ID']]
   assert row['DirName']+'/'+row['FileName']==key
   g.seek(2048+row['FileOffset'])
   b=g.read(row['FileSize'])
   assert len(b)==row['FileSize']
   src=read(key)
   if src!=b:seen.add(key)
   kind='other UI and backgrounds'
   if key in edited:kind='localized'
   elif key.endswith('/mapwp05.bctex'):kind='attack calligraphy'
   elif key.startswith(('common/logo/','iwata/logofc/','iwata/credit/')):kind='logos and credits'
   elif key.startswith(('common/chara/','common/unit/','suzuki/unit_piece/')):kind='portraits and units'
   elif key.startswith('suzuki/effect/'):kind='effects'
   elif key.startswith(('common/GMAP/','suzuki/minimap/','suzuki/location_chip/','suzuki/event_bg/')):kind='maps and locations'
   elif key.startswith('common/option/'):kind='icons and English headings'
   report[key]=[kind,edited.get(key,0),hashlib.sha256(src).hexdigest(),hashlib.sha256(b).hexdigest()]
 assert seen==edited.keys(),seen^edited.keys()
 print(len(report),Counter(v[0] for v in report.values()))
 if '--write' in sys.argv:
  Path('docs/textures.json').write_text(json.dumps(dict(version=coverage['version'],columns=['group','regions','sourcePackedSHA256','outputPackedSHA256'],files=report),indent=1))
def sheet(keys,out):
 cols=5;w=212;h=128
 canvas=Image.new('RGB',(cols*w,((len(keys)+cols-1)//cols)*h),'#263850')
 d=ImageDraw.Draw(canvas)
 for i,k in enumerate(keys):
  b=data(k)
  if b[252] not in (0,3,12,13):continue
  im=decode(b)
  im.thumbnail((w-2,h-14))
  x=i%cols*w;y=i//cols*h
  d.text((x,y),Path(k).stem,fill='yellow')
  canvas.paste(im,(x,y+14),im)
 canvas.save(root/f'ui/{out}.png')
if __name__=='__main__':
 if '--audit' in sys.argv:
  audit()
  sys.exit()
 edited={path(n) for n in json.loads((root/'ui_labels.json').read_text())}
 for folder,out in [('ohshima/menu','othermenu'),('iwata/credit','staffsheet'),('suzuki/effect','effects'),('common/logo','logos')]:
  sheet([k for k in files if k.startswith(folder) and k.endswith('bctex') and k not in edited],out)
