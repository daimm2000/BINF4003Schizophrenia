from pathlib import Path
import json,re,csv,zipfile,collections,statistics,sys
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path('/path/to/project/code');OUT=ROOT/'outputs/manuscript_draft_2026-12-13';TEX=OUT/'overleaf'
d=json.load(open(OUT/'manuscript_content.json'));h=json.load(open(ROOT/'outputs/hierarchy_definition_review_v04/Schizophrenia_Hierarchy_Definitions_v0.4.json'))
audit=json.load(open(ROOT/'outputs/hierarchy_definition_review_v04/definition_audit_data.json'));nodes=h['stage3']['nodes'];ns={n['concept_id']:n for n in nodes}
reports=json.load(open(ROOT/'outputs/case_report_selection_20/Schizophrenia_Case_Report_Candidates_20_2026-12-02.json'))['records']
old=json.load(open(ROOT/'outputs/llm_judge_pilot_v02/model_comparison/GPT_Sol_vs_Claude_Sonnet_neutral01.json'))['all_140_criterion_pairs']
refs=[
('Addington D, Abidi S, Garcia-Ortega I, et al. Canadian Guidelines for the Assessment and Diagnosis of Patients with Schizophrenia Spectrum and Other Psychotic Disorders. Can J Psychiatry. 2017;62:594-603. doi:10.1177/0706743717719899.', 'https://doi.org/10.1177/0706743717719899'),
('Galderisi S, Mucci A, Dollfus S, et al. EPA guidance on assessment of negative symptoms in schizophrenia. Eur Psychiatry. 2021;64:e23. doi:10.1192/j.eurpsy.2021.11.', 'https://doi.org/10.1192/j.eurpsy.2021.11'),
('World Health Organization. Clinical descriptions and diagnostic requirements for ICD-11 mental, behavioural and neurodevelopmental disorders. Geneva: World Health Organization; 2024.', 'https://www.who.int/publications/i/item/9789240077263'),
('Gargano MA, Matentzoglu N, Coleman B, et al. The Human Phenotype Ontology in 2024: phenotypes around the world. Nucleic Acids Res. 2024;52:D1333-D1346. doi:10.1093/nar/gkad1005.', 'https://doi.org/10.1093/nar/gkad1005'),
('Lewis-Smith D, Galer PD, Balagura G, et al. Modeling seizures in the Human Phenotype Ontology according to contemporary ILAE concepts makes big phenotypic data tractable. Epilepsia. 2021;62:1293-1305. doi:10.1111/epi.16908.', 'https://doi.org/10.1111/epi.16908'),
('Noy NF, McGuinness DL. Ontology Development 101: A Guide to Creating Your First Ontology. Stanford Knowledge Systems Laboratory Technical Report KSL-01-05; 2001.', 'https://protege.stanford.edu/publications/ontology_development/ontology101-noy-mcguinness.html'),
('Fang Y, Ryan P, Weng C. Knowledge-guided generative artificial intelligence for automated taxonomy learning from drug labels. J Am Med Inform Assoc. 2024;31:2065-2075. doi:10.1093/jamia/ocae105.', 'https://doi.org/10.1093/jamia/ocae105'),
('World Health Organization. The ICD-10 classification of mental and behavioural disorders: clinical descriptions and diagnostic guidelines. Geneva: World Health Organization; 1992.', 'https://www.who.int/docs/default-source/classification/other-classifications/9241544228_eng.pdf'),
('Molnar MJ, Jimoh IJ, Zeke H, et al. Early-Onset Schizophrenia With Predominantly Negative Symptoms: A Case Study of a Drug-Naive Female Patient Treated With Cariprazine. Front Pharmacol. 2020;11:477. doi:10.3389/fphar.2020.00477.', 'https://doi.org/10.3389/fphar.2020.00477')]
T=[]
T.append({'title':'Table 1. Clinical screening, candidate alignment and representation structure','headers':['Measure','Count'],'rows':[
['Source-concept occurrences / integrated entries','242 / 201'],['Screening: retained / outside scope / context / deferred','61 / 45 / 35 / 60'],['HPO alignments: direct / close','12 / 13'],['HPO candidate broader / narrower','16 / 1'],['Related / insufficient evidence / unresolved','13 / 5 / 1'],['Nodes: clinical / intermediate / clinical grouping','61 / 15 / 2'],['Retained is_a / has_indicator / member_of links','75 / 11 / 10'],['Rejected candidate links','9'],['Maximum levels including root / is_a edge depth','5 / 4']], 'note':'Alignment directions describe the HPO candidate relative to the clinical target. Counts describe candidate judgments. Intermediate and grouping nodes are not additional symptom matching targets.','widths':[4.8,1.7]})
T.append({'title':'Table 2. Descriptive full-mapping coverage across 20 published reports','headers':['Evidence scope','Eligible records','HPO-only full','Union full','Gain (pp)'],'rows':[
['Positive/negative-related','144','97 (67.4%)','123 (85.4%)','18.1'],['All reported/historical findings','280','181 (64.6%)','207 (73.9%)','9.3']], 'note':'Union uses the better existing HPO/local grade per record. It is descriptive complementarity, not an evaluated automatic selection policy, precision, recall or accuracy. Explicitly absent and uncertain records are excluded from these denominators. pp, percentage points.','widths':[2.1,.8,1.15,1.15,1.3]})
rows=[]
for c,name in [('A1','Source fidelity'),('A2','Boundary clarity'),('A3','Operational clarity')]:
 z=[x for x in old if x['criterion']==c]
 vals=[[r[m]['score'] for r in z if r[m]['score'] is not None] for m in ['gpt','claude']]
 rows.append(['Definitions',c+' '+name]+[f'{statistics.mean(a):.2f} ({len(a)})' for a in vals])
