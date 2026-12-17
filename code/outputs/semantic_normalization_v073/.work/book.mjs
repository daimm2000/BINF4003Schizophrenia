import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const [data,categories,ledger,notes]=JSON.parse(fs.readFileSync('data.json')),w=Workbook.create()
const font=(color='#20374B',bold=false,size=10)=>({name:'Helvetica Neue',size,color,bold})
for (const n of Object.keys(data))w.worksheets.add(n)
for(const [idx,[n,[title,widths,a]]] of Object.entries(data).entries()){
 const s=w.worksheets.getItem(n),sum=idx===0,m=widths.length,rg=(r,c,h=1,l=1)=>s.getRangeByIndexes(r-1,c-1,h,l)
 s.showGridLines=false;s.getRange('A1').format.columnWidth=2.83203125

 widths.forEach((x,j)=>rg(5,j+2).format.columnWidth=x)
 rg(2,2).values=[[title]];let b=rg(2,2,1,widths.length);b.format.font=font('#233B50',true,14);b.format.rowHeight=25;b.format.borders={bottom:{style:'thin',color:'#336B87'}}
 rg(3,2).values=[[n]];rg(3,2).format.font=font('#336B87')
 function line(i,j,k,msg,color='#E2EEF3',strong=true){let r=rg(i,j,1,k);if(k>1)r.merge();r.values=[[msg]];r.format.fill=color;r.format.font=font('#233B50',strong);r.format.wrapText=true;r.format.verticalAlignment='center';return r}
 function build(i,v,id){
  const l=v[0].length
  let z=rg(i,2,v.length,l);z.values=v
  if(!sum || id===100){let table=s.tables.add(z,true,'Review'+id);table.style='TableStyleLight1';table.showBandedRows=false}
  z.format.font=font();z.format.wrapText=true;z.format.verticalAlignment='center'
  v.forEach((r,h)=>{
   let row=rg(i+h,2,1,l)
   if(h%2===0&&h>0)row.format.fill='#F0F5F8'
   let lines=Math.max(...r.map((x,j)=>String(x??'').split('\n').reduce((a,t)=>a+Math.max(1,Math.ceil(t.length/(widths[j]*.82))),0)))
   row.format.rowHeight=h?Math.min(407,Math.max(sum?25:32,lines*15+7)):40
  })
  let head=rg(i,2,1,l);head.format.fill='#233B50';head.format.font=font('#FFFFFF',true);head.format.horizontalAlignment='center'
 }
 build(5,a,idx)
 if(sum){
  rg(6,4,9).setNumberFormat('0.00%')
  rg(14,2,1,5).format.fill='#D8E7ED';rg(14,2,1,5).format.font=font('#233B50',true)
  line(16,2,5,'126 normalized concepts across four categories').format.rowHeight=27
  build(17,categories,90)
  line(23,2,5,'How to interpret the counts and evidence').format.rowHeight=26
  notes.forEach((x,j)=>line(24+j,2,5,x,j%2?'#F0F5F8':'#FFFFFF',false).format.rowHeight=45)
  line(35,2,5,'Scope ledger    All 405 entries').format.rowHeight=27
  build(36,ledger,100)
  s.tabColor='#233B50'
 }else{
  s.freezePanes.freezeRows(5)
  let review=a[0].indexOf('Human reviewer decision')
  if(review>=0&&![3,4,5].includes(idx)){
   let rr=rg(6,review+2,a.length-1);rr.format.fill='#FFF3D9'
   rr.dataValidation={rule:{type:'list',values:['Accept','Revise','Defer','Reject']}}
  }
  if([1,2,10,13].includes(idx))s.tabColor='#336B87'
  if(idx===1||idx===2||idx===8){rg(6,2,a.length-1).format.font=font('#175B72',true)}
  if(idx===12)rg(6,2,1,m).format.fill='#FCE8C5'
 }
}
w.recalculate()
console.log((await w.inspect({kind:'region',sheetId:'Summary',range:'B5:F7',maxChars:230})).ndjson)
await(await SpreadsheetFile.exportXlsx(w)).save('base.xlsx')
for(let n of Object.keys(data)){let pic=await w.render({sheetName:n,range:n==='Summary'?'A1:F21':'A1:H7',scale:.55,format:'png'});fs.writeFileSync(n+'.png',new Uint8Array(await pic.arrayBuffer()))}
