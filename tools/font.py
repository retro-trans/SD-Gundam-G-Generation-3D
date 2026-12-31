from game import *
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from PIL import Image
font=data('framework/font/font16a.bcfnt')
from fusion import cells
def nibble(i,x,y):
 sheet,i=divmod(i,34);x+=1+i%2*15;y+=1+i//2*15
 z=(y//8*4+x//8)*64+sum(((x>>j&1)+2*(y>>j&1))<<(2*j) for j in range(3))
 return 128+4096*sheet+z//2,(z%2)*4
metrics=[]
font=bytearray(font)
for i,cell in enumerate(cells):
 advance=max(3,cell.width+1)
 metrics.append((0,advance))
 off=0xd2090+i*3
 font[off:off+3]=bytes((0,cell.width,advance))
 for y in range(14):
  for x in range(14):
   addr,shift=nibble(i,x,y)
   value=15 if x<cell.width and cell.getpixel((x,y)) else 0
   font[addr]=(font[addr]&~(15<<shift))|(value<<shift)
font=bytes(font)
def converted():
 return font
def patch():
 code=(root/'source/code.bin').read_bytes()
 assert sha(code)=='0f3d9d08808692ea61c97600f636cd801a0fe99abdab02547469f53816687faf'
 asm=Ks(KS_ARCH_ARM,KS_MODE_ARM)
 cave=0x3e3be0
 # Event cursor in pixels. The caller increments by two on return.
 routine='''
 add r5,r5,r6
 ldr r6,[sp,#4]
 ldrb r6,[r6]
 sub r6,r6,#32
 cmp r6,#94
 addhi r0,r0,r0
 bhi store
 add r0,pc,#0x5c
 add r6,r0,r6,lsl #1
 ldrb r0,[r6]
 sub r5,r5,r0
 ldrb r0,[r6,#1]
 store:
 add r6,r4,#256
 ldrh ip,[r6,#0x70]
 add ip,ip,r0
 sub ip,ip,#2
 strh ip,[r6,#0x70]
 mov r0,r5
 bx lr
 '''
 # PC at instruction 7 is cave+36, table at cave+128
 body=bytes(asm.asm(routine,cave)[0]).ljust(128,b'\0')+bytes(v for pair in metrics for v in pair)
 assert code[cave-0x100000:cave-0x100000+len(body)]==bytes(len(body))
 hook=bytes(asm.asm('bl #0x3e3be0',0x1f682c)[0])
 blocks=[(0xf682c,hook),(cave-0x100000,body)]
 # Only the battle overlay object uses mode 2. Leave the shared
 # renderer's other callers and non-ASCII advances unchanged.
 assert code[0x29948c:0x299490]==bytes.fromhex('0010a0e3')
 assert code[0x193b6c:0x193b70]==bytes.fromhex('000055e3')
 site=0x3e3d40
 step=bytes(asm.asm('''
 cmp r5,#2
 bne prior
 sub r0,r4,#32
 cmp r0,#94
 bhi fixed
 lsl r0,r0,#1
 sub r1,pc,#0xff
 ldrb r0,[r1,r0]
 vmov s0,r0
 vcvt.f32.u32 s0,s0
 b #0x293b94
 fixed:
 cmp r5,r5
 b #0x293b70
 prior:
 cmp r5,#0
 b #0x293b70
 ''',site)[0])
 # At the SUB instruction PC is site+32. Read the odd byte (advance).
 assert site+32-0xff==cave+129
 assert not any(code[site-0x100000:site-0x100000+len(step)])
 blocks.extend([(0x29948c,bytes(asm.asm('mov r1,#2')[0])),
                (0x193b6c,bytes(asm.asm('b #0x3e3d40',0x293b6c)[0])),
                (site-0x100000,step)])
 # Credit draw call. The native renderer stretches each bitmap to 14px.
 # Save the original width in the already consumed texture descriptor.
 # The next iteration rebuilds that descriptor before reading it again.
 site=0x3e3d80
 assert code[0xf2fc8:0xf2fcc]==bytes.fromhex('77ed01eb')
 assert struct.unpack_from('<I',code,0x16e990)[0]==0x415010
 credits=bytes(asm.asm('''
 sub ip,r4,#32
 cmp ip,#94
 bhi wide
 ldr ip,[r5,#4]
 str ip,[sp,#0x20]
 ubfx ip,r1,#16,#8
 vmov s2,ip
 vcvt.f32.u32 s2,s2
 vstr s2,[r5,#4]
 bl #0x26e5ac
 ldr ip,[sp,#0x20]
 str ip,[r5,#4]
 ldrb ip,[sp,#0x26]
 add ip,ip,#1
 cmp ip,#3
 movlo ip,#3
 vmov s2,ip
 vcvt.f32.u32 s2,s2
 vadd.f32 s16,s16,s2
 cmp ip,ip
 b #0x1f2fdc
 wide:
 bl #0x26e5ac
 b #0x1f2fcc
 ''',site)[0])
 # Skip the non-ASCII conditional add at 0x1f2fec for Latin glyphs.
 assert not any(code[site-0x100000:site-0x100000+len(credits)])
 blocks.extend([(0xf2fc8,bytes(asm.asm('b #0x3e3d80',0x1f2fc8)[0])),
                (site-0x100000,credits)])
 for key,s in json.loads((root/'translation/en/code.en.json').read_text()).items():
  p=int(key,16)
  q=code.index(0,p)
  from inline_text import verified
  assert (code[p-1]==0 or verified(p,s)) and len(s)<=q-p,(key,s,q-p)
  blocks.append((p,s.encode('ascii').ljust(q-p,b'\0')))
 from credits import patches
 blocks.extend(patches())
 for (pos,d),(nxt,_) in zip(sorted(blocks),sorted(blocks)[1:]):assert pos+len(d)<=nxt
 return b'PATCH'+b''.join(o.to_bytes(3,'big')+len(d).to_bytes(2,'big')+d for o,d in sorted(blocks))+b'EOF'
def glyph(i,x,y):
 addr,shift=nibble(i,x,y)
 return (font[addr]>>shift)&15
def preview(lines):
 im=Image.new('RGB',(400,240),(4,6,12))
 for j,s in enumerate(lines):
  x=64
  for c in s:
   i=ord(c)-32
   left,w=metrics[i]
   for dy in range(14):
    for dx in range(font[0xd2091+3*i] if i else 0):
     v=glyph(i,dx,dy)*17
     if v:im.putpixel((x+dx,16+14*j+dy),(v,v,v))
   x+=w
 return im
if __name__=='__main__':
 obj={}
 for f in (root/'translation/en').glob('[0-9]*.en.json'):obj.update(json.loads(f.read_text()))
 def width(s):return sum(metrics[ord(c)-32][1] for c in s)
 for k,v in obj.items():
  for s in v['lines']:
   assert len(s.replace('\\n','\n'))<128 and '%' not in s.replace('\\n%','')
   for line in s.split('\\n'):
    if width(line)>(272 if k.endswith('500') else 260):print(k,width(line),line)
 lines=''.join(obj['43/ev500']['lines'][:3]).split('\\n')
 print(lines,len(patch()),metrics[:4])
 if '--write' in sys.argv:
  (root/'ui').mkdir(exist_ok=True)
  preview(lines).save(root/'ui/preview.png')
  dest=root/'output/0.8.0/code.ips'
  if dest.exists():dest.unlink()
  dest.write_bytes(patch())


