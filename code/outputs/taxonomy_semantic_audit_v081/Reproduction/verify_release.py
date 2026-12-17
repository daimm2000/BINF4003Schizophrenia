from pathlib import Path
import xml.etree.ElementTree as et
import csv,openpyxl,json,re,hashlib
from tests import execute
p=Path('..');bn='Schizophrenia_Taxonomy_v081'
d=json.loads((p/(bn+'.json')).read_text())
assert execute(p/(bn+'.json'))==d['competency_tests']
for fn,k in [('Inheritance_Rules','inheritance_rules'),('Structural_Validation','validation'),('Competency_Test_Results','competency_tests')]:
 assert json.loads((p/(fn+'.json')).read_text())==d[k]
for fn,k in [('Taxonomy_Nodes','nodes'),('Taxonomy_Edges','edges'),('Taxonomy_Attributes','attributes'),('Indicator_Conditions','indicator_conditions'),('Membership_Rules','membership_rules'),('Rejected_Relationships','rejected_relationships'),('Deferred_Relationships','deferred_relationships'),('Change_Log','change_log')]:
 with open(p/(fn+'.csv'),encoding='utf-8-sig',newline='') as f:
  assert list(csv.DictReader(f))==[{h:str(v) if v!=None else '' for h,v in x.items()} for x in d[k]],fn
w=openpyxl.load_workbook(p/(bn+'.xlsx'),read_only=True,data_only=True)
for s,k in [('All Taxonomy Nodes','nodes'),('Accepted Relationships','edges'),('Rejected Relationships','rejected_relationships'),('Deferred Relationships','deferred_relationships'),('Changes from v0.8','change_log'),('Competency Questions','competency_tests'),('Clinical Interpretation Rules','indicator_conditions'),('Membership Review','membership_rules'),('Attributes and Metadata','attributes')]:
 assert [list(x) for x in w[s].iter_rows(min_row=6,min_col=2,values_only=True)]==[list(x.values()) for x in d[k]],s
g={t:{(e['Subject ID'],e['Object ID']) for e in d['edges'] if e['Relationship Type']==t} for t in d['relations']}
def entries(fn):
 svg=et.parse(p/(fn+'.svg'));elems=[x for x in svg.iter() if x.tag.endswith('text')]
 assert b'/Subtype /Image' not in (p/(fn+'.pdf')).read_bytes()
 names={x['Node ID']:x['Preferred Clinical Term'] for x in d['nodes']}
 for i,x in enumerate(elems):
  if x.text in names:
   assert elems[i+1].text==names[x.text]
   yield float(x.get('x')),float(x.get('y')),x.text
assert {k for x,y,k in entries('01_Overview')}=={a for a,b in g['is_a'] if b=='O00'}|{'O00','C002','C003','N058','N120'}
edges=[];stack={}
for x,y,k in entries('02_Hierarchy'):
 level=round(((x-40)%530)/22)
 if level:edges.append((k,stack[level-1]))
 stack[level]=k
assert len(edges)==111 and edges.count(('N108','N120'))==2
assert len(set(edges))==110 and set(edges)==g['is_a']
m=[];links=[];rows={}
for x,y,k in entries('03_Relationships'):
 if x<1055:
  if k.startswith('C'):group=k
  else:m.append((k,group))
 elif x<1400:rows[y]=k
 else:links.append((rows[y],k))
assert set(m)==g['member_of'] and set(links)==g['has_indicator'] and len(links)==28 and len(m)==92
B=Path('../../taxonomy_construction_v08')
for l in (B/'SHA256SUMS.txt').read_text().splitlines():
 h,n=l.split('  ',1)
 assert h==hashlib.sha256((B/n).read_bytes()).hexdigest(),n
result={'version':'0.8.1','result':'PASS','version_0.8_manifest':'unchanged','competency_rerun':len(execute(p/(bn+'.json'))),'csv_tables':8,'supplementary_json_tables':3,'worksheets':len(w.sheetnames),'direct_excel_json_comparisons':9,'svg_relationships_recovered':{'is_a':len(set(edges)),'member_of':len(m),'has_indicator':len(links)},'pdf_figures_without_raster_images':3}
(p/'Release_Verification.json').write_text(json.dumps(result,indent=2))
print(result)
