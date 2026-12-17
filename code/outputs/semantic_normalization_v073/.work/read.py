import openpyxl,json,collections,glob
def read(f):
 w=openpyxl.load_workbook('../../'+f,data_only=True)
 return {s.title:[list(x[1:]) for x in s.iter_rows(min_row=6,values_only=True)] for s in w}
a=read('source_verification_v072/Schizophrenia_v072.xlsx')
b=read('clinical_relevance_filtering_v071/Schizophrenia_v071.xlsx')
c=read('source_extraction_v07/Schizophrenia_v07.xlsx')
r={x[0]:x for x in a['All 277 Entry Reviews'] if x[6] in 'ABCD'}
s={x[1]:x for x in a['Original Source Verification'] if x[0] in r}
e=[x for x in a['Definition Evidence'] if x[0] in r]
o={x[0]:x for k in list(c)[4:] for x in c[k]}
p={x[1]:x for x in b['Source Evidence']}
for i,v in s.items():assert o[i][1]==p[i][2]==v[2] and o[i][-1]==p[i][0]==v[0]
direct={x[0] for x in e if x[7]=='Direct'}
print(len(r),len(s),len(e),len(direct))
for i,v in r.items():print(i[1:],v[6], '+' if i in direct else '-',v[3])
json.dump([a,b,c],open('inputs.json','w'))
