from pathlib import Path
import json,csv
p=Path('outputs/C_judge_paragraph_review');rows=json.loads((p/'review_data.json').read_text())
notes={
'001':('真实方向错误＋重复编码；Claude 存在误读','原文报告患者能听到别人的思想；新增 SCZTX:0012 Thought broadcasting 的定义方向相反。新增 SCZTX:0063 Reduced speech quantity 有原文支持，但与保留的 Poor speech 行重复。GPT 正确识别方向错误；Claude 的 critical issue 反而把原文改述为别人听到患者的思想，并称新增 thought-broadcasting 编码可接受，不能据其分数确认正确。Claude C4 所列的 uncertain voices 已有 T004，不能把该项直接认定为遗漏。','优先删除/拒绝 thought-broadcasting 映射，保留原文方向和适度宽泛或 unresolved 表示；言语数量只保留一条主要表示。HPO 宽泛代码本身是否合适仍需复核。'),
'002':('主要是原有错误残留；新增概念有帮助但不替换原码','原文明确写出 alogia 和 delusion of reference。新增本地 Alogia 与 Delusion of reference 有依据，但旧的 Poor speech 和 Delusional perception 仍在。两位 judge 均指出 delusion of reference 不等于 delusional perception。Claude C3 从4到3主要是同一 Presentation 时间字段没有体现约六年病程；新增行沿用了同样上下文，不能把整项变化解释为新证据出错。','将同一 finding 的候选映射作为替代候选审核，不作为独立新增 finding；固定时间编码规则。GPT 的1分没有再下降，是量表下限，不代表新旧均无额外问题。'),
'003':('输入相同；无扣分','没有新增 annotation。GPT 四项完全相同；Claude C2 3→4。因此该上升是同输入重复评分的变动，不能算 extension 收益。','保留为重复输入对照；不要将评分变化归因于表示变化。'),
'004':('输入相同；Claude 信息保留评分波动','没有新增 annotation。Claude C4 4→3，两次理由都涉及没有编码改善后的 delusions，以及 visual hallucinations 持续和后续 resolved 时间标签之间的关系。问题在两组中都存在。','记录为重复输入评分变动；原始标注中症状持续、改善、消失应分开核对。不能把本次下降称为 extension 导致遗漏。'),
'005':('新增含过度解释，但两组已低分；未出现降分','两位 judge 均质疑 somatic passivity 被具体编码成外部控制；GPT 质疑 sense of being dead 被直接定为 delusion。Claude 也质疑 pregnancy delusion 对应 bodily change 的边界。这里同一段可同时有合法新表示、原始错误和重复行，不能因某一项上升而全部接受。','逐条审核现象与解释性信念，分别处理身体体验、外部控制信念、身体改变和妊娠内容；不凭整段均分接受全部新增行。'),
'006':('输入相同；无扣分','没有新增 annotation，两位 judge 四项分数均不变。两位均认为 dream-content manipulation 不自动等于通常的 thought-control 定义。','保留 dream 内容原文，使用有依据的较宽表示或 unresolved，不强套现有 subtype。'),
'007':('新增更宽泛重复码＋时间解释变动','原有 Religious delusion 已表达宗教内容；新增普通 Delusion 没有增加区分。GPT C2 5→4理由为更宽泛的重复行。Claude C3 4→3理由涉及 admission 与 intervention 后持续的时间字段，以及同名 finding 搭配不同概念。','同一 finding 选择有依据的主要具体概念；若保存多码，明确是同一 finding 的 broader mapping，不另算症状。分别标注住院期和干预后持续。'),
'008':('输入相同；GPT 具体性评分波动','没有新增 annotation。GPT C2 4→3，两次都认为 disturbance of volition 的宽泛码不如 supporting passage 中明确 avolition 的具体表示；GPT C3 却4→5。Claude 四项不变。','把两项变化记录为同输入重复评分变动；原始证据与时间范围需要另行审核。'),
'009':('新增接近原意，但未消除旧错误；无扣分','原文否认 ideas of reference；旧 Delusional perception 编码不等义。新增 Referential experience 更接近该措辞，Claude C2 2→3；GPT 认为其 below-delusional-conviction 定义也加了原文未给出的强度边界，C1/C2仍1。两位还指出 visual hallucinations 及否认与观察 responding to internal stimuli 的差别没有完整保存。','复核否认语句适用的范围及 referential-thinking 强度边界；删除旧错误候选，保留按日和证据来源分开的 assertion。'),
'010':('真实 label–concept 错配；两位 judge 整体反应不一致','新增 T006 的 finding 是 Reduced eye contact，却编码为 SCZTX:0059 Reduced social interaction。GPT、Claude 均在理由中识别错配。GPT 四项均降；Claude C1/C3反而各升1，C2维持3，说明整体分数未稳定反映同一错误。GPT C3/C4所列长住院期、患者否认和遗漏 perceptual denial 等问题，多数在 baseline 已存在，不能全部归因于新增 T006。','拒绝 T006 在该眼神证据上的映射，保留原 HPO 眼神接触码；如要编码社交互动，应连接独立 social-withdrawal 证据。另核对 blunted affect 的具体码、患者否认和2018时间点。')}
header='''# Revised C: paragraph-level review of lower scores

本报告核对冻结的20个输入、40份两位模型结果及各对的原始评分理由。未修改原始标注、分数或 manuscript。

## 核心结论

- 测试的是保留原 HPO 候选并添加本地候选的 annotation bundle，并不是仅评估新增词汇的定义质量或 hierarchy。6对新增12条 annotation，4对输入相同。
- C1为证据支持，C2为具体性，C3为上下文，C4为信息保留。每个分数是整段标注包的评分；C1的1分锚点允许一条明确错误影响整包评分，不是逐条正确率的平均。
- GPT的 C1 总分减少6分，全由001的−4和010的−2造成，因此均值下降0.6。C2 总分减少5分，其中008的−1来自相同输入对。
- Claude 的 C3 总分减少1分：002−1、007−1、010+1；C4 总分减少2分：001−1、004−1，其中004是相同输入对。
- GPT和Claude各有4个段落至少一项下降，但不是相同的4段。分数下降、理由可信、真实标注错误是三个需要分开核对的问题。
- 001和010是较明确的新增错误；007主要新增宽泛重复码；其余一些扣分重新强调了原有问题或体现重复评分变动。不能据均分下降就说 extension 本身更差，也不能忽略这些真实错配。

## 每段分数

箭头表示 HPO-only → HPO+extension；向量顺序为 C1/C2/C3/C4。

| Pair | Publication / paragraph | Added rows | GPT | Claude |
|---|---|---:|---|---|
'''
md=[header]; csvrows=[]
for r in rows:
 old={a['annotation_id'] for a in r['original_annotations']};added=[a for a in r['extended_annotations'] if a['annotation_id'] not in old]
 pairs=[]
 for name,j in r['judges'].items():
  a={x['criterion']:x for x in j['hpo_only']['assessments']};b={x['criterion']:x for x in j['hpo_plus_extension']['assessments']}
  pairs.append('; '.join(f'{a[c]["score"]}→{b[c]["score"]}' for c in a))
  for c in a:csvrows.append([r['unit'],r['article']['title'],r['paragraph_id'],len(added),name,c,a[c]['score'],b[c]['score'],b[c]['score']-a[c]['score'],a[c]['rationale'],b[c]['rationale'],b[c].get('suggested_revision','')])
 md.append(f'| {r["unit"]} | {r["article"]["article_id"]} / {r["paragraph_id"]} | {len(added)} | {pairs[0]} | {pairs[1]} |\n')