for group,ids in [('Retained links',{'B-001','B-002','B-003','B-005','B-006','B-007','B-008'}),('Challenge links',{'B-004','B-009','B-010'})]:
 for c,name in [('B1','Subsumption'),('B2','Relation type'),('B3','Placement')]:
  z=[r for r in old if r['criterion']==c and r['item_id'] in ids];vals=[[r[m]['score'] for r in z if r[m]['score'] is not None] for m in ['gpt','claude']]
  rows.append([group,c+' '+name]+[f'{statistics.mean(a):.2f} ({len(a)})' for a in vals])
T.append({'title':'Table 3. Definition and relation judgments: mean score (assessed n)','headers':['Sample','Criterion','GPT-6.2 Sol','Claude Sonnet 5.5'],'rows':rows,'note':'Scores range from 1 to 5. B1/B3 apply only to is_a links. Challenge links are rejected proposals, not retained hierarchy edges. Placement scores cannot establish the validity of a relation.','widths':[1.3,2.3,1.45,1.45]})
new=[]
for model,run in [('GPT','sol_medium_C_extension01'),('Claude','sonnet55_medium_C_extension01')]:
 x=json.load(open(ROOT/f'outputs/llm_judge_extension_v03/runs/{run}/extension_comparison.json'))
 for r in x['criterion_summary']:
  a,b=r['conditions']['hpo_only'],r['conditions']['hpo_plus_extension']
  new.append([model,r['criterion'],f"{a['mean']:.2f}",f"{b['mean']:.2f}",f"{r['mean_paired_delta']:+.2f}",f"{r['wins']}/{r['ties']}/{r['losses']}"])
