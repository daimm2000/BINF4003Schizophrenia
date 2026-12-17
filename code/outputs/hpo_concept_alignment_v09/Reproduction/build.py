from source import *
from collections import Counter,defaultdict
verify()
assert o['checksum']==sha(hp)
q=json.load(open('../Retrieval_Trace.json'))
roles={x['Concept ID']:x['Membership role'] for x in a['membership_rules']}
dims={x['Concept ID']:'Positive' if x['Grouping']=='C002' else 'Negative' for x in a['membership_rules']}
cond={x['Indicator ID']:x for x in a['indicator_conditions']}
ledger=a['review_tables']['Evidence'];tr=a['review_tables']['Traceability']
def row(**k):return {s.replace('_',' '):v for s,v in k.items()}
def split(p):return [s.strip().split('|') for s in open(p)]
def dic(p):return {int(k):v for k,v in split(p)}
limits=dic('limits');missing=dic('missing');comp=dic('qualifiers')
gaps=defaultdict(list)
for name,ids in split('gapcodes'):
 for n in ids.split():gaps[int(n)].append(name)
def identifier(i):return 'N'+i.zfill(3) if i.isdigit() else i
def join(values,s=' | '):return s.join(dict.fromkeys(v for v in values if v)) or '—'
def term(h):return h+' '+label(h)
def syn(x):return join([k+' • '+', '.join(v) for k,v in x['synonyms'].items() if v],'\n')
def maps(f):
 out={}
 for head,p,d,r in split(f):
  k,m=head.split()
  out[identifier(k)]=(m,p,d,r.split())
 return out
first=maps('first_pass');final=maps('decisions');org=maps('org')
assert set(first)==set(final)==set(clin) and set(org)==set(nodes)-set(clin)
cats={'E':'Exact','C':'Close','B':'Broader','N':'Narrower','R':'Related','M':'No adequate match','U':'Unresolved'}
logic={'E':('Yes','Yes'),'B':('Yes','No'),'N':('No','Yes'),'R':('No','No'),'C':('Uncertain','Uncertain'),'M':('Not applicable','Not applicable'),'U':('Uncertain','Uncertain')}
def decode(m):return m[0],H(m[1:]) if m[1:] else None
def method(k,h):
 z=q[k];r=list(z['lexical'].get(h,[]))
 for f in ['first','second']:
  if h in z[f]:r.append(f+' weighted search rank '+str(z[f].index(h)+1))
 if h in z['neighborhood']:r.append(z['neighborhood'][h])
 if not r:r=['Supplementary clinical contrast • full-index label lookup: '+label(h)]
 return join(r)
def caveat(h):
 if not h:return 'No single primary target. Negative search evidence is provisional.'
 t=A[h]
 return join([missing.get(code(h))]+[s for i,s in limits.items() if H(i)==h or H(i) in t['ancestors']]) if any(H(i) in [h]+t['ancestors'] for i in limits) or code(h) in missing else 'Scope judged from the supplied entry, its synonyms and parent neighborhood.'
def hdata(h):
 if not h:return [None]*7
 t=A[h]
 return [label(h),t['definition'],syn(t),join(map(term,t['parents']),'\n'),join(map(term,t['ancestors']),'\n'),join(t['xref']),join(t['definition_source'])]
def altwhy(n,h,c):
 if code(h)==30213:return 'The definition permits subjective emotional loss or disconnection across valences. It does not isolate the outward channel or the clinical severity grade. Flat affect is a BROAD synonym, not an exact term.'
 if code(h)==5200227 and n['Node ID']=='N047':return 'External removal is optional in HPO.'
 if c=='U':return missing.get(code(h),'Scope unclear.')
 if c=='B':return 'The HPO umbrella includes the clinical finding but drops this restriction: '+n['Defining Characteristics']+'.'
 if c=='N':return 'Only one specific presentation is covered. The additional HPO restriction is given in the definition of '+label(h)+'.'
 return 'Overlap only. '+label(h)+' concerns '+(A[h]['definition'] or label(h)).split('. ')[0].rstrip('.')+'. The clinical requirement is '+n['Defining Characteristics']+'. Neither feature guarantees the other.'
