from pathlib import Path
from texture import *
from PIL import ImageFont, ImageDraw
from functools import lru_cache
import numpy as np
@lru_cache(None)
def lut(w,h):
 return np.fromiter(pica_offsets(w,h),dtype=np.int32).reshape(h,w)
def draw_text(im,r):
 x,y,w,h,s,bg,fg,size,*flags=r
 assert x>=0 and y>=0 and x+w<=im.width and y+h<=im.height,r
 if bg:im.paste(bg if bg!='clear' else (0,0,0,0),(x,y,x+w,y+h))
 if not s:return
 font=ImageFont.truetype(str(Path(__file__).with_name('fusion12')/'fusion-pixel-12px-proportional-latin.otf'),size*3)
 sw=2 if 'edge' in flags else 0
 l,t,u,v=font.getbbox(s,stroke_width=sw)
 img=Image.new('RGBA',(u-l,v-t))
 ImageDraw.Draw(img).text((-l,-t),s,font=font,fill=fg,stroke_width=sw,stroke_fill='#001029')
 tw=min(w-2,round(img.width/3));th=min(h-2,round(img.height/3))
 ink=img.resize((tw,th),Image.Resampling.LANCZOS)
 if 'notice' in flags:
  ink.putalpha(ink.getchannel('A').point(lambda a:min(255,round(a/42.5)*43)))
 if 'edge' in flags:
  # Quantize only new label edges. Keep all original atlas colors elsewhere.
  alpha=ink.getchannel('A').point(lambda a:255 if a>=140 else 128 if a>=70 else 0)
  out=Image.new('RGBA',ink.size,'#001029')
  out.paste(fg,(0,0,tw,th),ink.convert('L').point(lambda x:255 if x>=156 else 150 if x>=90 else 0))
  out.putalpha(alpha)
  ink=out
 im.alpha_composite(ink,(x+(1 if 'left' in flags else (w-tw)//2),y+(h-th)//2))
def direct(b,rows):
 im=decode(b);w,h=im.size;idx=lut(w,h)
 for row in rows:draw_text(im,row)
 pix=np.asarray(im,dtype=np.uint16)
 if b[252]==0:
  a=np.frombuffer(b,dtype=np.uint8,offset=384).reshape(-1,4)
  a[idx]=pix[:,:,::-1]
 elif b[252]==3:
  r,g,bl,_=pix.transpose(2,0,1)
  a=np.frombuffer(b,dtype='<u2',offset=384)
  a[idx]=(((r*31+127)//255)<<11)|(((g*63+127)//255)<<5)|((bl*31+127)//255)
 else:raise ValueError(b[252])
 return bytes(b)


