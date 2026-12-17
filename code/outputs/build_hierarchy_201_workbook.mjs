import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const dir=new URL('hierarchy_201_review/',import.meta.url);const p=JSON.parse(await fs.readFile(new URL('Schizophrenia_Hierarchy_201_Screened.json',dir),'utf8'));const wb=Workbook.create();
function tab(name,title,headers,rows,widths){const s=wb.worksheets.add(name);s.showGridLines=false;s.getRange('B2').values=[[title]];s.getRange('B3').values=[[name]];s.getRangeByIndexes(5,1,rows.length+1,headers.length).values=[headers,...rows];const a=s.getRangeByIndexes(1,1,rows.length+5,headers.length);a.format.font={name:'Helvetica Neue',size:10};a.format.wrapText=true;a.format.verticalAlignment='center';s.getRange('B2').format.font.size=14;s.getRangeByIndexes(1,1,1,headers.length).format.borders={bottom:{style:'thin',color:'#CBD5DF'}};const h=s.getRangeByIndexes(5,1,1,headers.length);h.format.fill='#F2F2F2';h.format.font.bold=true;h.format.horizontalAlignment='center';for(let j=0;j<headers.length;j++)s.getRangeByIndexes(5,j+1,rows.length+1,1).format.columnWidth=widths[j]??35;s.getRangeByIndexes(5,1,rows.length+1,headers.length).format.autofitRows();s.getRangeByIndexes(0,0,rows.length+6,1).format.columnWidth=2.83203125;s.freezePanes.freezeRows(6);s.freezePanes.freezeColumns(3);return s;}
const m=p.metrics;
const summary=[
 ['Original entries reviewed',201,'Each original ID has a disposition and rationale.'],
 ['Core concepts and necessary indicators',m.dispositions.Core,'Core scope, not all independent diagnostic domains.'],
 ['Boundary or associated findings',m.dispositions.Boundary,'Kept separate from five negative domains and positive-domain grouping.'],
 ['Metadata, qualifiers, outcomes, syndromes',m.dispositions.Metadata,'Retained outside finding is_a graph.'],
 ['Proposed normalizations',m.dispositions.Merge,'Not universal synonym assertions; human approval pending.'],
 ['Deferred clinical targets',m.dispositions.Defer,'Insufficiently clear target or operational definition.'],
 ['Original concepts in expanded graph',m.original_concepts_in_graph,'Provisional union of Core and Boundary.'],
 ['Additional categories or intermediates',m.additional_organizational_or_intermediate_nodes,'Counted separately; includes domain groupings.'],
 ['Total graph nodes',m.total_nodes,'Not a count of distinct original clinical terms.'],
 ['Maximum is_a levels',m.max_levels,'Root counts as level 1; indicator and membership edges excluded.'],
 ['Maximum root-to-leaf edge depth',m.max_edges,'Longest retained candidate is_a path.'],
 ['Previously Matched, included',m.original_matched_included,'Original matching scores preserved; not a new mapping experiment.'],
 ['Previously Unmatched, included',m.original_unmatched_included,'Clinical organization is possible despite unresolved HPO identity.'],
 ['Included with checked description/definition',m.definition_evidence_among_included['Definition/description checked'],'Clinical source check, not expert validation.'],
 ['Included as checked components',m.definition_evidence_among_included['Component checked'],'Components do not establish the full construct.'],
 ['Included with weaker definition evidence',m.definition_evidence_among_included['Clinical mention + HPO-assisted working definition; not verified clinical equivalence'],'Tentative extension; requires further guideline/manual review.'],
 ['Retained is_a proposals',m.edge_counts.is_a,'Local construction; clinical review pending.'],
 ['Retained indicator links',m.edge_counts.has_indicator,'Construct to indicator, not child to parent.'],
 ['Retained grouping links',m.edge_counts.member_of,'Domain membership or catatonic observation group.'],
 ['Rejected is_a proposals',m.rejected_proposals,'Counterexamples and reasons in Edge review.'],
 ['Longest example',m.longest_example.join(' > '),'One example among paths of the same maximum length.'],
 ['Cross-evidence scope','WHO / EPA / Canada','WHO editions count as one family; repeated mention is not independent definition agreement.'],
 ['Method status','Development proposal','Current conversational LLM screening; source-guided, not an independent reviewer or full DISTILL RWE run.'],
 ['Evidence checks','Selected high-risk boundaries','Original source locators retained for all rows; unverified source passages and scale definitions remain unresolved.']
 ,['Stronger source subset terms',m.stronger_source_subset_original_terms,'Checked definitions/descriptions and definition components; still provisional.']
 ,['Stronger source subset maximum levels',m.stronger_source_subset_max_levels,'Excludes weaker clinical definitions; independent validation still pending.']
];
tab('Summary','All 201 concepts screened for hierarchy expansion',['Measure','Value','Interpretation'],summary,[48,70,95]);
const screen=tab('Concept screening','Clinical concept screening and cross evidence',p.screening_headers.concat(['Your screening decision']),p.screening_rows.map(r=>r.concat([null])),[17,35,20,23,75,65,24,15,75,85,75,18,35,30,22,65,75,22,25]);
screen.getRange('T7:T207').format.fill='#FFF2CC';screen.getRange('T7:T207').dataValidation={rule:{type:'list',values:['Keep','Revise','Defer','Metadata','Normalize']}};
const nodeRows=p.nodes.map(n=>[n.id,n.label,n.tier,n.definition??null,n.definition_evidence??'Organizational/intermediate definition',n.hpo_id??null,n.hpo_relation??null,n.binary_score??null,n.source_audit??null,n.additional_check??null,n.cross_evidence_assessment??null,n.state??null,p.longest_paths[n.id]?.length??null,null]);
const concepts=tab('Included concepts','Included concepts and proposed organizational nodes',['ID','Concept','Tier','Definition','Evidence level','HPO candidate','HPO relation','Prior binary score','Original source paths','Additional check','Cross evidence','Review state','Max path levels','Your decision'],nodeRows,[23,38,35,75,65,20,28,22,85,80,70,40,18,25]);
const edges=p.edge_reviews.map(e=>[e.child,e.relation,e.parent,e.decision,e.rationale,e.basis,null]);const er=tab('Edge review','Candidate relation review',['Subject','Relation','Object','Model decision','Rationale or counterexample','Evidence basis','Your decision'],edges,[25,23,27,25,90,85,25]);
for(const [sheet,col,count] of [[concepts,'O',nodeRows.length],[er,'H',edges.length]]){const range=sheet.getRange(`${col}7:${col}${count+6}`);range.format.fill='#FFF2CC';range.dataValidation={rule:{type:'list',values:['Accept','Revise','Reject','Defer']}};}
wb.recalculate();console.log((await wb.inspect({kind:'table',range:'Summary!B6:D18',tableMaxRows:13,tableMaxCols:3,maxChars:1800})).ndjson);
await(await SpreadsheetFile.exportXlsx(wb)).save(fileURLToPath(new URL('Schizophrenia_201_Concept_Screening_and_Hierarchy.xlsx',dir)));
for(const [name,range,key] of [['Summary','B6:D18','summary'],['Concept screening','B6:F10','screening'],['Included concepts','B6:F10','concepts'],['Edge review','B6:H10','edges']]){const b=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(new URL(key+'.png',dir),new Uint8Array(await b.arrayBuffer()));}
