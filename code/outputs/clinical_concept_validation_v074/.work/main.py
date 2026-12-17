from i import *
import csv,os,zipfile,re,collections,glob,textwrap,hashlib,openpyxl
from collections import Counter
def read(f):return [s.strip().split('|') for s in open(f)]
def indexed(f):return {int(x[0]):x[1:] for x in read(f)}
rows=read('rows');ch=indexed('channels');ext=indexed('extra');sem=indexed('sem');queries=json.load(open('search.json'))
ext[45][1]='Case 1, p.9, auditory hallucinations, 4. What?'
def idn(j):return 'N%03d'%j
def join(xs):return ', '.join(dict.fromkeys(xs)) or '—'
def get(n):return c[n-1]['Preferred clinical term']
def add(d,**kw):return dict(d,**{k.replace('_',' '):v for k,v in kw.items()})
def rec(**kw):return add({},**kw)
def pick(x,*keys):return {k:x[k] for k in keys}
# Reconcile the Excel inputs and their companion data
checks=[]
for f in sorted(glob.glob('../../*v07*/*.xlsx')):
 if '074' in f:continue
 w=openpyxl.load_workbook(f,read_only=True,data_only=True)
 values=set(str(v) for s in w for row in s.values for v in row if v)
 assert all(x['Record ID'] in values for x in b[13]) and all(x['Entry ID'] in values for x in b[1])
 if '073' in f:assert all(x['Preferred clinical term'] in values for x in c) and all(x['Evidence ID'] in values for x in b[10])
 checks.append([os.path.basename(f),hashlib.sha256(open(f,'rb').read()).hexdigest()])
assert len(checks)==4
# direct page checks against the supplied DSM
import pypdfium2 as pdf
doc=pdf.PdfDocument(b[20][0]['Reference'])
for pg,key in [(209,'derailment'),(210,'Avolition'),(223,'Disorganized speech'),(226,'unseen person'),(230,'command')]:
 txt=doc[pg-1].get_textpage().get_text_range()
 assert key.lower() in txt.lower(),pg
titles=['Diagnostic and Statistical Manual of Mental Disorders, Fifth Edition, Text Revision','Clinical Descriptions and Diagnostic Requirements for ICD-11 Mental, Behavioural or Neurodevelopmental Disorders','The ICD-10 Classification of Mental and Behavioural Disorders. Clinical descriptions and diagnostic guidelines','Canadian Guidelines for the Assessment and Diagnosis of Patients with Schizophrenia Spectrum and Other Psychotic Disorders','EPA guidance on assessment of negative symptoms in schizophrenia','The NIMH-MATRICS Consensus Statement on Negative Symptoms','Methods for assessing positive and negative symptoms','Diagnostic Interview for Genetic Studies 3.0, SAPS form','Diagnostic Interview for Genetic Studies Reference Manual 3.0','The positive and negative syndrome scale (PANSS) for schizophrenia','Saudi MOH schizophrenia guideline, PANSS Quikscore reproduction','The Brief Negative Symptom Scale: Psychometric Properties','The Clinical Assessment Interview for Negative Symptoms (CAINS): Final Development and Validation','Clinician-Rated Dimensions of Psychosis Symptom Severity','Scales to measure dimensions of hallucinations and delusions: the psychotic symptom rating scales (PSYRATS)','Symptom Dimensions of the Psychotic Symptom Rating Scales in Psychosis: A Multisite Study','Positive and Negative Syndrome Scale (PANSS) Rating Criteria','Manual for the Clinical Assessment Interview for Negative Symptoms (CAINS)','The tail wagging the dog: the diagnostic accuracy of first rank symptoms']
authors=['American Psychiatric Association','WHO','WHO','Addington et al.','Galderisi et al.','Kirkpatrick et al.','Andreasen','NIMH DIGS','NIMH DIGS','Kay et al.','Saudi Ministry of Health','Kirkpatrick et al.','Kring et al.','American Psychiatric Association','Haddock et al.','Woodward et al.','Reproduction issuer unconfirmed','Blanchard et al.','Townsend and De Giorgi']
refs=[add(x,Title=t,Author_or_body=u,Year=(re.findall(r'(?:19|20)\d\d',x['Edition']) or ['Undated'])[-1]) for x,t,u in zip(b[20],titles,authors)]
for code,title,auth,yr,url,loc in [
('J','Command hallucinations, compliance, and risk assessment','Hersh and Borum','1998','https://jaapl.org/content/jaapl/26/3/353.full-text.pdf','p.353 abstract, PMID 9785279'),
('T','Practise Psychiatry: A Guide Through Vignettes and MCQs','Khoe, Chang and Ho','2025','https://assets.cambridge.org/97810094/58665/excerpt/9781009458665_excerpt.pdf','Case 1 p.9, item 4. What?'),
('K','APA Dictionary of Psychology, delusional disorder','American Psychological Association','2023','https://dictionary.apa.org/delusional-disorder','Opening paragraph, historical criterion only'),
('M','APA Dictionary of Psychology, magical thinking','American Psychological Association','2018','https://dictionary.apa.org/magical-thinking','Opening definition'),
('F','The felt-presence experience: from cognition to the clinic','Barnby et al.','2023','https://pubmed.ncbi.nlm.nih.gov/36990104/','Abstract, DOI 10.1016/S2215-0366(23)00034-2')]:
 refs.append(dict(zip(refs[0],[code,'Supplement',auth+' '+yr,url,loc,title,auth,yr])))
