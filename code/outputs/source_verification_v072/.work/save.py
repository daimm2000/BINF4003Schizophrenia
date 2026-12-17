import openpyxl,glob,json,hashlib,subprocess,zipfile,collections,os
from lxml import etree as et
d,ledger,counts,notes=json.load(open('data.json'));f='../Schizophrenia_v072.xlsx';ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';rn='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def expr(s,addr,formula,blank=False):
 cell=s.find('.//'+ns+'c[@r="'+addr+'"]')
 cell.insert(0,et.Element(ns+'f'));cell[0].text=formula
 if blank:
  cell.set('t','str');et.SubElement(cell,ns+'v')
with zipfile.ZipFile('base.xlsx') as z,zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as o:
 files={}
 for j,(name,(_,widths,arr)) in enumerate(d.items(),1):
  path=f'xl/worksheets/sheet{j}.xml';s=et.fromstring(z.read(path))
  if j==1:
   for i in range(6,14):
    for a,b in [('D','G'),('E','H')]:expr(s,a+str(i),f"COUNTIF('All 277 Entry Reviews'!$\u007bb\u007d$6:$\u007bb\u007d$282,B{i})".replace('{b}',b))
    expr(s,'G'+str(i),f"COUNTIF('Source References'!$E$28:$E$432,B{i})")
    expr(s,'I'+str(i),f'G{i}-E{i}')
    for a,b in [('F','E'),('H','G')]:expr(s,a+str(i),f'IFERROR({b}{i}/\u0024{b}$14,"n.a.")'.replace(chr(92)+'u0024','$'))
   for a in 'DEFGHI':expr(s,a+'14',f'SUM({a}6:{a}13)')
  else:
   pane=s.find('.//'+ns+'pane');pane.set('xSplit','2');pane.set('activePane','bottomRight');pane.set('topLeftCell','C6')
  if j in [4,5,6,10,11]:
   for i in range(6,len(arr)+5):
    expr(s,f'M{i}',f"""INDEX('All 277 Entry Reviews'!$M$6:$M$282,MATCH(B{i},'All 277 Entry Reviews'!$B$6:$B$282,0))&"" """.strip(),True)
  files[path]=et.tostring(s)
 for item in z.namelist():o.writestr(item,files.get(item,z.read(item)))
p=glob.glob('/path/to/home/.codex/plugins/cache/openai-primary-runtime/spreadsheets/*/skills/spreadsheets/container_tools/')[0]
args=sum([['--print-output' if k=='Summary' else '--print-support',k] for k in d],[])
for tool,a in [('set_default_font',['--middle']+args),('check_style',['--middle']+args+sum([['--title',k+'!B2:'+chr(65+len(v[1])+(2 if k=='Source References' else 0))+'2','--gutter',k+'!A'] for k,v in d.items()],[])),('check_formulas',[]),('check_worksheet_order',[])]:
 if tool=='check_style':
  with zipfile.ZipFile(f) as z,zipfile.ZipFile('ordered.xlsx','w',zipfile.ZIP_DEFLATED) as o:
   files={}
   for j,ix,col in [(3,22,'X'),(12,3,'E')]:
    path=f'xl/worksheets/sheet{j}.xml';s=et.fromstring(z.read(path))
    relpath=f'xl/worksheets/_rels/sheet{j}.xml.rels';rels=et.fromstring(z.read(relpath));links=et.Element(ns+'hyperlinks',nsmap={'r':rn})
    s.find(ns+'pageMargins').addprevious(links)
    for i,row in enumerate(list(d.values())[j-1][2][1:],6):
     url=row[ix]
     if url.startswith('https:'):
      rid='source'+str(i);et.SubElement(links,ns+'hyperlink',ref=col+str(i)).set('{'+rn+'}id',rid)
      et.SubElement(rels,'{'+et.QName(rels).namespace+'}Relationship',Id=rid,Type=rn+'/hyperlink',Target=url,TargetMode='External')
    files[relpath]=et.tostring(rels);files[path]=et.tostring(s)
   for item in z.namelist():o.writestr(item,files.get(item,z.read(item)))
  os.replace('ordered.xlsx',f)
 r=subprocess.run(['python3',p+tool+'.py',f]+a,capture_output=True,text=True);print(tool,r.returncode,(r.stderr+r.stdout)[:360])
w=openpyxl.load_workbook(f,data_only=True);assert w.sheetnames==list(d)
def check(sh,rows,top):
 for i,row in enumerate(rows,top):
  for h,x in enumerate(row,2):
   y=sh.cell(i,h);assert y.data_type!='e' and (y.value or '')==(x or ''),(sh.title,i,h,y.value,x)
   if str(x).startswith('https:') and h in [24,5]:assert y.hyperlink.target==x
for k,(_,widths,a) in d.items():check(w[k],a,5)
check(w.worksheets[-1],ledger,27)
raw=openpyxl.load_workbook('../../source_extraction_v07/Schizophrenia_v07.xlsx',data_only=True)
pri=openpyxl.load_workbook('../../clinical_relevance_filtering_v071/Schizophrenia_v071.xlsx',data_only=True)
def rows(sh):return list(sh.iter_rows(min_row=6,min_col=2,values_only=True))
A={r[0]:r for r in rows(w.worksheets[1])};src=rows(w.worksheets[2]);orig={r[0]:r for sh in raw.worksheets[4:] for r in rows(sh)}
assert len(A)==277 and len(src)==len(set(x[1] for x in src))==455
for r in src:
 assert [r[i] for i in [1,2,12,8,14,13,15,21,0]]==list(orig[r[1]]),(r[1],orig[r[1]])
assert len(ledger)==406 and set(orig)==set(i for r in ledger[1:] for i in r[5].split(', '))
for a,b in zip(rows(pri.worksheets[1]),ledger[1:]):
 assert a[0]==b[0] and a[2]==b[2] and a[10]==b[5]
 if a[0] in A:assert A[a[0]][6]==b[3] and A[a[0]][2]==a[9]
 else:assert a[2]==b[3]
for j,ss in [(3,'ABCD'),(4,'E'),(5,'H')]:assert {r[0] for r in rows(w.worksheets[j])}=={c for c,r in A.items() if r[5] in ss}
assert {r[0] for r in rows(w.worksheets[6])}=={r[0] for r in ledger[1:] if r[9]=='Yes'}
assert {r[0] for r in rows(w.worksheets[9])}=={c for c,r in A.items() if r[5]!=r[6]}
assert {r[0] for r in rows(w.worksheets[10])}=={c for c,r in A.items() if r[6]=='E'}
for i,r in enumerate(rows(w.worksheets[0])[:8]):
 assert r[2]==sum(a[5]==r[0] for a in A.values()) and r[3]==sum(a[6]==r[0] for a in A.values()) and r[5]==sum(a[3]==r[0] for a in ledger[1:])
w=openpyxl.load_workbook(f);print([c.value for c in w['Summary'][6][3:9]])
print('All source IDs, evidence, review subsets and classifications verified.')
