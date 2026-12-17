from pathlib import Path
import json,hashlib

base=Path(__file__).resolve().parent
source=base/'Schizophrenia_20_Case_Mapping_Pilot_v0.1.json'
old_md=base/'Schizophrenia_20_Case_Mapping_Comparison_v0.1.md'
p=json.loads(source.read_text());text=old_md.read_text()
old_evidence=json.dumps(p['evidence'],ensure_ascii=False,sort_keys=True)
rank={'N':0,'P':1,'F':2}
for r in p['evidence']:
 r['extended_representation_grade']=max([r['hpo_grade'],r['project_grade']],key=rank.get)
 r['extension_adds_full_specificity']=r['project_grade']=='F' and r['hpo_grade']!='F'
def enrich(s):
 selected=s.pop('_rows')
 s['extended_representation']={g:sum(r['extended_representation_grade']==g for r in selected) for g in ['F','P','N']}
 s['extended_full_rate']=s['union_full']/s['n'] if s['n'] else None
 s['full_rate_difference_percentage_points']=100*(s['extended_full_rate']-s['hpo_full_rate']) if s['n'] else None
for group,s in p['overall'].items():
 if group not in ['all','positive_negative']:continue
 s['_rows']=[r for r in p['evidence'] if r['primary_denominator'] and (group=='all' or r['positive_negative_stratum'])];enrich(s)
for a,groups in p['per_article'].items():
 for group,s in groups.items():
  s['_rows']=[r for r in p['evidence'] if r['article_id']==a and r['primary_denominator'] and (group=='all' or r['positive_negative_stratum'])];enrich(s)
p['version']='v0.2-extension-comparison-presentation'
p['comparison_design']={'primary':'Positive/negative-related stratum: frozen complete HPO versus HPO plus local 61-concept representation','secondary':'All 280 eligible affirmed/historical psychiatric, behavioral, cognitive, motor and functional observations','diagnostic_only':'61-concept standalone results explain contribution and are not extension-system results','extended_scoring':'Per evidence record, choose the better of the two previously reviewed correspondence grades. This is descriptive union coverage, not a tested automatic routing/linking system.','scope_rule':'Include scope-eligible findings regardless of match status. Current strata are exploratory and require independent clinical review; not a prospectively frozen confirmatory design.','changes':'No extraction, original HPO grades, local grades, or scope labels changed. v0.1 files preserved.'}
manifest=json.loads((base.parent/'Schizophrenia_Case_Report_Candidates_20_2026-12-02.json').read_text())
fmt=lambda x:'n/a' if x is None else f'{100*x:.1f}%'
def table(group):
 lines=['| Publication | Eligible findings | Original HPO full | HPO + extension full | Newly full with local representation | Difference (percentage points) |','|---|---:|---:|---:|---:|---:|']
 for a in manifest['records']:
  s=p['per_article'][a['id']][group];n=s['n'];delta=s['full_rate_difference_percentage_points']
  lines.append(f"| [{a['authors_short']} {a['year']}](https://pubmed.ncbi.nlm.nih.gov/{a['pmid']}/) | {n} | {s['hpo']['F']}/{n} ({fmt(s['hpo_full_rate'])}) | {s['union_full']}/{n} ({fmt(s['extended_full_rate'])}) | {s['project_only_full']} | {'n/a' if delta is None else f'+{delta:.1f}'} |")
 s=p['overall'][group];n=s['n'];lines.append(f"| **Pooled descriptive total** | **{n}** | **{s['hpo']['F']}/{n} ({fmt(s['hpo_full_rate'])})** | **{s['union_full']}/{n} ({fmt(s['extended_full_rate'])})** | **{s['project_only_full']}** | **+{s['full_rate_difference_percentage_points']:.1f}** |")
 return '\n'.join(lines)
