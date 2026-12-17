#!/usr/bin/env python3
"""Prepare source-linked pilot packets offline; invoke OpenAI only with run --execute."""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import random
import re
import ssl
import statistics
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_OUT = ROOT / 'outputs/llm_judge_pilot_v02'
PROJECT_CA = ROOT / 'outputs/llm_judge_tls/macos_system_roots.pem'


def load(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def digest(value):
    raw = value if isinstance(value, bytes) else json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def file_hash(path):
    return digest(Path(path).read_bytes())


def jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def write_jsonl(path, rows):
    Path(path).write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))


def instructions_for_task(text, task):
    """Select only common instructions plus the current task; support old frozen prompts."""
    markers=list(re.finditer(r'^\[(COMMON|TASK [ABC])\]\s*$',text,re.M))
    if not markers:return text
    sections={m.group(1):text[m.end():markers[i+1].start() if i+1<len(markers) else len(text)].strip()
              for i,m in enumerate(markers)}
    if 'COMMON' not in sections or 'TASK '+task not in sections:
        raise ValueError('Missing task-specific instruction section')
    return sections['COMMON']+'\n\n'+sections['TASK '+task]


def active_hpo(path):
    terms = {}
    for block in Path(path).read_text().split('[Term]')[1:]:
        fields = collections.defaultdict(list)
        for line in block.splitlines():
            if ': ' in line:
                k, v = line.split(': ', 1)
                fields[k].append(v)
        if fields['is_obsolete'] == ['true'] or not fields['id']:
            continue
        ident = fields['id'][0]
        terms[ident] = {'id': ident, 'label': fields['name'][0],
                        'definition': fields['def'][0] if fields['def'] else None,
                        'synonyms': fields['synonym'], 'parents': fields['is_a']}
    return terms


def extract_source(ref, registry, directory, tracked):
    sid = ref['source_id']
    meta = registry[sid]
    ident = sid + ':' + ref['section']
    result = {'reference_id': ident, 'authority_type': meta['type'],
              'source_title': meta['title'], 'url': meta.get('url'), 'locator': ref['section']}
    if ref.get('printed_page'):
        result.update(printed_page=ref['printed_page'], pdf_page=ref['pdf_page'])
    if sid == 'LOCAL':
        result['text'] = 'Project scope: positive/negative symptom representation; separate clinical findings, organizational categories, indicators and membership. Unknown is not absent. No diagnostic or causal inference.'
        result['evidence_kind'] = 'Local design scope; not independent clinical evidence'
        return result
    if sid == 'HPO26':
        term = active_hpo(meta['local_path'])['HP:5200424']
        tracked[str(Path(meta['local_path']).resolve())] = file_hash(meta['local_path'])
        result['text'] = term['definition']
        result['evidence_kind'] = 'Ontology definition; not independent clinical evidence'
        return result
    cache = directory / meta['cache']
    tracked[str(cache.resolve())] = file_hash(cache)
    if cache.suffix == '.pdf':
        selected = Path(str(cache) + '.selected_pages.json')
        if selected.exists() and str(ref['pdf_page']) in load(selected):
            tracked[str(selected.resolve())] = file_hash(selected)
            text = load(selected)[str(ref['pdf_page'])]
        else:
            try:
                from pypdf import PdfReader
            except ImportError as exc:
                raise RuntimeError('PDF extraction requires pypdf. Install requirements.txt, or use the bundled Python runtime.') from exc
            text = PdfReader(cache).pages[ref['pdf_page'] - 1].extract_text()
        result['text'] = text
        result['excerpt_scope'] = 'Complete cited page; use the named entry, not unrelated entries'
    elif sid == 'EPA21':
        root = ET.parse(cache).getroot()
        wanted = 'Box 2.' if 'Box 2' in ref['section'] else 'Box 1.'
        boxes = [' '.join(b.itertext()) for b in root.iter('boxed-text')]
        result['text'] = next(t for t in boxes if t.startswith(wanted))
        result['excerpt_scope'] = wanted + ' Full cited box'
    elif sid == 'APA18':
        match = re.search(r'<meta name="description" content="([^"]+)"', cache.read_text())
        if not match:
            raise ValueError('APA definition excerpt unavailable')
        import html
        result['text'] = html.unescape(match.group(1))
        result['excerpt_scope'] = 'Publisher page description; may be truncated'
    else:
        raise ValueError('No verified excerpt extractor for source ' + sid)
    if not result.get('text'):
        raise ValueError('Empty source excerpt: ' + ident)
    result['evidence_kind'] = 'External clinical source; authority type as labeled'
    return result


def unique(items, key):
    return list({key(x): x for x in items}.values())


