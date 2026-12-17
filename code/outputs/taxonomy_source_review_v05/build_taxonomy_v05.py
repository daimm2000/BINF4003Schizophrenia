from pathlib import Path
import json,csv,copy,collections,re,hashlib
from pypdf import PdfReader
import xml.etree.ElementTree as ET
ROOT=Path('/path/to/project/code');OUT=ROOT/'outputs/taxonomy_source_review_v05';OLD=ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.json'
old=json.loads(OLD.read_text());nodes=copy.deepcopy(old['stage3']['nodes']);by={n['concept_id']:n for n in nodes};date='2026-12-13'
sources=copy.deepcopy(old['definition_audit_v04']['sources'])
sources.update({
 'DP22':{'title':'Delusional Perception Revisited','authors':'Nielsen KM, Nordgaard J, Henriksen MG','year':2022,'journal':'Psychopathology','volume_pages':'55(6):325–334','doi':'10.1159/000524642','url':'https://karger.com/psp/article/55/6/325/826625/Delusional-Perception-Revisited','type':'Conceptual journal review; describes competing models','checked_sections':['Abstract','The Phenomenon of Delusional Perception','Two Models of Delusional Perception / The Two-Link Model'],'access':'Publisher full text inspected'},
 'LANG23':{'title':'Linguistic findings in persons with schizophrenia—a review of the current literature','authors':'Ehlen F, Montag C, Leopold K, Heinz A','year':2023,'journal':'Frontiers in Psychology','doi':'10.3389/fpsyg.2023.1287706','url':'https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1287706/full','type':'Journal review; corroborates clinical language distinctions, not a diagnostic standard','checked_sections':['Introduction','Box 1: language-specific clinical scales','Conclusion'],'access':'Publisher full text inspected'},
 'SEX24':{'title':'The Diagnostic Spectrum of Sexual Hallucinations','authors':'Blom JD, van Veen RJB, van Rooijen EHC, Slotema CW','year':2024,'journal':'Harvard Review of Psychiatry','volume_pages':'32(1):1–14','doi':'10.1097/HRP.0000000000000388','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC11449261/','type':'Systematic clinical review across diagnoses and sensory modalities','checked_sections':['Abstract','Phenomenology','Schizophrenia Spectrum Disorders'],'access':'PMC full text inspected'},
 'PERCEPT25':{'title':'Perceptual Disturbances and Disorders in the ICD-11: An Overview and a Proposal for Systematic Classification','authors':'Langguth B, Landgrebe M, De Ridder D','year':2025,'journal':'Brain Sciences','volume_pages':'15(1):81','doi':'10.3390/brainsci15010081','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC11763469/','type':'Journal review of ICD-11 categories; does not validate project edges','checked_sections':['5.1 Visual','5.5 Gustatory/Olfactory','5.6 Hypnagogic and Hypnopompic Hallucinations'],'access':'PMC full text inspected'},
 'ECHO19':{'title':'Hallucinations Beyond Voices: A Conceptual Review of the Phenomenology of Altered Perception in Psychosis','year':2019,'journal':'Schizophrenia Bulletin','volume_pages':'45(Suppl 1):S67 onwards','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC6357976/','pmid':'30715544','type':'Conceptual journal review; indexed corroboration of audible-thought meaning','checked_sections':['Indexed passage discussing thought echo / audible thoughts'],'access':'Indexed passage verified; full-text open blocked. Cached DI-PAD manual remains primary definition support.'}
})
for id,s in sources.items():
 s['reviewed_on']=date;s.pop('cache_sha256',None)
 if id in ['WHO24','WHO92','EPA21','APA18','DIPAD','ROB18']:s['access']='Existing source cache rechecked; source link re-identified where applicable'
