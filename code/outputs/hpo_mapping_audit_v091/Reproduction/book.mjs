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
 rg(3,2).values=[[idx===0?'92 clinical concepts     /     HPO 2026-09-01     /     Independent review pending':idx===2?'HPO relative to clinical meaning     /     Reviewer decisions pending':'HPO alignment     /     v0.9.1     /     '+n]];rg(3,2).format.font=font('#336B87')
 function line(i,j,k,msg,color='#E2EEF3',strong=true){let r=rg(i,j,1,k);if(k>1)r.merge();r.values=[[msg]];r.format.fill=color;r.format.font=font('#233B50',strong);r.format.wrapText=true;r.format.verticalAlignment='center';return r}
 function build(i,v,id){
  const l=v[0].length
  let z=rg(i,2,v.length,l);z.values=v
  if(true){let table=s.tables.add(z,true,'Review'+id);table.style='TableStyleLight1';table.showBandedRows=false}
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
 s.freezePanes.freezeRows(5)
 if(sum){rg(6,5,15,3).setNumberFormat('0.00');s.tabColor='#19384B'}
 if(n==='Coverage Statistics'){a[0].forEach((v,j)=>{if(v.endsWith('%'))rg(6,j+2,a.length-1).setNumberFormat('0.00%')})}
 if(a[0].includes("Human Reviewer Decision")){
  let j=a[0].indexOf('Human Reviewer Decision')
  let rr=rg(6,j+2,a.length-1);rr.format.fill='#FFF3D9'
  rr.dataValidation={rule:{type:'list',values:['Accept','Revise','Defer','Reject']}}
 }
 if([2,7,8,14,20].includes(idx))s.tabColor='#17756F'
 if(idx>=26)s.tabColor='#99ACBA'
}
w.recalculate()
console.log((await w.inspect({kind:'region',sheetId:'Summary',range:'B5:F7',maxChars:230})).ndjson)
await(await SpreadsheetFile.exportXlsx(w)).save('base.xlsx')
for(let n of Object.keys(data).slice(0,3)){let pic=await w.render({sheetName:n,range:n==='Summary'?'A1:H24':'A1:H7',scale:.55,format:'png'});fs.writeFileSync(n+'.png',new Uint8Array(await pic.arrayBuffer()))}
