import openpyxl,json,collections
w=openpyxl.load_workbook('HPO_Extension_v11.xlsx',read_only=True)
for k,t in json.load(open('workbook_data.json')).items():
 v=list(w[k].iter_rows(min_row=4,min_col=2,max_col=1+len(t[0]),max_row=3+len(t),values_only=True))
 assert len(v)==len(t)
 for i,row in enumerate(v):
  for x,y in zip(row,t[i]):assert ('' if x is None else x)==y,(k,i,str(x)[:50],str(y)[:50])
 print(k,len(v)-1)
import gzip
j=json.load(gzip.open('Full_HPO_extension_v11.json.gz'))
a=json.load(gzip.open('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'))['terms']
assert j['hpo_active']=={k:x for k,x in a.items() if not x['obsolete']}
html=open('Hierarchy_v11.html').read()
assert all('>'+x['id']+'<' in html for x in j['nodes'] if x['dimension'])
assert len(set((x['subject'],x['relation'],x['object']) for x in j['edges']))==331
print('Verified native data, visible clinical IDs and unique links')