# Minimal semantic changes with explicit source selection. No new clinical nodes.
patches={
 '0001':("A belief that is demonstrably untrue or unshared by others, held with strong conviction and resistant to contrary experience or evidence, although brief modification may occur; it is not ordinarily accepted within the person's culture or subculture.",'Preserve WHO alternatives and brief susceptibility; do not require independently proven falsity in every case.','A-001; WHO24 MB26.0'),
 '0013':("In the project's two-link operationalization, a genuine perception is itself given a delusional meaning; the assigned significance concerns that particular perception rather than a sensory event occurring without a stimulus.",'Select and name the two-link model; a real event merely mentioned alongside a delusion is insufficient.','A-002; DP22 Two-Link Model'),
 '0014':("An experience that one's feelings are controlled by another person or external force instead of being under one's own control, with or without an accompanying delusional explanation.",'Add the source distinction between subjective control experience and explanatory belief.','A-010; WHO24 MB26.1'),
 '0015':("An experience that one's actions or bodily behavior are controlled by another person or external force instead of being under one's own control, with or without an accompanying delusional explanation.",'Apply the same umbrella-source qualification to the parallel action component.','WHO24 MB26.1; C passivity/control error analysis'),
 '0017':("Reduced initiation and persistence of goal-directed activity due to diminished motivation to undertake or continue that activity.",'Use EPA attribution rather than mere coexistence; retain observed initiation/persistence separately.','EPA21 Box 1'),
 '0053':("Reduced spontaneous initiation of goal-directed activities.",'Keep an observation definition cause-neutral; a single behavior does not establish motivation.','EPA21 Box 1 component; indicator-model clarification'),
 '0054':("Reduced continuation or sustained pursuit of goal-directed activities after they have begun.",'Remove an implied requirement to first establish motivational impairment.','EPA21 Box 1 component; indicator-model clarification'),
 '0057':("Reduced social interaction due to a diminished drive to form and maintain relationships with others.",'Restore the source attribution rather than mere association.','A-007; EPA21 Box 1'),
 '0058':("Reduced desire or motivational drive to seek or maintain social relationships.",'Separate drive from behavioral frequency; reduced seeking behavior alone is insufficient.','EPA21 Box 2 and SDS discussion'),
 '0060':("Reduced or absent visible facial movement or variation that normally communicates emotion.",'Include the expressionless-face endpoint without inferring whole-domain flattening.','A-006; EPA21 Boxes 1 and 2'),
 '0112':("An interpretation that random or coincidental events have particular and unusual personal significance, without delusional intensity.",'Match WHO random/coincidental scope; conviction missing is unknown, not evidence of subdelusional intensity.','A-009; WHO24 MB26.8'),
 '0120':("An auditory hallucination in which the person hears their own thoughts spoken aloud while thinking them or shortly afterward.",'Make the defined auditory character explicit and permit a more specific parent.','DI-PAD item 49; ECHO19 indexed corroboration'),
 '0128':("A religious delusion whose content assigns the person a religious identity or status that other members of the person's religious group do not accept as possible.",'Align the exact acceptance boundary with the chosen religious parent.','B-003; WHO24 MB26.08 and WHO92 F20(d)'),
 '0159':("A delusion in which the person believes they have a special or exceptionally important mission or task.",'Remove unsupported mandatory assignment; keep a composed local subtype and do not assume grandiosity.','A-003; WHO92 F20.0 named example'),
 'SOCIAL':("A clinical finding concerning the reported or observed amount or pattern of interpersonal engagement and contact.",'Reported history is eligible; organizational class is not a domain grouping.','B-007; local organization with WHO24 MB23.Q'),
 'RELIGIOUS':("A delusion involving religious or spiritual themes that other members of the person's religious group do not accept as possible.",'Use one explicit WHO acceptance convention in parent and child.','WHO24 MB26.08; B-003')}
changes=[]
for key,(definition,why,evidence) in patches.items():
 n=by['SCZTX:'+key];changes.append({'concept_id':n['concept_id'],'field':'clinical_definition','before':n['clinical_definition'],'after':definition,'reason':why,'basis':evidence});n['clinical_definition']=definition