def gate(k):
 s=a['inheritance_rules']['effective_constraints'].get(k,{})
 return join([z+' • '+nodes[z]['Harmonized Definition'] for z in s.get('all_of_definitions',[]) if z!=k]+s.get('necessary_restrictions',[]),'\n')
def initial(m):
 c,h=decode(m)
 return cats[c]+(' • '+term(h) if h else '')
def stattype(c):
 return {'E':'Equivalent single concept','C':'Overlapping definitions','B':'Broader representation','N':'Narrower representation','R':'Relevant but non-equivalent','M':'No sufficiently specific candidate verified','U':'Conflicting or incomplete documentation'}[c]
M=[];cand=[];O=[];reviews=[];composition=[];gaprows=[];search=[];one=[];many=[]
for k,(sel,preserved,why,alts) in {**final,**org}.items():
 n=nodes[k];title=n['Preferred Clinical Term'];c,h=decode(sel);clinical=k in roles
 ci=int(k[1:]) if clinical else -1
 selected=h if c not in 'UM' else None
 pool=([sel] if h else [])+alts
 assert 0<len(pool)<=10 and len({x[1:] for x in pool})==len(pool)
 ids=[H(x[1:]) for x in pool]
 x=q[k];sources=join([n['Source References'],n['Source Locations']],'\n')
 for j,s in enumerate(pool):
  cc,hh=decode(s);t=A[hh];primary=s==sel;dy=why if primary else altwhy(n,hh,cc)
  use='Selected' if hh==selected else 'Unresolved lead' if primary else 'Alternative reviewed'
  cand.append(row(Concept_ID=k,Clinical_term=title,Scope='Clinical' if clinical else 'Organization',HPO_ID=hh,HPO_label=label(hh),Disposition=use,Category=cats[cc],Clinical_to_HPO=logic[cc][0],HPO_to_clinical=logic[cc][1],Comparison=dy,Retrieval_method=method(k,hh),Clinical_queries=join(x['terms']),Expanded_query=x['expansion'],HPO_definition=t['definition'],Definition_status='Present' if t['definition'] else 'Missing in supplied release',Synonyms=syn(t),Parents=join(map(term,t['parents'])),Ancestors=join(map(term,t['ancestors'])),Children=join(map(term,t['children'])),Cross_references=join(t['xref']),Definition_source=join(t['definition_source']),Limitations=caveat(hh),Clinical_evidence=n['Evidence IDs']))
 search.append(row(ID=k,Label=title,Lexical_queries=join(x['terms']),Definition_query=n['Harmonized Definition'],Feature_query=n['Defining Characteristics'],Expansion=x['expansion'],Raw_hits=len(x['lexical']),Neighborhood_terms=len(x['neighborhood']),Screened_shortlist=join(map(term,ids)),Pass_2_decision=why,Trace='Retrieval_Trace.json → '+k))
 if not clinical:
  O.append(row(ID=k,Organization=title,Role=n['Node Type'],Definition=n['Harmonized Definition'],Selected_HPO_ID=selected,HPO_label=label(h) if h else None,HPO_definition=A[h]['definition'] if h else None,Category=cats[c],Clinical_to_HPO=logic[c][0],HPO_to_clinical=logic[c][1],Shared_feature=preserved,Scope=why,Alternatives=join(map(term,ids[1:] if h else ids)),Decision='Local retrieval grouping only' if k.startswith('C') else 'Local class retained independently',Evidence=sources));continue
 gap=join([{'C':'Definition mismatch','B':'Insufficient clinical specificity','N':'Excessive specificity','R':'Related but different finding','M':'Specific concept not identified','U':'Ambiguous or incomplete ontology definition'}.get(c)]+gaps[ci])
 if c=='E':gap='—'
 alt=join((term(i)+' ['+cats[s[0]]+']' for i,s in zip(ids,pool) if i!=selected),'\n')
 conf='Low' if c in 'UM' else 'High' if c=='E' or (c=='B' and ci in [6,35,49,51,52,70,104,112]) else 'Moderate'
 sub,rev=logic[c]
 limitation=caveat(h)
 if c=='U':limitation='Review only • '+term(h)+'. '+limitation
 hd=hdata(selected)
 r=row(Clinical_Concept_ID=k,Preferred_Clinical_Term=title,Mapping_Category=cats[c],Selected_HPO_ID=selected,HPO_Preferred_Label=hd[0],Clinical_to_HPO_Subsumption=sub,HPO_to_Clinical_Subsumption=rev,Information_Preserved=preserved,Information_Lost_or_Added='No material loss at the specified entry sense. Hierarchy cautions remain separate.' if c=='E' else why,Semantic_Justification=why,Gap_Category=gap,Mapping_Confidence=conf,Evidence_Limitations=limitation,Human_Reviewer_Decision=None,Clinical_Category=n['Clinical Category'],Clinical_Role=roles[k],Dimension=dims[k],Clinical_Definition=n['Harmonized Definition'],Essential_Characteristics=n['Defining Characteristics'],Inherited_Semantic_Constraints=gate(k),Clinical_Boundary_Notes=n['Clinical Boundary Notes'],Interpretation_Conditions=cond.get(k,{}).get('Interpretation rule','Use full clinical definition.'),Clinical_Source_References=sources,Clinical_Synonyms=n['Accepted Synonyms'],Original_Terms=join(x['terms'][1:]),Clinical_Evidence_IDs=n['Evidence IDs'],HPO_Definition=hd[1],HPO_Synonyms=hd[2],HPO_Direct_Parents=hd[3],Relevant_HPO_Ancestors=hd[4],Alternative_HPO_Candidates=alt,HPO_Definition_Status=('Present' if hd[1] else 'Missing') if selected else 'No selected ID',Review_lead=h if c=='U' else None,Source_entry_IDs=n['Original entry IDs'])
 r['Original Terms']=join([t['Record']+' '+t['Original term'] for t in tr if k in t['Nodes or hosts']],'\n')
 r['Mapping basis']='Entry-level meaning. Parent prose conflicts flagged.' if c=='E' else stattype(c)
 M.append(r)
 if c!='E':
  gaprows.append(row(ID=k,Clinical_term=title,Category=cats[c],Type=stattype(c),HPO_ID=selected,Gap=gap,Preserved=preserved,Lost_or_added=why,Possible_composition=comp.get(ci),Caution=limitation))
 if ci in comp:
  composition.append(row(ID=k,Term=title,Anchor=selected,Anchor_label=hd[0],Additional_information=comp[ci],Fit='Restrict broader anchor' if c=='B' else 'Partial comparison only. Qualifiers cannot undo an incompatible or narrower restriction.',Limit=why,Status='Illustrative narrative decomposition only. No formal expression or equivalence asserted.'))
 if len(pool)>1:
  one.append(row(ID=k,Term=title,Shortlist=len(pool),Primary=selected,Alternatives=alt,Decision=why,Preserve_separately=comp.get(ci) or n['Defining Characteristics']))
 prev=first[k][0]
 triggers=['Two-way scope check', 'Multiple candidates' if len(pool)>1 else '', 'Review required for '+cats[c], 'Lexical coincidence' if h in x['lexical'] else '', 'Missing candidate definition' if any(not A[i]['definition'] for i in ids) else '']
 reviews.append(row(ID=k,Clinical_term=title,Initial=initial(prev),Rechecked=initial(sel),Result='Revised' if prev!=sel else 'Confirmed',Triggers=join(triggers),Initial_reason=first[k][2],Review_rationale=why,Direction=sub+' / '+rev,Context=limitation,Review_type='Computational consistency review',Human_Reviewer_Decision=None))
