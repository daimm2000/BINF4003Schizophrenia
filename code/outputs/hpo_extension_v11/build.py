from base import *
from pathlib import Path
V='../taxonomy_revision_v10/'
J=json.load(open(V+'Schizophrenia_Taxonomy_v10.json'))
rev=json.load(open('reverse.json'))
assert len(h)==len(rev)==19894 and len(n)==92
H=lambda s:'HP:'+s
S={}
for line in open('scope.txt'):
 d,b,r,*ids=line.split()
 for i in ids:
  k=H(i);assert k in h and k not in S
  S[k]=('Positive' if d=='P' else 'Negative',b,{'Related':'Related finding','Indicator':'Conditional indicator'}.get(r,r))
alias={i:x['Exact reuse'] for i,x in t.items() if x['Exact reuse']}
assert len(alias)==8 and set(alias.values())<=S.keys()
def idof(k):return alias.get(k,k)
orig={x['Node ID']:x for x in J['nodes']}
def label(k):return h[k]['label'] if k in h else orig[k]['Preferred Clinical Term']
more={}
for line in '''0006803 N050 Native subtype. Keep vividness and verify visual modality before using the visual ancestor.
5200002 N123 Restricted repertoire differs from intensity. Describe range separately.
5200015 N123 Muted intensity is a specific expression profile. Retain beside broader reduction.
5200027 N120 Low initiation frequency does not establish decline or motivation.
5200102 N091 Social smiles are one observable channel. Do not infer blunting.
5200110 N120 Peer engagement is context specific. Verify opportunities and change.
5200203 N028 Position or movement content has no dedicated local modality.
5200210 N050 External self-view needs perceptual characterization. Do not infer hallucination from imagery.
5200214 N028 Body sensations form a distinct HPO category. Require perceptual evidence.
5200316 N120 Reduced communication need not reflect loss of social drive.
5200409 N010 A false memory differs from a belief that memories were altered.
5200415 N037 Label agrees but the definition lacks explicit persecution. Equivalence remains unresolved.
5200422 N033 Death or nonexistence of self or organs. Check content before choosing the Cotard subtype.
5200426 N040 Infestation requires a belief. A tactile perception alone is insufficient.
5200427 N010 A change in atmosphere can precede conviction. Do not infer a fixed belief.
5200428 N010 Identity replacement or alteration is a distinct delusional theme.
5200429 N010 Require delusional status in cultural context. Religious content alone is insufficient.'''.splitlines():
 k,i,why=line.split(' ',2);more[H(k)]=(i,why)
scope=[];nodes=[];edges=[];mapping=[];associations=[]
for i,x in t.items():
 k=x['HPO ID']
 mapping.append(dict(local=i,name=label(i),relation=x['Relation'],HPO=k,HPO_name=x['HPO label'],canonical=idof(i),action='Reuse HPO ID' if i in alias else 'Keep local ID',local_definition=x['Local definition'],official_definition=x['HPO definition'],reason=x['Review rationale'],source=n[i]['Source Locations']))
 if k:
  assert h[k]['label']==x['HPO label'] and h[k]['definition']==x['HPO definition']
for k,(dim,branch,role) in S.items():
 x=h[k];matches=[i for i,z in t.items() if z['HPO ID']==k]
 i=next((i for i in matches if i in alias),'')
 why=more[k][1] if k in more else ' | '.join(t[y]['Review rationale'] for y in matches)
 assert matches or k in more
 scope.append(dict(HPO=k,name=label(k),dimension=dim,role=role,branch=branch,prior_targets=', '.join(matches),local_anchor=more[k][0] if k in more else ', '.join(matches),decision='Reused' if i else 'Independent HPO term',review=why,official_definition=x['definition'],native_parents=', '.join(x['parents']),retrieval=', '.join(a for a,b in rev[k][1])))
 if not matches:associations.append(dict(hpo=k,local=more[k][0],type='review_neighbor',meaning=why))
 nodes.append(dict(id=k,name=label(k),origin='HPO',dimension=dim,role=role,local_id=i,official_definition=x['definition'],local_definition=t[i]['Local definition'] if i else '',source='HPO 2026-09-01'+(' + '+n[i]['Source Locations'] if i else '')))
for k,x in orig.items():
 if k in alias:continue
 nodes.append(dict(id=k,name=label(k),origin='Local' if k in n else 'Structure',dimension=t[k]['Dimension'] if k in n else '',role=x['Clinical role'] if k not in n else t[k]['Role'],local_id=k,official_definition='',local_definition=x['Harmonized Definition'],source=x['Source Locations']))
def edge(s,rel,o,basis,why,ref=''):
 edges.append(dict(subject=s,term=label(s),relation=rel,object=o,target=label(o),basis=basis,reason=why,ref=ref))