# Targeted operational notes are local annotation rules, not additional clinical axioms.
notes={
'0001':'Use an explicitly reported clinical delusion label at its reported granularity; when independently interpreting narrative, assess conviction, response to counterevidence and cultural context. Unusual content or unavailable corroboration alone is insufficient. Unknown information is not evidence against a defining feature.',
'0002':'Separate hallucination from illusion and dream content; do not infer modality, external location, insight loss or causal diagnosis from the general label.',
'0003':'Unspecified thought disorder does not establish disorganized/formal thinking. Speech disorganization can support it; rapid thought alone cannot.',
'0004':'Grossly is the retained local severity qualifier, not a numeric guideline threshold. Eccentricity, aggression or unusual posture alone does not establish this class.',
'0007':'Includes verbal and nonverbal sound. A vague possible voice report retains uncertainty; sleep-confined events are not forced into this class.',
'0008':'Requires a hallucination-like bodily experience rather than a belief about the body; do not equate somatic passivity or any unexplained sensation with this class.',
'0009':'Outside removal of the person’s thoughts is required; abrupt stopping alone is thought blocking, not withdrawal.',
'0010':'External insertion of thoughts is required; unwanted thoughts or dreaming alone are insufficient.',
'0012':'Direction is the person’s own thoughts becoming accessible to others. Reporting access to other people’s thoughts is not this concept.',
'0013':'Supported when the specific genuine perception and its delusional significance are documented; unclear if either is missing. This selects Schneider’s two-link model rather than claiming consensus across all accounts. Sudden onset and referential content are common contextual features, not universal requirements in this local definition.',
'0014':'Applies to feelings experienced as controlled, not merely ordinary emotional influence. Delusional explanatory belief is optional and separately coded; distinguish feelings from actions or thoughts.',
'0015':'A report of somatic passivity or electronic waves does not by itself establish control over actions. Experience and explanatory delusion are separate.',
'0016':'Absence or near absence concerns observable expression, not absence of subjective emotion. Do not infer whole-domain flatness from the face alone.',
'0017':'Observed low activity or reduced initiation alone does not establish diminished motivation or the whole domain. Do not infer a primary negative cause.',
'0018':'EPA operationalization retains speech quantity and spontaneous elaboration as separately observable components. A reduced quantity observation alone does not establish the full construct from narrative. A clinician’s explicit alogia label is retained as a reported label; unassessed elaboration remains unknown. Do not adopt an unsupported and/or sufficiency rule.',
'0019':'Record anticipated and experienced pleasure separately when specified; an unspecified domain label does not establish both subtypes.',
'0022':'Adequate quantity with impoverished informational content is distinct from reduced word output. APA provides the precise glossary definition; LANG23 corroborates use as a clinical language finding, not every defining phrase.',
'0025':'Suspiciousness does not itself establish a fixed persecutory delusion; actual threat or cultural context requires separate review.',
'0026':'This node explicitly uses the EPA/NIMH-MATRICS domain sense. WHO MB24.61 separately uses severe reduction short of flat affect; it is a contrasting convention, not a second identical definition. Record source and stated severity. Do not impose a numeric cutoff or a one-channel sufficiency rule, or automatically convert flat/constricted/restricted labels into this node.',
'0039':'Requires an auditory voice giving an instruction. It does not establish compliance, intent, dangerousness or an actual external speaker.',
'0053':'Record the observed initiation difficulty; the text must separately support motivation before coding avolition.',
'0054':'Record persistence difficulty without assuming cause, volition or diagnostic persistence.',
'0055':'Requires diminished pleasure during an activity or recalled actual experience; expected effort or low activity alone is insufficient.',
'0056':'Requires diminished anticipated pleasure; distinguish motivation, effort and later experienced pleasure.',
'0057':'A source must link reduced interaction to reduced social drive to infer the full construct from observations. If the link is unreported, record drive/interaction separately and keep the construct uncertain. A reported clinical label remains attributed to its source. No inference of primary/secondary cause follows.',
'0058':'Desire/drive can remain intact despite avoidant behavior or limited opportunity. Reported isolation alone does not establish this finding.',
'0059':'Behavioral interaction is separate from desire and eye contact. Do not map an eye-contact-only finding here. Comparison with a documented personal prior norm is required only by specific HPO candidates, not by every source use of social withdrawal.',
'0060':'A neutral facial expression in one short observation does not establish a reduction. Facial reduction or absence alone does not establish blunted or flat affect overall.',
'0061':'Requires reduced emotional modulation/prosody, not merely low volume, articulation difficulty or fewer words.',
'0062':'Requires gestures that convey emotion; do not equate every co-speech or motor gesture abnormality with this indicator.',
'0063':'Word amount only; it does not establish content poverty, reduced elaboration, aphasia or complete alogia.',
'0064':'Unprompted expansion is distinct from quantity and information quality. An unassessed component is unknown, not absent.',
'0065':'Uses the deficit-syndrome feature description cited in EPA Box 2. Do not import the syndrome’s duration/etiology criteria into this feature or silently equate it with WHO constricted affect.',
'0066':'Subjectively experienced emotional intensity/range is distinct from facial or vocal expression. Flat appearance alone is insufficient.',
'0067':'Source-derived interest feature, not an assertion of anhedonia or lack of social drive; do not import deficit-syndrome diagnostic requirements.',
'0068':'Source-derived purpose/drive feature; document the goal and motivational aspects actually stated rather than treating inactivity as sufficient.',
'0082':'Abrupt interruption does not imply an outside agent removing thoughts. Silence alone with no mental-flow information remains insufficient.',
'0112':'Below-delusional intensity must be supported, not inferred from silence about conviction. An unqualified denial of ideas of reference does not establish which conviction-qualified subtype was assessed.',
'0120':'Requires hearing one’s own thoughts, not silent repetition, hearing other people’s thoughts, thought insertion or external control. Auditory parent is a local source-guided placement, not a published ontology assertion.',
'0121':'Requires a delusional conviction of external control. A control-like subjective experience without established belief is not automatically this class.',
'0124':'Requires voice commentary on the person or their activity; hostile or second-person speech alone does not suffice.',
'0125':'Requires voices discussing the person with one another; do not infer multiple speakers from unspecified voices.',
'0128':'Inherits general Delusion and the chosen Religious delusion boundary. Religious identity alone is not a symptom; inflated status may overlap grandiosity but is not required for all religious identity themes.',
'0129':'Locally composed from a historical diagnostic example, not an independently standardized subtype. Political belief, activism or disagreement is not evidence of delusion.',
'0130':'A historical content-based subtype. An unusual talent claim, aspiration or real achievement is insufficient without delusional status.',
'0133':'Uses WHO’s unreasonable-belief, subdelusional sense. The same source describes another usage for plausible/conventional but dominating ideas; do not silently merge those usages.',
'0135':'Requires organizational incomprehensibility; language mismatch, hearing difficulty and articulation alone are insufficient. Speech manifestation does not automatically prove a specific thought cause.',
'0137':'Distinguish idiosyncratic invented/repurposed words from shared cultural usage, technical vocabulary and creative language.',
'0144':'Uses the transdiagnostic ROB18 reduction-in-goal-directed-activity construct. WHO MB24.4 uses an indifference/feeling-interest description and is not an identical definition. Do not infer motivation, schizophrenia-specificity, full syndrome duration or causal exclusions from the single finding.',
'0156':'Requires delusional conviction; actual victimization or ordinary mistrust is insufficient.',
'0157':'Referential delusion does not require a genuine perception being given a delusional interpretation. Keep that mechanism distinct from Delusional perception.',
'0158':'A local subtype composed from grandiose-delusion meaning and the historical exalted-birth example. No claim of a separate WHO glossary class.',
'0159':'An ordinary aspiration, religious mission or merely stated task does not establish a delusion. Assignment by another agent and grandiosity are not universal requirements. Keep under Delusion; review co-occurring themes without automatic parent propagation.',
'0160':'Requires a delusional claim of bodily change, not merely any somatic delusion, pregnancy label, sensory experience or gender identity. Preserve actual bodily facts and source context.',
'0161':'Ordinary jealousy, insecurity or established infidelity does not establish delusional conviction.',
'0162':'Threat content does not prove an actual threat, compliance or command content.',
'0163':'Nonverbal means sound without spoken words, not absence of sound. Differentiate tinnitus or real environmental noise as the source permits.',
'0164':'Distinguish hallucinated odor from misinterpretation of a real odor or a belief about emitting odor.',
'0165':'Distinguish hallucinated taste from distorted taste with a stimulus or an actual unusual taste.',
'0166':'Differentiate illusion and sleep-confined experiences; the person’s own denial and independent observations remain separate.',
'0167':'This is specifically the internal somatic subset. Sexual hallucinations can also be tactile, visual or auditory; the general sexual-hallucination label does not prove somatic modality. Do not recode actual sexual contact/harm or gender identity as hallucination.'}
extra_sources={'0013':[('DP22','The Two-Link Model; compare the alternative One-Link Model')],'0022':[('LANG23','Introduction; Box 1; Conclusion')],'0120':[('ECHO19','Indexed discussion of thought echo / audible thoughts')],'0167':[('SEX24','Phenomenology; Schizophrenia Spectrum Disorders')], '0002':[('PERCEPT25','Definition discussion of hallucinations and illusions')],'0164':[('PERCEPT25','5.5 Gustatory/Olfactory')],'0165':[('PERCEPT25','5.5 Gustatory/Olfactory')],'0166':[('PERCEPT25','5.1 Visual')]}
who24=json.loads((OUT/'WHO24_rechecked_pages.json').read_text());pdf92=PdfReader(ROOT/'outputs/hierarchy_definition_review_v04/sources/WHO_ICD10_CDDG_1992.pdf');dipad=PdfReader(ROOT/'outputs/hierarchy_definition_review_v04/sources/DI_PAD_2009.pdf')
search_records={t['concept_id']:{'query':t['query'],'batch_file':f.name} for f in OUT.glob('search_batch_*.json') for t in json.loads(f.read_text())['terms']}
# First batch used equivalent manually expanded queries; preserve the actual query instead.
first=json.loads((OUT/'search_batch_00.json').read_text())
for t,q in zip(first['terms'],first['actual_queries']):search_records[t['concept_id']]['query']=q
for n in nodes:
 key=n['concept_id'].split(':')[1];prev=n['definition_review_v04'];locators=copy.deepcopy(prev['sources']);prior_type=n['definition_evidence'];is_local=prior_type in ['Local organizational definition','Local clinical grouping definition']
 if key=='0013':prior_type='Journal-backed two-link operational definition'
 if key=='0026':locators=[s for s in locators if s['source_id']=='EPA21']
 if key=='0144':locators=[s for s in locators if s['source_id']=='ROB18']
 for source,section in extra_sources.get(key,[]):locators.append({'source_id':source,'section':section})
 checks=[]
 for loc in locators:
  source=loc['source_id'];check=''
  if source=='WHO24':
   page=str(loc['printed_page']);text=who24.get(page,'');code=re.search(r'MB\d+(?:\.[A-Za-z0-9]+)?|6A25(?:\.[01])?',loc['section']);check='Printed page re-read; locator code present' if code and code[0] in text else 'Printed page re-read; contextual/source grouping support'
  elif source=='WHO92':
   p=loc.get('pdf_page');check='Cached original diagnostic section and named example rechecked; not a standalone subtype definition'
   if p:assert 1<=p<=len(pdf92.pages)
  elif source=='EPA21':check='Cached full-text Box 1/Box 2 and surrounding assessment discussion rechecked'
  elif source=='DIPAD':check='Cached interview-manual definition checked; not a journal or guideline'
  elif source=='ROB18':check='Cached consensus Criterion A and source divergence rechecked; full diagnostic criteria not imported'
  elif source=='APA18':check='Professional dictionary definition retained; not relabeled a clinical guideline'
  elif source=='LOCAL':check='Local organizational specification; external literature motivates the grouping but does not define this exact node'
  elif source=='HPO26':check='Ontology candidate is not independent clinical support; supplemented by journal review for this concept'
  else:check=sources[source]['access']
  checks.append({**loc,'url':sources[source].get('url'),'source_type':sources[source]['type'],'check':check})
 # Profile is critical: source component/exemplar support is not a direct external definition.
 if is_local:profile='Local organizational/grouping definition; external thematic rationale only'
 elif prior_type=='Source-grounded clinical definition':profile='Clinical definition supported by a cited diagnostic glossary, guideline, consensus or professional glossary'
 elif prior_type=='Source-derived component definition':profile='Locally separated observation/component supported within a broader source definition; separate class not externally validated'
 elif prior_type=='Source-composed subtype definition':profile='Local composed subtype using a source parent plus named content/example; exact standalone definition not established'
 else:profile='Journal-backed selected conceptual model; alternate accounts explicitly retained as a limitation'
 coding=notes.get(key,prev['boundary_note'])
 if is_local:coding+=' This node is an organizational or grouping construct, not an additional diagnosis or directly annotatable independent symptom. External support concerns clinical themes, not validation of the local label or every edge.'
 review={'review_date':date,'definition':n['clinical_definition'],'definition_type':prior_type,'support_profile':profile,'source_checks':checks,'external_search':search_records[n['concept_id']],'coding_and_boundary_note':coding,'supported_rule':'Accept an explicitly attributed clinical label at its reported granularity or evidence satisfying the defining meaning; preserve patient, source, time and assertion.','unsupported_rule':'Reject a candidate code when the source contradicts its defining meaning; keep the source observation if useful.','unclear_rule':'Missing defining information remains unknown; retain broader or uncoded source text instead of forcing a specific match.','human_review':'Not independently clinically adjudicated','hpo_alignment_status':'Inherited v0.3/v0.4 candidate, not newly adjudicated; definition changes may require alignment re-review'}
 if key=='0026':review['contrasting_source_convention']={'source_id':'WHO24','section':'MB24.61–62','printed_page':689,'note':'WHO severe-versus-flat distinction differs from chosen EPA domain convention; not silently merged.'}
 if key=='0144':review['contrasting_source_convention']={'source_id':'WHO24','section':'MB24.4','printed_page':688,'note':'WHO indifference description differs from the chosen ROB18 quantitative goal-directed-activity convention.'}
 n['definition_evidence']=prior_type;n['definition_review_v05']=review;n['state']='Revised source-reviewed candidate; independent clinical validation pending'
