from arm_a import *
import csv
loc=load('../taxonomy_semantic_audit_v081/Schizophrenia_Taxonomy_v081.json')
audit={r['Clinical Concept ID']:r for r in csv.DictReader(open('../hpo_mapping_audit_v091/Reviewed_Mappings.csv',encoding='utf-8-sig'))}
L={x['Node ID']:x for x in loc['nodes'] if x['Node ID'] in audit};assert len(L)==92
local=rankall({i:dict(label=x['Preferred Clinical Term'],definition=x['Harmonized Definition'],synonyms={'accepted':[x['Accepted Synonyms']]},ancestors=[],children=[]) for i,x in L.items()})
B={}
for l in Path('B.txt').read_text().splitlines():
 s,r=l.split('|');ids,c,alt=s.split()
 for i in ids.split(','):
  i='O'+i if i.isdigit() else i
  h=A[i]['code'] if c=='=' else None if c=='-' else 'N'+c
  B[i]={**S[i],'code':h,'label':L[h]['Preferred Clinical Term'] if h in L else A[i]['label'] if h else None,'reason':r}
  local[i]['reviewed']=['N'+u for u in alt.split(',')]+([h] if h in L else [])
for i in S:
 if i not in B:B[i]={**A[i],'reason':A[i]['reason']+' No additional supported distinction from the local inventory.'}
 ls=sorted(set(local[i].get('reviewed',[])+[y[0] for y in local[i]['ranked'][:3]]))
 local[i]['details']={u:{'definition':L[u]['Harmonized Definition'],'boundary':L[u]['Clinical Boundary Notes'],'caution':audit[u]['Evidence Limitations']} for u in ls}
 log[i]['local_search']=local[i];log[i]['B_reason']=B[i]['reason']
save('hpo_plus_local.json',[B[i] for i in S]);save('candidate_log.json',log)
