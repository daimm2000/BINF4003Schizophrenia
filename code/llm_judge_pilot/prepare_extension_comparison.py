#!/usr/bin/env python3
"""Freeze a grade-blind HPO-only versus HPO-plus-local C comparison offline."""
import argparse, collections, copy, json, random
from pathlib import Path
from datetime import datetime, timezone
import judge

OUT=judge.ROOT/'outputs/llm_judge_extension_v03'
SOURCE=judge.ROOT/'outputs/llm_judge_pilot_v02'
HIERARCHY=judge.ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.json'

def extend_annotations(base, local, base_key, local_key, nodes):
    """Keep baseline assertions; add local targets without consulting old grades."""
    annotations=copy.deepcopy(base['data']['annotations'])
    private=[{k:copy.deepcopy(v) for k,v in a.items() if k!='old_grade'} for a in base_key['annotations']]
    by_evidence={a['evidence_id']:a for a in private}
    decode=base_key['opaque_id_key'];encode={v:k for k,v in decode.items()}
    local_by_ann={a['annotation_id']:a for a in local_key['annotations']}
    audit=[]
    for annotation in local['data']['annotations']:
        meta=local_by_ann[annotation['annotation_id']];ev=meta['evidence_id']
        existing=by_evidence.get(ev);hpo_targets=set(existing['targets']) if existing else set()
        additions=[];suppressed=[]
        for target in meta['targets']:
            alignment=nodes[target].get('hpo_alignment') or {}
            if alignment.get('relation') in ['Direct','Close'] and alignment.get('id') in hpo_targets:
                suppressed.append(target)
            else:additions.append(target)
        if additions:
            # Additional candidate annotations remain separate from the retained baseline,
            # so the judge can check each claim. No grade-based replacement or deletion.
            new=copy.deepcopy(annotation);new['annotation_id']='T'+str(len(annotations)+1).zfill(3)
            new['concept_ids']=[encode[t] for t in additions]
            annotations.append(new)
            private.append({'annotation_id':new['annotation_id'],'evidence_id':ev,'targets':additions})
        audit.append({'evidence_id':ev,'added_local_targets':additions,'suppressed_direct_close_duplicates':suppressed})
    return annotations,private,audit

def scan(value):
    forbidden={'hpo_grade','project_grade','mapping_reason','old_grade','condition','extension_adds_full_specificity','extended_representation_grade','prior_decision'}
    if isinstance(value,dict):
        if forbidden & value.keys():raise ValueError('Private decision leaked')
        for v in value.values():scan(v)
    elif isinstance(value,list):
        for v in value:scan(v)

