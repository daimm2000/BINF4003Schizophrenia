from pathlib import Path
from collections import Counter
import json, hashlib
import openpyxl

base=Path(__file__).resolve().parent;out=base/'hierarchy_201_review';out.mkdir(exist_ok=True)
src=base/'source_checked_review/Schizophrenia_All_201_Mappings_Source_Checked.xlsx'
w=openpyxl.load_workbook(src,data_only=True)
raw=json.loads((base/'judge_v02_data.json').read_text())
rows={int(r[1].split(':')[1]):r for r in w['All mappings'].iter_rows(min_row=7,max_row=207,values_only=True)}
audit={r[1]:r for r in w['Evidence audit'].iter_rows(min_row=7,values_only=True)}
screens={int(p[0]):p[1:] for l in (base/'concept_screening_201.tsv').read_text().splitlines() if (p:=l.split('\t'))}
assert set(screens)==set(range(1,202))
family={};evidence={}
for e in raw['original_sheets']['Source evidence'][7:]:
 n=int(e[1].split(':')[1]);family.setdefault(n,set()).add({'canadian':'Canada','epa':'EPA','icd10':'WHO'}.get(e[3],e[3]));evidence.setdefault(n,[]).append({'family':e[3],'group':e[4],'locator':e[5],'url':e[9]})
newchecks={16:('WHO CDDR','MB24.62, printed p.689','Distinct flat-expression definition; not synonymous with all diminished expression.'),25:('WHO CDDR','MB26.9, p.697','Suspicion does not require delusional conviction.'),31:('WHO CDDR','MB26.A, p.697','Suicidal thoughts include a range of elaboration; intent is separately annotated.'),37:('WHO CDDR','Restlessness, printed p.690','Feeling unable to remain still.'),42:('WHO CDDR','Homicidal ideation, p.696','Thoughts distinguished from actual attempts.'),44:('WHO CDDR','Paranoid ideation, p.696','Not held at delusional intensity.'),67:('EPA','Box 2(A), Curbing of interests','Historical construct distinct from general Avolition.'),68:('EPA','Box 2(A), Diminished sense of purpose','Goals and drive are part of the source construct.'),81:('WHO CDDR','Inappropriate affect, p.689','Contextual discordance, not reduced expression.'),93:('WHO CDDR','Feelings of guilt, p.690','An affective finding, not automatically a delusion.'),112:('WHO CDDR','Referential thinking, p.696','Referential meaning without delusional intensity.'),116:('WHO CDDR','Labile affect, p.689','Variability is distinct from reduced expression.'),128:('WHO CDDR','Religious delusion, p.694; ICD-10 F20(d), p.87','Parent theme supports organization, not clinical validation of the source target.'),133:('WHO CDDR','Overvalued ideas, p.696','Distinct from full delusion.'),168:('WHO CDDR','Irritability, p.690','Affect rather than a core negative symptom.'),191:('WHO CDDR','6A25.4, p.197','Generalized movement and speech slowing, distinct from narrow motor execution slowing.')}
included=[n for n,s in screens.items() if s[0] in ['Core','Boundary']]
def sid(n):return f'SCZC:{n:04d}'
screenrows=[];nodes=[]
for n in range(1,202):
 r=rows[n];a=audit[r[1]];disp,target,reason=screens[n]
 fam=set(family.get(n,[]));new=newchecks.get(n)
 if a[5]:fam.add('WHO' if a[5].startswith('WHO') else 'EPA')
 if new:fam.add('EPA' if new[0]=='EPA' else 'WHO')
 strength='Definition/description checked' if a[3]=='Definition/description verified' or (new and n!=128) else ('Component checked' if a[3].startswith('Source-supported') else 'Clinical mention + HPO-assisted working definition; not verified clinical equivalence')
 comparison='Multiple source families mention the target; this is not independent definition agreement.' if len(fam)>1 else 'Single-family evidence; a HPO label is not clinical corroboration.'
 if n in [18,21,22]:comparison='Canada uses thought/content language for Alogia; EPA uses output/elaboration. Preserve discrepancy.'
 if n in [16,26,65,66,115]:comparison='EPA five-domain, SDS and WHO affect distinctions differ. Expression and subjective emotion remain separate.'
 if n in [72,77,79,80,81,82,84,85,86]:comparison='Legacy source listing is not negative-domain membership; EPA excludes or questions several such items.'
 if n in [9,11,82]:comparison='WHO separates external removal from abrupt thought cessation; do not use HPO synonym scope to erase it.'
 if n in [14,15,121,122,123]:comparison='WHO separates subjective external agency experience from an optional explanatory belief.'
 if n in [99,101,102,103,104,105,106]:comparison='Etiology/course/syndrome constructs belong outside the finding is_a hierarchy.'
 latest=(f'{new[0]}; {new[1]}; {new[2]}' if new else '')
 screenrows.append([r[1],r[2],disp,sid(int(target)) if target else '',reason,strength,', '.join(sorted(fam)),len(fam),comparison,a[8],latest,r[4],r[5],r[9],r[14],r[3],r[6],r[15]])
 if n in included:nodes.append({'id':sid(n),'label':r[2],'tier':disp,'definition':r[3],'definition_evidence':strength,'source_audit':a[8],'additional_check':latest,'source_links':evidence.get(n,[]),'source_families':sorted(fam),'cross_evidence_assessment':comparison,'hpo_id':r[4],'hpo_definition':r[6],'hpo_relation':r[9],'binary_score':r[14],'state':'Provisional; independent review pending'})