start=text.index('## Per-publication summary');end=text.index('## What the comparison can and cannot show')
diagnostic=text[start:end]
replacement='''## Primary comparison: positive/negative-related findings

Both columns use the same scope-eligible evidence. HPO + extension retains the complete original HPO and adds the frozen local 61-concept representation. The former ambiguous “HPO full / 61 full in stratum” column compared HPO with the 61 concepts **alone**; it did not report the extension union.

'''+table('positive_negative')+'''

## Secondary comparison: all eligible affirmed/historical findings

This broader denominator retains anxiety, sleep, cognitive, motor and functional observations even when they are outside the local extension focus. They can still use original HPO concepts.

'''+table('all')+'''

## Meaning of the extension numbers

“Newly full” counts previously partial/unresolved HPO correspondences judged specific/adequate using a local concept. It does not count already adequate HPO matches a second time. The extension grade is the better of the two existing reviewed grades per record. The union therefore cannot be worse by construction: its increase is descriptive complementarity under this rubric, not evidence of improved automatic annotation accuracy, retrieval performance, or a causal benefit of hierarchy. No automatic choice between candidates has been evaluated.

## Evidence selection for subsequent evaluation

Retain the broad extraction ledger, define clinical eligibility from source evidence, and use the positive/negative-related subset for the primary mapping comparison. Include an eligible symptom even if neither representation adequately matches it. Never select records merely because they match one of the 61 concepts. The present stratum assignments are exploratory and have not been independently validated or prospectively frozen; confirmatory evaluation requires that additional step.

'''
text=text[:start]+replacement+text[end:]
text=text.replace('# Schizophrenia case-narrative mapping pilot: frozen HPO versus 61 clinical concepts','# Schizophrenia case-narrative mapping pilot: original HPO versus HPO plus local extension',1)
text=text.replace('Version 0.1 · 2026-12-02','Version 0.2 · 2026-12-02',1)
text=text.replace('The HPO-plus-61 union is additionally described to distinguish complementarity from replacement. It is not the standalone performance of the 61 concepts.','The primary comparison is original HPO versus HPO plus the 61 local concepts, within the positive/negative-related stratum. The all-findings comparison is secondary. Standalone-61 results are diagnostic only.')
for a in manifest['records']:
 s=p['per_article'][a['id']]['all'];n=s['n']
 needle=f"**Affirmed/historical findings: {n}; HPO F/P/N = {'/'.join(str(s['hpo'][g]) for g in ['F','P','N'])}; local 61 F/P/N = {'/'.join(str(s['project61'][g]) for g in ['F','P','N'])}.**"
 new=needle+f"\n\nOriginal HPO full = {s['hpo']['F']}/{n}; HPO + extension full = {s['union_full']}/{n}. The two candidate columns below show the separate sources of correspondence; the local column alone is not the extension system."
 assert needle in text,a['id'];text=text.replace(needle,new,1)
text+='\n## Appendix: standalone-61 diagnostic counts (unchanged from v0.1)\n\nThe following retained table explains local concept coverage; use the primary and secondary comparison tables above for the extension comparison.\n\n'+diagnostic.replace('## Per-publication summary','### Separate-source diagnostic counts',1).replace('## Pooled descriptive totals','### Separate-source totals',1)
text+='\n## v0.2 change record\n\nOnly comparison presentation and derived union fields changed. All extraction rows, assertion states, original HPO/local grades and exploratory scope assignments are unchanged. v0.1 Markdown and JSON remain available.\n'
new_json=base/'Schizophrenia_20_Case_Mapping_Pilot_v0.2.json';new_md=base/'Schizophrenia_20_Case_Mapping_Comparison_v0.2.md'
new_json.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n');new_md.write_text(text)
original=json.loads(source.read_text())
for before,after in zip(original['evidence'],p['evidence']):assert all(after[k]==v for k,v in before.items())
assert len(p['evidence'])==326 and text.count('### SCZ20-')==20
assert p['overall']['positive_negative']['union_full']==123 and p['overall']['all']['union_full']==207
for s in [p['overall']['all'],p['overall']['positive_negative']]:assert sum(s['extended_representation'].values())==s['n']
print(json.dumps({k:p['overall'][k] for k in ['all','positive_negative']},indent=2));print(new_md.resolve())
