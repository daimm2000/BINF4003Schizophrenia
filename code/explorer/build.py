import json,csv,math
from pathlib import Path
def read(f):return list(csv.DictReader(open('../../'+f+'.csv',encoding='utf-8-sig')))
nodes={i['id']:i for i in read('taxonomy/taxonomy_nodes')}
edges=read('taxonomy/taxonomy_relations')
layout={}
for i in read('analysis/layout'):layout.setdefault(i['id'],i)
pos={};leaf=[]
def walk(k,d):
 a=[walk(i,d+1) for i in layout if layout[i]['parent']==k]
 if a:b=(min(a)+max(a))/2;r=[0,104,190,255,312][d]
 else:leaf.append(k);b=len(leaf);r=360
 pos[k]=b,r
 return b
walk('O00',0)
assert len(pos)==155 and len(edges)==331
for k,(b,r) in pos.items():
 a=(b-pos['N045'][0])*math.tau/len(leaf)-math.pi/2
 nodes[k].update(x=round(r*math.cos(a),2),y=round(r*math.sin(a),2),angle=a*180/math.pi,kind=layout[k]['kind'])
for i in read('taxonomy/hpo_alignment'):nodes[i['canonical']]['match']=i
Path('../../docs/index.html').write_text(Path('template').read_text().replace('DATAHERE',json.dumps([nodes,edges],ensure_ascii=False).replace('</','<\\/')))