roots={
 'ROOT':('Clinical finding','Broad project finding category.'),'PERCEPT':('Perceptual finding','Finding concerning sensory perception.'),'CONTENT':('Thought-content finding','Finding concerning beliefs, ideas or thought content.'),'AGENCY':('Altered agency experience','External agency or altered thought ownership, with or without explanatory belief.'),'MOTIVE':('Motivational finding','Finding concerning drive, purpose or interest.'),'PLEASURE':('Pleasure finding','Finding concerning felt or anticipated enjoyment.'),'EXPRESSION':('Affective expression finding','Finding concerning observable emotional expression.'),'EMOTION':('Emotional experience or mood finding','Finding concerning subjective emotion or mood.'),'SPEECH':('Speech or language finding','Finding concerning verbal production, language or response form.'),'BEHAVIOR':('Behavioral finding','Finding concerning observable action.'),'COGNITION':('Cognitive finding','Finding concerning cognitive ability or thought process.'),'SOCIAL':('Social communication finding','Finding concerning interpersonal interaction or communication.'),
 'ENERGY':('Energy finding','Finding concerning experienced physical or mental energy.'),'POS':('Positive symptom grouping','WHO positive-domain grouping; not is_a superclass.'),'NEG':('Five negative domains grouping','EPA five-domain grouping; not is_a superclass.'),'CAT':('Catatonic observation grouping','Group of observations associated with catatonia; does not establish syndrome diagnosis.')}
for k,(label,definition) in roots.items():nodes.append({'id':'SCZP:'+k,'label':label,'definition':definition,'tier':'Grouping' if k in ['POS','NEG','CAT'] else 'Organizational category','state':'Local organizational proposal'})
# Existing HPO intermediates improve granularity; alignment never imports full ancestry.
hpo={r[6]:r for r in raw['original_sheets']['Concept crosswalk'][7:] if r[6]}
hm={r[2]:r for r in raw['original_sheets']['HPO matches'][7:]}
for hp in ['HP:5200417','HP:5200429','HP:5200425']:
 t=hm[hp];nodes.append({'id':'SCZP:ANCHOR'+hp.split(':')[1],'label':t[3] if hp!='HP:5200425' else 'Somatic delusion (clinical umbrella)','definition':t[5],'hpo_id':hp,'tier':'Existing-HPO alignment intermediate','state':'Local intermediate; scope must be reviewed, not official HPO modification'})
