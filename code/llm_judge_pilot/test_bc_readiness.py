"""B/C format and pipeline checks. Synthetic responses do not assess clinical quality."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import judge
import claude_judge as claude
from test_claude_judge import fixture


def keyed(value):
    value=copy.deepcopy(value)
    value['assessments']={a['criterion']:{k:v for k,v in a.items() if k!='criterion'}
                          for a in value['assessments']}
    return value


def response(value,reason='end_turn'):
    return {'type':'message','role':'assistant','stop_reason':reason,'model':claude.MODEL,
            'content':[{'type':'text','text':json.dumps(value)}],'usage':{'input_tokens':1,'output_tokens':1}}


class BCReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=judge.DEFAULT_OUT
        cls.packets=[p for p in judge.jsonl(cls.out/'judge_inputs.jsonl') if p['task'] in ['B','C']]
        cls.instructions=(cls.out/'instructions.txt').read_text()

    def test_all_30_requests_use_their_own_complete_schema(self):
        self.assertEqual(sum(p['task']=='B' for p in self.packets),10)
        self.assertEqual(sum(p['task']=='C' for p in self.packets),20)
        for p in self.packets:
            body=claude.request_body(p,self.instructions)
            assessment=body['output_config']['format']['schema']['properties']['assessments']
            self.assertEqual(set(assessment['required']),set(p['criteria']))
            self.assertEqual(set(assessment['properties']),set(p['criteria']))
            self.assertFalse(assessment['additionalProperties'])
            self.assertEqual(json.loads(body['messages'][0]['content']),p)

    def test_keyed_response_round_trip_for_every_b_and_c_packet(self):
        for p in self.packets:
            expected=fixture(p)
            self.assertEqual(claude.parse_response(response(keyed(expected)),p),expected)

    def test_omitting_any_b_or_c_criterion_is_rejected(self):
        for p in self.packets:
            for criterion in p['criteria']:
                value=keyed(fixture(p));value['assessments'].pop(criterion)
                with self.assertRaisesRegex(ValueError,'missing'):
                    claude.parse_response(response(value),p)

    def test_non_is_a_na_rules_for_both_indicator_and_membership(self):
        non_isa=[p for p in self.packets if p['task']=='B' and p['data']['edge']['relation']!='is_a']
        self.assertEqual({p['data']['edge']['relation'] for p in non_isa},{'has_indicator','member_of'})
        for p in non_isa:
            good=keyed(fixture(p))
            for criterion in ['B1','B3']:
                self.assertEqual(good['assessments'][criterion]['status'],'not_applicable')
                self.assertIsNone(good['assessments'][criterion]['score'])
                bad=copy.deepcopy(good)
                bad['assessments'][criterion].update(status='assessed',score=5,
                    reference_ids=[next(iter(judge.allowed_refs(p)))])
                with self.assertRaises(ValueError):claude.parse_response(response(bad),p)

    def test_c_annotation_concept_and_passage_links_resolve(self):
        for p in self.packets:
            if p['task']!='C':continue
            d=p['data'];ids={c['id'] for c in d['available_catalog']}
            self.assertEqual(len(ids),len(d['available_catalog']))
            refs={r['reference_id'] for r in d['passages']}
            self.assertIn(d['focal_paragraph_id'],refs)
            self.assertEqual(sum(r['role']=='focal' for r in d['passages']),1)
            ann_ids=[a['annotation_id'] for a in d['annotations']]
            self.assertEqual(len(ann_ids),len(set(ann_ids)))
            for a in d['annotations']:
                self.assertTrue(set(a['concept_ids'])<=ids)
                self.assertTrue(set(a['evidence_reference_ids'])<=refs)

    def test_bad_scores_and_unavailable_citations_never_become_results(self):
        for p in self.packets:
            criterion=next(k for k,a in keyed(fixture(p))['assessments'].items() if a['status']=='assessed')
            for score in [0,6,True,3.5,None]:
                value=keyed(fixture(p));value['assessments'][criterion]['score']=score
                with self.assertRaises(ValueError):claude.parse_response(response(value),p)
            value=keyed(fixture(p));value['assessments'][criterion]['reference_ids']=['not-a-supplied-source']
            with self.assertRaises(ValueError):claude.parse_response(response(value),p)

    def test_b_and_c_refusals_and_truncations_are_not_scored(self):
        for task in ['B','C']:
            p=next(p for p in self.packets if p['task']==task)
            for reason in ['max_tokens','refusal','tool_use',None]:
                with self.assertRaises(ValueError):claude.parse_response(response(keyed(fixture(p)),reason),p)

    def test_full_b_c_save_resume_and_summary_using_only_mock_transport(self):
        packets={p['item_id']:p for p in self.packets}
        with tempfile.TemporaryDirectory() as temporary:
            out=Path(temporary)
            for name in ['manifest.json','judge_inputs.jsonl','instructions.txt','rubrics.json','private_key_DO_NOT_SEND.jsonl']:
                (out/name).write_bytes((self.out/name).read_bytes())
            def transport(url,key,body):
                p=json.loads(body['messages'][0]['content'])
                self.assertEqual(p,packets[p['item_id']])
                return response(keyed(fixture(p))),'synthetic-request-id'
            with (patch.object(claude,'load_key',return_value='synthetic-not-a-real-key'),
                  patch.object(claude,'transport',side_effect=transport) as mocked,
                  contextlib.redirect_stdout(io.StringIO())):
                for task in ['B','C','B','C']:
                    self.assertEqual(claude.main(['run','--out',str(out),'--task',task,
                        '--run-name','synthetic-bc-only','--execute']),0)
                self.assertEqual(mocked.call_count,30)
                self.assertEqual(claude.main(['summarize','--out',str(out),'--run-name','synthetic-bc-only']),0)
            dest=out/'runs/synthetic-bc-only'
            self.assertEqual(len(list(dest.glob('*.result.json'))),30)
            self.assertEqual(judge.load(dest/'summary.json')['validated_results'],30)
            rows=judge.jsonl(dest/'scores.jsonl')
            self.assertEqual(sum(r['task']=='B' for r in rows),30)
            self.assertEqual(sum(r['task']=='C' for r in rows),80)


if __name__=='__main__':unittest.main(verbosity=2)