sources={x['Document']:x for x in refs}
print(list(refs[0]),refs[-1])
names={67:'Reduced self-initiation',70:'Altered intensity or quality of colors or sounds',72:'Bizarre dress or appearance',75:'Behavior suggesting hallucinations',81:'Felt presence',82:'Contextually inappropriate social or sexual behavior',90:'Diminished capacity for intimacy and closeness',104:'Reduced vocal modulation',109:'Reduced expressive gestures',121:'Reduced spontaneous elaboration',123:'Reduced facial emotional expression'}
aliases={18:'Loose associations (DSM usage)',21:'Formal thought disorder (DSM and WHO positive domain)',29:'Illogical thinking',30:'Word salad (DSM severe form)',64:'Affective flattening, flattening of affect (Canadian convention only)',68:'Paucity of speech, reduced speech quantity',81:'Felt presence of an unseen person',104:'Lack of vocal inflections',109:'Paucity of expressive gestures',123:'Unchanging facial expression (DIGS graded item)'}
decision={'+':'RETAIN_PHENOMENON','!':'CONDITIONAL_INDICATOR','i':'RETAIN_INDICATOR','?':'DEFER','x':'EXCLUDE','@':'ATTRIBUTE','m':'ASSESSMENT_METADATA','=':'MERGE'}
catnames=dict(zip('ABCD',['Positive clinical phenomena','Negative clinical phenomena','Positive clinical indicators','Negative clinical indicators']))
statuses=['Explicit original definition','Descriptive or operational original definition','Direct definition in another clinical source','Multiple supported components','Local synthesis','Context or illustration only','Insufficient or unverifiable']
R={};final=[];maps={};missing=[];search=[];channels=[];changes=[];evidence=[];equiv=[];comp=[]
def relevance(n):
 if n in [22,38]:return 'SAPS thought form item. W p.193 supports the disorganization domain only. Require independent disorganization.'
 if n in [72,82,85,86,71,77,79,19]:return 'Behavioral disorganization in W pp.163,193 and D PDF 209. Isolated motor abnormalities are outside this dimension.'
 if n in [70,73,76,78,80,81,87,88]:return 'D PDF 225–226 describes attenuated positive presentations. Analogous unusual experiences require case context.'
 if n in [74,75,83,89]:return 'GL10 positive symptom assessment and PANSS operational comparators. A signal alone does not establish psychosis.'
 if n==84:return 'W glossary and P P2 support thought-form relevance. DIGS U.11 uses a different assessment placement.'
 if n in [3,4,5,18,20,21,29,30,31,32,43]:return 'W p.193 includes thought disorganization. Apply only to a documented disruption of thought form or its speech manifestation.'
 if n in [8,24,44,46,47]:return 'W 6A20(d) and p.193 recognize disturbances of agency or thought privacy. Distinguish belief from experience.'
 if n in [1,6,7,27,28,35,36,41,42,45,48,49,50,51,52,53]:return 'W p.193 includes hallucinations. D PDF 209 supplies the perceptual criterion. Modality or content restricts the presentation.'
 if n<=53:return 'W p.193 includes delusions. D PDF 208–209 supplies the conviction boundary. Themes alone cannot establish delusion.'
 if n in [54,68,102,103,114,121]:return 'E Box 1 separates amount and elaboration in alogia. GL10 recommendation 6 and P N6 differ in scope.'
 if n in [55,56,62,117]:return 'E Box 1 distinguishes pleasure phases. D PDF 210 separates participation and enjoyment.'
 if n in [58,90,93,94,106,107,108,118,120,122]:return 'W p.194 and E Box 1 link social engagement and drive. Establish motivation separately from contact.'
 if n in [60,61,64,66,91,97,99,100,104,109,111,112,123,125]:return 'D PDF 210 and E Box 1 link outward emotional signaling to the negative dimension. Check motor confounding.'
 if n in [98,113]:return 'E core-item recommendation includes PANSS N2 and N3 on factor evidence. Interpersonal context remains necessary.'
 if n in [57,67,92,101,105,110,115,119,124]:return 'E Box 1 and W p.194 anchor motivational relevance. Behavioral correlates are nonspecific. Assess mood, medication and environment.'
 return 'GL10 diagnosis and E Boxes 1–3 support the motivational dimension. Distinguish drive from self-initiated action.'
