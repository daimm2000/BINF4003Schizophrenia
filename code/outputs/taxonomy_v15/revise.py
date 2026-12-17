"""Apply the clinical review to a new focus graph and refresh paired selections."""
import json, csv, collections, html
from pathlib import Path
dest=Path(__file__).resolve().parent
base=dest.parent
def load(path):
    return json.loads(path.read_text())
def save(name,data):
    (dest/name).write_text(json.dumps(data,ensure_ascii=False,indent=2))
d=load(base/'hpo_extension_v11/Clinical_focus_v11.json')
audit=load(base/'taxonomy_review_v15/Review.json')
nodes={x['id']:x for x in d['nodes']}
refs={x['Node ID']:x for x in d['local_reference']}
changes={}
for r in audit['nodes']:
    i=r['id']
    n=nodes[i]
    assert n['name']==r['name'] and n['official_definition']==r['official_definition']
    if r['decision']!='建议修订':
        continue
    assert not i.startswith('HP:')
    changes[i]=dict(before=n.copy(),reason=r['comment'])
    n.update(name=r['proposal_name'],local_definition=r['proposal_local_definition'])
# Distinguish the assessment construct from an isolated failure to initiate.
nodes['N065']['local_definition']='A diminished sense of direction in life, reflected in limited formation of personal goals or reduced drive to initiate or sustain activity toward them.'
nodes['N023']['local_definition']='A delusion that another person is in love with the individual.'
nodes['N083']['local_definition']='Clinically salient mistrust or suspicion concerning the intentions of others.'
guidance={
'N022':'A topic change after interruption supports this finding. Repetition is not required. A brief pause alone does not establish disorganized discourse.',
'N065':'Consider stated life goals and drive to initiate or sustain activity. Aimless time alone is insufficient. Preserve SDS assessment details separately.',
'N110':'Record physical anergia as the source label. Low activity alone does not establish fatigue or diminished motivation.',
'N060':'Use this grade only when severity or the grading convention is established. For an ungraded domain label retain the wording and use diminished emotional expression when supported.',
'N083':'Distinguish clinically concerning mistrust from reasonable caution. Establish a specific threat attribution and delusional conviction separately.',
'N076':'Ordinary personal relevance is insufficient. Assess conviction before coding a delusion of reference.'}
for i,c in changes.items():
    n=nodes[i]
    x=refs[i]
    x['Preferred Clinical Term']=n['name']
    x['Harmonized Definition']=n['local_definition']
    x['Defining Characteristics']=n['local_definition']
    if i in guidance:
        x['Clinical Boundary Notes']=guidance[i]
    if c['before']['name']!=n['name']:
        x['Source label retained']=c['before']['name']
    c['after']=n
refs['N022'].update({'Direct Parent IDs':'O04','Depth':2,'Paths to root':'N022 → O04 → O00','Required definition IDs':'N022, O00, O04'})
for m in d['alignment']:
    i=m['local']
    if i in changes:
        m.update(name=nodes[i]['name'],local_definition=nodes[i]['local_definition'])
        m['review_status']='Inherited correspondence. Recheck after definition revision.'
rule='Establish stimulus-linked disruption of discourse organization beyond a brief interruption, such as a topic shift that breaks coherence.'
for x in d['indicator_rules']:
    i=x['Indicator ID']
    if i in changes:
        x.update(Finding=nodes[i]['name'])
        x['Observable or reported']=nodes[i]['local_definition']
    if i=='N022':
        x['Interpretation rule']=rule
    if x['Construct ID'] in changes:
        x['Compared construct']=nodes[x['Construct ID']]['name']
parents=collections.defaultdict(list)
old_edges={}
for e in d['edges']:
    i,t=e['subject'],e['object']
    if e['relation']=='is_a' and i in changes:
        old_edges[e['ref']]=e.copy()
        e['reason']=nodes[i]['local_definition']+' Classified under the defining clinical domain.'
        e['basis']='Clinical focus 1.5'
    if i=='N022' and e['relation']=='is_a':
        e.update(object='O04',reason='Stimulus-linked interruption affects speech flow even when the speaker resumes coherently.')
    if t=='N022' and i=='N020':
        old_edges[e['ref']]=e.copy()
        e.update(reason=rule,basis='Clinical focus 1.5')
    e.update(term=nodes[i]['name'],target=nodes[e['object']]['name'])
    if e['relation'] in ('is_a','browse_under'):
        parents[i].append(e['object'])
def depth(i,path=()):
    assert i not in path,i
    if not parents[i]:
        assert i in ('O00','C002','C003')
        return 1
    return 1+max(depth(t,path+(i,)) for t in parents[i])
for i,n in nodes.items():
    if i not in ('C002','C003'):
        n.update(level=depth(i),parents=', '.join(parents[i]))
assert len({(e['subject'],e['relation'],e['object']) for e in d['edges']})==331
assert len(changes)==17 and len(nodes)==157
d.update(version='1.5',status='Research revision, pending adjudication',review_pending=[r['id'] for r in audit['nodes'] if r['decision']=='待裁决'],edge_review=[dict(subject=e['subject'],relation=e['relation'],object=e['object'],note=e['comment']) for e in audit['edges'] if e['decision'] in ('待裁决','复核继承','复核条件')])
save('Clinical_focus_v15.json',d)
source=base/'comparative_annotation_v14'
pairs=load(source/'paired_comparison.json')
updated=[]
for z in pairs:
    if z['taxonomy']=='N060':
        updated.append(z['id'])
        z.update(taxonomy='N064',taxonomy_grade=None,rationale='Ungraded affective blunting supports reduced expression. Severity is unspecified.',prior_basis='Grade withheld after scope revision')
    if z['taxonomy'] in changes or z['id'] in updated:
        n=nodes[z['taxonomy']]
        z.update(taxonomy_label=n['name'],taxonomy_definition=n['local_definition'],taxonomy_grade=None)
assert updated==['R091','R096','R159']
save('paired_comparison.json',pairs)
save('changes.json',dict(changes=changes,previous_edges=old_edges,ungraded_affect=updated))
esc=html.escape
doc=['<meta charset=utf-8><style>body{font:16px/1.5 system-ui;max-width:930px;margin:auto;padding:22px;color:#163952}section{border-top:1px solid #aac5cd}b{color:#067168}small{white-space:pre-line}</style><h1>修订对照 · 1.5</h1><p>17 项修订 · N022 从 O05 移至 O04。N020 线索规则同步更新。R091、R096、R159 由 N060 改用 N064，保留原文严重度未知。</p>']
for i,c in changes.items():
    a,b=c['before'],c['after']
    doc.append(f"<section><h3>{i} · {esc(b['name'])}</h3><p>{esc(c['reason'])}</p><p>原文 {esc(a['name'])} — {esc(a['local_definition'])}</p><p><b>修订 {esc(b['local_definition'])}</b></p><p>{esc(refs[i]['Clinical Boundary Notes'] or '')}</p><details><summary>来源</summary><small>{esc(b['source'])}</small></details></section>")
doc.append('<h2>待裁决</h2>')
for r in audit['nodes']:
    if r['id'] in d['review_pending']:
        doc.append(f"<p>{r['id']} · {esc(r['name'])} — {esc(r['comment'])}</p>")
(dest/'Changes.html').write_text(''.join(doc))
print('Changes',len(changes),'maximum display level',max(depth(i) for i in nodes),'paired selections',updated)