# Hypochondriac delusion is not the whole somatic-delusion umbrella: do not use it as its ID.
somatic=nodes[-1];somatic['id']='SCZP:SOMATIC_DELUSION';somatic['definition']='Delusion concerning bodily functioning or appearance.';somatic['hpo_id']=None;somatic['state']='Local clinical umbrella, WHO MB26.08 p.694; no HPO equivalence asserted'
edges=[]
def add(child,parent,reason,basis,relation='is_a',status='retained_candidate'):
 c=sid(child) if isinstance(child,int) else ('SCZP:'+child if ':' not in child else child)
 p=sid(parent) if isinstance(parent,int) else ('SCZP:'+parent if ':' not in parent else parent)
 edges.append({'child':c,'relation':relation,'parent':p,'decision':status,'rationale':reason,'basis':basis,'reviewer_decision':''})
for k in roots:
 if k not in ['ROOT','POS','NEG','CAT']:add(k,'ROOT','Finding type satisfies the broad root definition.','Project organizational definitions')
primary={}
assign={
 'PERCEPT':[2], 'CONTENT':[1,25,31,42,44,112,133,155], 'AGENCY':[9,10,12,14,15,120],
 'MOTIVE':[17,58,67,68,144], 'PLEASURE':[19], 'EXPRESSION':[16,26,60,61,62,65,81,116,173],
 'EMOTION':[34,46,66,93,94,154,168,169], 'ENERGY':[91], 'SPEECH':[18,22,63,64,80,135,137,142],
 'BEHAVIOR':[4,5,36,37,53,54,74,85,86,87,138,139,140,141,143,183,185,198,35],
 'COGNITION':[3,47,77,79,82,71,191,95,96,176], 'SOCIAL':[57,59,72,84,195]
}
# Correct motor placement rather than treating slowing/tremor as cognitive disorders.
for x in [71,191,95,96,176]:assign['COGNITION'].remove(x);assign['BEHAVIOR'].append(x)
for k,ns in assign.items():
 for n in ns:
  if n in included:primary[n]=k
sub={7:2,8:2,164:2,165:2,166:2,39:7,124:7,125:7,162:7,163:7,167:8,121:1,156:1,157:1,161:1,128:'SCZP:ANCHOR5200429',129:1,130:'SCZP:ANCHOR5200417',158:'SCZP:ANCHOR5200417',159:1,160:'SCZP:SOMATIC_DELUSION',55:19,56:19,94:46,84:195,77:47,79:47}
for n in included:
 parent=sub.get(n,primary.get(n,'ROOT'))
 r=rows[n]
 basis=audit[r[1]][6] or ('HPO-assisted project placement; original clinical inventory lacks a fully checked definition')
 if n in [39,124,125,162,163,167,128,129,130,158,159,160]:basis='WHO ICD-10 F20(c)/(d), p.87; F20.0 p.89; current WHO theme/modality definitions where applicable'
 if n in [55,56]:basis='EPA Box 1; provisional aspect-as-subtype modeling choice'
 add(n,parent,'Specific finding definition is retained by the proposed broader class; no etiology inferred.',basis)