def countids(rs):return Counter(x['Selected HPO ID'] for x in rs if x['Selected HPO ID'])
freq=countids(M)
for h,n in freq.items():
 if n<2:continue
 rr=[x for x in M if x['Selected HPO ID']==h]
 for x in rr:
  k=x['Clinical Concept ID'];reviews[clin.index(k)]['Triggers']+=' | Repeated selection '+h
  many.append(row(HPO_ID=h,HPO_label=label(h),Uses=n,Cluster=join(r['Clinical Concept ID'] for r in rr),Clinical_ID=k,Term=x['Preferred Clinical Term'],Category=x['Mapping Category'],Retain_feature=x['Essential Characteristics'],Loss=x['Information Lost or Added'],Consequence='Keep clinical IDs distinct. Reuse of a target cannot identify the original finding.'))
assert [x['Clinical Concept ID'] for x in M]==clin
cov=[]
for name,dim,role,den in [('All clinical concepts',None,None,92),('Clinical phenomena',None,'Phenomenon',53),('Conditional indicators',None,'Conditional indicator',28),('Related findings',None,'Related finding',11),('Positive dimension','Positive',None,56),('Negative dimension','Negative',None,36)]+[(g+' '+r.lower(),g,r,n) for r,ns in [('Phenomenon',[40,13]),('Conditional indicator',[9,19]),('Related finding',[7,4])] for g,n in zip(['Positive','Negative'],ns)]:
 rs=[x for x in M if (not dim or x['Dimension']==dim) and (not role or x['Clinical Role']==role)]
 assert len(rs)==den
 z=Counter(x['Mapping Category'] for x in rs);f=countids(rs)
 vals={'Group':name,'Denominator':den,'Exact %':z['Exact']/den,'Exact + Close %':(z['Exact']+z['Close'])/den,'Exact + Close':z['Exact']+z['Close']}
 for v in cats.values():vals[v]=z[v];vals[v+' %']=z[v]/den
 vals.update({'Rows with ID':sum(f.values()),'Distinct selected IDs':len(f),'Shared ID clusters':sum(v>1 for v in f.values()),'Rows sharing ID':sum(v for v in f.values() if v>1),'Excess uses':sum(f.values())-len(f)})
 cov.append(vals)
