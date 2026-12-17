from pathlib import Path
from collections import Counter
import csv,json,re,hashlib,xml.etree.ElementTree as ET

base=Path(__file__).resolve().parent
project_path=base.parents[1]/'screen_match_hierarchy_v03/Schizophrenia_Screen_Match_Hierarchy_v0.3.json'
manifest_path=base.parent/'Schizophrenia_Case_Report_Candidates_20_2026-12-02.json'
obo_path=Path('/path/to/home/Downloads/hp.obo')
project=json.loads(project_path.read_text());manifest=json.loads(manifest_path.read_text())
local={r['term_id']:r for r in project['stage2']['records']};assert len(local)==61
webnotes=json.loads((base/'web_source_notes.json').read_text())
terms={}
for block in obo_path.read_text().split('\n[Term]\n')[1:]:
 fields={}
 for line in block.splitlines():
  if ': ' in line:
   k,v=line.split(': ',1);fields.setdefault(k,[]).append(v)
 if fields.get('is_obsolete')==['true'] or not fields.get('id',[''])[0].startswith('HP:'):continue
 terms[fields['id'][0]]={'id':fields['id'][0],'label':fields.get('name',[''])[0],'definition':fields.get('def',[None])[0],'synonyms':fields.get('synonym',[]),'parents':fields.get('is_a',[])}
assert len(terms)==19894
assert hashlib.sha256(obo_path.read_bytes()).hexdigest()==project['stage2']['hpo_sha256']
def read_tsv(name):
 with (base/name).open() as f:return list(csv.DictReader(f,delimiter='\t'))
catalog={r['feature']:r for r in read_tsv('feature_mapping_review.tsv')}
evidence=read_tsv('symptom_evidence.tsv')
assert len({(r['article'],r['feature']) for r in evidence})==len(evidence)
assert all(r['feature'] in catalog and r['assertion'] in ['P','H','A','U'] for r in evidence)
token=lambda s:set(re.findall('[a-z]+',s.lower()))-{'a','an','the','of','and','or','in','to','with','is','at','for'}
search={i:token(t['label']+' '+' '.join(t['synonyms'])+' '+(t['definition'] or '')) for i,t in terms.items()}
for key,c in catalog.items():
 hpids=[] if c['hpo_id']=='-' else c['hpo_id'].split(',')
 for hp in hpids:assert hp in terms,(key,hp)
 pro=[] if c['project_id']=='-' else [f'SCZC:{int(n):04d}' for n in c['project_id'].split(',')]
 for pid in pro:assert pid in local,(key,pid)
 c['hpo_candidates_reviewed']=[terms[h] for h in hpids]
 c['project_candidates_reviewed']=[{'id':pid,'label':local[pid]['clinical_concept'],'definition':local[pid]['clinical_definition']} for pid in pro]
 q=token(c['label']);ranks=sorted(((len(q&s)+2*len(q&token(terms[i]['label'])),i) for i,s in search.items() if q&s),key=lambda a:(-a[0],a[1]))[:6]
 c['additional_lexical_candidates']=[{'score':score,**terms[i]} for score,i in ranks]
 c['retrieval_note']='All active terms eligible for lexical retrieval; selected candidates reviewed semantically by conversational LLM. Automatically ranked alternatives are not all adjudicated. Scores are retrieval aids only.'
paragraphs={}
for a in manifest['records']:
 p=base/(a['id']+'_paragraphs.json')
 if p.exists():
  paragraphs[a['id']]={x['paragraph_id']:x for x in json.loads(p.read_text())['paragraphs']}
  abstract=ET.parse(base/(a['id']+'.xml')).getroot().find('front/article-meta/abstract')
  if abstract is not None:paragraphs[a['id']][a['id']+':A001']={'paragraph_id':a['id']+':A001','section':'Abstract — case-specific patient description only','text':re.sub(r'\s+',' ',''.join(abstract.itertext())).strip()}
