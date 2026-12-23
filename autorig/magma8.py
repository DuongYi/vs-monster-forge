from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';out=D/'magma-v8/51';out.mkdir(exist_ok=True,parents=True)
qa=read(D/'batch4-v4/51/qa.json')
shutil.copyfile(ROOT/'magma51.png',out/'rig.png');shutil.copyfile(ROOT/'dragon51_fx.png',out/'lava.png')
atlas='rig.png\nsize:1774,887\nfilter:Linear,Linear\npma:false\n'
for n,rect in zip(['scales','head','lower','hood'],['0,10,1774,350','0,416,628,400','661,612,339,204','1020,480,754,312']):
 atlas+=n+'\nbounds:'+rect+'\n'
atlas+='\nlava.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
for part,rect in zip(['fire','burst','ring'],['600,61,654,435','17,565,565,665','600,558,654,696']):
 atlas+=part+'\nbounds:'+rect+'\n'
B=[dict(name='root')];skin={};slots=[]
def bone(n,p,x=0,y=0):B.append(dict(name=n,parent=p,x=x,y=y))
def quad(n,path,l,t,w,h,off=False):
 slots.append(dict(name=n,bone=n,attachment=n,color='ffffff00' if off else 'ffffffff'))
 skin[n]={n:dict(type='mesh',path=path,uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[l,t,l+w,t,l+w,t-h,l,t-h],width=w,height=h,hull=4)}
for i in range(13):bone('axis'+str(i),'root',-406+46*i,235)
for i in range(3):bone('tail'+str(i),'root',-406-46*(3-i),235)
bone('skull','axis12');bone('jaw','skull',14,-12)
for k in ['crest','mane']:bone(k,'skull',-8,2)
quad('crest','hood',-178,89,182,78)
# Rounded scale overlap tucked underneath the upper neck and jaw.
slots.append(dict(name='throat',bone='skull',attachment='throat'))
verts=[0,-12];uv0=[.854,.655];tris=[]
for ii in range(32):
 a=tau*ii/32
 verts.extend([40*cos(a),-12+32*sin(a)])
 uv0.extend([.854+.058*cos(a),.655-.188*sin(a)])
 tris.extend([0,ii+1,1+(ii+1)%32])
skin['throat']=dict(throat=dict(type='mesh',path='scales',vertices=verts,uvs=uv0,triangles=tris,width=80,height=64,hull=0))
slots.append(dict(name='serpent',bone='root',attachment='serpent'))
uv=[];vs=[];tr=[]
for i in range(121):
 z=i/8-3;m=floor(z);w=z-m
 for y in range(2):
  uv.extend([i/120,y]);vs.append(2 if w else 1)
  for j,a in [(m,1-w),(m+1,w)]:
   if a:vs.extend([1+(j if j>=0 else j+16),46*(z-j),114-170*y,a])
 if i:
  k=2*i;tr.extend([k-2,k,k-1,k-1,k,k+1])
skin['serpent']=dict(serpent=dict(type='mesh',path='scales',vertices=vs,uvs=uv,triangles=tr,width=690,height=170,hull=0))
quad('mane','hood',-138,32,148,55)
quad('jaw','lower',-13,17,108,53)
quad('skull','head',-96,83,212,134)
for i in range(9):
 n='star'+str(i);bone(n,'root');quad(n,'burst',-72,72,144,144,True)
r=dict(skeleton=dict(hash='magma51v8',spine='4.2.43'),bones=B,skins=[dict(name='default',attachments=skin)],slots=slots,animations={})
for i,part in enumerate(['ring','fire','burst','burst','burst','ring','ring']):
 n='lava'+str(i);r['bones'].append(dict(name=n,parent='root'))
 r['slots'].insert(0 if i in [3,4,5] else len(r['slots']),dict(name=n,bone=n,attachment=n,color='ffffff00'))
 skin[n]={n:dict(type='mesh',path=part,uvs=[0,0,1,0,1,1,0,1],vertices=[-.5,.5,.5,.5,.5,-.5,-.5,-.5],triangles=[0,1,2,2,3,0],width=1,height=1,hull=4)}