release={'File':hp.name,'Release date':o['version'].split('/')[-1],'Data version':o['version'],'SHA-256':o['checksum'],'Total terms':len(T),'Active terms':len(A),'Obsolete terms':len(T)-len(A),'Alternative IDs':len(o['alternative_ids']),'Obsolete records with active replacement':sum(x['obsolete'] and bool(x['resolved_active_ids']) for x in T.values()),'Frozen input SHA-256':sha(base)}
for scope,terms in [('All',T),('Active',A)]:
 release.update({scope+' with definition':sum(bool(x['definition']) for x in terms.values()),scope+' with synonym':sum(any(x['synonyms'].values()) for x in terms.values()),scope+' is_a arcs':sum(len(x['parents']) for x in terms.values())})
print(release)
print('candidates',len(cand),len(one),len(many),len(composition),len(gaprows))
for x in cov:print(x['Group'],[x[t] for t in cats.values()],x['Distinct selected IDs'],x['Shared ID clusters'])
def write(file,rs):
 with open('../'+file+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
out='Schizophrenia_HPO_Alignment_v09'
clinicalCandidates=[x for x in cand if x['Scope']=='Clinical']
stats=cov[0]
def sm(k,v,note):return row(Measure=k,Count=v,Base=92,Rate=v/92,Interpretation=note)
summary=[sm('Strict equivalence',stats['Exact'],'Exact alone, assessed at the specific HPO entry sense. Read parent caveats.'),sm('Exact or close',stats['Exact + Close'],'Includes approximate correspondence. Close cannot be substituted without review.')]
summary.extend(sm(v,stats[v],stattype(c)) for c,v in cats.items())
summary+= [sm('Rows with a selected ID',stats['Rows with ID'],'Includes Related targets. Each unresolved and unsuccessful search remains in the denominator.')]
for k,v,info in [('Distinct selected IDs',len(freq),'Counts unique targets across categories, including Related.'),('Shared target clusters',stats['Shared ID clusters'],'At least two clinical IDs select the same target.'),('Rows sharing targets',stats['Rows sharing ID'],'Within-group counts are calculated separately.'),('Clinical candidate pairs',len(clinicalCandidates),'Reviewed shortlist, not the search universe.'),('Organizational nodes',14,'Analyzed separately and excluded from all coverage rates.'),('Active HPO terms',len(A),o['version']),('Second-pass changes',sum(x['Result']=='Revised' for x in reviews),'Computational consistency review. Independent adjudication pending.')]:summary.append(row(Measure=k,Count=v,Base=None,Rate=None,Interpretation=info))
checks=[]
def check(t,ok,why):
 checks.append(row(Check=t,Result='PASS' if ok else 'FAIL',Evidence=why))
 assert ok,t
check('Release integrity',sha(hp)==o['checksum'] and len(T)==hp.read_text().count('[Term]'),'Complete OBO stanza count and SHA-256 compared.')
check('Alternative IDs',all(i in T for i in o['alternative_ids'].values()),'Alternative IDs point to primary records. Only explicit replaced_by chains resolved. Consider remains advisory.')
check('Clinical decisions',len(M)==len(set(r['Clinical Concept ID'] for r in M))==92,'One decision per frozen clinical ID.')
check('Organizational decisions',len(O)==14 and set(org).isdisjoint(clin),'Root, 11 intermediate classes and two retrieval groupings excluded.')
check('Candidate scope',all(r['HPO ID'] in A for r in cand) and set(freq)<=A.keys(),'Only active primary identifiers used.')
check('Shortlists',all(1<=len({r['HPO ID'] for r in cand if r['Concept ID']==k})<=10 for k in nodes) and len({(x['Concept ID'],x['HPO ID']) for x in cand})==len(cand),'No duplicate candidate pair. Both weighted passes and traversal recorded.')
check('Directional logic',all((r['Clinical to HPO'],r['HPO to clinical'])=={'Exact':('Yes','Yes'),'Broader':('Yes','No'),'Narrower':('No','Yes')}.get(r['Category'],logic['U'] if r['Category'] in ('Close','Unresolved') else logic['R']) for r in cand),'HPO scope is relative to the clinical reference.')
check('Subgroup reconciliation',len(cov)==12 and all(sum(r[t] for t in cats.values())==r['Denominator'] for r in cov),'Totals include unresolved rows. Frozen denominators checked individually.')
for v in cats.values():assert stats[v]==sum(r[v] for r in cov[1:4])==sum(r[v] for r in cov[4:6])==sum(r[v] for r in cov[6:])
check('Unassigned decisions',all(bool(r['Selected HPO ID'])==(r['Mapping Category'] not in ('Unresolved','No adequate match')) for r in M),'Both unresolved ID leads are retained only in the review fields.')
check('Entry evidence',all(r['Semantic Justification'] and r['HPO Definition'] and r['Clinical Definition'] and r['Inherited Semantic Constraints'] for r in M if r['Mapping Category']=='Exact'),'Both scope tests and substantive definitions required. Clinical validity not certified.')
check('Definition gaps',all((r['HPO definition']==A[r['HPO ID']]['definition']) and (bool(r['HPO definition']) or r['Definition status'].startswith('Missing')) for r in cand),'No replacement text inserted for missing HPO definitions.')
check('Shared targets',len(many)==stats['Rows sharing ID'] and len(freq)==stats['Distinct selected IDs'],'Clinical rows, shared clusters and distinct IDs counted separately.')
check('Gap coverage',len(gaprows)==92-stats['Exact'] and len(reviews)==92,'Every non-Exact row has a gap record. Every clinical concept has a review record.')
check('Source continuity',all(set(r['Clinical Evidence IDs'].split(', '))<={t['Evidence ID'] for t in ledger} for r in M),'Each clinical evidence key resolves. The v0.8.1 manifest, CSV files, inheritance JSON and Excel rows were verified.')
check('Trace consistency',all(any(t['Concept ID']==r['Clinical Concept ID'] and t['HPO ID']==r['Selected HPO ID'] and t['Category']==r['Mapping Category'] for t in cand) for r in M if r['Selected HPO ID']),'Selected targets and decisions agree with the candidate ledger.')
releaseRows=[row(Metric=k,Value=v) for k,v in release.items()]
src=a['review_tables']['Sources']
src=src+[dict(zip(src[0],['HPO','Ontology',o['version'],str(hp),'User-supplied file only. See release checksum.','Human Phenotype Ontology','HPO','2026'])),dict(zip(src[0],['EMP','Supporting','PMID 34008477','https://pubmed.ncbi.nlm.nih.gov/34008477/','HPO emotional dearth reference. Abstract about lived emptiness. No grade definition inferred.','Understanding the typical presentation of emptiness: a study of lived-experience','See PubMed','2021']))]
sheets={'Summary':summary,'HPO Release Information':releaseRows,'All 92 Clinical Mappings':M,'Positive Phenomena':[x for x in M if x['Dimension']=='Positive' and x['Clinical Role']=='Phenomenon'],'Negative Phenomena':[x for x in M if x['Dimension']=='Negative' and x['Clinical Role']=='Phenomenon'],'Conditional Indicators':[x for x in M if x['Clinical Role']=='Conditional indicator'],'Related Findings':[x for x in M if x['Clinical Role']=='Related finding']}
for name,c in zip(['Exact Matches','Close Matches','Broader Matches','Narrower Matches','Related Matches','No Adequate Match','Unresolved Mappings'],cats.values()):sheets[name]=[r for r in M if r['Mapping Category']==c]
sheets.update({'All Candidate Terms':cand,'Mapping Review Log':reviews,'Semantic Gap Analysis':gaprows,'Many-to-One Mappings':many,'Compositional Candidates':composition,'Organizational Alignment':O,'Coverage Statistics':cov,'Source References':src,'Validation Checks':checks,'One-to-Many Review':one,'Search Log':search,'Clinical Evidence':ledger})
files={'Clinical_HPO_Crosswalk':M,'HPO_Candidate_List':cand,'Semantic_Gap_Analysis':gaprows,'Organizational_Alignment':O,'Coverage_Statistics':cov,'Mapping_Review_Log':reviews,'Many_to_One':many,'One_to_Many':one,'Compositional_Candidates':composition,'Search_Log':search}
for k,rs in files.items():write(k,rs)
def dump(k,x):Path('../'+k+'.json').write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False))
dump('Validation_Report',dict(version='0.9',checks=checks,release=release,statistics=cov,post_export='Release_Verification.json'))
dump(out,dict(version='0.9',release=release,scope='Entry-level clinical correspondence. No hierarchy reconciliation. HPO relative to clinical concept.',status='Computational review pending independent adjudication',**files,summary=summary,source_references=src,clinical_evidence=ledger,source_traceability=tr,validation=checks))
book={}
for i,(name,rs) in enumerate(sheets.items()):
 assert all(list(x)==list(rs[0]) for x in rs)
 widths=[min(67,max(16,min(len(h)+4,29),int(sorted(len(str(x[h] or '')) for x in rs)[int(len(rs)*.90)]*.8))) for h in rs[0]]
 if i==0:widths=[33,14,12,15,67]
 if i==1:widths=[42,90]
 if 2<=i<=13:widths[:7]=[19,35,21,19,33,21,21]
 if name=='Coverage Statistics':widths[0]=37
 for j,h in enumerate(rs[0]):
  if h in ['Clinical Source References','Inherited Semantic Constraints','HPO Direct Parents','Relevant HPO Ancestors','Ancestors','Children','Clinical Evidence IDs','Original Terms']:widths[j]=72
 title='Schizophrenia   /   HPO concept alignment     •     v0.9' if not i else '%02d    %s     •     %d records'%(i+1,name,len(rs))
 book[name]=[title,widths,[list(rs[0])]+[list(x.values()) for x in rs]]
json.dump([book],open('data.json','w'))
print(len(clinicalCandidates),len(cand),len(checks))
