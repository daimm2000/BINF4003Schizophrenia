# Rscript --vanilla Figure_1.R  (macOS Quartz, Arial)
library(grid)
path <- grep("^--file=", commandArgs(FALSE), value=TRUE)
if(length(path)) setwd(dirname(normalizePath(sub("^--file=", "", path[1]))))
nodes <- read.csv("nodes.csv", na.strings=c("", "NA"))
counts <- as.integer(table(nodes$level))
example <- nodes[match(c("O00","O01","N028","HP:0008765","N049","N006"), nodes$id),]
stopifnot(all(example$level==1:6),sum(counts)==155,nrow(nodes)==157,
          sum(nodes$dimension=="Positive",na.rm=TRUE)==89,
          sum(nodes$dimension=="Negative",na.rm=TRUE)==54)
W <- 183
H <- 141
quartz(type="pdf",file="Figure_1.pdf",width=W/25.4,height=H/25.4,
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
txt(1.5,3,"a",TRUE)
txt(6,3,"Taxonomy construction",TRUE,"left")
txt(54,9.5,"Guidelines, diagnostic standards and assessments",TRUE)
txt(146.5,9.5,"Human Phenotype Ontology (HPO)",TRUE)
stage <- function(y,a,b){
  frame(6,y,96,9)
  txt(26.5,y+4.5,a)
  stroke(c(49,58),rep(y+4.5,2),TRUE)
  txt(80,y+4.5,b)
}
stage(13,"612 source occurrences","405 distinct review entries")
stage(27,"277 entries checked in context","186 entries for normalization")
stage(41,"126 candidate concepts","92 clinical concepts")
for(y in c(22,36)) stroke(c(54,54),c(y,y+4.8),TRUE)
frame(112,13,69,9)
txt(146.5,17.5,"19,894 active HPO terms")
stroke(c(146.5,146.5),c(22,28))
txt(146.5,31.5,"Screen for relevant clinical findings")
stroke(c(146.5,146.5),c(35,40.8),TRUE)
frame(112,41,69,9)
txt(146.5,45.5,"59 HPO terms in scope")
stroke(c(54,54,146.5,146.5),c(50,53,53,50))
stroke(c(93.5,93.5),c(53,56.8),TRUE)
frame(6,57,175,11)
txt(93.5,60.3,"Match terms and definitions and check parent concepts",TRUE)
txt(93.5,64.7,"9 exact and 12 close matches among 92 concepts; 8 concepts reused HPO identifiers")
stroke(c(93.5,93.5),c(68,72.8),TRUE)
frame(6,73,175,11)
txt(93.5,76.3,"143 clinical entries (84 local and 59 HPO)",TRUE)
txt(93.5,80.7,"89 in the positive dimension and 54 in the negative dimension")
txt(1.5,90,"b",TRUE)
txt(6,90,"Six-level hierarchy",TRUE,"left")
txt(181,90,"157 nodes (155 in the hierarchy and 2 retrieval groups)",TRUE,"right")
txt(6,97,"Level",TRUE,"left")
txt(20,97,"Number of nodes by deepest level",TRUE,"left")
txt(110,97,"Example subtype path",TRUE,"left")
ys <- 102+6*(0:5)
scale <- function(n) 20+n*.81
stroke(c(20,20,scale(90)),c(99.5,135,135))
for(tick in seq(0,80,20)){
  x <- scale(tick)
  stroke(c(x,x),c(135,136))
  txt(x,138.5,tick)
}
for(i in 1:6){
  y <- ys[i]
  txt(9,y,i)
  x <- scale(counts[i])
  stroke(c(20,x),c(y,y),weight=1)
  grid.circle(u(x),u(y),r=unit(.92,"mm"),gp=gpar(col=NA,fill="black"))
  txt(x+2.1,y,counts[i],TRUE,"left")
  if(i<6) stroke(c(111,111),c(y+.8,y+5.2),TRUE)
  grid.rect(u(111),u(y),unit(1.45,"mm"),unit(1.45,"mm"),gp=gpar(fill="black",col=NA))
  txt(114,y,example$name[i],FALSE,"left")
}
dev.off()
