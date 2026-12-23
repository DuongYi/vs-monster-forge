from standard import *
from math import *
out=ROOT.parent/'workspace/autorig/lam-v3/42';out.mkdir(parents=True,exist_ok=True)
shutil.copyfile(ROOT/'lam42art.png',out/'rig.png')
B=[dict(name='root')];slots=[];skin={};atlas=['rig.png','size:1254,1254','filter:Linear,Linear','pma:false']
def bone(n,p,x,y):B.append(dict(name=n,parent=p,x=x,y=y))
def part(n,x,y,X,Y,c,d,w,h,parent=None):
 atlas.extend([n,f'bounds:{x},{y},{X-x},{Y-y}'])
 slots.append(dict(name=n,bone=parent or n,attachment=n))
 skin[n]={n:dict(type='mesh',width=w,height=h,vertices=[c,d,c+w,d,c+w,d-h,c,d-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],hull=4)}
bone('hip','root',0,143)
bone('body','hip',0,0);bone('head','body',2,82);bone('hair','head',-16,124)

part('hair',427,75,825,371,-181,53,190,144)
for s in ['L','R']:
 bone('arm'+s,'body',35 if s=='L' else -28,60)
 bone('elbow'+s,'arm'+s,0,-49);bone('wrist'+s,'elbow'+s,5,-50)
def arm(s):
 part('arm'+s,546,453,719,804,-21,18,40,79)
 part('elbow'+s,980,460,1114,794,-15,9,31,67)
arm('L')
for i in ['1','0']:
 bone('leg'+i,'hip',0,-6);bone('shin'+i,'leg'+i,0,-59);bone('foot'+i,'shin'+i,0,-59)
 part('leg'+i,123,881,318,1201,-24,13,47,78)
 part('shin'+i,528,894,679,1113,-18,10,40,57)
 part('foot'+i,536,1067,733,1196,-16,14,52,33)

part('body',994,67,1194,384,-35,97,88,127)
bone('blade','wristR',0,0)
part('blade',838,980,1245,1132,-24,16,157,59)
arm('R')
part('head',68,17,410,417,-78,165,166,182)
# Exclude the upper-left atlas gutter along the hair silhouette.
skin['head']['head'].update(uvs=[0,.22,.32,0,1,0,1,1,0,1],vertices=[-78,125, -25,165,88,165,88,-17,-78,-17],triangles=[0,1,2,0,2,3,0,3,4])
def index(n):return next(i for i,b in enumerate(B) if b['name']==n)
def joint(n,parent,x,y):
 B.append(dict(name=n,parent=parent,x=x,y=y))
def ease(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def mesh(n,children,weights):
 m=skin[n][n];x,y,X,_,_,Y,_,_=m['vertices'];v=[];uv=[];tri=[]
 for j in range(17):
  for i in range(21):
   u,t=i/20,j/16;uv.extend([u,t]);xx=x+(X-x)*u;yy=y+(Y-y)*t
   w=weights(u,t);links=[(n,0,0,1-sum(w))]+[(a,b,c,z) for (a,b,c),z in zip(children,w)]
   links=[l for l in links if l[-1]>0];v.append(len(links))
   for a,b,c,z in links:v.extend([index(a),xx-b,yy-c,z])
   k=j*21+i
   if i*j:tri.extend([k-22,k-21,k,k,k-1,k-22])
 m.update(vertices=v,uvs=uv,triangles=tri,hull=0)
shutil.copyfile(ROOT/'lam_panels.png',out/'casts.png')
atlas.extend(['','casts.png','size:1254,1254','filter:Linear,Linear','pma:false'])
panels=[
 ('lining',40,290,-23,-46,68,98,-15),
 ('front',690,950,20,-32,64,94,5),
 ('side',355,620,-7,-40,70,97,-9),
 ('sash',1033,1160,8,-12,24,95,-5)]
for n,l,r,x,left,w,h,angle in panels:
 bone(n,'hip',x,8);bone(n+'Tip',n,0,-44)
 part(n,l,315,r,947,left,0,w,h)
 slots.insert(next(i for i,v in enumerate(slots) if v['name']==('leg1' if n=='lining' else 'body')),slots.pop())
 mesh(n,[(n+'Tip',0,-44)],lambda u,t:[ease((t-.25)/.55)])
bone('locks','hair',-77,-10)
mesh('hair',[('locks',-77,-10)],lambda u,t:[ease((.95-u)/.75)])
qa={}
for key,N in [('Idle',90),('Move',56)]:
 walk=key=='Move';tr={}
 def add(n,v,ch='rotate'):
  fields={'value':v} if ch=='rotate' else {'x':v[0],'y':v[1]}
  tr.setdefault(n,{}).setdefault(ch,[]).append(dict(time=f/50,**fields))
 for f in range(N+1):
  t=f*tau/N;u=2*t if walk else t;q=sin(u);c=cos(t-.25)
  h=1.9-1.8*cos(u-.68) if walk else 1.35*(1-cos(t))
  add('hip',(0,h),'translate')
  a=-3+.6*q if walk else -.65*q
  for n,v in dict(body=a,head=-.8*a+.5*sin(u-.4),hair=5+2*sin(u-.7),locks=4*sin(u-1.3)).items():add(n,v)
  for j,(n,*_,angle) in enumerate(panels):
   phase=.48*j
   swing=[-4,7,5,4][j]*cos(t-.28-phase*.24) if walk else 1.1*sin(t-phase)
   add(n,angle+swing-([5,1,3,4][j] if walk else 0))
   add(n+'Tip',(3.4 if walk else 1.7)*sin(u-.7-phase)+.35*swing)
  for s,sign in [('R',-1),('L',1)]:
   A=(-12 if s=='R' else 9)+sign*(15*c if walk else 1.6*q)
   E=(39 if s=='R' else 21)+sign*(5*sin(t) if walk else q)
   add('arm'+s,A);add('elbow'+s,E)
   if s=='R':add('blade',-34+(9*sin(t-.9) if walk else 2*q)-A-E-a)
  for i in range(2):
   z=(f+28*i)%56;v=max(0,(z-34)/22)
   x=(32-64*z/34+56*64/34*ease(v)) if walk else (1-2*i)*14
   roll=(5*(1-ease(z/5))-10*ease((z-27)/8)+15*ease((z-35)/18)) if walk else 0
   r=radians(roll);p=32 if roll<0 else -12
   dx=x+p*(1-cos(r))-19*sin(r)
   dy=137+h-19*cos(r)+p*sin(r)-(11*sin(pi*v)**2 if walk else 0)
   rise=min(0,sqrt(117.6**2-dx*dx)-dy)
   add('leg'+str(i),((1-2*i)*(8 if walk else 10),rise),'translate')
   dy+=rise;k=degrees(acos(hypot(dx,dy)/118));b=k+degrees(atan2(dx,dy))
   for n,l in zip(['leg','shin','foot'],[b,-2*k,roll+2*k-b]):add(n+str(i),l)
 qa[key]=dict(bones=tr)
(out/'rig.atlas.txt').write_text('\n'.join(atlas)+'\n')
(out/'rig.json').write_text(json.dumps(dict(skeleton=dict(hash='lam42v3',spine='4.2.43'),bones=B,slots=slots,skins=[dict(name='default',attachments=skin)],animations=qa)))
(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),{k:dict(duration=n/50,samples=n,loop=True,mode='bones') for k,n in [('Idle',90),('Move',56)]},ss=2,camera=.64,only=set(qa))
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
