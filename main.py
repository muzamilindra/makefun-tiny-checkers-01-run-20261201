import os,json
from http.client import HTTPConnection as H
from urllib.parse import urlsplit as U

def main():
 B=int(os.environ.get("CK_BUDGET","20000"))
 X=[(i%4*2+(i>>2&1),i>>2)for i in range(32)]
 I={(x,y):y*4+(x>>1)for y in range(8)for x in range(8)if(x+y)%2==0}
 N=[tuple((dx,dy,I.get((x+dx,y+dy)),I.get((x+2*dx,y+2*dy)))for dx in(-1,1)for dy in(-1,1))for x,y in X]
 TB=[tuple((a,c)for dx,dy,a,c in n if a!=None and dy>0)for n in N]
 TW=[tuple((a,c)for dx,dy,a,c in n if a!=None and dy<0)for n in N]
 TK=[tuple((a,c)for dx,dy,a,c in n if a!=None)for n in N]
 A=(0,2,5,9,14,20,27,35)
 def gen(b,s):
  C=[];P=[]
  for i in range(32):
   p=b[i]
   if p*s<=0:continue
   k=abs(p)==2;r=7 if p>0 else 0
   for a,c in TK[i] if k else(TB[i] if p>0 else TW[i]):
    if c!=None and b[a]*p<0 and b[c]==0:
     n=b[:];n[i]=0;n[a]=0;t=X[c][1]==r
     v=(2 if p>0 else -2)if(not k and t)else p
     n[c]=v
     if t:C.append((n,(i,c),1))
     else:
      q=ch(n,c,p,(i,c),k)
      C+=q if q else[(n,(i,c),1)]
    elif b[a]==0:
     n=b[:];n[i]=0
     n[a]=(2 if p>0 else -2)if(not k and X[a][1]==r)else p
     P.append((n,(i,a),0))
  return C or P
 def ch(n,i,p,t,k):
  o=[]
  for a,c in TK[i]if k else(TB[i]if p>0 else TW[i]):
   if c==None or n[a]*p>=0 or n[c]!=0:continue
   m=n[:];m[i]=0;m[a]=0;t2=X[c][1]==(7 if p>0 else 0)
   m[c]=(2 if p>0 else -2)if(not k and t2)else p
   if t2:o.append((m,t+(c,),1))
   else:
    q=ch(m,c,p,t+(c,),k)
    o+=q if q else[(m,t+(c,),1)]
  return o
 def ev(b,s):
  v=0;m=0;z=0
  for i in range(32):
   p=b[i]
   if p==0:continue
   x,y=X[i];z+=1
   if abs(p)==2:
    w=169+(8 if 1<=x<=6 and 1<=y<=6 else 0)-(10 if x in(0,7)else 0)
   else:
    y2=y if p>0 else 7-y
    w=100+A[y2]+(10 if y2==0 else 0)-(9 if x in(0,7)else 5 if 2<=y2<=4 else 0)
   if p>0:m+=1;v+=w
   else:m-=1;v-=w
  return (v+m*(24-z)//5+3)*s
 T={};K={};HS={};NN=[0,0]
 def ab(b,s,d,a,be,q,pl):
  NN[0]+=1
  if NN[0]>NN[1]:raise X0
  if q>=40:return 0
  k=(tuple(b),s);e=T.get(k);tm=None
  if e:
   tm=e[3]
   if e[0]>=d:
    f,v=e[1],e[2]
    if f==0:return v
    if f==1 and v>=be:return v
    if f==2 and v<=a:return v
  ms=gen(b,s)
  if not ms:return -8000+pl
  c0=ms[0][2]
  if d<=0 and not c0:return ev(b,s)
  if len(ms)==1:
   n,t,c=ms[0]
   return -ab(n,-s,d if c else d-1,-be,-a,1 if c else q+1,pl+1)
  km=K.get(pl);o=[]
  for n,t,c in ms:
   v=100*c+(len(t) if c else 0)
   v+=5000 if t==tm else 400 if t==km else HS.get(t,0)
   o.append((v,n,t,c))
  o.sort(key=lambda z:-z[0])
  be0=a;f3=True;bv=-99999;bm=None
  for v0,n,t,c in o:
   if f3:
    v=-ab(n,-s,d-1,-be,-a,0 if c else q+1,pl+1);f3=False
   else:
    v=-ab(n,-s,d-1,-a-1,-a,0 if c else q+1,pl+1)
    if a<v<be:v=-ab(n,-s,d-1,-be,-a,0 if c else q+1,pl+1)
   if v>bv:
    bv=v;bm=t
    if v>a:
     a=v
     if a>=be:
      if not c:K[pl]=t;HS[t]=HS.get(t,0)+d*d
      break
  T[k]=(d,0 if be0<bv<be else(1 if bv>=be else 2),bv,bm)
  return bv
 def best(b,s,nc):
  NN[0]=0;NN[1]=B
  ms=gen(b,s)
  if len(ms)==1:return ms[0][1]
  e=T.get((tuple(b),s))
  if e and e[3]:ms=[m for m in ms if m[1]==e[3]]+[m for m in ms if m[1]!=e[3]]
  bt=ms[0][1]
  for d in range(1,40):
   try:
    a=-99999;cur=None
    for n,t,c in ms:
     NN[0]+=1
     if NN[0]>NN[1]:raise X0
     v=-ab(n,-s,d-1,-99999,-a,1 if c else nc+1,1)
     if v>a:a=v;cur=(n,t,c)
    bt=cur[1];ms=[cur]+[m for m in ms if m[1]!=cur[1]]
   except X0:break
  return bt
 u=U(os.environ["MAKEFUN_ENV_URL"]);c=H(u.hostname,u.port)
 def po(p,o):
  c.request("POST",p,json.dumps(o),{"content-type":"application/json"})
  return json.loads(c.getresponse().read())
 F="abcdefgh"
 while 1:
  g=po("/game",{})
  if g.get("status")=="done":break
  while g.get("status")=="your_move":
   f=g["position"].split();b=[{"b":1,"B":2,"w":-1,"W":-2}.get(y,0)for y in f[0]]
   s=1 if f[1]=="b"else -1
   T.clear();K.clear();HS.clear()
   t=best(b,s,int(f[2]))
   v="".join(F[X[i][0]]+str(X[i][1]+1)for i in t)
   g=po("/move",{"game":g["game"],"move":v if v in g["legal_moves"]else g["legal_moves"][0]})
class X0(Exception):pass
if os.environ.get("MAKEFUN_ENV_URL"):main()
