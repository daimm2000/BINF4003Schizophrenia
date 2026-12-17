from source import *
v=Path('../../hpo_concept_alignment_v09')
verify()
assert sha(hp)==o['checksum']=='93dace952fcb3ec4728818857f6ba76bc2d5312f4d83266519b8694b8e798f22' and o['version']=='hp/releases/2026-09-01' and parse()==o
for l in (v/'SHA256SUMS.txt').read_text().splitlines():
 s,f=l.split('  ',1);assert sha(v/f)==s
old=json.loads((v/'Schizophrenia_HPO_Alignment_v09.json').read_text())
for p in v.glob('*.csv'):
 assert list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))==[{k:str(y) if y!=None else '' for k,y in x.items()} for x in old[p.stem]]
w=openpyxl.load_workbook(v/'Schizophrenia_HPO_Alignment_v09.xlsx',data_only=True,read_only=True)
for n,k in [('All 92 Clinical Mappings','Clinical_HPO_Crosswalk'),('All Candidate Terms','HPO_Candidate_List'),('Mapping Review Log','Mapping_Review_Log'),('Semantic Gap Analysis','Semantic_Gap_Analysis'),('Search Log','Search_Log')]:
 assert [list(r) for r in w[n].iter_rows(min_row=6,min_col=2,values_only=True)]==[[None if u=="" else u for u in x.values()] for x in old[k]],n
trace=json.loads((v/'Retrieval_Trace.json').read_text())
method=(v/'Methodology_and_Results_v09.md').read_text()
prior={x.get('Clinical Concept ID',x.get('ID')):x for k in ('Clinical_HPO_Crosswalk','Organizational_Alignment') for x in old[k]}
pairs={(x['Concept ID'],x['HPO ID']):x for x in old['HPO_Candidate_List']}
def nearby(h):
 t=A[h];return {k:sorted(set(t[k])&A.keys()) for k in ('parents','ancestors','children')}|{'siblings':sorted({c for p in t['parents'] for c in T[p]['children'] if c in A and c!=h})}
if __name__=='__main__':
 import math
 def tokens(s):
  return [re.sub('(ations?|ness|ing|ly|ed|es|s)$','',i) for i in re.findall('[a-z]{3,}',s.lower()) if i not in 'with the for that are from when has and this person without their may but not than'.split()]
 def grams(s):
  return {w[i:i+4] for w in tokens(s) for i in range(len(w)-3)}
 def rank(index,fn):
  idx=defaultdict(list)
  for h,s in index.items():
   for t,n in Counter(fn(s)).items():idx[t].append((h,n))
  def query(q):
   score=Counter()
   for t in sorted(set(fn(q))):
    for h,n in idx[t]:score[h]+=math.log((1+len(A))/(1+len(idx[t])))*n/(n+.5+len(index[h])/600)
   return sorted(score,key=lambda h:(-score[h],h))[:80]
  return query
 names={h:' '.join([x['label']]+sum(x['synonyms'].values(),[])) for h,x in A.items()}
 rn=rank(names,grams);rd=rank({h:x['definition'] or '' for h,x in A.items()},tokens);ra=rank({h:names[h]+' '+(x['definition'] or '') for h,x in A.items()},tokens)
 res={}
 for k,x in nodes.items():
  q1=x['Preferred Clinical Term']+' '+x['Accepted Synonyms'];q2=x['Harmonized Definition']+' '+x['Defining Characteristics'];q3=trace[k]['expansion']+' '+' '.join(trace[k]['terms'])
  u=rn(q1);z=rd(q2);y=ra(q3)
  seeds=set(u[:8]+z[:10]+y[:8]+[h for i,h in pairs if i==k])
  res[k]=dict(queries=[q1,q2,q3],name=u,definition=z,expanded=y,graph={h:nearby(h) for h in sorted(seeds)})
  print(k,' '.join(str(code(h)) for h in dict.fromkeys(u[:3]+z[:4]+y[:3]) if (k,h) not in pairs))
 json.dump(res,open('../Search_091.json','w'))
