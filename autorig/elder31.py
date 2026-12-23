from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';src=D/'batch4-v4/31';out=D/'elder-v87/31';out.mkdir(parents=True,exist_ok=True)
r=read(src/'rig.json');qa=read(src/'qa.json');ref=read(D/'prince-v8-7/30/qa.json')
for name in ['rig.png','rig.atlas.txt']:shutil.copyfile(src/name,out/name)
base={n:b['rotate'][0]['value'] for n,b in r['animations']['Idle']['bones'].items() if 'rotate' in b}
skin=r['skins'][0]['attachments'];B=r['bones']
tex=cv2.imread(str(src/'rig.png'),-1)
tex[4:177,928:1286]=cv2.resize(cv2.imread(str(out.parent/'aura.png'),-1),(358,173),interpolation=cv2.INTER_AREA)
cv2.imwrite(str(out/'rig.png'),tex)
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
joint('beard','head',28,22);joint('beardTip','beard',12,-42)
def beard(u,t):
 z=ease((u-.6)/.15)*ease((t-.58)/.21);q=ease((t-.76)/.21);return [z*(1-q),z*q]
mesh('head',[('beard',28,22),('beardTip',40,-20)],beard)
for name,x in [('train',-68),('front',30)]:joint(name,'coat',x,-54)
def cloth(u,t):
 z=ease((t-.26)/.7);q=ease((u-.25)/.5);return [z*(1-q),z*q]
mesh('coat',[('train',-68,-54),('front',30,-54)],cloth)
joint('locks','hair',-30,-55);mesh('hair',[('locks',-30,-55)],lambda u,t:[ease((t-.22)/.65)])
B[index('aura')]['y']=23
B[index('blade')]['y']=-1
# Sole y = 0 for the supporting shoe. Both sides share a 34-frame contact window.
r['animations']={};r['skeleton']['hash']='elder31-v87'
qa={k:ref[k] for k in ('Idle','Move')}
for key in qa:
 walk=key=='Move';N=qa[key]['samples'];tr={}
 def add(n,v,ch='rotate'):
  fields={'value':v} if ch=='rotate' else {'x':v[0],'y':v[1]}
  tr.setdefault(n,{}).setdefault(ch,[]).append(dict(time=f/50,**fields))
 for f in range(N+1):
  t=f*tau/N;c=cos(t-.25);q=sin(t);b=cos(2*t-.7)
  h=2.8-1.9*b if walk else 1.15*(1-cos(t))
  body=-2.3+.62*b if walk else -.65*(1-cos(t))
  add('hip',(0,h),'translate')
  vals=base.copy();vals.update(body=body,head=-body*.79-.42*sin(2*t if walk else t),hair=-3+1.7*sin(2*t-.6) if walk else -2+1.2*q,locks=-2+2.5*sin(t-.9),coat=-.86*body,beard=1.6*sin(2*t-.9) if walk else .85*sin(t-.5),beardTip=2.3*sin(2*t-1.25) if walk else sin(t-1),train=-4+3*sin(2*t-.9) if walk else 1.6*sin(t-.8),front=4*c if walk else .9*sin(t-.5))
  vals['armL']+=8*c if walk else 1.5*q
  vals['elbowL']-=3*c if walk else .8*q
  vals['silkL']+=-5*c+3*sin(t-.5) if walk else q
  vals['hemL']+=4*sin(t-.8) if walk else q
  vals['armR']-=4*c if walk else .85*q
  vals['elbowR']+=3*c if walk else .85*q
  vals['blade']=(-3+2.2*sin(t-.4) if walk else -.5+.5*q)-body-sum(vals[n] for n in ['armR','elbowR','wristR'])
  add('aura',(.99+.013*sin(t),.94+.028*sin(t-.7)),'scale')
  for m in range(2):
   u=(f+28*m)%56;v=max(0,(u-34)/22)
   x=(29-58*u/34+56*58/34*ease(v)) if walk else (2*m-1)*8
   roll=(5*(1-ease(u/5))-10*ease((u-27)/8)+15*ease((u-35)/18)) if walk else 0
   lift=9*sin(pi*v)**2 if walk else 0;z=radians(roll);p=34 if roll<0 else -14
   dx=x+p*(1-cos(z))-16*sin(z)
   dy=92+h-((16*cos(z)-p*sin(z))-16+lift)
   target=sqrt((98*cos(radians(5.5)))**2-dx*dx)
   rise=(target-dy)*(1-ease((u-26)/10)+ease((u-47)/9)) if walk else target-dy
   dy+=rise
   add('leg'+str(m),((1-2*m)*(31 if walk else 8),rise),'translate')
   knee=degrees(acos(hypot(dx,dy)/98));a=knee+degrees(atan2(dx,dy))
   for n,val in zip(['leg','shin','foot'],[a,-2*knee,roll+2*knee-a]):vals[n+str(m)]=val
  for n,val in vals.items():add(n,val)
 r['animations'][key]=dict(bones=tr,slots={})
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.57,only=set(qa))
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
