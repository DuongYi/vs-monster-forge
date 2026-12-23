from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';out=D/'tower-v51/45';out.mkdir(exist_ok=True,parents=True)
qa=read(D/'batch4-v4/45/qa.json')
for a,b in [('armor','plate'),('parts','rig'),('original','source'),('elemental','magic')]:shutil.copyfile(out.parent/(a+'.png'),out/(b+'.png'))
B=[dict(name='root')];skin={};slots=[];atlas=''
r=dict(skeleton=dict(hash='tower45v51',spine='4.2.43'),bones=B,skins=[dict(name='default',attachments=skin)],slots=slots,animations={})
def bone(n,p='root',x=0,y=0):B.append(dict(name=n,parent=p,x=x,y=y))
def page(n,s):
 global atlas
 atlas+=f'{n}.png\nsize:{s},{s}\nfilter:Linear,Linear\npma:false\n'
def part(n,path,l,t,w,h,bounds=None,off=False):
 global atlas
 if bounds:atlas+=path+'\nbounds:'+bounds+'\n'
 slots.append(dict(name=n,bone=n,attachment=n,color='ffffff00' if off else 'ffffffff'))
 skin[n]={n:dict(type='mesh',path=path,uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[l,t,l+w,t,l+w,t-h,l,t-h],width=w,height=h,hull=4)}
