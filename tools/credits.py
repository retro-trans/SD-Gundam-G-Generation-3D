"""Translate credits while deriving all personal name suffixes from the cartridge."""
from database import pointers,data
from pathlib import Path
import json,sys,unicodedata
root=Path('work')
dest=root/'translation/en/credits.en.json'
def norm(s):return unicodedata.normalize('NFKC',s).replace(' ','').replace('・','')
k='common/database/general/gg3d_chara.bin'
def inventory():
 en=json.load(open(root/'translation/en/database.en.json'))[k]['edits']
 lookup={}
 for i,l,p,s in pointers(data(k)):
  if s.strip() and len(norm(s))>=2:lookup[norm(s)]=en[i].split(' [')[0]
 lines=source()[0]
 headings="""19 SD Gundam G Generation 3D
29 Cast
52 Mobile Suit Gundam
90 Gundam - The 08th MS Team
118 Mobile Suit Gundam 0080
119 War in the Pocket
146 Mobile Suit Gundam 0083
147 Stardust Memory
179 Mobile Suit Zeta Gundam
221 Mobile Suit Gundam ZZ
253 Gundam - Char's Counterattack
284 Mobile Suit Gundam UC
315 Mobile Suit Gundam F91
342 Crossbone Gundam
366 Mobile Suit Victory Gundam
408 Mobile Fighter G Gundam
433 Mobile Suit Gundam Wing
464 After War Gundam X
490 Turn A Gundam
525 Mobile Suit Gundam SEED
564 Gundam SEED Destiny
602 Mobile Suit Gundam SEED C.E. 73
603 Stargazer
626 Mobile Suit Gundam 00
644 Mobile Suit Gundam 00 - Season 2
687 Gunpla Builders Beginning G
712 Mobile Suit Gundam AGE
741 SD Gundam G Generation
742 Original Characters
779 Sound Production
781 Cruise
791 Seion Studio
800 Tohokushinsha
819 Development
821 Tom Create
839 (P SOFTHOUSE)
841 (P SOFTHOUSE)
846 Visual Design
858 Character Art
890 Music Production
892 TWO FIVE
894 Sound Producer
919 Character Illustration
921 Sunrise
923 Gundam AGE Production Team
973 With Assistance From
995 Special Thanks
1028 Namco Bandai Games
1029 Production Team
1046 Digital Hearts
1057 Assistant Producer
1065 Executive Producer"""
 roles="""54 Amuro Ray
55 Bright Noa
58 Hayato Kobayashi
185 Bright Noa
188 Amuro Ray
200 Haman Karn
228 Haman Karn
229 Mashymre Cello
230 Chara Soon
255 Amuro Ray
256 Bright Noa
384 Fuala Griffon
442 Lucrezia Noin
499 Corin Nander
500 Bruno
501 Jacop
527 Kira Yamato
528 Athrun Zala
529 Lacus Clyne
531 Natarle Badgiruel
537 Yzak Joule
539 Andrew Waltfeld
570 Yzak Joule
572 Kira Yamato
573 Athrun Zala
574 Lacus Clyne
575 Andrew Waltfeld
650 Saji Crossroad
652 Lasse Aeon
653 Anew Returner
656 Sergei Smirnov
657 Soma Peries
658 Kati Mannequin
660 Louise Halevy
661 Ribbons Almark
666 Ali al-Saachez
783 Sound Director
785 Recording Engineer
788 Production
790 Recording Studio
802 Sound Director
804 Recording Engineer
806 Production
808 Recording Studio
823 Producer
825 Director
827 Assistant Director
829 Game Design
832 Programming
843 Maps and Sprites
850 Battle Animation
856 Battle Backgrounds
862 CG Movie
867 Modeling
871 AR Modeling
874 Special Thanks
897 Sound Director
899 Music
904 Sound Effects
925 Animation Director
927 Key Animation
936 Color and Checks
938 Finishing
958 Production
961 Production Desk
963 Producer
975 Sotsu
979 Sunrise
997 Manga
999 Novels
1001 Animation
1031 Promotion
1036 Sales
1044 Quality Assurance
1048 Special Thanks
1060 Producer"""
 def table(t):return {int(i):s for i,s in (l.split(' ',1) for l in t.splitlines())}
 fixed=table(headings);manual=table(roles)
 out={}
 for i,s in enumerate(lines):
  if not s.strip() or s.startswith('@'):continue
  if i in fixed:out[i]=[fixed[i],0];continue
  if 'ライブラリー' in s:out[i]=['(archive recording)',0];continue
  if i>=765:
   if i in manual:out[i]=[manual[i],12]
   else:assert s.startswith('　'*11),(i,s)
   continue
  if i in (370,540,576):continue
  if i in manual:name=manual[i]
  else:
   match=max((t for t in lookup if norm(s).startswith(t)),key=len)
   name=lookup[match]
  sep=s.find('　',len(s)-len(s.lstrip()))
  if i==439:sep=s.find('　',sep+1)
  if i in (369,539,575):sep=len(s)-1
  if i not in (369,539,575):assert s[sep+1:].strip(),(i,s)
  out[i]=[name,sep+1]
 return out
def source():
 b=(root/'source/code.bin').read_bytes()
 assert b.index(0,0x2e8c64)==0x2edd68
 return b[0x2e8c64:0x2edd68].decode('cp932').split('\n'),b
if __name__=='__main__':
 out=inventory()
 print(len(out))
 for i,(n,j) in out.items():
  if j and j!=12:print(i,n,source()[0][i][j:].strip())
 if '--write' in sys.argv:dest.write_text(json.dumps(out,indent=1))

def patches():
 ls,b=source()
 translations={int(i):r for i,r in json.loads(dest.read_text()).items()}
 assert translations==inventory()
 pos=0x2e8c64
 out=[]
 for i,s in enumerate(ls):
  orig=s.encode('cp932')
  if i in translations:
   assert s.strip() and '@' not in s
   n,j=translations[i]
   assert n.isascii() and '@' not in n
   suffix=s[j:].strip().encode('cp932') if j else b''
   if suffix:line=n.encode().rjust(22)+b'  '+suffix
   else:line=n.encode().center(len(orig))
   line=line.ljust(len(orig))
   assert len(line)==len(orig),(i,line)
   assert line.decode('cp932').strip().startswith(n)
   out.append((pos,line))
  pos+=len(orig)+1
 assert pos-1==0x2edd68
 tail=0x2edd6c
 t=b[tail:b.index(0,tail)].split(b'\n')
 for j,n in enumerate(['Produced by','Namco Bandai Games']):
  out.append((tail,n.encode().center(len(t[j]))))
  tail+=len(t[j])+1
 return out