def prepare(args):
    cfg_path = args.config.resolve()
    cfg = load(cfg_path)
    out = args.out.resolve()
    if out.exists():
        raise ValueError('Output already exists. Preserve this frozen pilot and use a new --out directory.')
    paths = {k: (ROOT / cfg[k]).resolve() for k in ['hierarchy_file', 'case_file', 'publication_file', 'hpo_file']}
    h, c, m = (load(paths[k]) for k in ['hierarchy_file', 'case_file', 'publication_file'])
    hpo = active_hpo(paths['hpo_file'])
    if file_hash(paths['hpo_file']) != c['input_hpo']['sha256']:
        raise ValueError('HPO differs from the frozen case-mapping baseline')
    nodes = {n['concept_id']: n for n in h['stage3']['nodes']}
    origin = {o: n['concept_id'] for n in nodes.values() for o in n.get('origin_term_ids', [])}
    rubric = load(HERE / 'rubrics.json')
    instructions = (HERE / 'instructions.txt').read_text()
    tracked = {str(p): file_hash(p) for p in [*paths.values(), cfg_path, HERE/'rubrics.json', HERE/'instructions.txt', HERE/'judge.py']}
    def source_refs(n):
        return [extract_source(r, h['definition_audit_v04']['sources'], ROOT/cfg['source_directory'], tracked)
                for r in n['definition_review_v04']['sources']]
    def catalog_node(n):
        # Clinical definition is the object being reviewed. Editorial boundary notes
        # contain earlier relation conclusions and are deliberately withheld.
        return {'id': n['concept_id'], 'label': n['label'], 'definition': n['clinical_definition']}
    packets, keys = [], []
    def add(task, item_id, data, private):
        packet = {'item_id': item_id, 'task': task, 'rubric_version': rubric['version'],
                  'criteria': rubric[task], 'data': data}
        packet['packet_sha256'] = digest(packet)
        packets.append(packet)
        keys.append({'item_id': item_id, **private})

    for ix, nid in enumerate(cfg['definitions'], 1):
        n = nodes[nid]
        near_ids = {e['object'] for e in h['stage3']['edge_reviews'] if e['subject']==nid}
        near_ids |= {e['subject'] for e in h['stage3']['edge_reviews'] if e['object']==nid}
        # Contrast definitions relevant to the selected symptom families.
        near_ids |= set({'SCZTX:0018','SCZTX:0022','SCZTX:0063','SCZTX:0064'} if nid=='SCZTX:0018' else [])
        near_ids |= set({'SCZTX:0016','SCZTX:0026','SCZTX:0060','SCZTX:0061','SCZTX:0062','SCZTX:0066'} if nid in ['SCZTX:0026','SCZTX:0060'] else [])
        add('A', f'A-{ix:03d}', {'node':catalog_node(n), 'sources':source_refs(n),
            'neighbors':[catalog_node(nodes[x]) for x in sorted(near_ids-{nid})]},
            {'concept_id':nid,'selection_reason':'Prespecified positive/negative, composed subtype, component and ontology-only boundary cases'})

    for ix, edge in enumerate(cfg['edges'], 1):
        s, rel, o = edge
        old_edge = next(e for e in h['stage3']['edge_reviews'] if (e['subject'],e['relation'],e['object'])==tuple(edge))
        refs = unique(source_refs(nodes[s])+source_refs(nodes[o]), lambda r:r['reference_id'])
        add('B', f'B-{ix:03d}', {'edge':{'subject':s,'relation':rel,'object':o},
            'subject':catalog_node(nodes[s]),'object':catalog_node(nodes[o]),'sources':refs,
            'available_project_catalog':[catalog_node(n) for n in nodes.values()],
            'catalog_status':'Definitions supplied as comparison material; assess applicability from their content and sources.'},
            {'edge':edge,'prior_decision':old_edge['decision'],
             'selection_reason':'Prespecified ordinary, composed-subtype, counterexample and typed-edge cases'})

    case_dir = paths['case_file'].parent
    articles = {a['id']:a for a in m['records']}
    paragraphs, inventories, pools = {}, [], []
    for aid, article in articles.items():
        path = case_dir / (aid+'_paragraphs.json')
        if not path.exists():
            inventories.append({'article_id':aid,'status':'blocked_missing_verbatim_paragraphs',
                                'title':article['title'],'reason':'No cached patient paragraphs. Web paraphrases and CAPTCHA HTML are not evidence.'})
            continue
        doc = load(path)
        if doc.get('status')!='downloaded' or not doc.get('paragraphs'):
            inventories.append({'article_id':aid,'status':'blocked_unverified_cache','title':article['title']})
            continue
        tracked[str(path.resolve())] = file_hash(path)
        xml_path = case_dir / (aid+'.xml')
        if not xml_path.exists() or file_hash(xml_path)!=doc['sha256']:
            raise ValueError('Original article XML missing or hash mismatch: '+aid)
        tracked[str(xml_path.resolve())] = file_hash(xml_path)
        # Match the original extractor's A001 convention using the actual XML,
        # rather than substituting the old model's abstract paraphrase.
        article_paragraphs=list(doc['paragraphs'])
        abstract=ET.parse(xml_path).getroot().find('front/article-meta/abstract')
        if abstract is not None:
            text=re.sub(r'\s+',' ',''.join(abstract.itertext())).strip()
            if text:article_paragraphs.append({'paragraph_id':aid+':A001','section':'Abstract — only case-specific assertions are eligible','text':text})
        paragraphs[aid] = article_paragraphs
        byid = {p['paragraph_id']:p for p in article_paragraphs}
        eligible = [e for e in c['evidence'] if e['article_id']==aid and e['stratum'] in cfg['case_scope']]
        # A unit must have ALL its cited passages. Never silently substitute a paraphrase.
        missing = [e['evidence_id'] for e in eligible if any(s['id'] not in byid for s in e['sources'])]
        if missing:
            raise ValueError('Unresolved paragraph locators for '+aid+': '+str(missing))
        grouped = collections.defaultdict(list)
        for e in eligible:
            for s in e['sources']:
                grouped[s['id']].append(e)
        for pid, evs in sorted(grouped.items()):
            pools.append({'article_id':aid,'paragraph_id':pid,'evidence':evs,
                          'tags':sorted(set(e['stratum'] for e in evs)|set(e['assertion'] for e in evs))})
        inventories.append({'article_id':aid,'status':'ready','title':article['title'],
                            'eligible_evidence_records':len(eligible),'candidate_focal_paragraphs':len(grouped),
                            'prior_exposure':article['prior_exposure']})

    rng = random.Random(cfg['seed'])
    # Greedy diversity sample uses only scope/assertion tags, never prior mapping grades.
    # Include Molnar as an explicitly exposed development example, then cover negative,
    # positive, historical, uncertain and absent contexts without selecting apparent gains.
    tie = {u['paragraph_id']:rng.random() for u in pools}
    selected, chosen_articles, covered = [], set(), set()
    desired_tags = {'positive','negative','Historical reported','Uncertain or insufficient assertion','Explicitly absent'}
    for _ in range(cfg['case_publications']):
        candidates=[u for u in pools if u['article_id'] not in chosen_articles]
        if not candidates:
            break
        def rank(u):
            mandatory = int(not selected and u['article_id']=='SCZ20-01')
            return mandatory, len(set(u['tags']) & (desired_tags-covered)), tie[u['paragraph_id']]
        pick=max(candidates,key=rank);selected.append(pick);chosen_articles.add(pick['article_id']);covered.update(pick['tags'])
    # Round-robin add paragraphs from the same selected publications to avoid one rich
    # article consuming the pilot. No duplicated focal paragraph IDs.
    for aid in sorted(chosen_articles):
        if len(selected)>=cfg['case_paragraphs']:
            break
        available=[u for u in pools if u['article_id']==aid and u not in selected]
        if available:
            pick=max(available,key=lambda u:(len(set(u['tags']) & (desired_tags-covered)),tie[u['paragraph_id']]))
            selected.append(pick);covered.update(pick['tags'])
    for u in sorted(pools,key=lambda u:tie[u['paragraph_id']],reverse=True):
        if len(selected)>=cfg['case_paragraphs']:
            break
        if u['article_id'] in chosen_articles and u not in selected:
            selected.append(u)
    if len(chosen_articles)!=cfg['case_publications'] or len(selected)!=cfg['case_paragraphs']:
        raise ValueError('Requested sample exceeds available verified sources; reduce counts explicitly.')

    feature_catalog={r['feature']:r for r in c['feature_mapping_catalog']}
    for ix,u in enumerate(selected,1):
        aid,pid=u['article_id'],u['paragraph_id'];article=articles[aid]
        ps=paragraphs[aid];lookup={p['paragraph_id']:p for p in ps}
        supporting={s['id'] for e in u['evidence'] for s in e['sources']}
        positions=[i for i,p in enumerate(ps) if p['paragraph_id'] in supporting]
        context=set()
        for i in positions:
            for j in range(max(0,i-cfg['context_neighbors']),min(len(ps),i+cfg['context_neighbors']+1)):
                if ps[j]['section']==ps[i]['section']:
                    context.add(ps[j]['paragraph_id'])
        passages=[]
        for pp in ps:
            if pp['paragraph_id'] in supporting|context:
                passages.append({'reference_id':pp['paragraph_id'],'section':pp['section'],'text':pp['text'],
                    'role':'focal' if pp['paragraph_id']==pid else 'supporting' if pp['paragraph_id'] in supporting else 'context',
                    'text_sha256':digest(pp['text'].encode()),'article_url':article['pmc_full_text_url']})
        # Same opaque catalog IDs in both conditions; ID namespaces and old grades hidden.
        hp_ids=set()
        for e in u['evidence']:
            hp_ids.update(e['hpo_ids'])
            f=feature_catalog[e['feature_key']]
            for alt in (f.get('hpo_candidates_reviewed',[])+f.get('additional_lexical_candidates',[]))[:cfg['hpo_alternative_limit_per_feature']]:
                hp_ids.add(alt['id'])
        native={x:hpo[x] for x in sorted(hp_ids)}
        native.update({nid:{'id':nid,'label':n['label'],'definition':n['clinical_definition']} for nid,n in nodes.items() if n['kind']=='Clinical concept'})
        shuffled=sorted(native);random.Random(str(cfg['seed'])+pid).shuffle(shuffled)
        opaque={nid:f'K{j:03d}' for j,nid in enumerate(shuffled,1)}
        def candidate(nid):
            v=native[nid]
            item={'id':opaque[nid],'label':v['label'],'definition':v['definition']}
            if nid in hpo:
                item['synonyms']=hpo[nid]['synonyms']
                item['parent_labels']=[hpo[r.split()[0]]['label'] for r in hpo[nid]['parents'] if r.split()[0] in hpo]
            else:
                item['synonyms']=[]
                item['parent_labels']=[]
            return item
        shared_catalog=[candidate(nid) for nid in sorted(native)]
        random.Random(str(cfg['seed'])+pid+'shared-review-catalog').shuffle(shared_catalog)
        arms=['hpo','local'];rng.shuffle(arms)
        for arm_idx,arm in enumerate(arms,1):
            catalog_ids=sorted(hp_ids) if arm=='hpo' else sorted(nid for nid in native if nid.startswith('SCZTX:'))
            annotations=[];private_annotations=[]
            for e in u['evidence']:
                targets=e['hpo_ids'] if arm=='hpo' else [origin[x] for x in e['project_ids']]
                # No F/P/N filtering, no choosing the arm with the higher earlier grade.
                if not targets:
                    continue
                ann_id='T'+str(len(annotations)+1).zfill(3)
                annotations.append({'annotation_id':ann_id,'proposed_finding':e['normalized_feature'],
                    'concept_ids':[opaque[x] for x in targets],
                    'proposed_patient':'Index patient of this publication',
                    'proposed_assertion':e['assertion'],'proposed_time':e['stage'],
                    'evidence_reference_ids':[s['id'] for s in e['sources']]})
                private_annotations.append({'annotation_id':ann_id,'evidence_id':e['evidence_id'],'targets':targets,
                    'old_grade':e[arm+'_grade'] if arm=='hpo' else e['project_grade']})
            catalog=[candidate(nid) for nid in catalog_ids]
            # Preserve the original sampling/order RNG stream and condition IDs,
            # but give BOTH conditions the exact same comparison catalog below.
            rng.shuffle(catalog)
            add('C',f'C-{ix:03d}-V{arm_idx}',{
                'article':{'article_id':aid,'title':article['title'],'pmid':article['pmid'],
                           'source_url':article['pmc_full_text_url'],'patient_attribution':'Index-patient designation is provisional; verify from passages.'},
                'focal_paragraph_id':pid,'passages':passages,'annotations':annotations,
                'available_catalog':shared_catalog,
                'catalog_coverage':'Shared comparison catalog: union of supplied candidates, identical in both paired inputs. Not an adjudicated reference standard or a production system eligibility list.',
                'scope':'Positive/negative symptom-related findings in the focal paragraph, including absent, uncertain and historical assertions. Other psychiatric/medical findings are context only.',
                'prespecified_distinctions':['clinical meaning explicitly supported by the focal text',
                    'patient and evidence attribution','assertion','time','supported granularity'],
                'completeness_target':'In-scope distinctions supported by the focal text, evaluated against the shared comparison material. Report inadequately represented distinctions separately.'},
                {'condition':arm,'paired_unit':f'C-{ix:03d}','article_id':aid,'paragraph_id':pid,
                 'evidence_ids':[e['evidence_id'] for e in u['evidence']], 'annotations':private_annotations,
                 'opaque_id_key':{opaque[x]:x for x in native},'source_tags':u['tags'],
                 'prior_exposure':article['prior_exposure'],
                 'selection_reason':'Seeded publication-balanced scope/assertion diversity; independent of prior grades'})

    rng.shuffle(packets)
    # Fail closed on accidentally exposed legacy verdicts in any judge-visible packet.
    forbidden={'hpo_grade','project_grade','mapping_reason','prior_decision','extended_representation_grade','extension_adds_full_specificity','your_decision','old_grade'}
    def scan(v):
        if isinstance(v,dict):
            if forbidden & set(v):
                raise ValueError('Legacy verdict leak into judge input')
            for x in v.values():scan(x)
        elif isinstance(v,list):
            for x in v:scan(x)
    for packet in packets:scan(packet)
    out.mkdir(parents=True)
    write_jsonl(out/'judge_inputs.jsonl',packets)
    write_jsonl(out/'private_key_DO_NOT_SEND.jsonl',keys)
    dump(out/'source_inventory.json',inventories)
    dump(out/'frozen_config.json',cfg)
    dump(out/'rubrics.json',rubric)
    (out/'instructions.txt').write_text(instructions)
    human=[{'item_id':p['item_id'],'criterion':cr,'status':'pending','score':None,'note':''}
           for p in packets for cr in p['criteria']]
    write_jsonl(out/'human_scores_blank.jsonl',human)
    previews=out/'previews';previews.mkdir()
    for packet in packets:
        data=packet['data']
        lines=[f"# {packet['item_id']} — task {packet['task']}",'',
               'Development pilot. No model score exists yet. Read full machine input for scoring.','']
        if packet['task']=='C':
            lines += [data['article']['title'],'',data['article']['source_url'],'']
            for passage in data['passages']:
                lines += [f"## {passage['reference_id']} ({passage['role']}) — {passage['section']}",'',passage['text'],'']
            lines += ['## Submitted annotations','', '```json',json.dumps(data['annotations'],indent=2),'```','']
        else:
            lines += ['```json',json.dumps(data,ensure_ascii=False,indent=2),'```','']
        (previews/(packet['item_id']+'.md')).write_text('\n'.join(lines))
    manifest={'protocol_version':cfg['protocol_version'],'created_utc':datetime.now(timezone.utc).isoformat(),
        'input_file_hashes':tracked,'packet_file_sha256':file_hash(out/'judge_inputs.jsonl'),
        'instructions_sha256':file_hash(out/'instructions.txt'),'rubrics_sha256':file_hash(out/'rubrics.json'),
        'private_key_sha256':file_hash(out/'private_key_DO_NOT_SEND.jsonl'),
        'counts':dict(collections.Counter(p['task'] for p in packets)),
        'case_publications':len(chosen_articles),'focal_case_paragraphs':len(selected),
        'selected_publications':sorted(chosen_articles),'case_tags_covered':sorted(covered),
        'source_status':dict(collections.Counter(x['status'] for x in inventories)),
        'case_definition_version':'v0.4 definitions applied to unchanged v0.2 mapping IDs; this is a new review, not reproduction of old scores',
        'case_conditions':'Original HPO and local-only candidate annotations reviewed separately against an IDENTICAL shared comparison catalog. No automatic extension routing or ontology-wide coverage is evaluated.',
        'review_protocol':'neutral-input-v1',
        'editorial_notes':'Author boundary/coding notes, desired placement conclusions and prior judgments are withheld; definitions and annotations remain submissions to evaluate.',
        'blinding':'Legacy verdicts hidden; opaque case catalog IDs and separately shuffled conditions. Full semantic blinding is impossible.',
        'split':'All samples are exposed/development material; not held-out or an unbiased performance sample.',
        'api_calls_made':0}
    dump(out/'manifest.json',manifest)
    overview=['# LLM judge pilot: prepared inputs, not results','',
        'Status: offline preparation only; zero API calls. All sources are development/exposed material.','',
        '| Task | Sampling unit | Requests |','|---|---|---:|',
        f"| A | {len(cfg['definitions'])} prespecified node definitions | {len(cfg['definitions'])} |",
        f"| B | {len(cfg['edges'])} typed relation candidates | {len(cfg['edges'])} |",
        f"| C | {len(selected)} focal paragraphs, two separately reviewed conditions | {2*len(selected)} |",'',
        '## Definition sample','',
        '| Concept | Local ID | Definition evidence type |','|---|---|---|']
    overview += [f"| {nodes[nid]['label']} | {nid} | {nodes[nid]['definition_evidence']} |" for nid in cfg['definitions']]
    overview += ['', '## Selected publications','',
        '| Publication | PMID | Historical exposure note from source-selection manifest |','|---|---|---|']
    overview += [f"| {articles[aid]['authors_short']} ({articles[aid]['year']}) | [{articles[aid]['pmid']}]({articles[aid]['pubmed_url']}) | {articles[aid]['prior_exposure']} |" for aid in sorted(chosen_articles)]
    overview += ['', '## Focal paragraphs and paired previews','',
        '| Unit | Paragraph | Scope and assertion tags | Review packets |','|---|---|---|---|']
    for ix,u in enumerate(selected,1):
        paired=' · '.join(f"[V{v}](<{out/'previews'/f'C-{ix:03d}-V{v}.md'}>)" for v in [1,2])
        overview += [f"| C-{ix:03d} | {u['paragraph_id']} | {', '.join(u['tags'])} | {paired} |"]
    overview += ['', '## Source readiness','',
        '17 articles have original XML and verified paragraph caches. SCZ20-06, SCZ20-17 and SCZ20-18 are blocked because verbatim paragraphs are not cached; CAPTCHA HTML and prior paraphrases are excluded.', '',
        '## Interpretation limits','',manifest['case_conditions'],'',
        'Both conditions receive identical comparison definitions, fields and ordering. The shared catalog is a review aid, not a validated gold standard or the output eligibility list of a system. Scores cannot establish ontology-wide specificity or automatic system performance.', '',
        'The old mapping IDs are being reviewed against the revised v0.4 local definitions. Prior F/P/N grades and rationales are not sent to the judge. Potential omissions returned by the judge are suggestions for independent review, not a recall reference standard.', '',
        'Source authority and completeness must be assessed from the supplied evidence; no particular item has an expected score or required abstention.','']
    (out/'PILOT_OVERVIEW.md').write_text('\n'.join(overview))
    print(json.dumps({k:manifest[k] for k in ['counts','case_publications','focal_case_paragraphs','selected_publications','case_tags_covered','source_status','api_calls_made']},indent=2))


