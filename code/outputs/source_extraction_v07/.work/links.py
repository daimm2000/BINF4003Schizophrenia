import zipfile,glob,openpyxl,json,os
from lxml import etree as e
f=glob.glob('../*.xlsx')[0];a=json.load(open('data.json'))['Access'][2][1:]
p='xl/worksheets/sheet3.xml';q='xl/worksheets/_rels/sheet3.xml.rels'
with zipfile.ZipFile(f) as src,zipfile.ZipFile('temp.xlsx','w',zipfile.ZIP_DEFLATED) as out:
 s=e.fromstring(src.read(p));rels=e.fromstring(src.read(q));ns=e.QName(s).namespace;r='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
 h=e.Element('{%s}hyperlinks'%ns,nsmap={'r':r});s.find('{%s}pageMargins'%ns).addprevious(h)
 for i,row in enumerate(a,6):
  if not row[-1].startswith('https:'):continue
  rid='web'+str(i)
  e.SubElement(h,'{%s}hyperlink'%ns,ref='G'+str(i)).set('{%s}id'%r,rid)
  e.SubElement(rels,'{%s}Relationship'%e.QName(rels).namespace,Id=rid,Type=r+'/hyperlink',Target=row[-1],TargetMode='External')
 for name in src.namelist():out.writestr(name,e.tostring(s if name==p else rels) if name in [p,q] else src.read(name))
w=openpyxl.load_workbook('temp.xlsx');assert all(w['Access']['G'+str(i)].hyperlink.target==row[-1] for i,row in enumerate(a,6) if i>6)
os.replace('temp.xlsx',f)
