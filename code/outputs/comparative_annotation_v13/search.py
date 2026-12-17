from data import *
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np
A={i:(x['label'], ' '.join(sum(x['synonyms'].values(),[])),x['definition'] or '') for i,x in h.items()}
B={i:(x['Preferred Clinical Term'],x['Accepted Synonyms'],x['Harmonized Definition']) for i,x in n.items()}
assert len(A)==19894 and len(B)==92
shared=[]
for i,x in r.items():
 sources=list(dict.fromkeys((x['sources']+' | '+x['context']).split(' | ')))
 shared.append({**{k:x[k] for k in ('id','article','finding','assertion','units','evidence')},'source_ids':[s for s in sources if s], 'context':[p[s] for s in sources if s]})
json.dump(shared,open('shared.json','w'),ensure_ascii=False)
for arm,V in [('HPO',A),('Taxonomy',B)]:
 ids=list(V);out={}
 for typ in ['char_wb','word']:
  docs=[' '.join(x[:2 if typ=='char_wb' else 3]) for x in V.values()]
  v=TfidfVectorizer(analyzer=typ,ngram_range=(3,4) if typ=='char_wb' else (1,2),stop_words=None if typ=='char_wb' else 'english',dtype=np.float32)
  X=v.fit_transform(docs)
  for key in ['finding','evidence']:
   scores=linear_kernel(v.transform([x[key] for x in shared]),X)
   for x,a in zip(shared,scores):out.setdefault(x['id'],{})[typ+'_'+key]=[ids[j] for j in (-a).argsort()[:40] if a[j]>0]
 json.dump(out,open(arm+'_retrieval.json','w'))
 print(arm,len(V),len(out))
