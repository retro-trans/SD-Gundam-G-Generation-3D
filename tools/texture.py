from cpk import *
from PIL import Image
import texture2ddecoder as tex,sys
def blocks(w,h):
 for y in range(0,h,8):
  for x in range(0,w,8):
   for dy in (0,4):
    for dx in (0,4):yield x+dx,y+dy
def pica_offsets(w,h):
 for y in range(h):
  for x in range(w):
   yield ((y&~7)*w+(x&~7)*8+(x&1)+2*(y&1)+2*(x&2)+4*(y&2)+4*(x&4)+8*(y&4))
def linear_decode(b,w,h):
 import numpy as np
 idx=np.fromiter(pica_offsets(w,h),dtype=np.int32).reshape(h,w)
 if b[252]==0:
  raw=np.frombuffer(b,dtype=np.uint8,offset=384).reshape(-1,4)
  return Image.fromarray(raw[idx][:,:,::-1].copy())
 raw=np.frombuffer(b,dtype='<u2',offset=384)[idx]
 return Image.fromarray(np.stack([((raw>>shift)&mask)*255//mask for shift,mask in ((11,31),(5,63),(0,31))],axis=-1).astype(np.uint8)).convert('RGBA')

def decode(b):
 h,w=struct.unpack_from('<II',b,224)
 if b[252] in (0,3):return linear_decode(b,w,h)
 stride={12:8,13:16}[b[252]]
 assert len(b)==384+w*h*stride//16
 im=Image.new('RGBA',(w,h))
 for i,(x,y) in enumerate(blocks(w,h)):
  p=384+i*stride+stride-16
  alpha=int.from_bytes(b[p:p+8],'little') if stride==16 else (1<<64)-1
  pixels=tex.decode_etc1(b[p+8:p+16][::-1],4,4)
  for j in range(16):
   a,c,d=j%4,j//4,j*4
   im.putpixel((x+a,y+c),(pixels[d+2],pixels[d+1],pixels[d],17*(alpha>>(4*(4*a+c))&15)))
 return im
def path(s):return (s if '/' in s else 'ohshima/menu/tex/'+s)+'.bctex'
if __name__=='__main__':
 for s in sys.argv[1:]:
  if s=='--write':continue
  im=decode(data(path(s)))
  print(s,im.size,im.getbbox())
  if '--write' in sys.argv:im.save('work/ui/'+s+'.png')


