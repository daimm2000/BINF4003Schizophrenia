import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const dir=new URL('screen_match_hierarchy_v03/',import.meta.url);const p=JSON.parse(await fs.readFile(new URL('Schizophrenia_Screen_Match_Hierarchy_v0.3.json',dir),'utf8'));const wb=Workbook.create();
function sheet(name,title,headers,rows,widths){const s=wb.worksheets.add(name);s.showGridLines=false;s.getRange('B2').values=[[title]];s.getRange('B3').values=[[name]];s.getRangeByIndexes(5,1,rows.length+1,headers.length).values=[headers,...rows];const a=s.getRangeByIndexes(1,1,rows.length+5,headers.length);a.format.font={name:'Helvetica Neue',size:10};a.format.wrapText=true;a.format.verticalAlignment='center';s.getRange('B2').format.font.size=14;s.getRangeByIndexes(1,1,1,headers.length).format.borders={bottom:{style:'thin',color:'#CBD5DF'}};const h=s.getRangeByIndexes(5,1,1,headers.length);h.format.fill='#F2F2F2';h.format.font.bold=true;h.format.horizontalAlignment='center';for(let j=0;j<headers.length;j++)s.getRangeByIndexes(5,j+1,rows.length+1,1).format.columnWidth=widths[j]??40;s.getRangeByIndexes(5,1,rows.length+1,headers.length).format.autofitRows();s.getRangeByIndexes(0,0,rows.length+6,1).format.columnWidth=2.83203125;if(rows.length>35){s.freezePanes.freezeRows(6);s.freezePanes.freezeColumns(3);}return s;}
const m=p.metrics;const summaryRows=[
 ['1 Screening','All original terms',201,'Reviewed for clinical clarity and relevance before HPO alignment.'],
 ['1 Screening','Retain',61,'48 domain/subtype/indicator targets and 13 necessary adjacent contrasts. Provisional decisions.'],
 ['1 Screening','Outside current scope',45,'Associated findings remain in inventory; they are not claimed to be invalid clinical phenomena.'],
 ['1 Screening','Context or qualifier',35,'No independent symptom class created.'],
 ['1 Screening','Defer',60,'Definition or normalization unresolved; includes four earlier proposed merges not accepted here.'],
 ['2 Matching','Retained targets reviewed',61,'Only Stage 1 Retain records enter this stage.'],
 ['2 Matching','Direct',12,'Provisional semantic correspondence.'],
 ['2 Matching','Close',13,'Provisional correspondence with documented boundaries.'],
 ['2 Matching','Direct plus Close',25,'Binary Matching = Direct or Close.'],
 ['2 Matching','Matching rate',null,'Same retained denominator of 61; not comparable to an all-201 rate.'],
 ['2 Matching','Other correspondence or unresolved',36,'Binary Unmatched includes broader/narrower/related and uncertainty.'],
 ['2 Matching','Unique selected HPO candidates',33,'Candidate count is not a count of exact matches.'],
 ['2 Matching','Changed relation judgments',6,'Old judgments retained alongside the rerun.'],
 ['3 Hierarchy','Clinical concepts',61,'Original term origin retained; no unverified synonym collapse.'],
 ['3 Hierarchy','Categories and intermediate nodes',17,'Includes two clinical groupings, which are not is_a superclasses.'],
 ['3 Hierarchy','Total nodes',78,'Clinical concepts plus categories/groupings.'],
 ['3 Hierarchy','is_a candidates',75,'Definition/counterexample-guided; independent human review pending.'],
 ['3 Hierarchy','Indicator links',11,'Not counted toward hierarchy depth.'],
 ['3 Hierarchy','Grouping links',10,'Not counted toward hierarchy depth.'],
 ['3 Hierarchy','Rejected subtype proposals',9,'Reasons in 4 Edge review.'],
 ['3 Hierarchy','Maximum levels',5,'Root counts as level 1. Maximum edge depth = 4.'],
 ['3 Hierarchy','Longest example',m.longest_example.join(' > '),'One example among longest paths.'],
 ['Method','Numerical information gain','Not computed','No RWE vectors or calibrated epsilon; this is a DISTILL-inspired qualitative adaptation.'],
 ['Method','Validation','Development only','Current conversational LLM; not blinded or independently clinically validated.']
];
const sum=sheet('Summary','Screen first then match then build hierarchy',['Stage','Measure','Value','Interpretation'],summaryRows,[23,43,66,105]);
sum.getRange('D16').formulas=[['=IFERROR(D15/D12,"n.a.")']];sum.getRange('D16').setNumberFormat('0.0%');
const screeningRows=p.stage1.records.map(r=>[r.term_id,r.term,r.old_disposition,r.new_disposition,r.role,r.clinical_definition,r.clinical_evidence_strength,r.source_families,r.source_family_count,r.source_locators,r.additional_source_check,r.cross_evidence_note,r.rationale,null]);
const s1=sheet('1 Clinical screening','All 201 clinical terms screened before HPO matching',['Term ID','Original clinical term','Previous screen','New screen','Role','Clinical definition or prior working description','Definition evidence','Source families','Family count','Source sections and pages','Additional source check','Cross evidence caveat','Why this screening decision','Your screening decision'],screeningRows,[17,35,22,25,50,70,70,24,15,85,80,80,95,26]);
s1.getRange('O7:O207').format.fill='#FFF2CC';s1.getRange('O7:O207').dataValidation={rule:{type:'list',values:['Retain','Defer','Context or qualifier','Outside current scope']}};
const matchRows=p.stage2.records.map(r=>[r.term_id,r.clinical_concept,r.clinical_definition,r.clinical_source_locators,r.hpo_id,r.hpo_label,r.hpo_definition??'[No definition supplied]',r.hpo_synonyms.join('\n'),r.hpo_direct_parents.join('\n'),r.original_hpo_id,r.previous_relation,r.relation,r.binary_score,r.rationale,r.additional_candidates.map(x=>`${x.hpo_id} ${x.label}: ${x.relation}`).join('\n'),r.clinical_evidence_strength,r.original_user_score,null]);
const s2=sheet('2 HPO matching','HPO alignment for the 61 retained clinical targets',['Term ID','Clinical concept','Clinical definition','Clinical source locator','Selected HPO ID','HPO label','Frozen HPO definition','Frozen HPO synonyms','Frozen direct parents','Previous HPO ID','Previous relation','Rerun relation','Rerun binary score','Why this mapping','Additional reviewed candidates','Clinical evidence limitation','Earlier user mapping score','Your new mapping score'],matchRows,[17,36,65,85,18,35,85,65,55,18,25,25,22,90,70,70,24,25]);
s2.getRange('S7:S67').format.fill='#FFF2CC';s2.getRange('S7:S67').dataValidation={rule:{type:'list',values:['Matching','Unmatched','Defer']}};
const assignments=p.stage3.term_assignments.filter(r=>r.concept_id).map(r=>[r.term_id,r.concept_id,r.status,r.rationale]);
sheet('3 Term assignments','Term to concept assignments after screening',['Original term ID','Assigned concept ID','Assignment status','Reason'],assignments,[23,25,28,110]);
const ns=p.stage3.nodes.map(n=>[n.concept_id,n.label,n.kind,n.clinical_definition,n.origin_term_ids?.join(', ')??null,n.definition_evidence??'Local organizational definition',n.hpo_alignment?.id??null,n.hpo_alignment?.relation??null,n.hpo_alignment?.original_hpo_definition??null,n.local_usage_note??null,n.state,null]);
const sn=sheet('Concept catalog','Clinical concepts and proposed category definitions',['Concept ID','Concept','Kind','Clinical definition','Original term IDs','Definition evidence','HPO candidate','Alignment relation','Unmodified HPO definition','Local usage note','Review state','Your decision'],ns,[24,38,36,80,25,75,20,25,85,95,45,25]);
sn.getRange('M7:M84').format.fill='#FFF2CC';sn.getRange('M7:M84').dataValidation={rule:{type:'list',values:['Accept','Revise','Reject','Defer']}};
const es=p.stage3.edge_reviews.map(e=>[e.subject,e.relation,e.object,e.decision,e.basis,e.rationale,null]);
const se=sheet('4 Edge review','Proposed and rejected hierarchy relations',['Subject','Relation','Object','LLM decision','Source basis','Reason or counterexample','Your decision'],es,[26,24,26,28,105,95,25]);
se.getRange(`H7:H${es.length+6}`).format.fill='#FFF2CC';se.getRange(`H7:H${es.length+6}`).dataValidation={rule:{type:'list',values:['Accept','Revise','Reject','Defer']}};
const methodRows=[
 ['Scope',p.stage1.scope],['Stage order','Stage 1 snapshot written before Stage 2; Stage 2 restricted to Retain IDs; Stage 3 restricted to retained concepts.'],
 ['Assessment labels','Do not exclude merely because a term appears in a scale. Retain only a clear relevant clinical phenomenon; defer operationally unclear item labels.'],
 ['Clinical source caveat','Source-linked definitions/descriptions and components are distinguished from earlier working paraphrases. Not every retained concept has an independently verified full guideline definition.'],
 ['HPO retrieval',p.stage2.retrieval_method],['Semantic review',p.stage2.judgment_method],['HPO release',p.stage2.hpo_release],['Active HPO terms',p.stage2.active_term_count],['HPO SHA256',p.stage2.hpo_sha256],
 ['Binary scoring','Matching means Direct or Close. Unmatched includes partial, related, insufficient and unresolved correspondence. It is not proof of an HPO gap.'],
 ['Term versus concept','All 201 terms remain traceable. Only 61 have proposed concept assignments here. The 60 deferred terms are not forced into nodes; contextual and out-of-scope terms remain inventoried.'],
 ['Hierarchy depth','Only retained is_a paths count. Grouping and indicator links are excluded.'],
 ['DISTILL adaptation','High-level candidate selection, term assignment and recursive source-guided refinement are adapted. The drug-RWE information-gain metric and epsilon are not reproduced.'],
 ['Review model','Current conversational LLM, previously exposed to old mappings. Not blinded, not an independent API benchmark.'],
 ['Validation','Structural identifier, cycle and forbidden-inference checks; no independent expert validation or held-out patient retrieval evaluation.'],
 ...p.stage3.round_log.map(r=>[`Round ${r.round}: ${r.task}`,`${r.reason}${r.selected?' Selected: '+r.selected:''}`]),
 ['EPA source','https://doi.org/10.1192/j.eurpsy.2021.11'],['Canadian source','https://doi.org/10.1177/0706743717719899'],['WHO CDDR source','https://www.who.int/publications/i/item/9789240077263'],['WHO ICD-10 source','https://www.who.int/docs/default-source/classification/other-classifications/9241544228_eng.pdf'],['DISTILL source','https://doi.org/10.1093/jamia/ocae105']
];
sheet('Methods','Pipeline rules source records and construction rounds',['Item','Rule or source'],methodRows,[42,140]);
wb.recalculate();const inspected=await wb.inspect({kind:'table',range:'Summary!B12:E17',tableMaxRows:6,tableMaxCols:4,maxChars:1600});console.log(inspected.ndjson);
await(await SpreadsheetFile.exportXlsx(wb)).save(fileURLToPath(new URL('Schizophrenia_Screen_Match_Hierarchy_v0.3.xlsx',dir)));
for(const [name,range,key] of [['Summary','B6:E17','summary'],['1 Clinical screening','B6:G10','screen'],['2 HPO matching','B6:H9','matches'],['3 Term assignments','B6:E10','assignments'],['Concept catalog','B6:G10','concepts'],['4 Edge review','B6:H10','edges'],['Methods','B6:C11','methods']]){const b=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(new URL(key+'.png',dir),new Uint8Array(await b.arrayBuffer()));}