def E(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def ribbon(n,chain,horizontal=False):
 m=skin[n][n];x,y,X,_,_,Y,_,_=m['vertices'];vs=[];uv=[];tri=[]
 names=[b['name'] for b in B]
 for j in range(21):
  for i in range(9):
   u=i/8;v=j/20;uv.extend([u,v]);xx=x+(X-x)*u;yy=y+(Y-y)*v
   weights=[1.]
   for b,dx,dy in chain:
    q=E(((dx-xx) if horizontal else (dy-yy))/50+.5)
    weights[-1]-=q;weights.append(q)
   vs.append(sum(w>0 for w in weights))
   for (k,dx,dy),w in zip([(n,0,0)]+chain,weights):
    if w>0:vs.extend([names.index(k),xx-dx,yy-dy,w])
   z=j*9+i
   if j*i:tri.extend([z-10,z-9,z,z,z-1,z-10])
 m.update(vertices=vs,uvs=uv,triangles=tri,hull=0)
page('rig',1254)
bone('core','root',0,202);bone('body','core');bone('head','body',0,56)
bone('mist','core',-7,-12);bone('waft','mist',0,-62);bone('curl','waft',-20,-65)
part('mist','mist',-157,23,258,208,'27,722,592,503')
ribbon('mist',[('waft',0,-62),('curl',-20,-127)])
for side,x in [('Far',51),('Near',-52)]:
 bone(side,'body',x,23);bone(side+'Fist',side,28,-46)
bone('stream','Near',0,0);bone('silk','stream',-67,0)
part('stream','silk',-145,21,166,63,'661,826,548,225')
ribbon('stream',[('silk',-67,0)],True)
part('body','stone',-57,76,129,180,'159,91,330,455')
part('FarFist','fist',-35,42,91,78,'752,157,361,303')
part('NearFist','fist',-46,44,104,88)
atlas+='\n';page('source',500)
def strip(n,rows,x,y):
 atlasname='static'+n
 part(n,atlasname,0,0,500,500,'0,0,500,500')
 uv=[];vs=[];tri=[]
 for i,(v,l,h) in enumerate(rows):
  for u in (l,h):uv.extend([u/500,v/500]);vs.extend([u-x,y-v])
  k=2*i
  if i:tri.extend([k-2,k-1,k,k-1,k+1,k])
 skin[n][n].update(vertices=vs,uvs=uv,triangles=tri,hull=0)
strip('head',[(65,173,374),(142,180,372),(167,182,367),(186,194,354),(213,201,339),(225,206,338),(236,258,327),(249,287,317)],275,246)
bone('seal','head',-29,57)
strip('seal',[(187,240,254),(232,231,252),(237,232,248)],246,189)
for i,(x,y) in enumerate([(-137,310),(119,284),(-150,190)]):
 n='orb'+str(i);bone(n,'root',x,y)
 if i==0:strip(n,[(116,106,177),(181,106,181),(214,118,170)],151,174)
 if i==1:strip(n,[(177,365,420),(215,354,420),(254,356,411),(259,374,397)],384,220)
 if i==2:strip(n,[(263,79,142),(287,75,162),(323,75,147),(336,80,122)],122,300)
atlas+='\n';page('magic',1254)
for i,(n,bounds) in enumerate([('flame','0,8,554,602'),('rock','552,90,702,506'),('blade','0,751,581,345'),('shock','581,790,673,353'),('blade',None),('blade',None),('shock',None)]):
 k='fx_'+str(i);bone(k);part(k,n,-.5,.5,1,1,bounds,True)
 if i in [0,1,3,6]:slots.insert(0,slots.pop())
atlas+='\n';page('plate',1254)
for i,side in enumerate(['Far','Near']):
 n=side+'Link';bone(n,side)
 part(n,'link',-26,9,52,97,None if i else '163,78,285,487')
 slots.insert(1 if not i else next(j for j,g in enumerate(slots) if g['name']=='NearFist'),slots.pop())
atlas+='palm\nbounds:630,90,580,455\n'
skin['FarFist']['palm']=dict(skin['FarFist']['FarFist'],path='palm',vertices=[-30,57,90,57,90,-37,-30,-37])
bone('rubble');part('rubble','rubble',-103,98,206,100,'651,740,559,430',True)
# Near fist passes in front of collar, while shoulder stays under the helmet.
slots.insert(next(i for i,g in enumerate(slots) if g['name']=='orb0')-1,slots.pop(next(i for i,g in enumerate(slots) if g['name']=='NearFist')))
mask=np.array(Image.open(out/'rig.png'))[157:460,752:1113,3]
yy,xx=np.where(mask>95)
hull=cv2.convexHull(np.float32(np.stack((xx/361,yy/303),1)))[:,0,:].T
for key,info in qa.items():
 N=info['samples'];loop=info['loop'];move=key=='Move';dead=key=='Die'
 j=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1 if key.startswith('S') else -1
 tr={};st={}
 for f in range(N+1):
  t=f-30 if key.endswith('Gong') else f
  u=tau*f/N if loop else 0
  def add(n,val,ch='rotate'):
   d={'value':float(val)} if ch=='rotate' else {'x':float(val[0]),'y':float(val[1])}
   tr.setdefault(n,{}).setdefault(ch,[]).append(dict(time=f/50,**d))
  def alpha(n,v):st.setdefault(n,dict(alpha=[]))['alpha'].append(dict(time=f/50,value=v))
  def ramp(a,b):return E((t-a)/(b-a))
  def pulse(a,b,c,d):return ramp(a,b)*(1-ramp(c,d))
  def fx(i,x,y,w,h,rot,v):
   n='fx_'+str(i);add(n,(x,y),'translate');add(n,(max(w,.1),max(h,.1)),'scale');add(n,rot);alpha(n,v)
  peak=[16,21,15,18,16][j];start=9 if j<2 else 2
  wind=pulse(0,8,9,peak) if j<2 else pulse(-30,-4,1,peak)
  hit=pulse(start,peak,peak+2,N if j<2 else 36)
  if j<0:wind=hit=0
  fall=ramp(26,58) if dead else 0
  shock=pulse(0,9,9,26) if dead else 0
  bob=9*sin(u);x=[57,27,12,88,39][j]*hit-29*wind-21*shock
  y=bob+[1,-64,29,-22,42][j]*hit+[6,66,-16,13,-25][j]*wind+31*shock-99*fall
  lean=2*sin(u)+9*wind-[17,14,7,20,11][j]*hit+14*shock-26*fall
  add('core',(x,y),'translate');add('body',lean)
  add('head',-.73*lean+sin(u)-25*fall)
  add('seal',4*sin(u)-10*wind+21*hit)
  add('mist',-7*sin(u)-17*hit+6*wind-24*shock)
  add('waft',-8*sin(u-.65)-17*hit);add('curl',14*sin(u-1.4)-10*wind)
  add('stream',-7*sin(u)+15*wind-17*hit);add('silk',11*sin(u-.8)-19*hit)
  if j==1:add('mist',(1+.26*hit,1-.42*hit),'scale')
  if move:
   add('mist',(1+.08*sin(u),.87+.06*cos(u)),'scale')
   tr['mist']['rotate'][-1]['value']-=31
   tr['body']['rotate'][-1]['value']-=9
  for m,side in enumerate(['Far','Near']):
   fist=side+'Fist';v=sin(u+m*1.7)
   dx,dy=([(-19,4),(123,58)] if j==0 else [(32,-55),(-7,-51)] if j==1 else [(69,36),(-42,-15)] if j==2 else [(-13,2),(131,70)] if j==3 else [(75,48),(70,23)])[m]
   pull=[(-26,23),(-12,99),(0,48),(-30,29),(-36,-21)][j]
   px=dx*hit+pull[0]*wind+4*v;py=dy*hit+pull[1]*wind+6*v
   if m:
    px-=19*(1-hit)+20*wind
    py-=9+17*wind
   if dead:
    q=ramp(15+8*m,42+7*m);px+=(-1 if m else 1)*q*66;py+=q*(-132+99*fall)
    theta=radians(lean);sign=1 if not m else -1
    py+=q*((46-202-y-sin(theta)*(51*sign+28+px))/cos(theta)+23-py)
   angle=12+5*v+38*wind+[-3,-83,12,-4,18][j]*hit-46*fall
   if dead or j==1:
    theta=radians(lean);rot=radians(lean+angle)
    U,V=hull;X,Y=(-46+104*U,44-88*V) if m else (-35+91*U,42-78*V)
    low=202+y+sin(theta)*((-52 if m else 51)+28+px)+cos(theta)*(-23+py)+min(X*sin(rot)+Y*cos(rot))
    py+=(max(0,2-low)+min(0,2-low)*(hit**4 if j==1 else ramp(42+7*m,48+7*m)))/cos(theta)
   add(side,0)
   add(side+'Link',degrees(atan2(28+px,46-py)))
   add(side+'Link',(1,max(.32,hypot(28+px,46-py)/79)),'scale')
   if dead:alpha(side+'Link',1-ramp(17,33))
   add(fist,(px,py),'translate');add(fist,angle)
  for m in range(3):
   n='orb'+str(m);a=u+m*tau/3
   ox=14*cos(a);oy=19*sin(a)+bob
   if m==0 and j==1:ox-=54*wind;oy+=27*wind
   if m==1 and not dead:ox+=x+36*hit;oy+=y-bob+24*hit
   s=1
   if j>=2 and m==[0,2,1][j-2]:
    ox+=([-5,9,-15][m]*wind+[344,114,195][m]*hit)
    oy+=([50,46,73][m]*wind+[-226,32,-105][m]*hit)
    s+=.28*wind-.76*hit
   if dead:
    q=ramp(6+4*m,29+5*m);ox+=q*[140,-117,155][m];oy-=q*[106,80,-10][m];s*=1-q
   if j>=2 and m==[0,2,1][j-2]:alpha(n,1-ramp(0,10)+ramp(24,36))
   add(n,(ox,oy),'translate');add(n,(max(.01,s),)*2,'scale');add(n,9*sin(a)+hit*26)
  if j==0:fx(3,207,215,159,77,83,pulse(12,16,17,24))
  if j==1:fx(3,71,37,392*ramp(13,25),112,0,pulse(16,21,23,34))
  if j==2:
   v=pulse(11,17,21,33);fx(0,211,106*v,221,233*v,0,v)
  if j==3:
   v=pulse(11,19,22,34);fx(1,207,89*v,302,205*v,0,v)
  if j==4:
   for i in range(3):
    z=ramp(7+3*i,26+3*i);fx([2,4,5][i],163+205*z,234+(i-1)*z*118,175,71,22*(i-1),pulse(7+3*i,13+3*i,19+3*i,26+3*i))
  if dead:
   alpha('rubble',pulse(46,57,72,99))
   add('rubble',(.7+.4*ramp(47,62),.3+.46*ramp(47,62)),'scale')
   alpha('mist',1-ramp(7,42));alpha('stream',1-ramp(19,51))
   for n in ['body','head','seal','NearFist','FarFist']:alpha(n,1-ramp(48,64))
   fx(6,0,33,321*ramp(43,72),79,0,pulse(43,56,58,76))
 if j==2:
  st['FarFist']=dict(attachment=[dict(time=0,name='FarFist'),dict(time=.34,name='palm')] if key.endswith('Gong') else [dict(time=0,name='palm'),dict(time=.53,name='FarFist')])
 r['animations'][key]=dict(bones=tr,slots=st)
(out/'rig.json').write_text(json.dumps(r));(out/'rig.atlas.txt').write_text(atlas);(out/'qa.json').write_text(json.dumps(qa))
only=set(sys.argv[1:]) or set(qa)
for k in only:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.516,only=only)
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