for n,(tag,definition,feat,limit) in enumerate(rows,1):
 x=c[n-1];nid=idn(n);sym=tag[0];keep=sym in '+!i'
 target=[nid] if keep else [idn(int(z)) for z in tag[1:].split(':')[0].split(',')] if sym in '@m=' else []
 maps[nid]=target
 ev=[y for y in b[10] if nid in y['Concept IDs']]
 direct=[y for y in ev if y['v0.7.2 use']=='Direct' and y['Origin']!='Supplementary reference']
 old=x['Definition status']
 status=('D'+tag[-1] if n in ext else 'D3' if 'supplementary' in old else 'D1' if any(y['Evidence type'].startswith('Explicit') for y in direct) else 'D2')
 if n==3:status='D6'
 if n==60:status='D3'
 if n==68:status='D2'
 if n in [75,67,69]:status='D5'
 if n==58:status='D1'
 cat=x['Category'] if sym=='+' else ('C' if x['Category'] in 'AC' else 'D')
 dec=decision[sym]
 term=names.get(n,get(n)) if keep else '—'
 if n in names and sym in '+i':dec='REVISE_TERM'
 role=('Clinical domain' if n in [10,19,21,24,28,54,55,58,59,64] else 'Clinical manifestation') if sym=='+' else ('Conditional indicator' if sym=='!' else 'Clinical indicator') if keep else {'@':'Context or descriptor','m':'Evidence modality','=':'Measurement channel mapped to finding','?':'Unresolved description','x':'Out-of-scope description'}[sym]
 rel=relevance(n)
 reason=ch[n][-1] if n in ch else ext[n][-1] if n in ext else x['Normalization rationale']
 if sym=='@':reason+=' Preserve as a qualifier of '+join(target)+' only when the host is independently supported.'
 if sym=='?':reason+=' Independent interpretation is unresolved.'
 if sym=='!':reason+=' Require '+feat[0].lower()+feat[1:]+'.'
 if n in [2,39,53]:reason=feat+' can be recorded without a separate clinical mechanism. Preserve the descriptor on '+join(target)+'.'
 if n in [22,38,57]:reason=rel+' '+limit
 if n==3:reason='The alternatives share possible effects but differ in form. The record cannot identify separate manifestations.'
 if n==75:reason='Use the observed behavior branch of PANSS P3. The verbal report is a separate evidence route.'
 if n==124:reason+=' Restrict this finding to H-094. H-050 and H-101 remain contextual.'
 if n==60:reason='Use WHO severity for this label and N064 for generic reduction. EPA uses a wider domain.'
 supp=join([y['Record or document'] for y in ev if y['Origin']=='Supplementary reference']+([ext[n][0]] if n in ext and ext[n][0] in 'JTKMF' else []))
 rule='D'+status[1]+' • '+statuses[int(status[1])-1]
 auth='Locally composed clinical definition' if status in ['D4','D5'] else 'Insufficient definition evidence' if status in ['D6','D7'] else 'Source-specific operational definition' if n in [60,61,66,72,82,90,91,97,98,101,103,108,110,111,113,123,89,63,65] else 'Harmonized definition based on multiple sources' if len(set(y['Record or document'].split('-')[0] for y in ev if y['v0.7.2 use']=='Direct'))>1 else 'Directly source-defined concept'
 r=rec(Original_Concept_ID=nid,Original_Term=get(n),Primary_Disposition=dec,Final_ID_or_host=join(target),Preferred_Clinical_Term=term,Reviewed_role=role,Original_category=x['Category'],Final_category=cat if keep else '—',Definition_Evidence_Status=status,Before=old,Decision_rationale=reason,Interpretation_or_preserved_detail=definition,Essential_evidence=feat,Clinical_membership=rel,Boundary_and_limitations=limit,Original_Entry_IDs=x['Original entry IDs'],Evidence_IDs=x['Evidence IDs'],Original_locations=x['Source locations'],Human_Reviewer_Decision=None)
 R[nid]=r
 if n in names:changes.append(rec(ID=nid,Previous=get(n),Revised=term,Basis=reason,Scope=limit,References=x['Evidence IDs']))
 if n in ext:
  code,loc,note=ext[n]
  assert old.startswith('Context')
  missing.append(rec(ID=nid,Candidate=get(n),Status=status,Interpretation=rule,Result=definition,Supporting_components=note,Reference=code,Location=loc,Original_records=x['Source terms by record'],Limitations=limit,Disposition=dec,Target=join(target)))
 if n in ch:
  dom,ref,anchor,why=ch[n]
  action={'!':'Convert to a supported abnormal clinical indicator','i':'Convert to a supported abnormal clinical indicator','=':'Consolidate with an existing clinical concept','m':'Represent as an evidence modality','@':'Represent as a contextual attribute'}[sym]
  channels.append(rec(ID=nid,Channel=get(n),Primary_recommendation=action,Target=join(target),Meaning=definition,Domain=dom,Original_items=x['Source terms by record'],Original_locations=x['Source locations'],Scoring_basis_and_abnormal_anchors=anchor,Instrument_and_support=ref,Rationale=why,Boundary=limit,Access_note='AS30 methods report 0–6 generally absent to severe. Item anchors unverified. No cross-scale threshold transfer.' if 'AS30' in x['Source terms by record'] else 'CAINS final manual uses different numbering from development table.' if 'AS40' in x['Source terms by record'] else 'DIGS adaptation, not a separately verified standalone edition.',Evidence_IDs=x['Evidence IDs']))
 if keep:
  final.append(rec(Final_Concept_ID=nid,Preferred_Clinical_Term=term,Accepted_Synonyms=aliases.get(n,'—'),Clinical_Category=catnames[cat],Clinical_Concept_Type=role,Harmonized_Clinical_Definition=definition,Defining_Characteristics=feat,Inclusion_Criteria='Document '+feat[:1].lower()+feat[1:]+'.'+(' Apply only in the clinical setting specified in the relevance and exclusion fields.' if sym=='!' else ''),Exclusion_Criteria=limit,Semantic_Boundary_Notes=x['Semantic boundary'] if n not in [3,57,60,67,69,72,75,82,90,104,109,121,123,124] else reason,Positive_or_Negative_Symptom_Relevance=rel,Definition_Evidence_Status=status,Definition_Authorship=auth,Original_Source_References=join(re.findall(r'(?m)^([A-Z0-9]+-\d+)',x['Source terms by record'])),Supplementary_References=supp,Source_Locations=x['Source locations']+('\n'+ext[n][0]+' '+ext[n][1] if n in ext else ''),Original_Concept_IDs=nid,Original_Entry_IDs=x['Original entry IDs'],Evidence_Limitations=limit+(' Local construction from component evidence.' if status in ['D4','D5'] else '')+(' BNSS item anchors unavailable.' if n==121 else ''),Final_Eligibility_Decision=dec,Human_Reviewer_Decision=None,Evidence_IDs=x['Evidence IDs'],Category_code=cat))
# Evidence ledger. Only direct rows contribute to pre-review provenance.
for y in b[10]:
 k=y['Record or document'].split('-')[0]
 evidence.append(rec(Evidence_ID=y['Evidence ID'],Concept_IDs=y['Concept IDs'],Document=k,Location=y['Citation'],Source_text=list(y.values())[8],Review_paraphrase=None,Use=y['Permitted interpretation'],Evidence_type=y['Evidence type'],Origin=y['Origin'],Entry_ID=y['Entry ID'],Original_record=y['Record or document'],Earlier_status=y['Earlier status'],Prior_use=y['v0.7.2 use']))
