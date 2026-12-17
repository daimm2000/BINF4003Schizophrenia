from graph import *
import hashlib
raw=Path('/path/to/home/Downloads/hp.obo').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='93dace952fcb3ec4728818857f6ba76bc2d5312f4d83266519b8694b8e798f22'
assert len(h)==19894
sem=rows('Semantic_candidates.csv');dom=rows('Domain_candidates.csv')
assert len(sem)==2760 and len(dom)==1380
gaps={
'N029':('HP:5200242','Cognitive distortion does not require a failure of inference. Abnormal semantics concerns word use. Neither is equivalent to a conclusion that does not follow.'),
'N037':('HP:5200415','Label and synonym support a persecutory theme. Definition is generic and requires impossible content. Preserve targeted harm locally. Review source-specific coding separately.'),
'N054':('HP:0002465','Alogia is an assessed construct. Poor speech is undefined and its parent concerns rate or volume. Absent speech requires a stronger finding.'),
'N068':('HP:0002465','Poor speech has no definition. Its parent describes volume or rate, neither of which establishes quantity. Preserve the quantity-specific local definition as an overlay only.'),
'N092':('HP:0030216','Inertia requires executive impairment. Aimlessness describes direction and does not establish a cause, low drive or reduced activity.')}
newreason={'N045':'The timing-neutral clinical concept includes simultaneous and delayed audible thoughts. HP:0025778 describes concurrent hearing and inherits a control parent. HPO is narrower. No automatic reuse or inference of control.',
'N008':'The control theme agrees. HP:5200419 also has a formal thought process parent. Review additional constraints before coding.',
'N104':'Persistent monotony is narrower than context-relative loss of variation. Neither a low pitch nor slow speech entails reduced modulation.',
'N120':'Observed retreat does not always prove reduced seeking. HP:5200320 is an alternative when reduced seeking is independently documented, not an equivalent for all withdrawal.',
'N041':'Visceral hallucination matches the internal location locally. The external location restriction of the higher ancestor blocks direct reuse.',
'N060':'A general decrease in expression includes milder changes and does not prove the WHO severe grade.'}
aligned=[];leads=[];overlay=[]
for i,x in m.items():
 k=x['Revised HPO Candidate'];cat=x['Final Recommended Mapping']
 reason=newreason.get(i,x['Decision Rationale'])
 if i=='N045':cat='Narrower'
 if i in gaps:
  assert not k
  alt,reason=gaps[i];o=h[alt]
  leads.append({'ID':i,'Local label':name(i),'Decision':cat,'Candidate only':alt,'HPO name':o['label'],'HPO definition':o['definition'] or '', 'Clinical definition':n[i]['Harmonized Definition'],'Reason':reason})
 a=h.get(k,{})
 def best(rr):return next(z for z in rr if z['Local']==i)
 s=best(sem);d=best(dom)
 z={'ID':i,'Local term':name(i),'Local definition':n[i]['Harmonized Definition'],'Relation':cat,'HPO ID':k,'HPO label':a.get('label',''),'HPO definition':a.get('definition') or '','Exact reuse':x['Exact Reusable Identifier'],'Review lead':gaps[i][0] if i in gaps else '','Review rationale':reason,'Global top hit':s['HPO']+' '+s['Name'],'Domain top hit':d['HPO']+' '+d['Name'],'Decision basis':'Focused reconsideration' if i in gaps or i in edits else 'Retained source audit after retrieval screen','Dimension':x['Dimension'],'Role':x['Clinical Role']}
 aligned.append(z)
 n[i]['HPO alignment']={k:v for k,v in z.items() if k not in ['ID','Local term','Local definition']}
