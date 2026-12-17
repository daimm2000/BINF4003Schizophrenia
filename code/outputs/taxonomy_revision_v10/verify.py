import json,openpyxl,collections
from pathlib import Path
from graph_tests import execute
p='Schizophrenia_Taxonomy_v10'
j=json.load(open(p+'.json'));assert all(t['Result']=='PASS' for t in execute(p+'.json'))
w=openpyxl.load_workbook(p+'.xlsx',read_only=True)
for name,a in json.load(open('workbook_data.json')).items():
 v=list(w[name].values)[3:];assert len(v)==len(a)
 for row,values in zip(v,a):
  assert [x or '' for x in row[1:]]==[x or '' for x in values],name
assert len(list(w['Indicators'].values))==32
assert len(list(w['Inactive indicators'].values))==15
assert len(j['edges'])==229 and len(j['nodes'])==106
assert all(x['Edge ID']!='R0086' for x in j['edges'])
assert len(j['hpo_alignment'])==92 and sum(bool(x['Exact reuse']) for x in j['hpo_alignment'])==8
print('PASS',len(w.sheetnames),'sheets,',len(execute(p+'.json')),'graph checks')
