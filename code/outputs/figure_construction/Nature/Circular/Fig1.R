# Rscript --vanilla Figure_1.R  (macOS Quartz, Arial)
library(grid)
path <- grep("^--file=", commandArgs(FALSE), value=TRUE)
if(length(path)) setwd(dirname(normalizePath(sub("^--file=", "", path[1]))))
render <- function(current,filename){
W <- 183
H <- 188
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
panel(1,3,"a","Identification and screening of symptom concepts")
panel(1,42,"b","Clinical hierarchy (6 levels, 157 nodes)")
panel(98,42,"c","Concept alignment with HPO")
panel(1,146,"d","Mean annotation scores")
panel(98,146,"e","Evaluation design")
for(y in c(37,141))grid.lines(u(c(1,182)),u(c(y,y)),gp=gpar(col="#B6C2CA",lwd=.5))
cols <- c("#006D66","#36AFA1","#477BB3","#AA87C4","#E99142","#98A5AD","#BC4D68")
labs <- c("Exact","Close","Broader","Narrower","Related","No adequate match","Unresolved")
palette <- setNames(c(cols,"#CDD8E3","white"),c(labs,"HPO","Structure"))
for(j in 1:2){
 y <- c(13,28)[j]
 for(i in 1:3){
  if(j==2 && i==2)next
  x <- c(18,53,86)[i]
  txt(x,y-2,c("612","405","92","19,894","59","59")[i+3*(j-1)],TRUE)
  txt(x,y+2.5,c("Source occurrences","Review entries","Clinical concepts","Active HPO terms","Relevant terms","HPO identifiers")[i+3*(j-1)])
  if(i<3 && j==1)arr(x+11,y-2,x+22,y-2)
 }
}
arr(97,11,112,11)
txt(125,11,"84",TRUE);txt(125,15.5,"Local identifiers")
txt(86,20.7,"8 reused HPO identifiers")
arr(86,17,86,18.6)
stroke(c(86,86),c(22.6,24.2))
arr(29,26,75,26)
txt(52,30.5,"Clinical screening")
stroke(c(97,140,140,136),c(26,26,11,11))
arr(140,18.5,148,18.5)
txt(165,12,"143 clinical entries",TRUE)
txt(165,18.5,"89 positive")
txt(165,24.5,"54 negative")
tree <- read.csv("layout.csv",stringsAsFactors=FALSE)
t <- tree[!duplicated(tree$id),]
stopifnot(nrow(t)==155, sum(t$kind %in% labs)==92)
root <- "O00"
pos <- list()
leaf <- 0
walk <- function(k,depth){
 kids <- t$id[t$parent==k]
 if(!length(kids)){
   leaf <<- leaf+1
   angle <- leaf
   radius <- 38
 } else {
   a <- sapply(kids,walk,depth=depth+1)
   angle <- mean(range(a))
   radius <- c(0,11,20,27,33)[depth+1]
 }
 pos[[k]] <<- c(angle,radius)
 angle
}
walk(root,0)
xy <- function(k){
 p <- pos[[k]]
 theta <- (p[1]-pos[['N045']][1])*2*pi/leaf-pi/2
 c(48,96)+p[2]*c(cos(theta),sin(theta))
}
for(i in which(tree$id!=root)){
 a <- xy(tree$id[i]);b <- xy(tree$parent[i])
 grid.lines(u(c(a[1],b[1])),u(c(a[2],b[2])),gp=gpar(col=if(tree$type[i]=='is_a')'#96A6AD' else '#B9C5CA',lty=if(tree$type[i]=='is_a')1 else 2,lwd=.54))
}
for(i in seq_len(nrow(t))){
 a <- xy(t$id[i]);dot(a[1],a[2],palette[t$kind[i]],if(t$kind[i]=="Structure") .93 else .70)
}
dot(48,96,"black",1.52);dot(48,96,"white",1.27);dot(48,96,"black",.49)
dot(7,48,"black");txt(10,48,"Root",FALSE,"left")
dot(22,48,"white");txt(25,48,"Structural node",FALSE,"left")
dot(50,48,palette["HPO"]);txt(53,48,"Additional HPO term",FALSE,"left")
txt(45,53,"Thought echo",FALSE,"right");stroke(c(46,48,48),c(53,53,56.7))
txt(28,56,"Anticipatory anhedonia",FALSE,"right")
stroke(c(29,31,33),c(56,56,59.6))
txt(103,49,"21 of 92 concepts (22.8%)",TRUE,"left")
txt(103,54,"had an exact or close match.",FALSE,"left")
for(i in 1:7){
 y <- 64+(i-1)*10
 val <- sum(t$kind==labs[i])
 txt(103,y,labs[i],FALSE,"left")
 grid.rect(u(133),u(y),unit(val*1.25,"mm"),unit(4,"mm"),just=c("left","centre"),gp=gpar(fill=cols[i],col=NA))
 txt(135+val*1.25,y,val,TRUE,"left")
}
stroke(c(133,176.75),c(130,130))
for(v in seq(0,35,5)){x <- 133+1.25*v;stroke(c(x,x),c(130,131));txt(x,134,v)}
txt(155,138,"Clinical concepts (n)")
mark <- function(x,y,ext){
 if(ext)dot(x,y,"#A23C66",.9) else grid.rect(u(x),u(y),unit(1.7,"mm"),unit(1.7,"mm"),gp=gpar(fill="#1C2931",col=NA))
}
mark(7,152,FALSE);txt(10,152,"Full HPO",FALSE,"left")
mark(30,152,TRUE);txt(33,152,"Extended taxonomy",FALSE,"left")
for(i in 1:2){
 y <- c(161,173)[i]
 txt(6,y,c("GPT-6.2 Sol","Claude Sonnet 5.5")[i],FALSE,"left")
 a <- c(4.105,3.495)[i];b <- c(4.120,3.765)[i]
 x <- 42+(a-3.4)*50;z <- 42+(b-3.4)*50
 stroke(c(x,z),c(y-1.2,y+1.2))
 mark(x,y-1.2,FALSE);mark(z,y+1.2,TRUE)
 txt(x-2,y-1.2,sprintf("%.3f",a),FALSE,"right")
 txt(z+2,y+1.2,sprintf("%.3f",b),TRUE,"left")
}
stroke(c(42,87),c(179,179))
for(j in 0:3){x <- 42+15*j;stroke(c(x,x),c(179,180));txt(x,182,sprintf("%.1f",3.4+.3*j))}
txt(64,186,"Weighted score")
for(i in 1:3){
 y <- 154+12*(i-1)
 txt(103,y,c("20 definitions","20 subtype relationships","20 paired passages")[i],TRUE,"left")
 txt(103,y+4.4,c("Source fidelity, boundaries and clarity","Subsumption, relation type and placement","Full HPO versus extended taxonomy")[i],FALSE,"left")
}
dev.off()
}
render(TRUE,"Fig1.pdf")
