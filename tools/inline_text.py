"""Approved aligned string pools interleaved with ARM code in the verified executable."""
import json,sys,re,hashlib
from pathlib import Path
b=Path('work/source/code.bin').read_bytes()
assert hashlib.sha256(b).hexdigest()=='0f3d9d08808692ea61c97600f636cd801a0fe99abdab02547469f53816687faf'
entries="""834d8 Capturing...
845f0 Start capture
8460c Keep the card
8462c in view.
84648 Capture failed.
84668 Scan an AR Card
84688 to get one MS.
89068 Scan QR Code
896cc Scan QR Code
89b24 List full.
89e94  already owned.
89edc  already listed.
8a0cc  already listed.
8a4cc This QR Code
8a4e8 is not supported.
8add4 Scan QR Code
8b34c Scanning...
8b370 Fit the QR Code
8b394 inside the box.
8ddac File not found.
8e8b0 Units
8e8bc Ship
8e8c4 Characters
8e8d4 Other
94a1c Formatting...
109e88 Asteroid Field
109eb4 Spc
10a29c Sea
10a2ac Air
10a2c8 Spc
10a668 Land
11218c Give up this battle?
1654f4 Apply these upgrades?
165510 Change operators?
165530 Disband this group?
165550 Keep the selected unit.
165570 Keep all units.
165590 Give up the bonus unit?
1655b0 Keep the selected option part.
1655d8 Keep all option parts.
165864 No room on the list!
165888 Give up the bonus option part?
1658bc Develop?
1658cc Level too low to develop.
1658e8 Apply this training?
165904 Discard training and go back?
165924 Go to the unit list?
165944 Go to the option parts list?
165ca0 Reset to defaults?
165cc8 Not enough Capital.
165ce8 Requires Colony Lv 8 or higher!
165d0c Requires Colony Lv 16 or higher!
165d30 AR units cannot develop!
165d50 Already scouted.
1c79fc Dogosse Giar
1c7a34 Adrastea
1c7a6c Minerva
1c824c Unit upgrade points gained!
1c826c Ace Points gained!
1c8288 Unit list expanded!
1c82a8 Character list expanded!
1c82cc More groups available!
25e400 Initialized.
2a92ec No effect against this attack.
2ba810 Loading...
2bb270 Setting up...
2bcdac Loading...
2bdddc Setting up...
2bddf4 Stage %02d
2bde24 My Colony
2bf094 Are you sure?
2bf0a8 Return to title screen."""
edits=dict(l.split(' ',1) for l in entries.splitlines())
def verified(p,s):
 k=f'{p:x}'
 return p%4==0 and k in edits and edits[k]==s
def check():
 for k,s in edits.items():
  i=int(k,16);j=b.index(0,i);orig=b[i:j].decode('cp932')
  assert re.search('[ぁ-ヿ一-龥]',orig) and i%4==0,(k,orig)
  assert len(s)<=j-i and s.isascii(),(k,j-i,s)
  assert re.findall('%[0-9]*[a-z]',orig)==re.findall('%[0-9]*[a-z]',s)
if __name__=='__main__':
 check()
 p=Path('work/translation/en/code.en.json')
 d={**json.loads(p.read_text()),**edits}
 print(len(edits),len(d))
 if '--write' in sys.argv:p.write_text(json.dumps(d,indent=1))
