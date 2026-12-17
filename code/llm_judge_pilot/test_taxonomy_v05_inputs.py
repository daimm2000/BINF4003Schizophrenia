import copy,json,tempfile,unittest
from pathlib import Path
import judge,claude_judge
from summarize_taxonomy_v05 import summarize
OUT=judge.ROOT/'outputs/llm_judge_taxonomy_v05'
class TaxonomyV05Checks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.packets=judge.jsonl(OUT/'judge_inputs.jsonl');cls.keys={k['item_id']:k for k in judge.jsonl(OUT/'private_key_DO_NOT_SEND.jsonl')};cls.tax=judge.load(OUT/'taxonomy_snapshot.json');cls.nodes={n['concept_id']:n for n in cls.tax['nodes']}
 def test_version_and_all_old_inputs_preserved(self):
  for folder in ['llm_judge_pilot_v02','llm_judge_extension_v03','llm_judge_integrated_C_v04','llm_judge_taxonomy_v05']:judge.verify_frozen(judge.ROOT/'outputs'/folder)
  self.assertEqual(self.tax['version'],'0.5.1');self.assertEqual(len(self.packets),43)
  self.assertEqual({t:sum(p['task']==t for p in self.packets) for t in 'ABC'},{'A':10,'B':13,'C':20})
  summary=self.tax['alignment_recheck_v051']['summary'];self.assertEqual(summary['updated_accepted_direct_close'],23);self.assertEqual(sum(summary['updated_counts'].values()),61)
 def test_fresh_definitions_sources_neighbors_and_placements(self):
  for p in self.packets:
   d=p['data']
   if p['task']=='A':
    self.assertEqual(d['node']['definition'],self.nodes[d['node']['id']]['clinical_definition']);self.assertTrue(d['sources']);self.assertTrue(d['neighbors'])
    for n in d['neighbors']:self.assertEqual(n['definition'],self.nodes[n['id']]['clinical_definition'])
   elif p['task']=='B':
    for field in ['subject','object']:self.assertEqual(d[field]['definition'],self.nodes[d[field]['id']]['clinical_definition'])
    self.assertEqual(len(d['available_project_catalog']),78);self.assertTrue(d['sources'])
  b={p['item_id']:p['data']['edge'] for p in self.packets if p['task']=='B'}
  self.assertEqual(b['B5-011']['object'],'SCZTX:0001');self.assertEqual(b['B5-012']['object'],'SCZTX:0007');self.assertEqual(b['B5-013']['object'],'SCZTX:ROOT')
  a=next(p for p in self.packets if p['item_id']=='A5-002');self.assertIn('SCZTX:0002',{n['id'] for n in a['data']['neighbors']});self.assertTrue(any(s['reference_id'].startswith('DP22:') for s in a['data']['sources']))
 def test_case_content_fixed_but_catalog_refreshed(self):
  old_packets={p['item_id']:p for p in judge.jsonl(judge.ROOT/'outputs/llm_judge_integrated_C_v04/judge_inputs.jsonl')};old_keys=judge.jsonl(judge.ROOT/'outputs/llm_judge_integrated_C_v04/private_key_DO_NOT_SEND.jsonl');old_map={(k['paired_unit'],k['condition']):k for k in old_keys};groups={}
  for p in self.packets:
   if p['task']!='C':continue
   k=self.keys[p['item_id']];original_key=old_map[(k['source_paired_unit'],k['condition'])];source=old_packets[original_key['item_id']];d=p['data'];groups.setdefault(k['paired_unit'],{})[k['condition']]=p
   self.assertEqual(d['passages'],source['data']['passages']);self.assertEqual(len(d['annotations']),len(source['data']['annotations']))
   for a,b in zip(d['annotations'],source['data']['annotations']):
    self.assertEqual({k:v for k,v in a.items() if k!='concept_ids'},{k:v for k,v in b.items() if k!='concept_ids'})
    self.assertEqual([k['opaque_id_key'][c] for c in a['concept_ids']],[original_key['opaque_id_key'][c] for c in b['concept_ids']]);self.assertLessEqual(len(a['concept_ids']),1);self.assertLessEqual(set(a['concept_ids']),set(d['permitted_concept_ids']))
   for c in d['available_catalog']:
    real=k['opaque_id_key'][c['id']]
    if real.startswith('SCZTX:'):self.assertEqual(c['definition'],self.nodes[real]['clinical_definition']);self.assertEqual(c['parent_labels'],[self.nodes[x]['label'] for x in self.nodes[real]['is_a_parents_v05']])
   self.assertIn('HP:5200015',k['opaque_id_key'].values())
   if k['condition']=='hpo_only':self.assertTrue(all(k['opaque_id_key'][c].startswith('HP:') for c in d['permitted_concept_ids']))
  for pair in groups.values():self.assertEqual(pair['hpo_only']['data']['available_catalog'],pair['hpo_plus_extension']['data']['available_catalog'])
 def test_private_information_not_sent_and_adapter_parity(self):
  forbidden={'condition','prior_decision','old_grade','hpo_grade','project_grade','selection_reason','review_v05_reason','accepted_direct_close','relation_decision_counts','reason'}
  def walk(obj):
   if isinstance(obj,dict):
    self.assertFalse(forbidden&obj.keys())
    for v in obj.values():walk(v)
   elif isinstance(obj,list):
    for v in obj:walk(v)
  instructions=(OUT/'instructions.txt').read_text()
  for p in self.packets:
   walk(p);a=judge.request_body(p,instructions,'gpt-6.2-sol',5000,'medium');b=claude_judge.request_body(p,instructions,'claude-sonnet-5-5',5000,'medium');self.assertEqual(a['instructions'],b['system'])
 def test_shell_task_selection_without_network(self):
  import subprocess
  script=judge.ROOT/'llm_judge_pilot/run_taxonomy_v05.sh'
  for provider,task,count in [('gpt','all',43),('claude','all',43),('gpt','B',13),('claude','C',20),('gpt','A',10)]:
   result=subprocess.run(['bash',str(script),provider,task],capture_output=True,text=True,check=True)
   data=json.loads(result.stdout);self.assertEqual(data['items'],count);self.assertIn('DRY RUN',data['mode'])
 def test_summary_handles_full_partial_and_null_without_imputation(self):
  with tempfile.TemporaryDirectory(prefix='tax05check-') as temp:
   root=Path(temp)
   for name in ['manifest.json','judge_inputs.jsonl','private_key_DO_NOT_SEND.jsonl','instructions.txt','rubrics.json','construction_audit_PRIVATE.json']:(root/name).write_bytes((OUT/name).read_bytes())
   dest=root/'runs/synthetic';dest.mkdir(parents=True)
   for p in self.packets:
    d=p['data'];ref=d['focal_paragraph_id'] if p['task']=='C' else d['sources'][0]['reference_id'];assessments=[]
    for c in p['criteria']:
     na=p['task']=='B' and c in ['B1','B3'] and d['edge']['relation']!='is_a';score=None if na else 3
     if p['task']=='C' and self.keys[p['item_id']]['condition']=='hpo_plus_extension':score=4
     assessments.append({'criterion':c,'status':'not_applicable' if na else 'assessed','score':score,'rationale':'Synthetic check, not actual model output.','reference_ids':[] if na else [ref],'suggested_revision':''})
    r={'item_id':p['item_id'],'packet_sha256':p['packet_sha256'],'judgment':{'item_id':p['item_id'],'assessments':assessments,'critical_issues':[],'counterexample':None,'possible_omissions':[],'unrepresentable_distinctions':[]}};judge.dump(dest/(p['item_id']+'.result.json'),r)
   summarize(root,'synthetic');r=judge.load(dest/'judge_summary.json');self.assertEqual(r['completed_inputs'],43);self.assertEqual(r['criterion_summary']['B1']['n'],10);c=judge.load(dest/'case_comparison.json');self.assertEqual(c['completed_inputs'],20);self.assertTrue(all(x['mean_paired_delta']==1 for x in c['criterion_summary']))
   f=next(dest.glob('C5-*.result.json'));f.unlink();summarize(root,'synthetic');c=judge.load(dest/'case_comparison.json');self.assertEqual(c['completed_inputs'],19);self.assertTrue(all(x['numeric_pairs']==9 for x in c['criterion_summary']))
if __name__=='__main__':unittest.main()
