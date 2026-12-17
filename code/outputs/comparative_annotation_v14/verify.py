import openpyxl,json,collections
w=openpyxl.load_workbook('Comparative_Annotation_v14.xlsx',read_only=True)
for k,t in json.load(open('workbook_data.json')).items():
 v=list(w[k].iter_rows(min_row=4,min_col=2,max_col=1+len(t[0]),max_row=3+len(t),values_only=True))
 assert len(v)==len(t)
 for i,row in enumerate(v):
  for x,y in zip(row,t[i]):assert ('' if x is None else x)==y,(k,i,str(x)[:50],str(y)[:50])
 print(k,len(v)-1)
import csv,gzip
def load(name):return json.load(open(name+'.json'))
A=load('hpo_only');B=load('integrated_taxonomy');P=load('paired_comparison');S=load('shared_observations')
assert len(A)==len(B)==len(P)==len(S)==216
assert len({x['id'] for x in P})==216
h={k:v for k,v in json.load(gzip.open('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'))['terms'].items() if not v['obsolete']}
t={x['id'] for x in json.load(open('../hpo_extension_v11/Clinical_focus_v11.json'))['nodes'] if x['dimension']}
for a,b,p,s in zip(A,B,P,S):
 assert a['id']==b['id']==p['id']==s['id']
 assert a['evidence']==b['evidence']==p['evidence']==s['evidence']
 assert a['assertion']==b['assertion']==p['assertion']==s['assertion']
 assert not a['code'] or a['code'] in h
 assert not b['code'] or b['code'] in t
 assert all(k.startswith(s['article']) for k in s['source_ids'])
assert len(h)==19894 and len(t)==143
assert all(sum(x[k] for k in ('hpo_full','hpo_partial','hpo_uncoded'))==x['n']==sum(x[k] for k in ('taxonomy_full','taxonomy_partial','taxonomy_uncoded')) for x in load('summary'))
print('Paired evidence, assertions, vocabulary isolation and complete score counts verified')
