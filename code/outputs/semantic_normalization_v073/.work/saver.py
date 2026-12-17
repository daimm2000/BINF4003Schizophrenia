import openpyxl,glob,json,hashlib,subprocess,zipfile,collections,os,csv
from lxml import etree as et
d,categories,ledger,notes=json.load(open('data.json'));f='../Schizophrenia_v073.xlsx';ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';rn='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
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
    expr(s,'C'+str(i),f"COUNTIF('All 186 Entry Decisions'!$E$6:$E$191,B{i})")
    expr(s,'D'+str(i),f'IFERROR(C{i}/$C$14,"n.a.")')
   for a in 'CDE':expr(s,a+'14',f'SUM({a}6:{a}13)')
   for i in range(18,22):
    expr(s,'C'+str(i),f"COUNTIF('All 186 Entry Decisions'!$D$6:$D$191,B{i})")
    expr(s,'D'+str(i),f"COUNTIF('Normalized Concept Inventory'!$D$6:$D$131,B{i})")
    expr(s,'E'+str(i),f'D{i}-C{i}')
  else:
   pane=s.find('.//'+ns+'pane');pane.set('xSplit','2');pane.set('activePane','bottomRight');pane.set('topLeftCell','C6')
  if j in [4,5,6]:
   for i in range(6,len(arr)+5):
    expr(s,f'L{i}',f"""INDEX('Normalized Concept Inventory'!$L$6:$L$131,MATCH(B{i},'Normalized Concept Inventory'!$B$6:$B$131,0))&"" """.strip(),True)
  files[path]=et.tostring(s)
 for item in z.namelist():o.writestr(item,files.get(item,z.read(item)))
p=glob.glob('/path/to/home/.codex/plugins/cache/openai-primary-runtime/spreadsheets/*/skills/spreadsheets/container_tools/')[0]
args=sum([['--print-output' if k=='Summary' else '--print-support',k] for k in d],[])
for tool,a in [('set_default_font',['--middle']+args),('check_style',['--middle']+args+sum([['--title',k+'!B2:'+chr(65+len(v[1]))+'2','--gutter',k+'!A'] for k,v in d.items()],[])),('check_formulas',[]),('check_worksheet_order',[])]:
 if tool=='check_style':
  with zipfile.ZipFile(f) as z,zipfile.ZipFile('ordered.xlsx','w',zipfile.ZIP_DEFLATED) as o:
   files={}
   for j,ix,col in [(14,15,'Q')]:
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
def check(sh,arr,first):
 for i,row in enumerate(arr,first):
  for h,x in enumerate(row,2):
   y=sh.cell(i,h);assert y.data_type!='e' and (y.value or '')==(x or ''),(sh.title,i,h,y.value,x)
   if str(x).startswith('https:'):assert y.hyperlink.target==x
for k,(_,widths,a) in d.items():check(w[k],a,5)
check(w['Summary'],ledger,36);check(w['Summary'],categories,17)
ex=json.load(open('../Schizophrenia_v073.json'))
with zipfile.ZipFile('../Schizophrenia_v073_CSV.zip') as z:
 for path in z.namelist():
  k=path[3:-4].replace('_',' ');a=list(csv.DictReader(open('../csv/'+path,encoding='utf-8-sig',newline='')))
  assert len(a)==len(ex[k]) and z.read(path)==open('../csv/'+path,'rb').read()
  for x,y in zip(a,ex[k]):assert x=={key:str(v) if v is not None else '' for key,v in y.items()}
print('Verified',len(w.sheetnames),'sheets and',len(ex),'export tables')
A={r[0]:r for r in d['All 186 Entry Decisions'][2][1:]}
T=d['Source Traceability'][2][1:]
N={r[0]:r for r in d['Normalized Concept Inventory'][2][1:]}
assert len(A)==186 and len(N)==126 and len(set(r[1] for r in T))==341
assert set(N)==set(t for x in A.values() for t in x[4].split(', ') if t!='—')
assert set(A)==set(r[0] for r in T)
assert all(set(r[4].split(', '))=={c for c,x in A.items() if i in x[4]} for i,r in N.items())
assert collections.Counter(r[0] for k in list(d)[3:6] for r in d[k][2][1:])==collections.Counter(N.keys())
assert all(set(x[4].split(', '))=={t for y in T if y[0]==i for t in y[3].split(', ')} for i,x in A.items())
assert len(set(x[0] for x in ledger[1:]))==405 and len(set(i for x in ledger[1:] for i in x[-1].split('\n')[-1].split(', ')))==612
assert len(set(t for r in A.values() if r[3]=='SPLIT' for t in r[4].split(', '))-{r[4] for r in A.values() if r[3].startswith('RETAIN')})==7
print('Mappings, counts and coverage verified')