# Keep all prior edge decisions; supersede/defer only three overbroad/unsupported direct placements.
edges=copy.deepcopy(old['stage3']['edge_reviews']);edge_changes=[]
reparents=[('SCZTX:0013','SCZTX:CONTENT','SCZTX:0001','Superseded','DP22 explicitly describes delusional perception as a primary delusion in the selected two-link account; use the narrower Delusion parent.','DP22 The Two-Link Model; WHO24 general Delusion'),('SCZTX:0120','SCZTX:PERCEPT','SCZTX:0007','Superseded','The operational definition explicitly requires an auditory hallucination of own thoughts; move to Auditory hallucination.','DI-PAD item 49; ECHO19 indexed corroboration'),('SCZTX:0144','SCZTX:MOTIVE','SCZTX:ROOT','Defer','ROB18 explicitly replaces motivation with observable goal-directed activity. This construct does not entail the narrower motivational-drive wording of the local parent in every case.','ROB18 Section 3.2 Criterion A; Table 1')]
for subject,prior,parent,decision,reason,basis in reparents:
 e=next(e for e in edges if e['subject']==subject and e['relation']=='is_a' and e['object']==prior and e['decision']=='Retain candidate');e['decision']=decision;e['review_v05_reason']=reason
 new={'subject':subject,'relation':'is_a','object':parent,'decision':'Retain candidate','basis':basis,'rationale':reason,'your_decision':None,'introduced_in':'0.5'};edges.append(new);edge_changes.append({'subject':subject,'before_parent':prior,'after_parent':parent,'previous_edge_decision':decision,'reason':reason})
