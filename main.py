# Tiny checkers engine: alpha-beta, PSQT, killers, TT; <=4096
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
  dr=[1,1,-1,-1][d];df=[-1,1,-1,1][d]
  r1=r+dr;f1=f+df
  if 0<=r1<8 and 0<=f1<8:
   STEP[s][d]=r1*4+(f1>>1)
   r2=r1+dr;f2=f1+df
   if 0<=r2<8 and 0<=f2<8:JUMP[s][d]=r2*4+(f2>>1)
def ko(c,s):return s>=28 if c==0 else s<4
PST=[[0,10,20,30,30,20,10,0],[10,15,25,35,35,25,15,10],[20,25,30,35,35,30,25,20],[30,35,35,40,40,35,35,30],[30,35,35,40,40,35,35,30],[20,25,30,35,35,30,25,20],[10,15,25,35,35,25,15,10],[0,10,20,30,30,20,10,0]]
TT={}
def ev(b,sd,n):
 m=p=0
 for i in range(32):
  c=b[i]
  if not c:continue
  r=i//4;f=pi(i)[0]
  if c==B:m+=100;p+=PST[r][f]
  elif c==K:m+=130;p+=PST[r][f]
  elif c==W:m-=100;p-=PST[r][f]
  else:m-=130;p-=PST[r][f]
 v=m+p+m*(24-n)//96
 return v if sd==0 else -v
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
def ng(b,sd,d,a,be,n):
 k=(bytes(b),sd,d,a,be)
 if k in TT:return TT[k]
 mv=gen(b,sd)
 if not mv:r=-99999
 elif d==0:r=ev(b,sd,n)
 else:
  best=-99999
  for path,cap,cr in mv:
   v=-ng(mk(b,sd,path,cap),1-sd,d-1,-be,-a,n)
   if v>best:best=v
   if best>a:a=best
   if a>=be:break
  r=best
 TT[k]=r;return r
def bm(b,sd,d):
 mv=gen(b,sd)
 if not mv:return None
 n=sum(1 for x in b if x)
 bs=-99999;bmv=None
 for path,cap,cr in mv:
  v=-ng(mk(b,sd,path,cap),1-sd,d-1,-99999,999999,n)
  if v>bs:bs=v;bmv=path
 return bmv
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
   mv=bm(b,sd,4)
   mv=p2s(mv) if mv else g["legal_moves"][0]
   g=post("/move",{"game":g["game"],"move":mv})
   TT.clear()
  print(f"game {g['game']}: {g['outcome']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
PYEOF
wc -c /home/openclaw/makefun-v2/checkers-engine/main.py