def verify_frozen(out):
    m=load(out/'manifest.json')
    for file,key in [('judge_inputs.jsonl','packet_file_sha256'),('instructions.txt','instructions_sha256'),('rubrics.json','rubrics_sha256'),('private_key_DO_NOT_SEND.jsonl','private_key_sha256')]:
        if file_hash(out/file)!=m[key]:
            raise ValueError('Frozen pilot changed: '+file+'. Prepare a new version instead.')
    return m


def response_schema():
    assessment={'type':'object','additionalProperties':False,'properties':{
        'criterion':{'type':'string','enum':['A1','A2','A3','B1','B2','B3','C1','C2','C3','C4']},
        'status':{'type':'string','enum':['assessed','not_assessable','not_applicable']},
        'score':{'type':['integer','null'],'minimum':1,'maximum':5},
        'rationale':{'type':'string'},'reference_ids':{'type':'array','items':{'type':'string'}},
        'suggested_revision':{'type':'string'}},
        'required':['criterion','status','score','rationale','reference_ids','suggested_revision']}
    return {'type':'object','additionalProperties':False,'properties':{
        'item_id':{'type':'string'},'assessments':{'type':'array','items':assessment},
        'critical_issues':{'type':'array','items':{'type':'string'}},
        'counterexample':{'type':['string','null']},
        'possible_omissions':{'type':'array','items':{'type':'string'}},
        'unrepresentable_distinctions':{'type':'array','items':{'type':'string'}}},
        'required':['item_id','assessments','critical_issues','counterexample','possible_omissions','unrepresentable_distinctions']}


