import openpyxl,json,re,glob,collections,os
from pathlib import Path
p=Path('../../source_extraction_v07/.work')
def load(f):
 w=openpyxl.load_workbook(f,data_only=True)
 return {s.title:[list(r[1:]) for r in s.iter_rows(min_row=6,values_only=True)] for s in w}
old=load('../../source_extraction_v07/Schizophrenia_v07.xlsx')
new=load('../../clinical_relevance_filtering_v071/Schizophrenia_v071.xlsx')
I={int(r[0][1:]):r for r in new['All 405 Filtering Decisions']}
S={r[1]:r for r in new['Source Evidence']}
O={r[0]:r for k in list(old)[4:] for r in old[k]}
assert all(O[i][1]==r[2] and O[i][-1]==r[0] for i,r in S.items())
J={j for j,r in I.items() if r[2] not in 'FG'}
K=J|{j for j,r in I.items() if r[7]=='Yes'}
R={j:[S[i] for i in I[j][10].split(', ')] for j in sorted(K)}
T={f.stem:{int(l.split()[0]):l.strip().partition(' ')[2] for l in open(f) if l.strip()} for f in p.glob('*.txt')}
for k,i in [('AS10',2336066),('AS20',3616518),('AS60',10473315)]:T[k]={1:re.sub('<.*?>',' ',json.load(open(p/(str(i)+'.json')))['resultList']['result'][0]['abstractText'])}
if __name__=='__main__':
 print(len(J),len(K),sum(len(R[j]) for j in J),collections.Counter(r[18] for a in R.values() for r in a))
 for j,rs in R.items():
  for r in rs:
   k=r[18];loc=r[14];t=r[2];pages=re.findall(r'(?:PDF |p\. )(\d+)',loc)
   if k in ['AS21','AS50']:continue
   if not any(t.lower() in s.lower() for n,s in T[k].items() if not pages or str(n) in pages):print(j,r[1],t,loc)
 for j in K:
  if I[j][2]=='E':print(j,I[j][9])