md.append('\n## 逐段解释及建议\n')
for r in rows:
 label,analysis,revision=notes[r['unit'][-3:]]
 md.append(f'\n### {r["unit"]}: {label}\n\n{r["article"]["title"]}\n\nSource: [{r["paragraph_id"]}]({r["article"]["source_url"]})\n\n{analysis}\n\n**建议：** {revision}\n')
md.append('''
## 对下一步评估的含义

1. 原始本地映射必须逐条临床证据复核。001与010的问题是本次病例映射错误，不能靠丰富词汇或扩大 hierarchy 自动解决。
2. 先固定 integrated annotation policy，再准备新版本：同一 evidence 不重复算多个 finding；明确 primary representation、替代映射和必要补充表示；修订应同样审查两组，不按 judge 分数选有利结果。
3. 保留本次冻结结果。若修改标注后重评，应另建版本，并说明这是利用已见反馈后的 development/adjudication，不是新的独立验证。
4. C3只应在新标注引入时间、主体、断言错误时归因于新增内容；旧上下文被重新扣分和相同输入评分变化应单独报告。
5. 在预先规定的规则下对两种条件做重复评分，报告其波动；明确 C2 比较目录中的 local 概念对 HPO-only 条件是否可用。本次共同目录允许 judge 推荐 local 具体概念，不能将该建议当成 HPO-only 本身已经提供该词。
6. Judge 理由必须审核。Claude在001没有可靠识别方向错误、010识别错配却提高C1，是模型评分与理由不一致的实例。由人工在盲条件下对明确证据做裁决更有解释力。

逐条原始理由见同目录 `C_Judge_Full_Rationales.md`，可编辑逐项表见 `C_Judge_Paragraph_Scores_and_Reasons.csv`。
''')
(p/'C_Judge_Paragraph_Review_ZH.md').write_text(''.join(md))
with (p/'C_Judge_Paragraph_Scores_and_Reasons.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Pair','Article','Paragraph','Added_annotation_count','Judge','Criterion','HPO_only','HPO_plus_extension','Delta','Baseline_rationale_verbatim','Extended_rationale_verbatim','Suggested_revision_verbatim']);w.writerows(csvrows)
full=['# Revised C: source passages and original judge rationales\n\nAll model statements below are judgments for review, not adjudicated facts. Conditions are unmasked here only for analysis. No original score has been edited.\n']
for r in rows:
 full.append(f'\n## {r["unit"]} — {r["article"]["title"]}\n\nSource: {r["article"]["source_url"]}\n\nFocal paragraph: {r["paragraph_id"]}\n')
 for passage in r['passages']:
  if passage['reference_id']==r['paragraph_id']:full.append('\n'+passage['text']+'\n')
 full.append('\n### Submitted extended annotations (opaque catalog IDs as judged)\n\n```json\n'+json.dumps(r['packet']['annotations'],ensure_ascii=False,indent=2)+'\n```\n')
 for name,j in r['judges'].items():
  for cond in ['hpo_only','hpo_plus_extension']:
   full.append(f'\n### {name} — {cond}\n')
   for a in j[cond]['assessments']:
    full.append(f'\n**{a["criterion"]}: {a["score"]}/5**\n\n{a["rationale"]}\n\nSuggested revision: {a.get("suggested_revision","")}\n')
   full.append('\nCritical issues:\n'+''.join('\n- '+x for x in j[cond]['critical_issues'])+'\n')
(p/'C_Judge_Full_Rationales.md').write_text(''.join(full))
print('Created Chinese 10-paragraph review, 80 criterion-level comparisons and complete original rationales.')
