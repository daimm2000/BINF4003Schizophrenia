"""Run python3 audit.py TAXONOMY_DIRECTORY ABC20_DIRECTORY with the two frozen data directories."""
import csv,sys
from pathlib import Path
from collections import Counter
from functools import lru_cache
from graphlib import TopologicalSorter
def rows(folder,file):
    with (Path(folder)/file).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
t,j=sys.argv[1:]
nodes=rows(t,'taxonomy_nodes.csv')
ids={n['id'] for n in nodes}
assert len(ids)==len(nodes)==157
edges=rows(t,'taxonomy_relations.csv')
assert len(set((e['subject'],e['relation'],e['object']) for e in edges))==len(edges)==331
assert all({e['subject'],e['object']}<=ids for e in edges)
print(Counter(e['relation'] for e in edges))
print(Counter((n['dimension'],n['role']) for n in nodes))
for rel in [('is_a',),('is_a','browse_under')]:
    links=[(e['subject'],e['object']) for e in edges if e['relation'] in rel]
    children,parents=map(set,zip(*links))
    graph={k:[b for a,b in links if a==k] for k in children|parents}
    order=list(TopologicalSorter(graph).static_order())
    @lru_cache(None)
    def depth(k):
        return 1+max((depth(p) for p in graph[k]),default=0)
    print(rel,len(graph),'nodes',len(children-parents),'leaves',parents-children,'parentless',max(map(depth,graph)),'levels',Counter(depth(k) for k in graph))
for m in ['gpt','claude']:
    a=[r for r in rows(j,'paired_C.csv') if r['same_codes']=='False' and r['model']==m and r['criterion']=='C4']
    assert len(a)==len({r['paragraph'] for r in a})==16
    print(m,'C4 HPO and extended means',*[sum(float(r[k]) for r in a)/16 for k in ['HPO','Extended']])
    d=[float(r['Extended'])-float(r['HPO']) for r in a]
    print(len(d),'pairs, higher/tied/lower',sum(x>0 for x in d),d.count(0),sum(x<0 for x in d))
    controls=[r for r in rows(j,'paired_C.csv') if r['same_codes']=='True' and r['model']==m]
    print('Same-code differences',sum(r['Extended']!=r['HPO'] for r in controls),'of',len(controls))
layout=rows(j,'layout.csv')
assert {(r['id'],r['type'],r['parent']) for r in layout if r['id']!='O00'}=={(e['subject'],e['relation'],e['object']) for e in edges if e['relation'] in rel}
assert all(int(r['level'])==depth(r['id']) for r in layout)
for m in ['gpt','claude']:
    a=[r for r in rows(j,'paired_C.csv') if r['same_codes']=='False' and r['model']==m]
    assert len(a)==len({(r['paragraph'],r['criterion']) for r in a})==64
    for arm in ['HPO','Extended']:
        means=[sum(float(r[arm]) for r in a if r['criterion']==k)/16 for k in ['C1','C2','C3','C4']]
        print(m,arm,means,'weighted',round(sum(v*w for v,w in zip(means,[.3,.3,.2,.2])),3))
coverage=rows(j,'coverage.csv')
assert len(coverage)==len({r['id'] for r in coverage})==152
print('Full (F), partial (P), uncoded (U)')
print(Counter((r['HPO'],r['Extended']) for r in coverage))
