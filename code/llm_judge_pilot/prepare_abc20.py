"""Freeze new random deduplicated sample offline (20 A, 20 B, 20 paired C)."""
import csv,gzip,json,random,re,collections
import judge as j
BASE=j.ROOT/'outputs'
out=BASE/'llm_judge_comparative_annotation_v14'/'ABC20'
SEED=121520
revised_out=BASE/'llm_judge_comparative_annotation_v15'/'ABC20'
calibrated_out=BASE/'llm_judge_comparative_annotation_v16'/'ABC20'
def build(out=out):
    fresh=out==calibrated_out
    seed=121516 if fresh else SEED
    revised=fresh or out==revised_out
    if (out/'runs').exists():raise SystemExit('Run directory exists; retain frozen packets.')
    out.mkdir(parents=True,exist_ok=True)
    src=BASE/'comparative_annotation_v14'
    ext=BASE/'hpo_extension_v11/Clinical_focus_v11.json'
    hp=BASE/'hpo_concept_alignment_v09/HPO_Parsed.json.gz'
    evidence=BASE/'hpo_mapping_audit_v091/Clinical_Evidence.csv'
    orig=BASE/'llm_judge_comparative_annotation_v10/ABC10/rubrics.json'
    files=[ext,hp,evidence,orig]+[src/f for f in ['shared_observations.json','paired_comparison.json','HPO_retrieval.json','Taxonomy_retrieval.json','metadata.json']]
    pairs=src/'paired_comparison.json'
    if revised:
        ext=BASE/'taxonomy_v15/Clinical_focus_v15.json'
        pairs=ext.with_name('paired_comparison.json')
        baseline=BASE/'llm_judge_comparative_annotation_v14/ABC20'
        if fresh: baseline=revised_out
        j.verify_frozen(baseline)
        previous=j.jsonl(baseline/'private_key_DO_NOT_SEND.jsonl')
        files=[ext,pairs,baseline/'private_key_DO_NOT_SEND.jsonl']+files[1:]
    T=j.load(ext); N={x['id']:x for x in T['nodes']}; L={x['Node ID']:x for x in T['local_reference']}; aliases=T['aliases']
    A={i:x for i,x in json.load(gzip.open(hp))['terms'].items() if not x['obsolete']}
    V={k:x for k,x in N.items() if x['dimension']}
    assert len(A)==19894 and len(V)==143
    R=j.load(pairs); S={x['id']:x for x in j.load(src/'shared_observations.json')}
    RH=j.load(src/'HPO_retrieval.json');RT=j.load(src/'Taxonomy_retrieval.json')
    assert len(R)==len(S)==216 and set(S)=={x['id'] for x in R}
    rng=random.Random(seed)
    def clean(s):
        s=re.sub(r'\b(?:HP:\d{7}|[NO]\d{2,3}|C00[23])\b',lambda m:N.get(aliases.get(m[0],m[0]),{}).get('name','[concept reference]'),s or '')
        return s
    def concept(k):
        x=N[k];return dict(label=x['name'],definition=clean(x['local_definition'] or x['official_definition']))
    def oldid(k):
        return N[k]['local_id'] if N[k]['local_id'] in L else None
    def oldconcept(k):
        x=L[k];return dict(label=x['Preferred Clinical Term'],definition=clean(x['Harmonized Definition']))
    def evidence_for(ids):
        seen=set();result=[]
        local_ids={aliases.get(k,k):k for k in L}
        for k in ids:
            q=oldid(k) if k in N else local_ids.get(k,k)
            if q in L:
                x=L[q]
                for eid in re.findall(r'[EV]\d+',x['Evidence IDs']):
                    if eid not in ev or eid in seen:continue
                    seen.add(eid);y=ev[eid];quote=y['Source text'].strip()
                    if quote or y['Review paraphrase']:
                        result.append(dict(document=y['Title'],location=clean(y['Location']),**{'source_excerpt' if quote else 'review_paraphrase_only':clean(quote or y['Review paraphrase'])}))
            if k in A:
                x=A[k];result.append(dict(document='Human Phenotype Ontology, 2026-09-01',location=x['label'],ontology_definition=clean(x['definition']),note='Ontology text is not independent clinical corroboration.'))
        return [dict(reference_id='S%d'%i,**x) for i,x in enumerate(result,1)]
    with evidence.open(encoding='utf-8-sig') as f:ev={x['Evidence ID']:x for x in csv.DictReader(f)}
    parents=collections.defaultdict(set);children=collections.defaultdict(set)
    edges=sorted({(e['subject'],e['object']) for e in T['edges'] if e['relation']=='is_a'})
    for a,b in edges:parents[a].add(b);children[b].add(a)
    def neighbors(k,other=None):
        ids=set(parents[k])|set(children[k])
        for a in parents[k]:ids|=children[a]
        if other:ids|=parents[other]|children[other]
        ids.discard(k);ids.discard(other)
        # stable random ordering, only candidates with labels and definitions.
        keys=sorted(ids);rng.shuffle(keys)
        return [concept(x) for x in keys[:16]]
    rub=j.load(orig)
    rubric={
       'A':{'A1':('Source fidelity','5 all defining meaning preserved; 4 minor issue; 3 one material omission; 2 major unsupported/omitted content; 1 contradiction.'),
            'A2':('Boundary clarity','5 clear relevant distinctions; 4 minor ambiguity; 3 one material boundary unclear; 2 multiple conflations likely; 1 explicit conflation.'),
            'A3':('Operational clarity','5 usable to distinguish supported/unsupported/unclear; 4 minor clarification; 3 common cases need interpretation; 2 vague; 1 unusable.')},
       'B':{'B1':('Subsumption validity','5 child entails parent; 4 minor clarification; 3 needs material qualification; 2 substantial mismatch; 1 valid counterexample.'),
            'B2':('Relation-type correctness','5 type clearly correct; 4 minor issue; 3 ambiguous type; 2 alternative better supported; 1 clearly wrong.'),
            'B3':('Placement specificity','5 no better supported intermediate in supplied catalog; 4 weak alternative; 3 plausible alternative; 2 substantial support for better placement; 1 clearly bypassed intermediate.')},
       'C':{'C1':('Evidence support','5 coded meanings supported; 4 minor mismatch; 3 broader/qualified meaning only; 2 major unsupported code; 1 contradiction.'),
            'C2':('Appropriate specificity','5 most specific supported available code; 4 slightly broad; 3 material distinction avoidably lost; 2 substantially broad or over-specific; 1 unsupported specificity.'),
            'C3':('Context fidelity','5 patient, assertion, time and attribution preserved; 4 minor omission; 3 material ambiguity; 2 major context errors; 1 reversed context.'),
            'C4':('Information preservation','5 all material focal distinctions retained; 4 minor loss; 3 one material loss; 2 several material losses; 1 fundamental semantic change.')}
    }
    for task,rs in rubric.items():
        for k,(name,anchors) in rs.items():
            # Keep provider schema unchanged, with compact per-score anchors.
            parsed=dict(re.findall(r'([1-5]) (.*?)(?=; [1-5] |\.$|$)',anchors))
            assert len(parsed)==5
            rub[task][k]={'name':name,'anchors':parsed}
    rub['version']='v14-compact-five-point'
    if revised:
        rub['version']='v15-compact-five-point'
        rub['A']['A3']['anchors']['3']='definition leaves common adequately documented cases ambiguous'
        rub['B']['B1']['anchors'].update({'3':'counterexample repairable by a material qualification','2':'major scope mismatch requiring redesign','1':'fundamentally incompatible parent'})
        rub['C']['C4']['anchors'].update({'5':'all material in-scope distinctions encoded','4':'minor in-scope loss','3':'one material in-scope loss','2':'multiple material in-scope losses','1':'fundamental loss or reversal of focal symptom meaning'})
    packets=[];private=[]
    def add(task,data,**key):packets.append((task,data,key))
    pool=sorted(k for k in L if k.startswith('N') and evidence_for([aliases.get(k,k)]))
    assert len(pool)==92, len(pool)
    if fresh:
        used={x['target'] for x in previous}
        pool=sorted(set(pool)-used)
        valid_edges=[edge for edge in edges if ' → '.join(edge) not in used]
    asample=rng.sample(pool,20)
    if revised and not fresh:
        assert set(asample)=={x['target'] for x in previous if x['task']=='A'}
    for i in asample:
        k=aliases.get(i,i);x=L[i]
        add('A',dict(candidate=oldconcept(i),boundary_guidance=clean(x['Clinical Boundary Notes']),comparison=neighbors(k),sources=evidence_for([k])),target=i,label=x['Preferred Clinical Term'])
    valid=valid_edges if fresh else edges
    bsample=rng.sample(valid,20)
    if revised and not fresh:
        # Follow the original children through reparenting.
        bsample=[tuple(x['target'].replace('N022 → O05','N022 → O04').split(' → ')) for x in previous if x['task']=='B']
        assert len(set(bsample))==20 and set(bsample)<=set(edges)
    for a,b in bsample:
        def paths(k,seen=()):
            if k in seen:raise ValueError('cycle')
            if not parents[k]:return [[k]]
            return [[k]+tail for u in sorted(parents[k]) for tail in paths(u,seen+(k,))]
        add('B',dict(edge=dict(subject=concept(a),relation='is_a',object=concept(b)),
            proposed_paths=[[concept(k)['label'] for k in [a]+p] for p in paths(b)],
            comparison=neighbors(a,b),sources=evidence_for([a,b])+[dict(reference_id='S%d'%(len(evidence_for([a,b]))+1),document='Submitted hierarchy design scope',location='Endpoint definitions',note='These definitions are the propositions to assess, not independent source evidence.',child=concept(a),parent=concept(b))]),target=' → '.join((a,b)),label=concept(a)['label']+' → '+concept(b)['label'],stratum='active')
    # sample source paragraph clusters, keeping rows whose first source is the same;
    # deduplicate exact focal text and shared observation IDs. Excerpts remain visibly labeled.
    groups=collections.defaultdict(list); texts={}
    for z in R:
        s=S[z['id']]
        for k,v in zip(s['source_ids'],s['context']):
            if k in texts:assert texts[k]==v
            texts[k]=v
        groups[s['source_ids'][0]].append(z)
    dedup={}
    for k in sorted(groups):
        normalized=' '.join(texts[k].split()).casefold()
        if normalized not in dedup:dedup[normalized]=k
    if fresh:
        seen_obs={i for x in previous if x['task']=='C' for i in x['observation_ids']}
        dedup={text:k for text,k in dedup.items() if k not in used and not any(z['id'] in seen_obs for z in groups[k])}
    csample=rng.sample(sorted(dedup.values()),20)
    if revised and not fresh:
        csample=sorted({x['target'] for x in previous if x['task']=='C'})
        assert len(csample)==20 and set(csample)<=set(dedup.values())
    def reprterm(k,arm):
        if arm=='HPO':
            x=A[k];return (x['label'],clean(x['definition']),tuple(sorted(A[p]['label'] for p in x['parents'] if p in A)))
        x=V[k];return (x['name'],clean(x['local_definition'] or x['official_definition']),tuple(sorted(N[p]['name'] for p in parents[k])))
    for pid in csample:
        zz=groups[pid]
        context=sorted({k for z in zz for k in S[z['id']]['source_ids'] if k!=pid})
        pids=[pid]+context;refs={k:'P%d'%i for i,k in enumerate(pids,1)}
        passages=[dict(reference_id=refs[k],role='focal' if k==pid else 'supporting',source_kind='excerpt' if 'Excerpt' in k else 'published passage',text=texts[k]) for k in pids]
        # Shared shortlist: actual codes, then top plausible candidates retrieved in each vocabulary.
        eligible={'HPO':set(),'Extended':set()}
        chosen={'HPO':{},'Extended':{}}
        for z in zz:
            for arm,field,retr,vocab in [('HPO','hpo',RH,A),('Extended','taxonomy',RT,V)]:
                q=z[field]
                if q:eligible[arm].add(q);chosen[arm][z['id']]=q
                for mode,ids in retr[z['id']].items():
                    plausible=[k for k in ids if k in vocab and (arm=='Extended' or k in V or 'HP:0011446' in A[k]['ancestors'])]
                    eligible[arm].update(plausible[:2])
        signatures={arm:{k:reprterm(k,arm) for k in eligible[arm]} for arm in eligible}
        entries=sorted(set(signatures['HPO'].values())|set(signatures['Extended'].values()));rng.shuffle(entries)
        alias={v:'T%03d'%i for i,v in enumerate(entries,1)}
        cat=[dict(term=alias[v],label=v[0],definition=v[1],parents=list(v[2])) for v in entries]
        for arm in ['HPO','Extended']:
            ann=[]
            for i,z in enumerate(zz,1):
                s=S[z['id']];q=chosen[arm].get(z['id'])
                # split stitched evidence by marker and verify each span against original passages
                spans=z['evidence'].split(' […] ')
                spans=[dict(text=t,reference_ids=[refs[k] for k in pids if t in texts[k]]) for t in spans if t]
                assert all(x['reference_ids'] for x in spans),(z['id'],spans)
                ann.append(dict(observation=i,evidence_spans=spans,finding=z['finding'],assertion=z['assertion'],role=z['role'],time='not separately structured; use the submitted evidence span',attribution='not separately structured; use the submitted evidence span',code=alias[signatures[arm][q]] if q else None))
            add('C',dict(passages=passages,annotations=ann,comparison_catalog=cat,permitted_for_C2=sorted(alias[v] for v in set(signatures[arm].values()))),target=pid,arm=arm,same_codes=all(z['hpo']==z['taxonomy'] for z in zz),observation_ids=[z['id'] for z in zz],lookup={alias[v]:k for k,v in signatures[arm].items()})
    rng.shuffle(packets)
    records=[]
    for i,(task,data,key) in enumerate(packets,1):
        uid='J%03d'%i;pack=dict(item_id=uid,task=task,criteria=rub[task],data=data);pack['packet_sha256']=j.digest(pack)
        records.append(pack);private.append(dict(item_id=uid,task=task,**key))
    assert collections.Counter(x['task'] for x in records)=={'A':20,'B':20,'C':40}
    j.write_jsonl(out/'judge_inputs.jsonl',records);j.write_jsonl(out/'private_key_DO_NOT_SEND.jsonl',private);j.dump(out/'rubrics.json',rub)
    (out/'original_paragraphs.md').write_text('# Focal source passages\n\n'+'\n\n'.join('## '+k+'\n\n'+texts[k] for k in csample))
    instructions=(j.HERE/'instructions_abc20.txt').read_text()
    if revised:
        instructions+=(j.HERE/'instructions_v15.txt').read_text()
    if fresh:
        examples=(j.HERE/'examples_v16.md').read_text()
        (out/'examples.md').write_text(examples)
        instructions+='\n'+examples
    (out/'instructions.txt').write_text(instructions)
    j.dump(out/'manifest.json',{k:j.file_hash(out/f) for f,k in [('judge_inputs.jsonl','packet_file_sha256'),('instructions.txt','instructions_sha256'),('rubrics.json','rubrics_sha256'),('private_key_DO_NOT_SEND.jsonl','private_key_sha256')]}|{'seed':seed,'eligible':{'A':len(pool),'B':len(valid),'C':len(dedup)},'counts':{'A':20,'B':20,'C_pairs':20,'requests':80},'inputs':{str(f.relative_to(BASE)):j.file_hash(f) for f in files}})
    print('Frozen 80 requests per provider, 20 C pairs. Eligible:',len(pool),len(valid),len(dedup))
if __name__=='__main__':build()