for n,(k,loc,note) in ext.items():
 nid=idn(n)
 evidence.append(rec(Evidence_ID='V'+nid[1:],Concept_IDs=nid,Document=k,Location=loc,Source_text=None,Review_paraphrase=note,Use='v0.7.4 appraisal',Evidence_type=R[nid]['Definition Evidence Status'],Origin='Additional literature' if k in 'JTKMF' else 'Project source reappraisal',Entry_ID=c[n-1]['Original entry IDs'],Original_record=k,Earlier_status='Context only',Prior_use='—'))
 R[nid]['Evidence IDs']+=', V'+nid[1:]
for e in evidence:
 s=sources[e['Document']]
 ids=re.findall('N[0-9]{3}',e['Concept IDs'])
 e.update(rec(Title=s['Title'],Author_or_body=s['Author or body'],Year=s['Year'],Reference=s['Reference'],Terminology=next((x['Verified term'] for x in b[13] if x['Record ID']==e['Original record']),join(get(int(z[1:])) for z in ids)),Current_status_by_candidate=join(z+' '+R[z]['Definition Evidence Status'] for z in ids),Application_limits='\n'.join(z+' '+R[z]['Boundary and limitations'] for z in ids) or 'Prior deferral only.'))
for x in b[6]:
 rel,action,note=sem[int(x['Entry ID'][1:])]
 equiv.append(rec(Concept_IDs=x['Concept ID'],Term_1=x['Prior term'],Term_2=x['Preferred term'],Earlier_decision=x['Decision'],Original_scope=x['Equivalence type'],Relationship=rel,Reassessment=action,Clinical_reason=note,Entry=x['Entry ID'],Original_evidence=x['Incoming citations'],Comparison=x['Comparison citations'],Previous_reason=x['Boundary and reason']))
for ids,t,u,rel,note in read('pairs'):
 equiv.append(dict(zip(equiv[0],[ids,t,u,'Additional comparison','No unrestricted equivalence assumed',rel,'Preserve distinction',note,'—',join(R[z]['Evidence IDs'] for z in re.findall('N[0-9]{3}',ids)),'See cited items','—'])))
for n,typ,why in [(3,'Alternatives with common consequences','Do not split an indeterminate record into two asserted disturbances.'),(24,'Recognized unified construct','W 6A20(d) defines an agency and thought privacy domain. Specific experiences remain independently retrievable.'),(67,'Related descriptions with shared behavioral core','Keep only low self-initiation as an indicator. The word passivity alone is ambiguous.'),(70,'One perceptual alteration with attributes','Preserve color or sound and whether intensity or quality changed. No evidence requires four independent findings.'),(77,'Illustrative description','Neither social judgment specifies a positive phenomenon.'),(86,'Two possible descriptions','Timing and congruity can vary independently. Defer the unresolved combination.'),(82,'Shared behavior with context','Record whether the acts were social or sexual. Require disorganization in either case.'),(103,'Unified instrument construct','PANSS N6 operationalizes a reduction of conversational flow and productivity.'),(108,'Unified instrument construct','N4 includes alternative contributors to withdrawal. Preserve each contributor separately if stated.'),(115,'Multiple measurement facets','Separate interest, pleasure and participation in the recreation context.'),(119,'Multiple measurement facets','Interest and activity may diverge. Preserve the sexual setting and observed facet.')]:
 z=R[idn(n)];comp.append(rec(ID=idn(n),Expression=get(n),Interpretation=typ,Decision=z['Primary Disposition'],Justification=why,Location=z['Original locations'],Evidence=z['Evidence IDs']))
# Search project texts using exact terms and alternatives. Matches are retrieval aids.
files={k:open(p).read().splitlines() for k,p in {'D':'v/dsmall','C':'v/C.txt','P':'v/P.txt',**{i:'t/'+i+'.txt' for i in ['W','H','E','GL10','CON10','AS11','AS12','AS30','AS40','AS61']}}.items()}
alts='give commands|command hallucinations|bodily change|exalted birth|special mission|disorganized thinking|explanatory delusions|irrelevant speech|nonbizarre|without verbal form|audible thoughts|threaten the patient|hearing voices|lack of initiative|lack of motivation|unduly vivid|silliness|vague|irresponsible|magical thinking|mumbling|perplexity|unseen person|agitation|emotional responses|odd beliefs|perceptual experiences|social withdrawal|internal experience|goal-directed|internal experience|spontaneity|loss of interest|pleasurable activity|elaboration|solitary|idleness'.split('|')
assert len(alts)==len(ext)==37
for n,alt in zip(sorted(ext),alts):
 nid=idn(n);q,lead=queries[nid];hits=[]
 for k,lines in files.items():
  nums=[line.split()[0] for line in lines if alt in line.lower() or get(n).lower() in line.lower()]
  if nums:hits.append(k+' '+', '.join(nums[:5]))
 search.append(rec(ID=nid,Search_term=get(n),Alternative_or_component=alt,Original_documents=c[n-1]['Source locations'],Project_text_hits_first_five_per_file='\n'.join(hits),English_web_query=q,Discovery_only_unverified_lead=lead,Selected_passage=ext[n][0]+' '+ext[n][1],Appraisal=ext[n][-1],Status=R[nid]['Definition Evidence Status'],Remaining_issue=R[nid]['Boundary and limitations'],Search_date='2026-12-14'))
