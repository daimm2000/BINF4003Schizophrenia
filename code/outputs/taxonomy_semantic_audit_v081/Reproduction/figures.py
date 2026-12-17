from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon
from reportlab.graphics import renderSVG, renderPDF
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.colors import HexColor as color
import json,collections,os,pypdfium2 as pdf
a=json.load(open('../Schizophrenia_Taxonomy_v081.json'))
nodes={x['Node ID']:x for x in a['nodes']}
def label(k):return nodes[k]['Preferred Clinical Term']
kids=collections.defaultdict(list);links=collections.defaultdict(list);groups=collections.defaultdict(list)
for e in a['edges']:
 u=e['Subject ID'];v=e['Object ID']
 if e['Relationship Type']=='is_a':kids[v].append(u)
 elif e['Relationship Type']=='member_of':groups[v].append(u)
 else:links[u].append(v)
navy='#173650';teal='#006D67';amber='#904608';violet='#55478F';light='#E7F5F1';gray='#506778'
style={'Related finding':('#F1ECF6','#6C417E'),'Root':(navy,'#FFFFFF'),'Intermediate':('#DFEAF4',navy),'Indicator':('#FFF0DA',amber),'Phenomenon':(light,teal),'Grouping':('#EDE8FB',violet)}
def rect(x,y,w,h,fill,r=4):d.add(Rect(x,H-y-h,w,h,rx=r,ry=r,fillColor=color(fill),strokeColor=None))
def text(x,y,s,size=14,ink=navy,b=False,width=2000):
 font='Helvetica-Bold' if b else 'Helvetica';size=min(size,width/stringWidth(s,font,1))
 assert x+stringWidth(s,font,size)<W and y<H and size>=9,(s,size)
 d.add(String(x,H-y,s,fontName=font,fontSize=size,fillColor=color(ink)))
def line(x,y,X,Y,ink=gray,dash=None):
 o=Line(x,H-y,X,H-Y,strokeColor=color(ink),strokeWidth=1.35)
 if dash:o.strokeDashArray=dash
 d.add(o)
def arrow(x,y,X,Y,ink=navy,dash=None):
 line(x,y,X,Y,ink,dash)
 pts=[X,H-Y,X-6,H-Y+3,X-6,H-Y-3] if X>x else [X,H-Y,X-3,H-Y-6,X+3,H-Y-6]
 d.add(Polygon(pts,fillColor=color(ink),strokeColor=None))
def chip(k,x,y,w,h=25):
 bg,ink=style[nodes[k]['Node Type']];rect(x,y,w,h,bg)
 text(x+8,y+h/2+4,k,11,ink,True);text(x+51,y+h/2+5,label(k),14,ink,True,w-60)
def start(w,h,idx,title,subtitle):
 global W,H,d
 W,H=w,h;d=Drawing(w,h);rect(0,0,w,h,'#FFFFFF',0)
 text(32,32,'SCHIZOPHRENIA    /    CLINICAL TAXONOMY                                       VERSION  0.8.1      •      FIGURE  '+idx,12,teal,True)
 text(32,73,title,30,navy,True)
 text(32,101,subtitle,15,gray)
 for l,x in [('Intermediate',32),('Phenomenon',245),('Indicator',450),('Grouping',625),('Related finding',814)]:
  bg,ink=style[l];rect(x,117,17,17,bg);text(x+24,130,{'Related finding':'Related finding','Intermediate':'Organizational class','Phenomenon':'Clinical phenomenon','Indicator':'Conditional indicator','Grouping':'Symptom grouping'}[l],12,ink,True)
 line(32,149,W-32,149,'#C5D4DD')
def end(fn,note):
 line(32,H-57,W-32,H-57,'#C5D4DD')
 text(32,H-32,note,13,gray,False,W-64)
 out='../'+fn
 renderSVG.drawToFile(d,out+'.svg');renderPDF.drawToFile(d,out+'.pdf')
 doc=pdf.PdfDocument(out+'.pdf');doc[0].render(scale=960/W).to_pil().save(fn+'.png')
 assert len(doc)==1 and '<text' in open(out+'.svg').read()
def descend(k):
 return {k}|{t for u in kids[k] for t in descend(u)}
