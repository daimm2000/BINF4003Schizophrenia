from base import *
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np
ids=list(h);local=list(n)
a=np.zeros((len(ids),len(n)))
for typ,w in [('char_wb',.48),('word',.52)]:
 v=TfidfVectorizer(analyzer=typ,ngram_range=(3,4) if typ=='char_wb' else (1,2),stop_words=None if typ=='char_wb' else 'english')
 doc=[x['label']+' '+' '.join(sum(x['synonyms'].values(),[]))+(' '+(x['definition'] or '') if typ=='word' else '') for x in h.values()]
 query=[x['Preferred Clinical Term']+' '+x['Accepted Synonyms']+(' '+x['Harmonized Definition'] if typ=='word' else '') for x in n.values()]
 X=v.fit_transform(doc+query);a+=w*linear_kernel(X[:len(ids)],X[len(ids):])
top={ids[i] for j in range(len(local)) for i in (-a[:,j]).argsort()[:10]}
json.dump({k:[k in top,[(local[i],round(row[i],5)) for i in (-row).argsort()[:5] if row[i]>0]] for k,row in zip(ids,a)},open('reverse.json','w'))
