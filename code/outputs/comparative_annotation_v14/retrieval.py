from data import *
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np
F=json.load(open('../hpo_extension_v11/Clinical_focus_v11.json'))
A={i:(x['label'],' '.join(sum(x['synonyms'].values(),[])),x['definition'] or '') for i,x in h.items()}
B={x['id']:(x['name'], ' '.join(sum(h[x['id']]['synonyms'].values(),[])) if x['id'] in h else n[x['id']]['Accepted Synonyms'], ' '.join(dict.fromkeys(y for y in (x['official_definition'],x['local_definition']) if y))) for x in F['nodes'] if x['dimension']}
shared=json.load(open('shared_observations.json'))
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
