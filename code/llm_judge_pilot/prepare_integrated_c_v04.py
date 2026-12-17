#!/usr/bin/env python3
"""Prepare source-reviewed paired C inputs offline; never consume previous scores."""
import collections,copy,csv,json,random,re,sys
from pathlib import Path
from datetime import datetime,timezone
import judge
ROOT=judge.ROOT; SOURCE=ROOT/'outputs/llm_judge_extension_v03'; OUT=ROOT/'outputs/llm_judge_integrated_C_v04'
# Each source finding has one row per time/assertion context and one primary code at most.
# This specification is source-based development curation, not expert adjudication.
def finding(key,label,assertion,time,refs,hpo=None,local=None,note=''):
 return dict(finding_id=key,label=label,assertion=assertion,time=time,refs=refs.split(),hpo=hpo,extension=local or hpo,note=note)
def spec():
 f=finding;P='Present/reported';D='Patient-reported denial; not independently established absence';U='Uncertain report';H='Reported in history; exact episode timing not specified'
 return {
 1:[f('speech','Reduced verbal output',P,'First clinic contact; poverty of speech improved during the following two weeks','P008 P017',local='SCZTX:0063',note='Poor speech has no defining text establishing quantity; preserve uncoded finding in baseline rather than force equivalence.'),
 f('social','Decline from prior peer social participation',P,'Decline in peer participation during adolescent illness history','P008','HP:5200310'),
 f('thought_access','Patient told mother she could hear other people\'s thoughts','Historical patient report relayed by mother','Historical account; date unspecified','P008',note='Not thought broadcasting: direction of thought access is reversed. No supported exact candidate selected.'),
 f('voices','Possible voice hearing',U,'Historical collateral account','P008','HP:0008765'),
 f('laughter','Intermittent laughter without apparent reason',P,'During the historical period described in the focal paragraph','P008 P011',note='Do not infer hallucinations from laughter alone. Absence of an apparent reason does not by itself establish contextual inappropriateness in the focal text.')],
 2:[f('affect','Affective blunting',P,'First presentation; predominant negative-symptom course reported for about six years, individual domain duration not separately established','P002','HP:5200328','SCZTX:0026'),
 f('alogia','Alogia explicitly named by the report',P,'First presentation; individual domain onset not separately established','P002',local='SCZTX:0018',note='Do not equate undefined Poor speech with alogia.'),
 f('avolition','Avolition explicitly named by the report',P,'First presentation; individual domain onset not separately established','P002','HP:0000745'),
 f('reference','Delusion of reference explicitly named by the report',P,'First presentation','P002','HP:0000746','SCZTX:0157',note='HPO general delusion preserves broader category; Delusional perception would add an unsupported mechanism.'),
 f('anhedonia','No obvious anhedonia reported during diagnostic assessment','Report-qualified negative finding: no obvious anhedonia','First presentation','P002','HP:0012154')],
 3:[f('hallucinations','Multimodal hallucinations; individual modalities not specified',P,'Admission; reduced after three months, not necessarily absent','P005 P012','HP:0000738'),
 f('thought','Thought disorder, subtype unspecified',P,'Admission; report describes cessation after three months','P005 P012',note='Do not infer formal/disorganized thinking from an unspecified thought-disorder label.'),
 f('delusion','Delusional beliefs',P,'Admission; decreased intensity after three months','P005 P012','HP:0000746')],
 4:[f('auditory','Auditory hallucinations',P,'Present on admission; improved after four months of the described regimen','P003 P004 P005','HP:0008765'),
 f('visual','Vivid visual hallucinations of parents and dog',P,'Still present after four months despite improvement in other symptoms','P005','HP:0002367'),
 f('visual_later','Visual hallucinations no longer reported at follow-up','Report states remained free of visual hallucinations','Four-month follow-up after rivastigmine; separate from persistent hallucinations in focal paragraph','P007','HP:0002367'),
 f('delusion','Delusions improved after treatment',P,'Improvement after four months; no claim of complete resolution','P005','HP:0000746')],
 5:[f('auditory','Auditory hallucinations',H,'Psychiatric symptom history summarized in focal paragraph','P006','HP:0008765'),
 f('auditory_denial','Verbal hallucinations denied in current episode',D,'Current episode described in supporting paragraph','P007','HP:0008765'),
 f('persecutory','Persecutory delusions',H,'History summarized in focal paragraph','P006','HP:5200415'),
 f('thinking','Disorganized thought processes',H,'History summarized in focal paragraph','P006','HP:0025769'),
 f('depersonalization','Depersonalization',H,'History summarized in focal paragraph; duration unspecified','P006','HP:5200217'),
 f('derealization','Derealization',H,'History summarized in focal paragraph','P006','HP:5200218'),
 f('passivity','Somatic passivity, exemplified by perception of electronic waves',H,'History summarized in focal paragraph','P006',note='Somatic passivity alone does not establish externally controlled actions or a delusion of control.'),
 f('dead','Sense of being dead',H,'History summarized in focal paragraph','P006',note='A reported sense is not sufficient to assert Cotard delusion or a fixed delusional belief.'),
 f('capgras','Capgras delusion involving parents',P,'Reported in history and observed in current episode','P006 P007','HP:5200428'),
 f('pregnancy','Delusion of pregnancy explicitly reported',H,'History summarized in focal paragraph','P006','HP:0000746',note='Do not force pregnancy into the narrower local bodily-change definition.'),
 f('bodily_claim','Report describes a belief of being female and a claim of having breasts',H,'History summarized in focal paragraph','P006',note='Preserve the specific source claim without diagnosing gender identity or inferring bodily change, conviction or mechanism not separately established.')],
 6:[f('persecution','Belief that an agent targets and obstructs the patient',P,'Reported at initial review as longstanding; still reported at follow-up','P005 P007 P010 P012','HP:5200415'),
 f('dream','Firm belief that an external agent manipulates and inserts dream content',P,'Initial review; belief persists at successive reviews and follow-up','P007 P008 P009 P010 P012','HP:0000746',note='General delusion only: do not equate dream content with waking thought insertion, thought control or waking hallucinations.')],
 7:[f('possession','Religious-content possession belief, with fear the jinn would cause suicide after discharge',P,'During hospitalization; still believed possession after imam session, with fewer concerns','P012 P013 P019 P020','HP:5200429',note='No additional generic Delusion row. Preserve cultural and clinical context; religion alone is not evidence of pathology.'),
 f('perspective','Alternation between speaking as self and as the jinn','Observed/reported behavior','During hospitalization interviews','P012',note='Preserve observation without inferring a separate identity disorder or externally controlled action.')],
 8:[f('social','Reduced social engagement compared with earlier functioning',P,'Illness course described in focal paragraph; separate later social improvement','P011 P012 P014 P022','HP:5200310'),
 f('volition','Disturbance of volition with diminished motivation and initiation/persistence described in history',P,'Longitudinal disturbance of volition; initiation/persistence components explicitly described in earlier history, not separately established at every later time','P011 P014','HP:0000745'),
 f('auditory','Auditory hallucinations',P,'Persistent through illness period summarized in focal paragraph','P014','HP:0008765'),
 f('echo','Thought echo',P,'Illness period summarized in focal paragraph','P014','HP:0025778'),
 f('insertion','Thought insertion',P,'Illness period summarized in focal paragraph','P014','HP:0025776'),
 f('delusion','Delusions, subtype unspecified in focal paragraph',P,'Illness period summarized in focal paragraph','P014','HP:0000746')],
 9:[f('auditory','Auditory hallucinations',P,'Admission and inpatient day 1','P016','HP:0008765'),
 f('auditory_denial','Auditory hallucinations denied',D,'Inpatient days 2 and 4; separate from observed response to internal stimuli on day 2','P016','HP:0008765'),
 f('visual','Visual hallucinations',P,'Inpatient day 1','P016','HP:0002367'),
 f('visual_denial','Visual hallucinations denied',D,'Inpatient days 2 and 4','P016','HP:0002367'),
 f('insertion_denial','Thought insertion denied',D,'Inpatient day 4; earlier denial also described at initial assessment','P004 P016','HP:0025776'),
 f('reference_denial','Ideas of reference denied, conviction level not specified',D,'Inpatient day 4; earlier denial at initial assessment','P004 P016',note='Not Delusional perception; local Referential experience imposes a below-delusional-conviction boundary not established by this denial.'),
 f('paranoia_denial','Paranoia symptoms denied',D,'Inpatient days 2 and 4','P016','HP:0011999'),
 f('rtis','Observed responding to internal stimuli','Observer-reported behavior; patient denied auditory/visual hallucinations at that time','Inpatient day 2','P016',note='Do not override patient denial or infer a specific hallucination modality from this observation.'),
 f('laughter','Inappropriate laughter observed','Observer-reported behavior','At admission','P016','HP:0000748')],
 10:[f('social','Social withdrawal',P,'September 2018 clozapine trial','P014',local='SCZTX:0059',note='No prior-norm comparison or diminished desire inferred. Do not reuse this code on eye-contact evidence.'),
 f('affect','Blunted affect',P,'September 2018 clozapine trial','P014','HP:5200328','SCZTX:0026'),
 f('anhedonia','Anhedonia',P,'September 2018 clozapine trial','P014','HP:0012154'),
 f('improvement','Minimal improvement in speech, communication and eye contact',P,'September 2018 clozapine trial','P014',note='Improvement is not resolution; speech subtype and exact eye-contact deficit not established by this sentence alone.'),
 f('eye','Poor eye contact observed',P,'Early 2023 observation','P016','HP:0000817'),
 f('delusion_denial','Delusions denied',D,'September 2018 clozapine trial','P014','HP:0000746'),
 f('perceptual_denial','Perceptual abnormalities denied',D,'September 2018 clozapine trial','P014',note='Do not narrow the scope of this broad denial to hallucinations alone.')]
 }

