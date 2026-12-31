from texture import *
from PIL import ImageFilter
from font import glyph,metrics
from game import root
import json
def label(s):
 w=sum(metrics[ord(c)-32][1] for c in s)
 im=Image.new('L',(w,14));x=0
 for c in s:
  i=ord(c)-32
  for j in range(14):
   for k in range(metrics[i][1]-1):
    if i:im.putpixel((x+k,j),glyph(i,k,j)*17)
  x+=metrics[i][1]
 return im.crop(im.getbbox())
def make(name):
 b=bytearray(data(path(name)))
 h,w=struct.unpack_from('<II',b,224)
 save=b[252]==12
 right=name.startswith('common/GMAP/')
 stage=name.startswith('suzuki/stage')
 mask=Image.new('L',(w,h));active=Image.new('L',(w,h))
 labels=json.loads((root/'ui_labels.json').read_text())[name]
 if b[252] in (0,3):
  from direct_ui import direct
  return direct(b,labels)
 sprites=[r for r in labels if len(r)==7]
 labels=[r for r in labels if len(r)!=7]
 if sprites and not labels:
  from sprite_text import render
  return render(b,sprites)
 background={}
 base=decode(b) if any(len(r)>5 for r in labels) else None
 for x,y,width,height,s,*sample in labels:
  if sample:
   for j in range(y,y+height):
    for i in range(x,x+width):
     background[i,j]=base.getpixel((sample[0],j))
  active.paste(255,(x,y,x+width,y+height))
  if not s:continue
  ink=label(s)
  scale=min((width-4)/ink.width,(height-4)/ink.height,2.5 if height>20 else 1.15)
  badge=name.startswith('common/GMAP/tex/stageimage')
  if save:scale=min(scale,1.12 if badge else 1)
  if right:scale=min(scale,1.55,(width-12)/ink.width)
  ink=ink.resize((round(ink.width*scale),min(height-4,round(ink.height*max(1,scale)))),Image.Resampling.LANCZOS)
  if right:assert ink.width<=width-12
  mask.paste(ink,(x+((width-ink.width)//2 if badge else 4 if save else width-ink.width-6 if right else (width-ink.width)//2),y+(height-ink.height)//2))
 outline=mask.filter(ImageFilter.MaxFilter(3))
 for i,(x,y) in enumerate(blocks(w,h)):
  if not active.getpixel((x,y)):continue
  alpha=lsb=msb=0
  for j in range(16):
   xy=x+j//4,y+j%4
   v=mask.getpixel(xy)
   a=outline.getpixel(xy)
   alpha|=(min(15,round(a/14)) if a>35 else 0)<<(4*j)
   code=1 if v>=180 else 0 if v>=110 else 2 if v>=55 else 3
   if save:code=1 if v>=105 else 3
   if right or stage:
    alpha&=~(15<<(4*j))
    if a>=90:alpha|=15<<(4*j)
    code=1 if v>=114 else 3
   if name in ('special_def','G_MAP_top') or (name=='caution' and y<76):
    code=1
    if v>=105:alpha|=15<<(4*j)
    else:alpha&=~(15<<(4*j))
   lsb|=(code&1)<<j;msb|=(code>>1)<<j
  p=384+i*16
  color=0x888888FC00000000|(msb<<16)|lsb
  if save:
   p=384+i*8
   b[p:p+8]=struct.pack('<Q',0x118866FC00000000|(msb<<16)|lsb)
   continue
  if (x,y) in background:
   color=0xfc00000000
   maskbits=alpha=0
   for half in range(2):
    rgb=background[x,y][:3]
    for channel,v in enumerate(rgb):
     color|=max(0,min(15,round((v+47)/17)))<<(60-8*channel-4*half)
   for j in range(16):
    xy=x+j//4,y+j%4
    ink=mask.getpixel(xy)
    shade=outline.getpixel(xy)
    alpha|=15<<(4*j)
    code=1 if ink>=140 else 0 if ink>=75 else 3 if shade>=110 else 2
    maskbits|=(code&1)<<j|(code>>1)<<(j+16)
   color|=maskbits
  b[p:p+16]=struct.pack('<QQ',alpha,color) if alpha else bytes(16)
 if sprites:
  from sprite_text import render
  return render(b,sprites)
 return bytes(b)
if __name__=='__main__':
 for s in json.loads((root/'ui_labels.json').read_text()):
  b=make(s);print(s,len(pack(b)),files[path(s)]['FileSize'])
  if '--write' in sys.argv:decode(b).save(root/('ui/'+s.split('/')[-1]+'-en.png'))





