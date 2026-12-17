from audit import *
from search import HPO,sha,hp
from lxml import etree
for k,x in src.items():
 tree=etree.parse('../case_report_selection_20/case_mapping_pilot/SCZ20-'+k+'.xml')
 assert any(re.sub(r'\s+',' ',''.join(t.itertext())).strip()==x['text'] for t in tree.xpath('//p'))
for t in out:
 assert para[t['paragraph_id']]['text'][t['start']:t['end']]==t['span']
L={x['Node ID']:x for x in load('../taxonomy_semantic_audit_v081/Schizophrenia_Taxonomy_v081.json')['nodes'] if x['Node ID'].startswith('N')}
assert len(L)==92 and len(rows)==50 and rows.keys()==A.keys()==B.keys()==load('candidate_log.json').keys()
for i,x in rows.items():
 for arm in [A,B]:
  y=arm[i];h=y['code']
  assert all(y[k]==v for k,v in x.items()) and (not h or h in HPO or arm==B and h in L)
  assert y['reason'] and all(t['paragraph_id']==x['paragraph'] for t in y['evidence'])
  if h in L:assert y['label']==L[h]['Preferred Clinical Term']
  if h in HPO:assert y['label']==HPO[h]['label']
  if x['role'] in ['Unresolved interpretation','Negative dimension unspecified']:assert not h
  if x['assertion'] in ['absent','denied','observed-absence','denied-unspecified'] and h:assert (i,h) in [('O178','HP:5200270'),('O180','N049')]
  if x['role']=='Conditional indicator candidate' and h:assert h in {'N068','N069','N105','N120','HP:5200310','HP:5200320','HP:4000068','HP:0000817'}
assert len(A)==len(load('hpo_only.json'))==len(load('hpo_plus_local.json'))==len(load('corrected_shared_observations.json'))
assert not A['O180']['code'] and B['O180']['code']=='N049' and xw['O143']==xw['O144']
assert all(A[n]['code']==B[n]['code'] for n in ['O094','O216','O184','O185','O186'])
for f in ['first.sha256','shared.sha256','A.sha256','B.sha256']:
 a,b=Path(f).read_text().split();assert sha(Path(b))==a
openq=[]
for ids,question in lines('open_questions'):
 for n in ids.split():
  i=idn(n);openq.append(dict(id=i,question=question,working_decision=rows[i]['qualifiers'],A=A[i]['code'],B=B[i]['code'],evidence=' | '.join(t['span'] for t in rows[i]['evidence']),status='Open for source or specialist review'))
csvout('unresolved',openq)
ctx=[]
for t in out:
 refs=[n for n,r in rows.items() if t in r['evidence']]
 ctx.append({**t,'linked_rows':', '.join(refs) or 'Context ledger only'})
csvout('mention_ledger',ctx)
qual=[]
for x in pair:
 i=x['id'];tags=[u for u in time if i in u['ids'].split()]
 qual.append(dict(id=i,episode=x['episode'],source=x['reporter'],polarity=x['assertion'],time_states=' | '.join(u['anchor']+' — '+u['state'] for u in tags),meaning_outside_code=x['qualifiers'],A_coded=bool(x['HPO']),B_coded=bool(x['extended']),status='Structured context only' if not x['extended'] else 'See codes separately'))
csvout('structured_qualifiers',qual)
controls=[]
for k,s in src.items():
 p=s['paragraph_id'];ia,ib=[lookup[p,u] for u in ['HPO','Extended']]
 aa,bb=[J[i]['data'] for i in (ia,ib)]
 assert used[ia]==used[ib]
 for m in ['gpt','claude']:
  controls.append(dict(paragraph=p,model=m,identical_original_codes=all(oa[n]['code']==ob[n]['code'] for n in used[ia]),same_allowed=set(aa['permitted_for_C2'])==set(bb['permitted_for_C2']),A_permitted=len(aa['permitted_for_C2']),B_permitted=len(bb['permitted_for_C2']),original_A_C1_to_C4=' / '.join(scores[ia,m,'C'+str(j)]['score'] for j in range(1,5)),original_B_C1_to_C4=' / '.join(scores[ib,m,'C'+str(j)]['score'] for j in range(1,5)),interpretation=checks[k]))
