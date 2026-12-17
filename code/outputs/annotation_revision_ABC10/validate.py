from pathlib import Path
import json,csv,openpyxl,hashlib
def read(n):return json.loads(Path(n+'.json').read_text())
def csvs(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
w=openpyxl.load_workbook('ABC10_Clinical_Revision.xlsx',read_only=True,data_only=True)
assert len(w.sheetnames)==15
for s,n in [('Before and after','before_after'),('Open questions','unresolved'),('Source','source_verification'),('Paired revision','paired_comparison'),('Adjudication','adjudication'),('Timeline','temporal_states'),('Evidence','mention_ledger'),('Crosswalk','observation_crosswalk'),('Counts','counts'),('Qualifier review','structured_qualifiers'),('Original controls','controls'),('Proposal decisions','proposal_decisions'),('Catalog permissions','alias_audit'),('Original judge evidence','paragraph_judge_audit')]:
 rr=list(w[s].iter_rows(min_row=6,min_col=2,values_only=True));cc=csvs(n)
 for r,t in zip(rr,cc,strict=True):
  assert [str(x) if x!=None else '' for x in r]==list(t.values()),(n,r[0])
a,b=[read(f) for f in ['hpo_only','hpo_plus_local']]
assert len(a)==len(b)==50
for i,x in enumerate(csvs('paired_comparison')):
 assert x['id']==a[i]['id']==b[i]['id'] and (a[i]['code'] or '')==x['HPO'] and (b[i]['code'] or '')==x['extended']
assert [w['Summary'][col+'9'].value for col in 'CDEF']==['69.77%','86.05%','48.00%','66.00%']
print('All 14 data tabs match CSV exports. Both arms and summary agree.')
