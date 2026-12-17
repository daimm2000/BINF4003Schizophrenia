import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const d=JSON.parse(await fs.readFile(new URL('./judge_v02_data.json',import.meta.url),'utf8'));
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(d.source));
const dir=new URL('./crosswalk_v02/',import.meta.url); await fs.mkdir(dir,{recursive:true});
const headers=['Concept ID','Clinical target','Original HPO ID','Original HPO label','Original category normalized','LLM judgment','Category agreement 1 or 0','LLM rationale','Review batch','Evidence adequacy','HPO definition','HPO synonyms','HPO direct parents','Clinical source inventory evidence','Source URLs','Review status'];
function table(name,rows){const s=wb.worksheets.add(name);s.showGridLines=false; s.getRangeByIndexes(0,0,rows.length,rows[0].length).values=rows;const a=s.getRangeByIndexes(0,0,rows.length,rows[0].length);a.format.font.name='Arial';a.format.font.size=10;a.format.columnWidth=23;a.format.rowHeight=48;a.format.wrapText=true;a.format.verticalAlignment='top';s.getRangeByIndexes(0,0,1,rows[0].length).format.fill='#233E59';s.getRangeByIndexes(0,0,1,rows[0].length).format.font.color='#FFFFFF';s.getRangeByIndexes(0,0,1,rows[0].length).format.font.bold=true;s.freezePanes.freezeRows(1);return s;}
const review=table('LLM review',[headers,...d.records]);
review.getRange('B:B').format.columnWidth=34;review.getRange('H:H').format.columnWidth=65; review.getRange('K:N').format.columnWidth=65;review.getRange('O:P').format.columnWidth=52;
for(let i=2;i<=202;i++)review.getRange(`G${i}`).formulas=[[`=IF(E${i}=F${i},1,0)`]];
const changed=d.records.filter(r=>r[4]!==r[5]);const changes=table('Disagreements',[headers,...changed]);changes.getRange('H:H').format.columnWidth=65;changes.getRange('K:N').format.columnWidth=65;
const summary=table('Comparison',[
 ['Mapping category','Baseline n','LLM n','Baseline rate','LLM rate','Change n'],
 ...d.categories.map(c=>[c,null,null,null,null,null]),
 ['Total',201,201,1,1,0],
 ['Direct + Close',null,null,null,null,null],
 ['Direct + Close + Broader + Narrower',null,null,null,null,null],
 ['Metric','Value','Definition',null,null,null],
 ['N',201,'Fixed original review-entry denominator',null,null,null],
 ['Observed agreement',null,'Same category / 201',null,null,null],
 ['Expected agreement',null,'Sum of category marginal products / 201 squared',null,null,null],
 ["Cohen kappa",null,'Unweighted eight-category kappa',null,null,null],
 ['Disagreements',changed.length,'Original pair judged; proposals are not accepted replacements',null,null,null],
 ['Caution','Not blind','Current conversational model saw earlier mappings; evidence is mainly source inventory paraphrases.',null,null,null],
 ['Caution','Not clinical validation','Agreement is with the earlier provisional mapping, not independent human gold standard.',null,null,null],
 ['Caution','No-candidate cases','Unresolved means no supplied candidate; no exhaustive HPO retrieval was run.',null,null,null],
 ['Caution','No new accepted mappings','Added candidates remain separately proposed; original 201 target IDs retained.',null,null,null]
]);
for(let r=2;r<=9;r++){
 summary.getRange(`B${r}`).formulas=[[`=COUNTIFS('LLM review'!$E$2:$E$202,A${r})`]];
 summary.getRange(`C${r}`).formulas=[[`=COUNTIFS('LLM review'!$F$2:$F$202,A${r})`]];
 summary.getRange(`D${r}:F${r}`).formulas=[[`=B${r}/201`,`=C${r}/201`,`=C${r}-B${r}`]];
}
for(const [r,rs] of [[11,[2,3]],[12,[2,3,4,5]]]){
 for(const c of ['B','C'])summary.getRange(`${c}${r}`).formulas=[['='+rs.map(x=>`${c}${x}`).join('+')]];
 summary.getRange(`D${r}:F${r}`).formulas=[[`=B${r}/201`,`=C${r}/201`,`=C${r}-B${r}`]];
}
summary.getRange('B15').formulas=[["=SUM('LLM review'!G2:G202)/201"]];
summary.getRange('B16').formulas=[['=SUMPRODUCT(B2:B9,C2:C9)/(201*201)']];
summary.getRange('B17').formulas=[['=(B15-B16)/(1-B16)']];
summary.getRange('D2:E12').setNumberFormat('0.0%');summary.getRange('B15:B16').setNumberFormat('0.0%');summary.getRange('B17').setNumberFormat('0.000');
summary.getRange('A:A').format.columnWidth=46;summary.getRange('C:C').format.columnWidth=58;summary.getRange('B:B').format.columnWidth=27;
const cm=table('Confusion matrix',[['Baseline / LLM',...d.categories],...d.categories.map(c=>[c,...d.categories.map(j=>d.records.filter(r=>r[4]===c&&r[5]===j).length)])]);
cm.getRange('A:A').format.columnWidth=28;
const proposals=table('Candidate proposals',[
 ['Existing target ID','Clinical target','Additional HPO candidate','Status and reason'],
 ['SCZC:0062','Reduced expressive gestures','HP:4000081 Reduced production of gestures','Related alternative; general gesture reduction need not be emotional. Not a replacement in agreement calculations.'],
 ['SCZC:0135','Incoherent speech','HP:0025784 Word salad','Narrower alternative; incomprehensibility can occur without random word sequences. Original undefined HP:0002546 retained.'],
 ['Not linked to a distinct original row','Tactile hallucination','HP:0033694 Tactile hallucination','Candidate for future inventory expansion; excluded from 201-row rate calculations.'],
 ['Not linked to a distinct original row','Loose associations','HP:5200006 Disjointed sentences','Candidate requires syntax versus thought-form review; excluded from 201-row rates.']
]);
proposals.getRange('A:A').format.columnWidth=43;proposals.getRange('C:C').format.columnWidth=45;proposals.getRange('D:D').format.columnWidth=80;proposals.getRange('A2:D5').format.rowHeight=80;
const protocol=[
 ['Field','Value'],['Version','v0.2; 201-target conversational LLM review'],['Review model','gpt-6.1-sol (current session); not an external API model run'],['Method','Six sequential judgment groups: 1–40, 41–80, 81–120, 121–160, 161–200, 201. Each row received an explicit model judgment and rationale; no rule-based copying of old categories.'],['Blinding','Not blinded: previous categories and discussion available in session. No claim of independent expert validation.'],['Judgment task','Assess the original target–candidate pair from clinical target/source inventory and HPO definition. Proposed alternative candidates are separate.'],['Direct','Provisional semantic correspondence; not formal equivalence or an exactness proof.'],['Close','Strong overlap with unresolved clinical or operational boundaries.'],['Broader','HPO class encompasses a wider meaning than target.'],['Narrower','HPO class requires more than or covers only a subset of target.'],['Related','Related phenomenon; inclusion in either direction is not adequately established.'],['Insufficient evidence','Candidate supplied but missing definition or unresolved construct prevents defensible relation.'],['Unresolved','No adequate candidate supplied; not an exhaustive negative search result.'],['Not applicable','Context, attribution or syndrome qualifier outside single-symptom matching.'],['Original label normalization','Direct candidate→Direct; Close; boundary review→Close; HPO broader/narrower candidate→Broader/Narrower; Related only→Related; Insufficient HPO definition→Insufficient evidence; No adequate match identified→Unresolved; Not a symptom-class mapping→Not applicable.'],['Inputs','Original four sheets retained in this file; HPO definition/synonyms/parents copied from HPO matches. Source evidence contains reconstructed inventory paraphrases, not complete source definitions.'],['HPO snapshot','2026-09-01; no official HPO changes made.'],['Original SHA256',d.metrics.original_sha256],['Clinical material','Existing Working Plan §21, positive definition cards, and three-source extraction informed boundary review. No additional full guideline extraction in this run.'],['Rates','All headline rates use fixed N=201; Direct+Close is a provisional relation rate, not validated clinical coverage.'],['Agreement','Eight-category same-target/same-original-candidate agreement; includes no-candidate and non-applicable records. Pair-only results provided below.'],['Pair-only N',d.records.filter(r=>r[2]).length],['Pair-only agreement',null],['Pair-only kappa',null],['Review prompt','For each target and supplied HPO candidate, compare meaning and restrictions; distinguish subtype from indicator/context; missing definitions require insufficient evidence; no candidate requires unresolved; do not infer clinical truth, cause, persistence or equivalence from synonyms alone. Output one of eight defined categories and a specific rationale. Preserve original mapping.'],['Reproducibility','Judgments are saved explicitly in LLM review and TSV. This is a single conversational pass, not a reproducible API benchmark; sampling parameters unavailable.']
];
const pairs=d.records.filter(r=>r[2]);const n=pairs.length;const obs=pairs.filter(r=>r[6]).length/n;const exp=d.categories.reduce((v,c)=>v+pairs.filter(r=>r[4]===c).length*pairs.filter(r=>r[5]===c).length,0)/n**2;
protocol.find(r=>r[0]==='Pair-only agreement')[1]=obs;protocol.find(r=>r[0]==='Pair-only kappa')[1]=(obs-exp)/(1-exp);
const methods=table('LLM protocol',protocol);methods.getRange('B:B').format.columnWidth=130;methods.getRange('A:A').format.columnWidth=32;
review.getRange('A1:P202').format.autofitRows();changes.getRangeByIndexes(0,0,changed.length+1,16).format.autofitRows();methods.getRangeByIndexes(0,0,protocol.length,2).format.autofitRows();
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Comparison!A1:F17',include:'values,formulas',tableMaxRows:17,tableMaxCols:6,maxChars:4000})).ndjson);
await (await SpreadsheetFile.exportXlsx(wb)).save(fileURLToPath(new URL('Schizophrenia_Atomic_Concept_HPO_Crosswalk_v0.2.xlsx',dir)));
for(const [name,range] of [['Comparison','A1:F17'],['LLM review','A1:H5'],['Disagreements','A1:H5'],['Confusion matrix','A1:I9'],['Candidate proposals','A1:D5'],['LLM protocol','A1:B6']]){
 const blob=await wb.render({sheetName:name,range,scale:1,format:'png'}); await fs.writeFile(new URL(name.replaceAll(' ','_')+'.png',dir),new Uint8Array(await blob.arrayBuffer()));
}
console.log(JSON.stringify({output:new URL('Schizophrenia_Atomic_Concept_HPO_Crosswalk_v0.2.xlsx',dir).pathname,pairAgreement:obs,pairKappa:(obs-exp)/(1-exp)}));
