import {Workbook,SpreadsheetFile} from '@oai/artifact-tool'
import fs from 'node:fs'
const w=Workbook.create(),data=JSON.parse(fs.readFileSync('data.json'))
for(const [name,[title,widths,a]] of Object.entries(data)){
 let s=w.worksheets.add(name),n=a.length,m=widths.length,rg=(r,c,h,l)=>s.getRangeByIndexes(r-1,c-1,h,l)
 s.showGridLines=false
 s.getRange('A1').format.columnWidth=2.83203125
 let body=rg(5,2,n,m)
 body.values=a
 let table=s.tables.add(body,true,'Data_'+name.replaceAll(' ','_'))
 table.style='TableStyleLight1'
 body.format.font={name:'Helvetica Neue',size:10,color:'#233B50'}
 body.format.wrapText=true
 body.format.verticalAlignment='center'
 widths.forEach((v,i)=>rg(5,i+2,n,1).format.columnWidth=v)
 a.forEach((r,i)=>{
 let lines=Math.max(...r.map((x,j)=>String(x).split('\n').reduce((t,l)=>t+Math.max(1,Math.ceil(l.length/(widths[j]*.78))),0)))
 rg(5+i,2,1,m).format.rowHeight=i===0?32:Math.min(398,lines===1?18:lines*16+6)
 })
 let head=rg(5,2,1,m)
 head.format.fill='#233B50'
 head.format.font={name:'Helvetica Neue',size:10,bold:true,color:'#FFFFFF'}
 head.format.horizontalAlignment='center'
 s.getRange('B2').values=[[title]]
 s.getRange('B3').values=[[name]]
 s.getRange('B3').format.font={name:'Helvetica Neue',size:10,color:'#336B87'}
 let top=rg(2,2,1,m)
 top.format.font={name:'Helvetica Neue',size:14,bold:true,color:'#233B50'}
 top.format.rowHeight=25
 top.format.borders={bottom:{style:'thin',color:'#336B87'}}
 s.freezePanes.freezeRows(5)
}
w.recalculate()
console.log((await w.inspect({kind:'region',sheetId:'Inventory',range:'B5:D6',maxChars:300})).ndjson)
await(await SpreadsheetFile.exportXlsx(w)).save('../Schizophrenia_v07.xlsx')
for(let name of Object.keys(data)){let pic=await w.render({sheetName:name,range:'A1:G7',scale:.55,format:'png'});fs.writeFileSync(name+'.png',new Uint8Array(await pic.arrayBuffer()))}
