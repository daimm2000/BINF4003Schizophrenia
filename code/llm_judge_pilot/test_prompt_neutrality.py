"""Check identified input-leakage controls; passing is not proof of zero model bias."""
import json
import unittest
import judge
import claude_judge


class PromptNeutralityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=judge.DEFAULT_OUT
        cls.packets=judge.jsonl(cls.out/'judge_inputs.jsonl')
        cls.instructions=(cls.out/'instructions.txt').read_text()
        cls.private={r['item_id']:r for r in judge.jsonl(cls.out/'private_key_DO_NOT_SEND.jsonl')}

    def test_no_editorial_note_or_prior_verdict_fields_in_judge_data(self):
        banned={'boundary','coding_note','local_usage_note','prior_decision','old_grade',
                'hpo_grade','project_grade','mapping_reason','selection_reason','source_check_target'}
        def walk(v):
            if isinstance(v,dict):
                self.assertFalse(banned & set(v))
                for x in v.values():walk(x)
            elif isinstance(v,list):
                for x in v:walk(x)
        for packet in self.packets:walk(packet)

    def test_identified_parent_verdict_text_is_absent(self):
        texts=json.dumps(self.packets)
        for phrase in ['Do not force either parent','A special mission is not necessarily grandiose',
                       'no reduced desire, primary negative symptom or asociality is inferred',
                       'must not automatically be coded as alogia']:
            self.assertNotIn(phrase,texts)

    def test_case_pairs_have_identical_review_catalog_fields_and_order(self):
        pairs={}
        for p in self.packets:
            if p['task']=='C':pairs.setdefault(self.private[p['item_id']]['paired_unit'],[]).append(p)
        self.assertEqual(len(pairs),10)
        for pair in pairs.values():
            self.assertEqual(len(pair),2)
            a,b=[p['data'] for p in pair]
            self.assertEqual(a['available_catalog'],b['available_catalog'])
            self.assertEqual(a['catalog_coverage'],b['catalog_coverage'])
            self.assertEqual(a['passages'],b['passages'])
            self.assertEqual(a['prespecified_distinctions'],b['prespecified_distinctions'])
            for record in a['available_catalog']:
                self.assertEqual(set(record),{'id','label','definition','synonyms','parent_labels'})

    def test_api_adapters_send_only_the_current_task_instructions(self):
        for p in self.packets:
            actual=judge.instructions_for_task(self.instructions,p['task'])
            self.assertNotIn('[TASK ',actual)
            for other in 'ABC':
                if other!=p['task']:
                    section=self.instructions.split('[TASK '+other+']')[1].split('[TASK ')[0].strip()
                    self.assertNotIn(section,actual)
            self.assertEqual(judge.request_body(p,self.instructions,'synthetic',5000)['instructions'],actual)
            self.assertEqual(claude_judge.request_body(p,self.instructions)['system'],actual)

    def test_no_item_specific_or_representation_gain_hypothesis_in_instructions(self):
        for phrase in ['B-004','B-009','B-010','A-002','grandiose','asociality','alogia',
                       'extension gain','local-only F','better of the two']:
            self.assertNotIn(phrase.lower(),self.instructions.lower())
        self.assertIn('No score, relation decision, representation or direction of difference is preferred',self.instructions)

    def test_legacy_frozen_prompt_can_still_be_read_without_rewriting(self):
        old=(judge.ROOT/'outputs/llm_judge_pilot_v01/instructions.txt').read_text()
        self.assertEqual(judge.instructions_for_task(old,'A'),old)


if __name__=='__main__':unittest.main(verbosity=2)
