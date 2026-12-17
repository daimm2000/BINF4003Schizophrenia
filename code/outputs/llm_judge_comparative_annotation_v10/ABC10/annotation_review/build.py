import json,csv,html,re,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def read(file):return json.load(open(file))
def lines(f):return {x['item_id']:x for x in map(json.loads,open('../'+f+'.jsonl'))}
p=lines('judge_inputs');k=lines('private_key_DO_NOT_SEND')
rows={x['id']:x for x in read('../../../comparative_case_annotation_v10/paired_comparison.json')}
cases={};notes={}
for l in open('notes.txt'):
 if l.startswith('O'):
  i,act,n=l.strip().split(' ',2);notes[i]=(act,n)
 else:
  s,*a=l.strip().split('|');cases[s]=a
e=html.escape
h=['''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>病例标注复核 · ABC10</title><style>
*{box-sizing:border-box}body{background:#f1f5f6;color:#142f42;font:16px/1.65 -apple-system,BlinkMacSystemFont,Arial,sans-serif;margin:auto;max-width:1240px;padding:2%}h1,h2,h3{line-height:1.35}a{color:#006f69}nav{position:sticky;top:0;background:#142f42;padding:10px;z-index:2;border-radius:8px}nav a{color:white;text-decoration:none;padding:0 1.4%}section{background:white;border:1px solid #cedee2;border-radius:14px;margin:28px 0;padding:3%;scroll-margin-top:88px}blockquote{margin:0;background:#f0f6f7;padding:18px;border-left:4px solid #087c74;font:17px/1.6 Georgia,serif}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:9px;vertical-align:top;text-align:left;border-bottom:1px solid #d8e3e8}th{background:#19394c;color:white}small{color:#526775}b,strong{color:#086860}details{border-bottom:1px solid #cddde2;padding:10px 0}summary,button{cursor:pointer;font-weight:600}button{padding:6px;border:0;border-radius:5px}article{padding:12px 0}aside{background:#fff4df;padding:14px;margin:12px 0}.change{background:#eaf8f3}.scroll{overflow:auto}td p{margin:0 0 6px}td:nth-child(1){min-width:96px}.obs td{min-width:142px}.obs td:last-child{width:35%}.why td{width:50%;min-width:280px}.why{font-size:15px}code{white-space:nowrap}summary{color:#164d68}h4{margin:13px 0 2px}@media print{nav,button{display:none}section{break-before:page}body{padding:0}tr{break-inside:avoid}.scroll{overflow:visible}td{min-width:0!important}.obs td{min-width:0}table{font-size:10px!important}}</style>
<small> BINF G4003　 /　 ABC10　 /　 CASE REVIEW </small><h1>10 个病例段落的标注复核</h1>
<p>43 条共同观察 · 20 份标注 · 40 份模型评价 · 160 条评分理由。H 为 HPO，E 为 HPO + Local。分数属于整段，逐条建议由本次复核提出，未改动原始标注。绿色行表示编码改变，空码不等于症状缺失。原文含敏感病例内容，仅供项目审核。</p>
<p>C1 证据支持　 C2 可选词表内的特异性　 C3 语境保真　 C4 信息保留。两位模型只在 04 同时提高 C4。03、15 同码但候选范围不同。请先独立复核原文与编码再展开模型理由，避免受分数影响。T 编号仅在本段有效。</p>
<nav>'''+''.join(f'<a href="#p{i}">{i}</a>' for i in cases)+'''<button onclick="document.querySelectorAll('details').forEach(d=>d.open=true)">展开全部</button> <button onclick="document.querySelectorAll('details').forEach(d=>d.open=false)">收起</button></nav>''']
work=[];tot=0
for num,(title,priority,review,extra) in cases.items():
 arms={x['arm']:i for i,x in k.items() if x['task']=='C' and x['target'][6:8]==num}
 ids=[arms['HPO'],arms['Extended']];a,b=[p[i]['data'] for i in ids];key=k[ids[0]];pid=key['target']
 assert a['passages']==b['passages'] and a['comparison_catalog']==b['comparison_catalog'] and key['observation_ids']==k[ids[1]]['observation_ids']
 src=a['passages'][0]['text'];pmid=read('../../../comparative_case_annotation_v10/source_paragraphs.json')[pid];assert src==pmid['text']
 paper=next(x for x in read('../../../comparative_case_annotation_v10/articles.json') if x['id']==pid[:8])
 h.append(f'<section id="p{num}"><small>{priority}　·　{pid}　·　<a href="{paper["url"]}">PMID {paper["pmid"]}</a>　·　{e(pmid["section"])}</small><h2>{num}　{title}</h2><blockquote>{e(src)}</blockquote><h3>两组标注与逐条建议</h3><div class="scroll"><table class="obs"><tr><th>观察 / 语境</th><th>HPO</th><th>HPO + Local</th><th>建议与待核问题</th></tr>')
 for idx,oid in enumerate(key['observation_ids']):
  x=rows[oid];act,note=notes[oid];r=a['annotations'][idx];v=b['annotations'][idx]
  assert r['evidence_span'] in src and key['lookup'].get(r['code'])==x['HPO'] and k[ids[1]]['lookup'].get(v['code'])==x['combined']
  assert {t:r[t] for t in r if t!='code'}=={t:v[t] for t in v if t!='code'}
  def cell(c,l,ref):return ('<code>'+str(x[c])+'</code> · '+ref+'<br>'+e(x[l])) if ref else '— 未编码'
  cls='change' if r['code']!=v['code'] else ''
  h.append(f'''<tr class="{cls}"><td><b>{idx+1} · {oid}</b><br>{e(r['finding'])}<br><small>{r['assertion']} / {r['time']} / {r['attribution']}</small></td><td>{cell('HPO','HPO_label',r['code'])}</td><td>{cell('combined','combined_label',v['code'])}</td><td><strong>{act}</strong>　{note}<details><summary>证据句</summary>{e(r['evidence_span'])}</details></td></tr>''')
  work.append([priority,pid,oid,r['finding'],r['evidence_span'],x['HPO'],x['combined'],act,note])
 work.append([priority,pid,'REVIEW-'+num,'Paragraph review',src,None,None,'补查',extra])
 h.append('</table></div><aside>'+extra+'</aside><h3>评分对照</h3><table><tr><th>模型 / 组别</th><th>C1</th><th>C2</th><th>C3</th><th>C4</th><th>过推 / 重复</th></tr>')
 results={}
 for m in ['gpt','claude']:
  for i in ids:
   z=read('../runs/'+m+'/'+i+'.result.json');assert z['packet_sha256']==p[i]['packet_sha256']
   z=z['judgment'];results[m,i]=z
   h.append('<tr><td>'+m.upper()+' / '+k[i]['arm']+' · '+i+'</td>'+''.join('<td>'+str(y['score'])+'</td>' for y in sorted(z['assessments'],key=lambda v:v['criterion']))+f"<td>{z['unsupported_inference']} / {z['redundant_annotation']}</td></tr>")
 h.append('</table><p><b>复核判断</b>　'+review+'</p><details><summary>实际候选词、定义与 C2 可选范围</summary>')
 for t in a['comparison_catalog']:
  q=t['term'];h.append(f"<p><b>{q} · {key['lookup'][q]} · {e(t['label'])}</b>　{'两组可用' if q in a['permitted_for_C2'] else '仅扩展组可用'}<br>{e(t['definition'])}<br><small>Parents · {e(', '.join(t['parents']))}</small></p>")
 h.append('</details>')
 for c,label in enumerate(['证据支持','特异性','语境','信息保留','其他问题、反例及遗漏'],1):
  h.append(f'<details><summary>{"C"+str(c) if c<5 else ""}　{label} · 两模型完整英文理由</summary><div class="scroll"><table class="why"><tr><th>HPO</th><th>HPO + Local</th></tr>')
  for m in ['gpt','claude']:
   h.append('<tr>')
   for i in ids:
    z=results[m,i];h.append('<td><b>'+m.upper()+'</b>　')
    if c<5:
     y=next(y for y in z['assessments'] if y['criterion']=='C'+str(c));tot+=1
     h.append(f"{y['score']} / 5<p>{e(y['rationale'])}</p>"+('<small>Suggested revision · '+e(y['suggested_revision'])+'</small>' if y['suggested_revision'] else ''))
    else:
     for field in ['critical_issues','counterexample','possible_omissions','unrepresentable_distinctions']:
      if z[field]:h.append('<h4>'+field+'</h4>'+e(' | '.join(z[field]) if isinstance(z[field],list) else z[field]))
    h.append('</td>')
   h.append('</tr>')
  h.append('</table></div></details>')
 h.append('</section>')
assert tot==160 and len(work)==53 and len(notes)==43
Path('Annotation_review.html').write_text(''.join(h)+'</html>')
with open('Audit_queue.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('Priority Paragraph Original_ID Finding Evidence HPO Extended Proposed_action Review_note Independent_decision Scope Event_ID Assertion Time Certainty Attribution Revised_HPO Revised_Extended Evidence_basis Reviewer'.split())
 for row in work:w.writerow(row+['']*11)
print('verified',tot,len(work))
