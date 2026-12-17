from reportlab.graphics.shapes import Drawing,Rect,String,Line,Circle
from reportlab.graphics import renderPDF,renderSVG
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.colors import HexColor as color
from pathlib import Path
import json,pypdfium2 as pdf
d=json.loads(Path('../Schizophrenia_HPO_Alignment_v09.json').read_text());stats=d['Coverage_Statistics'];M={x['Clinical Concept ID']:x for x in d['Clinical_HPO_Crosswalk']}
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
 txt(40,35,'SCHIZOPHRENIA     /     HPO SEMANTIC COVERAGE                                      v0.9      •      FIGURE  0'+str(n),13,pal['Exact'],True)
 txt(40,79,title,30,navy,True)
 txt(40,110,sub,16,grey)
 box(40,132,940,1,linecol)
def finish(n,note):
 box(40,H-55,940,1,linecol);txt(40,H-27,note,14,grey,False,935)
 f='../'+n
 renderSVG.drawToFile(p,f+'.svg');renderPDF.drawToFile(p,f+'.pdf')
 doc=pdf.PdfDocument(f+'.pdf');doc[0].render(scale=.72).to_pil().save(n+'.png')
start(1,615,'Distribution of semantic correspondence','One decision per clinical concept (n = 92). Scope is stated from the HPO perspective.')
for i,(s,c) in enumerate(pal.items()):
 y=161+i*55;x=stats[0];v=x[s]
 txt(40,y+20,s,18,c,True);box(254,y,535,26,'#EDF2F5');box(254,y,535*v/30,26,c)
 txt(809,y+20,str(v),18,navy,True);txt(870,y+20,f'{v/92:.1%}',18,grey)
txt(254,549,'0',13,grey);txt(742,549,'30 terms',13,grey)
finish('01_Distribution','HPO 2026-09-01     /     Clinical concepts, not unique HPO terms. The denominator includes unresolved cases.')
def compare(n,idx,title,filename):
 start(n,370+108*len(idx),title,'Strict coverage uses Exact alone. Approximate coverage combines Exact and Close within the same denominator.')
 for i,(s,col) in enumerate([('Exact',pal['Exact']),('Additional Close',pal['Close'])]):
  box(40+122*i,156,18,15,col);txt(66+122*i,169,s,15,grey,True)
 txt(718,170,'Exact',15,navy,True);txt(847,170,'Exact + Close',15,navy,True)
 for i in range(5):
  x=271+i*99;box(x,213,1,len(idx)*108-4,linecol);txt(x-7,204,str(10*i)+'%',13,grey)
 for j,i in enumerate(idx):
  x=stats[i];y=238+j*108;den=x['Denominator'];a=x['Exact'];b=x['Exact + Close']
  txt(40,y+17,x['Group'],18,navy,True,217);txt(40,y+42,'n = '+str(den),15,grey)
  box(271,y,990*a/den,33,pal['Exact']);box(271+990*a/den,y,990*(b-a)/den,33,pal['Close'])
  for xx,v in [(718,a),(847,b)]:
   txt(xx,y+17,f'{v/den:.1%}',20,navy,True);txt(xx,y+42,f'{v} / {den}',14,grey)
 txt(40,H-87,'The bar scale runs from 0% to 40%. The lighter segment shows only the additional Close cases.',15,grey)
 finish(filename,'Descriptive proportions of frozen concepts. They do not estimate diagnostic performance or patient annotation accuracy.')
compare(2,[4,5],'Coverage by clinical dimension','02_Dimensions')
compare(3,[1,2,3],'Coverage by clinical role','03_Roles')
start(4,715,'Where clinical distinctions change','Illustrative comparisons from the 92 reviewed concepts. Similar labels can describe different clinical requirements.')
for x,s in [(40,'Clinical finding'),(357,'HPO candidate'),(667,'Boundary to preserve')]:txt(x,165,s,16,grey,True)
for i,(k,l1,l2) in enumerate([('N006','A sound need not be a voice','that directs someone to act.'),('N052','The same sound term also loses','reciprocal exchange between voices.'),('N033','Catastrophic destruction can be','asserted without nonexistence.'),('N047','A sudden blank need not involve','removal by an outside agent.'),('N111','Both capture gaze that is too','brief or infrequent.'),('N068','Missing definition. Quantity and','speech delivery cannot be separated.')]):
 x=M[k];y=181+i*77;cat=x['Mapping Category'];col=pal[cat]
 if i%2==0:box(40,y,940,75,'#F1F5F7')
 box(40,y,4,75,col);txt(52,y+27,x['Preferred Clinical Term'],16,navy,True,284);txt(52,y+53,k+'   /   '+cat,14,col,True)
 term=x['Selected HPO ID'] or x['Review lead'];label=x['HPO Preferred Label'] or next(t['HPO label'] for t in d['HPO_Candidate_List'] if t['HPO ID']==term)
 txt(357,y+27,label,16,navy,True,285);txt(357,y+53,term+('   •   review only' if not x['Selected HPO ID'] else ''),14,grey)
 txt(667,y+27,l1,15,navy,False,301);txt(667,y+49,l2,15,navy,False,301)
finish('04_Granularity','A shared target does not collapse the source IDs. Review-only candidates are excluded from the distinct selected ID count.')
