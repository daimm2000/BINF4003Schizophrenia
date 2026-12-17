import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const data=JSON.parse(await fs.readFile(new URL('judge_v02_data.json',import.meta.url),'utf8'));
const defs=new Map((await fs.readFile(new URL('clinical_working_definitions.tsv',import.meta.url),'utf8')).trim().split('\n').map(l=>{const p=l.indexOf('\t');return [Number(l.slice(0,p)),l.slice(p+1)];}));
if(defs.size!==201)throw Error('201 definitions required');
const overrides={
12:['Direct','The core thought-accessibility experience aligns. Missing consequences in a case are annotation uncertainty, not proof of concept mismatch.'],
20:['Related','Unspecified motivation reduction does not establish the goal-directed initiation and persistence construct. Clarify activity domain.'],
27:['Related','Reduced emotional engagement is not established as equivalent to reduced sharing of information or emotion. Obtain the full source definition.'],
35:['Direct','The core impulsive-action construct aligns provisionally. A case need not repeat every descriptive feature for the concepts to correspond.'],
38:['Related','Fear content and general anxiety are related; neither strict inclusion direction is established by the current definitions.'],
66:['Insufficient evidence','Clarify whether emotional range concerns felt experience or outward expression before equating it to emotional dearth.'],
75:['Insufficient evidence','Specify whether modulation refers to pitch, loudness or rhythm before deciding close versus narrower correspondence to monotonic speech.'],
76:['Insufficient evidence','The interpersonal restriction in HPO cannot establish a narrower mapping until the source defines the domain of affective response.'],
85:['Related','Poor grooming does not establish pathological neglect. The HPO definition does not explicitly require every self-care domain to be affected.'],
86:['Related','Poor hygiene does not establish pathological neglect or a strict narrower relation. Preserve behavior and potential causes separately.'],
91:['Related','Low energy alone does not establish the slowing and fatigue features of lethargy. Seek a better defined candidate if needed.'],
115:['Insufficient evidence','Historical shallow affect is ambiguous between emotional experience and expression. Full source context is required.'],
117:['Insufficient evidence','Impaired does not necessarily mean reduced volition. Resolve the clinical target before accepting close reuse.'],
137:['Direct','The invented-word construct provisionally aligns. An isolated case mention should not by itself cause a concept-level downgrade.'],
181:['Insufficient evidence','Rambling may be circumstantial, tangential or generally verbose. Determine return-to-point behavior before assigning a close match.'],
187:['Related','Verbal perseveration is not necessarily repeated responses to different commands. Clarify the manifestation and compare other language candidates.']
};
const original=data.original_sheets['Concept crosswalk'].slice(7);
const headers=['Concept ID','Clinical concept','Clinical working definition','HPO ID','HPO preferred label','HPO original definition','Original mapping relation','v0.2 LLM relation','Current recommended relation','Why this judgment','Clinical source and locator','Source URL','Definition evidence status','LLM score','Your score'];
const rows=data.records.map((r,i)=>{
 const num=i+1;const [rel,why]=overrides[num]??[r[5],r[7]];
 const score=['Direct','Close'].includes(rel)?'Matching':'Unmatched';
 const evidence=r[2]?(r[10]?'Clinical definition is a project working paraphrase; HPO definition copied from archived source.':'Clinical definition is a working paraphrase; HPO def field missing.'):'Clinical definition is a working paraphrase; no original HPO candidate supplied.';
 return [r[0],r[1],defs.get(num),r[2],r[3],r[10]??(r[2]?'[No def field in frozen HPO]':'[No candidate assigned]'),original[i][5],r[5],rel,why,r[13],r[14],evidence,score,null];
});
const wb=Workbook.create();const s=wb.worksheets.add('All mappings');s.showGridLines=false;
const end=207;
s.getRange('B2').values=[['Schizophrenia mapping review list']];s.getRange('B3').values=[['All mappings']];
s.getRange('B5').values=[['201 original targets. Matching = Direct or Close currently supported; Unmatched = no adequate correspondence established, including uncertainty.']];
s.getRange('B6:P207').values=[headers,...rows];
const base=s.getRange('B2:P207');base.format.font={name:'Helvetica Neue',size:10};base.format.verticalAlignment='center';base.format.wrapText=true;base.format.columnWidth=23;
s.getRange('B2:P2').format.borders={bottom:{style:'thin',color:'#CBD5DF'}};s.getRange('B2').format.font.size=14;
s.getRange('B5:P5').merge();s.getRange('B5:P5').format.rowHeight=28;
const widths=[15,30,60,16,34,75,28,25,28,65,65,55,48,18,18];
for(let j=0;j<widths.length;j++)s.getRangeByIndexes(5,j+1,202,1).format.columnWidth=widths[j];
s.getRange('B6:P6').format.fill='#F2F2F2';s.getRange('B6:P6').format.font.bold=true;s.getRange('B6:P6').format.horizontalAlignment='center';
s.getRange('P7:P207').format.fill='#FFF2CC';s.getRange('P7:P207').dataValidation={rule:{type:'list',values:['Matching','Unmatched']}};
s.getRange('O7:O207').dataValidation={rule:{type:'list',values:['Matching','Unmatched']}};
const reviewTable=s.tables.add('B6:P207',true,'AllMappingsReview');reviewTable.style='TableStyleLight1';
s.getRange('B6:P6').format.font.color='#233B50';s.getRange('B6:P6').format.fill='#F2F2F2';
s.freezePanes.freezeRows(6);s.freezePanes.freezeColumns(3);
s.getRange('B6:P207').format.autofitRows();s.getRange('A1:A207').format.columnWidth=2.83203125;
const g=wb.worksheets.add('Scoring guide');g.showGridLines=false;
g.getRange('B2').values=[['Definitions and scoring rules']];g.getRange('B3').values=[['Scoring guide']];
const guide=[
 ['Field','Meaning'],
 ['Scope','All 201 original SCZC targets are retained in original order. This includes symptoms, indicators and contextual records.'],
 ['Clinical working definition','A newly written project paraphrase based on the target label, prior cards and source inventory. It is not a verbatim guideline definition or a clinically validated definition. Review against the linked source before accepting.'],
 ['HPO original definition','Copied from the prior Excel HPO source records for release 2026-09-01. Missing def fields are shown explicitly. No official HPO definitions were edited.'],
 ['Original mapping relation','Unchanged original classification; detailed directional categories are preserved.'],
 ['v0.2 LLM relation','Archived judgment from the earlier conversational review; preserved for comparison.'],
 ['Current recommended relation','This review incorporates the subsequent critique of v0.2. It can differ from v0.2; rationale is in the Why column.'],
 ['Matching','Binary review score: the original HPO candidate has a supported Direct or Close correspondence at the target level. Close is provisional and does not assert exact equivalence.'],
 ['Unmatched','Binary review score: no adequate Direct/Close correspondence is established now. Includes broader/narrower/related matches, insufficient evidence, no candidate, and non-applicable contextual records. Does not prove that HPO lacks a suitable class.'],
 ['Your score','The last column is intentionally blank. Select Matching or Unmatched from the dropdown for each target.'],
 ['Direction','Broader and Narrower refer to the HPO class relative to the clinical target. Indicators do not establish the full clinical construct.'],
 ['No candidate','No exhaustive new HPO search was performed for targets lacking a candidate. The score concerns the supplied original mapping.'],
 ['Review status','Current conversational model assessment, not blinded or independent clinical validation. Binary conversion is a workflow decision; do not compare it directly with broader definitions of matching.'],
 ['Additional candidates','Alternative candidates discussed previously are not silently substituted for the original pair in this list.'],
 ['Source evidence','Locators and URLs come from the existing Source evidence sheet. Its inventory is reconstructed paraphrase, not a complete source definition.'],
 ['Prepared','2026-12-01']
];
g.getRange('B5:C20').values=guide;g.getRange('B2:C20').format.font={name:'Helvetica Neue',size:10};g.getRange('B2:C20').format.verticalAlignment='center';g.getRange('B2:C20').format.wrapText=true;
g.getRange('B2').format.font.size=14;g.getRange('B2:C2').format.borders={bottom:{style:'thin',color:'#CBD5DF'}};g.getRange('B5:C5').format.fill='#F2F2F2';g.getRange('B5:C5').format.font.bold=true;g.getRange('B5:C5').format.horizontalAlignment='center';g.getRange('B5:B20').format.columnWidth=30;g.getRange('C5:C20').format.columnWidth=110;g.getRange('B5:C20').format.autofitRows();g.getRange('A1:A20').format.columnWidth=2.83203125;
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'All mappings!B6:P8',tableMaxCols:15,tableMaxRows:3,maxChars:2200})).ndjson);
const dir=new URL('./mapping_review_list/',import.meta.url);await fs.mkdir(dir,{recursive:true});
await(await SpreadsheetFile.exportXlsx(wb)).save(fileURLToPath(new URL('Schizophrenia_All_201_Mappings_Review.xlsx',dir)));
for(const [sheet,range,name] of [['All mappings','B6:G9','definitions'],['All mappings','H6:P9','scores'],['Scoring guide','B2:C12','guide']]){
 const blob=await wb.render({sheetName:sheet,range,scale:1,format:'png'});await fs.writeFile(new URL(name+'.png',dir),new Uint8Array(await blob.arrayBuffer()));
}
console.log(JSON.stringify({n:rows.length,Matching:rows.filter(r=>r[13]==='Matching').length,Unmatched:rows.filter(r=>r[13]==='Unmatched').length,blankUserScores:rows.filter(r=>r[14]===null).length}));
