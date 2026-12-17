# Rscript --vanilla Figure_1.R  (macOS Quartz, Arial)
library(grid)
path <- grep("^--file=", commandArgs(FALSE), value=TRUE)
if(length(path)) setwd(dirname(normalizePath(sub("^--file=", "", path[1]))))
render <- function(current,filename){
W <- 183
H <- 150
quartz(type="pdf",file=filename,width=W/25.4,height=H/25.4,
       family="Arial",pointsize=7,bg="white")
grid.newpage()
pushViewport(viewport(xscale=c(0,W),yscale=c(H,0)))
u <- function(x) unit(x,"native")
txt <- function(x,y,s,bold=FALSE,align="centre"){
  grid.text(s,u(x),u(y),just=c(align,"centre"),
            gp=gpar(fontfamily="Arial",fontsize=7,fontface=if(bold) "bold" else "plain"))
}
stroke <- function(x,y,tip=FALSE,weight=0.65){
  grid.lines(u(x),u(y),gp=gpar(col="black",fill="black",lwd=weight,lineend="butt"),
             arrow=if(tip) arrow(length=unit(1.35,"mm"),angle=24,type="closed") else NULL)
}
frame <- function(x,y,w,h){
  grid.rect(u(x),u(y),unit(w,"mm"),unit(h,"mm"),just=c("left","top"),
            gp=gpar(fill="white",col="black",lwd=.7))
}
box <- function(x,y,w,h,s){
 frame(x,y,w,h)
 txt(x+w/2,y+h/2,s)
}
dot <- function(x,y,c="black",r=1){
 grid.circle(u(x),u(y),r=unit(r,"mm"),gp=gpar(fill=c,lwd=.7,col=if(c=="white")"black" else c))
}
panel <- function(x,y,k,s){
 txt(x,y,k,TRUE,"left")
 txt(x+5,y,s,TRUE,"left")
}
arr <- function(x,y,x2,y2)stroke(c(x,x2),c(y,y2),TRUE)
panel(1,3,"a",if(current)"Construction of the clinical taxonomy" else "Identification and screening of symptom concepts")
if(current){
 labels <- c("612 source occurrences","405 review entries","277 entries verified","186 entries for normalization","126 candidates","92 clinical concepts")
 for(i in 1:6){
  x <- c(6,50,94)[(i-1)%%3+1]
  y <- if(i<=3) 8 else 20
  box(x,y,39,8,labels[i])
  if(i%%3!=0)arr(x+39,y+4,x+43.8,y+4)
 }
 stroke(c(133,135,135,2,2,5.8),c(12,12,18,18,24,24),TRUE)
 box(6,32,39,8,"19,894 active HPO terms")
 box(50,32,39,8,"59 relevant HPO terms")
 arr(45,36,49.8,36)
 box(94,32,39,8,"8 reused HPO identifiers")
 arr(89,36,93.8,36)
 arr(113.5,28,113.5,31.8)
 arr(133,36,137.8,36)
 frame(138,8,44,32)
 txt(160,13,"143 clinical entries",TRUE)
 txt(160,19,"59 HPO and 84 local")
 stroke(c(140,178),c(24,24),FALSE,.45)
 txt(160,29,"89 positive")
 txt(160,35,"54 negative")
}else{
 for(i in 1:3){
  y <- 11+10*(i-1)
  box(1,y-4,43,8,c("Canada, 2017","EPA, 2021","WHO ICD-10, 1992")[i])
  txt(50,y,c(54,72,116)[i],TRUE)
  stroke(c(54,58),c(y,y))
 }
 stroke(c(58,58),c(11,31));arr(58,21,63.7,21)
 frame(64,14,26,14);txt(77,18.5,"242",TRUE);txt(77,24,"Occurrences")
 arr(90,21,95.7,21)
 frame(96,14,26,14);txt(109,18.5,"201",TRUE);txt(109,24,"Review entries")
 stroke(c(122,128),c(21,21));stroke(c(128,128),c(9,33))
 for(i in 1:4){
  y <- 9+8*(i-1)
  arr(128,y,133,y);txt(138,y,c(61,45,35,60)[i],TRUE)
  txt(143,y,c("Retained concepts","Outside scope","Context or qualifiers","Deferred")[i],i==1,"left")
 }
}
panel(1,46,"b",if(current)"Clinical hierarchy (155 nodes and 2 retrieval groups)" else "Clinical hierarchy")
panel(96,46,"c","Clinical concepts aligned with HPO")
cols <- c("#006D70","#43A894","#416DA6","#9975B4","#D98327","#92A3AD","#B84363")
labs <- c(if(current)"Exact" else "Direct","Close","Broader","Narrower","Related",if(current)"No adequate match" else "Insufficient evidence","Unresolved")
vals <- if(current)c(9,12,22,11,33,3,2) else c(10,13,16,1,15,5,1)
txt(101,53,if(current)"21 of 92 exact or close matches (22.8%)" else "23 of 61 direct or close matches (37.7%)",TRUE,"left")
mx <- if(current)35 else 16
for(i in 1:7){
 y <- 60+6.6*(i-1);len <- vals[i]*43/mx
 txt(101,y,labs[i],FALSE,"left")
 grid.rect(u(132),u(y),width=unit(len,"mm"),height=unit(3.4,"mm"),just=c("left","centre"),gp=gpar(fill=cols[i],col=NA))
 txt(134+len,y,vals[i],TRUE,"left")
}
if(current){
 n <- read.csv("nodes.csv")
 mat <- table(n$level,n$origin)[,c("Structure","HPO","Local")]
 stopifnot(sum(mat)==155)
 shades <- c("black","#416DA6","#00867C")
 for(i in 1:3){
  x <- c(7,34,53)[i];dot(x,53,shades[i])
  txt(x+3,53,c("Structural","HPO","Local")[i],FALSE,"left")
 }
 for(i in 1:6){
  y <- 61+6.5*(i-1)
  txt(6,y,paste("Level",i),FALSE,"left");x <- 20
  for(j in 1:3){
   len <- mat[i,j]*.73
   if(len>0)grid.rect(u(x),u(y),width=unit(len,"mm"),height=unit(3,"mm"),just=c("left","centre"),gp=gpar(fill=shades[j],col=NA))
   x <- x+len
  }
  txt(x+2,y,sum(mat[i,]),TRUE,"left")
 }

}else{
 tree <- read.csv("tree.csv")
 root <- "SCZTX:ROOT"
 pos <- list();leaf <- 0
 visit <- function(id,depth){
  children <- tree$id[tree$parent==id]
  if(length(children)==0){leaf <<- leaf+1;centre <- leaf}
  else centre <- mean(range(sapply(children,visit,depth=depth+1)))
  pos[[id]] <<- c(centre,depth)
  centre
 }
 visit(root,0)
 xy <- function(id){
  p <- pos[[id]];theta <- p[1]*2*pi/leaf + 0.17
  c(42,76)+c(1.55*cos(theta),sin(theta))*c(0,6.5,15.4,20.3,25)[p[2]+1]
 }
 for(i in seq_len(nrow(tree))){
  a <- xy(tree$id[i]);b <- xy(tree$parent[i])
  grid.lines(u(c(a[1],b[1])),u(c(a[2],b[2])),gp=gpar(col="#84949B",lwd=.65))
 }
 for(i in seq_len(nrow(tree))){
  p <- xy(tree$id[i]);j <- match(tree$kind[i],labs)
  dot(p[1],p[2],if(is.na(j))"white" else cols[j],.73)
 }
 dot(42,76,"black",1.3);dot(42,76,"white",.55)
 dot(6,52,"black");txt(9,52,"Root",FALSE,"left")
 dot(21,52,"white");txt(24,52,"Structural node",FALSE,"left")
 dot(49,52,cols[1]);txt(52,52,"Clinical concept",FALSE,"left")
}
panel(1,110,"d",if(current)"Weighted annotation scores" else "Candidate coverage in 20 case reports")
panel(96,110,"e","Evaluation design")
dot(7,117,"black");txt(10,117,"HPO alone",FALSE,"left")
dot(32,117,"#A23C66");txt(35,117,if(current)"Extended taxonomy" else "Pooled HPO and local candidates",FALSE,"left")
for(i in 1:2){
 y <- 125+10*(i-1)
 a <- if(current)c(4.105,3.495)[i] else c(67.4,64.6)[i]
 b <- if(current)c(4.120,3.765)[i] else c(85.4,73.9)[i]
 if(current){
  txt(6,y,c("GPT-6.2 Sol","Claude Sonnet 5.5")[i],FALSE,"left")
  dot(41,y);dot(62,y,"#A23C66");txt(48,y,sprintf("%.3f",a));txt(68,y,sprintf("%.3f",b))
 }else{
  txt(6,y-1.8,c("Positive or negative","All eligible records")[i],FALSE,"left")
  txt(6,y+1.8,c("symptoms (n = 144)","(n = 280)")[i],FALSE,"left")
  x <- 42+(a-50);z <- 42+(b-50)
  stroke(c(x,z),c(y,y));dot(x,y);dot(z,y,"#A23C66")
  txt(x-2.4,y,a,FALSE,"right");txt(z+2.4,y,b,TRUE,"left")
 }
}
if(current){
 stroke(c(6,80),c(120,120),FALSE,.4)
}else{
 stroke(c(42,82),c(141,141))
 for(i in 0:4)txt(42+10*i,144,50+10*i)
 txt(62,148,"Coverage (%)")
}
for(i in 1:3){
 y <- 118+11*(i-1)
 txt(101,y,if(current)c("20 definitions","20 subtype relationships","20 paired passages")[i] else c("10 definitions","13 candidate relationships","10 paired passages")[i],TRUE,"left")
 txt(101,y+4.4,c("Source fidelity, boundaries and clarity","Subsumption, relation type and placement",if(current)"Full HPO versus extended taxonomy" else "HPO alone versus HPO with local concepts")[i],FALSE,"left")
}
dev.off()
}
render(FALSE,"Fig1.pdf")
render(TRUE,"Fig1_current.pdf")