for e in edges:
 e['review_v05_status']='Source/definition consistency review; not formal proof or expert validation'
 if e['relation']=='has_indicator':e['semantics_note']='Non-entailing link from a domain construct to an observable feature; some features derive from definitional components. Does not assert sufficiency, necessity in every record, causal direction, temporal persistence or automatic patient-level inference.'
 elif e['relation']=='member_of':e['semantics_note']='Membership in a local retrieval/clinical-domain view; not is_a, a diagnosis, or proof that every observation is a primary psychotic symptom.'
 else:e['semantics_note']='Candidate type-of relation between clinical finding classes under the chosen definitions. Organizational classes are defined finding classes, not merely named folders.'
retained=[e for e in edges if e['decision']=='Retain candidate'];parents=collections.defaultdict(list)
for e in retained:
 if e['relation']=='is_a':parents[e['subject']].append(e['object'])
def paths(node,trail=()):
 if node in trail:raise ValueError('Cycle: '+str(trail+(node,)))
 if not parents[node]:return [[node]]
 return [p+[node] for parent in parents[node] for p in paths(parent,trail+(node,))]
allpaths=[p for n in nodes for p in paths(n['concept_id']) if p[0]=='SCZTX:ROOT'];maxdepth=max(map(len,allpaths));longest=[p for p in allpaths if len(p)==maxdepth]
assert len(nodes)==78 and len({n['concept_id'] for n in nodes})==78
assert len(retained)==96 and len({(e['subject'],e['relation'],e['object']) for e in edges})==len(edges)
for e in edges:assert e['subject'] in by and e['object'] in by
for n in nodes:n['is_a_parents_v05']=parents[n['concept_id']]
metrics={'node_count':78,'original_clinical_targets':61,'additional_categories':17,'retained_relation_count':len(retained),'retained_relation_types':dict(collections.Counter(e['relation'] for e in retained)),'relation_decision_counts':dict(collections.Counter(e['decision'] for e in edges)),'max_is_a_levels_including_root':maxdepth,'max_is_a_edge_depth':maxdepth-1,'root_reachable_nodes':len({p[-1] for p in allpaths}),'node_definitions_reworded':len(changes),'direct_placements_revised':len(edge_changes),'individually_searched_nodes':len(search_records),'definition_type_counts':dict(collections.Counter(n['definition_evidence'] for n in nodes)),'historical_hpo_direct_close_targets':25,'historical_hpo_matching_denominator':61,'hpo_alignment_note':'Historical candidate counts only; no new v0.5 matching-rate claim.'}
result={'version':'0.5','date':date,'title':'Schizophrenia source-reviewed taxonomy revision','status':'Candidate revision informed by source review and prior LLM feedback; not an independently validated final ontology','prior_taxonomy_path':str(OLD),'scope':'61 retained clinical targets plus 17 clinical/organizational categories. No newly added node. Patient observations and context remain in a separate annotation model.','metrics':metrics,'relation_semantics':{'is_a':'A candidate type-of clinical-finding relation; every child instance should satisfy the chosen parent definition. No automated proof is claimed.','has_indicator':'Domain-to-observable-feature link; no automatic reverse inference. Distinguish a definitional component from sufficient diagnostic evidence.','member_of':'Membership in a local clinical retrieval grouping; not subtype inheritance.'},'sources':sources,'nodes':nodes,'relations':retained,'edge_reviews':edges,'definition_changes':changes,'placement_changes':edge_changes,'longest_is_a_paths':longest,'prior_hpo_alignment_snapshot':{'metrics':old['metrics'],'status':'Inherited candidate decisions; revised definitions require selective re-review. Not an updated full-HPO crosswalk.'},'evaluation_compatibility':{'A_B':'Existing scores evaluate frozen v0.4 samples, not these revised definitions/placements.','C_v03':'Preserved additive-bundle results and errors. C mapping errors do not automatically imply definition errors.','C_integrated_v04':'Already frozen input packets retain v0.4 taxonomy cards; no API results currently found. Do not edit them in place or report a later score as v0.5 validation.'},'review_limits':['78 individual web queries are a targeted search, not a systematic review or proof of absence.','Some exact local labels only have component, historical-example or organizational rationale support.','LLM feedback was adjudicated against sources, not accepted by score or model vote.','Independent clinical review, annotation adjudication and fresh external evaluation remain outstanding.']}
(OUT/'Schizophrenia_Taxonomy_v0.5.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (OUT/'Taxonomy_Nodes_Definitions_Sources_v0.5.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Concept_ID','Label','Kind','Definition_v05','Definition_type','Support_profile','Sources_and_locators','Source_URLs','Coding_boundary','is_a_parents','Inherited_HPO_ID','Inherited_HPO_relation','HPO_review_status','Your_review'])
 for n in nodes:
  r=n['definition_review_v05'];a=n.get('hpo_alignment') or {};w.writerow([n['concept_id'],n['label'],n['kind'],n['clinical_definition'],r['definition_type'],r['support_profile'],'; '.join(s['source_id']+': '+s['section']+(f"; printed p.{s['printed_page']}" if s.get('printed_page') else '') for s in r['source_checks']),'; '.join(dict.fromkeys(s['url'] for s in r['source_checks'] if s['url'])),r['coding_and_boundary_note'],'; '.join(n['is_a_parents_v05']),a.get('id'),a.get('relation'),r['hpo_alignment_status'],''])
with (OUT/'Taxonomy_Edge_Review_v0.5.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Subject','Relation','Object','Decision','Basis','Rationale','v05_reason','Semantics','Your_review'])
 for e in edges:w.writerow([e['subject'],e['relation'],e['object'],e['decision'],e['basis'],e['rationale'],e.get('review_v05_reason',''),e['semantics_note'],''])