rows=[]
for i,r in enumerate(evidence,1):
 a='SCZ20-'+r['article'];c=catalog[r['feature']];loc=[]
 for s in r['sources'].split(','):
  if s.startswith('B'):
   assert s in webnotes[a]['locations'];loc.append({'id':a+':'+s,'section':webnotes[a]['locations'][s],'source_url':webnotes[a]['url']})
  else:
   pid=a+(f':A{int(s[1:]):03d}' if s.startswith('A') else f':P{int(s):03d}');assert pid in paragraphs[a];loc.append({'id':pid,'section':paragraphs[a][pid]['section'],'source_url':'https://pmc.ncbi.nlm.nih.gov/articles/'+next(t['pmcid'] for t in manifest['records'] if t['id']==a)+'/'})
 rows.append({'evidence_id':f'EV{i:04d}','article_id':a,'normalized_feature':c['label'],'feature_key':r['feature'],'stratum':c['stratum'],'assertion':{'P':'Present/reported','H':'Historical reported','A':'Explicitly absent','U':'Uncertain or insufficient assertion'}[r['assertion']],'primary_denominator':r['assertion'] in ['P','H'],'positive_negative_stratum':c['stratum'] in ['positive','negative'],'stage':r['stage'],'evidence_paraphrase':r['evidence_note'],'sources':loc,'hpo_grade':c['hpo_grade'],'hpo_ids':[x['id'] for x in c['hpo_candidates_reviewed']],'project_grade':c['project_grade'],'project_ids':[x['id'] for x in c['project_candidates_reviewed']],'mapping_reason':c['reason'],'review_status':'Provisional conversational-LLM extraction and semantic judgment; independent clinical adjudication pending'})
def metrics(rs):
 n=len(rs);h=Counter(r['hpo_grade'] for r in rs);p=Counter(r['project_grade'] for r in rs)
 return {'n':n,'hpo':{g:h[g] for g in ['F','P','N']},'project61':{g:p[g] for g in ['F','P','N']},'hpo_full_rate':h['F']/n if n else None,'project_full_rate':p['F']/n if n else None,'union_full':sum(r['hpo_grade']=='F' or r['project_grade']=='F' for r in rs),'project_only_full':sum(r['project_grade']=='F' and r['hpo_grade']!='F' for r in rs),'hpo_only_full':sum(r['hpo_grade']=='F' and r['project_grade']!='F' for r in rs)}
for r in rows:
 r['your_extraction_decision']=None
 r['your_hpo_grade']=None
 r['your_project_grade']=None
primary=[r for r in rows if r['primary_denominator']]
scope=[r for r in primary if r['positive_negative_stratum']]
stats={a['id']:{'all':metrics([r for r in primary if r['article_id']==a['id']]),'positive_negative':metrics([r for r in scope if r['article_id']==a['id']])} for a in manifest['records']}
overall={'all':metrics(primary),'positive_negative':metrics(scope),'assertions':dict(Counter(r['assertion'] for r in rows)),'feature_types':len({r['feature_key'] for r in primary})}
medical_context={
 '01':'Leg restlessness, constipation, medication-related somnolence, tics and extrapyramidal-like movements; normal investigations and differential diagnoses are not symptom assertions.',
 '02':'Headache, parkinsonism, medication-associated drowsiness, prolactin changes and chest discomfort without a secure psychiatric classification. Defined somatic hallucinations are retained separately.',
 '03':'Weight loss and mild MRI atrophy; 2019 demographic correction does not create a second case.',
 '04':'Neutropenia, leukopenia, orofacial involuntary movements, constipation and possible seizure activity. Do not infer confirmed epilepsy.',
 '05':'Poor nutrition and low weight; brother mentioned in family history is excluded as a second patient.',
 '06':'Urinary incontinence/retention and NMS-associated hyperthermia, diaphoresis, tachypnoea, tachycardia, hypertension, rigidity and CK elevation. These medical findings are not in the psychiatric denominator.',
 '07':'Overdose-associated loss of consciousness, mild blood-test abnormalities and headache; generic CBT symptom lists embedded in the case paragraph do not describe this patient.',
 '08':'Hypertrophic cardiomyopathy, hypertension, high BMI, hypercholesterolaemia and biomarker changes; general cardiac-risk lists are not patient findings.',
 '09':'Medication-related parkinsonism, sedation, hypersalivation, weight gain and finger tremor. Body habitus is not psychiatric symptom evidence.',
 '10':'Bradycardia and abnormal CK/CK-MB, myoglobin and transaminases; symptom-scale totals do not instantiate individual symptoms.',
 '11':'Food-refusal complications, aspiration pneumonia and intensive care; do not convert literature definitions into patient findings.',
 '12':'Shakiness/palpitations, mild hypertension and historical alternative diagnoses. PRN orders alone do not establish observed agitation. Negative family history is not a denial of the patient\'s hallucinations.',
 '13':'Skin lesions, ulceration, pruritus, scars and dermatopathology; self-inflicted behavior retained, lesion morphology excluded from the psychiatric denominator.',
 '14':'Diabetes, hypertension, prior heart failure and obesity. Gender identity is not itself a symptom; only specifically documented clinical experiences/beliefs are coded.',
 '15':'No additional somatic phenotype inferred from generic investigations or treatment mechanisms.',
 '16':'TBI history and MRI changes are context. Individual abnormal cognitive findings explicitly interpreted by authors are retained; normal test domains are not new symptoms.',
 '17':'Hearing impairment, tinnitus, dizziness, tachycardia and medication-associated extrapyramidal effects; generic descriptions of musical hallucinations are excluded.',
 '18':'Intentional weight loss and normal cognition are context, not disease manifestations. Do not infer negative symptoms from age or schizophrenia diagnosis.',
 '19':'Physical pain/choking attributed to the agent is retained with phenomenological uncertainty; slow gait is documented, causation not inferred. Laboratory deviations and trauma history remain context.',
 '20':'Low vitamin D and clozapine-related sedation. Dream images are not independently counted as waking hallucinations; a negative-symptom umbrella is not expanded into five domains.'}