for i,k,r in [('N068','HP:0002465','Quantity-specific local interpretation only. Do not assign to a bare poor speech label.'),('N030','HP:0002546','Speech-content breakdown only. Incomprehensibility can have other causes including articulation.')]:
 assert not h[k]['definition']
 overlay.append({'HPO ID':k,'HPO label':h[k]['label'],'Official definition':'','Local ID':i,'Local definition proposal':n[i]['Harmonized Definition'],'Use restriction':r,'Parent constraint':'HP:0002167 describes volume or rate. Reuse blocked.','Status':'Local evidence only, no equivalence','Source key':n[i]['Source References']})
assert sum(bool(x['HPO ID']) for x in aligned)==87 and all(x['HPO definition'] for x in aligned if x['HPO ID'])
assert all(x['Relation']=='Exact' and x['Exact reuse']==x['HPO ID'] for x in aligned if x['Exact reuse'])
print(collections.Counter(x['Relation'] for x in aligned))
hier=[{'Edge':x['Edge ID'],'Child':x['Subject Name'],'Parent':x['Object Name'],'Decision':'Keep','Basis':x['Clinical Rationale']} for x in j['edges'] if x['Relationship Type']=='is_a']
hier.append({'Edge':'R0086','Child':name('N104'),'Parent':name('O09'),'Decision':'Defer','Basis':edits['N104']})
for a,b,s in [('N045','N049','Hearing thoughts aloud is not necessarily hearing a separately described speaking voice. Keep the auditory parent. Revisit for explicitly verbal experiences.'),('N068','N054','Speech quantity alone cannot establish an assessed construct. Use R0317 as conditional evidence only.'),('N120','N058','Observed withdrawal does not entail reduced desire.'),('N008','N024','An explanatory belief and an externally imposed experience are separate evidence levels.'),('N044','N024','Belief in thought accessibility alone does not establish passivity.')]:
 hier.append({'Edge':a+' → '+b,'Child':name(a),'Parent':name(b),'Decision':'Do not add','Basis':s})
j.update(hpo_release='hp/releases/2026-09-01',hpo_alignment=aligned,enrichment_proposals=overlay,review_leads=leads,hierarchy_audit=hier)
save(f,j)
for key,data in [('Alignment',aligned),('Open_mappings',leads),('Enrichment',overlay),('Hierarchy_audit',hier),('Indicator_rules',j['indicator_conditions']),('Membership',j['membership_rules'])]:export(key,data)
print([(x['ID'],x['Local term']) for x in aligned if x['Relation']=='Exact' and not x['Exact reuse']])
def grid(r,fields=None):
 fields=fields or list(r[0]);return [fields]+[[x.get(k) for k in fields] for x in r]
focus=rows('../annotation_revision_ABC10/paired_comparison.csv')
case=[
('01','O005–O007','N075','Separate witnessed laughter, examiner suspicion and unspecified patient denial. No automatic hallucination or absence.'),
('02','O023 / O024 / X02','N021, N019','Separate thinking from behavior. Keep unspecified negative symptoms in a dimension field only.'),
('03','O044–O046','N120, N057, N037','Separate social behavior from drive. Attach prior and possible remission to the appropriate episode.'),
('04','O061 / O062','N068, N064, N060','Check opportunity to speak. An ungraded expressive reduction need not meet the WHO severe grade.'),
('09','O087 / O089 / O092','N120, N067, N045','Avoidance is not necessarily retreat. Capacity differs from performance. Record timing unknown for an echo label without timing.'),
('12','O144','N006','One voice episode can carry onset, directive content and patient-reported cessation.'),
('14','O177 / O180','N046, N024, N049','Store author interpretation and patient description separately. Denial of voices does not deny all sounds.'),
('15','O184–O186','N037, N001, N050','Paranoia does not establish targeted harm. Preserve course and modality independently.'),
('19','O215–O218','N006, N055, N059','Instructions require hearing evidence. Improvement is not absence. Do not replace an adequate code on name alone.'),
('20','O222 / X20','N049','Male voice is speech with speaker detail. Negative symptoms without a subtype remain unclassified.')]
for _,obs,_,_ in case:
 for code in re.findall('[OX]\\d+',obs):assert any(x['id']==code for x in focus)