md=['# Schizophrenia Taxonomy v0.5 — source review and revision\n\nCandidate revision; not independent clinical validation. The prior v0.4 JSON/XLSX and frozen LLM inputs remain unchanged.\n\n## Inventory and structural checks\n\n'+json.dumps(metrics,ensure_ascii=False,indent=2).join(['```json\n','\n```\n'])+'\n## Definition changes\n\n| ID | Label | Why |\n|---|---|---|\n']
for c in changes:md.append(f"| {c['concept_id']} | {by[c['concept_id']]['label']} | {c['reason']} |\n")
md.append('\n## Parent-placement changes\n')
for c in edge_changes:md.append(f"\n- **{by[c['subject']]['label']}**: {by[c['before_parent']]['label']} → {by[c['after_parent']]['label']}. {c['reason']}\n")
md.append('\n## All 78 term definitions and source decisions\n\nSupport profiles distinguish direct definitions, local components, composed subtypes and organizational rationale. A reference does not automatically validate the class or its edges.\n')
for n in nodes:
 r=n['definition_review_v05'];md.append(f"\n### {n['label']} — {n['concept_id']}\n\n**Definition:** {n['clinical_definition']}\n\n**Support:** {r['support_profile']}\n\n**Sources:**\n")
 for s in r['source_checks']:
  source=sources[s['source_id']];title=s['source_id']+' — '+source['title'];link=f'[{title}]({s["url"]})' if s['url'] else title;loc=s['section']+(f"; printed p.{s['printed_page']}" if s.get('printed_page') else '')+(f"; PDF page {s['pdf_page']}" if s.get('pdf_page') else '');md.append(f'\n- {link}. {loc}. {s["check"]}.\n')
 md.append(f"\n**Boundary/coding:** {r['coding_and_boundary_note']}\n\n**Parents:** "+('; '.join(by[x]['label'] for x in n['is_a_parents_v05']) or 'None in the is_a hierarchy')+'.\n')
 if 'contrasting_source_convention' in r:md.append('\n**Source difference:** '+r['contrasting_source_convention']['note']+'\n')
 md.append(f"\n**Search:** `{r['external_search']['query']}`. Search log: {r['external_search']['batch_file']}.\n")
md.append('\n## Limits\n\n'+'\n'.join('- '+x for x in result['review_limits'])+'\n\nExisting A/B and C scores must remain labeled with their original input/taxonomy versions. The v0.4 integrated C inputs were not silently updated.\n')
(OUT/'Schizophrenia_Taxonomy_v0.5.md').write_text(''.join(md))
(OUT/'verification_report.json').write_text(json.dumps({'passed':True,'metrics':metrics,'checks':['All 78 original IDs retained; no new node.','All 78 nodes have an individual logged search and explicit source-support profile.','96 retained typed relations have valid endpoints and no duplicate triple.','is_a graph is acyclic; longest root-based path recalculated.','Prior scores and frozen judge inputs not edited.','No claim of refreshed HPO matching rate or independent validation.']},indent=2))
print(json.dumps(metrics,indent=2))
