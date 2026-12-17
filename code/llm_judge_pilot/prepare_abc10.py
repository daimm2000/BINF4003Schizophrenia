"""Build the development sample offline. No outcome-dependent sampling."""
import csv, gzip, json, random, re
import judge as j
base=j.ROOT/'outputs'
src=base/'comparative_case_annotation_v10'
out=base/'llm_judge_comparative_annotation_v10'/'ABC10'
A={'006':'049 051','045':'001 044','046':'024 047','044':'015 045','008':'024 010',
   '054':'068 121','059':'069 067','060':'061 064 066','068':'054 121','120':'058 108'}
B=[('006','N049'),('045','N001'),('046','N024'),('008','O03'),('044','N024'),
   ('056','N055'),('060','N064'),('104','O09'),('120','O07'),('068','N054')]
# Prespecified nearby alternatives. Neither the arm nor the chosen code determines ordering.
C={'01:P011':'075 105 055 057 120 088','02:P011':'021 019 046 037 010 041 008',
   '03:P004':'120 057 037 058','04:P016':'068 054 060 064 111 120',
   '09:P011':'069 067 059 120 045 046 008 001','12:P011':'006 049 001 051',
   '14:P007':'024 046 074 049 001','15:P003':'010 037 050 001',
   '19:P017':'006 049 055 059 001','20:P005':'037 049 001 006'}
extra={'01':'5200216 5200328','02':'5200419 5200215','03':'0000745','04':'0025766 5200310 4000072',
       '09':'0025778 0000745 0025780','12':'0000738','14':'0025776 5200419','15':'5200415','19':'0000741','20':'0000746'}
