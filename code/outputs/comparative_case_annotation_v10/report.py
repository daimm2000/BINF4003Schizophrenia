from pathlib import Path
import json,hashlib,glob,collections,zipfile
J=lambda x:json.load(open(x+'.json'))
a=J('articles');o=J('shared_observations');r=J('paired_comparison');p=J('source_paragraphs');u=J('hpo_only');v=J('hpo_plus_local');d=J('candidate_reference')
assert len(o)==len(r)==len(u)==len(v)==223
for x,y,z,w in zip(o,r,u,v):
 assert x['id']==y['id']==z['id']==w['id'] and x['evidence'] in p[x['paragraph']]['text']
 assert z['code']==y['HPO'] and w['code']==y['combined']
 assert all(not t or t in d for t in [z['code'],w['code']])
assert len(set(x['id'] for x in r))==len(r)
assert all(t['code']==None or t['code'].startswith('HP:') for t in u)
rows=J('sheets')['Summary'];assert all(sum(x[2:5])==sum(x[5:8])==sum(x[8:])==x[1] for x in rows[1:])
with zipfile.ZipFile(glob.glob('*xlsx')[0]) as z:assert not z.testzip()
with open('Case_inventory_and_results.md','w') as f:
 def say(t):print(t,file=f)
 say('''# Schizophrenia case annotation | Development review

## Methods

We cross-checked the 20 index reports against the ordered article headings in Schizophrenia_20_Case_Mapping_Comparison_v0.2.md and the candidate JSON manifest. We used local case-section paragraphs from 17 reports and accessible excerpts from three. We screened narrative text for patient-specific positive and negative phenomena, indicators and associated findings. Aggregate symptom scores, isolated adverse effects and generic discussion were excluded. The review is selective and may miss findings. A sentence may support multiple observations. Repeat mentions across encounters and evidence sources remain separate. Each locator gives the report number, paragraph number and zero-based sentence index, with separate excerpt identifiers for web sources.

We retained a shared evidence inventory and assigned at most one primary concept to each observation under two vocabularies. HPO retrieval used the supplied September 2026 release. We verified its SHA-256 and searched all 19,894 active terms using label and synonym character n-grams and word-based TF-IDF on those fields and definitions. We inspected relevant candidates and considered definitions and nearby concepts. Ranking is a retrieval aid, not a complete expert review of every term. The extension arm additionally allowed 92 local concepts. Identical selections were permitted. Four synthetic examples illustrate the rules and are excluded from the cohort.

These are paired, rule-assisted AI annotations. The reviewer knew both vocabularies. Most decisions were assigned consistently by finding type with selected source-specific overrides. The four examples illustrate policy and were not used to train a model or run independent API annotators. Full means the chosen code captures the focal distinction, partial means some content remains only in text, and uncoded means no supported choice was selected. Assertions and time qualify the codes. A code attached to a denial represents what was denied.

## Results

The review identified 223 mentions in 66 paragraph or excerpt groups, including 195 affirmed, 24 absent and four uncertain observations. Excluding 26 affirmed observations flagged for scope or coding review left 169 in the primary descriptive subset. Historical and improving mentions are included. Definition-check flags remain eligible. All three partial-source reports contributed to the primary subset. In the 17 reports with local text, the corresponding full counts were 92/161 and 146/161.

|Subset|N|A full|A partial|A uncoded|B full|B partial|B uncoded|Same|Replaced|Added|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|''')
 for row in rows[1:]:say('|'+'|'.join(map(str,row))+'|')
 say('''
## Interpretation

两组分别使用完整 HPO 和完整 HPO 加本地临床概念。初标中，新增编码和替换已有编码都能增加可表达的细节。各组覆盖率是本次编码者的判断。扩展组可以保留基线结果，且标注者熟悉本地概念，因此两组比较偏向扩展组。不能由此推断准确率、患者获益或临床验证结果。观察条目可能重复，同一文章中的观察并不独立。三篇只有部分证据，未见记录不能解释为症状缺失。优先复核 Review、未编码和语义替换条目，再决定是否冻结供盲评。

## Original case reports
''')
 for t in a:say(f"- **{t['id']}** {t['authors_short']} ({t['year']}). [{t['title']}]({t['url']}) · PMID {t['pmid']} · {t['scope']}")
 say('\n## Synthetic examples')
 for x in J('few_shot_examples'):say(f"\n**{x['id']}** {x['text']}\n\nA {x['HPO'] or 'Uncoded'} → B {x['combined']}. {x['lesson']}")
 say('''\n## Reproduction

From this directory run freeze.py, search.py (scikit-learn), compare.py, node book.mjs (artifact-tool), and report.py in order in a working copy. Preserve the original relative project structure. The raw local article cache remains in the project. review.txt is the evidence selection, observations.tsv defines finding keys, and coding.txt plus compare.py contain proposed decisions. The input manifest and mapped passages are retained for review. Do not expose review notes, arm labels, decision rules or proposed grades to judges.''')
files=[x for x in Path('.').iterdir() if x.is_file() and x.suffix in ['.json','.csv','.txt','.tsv','.md','.xlsx','.py','.mjs'] and x.name!='manifest.json']
files+=list(Path('../case_report_selection_20/case_mapping_pilot').glob('*paragraphs.json'))+[Path('../taxonomy_semantic_audit_v081/Schizophrenia_Taxonomy_v081.json'),Path('../hpo_concept_alignment_v09/HPO_Parsed.json.gz'),Path('/path/to/home/Downloads/hp.obo')]
Path('manifest.json').write_text(json.dumps({str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in files},indent=2))
print('validated',len(files),len(r),len(a))
