import fs from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {Workbook,FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const input=fileURLToPath(new URL('mapping_review_list/Schizophrenia_All_201_Mappings_Review.xlsx',import.meta.url));
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(input));
const main=wb.worksheets.getItem('All mappings');const prior=main.getRange('B7:P207').values;
const definitions=(await fs.readFile(new URL('source_definition_audit.tsv',import.meta.url),'utf8')).trim().split('\n').map(x=>x.split('\t'));
const lookup=new Map();for(const r of definitions)for(const id of r[1].split(','))lookup.set(Number(id),r);
const registry={
 W:['https://www.drugsandalcohol.ie/41519/1/WHO_Clinical_descriptions_and_diagnostic_requirements_ICD-11.pdf','WHO ICD-11 CDDR (2024)'],
 E:['https://www.cambridge.org/core/journals/european-psychiatry/article/epa-guidance-on-assessment-of-negative-symptoms-in-schizophrenia/86280E47EC2DA56EC5F9D8B951DF698E','EPA assessment guidance (2021)'],
 I:['https://www.who.int/docs/default-source/classification/other-classifications/9241544228_eng.pdf','WHO ICD-10 CDDG (1992)'],
 C:['https://pmc.ncbi.nlm.nih.gov/articles/PMC5593247/','Canadian assessment guideline (2017)']
};
const groups={
 C01:['C','Diagnosis of Schizophrenia','Domain list'],C02:['C','Diagnosis of Schizophrenia; first-rank symptoms paragraph','Phenomena listed'],C03:['C','Diagnosis of Schizophrenia; negative-symptom paragraph','Brief descriptions; use EPA for current domain definition'],C04:['C','Diagnosis of Schizophrenia; alogia parenthesis','Conflicting terminology'],C05:['C','Recommendation 6','Assessment targets listed'],C06:['C','Recommendation 6','Assessment targets listed'],C07:['C','Recommendation 7 and following risk-factor discussion','Risk assessment list/context'],C08:['C','Recommendation 8','Risk assessment list/context'],C09:['C','Recommendations 1, 3, 6–9','Multiple contexts; exact target passage pending'],
 E01:['E','Conceptualization; Box 1','Domain definition'],E02:['E','Conceptualization; Box 1','Domain definition'],E03:['E','Conceptualization; Box 1','Domain definition'],E04:['E','Conceptualization; Box 1','Domain definition'],E05:['E','Conceptualization; Box 1','Domain definition'],E06:['E','Classification of negative symptoms; Box 2; SDS subsection','Historical construct; individual target definition needs checking'],E07:['E','Assessment; PANSS subsection; Figure 2 caption','Scale item list'],E08:['E','Figure 2 caption','Observation/item list'],E09:['E','Assessment; PANSS and SANS subsections','Boundary discussion; some inventory targets need exact-text confirmation'],E10:['E','Figure 2 caption; SANS subsection','Behavior/function item list'],E11:['E','BNSS subsection','Target passage not yet reverified'],E12:['E','Recognition of secondary negative symptoms; side effects, depression, substance abuse and social deprivation subsections','Differential/context discussion'],E13:['E','Classification of negative symptoms; Boxes 2, 4–6','Attribution/course/syndrome construct'],
 I01:['I','F20 introduction; printed pp.86–87','Clinical description, not separate definitions'],I02:['I','F20(a); printed p.87','Diagnostic phenomena list'],I03:['I','F20(b); printed p.87','Diagnostic phenomena list'],I04:['I','F20(c); printed p.87','Voice-content descriptions'],I05:['I','F20(d); printed p.87','Belief-content examples'],I06:['I','F20(e); printed p.87','Conditional diagnostic descriptions'],I07:['I','F20(f); printed p.87','Thought/speech-form list'],I08:['I','F20(g); printed p.88','Motor/behavior list'],I09:['I','F20(h); printed p.88','Historical negative descriptions'],I10:['I','F20(h); printed p.88','Consequences/social function'],I11:['I','F20(i); printed p.88; F20.6 p.95','Behavioral changes'],I12:['I','F20 diagnostic guidelines; printed p.88','Exact prodromal target passage pending'],I13:['I','F20.0; printed p.89','Delusional-theme list'],I14:['I','F20.0; printed p.89','Hallucination forms/content list'],I15:['I','F20.0; printed p.90','Associated mood descriptions'],I16:['I','F20.1; printed pp.90–91','Historical subtype descriptions'],I17:['I','F20.2; printed pp.91–92','Historical psychomotor descriptions'],I18:['I','F20.4; printed p.93','Depressive and suicide-risk context'],I19:['I','F20.5(a); printed p.94','Residual-symptom list; not standalone definitions'],I20:['I','F20.6; printed p.95','Historical behavior/social-context description']
};
const raw=JSON.parse(await fs.readFile(new URL('judge_v02_data.json',import.meta.url),'utf8'));const original=raw.original_sheets['Concept crosswalk'].slice(7);
const audit=[];let verified=0,component=0,pending=0;
for(let i=0;i<201;i++){
 const n=i+1,r=prior[i],def=lookup.get(n);const groupIds=original[i][3].split(',').map(x=>x.trim());
 const links=groupIds.map(g=>[g,groups[g]]).filter(x=>x[1]);
 const originalEvidence=links.map(([g,v])=>`${g}: ${registry[v[0]][1]}; ${v[1]}; ${v[2]}`).join('\n');
 let status,action,summary=null;
 if(def){status=['Component','Parent definition'].includes(def[4])?'Source-supported component; no standalone definition':'Definition/description verified';
 action=status.startsWith('Source-supported')?'Keep component distinct from full construct; independently review mapping.':'Definition wording updated from the specified source; independently review mapping.';
 summary=def[5];verified++;if(status.startsWith('Source-supported'))component++;
 main.getRange(`D${i+7}`).values=[[summary]];main.getRange(`L${i+7}`).values=[[`${def[2]}; ${def[3]}; ${def[4]}`]];main.getRange(`M${i+7}`).values=[[registry[def[0][0]][0]]];
 }else{
 const needsCheck=links.some(([,v])=>/pending|not yet|need|Multiple/.test(v[2]));
 status=needsCheck?'Exact target passage still pending':'Listed or discussed; standalone definition not established';
 action='Earlier working definition remains unverified as a guideline definition. Consult the original scale manual/glossary or verify the exact source passage before acceptance.';
 if(needsCheck)pending++;
 }
 let issue='';
 if(n===18||n===21||n===22)issue='Canadian Diagnosis paragraph uses thought/content wording for alogia, whereas EPA Box 1 uses output/elaboration. Do not silently merge.';
 if(n===66)issue='EPA Box 2 explicitly concerns subjective emotion. Earlier wording allowed expression; revised definition removes that ambiguity.';
 if([16,65].includes(n))issue='Different sources group or describe flat/restricted/blunted affect differently; no new severity threshold or universal synonymy established.';
 if(n===137)issue='WHO definition includes unusual uses of existing words, extending beyond the earlier invented-word-only paraphrase.';
 if(n===9||n===82)issue='WHO MB26.12 and MB25.3 define withdrawal and blocking separately; do not collapse via an HPO synonym.';
 if(n===12)issue='WHO broadcasting definition explicitly includes others knowing the thoughts; revisit earlier downgrade reasoning.';
 if([14,15].includes(n))issue='WHO MB26.1 explicitly permits the subjective experience without a delusional explanation.';
 main.getRange(`N${i+7}`).values=[[status+'. See Evidence audit. Existing scores have not been reassessed after this source check.']];
 audit.push([r[0],r[1],status,def?.[0]??null,def?.[2]??null,def?.[3]??null,def?registry[def[0][0]][0]:null,originalEvidence,r[2],action,issue,'2026-12-01']);
}
main.getRange('D6').values=[['Clinical definition or earlier working paraphrase']];main.getRange('B6:P207').format.autofitRows();
function add(name,headers,rows,widths){const s=wb.worksheets.add(name);s.showGridLines=false;s.getRange('B2').values=[[name==='Evidence audit'?'Clinical definition source verification':'Source grounded definition register']];s.getRange('B3').values=[[name]];s.getRangeByIndexes(5,1,rows.length+1,headers.length).values=[headers,...rows];const a=s.getRangeByIndexes(1,1,rows.length+5,headers.length);a.format.font={name:'Helvetica Neue',size:10};a.format.verticalAlignment='center';a.format.wrapText=true;s.getRange('B2').format.font.size=14;s.getRangeByIndexes(1,1,1,headers.length).format.borders={bottom:{style:'thin',color:'#CBD5DF'}};s.getRangeByIndexes(5,1,1,headers.length).format.fill='#F2F2F2';s.getRangeByIndexes(5,1,1,headers.length).format.font.bold=true;s.getRangeByIndexes(5,1,1,headers.length).format.horizontalAlignment='center';for(let j=0;j<headers.length;j++)s.getRangeByIndexes(5,j+1,rows.length+1,1).format.columnWidth=widths[j]??40;s.getRangeByIndexes(5,1,rows.length+1,headers.length).format.autofitRows();s.getRangeByIndexes(0,0,rows.length+6,1).format.columnWidth=2.83203125;s.freezePanes.freezeRows(6);s.freezePanes.freezeColumns(3);return s;}
add('Evidence audit',['Concept ID','Clinical target','Verification status','Definition key','Preferred verified source','Exact locator','Verified source URL','Original source checks','Earlier working definition','Required follow-up','Conflict or correction','Checked date'],audit,[15,32,48,18,35,60,55,85,65,65,65,16]);
const lib=add('Source definitions',['Definition key','Linked SCZC numbers','Source','Section or printed page','Evidence type','Source-grounded concise paraphrase','Source URL'],definitions.map(r=>[...r,registry[r[0][0]][0]]),[17,20,36,65,25,65,60]);
const guide=wb.worksheets.getItem('Scoring guide');guide.getRange('B22:C25').values=[['Source verification update','2026-12-01'],['Definition status','Read Evidence audit for all 201 rows. Source definitions contains concise verified paraphrases, not verbatim quotations. Components and mentions are not standalone definitions.'],['Page convention','WHO locators use printed book pages, not PDF viewer page numbers. EPA and Canadian locators use named sections/boxes.'],['Scoring after source review','Model and user scores copied unchanged. Source changes can require a fresh matching assessment; earlier scores are not validated by this audit.']];guide.getRange('B22:C25').format.font={name:'Helvetica Neue',size:10};guide.getRange('B22:C25').format.wrapText=true;guide.getRange('B22:C25').format.autofitRows();
wb.recalculate();const dir=new URL('source_checked_review/',import.meta.url);await fs.mkdir(dir,{recursive:true});await(await SpreadsheetFile.exportXlsx(wb)).save(fileURLToPath(new URL('Schizophrenia_All_201_Mappings_Source_Checked.xlsx',dir)));
for(const [name,range,key] of [['Evidence audit','B6:G10','audit'],['Source definitions','B6:H11','sources'],['All mappings','B6:G9','definitions'],['Scoring guide','B22:C25','guide']]){const b=await wb.render({sheetName:name,range,scale:1,format:'png'});await fs.writeFile(new URL(key+'.png',dir),new Uint8Array(await b.arrayBuffer()));}
console.log(JSON.stringify({total:201,sourceSupportedRows:verified,components:component,individualDefinitionOrDescription:verified-component,exactPassagePending:pending,otherRows:201-verified-pending}));
