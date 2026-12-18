"""Run from repository root. Optional argument: private paired_comparison.json to refresh the public CSV."""
import csv,json,re,sys
from pathlib import Path
from html import escape as h
def read(p):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
file='annotations/annotations.csv'
if len(sys.argv)>1:
 papers=dict((k,(url,title)) for k,url,title in re.findall(r'\{(SCZ20-\d+)\} \\href\{([^}]+)\}\{([^}]+)\}',Path('Latex/appendix_cases.tex').read_text()))
 grades={i['id']:i for i in read('analysis/coverage.csv')}
 reviews={i['id']:i for i in read('analysis/review_18.csv')}
 nodes={i['id']:i['name'] for i in read('taxonomy/taxonomy_nodes.csv')}
 data=[]
 for i in json.load(open(sys.argv[1])):
  k=i['id'];g=grades.get(k,{})
  u,title=papers[i['article']]
  assert i['taxonomy'] in nodes and i['source'].startswith(i['article']+':')
  if k in reviews:assert reviews[k]['code']==i['taxonomy'] and reviews[k]['grade']==g['Extended']
  if g:assert g['HPO']==i['hpo_grade'] and (not i['taxonomy_grade'] or g['Extended']==i['taxonomy_grade'])
  data.append(dict(paper=i['article'],title=title,pubmed=u,paragraph=i['source'],observation=k,context=i['context_ids'],dimension=i['dimension'],role=i['role'],status=i['assertion'],finding=i['finding'],hpo_id=i['hpo'],hpo_term=i['hpo_label'] if i['hpo'] else '',extended_id=i['taxonomy'],extended_term=nodes[i['taxonomy']],coding_reason=i['rationale'],review_note=reviews.get(k,{}).get('reason',''),hpo_grade=g.get('HPO',''),extended_grade=g.get('Extended','')))
 with open(file,'w',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(sorted(data,key=lambda i:(i['paper'],i['paragraph'],i['observation'])))
data=read(file)
papers={r['paper']:r for r in data}
assert len(papers)==20 and len(set(i['paragraph'] for i in data))==75 and len(set(i['observation'] for i in data))==len(data)==216
assert sum(bool(i['review_note']) for i in data)==18 and all(i['coding_reason'] for i in data)
assert [sum(bool(i['extended_grade']) for i in data),sum(i['hpo_grade']=='F' for i in data),sum(i['extended_grade']=='F' for i in data)]==[152,98,134]
byid={r['observation']:r for r in data}
examples=read('annotations/examples.csv')
assert len(examples)==len(set(byid[i['id']]['paper'] for i in examples))==10
assert sum(r['extended_grade']=='F' and r['hpo_grade']!='F' for r in data)==36
page='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Selected annotation examples | Schizophrenia taxonomy</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1260px;padding:24px 3%;color:#1a3239;font:15px/1.5 Arial,sans-serif}a{color:#006960}h1{letter-spacing:-1px;margin:24px 0 0;font-size:32px}p{max-width:85ch}nav{display:flex;gap:9px;flex-wrap:wrap;background:#edf5f3;padding:12px;position:sticky;top:0;z-index:2}input,select,button{padding:9px;font:inherit;min-width:0;border:1px solid #bdd1cb;border-radius:5px;background:white;max-width:100%}input{flex:1;min-width:160px}h2{font-size:18px;margin:28px 0 12px}h3{background:#203a44;color:white;padding:8px 12px;font-size:14px;margin:18px 0 0}article{display:grid;grid-template-columns:24% 20% 20% 36%;border:1px solid #dae4e2;border-top:none}article div{padding:12px;overflow-wrap:anywhere}article div:nth-child(3){background:#f1f8f6}small,b{display:block}small{font-size:12px;color:#536b72;margin:5px 0}b{font-size:11px;letter-spacing:1px;color:#006960;text-transform:uppercase;margin-bottom:5px}[hidden]{display:none}#count{display:block;margin:10px 0;color:#006960;font-weight:bold}em{font-style:normal;color:#735298;font-weight:bold} @media(max-width:760px){article{grid-template-columns:50% 50%}article div:first-child,article div:last-child{grid-column:1/-1}nav{position:static}}
blockquote{margin:0;padding:18px;background:#f1f6f6;font:18px/1.5 Georgia,serif}mark{background:#f9e6a7;color:inherit}main{margin:36px 0}h2{font-size:16px}main h2 a{font-weight:400}article div:first-child{background:#fafafa}body{max-width:1100px}nav{position:static}section{border:1px solid #dce6e5;padding:15px;border-radius:10px}strong{color:#006960}</style><a href="../">← Circular taxonomy</a> &nbsp; · &nbsp; <a href="https://github.com/daimm2000/BINF4003Schizophrenia/blob/main/annotations/annotations.csv">View CSV on GitHub</a>
<h1>Ten selected annotation examples</h1>
<p>We chose these examples from ten published reports to illustrate where the integrated taxonomy captured a symptom detail that the selected HPO code missed. All ten favor the integrated taxonomy by design. They do not estimate how often it performed better.</p>
<section><b>How the examples relate to the study</b>
<p>Of 216 observations, 152 described affirmed or historical symptoms. In our preliminary review, both vocabularies fully represented 98 of those observations. The integrated taxonomy fully represented another 36, for a total of 134. Neither fully represented the remaining 18.</p>
<strong>Full HPO 98/152 (64.5%) &nbsp; · &nbsp; Integrated taxonomy 134/152 (88.2%)</strong>
<p>We rated whether the code captured the key symptom feature. These ratings are separate from the language models’ paragraph scores. Each quotation is a short excerpt. Passage IDs refer to our extraction.</p>
<a href="https://github.com/daimm2000/BINF4003Schizophrenia/blob/main/annotations/annotations.csv">All 216 observations and coding reasons</a></section>
<nav><select id="jump" aria-label="Jump to example" onchange="if(this.value) location.hash=this.value"><option value="">Jump to an example</option>'''
for j,r in enumerate(examples,1):
 page+=f'<option value="{r["id"]}">{j}. {h(byid[r["id"]]["extended_term"])}</option>'
page+='</select></nav>'
for j,r in enumerate(examples,1):
 i={k:h(v) for k,v in byid[r['id']].items()}
 assert i['extended_grade']=='F' and i['hpo_grade'] in ('P','U')
 word=h(r['highlight']);quote=h(r['excerpt']).replace(word,'<mark>'+word+'</mark>',1)
 page+=f'''<main id="{r['id']}"><b>Example {j:02} / 10 · {i['dimension']} symptom</b><h2>{i['extended_term']} · <a href="{i['pubmed']}" target="_blank" rel="noopener">{i['title']}</a></h2><h3>{i['paragraph']} · {i['observation']} · {i['status']}</h3><blockquote>“{quote}”</blockquote><article><div><b>Finding</b>{i['finding']}</div>'''
 for a,label in [('hpo','Full HPO'),('extended','Integrated taxonomy')]:
  grade={'F':'Full','P':'Partial','U':'Uncoded'}[i[a+'_grade']]
  page+=f"""<div><b>{label}</b>{i[a+'_term'] or 'No code assigned'}<small>{i[a+'_id']}</small><em>{grade}</em></div>"""
 page+='<div><b>Why the ratings differ</b>'+h(r['explanation'])+'</div></article><a href="#jump">Back to examples ↑</a></main>'
page+='</body></html>'
out=Path('docs/annotations/index.html');out.parent.mkdir(exist_ok=True);out.write_text(page)
