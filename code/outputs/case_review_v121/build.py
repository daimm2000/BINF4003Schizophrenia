import csv,json,collections,sys
from pathlib import Path
sys.path.insert(0,'../case_extraction_v12')
from src import P
def read(p):return list(csv.DictReader(open(p+'.csv',encoding='utf-8-sig')))
v=Path('../case_extraction_v12')
old=json.load(open(v/'Cases_v12.json'))
O=old['screening'];Q={int(x['id'][1:]):x for x in O if x['decision']=='Review'}
T={x['ID']:x for x in read('../taxonomy_revision_v10/Alignment')}
F={x['Document']:x for x in read('../hpo_mapping_audit_v091/Source_References')}
refs=[]
for k,d,loc in [('W','W','6A20, 6A25.0–1 and glossary, pp. 687, 691–692'),('D','D','Schizophrenia spectrum, key features, PDF pp. 208–210. Local supplied copy'),('E','E','Box 1, SANS assessment and secondary symptoms'),('B','AS30','Table 1, behavior vs internal experience and speech items'),('G','AS12','DIGS 3.0 manual, U.1, U.4–5, U.7, pp. 97–100'),('P','P','PANSS P3. Reproduced anchor only. Local N075 is narrower.'),('J','J','p. 353, command content and auditory modality')]:
 r=F[d];refs.append(dict(key=k,reference=r['Edition']+' — '+r['Title'],location=loc,url=r['Reference']))
for k,title,loc,url in [('H','The phenomenology of auditory verbal hallucinations in schizophrenia and the challenge from pseudohallucinations','Phenomenological distinctions and limits','https://pmc.ncbi.nlm.nih.gov/articles/PMC9424625/'),('T','Andreasen, Scale for the Assessment of Thought, Language, and Communication','Tangentiality, derailment and illogicality','https://cssh.northeastern.edu/cali/wp-content/uploads/sites/57/2022/09/Scale-for-the-assessment-of-thought-language-and-communication.pdf')]:refs.append(dict(key=k,reference=title,location=loc,url=url))
A={x['article']:x for x in old['cases']}
extra={39:[17],45:[14],53:[9],86:[16],126:[12],228:[11,12,13],282:[19,20,31,35],297:[13],301:[11],279:[20],289:[31]}
ctx={};review=[];adds=[]
for line in open('decisions.txt'):
 i,k,c,reason=line.strip().split(' ',3);i=int(i);r=Q[i];case=r['article'];code='N'+k.zfill(3) if k.isnumeric() else '';t=T.get(code,{})
 assert all(x in [y['key'] for y in refs] for x in c.split(',')) and (not code or t)
 keys=[case+':P%03d'%z for z in extra.get(i,[])]
 for key in keys:ctx[key]=dict(source=key,section=P[key]['section'],text=P[key]['text'])
 act={'D':'Defer','C':'Context only','X':'Exclude'}.get(k,'Retain')
 basis=('Author label' if i in [262,282,297,301] else 'Interpreted label' if i==134 else 'Contextual inference') if code else ''
 name={39:'Social communication avoidance during withdrawal',45:'Onset of withdrawal',53:'Secluded life after discharge',86:'Brief eye contact during fluctuating response',126:'Onset of social avoidance',134:'Loss of associations as documented',262:'Tangential thought process',282:'Possession delusion as formulated by the authors',297:'Delusional belief about external dream insertion',301:'Delusional self-misidentification'}.get(i,'')
 review.append(dict(id=r['id'],article=case,decision=act,accepted=code,term=t.get('Local term',''),basis=basis,original_finding=r['finding'],rationale=reason,standards=c,source=r['sources'],context=' | '.join(keys),evidence=r['evidence'],definition=t.get('Local definition',''),prior_candidate=r['candidate'],case_url=A[case]['url'],human_decision='',human_notes=''))
 r.update(decision=act,review_reason=reason,review_refs=c,context_ids=keys)
 if code:
  r.update(accepted=code,term=t['Local term'],dimension=t['Dimension'],role=t['Role'],assertion='Affirmed',finding=name,definition=t['Local definition'],candidate='',basis=basis)
  adds.append(r)