def request_body(packet, instructions, model, max_tokens, effort=None):
    body={'model':model,'store':False,'instructions':instructions_for_task(instructions,packet['task']),
          'input':[{'role':'user','content':json.dumps(packet,ensure_ascii=False)}],
          'text':{'format':{'type':'json_schema','name':'clinical_rubric_judgment','strict':True,'schema':response_schema()}},
          'max_output_tokens':max_tokens}
    if effort:body['reasoning']={'effort':effort}
    return body


def allowed_refs(packet):
    d=packet['data']
    return {r['reference_id'] for r in d.get('sources',[])+d.get('passages',[])}


def validate_judgment(value, packet):
    required={'item_id','assessments','critical_issues','counterexample','possible_omissions','unrepresentable_distinctions'}
    if set(value)!=required:raise ValueError('Unexpected or missing result field')
    if value.get('item_id')!=packet['item_id']:
        raise ValueError('Wrong item ID')
    aa=value.get('assessments',[])
    if collections.Counter(a['criterion'] for a in aa)!=collections.Counter(packet['criteria'].keys()):
        raise ValueError('Missing, duplicate or unexpected criterion')
    for a in aa:
        if set(a)!={'criterion','status','score','rationale','reference_ids','suggested_revision'}:
            raise ValueError('Unexpected or missing assessment field')
        if a['status']=='assessed':
            if type(a['score']) is not int or not 1<=a['score']<=5:
                raise ValueError('Assessed score must be integer 1–5')
            if not a['reference_ids']:
                raise ValueError('Assessed criterion requires an evidence citation')
        elif a['status'] not in ['not_assessable','not_applicable'] or a['score'] is not None:
            raise ValueError('Invalid missing-score status')
        if not set(a['reference_ids'])<=allowed_refs(packet):
            raise ValueError('Unknown evidence citation')
        if not a['rationale'].strip():raise ValueError('Missing rationale')
        if packet['task']=='B' and packet['data']['edge']['relation']!='is_a' and a['criterion'] in ['B1','B3']:
            if a['status']!='not_applicable':raise ValueError('Subsumption/placement are N/A for non-is_a')
        if packet['task']=='C' and not packet['data']['annotations'] and a['criterion'] in ['C1','C2','C3']:
            if a['status']!='not_applicable':raise ValueError('Empty annotation bundles cannot earn support/specificity/context scores')
    return value


