import json,glob,openpyxl,subprocess,collections
from PIL import Image
d=json.load(open('data.json'));p=glob.glob('/path/to/home/.codex/plugins/cache/openai-primary-runtime/spreadsheets/*/skills/spreadsheets/container_tools/')[0]
f='../Schizophrenia_v07.xlsx'
args=sum([['--print-output',k] for k in d],[])
for s,a in [('set_default_font',['--middle']+args),('check_style',['--middle']+args+sum([['--title',k+'!B2:'+chr(65+len(v[1]))+'2','--gutter',k+'!A'] for k,v in d.items()],[])),('check_formulas',[])]:
 r=subprocess.run(['python3',p+s+'.py',f]+a,capture_output=True,text=True);print(s,r.returncode,(r.stderr+r.stdout)[:300])
w=openpyxl.load_workbook(f);b=Image.new('RGB',(1000,960),'white')
for j,(k,(_,widths,a)) in enumerate(d.items()):
 sh=w[k];assert len(sh.tables)==1
 for i,row in enumerate(a,5):
  for h,x in enumerate(row,2):
   y=sh.cell(i,h);assert y.data_type!='e' and (y.value or '')==x,(k,i,h,y.value,x)
 im=Image.open(k+'.png');im.thumbnail((495,94));b.paste(im,(j%2*500,j//2*96))
b.save('/tmp/views.jpg')
ids={r[0]:r[-1] for k in list(d)[4:] for r in d[k][2][1:]}
refs=[(i,r[0]) for r in d['Inventory'][2][1:] for i in r[4].split(', ')]
assert len(refs)==len(ids)==612 and dict(refs)==ids
for r in d['Merge log'][2][1:]:assert {ids[i] for i in r[3].split(', ')}==set(r[1].split(', '))
print('verified',len(w.sheetnames),w['Inventory'].freeze_panes)
