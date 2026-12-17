import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const dir=new URL('hierarchy_definition_review_v04/',import.meta.url);
const a=JSON.parse(await fs.readFile(new URL('definition_audit_data.json',dir),'utf8'));
const p=JSON.parse(await fs.readFile(new URL('Schizophrenia_Hierarchy_Definitions_v0.4.json',dir),'utf8'));
const wb=Workbook.create();
function tab(name,title,headers,rows,widths){
 const s=wb.worksheets.add(name);s.showGridLines=false;s.getRange('B2').values=[[title]];s.getRange('B3').values=[[name]];
 s.getRangeByIndexes(5,1,rows.length+1,headers.length).values=[headers,...rows];
 const body=s.getRangeByIndexes(1,1,rows.length+5,headers.length);body.format.font={name:'Helvetica Neue',size:10};body.format.wrapText=true;body.format.verticalAlignment='center';
 s.getRange('B2').format.font.size=14;s.getRangeByIndexes(1,1,1,headers.length).format.borders={bottom:{style:'thin',color:'#CBD5DF'}};
 const h=s.getRangeByIndexes(5,1,1,headers.length);h.format.fill='#F2F2F2';h.format.font.bold=true;h.format.horizontalAlignment='center';
 for(let j=0;j<headers.length;j++)s.getRangeByIndexes(5,j+1,rows.length+1,1).format.columnWidth=widths[j]??42;
 s.getRangeByIndexes(5,1,rows.length+1,headers.length).format.autofitRows();s.getRangeByIndexes(0,0,rows.length+6,1).format.columnWidth=2.83203125;
 s.freezePanes.freezeRows(6);if(rows.length>35)s.freezePanes.freezeColumns(3);return s;
}
const categories=Object.keys(a.counts);
const summaryRows=[
 ['Inventory','Nodes with revised definitions',null,'Same 78 IDs and labels as v0.3.'],
 ['Inventory','Clinical concepts',61,'All retained clinical concepts included.'],
 ['Inventory','Additional categories and groupings',17,'12 local umbrellas; 3 source-grounded delusion categories; 2 membership groupings.'],
 ...categories.map(k=>['Definition evidence',k,null,'Evidence classification describes source support, not an expert-validated quality score.']),
 ['Completeness','Nonempty revised definitions',null,'Every node has a distinct definition; no shared placeholder definitions remain.'],
 ['Provenance','Nodes with source or design provenance',78,'Organizational definitions explicitly cite local design; external sources anchor their scope only.'],
 ['Review limit','Ontology-assisted clinical definition',1,'Delusional perception: clinical guideline names it, but its definition still relies on HPO; independent corroboration pending.'],
 ['Preservation','Original edge-review records retained',105,'Includes retained and rejected candidates. No edge was re-scored in this audit.'],
 ['Preservation','Prior HPO alignment objects retained',61,'Official HPO definitions and earlier judgments unchanged. Reassess after definition freeze.'],
 ['Evaluation','LLM-as-judge run','Not performed','User requested definition completion before judge scoring.'],
 ['Review priority','Special mission parent','Review required','Not necessarily grandiose; old edge preserved and explicitly flagged.'],
 ['Review priority','Apathy construct','Review required','2018 goal-directed-activity construct chosen; WHO indifference formulation differs.'],
 ['Review priority','Blunted / restricted / flat affect','Review required','EPA domain wording and WHO severity labels must not be silently equated.'],
 ['Version','Date','2026-12-02','v0.4 definition review; independent clinical validation pending.']
];
const summary=tab('Summary','Definition review of all 78 hierarchy nodes',['Area','Measure','Value','Interpretation'],summaryRows,[22,54,22,108]);
summary.getRange('D7').formulas=[['=COUNTA(Definitions!B7:B84)']];
categories.forEach((k,i)=>summary.getRange(`D${10+i}`).formulas=[[`=COUNTIF(Definitions!F7:F84,C${10+i})`]]);
summary.getRange('D16').formulas=[['=COUNTA(Definitions!E7:E84)']];
const loc=s=>`${s.source_id}: ${s.section}${s.printed_page?`; printed p. ${s.printed_page} / PDF p. ${s.pdf_page}`:''}`;
const dr=a.records.map(r=>[r.concept_id,r.label,r.kind,r.definition,r.definition_type,r.boundary_note,r.sources.map(loc).join('\n'),r.remaining_issue,r.old_definition,r.old_evidence,r.hpo_alignment?.id??null,r.hpo_alignment?.relation??null,r.hpo_alignment?.original_hpo_definition??null,'Prior alignment preserved; reassessment pending',null]);
const ds=tab('Definitions','Node-specific definitions with boundaries and provenance',['Concept ID','Label','Node kind','Revised definition','Definition evidence type','Boundary and exclusions','Source locations','Remaining clinical review','Previous definition','Previous evidence label','Prior HPO candidate','Prior relation','Official HPO definition unchanged','Alignment review status','Your definition review'],dr,[23,36,28,78,39,90,95,72,65,56,21,20,80,45,28]);
ds.getRange('P7:P84').format.fill='#FFF2CC';ds.getRange('P7:P84').dataValidation={rule:{type:'list',values:['Accept','Revise','Defer','Reject']}};
const evidence=[];
for(const r of a.records)for(const s of r.sources){const z=a.sources[s.source_id];evidence.push([r.concept_id,r.label,s.source_id,z.title,z.type,s.section,s.printed_page??null,s.pdf_page??null,s.support_note||'Supports the stated construct; revised wording is a paraphrase.',z.url??'Local project specification',z.cache??z.local_path??'Local design']);}
tab('Source evidence','Evidence locations for every definition component',['Concept ID','Label','Source ID','Source title','Authority type','Section or entry','Printed page','PDF page','What the source supports','Source link','Local cached source'],evidence,[23,34,15,85,50,80,16,16,95,95,65]);
const er=p.stage3.edge_reviews.map(e=>[e.subject,e.relation,e.object,e.decision,e.rationale,e.subject==='SCZTX:0159'&&e.object==='SCZTX:GRANDIOSE'?'Specific priority: special mission need not be grandiose':'Unchanged candidate judgment; review against v0.4 definitions',null]);
const ed=tab('Preserved edges','Original edge judgments retained for later review',['Subject','Relation','Object','Prior decision','Prior reason','Definition-review flag','Your edge review'],er,[24,20,24,24,95,84,28]);ed.getRange(`H7:H${er.length+6}`).format.fill='#FFF2CC';ed.getRange(`H7:H${er.length+6}`).dataValidation={rule:{type:'list',values:['Accept','Revise','Defer','Reject']}};
const methods=[...a.review_rules.map((x,i)=>[`Rule ${i+1}`,x]),['Current definition location','JSON stage3.nodes contains v0.4 definitions. Stage1/stage2 records remain historical v0.3 snapshots.'],['Clinical scope','61 clinical concepts plus 17 categories/groupings. This is not a new screening or hierarchy construction run.'],['Printed versus PDF pages','WHO 2024 PDF index = printed page + 18; WHO 1992 = +13; DI-PAD = +1. All PDF indexes are 1-based.'],['Scope of completion','78 written, distinct definitions with provenance. This does not mean 78 independent guideline definitions. Delusional perception still lacks independently corroborated clinical definition here.'],['Original JSON SHA256',a.provenance.original_json_sha256],['Original workbook SHA256',a.provenance.original_xlsx_sha256],['HPO SHA256',a.provenance.hpo_sha256],...Object.entries(a.sources).map(([id,s])=>[id,`${s.author} (${s.year}). ${s.title}. ${s.type}. ${s.url??'Local design specification'}`])];
tab('Readme','How to interpret and review the revised definitions',['Item','Explanation'],methods,[42,145]);
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Summary!B7:E16',tableMaxRows:10,tableMaxCols:4,maxChars:2200})).ndjson);
await(await SpreadsheetFile.exportXlsx(wb)).save(fileURLToPath(new URL('Schizophrenia_Hierarchy_Definitions_v0.4.xlsx',dir)));
for(const [name,range,key] of [['Summary','B6:E16','summary'],['Definitions','B6:F9','definitions'],['Source evidence','B6:I9','source_evidence'],['Preserved edges','B6:H9','edges'],['Readme','B6:C10','readme']]){const b=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(new URL(key+'.png',dir),new Uint8Array(await b.arrayBuffer()));}
