import json,csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
out=Path('outputs/figures_C_judge')
root=Path('outputs/llm_judge_extension_v03/runs')
runs=[('GPT-6.2 Sol','sol_medium_C_extension01'),('Claude Sonnet 5.5','sonnet55_medium_C_extension01')]
labels=['C1  Evidence\nsupport','C2  Appropriate\nspecificity','C3  Context\nfidelity','C4  Information\npreservation']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none','pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(13,6.2),sharey=True)
rows=[]
for ax,(name,run) in zip(axes,runs):
 d=json.loads((root/run/'extension_comparison.json').read_text())
 a=[];b=[]
 for item in d['criterion_summary']:
  x=item['conditions']['hpo_only'];y=item['conditions']['hpo_plus_extension']
  scores=[p for p in d['paired_scores'] if p['criterion']==item['criterion']]
  assert len(scores)==10
  assert abs(np.mean([p['hpo_only'] for p in scores])-x['mean'])<1e-9
  assert abs(np.mean([p['hpo_plus_extension'] for p in scores])-y['mean'])<1e-9
  a.append(x['mean']);b.append(y['mean'])
  rows.append([name,item['criterion'],x['n'],x['mean'],y['mean'],item['mean_paired_delta']])
 pos=np.arange(4);w=.34
 for offset,values,col,label in [(-w/2,a,'#2864A0','HPO-only'),(w/2,b,'#D88A39','HPO + extension')]:
  bars=ax.bar(pos+offset,values,w,color=col,label=label,zorder=3)
  ax.bar_label(bars,labels=[f'{v:.1f}' for v in values],padding=5,fontsize=11)
 ax.set_title(name,fontweight='bold',fontsize=15,color='#19374B',pad=17)
 ax.set_xticks(pos,labels);ax.tick_params(axis='x',length=0,pad=10)
 ax.set_ylim(0,5);ax.set_yticks(range(6));ax.grid(axis='y',alpha=.25,zorder=0)
 for side in ['top','right']:ax.spines[side].set_visible(False)
 ax.spines['left'].set_color('#AAAAAA');ax.spines['bottom'].set_color('#AAAAAA')
axes[0].set_ylabel('Mean rubric score (1–5; higher is better)',labelpad=10)
fig.suptitle('C. Case-annotation quality: HPO-only vs HPO + extension',fontsize=18,fontweight='bold',color='#19374B',y=.98)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.90),ncol=2,frameon=False)
fig.subplots_adjust(left=.075,right=.985,bottom=.23,top=.77,wspace=.12)
fig.text(.075,.08,'n = 10 paired paragraphs per judge and criterion. Six pairs received local additions; four pairs were identical.',fontsize=10,color='#555555')
fig.text(.075,.04,'Descriptive mean scores; these are quality judgments, not mapping coverage or clinical accuracy.',fontsize=10,color='#555555')
for ext in ['png','svg','pdf']:fig.savefig(out/f'C_HPO_vs_HPO_plus_extension.{ext}',dpi=240,facecolor='white',bbox_inches='tight')
with (out/'C_scores.csv').open('w') as f:
 writer=csv.writer(f);writer.writerow(['Judge','Criterion','n_per_condition','HPO_only_mean','HPO_plus_extension_mean','Paired_mean_delta']);writer.writerows(rows)
print(rows)