def parse_response(raw,packet):
    if raw.get('status')!='completed':
        raise ValueError('Response not completed: '+str(raw.get('status')))
    texts=[]
    for item in raw.get('output',[]):
        for part in item.get('content',[]):
            if part.get('type')=='refusal':raise ValueError('Model refusal; no score recorded')
            if part.get('type')=='output_text':texts.append(part['text'])
    if not texts:raise ValueError('No structured output returned')
    return validate_judgment(json.loads(''.join(texts)),packet)


def tls_context():
    """Explicit verified trust store, including for Python builds without CA defaults."""
    configured=os.environ.get('SSL_CERT_FILE')
    ca=Path(configured).expanduser() if configured else PROJECT_CA
    if configured and not ca.is_file():
        raise RuntimeError('SSL_CERT_FILE points to a missing file. Unset it or select a valid public CA bundle.')
    if ca.is_file():
        context=ssl.create_default_context(cafile=str(ca))
        info={'ca_bundle':str(ca.resolve()),'ca_sha256':file_hash(ca)}
    else:
        context=ssl.create_default_context()
        info={'ca_bundle':'Python system defaults','ca_sha256':None}
    if not context.check_hostname or context.verify_mode!=ssl.CERT_REQUIRED:
        raise RuntimeError('TLS certificate and hostname verification must remain enabled.')
    return context,info


