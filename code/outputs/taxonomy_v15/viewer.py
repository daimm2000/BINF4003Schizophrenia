import json,html,collections
j=json.load(open('Clinical_focus_v15.json')); N={x['id']:x for x in j['nodes']};links=collections.defaultdict(list);esc=html.escape
for x in j['edges']:
 if x['relation'] in ('is_a','browse_under'):links[x['object']].append((x['subject'],x['relation']))
def tree(k,rel=''):
 x=N[k];origin=x['origin'];kids=sorted(links[k],key=lambda y:N[y[0]]['name'])
 tag='details' if kids else 'div';row='summary' if kids else 'span'
 meta=' • '.join(str(z) for z in [x['dimension'],x['role'] if x['dimension'] else '',x['local_id'] if origin=='HPO' else ''] if z)
 note=''.join('<p><b>'+a+'</b> '+esc(x[b])+'</p>' for a,b in [('HPO','official_definition'),('Local','local_definition'),('Source','source')] if x[b])
 return f'<{tag} class="item {origin} {"nav" if rel=="browse_under" else ""}" open><{row}><i>{k}</i> {esc(x["name"])} <small>{esc(meta)}</small></{row}>'+('<details class="definition"><summary>Definitions</summary>'+note+'</details>' if note else '')+''.join(tree(*y) for y in kids)+f'</{tag}>'
groups = '<h2>Retrieval groups · member_of only</h2>'
for group in ('C002','C003'):
 members = sorted((N[e['subject']] for e in j['edges'] if e['relation']=='member_of' and e['object']==group),key=lambda n:n['name'])
 groups += f'<details class="item"><summary>{group} · {N[group]["name"]} ({len(members)})</summary>'
 for member in members:
  groups += f'<div class="item"><span>{member["id"]} · {esc(member["name"])} · {member["role"]}</span></div>'
 groups += '</details>'
open('Hierarchy_v15.html','w').write('''<!doctype html><meta charset=utf-8><title>Schizophrenia | Clinical hierarchy 1.5</title><style>body{margin:28px auto;max-width:1150px;font:15px/1.5 system-ui;color:#162f48;padding:0 20px}header{position:sticky;top:0;background:white;border-bottom:2px solid #193551;padding:10px 0;z-index:1}h1{font-size:24px;margin:0}summary{cursor:pointer}i{font:13px monospace;border-radius:4px;background:#e2ebf0;padding:3px 6px}.HPO>summary i,.HPO>span i{background:#ccf2eb;color:#005c52}.Local>summary i,.Local>span i{background:#ffe9cd;color:#734416}.item{margin:10px 0 4px 22px;padding-left:14px;border-left:2px solid #d2dfe6}.nav{border-left:2px dashed #8666ad}small,.definition{color:#556b7c;font-size:12px}.definition{margin-left:18px}p{max-width:800px}input,button{padding:7px;margin-right:10px}button{cursor:pointer}</style><header><h1>Schizophrenia · Clinical hierarchy 1.5</h1>59 HPO IDs in teal · 84 local IDs in amber · 143 clinical IDs · Multiple parents may repeat a term<br>Solid lines indicate is_a. Dashed lines show navigation only. Select Definitions for definitions and provenance.<br><input placeholder="Find name or ID" oninput="filterTree(this.value)"><button onclick="expand(true)">Expand</button><button onclick="expand(false)">Collapse</button></header>'''+tree('O00')+groups+'''<script>const items=[...document.querySelectorAll('.item')];function expand(on){for(const x of items)x.open=on||x===items[0]}function filterTree(s){expand(true);for(const x of items.slice().reverse())x.hidden=!!s&&!x.firstElementChild.textContent.toLowerCase().includes(s.toLowerCase())&&![...x.children].some(y=>y.classList.contains('item')&&!y.hidden)}</script>''')