for x in read(V+'Edges'):
 edge(idof(x['Subject ID']),x['Relationship Type'],idof(x['Object ID']),'Clinical v1.0',x['Clinical Rationale'],x['Edge ID'])
# Native ancestry is kept intact in the base. Clinical paths are a separate projection.
for k,(dim,branch,role) in S.items():
 if k in alias.values():continue
 edge(k,'member_of','C002' if dim=='Positive' else 'C003','Scope','Retrieval only. '+role)
 key=k[3:]
 if key in ['0000738','0000746']:branch='O01' if key=='0000738' else 'O02'
 elif key in ['0025776','0025777','0025778','5200227','5200427','5200419','5200213','5200328']:pass
 elif key=='0006803':branch='N050'
 elif key in ['5200203','5200215','0033694']:branch=H('5200214')
 elif key in ['5200320','5200316']:branch=H('5200310')
 elif key=='4000092':branch=H('5200136')
 elif branch=='N010':branch=H('0000746')
 elif branch=='N028':branch=H('0000738')
 target=idof(branch)
 native=target in h[k]['parents'] and key not in ['0006803','5200214','5200419','5200427']
 edge(k,'is_a' if native else 'browse_under',target,'HPO projection' if native else 'Clinical navigation','Direct HPO parent' if native else 'Topic placement only. No inherited criteria or automatic code substitution.')
# Anchor the local root to the full base only, outside the focused view.
base_edges=[(k,q) for k,x in h.items() for q in x['parents']]
assert all(q in h for k,q in base_edges)
anchor=('O00','HP:0011446')
graph=collections.defaultdict(set)
for e in edges:
 if e['relation'] in ['is_a','browse_under']:graph[e['subject']].add(e['object'])
def depth(k,g,done,vis):
 if k in done:return done[k]
 assert k not in vis,k
 done[k]=1+max((depth(z,g,done,vis|{k}) for z in g.get(k,[])),default=0);return done[k]
ids={x['id'] for x in nodes}
assert len(ids)==len(nodes) and all(e['subject'] in ids and e['object'] in ids and e['subject']!=e['object'] for e in edges)
assert ids-set(graph)=={'O00','C002','C003'}
depths={};[depth(k,graph,depths,set()) for k in ids]
for x in nodes:
 k=x['id'];x['level']=depths[k] if k not in ('C002','C003') else '';x['parents']=', '.join(sorted(graph.get(k,[])))
full=collections.defaultdict(set)
for k,q in base_edges+[anchor]+[(e['subject'],e['object']) for e in edges if e['relation']=='is_a']:full[k].add(q)
done={};[depth(k,full,done,set()) for k in set(h)|ids]
assert set(h)|ids==set(done)
assert (set(done)-set(full))=={'HP:0000001','C002','C003'}
assert len({e['subject'] for e in edges if e['relation']=='member_of'})==len(S)+len(n)-8
screen=[]
for k,x in h.items():
 reason=[]
 if k in S:reason.append('Curated scope')
 if 'HP:0011446' in x['ancestors']:reason.append('Mental function')
 if rev[k][0]:reason.append('Top 10 retrieval')
 if any(y['HPO ID']==k for y in t.values()):reason.append('Earlier candidate')
 if re.search(r'hallucin|delusi|psychosis|psychotic|anhedon|avolit|alogia|motivatio|apathy|speech|gestures?|affective?\b|thought|social |eye contact|facial expression|paranoi|emotion|cataton|volition|incoher|mutism|neologism|suspicious|asocial|abulia|anergia|withdrawal|disorgani|tangential|passivity|hedonic',x['label']+' '+' '.join(sum(x['synonyms'].values(),[])),re.I):reason.append('Name or synonym')
 state='In focus' if k in S else 'Review only' if k[3:] in ('0002465','0002546','0005327','5200101','5200100','0012671','0030213','0030216','5200402') else 'Outside focus'
 screen.append(dict(id=k,name=label(k),state=state,screen=' | '.join(reason) or 'No signal',definition_present=bool(x['definition']),nearest=', '.join(i for i,s in rev[k][1])))
print(len(nodes),len(edges),max(depths.values()),collections.Counter(x['dimension'] for x in nodes),collections.Counter(x['relation'] for x in edges),len(base_edges),len(done))
for x in scope:
 k=x['HPO'];x['branch']=', '.join(sorted(graph[k]))
 x['boundary']='Require a documented phenomenon and assess context.' if x['role']=='Phenomenon' else 'Descriptive only. Never infer a symptom domain from this finding alone.'
 if k[3:] in ['0025776','0025777','0025778','5200227']:x['boundary']='Ignore control or delusion inheritance for clinical coding. Verify agency, timing and conviction independently.'
 if k[3:] in ['5200214','5200215','5200203','0033694']:x['boundary']='Native external-location ancestor may conflict. Verify modality and bodily location from evidence.'
 if k==H('5200415'):x['boundary']='Review required. Require persecutory intent separately. No automatic N037 substitution.'
 if k==H('5200427'):x['boundary']='Native parent is Delusion. Atmosphere alone does not establish a fixed belief.'
 if k==H('0006803'):x['boundary']='Visual ancestor requires visual evidence in addition to vividness.'
 if k in (H('5200213'),H('5200328')):x['boundary']='Do not infer social withdrawal from diminished responsiveness or expression.'
 if k==H('5200215'):x['boundary']+=' Prefer N041 when the internal location conflicts with inherited constraints.'
 if k==H('5200419'):x['boundary']='Verify external control belief. Native formal thought parent cannot independently establish disorganization.'