bundle={'version':'v0.1-20-case-descriptive-pilot','date':'2026-12-02','input_hpo':{'path':str(obo_path),'release':'2026-09-01','active_terms':len(terms),'sha256':hashlib.sha256(obo_path.read_bytes()).hexdigest()},'input_project':{'path':str(project_path),'sha256':hashlib.sha256(project_path.read_bytes()).hexdigest(),'clinical_targets':61,'additional_organizational_nodes_used':False},'source_manifest':str(manifest_path),'source_access':{'xml_case_sources':len(paragraphs),'web_case_sources':webnotes},'overall':overall,'per_article':stats,'evidence':rows,'feature_mapping_catalog':list(catalog.values()),'excluded_medical_context':medical_context,'interpretation':'Descriptive representation coverage, not gold-standard accuracy or precision/recall. Counts are normalized within-article feature types, not raw mentions or independent observations. No taxonomy redesign performed.'}
(base/'Schizophrenia_20_Case_Mapping_Pilot_v0.1.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2))
def rate(x):return 'n/a' if x is None else f'{100*x:.1f}%'
def counts(m,k):return '/'.join(str(m[k][g]) for g in ['F','P','N'])
def mapped(r,which):
 ids=r['hpo_ids'] if which=='hpo' else r['project_ids'];grade=r[which+'_grade'];parts=[]
 for i in ids:
  label=terms[i]['label'] if which=='hpo' else local[i]['clinical_concept']
  parts.append(f'{i} {label}')
 return grade+' — '+('; '.join(parts) if parts else 'No supported concept selected')
lines=['# Schizophrenia case-narrative mapping pilot: frozen HPO versus 61 clinical concepts','',
 'Version 0.1 · 2026-12-02 · Development analysis; independent review pending.','',
 '## Scope and interpretation','',
 'This exploratory analysis screened the index-patient narratives in all 20 selected publications. It extracted psychiatric, behavioral, cognitive, catatonic/psychomotor and functional observations. It does **not** claim an exhaustive extraction of every laboratory abnormality, medical comorbidity or drug adverse effect. Such medical context is listed separately by article. Case-series review tables, introductory definitions, family members, aggregate scale scores and generic treatment recommendations were excluded as patient evidence.','',
 'The frozen 61 clinical target concepts are used as local representations; the 17 added organizational nodes are not extra matching targets. HPO is the supplied complete 2026-09-01 release with 19,894 active records, not the earlier 139-candidate subset. Original HPO definitions were not enriched or edited for the baseline. No new local concepts were added after inspecting these cases.','',
 'The current conversational LLM read available clinical sections, normalized findings and judged candidate mappings. This is not a blinded independent-model run, an expert reference annotation, or a validated extraction system. Candidate HPO retrieval considered all active names, synonyms and definitions through lexical ranking plus targeted lookup; only selected candidates were adjudicated. A non-full result is not proof that no HPO term could ever match.','',
 '## Counting and mapping rules','',
 '- Unit: one normalized phenomenon type within an article. Repeated mentions of that type are merged and their stages retained. Distinct content/facets can coexist; denominators are not counts of independent observations or patients. A generic parent is not automatically added from a specific child. Explicit general and specific findings can remain when they concern different stages/content.','- Present/reported and historical reports enter the primary denominator. Explicit absence and uncertain assertions are shown separately and excluded from positive coverage. Improved or resolved findings remain historical evidence, not evidence of current presence. Absence at one stage does not erase earlier presence.','- **F: specific/adequate** — direct or close correspondence preserves the coded phenomenon at the stated granularity. **P: partial** — broader, narrower, related, underspecified or boundary-uncertain correspondence. **N: unresolved** — no supported correspondence selected. P is not counted as a full match. Missing HPO definition alone is not automatic failure, but Poor speech does not specify reduced amount or spontaneous expansion.','- The positive/negative stratum is assigned from the clinical phenomenon family before computing coverage, including unusual psychotic experiences and relevant speech/expression/social observations even when none of the 61 match. Anxiety, sleep, cognition, function and catatonia are retained in the all-findings analysis. The stratum is a transparent exploratory grouping, not an independently validated scope classification.','- Full rate = F / (F + P + N). Partial-or-better rate = (F + P) / N. Neither rate is precision, recall or accuracy against a reference standard.','- The HPO-plus-61 union is additionally described to distinguish complementarity from replacement. It is not the standalone performance of the 61 concepts.','',
 '## Per-publication summary','',
 '| ID | Publication | Present/historical features | HPO F/P/N | HPO full rate | 61 F/P/N | 61 full rate | Positive/negative N | HPO full / 61 full in stratum |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
for a in manifest['records']:
 s=stats[a['id']];m=s['all'];t=s['positive_negative']
 lines.append(f"| {a['id']} | [{a['authors_short']} {a['year']}](https://pubmed.ncbi.nlm.nih.gov/{a['pmid']}/) | {m['n']} | {counts(m,'hpo')} | {rate(m['hpo_full_rate'])} | {counts(m,'project61')} | {rate(m['project_full_rate'])} | {t['n']} | {t['hpo']['F']}/{t['n']} ({rate(t['hpo_full_rate'])}) / {t['project61']['F']}/{t['n']} ({rate(t['project_full_rate'])}) |")
lines+=['','## Pooled descriptive totals','', '| Denominator | N | HPO F/P/N | 61 F/P/N | HPO full | 61 full | Union full |','|---|---:|---:|---:|---:|---:|---:|']
for name,k in [('All eligible positive/historical findings','all'),('Positive/negative stratum','positive_negative')]:
 m=overall[k];lines.append(f"| {name} | {m['n']} | {counts(m,'hpo')} | {counts(m,'project61')} | {rate(m['hpo_full_rate'])} | {rate(m['project_full_rate'])} | {m['union_full']}/{m['n']} ({rate(m['union_full']/m['n']) if m['n'] else 'n/a'}) |")
lines+=['',f"Assertion inventory: {json.dumps(overall['assertions'])}. Unique normalized positive/historical feature types across publications: {overall['feature_types']}. Pooled totals sum within-article feature types and are not unique concept counts.",'',
 '## What the comparison can and cannot show','',
 'Local representation is expected to help with speech quantity, spontaneous expansion, isolated initiation/persistence, command/nonverbal auditory content and certain negative-expression distinctions. Frozen HPO supplies useful specific concepts absent locally, including autoscopy, Cotard phenomena, religious and hypochondriacal delusions, emotion recognition and other cognitive findings. The comparison is therefore bidirectional.','',
 'For each article below, **local-only F** means a feature was F locally but P/N in HPO; **HPO-only F** is the reverse. These are judgments about preserved granularity under this rubric, not proof of an ontology defect. Positive/negative scope assignment, normalization granularity and judgments should be independently reviewed before inferential claims.','',
 'Eight sources were previously shortlisted and Molnar 2020 was already used in a mapping pilot. None of this analysis should be described as a clean held-out benchmark. No hierarchy effect, inter-rater agreement, Cohen\'s kappa, precision or recall is estimated here.','',
 '## Article-level extraction and mappings','']
for a in manifest['records']:
 ar=[r for r in rows if r['article_id']==a['id']];pr=[r for r in ar if r['primary_denominator']];aux=[r for r in ar if not r['primary_denominator']];m=stats[a['id']]['all']
 lines += [f"### {a['id']} — {a['authors_short']} ({a['year']})",'',f"**{a['title']}**",'',f"[PubMed](https://pubmed.ncbi.nlm.nih.gov/{a['pmid']}/) · [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/{a['pmcid']}/)",'',f"Source access: {webnotes[a['id']]['access'] if a['id'] in webnotes else 'Downloaded Europe PMC JATS XML; clinical case/history/treatment/follow-up sections reviewed.'}",f"Prior exposure: {a['prior_exposure']}",'',f"**Positive/historical findings: {m['n']}; HPO F/P/N = {counts(m,'hpo')}; local 61 F/P/N = {counts(m,'project61')}.**",'', '| Evidence ID | Normalized clinical finding | Stage/assertion | Original HPO | Local 61 | Source locator | Why |','|---|---|---|---|---|---|---|']
 for r in pr:
  src='; '.join(x['id'] for x in r['sources'])
  lines.append(f"| {r['evidence_id']} | {r['normalized_feature']} — {r['evidence_paraphrase']} | {r['assertion']}; {r['stage']} | {mapped(r,'hpo')} | {mapped(r,'project')} | {src} | {r['mapping_reason']} |")
 if aux:
  lines+=['','**Explicit absence and uncertain evidence — not in the positive denominator**','', '| ID | Finding | Assertion / stage | Evidence interpretation | Source |','|---|---|---|---|---|']
  for r in aux:lines.append(f"| {r['evidence_id']} | {r['normalized_feature']} | {r['assertion']}; {r['stage']} | {r['evidence_paraphrase']} | {'; '.join(x['id'] for x in r['sources'])} |")
 for title,cond in [('Local-only F',lambda r:r['project_grade']=='F' and r['hpo_grade']!='F'),('HPO-only F',lambda r:r['hpo_grade']=='F' and r['project_grade']!='F')]:
  names=[r['normalized_feature'] for r in pr if cond(r)];lines+=['',f"**{title}:** "+('; '.join(names) if names else 'None under the current rubric.')]
 lines+=['',f"**Context/exclusions:** {medical_context[a['id'][-2:]]}",'',f"**Publication limitation:** {a['limitations']}",'','**Locator key:**']
 locs={x['id']:x['section'] for r in ar for x in r['sources']}
 for pid,section in locs.items():lines.append(f'- `{pid}`: {section}.')
 lines.append('')
lines+=['## Reproducibility and review status','',f'- Supplied HPO SHA-256: `{bundle["input_hpo"]["sha256"]}`.',f'- Frozen project JSON SHA-256: `{bundle["input_project"]["sha256"]}`.','- Companion JSON retains all normalized evidence, assertion states, stage descriptions, paragraph/section locators, reviewed mappings, official HPO definitions and retrieved alternatives. Source XML is a local research cache, not a redistributed publication dataset.','- No original crosswalk, ontology or 61-concept definitions were modified.','- Next independent checks: clinical extraction completeness, assertion/time status, mapping granularity, candidate-search misses, and article/patient overlap. A reviewed reference set and frozen queries are required for retrieval-performance evaluation.','']
lines=[x.replace('Partial-or-better rate = (F + P) / N. Neither rate is precision, recall or accuracy against a reference standard.','A partial/related candidate is not an adequate annotation and must not be counted as a matching success. Full rates are not precision, recall or accuracy against a reference standard. Explicit author symptom labels are mapped as reported, not independently diagnosed.').replace('The current conversational LLM read available clinical sections,','The current conversational LLM read available clinical sections and screened case-specific abstracts for additional patient findings,').replace('positive/historical','affirmed/historical').replace('Positive/historical','Affirmed/historical').replace('positive coverage','affirmed-finding coverage').replace('positive denominator','affirmed-finding denominator') for x in lines]
report=base/'Schizophrenia_20_Case_Mapping_Comparison_v0.1.md';report.write_text('\n'.join(lines))
assert sum(stats[a]['all']['n'] for a in stats)==overall['all']['n']
assert all(sum(s['all']['hpo'].values())==s['all']['n'] and sum(s['all']['project61'].values())==s['all']['n'] for s in stats.values())
print(json.dumps(overall,indent=2));print('REPORT',report.resolve())
