"""Fusion Pixel Latin at native size. A common baseline for every glyph."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
face=ImageFont.truetype(str(Path(__file__).with_name('fusion12')/'fusion-pixel-12px-proportional-latin.otf'),12)
def bitmap(c):
 if c==' ':return Image.new('L',(3,14))
 im=Image.new('L',(20,20))
 ImageDraw.Draw(im).text((2,0),c,font=face,fill=255)
 im=im.point(lambda x:255 if x>=128 else 0)
 l,t,r,b=im.getbbox()
 assert t>=2 and b<=16 and 0<r-l<=14,c
 return im.crop((l,2,r,16))
cells=[bitmap(chr(i+32)) for i in range(95)]
