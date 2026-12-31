"""Check the installed font against the event patch and draw 1:1 text masks."""
from game import *
from cpk import table,h
from fusion import cells
from PIL import Image,ImageDraw,ImageFilter
out=root/'ui/fusion19'
out.mkdir(exist_ok=True)
build=root/'output'/sys.argv[1]
with (build/'romfs/data.cpk').open('rb') as g:
 g.seek(2048)
 toc=list(table(g.read(h['TocSize']),16))
 def load(k):
  a=toc[files[k]['ID']]
  g.seek(2048+a['FileOffset'])
  return unpack(g.read(a['FileSize']))
 font=load('framework/font/font16a.bcfnt')
 events={}
 for f in sorted((root/'translation/en').glob('[0-9]*.en.json')):
  for k,e in json.loads(f.read_text()).items():
   if 'lines' in e:
    for i,(_,_,s) in enumerate(records(load('suzuki/mapscript/'+k+'.bin'))):
     events[k+'/'+str(i)]=s
ips=(build/'code.ips').read_bytes()
pos=5
while ips[pos:pos+3]!=b'EOF':
 addr=int.from_bytes(ips[pos:pos+3],'big')
 size=int.from_bytes(ips[pos+3:pos+5],'big')
 if addr==0x2e3be0: advances=ips[pos+133:pos+133+190]
 pos+=size+5
glyphs={}
for i,ref in enumerate(cells):
 a=0xd2090+3*i
 left,w,step=font[a:a+3]
 assert advances[i*2:i*2+2]==bytes((left,step)) and w<step and w==ref.width
 sheet,n=divmod(i,34)
 im=Image.new('L',(14,14))
 for j in range(14):
  for k in range(14):
   x,y=k+1+15*(n%2),j+1+15*(n//2)
   z=(y//8*4+x//8)*64+(x&1)+2*(y&1)+2*(x&2)+4*(y&2)+4*(x&4)+8*(y&4)
   v=(font[128+4096*sheet+z//2]>>(4*(z%2))&15)*17
   assert v==(ref.getpixel((k,j)) if k<w else 0),(i,k,j)
   im.putpixel((k,j),v)
 glyphs[chr(i+32)]=(im.crop((0,0,w,14)),step)
def line(s):
 width=sum(glyphs[c][1] for c in s)
 mask=Image.new('L',(width,14))
 x=0
 for c in s:
  ink,advance=glyphs[c];mask.paste(ink,(x,0));x+=advance
 return mask
longest={}
for key,text in events.items():
 limit=272 if '/ev500/' in key else 256
 for row in text.split(r'\n'):
  pixels=line(row.lstrip("%")).width
  assert pixels<=limit,(key,row,pixels)
  longest[limit]=max(longest.get(limit,(0,'')),(pixels,row))
assert len(events)==len(json.loads(Path('docs/coverage.json').read_text())['scripts'])
print(len(events),longest)
def draw(im,x,y,s):
 mask=line(s)
 im.paste('#001327',(x,y+1),mask)
 im.paste('white',(x,y),mask)
im=Image.new('RGB',(400,240),'#111b31')
for i,s in enumerate([''.join(map(chr,range(n,min(n+32,127)))) for n in (32,64,96)]+['Force Impulse Gundam   HP 16000/16000','End Turn   Missions   Sell All   Yes   No']+[v[1] for v in longest.values()]):
 draw(im,12,8+i*18,s)
for n,key in enumerate(['27/ev000/0','43/ev006/0']):
 window=Image.new('RGB',(400,240),'#091328')
 ImageDraw.Draw(window).rounded_rectangle((16,162,399,231),5,fill=['#00648d','#805409'][n],outline='white')
 for j,s in enumerate(events[key].split(r'\n')):draw(window,30,170+14*j,s)
 window.save(out/('event%d.png'%n))
 im.paste(window.crop((17,166,293,217)),(0,135+52*n))
im.save(out/'simulation.png')


if '--compare' in sys.argv:
 import numpy as np
 paired=Image.new('RGB',(400,420))
 for i,(shot,key) in enumerate([(6,'27/ev000/0'),(7,'27/ev000/2'),(18,'27/ev001/0')]):
  live=Image.open(out/'live'/f'shot-{shot:04}.png').convert('RGB')
  sim=Image.open(out/'event0.png').convert('RGB')
  sim.paste('#00648d',(27,168,275,213))
  for j,s in enumerate(events[key].split(r'\n')):draw(sim,30,170+14*j,s)
  def mask(im):return np.asarray(im.crop((27,168,275,213))).min(axis=2)>225
  delta=np.count_nonzero(mask(live)!=mask(sim))
  print(key,'lit pixels',mask(live).sum(),'mismatches',delta)
  assert delta==0 and mask(live).any()
  for j,img in enumerate([sim,live]):paired.paste(img.crop((0,162,400,232)),(0,i*140+j*70))
 paired.save(out/'comparison.png')
