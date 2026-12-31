"""Render Latin credit rows with the seven-pixel space and actual bitmap widths."""
from font import *
from credits import patches
def render():
 im=Image.new('RGB',(320,240))
 sample=list(patches())
 chosen=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]
 for idx,(_,raw) in enumerate(sample):
  x=6
  for c in raw.decode('cp932').rstrip():
   if c==' ':x+=7;continue
   if not c.isascii():
    x+=14
    continue
   k=ord(c)-32
   w=font[0xd2091+3*k]
   assert x+w<=320 and max(3,w+1)==metrics[k][1],(idx,x,c)
   if idx in chosen:
    y=6+14*chosen.index(idx)
    for j in range(14):
     for i in range(w):
      v=glyph(k,i,j)*17
      if v:im.putpixel((x+i,y+j),(v,v,v))
   x+=max(3,w+1)
  assert x<=320,(idx,x,raw)
 print('Rows within screen',len(sample))
 return im
if __name__=='__main__':
 im=render()
 if '--write' in sys.argv:im.save(root/'ui/credit-preview.png')
