from pathlib import Path
"""Render tightly packed text inside ANM sprite UVs, preserving original atlas dimensions."""
from texture import *
from PIL import ImageFont, ImageFilter, ImageDraw
from functools import lru_cache
@lru_cache(None)
def face(size):return ImageFont.truetype(str(Path(__file__).with_name('fusion12')/'fusion-pixel-12px-proportional-latin.otf'),size*3)
def render(b,rows):
 h,w=struct.unpack_from('<II',b,224)
 assert b[252]==13
 mask=Image.new('L',(w,h));active=Image.new('L',(w,h));style=Image.new('L',(w,h))
 for x,y,r,t,s,mode,size in rows:
  assert x>=0 and y>=0 and x+r<=w and y+t<=h,(x,y,r,t,s)
  region=x,y,x+r,y+t
  active.paste(255,region);style.paste({'sprite':1,'dim':2,'lit':3,'gold':4}[mode],region)
  if not s:continue
  font=face(size)
  l,u,j,k=font.getbbox(s)
  ink=Image.new('L',(j-l,k-u))
  ImageDraw.Draw(ink).text((-l,-u),s,font=font,fill=255)
  rw=min(r-2,round(ink.width/3));rh=min(t-2,round(ink.height/3))
  ink=ink.resize((rw,rh),Image.Resampling.LANCZOS)
  mask.paste(ink,(x+(r-rw)//2,y+(t-rh)//2))
 edge=mask.filter(ImageFilter.MaxFilter(3))
 for i,(x,y) in enumerate(blocks(w,h)):
  if not active.crop((x,y,x+4,y+4)).getbbox():continue
  alpha=indices=0
  gold=False
  for j in range(16):
   xy=x+j//4,y+j%4
   mode=style.getpixel(xy)
   v=mask.getpixel(xy)
   gold|=mode in (3,4)
   a=15 if v>=105 else 0
   if mode==2:a=10 if a else 5
   if mode==3:a=15 if a else 9
   if mode in (1,4) and edge.getpixel(xy)>=105:a=15
   code=1 if v>=105 else 3
   alpha|=a<<(4*j)
   indices|=(code&1)<<j|(code>>1)<<(16+j)
  color=(0x888800FC00000000 if gold else 0x888888FC00000000)|indices
  struct.pack_into('<QQ',b,384+i*16,alpha,color if alpha else 0)
 return bytes(b)

