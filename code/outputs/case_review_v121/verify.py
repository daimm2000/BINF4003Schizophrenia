import openpyxl,json,collections
w=openpyxl.load_workbook('Cases_v121.xlsx',read_only=True)
for k,t in json.load(open('workbook_data.json')).items():
 v=list(w[k].iter_rows(min_row=4,min_col=2,max_col=1+len(t[0]),max_row=3+len(t),values_only=True))
 assert len(v)==len(t)
 for i,row in enumerate(v):
  for x,y in zip(row,t[i]):assert ('' if x is None else x)==y,(k,i,str(x)[:50],str(y)[:50])
 print(k,len(v)-1)
z=json.load(open('Cases_v121.json'));print(collections.Counter(o['screen'] for o in z['evidence']))