def prepare(out=OUT):
    if out.exists():raise ValueError('Output exists; use a new --out to preserve frozen inputs')
    judge.verify_frozen(SOURCE)
    old=judge.jsonl(SOURCE/'judge_inputs.jsonl');keys={x['item_id']:x for x in judge.jsonl(SOURCE/'private_key_DO_NOT_SEND.jsonl')}
    h=judge.load(HIERARCHY);nodes={x['concept_id']:x for x in h['stage3']['nodes']}
    groups=collections.defaultdict(dict)
    for p in old:
        if p['task']=='C':groups[keys[p['item_id']]['paired_unit']][keys[p['item_id']]['condition']]=p
    packets=[];private=[];audits=[];rng=random.Random(20261203)
    for number,(pair,arms) in enumerate(sorted(groups.items()),1):
        base,local=arms['hpo'],arms['local'];bk,lk=keys[base['item_id']],keys[local['item_id']]
        for field in ['article','focal_paragraph_id','passages','available_catalog']:
            assert base['data'][field]==local['data'][field],field
        assert bk['opaque_id_key']==lk['opaque_id_key']
        ext,ext_key,audit=extend_annotations(base,local,bk,lk,nodes)
        conditions=['hpo_only','hpo_plus_extension'];rng.shuffle(conditions)
        for version,condition in enumerate(conditions,1):
            ident=f'CEXT-{number:03d}-V{version}'
            p=copy.deepcopy(base);p.pop('packet_sha256');p['item_id']=ident
            p['data']['annotations']=copy.deepcopy(base['data']['annotations'] if condition=='hpo_only' else ext)
            p['packet_sha256']=judge.digest(p);scan(p);packets.append(p)
            private.append({'item_id':ident,'condition':condition,'paired_unit':f'CEXT-{number:03d}',
                'article_id':bk['article_id'],'paragraph_id':bk['paragraph_id'],
                'annotations':copy.deepcopy([{k:v for k,v in a.items() if k!='old_grade'} for a in bk['annotations']] if condition=='hpo_only' else ext_key),
                'opaque_id_key':bk['opaque_id_key'],'evidence_ids':bk['evidence_ids']})
        audits.append({'paired_unit':f'CEXT-{number:03d}','article_id':bk['article_id'],'paragraph_id':bk['paragraph_id'],
            'baseline_annotations':len(base['data']['annotations']),'extended_annotations':len(ext),'decisions':audit})
    rng.shuffle(packets);out.mkdir(parents=True)
    judge.write_jsonl(out/'judge_inputs.jsonl',packets);judge.write_jsonl(out/'private_key_DO_NOT_SEND.jsonl',private)
    judge.dump(out/'construction_audit_PRIVATE.json',audits)
    # Preserve source-review instructions; add only a symmetric no-count-reward rule.
    instructions=(SOURCE/'instructions.txt').read_text()+('\nFor Task C, review each submitted claim and the bundle as a whole. Multiple concepts may describe the same evidence at different levels of detail. Neither extra annotations nor retained broad annotations alone warrant a higher score. Check redundancy, contradictions and unsupported meaning. Do not infer a preferred condition or expected direction of difference.\n')
    (out/'instructions.txt').write_text(instructions);judge.dump(out/'rubrics.json',judge.load(SOURCE/'rubrics.json'))
    judge.write_jsonl(out/'human_scores_blank.jsonl',[{'item_id':p['item_id'],'criterion':c,'status':'pending','score':None,'note':''} for p in packets for c in p['criteria']])
    (out/'previews').mkdir()
    for p in packets:
        (out/'previews'/(p['item_id']+'.md')).write_text('# '+p['item_id']+'\n\n```json\n'+json.dumps(p,ensure_ascii=False,indent=2)+'\n```\n')
    manifest={'protocol_version':'0.3-grade-blind-extension-comparison','review_protocol':'neutral-input-v1',
        'created_utc':datetime.now(timezone.utc).isoformat(),'counts':{'C':len(packets)},'case_publications':len(groups),'focal_case_paragraphs':len(groups),
        'api_calls_made':0,'case_conditions':'HPO-only versus HPO plus local additions, same frozen paragraphs, source passages and comparison catalog.',
        'construction_rule':'Retain every existing HPO candidate annotation. Add local candidate targets unless their frozen Direct/Close alignment already occurs among HPO targets for the same evidence. No old mapping grades, judge scores or evidence-based corrections select additions. No automatic text extraction or hierarchy propagation.',
        'interpretation':'Descriptive paired annotation comparison conditional on existing extractions and candidate mappings, not a clinical gold standard, all-20-report validation, or isolated hierarchy effect.',
        'source_packet_sha256':judge.file_hash(SOURCE/'judge_inputs.jsonl'),'source_hierarchy_sha256':judge.file_hash(HIERARCHY),
        'builder_sha256':judge.file_hash(Path(__file__)),
        'packet_file_sha256':judge.file_hash(out/'judge_inputs.jsonl'),'instructions_sha256':judge.file_hash(out/'instructions.txt'),
        'rubrics_sha256':judge.file_hash(out/'rubrics.json'),'private_key_sha256':judge.file_hash(out/'private_key_DO_NOT_SEND.jsonl')}
    judge.dump(out/'manifest.json',manifest)
    additions=sum(a['extended_annotations']-a['baseline_annotations'] for a in audits)
    changed=sum(a['extended_annotations']>a['baseline_annotations'] for a in audits)
    judge.dump(out/'construction_summary.json',{'paragraph_pairs':len(groups),'judge_inputs':len(packets),'pairs_with_local_additions':changed,'added_candidate_annotations':additions,'api_calls_made':0})
    (out/'PROTOCOL.md').write_text('''# HPO-only versus HPO plus local extension

This version supersedes the local-only comparison for the extension research question. The old inputs, A/B tasks and all old scores remain unchanged.

## Fixed design
- Same 10 focal paragraphs from 10 publications in the 20-report corpus; 20 independent requests per judge.
- Identical passages, common comparison catalog and C1–C4 anchors in each pair.
- Baseline retains every previous HPO candidate annotation, including imperfect candidates.
- Extension retains those baseline annotations and adds eligible local candidates. It suppresses only local targets whose frozen Direct/Close HPO counterpart is already submitted for the same evidence.
- This rule uses existing concept alignment but never old F/P/N grades, judge scores or best-of-grade selection. No candidate correction is applied to either arm.
- The project includes definition enrichment, but this contrast specifically tests incremental local candidate additions. It does not isolate effects of definition enrichment or hierarchy reasoning.
- Judge packets contain opaque IDs and no condition label. Order is seeded and shuffled. Clinical wording may reveal origin, so complete blinding is not claimed.
- An unchanged pair is retained. More annotations do not automatically mean better quality.

## Analysis
Report C1–C4 separately: assessed n, mean and median per condition, plus within-paragraph extension-minus-baseline differences, win/tie/loss counts and paired n. Missing or non-applicable scores are not zero. With 10 selected paragraphs, interpret differences descriptively. Do not use the prior 67.4%/85.4% descriptive union as judge-validated accuracy.

No model scores are created by preparation. Both conditions need new calls under the new instructions. Use the accompanying run script; it previews unless --execute is explicitly supplied. A/B do not need rerunning.
''')
    judge.verify_frozen(out)
    print(json.dumps(judge.load(out/'construction_summary.json'),indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=OUT);prepare(parser.parse_args().out)