T.append({'title':'Table 4. Revised paired case-annotation judgments','headers':['Judge','Criterion','HPO only','HPO + local','Paired delta','Higher/tie/lower'],'rows':new,'note':'n=10 per condition and criterion. Delta is extension minus baseline. C1, evidence support; C2, specificity; C3, context fidelity; C4, information preservation. Six pairs contain additions; four are identical submissions. All numeric-pair medians of the paired difference are zero.','widths':[.8,.7,1.1,1.2,1.1,1.6]})
statements=[('Acknowledgments','This work was prepared as a BINF G4003 course project. Additional acknowledgments require author confirmation.'),('Competing interests','Declaration to be completed by the author before submission.'),('Funding','Funding statement to be confirmed by the author before submission.'),('Author contributions','Author contribution statement to be confirmed before submission. LLM assistance is disclosed separately and does not confer authorship.'),('Data availability','The accompanying supplement lists the taxonomy, definitions, provenance and typed links. Case evidence derives from the publications listed in Appendix C. Evaluation inputs and outputs are maintained locally; a public archival location and redistribution permissions have not been established.'),('Ethics statement','This analysis reused published case narratives and did not recruit participants or access private clinical records. No institutional ethics determination is claimed.'),('Use of artificial intelligence','Conversational LLM assistance supported concept extraction, normalization, local definitions, candidate hierarchy construction, case mapping and manuscript drafting. GPT-6.2 Sol and Claude Sonnet 5.5 provided source-based rubric judgments through separate API calls, as described in Methods. AI outputs have not received independent clinical adjudication. The author must review the draft, verify its scientific claims and references, and take responsibility for the final text. No generative artwork was used.')]
# Store all human-facing content without reproducibility hashes.
json.dump({'tables':T,'references':refs,'statements':statements},open(OUT/'publication_components.json','w'),indent=2)
# Markdown manuscript.
md=['# '+d['title'],'','Michelle Dai','',f"Main text: {d['word_counts']['main_text']} words excluding headings, tables, abstract and references. Abstract: {d['word_counts']['abstract']} words.",'','## Abstract','']
for k,v in d['abstract'].items():md+=['**'+k+'.** '+v,'']
md+=['**Keywords:** Schizophrenia; Phenotype; Ontologies; Natural Language Processing; Large Language Models','']
insert_at={'Concept inventory, alignment and hierarchy':[0],'Coverage of the 20-report corpus':[1],'Definition and relationship judgments':[2],'Revised HPO-plus-extension comparison':[3]}
last=None
for s in d['sections']:
 if last!=s['section']:md+=['## '+s['section'],''];last=s['section']
 if s['subsection']:md+=['### '+s['subsection'],'']
 for p in s['paragraphs']:md+=[p,'']
 for ix in insert_at.get(s['subsection'],[]):
  t=T[ix];md+=['**'+t['title']+'**','','| '+' | '.join(t['headers'])+' |','|'+'|'.join(['---']*len(t['headers']))+'|']
  md+=['| '+' | '.join(r)+' |' for r in t['rows']];md+=['',t['note'],'']
for title,p in statements:md+=['## '+title,'',p,'']
md+=['## References','']
for i,(ref,url) in enumerate(refs,1):md+=[f'{i}. {ref} {url}','']
md+=['## Supplementary material','','Appendix A provides all 78 node definitions and the 96 retained typed links. Appendix B provides the full judging rubrics and sampled A/B items. Appendix C lists the 20 case reports and article-level descriptive coverage.','']
(OUT/'manuscript.md').write_text('\n'.join(md))
# DOCX helper routines.
def base_doc(title):
 doc=Document();s=doc.sections[0];s.page_width=Inches(8.5);s.page_height=Inches(11);s.top_margin=s.bottom_margin=s.left_margin=s.right_margin=Inches(1)
 for style in ['Normal','Title','Heading 1','Heading 2','Heading 3']:
  z=doc.styles[style];z.font.name='Times New Roman';z.font.color.rgb=RGBColor(0,0,0)
  rf=z.element.get_or_add_rPr().rFonts
  for attr in list(rf.attrib):
   if 'Theme' in attr:del rf.attrib[attr]
  for attr in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+attr),'Times New Roman')
 doc.styles['Normal'].font.size=Pt(12);doc.styles['Normal'].paragraph_format.line_spacing=2;doc.styles['Normal'].paragraph_format.space_after=Pt(0)
 for n,size in [('Title',18),('Heading 1',14),('Heading 2',12),('Heading 3',12)]:
  st=doc.styles[n];st.font.size=Pt(size);st.font.bold=True;st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
 for b in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):b.set(qn('w:val'),'nil')
 footer=s.footer.paragraphs[0];footer.alignment=1;fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
 doc.add_heading(title,0);return doc

def add_table(doc,t):
 p=doc.add_paragraph(t['title']);p.runs[0].bold=True;p.paragraph_format.keep_with_next=True;p.paragraph_format.line_spacing=1
 table=doc.add_table(rows=1,cols=len(t['headers']));table.autofit=False;table.style='Table Grid'
 for c,v,w in zip(table.rows[0].cells,t['headers'],t['widths']):c.text=v;c.width=Inches(w)
 repeat=OxmlElement('w:tblHeader');table.rows[0]._tr.get_or_add_trPr().append(repeat)
 for row in t['rows']:
  rr=table.add_row()
  for c,v,w in zip(rr.cells,row,t['widths']):c.text=str(v);c.width=Inches(w)
 for i,row in enumerate(table.rows):
  pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  for c in row.cells:
   for p in c.paragraphs:
    p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4)
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(10);r.bold=i==0
   if i==0:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7E6E6');c._tc.get_or_add_tcPr().append(shade)
 p=doc.add_paragraph(t['note']);p.paragraph_format.line_spacing=1
 for r in p.runs:r.font.size=Pt(10)
 return table