trace=[]
for x in b[13]:
 ids=re.findall('N[0-9]{3}',x['Record-specific targets'])
 z=next(y for y in b[1] if y['Entry ID']==x['Entry ID'])
 trace.append(add(rec(Record=x['Record ID'],Entry=x['Entry ID'],Candidates=join(ids),Current_dispositions=join(k+' '+R[k]['Primary Disposition'] for k in ids),Final_or_associated_IDs=join(t for k in ids for t in maps[k]) if x['Entry ID']!='C198' else '—',Restriction='Context only. Idleness detached from N124.' if x['Entry ID']=='C198' else 'Keep record-specific scope. Attribute hosts are not automatic assertions.' if ids else 'Earlier semantic deferral or unmapped record.',Previous_normalization_reason=z['Clinical and semantic rationale']),**x))
eligible={x['Final Concept ID'] for x in final}
assert all(set(t)<=eligible for t in maps.values())
for x in final:
 k=x['Final Concept ID'];n=int(k[1:])
 inc=[j for j,v in maps.items() if k in v and R[j]['Primary Disposition']=='MERGE']
 ids=[k]+inc
 for col in ['Original Entry IDs','Evidence IDs']:x[col]=join(y for j in ids for y in R[j][col].split(', '))
 x['Original Concept IDs']=join(ids)
 if inc:
  x['Source Locations']+='\n'+'\n'.join(R[j]['Original locations'] for j in inc)
  x['Original Source References']=join([x['Original Source References']]+[t['Record'] for t in trace if t['Candidates'] in inc])
  x['Supplementary References']=join([i for i in [x['Supplementary References'],'C'] if i!='—'])
  x['Evidence Limitations']+=' Mapped measurement channels require an explicit abnormal direction. BNSS anchors unverified.'
  x['Definition Authorship']='Harmonized definition based on multiple sources'
 if n in ext and ext[n][0] not in re.findall('([A-Z0-9]+)-[0-9]+',x['Original Source References']):x['Supplementary References']=join(t for t in x['Supplementary References'].split(', ')+[ext[n][0]] if t!='—')
 if n==124:
  x['Original Entry IDs']='C371'
  x['Original Source References']='H-094'
  x['Source Locations']='H-094 • ICD-10 CDDG PDF 107 F20.5. H-050 and H-101 are comparisons only.'
  x['Semantic Boundary Notes']='Idleness is context only. Require a decline in overall activity.'
 if n==60:x['Supplementary References']='W (grade), P (comparison)'
 if n==68:x['Semantic Boundary Notes']='Use DIGS U.9 for quantity. WHO includes unprompted elaboration and EPA Box 2 mentions information, while Box 3 excludes content poverty.'
 if n==75:x['Supplementary References']='P, item P3, behavior branch'
 if n in [6,45,34,78,81]:x['Definition Authorship']='Directly source-defined concept'
 if n==121:x['Evidence IDs']=R[k]['Evidence IDs']
 if n==69:x['Semantic Boundary Notes']='Drive may fall while externally structured performance continues.'
 if n in ch:x['Source Locations']+='\n'+ch[n][1]
 x['Evidence index']='Definition Evidence filtered by '+join(ids)+'. Membership sources are named separately.'
# Nonexclusive qualifiers kept out of identity mappings
attrs=[]
for k,r in R.items():
 if r['Primary Disposition'] in ['ATTRIBUTE','ASSESSMENT_METADATA']:
  attrs.append(rec(ID=k,Original=r['Original Term'],Disposition=r['Primary Disposition'],Host=r['Final ID or host'],Field=r['Essential evidence'],Preserved_meaning=r['Interpretation or preserved detail'],Application=r['Decision rationale'],Restriction=r['Boundary and limitations'],Sources=r['Original locations']))
for x in channels:
 x['Target term']=join(t['Preferred Clinical Term'] for t in final if t['Final Concept ID'] in x['Target'])
 x['Evidence IDs']=R[x['ID']]['Evidence IDs']
for x in missing:x['Evidence IDs']=R[x['ID']]['Evidence IDs']
def subset(cats):return [x for x in final if x['Category code'] in cats]
deferred=[x for x in R.values() if x['Primary Disposition'] in ('DEFER','EXCLUDE')]
cond=[x for x in final if x['Final Eligibility Decision']=='CONDITIONAL_INDICATOR']
hist=Counter(x['Primary Disposition'] for x in R.values())
stats=[]
def stat(section,measure,num,den,note=''):
 stats.append(rec(Section=section,Measure=measure,Count=num,Base=den,Share=round(num/den,5),Interpretation=note))
N=len(final)
stat('Inventory','Distinct eligible concepts',N,126,'Evidence-informed computational review. Independent clinical adjudication required.')
for k,t in catnames.items():stat('Inventory',t,len(subset(k)),N)
stat('Inventory','Conditional indicators',len(cond),len(subset('CD')),'Subset of indicators. Do not add to the total.')
stat('Inventory','Attributes and metadata',len(attrs),126,'Hosts do not generate concepts.')
for k in decision.values():stat('Disposition',k,hist[k],126,'Mutually exclusive candidate disposition.')
stat('Channels','Reviewed',19,19,'Five are also in the missing-definition review.')
for key,count in Counter(x['Primary recommendation'] for x in channels).items():stat('Channels',key,count,19)
stat('Channels','Converted and retained as independent indicators',4,19,'N072, N082, N090 and N121. All four retain stable identifiers.')
stat('Channels','Abnormal directions including consolidations',8,19,'Four additional directions are represented by existing findings.')
stat('Channels','Excluded or deferred',0,19)
stat('Coverage','Overlap of targeted reviews',len(set(ch)&set(ext)),126,'N093–N096 and N121')
stat('Coverage','Distinct candidates in targeted reviews',len(set(ch)|set(ext)),126,'All other candidates also received clinical review.')
stat('Missing definitions','Reviewed',37,37)
for group,label in [('12','Recovered in original documents'),('3','Retrieved from other sources'),('4','Multiple supported components'),('5','Locally synthesized'),('67','No sufficient independent definition verified')]:
 stat('Missing definitions',label,sum(x['Status'][1] in group for x in missing),37)