def build():
    out.mkdir(parents=True,exist_ok=True)
    if (out/'runs').exists(): raise SystemExit('Run directory exists. Do not rebuild an active sample.')
    tax=base/'taxonomy_semantic_audit_v081/Schizophrenia_Taxonomy_v081.json'
    ev=base/'hpo_mapping_audit_v091/Clinical_Evidence.csv'
    hp=base/'hpo_concept_alignment_v09/HPO_Parsed.json.gz'
    orig=base/'llm_judge_taxonomy_v05/rubrics.json'
    files=[tax,ev,hp,orig]
    def read(f):
        path=src/f
        assert j.file_hash(path)==j.load(src/'manifest.json')[f],f
        files.append(path)
        return j.load(path)
    paragraphs=read('source_paragraphs.json')
    raw=read('shared_observations.json')
    arms=[read(x+'.json') for x in ('hpo_only','hpo_plus_local')]
    assert len(raw)==len(arms[0])==len(arms[1])==223
    for a in arms:
        for x,y in zip(raw,a):
            assert all(x[k]==y[k] for k in ('id','evidence','paragraph','time','assertion','source','finding'))
    with gzip.open(hp) as f:h={i:x for i,x in json.load(f)['terms'].items() if not x['obsolete']}
    assert len(h)==19894
    t=j.load(tax);n={x['Node ID']:x for x in t['nodes']}
    with ev.open(encoding='utf-8-sig') as f:e={x['Evidence ID']:x for x in csv.DictReader(f)}
    def concept(i):
        x=n[i]
        return dict(label=x['Preferred Clinical Term'],definition=x['Harmonized Definition'])
    def guidance(i):
        return re.sub(r'\b[NO]\d{2,3}\b', lambda match:concept(match[0])['label'],n[i]['Clinical Boundary Notes'])
    def sources(ids):
        rows=[]
        for i in ids:
            for k in re.findall('[EV][0-9]+',n[i]['Evidence IDs']):
                x=e[k]
                quote=x['Source text'].strip()
                if not quote and not x['Review paraphrase']:continue
                row={'document':x['Title'],'location':x['Location'],
                     'source_excerpt' if quote else 'review_paraphrase_only':quote or x['Review paraphrase']}
                if row not in rows:rows.append(row)
        assert any('source_excerpt' in r for r in rows),ids
        return [dict(reference_id='S%d'%i,**r) for i,r in enumerate(rows,1)]
    rub=j.load(orig)
    rng=random.Random(121510)
    tasks=[]
    def add(task,data,**private):
        tasks.append((task,data,private))
    for code,near in A.items():
        i='N'+code
        add('A',dict(candidate=concept(i),boundary_guidance=guidance(i),
            comparison=[concept('N'+v) for v in near.split()],sources=sources([i])),target=i,label=concept(i)['label'])
    for code,b in B:
        a='N'+code
        group,edge,=next((k,x) for k in ['edges','rejected_relationships'] for x in t[k]
            if (x['Subject ID'],x['Object ID'],x['Relationship Type'])==(a,b,'is_a'))
        path=[concept(k)['label'] for k in re.findall('[ON][0-9]+',n[b]['Paths to root'])]
        add('B',dict(edge=dict(subject=concept(a),relation='is_a',object=concept(b)),
            proposed_path=[concept(a)['label']]+path,
            comparison=[concept(k) for k in sorted(n) if k not in (a,b) and not k.startswith('C')],
            sources=sources([a,b])),target=edge['Edge ID'],label=' → '.join([concept(a)['label']]+path),
            stratum='active' if group=='edges' else 'challenge')
    sample=[]
    for code,near in C.items():
        pid='SCZ20-'+code;para=paragraphs[pid]
        f=base/'case_report_selection_20/case_mapping_pilot'/(pid[:8]+'_paragraphs.json')
        files.append(f)
        assert para==next(x for x in j.load(f)['paragraphs'] if x['paragraph_id']==pid)
        idx=[i for i,x in enumerate(raw) if x['paragraph']==pid]
        ids={'N'+k for k in near.split()}|{'HP:'+k for k in extra[code[:2]].split()}
        ids.update(a[i]['code'] for a in arms for i in idx if a[i]['code'])
        ids=sorted(ids);rng.shuffle(ids)
        alias={k:'T%02d'%v for v,k in enumerate(ids,1)}
        catalog=[]
        for k in ids:
            if k in h:
                info=dict(label=h[k]['label'],definition=h[k]['definition'],parents=[h[z]['label'] for z in h[k]['parents'] if z in h])
            else:
                info=concept(k)
                note=guidance(k)
                info['definition']+=' '+note
                info['parents']=[concept(z)['label'] for z in re.findall('[NO][0-9]+',n[k]['Direct Parent IDs'])]
            catalog.append(dict(term=alias[k],**info))
        unchanged=all(arms[0][i]['code']==arms[1][i]['code'] for i in idx)
        sample.append(f"## {pid} | PMID {raw[idx[0]]['pmid']} | {para['section']}\n\n{para['text']}\n")
        for arm,a in enumerate(arms):
            ann=[]
            for k,i in enumerate(idx,1):
                row=a[i];assert row['evidence'] in para['text']
                ann.append(dict(observation=k,experiencer='index patient',evidence_span=row['evidence'],
                    finding=row['finding'],assertion=row['assertion'],time=row['time'],attribution=row['source'],
                    code=alias.get(row['code'])))
            permitted=[v for k,v in alias.items() if arm or k in h]
            add('C',dict(passages=[dict(reference_id='P1',section=para['section'],text=para['text'])],
                annotations=ann,comparison_catalog=catalog,permitted_for_C2=permitted),
                target=pid,arm=['HPO','Extended'][arm],same_codes=unchanged,lookup={v:k for k,v in alias.items()},
                observation_ids=[raw[i]['id'] for i in idx])
    rng.shuffle(tasks)
    packets=[];private=[]
    for i,(task,data,meta) in enumerate(tasks,1):
        uid='J%03d'%i
        pack=dict(item_id=uid,task=task,criteria=rub[task],data=data)
        pack['packet_sha256']=j.digest(pack)
        packets.append(pack);private.append(dict(item_id=uid,task=task,**meta))
    j.write_jsonl(out/'judge_inputs.jsonl',packets);j.write_jsonl(out/'private_key_DO_NOT_SEND.jsonl',private)
    j.dump(out/'rubrics.json',rub)
    text=(j.HERE/'instructions.txt').read_text().split('Each paired submission')[0]
    text=text.replace('[TASK A]','Use only reference_id values (S1 etc. or P1) for citations. Review paraphrases are indirect evidence, never original quotations.\n\n[TASK A]').replace('[TASK C]',"""Score the proposed immediate edge. Check the upward path for conflicts separately in critical_issues. Do not assume inherited constraints to prove the edge itself. The comparison catalog is unordered and includes alternatives outside this branch.

[TASK C]""")
    text+="""
P1 is the verbatim focal paragraph. Review all observations, including explicitly uncoded ones. Score one bundle per criterion. Cite P1 for scored criteria. A null code is an abstention, not a positive annotation. Assess C1 on coded assertions, C2 only against permitted_for_C2. Other catalog entries are context only. Do not penalize an unavailable alternative on C2. If no codes were submitted, C1 and C2 are not applicable. For C3 check context including the explicit uncoded rows. Improvement does not imply absence. For C4 assess what the codes and assertion fields preserve relative to the entire focal paragraph, including distinctions unavailable to this submission. Do not count free text alone as coded coverage. Distinguish omitted observations from unavoidable vocabulary gaps. Never reward unsupported detail. Catalogs are focused shortlists, not proof of vocabulary-wide absence.
Return separate unsupported_inference and redundant_annotation flags as yes, no or uncertain. Explain yes or uncertain by observation number in critical_issues. Repeated mentions at distinct times need not be redundant.
"""
    (out/'instructions.txt').write_text(text)
    (out/'original_paragraphs.md').write_text('# Original evaluation paragraphs\n\n'+'\n'.join(sample))
    j.dump(out/'manifest.json',{k:j.file_hash(out/f) for f,k in [('judge_inputs.jsonl','packet_file_sha256'),('instructions.txt','instructions_sha256'),('rubrics.json','rubrics_sha256'),('private_key_DO_NOT_SEND.jsonl','private_key_sha256')]}|{'inputs':{str(f.relative_to(base)):j.file_hash(f) for f in files}})
    print(len(tasks),'packets')
if __name__=='__main__':build()
