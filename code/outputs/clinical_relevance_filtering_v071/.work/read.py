import openpyxl,glob,json,hashlib
f='../../source_extraction_v07/Schizophrenia_v07.xlsx'
w=openpyxl.load_workbook(f)
d={s.title:[list(x[1:]) for x in s.iter_rows(min_row=6,values_only=True)] for s in w}
a={r[0]:r for r in d['Access']}
e={r[0]:r for k in a for r in d[k]}
assert len(e)==612
for c,t,o,n,ids,*_ in d['Inventory']:
 rr=[e[i] for i in ids.split(', ')]
 assert len(rr)==n and all(r[-1]==c for r in rr)
 print(c[1:],o,' '.join(i[0] for i in rr))
json.dump(d,open('input.json','w'));print(hashlib.sha256(open(f,'rb').read()).hexdigest())