for label,num,base in [('Synonyms confirmed',sum(x['Reassessment']=='Confirmed' for x in equiv[:15]),10),('Synonyms revised',sum(x['Reassessment']=='Revised' for x in equiv[:15]),10),('Previous merges reversed',0,5),('Merge scope narrowed',1,5),('Additional consolidations',hist['MERGE'],126),('Compounds split',0,126),('Clinical names corrected',len(changes),126)]:
 stat('Semantic review',label,num,base)
for label,num in Counter(x['Definition status'] for x in c).items():stat('Before',label,num,126)
for ix,label in enumerate(statuses,1):
 code='D'+str(ix)
 for section,rs in [('Reviewed candidates',list(R.values())),('Final definitions',final)]:
  stat(section,code+' • '+label,sum(t['Definition Evidence Status']==code for t in rs),len(rs))
stat('Reconciliation','Stable IDs retained',N,126,'126 − 19 attributes − 4 modalities − 4 consolidations − 6 deferrals − 1 exclusion = 92. No new IDs or splits.')
stat('Reconciliation','New IDs',0,126,'N115 and N118 each map to two potential hosts. Both links preserve context only.')
assert (N,len(ch),len(missing),len(R),len(trace),len(evidence))==(92,19,37,126,341,685)
assert all(x['Definition Evidence Status'] not in ('D6','D7') for x in final)
print(Counter(x['Definition Evidence Status'] for x in final),Counter(x['Definition Evidence Status'] for x in R.values()))
# Explicit positive evidence for clinical narrative retrieval
examples="""Hearing distinct noises or voices when no source is present
Delayed return to the question after excessive detail
Successive words chosen by rhyme despite loss of meaning
A report that a voice ordered the person to do something
A fixed account that an outside force directs bodily acts
A real event immediately interpreted as a certain private message
Persistence of a specific conviction despite credible contrary evidence
Unshakable responsibility for an event the person could not have caused
Unfounded certainty of a partner's infidelity
Certainty that another person directly knows silent thoughts
Certainty that an unrelated broadcast is directed personally at the listener
A transcript showing successive ideas drifting apart without a connecting explanation
Actions that repeatedly fail to form a coherent sequence toward an apparent goal
A speech sample with clear loss of connections between utterances
A clinical account attributing disrupted associations to the organization of thought
Discourse repeatedly redirected by incidental sounds or sights
Persistent conviction that another person secretly loves the speaker
A first-person account of involuntary external control or exposure of mental events
A fixed claim of extraordinary power without supporting grounds
An unexplained taste perceived when nothing is being tasted
A specific involuntary sensory experience occurring without an adequate stimulus
A stated conclusion incompatible with the speaker's premises
A sample of speech whose meaning cannot be reconstructed from the word sequence
Discourse that repeatedly bears no relation to the topic being discussed
Repeated use of newly formed words with private meanings
Conviction that part of the world or the self has ceased to exist
Hearing distinct noises without spoken words or a corresponding source
Perceiving an odor that has no corresponding source
Fixed conviction of a targeted plot despite evidence to the contrary
An unusually rapid stream of speech that persists through attempts to intervene
Fixed conviction of a bodily disorder despite compelling disconfirming evidence
An apparent internal bodily movement experienced without an adequate stimulus
The sensation of being touched when no contact is occurring
Replies that drift away from the requested information without answering
Thoughts experienced as leaving the mind and reaching others
Hearing a thought repeated back immediately after it occurs
A report that an outside agent placed someone else's thoughts in the mind
A report that an outside agent took an ongoing thought away
Clearly perceived speech in the absence of a speaker
Seeing a figure where no corresponding person is present
Voices narrating the person's ongoing activity
Two voices responding to one another without corresponding speakers
Consistently sparse replies or little spontaneous development of answers
Reported loss of enjoyment despite access to previously rewarding activities
Little expected enjoyment when imagining an upcoming rewarding event
Indifference toward previously important events
Low desire to initiate or maintain ties despite opportunities for contact
Weak drive accompanied by difficulty beginning or sustaining a personally meaningful task
A severe reduction of facial and vocal range with occasional clear reactions
A marked narrowing of expressive range with appreciable changes still present
Little enjoyment reported during a normally rewarding activity
Little curiosity about surrounding events or ideas across settings
Consistently diminished emotional signaling during emotionally varied conversation
Few self-generated goals linked to diminished drive
Almost no visible or audible emotional change across varied emotional material
Repeated reliance on prompts to start ordinary actions despite opportunity
Persistently brief replies even to open questions
A report of diminished urge to pursue activities despite available opportunities
Familiar sounds perceived as abnormally intense while their source is present
A documented incongruous change in dress during disorganized behavior
Repeated assertions of exceptional ability far beyond demonstrated capacity
Repeated orientation and replies toward an apparently absent speaker
Wondering whether unrelated public messages contain a private reference
A belief that thinking about an unrelated event can directly bring it about
A compelling sense of another person nearby without seeing or hearing anyone
Specific markedly incongruous acts in interpersonal encounters during disorganization
Unwarranted interpretation of neutral interactions as possible threats
Abrupt silence followed by a report that the ongoing thought disappeared
Unpredictable bursts of agitation interrupting otherwise purposeful activity
An unusual personal belief that the person still questions
A concrete sensory anomaly with uncertainty about its reality
A documented fantastic idea with the person's degree of conviction recorded
Difficulty feeling close even with sustained opportunities for trusted relationships
Minimal facial reaction to a normally engaging interpersonal cue
Abandoned goals and behavior lacking direction in a low-drive state
Few spontaneous shifts or movements during a sufficiently long interaction
Diminished emotional involvement in several personally relevant events
Repeated abandonment of accessible work or school tasks with reduced drive
Conversation repeatedly stalls unless the interviewer supplies further prompts
Limited change in pitch across emotionally varied speech
A documented decline in interest in formerly valued pursuits
Progressive disengagement accompanied by little interest or initiative in making contact
Few gestures used to emphasize speech across an extended exchange
Long periods of sedentary low-effort behavior in the presence of reduced initiative
Brief or infrequent reciprocal gaze during conversation relative to usual norms
Several expressive channels convey little interpersonal information
Persistently distant engagement with reduced reciprocity across the interview
Fewer previously enjoyed activities despite continued access
Reduced frequency of contact compared with the person's prior routine
Repeated answers limited to what was explicitly asked despite opportunity to expand
Minimal changes in facial movement as the emotional topic changes
A decline in overall activity despite comparable opportunity and physical capacity""".splitlines()
assert len(examples)==N,len(examples)
for x,example in zip(final,examples):
 k=x['Final Concept ID'];r=R[k]
 x['Inclusion Criteria']=example+'.'+(' Require '+r['Essential evidence'][:1].lower()+r['Essential evidence'][1:]+'.' if x in cond else '')
 x['Source Locations']+='\n'+join(y['Citation'] for y in b[10] if k in y['Concept IDs'] and y['Origin']!='Cited record' and y['v0.7.2 use']=='Direct')
 x['Source Locations']=x['Source Locations'].removesuffix('\n—')
 if k=='N057':x['Source Locations']+='\nH PDF 101 F20(h) marked apathy'
 if k=='N074':x['Positive or Negative Symptom Relevance']='PANSS P5 spans inflated appraisal through delusion. Require corroborating positive content in the schizophrenia assessment.'
 if k=='N121':x['Supplementary References']='E Box 1, P N6 comparison only'
 if k=='N075':x['Definition Authorship']='Locally composed clinical definition'
 if k=='N084':x['Semantic Boundary Notes']='WHO describes sudden thought loss. DIGS U.11 seeks subjective interruption. EPA notes disorganization loading despite SANS placement.'
 if k=='N067':x['Semantic Boundary Notes']='Use only for impaired behavioral initiation. Alien influence belongs to N024.'
 if k=='N006':x['Semantic Boundary Notes']='Use N028 with a directive qualifier if the source does not specify hearing.'
