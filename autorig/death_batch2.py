"""Batch 2: independent death choreography, reusing only rig attachment textures."""
from standard import *
from math import sin,cos,radians,pi
from copy import deepcopy
import random
src=ROOT.parent/'workspace/autorig/batch2'
D=src.with_name('batch2-die')
duration=2.0
def R(a):
 a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
def E(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def build_die(n):
 folder=D/str(n);folder.mkdir(exist_ok=True,parents=True)
 for name in ('rig.png','rig.atlas.txt'):shutil.copy2(src/str(n)/name,folder/name)
 rig=read(src/str(n)/'rig.json');rig['skeleton']['hash']=f'die2-{n}'
 skin=rig['skins'][0]['attachments'];bones=rig['bones'];slots=rig['slots']
 lines=(folder/'rig.atlas.txt').read_text().splitlines()
 page=cv2.imread(str(folder/'rig.png'),-1)
 pos={'root':np.zeros(2)};parent={};joints={};points={};pixels={}
 for b in bones[1:]:
  k=b['name'];parent[k]=b['parent'];joints[k]=np.array([b['x'],b['y']]);pos[k]=pos[parent[k]]+joints[k]
  if k not in skin or k.startswith('fx_'):continue
  x,y,w,h=map(int,lines[lines.index(k)+1][7:].split(','))
  yy,xx=np.where(page[y:y+h,x:x+w,3]>65);l,top=skin[k][k]['vertices'][:2]
  pixels[k]=np.stack((xx+l,top-yy),1)
  points[k]=cv2.convexHull(np.float32(pixels[k])).reshape(-1,2).T
 original=list(points)
 rng=random.Random(n);chunks={};sparks={}
 def extra(k,m):
  bones.append(dict(name=k,parent='root',x=0,y=0))
  slots.append(dict(name=k,bone=k,color='ffffff00'))
  skin[k]={k:m}
 def shard(k,part,poly):
  m=skin[part][part];l,t=m['vertices'][:2];w,h=m['width'],m['height']
  poly=np.float32(poly);mask=np.zeros((h,w),np.uint8)
  cv2.fillConvexPoly(mask,np.int32(poly),1)
  P=pixels[part];P=P[mask[np.int32(t-P[:,1]),np.int32(P[:,0]-l)]>0]
  if len(P)<25:return
  pivot=P.mean(axis=0);vertices=poly*[1,-1]+[l,t]-pivot
  tri=[v for j in range(1,len(poly)-1) for v in (0,j,j+1)]
  extra(k,dict(type='mesh',path=part,vertices=vertices.flatten().tolist(),uvs=(poly/[w,h]).flatten().tolist(),triangles=tri,hull=len(poly),width=w,height=h))
  points[k]=cv2.convexHull(np.float32(P-pivot)).reshape(-1,2).T;pos[k]=pos[part]+pivot
  chunks[k]=part
 if n in (53,54,55):
  for part in original:
   m=skin[part][part];w,h=m['width'],m['height']
   count= (5,5) if n==55 and part=='body' else (3,3) if n==54 and part in ('head','body') else (2,2) if n==55 and part.startswith(('arm','hand')) else (1,1)
   nx,ny=count
   grid={(a,b):[w*(a+(rng.uniform(-.32,.32) if 0<a<nx else 0))/nx,h*(b+(rng.uniform(-.32,.32) if 0<b<ny else 0))/ny] for a in range(nx+1) for b in range(ny+1)}
   for a in range(nx):
    for b in range(ny):
     p=[grid[a,b],grid[a+1,b],grid[a+1,b+1],grid[a,b+1]]
     shard(f'loose_{part}_{a}_{b}',part,p)
 if n in (54,55,57):
  tex='crown' if n==57 else 'flame0' if n==54 else 'body'
  m=skin[tex][tex];w,h=m['width'],m['height'];x,y,_,_=map(int,lines[lines.index(tex)+1][7:].split(','))
  a=page[y:y+h,x:x+w];yy,xx=np.where((a[:,:,2]>195)&(a[:,:,3]>215))
  for j in range(21):
   k=f'ember{j}';p=rng.randrange(len(xx));u,v=xx[p]/w,yy[p]/h
   extra(k,dict(type='mesh',path=tex,vertices=[-2,0,0,5,2,0,0,-4],uvs=[u-.004,v,u,v-.005,u+.004,v,u,v+.005],triangles=[0,1,2,2,3,0],hull=4,width=w,height=h))
   sparks[k]=(rng.uniform(.23,1.52) if n==57 else rng.uniform(.27,.72),rng.uniform(-95,95),rng.uniform(.32,.8),rng.uniform(-110,110),rng.uniform(.45,1.25))
 specs={}
 for idx,(k,part) in enumerate(chunks.items()):
  p=pos[k];side=1 if p[0]>0 else -1
  if n==53:
   dest={'head':139,'body':-9,'arm0':-126,'arm1':74,'hand0':-207,'hand1':212,'leg0':-66,'leg1':53,'shin0':-102,'shin1':106,'foot0':-144,'foot1':155,'knot':13}[part]
   delay=.18+(.21 if part=='head' else .12 if part=='body' else rng.uniform(0,.085));spin={'head':-243,'body':-62,'hand0':285,'hand1':-276}.get(part,-side*rng.uniform(74,192))
  else:
   dest=p[0]*1.28+rng.uniform(-88,88);delay=.21+rng.uniform(0,.17);spin=-side*rng.uniform(68,280)
   if part.startswith('flame'):dest=p[0]*1.45
  dest=np.clip(dest,-220,220);vy=rng.uniform(55,220) if p[1]>50 else rng.uniform(25,110)
  specs[k]=(delay,dest,spin,vy,rng.uniform(.15,.32))
 tracks={};colors={}
 for frame in range(101):
  t=frame*.02
  def key(k,ch,**args):tracks.setdefault(k,{}).setdefault(ch,[]).append(dict(time=round(t,4),**{a:round(float(v),5) for a,v in args.items()}))
  def alpha(k,a):colors.setdefault(k,{'alpha':[]})['alpha'].append(dict(time=round(t,4),value=round(a,5)))
  def place(k,p,angle=0,size=1):
   key(k,'translate',x=p[0],y=p[1]);key(k,'rotate',value=angle);key(k,'scale',x=size,y=size)
  if chunks:
   for part in original:alpha(part,0)
   for k,part in chunks.items():
    delay,dest,spin,vy,rest=specs[k];dt=max(0,t-delay);p=pos[k]
    floor=-(R(spin)@points[k])[1].min()
    g=1110 if n==53 else 1400
    land=(vy+np.sqrt(vy*vy+2*g*max(0,p[1]-floor)))/g
    u=min(1,dt/land);s=1-(1-u)**1.5
    btime=max(0,dt-land);bounce=0
    for r in range(3):
     period=(.23 if n==53 else .16)*(.58**r)
     if btime<period:
      bounce=(15 if n==53 else 9)*(.34**r)*4*(btime/period)*(1-btime/period);break
     btime-=period
    rot=spin*(.83*u+.17*E(dt,land,land+.32))
    if part=='head' and n==53:rot=spin*(.56*u+.44*E(dt,land,land+.64))
    dx=(dest-p[0])*(.78*s+.22*E(dt,land,land+(.64 if part=='head' else .36)))
    low=-(R(rot)@points[k])[1].min()
    y=max(low,p[1]+vy*dt-.5*g*dt*dt) if u<1 else low+bounce
    if t<=delay:y=p[1]
    size=1-E(t,.2,.56) if part.startswith('flame') else 1
    place(k,[p[0]+dx,y],rot,max(.001,size));alpha(k,size)
  elif n==57:
   # Burn down from the outside into a wavering core on the original ground line.
   fade=E(t,.13,1.58);flick=sin(29*t)*.035+sin(47*t)*.022
   size=(1+.08*E(t,0,.11)-1.04*fade)*(1+flick)
   key('hip','scale',x=size,y=size*(1+.075*sin(21*t)))
   key('hip','translate',x=4*sin(11*t)*fade,y=111*(size-1)+5*(1-fade))
   key('crown','translate',x=11*E(t,.45,.93),y=-70*E(t,.4,.96))
   key('body','translate',x=0,y=-44*E(t,.6,1.4))
   key('tail','translate',x=0,y=16*E(t,.56,1.22))
   for k in original:
    start,end=(.15,.72) if k.startswith(('hand','arm')) else (.36,1.02) if k in ('head','tip') else (1.18,1.67)
    alpha(k,1-E(t,start,end))
    if k in ('crown','tail','tip'):key(k,'rotate',value=sin(t*12)*9)
  else:
   # 56: recoil, knee contact, pause, brace, elbow collapse and delayed head drop.
   shock=E(t,0,.13)-E(t,.13,.36);kneel=E(t,.17,.68);tip=E(t,.78,1.39);sink=E(t,1.32,1.63);rebound=E(t,1.39,1.49)-E(t,1.49,1.7)
   lean=10*shock-16*kneel-64*tip-9*sink+3*rebound
   angles={'body':lean,'head':5*shock-19*kneel+21*tip-14*E(t,1.35,1.71),'hair':10*kneel-27*tip+16*sink,'coat':-21*kneel-25*tip,
   'arm0':-15*shock+19*kneel+78*tip+36*sink,'arm1':-10*kneel+91*tip+39*sink,
   'hand0':17*kneel-8*tip-51*sink,'hand1':-10*kneel-18*tip-45*sink}
   for side in ('0','1'):
    angles['leg'+side]=(-18 if side=='0' else 22)*kneel-57*tip
    angles['shin'+side]=-78*kneel-angles['leg'+side]-7*tip
    angles['foot'+side]=16*kneel-9*tip
   trans={'hip':np.array([-10*shock-17*kneel+19*tip,-46*kneel-22*tip])}
   world={'root':(np.eye(2),np.zeros(2))}
   for k,par in parent.items():
    if k.startswith('fx'):continue
    M,T=world[par];A=M@R(angles.get(k,0));V=T+M@(joints[k]+trans.get(k,0))
    if k=='wand':
     free=E(t,.32,.77);A=R(-36*free);V=V*(1-free)+np.array([111,14])*free
     angles[k]=-36*free-angles['body']-angles['arm1']-angles['hand1']
    if k in points:
     low=(A@points[k])[1].min()+V[1]
     V[1]+=max(0,-low)
     if k.startswith('foot'):V[1]-=max(0,low)*kneel
     if k=='coat':V[1]-=max(0,low)*sink
    world[k]=(A,V);trans[k]=M.T@(V-T)-joints[k]
   for k,v in trans.items():place(k,v,angles.get(k,0))
  for k,(delay,dx,life,drift,size) in sparks.items():
   u=max(0,min(1,(t-delay)/life));baseH=(1-E(delay,0,1.6))*170 if n==57 else 138
   place(k,[dx*(.32 if n==57 else .85)+drift*u,baseH+u*(122 if n==57 else 96)-u*u*(20 if n==57 else 169)],drift*u,1.55*size*(1-.7*u))
   alpha(k,sin(pi*u)**.55*(1-E(t,1.8,2)))
 for k,ch in list(tracks.items()):
  for c,keys in list(ch.items()):
   if all(v==(1 if c=='scale' else 0) for a in keys for x,v in a.items() if x!='time'):del ch[c]
   else:ch[c]=[a for j,a in enumerate(keys) if j in (0,len(keys)-1) or any(keys[j-1][x]!=v or keys[j+1][x]!=v for x,v in a.items() if x!='time')]
  if not ch:del tracks[k]
 for ch in colors.values():
  keys=ch['alpha'];ch['alpha']=[a for j,a in enumerate(keys) if j in (0,len(keys)-1) or keys[j-1]['value']!=a['value'] or keys[j+1]['value']!=a['value']]
 for k in [*chunks,*sparks]:colors[k]['attachment']=[dict(time=0,name=k)]
 full=rig['animations'];full['Die']=dict(bones=tracks,slots=colors)
 def save(): (folder/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 rig['animations']={'Die':full['Die']};save()
 if (folder/'Die').exists():shutil.rmtree(folder/'Die')
 try:
  with tempfile.TemporaryDirectory() as tmp:render(folder,Path(tmp),{'Die':dict(duration=duration,loop=False,mode='bones')},ss=2,camera=.92)
 finally:rig['animations']=full;save()
if __name__=='__main__':build_die(int(sys.argv[1]))
