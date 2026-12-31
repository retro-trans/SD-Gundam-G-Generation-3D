"""Create the local Automatic output. Never upload this ZIP."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import shutil
root=Path('work/output/0.8.0')
dest=Path('work/source/GG3D-v0.8.0-overlay.zip')
with ZipFile(dest,'x') as z:
 for name in ('romfs/data.cpk','code.ips'):
  with (root/name).open('rb') as f,z.open(ZipInfo('0004000000071A00/'+name),'w') as g:
   shutil.copyfileobj(f,g,4194304)
 for notice in sorted(Path('tools/fusion12').rglob('*.txt')):
  z.writestr(ZipInfo('FusionPixel/'+notice.relative_to('tools/fusion12').as_posix()),notice.read_bytes().replace(b'\r\n',b'\n'))
print(dest)
