from search import *
S={x['id']:x for x in load('corrected_shared_observations.json')}
A={};log=load('A_search.json')
for l in Path('A.txt').read_text().splitlines():
 s,r=l.split('|');ids,c,alt=s.split()
 for i in ids.split(','):
  i='O'+i if i.isdigit() else i
  assert i not in A
  h=H(c) if c!='-' else None
  A[i]={**S[i],'code':h,'label':HPO[h]['label'] if h else None,'reason':r}
  log[i]['reviewed']=[HPO[t] for t in ([h] if h else [])+[H(x) for x in alt.split(',')]]
  log[i]['decision']=r
assert A.keys()==S.keys()
save('hpo_only.json',[A[i] for i in S])
save('A_review.json',log)
