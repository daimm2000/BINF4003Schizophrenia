import json,csv,hashlib,collections,os,xml.etree.ElementTree as et,re,sys
from pathlib import Path
p=Path('..')
a=json.loads((p/'Schizophrenia_Taxonomy_v08.json').read_text())
for k,n in [('nodes','Taxonomy_Nodes'),('edges','Taxonomy_Edges'),('attributes','Taxonomy_Attributes'),('indicator_conditions','Indicator_Conditions'),('rejected_relationships','Rejected_Relationships'),('deferred_relationships','Deferred_Relationships')]:
 with open(p/(n+'.csv'),encoding='utf-8-sig',newline='') as f:
  assert list(csv.DictReader(f))==[{h:str(v) if v!=None else '' for h,v in x.items()} for x in a[k]],k
assert json.loads((p/'Structural_Validation.json').read_text())==a['validation']
nodes={x['Node ID'] for x in a['nodes']};cl=nodes-set(a['validation']['groupings'])
pars={k:set() for k in cl}
for x in a['edges']:
 assert x['Semantic Review Decision']=='Accepted'
 if x['Relationship Type']=='is_a':pars[x['Subject ID']].add(x['Object ID'])
depth={};anc={}
while len(depth)<len(pars):
 todo=[k for k in pars if k not in depth and pars[k]<=depth.keys()]
 assert todo
 for k in todo:
  anc[k]=set(pars[k]).union(*(anc[j] for j in pars[k]))
  assert not any(pars[k]&anc[j] for j in pars[k])
  assert k=='O00' or 'O00' in anc[k]
  depth[k]=max([depth[j]+1 for j in pars[k]]+[0])
assert depth==a['validation']['depths']
print('Independent topological verification and six CSV comparisons passed.')
if '--figures' in sys.argv:
 for n,expected in [('01_Overview',set(k for k in cl if 'O00' in pars[k])|{'O00','C002','C003','N058','N120'}),('02_Hierarchy',cl),('03_Relationships',{k for k in nodes if k[0]!='O'})]:
  svg=et.parse(p/(n+'.svg'));ids={x.text for x in svg.iter() if x.tag.endswith('text') and re.fullmatch('[NCO][0-9]+',x.text or '')}
  assert ids==expected,(n,ids^expected)
  assert b'/Subtype /Image' not in (p/(n+'.pdf')).read_bytes()
 print('SVG coverage and vector PDF checks passed.')
