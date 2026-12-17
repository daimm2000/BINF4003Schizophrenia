import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
import fs from 'node:fs';
const w=Workbook.create(),data=JSON.parse(fs.readFileSync('sheets.json'));
data.Protocol=[['Topic','Definition'],['A','All active HPO concepts. Candidate retrieval used labels, synonyms and definitions across 19,894 terms.'],['B','Same HPO plus 92 local concepts. Retain suitable HPO codes and allow one primary code per finding.'],['Primary','Affirmed including historical and improving, excluding scope-review records. Definition-check flags remain in the primary set.'],['Full','Captures the target clinical distinction at the stated granularity, not all details of the source narrative. Provisional judgment only.'],['Partial','Code conveys part of the observation. Preserve the rest in text.'],['Uncoded','No supported selection in this pass. This is not proof that no suitable term exists.'],['Evidence','Rows may repeat a patient finding across different passages or time points. Absence and uncertainty are not patient positives.'],['Sources','17 reports with local article text. SCZ20-06, 17 and 18 are excerpt-only. Article IDs follow the historical Markdown inventory.'],['Review','Check source passages, candidate definitions and disputed choices before scoring. One shared reviewer, no independent judges.'],['Candidates','Search suggestions, not verified alternatives. The search log preserves the top 80 per route when available.']];
for(const [name,d] of Object.entries(data)){
 let s=w.worksheets.add(name),n=d.length,m=d[0].length;
 let box=(r,c,h,b)=>s.getRangeByIndexes(r,c,h,b);
 s.showGridLines=false;box(0,0,1,1).format.columnWidth=2.83;
 let title=box(1,1,1,Math.min(m,6));title.merge();title.values=[['SCHIZOPHRENIA    /    '+name.toUpperCase()]];
 title.format={fill:'#113750',font:{bold:true,size:14,color:'#FFFFFF'},rowHeight:32};
 let all=box(3,1,n,m);all.values=d;all.format={font:{size:10,name:'Helvetica Neue',color:'#15364A'},verticalAlignment:'center',wrapText:true};
 const widths=d[0].map((k,i)=>name==='Summary'?(i?106:210):name==='Protocol'?(i?720:165):['evidence','retrieved','title','text','rationale','lesson','decision'].includes(k)?445:['finding','section','HPO_label','combined_label','label','url','check','doi','journal'].includes(k)?235:140);
 widths.forEach((width,i)=>box(3,i+1,1,1).format.columnWidthPx=width);
 for(let i=1;i<n;i++){
 let row=box(3+i,1,1,m);
 if(i%2)row.format.fill='#EDF5F6';
 row.format.rowHeight=Math.max(24,Math.max(...d[i].map((v,j)=>Math.ceil(String(v??'').length*7.5/(widths[j]-12))))*14+9);
 }
 box(3,1,1,m).format={fill:'#096F70',font:{bold:true,color:'#FFFFFF',size:10},rowHeight:28,wrapText:true};
 s.freezePanes.freezeRows(4);
 if(name==='Summary'){box(4,1,1,m).format.font.bold=true;box(2,1,1,10).merge();box(2,1,1,10).values=[['A   HPO only      /      B   HPO + local      •      Provisional observation counts. See Protocol for denominators.']]}
}
await (await SpreadsheetFile.exportXlsx(w)).save('Schizophrenia_Comparative_Annotation_v10.xlsx')
