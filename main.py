# Tiny checkers: iterative-deepening node budget, PSQT, no TT; <=4096
import os,sys,json,urllib.request
E=os.environ["MAKEFUN_ENV_URL"]
def post(p,b):
 r=urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(r) as s:return json.load(s)
B,K,W,L=1,2,3,4
def pi(i):return (i%4)*2+(i//4)%2,i//4
STEP=[[-1]*4 for _ in range(32)]
JUMP=[[-1]*4 for _ in range(32)]
for s in range(32):
 f,r=pi(s)
 for d in range(4):
  dr,df=[1,1,-1,-1][d],[-1,1,-1,1][d]
  r1,r2=r+dr,r+2*dr;f1,f2=f+df,f+2*df
  if 0<=r1<8 and 0<=f1<8:
   STEP[s][d]=r1*4+(f1>>1)
   if 0<=r2<8 and 0<=f2<8:JUMP[s][d]=r2*4+(f2>>1)
def ko(c,s):return s>=28 if c==0 else s<4
PST=[0,6,12,18,18,12,6,0,6,10,16,22,22,16,10,6,12,16,22,28,28,22,16,12,18,22,28,34,34,28,22,18,18,22,28,34,34,28,22,18,12,16,22,28,28,22,16,12,6,10,16,22,22,16,10,6,0,6,12,18,18,12,6,0]
class Cut(Exception):pass
def gen(b,sd):
 caps=[]
 def js(sq,pc,path,cap,out):
  anyj=0;c=(pc-1)//2;isK=pc in(2,4)
  fr,la=(0,3) if isK else ((0,1) if c==0 else (2,3))
  for d in range(fr,la+1):
   ld=JUMP[sq][d]
   if ld<0 or b[ld]:continue
   m=STEP[sq][d];mid=b[m]
   if not mid or (mid-1)//2==c:continue
   anyj=1;b[m]=0;path.append(ld);cap.append(m)
   if not isK and ko(c,ld):out.append((path[:],cap[:]))
   else:js(ld,pc,path,cap,out)
   cap.pop();path.pop();b[m]=mid
  if not anyj and cap:out.append((path[:],cap[:]))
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
  fr,la=(0,3) if isK else ((0,1) if c==0 else (2,3))
  for d in range(fr,la+1):
   to=STEP[sq][d]
   if to<0 or b[to]:continue
   out.append(([sq,to],[]))
 return out
def mk(b,sd,path,cap):
 b2=b[:];b2[path[0]]=0
 for x in cap:b2[x]=0
 pc=b[path[0]];to=path[-1]
 b2[to]=(K if sd==0 else L) if pc in(1,3) and ko(sd,to) else pc
 return b2
def ev(b,sd):
 m=p=0
 for i in range(32):
  c=b[i]
  if not c:continue
  if c==B:m+=100;p+=PST[i]
  elif c==K:m+=132;p+=PST[i]+24
  elif c==W:m-=100;p-=PST[i]
  else:m-=132;p-=PST[i]+24
 v=m+p
 return v if sd==0 else -v
def depth_alpha(b,sd,d,a,be):
 mv=gen(b,sd)
 if not mv:return -99999
 if d==0:return ev(b,sd)
 best=-99999
 for p,c in mv:
  v2=-depth_alpha(mk(b,sd,p,c),1-sd,d-1,-be,-a)
  if v2>best:best=v2
  if best>a:a=best
  if a>=be:break
 return best
def choose(b,sd):
 mv=gen(b,sd)
 if not mv:return None
 if len(mv)==1:return mv[0][0]
 n=sum(1 for x in b if x)
 best=mv[0]
 for d in range(1,12):
  s=-99999;bm=None
  for p,c in mv:
   v=-depth_alpha(mk(b,sd,p,c),1-sd,d-1,-99999,99999)
   if v>s:s=v;bm=p
  if bm:best=(bm,[])
 return best[0]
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
   mv=choose(b,sd)
   mv=p2s(mv) if mv else g["legal_moves"][0]
   g=post("/move",{"game":g["game"],"move":mv})
  print(f"game {g['game']}: {g['outcome']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
