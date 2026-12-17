from source import *
import xml.etree.ElementTree as et
verify()
out=Path('..')
d=json.loads(next(out.glob('Schiz*json')).read_text())
s=d['Coverage_Statistics']
assert s==json.loads((out/'Validation_Report.json').read_text())['statistics']
for p in out.glob('*.csv'):
 assert list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))==[{k:str(v) if v!=None else '' for k,v in x.items()} for x in d[p.stem]],p
w=openpyxl.load_workbook(next(out.glob('Schiz*xlsx')),read_only=True,data_only=True)
book=json.load(open('data.json'))[0]
assert list(book)==w.sheetnames
for name,(_,widths,a1) in book.items():
 rows=list(w[name].iter_rows(min_row=5,min_col=2,values_only=True))
 assert len(rows)==len(a1),name
 for r,u in zip(rows,a1):
  for x,y in zip(r,u,strict=True):assert x==y or x in ('',None) and y in ('',None) or isinstance(y,float) and abs(x-y)<1e-10,(name,x,y)
for name,key in [('All 92 Clinical Mappings','Clinical_HPO_Crosswalk'),('Coverage Statistics','Coverage_Statistics'),('All Candidate Terms','HPO_Candidate_List'),('Mapping Review Log','Mapping_Review_Log'),('Semantic Gap Analysis','Semantic_Gap_Analysis'),('Organizational Alignment','Organizational_Alignment')]:
 assert book[name][2][1:]==[list(x.values()) for x in d[key]],name
figs=sorted(out.glob('*.svg'))
assert len(figs)==4
for i,p in enumerate(figs):
 a1=[x.text for x in et.parse(p).iter() if x.tag.endswith('text')]
 assert b'/Subtype /Image' not in p.with_suffix('.pdf').read_bytes()
 if not i:
  for c in ['Exact','Close','Broader','Narrower','Related','No adequate match','Unresolved']:
   j=a1.index(c);v=s[0][c];assert a1[j+1:j+3]==[str(v),f'{v/92:.1%}']
 if i in [1,2]:
  for x in (s[4:6] if i==1 else s[1:4]):
   j=a1.index(x['Group']);n=x['Denominator']
   for c in ['Exact','Exact + Close']:
    v=x[c];assert f'{v} / {n}' in a1[j:j+6] and f'{v/n:.1%}' in a1[j:j+6]
 if i==3:
  for x in d['Clinical_HPO_Crosswalk']:
   k=x['Clinical Concept ID']
   if k in 'N006 N052 N033 N047 N111 N068'.split():
    j=a1.index(k+'   /   '+x['Mapping Category']);assert (x['Selected HPO ID'] or x['Review lead'][:10]) in a1[j+2]
(out/'Release_Verification.json').write_text(json.dumps(dict(result='PASS',csv_vs_json=len(list(out.glob('*.csv'))),excel_sheets_checked=len(book),direct_excel_json_tables=6,svg_content_checks=4,pdf_no_raster_images=4,baseline_manifest='PASS',hpo_sha256=sha(hp),clinical_sha256=sha(base)),indent=2))
