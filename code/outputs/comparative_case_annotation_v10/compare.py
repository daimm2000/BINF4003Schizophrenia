import csv,json,gzip,re,collections,hashlib,pathlib
from pathlib import Path
load=lambda f:json.load(open(f+'.json'))
def dump(f,v):Path(f+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
h={i:x for i,x in json.load(gzip.open('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'))['terms'].items() if not x['obsolete']}
n={x['Node ID']:x for x in load('../taxonomy_semantic_audit_v081/Schizophrenia_Taxonomy_v081')['nodes'] if x['Node ID'].startswith('N')}
m={x['Clinical Concept ID']:x for x in csv.DictReader(open('../hpo_mapping_audit_v091/Reviewed_Mappings.csv',encoding='utf-8-sig'))}
o=load('shared_observations');q=load('search_log');p=load('source_paragraphs');a=load('articles')
choices={k:(l,r,why) for k,l,r,why in [line.strip().split(' ',3) for line in open('coding.txt')]}
assert set(choices)==set(q)
def item(s):
 i=s.lstrip('~')
 if i=='-':return None,'','Uncoded'
 if i.startswith('N'):label=n[i]['Preferred Clinical Term']
 else:i='HP:'+i;label=h[i]['label']
 return i,label,'Partial' if s.startswith('~') else 'Full'
groups={}
for id,keys in {'001':'sound','049':'voice','037':'persec','028':'hall multi','010':'del paranoid prejudice influence religious impostor','050':'visual vivid autoscopic','033':'dead heart world','041':'body internal','046':'insert','045':'echo','044':'broadcast','008':'control','014':'jealousy','038':'pressure','042':'touch','009':'delpercept','064':'display','055':'pleasure','057':'apathy','059':'avolition','111':'gaze','074':'grand','024':'pass','040':'organ hypoch pregnancy','120':'social passive','083':'suspicious paranoia'}.items():
 for k in keys.split():groups[k]='N'+id
rows=[];arms=[[],[]];cand=set();alt=[]
for x in o:
 k=x['key'];l,r,why=choices[k];u=item(l);v=item(l if r=='=' else r)
 gid=v[0] if (v[0] or '').startswith('N') else groups.get(k)
 if x['locator']=='01.8.2':
  v=u;why='Few words at first contact. Adequate opportunity to speak is not documented.'
 if x['locator']=='02.14.0':
  u=v=item('-');why='Isolated living alone is insufficient to confirm change in interaction.'
 if x['locator']=='07.2.22':
  v=item('~N035');u=item('~0008765');why='Radio-like sounds support a nonverbal component. Neither code preserves the exact acoustic description.'
 if x['locator']=='19.17.1':
  u=v=item('-');why='Instructions attributed to the jinn without an explicit auditory modality in this sentence. See separate explicit report.'
 if x['locator']=='12.16.7' and k=='beh':
  why='Responding to internal stimuli was observed despite denial. Keep the behavior distinct from hallucination.'
 dim=m[gid]['Dimension'] if gid else ('Negative' if k in 'few persist study markedloss flow tone vol slow'.split() else 'Positive')
 role=m[gid]['Clinical Role'] if gid else 'Review'
 if k in ['slow','flow'] or x['locator'] in ['01.8.2','02.14.0','19.17.1']:x['review']='Review scope or coding'
 eligible=not x['review'] and x['assertion']=='present'
 if k in ['low','start','restricted','neo','jealousy','echo','passive','apathy','nonresponse','guilt','religious','social','blunt']:note='Verify definition or context'
 else:note=x['review']
 meta=dict(dimension=dim,role=role,primary=eligible,check=note)
 for arm,w in zip(arms,[u,v]):
  assert x['evidence'] in p[x['paragraph']]['text']
  arm.append(x|meta|dict(code=w[0],label=w[1],grade=w[2]))
  if w[0]:cand.add(w[0])
 rows.append(dict(id=x['id'],article=x['article'],paragraph=x['paragraph'],finding=x['finding'],dimension=dim,role=role,assertion=x['assertion'],time=x['time'],source=x['source'],HPO=u[0],HPO_label=u[1],grade_A=u[2],combined=v[0],combined_label=v[1],grade_B=v[2],change='Same' if u==v else ('New code' if not u[0] else 'Replacement'),primary=eligible,check=note,rationale=why,evidence=x['evidence']))
for k,log in q.items():
 ids=list(dict.fromkeys(sum([v[:5] for v in log.values()],[])))
 cand.update(ids)
 alt.append(dict(key=k,finding=next(x['finding'] for x in o if x['key']==k),retrieved=' | '.join(i+' '+h[i]['label'] for i in ids),decision=choices[k][2]))
dump('hpo_only',arms[0]);dump('hpo_plus_local',arms[1]);dump('paired_comparison',rows)
dump('candidate_reference',{i:dict(label=x['label'],definition=x['definition'],parents=x['parents']) for i,x in h.items() if i in cand}|n)
with open('paired_comparison.csv','w',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def count(title,rr):
 return dict(Group=title,N=len(rr),**{arm+' '+grade:sum(x['grade_'+arm]==grade for x in rr) for arm in 'AB' for grade in ['Full','Partial','Uncoded']},**{k:sum(x['change']==k for x in rr) for k in ['Same','Replacement','New code']})
primary=[x for x in rows if x['primary']]
summ=[count('Primary affirmed',primary),count('All evidence',rows),count('Affirmed incl. review',[x for x in rows if x['assertion']=='present']),count('XML only primary',[x for x in primary if x['article'][-2:] not in ['06','17','18']])]
for field in ['dimension','role','article']:
 for key in sorted(set(x[field] for x in primary)):summ.append(count(key,[x for x in primary if x[field]==key]))
assert len(set(x['article'] for x in rows))==20 and len(set(x['id'] for x in rows))==len(rows)
print(summ[:6]);print(collections.Counter(x['assertion'] for x in rows),len(primary),len(set(x['article'] for x in primary)),len(set(x['paragraph'] for x in rows)))
print([len(set(x[f] for x in rows if x[f])) for f in ['HPO','combined']])
def table(rr):return [list(rr[0])]+[list(x.values()) for x in rr]
dump('sheets',{'Summary':table(summ),'Articles':table(a),'Examples':table(load('few_shot_examples')),'Paired':table(rows),'Observations':table(o),'HPO only':table(arms[0]),'HPO plus local':table(arms[1]),'Review':table([x for x in rows if x['check']]),'Candidates':table(alt)})