def E(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def R(a):
 a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
legs=[]
for key,info in qa.items():
 N=info['samples'];move=key=='Move';loop=info['loop'];dead=key=='Die';gong=key.endswith('Gong')
 j=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1 if key.startswith('S') else -1
 tracks={};st={}
 for f in range(N+1):
  t=f-30 if gong else f
  def add(n,v,c='rotate'):
   fields={'value':float(v)} if c=='rotate' else {'x':float(v[0]),'y':float(v[1])}
   tracks.setdefault(n,{}).setdefault(c,[]).append(dict(time=f/50,**fields))
  def alpha(n,v):st.setdefault(n,dict(alpha=[]))['alpha'].append(dict(time=f/50,value=max(0,min(1,v))))
  def fx(i,x,y,w,h,a,z):
   n='lava'+str(i);add(n,(x,y),'translate');add(n,(max(.01,w),max(.01,h)),'scale');add(n,a);alpha(n,z)
  def ramp(a,b):return E((t-a)/(b-a))
  def pulse(a,b,c,d):return ramp(a,b)*(1-ramp(c,d))
  p=[15,20,14,17,16,20][j]
  w=pulse(0,9,9,p) if j<2 else pulse(-30,-5,1,p)
  hit=pulse(9 if j<2 else 1,p,p+2,N if j<2 else 36)
  if j<0:w=hit=0
  u=tau*f/N if loop else 0
  fall=ramp(18,60) if dead else 0
  bounce=pulse(60,66,66,75) if dead else 0
  skull=-7+2*sin(u)+[6,4,17,8,-9,-15][j]*w+[-7,5,-16,-6,1,17][j]*hit
  if j==3:skull+=(-12+26*ramp(10,27))*hit
  if dead:skull+=13*pulse(0,10,10,25)+5*fall
  rest=np.array([7,6,-4,3,16,47,81,111,112,84,48,13],float)
  prep=[12,-10,-17,12,21,18][j]
  amp=[-.42,-.07,-.76,-.17,-.53,-.12][j]
  ang=[]
  for i,b in enumerate(rest):
   z=i/11
   extra=sin(u+5*z)-sin(5*z)
   v=b+(8 if move else 3)*extra
   if i>=4:v+=sin(pi*(i-3)/9)*(prep*w+amp*b*hit)
   if i<4 and j==1:v-=34*pulse(7+i,15+i,18+i,29+i)
   if dead:v=v*(1-fall)+(3.6 if i<8 else -1.5)*fall+6*sin(4*z)*pulse(8,23,23,51)
   ang.append(v)
  hx=-269+14*fall-14*w-36*hit
  hy=26+(12 if move else 6)*sin(u)+1*fall+8*bounce
  if j==1:hy+=99*pulse(7,15,20,32)
  if j==4:
   hy+=46*pulse(1,9,10,17)
   skull-=19*pulse(9,15,17,25)
   hx+=80*hit
  if loop:
   floorY=0;minY=100
   for m,depth in enumerate([5,13,18,23,26,30,34]):
    minY=min(minY,floorY-depth*cos(radians(ang[m])))
    floorY+=46*sin(radians(ang[m]))
   hy=-minY
  else:
   hy-=10*(1-fall)*(1-ramp(0,7) if dead else 1-.9*(hit+w))
  hy+=7*(1-fall)
  tx,ty=hx,hy
  for i in range(3):
   tilt=(6 if i==0 else -5)+ (13 if move else 5)*sin(u-i*.92)+8*w-9*hit
   if j==1:tilt-=28*pulse(6-i,12-i,17-i,30-i)
   if dead:tilt=tilt*(1-fall)+4*fall
   angle=min(tilt,degrees(asin(max(-1,min(1,(ty-(22-5*i))/46)))))
   tx-=46*cos(radians(angle));ty-=46*sin(radians(angle))
   add('tail'+str(2-i),(tx+406+46*(1+i),ty-235),'translate')
   add('tail'+str(2-i),angle)
  for m in range(13):
   a=(ang[max(0,m-1)]+ang[min(11,m)])/2
   if m==12:neckA=a;neck=(hx,hy)
   add('axis'+str(m),(hx+406-46*m,hy-235),'translate');add('axis'+str(m),a)
   if m<12:
    hx+=46*cos(radians(ang[m]));hy+=46*sin(radians(ang[m]))
  add('skull',skull-neckA)
  jaw=-3+1.6*sin(u)-[23,8,17,13,31,11][j]*w-[0,6,12,29,3,25][j]*hit
  if j in [0,4]:jaw-=18*pulse(p-7,p-4,p-3,p)
  if dead:jaw-=10*pulse(6,31,34,58)
  add('jaw',jaw)
  for m,n in enumerate(['mane','crest']):
   spread=.75+.044*sin(u-.4-m*.4)+.32*w+.25*hit
   lag=pulse(p-3+m,p+2+m,p+3+m,31) if j>=0 else 0
   add(n,(spread,spread),'scale');add(n,(1-2*m)*(9+12*w+12*lag)+4*sin(u-.55*m)+fall*25)
  if dead:
   for n in ['serpent','throat','jaw','skull','mane','crest']:
    alpha(n,1-ramp(74,99))
  if j>=0:
   x,y=np.array(neck)+R(skull)@[90,-26]
   z=ramp(p-6,p+14);power=pulse(p-5,p,p+2,p+12)
   if j==0:fx(0,x,y-9,32+86*z,26+77*z,75*z,power)
   if j==1:fx(0,-74+241*z,119-66*z,211+309*z,64+78*z,17-37*z,power)
   if j==2:
    for m in range(3):
     q=pulse(9+m*3,15+m*3,17+m*3,29+m*3)
     fx(m+2,215+m*84,102*q+4,122+40*q,214*q,0,q)
   if j==3:
    q=pulse(5,12,24,34);ang=skull-9;L=q*(265+16*sin(t*1.33))
    fx(1,x+.47*L*cos(radians(ang)),y+.47*L*sin(radians(ang)),L,151+17*sin(t),ang,q)
   if j==4:fx(6,x-2,y,48+136*z,52+129*z,90*z,power)
   if j==5:
    fx(5,36,266,186+470*z,186+319*z,82*z,power)
    fx(6,60,104,273+493*z,69+111*z,-2,power)
  for m in range(9):
   n='star'+str(m);a=m*2.4
   if dead:
    q=ramp(53+m*2,84+m*2);x=-302+64*m+22*sin(a+q*4);y=60+169*q;v=sin(pi*q)
   else:
    x=189*cos(a)+21*sin(u+a);y=210+136*sin(a)+22*sin(u+a*.5)
    v=.35+.26*sin(u+a)+.3*w
   add(n,(x,y),'translate');add(n,(.047+.05*v,)*2,'scale');alpha(n,v)
 r['animations'][key]=dict(bones=tracks,slots=st)
(out/'rig.json').write_text(json.dumps(r));(out/'rig.atlas.txt').write_text(atlas);(out/'qa.json').write_text(json.dumps(qa))
only=set(sys.argv[1:]) or set(qa)
for k in only:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.49,only=only)
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
