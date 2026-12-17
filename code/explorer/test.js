const elements={},document={getElementById:k=>elements[k]??={value:k=='mode'?'kind':'nav',setAttribute(){},classList:{remove(){}}},addEventListener(){}},innerWidth=1300;
eval(require('fs').readFileSync('../../docs/index.html','utf8').split('<script>')[1].split('</script>')[0]+`
console.log(visible.length, E.length, plot.innerHTML.match(/class=node/g).length)
for(let k of Object.keys(N))pick(k)
for(let v of ['nav','sub','ind']){links.value=v;draw();console.log(v,plot.innerHTML.match(/<line /g).length)}
q.value='Hallucinations';q.oninput();console.log(res.innerHTML.includes('N028'),res.innerHTML.includes('HP:0000738'))
`)