doc=base_doc(d['title']);doc.add_paragraph('Michelle Dai');doc.add_paragraph('BINF G4003 course project');doc.add_paragraph('Author affiliation, degree and corresponding-author contact details: to be completed before submission.');doc.add_paragraph(f"Main text: {d['word_counts']['main_text']} words (excluding headings, tables, abstract and references). Abstract: {d['word_counts']['abstract']} words.");doc.add_paragraph('Keywords: Schizophrenia; Phenotype; Ontologies; Natural Language Processing; Large Language Models');doc.add_page_break();doc.add_heading('ABSTRACT',1)
for k,v in d['abstract'].items():
 p=doc.add_paragraph();p.add_run(k+': ').bold=True;p.add_run(v)
doc.add_page_break()
last=None
for s in d['sections']:
 if last!=s['section']:doc.add_heading(s['section'].upper(),1);last=s['section']
 if s['subsection']:doc.add_heading(s['subsection'],2)
 for p in s['paragraphs']:doc.add_paragraph(p)
 for ix in insert_at.get(s['subsection'],[]):add_table(doc,T[ix])
for title,p in statements:doc.add_heading(title.upper(),1);doc.add_paragraph(p)
doc.add_heading('REFERENCES',1)
for i,(r,url) in enumerate(refs,1):doc.add_paragraph(f'{i}. {r} {url}')
doc.add_heading('SUPPLEMENTARY MATERIAL',1);doc.add_paragraph('Appendix A contains the complete node inventory, source-linked definitions and typed relations. Appendices B and C provide evaluation details and the case-report inventory.')
doc.save(OUT/'Schizophrenia_Taxonomy_Manuscript_Draft.docx')
# Supplementary appendix, compact but readable.
sup=base_doc('Supplementary Appendices');sup.styles['Normal'].font.size=Pt(10.5);sup.styles['Normal'].paragraph_format.line_spacing=1.1;sup.styles['Normal'].paragraph_format.space_after=Pt(4)
sup.add_paragraph(d['title']);sup.add_heading('Appendix A. Complete taxonomy',1);sup.add_paragraph('Candidate representation with 78 nodes and 96 retained typed links. Definitions are local paraphrases or operational formulations, not official HPO edits. Relationships and HPO alignments remain candidate judgments. Definition review did not independently revalidate every edge. Sources are identified below; printed page numbers apply where available.')
for key,src in audit['sources'].items():sup.add_paragraph(key+': '+src['title']+('. '+src['url'] if src.get('url') else '. Project scope statement.'))

def locator(src):
 return src['source_id']+': '+src.get('section','')+(f", p. {src['printed_page']}" if src.get('printed_page') else '')
parents=collections.defaultdict(list)
retained=[e for e in h['stage3']['edge_reviews'] if e['decision']=='Retain candidate']
for e in retained:
 if e['relation']=='is_a':parents[e['subject']].append(ns[e['object']]['label'])
appendix_md=['# Supplementary Appendices','','## Appendix A. Complete taxonomy','']
node_rows=[]
for n in nodes:
 r=n['definition_review_v04'];al=n.get('hpo_alignment')or{};sources='; '.join(locator(s) for s in r['sources'])
 hp=(al.get('id')or 'No selected ID')+' ('+str(al.get('relation')or 'not assessed')+')'
 sup.add_heading(n['label']+' ['+n['concept_id']+']',2)
 for text in [r['definition'],'Role: '+n['kind']+'. Definition provenance: '+r['definition_type']+'.','Sources: '+sources+'.','HPO alignment: '+hp+'. is_a parent(s): '+(', '.join(parents[n['concept_id']])or 'None')+'.']:
  sup.add_paragraph(text)
 if r.get('boundary_note'):sup.add_paragraph('Boundary note: '+r['boundary_note'])
 node_rows.append({'id':n['concept_id'],'label':n['label'],'kind':n['kind'],'definition':r['definition'],'definition_type':r['definition_type'],'sources':sources,'hpo_id':al.get('id')or'','hpo_relation':al.get('relation')or'not assessed','is_a_parents':'; '.join(parents[n['concept_id']]),'boundary_note':r.get('boundary_note','')})
 appendix_md+=['### '+n['label']+' ['+n['concept_id']+']','',r['definition'],'','- Role: '+n['kind'],'- Definition provenance: '+r['definition_type'],'- Sources: '+sources,'- HPO alignment: '+hp,'- is_a parent(s): '+(', '.join(parents[n['concept_id']])or 'None'),'- Boundary note: '+r.get('boundary_note',''),'']