# Include the complete native parent structure and all local semantic metadata.
extra=read(V+'Enrichment')
for x in extra:
 assert not h[x['HPO ID']]['definition'] and x['Local definition proposal']==t[x['Local ID']]['Local definition']
def save(k,l):
 with open(k+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(l[0]));w.writeheader();w.writerows(l)
save('ScreenAll',screen)
save('NativeParents',[dict(child=k,parent=q) for k,q in base_edges])
meta={'version':'1.1','status':'research draft','base':J['hpo_release'],'native_term_count':len(h),'focus_root':'O00','base_root':'HP:0000001','extension_anchor':dict(subject=anchor[0],relation='is_a',object=anchor[1]),'policy':'Prefer the supported HPO code at equal specificity. One primary code per observation. Local terms require independent evidence of their distinguishing criteria. Never inherit patient assertions from graph traversal.'}
focus=dict(**meta,nodes=nodes,edges=edges,scope=scope,aliases=alias,alignment=mapping,neighbors=associations,definition_notes=extra,attributes=J['attributes'],indicator_rules=[x for x in J['indicator_conditions'] if x['Link status']=='Accepted'],local_reference=J['nodes'],local_reference_policy='Reference IDs in attributes, rules and provenance resolve through aliases. They are not extra nodes.')
assert len(focus['indicator_rules'])==28
json.dump(focus,open('Clinical_focus_v11.json','w'),ensure_ascii=False,indent=1)
with gzip.open('Full_HPO_extension_v11.json.gz','wt') as f:json.dump(dict(**focus,hpo_active=h),f,ensure_ascii=False)
summary=[]
def add(m,v,s):summary.append(dict(metric=m,count=v,interpretation=s))
add('Active HPO base',len(h),'Full HPO release 2026-09-01. All native terms and parent links remain in the compressed graph.')
add('HPO focus',len(S),'Curated positive and negative phenomena, indicators and related findings. Membership does not establish diagnosis.')
add('New reverse links',len(more),'No selected counterpart in the original 92-row alignment. Review neighbors do not imply equivalence.')
add('Local starting set',len(n),'All source IDs remain traceable through Alignment.')
add('Reused IDs',len(alias),'Eight exact matches pass the reuse check. Local definitions and source locations remain accessible.')
add('Local codes retained',len(n)-len(alias),'One exact concept has an ancestry conflict. Close and non-equivalent matches retain separate definitions.')
add('Full coding vocabulary',len(h)+len(n)-len(alias),'All active HPO plus distinct local identifiers. Structural nodes are not codes. Near synonyms remain possible.')
add('Clinical focus IDs',len(ids)-14,'59 HPO + 84 local. Identifier counts do not measure unique clinical meanings.')
for dim in ['Positive','Negative']:
 z=[x for x in nodes if x['dimension']==dim];add(dim,len(z),' • '.join(k+' '+str(v) for k,v in collections.Counter(x['role'] for x in z).items()))
add('Focus structure',14,'Root, eleven organizing classes and two retrieval groups.')
add('Focus depth',max(depths.values()),'Longest path including root and navigation. Full native HPO has its own hierarchy.')
add('Typed links',len(edges),' • '.join(k+' '+str(v) for k,v in collections.Counter(x['relation'] for x in edges).items()))
add('Definition fills',0,'All 59 focused HPO terms and all 87 selected mapping rows have definitions. Two unverified local glosses stay separate.')
add('Full graph checks','Pass','All native parent IDs resolve. Combined is_a graph acyclic. Groups are outside the class tree. Review remains necessary.')
for x in summary:print(x['metric'],x['count'])
W={}
for title,rows in [('Summary',summary),('HPO focus',scope),('Nodes',nodes),('Relationships',edges),('Alignment',mapping),('Reverse review',[x for x in scope if not x['prior_targets']]),('Definition proposals',extra),('Review queue',[x for x in screen if x['state']=='Review only']),('Indicator rules',focus['indicator_rules'])]:
 save(title.replace(' ','_'),rows)
 W[title]=[list(rows[0])]+[[str(x.get(k,'')) if isinstance(x.get(k,''),(dict,list)) else x.get(k,'') for k in rows[0]] for x in rows]
json.dump(W,open('workbook_data.json','w'))
