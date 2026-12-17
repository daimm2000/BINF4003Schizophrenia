import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const [data,ledger,counts,notes]=JSON.parse(fs.readFileSync('data.json')),w=Workbook.create()
const font=(color='#20374B',bold=false,size=10)=>({name:'Helvetica Neue',size,color,bold})
for (const n of Object.keys(data))w.worksheets.add(n)
for(const [idx,[n,[title,widths,a]]] of Object.entries(data).entries()){
 const s=w.worksheets.getItem(n),sum=idx===0,m=widths.length,rg=(r,c,h=1,l=1)=>s.getRangeByIndexes(r-1,c-1,h,l)
 s.showGridLines=false;s.getRange('A1').format.columnWidth=2.83203125
 if(idx===11)widths.push(18,18)
 widths.forEach((x,j)=>rg(5,j+2).format.columnWidth=x)
 rg(2,2).values=[[title]];let b=rg(2,2,1,widths.length);b.format.font=font('#233B50',true,14);b.format.rowHeight=25;b.format.borders={bottom:{style:'thin',color:'#336B87'}}
 rg(3,2).values=[[n]];rg(3,2).format.font=font('#336B87')
 function line(i,j,k,msg,color='#E2EEF3',strong=true){let r=rg(i,j,1,k);if(k>1)r.merge();r.values=[[msg]];r.format.fill=color;r.format.font=font('#233B50',strong);r.format.wrapText=true;r.format.verticalAlignment='center';return r}
 function build(i,v,id){
  const l=v[0].length
  let z=rg(i,2,v.length,l);z.values=v
  if(!sum){let table=s.tables.add(z,true,'Review'+id);table.style='TableStyleLight1';table.showBandedRows=false}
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
  for(let j of [6,8])rg(6,j,9).setNumberFormat('0.00%')
  rg(14,2,1,8).format.fill='#D8E7ED';rg(14,2,1,8).format.font=font('#233B50',true)
  line(16,2,8,'Evidence coverage and review outcomes','#D8E7ED').format.rowHeight=28
  counts.forEach(([x,y,z],j)=>{const color=j%2?'#F0F5F8':'#FFFFFF';line(17+j,2,2,x,color);line(17+j,4,2,y,color);line(17+j,6,4,z,color,false).format.rowHeight=45})
  line(31,2,8,'Reading the evidence tables','#D8E7ED').format.rowHeight=26
  notes.forEach((x,j)=>line(32+j,2,8,x,j%2?'#F0F5F8':'#FFFFFF',false).format.rowHeight=34)
  s.tabColor='#233B50'
 }else{
  s.freezePanes.freezeRows(5)
  if(a[0].length===25){
   rg(6,7,a.length-1,2).format.horizontalAlignment='center'
   rg(6,8,a.length-1).format.font=font('#18586B',true)
   for(let j=1;j<a.length;j++)if(a[j][5]!==a[j][6])rg(j+5,8).format.fill='#FBE4BB'
   if(idx===1){rg(6,13,277).format.fill='#FFF2D4';rg(6,13,277).dataValidation={rule:{type:'list',values:['Retain','Further review','Exclude','Separate']}}}
  }
  if(idx===11){line(26,2,10,'Scope ledger    All 405 original entries and source record IDs').format.rowHeight=30;build(27,ledger,100)}
  if(idx===6||idx===8)rg(6,a[0].length+1,a.length-1).format.fill='#FFF2D4'
  if([1,6,10].includes(idx))s.tabColor='#336B87'
 }
}
w.recalculate()
console.log((await w.inspect({kind:'region',sheetId:'Summary',range:'B5:I7',maxChars:230})).ndjson)
await(await SpreadsheetFile.exportXlsx(w)).save('base.xlsx')
for(let n of Object.keys(data)){let pic=await w.render({sheetName:n,range:n==='Summary'?'A1:I16':'A1:H7',scale:.55,format:'png'});fs.writeFileSync(n+'.png',new Uint8Array(await pic.arrayBuffer()))}
