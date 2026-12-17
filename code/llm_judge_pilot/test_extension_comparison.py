"""Offline design checks, not clinical validation. No real scores are generated."""
import copy,collections,json,unittest
import judge,claude_judge
from prepare_extension_comparison import OUT,SOURCE,HIERARCHY,extend_annotations,scan
class ExtensionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.packets=judge.jsonl(OUT/'judge_inputs.jsonl');cls.keys={k['item_id']:k for k in judge.jsonl(OUT/'private_key_DO_NOT_SEND.jsonl')}
  cls.groups=collections.defaultdict(dict)
  for p in cls.packets:cls.groups[cls.keys[p['item_id']]['paired_unit']][cls.keys[p['item_id']]['condition']]=p
 def test_original_and_new_integrity(self):
  judge.verify_frozen(SOURCE);judge.verify_frozen(OUT)
  self.assertEqual(len(self.groups),10);self.assertEqual(len(self.packets),20)
 def test_shared_sources_catalog_and_baseline_subset(self):
  for arms in self.groups.values():
   b,e=arms['hpo_only'],arms['hpo_plus_extension']
   for field in set(b['data'])-{'annotations'}:self.assertEqual(b['data'][field],e['data'][field])
   self.assertEqual(b['data']['annotations'],e['data']['annotations'][:len(b['data']['annotations'])])
 def test_hpo_baseline_unchanged_from_old_packets(self):
  old={p['item_id']:p for p in judge.jsonl(SOURCE/'judge_inputs.jsonl')};k=judge.jsonl(SOURCE/'private_key_DO_NOT_SEND.jsonl')
  baselines={(x['article_id'],x['paragraph_id']):old[x['item_id']]['data'] for x in k if x.get('condition')=='hpo'}
  for arms in self.groups.values():
   p=arms['hpo_only'];m=self.keys[p['item_id']];self.assertEqual(p['data'],baselines[m['article_id'],m['paragraph_id']])
 def test_no_legacy_scores_or_condition_in_model_inputs(self):
  for p in self.packets:scan(p)
 def test_all_links_and_schemas(self):
  instructions=(OUT/'instructions.txt').read_text()
  for p in self.packets:
   d=p['data'];ids={x['id'] for x in d['available_catalog']};refs={x['reference_id'] for x in d['passages']}
   self.assertEqual(len(ids),len(d['available_catalog']))
   self.assertEqual(len(d['annotations']),len({a['annotation_id'] for a in d['annotations']}))
   for a in d['annotations']:
    self.assertTrue(set(a['concept_ids'])<=ids);self.assertTrue(set(a['evidence_reference_ids'])<=refs)
   g=judge.request_body(p,instructions,'gpt-6.2-sol',5000,'medium');self.assertEqual(json.loads(g['input'][0]['content']),p)
   c=claude_judge.request_body(p,instructions);self.assertEqual(json.loads(c['messages'][0]['content']),p)
   self.assertEqual(set(c['output_config']['format']['schema']['properties']['assessments']['required']),set(p['criteria']))
 def test_addition_rule_independent_of_old_grades(self):
  old={p['item_id']:p for p in judge.jsonl(SOURCE/'judge_inputs.jsonl')};keys=judge.jsonl(SOURCE/'private_key_DO_NOT_SEND.jsonl');groups=collections.defaultdict(dict)
  for k in keys:
   if k.get('condition') in ['hpo','local']:groups[k['paired_unit']][k['condition']]=(old[k['item_id']],k)
  nodes={n['concept_id']:n for n in judge.load(HIERARCHY)['stage3']['nodes']}
  for arms in groups.values():
   b,bk=arms['hpo'];l,lk=arms['local'];expected=extend_annotations(b,l,bk,lk,nodes)
   bk2,lk2=copy.deepcopy(bk),copy.deepcopy(lk)
   for key in [bk2,lk2]:
    for a in key['annotations']:a['old_grade']='ARBITRARY'
   self.assertEqual(expected,extend_annotations(b,l,bk2,lk2,nodes))
if __name__=='__main__':unittest.main()
