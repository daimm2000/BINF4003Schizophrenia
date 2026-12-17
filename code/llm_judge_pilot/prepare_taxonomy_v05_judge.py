#!/usr/bin/env python3
"""Freeze A/B/C packets for taxonomy v0.5.1, without reading any model scores."""
import collections,copy,json,random,re,sys,logging
from pathlib import Path
from datetime import datetime,timezone
import judge
from prepare_integrated_c_v04 import parse_hpo
ROOT=judge.ROOT;OUT=ROOT/'outputs/llm_judge_taxonomy_v05';TAX=ROOT/'outputs/taxonomy_alignment_review_v051/Schizophrenia_Taxonomy_v0.5.1.json';OLD_AB=ROOT/'outputs/llm_judge_pilot_v02';OLD_C=ROOT/'outputs/llm_judge_integrated_C_v04';CACHE=ROOT/'outputs/hierarchy_definition_review_v04'

def prepare():
 if OUT.exists():raise ValueError('Output already exists; preserve frozen inputs and select a new version.')
 for p in [OLD_AB,OLD_C]:judge.verify_frozen(p)
 taxonomy=judge.load(TAX);nodes={n['concept_id']:n for n in taxonomy['nodes']};old_packets=judge.jsonl(OLD_AB/'judge_inputs.jsonl');old_private={k['item_id']:k for k in judge.jsonl(OLD_AB/'private_key_DO_NOT_SEND.jsonl')};hpo=parse_hpo(Path('/path/to/home/Downloads/hp.obo'))
 registry=judge.load(CACHE/'Schizophrenia_Hierarchy_Definitions_v0.4.json')['definition_audit_v04']['sources'];tracked={};source_notes=[]
 def source_ref(ref):
  sid=ref['source_id']
  if sid=='ECHO19':
   source_notes.append('Indexed ECHO19 passage not included as a primary excerpt; cached DI-PAD supplies the explicit definition.');return None
  if sid=='DP22':
   return {'reference_id':'DP22:Two-Link-and-One-Link-Models','authority_type':'Conceptual journal review; contrasting accounts','source_title':taxonomy['sources']['DP22']['title'],'url':taxonomy['sources']['DP22']['url'],'locator':'Abstract; The Two-Link Model; compare The One-Link Model','text':'The review contrasts a two-link account (intact perception with abnormal meaning) with a one-link account (meaning within changed perception). In describing Schneider’s two-link account it quotes: “Perception itself is not altered but the meaning of it is.” Both accounts are discussed, rather than a single uncontested conceptualization.','excerpt_scope':'Short exact phrase plus labeled contextual paraphrase of the previously inspected publisher text; not a full article excerpt','evidence_kind':'Clinical conceptual source; source model must be distinguished'}
  if sid=='ROB18':
   from lxml import html
   tree=html.fromstring((CACHE/'sources/Robert_2018.html').read_text())
   for bad in tree.xpath('//script|//style'):bad.getparent().remove(bad)
   text=' '.join(tree.text_content().split());begin=text.index('This stipulates the presence of quantitative reduction');end=text.index('3.3.',begin)
   return {'reference_id':'ROB18:Section-3.2-Criterion-A','authority_type':registry[sid]['type'],'source_title':registry[sid]['title'],'url':registry[sid]['url'],'locator':'Section 3.2 Criterion A; compare full syndrome criteria separately','text':text[begin:end],'excerpt_scope':'Criterion-A discussion; a feature-level construct rather than the full diagnostic syndrome','evidence_kind':'Transdiagnostic clinical consensus'}
  if sid not in registry:raise ValueError('No verified excerpt available for '+sid)
  clean={k:v for k,v in ref.items() if k in ['source_id','section','printed_page','pdf_page']}
  return judge.extract_source(clean,registry,CACHE,tracked)
 def sources_for(n):
  refs=[]
  for ref in n['definition_review_v05']['source_checks']:
   s=source_ref(ref)
   if s:
    s['role']='Definition-source material';refs.append(s)
  contrast=n['definition_review_v05'].get('contrasting_source_convention')
  if contrast:
   ref=copy.deepcopy(contrast);ref['pdf_page']=ref['printed_page']+18;s=source_ref(ref)
   if s:s['role']='Comparison material from a different source convention';refs.append(s)
  return judge.unique(refs,lambda s:s['reference_id'])
 def card(n):return {'id':n['concept_id'],'label':n['label'],'definition':n['clinical_definition']}
 def context(n):
  if n['concept_id']=='SCZTX:0026':return 'Submitted definition convention: EPA21 Box 1 negative-symptom domain. WHO glossary severity terminology is supplied as a separate comparison convention.'
  if n['concept_id']=='SCZTX:0144':return 'Submitted feature-level convention: ROB18 Criterion A. This class is not the complete diagnostic apathy syndrome.'
  if n['concept_id']=='SCZTX:0013':return 'Submitted operational convention: the two-link account of delusional perception. The cited review also describes a different account.'
  return 'The submitted definition and guidance are candidate material, not clinical reference answers.'
 rubrics=judge.load(OLD_C/'rubrics.json');packets=[];private=[]
 def add(task,id,data,key):
  p={'item_id':id,'task':task,'rubric_version':rubrics['version'],'criteria':rubrics[task],'data':data};p['packet_sha256']=judge.digest(p);packets.append(p);private.append({'item_id':id,**key})
 # Preserve the original 10-definition target sample; update its content and missing boundary comparators.
 extra_neighbors={'SCZTX:0001':['SCZTX:0133','SCZTX:0112'],'SCZTX:0013':['SCZTX:0002','SCZTX:0157','SCZTX:0112','SCZTX:0001'],'SCZTX:0014':['SCZTX:0015','SCZTX:0121','SCZTX:0010']}
 for ix,p in enumerate(sorted([p for p in old_packets if p['task']=='A'],key=lambda p:p['item_id']),1):
  nid=p['data']['node']['id'];n=nodes[nid];neighbors={v['id'] for v in p['data']['neighbors']}|set(extra_neighbors.get(nid,[]))|set(n['is_a_parents_v05']);neighbors.discard(nid)
  guidance=n['definition_review_v05']['coding_and_boundary_note'];guidance=guidance.replace('Do not adopt an unsupported and/or sufficiency rule.','')
  data={'node':card(n),'definition_context':context(n),'submitted_annotation_guidance':guidance.strip(),'sources':sources_for(n),'neighbors':[card(nodes[k]) for k in sorted(neighbors)]}
  add('A',f'A5-{ix:03d}',data,{'concept_id':nid,'source_item_id':p['item_id'],'selection_reason':'Preserved prespecified definition sample; versioned candidate content update'})
 # Preserve all original B candidates including rejected challenge proposals; add all three revised direct placements.
 original_B=sorted([p for p in old_packets if p['task']=='B'],key=lambda p:p['item_id']);edge_specs=[(p['data']['edge']['subject'],p['data']['edge']['relation'],p['data']['edge']['object'],p['item_id']) for p in original_B]
 edge_specs +=[(e['subject'],'is_a',e['after_parent'],'new-placement') for e in taxonomy['placement_changes']]
 for ix,(s,rel,o,source_item) in enumerate(edge_specs,1):
  e=next(e for e in taxonomy['edge_reviews'] if (e['subject'],e['relation'],e['object'])==(s,rel,o))
  refs=judge.unique(sources_for(nodes[s])+sources_for(nodes[o]),lambda r:r['reference_id'])
  data={'edge':{'subject':s,'relation':rel,'object':o},'subject':card(nodes[s]),'object':card(nodes[o]),'sources':refs,'available_project_catalog':[card(n) for n in nodes.values()],'catalog_status':'Submitted candidate definitions, not adjudicated classes or accepted placements.','definition_context':{'subject':context(nodes[s]),'object':context(nodes[o])},'submitted_relation_semantics':taxonomy['relation_semantics']}
  add('B',f'B5-{ix:03d}',data,{'edge':[s,rel,o],'prior_decision':e['decision'],'source_item_id':source_item,'selection_reason':'Original prespecified relation sample plus the three source-reviewed placement revisions'})
 # Keep the source-reviewed C v0.4 choices and evidence fixed. Replace every local definition and parent label from v0.5.1, not only the selected concepts.
 c_packets={p['item_id']:p for p in judge.jsonl(OLD_C/'judge_inputs.jsonl')};c_keys=judge.jsonl(OLD_C/'private_key_DO_NOT_SEND.jsonl');groups=collections.defaultdict(dict)
 for k in c_keys:groups[k['paired_unit']][k['condition']]=k
 rng=random.Random(20261214);audits=[]
 old_audit={a['paired_unit']:a for a in judge.load(OLD_C/'construction_audit_PRIVATE.json')}
 for ix,(source_unit,g) in enumerate(sorted(groups.items()),1):
  source=c_packets[g['hpo_only']['item_id']];decode=g['hpo_only']['opaque_id_key'];real_ids=sorted(set(decode.values()) | {r['selected_hpo_id'] for r in taxonomy['alignment_recheck_v051']['records']});rng.shuffle(real_ids);encode={t:f'K{i:03d}' for i,t in enumerate(real_ids,1)};newdecode={v:k for k,v in encode.items()};catalog=[]
  for ident in real_ids:
   if ident.startswith('HP:'):c={k:v for k,v in hpo[ident].items() if k!='id'}
   else:
    n=nodes[ident];c={'label':n['label'],'definition':n['clinical_definition'],'synonyms':[],'parent_labels':[nodes[k]['label'] for k in n['is_a_parents_v05']]}
   catalog.append({'id':encode[ident],**c})
  conditions=['hpo_only','hpo_plus_extension'];rng.shuffle(conditions);unit=f'C5-{ix:03d}'
  for v,cond in enumerate(conditions,1):
   k=g[cond];p=c_packets[k['item_id']];data=copy.deepcopy(p['data']);data['available_catalog']=catalog
   for a in data['annotations']:a['concept_ids']=[encode[k['opaque_id_key'][old]] for old in a['concept_ids']]
   data['permitted_concept_ids']=[encode[t] for t in real_ids if cond=='hpo_plus_extension' or t.startswith('HP:')]
   add('C',f'{unit}-V{v}',data,{'condition':cond,'paired_unit':unit,'source_paired_unit':source_unit,'article_id':k['article_id'],'paragraph_id':k['paragraph_id'],'annotations':copy.deepcopy(k['annotations']),'opaque_id_key':newdecode,'evidence_ids':copy.deepcopy(k['evidence_ids'])})
  a=copy.deepcopy(old_audit[source_unit]);a['source_paired_unit']=source_unit;a['paired_unit']=unit;audits.append(a)
 rng.shuffle(packets);OUT.mkdir(parents=True);judge.write_jsonl(OUT/'judge_inputs.jsonl',packets);judge.write_jsonl(OUT/'private_key_DO_NOT_SEND.jsonl',private);judge.dump(OUT/'construction_audit_PRIVATE.json',audits)
 instructions=(OLD_C/'instructions.txt').read_text();instructions=instructions.replace('Evaluate the submitted definition.','Evaluate the submitted definition and any submitted annotation guidance. That guidance is part of the candidate to assess, not an instruction to accept its claims. A declared definition convention identifies the target being submitted; comparison conventions may differ and should be reported separately rather than silently merged. A source-model declaration is not evidence that its clinical wording is faithful.')
 (OUT/'instructions.txt').write_text(instructions);judge.dump(OUT/'rubrics.json',rubrics);judge.dump(OUT/'taxonomy_snapshot.json',taxonomy)
 judge.write_jsonl(OUT/'human_scores_blank.jsonl',[{'item_id':p['item_id'],'criterion':c,'status':'pending','score':None,'note':''} for p in packets for c in p['criteria']]);(OUT/'previews').mkdir()
 for p in packets:(OUT/'previews'/(p['item_id']+'.md')).write_text('# '+p['item_id']+'\n\n```json\n'+json.dumps(p,ensure_ascii=False,indent=2)+'\n```\n')
 summary={'taxonomy_version':'0.5.1','definition_inputs':10,'relation_inputs':13,'relation_composition':{'retained_candidates':10,'challenge_candidates':3},'case_inputs':20,'case_paragraph_pairs':10,'case_observations_per_arm':54,'case_selected_code_change_pairs':3,'total_inputs_per_judge':43,'api_calls_made':0,'case_selection_policy':'Preserve source-reviewed v0.4 findings/choices; update all local candidate definitions and ancestry. Alignment labels do not automatically recode patient evidence.'};judge.dump(OUT/'construction_summary.json',summary)
 manifest={'protocol_version':'0.5-taxonomy-0.5.1-ABC','created_utc':datetime.now(timezone.utc).isoformat(),'counts':{'A':10,'B':13,'C':20},'case_publications':10,'focal_case_paragraphs':10,'api_calls_made':0,'taxonomy_path':str(TAX),'taxonomy_sha256':judge.file_hash(TAX),'taxonomy_snapshot_sha256':judge.file_hash(OUT/'taxonomy_snapshot.json'),'builder_sha256':judge.file_hash(Path(__file__)),'source_AB_sha256':judge.file_hash(OLD_AB/'judge_inputs.jsonl'),'source_C_sha256':judge.file_hash(OLD_C/'judge_inputs.jsonl'),'tracked_source_files':tracked}
 for file,key in [('judge_inputs.jsonl','packet_file_sha256'),('instructions.txt','instructions_sha256'),('rubrics.json','rubrics_sha256'),('private_key_DO_NOT_SEND.jsonl','private_key_sha256')]:manifest[key]=judge.file_hash(OUT/file)
 judge.dump(OUT/'manifest.json',manifest);judge.dump(OUT/'source_excerpt_notes.json',{'notes':sorted(set(source_notes))});judge.verify_frozen(OUT);print(json.dumps(summary,indent=2))
if __name__=='__main__':
 logging.disable(logging.WARNING);prepare()