csvout('controls',controls)
stats=[]
for k in ['All',*src]:
 def pick(tab):return [x for x in tab.values() if k=='All' or x['paragraph'][6:8]==k]
 rr=pick(rows);stat=dict(report=k,baseline_rows=len(pick(old)),baseline_A=sum(bool(t['code']) for t in pick(oa)),baseline_B=sum(bool(t['code']) for t in pick(ob)),revised_rows=len(rr),revised_A=sum(bool(t['code']) for t in pick(A)),revised_B=sum(bool(t['code']) for t in pick(B)),structured_rows=len([x for x in rr if x['qualifiers'] and x['assertion'] and x['time']]),episode_groups=len({x['episode'] for x in rr}),source_mentions=sum(k=='All' or t['paragraph_id'][6:8]==k for t in out),linked_mentions=len({t['mention'] for x in rr for t in x['evidence']}))
 stats.append(stat)
csvout('counts',stats)
check={'status':'PASS','xml_paragraphs_verified':10,'first_pass':len(out),'prior_rows':len(old),'paired':len(pair),'episodes':stats[0]['episode_groups'],'queue':len(ad),'aliases':len(permissions),'paragraph_review_cells':len(reviews),'revision_proposals':len(proposals),'active_HPO':len(HPO),'local_clinical':len(L),'HPO_sha256':sha(hp),'shortlist_gaps':missing,'open_rows':len(openq),'checks':['XML exact after whitespace normalization','source SHA and all offsets','old paragraph and ID joins','one primary per arm and identical context','role and polarity whitelist','active IDs and clinical-only local scope','original item keys, submitted aliases and full HTML rationales','stage digests']}
save('validation.json',check)
print(check)
book={}
def tab(n,data):
 cols=list(data[0]);widths=[]
 for c in cols:
  a=sorted(len(str(t[c] or '')) for t in data);widths.append(min(92,max(14,min(26,len(c)+4),int(a[int(.85*len(a))]*.77),int(max(a)/21))))
 if n=='Summary':widths=[34,19,19,19,19,65]
 if n=='Source':widths=[24,15,33,27,92,42]
 book[n]=['ABC10    /    Paired clinical annotation revision' if n=='Summary' else n+'    •    '+str(len(data))+' rows',widths,[[c.replace('_',' ').capitalize() if c.islower() else c.replace('_',' ') for c in cols]]+[[t[c] for c in cols] for t in data]]
summary=[]
def line(n,a,b,c,d,r):summary.append(dict(Measure=n,Prior_A=a,Prior_B=b,Revised_A=c,Revised_B=d,Interpretation=r))
line('Shared observations',43,43,50,50,'Eight additions and one onset merge. Both systems use identical evidence.')
line('Primary ID present',30,37,24,33,'Includes signed negative statements. Partial representations count once.')
line('No primary ID',13,6,26,17,'Uncoded observations remain in the shared record.')
line('Code assignment rate','69.77%','86.05%','48.00%','66.00%','Inventory boundaries changed. These rates do not measure quality.')
line('Structured records',None,None,50,50,'Includes time, source, assertion and limits, even without a code.')
line('Narrative groups',None,None,45,45,'Linked accounts, including uncertainty and denial. Not a symptom prevalence count.')
line('Source evidence units',None,None,97,97,'68 linked to revised rows. The remainder are background or context.')
line('Review queue',None,None,None,None,'43 individual decisions and 10 paragraph decisions. See Adjudication.')
line('Clinical review',None,None,None,None,'See Open questions for provisional interpretations. No new judge scores.')
line('Guide',None,None,None,None,'A uses HPO only. B adds 92 clinical terms. All historical ratings are paragraph-level.')
tab('Summary',summary);tab('Before and after',before);tab('Open questions',openq);tab('Source',proof);tab('Paired revision',pair);tab('Adjudication',ad);tab('Timeline',time);tab('Evidence',ctx);tab('Crosswalk',cross);tab('Counts',stats);tab('Qualifier review',qual);tab('Original controls',controls);tab('Proposal decisions',proposals);tab('Catalog permissions',permissions);tab('Original judge evidence',reviews)
Path('data.json').write_text(json.dumps([book]))