assert len(set(x['id'] for x in review))==len(review)==len(Q)==85
R=[r for r in O if r['decision']=='Retain'];assert len(R)==220 and all(r['accepted'] in T for r in R)
for x in old['legacy']:
 x['decisions']=' | '.join(sorted({r['decision'] for r in O if r['id'] in x['links'].split()}))
for x in A.values():
 for dim in ['Positive','Negative']:x[dim.lower()]=sum(r['article']==x['article'] and r['dimension']==dim for r in R)
 x['deferred']=sum(r['article']==x['article'] and r['decision']=='Defer' for r in O);x['initial_review']=x.pop('review')
def flat(rows):
 return [dict(id=r['id'],article=r['article'],decision=r['decision'],code=r['accepted'],term=r['term'] if r['accepted'] else '',dimension=r['dimension'] if r['accepted'] else '',role=r['role'] if r['accepted'] else '',assertion=r['assertion'],finding=r['finding'],basis=r.get('basis','Carried forward' if r['id'] not in {x['id'] for x in review} else ''),sources=r['sources'],context=' | '.join(r.get('context_ids',[])),units=r['units'],evidence=r['evidence'],rationale=r.get('review_reason',''),references=r.get('review_refs','')) for r in rows]
summary=[]
def add(m,n,s):summary.append(dict(metric=m,count=n,interpretation=s))
add('Review sample',85,'Targeted AI-assisted literature review of the unresolved rows only. No independent clinical adjudication.')
for k,n in collections.Counter(x['decision'] for x in review).items():add(k,n,dict(Retain='Provisional additions. See Additions for evidence basis.',Defer='Requires source clarification or clinical judgment. No primary code.',Exclude='Sleep-only percept outside waking hallucination scope.',**{'Context only':'Keep as qualifier or supporting evidence without counting another observation.'})[k])
for title,Z in [('Inclusive',R),('Affirmed or historical',[r for r in R if r['assertion'] in ['Affirmed','Improving','Historical, stopped']]),('Author labels only for additions',[r for r in R if r.get('basis','Author label')=='Author label'])]:
 add(title,len(Z),' • '.join(f'{k} {n}' for k,n in collections.Counter(x['dimension'] for x in Z).items()))
 for dim in ['Positive','Negative']:add(title+' / '+dim,sum(x['dimension']==dim for x in Z),' • '.join(f'{k} {n}' for k,n in collections.Counter(x['role'] for x in Z if x['dimension']==dim).items()))
add('Unique codes',len(set(r['accepted'] for r in R)),'Observation counts include repeated encounters. The inclusive count includes uncertain, denied, absent and resolved observations.')
add('Evidence policy','v1.0','Case text establishes patient facts. References guide boundaries. No scale scores assigned. The prior 210 records were carried forward.')
add('Access','17 + 3','Cases 06, 17 and 18 use excerpts. Sources are stored in the JSON. Additional full-text blocks appear in Context.')
print([(x['metric'],x['count'],x['interpretation'][:39]) for x in summary])
old.update(review85=review,additional_context=ctx,standards=refs,summary=summary)
json.dump(old,open('Cases_v121.json','w'),ensure_ascii=False,indent=1)
W={}
for k,l in [('Summary',summary),('Review85',review),('Additions',flat(adds)),('Deferred',[r for r in review if r['decision']=='Defer']),('Retained',flat(R)),('Screening',flat(O)),('References',refs),('Cases',list(A.values())),('Context',list(ctx.values())),('Legacy',old['legacy'])]:
 with open(k+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(l[0]));w.writeheader();w.writerows(l)
 W[k]=[list(l[0])]+[list(x.values()) for x in l]
json.dump(W,open('workbook_data.json','w'),ensure_ascii=False)