def check_connection(args):
    """Public endpoint probe only: never read credentials or call a model."""
    context,info=tls_context()
    req=urllib.request.Request('https://api.openai.com/v1/models',method='GET')
    try:
        with urllib.request.urlopen(req,context=context,timeout=20) as response:
            status=response.status
    except urllib.error.HTTPError as exc:
        status=exc.code
    if status not in [200,401]:
        raise RuntimeError('HTTPS connected, but endpoint returned HTTP '+str(status)+'. Check network access.')
    print(json.dumps({'https_certificate_verified':True,'http_status':status,
        'api_key_sent':False,'model_called':False,'trust_store':info,
        'interpretation':'HTTP 401 is expected without an API key; verified HTTPS connection succeeded.'},indent=2))


def post_response(body, key):
    # No tool browsing, prior_response_id, shared conversation or API key logging.
    context,_=tls_context()
    req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(body).encode(),
        headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,context=context,timeout=180) as response:
                return json.loads(response.read()),response.headers.get('x-request-id')
        except urllib.error.HTTPError as exc:
            # Do not print remote bodies, which can include submitted content.
            if exc.code in [429,500,502,503,504] and attempt<2:
                time.sleep(2**(attempt+1));continue
            raise RuntimeError('API HTTP '+str(exc.code)+'; no score recorded. Check access/model settings.') from None


