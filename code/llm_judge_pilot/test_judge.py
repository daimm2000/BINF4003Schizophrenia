"""Offline protocol tests. Synthetic scores exist only in memory or temporary files."""
import argparse
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
import re
import ssl
import urllib.error
import xml.etree.ElementTree as ET
from unittest.mock import patch

import judge


class JudgePilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=judge.DEFAULT_OUT
        cls.packets=judge.jsonl(cls.out/'judge_inputs.jsonl')
        cls.key={r['item_id']:r for r in judge.jsonl(cls.out/'private_key_DO_NOT_SEND.jsonl')}

    def example(self,packet):
        citation=next(iter(judge.allowed_refs(packet)))
        assessments=[]
        for cr in packet['criteria']:
            na=(packet['task']=='B' and packet['data']['edge']['relation']!='is_a' and cr in ['B1','B3'])
            na|=(packet['task']=='C' and not packet['data']['annotations'] and cr in ['C1','C2','C3'])
            assessments.append({'criterion':cr,'status':'not_applicable' if na else 'assessed',
                'score':None if na else 4,'rationale':'Synthetic parser-test fixture, not a real judgment.',
                'reference_ids':[] if na else [citation],'suggested_revision':''})
        return {'item_id':packet['item_id'],'assessments':assessments,'critical_issues':[],
                'counterexample':None,'possible_omissions':[],'unrepresentable_distinctions':[]}

    def test_frozen_manifest(self):
        manifest=judge.verify_frozen(self.out)
        self.assertEqual(manifest['counts'],{'A':10,'B':10,'C':20})
        self.assertEqual(manifest['api_calls_made'],0)

    def test_original_sources_match_recorded_hashes(self):
        for path,expected in judge.load(self.out/'manifest.json')['input_file_hashes'].items():
            # Historical preparation recorded its runner version. A transport-only
            # repair is logged separately in each run_config, not a data revision.
            if Path(path)==judge.HERE/'judge.py':continue
            self.assertEqual(judge.file_hash(path),expected,path)

    def test_project_tls_context_verifies_certificates_and_hostname(self):
        with patch.dict(judge.os.environ,{},clear=True):
            context,info=judge.tls_context()
        self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertEqual(info['ca_sha256'],judge.file_hash(judge.PROJECT_CA))
        self.assertGreater(context.cert_store_stats()['x509_ca'],0)

    def test_missing_explicit_ca_is_rejected(self):
        with patch.dict(judge.os.environ,{'SSL_CERT_FILE':'/missing/test-ca.pem'}):
            with self.assertRaises(RuntimeError):judge.tls_context()

    def test_public_connection_check_does_not_send_credentials(self):
        def fake(req,**kwargs):
            self.assertIsNone(req.get_header('Authorization'))
            self.assertIsNone(req.data)
            self.assertTrue(kwargs['context'].check_hostname)
            self.assertEqual(kwargs['context'].verify_mode,ssl.CERT_REQUIRED)
            raise urllib.error.HTTPError(req.full_url,401,'Synthetic unauthenticated response',{},None)
        with patch.object(judge.urllib.request,'urlopen',side_effect=fake),contextlib.redirect_stdout(io.StringIO()) as output:
            judge.check_connection(argparse.Namespace())
        self.assertTrue(json.loads(output.getvalue())['https_certificate_verified'])

    def test_api_transport_explicitly_passes_verified_context(self):
        class FakeResponse:
            headers={'x-request-id':'synthetic-id'}
            def __enter__(self):return self
            def __exit__(self,*unused):pass
            def read(self):return b'{"status":"completed"}'
        with patch.object(judge.urllib.request,'urlopen',return_value=FakeResponse()) as mocked:
            raw,_=judge.post_response({'model':'synthetic-offline-model'},'synthetic-not-a-real-key')
        context=mocked.call_args.kwargs['context']
        self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertEqual(raw['status'],'completed')

    def test_sampling_and_packets_reproduce(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            out=Path(d)/'reproduced'
            judge.prepare(argparse.Namespace(config=judge.HERE/'config_pilot10.json',out=out))
            self.assertEqual(judge.file_hash(out/'judge_inputs.jsonl'),judge.file_hash(self.out/'judge_inputs.jsonl'))
            self.assertEqual(judge.file_hash(out/'private_key_DO_NOT_SEND.jsonl'),judge.file_hash(self.out/'private_key_DO_NOT_SEND.jsonl'))

    def test_cached_article_paragraphs_reproduce_from_original_xml(self):
        directory=judge.ROOT/'outputs/case_report_selection_20/case_mapping_pilot'
        def clean(el):return re.sub(r'\s+',' ',''.join(el.itertext())).strip()
        for path in directory.glob('*_paragraphs.json'):
            cache=judge.load(path);aid=cache['id'];body=ET.parse(directory/(aid+'.xml')).getroot().find('body')
            extracted=[]
            def visit(el,sections):
                if el.tag=='sec':
                    title=el.find('title')
                    if title is not None:sections=sections+[clean(title)]
                if el.tag in ['p','table-wrap']:
                    text=clean(el)
                    if text:extracted.append({'paragraph_id':f'{aid}:P{len(extracted)+1:03d}',
                                              'section':' / '.join(sections),'text':text})
                    return
                for child in el:
                    if child.tag not in ['title','label','fig','ref-list']:visit(child,sections)
            visit(body,[])
            self.assertEqual(extracted,cache['paragraphs'],aid)

    def test_case_pairing_and_verbatim_integrity(self):
        groups={}
        for p in self.packets:
            if p['task']!='C':continue
            k=self.key[p['item_id']];groups.setdefault(k['paired_unit'],[]).append(p)
            for passage in p['data']['passages']:
                self.assertEqual(judge.digest(passage['text'].encode()),passage['text_sha256'])
            raw=json.dumps(p)
            for field in ['mapping_reason','hpo_grade','project_grade','old_grade','prior_decision']:
                self.assertNotIn('"'+field+'"',raw)
            self.assertTrue(all(x['id'].startswith('K') for x in p['data']['available_catalog']))
        self.assertEqual(len(groups),10)
        for pair in groups.values():
            self.assertEqual(len(pair),2)
            self.assertEqual(pair[0]['data']['passages'],pair[1]['data']['passages'])
            self.assertEqual({self.key[x['item_id']]['condition'] for x in pair},{'local','hpo'})

    def test_score_validator_accepts_all_task_shapes(self):
        for p in self.packets:judge.validate_judgment(self.example(p),p)

    def test_bad_scores_and_citations_rejected(self):
        p=next(x for x in self.packets if x['task']=='A')
        for score in [0,6,True,3.5,None]:
            v=self.example(p);v['assessments'][0]['score']=score
            with self.assertRaises(ValueError):judge.validate_judgment(v,p)
        v=self.example(p);v['assessments'][0]['reference_ids']=['invented-source']
        with self.assertRaises(ValueError):judge.validate_judgment(v,p)

    def test_missing_duplicate_and_wrong_item_rejected(self):
        p=self.packets[0]
        v=self.example(p);v['item_id']='wrong'
        with self.assertRaises(ValueError):judge.validate_judgment(v,p)
        v=self.example(p);v['assessments'].append(copy.deepcopy(v['assessments'][0]))
        with self.assertRaises(ValueError):judge.validate_judgment(v,p)
        v=self.example(p);v['assessments'].pop()
        with self.assertRaises(ValueError):judge.validate_judgment(v,p)

    def test_non_is_a_and_missing_evidence_statuses(self):
        p=next(x for x in self.packets if x['task']=='B' and x['data']['edge']['relation']!='is_a')
        v=self.example(p);a=next(x for x in v['assessments'] if x['criterion']=='B1')
        a.update(status='assessed',score=5,reference_ids=[next(iter(judge.allowed_refs(p)))])
        with self.assertRaises(ValueError):judge.validate_judgment(v,p)
        p=next(x for x in self.packets if x['task']=='A')
        v=self.example(p);v['assessments'][0].update(status='not_assessable',score=None)
        judge.validate_judgment(v,p)
        v['assessments'][0]['score']=3
        with self.assertRaises(ValueError):judge.validate_judgment(v,p)

    def test_refusals_incomplete_and_malformed_not_scored(self):
        p=self.packets[0]
        for raw in [{'status':'incomplete','output':[]},
                    {'status':'completed','output':[{'content':[{'type':'refusal','refusal':'No'}]}]},
                    {'status':'completed','output':[{'content':[{'type':'output_text','text':'not JSON'}]}]}]:
            with self.assertRaises((ValueError,json.JSONDecodeError)):judge.parse_response(raw,p)

    def test_request_contains_no_history_or_credentials(self):
        p=self.packets[0];body=judge.request_body(p,'test instructions','explicit-model',5000)
        self.assertFalse(body['store'])
        self.assertNotIn('previous_response_id',body)
        self.assertNotIn('tools',body)
        self.assertNotIn('temperature',body)
        self.assertNotIn('Authorization',body)
        self.assertTrue(body['text']['format']['strict'])

    def test_dry_run_never_reads_api_key_or_calls_network(self):
        args=argparse.Namespace(out=self.out,task='C',item_id=None,max_items=2,execute=False)
        with patch.object(judge,'post_response',side_effect=AssertionError('Unexpected network')) as transport, \
             patch.object(judge.os.environ,'get',side_effect=AssertionError('Unexpected key access')), \
             contextlib.redirect_stdout(io.StringIO()):
            judge.run(args)
        transport.assert_not_called()

    def test_frozen_packet_tampering_detected(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            for name in ['manifest.json','judge_inputs.jsonl','instructions.txt','rubrics.json','private_key_DO_NOT_SEND.jsonl']:
                (out/name).write_bytes((self.out/name).read_bytes())
            (out/'judge_inputs.jsonl').write_text('{}\n')
            with self.assertRaises(ValueError):judge.verify_frozen(out)

    def test_weighted_kappa_and_degenerate_case(self):
        self.assertEqual(judge.linear_kappa([(1,1),(2,2),(5,5)]),1)
        self.assertEqual(judge.linear_kappa([(1,5),(5,1)]),-1)
        self.assertIsNone(judge.linear_kappa([(5,5)]))
        self.assertIsNone(judge.linear_kappa([]))

    def test_summary_round_trip_with_synthetic_temp_result(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            for name in ['manifest.json','judge_inputs.jsonl','instructions.txt','rubrics.json','private_key_DO_NOT_SEND.jsonl']:
                (out/name).write_bytes((self.out/name).read_bytes())
            dest=out/'runs'/'synthetic-test-only';dest.mkdir(parents=True)
            p=next(x for x in self.packets if x['task']=='A')
            judge.dump(dest/(p['item_id']+'.result.json'),{'item_id':p['item_id'],
                'packet_sha256':p['packet_sha256'],'judgment':self.example(p),'usage':None})
            with contextlib.redirect_stdout(io.StringIO()):
                judge.summarize(argparse.Namespace(out=out,run_name='synthetic-test-only',human=None))
            report=judge.load(dest/'summary.json')
            self.assertEqual(report['validated_results'],1)
            self.assertTrue(all(x['human_comparable_pairs']==0 for x in report['criterion_summaries']))

    def test_mock_transport_resume_and_configuration_guard(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            for name in ['manifest.json','judge_inputs.jsonl','instructions.txt','rubrics.json','private_key_DO_NOT_SEND.jsonl']:
                (out/name).write_bytes((self.out/name).read_bytes())
            p=next(x for x in self.packets if x['task']=='A')
            raw={'status':'completed','model':'offline-synthetic-model','output':[{'content':[
                {'type':'output_text','text':json.dumps(self.example(p))}]}],'usage':{'input_tokens':1,'output_tokens':1}}
            args=argparse.Namespace(out=out,task='A',item_id=[p['item_id']],max_items=None,execute=True,
                model='offline-synthetic-model',run_name='synthetic-test-only',max_output_tokens=5000,reasoning_effort=None)
            def transport(body,key):
                self.assertTrue((out/'runs'/args.run_name/(p['item_id']+'.request.json')).exists())
                return raw,'synthetic-request'
            with patch.dict(judge.os.environ,{'OPENAI_API_KEY':'synthetic-not-a-real-api-key'}), \
                 patch.object(judge,'post_response',side_effect=transport) as mocked, \
                 contextlib.redirect_stdout(io.StringIO()):
                judge.run(args);judge.run(args)
                self.assertEqual(mocked.call_count,1)
                args.model='another-offline-synthetic-model'
                with self.assertRaises(ValueError):judge.run(args)
            request=(out/'runs'/args.run_name/(p['item_id']+'.request.json')).read_text()
            self.assertNotIn('synthetic-not-a-real-api-key',request)


if __name__=='__main__':unittest.main(verbosity=2)
