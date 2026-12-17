import csv
from pathlib import Path
from collections import defaultdict
p=Path(__file__).parent
groups=defaultdict(dict)
for r in csv.DictReader((p/'paired_C.csv').open(encoding='utf-8-sig')):
 groups[r['model'],r['same_codes']][r['paragraph'],r['criterion']]=(int(r['HPO']),int(r['Extended']))
with (p/'sensitivity.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['model','group','criterion','n','mean'])
 for m in ['gpt','claude']:
  a=groups[m,'False']
  ids=sorted({k for k,c in a})
  assert len(ids)==16 and len(a)==64
  print(m,len(set(k.split(':')[0] for k in ids)),len(groups[m,'True']))
  for i,weights in enumerate([[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1],[3,3,2,2],[1]*4]):
   v=[[sum(x*a[k,'C'+str(j+1)][b] for j,x in enumerate(weights)) for b in range(2)] for k in ids]
   h,t=[sum(u)/16/sum(weights) for u in zip(*v)]
   print(i,h,t,t-h,sum(y>x for x,y in v),sum(y==x for x,y in v))
   if i<4:
    for g,z in zip(['HPO','Extended'],[h,t]):w.writerow([m,g,'C'+str(i+1),16,z])
for b in range(2):
 for i in range(1,5):
  x,y=[[groups[m,'False'][k,'C'+str(i)][b] for k in ids] for m in ['gpt','claude']]
  print(b,i,sum(u==v for u,v in zip(x,y))/16,round(1-16*sum(abs(u-v) for u,v in zip(x,y))/sum(abs(u-v) for u in x for v in y),3))