def parse_hpo(path):
 terms={}
 for block in path.read_text().split('[Term]\n')[1:]:
  if re.search(r'^is_obsolete: true$',block,re.M):continue
  ident=re.search(r'^id: (HP:\d+)$',block,re.M);name=re.search(r'^name: (.+)$',block,re.M)
  if not ident or not name:continue
  definition=re.search(r'^def: "(.*)" \[',block,re.M)
  terms[ident[1]]={'id':ident[1],'label':name[1],'definition':definition[1] if definition else None,'synonyms':re.findall(r'^synonym: "(.*?)" \w+',block,re.M),'parent_labels':re.findall(r'^is_a: HP:\d+ ! (.+)$',block,re.M)}
 return terms

def prepare():
 if OUT.exists():raise ValueError('New version already exists; do not overwrite frozen inputs.')
 judge.verify_frozen(SOURCE)
 packets=judge.jsonl(SOURCE/'judge_inputs.jsonl');keys=judge.jsonl(SOURCE/'private_key_DO_NOT_SEND.jsonl');by_id={p['item_id']:p for p in packets};groups=collections.defaultdict(dict)
 for k in keys:groups[k['paired_unit']][k['condition']]=k
 hpo=parse_hpo(Path('/path/to/home/Downloads/hp.obo'))
 hierarchy=judge.load(ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.json')
 local={n['concept_id']:n for n in hierarchy['stage3']['nodes']}
 definitions={}
 for key in keys:
  for card in by_id[key['item_id']]['data']['available_catalog']:
   ident=key['opaque_id_key'][card['id']]
   definitions[ident]={k:copy.deepcopy(v) for k,v in card.items() if k!='id'}
 for rows in spec().values():
  for r in rows:
   for target in [r['hpo'],r['extension']]:
    if target and target.startswith('HP:'):assert target in hpo;definitions[target]={k:v for k,v in hpo[target].items() if k!='id'}
    elif target:assert target in definitions and target in local
 # Refresh every existing HPO comparison card from the unchanged supplied OBO.
 for ident in list(definitions):
  if ident.startswith('HP:'):
   assert ident in hpo
   definitions[ident]={k:v for k,v in hpo[ident].items() if k!='id'}
 rng=random.Random(20261214);new_packets=[];new_keys=[];audits=[];change_rows=[];total_obs=0
 for number,(old_unit,pair) in enumerate(sorted(groups.items()),1):
  old=by_id[pair['hpo_only']['item_id']];prefix=old['data']['article']['article_id'];unit=f'CINT-{number:03d}'
  targets=sorted(definitions);rng.shuffle(targets);encode={t:f'K{j:03d}' for j,t in enumerate(targets,1)};decode={v:k for k,v in encode.items()}
  catalog=[{'id':encode[t],**copy.deepcopy(definitions[t])} for t in targets]
  rows=spec()[number];total_obs+=len(rows);conditions=['hpo_only','hpo_plus_extension'];rng.shuffle(conditions)
  arm_annotations={};arm_keys={}
  refids={x['reference_id'] for x in old['data']['passages']}
  for cond in conditions:
   annotations=[];private=[]
   for j,r in enumerate(rows,1):
    target=r['hpo'] if cond=='hpo_only' else r['extension'];refs=[prefix+':'+x for x in r['refs']];assert all(x in refids for x in refs),(number,refs)
    ident=f'T{j:03d}'
    annotation={'annotation_id':ident,'proposed_finding':r['label'],'concept_ids':[encode[target]] if target else [],'mapping_status':'coded' if target else 'not_coded','proposed_patient':'Index patient of this publication','proposed_assertion':r['assertion'],'proposed_time':r['time'],'evidence_reference_ids':refs}
    annotations.append(annotation);private.append({'annotation_id':ident,'evidence_id':unit+':'+r['finding_id'],'targets':[target] if target else []})
   arm_annotations[cond]=annotations;arm_keys[cond]=private
  changed=[r['finding_id'] for r in rows if r['hpo']!=r['extension']]
  for version,cond in enumerate(conditions,1):
   ident=f'{unit}-V{version}';p=copy.deepcopy(old);p.pop('packet_sha256',None);p['item_id']=ident
   p['data']['annotations']=arm_annotations[cond];p['data']['available_catalog']=catalog
   permitted=[encode[t] for t in targets if cond=='hpo_plus_extension' or t.startswith('HP:')]
   p['data']['permitted_concept_ids']=permitted
   p['data']['catalog_coverage']='Shared candidate comparison catalog with supplied definitions. Permitted concept IDs specify which candidates may be selected for this submission. The catalog is not a clinical reference standard or an exhaustive ontology search.'
   p['data']['completeness_target']='Source-supported positive/negative symptom distinctions in the focal paragraph; supporting passages clarify context only. Distinguish retained source text from coded representation. Empty concept_ids records a retained but uncoded observation, not a successful semantic mapping.'
   p['packet_sha256']=judge.digest(p);new_packets.append(p)
   new_keys.append({'item_id':ident,'condition':cond,'paired_unit':unit,'source_paired_unit':old_unit,'article_id':prefix,'paragraph_id':old['data']['focal_paragraph_id'],'annotations':arm_keys[cond],'opaque_id_key':decode,'evidence_ids':[x['evidence_id'] for x in arm_keys[cond]]})
  audits.append({'paired_unit':unit,'source_paired_unit':old_unit,'article_id':prefix,'paragraph_id':old['data']['focal_paragraph_id'],'baseline_annotations':len(rows),'extended_annotations':len(rows),'has_representation_changes':bool(changed),'changed_findings':changed,'reviewed_findings':rows,'previous_baseline_annotations':pair['hpo_only']['annotations'],'previous_extended_annotations':pair['hpo_plus_extension']['annotations']})
  for r in rows:change_rows.append([unit,prefix,old['data']['focal_paragraph_id'],r['finding_id'],r['label'],r['assertion'],r['time'],'; '.join(prefix+':'+x for x in r['refs']),r['hpo'] or 'NOT_CODED',r['extension'] or 'NOT_CODED',r['note']])
 rng.shuffle(new_packets);OUT.mkdir(parents=True);judge.write_jsonl(OUT/'judge_inputs.jsonl',new_packets);judge.write_jsonl(OUT/'private_key_DO_NOT_SEND.jsonl',new_keys);judge.dump(OUT/'construction_audit_PRIVATE.json',audits)
 instructions=(SOURCE/'instructions.txt').read_text()
 start=instructions.index('Each paired submission is supplied the SAME comparison catalog')
 end=instructions.index('\nFor C4 separate',start)
 instructions=instructions[:start]+'''Every submission has the same shared comparison catalog for its pair. The data field permitted_concept_ids specifies the candidates permitted for the current submission. For C2, consider specificity among permitted candidates only; do not lower a score merely because a more specific candidate outside that permitted set exists. Do not infer that a larger permitted set or the origin of a definition makes a submission better. Candidate definitions are supplied claims, not adjudicated truth. A reported clinician label supports only its explicitly reported meaning and does not establish additional unreported mechanisms or attributes.

An annotation with mapping_status not_coded and empty concept_ids preserves a source observation without asserting a concept mapping. Assess its finding, assertion, time and attribution against the source, but do not count it as successfully coded. Report distinctions that cannot adequately be coded with permitted candidates separately from unsupported claims or omissions. Do not force a candidate mapping when the text does not justify it. For C4 distinguish information retained only in source-faithful text from information encoded in a selected concept. Distinguish patient-reported assertions from independently observed findings and assess only the mechanisms and temporal changes established by the source. Apply the same evidentiary principles to all submissions.''' + instructions[end:]
 (OUT/'instructions.txt').write_text(instructions);judge.dump(OUT/'rubrics.json',judge.load(SOURCE/'rubrics.json'))
 judge.write_jsonl(OUT/'human_scores_blank.jsonl',[{'item_id':p['item_id'],'criterion':c,'status':'pending','score':None,'note':''} for p in new_packets for c in p['criteria']]);(OUT/'previews').mkdir()
 for p in new_packets:(OUT/'previews'/(p['item_id']+'.md')).write_text('# '+p['item_id']+'\n\n```json\n'+json.dumps(p,ensure_ascii=False,indent=2)+'\n```\n')
 with (OUT/'C_v04_Reviewed_Mappings_PRIVATE.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['Pair','Article','Focal_paragraph','Finding_ID','Finding','Assertion','Time','Evidence_references','HPO_only_target','HPO_plus_extension_target','Review_reason']);w.writerows(change_rows)
 summary={'paragraph_pairs':len(audits),'judge_inputs':len(new_packets),'reviewed_observations_per_arm':total_obs,'pairs_with_representation_changes':sum(a['has_representation_changes'] for a in audits),'findings_with_representation_changes':sum(len(a['changed_findings']) for a in audits),'hpo_only_coded_observations':sum(bool(r['hpo']) for a in audits for r in a['reviewed_findings']),'extension_coded_observations':sum(bool(r['extension']) for a in audits for r in a['reviewed_findings']),'api_calls_made':0}
 judge.dump(OUT/'construction_summary.json',summary)
 manifest={'protocol_version':'0.4-source-reviewed-integrated-C','created_utc':datetime.now(timezone.utc).isoformat(),'counts':{'C':20},'case_publications':10,'focal_case_paragraphs':10,'api_calls_made':0,'case_conditions':'HPO-only versus HPO plus local concepts under a fixed integrated annotation policy; same reviewed findings and contexts, one primary code per observation.','construction_rule':'Source-reviewed development curation after v0.3 feedback; no previous numerical scores consumed. Findings are shared, primary codes differ only where a source-supported local representation was selected. Empty code lists retain uncoded evidence. Not independently clinically adjudicated.','source_packet_sha256':judge.file_hash(SOURCE/'judge_inputs.jsonl'),'source_hpo_sha256':judge.file_hash(Path('/path/to/home/Downloads/hp.obo')),'builder_sha256':judge.file_hash(Path(__file__))}
 for file,key in [('judge_inputs.jsonl','packet_file_sha256'),('instructions.txt','instructions_sha256'),('rubrics.json','rubrics_sha256'),('private_key_DO_NOT_SEND.jsonl','private_key_sha256')]:manifest[key]=judge.file_hash(OUT/file)
 judge.dump(OUT/'manifest.json',manifest);judge.verify_frozen(OUT)
 print(json.dumps(summary,indent=2))
if __name__=='__main__':prepare()
