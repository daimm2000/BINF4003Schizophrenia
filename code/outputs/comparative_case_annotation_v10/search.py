import json,gzip,hashlib,re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
b=open('/path/to/home/Downloads/hp.obo','rb').read()
assert hashlib.sha256(b).hexdigest()=='93dace952fcb3ec4728818857f6ba76bc2d5312f4d83266519b8694b8e798f22'
h={i:x for i,x in json.load(gzip.open('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'))['terms'].items() if not x['obsolete']}
assert len(h)==19894
names=[x['label']+' '+' '.join(sum(x['synonyms'].values(),[])) for x in h.values()]
rows=json.load(open('shared_observations.json'));q={x['key']:x['finding'] for x in rows}
out={}
for typ,docs in [('char_wb',names),('word',[n+' '+(x['definition'] or '') for n,x in zip(names,h.values())])]:
 v=TfidfVectorizer(analyzer=typ,ngram_range=(3,4) if typ=='char_wb' else (1,2),stop_words=None if typ=='char_wb' else 'english')
 X=v.fit_transform(docs);scores=linear_kernel(v.transform(q.values()),X);ids=list(h)
 for k,a in zip(q,scores):out.setdefault(k,{})[typ]=[ids[i] for i in (-a).argsort()[:80] if a[i]>0]
json.dump(out,open('search_log.json','w'))
for k in q:print(k,' / '.join(h[i]['label'] for i in out[k]['char_wb'][:2]))
