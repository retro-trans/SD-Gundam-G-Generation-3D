from pathlib import Path
from pyctr.type.romfs import RomFSReader
from pyctr.fileio import SubsectionIO
from pyctr.type.exefs import decompress_code
import hashlib,sys,shutil
src,=Path('.').glob('*.3ds')
dest=Path('work/source')
with src.open('rb') as f:
 h=hashlib.sha256()
 for block in iter(lambda:f.read(4<<20),b''):h.update(block)
 print(src,h.hexdigest())
 if h.hexdigest()!='ab02381246969198c6f6bcc44b2d7d862f364eca803c4342d0cc81c4bd00a933':raise SystemExit('Wrong input')
 r=RomFSReader(SubsectionIO(f,0x4000+0xdf1*512,0x194218*512))
 if '--write' in sys.argv:dest.mkdir(parents=True,exist_ok=True)
 for name in r.get_info_from_path('/').contents:
  print(name,r.get_info_from_path(name).size)
  if '--write' in sys.argv:
   with r.open(name) as file,(dest/name).open('wb') as out:shutil.copyfileobj(file,out)
 f.seek(0x4e00)
 code=decompress_code(f.read(0x1adf94))
 print('code.bin',len(code))
 if '--write' in sys.argv:(dest/'code.bin').write_bytes(code)
