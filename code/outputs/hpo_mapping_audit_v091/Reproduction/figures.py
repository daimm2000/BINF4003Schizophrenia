from reportlab.graphics.shapes import Drawing,Rect,String,Line,Circle
from reportlab.graphics import renderPDF,renderSVG
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.colors import HexColor as color
from pathlib import Path
import json,pypdfium2 as pdf
d=json.loads(Path('../Schizophrenia_HPO_Alignment_v091.json').read_text());stats=d["Sensitivity_Counts"]
W=1020;navy='#18354B';grey='#445D70';linecol='#D3DFE6'
pal={'Exact':'#00645D','Close':'#419B93','Broader':'#356CA4','Narrower':'#745D9F','Related':'#B36A1C','No adequate match':'#A8454D','Unresolved':'#647684'}
def box(x,y,w,h,c):p.add(Rect(x,H-y-h,w,h,fillColor=color(c),strokeColor=None))
def txt(x,y,s,font=16,c=navy,b=False,w=960):
 f='Helvetica-Bold' if b else 'Helvetica';font=min(font,w/stringWidth(s,f,1))
 assert font>=11 and x+stringWidth(s,f,font)<W and y<H,(s,font)
 p.add(String(x,H-y,s,fontName=f,fontSize=font,fillColor=color(c)))
def start(n,h,title,sub):
 global p,H
 H=h;p=Drawing(W,H);box(0,0,W,H,'#FFFFFF')
 txt(40,35,'SCHIZOPHRENIA     /     HPO SEMANTIC COVERAGE                                      v0.9.1    •      FIGURE  0'+str(n),13,pal['Exact'],True)
 txt(40,79,title,30,navy,True)
 txt(40,110,sub,16,grey)
 box(40,132,940,1,linecol)
def finish(n,note):
 box(40,H-55,940,1,linecol);txt(40,H-27,note,14,grey,False,935)
 f='../'+n
 renderSVG.drawToFile(p,f+'.svg');renderPDF.drawToFile(p,f+'.pdf')
 doc=pdf.PdfDocument(f+'.pdf');doc[0].render(scale=.72).to_pil().save(n+'.png')
teal=pal['Exact'];amber=pal['Related'];slate='#778DA1';blue=pal['Broader']
start(1,610,'Clinical mapping decisions before and after review','Clinical concepts (n = 92 per version)     /     Counts and percentages use the full inventory.')
for x,s in [(260,'v0.9'),(575,'v0.9.1'),(867,'Change (pp)')]:txt(x,163,s,15,grey,True)
for i,k in enumerate(pal):
 y=181+i*52;txt(40,y+17,k,16,navy,True)
 for x,s,c in [(260,stats[0],slate),(575,stats[3],teal)]:
  v=s[k];box(x,y,171,20,'#EDF2F5');box(x,y,v*4.9,20,c);txt(x+181,y+16,f'{v}  ({v/92:.1%})',15,c,True)
 txt(880,y+16,f'{(stats[3][k]-stats[0][k])*100/92:+.2f}',16,navy,True)
finish('01_Distribution','Common scale of 0 to 35 concepts. Changes use unrounded proportions. Related comparisons do not imply equivalence.')
start(2,630,'Changes in mapping category','Rows show v0.9 and columns show v0.9.1. Each of the 92 concepts contributes to one cell.')
for j,k in enumerate(['Exact','Close','Broader','Narrower','Related','No match','Unresolved']):txt(235+105*j,165,k,15,grey,True,99)
for i,row in enumerate(d['Transition_Matrix'][:7]):
 y=181+48*i;txt(40,y+27,row['Origin'],16,navy,True)
 for j,k in enumerate(pal):
  v=row[k];x=225+105*j;box(x,y,102,45,teal if i==j else '#F5D9BB' if v else '#F0F4F6');txt(x+42,y+28,str(v),17,'#FFFFFF' if i==j else navy if v else slate,True)
