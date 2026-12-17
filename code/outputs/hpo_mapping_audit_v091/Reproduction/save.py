import openpyxl,zipfile,json,csv,glob,subprocess,os,re
from openpyxl.utils import get_column_letter as letter
from lxml import etree as et
d=json.load(open('data.json'))[0];f='../Schizophrenia_HPO_Alignment_v091.xlsx';ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';rn='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
def expr(s,addr,formula):
 cell=s.find('.//'+ns+'c[@r="'+addr+'"]')
 cell.insert(0,et.Element(ns+'f'));cell[0].text=formula
with zipfile.ZipFile('base.xlsx') as z,zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as o:
 files={}
 for j,(name,(_,widths,arr)) in enumerate(d.items(),1):
  path=f'xl/worksheets/sheet{j}.xml';s=et.fromstring(z.read(path))
  pane=s.find('.//'+ns+'pane')
  if pane is not None:pane.set('xSplit','2');pane.set('activePane','bottomRight');pane.set('topLeftCell','C6')
  if j==1:
   for i in range(6,13):
    for col,src in [('C','D'),('D','E')]:expr(s,col+str(i),f"COUNTIF('All 92 Reviewed Mappings'!${src}$6:${src}$97,B{i})")
   for col in 'CD':expr(s,col+'13',f'SUM({col}6:{col}7)')
   for i in range(6,21):
    for col,src in [('E','C'),('F','D')]:expr(s,col+str(i),f'ROUND({src}{i}/92*100,4)')
    expr(s,'G'+str(i),f'ROUND((D{i}-C{i})/92*100,4)')
  urls=[(letter(h)+str(i),val) for i,row in enumerate(arr,5) for h,val in enumerate(row,2) if str(val).startswith('https://') and ' ' not in val]
  if urls:
   relpath=f'xl/worksheets/_rels/sheet{j}.xml.rels';rels=et.fromstring(z.read(relpath));links=et.Element(ns+'hyperlinks',nsmap={'r':rn})
   s.find(ns+'pageMargins').addprevious(links)
   for addr,url in urls:
    rid='url'+addr;et.SubElement(links,ns+'hyperlink',ref=addr).set('{'+rn+'}id',rid)
    et.SubElement(rels,'{'+et.QName(rels).namespace+'}Relationship',Id=rid,Type=rn+'/hyperlink',Target=url,TargetMode='External')
   files[relpath]=et.tostring(rels)
  files[path]=et.tostring(s)
 for item in z.namelist():o.writestr(item,files.get(item,z.read(item)))
p=glob.glob('/path/to/home/.codex/plugins/cache/openai-primary-runtime/spreadsheets/*/skills/spreadsheets/container_tools/')
if p:p=p[0]
args=sum([['--print-output' if k=='Summary' else '--print-support',k] for k in d],[])
for tool,a in [('set_default_font',['--middle']+args),('check_style',['--middle']+args+sum([['--title',k+'!B2:'+letter(1+len(v[1]))+'2','--gutter',k+'!A'] for k,v in d.items()],[])),('check_formulas',[]),('check_worksheet_order',[])]:
 if not p:break
 r=subprocess.run(['python3',p+tool+'.py',f]+a,capture_output=True,text=True);print(tool,r.returncode,(r.stderr+r.stdout)[:470])
w=openpyxl.load_workbook(f,data_only=True);assert w.sheetnames==list(d)
for k,(_,widths,a) in d.items():
 for i,row in enumerate(a,5):
  for h,x in enumerate(row,2):
   y=w[k].cell(i,h)
   assert y.data_type!='e' and (y.value==x or y.value in (None,'') and x in (None,'') or isinstance(x,float) and abs(x-y.value)<.00001),(k,i,h,y.value,x)
   if str(x).startswith('https:') and ' ' not in x:assert y.hyperlink.target==x
print('All Excel cells verified',len(w.sheetnames))