# CSV tables are supplementary machine-readable deliverables, no spreadsheet styling needed.
with open(OUT/'taxonomy_nodes.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(node_rows[0]));w.writeheader();w.writerows(node_rows)
edge_rows=[{'subject_id':e['subject'],'subject_label':ns[e['subject']]['label'],'relation':e['relation'],'object_id':e['object'],'object_label':ns[e['object']]['label'],'basis':e['basis'],'rationale':e['rationale']} for e in retained]
with open(OUT/'taxonomy_relations.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(edge_rows[0]));w.writeheader();w.writerows(edge_rows)
for rel in ['is_a','has_indicator','member_of']:
 rr=[e for e in retained if e['relation']==rel];sup.add_heading('A. '+rel+' links ('+str(len(rr))+')',2)
 t={'title':rel+' relations','headers':['Subject','Object'],'rows':[[ns[e['subject']]['label'],ns[e['object']]['label']] for e in rr],'widths':[3.25,3.25],'note':'Direction is subject relation object. These are retained candidate relations, not expert-adjudicated assertions.'};add_table(sup,t)
 appendix_md+=['### '+rel+' links','',*['- '+ns[e['subject']]['label']+' `'+rel+'` '+ns[e['object']]['label'] for e in rr],'']
sup.add_heading('A. Rejected candidate links',2)
for e in h['stage3']['edge_reviews']:
 if e['decision']=='Reject':sup.add_paragraph(ns[e['subject']]['label']+' '+e['relation']+' '+ns[e['object']]['label']+'. Reason: '+e['rationale'])
sup.add_heading('Appendix B. Evaluation rubrics and samples',1)
sup.add_paragraph('One model request scores one target definition, relation or paragraph-level annotation bundle. Scores are criterion-specific. Nonassessable and nonapplicable statuses receive no numeric score. The comparison catalog is not a clinically adjudicated reference standard.')
rub=json.load(open(ROOT/'llm_judge_pilot/rubrics.json'))
for task in ['A','B','C']:
 for code,r in rub[task].items():
  sup.add_heading(code+'. '+r['name'],2)
  for score in ['5','4','3','2','1']:sup.add_paragraph(score+': '+r['anchors'][score])
sup.add_paragraph('B1/B3 are not applicable to has_indicator and member_of links. For empty C bundles, C1/C2/C3 are not applicable, while information preservation may remain assessable.')
ps=[json.loads(l) for l in open(ROOT/'outputs/llm_judge_pilot_v02/judge_inputs.jsonl')]
sup.add_heading('B. Definition sample and supplied neighbors',2)
for p in sorted([p for p in ps if p['task']=='A'],key=lambda p:p['item_id']):sup.add_paragraph(p['item_id']+': '+p['data']['node']['label']+'. Neighbors: '+', '.join(n['label'] for n in p['data'].get('neighbors',[]))+'.')
sup.add_heading('B. Relation sample',2)
for p in sorted([p for p in ps if p['task']=='B'],key=lambda p:p['item_id']):
 rec=next(r for r in old if r['item_id']==p['item_id']);sup.add_paragraph(p['item_id']+': '+rec['label']+('. Challenge proposal.' if p['item_id'] in ['B-004','B-009','B-010'] else '. Retained candidate.'))
sup.add_heading('B. Revised C construction and paired outcomes',2)
sup.add_paragraph('Same 10 paragraphs from 10 publications, each submitted as HPO-only and HPO plus additions. All baseline annotations are preserved. Local candidates are added unless a frozen direct/close HPO counterpart is already present for the same evidence. The rule does not select by earlier full/partial/unresolved grades. Six pairs contain 12 added candidate annotations in total; four are identical submissions. Both receive identical source passages and comparison catalogs. This evaluates additions, not replacement or hierarchy propagation.')
for model,run in [('GPT-6.2 Sol','sol_medium_C_extension01'),('Claude Sonnet 5.5','sonnet55_medium_C_extension01')]:
 x=json.load(open(ROOT/f'outputs/llm_judge_extension_v03/runs/{run}/extension_comparison.json'));sup.add_heading(model,3)
 add_table(sup,{'title':'Paired delta by construction subgroup','headers':['Criterion','Addition pairs (n=6)','Identical pairs (n=4)'],'rows':[[r['criterion'],f"{r['addition_pair_mean_delta']:+.2f}",f"{r['identical_pair_mean_delta']:+.2f}"] for r in x['criterion_summary']],'widths':[1.3,2.6,2.6],'note':'Positive values favor the extended submission. Differences on identical submissions indicate scoring variability, not representation differences.'})
sup.add_heading('Appendix C. Case-report inventory and coverage',1)
cases=json.load(open(ROOT/'outputs/case_report_selection_20/case_mapping_pilot/Schizophrenia_20_Case_Mapping_Pilot_v0.2.json'))
for r in reports:
 a=cases['per_article'][r['id']]['positive_negative'];sup.add_heading(r['id']+'. '+r['authors_short']+' ('+str(r['year'])+')',2)
 sup.add_paragraph(r['title']);sup.add_paragraph('PMID: '+r['pmid']+'. '+r['pubmed_url'])
 sup.add_paragraph(f"In-scope reported/historical records: {a['n']}. HPO full: {a['hpo']['F']}; union full: {a['union_full']}. Prior exposure: {r['prior_exposure']}")
sup.save(OUT/'Schizophrenia_Taxonomy_Appendices.docx');(OUT/'appendix_taxonomy.md').write_text('\n'.join(appendix_md))
# TeX generation uses submission-style 12-point, double spacing, not the 8-point mock journal template.
def esc(s):
 out=''
 for c in s:
  out+= {'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','’':"'",'–':'--','−':'-','κ':r'$\kappa$'}.get(c,c)
 return out

def cite(s):
 parts=re.split(r'(\[\d+(?:,\d+)*\])',s);return ''.join(r'\cite{'+','.join('r'+z for z in x[1:-1].split(','))+'}' if re.fullmatch(r'\[\d+(?:,\d+)*\]',x) else esc(x) for x in parts)

def textable(t):
 cols=len(t['headers']);fractions=[w/sum(t['widths']) for w in t['widths']]
 tracks=''.join('p{'+str(round(f*.90,3))+r'\linewidth}' for f in fractions)
 return '\n'.join([r'\begin{center}\small\singlespacing',r'\textbf{'+esc(t['title'])+'}',r'\begin{longtable}{'+tracks+'}',r'\toprule',' & '.join(r'\textbf{'+esc(z)+'}' for z in t['headers'])+r'\\\midrule\endhead',*[' & '.join(esc(str(z)) for z in r)+r'\\' for r in t['rows']],r'\bottomrule\end{longtable}',esc(t['note']),r'\end{center}'])
preamble=r'''\documentclass[12pt,letterpaper]{article}
\usepackage[margin=1in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{setspace,longtable,booktabs,array,amsmath}
\usepackage[hidelinks]{hyperref}
\usepackage[numbers,sort&compress]{natbib}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\doublespacing
'''
body=[];last=None
for s in d['sections']:
 if last!=s['section']:body+=[r'\section*{'+esc(s['section'].upper())+'}'];last=s['section']
 if s['subsection']:body+=[r'\subsection*{'+esc(s['subsection'])+'}']
 for p in s['paragraphs']:body+=[cite(p),'']
 for ix in insert_at.get(s['subsection'],[]):body+=[textable(T[ix])]
(TEX/'body.tex').write_text('\n'.join(body))
texrefs=[r'\begin{thebibliography}{99}']
for i,(ref,url) in enumerate(refs,1):texrefs+=[r'\bibitem{r'+str(i)+'} '+esc(ref)+' '+r'\url{'+url+'}']
texrefs+=[r'\end{thebibliography}'];(TEX/'references.tex').write_text('\n'.join(texrefs))
# BibTeX is supplied for future reference-manager edits; the verified bibliography above compiles without BibTeX.
bib=[]
for i,r in enumerate(json.load(open(OUT/'reference_metadata.json')),1):
 bib.append('@'+r['type']+'{r'+str(i)+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in r.items() if k!='type')+'\n}\n')
(TEX/'citation.bib').write_text('\n'.join(bib))
main=[preamble,r'\begin{document}',r'\begin{titlepage}',r'{\Large\bfseries '+esc(d['title'])+r'\par}',r'\vspace{1cm}',esc(d['author']),r'\par BINF G4003 course project',r'\par Author affiliation, degree and correspondence details: to be completed before submission.',r'\par Main text: '+str(d['word_counts']['main_text'])+' words excluding headings, tables, abstract and references.',r'\par Abstract: '+str(d['word_counts']['abstract'])+' words.',r'\par Keywords: Schizophrenia; Phenotype; Ontologies; Natural Language Processing; Large Language Models',r'\end{titlepage}',r'\section*{ABSTRACT}']
for k,v in d['abstract'].items():main+=[r'\textbf{'+esc(k)+':} '+esc(v)+r'\par']
main+=[r'\clearpage',r'\input{body}']
for title,p in statements:main+=[r'\section*{'+esc(title.upper())+'}',esc(p)]
main+=[r'\input{references}',r'\section*{SUPPLEMENTARY MATERIAL}',r'Appendix A contains the complete taxonomy. Appendices B and C provide judging details and the case-report inventory. Compile supplementary.tex separately for journal submission.',r'\end{document}'];(TEX/'main.tex').write_text('\n'.join(main))
# Full taxonomy in TeX, one defined node at a time, then complete links.
at=[r'\section*{Appendix A. Complete taxonomy}',esc('Candidate representation: 78 nodes and 96 retained typed links. These local definitions and alignments have not received independent clinical adjudication. The subtype hierarchy is distinct from indicator and clinical grouping links.')]
for key,src in audit['sources'].items():at+=[r'\paragraph{'+esc(key)+'} '+esc(src['title'])+(' '+r'\url{'+src['url']+'}' if src.get('url') else '')]
for r in node_rows:
 at+=[r'\subsection*{'+esc(r['label']+' ['+r['id']+']')+'}',esc(r['definition']),r'\par '+esc('Role: '+r['kind']+'. Definition provenance: '+r['definition_type']+'.'),r'\par '+esc('Sources: '+r['sources']),r'\par '+esc('HPO alignment: '+(r['hpo_id']or 'No selected ID')+' ('+r['hpo_relation']+'). is_a parents: '+(r['is_a_parents']or 'None')+'.'),r'\par '+esc('Boundary note: '+r['boundary_note'])]
for rel in ['is_a','has_indicator','member_of']:
 rr=[e for e in retained if e['relation']==rel]
 at+=[r'\subsection*{'+esc(rel+' links ('+str(len(rr))+')')+'}',textable({'title':'Subject '+rel+' object','headers':['Subject','Object'],'rows':[[ns[e['subject']]['label'],ns[e['object']]['label']] for e in rr],'widths':[3.25,3.25],'note':'Retained candidate links. Direction is subject relation object.'})]
at+=[r'\subsection*{Rejected candidate links}']
for e in h['stage3']['edge_reviews']:
 if e['decision']=='Reject':at+=[esc(ns[e['subject']]['label']+' '+e['relation']+' '+ns[e['object']]['label']+'. '+e['rationale'])+r'\par']
(TEX/'appendix_taxonomy.tex').write_text('\n'.join(at))
bt=[r'\section*{Appendix B. Evaluation rubrics and samples}']
for task in ['A','B','C']:
 for code,r in rub[task].items():
  bt+=[r'\subsection*{'+esc(code+' '+r['name'])+'}']
  for score in ['5','4','3','2','1']:bt+=[r'\textbf{'+score+':} '+esc(r['anchors'][score])+r'\par']
bt+=[r'\subsection*{Definition sample and comparison material}']
for p in sorted([p for p in ps if p['task']=='A'],key=lambda p:p['item_id']):bt+=[esc(p['item_id']+': '+p['data']['node']['label']+'. Neighbors: '+', '.join(n['label'] for n in p['data'].get('neighbors',[])))+r'\par']
bt+=[r'\subsection*{Relation sample}']
for ident in sorted({r['item_id'] for r in old if r['task']=='B'}):
 r=next(r for r in old if r['item_id']==ident);bt+=[esc(ident+': '+r['label']+(' (challenge)' if ident in ['B-004','B-009','B-010'] else ' (retained candidate)'))+r'\par']
bt+=[r'\subsection*{Revised C comparison}',esc('The paired design preserves all baseline HPO annotations and adds eligible local candidates without using old mapping grades. Six pairs contain twelve additional annotations; four pairs are identical. B1/B3 are not applicable to non-is_a links. Empty C bundles cannot earn numeric support, specificity or context scores. No gold-standard labels are supplied.')]
(TEX/'appendix_evaluation.tex').write_text('\n'.join(bt))
ct=[r'\section*{Appendix C. Case-report inventory}']
for r in reports:
 a=cases['per_article'][r['id']]['positive_negative'];ct+=[r'\subsection*{'+esc(r['id']+' '+r['authors_short']+' ('+str(r['year'])+')')+'}',esc(r['title']),r'\par PMID: '+r['pmid']+'. '+r'\url{'+r['pubmed_url']+'}',r'\par '+esc(f"In-scope findings: {a['n']}. HPO full: {a['hpo']['F']}; union full: {a['union_full']}. Prior exposure: {r['prior_exposure']}")]
(TEX/'appendix_cases.tex').write_text('\n'.join(ct))
(TEX/'supplementary.tex').write_text(preamble.replace(r'\doublespacing',r'\setstretch{1.15}')+r'\begin{document}\section*{Supplementary Appendices}'+esc(d['title'])+r'\input{appendix_taxonomy}\input{appendix_evaluation}\input{appendix_cases}\end{document}')
# A combined paper option includes the taxonomy appendix, while submission keeps it separate.
(TEX/'combined.tex').write_text('\n'.join(main[:-1])+r'\clearpage\setstretch{1.15}\input{appendix_taxonomy}\input{appendix_evaluation}\input{appendix_cases}\end{document}')
(TEX/'README.md').write_text('''# Schizophrenia taxonomy manuscript draft

- `main.tex`: 12-point, double-spaced research manuscript with a 212-word structured abstract and four main tables.
- `supplementary.tex`: full taxonomy, judging rubrics and 20-report inventory.
- `combined.tex`: main manuscript followed by all appendices for convenient course review.
- `citation.bib`: bibliography records for future editing; compilation currently uses `references.tex`, so no BibTeX step is required.

Select `main.tex`, `combined.tex` or `supplementary.tex` as the Overleaf main document. Compile using pdfLaTeX. Tables, node definitions and text remain editable. The supplied 8-point, two-column visual template is a publication-look example; the draft instead follows JAMIA's current double-spaced submission instructions.

The main prose is approximately 4,000 words. Counts exclude abstract, table contents, references and supplement. Complete author affiliation/contact details and confirm funding, competing interests and contribution statements before submission. The manuscript transparently reports conversational LLM construction and separate API judging. It does not claim expert validation or successful automatic annotation.

Latest C results compare HPO-only with HPO plus additions. The old local-only C scores are excluded. Descriptive union coverage is reported separately from paired annotation-quality judgments.

The compiled preview supplied with the draft is rendered from the matching Word version. Local TeX compilation was unavailable because the Tectonic bundle was not cached. Overleaf compilation still requires confirmation. No hashes, credentials or raw API request logs are included.
''')
# Human-readable result location and main editorial caveats.
(OUT/'HANDOFF.md').write_text('''# Manuscript handoff

## Recovered revised C results
Both runs completed 20/20 inputs. Closing the terminal did not remove their files.

GPT: `../llm_judge_extension_v03/runs/sol_medium_C_extension01/extension_comparison.md`
Claude: `../llm_judge_extension_v03/runs/sonnet55_medium_C_extension01/extension_comparison.md`

The draft reports the revised additive HPO-plus-extension comparison, not the earlier local-only C scores. Both models completed A/B and revised C: 80 included item-level model judgments in total. It distinguishes 20 corpus reports from 10 evaluated paragraphs and descriptive union coverage from independent annotation quality.

## Before submission
Confirm author details and declarations. Clinical adjudication, comprehensive A2 boundary comparators and prospective evaluation remain incomplete and are disclosed. The course-specific interpretation of de novo taxonomy with terminology reuse remains for the instructor to determine. No claim of official HPO modification or first-in-field novelty is made.

The taxonomy appendix preserves the frozen candidate model, including uncertain or rejected proposals identified as such. It does not silently fix scientific issues while reporting the old evaluation.
''')
print('Created manuscript, supplement, 4 tables,',len(node_rows),'nodes,',len(edge_rows),'typed links')
print('Main prose',d['word_counts']['main_text'],'with headings',d['word_counts']['main_text']+sum(len(re.findall(r"\b[\w]+(?:[-’'][\w]+)*\b",s['subsection'])) for s in d['sections'])+sum(len(s.split()) for s in set(z['section'] for z in d['sections'])))