txt(40,550,'Retained category     79',16,teal,True);txt(330,550,'Changed category     13',16,amber,True);txt(630,550,'Target-only changes     4',16,navy,True)
finish('02_Transitions','Teal cells retain the category. Sand cells show changes. No match abbreviates No adequate match.')
start(3,535,'Semantic coverage depends on interpretation','Each analysis uses the same 92 clinical concepts. Close remains a separate judgment.')
for x,s,c in [(330,'Exact',teal),(525,'Additional Close',blue),(745,'Exact',teal),(855,'Exact + Close',blue)]:txt(x,165,s,15,c,True)
for i,s in enumerate(['Original v0.9','A    Strict definition','B    Hierarchy aware','C    Recommended']):
 y=191+64*i;r=stats[i];txt(40,y+20,s,17,navy,True);box(330,y,390,26,'#EDF2F5');box(330,y,15*r['Exact'],26,teal);box(330+15*r['Exact'],y,15*r['Close'],26,blue)
 for x,k,c in [(745,'Exact',teal),(855,'Exact + Close',blue)]:
  v=r[k];txt(x,y+19,f'{v} ({v/92:.1%})',15,c,True)
txt(330,454,'0',14,grey);txt(620,454,'26 concepts',14,grey)
finish('03_Sensitivity','A and B test different assumptions about definition scope. C is a computational recommendation pending human review.')
start(4,620,'Shared identifiers can hide different distinctions','Illustrative clusters from 18 shared targets. Each row shows distinct clinical inputs and one candidate.')
for x,s in [(40,'Clinical inputs'),(400,'Common candidate'),(710,'What changes')]:txt(x,166,s,15,grey,True)
for i,(h,ls,cs,tag) in enumerate([(8765,['N006   Command voices','N052   Voices conversing'],['Direction to act and reciprocal','dialogue both reduce to sound.'],'Confirmed'),(5200328,['N060   Blunted affect','N066   Flat affect'],['Residual expression and near','absence receive the same code.'],'Confirmed'),(12154,['N056   Anticipatory loss','N062   Consummatory loss'],['The reward phase is lost.','Cause exclusions also matter.'],'Mixed'),(5200227,['N047   Thought withdrawal','N084   Thought blocking'],['External removal is optional in','blocking. Avoid common coding.'],'Apparent')]):
 y=186+i*92;u=f'HP:{h:07d}';row=next(r for r in d['Many_to_One'] if r['Target'].startswith(u));assert row['Assessment']==tag and all(l[:4] in row['Current members'] for l in ls)
 box(40,y,940,81,'#F1F5F7');box(40,y,5,81,teal if tag=='Confirmed' else amber)
 for j in [0,1]:txt(56,y+31+25*j,ls[j],16,navy,True);txt(710,y+31+25*j,cs[j],15,navy)
 txt(400,y+24,row['Target'][11:],16,navy,True,290);txt(400,y+46,u,14,grey);txt(400,y+67,tag,14,teal if tag=='Confirmed' else amber,True)
finish('04_Compression','The examples distinguish genuine information loss from overlap between imperfect candidates. They do not assert joint annotation.')
start(5,605,'Endpoint eligibility for structural comparison','Direct edges (n = 110) and indirect-only ancestor pairs (n = 141). Each bar spans its full denominator.')
cols=['Comparable','Collapsed','Insufficient','Missing'];colors=[teal,amber,'#BBCBD8','#5C6B80']
for i,k in enumerate(cols):box(40+i*225,155,15,15,colors[i]);txt(62+i*225,168,k,15,navy,True)
for j,kind in enumerate(['Direct','Indirect']):
 for i,r in enumerate([r for r in d['Structural_Comparison_Readiness'] if r['Endpoints']=='All' and r['Relationships']==kind]):
  y=202+j*177+i*38;x=281;n=r['N'];txt(40,y+17,kind+'    /    '+r['Level'],15,navy,True)
  for k,c in zip(cols,colors):
   v=r['New '+k];w1=v*515/n
   if w1:box(x,y,w1,22,c)
   x+=w1
  v=r['New Comparable'];txt(812,y+17,f'{v} / {n}   ({v/n:.1%})',15,teal,True)
finish('05_Readiness','E Exact   •   C Close   •   B Broader   •   N Narrower   •   R Related. Counts require distinct IDs. Related is exploratory only.')
