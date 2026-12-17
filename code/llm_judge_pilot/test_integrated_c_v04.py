import copy,json,tempfile,unittest
from pathlib import Path
import judge,claude_judge
from summarize_integrated_c_v04 import summarize
OUT=judge.ROOT/'outputs/llm_judge_integrated_C_v04'
class IntegratedCChecks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.packets=judge.jsonl(OUT/'judge_inputs.jsonl');cls.keys={k['item_id']:k for k in judge.jsonl(OUT/'private_key_DO_NOT_SEND.jsonl')};cls.groups={}
  for p in cls.packets:cls.groups.setdefault(cls.keys[p['item_id']]['paired_unit'],{})[cls.keys[p['item_id']]['condition']]=p
 def test_original_and_new_frozen_files(self):
  judge.verify_frozen(judge.ROOT/'outputs/llm_judge_extension_v03');judge.verify_frozen(OUT);self.assertEqual(len(self.packets),20);self.assertEqual(len(self.groups),10)
 def test_same_sources_same_findings_one_primary_code(self):
  for unit,g in self.groups.items():
   a=g['hpo_only']['data'];b=g['hpo_plus_extension']['data']
   for field in ['article','passages','focal_paragraph_id','available_catalog','scope','prespecified_distinctions','completeness_target']:self.assertEqual(a[field],b[field])
   self.assertEqual(len(a['annotations']),len(b['annotations']))
   for left,right in zip(a['annotations'],b['annotations']):
    self.assertEqual({k:v for k,v in left.items() if k not in ['concept_ids','mapping_status']},{k:v for k,v in right.items() if k not in ['concept_ids','mapping_status']})
   for p in g.values():
    data=p['data'];seen=set();catalog={x['id'] for x in data['available_catalog']};permitted=set(data['permitted_concept_ids']);refs={x['reference_id'] for x in data['passages']}
    for annotation in data['annotations']:
     self.assertLessEqual(len(annotation['concept_ids']),1);self.assertEqual(annotation['mapping_status'],'coded' if annotation['concept_ids'] else 'not_coded');self.assertLessEqual(set(annotation['concept_ids']),permitted);self.assertLessEqual(permitted,catalog);self.assertLessEqual(set(annotation['evidence_reference_ids']),refs)
     identity=(annotation['proposed_finding'],annotation['proposed_assertion'],annotation['proposed_time'],tuple(annotation['evidence_reference_ids']))
     self.assertNotIn(identity,seen);seen.add(identity)
 def test_eligibility_and_known_wrong_codes(self):
  for p in self.packets:
   k=self.keys[p['item_id']];unit=k['paired_unit'];decode=k['opaque_id_key']
   targets=[decode[c] for a in p['data']['annotations'] for c in a['concept_ids']]
   if k['condition']=='hpo_only':self.assertTrue(all(t.startswith('HP:') for t in targets));self.assertTrue(all(decode[t].startswith('HP:') for t in p['data']['permitted_concept_ids']))
   if unit=='CINT-001':self.assertNotIn('SCZTX:0012',targets);self.assertNotIn('HP:0025777',targets);self.assertNotIn('HP:5200401',targets)
   if unit in ['CINT-002','CINT-009']:self.assertNotIn('HP:5200424',targets)
   if unit=='CINT-005':self.assertNotIn('HP:5200419',targets);self.assertNotIn('SCZTX:0015',targets);self.assertNotIn('HP:5200422',targets)
   if unit=='CINT-006':self.assertNotIn('HP:5200419',targets)
   if unit=='CINT-007':self.assertEqual(targets,['HP:5200429'])
   if unit=='CINT-010':
    for a in p['data']['annotations']:
     if 'eye contact' in a['proposed_finding'].lower():self.assertNotIn('SCZTX:0059',[decode[c] for c in a['concept_ids']])
 def test_neutral_packets_and_both_request_adapters(self):
  instructions=(OUT/'instructions.txt').read_text();banned={'condition','prior_decision','old_grade','hpo_grade','project_grade','selection_reason','mapping_reason','review_reason','suggested_score'}
  def walk(x):
   if isinstance(x,dict):
    self.assertFalse(banned&x.keys())
    for v in x.values():walk(v)
   elif isinstance(x,list):
    for v in x:walk(v)
  for p in self.packets:
   walk(p);body=judge.request_body(p,instructions,'gpt-6.2-sol',5000,'medium');anthropic=claude_judge.request_body(p,instructions,'claude-sonnet-5-5',5000,'medium')
   self.assertEqual(body['instructions'],anthropic['system']);self.assertIn('permitted_concept_ids',body['instructions']);self.assertNotIn('CEXT-001',body['instructions'])
 def test_summary_counts_replacements_and_missing_inputs(self):
  with tempfile.TemporaryDirectory(prefix='c04check-') as temp:
   root=Path(temp)
   for name in ['manifest.json','judge_inputs.jsonl','private_key_DO_NOT_SEND.jsonl','instructions.txt','rubrics.json','construction_audit_PRIVATE.json']:(root/name).write_bytes((OUT/name).read_bytes())
   dest=root/'runs'/'synthetic';dest.mkdir(parents=True)
   for p in self.packets:
    k=self.keys[p['item_id']];score=3 if k['condition']=='hpo_only' else 4
    judgment={'item_id':p['item_id'],'assessments':[{'criterion':c,'status':'assessed','score':score,'rationale':'Synthetic test only.','reference_ids':[p['data']['focal_paragraph_id']],'suggested_revision':''} for c in p['criteria']],'critical_issues':[],'counterexample':None,'possible_omissions':[],'unrepresentable_distinctions':[]}
    judge.dump(dest/(p['item_id']+'.result.json'),{'item_id':p['item_id'],'packet_sha256':p['packet_sha256'],'judgment':judgment})
   summarize(root,'synthetic');r=judge.load(dest/'integrated_comparison.json');self.assertEqual(r['completed_inputs'],20)
   for s in r['criterion_summary']:self.assertEqual(s['mean_paired_delta'],1);self.assertEqual(s['changed_annotation_pair_n'],3);self.assertEqual(s['same_annotation_pair_n'],7)
   next(dest.glob('*.result.json')).unlink();summarize(root,'synthetic');r=judge.load(dest/'integrated_comparison.json');self.assertEqual(r['completed_inputs'],19);self.assertEqual(len(r['missing_inputs']),1)
if __name__=='__main__':unittest.main()
