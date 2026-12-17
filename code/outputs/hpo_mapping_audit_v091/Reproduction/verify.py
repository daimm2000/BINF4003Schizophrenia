from scan import *
import xml.etree.ElementTree as ET
out=Path('..')
d=json.loads((out/'Schizophrenia_HPO_Alignment_v091.json').read_text())
wb=openpyxl.load_workbook(out/'Schizophrenia_HPO_Alignment_v091.xlsx',read_only=True,data_only=True)
assert wb.sheetnames==list(d['sheet index'].values())
for file,title in d['sheet index'].items():
 data=d[file]
 assert list(csv.DictReader((out/(file+'.csv')).open(encoding='utf-8-sig',newline='')))==[{k:str(y) if y!=None else '' for k,y in x.items()} for x in data],file
 r=list(wb[title].iter_rows(min_row=5,min_col=2,values_only=True))
 assert list(r[0])==list(data[0]) and len(r)==len(data)+1,title
 for a1,b1 in zip(r[1:],data):
  for x,y in zip(a1,b1.values(),strict=True):
   assert x==y or (x in ('',None) and y in ('',None)) or isinstance(y,float) and abs(x-y)<1e-7,(file,x,y)
m=d['Reviewed_Mappings']
assert all(row['Clinical Definition']==nodes[row['Clinical Concept ID']]['Harmonized Definition'] for row in m)
assert all(x['Label']==A[x['Candidate']]['label'] and x['Definition']==A[x['Candidate']]['definition'] for x in d['Candidate_Comparisons'])
assert not any(x['Human Reviewer Decision'] for x in m)
assert all(k in clin for k in (x['Clinical Concept ID'] for x in m))
assert len(set(x['Clinical Concept ID'] for x in m))==92
links=defaultdict(set)
for x in a['edges']:
 if x['Relationship Type']=='is_a' and x['Semantic Review Decision']=='Accepted':links[x['Subject ID']].add(x['Object ID'])
def walk(k):return set().union(*(walk(j)|{j} for j in links.get(k,[])))
assert {(k,j) for k in nodes for j in walk(k)}=={(l['Child'],l['Ancestor']) for l in d['Edge_Ledger']}
svgs=sorted(out.glob('*.svg'));assert len(svgs)==5
for i,p in enumerate(svgs):
 texts=[x.text for x in ET.parse(p).iter() if x.tag.endswith('text')]
 assert b'/Subtype /Image' not in p.with_suffix('.pdf').read_bytes()
 if i==0:
  for x in d['Summary'][:7]:
   for s in ['v0.9','v0.9.1']:
    v1=x[s];assert f'{v1}  ({v1/92:.1%})' in texts
 if i==1:
  assert [int(t) for t in texts if t.isdigit()]==[v for r1 in d['Transition_Matrix'][:7] for v in list(r1.values())[4:]]
 if i==2:
  for x in d['Sensitivity_Counts'][:4]:
   for k in ['Exact','Exact + Close']:
    v1=x[k];assert f'{v1} ({v1/92:.1%})' in texts
 if i==3:
  for u in [8765,5200328,12154,5200227]:
   assert H(u) in texts and any(x['Target'].startswith(H(u)) for x in d['Many_to_One'])
 if i==4:
  for x in d['Structural_Comparison_Readiness']:
   if x['Endpoints']=='All' and x['Relationships']!='All pairs':
    n=x['N'];v1=x['New Comparable'];assert f'{v1} / {n}   ({v1/n:.1%})' in texts
assert all(x['Result']=='PASS' for x in d['Validation_Checks'])
res=dict(status='PASS',HPO=sha(hp),baseline=sha(base),alignment=sha(v/'Schizophrenia_HPO_Alignment_v09.json'),workbook_to_csv_to_json=len(wb.sheetnames),checks=len(d['Validation_Checks']),figure_pairs=len(svgs),independent_closure_count=len(d['Edge_Ledger']),clinical_ids=len(m),source_manifests='verified')
print(res);(out/'Release_Verification.json').write_text(json.dumps(res,indent=2))