for node in ['SCZP:ANCHOR5200417','SCZP:ANCHOR5200429','SCZP:SOMATIC_DELUSION']:add(node,1,'Theme-specific delusion retains the clinical belief construct.','WHO CDDR delusional themes p.694; existing HPO definition reviewed')
for par,ch in [(17,53),(17,54),(57,58),(57,59),(26,60),(26,61),(26,62),(18,63),(18,64)]:add(par,ch,'Evidence indicator does not establish the complete clinical construct.','EPA Box 1; project evidence relation','has_indicator')
for n in [1,2,3,4]:add(n,'POS','Clinical-domain membership, not subsumption.','WHO 6A25.0 p.193','member_of')
add('AGENCY','POS','Clinical-domain membership, not subsumption.','WHO 6A25.0 p.193','member_of')
for n in [17,18,19,26,57]:add(n,'NEG','Five-domain membership, not subtype assertion.','EPA Box 1','member_of')
for n in [138,139,140,141,142,143,185]:add(n,'CAT','Observed sign is associated with catatonia; does not imply diagnosis.','WHO ICD-10 F20.2 p.92; ICD-11 6A25.4 p.197','member_of')
for n,p,why in [(59,57,'Reduced contact may coexist with preserved social desire.'),(53,17,'Starting may be limited by pain despite motivation.'),(63,18,'An isolated speech amount does not establish the broader construct.'),(82,9,'Thought cessation need not involve external removal.'),(9,82,'External removal does not entail the full blocking phenotype.'),(66,26,'Subjective emotion is distinct from outward expression.'),(72,57,'Avoidance may coexist with a desire for contact.'),(84,57,'Reduced gaze alone does not establish reduced social drive.'),(85,17,'Grooming difficulty does not establish motivational loss.'),(138,119,'A sign is not a subtype of a syndrome.'),(16,26,'WHO distinguishes flat and blunted degrees; do not silently assume equivalent nested thresholds.'),(159,'SCZP:ANCHOR5200417','A special mission need not necessarily imply grandiosity.')]:add(n,p,why,'Cross-source boundary review','is_a','rejected')
ids={n['id'] for n in nodes};valid=[e for e in edges if e['decision']=='retained_candidate'];assert all(e['child'] in ids and e['parent'] in ids for e in valid)
parentmap={i:[] for i in ids}
for e in valid:
 if e['relation']=='is_a':parentmap[e['child']].append(e['parent'])
def path(i,trail=()):
 assert i not in trail,'Cycle'
 return [i]+max((path(p,trail+(i,)) for p in parentmap[i]),key=len,default=[])