for e in evidence:
 if e['Original record'] in ['H-050','H-101']:e['Application limits']='Idleness retained for provenance only. It cannot by itself establish N124.'
 if e['Original record']=='W-040':e['Application limits']='Prior attribute without a specified host.'
for t in trace:
 if t['Record']=='W-040':t['Restriction']='Earlier attribute with no specified host.'
 if t['Record']=='GL10-010':t['Restriction']='C366 remains separately deferred.'
# Separate carry-forward groups, with no reassessment
# Document applicability separately from diagnostic status.
for k,r in R.items():
 n=int(k[1:])
 if n in [104,109,123]:r['Decision rationale']={104:'DIGS U.7 and CAINS item 11 describe degrees of tonal reduction. The revised label includes partial loss.',109:'DIGS U.3 and CAINS item 12 identify fewer communicative movements. The revised name specifies direction.',123:'DIGS U.1 and CAINS item 10 include partial reduction in facial animation. The revised name avoids implying immobility.'}[n]
 if n==74:r['Clinical membership']=next(x['Positive or Negative Symptom Relevance'] for x in final if x['Final Concept ID']==k)
 if n in [13,14,15,16,23,26,33,37,40]:
  r['Decision rationale']+=' Retain the recurring belief pattern characterized by its own clinical description. Apply the conviction boundary independently.'
 if n==6:r['Decision rationale']+=' The hearing requirement and action-directed experience are both clinically specified. Preserve generic directives as a qualifier.'
 if n==7:r['Decision rationale']+=' Use N006 only if the modality is documented as auditory.'
 if n==77:r['Decision rationale']='The historical characterization is too dependent on social judgment to identify clinical disorganization. Preserve the record outside the candidate set.'
 if n==3:r['Before']='Direct • cited or same document'
 if n==57:r['Clinical membership']+=' H PDF 101 F20(h) specifically includes marked apathy.'
 if n in [93,94,95,96]:r['Decision rationale']+=' The BNSS distinguishes how evidence is collected. No independent abnormality is specified by this neutral heading.'
 r['Prior normalization rationale']=c[n-1]['Normalization rationale']
 r['Original terms by record']=c[n-1]['Source terms by record']
 r['Evidence limitation']=('BNSS item-specific anchors unavailable. ' if n in [93,94,95,96,99,100,114,121,125] else '')+('No verified independent definition for this precise meaning.' if r['Definition Evidence Status']=='D6' else 'Local synthesis. '+r['Boundary and limitations'] if r['Definition Evidence Status'] in ['D4','D5'] else r['Boundary and limitations'])
for x in changes:x['Basis']=R[x['ID']]['Decision rationale']
for x in final:
 k=x['Final Concept ID']
 if k in ['N104','N109','N123']:x['Semantic Boundary Notes']=R[k]['Decision rationale']
 if k in ['N070','N085','N087','N088','N105','N117','N124']:x['Semantic Boundary Notes']=ext[int(k[1:])][-1]
 if k=='N069':x['Supplementary References']='W p.194, E Box 1, D PDF 225'
 if k=='N057':x['Positive or Negative Symptom Relevance']=R[k]['Clinical membership']
 if k=='N121':x['Source Locations']=x['Source Locations'].replace('AS30 Table 1 item 13, E Box 1, P N6','AS30 Table 1 item 13, E Box 1, P N6 comparison')
 x['Evidence Limitations']=R[k]['Evidence limitation'] if k not in ['N068','N104','N109','N123'] else x['Evidence Limitations']
