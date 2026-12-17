import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const [data,conf]=JSON.parse(fs.readFileSync('data.json')),w=Workbook.create()
const font=(color='#20374B',bold=false,size=10)=>({name:'Helvetica Neue',size,color,bold})
let main='All 405 Filtering Decisions'
for (const n of Object.keys(data))w.worksheets.add(n)
for(const [n,[title,widths,a]] of Object.entries(data)){
 const s=w.worksheets.getItem(n),sum=n==='Summary',src=n==='Source Evidence',m=widths.length,rg=(r,c,h=1,l=1)=>s.getRangeByIndexes(r-1,c-1,h,l)
 if(!src&&!sum){widths[11]=138;widths[12]=76}
 s.showGridLines=false;s.getRange('A1').format.columnWidth=2.83203125
 widths.forEach((x,j)=>rg(5,j+2).format.columnWidth=x)
 rg(2,2).values=[[title]];let b=rg(2,2,1,m);b.format.font=font('#233B50',true,14);b.format.rowHeight=25;b.format.borders={bottom:{style:'thin',color:'#336B87'}}
 rg(3,2).values=[[n]];rg(3,2).format.font=font('#336B87')
 const band=(i,msg,color='#E2EEF3')=>{let r=rg(i,2,1,m);r.merge();r.values=[[msg]];r.format.fill=color;r.format.font=font('#233B50',true);r.format.rowHeight=25;r.format.verticalAlignment='center'}
 function build(i,v,id){
  let z=rg(i,2,v.length,m);z.values=v
  if(!sum){let table=s.tables.add(z,true,'Review'+id);table.style='TableStyleLight1';table.showBandedRows=false}
  z.format.font=font();z.format.wrapText=true;z.format.verticalAlignment='center'
  v.forEach((r,h)=>{
   let row=rg(i+h,2,1,m)
   if(h%2===0&&h>0)row.format.fill='#F1F6F8'
   let lines=Math.max(...r.map((x,j)=>String(x??'').split('\n').reduce((a,l)=>a+Math.max(1,Math.ceil(l.length/(widths[j]*.86))),0)))
   row.format.rowHeight=h?Math.min(405,Math.max(sum?34:30,lines*15+7)):38
  })
  let head=rg(i,2,1,m);head.format.fill='#233B50';head.format.font=font('#FFFFFF',true);head.format.horizontalAlignment='center'
 }
 build(5,a,Object.keys(data).indexOf(n))
 if(sum){
  for(let j of [6,8])rg(6,j,9).setNumberFormat('0.00%')
  rg(14,2,1,7).format.fill='#D8E7ED';rg(14,2,1,7).format.font=font('#233B50',true)
  band(16,'191 retained entries (47.16%)     /     53 for further review     /     128 excluded     /     33 organizational concepts kept separate')
  let notes=[
  'Counts use 405 inventory entries and 612 source records. Each source row has its own classification. Percentages use the full denominator for each column.',
  'A and B identify clinical manifestations and specific symptom domains. C and D identify supportive observations or experiences. H covers broader groupings and diagnoses.',
  'E preserves uncertain relevance. F covers other clinical findings. G covers measurement attributes, scoring and context. Scale membership alone does not decide relevance.',
  'Positive disorganization includes thought, speech and behavior. Catatonic motor signs remain separate from these phenomena. Secondary explanations are assessed in context.',
  'Enter a human decision in column H of All 405 Filtering Decisions. Category views display that response. The original review and its counts remain unchanged.',
  'Source Evidence preserves the supplied wording and citations. A blank excerpt means none was supplied. Context checks clarify existing records without adding or rewriting terms.',
  'Source conflict means source categories differ within one entry. A meaning or scope flag can also appear when categories agree. No entry has been split or merged.']
  notes.forEach((x,j)=>{band(17+j,x,j%2?'#F1F6F8':'#FFFFFF');let rr=rg(17+j,2,1,m);rr.format.font=font();rr.format.wrapText=true;rr.format.rowHeight=33})
  band(25,'Source classification conflicts     /     13 entries with differing source categories     /     17 source records differ from their entry category','#F9E7C5')
  build(26,[['Entry ID','Original terms','Entry category','Source categories','Scope difference','Source row and category','Entry rationale'],...conf],100)
  s.tabColor='#233B50'
 }else{
  s.freezePanes.freezeRows(5)
  const col=src?5:4
  rg(6,col,a.length-1).format.horizontalAlignment='center';rg(6,col,a.length-1).format.font=font('#18586B',true)
  if(n===main){
   rg(6,8,405).format.fill='#FFF2D4'
   rg(6,8,405).dataValidation={rule:{type:'list',values:['Retain','Further review','Exclude','Separate']}}
   s.tabColor='#336B87'
  }
  for(let j=1;j<a.length;j++)if(a[j][src?6:7]==='Yes')rg(5+j,src?8:9).format.fill='#FFE3AE'
 }
}
w.recalculate()
console.log((await w.inspect({kind:'region',sheetId:'Summary',range:'B5:H7',maxChars:360})).ndjson)
await(await SpreadsheetFile.exportXlsx(w)).save('base.xlsx')
for(let n of Object.keys(data)){let pic=await w.render({sheetName:n,range:n==='Summary'?'A1:H16':'A1:H7',scale:.6,format:'png'});fs.writeFileSync(n+'.png',new Uint8Array(await pic.arrayBuffer()))}