start(1170,760,'01','Clinical branches and retrieval dimensions','Solid arrows point from each immediate class to its parent. Counts include all distinct clinical IDs within each branch.')
chip('O00',32,173,535,36)
for j,k in enumerate(sorted(kids['O00'])):
 y=225+j*39;chip(k,75,y,420,30)
 line(54,y+15,75,y+15);text(510,y+21,str(len([n for n in descend(k) if n.startswith('N')])),16,navy,True)
arrow(54,y+15,54,210)
rect(594,173,543,456,'#F5F8FA')
text(616,210,'92 clinical concepts',23,navy,True)
text(616,237,'53 phenomena, 28 conditional indicators and 11 related findings.',14)
for j,g in enumerate(groups):
 y=268+89*j
 text(616,y+17,str(len(groups[g]))+' concepts',15,violet,True)
 arrow(726,y+13,832,y+13,violet,[2,3]);text(735,y+3,'member_of',11,violet)
 chip(g,842,y-3,275,32)
 text(616,y+53,'   /   '.join(str(sum(nodes[t]['Node Type']==r for t in groups[g]))+' '+l for r,l in [('Phenomenon','phenomena'),('Indicator','indicators'),('Related finding','related findings')]),13,gray)
text(616,477,'Evidence links',20,navy,True)
chip('N058',616,501,178);arrow(801,514,915,514,amber,[6,3]);text(810,504,'has_indicator',12,amber)
chip('N120',921,501,196)
text(616,561,'28 links require context. Withdrawal alone cannot establish low social drive.',14,gray,False,496)
text(616,589,'The two symptom groupings sit outside class inheritance.',14,gray)
end('01_Overview','Seven concepts have two direct parents. Branch counts overlap. The root is a finding class and does not assign a diagnosis.')
start(1635,1580,'02','Complete class hierarchy','Read each solid connector upward from child to parent (is_a). The same root is repeated in each column. Repeated identifiers represent one class.')
columns=[['O01','O02'],['O04','O06','O11'],['O03','O07','O08','O09','O10','N055']]
assert set(sum(columns,[]))==set(kids['O00'])
seen=set()
for col,top in enumerate(columns):
 base=32+col*530;chip('O00',base,165,510,28);y=165
 def branch(k,level,py):
  global y
  y+=33;x=base+level*22
  line(x-11,y+12,x,y+12);arrow(x-11,y+12,x-11,py+26)
  chip(k,x,y,510-level*22,25)
  here=y
  for t in sorted(kids[k]):
   seen.add((t,k));branch(t,level+1,here)
 for k in top:seen.add((k,'O00'));branch(k,1,165)
 assert y+25<H-57,y
assert len(seen)==110
end('02_Hierarchy','104 classes   /   110 direct edges   /   83 leaves   /   7 classes with two parents. C002 and C003 are retrieval groupings and appear in Figure 03.')
start(1840,1800,'03','Symptom groupings and conditional evidence','Left and center show member_of links by role. Only teal findings have direct membership. The right panel shows all accepted has_indicator links, from construct to finding.')
for j,g in enumerate(['C002','C003']):
 x=30+j*505;chip(g,x,168,485,31)
 for h,k in enumerate(sorted(groups[g],key=lambda u:(['Phenomenon','Indicator','Related finding'].index(nodes[u]['Node Type']),u))):
  y=211+27*h;chip(k,x+24,y,461,23);line(x+10,y+11,x+24,y+11,violet,[2,3])
 arrow(x+10,y+11,x+10,200,violet,[2,3])
x=1055;text(x,191,'Construct',16,navy,True);text(x+374,191,'Clinical indicator',16,amber,True)
for j,(u,v) in enumerate(sorted((u,v) for u,vs in links.items() for v in vs)):
 y=210+j*46;chip(u,x,y,283,32);arrow(x+290,y+16,x+364,y+16,amber,[6,3]);chip(v,x+374,y,382,32)
text(x,1555,'Evidence requires context',21,navy,True)
for j,s in enumerate(['A dotted violet line means member_of. A dashed amber arrow means has_indicator.','28 conditional indicators have evidence links. Eleven related findings have dimensional relevance only.','Five candidate evidence links were rejected and six were deferred. Neither set is drawn here.','Consult Indicator Conditions for alternative explanations and additional evidence requirements.']):
 text(x,1592+27*j,s,14,gray)
end('03_Relationships','Group membership is a retrieval aid. It does not establish the presence, cause or diagnosis of a symptom. All IDs refer to the same frozen inventory.')
