# Bitboards, negamax + TT, fixed node budget.
import json,os,sys,urllib.request
MATE=100000;BUDGET=20000;FILES="abcdefgh"
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no MAKEFUN_ENV_URL")
def post(p, b):
 try:return json.loads(urllib.request.urlopen(urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"Content-Type":"application/json"})).read())
 except Exception:return None
D=((1,-1),(1,1),(-1,-1),(-1,1))
def _nb(i,a,b,k):
 r=i//4+a*k;f=(i%4)*2+i//4%2+b*k;return r*4+(f-r%2)//2 if 0<=r<8 and 0<=f<8 and f%2==r%2 else -1
STEP=[[_nb(i,a,b,1)for a,b in D]for i in range(32)];JUMP=[[_nb(i,a,b,2)for a,b in D]for i in range(32)]
def sq_name(s):return FILES[(s%4)*2+s//4%2]+str(s//4+1)
def jumps(B,W,K,side,path,caps,out):
 s=path[-1];kg=K>>s&1;e=0
 for a in range(4):
  if kg==0 and D[a][0]!=1-2*side:continue
  m=STEP[s][a];t=JUMP[s][a]
  if t<0 or (W,B)[side]>>m&1==0 or (B|W)>>t&1:continue
  e=1;S=1<<s;T=1<<t;M=1<<m;C=caps|M;P=(*path,t)
  if kg==0 and t//4==7-7*side:out+=[(P,C)];continue
  jumps(*((B^S|T,W^M)if side<1 else(B^M,W^S|T)),(K&~M&~S|T)if kg else K&~M,side,P,C,out)
 if caps and e==0:out+=[(path,caps)]
def gen_moves(B,W,K,side):
 out=[];o=B if side==0 else W;q=o;U=B|W;f=1-2*side
 while q:
  b=q&-q;q^=b;jumps(B,W,K,side,(b.bit_length()-1,),0,out)
 if out:return out
 while o:
  b=o&-o;o^=b;s=b.bit_length()-1;kg=K>>s&1
  for a,(dr,df) in enumerate(D):
   if not kg and dr!=f:continue
   if (t:=STEP[s][a])>=0 and not U>>t&1:out.append(((s,t),0))
 return out
def parse(s):
 B=W=K=0
 for i,c in enumerate(s[:32]):
  B|=(c in'bB')<<i;W|=(c in'wW')<<i;K|=c.isupper()<<i
 return B,W,K,s[33]=='w'
def move_str(m):return ''.join(sq_name(i)for i in m[0])
P1=2,4,5,3,5,7,6,4,8,10,11,9,13,15,14,12,16,18,19,17,21,23,22,20,26,28,29,27,0,0,0,0
P2=0,4,6,2,4,8,6,2,4,8,10,6,8,12,10,6,6,10,12,8,6,10,8,4,2,6,8,4,2,6,4,0
def ev(B,W,K,d):
 m=B|W;a=t=0;c=m.bit_count()
 while m>0:
  b=m&-m;m^=b;i=b.bit_length()-1;v=100+50*(K&b>0);T=P2 if K&b else P1;a+=v if B&b else -v;t+=T[i]if B&b else -T[31-i]
 s=a+t+(24-c)*a//96
 return s if not d else -s
TT={}
KIL=[[0,0]for _ in range(64)];HIS=[0]*2048;N=[0];AB=[0]
class E(Exception):pass
def ap(B,W,K,s,m):
 p,c=m;a=p[0];b=p[-1];o=1<<a|1<<b;k=K>>a&1
 if s:W^=o;B&=~c
 else:B^=o;W&=~c
 K&=~o&~c
 if k or b//4==7-7*s:K|=1<<b
 return B,W,K
def qs(B,W,K,s,a,b):
 N[0]+=1;
 if BUDGET<N[0]:AB[0]=1;raise E
 v=ev(B,W,K,s);a=max(a,v)
 if v>=b:return v
 C=[x for x in gen_moves(B,W,K,s) if x[1]]
 C.sort(key=lambda x:-x[1].bit_count())
 for x in C:
  a=max(a,-qs(*ap(B,W,K,s,x),1-s,-b,-a))
  if a>=b:return a
 return a
def sr(B,W,K,s,d,a,b,p):
 N[0]+=1;
 if BUDGET<N[0]:AB[0]=1;raise E
 if d<1:return qs(B,W,K,s,a,b)
 k=B,W,K,s;e=TT.get(k,(0,0,0,0))
 if e[0]>=d:
  if e[2]<1:return e[1]
  if e[2]==1:a=max(a,e[1])
  else:b=min(b,e[1])
  if a>=b:return e[1]
 if not(ms:=gen_moves(B,W,K,s)):return p-MATE
 ms.sort(key=lambda m:(m!=e[3],-sum(map(int.bit_count,(m[1],m[1]&K))),m[0][-1]//4!=7-7*s,m not in KIL[p],-HIS[s<<10|m[0][0]<<5|m[0][-1]]));a0=a;bv=-MATE;bm=0
 for i,x in enumerate(ms):
  P,Q,R=ap(B,W,K,s,x);D=d-1-(not x[1] and i>2 and d>2)
  v=-sr(P,Q,R,1-s,D,-(b if i<1 else a+1),-a,p+1)
  if i and a<v<b:v=-sr(P,Q,R,1-s,d-1,-b,-a,p+1)
  if bv<v:bv=v;bm=x
  if a<v:a=v
  if b<=v:
   if not x[1]:KIL[p]=[x,KIL[p][0]];HIS[s<<10|x[0][0]<<5|x[0][-1]]+=d*d
   break;
 TT[k]=d,bv,(bv>=b)+(bv<=a0)*2,bm
 return bv+0
def rt(B,W,K,s,ms):
 N[0]=0
 if len(ms)<2:return ms[0]if ms else((),0)
 c=ms[0];d=0
 try:
  while d<48:
   d+=1;a=-MATE;v=c
   for i,m in enumerate(ms):
    P=ap(B,W,K,s,m)
    if i:
     x=-sr(P[0],P[1],P[2],1-s,d-1,-a-1,-a,1)
     if x>a:x=-sr(P[0],P[1],P[2],1-s,d-1,-MATE,-a,1)
    else:x=-sr(P[0],P[1],P[2],1-s,d-1,-MATE,-a,1)
    if x>a:a=x;v=m
   c=v
 except E:pass
 return c
g=post("/game",{})
while g and g["status"]!="done":
 while g and g["status"]=="your_move":
  B,W,K,s=parse(g["position"])
  ms=gen_moves(B,W,K,s)
  w=move_str(rt(B,W,K,s,ms))
  if w not in g["legal_moves"]:w=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":w})
 if g:g=post("/game",{})
