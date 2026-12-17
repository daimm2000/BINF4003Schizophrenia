from data import *
import numpy as np,onnxruntime as ort,sys
from tokenizers import Tokenizer
path=Path(sys.argv[1])
opt=ort.SessionOptions();opt.intra_op_num_threads=4
s=ort.InferenceSession(str(path/'model.onnx'),opt,providers=['CPUExecutionProvider'])
tok=Tokenizer.from_file(str(path/'tokenizer.json'));tok.enable_truncation(max_length=256)
def embed(texts):
 seq=tok.encode_batch(texts);z=np.zeros((len(seq),384),np.float32)
 ix=sorted(range(len(seq)),key=lambda i:len(seq[i].ids))
 for start in range(0,len(seq),48):
  ids=ix[start:start+48];l=max(len(seq[i].ids) for i in ids)
  x=np.array([seq[i].ids+[0]*(l-len(seq[i].ids)) for i in ids],dtype=np.int64)
  mask=(x!=0).astype(np.int64)
  y=s.run(None,{'input_ids':x,'attention_mask':mask,'token_type_ids':np.zeros_like(x)})[0]
  z[ids]=(y*mask[:,:,None]).sum(1)/mask.sum(1)[:,None]
  if start%2400==0:print(start,flush=True)
 return z/np.linalg.norm(z,axis=1,keepdims=True)
names=[x['label']+'. '+', '.join(x['synonyms'].get('EXACT',[])[:4]) for x in h.values()]
docs=[x['label']+'. '+(x['definition'] or name) for x,name in zip(h.values(),names)]
def vectors(f,txt):
 cache=path/(f+'.npy')
 if not cache.exists():np.save(cache,embed(txt))
 return np.load(cache)
a=vectors('labels',names);b=vectors('definitions',docs)
if Path('changes.py').exists():from changes import *
q=embed([n[i]['Preferred Clinical Term'] for i in m])
r=embed([n[i]['Preferred Clinical Term']+'. '+n[i]['Harmonized Definition'] for i in m])
u=q@a.T;v=r@b.T;score=.45*u+.55*v
keys=list(h)
with open('Semantic_candidates.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Local','Rank','HPO','Name','Similarity','Label cosine','Text cosine','Definition'])
 for i,c in enumerate(m):
  for rank,k in enumerate((-score[i]).argsort()[:30],1):
   t=h[keys[k]];w.writerow([c,rank,keys[k],t['label'],*[round(float(mat[i,k]),5) for mat in [score,u,v]],t['definition']])