def run(args):
    out=args.out.resolve();manifest=verify_frozen(out)
    packets=jsonl(out/'judge_inputs.jsonl')
    if args.task:packets=[p for p in packets if p['task']==args.task]
    if args.item_id:
        packets=[p for p in packets if p['item_id'] in args.item_id]
        missing=set(args.item_id)-{p['item_id'] for p in packets}
        if missing:raise ValueError('Unknown/filtered item IDs: '+str(sorted(missing)))
    if args.max_items is not None:packets=packets[:args.max_items]
    if not packets:raise ValueError('No matching packets')
    instructions=(out/'instructions.txt').read_text()
    if not args.execute:
        print(json.dumps({'mode':'DRY RUN — no network or API key access','items':len(packets),
              'by_task':dict(collections.Counter(p['task'] for p in packets)),
              'payload_characters':sum(len(json.dumps(p)) for p in packets),
              'notice':'Characters are not tokens or a price estimate. Model is selected explicitly at execution.',
              'item_ids':[p['item_id'] for p in packets]},indent=2));return
    if not args.model:raise ValueError('--model is required for execution; select an available structured-output model or snapshot.')
    key=os.environ.get('OPENAI_API_KEY')
    if not key:raise ValueError('OPENAI_API_KEY is not set in this process. Never put the key in a packet or source file.')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',args.run_name):raise ValueError('Invalid run name')
    dest=out/'runs'/args.run_name;dest.mkdir(parents=True,exist_ok=True)
    run_spec={'model':args.model,'max_output_tokens':args.max_output_tokens,'reasoning_effort':args.reasoning_effort,
              'packet_file_sha256':manifest['packet_file_sha256'],'instructions_sha256':manifest['instructions_sha256'],
              'schema_sha256':digest(response_schema()),'endpoint':'https://api.openai.com/v1/responses',
              'runner_sha256':file_hash(HERE/'judge.py'),'tls_trust_store':tls_context()[1]}
    if (dest/'run_config.json').exists() and load(dest/'run_config.json')!=run_spec:
        raise ValueError('Run name already uses a different configuration. Select a new --run-name.')
    dump(dest/'run_config.json',run_spec)
    for packet in packets:
        ident=packet['item_id'];result_path=dest/(ident+'.result.json')
        if result_path.exists():
            existing=load(result_path)
            if existing['packet_sha256']!=packet['packet_sha256']:raise ValueError('Cannot resume changed input')
            validate_judgment(existing['judgment'],packet)
            print(ident+': already complete; skipped');continue
        # Persist EXACT prompt/request before network access, without credentials.
        body=request_body(packet,instructions,args.model,args.max_output_tokens,args.reasoning_effort)
        dump(dest/(ident+'.request.json'),body)
        try:
            raw,request_id=post_response(body,key)
            dump(dest/(ident+'.raw.json'),raw)
            result=parse_response(raw,packet)
            dump(result_path,{'item_id':ident,'packet_sha256':packet['packet_sha256'],
                'request_sha256':digest(body),'request_id':request_id,'returned_model':raw.get('model'),
                'usage':raw.get('usage'),'created_utc':datetime.now(timezone.utc).isoformat(),'judgment':result})
            print(ident+': saved validated judgment')
        except Exception as exc:
            # Avoid key leakage even when a transport error contains unexpected text.
            message=str(exc).replace(key,'[REDACTED]')
            dump(dest/(ident+'.error.json'),{'item_id':ident,'error_type':type(exc).__name__,'message':message})
            print(ident+': failed — '+message+'. No score inferred.',file=sys.stderr)
            if isinstance(exc,urllib.error.URLError) and isinstance(exc.reason,ssl.SSLCertVerificationError):
                print('Stopping this batch after a TLS verification failure. Run check-connection before retrying.',file=sys.stderr)
                break


def linear_kappa(pairs):
    if not pairs:return None
    n=len(pairs);a=collections.Counter(x for x,_ in pairs);b=collections.Counter(y for _,y in pairs)
    observed=sum(abs(x-y)/4 for x,y in pairs)/n
    expected=sum(a[i]*b[j]*abs(i-j)/4 for i in range(1,6) for j in range(1,6))/(n*n)
    return None if expected==0 else 1-observed/expected


