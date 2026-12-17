from pathlib import Path
import csv,json,openpyxl,hashlib,re
B=Path('../../taxonomy_construction_v08')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((B/'Schizophrenia_Taxonomy_v08.json').read_text())
for k,n in zip(['nodes','edges','attributes','indicator_conditions','rejected_relationships','deferred_relationships'],['Taxonomy_Nodes','Taxonomy_Edges','Taxonomy_Attributes','Indicator_Conditions','Rejected_Relationships','Deferred_Relationships']):
 with open(B/(n+'.csv'),encoding='utf-8-sig',newline='') as h:assert list(csv.DictReader(h))==[{s:str(v) if v!=None else '' for s,v in r.items()} for r in old[k]]
assert old['validation']==json.loads((B/'Structural_Validation.json').read_text())
report=(B/'Methodology_and_Results_v08.md').read_text()
assert 'N121' in report
w=openpyxl.load_workbook(B/'Schizophrenia_Taxonomy_v08.xlsx',read_only=True,data_only=True)
for s,k in [('All Taxonomy Nodes','nodes'),('Accepted Relationships','edges'),('Indicator Conditions','indicator_conditions')]:
 assert [list(r) for r in w[s].iter_rows(min_row=6,min_col=2,values_only=True)]==[list(r.values()) for r in old[k]]
if __name__=='__main__':
 for x in old['nodes']:
  if x['Node ID'].startswith('O') or x['Node ID'] in ['N010','N028','N044','N092','N068','N054','N104','N015','N121','N059','N124','N060','N064']:print(x['Node ID'],x['Harmonized Definition'],x['Clinical Boundary Notes'])
 print(old['indicator_conditions'][0]);print(old['edges'][0].keys())
