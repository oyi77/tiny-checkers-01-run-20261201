# Tiny checkers engine: iterative-deepening alpha-beta, fixed node budget; <=4096
import os,sys,json,urllib.request,urllib.error
E=os.environ["MAKEFUN_ENV_URL"]
def post(p,b):
 r=urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as s:return json.load(s)
 except urllib.error.HTTPError as e:return json.load(e)
B,K,W,L=1,2,3,4
def pi(i):return (i%4)*2+(i//4)%2,i//4
STEP=[[-1]*4 for _ in range(32)]
JUMP=[[-1]*4 for _ in range(32)]
for s in range(32):
 f,r=pi(s)
 for d in range(4):
  dr=[1,1,-1,-1][d];df=[-1,1,-1,1][d]
  r1=r+dr;f1=f+df
  if 0<=r1<8 and 0<=f1<8:
   STEP[s][d]=r1*4+(f1>>1)
   r2=r1+dr;f2=f1+df
   if 0<=r2<8 and 0<=f2<8:JUMP[s][d]=r2*4+(f2>>1)
def ko(c,s):return s>=28 if c==0 else s<4
PST=[[0,6,12,18,18,12,6,0],[6,10,16,22,22,16,10,6],[12,16,22,28,28,22,16,12],[18,22,28,34,34,28,22,18],[18,22,28,34,34,28,22,18],[12,16,22,28,28,22,16,12],[6,10,16,22,22,16,10,6],[0,6,12,18,18,12,6,0]]
class Cut(Exception):pass
def gen(b,sd):
 caps=[]
 def js(sq,pc,path,cap,out):
  anyj=0;c=(pc-1)//2;isK=pc in(2,4)
  fr=0 if isK else (0 if c==0 else 2)
  la=3 if isK else (1 if c==0 else 3)
  for d in range(fr,la+1):
   ld=JUMP[sq][d]
   if ld<0 or b[ld]:continue
   m=STEP[sq][d];mid=b[m]
   if not mid or (mid-1)//2==c:continue
   anyj=1;b[m]=0;path.append(ld);cap.append(m)
   if not isK and ko(c,ld):out.append((path[:],cap[:],1))
   else:js(ld,pc,path,cap,out)
   cap.pop();path.pop();b[m]=mid
  if not anyj and cap:out.append((path[:],cap[:],0))
 for sq in range(32):
  pc=b[sq]
  if not pc or (pc-1)//2!=sd:continue
  b[sq]=0;js(sq,pc,[sq],[],caps);b[sq]=pc
 if caps:return caps
 out=[]
 for sq in range(32):
  pc=b[sq]
  if not pc or (pc-1)//2!=sd:continue
  c=(pc-1)//2;isK=pc in(2,4)
  fr=0 if isK else (0 if c==0 else 2)
  la=3 if isK else (1 if c==0 else 3)
  for d in range(fr,la+1):
   to=STEP[sq][d]
   if to<0 or b[to]:continue
   out.append(([sq,to],[],isK or ko(c,to)))
 return out
def mk(b,sd,path,cap):
 b2=b[:];b2[path[0]]=0
 for x in cap:b2[x]=0
 pc=b[path[0]];to=path[-1]
 b2[to]=(K if sd==0 else L) if pc in(1,3) and ko(sd,to) else pc
 return b2
def ev(b,sd,n):
 m=p=0
 for i in range(32):
  c=b[i]
  if not c:continue
  r=i//4;f=pi(i)[0]
  if c==B:m+=100;p+=PST[r][f]
  elif c==K:m+=132;p+=PST[r][f]
  elif c==W:m-=100;p-=PST[r][f]
  else:m-=132;p-=PST[r][f]
 v=m+p+m*(24-n)//64
 return v if sd==0 else -v
N=0
BUD=25000
def ng(b,sd,d,a,be,n):
 global N
 N+=1
 if N>BUD:raise Cut
 mv=gen(b,sd)
 if not mv:return -99999
 if d==0:return ev(b,sd,n)
 v=-99999
 for p,c,cr in mv:
  v2=-ng(mk(b,sd,p,c),1-sd,d-1,-be,-a,n)
  if v2>v:v=v2
  if v>a:a=v
  if a>=be:break
 return v
def bm(b,sd):
 global N
 mv=gen(b,sd)
 if not mv:return None
 if len(mv)==1:return mv[0][0]
 best=mv[0][0]
 n=sum(1 for x in b if x)
 for d in range(1,33):
  N=0
  try:
   s=-99999;bmv=None
   for p,c,cr in mv:
    v=-ng(mk(b,sd,p,c),1-sd,d-1,-99999,999999,n)
    if v>s:s=v;bmv=p
   best=bmv;mv=[x for x in mv if x[0]==bmv]+[x for x in mv if x[0]!=bmv]
  except Cut:break
 return best
def p2s(p):return ''.join('abcdefgh'[pi(x)[0]]+str(pi(x)[1]+1) for x in p)
if __name__=="__main__":
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   ps,sideq=g["position"].split()[:2]
   b=[0]*32
   for i,c in enumerate(ps):
    if c=='b':b[i]=B
    elif c=='B':b[i]=K
    elif c=='w':b[i]=W
    elif c=='W':b[i]=L
   sd=0 if sideq=="b" else 1
   mv=bm(b,sd)
   mv=p2s(mv) if mv else g["legal_moves"][0]
   if mv not in g["legal_moves"]:mv=g["legal_moves"][0]
   g=post("/move",{"game":g["game"],"move":mv})
  print(f"game {g['game']}: {g['outcome']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)