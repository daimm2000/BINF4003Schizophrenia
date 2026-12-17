import openpyxl,glob,json,hashlib,subprocess,zipfile,collections
from lxml import etree as et
d,conf=json.load(open('data.json'));f='../Schizophrenia_v071.xlsx';ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';rn='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def expr(s,addr,formula,blank=False):
 cell=s.find('.//'+ns+'c[@r="'+addr+'"]')
 et.SubElement(cell,ns+'f').text=formula
 cell.insert(0,cell[-1])
 if blank:
  cell.set('t','str');et.SubElement(cell,ns+'v')
with zipfile.ZipFile('base.xlsx') as z,zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as o:
 files={}
 for j,(name,(_,widths,arr)) in enumerate(d.items(),1):
  path=f'xl/worksheets/sheet{j}.xml';s=et.fromstring(z.read(path))
  if j==1:
   for i in range(6,14):
    expr(s,'E'+str(i),f"COUNTIF('All 405 Filtering Decisions'!$D$6:$D$410,B{i})")
    expr(s,'G'+str(i),f"COUNTIF('Source Evidence'!$E$6:$E$617,B{i})")
    for a,b in [('F','E'),('H','G')]:expr(s,a+str(i),f'IFERROR({b}{i}/${b}$14,"n.a.")')
   for a in 'EFGH':expr(s,a+'14',f'SUM({a}6:{a}13)')
  else:
   pane=s.find('.//'+ns+'pane');pane.set('xSplit','3' if j==11 else '2');pane.set('activePane','bottomRight');pane.set('topLeftCell','D6' if j==11 else 'C6')
  if 3<=j<=10:
   for i in range(6,len(arr)+5):
    expr(s,f'H{i}',f"""INDEX('All 405 Filtering Decisions'!$H$6:$H$410,MATCH(B{i},'All 405 Filtering Decisions'!$B$6:$B$410,0))&"" """.strip(),True)
  if j==11:
   relpath='xl/worksheets/_rels/sheet11.xml.rels';rels=et.fromstring(z.read(relpath));links=et.Element(ns+'hyperlinks',nsmap={'r':rn})
   s.find(ns+'tableParts').addprevious(links)
   for i,row in enumerate(arr[1:],6):
    url=row[19]
    if url.startswith('https:'):
     rid='source'+str(i);et.SubElement(links,ns+'hyperlink',ref='U'+str(i)).set('{'+rn+'}id',rid)
     et.SubElement(rels,'{'+et.QName(rels).namespace+'}Relationship',Id=rid,Type=rn+'/hyperlink',Target=url,TargetMode='External')
   files[relpath]=et.tostring(rels)
  files[path]=et.tostring(s)
 for p in z.namelist():o.writestr(p,files.get(p,z.read(p)))
p=glob.glob('/path/to/home/.codex/plugins/cache/openai-primary-runtime/spreadsheets/*/skills/spreadsheets/container_tools/')[0]
args=sum([['--print-output',k] for k in d],[])
for s,a in [('set_default_font',['--middle']+args),('check_style',['--middle']+args+sum([['--title',k+'!B2:'+chr(65+len(v[1]))+'2','--gutter',k+'!A'] for k,v in d.items()],[])),('check_formulas',[]),('check_worksheet_order',[])]:
 if s=='check_style':
  import os
  with zipfile.ZipFile(f) as z,zipfile.ZipFile('ordered.xlsx','w',zipfile.ZIP_DEFLATED) as o:
   for item in z.namelist():
    buf=z.read(item)
    if item=='xl/worksheets/sheet11.xml':
     sh=et.fromstring(buf);sh.find(ns+'pageMargins').addprevious(sh.find(ns+'hyperlinks'));buf=et.tostring(sh)
    o.writestr(item,buf)
  os.replace('ordered.xlsx',f)
 r=subprocess.run(['python3',p+s+'.py',f]+a,capture_output=True,text=True);print(s,r.returncode,(r.stderr+r.stdout)[:390])
w=openpyxl.load_workbook(f,data_only=True);assert w.sheetnames==list(d)
for k,(_,widths,a) in d.items():
 sh=w[k]
 for i,row in enumerate(a,5):
  for h,x in enumerate(row,2):
   y=sh.cell(i,h);assert y.data_type!='e' and (y.value or '')==(x or ''),(k,i,h,y.value,x)
  if k=='Source Evidence' and row[19].startswith('https'):assert sh.cell(i,21).hyperlink.target==row[19]
print('Verified source values, categories and links')
raw=json.load(open('input.json'));original={r[0]:r for n in list(raw)[4:] for r in raw[n]}
main=w.worksheets[1];src=w.worksheets[-1];assert len(main.data_validations.dataValidation)==1
A={r[0]:r for r in main.iter_rows(min_row=6,min_col=2,values_only=True)}
S={r[1]:r for r in src.iter_rows(min_row=6,min_col=2,values_only=True)}
assert len(A)==405 and len(S)==612
for i,r in S.items():
 assert [r[j] for j in (1,2,14,12,11,10,15,16,0)]==original[i]
 assert r[5]==A[r[0]][2] and r[3] in 'ABCDEFGH'
for c,t,o,n,ids,*_ in raw['Inventory']:
 assert (o,t,ids)==tuple(A[c][i] for i in (1,9,10))
 assert all(S[i][0]==c for i in ids.split(', '))
assert collections.Counter(x[0] for sh in w.worksheets[2:10] for x in sh.iter_rows(min_row=6,min_col=2,values_only=True))==collections.Counter(A.keys())
assert {r[0] for r in conf}=={c for c in A if len({r[3] for r in S.values() if r[0]==c})>1}
for i,cat in enumerate('ABCDEFGH',6):
 for rec,col,idx in [(A,5,2),(S,7,3)]:
  count=sum(x[idx]==cat for x in rec.values());assert count==w.worksheets[0].cell(i,col).value and abs(count/len(rec)-w.worksheets[0].cell(i,col+1).value)<1e-9
assert hashlib.sha256(open('../../source_extraction_v07/Schizophrenia_v07.xlsx','rb').read()).hexdigest()=='6a551c69b7aaa7acf64be94cd26b91d4d7937f91ff7b551f09bc910fb6773e5f'
w=openpyxl.load_workbook(f);print(w.worksheets[2]['H6'].value,w.worksheets[0]['F6'].value)
print('Checked 405 decisions and 612 original rows. Input hash unchanged.')
