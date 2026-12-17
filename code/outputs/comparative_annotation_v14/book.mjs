import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const w=Workbook.create(),T=JSON.parse(fs.readFileSync('workbook_data.json'))
for(const [title,a] of Object.entries(T)){
 const s=w.worksheets.add(title),n=a.length,m=a[0].length
 const r=(i,j,h=1,k=1)=>s.getRangeByIndexes(i,j,h,k)
 s.showGridLines=false
 r(0,0).format.columnWidth=2.83
 let t=r(1,1,1,Math.min(m,5));t.merge();t.values=[['SCHIZOPHRENIA     /     COMPARATIVE ANNOTATION 1.4      •      '+title.toUpperCase()]]
 t.format={fill:'#14344B',font:{bold:true,color:'#FFFFFF',size:14},rowHeight:33}
 let widths=a[0].map((z,i)=>title=='Summary'?[260,110,80,95,95,95,95,95,95][i]:/text|evidence|title|definition|rationale|basis|reason|Boundary|rule|Meaning|Applicability|Evidence IDs|Source Locations|Interpretation|restriction|wording|Rule|Source key|explanation|Withhold|Alternative|Additional|Question$|Paths|Permitted|inference|result/i.test(z)?355:/term|name|label|Role|Finding|Child|Parent$|hit|Decision|Construct$|Source References|evidence|Source observations/i.test(z)?220:115)
 let full=r(3,1,n,m);full.values=a;full.format={font:{name:'Helvetica Neue',size:10,color:'#17364A'},verticalAlignment:'center',wrapText:true}
 widths.forEach((v,j)=>r(3,j+1).format.columnWidthPx=v)
 for(let i=1;i<n;i++){
 let row=r(3+i,1,1,m)
 if(i%2)row.format.fill='#EFF6F7'
 let lines=Math.max(...a[i].map((x,j)=>String(x??'').split('\n').reduce((a,y)=>a+Math.max(1,Math.ceil(y.length*7.6/(widths[j]-14))),0)))
 row.format.rowHeight=Math.min(400,Math.max(29,lines*14+9))
 }
 r(3,1,1,m).format={fill:'#086B68',font:{bold:true,size:10,color:'#FFFFFF'},rowHeight:34,wrapText:true}
 s.freezePanes.freezeRows(4);s.freezePanes.freezeColumns(2)
 if(title!=='Summary')s.tables.add(full,true).style='TableStyleLight1'
}
await(await SpreadsheetFile.exportXlsx(w)).save('Comparative_Annotation_v14.xlsx')
