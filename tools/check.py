from game import *
from database import pointers
from cpk import h,table
from collections import Counter
from batch import width
folder=root/'output/0.8.0'
src=json.loads((root/'source/scripts.json').read_text('utf8'))
db=json.loads((root/'source/tables.json').read_text('utf8'))
report={'version':'0.8.0','scripts':{},'tables':{},'maps':{},'code':{},'textures':{}}
actual={}
block_report=json.loads(Path('docs/blocks.json').read_text())
report['blocks']=block_report
with (folder/'romfs/data.cpk').open('rb') as g:
 g.seek(2048);toc=list(table(g.read(h['TocSize']),16))
 def extract(k):
  a=toc[files[k]['ID']]
  assert a['DirName']+'/'+a['FileName']==k
  g.seek(a['FileOffset']+2048);b=unpack(g.read(a['FileSize']))
  assert len(b)==a['ExtractSize']
  return b
 for f in sorted((root/'translation/en').glob('*.en.json')):
  entries=json.loads(f.read_text())
  if f.name=='code.en.json':
   from font import patch,converted
   ips=(folder/'code.ips').read_bytes();p=5
   assert ips==patch()
   assert extract('framework/font/font16a.bcfnt')==converted()
   code=bytearray((root/'source/code.bin').read_bytes())
   while ips[p:p+3]!=b'EOF':
    i=int.from_bytes(ips[p:p+3],'big');n=int.from_bytes(ips[p+3:p+5],'big')
    assert 0<n<=len(code)-i
    code[i:i+n]=ips[p+5:p+5+n];p+=5+n
   for key,s in entries.items():
    i=int(key,16);assert code[i:code.index(0,i)].decode()==s
    # AR and QR captions retain the native 16-pixel cell advance.
    if 0x309cfc <= i <= 0x30a084:
     assert len(s.rstrip('\n')) <= 24,(key,s)
    if 0x834d8 <= i <= 0x8b394:
     assert len(s) <= 19,(key,s)
   from credits import patches
   for pos,line in patches():assert code[pos:pos+len(line)]==line
   assert [i for i,v in enumerate(code[0x2e8c64:0x2edd68]) if v==10]==[i for i,v in enumerate((root/'source/code.bin').read_bytes()[0x2e8c64:0x2edd68]) if v==10]
   report['code']=entries
   continue
  if f.name=='credits.en.json':
   report['credits']=entries
   continue
  for name,v in entries.items():
   if 'blocks' in v:
    from blocks import parse
    readback=list(parse(extract(name)))
    orig=list(parse(data(name)))
    assert len(orig)==len(readback)
    for i,(r,o) in enumerate(zip(readback,orig)):
     assert r['jp']==v['blocks'].get(str(i),o['jp']) and r['attr']==o['attr']
    block_report[name]['inserted']=list(map(int,v['blocks']))
    block_report[name]['pending']=[i for i in range(len(orig)) if str(i) not in v['blocks'] and orig[i]['jp'].strip()]
   elif 'edits' in v:
    readback={i:s for i,_,_,s in pointers(extract(name))}
    assert readback=={**db[name]['rows'],**v['edits']}
    actual[name]=v['edits']
   else:
    k='suzuki/mapscript/'+name+'.bin'
    lines=[s for _,_,s in records(extract(k))]
    assert lines==v['lines']
    for i,s in enumerate(lines):
     key=name+'/'+str(i)
     if key in ('53/ev000/1','53/ev000/5','53/ev019/3'):
      # The final stage appends dialogue across portrait changes.
      assert (s+lines[i+1]).count('\\n')<=2,key
     wrapped=s.split('\\n')
     assert (wrapped[-1]=='')==src[key]['jp'].endswith('\\n'),key
     # A source-authored final line feed has no ink on the next row.
     trailing=wrapped[-1]=='' and src[key]['jp'].endswith('\\n')
     assert s.isascii() and len(wrapped)-int(trailing)<=3 and len('\n'.join(wrapped))<128,key
     assert max(map(width,wrapped))<=(272 if name.endswith('ev500') else 256),key
     assert s.count('%')==src[key]['jp'].count('%') and '%' not in s.replace('\\n%',''),key
     report['scripts'][key]=dict(sha=src[key]['sha'],text=s,status='spacing' if s=='\\n\\n' else 'inserted')
 for k,v in db.items():
  if k not in actual:assert extract(k)==data(k)
  report['tables'][k]=dict(total=len(v['rows']),inserted=list(actual.get(k,{})),pending=sorted(v['rows'].keys()-actual.get(k,{}).keys()))
  for i in report['tables'][k]['pending']:
   text=v['rows'][i]
   if k.endswith('/sort/gg3d_prof_chara.bin') and i.endswith('.1'):reason='original performer credit'
   elif not text.strip():reason='blank'
   elif text in ('dammy','d','\u30ca\u30b7','\u30b5\u30d6\u4e0d\u8981'):reason='unused sentinel'
   elif text.startswith(('\u2460','\u25a1')):reason='layout sample'
   else:raise ValueError((k,i))
   report['tables'][k].setdefault('retained',{})[i]=reason
 for k,v in block_report.items():
  for i in v['pending']:
   assert 'navi_operator' in k and '01' in list(parse(data(k)))[i]['jp'],(k,i)
   v.setdefault('retained',{})[i]='operator 01 only'
 for key,v in src.items():
  stats=report['maps'].setdefault(key[:2],dict(total=0,inserted=0))
  stats['total']+=1
  if key in report['scripts']:stats['inserted']+=1
  else:report['scripts'][key]=dict(sha=v['sha'],status='pending')
 report['textures']=json.loads((root/'ui_labels.json').read_text())
 import labels
 for name in report['textures']:
  assert extract(labels.path(name))==labels.make(name),name
 floor=json.loads(Path('docs/minimum_coverage.json').read_text())
 assert len(report['scripts'])>=floor['scripts']
 assert all(v['status']!='pending' for v in report['scripts'].values())
 assert len(report['code'])>=floor['code']
 for section in ['tables','blocks','textures']:
  for name,n in floor[section].items():
   v=report[section][name]
   assert len(v if section=='textures' else v.get('inserted',[]))>=n,name
print(Counter(x['status'] for x in report['scripts'].values()),len(report['code']),sum(map(len,report['textures'].values())))
for k,v in report['tables'].items():print(k,v['total'],len(v['inserted']))
if '--find' in sys.argv:
 q=sys.argv[sys.argv.index('--find')+1].lower()
 for key,v in src.items():
  s=report['scripts'][key].get('text','')
  if q in (key+v['jp']+s).lower():print(key,hex(v['offset']),v['jp'],s)
 for k,v in db.items():
  for i,s in v['rows'].items():
   t=actual.get(k,{}).get(i,'')
   if q in (s+t).lower():print(k,i,s,t)
if '--write' in sys.argv:Path('docs/coverage.json').write_text(json.dumps(report,indent=1))
