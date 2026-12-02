import json,os,urllib.request as U,urllib.error as E;URL=os.environ.get("MAKEFUN_ENV_URL","");M=100000
B2={1<<i:i for i in range(32)};JK=[];JM=[[],[]];SK=[];SM=[[],[]];MP=[0]*32;KP=[0]*32;AH=[[0]*32,[0]*32];MD={}
RUN=(0,0,3,8,16,28,45);R=[s//4 for s in range(32)];F=[(s%4)*2+s//4%2 for s in range(32)];ST=[-1]*128;JU=[-1]*128
for s in range(32):
 r,f=R[s],F[s]
 for d,(dr,df) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r1,f1=r+dr,f+df
  if 0<=r1<8 and 0<=f1<8:
   ST[s*4+d]=r1*4+(f1>>1);r2,f2=r+2*dr,f+2*df
   if 0<=r2<8 and 0<=f2<8:JU[s*4+d]=r2*4+(f2>>1)
JK=[tuple((1<<ST[s*4+d],1<<JU[s*4+d],JU[s*4+d])for d in range(4)if JU[s*4+d]>=0)for s in range(32)]
JM=[[tuple((1<<ST[s*4+d],1<<JU[s*4+d],JU[s*4+d])for d in range(sd*2,sd*2+2)if JU[s*4+d]>=0)for s in range(32)]for sd in(0,1)]
SK=[tuple((1<<ST[s*4+d],ST[s*4+d])for d in range(4)if ST[s*4+d]>=0)for s in range(32)]
SM=[[tuple((1<<ST[s*4+d],s|ST[s*4+d]<<5|(1024 if(ST[s*4+d]>27 if sd==0 else ST[s*4+d]<4)else 0))for d in range(sd*2,sd*2+2)if ST[s*4+d]>=0)for s in range(32)]for sd in(0,1)]
for s in range(32):
 r,f=R[s],F[s];m=r*(r+1)//2+(4 if 2<=r<=5 and 2<=f<=5 else 0)-(2 if f in(0,7)else 0)
 if r==0:m+=8 if f in(2,6)else 4 if f==4 else 0
 MP[s]=m;KP[s]=4*min(f,7-f)+4*min(r,7-r)-8
 for t in range(32):
  if R[t]>r and abs(F[t]-f)<=R[t]-r:AH[0][s]|=1<<t
  if R[t]<r and abs(F[t]-f)<=r-R[t]:AH[1][s]|=1<<t
def J(start,sq,tab,occ,them,taken,crown,out,man):
 t=taken
 for mb,lb,ls in tab[sq]:
  if occ&lb or not them&mb:continue
  t=taken|mb
  if man and crown&lb:out.append((start|ls<<5|1024,t))
  else:J(start,ls,tab,occ&~mb,them&~mb,t,crown,out,man)
 if t==taken and taken:out.append((start|sq<<5,taken))
def G(b,w,k,side):
 us,them=(b,w)if side==0 else(w,b);occ=us|them;crown=(0xF0000000,15)[side];out=[];m=us
 while m:
  l=m&-m;m^=l;s=B2[l]
  if k&l:J(s,s,JK,occ&~l,them,0,crown,out,False)
  else:J(s,s,JM[side],occ&~l,them,0,crown,out,True)
 if out:return out
 m=us
 while m:
  l=m&-m;m^=l;s=B2[l]
  if k&l:
   for tb,to in SK[s]:
    if not occ&tb:out.append((s|to<<5,0))
  else:
   for tb,pm in SM[side][s]:
    if not occ&tb:out.append((pm,0))
 return out
def V(b,w,k,side):
 bm,wm,bk,wk=b&~k,w&~k,b&k,w&k;occ=b|w;mat=100*(bm.bit_count()-wm.bit_count())+275*(bk.bit_count()-wk.bit_count())
 sc=mat+int(mat*(24-occ.bit_count())/64)
 def cs(men,kings,foe,fk,sd):
  s=0;m=men
  while m:
   l=m&-m;m^=l;i=B2[l];s+=MP[i if sd==0 else 31-i]+sum(not occ&tb for tb,_ in SM[sd][i])
   if not AH[sd][i]&foe:s+=RUN[i//4 if sd==0 else 7-i//4]>>(1 if fk else 0)
  m=kings
  while m:
   l=m&-m;m^=l;i=B2[l];s+=KP[i]+2*sum(not occ&tb for tb,_ in SK[i])
  return s
 sc+=cs(bm,bk,w,wk,0)-cs(wm,wk,b,bk,1)
 return sc if side==0 else -sc
TT={};KIL=[[0,0]for _ in range(128)];HIS=[0]*2048;nodes=0;budget=0;TM=[0]
class X(Exception):pass
def N(b,w,k,side,quiet,gply,depth,alpha,beta,ply):
 global nodes;nodes+=1
 if nodes>budget:raise X
 if quiet>=40:return 0
 moves=G(b,w,k,side)
 if not moves:return -M+ply
 if gply>=400:return 0
 if len(moves)==1:depth+=1
 if ply>=120 or depth<=0 and moves[0][1]==0:return V(b,w,k,side)
 if depth<0:depth=0
 key=b|w<<32|k<<64|side<<96|quiet<<97|min(400-gply,99)<<103;ttmv=None;ent=TT.get(key)
 if ent:
  ed,flag,es,ttmv=ent
  if ed>=depth:
   s=es+ply if es>M-128 else es-ply if es<-M+128 else es
   if flag==0 or flag==1 and s>=beta or flag==2 and s<=alpha:return s
 k0,k1=KIL[ply];hb=side*1024;scored=[]
 for mv,caps in moves:
  if(mv,caps)==ttmv:sc=1<<30
  elif caps:sc=(1<<28)+100*caps.bit_count()+175*(caps&k).bit_count()+(64 if mv&1024 else 0)
  elif mv&1024:sc=1<<26
  elif(mv,caps)==k0:sc=(1<<24)+1
  elif(mv,caps)==k1:sc=1<<24
  else:sc=HIS[hb+(mv&1023)]
  scored.append((sc,mv,caps))
 scored.sort(reverse=True);a0=alpha;best=-M-1;bestmv=(scored[0][1],scored[0][2])
 for i,(sc,mv,caps) in enumerate(scored):
  fb,tb=1<<(mv&31),1<<(mv>>5&31)
  if side==0:b2=b^fb|tb;w2=w&~caps
  else:w2=w^fb|tb;b2=b&~caps
  k2=k&~caps
  if k2&fb:k2=k2&~fb|tb
  elif mv&1024:k2|=tb
  nq=0 if caps else quiet+1
  if i==0:s=-N(b2,w2,k2,side^1,nq,gply+1,depth-1,-beta,-alpha,ply+1)
  else:
   red=(2 if i>=6 else 1)if depth>=3 and i>=2 and not caps and not mv&1024 else 0
   s=-N(b2,w2,k2,side^1,nq,gply+1,depth-1-red,-alpha-1,-alpha,ply+1)
   if s>alpha and(red or s<beta):s=-N(b2,w2,k2,side^1,nq,gply+1,depth-1,-beta,-alpha,ply+1)
  if s>best:best,bestmv=s,(mv,caps)
  if s>alpha:alpha=s
  if alpha>=beta:
   if not caps and not mv&1024:
    if KIL[ply][0]!=(mv,caps):KIL[ply][1]=KIL[ply][0];KIL[ply][0]=(mv,caps)
    HIS[hb+(mv&1023)]+=depth*depth+1
   break
 TT[key]=(depth,2 if best<=a0 else 1 if best>=beta else 0,best-ply if best>M-128 else best+ply if best<-M+128 else best,bestmv)
 return best
def S(b,w,k,side,quiet,gply,rating=1300):
 global nodes,budget;moves=G(b,w,k,side)
 if not moves:return(0,0)
 if len(moves)==1:return moves[0]
 pieces=(b|w).bit_count()
 budget=int((4000+3000*((rating>999)+(rating>1249)+(rating>1449)+(rating>1749)))*(1+.25*((pieces<13)+(pieces<9))+.4*(pieces<6))*(1.3 if gply<8 else 1)*(1 if TM[0]<700 else .75 if TM[0]<1000 else .55))
 budget=min(budget,40000);scored=[(0,mv)for mv in moves];best=moves[0];nodes=0;prev=0
 for depth in range(1,19+8*(pieces<13)+18*(pieces<9)):
  lo,hi=(-M-1,M+1)if depth<3 else(prev-40,prev+40)
  while True:
   try:
    alpha=lo;res=[]
    for _,(mv,caps)in scored:
     fb,tb=1<<(mv&31),1<<(mv>>5&31)
     if side==0:b2=b^fb|tb;w2=w&~caps
     else:w2=w^fb|tb;b2=b&~caps
     k2=k&~caps
     if k2&fb:k2=k2&~fb|tb
     elif mv&1024:k2|=tb
     s=-N(b2,w2,k2,side^1,0 if caps else quiet+1,gply+1,depth-1,-hi,-alpha,1);res.append((-s,(mv,caps)))
     if s>alpha:alpha=s
     if alpha>=hi:break
   except X:res=None;break
   if alpha<=lo and lo>-M-1:lo=-M-1;continue
   if alpha>=hi and hi<M+1:hi=M+1;continue
   break
  if res is None:break
  prev=alpha;res.sort();scored=res;best=res[0][1]
  if alpha>=M-128:break
  if nodes>budget:break
 if len(TT)>400000:TT.clear()
 return best
def C(g):
 TM[0]+=1;p=g["position"].split();s0=p[0]
 b=sum(1<<i for i,c in enumerate(s0)if c in"bB");w=sum(1<<i for i,c in enumerate(s0)if c in"wW");k=sum(1<<i for i,c in enumerate(s0)if c in"BW")
 mv,caps=S(b,w,k,p[1]=="w",int(p[2]),g["plies"],g.get("opponent_rating",1300));frm,to=mv&31,mv>>5&31
 for lm in g["legal_moves"]:
  sq=[(int(lm[i+1])-1)*4+((ord(lm[i])-97)>>1)for i in range(0,len(lm),2)]
  if sq[0]==frm and sq[-1]==to and sum(1<<(((R[x]+R[y])//2)*4+((F[x]+F[y])>>2))for x,y in zip(sq,sq[1:])if abs(R[y]-R[x])==2)==caps:return lm
 return g["legal_moves"][0]
def post(p,d):
 return json.load(U.urlopen(U.Request(URL+p,data=json.dumps(d).encode(),headers={"content-type":"application/json"})))
if __name__=="__main__":
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   try:mv=C(g)
   except Exception:mv=g["legal_moves"][0]
   try:g=post("/move",{"game":g["game"],"move":mv})
   except E.HTTPError:
    g=post("/game",{})
    if g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