def summarize(args):
    out=args.out.resolve();verify_frozen(out)
    packets={p['item_id']:p for p in jsonl(out/'judge_inputs.jsonl')}
    private={p['item_id']:p for p in jsonl(out/'private_key_DO_NOT_SEND.jsonl')}
    dest=out/'runs'/args.run_name
    if not dest.exists():
        print('No API run exists. Prepared inputs only; no results or agreement are fabricated.');return
    rows=[];usage=[]
    for path in sorted(dest.glob('*.result.json')):
        r=load(path);packet=packets[r['item_id']]
        if r['packet_sha256']!=packet['packet_sha256']:raise ValueError('Stale result')
        validate_judgment(r['judgment'],packet);meta=private[r['item_id']]
        if r.get('usage'):usage.append(r['usage'])
        for a in r['judgment']['assessments']:
            rows.append({'item_id':r['item_id'],'task':packet['task'],'condition':meta.get('condition',''),
                         'article_id':meta.get('article_id',''),'paragraph_id':meta.get('paragraph_id',''),**a})
    human={}
    if args.human:
        for h in jsonl(args.human):
            k=(h['item_id'],h['criterion'])
            if k in human:raise ValueError('Duplicate human score')
            if h['item_id'] not in packets or h['criterion'] not in packets[h['item_id']]['criteria']:
                raise ValueError('Unknown human item/criterion')
            if h.get('status')=='assessed' and (type(h.get('score')) is not int or not 1<=h['score']<=5):
                raise ValueError('Invalid human score')
            human[k]=h
    groups=collections.defaultdict(list)
    for r in rows:groups[(r['task'],r['condition'],r['criterion'])].append(r)
    summaries=[]
    for (task,condition,criterion),rs in sorted(groups.items()):
        scores=[r['score'] for r in rs if r['status']=='assessed']
        pairs=[(r['score'],human[(r['item_id'],criterion)]['score']) for r in rs
               if r['status']=='assessed' and human.get((r['item_id'],criterion),{}).get('status')=='assessed']
        summaries.append({'task':task,'condition':condition,'criterion':criterion,'n_items':len(rs),
             'statuses':dict(collections.Counter(r['status'] for r in rs)),
             'score_distribution':dict(collections.Counter(scores)),'median':statistics.median(scores) if scores else None,
             'human_comparable_pairs':len(pairs),'exact_agreement':sum(x==y for x,y in pairs)/len(pairs) if pairs else None,
             'linear_weighted_cohens_kappa':linear_kappa(pairs)})
    # Publication-level summaries keep nested paragraph calls visible; no pseudo-independent CI.
    article_scores=collections.defaultdict(list)
    for r in rows:
        if r['article_id'] and r['status']=='assessed':article_scores[(r['article_id'],r['condition'],r['criterion'])].append(r['score'])
    article_summary=[{'article_id':a,'condition':c,'criterion':cr,'n_paragraphs':len(v),'median':statistics.median(v)}
                     for (a,c,cr),v in sorted(article_scores.items())]
    neutral=load(out/'manifest.json').get('review_protocol')=='neutral-input-v1'
    interpretation=('Descriptive development review only. No held-out validity, recall, automatic-extension performance, or causal hierarchy improvement is established. '
        +('Case inputs share an identical comparison catalog. Specificity scores are conditional on this review material, not system eligibility or ontology-wide completeness.' if neutral
          else 'Conditions use different candidate catalogs; specificity scores are conditional on each catalog.'))
    report={'run_name':args.run_name,'validated_results':len(list(dest.glob('*.result.json'))),
            'failed_items':len([f for f in dest.glob('*.error.json') if not f.with_name(f.name.replace('.error.json','.result.json')).exists()]),
            'criterion_summaries':summaries,'publication_summaries':article_summary,'api_usage_records':usage,
            'interpretation':interpretation}
    dump(dest/'summary.json',report);write_jsonl(dest/'scores.jsonl',rows)
    lines=['# Judge pilot results','',f"Validated items: {report['validated_results']}. Failed items: {report['failed_items']}.",'',report['interpretation'],'',
           '| Task | Condition | Criterion | Scored | Median | Human pairs | Exact agreement | Weighted kappa |',
           '|---|---|---|---:|---:|---:|---:|---:|']
    for r in summaries:
        fmt=lambda v:'n/a' if v is None else f'{v:.3f}'
        lines.append(f"| {r['task']} | {r['condition']} | {r['criterion']} | {sum(r['score_distribution'].values())} | {fmt(r['median'])} | {r['human_comparable_pairs']} | {fmt(r['exact_agreement'])} | {fmt(r['linear_weighted_cohens_kappa'])} |")
    (dest/'summary.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'validated_results':report['validated_results'],'summary':str(dest/'summary.md')},indent=2))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare',help='Build and freeze source-linked packets offline')
    p.add_argument('--config',type=Path,default=HERE/'config_pilot10.json');p.add_argument('--out',type=Path,default=DEFAULT_OUT);p.set_defaults(func=prepare)
    p=sub.add_parser('run',help='Preview by default; --execute opts into paid API requests')
    p.add_argument('--out',type=Path,default=DEFAULT_OUT);p.add_argument('--task',choices=['A','B','C'])
    p.add_argument('--item-id',action='append');p.add_argument('--max-items',type=int)
    p.add_argument('--execute',action='store_true');p.add_argument('--model')
    p.add_argument('--run-name',default='sol_medium_10A10B10C_neutral01');p.add_argument('--max-output-tokens',type=int,default=5000)
    p.add_argument('--reasoning-effort',help='Optional, only if supported by the selected model');p.set_defaults(func=run)
    p=sub.add_parser('summarize');p.add_argument('--out',type=Path,default=DEFAULT_OUT)
    p.add_argument('--run-name',default='sol_medium_10A10B10C_neutral01');p.add_argument('--human',type=Path);p.set_defaults(func=summarize)
    p=sub.add_parser('check-connection',help='Verify HTTPS without sending an API key or calling a model')
    p.set_defaults(func=check_connection)
    args=parser.parse_args(argv)
    if getattr(args,'max_items',None) is not None and args.max_items<1:parser.error('--max-items must be positive')
    try:args.func(args)
    except (ValueError,RuntimeError,OSError,KeyError) as exc:
        print(type(exc).__name__+': '+str(exc),file=sys.stderr);return 1
    return 0


if __name__=='__main__':
    sys.exit(main())
