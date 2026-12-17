import csv,glob,math,collections
def rows(s):return list(csv.DictReader(open(glob.glob('../'+s)[0],encoding='utf-8-sig')))
nodes=rows('taxonomy_source*/Taxonomy_Nodes*csv')
rel={r['Concept_ID']:r['Relation'] for r in rows('taxonomy_alignment*/Full_61*csv')}
print(collections.Counter(rel.values()))
kids=collections.defaultdict(list)
for r in nodes:kids[r['is_a_parents']].append(r['Concept_ID'])
pos={};a=0
def visit(k,d):
 global a
 if kids[k]:
  for c in kids[k]:visit(c,d+1)
  t=(pos[kids[k][0]][0]+pos[kids[k][-1]][0])/2
  a+=.37
 else:t=a;a+=1
 pos[k]=(t,d)
visit('SCZTX:ROOT',0)
def xy(k):
 t,d=pos[k];t=t*math.tau/a-1.8
 return 264+[0,78,142,180,216][d]*math.cos(t),505+[0,78,142,180,216][d]*math.sin(t)
with open('tree.swiftpart','w') as f:
 for k in pos:
  for c in kids[k]:print('line(%f,%f,%f,%f,"A4AFB3",1.6)'%(*xy(k),*xy(c)),file=f)
 for k in pos:
  i=['Direct','Close','Broader','Narrower','Related','Insufficient evidence','Unresolved','struct'].index(rel.get(k,'struct'))
  print('dot(%f,%f,%s,pal[%d])'%(*xy(k),6 if i<7 else 6,i),file=f)
  if i==7:print('dot(%f,%f,3.9,white)'%xy(k),file=f)
 for k in ['0007','0019','0001','0120','0056','0156']:print(k,xy('SCZTX:'+k))