paths={i:path(i) for i in ids};deep=max(paths.values(),key=len)
byid={n['id']:n for n in nodes}
assert all(len({x for x in p})==len(p) for p in paths.values())
assert sid(57) not in paths[sid(59)] and sid(18) not in paths[sid(63)]
metrics={'screened_original':201,'dispositions':dict(Counter(s[0] for s in screens.values())),'original_concepts_in_graph':len(included),'additional_organizational_or_intermediate_nodes':len(nodes)-len(included),'total_nodes':len(nodes),'original_matched_included':sum(rows[n][14]=='Matching' for n in included),'original_unmatched_included':sum(rows[n][14]=='Unmatched' for n in included),'edge_counts':dict(Counter(e['relation'] for e in valid)),'rejected_proposals':sum(e['decision']=='rejected' for e in edges),'max_levels':len(deep),'max_edges':len(deep)-1,'longest_example':[byid[i]['label'] for i in reversed(deep)],'multi_family_mentions_included':sum(len(n.get('source_families',[]))>1 for n in nodes),'definition_evidence_among_included':dict(Counter(n['definition_evidence'] for n in nodes if 'definition_evidence'in n))}
payload={'version':'0.2-development-201-screened','date':'2026-12-01','method':'DISTILL-inspired conversational screening and source-based candidate expansion; no RWE information gain; no independent expert validation','source_workbook_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'metrics':metrics,'screening_headers':['ID','Original target','Disposition','Proposed canonical target','Screening rationale','Evidence strength','Source families','Family count','Cross-evidence interpretation','Previously checked source paths','Additional check','HPO ID','HPO label','Current HPO relation','Current binary mapping','Clinical definition','HPO definition','User mapping score'],'screening_rows':screenrows,'nodes':nodes,'edge_reviews':edges,'longest_paths':{i:list(reversed(p)) for i,p in paths.items()}}
strong={n['id'] for n in nodes if n.get('definition_evidence') in ['Definition/description checked','Component checked']}
strong_ids=set(strong)
for i in strong:strong_ids.update(paths[i])
# Do not let a weak clinical ancestor enter the stronger view indirectly.
assert all(not i.startswith('SCZC:') or i in strong for i in strong_ids)
for e in valid:
 if e['relation']=='member_of' and e['child'] in strong_ids:strong_ids.add(e['parent'])
strong_edges=[e for e in valid if e['child'] in strong_ids and e['parent'] in strong_ids]
strong_depth=max(len(paths[i]) for i in strong)
metrics['stronger_source_subset_original_terms']=len(strong)
metrics['stronger_source_subset_max_levels']=strong_depth
metrics['stronger_source_subset_total_nodes']=len(strong_ids)
(out/'Schizophrenia_Hierarchy_Stronger_Source_Subset.json').write_text(json.dumps({'status':'Source-backed subset; still provisional and not independently validated','original_terms':len(strong),'max_levels':strong_depth,'nodes':[n for n in nodes if n['id'] in strong_ids],'edges':strong_edges},ensure_ascii=False,indent=2))
(out/'Schizophrenia_Hierarchy_201_Screened.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2))
lines=['Schizophrenia hierarchy v0.2 development review','All 201 original entries considered; provisional clinical screening, not a validated ontology.','',json.dumps(metrics,indent=2),'',
 'Evidence interpretation','WHO ICD-10 and ICD-11 belong to one source family. Repeated mention across sources is not independent confirmation of a definition. The original extraction and source audit are carried forward; new checks resolve selected high-risk boundaries, not every unverified manual definition. HPO names alone do not validate a clinical construct.','',
 'Scope','Core retains positive/negative-domain constructs and necessary indicators. Boundary retains associated motor, cognitive, affective and communication findings, not automatically positive/negative symptoms. Metadata retains context, qualifiers, syndromes and outcomes outside the finding hierarchy. Defer retains unresolved targets outside the graph. Merge decisions are project normalization proposals, not universal synonyms.','',
 'New source comparisons','WHO CDDR MB24.6, p.689 distinguishes restricted/blunted/flat affect; keep Flat affect separately and do not force nesting under Blunted affect.','EPA Box 2 makes diminished emotional range subjective. Do not place it under reduced emotional expression.','EPA PANSS/SANS discussion excludes or questions several legacy items as negative symptoms. Keep cognition, motor slowing and social avoidance outside the five-domain grouping.','WHO CDDR MB26.1, p.695 distinguishes agency experiences from explanatory delusions.','ICD-10 F20.0, p.89 supports voice-content and belief-theme distinctions. The subtype labels in ICD-10 are historical and not reused as current schizophrenia disease subclasses.','',
 'Hierarchy depth','Depth is computed using retained is_a edges only. Domain groupings and indicators do not increase it. Added theme intermediates are existing HPO alignments or source-defined clinical umbrellas; administrative roots are separately counted. Depth does not demonstrate quality.','',
 'Limits and next review','All included nodes and edges remain provisional. Some boundary definitions are HPO-assisted and only clinically mentioned, not independently verified guideline definitions. Do not present all retained nodes as source-validated. Prior binary HPO mapping scores are unchanged. This screening is not an improved HPO matching-rate result.','Human review should first assess the 56 deferred targets, four proposed normalizations, clinical boundary nodes without checked definitions, and the indicator/subtype distinction.','',
 'Source links','EPA: https://doi.org/10.1192/j.eurpsy.2021.11','Canadian: https://doi.org/10.1177/0706743717719899','WHO ICD-11: https://www.who.int/publications/i/item/9789240077263','WHO ICD-10: https://www.who.int/docs/default-source/classification/other-classifications/9241544228_eng.pdf','DISTILL: https://doi.org/10.1093/jamia/ocae105']
(out/'Hierarchy_201_Review_Readme.txt').write_text('\n'.join(lines))
print(json.dumps(metrics,indent=2))
