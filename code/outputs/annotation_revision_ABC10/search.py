from first import *
from collections import defaultdict,Counter
from functools import lru_cache
import math,re,os
hp=Path(os.getenv('HPO_FILE',Path.home()/'Downloads/hp.obo'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def quoted(x):return re.match(r'"((?:[^"\\]|\\.)*)"',x)[1].replace(r'\"','"')
def code(h):return int(h[3:])
def H(n):return 'HP:%07d'%int(n)
def parse():
 raw=hp.read_text();t={}
 for stanza in re.split(r'(?m)^\[Term\]\s*$',raw)[1:]:
  z=defaultdict(list)
  for l in stanza.strip().splitlines():
   if l.startswith('['):break
   if ': ' in l:
    k,v=l.split(': ',1);z[k].append(v)
  def ids(k):return [v.split()[0] for v in z[k]]
  i=z['id'][0];assert i not in t
  syn={x:[] for x in ['EXACT','RELATED','BROAD','NARROW']}
  for s in z['synonym']:syn[re.search(r'" (EXACT|RELATED|BROAD|NARROW)\b',s)[1]].append(quoted(s))
  t[i]=dict(id=i,label=z['name'][0],definition=quoted(z['def'][0]) if z['def'] else None,definition_source=z['def'],synonyms=syn,alt_ids=ids('alt_id'),parents=ids('is_a'),children=[],xref=z['xref'],obsolete='true' in z['is_obsolete'],replaced_by=ids('replaced_by'),consider=ids('consider'))
 alias={alt:i for i,x in t.items() for alt in x['alt_ids']}
 for i,x in t.items():
  x['parents']=[alias.get(p,p) for p in x['parents']]
  for p in x['parents']:t[p]['children'].append(i)
 @lru_cache(None)
 def anc(i):return set(t[i]['parents']).union(*(anc(p) for p in t[i]['parents']))
 def resolve(i,seen=()):
  i=alias.get(i,i)
  if i in seen or i not in t:return []
  return [i] if not t[i]['obsolete'] else sorted({a for p in t[i]['replaced_by'] for a in resolve(p,seen+(i,))})
 for i,x in t.items():x['ancestors']=sorted(anc(i));x['resolved_active_ids']=resolve(i)
 return dict(version=re.search('data-version: (.+)',raw)[1],checksum=sha(hp),terms=t,alternative_ids=alias)
o=parse();HPO={h:x for h,x in o['terms'].items() if not x['obsolete']}
assert len(HPO)==19894 and o['version']=='hp/releases/2026-09-01' and o['checksum']=='93dace952fcb3ec4728818857f6ba76bc2d5312f4d83266519b8694b8e798f22'
def tok(s):return {re.sub('(ies|ing|ed|s)$','',w) for w in re.findall('[a-z]{3,}',s.lower()) if w not in 'the for and with her him they when did these not without prior'.split()}
def rankall(T):
 idx=defaultdict(list)
 for h,x in T.items():
  for j,s in enumerate([x['label'],' '.join(sum(x['synonyms'].values(),[])),x['definition'] or '',' '.join(T[u]['label'] for u in x['ancestors']+x['children'] if u in T)]):
   w=tok(s)
   for a in w:idx[a].append((h,[6,4,2,0.7][j]/(2+len(w))**.4))
 result={}
 for r in load('corrected_shared_observations.json'):
  q=r['finding']+' '+r['evidence'][0]['span']+' '+extra[r['id']]
  score=Counter()
  for a in sorted(tok(q)):
   for h,v in idx[a]:score[h]+=v*math.log(1+len(T)/len(idx[a]))
  result[r['id']]=dict(query=q,ranked=[(h,T[h]['label'],round(score[h],3)) for h in sorted(score,key=lambda h:(-score[h],h))[:20]])
 return result
extra={}
for l in Path('queries').read_text().splitlines():
 ids,q=l.split(' ',1)
 for i in ids.split(','):extra['O'+i if i.isdigit() else i]=q
if __name__=='__main__':
 results=rankall(HPO);save('A_search.json',results)
 for i,x in results.items():print(i,' '.join(str(code(h)) for h,n,s in x['ranked'][:4]))