for x in search:
 x.pop('Discovery only unverified lead')
 x['Search scope']='English web discovery and local full-text comparison. Only verified passages support decisions.'
for x in evidence:
 if x['Evidence ID'].startswith('V'):
  x['Terminology']={'J':'Command hallucinations','K':'nonbizarre','T':'thought echo','M':'magical thinking','F':'felt presence experience'}.get(x['Document'],x['Terminology'])
 if x['Original record'] in sources and x['Evidence ID'].startswith('E'):x['Terminology']='See verbatim passage. Candidate labels: '+x['Terminology']
for x in equiv:
 if x['Entry'] in ['C144','C155','C302']:x['Relationship']='Unresolved operational equivalence'
for k in ['SPLIT','REVISE_TERM']:
 if k not in decision.values():stat('Disposition',k,0,126,'No candidate received this disposition.')
for x in stats:
 if x['Measure']=='REVISE_TERM':x['Interpretation']='Four primary renamings. Seven other name changes accompany conditional decisions.'
 if x['Measure']=='Definitions recovered':x['Interpretation']='Operational description only.'
for x in channels:
 x['Resulting role']=R[x['ID']]['Reviewed role']
 x['Literature support']=R[x['ID']]['Clinical membership']
 if x['ID'] in ['N072','N082']:x['Literature support']='W p.193 and D PDF 209 recognize disorganized behavior. SAPS supplies examples requiring interpretation.'

for name,rs in [('Prior deferrals',b[18]),('Organizational references',b[19]),('Prior semantic deferral',b[12][:1])]:
 for x in rs:x['Carry-forward group']=name
def fields(rs,ks):return [pick(x,*ks.split('|')) for x in rs]
focus='Final Concept ID|Preferred Clinical Term|Clinical Category|Clinical Concept Type|Harmonized Clinical Definition|Inclusion Criteria|Exclusion Criteria|Definition Evidence Status|Final Eligibility Decision|Evidence IDs'
hd='Final Concept ID|Preferred Clinical Term|Harmonized Clinical Definition|Defining Characteristics|Inclusion Criteria|Exclusion Criteria|Semantic Boundary Notes|Definition Evidence Status|Definition Authorship|Original Source References|Supplementary References|Source Locations|Evidence IDs'
review=list(R.values())
for x in review:
 if x['Primary Disposition']=='DEFER':x['Decision rationale']+=' '+x['Boundary and limitations']
for e in evidence:
 if e['Evidence ID'].startswith('V'):
  e['Terminology']=c[int(e['Evidence ID'][1:])-1]['Source terms by record']
for e in equiv:
 if e['Entry'] in ['C144','C155','C302']:e['Relationship']='Shared measurement target, score equivalence unresolved'
 if e['Entry']=='C199':e['Relationship']='Lexical variant'
for s in stats:
 if s['Measure']=='Merge scope narrowed':s['Interpretation']='C137 retained in the agency domain under a narrower reading. No independent concept restored.'
sheets={'Summary':stats,'All 126 Concept Reviews':review,'Final Clinical Inventory':final,'Positive Clinical Phenomena':fields(subset('A'),focus),'Negative Clinical Phenomena':fields(subset('B'),focus),'Clinical Indicators':fields(subset('CD'),focus),'Assessment Channel Review':channels,'Missing Definition Review':missing,'Definition Evidence':evidence,'Harmonized Definitions':fields(final,hd),'Semantic Equivalence Review':equiv,'Compound Concept Review':comp,'Naming Corrections':changes,'Attributes and Metadata':attrs,'Conditional Indicators':fields(cond,focus),'Deferred and Excluded':deferred,'Literature Search Log':search,'Source References':refs,'Concept Traceability':trace,'Prior deferrals':b[18],'Organizational references':b[19],'Prior semantic deferral':b[12][:1]}
for i,rs in enumerate(sheets.values()):
 assert all(list(x)==list(rs[0]) for x in rs),i
machine=dict(sheets)
machine.update({'Prior normalization decisions':b[1],'Prior inventory':b[2],'Prior evidence ledger':b[10],'Prior mapping':b[16],'Input checksums':[rec(Workbook=f,SHA256=h) for f,h in checks]})
os.makedirs('../csv',exist_ok=True)
json.dump(machine,open('../Schizophrenia_v074.json','w'),ensure_ascii=False,indent=2)
with zipfile.ZipFile('../Schizophrenia_v074_CSV.zip','w',zipfile.ZIP_DEFLATED) as zipf:
 for name,rs in machine.items():
  fn='../csv/'+name+'.csv'
  with open(fn,'w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
  zipf.write(fn,os.path.basename(fn))
book={}
for ix,(name,rs) in enumerate(sheets.items()):
 arr=[list(rs[0])]+[list(x.values()) for x in rs]
 widths=[min(63,max(15,min(len(str(h))+4,27),int(sorted(len(str(x[h] or '')) for x in rs)[int(len(rs)*.90)]*.72))) for h in rs[0]]
 if ix==0:widths=[25,47,13,13,14,56]
 if ix==1:widths[:4]=[18,33,29,20]
 if ix==2:widths[:5]=[16,34,31,27,24]
 if ix==18:widths[:5]=[16,14,22,29,25]
 book[name]=[('Schizophrenia   /   Clinical concept validation     •     0.7.4' if not ix else '%02d    %s     •     %d records'%(ix+1,name,len(rs))),widths,arr]
json.dump([book],open('data.json','w'))