tables={'Summary':[['Measure','Value','Interpretation'],['Clinical concepts',92,'56 positive and 36 negative. Stable clinical IDs.'],['Clinical roles','53 / 28 / 11','Phenomena / conditional indicators / related findings.'],['Graph','106 nodes','104 rooted classes plus two retrieval groups. Maximum six levels.'],['Active links',229,'109 is_a, 28 has_indicator, 92 member_of. R0086 deferred.'],['Edited records',len(edits),'Four name changes and 15 definition changes. Scope notes and rationale in Changes.'],['HPO candidates','87 / 92','All selected entries have definitions. The two local definition proposals are not selected matches.'],['Exact + Close','21 / 92','22.8% semantic correspondence. Only eight exact IDs released for reuse.'],['Open decisions',5,'Three no adequate match, two unresolved. Proposed HPO terms are not codes for patient use.'],['Clinical status','Development','No independent adjudication. No new patient annotation or judge run.'],['Direction','HPO vs local','Narrower means the HPO term is narrower. Local definitions always remain authoritative for local IDs.']],
'Clinical alignment':grid(aligned),'Changes':grid([x for x in audit if x['ID'] in edits]),'Case decisions':[['Case','Source observations','Local IDs','Rule']]+case,'Open mappings':grid(leads),'Enrichment':grid(overlay),
'Hierarchy':grid(j['nodes'],['Node ID','Preferred Clinical Term','Node Type','Direct Parent IDs','Depth','Paths to root','Harmonized Definition','Clinical Boundary Notes','Source References','Source Locations','Evidence IDs']),
'Hierarchy review':grid(hier),'Relations':grid(j['edges'],['Edge ID','Subject ID','Subject Name','Relationship Type','Object ID','Object Name','Membership role','Clinical Rationale','Interpretation Conditions','Alternative Explanations']),
'Indicators':grid([x for x in j['indicator_conditions'] if x['Link status']=='Accepted'],['Indicator ID','Link status','Finding','Construct ID','Compared construct','Interpretation rule','Alternative explanations','Withhold inference','Additional evidence']),
'Attributes':grid(j['attributes'],['ID','Attribute name','Kind','Hosts','Meaning','Permitted values','Applicability']),
'Global retrieval':grid([x for x in sem if int(x['Rank'])<=5]),'Domain retrieval':grid([x for x in dom if int(x['Rank'])<=5]),'Graph checks':grid(tests)}
tables['Inactive indicators']=grid([x for x in j['indicator_conditions'] if x['Link status']!='Accepted'],['Link ID','Link status','Indicator ID','Finding','Construct ID','Compared construct','Withhold inference','Alternative explanations'])
tables['Mapping policy']=[['Topic','Scope','Rule'],['Definitions','All local IDs','Keep the independent local definition. Display HPO wording separately. Local wording is never an official OBO definition.'],['Empty definition','Review lead only','Use local text as a proposed sense only when the boundaries are supported. No automatic identifier reuse.'],['General search','19,894 active HPO terms','All-MiniLM-L6-v2. 45% label and exact-synonym cosine plus 55% label and definition cosine. Top 30 per concept exported.'],['Domain supplement','627 entries','Additional reranking with a clinical description or focused query. Top 15 exported. Do not use a cosine threshold for equivalence.'],['Case review','O087','Consider HP:5200320 for decreased relationship seeking. Avoidance alone does not establish diminished desire.'],['N045','Narrower HPO candidate','Scope broadened locally to allow unknown timing. A label-only report does not prove either timing subtype.'],['N037','Unresolved','A named clinical occurrence may support a label even when equivalence at ontology level is uncertain.'],['Judges','Development data','The current definitions and parent sets have not received independent clinical validation or new judge scores.']]
save('workbook_data.json',tables)
