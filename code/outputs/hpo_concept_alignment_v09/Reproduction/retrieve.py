from source import *
import math
def norm(s):
 s=s.lower().replace('isation','ization').replace('ised','ized').replace('behaviour','behavior').replace('colour','color').replace('judgement','judgment').replace('non-verbal','nonverbal')
 return ' '.join(re.findall('[a-z0-9]+',s))
def singular(w):
 if w.endswith('ies'):return w[:-3]+'y'
 if len(w)>4 and w.endswith('s') and not w.endswith(('is','us','ss')):return w[:-1]
 return w
def words(s):
 return {re.sub('(ation|ment|ing|ness|ity|ive|ed|ly|al)$','',singular(w)) for w in norm(s).split() if len(w)>2 and w not in 'the and without this that other with from person than through also all either during when which their between upon are does can often across may while rather despite more some has have both'.split()}
def pl(s):return ' '.join(map(singular,norm(s).split()))
ind=defaultdict(list); lit=defaultdict(list);vocab={}
for h,x in A.items():
 names=[x['label']]+sum(x['synonyms'].values(),[])
 for m,s in enumerate(names):
  for kind,g in [('raw',str.casefold),('normalized',norm),('number',pl)]:lit[kind,g(s)].append((h,'label' if m==0 else 'synonym'))
 u=words(' '.join(names));v=words(x['definition'] or '');vocab[h]=(u,v)
 for w in sorted(u|v):ind[w].append(h)
def rank(q):
 score=Counter()
 for w in sorted(words(q)):
  for h in ind.get(w,[]):
   u,v=vocab[h];score[h]+=math.log((len(A)+1)/(1+len(ind[w])))**2*((2 if w in u else 0)+(1 if w in v else 0))/(8+len(u|v))**.43
 return [h for h,v in score.most_common(60)]
def terms(k):
 return list(dict.fromkeys([t['Verified term'] for t in a['review_tables']['Traceability'] if k in t['Nodes or hosts'] and t['Verified term']]))
queries={}
rescue=dict(l.strip().split("|") for l in open("rescue"))
for l in open('queries'):
 k,q=l.strip().split(' ',1);q=(q+' '+rescue.get(k,'')).strip();k='N'+k.zfill(3) if k.isdigit() else k
 x=nodes[k];p=x['Preferred Clinical Term'];s=x['Accepted Synonyms']
 names=[p]+[t.strip() for t in re.sub(r'\([^)]*\)','',s).split(',') if t.strip()!='—']+terms(k)
 exact=defaultdict(list)
 for n in names:
  for kind,g in [('raw',str.casefold),('normalized',norm),('number',pl)]:
   for h,part in lit.get((kind,g(n)),[]):exact[h].append(kind+' '+part+' ≤ '+n)
 r=rank(p+' '+s+' '+x['Harmonized Definition']+' '+x['Defining Characteristics'])
 r2=rank(q)
 seeds=list(dict.fromkeys(list(exact)+r[:12]+r2[:16]))
 nbr={}
 for h in seeds:
  t=A[h]
  for key in ['parents','children','ancestors']:
   for z in t[key]:
    if z in A:nbr.setdefault(z,key+' via '+h)
  for par in t['parents']:
   for z in T[par]['children']:
    if z in A and z!=h:nbr.setdefault(z,'sibling via '+par+' from '+h)
 queries[k]=dict(terms=names,expansion=q,lexical=exact,first=r,second=r2,neighborhood=nbr)
assert set(queries)==set(nodes)
json.dump(queries,open('../Retrieval_Trace.json','w'),ensure_ascii=False)
for k,q in queries.items():print(k,' '.join(str(code(h)) for h in dict.fromkeys([*q['lexical'],*q['first'][:3],*q['second'][:4]])))
