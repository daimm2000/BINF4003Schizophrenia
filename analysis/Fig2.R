# Rscript --vanilla Fig2.R  (macOS Quartz, Arial)
library(grid)
path <- grep("^--file=", commandArgs(FALSE), value=TRUE)
if(length(path)) setwd(dirname(normalizePath(sub("^--file=", "", path[1]))))
render <- function(current,filename){
W <- 183
H <- 133
quartz(type="pdf",file=filename,width=W/25.4,height=H/25.4,
       family="Arial",pointsize=7,bg="white")
grid.newpage()
pushViewport(viewport(xscale=c(0,W),yscale=c(H,0)))
u <- function(x) unit(x,"native")
txt <- function(x,y,s,bold=FALSE,align="centre"){
  grid.text(s,u(x),u(y),just=c(align,"centre"),
            gp=gpar(fontfamily="Arial",fontsize=7,fontface=if(bold) "bold" else "plain"))
}
d=rbind(read.csv("ab.csv"),read.csv("sensitivity.csv"))
getmean=function(model,group,ids){
 a=d[d$model==model & d$group==group,]
 b=a[match(ids,a$criterion),]
 stopifnot(all(b$n==ifelse(group %in% c("active","definition"),20,16)),all(is.finite(b$mean)))
 b$mean
}
line=function(x,y,xx,yy,color="black")grid.lines(u(c(x,xx)),u(c(y,yy)),gp=gpar(col=color,lwd=.6))
boxbar=function(x,y,w,h,col)grid.rect(u(x),u(y),u(w),u(h),just=c("centre","top"),gp=gpar(fill=col,col=NA))
judges=c("GPT-6.2 Sol","Claude Sonnet 5.5")
jc=c("#247B79","#7964A4")
tc=c("#273640","#AF3964")
key=function(x,y,col,label){boxbar(x,y+1,2,2,col);txt(x+2.5,y,label,FALSE,"left")}
panel=function(x,y,v,labs,cols){
 n=nrow(v)
 for(i in 0:5){
  txt(x-2,y-i*7,i,FALSE,"right")
  line(x-0.8,y-i*7,if(i==0)x+76 else x,y-i*7)
 }
 grid.text("Mean score",u(x-9),u(y-17.5),rot=90,gp=gpar(fontfamily="Arial",fontsize=7))
 for(i in 1:n){
  mid=x+76*(i-.5)/n
  txt(mid,y+5,labs[i])
  for(j in 1:2){
   xx=mid+(j-1.5)*if(n==3)8 else 7
   h=v[i,j]*7
   boxbar(xx,y,if(n==3)7 else 6,h,cols[j])
   txt(xx,y-h-1.8,sprintf(if(i==5)"%.3f" else "%.2f",v[i,j]))
  }
 }
 line(x,y,x,y-35)
}
for(k in 1:2){
 x=(k-1)*93
 txt(x+2,4,letters[k],TRUE)
 txt(x+7,4,c("Concept definitions","Hierarchy")[k],TRUE,"left")
 for(j in 1:2)key(x+15+29*(j-1),10,jc[j],judges[j])
 v=sapply(c("gpt","claude"),function(m)getmean(m,c("definition","active")[k],paste0(LETTERS[k],1:3)))
 panel(x+12,51,v,if(k==1)c("Source fidelity","Boundary clarity","Operational clarity") else c("Subsumption validity","Relation type","Placement specificity"),jc)
}
line(1,61,181,61,"#AABAC5")
txt(2,66,"c",TRUE)
txt(7,66,"Case annotation (16 pairs with different codes)",TRUE,"left")
key(111,66,tc[1],"Full HPO")
key(135,66,tc[2],"Extended taxonomy")
for(k in 1:2){
 x=(k-1)*93
 txt(x+50,74,judges[k],TRUE)
 v=sapply(c("HPO","Extended"),function(g)getmean(c("gpt","claude")[k],g,paste0("C",1:4)))
 v=rbind(v,c(.3,.3,.2,.2)%*%v)
 stopifnot(max(abs(v[5,]-list(c(4.06875,4.125),c(3.425,3.79375))[[k]]))<1e-7)
 panel(x+12,116,v,c("Evidence\nsupport","Appropriate\nspecificity","Context\nfidelity","Information\npreservation","Weighted\nmean"),tc)
}
dev.off()
}
render(TRUE,"../img/Fig2.pdf")
