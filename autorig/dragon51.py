from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';src=D/'batch4-v4/51';out=D/'dragon-v5/51';out.mkdir(exist_ok=True,parents=True)
r=read(src/'rig.json');qa=read(src/'qa.json')
shutil.copyfile(src/'rig.png',out/'rig.png');shutil.copyfile(ROOT/'dragon51_fx.png',out/'lava.png')
atlas=(src/'rig.atlas.txt').read_text().rstrip()+'\n\nlava.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
for part,rect in zip(['claw','fire','burst','ring'],['0,0,590,564','600,61,654,435','17,565,565,665','600,558,654,696']):
 atlas+=part+'\nbounds:'+rect+'\n'
skin=r['skins'][0]['attachments'];r['skeleton']['hash']='dragon51v5'
for i,part in enumerate(['claw','fire','burst','burst','burst','ring','ring']):
 n='lava'+str(i);r['bones'].append(dict(name=n,parent='root'))
 r['slots'].insert(0 if i in [3,4,5] else len(r['slots']),dict(name=n,bone=n,attachment=n,color='ffffff00'))
 skin[n]={n:dict(type='mesh',path=part,uvs=[0,0,1,0,1,1,0,1],vertices=[-.5,.5,.5,.5,.5,-.5,-.5,-.5],triangles=[0,1,2,2,3,0],width=1,height=1,hull=4)}
def E(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def R(a):
 a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
legs=['hind','hindFar','fore','foreFar']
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
  hx=94+6*sin(u)+[61,-24,15,12,87,8][j]*hit-[29,21,32,39,46,48][j]*w
  hy=273+(10 if move else 7)*sin(u)+[5,24,64,24,-49,-38][j]*w+[-14,53,-86,8,50,58][j]*hit
  skull=-6+2*sin(u)+[6,4,17,8,-9,-15][j]*w+[-7,5,-16,-6,1,17][j]*hit
  if j==3:skull+=(-14+31*ramp(10,27))*hit
  if dead:
   hx+=14*ramp(0,11)-26*fall;hy+=22*pulse(0,11,11,24)-184*fall+12*bounce
   skull+=13*pulse(0,10,10,25)-12*fall
  neck=(hx,hy)
  for m in range(12,-1,-1):
   z=m/12;delay=(1-z)*6.1
   a=(6+22*sin(5.9*z+.42+u)*(1-.34*z))*(1-.75*z**6)
   if move:a+=10*sin(u-delay+.9)
   a+=w*([26,-14,23,22,-14,-32][j]*sin(pi*z)+24*cos(tau*z))
   a+=hit*([-11,29,-24,-4,27,9][j]*sin(pi*z)-12*sin(tau*z))
   if j==1:a+=59*sin(4.1*z+5*ramp(8,31))*hit*(1-z)
   if dead:a=a*(1-.98*fall)+12*sin(5*z)*pulse(8,27,27,57)
   add('axis'+str(m),(hx+346-38*m,hy-235),'translate');add('axis'+str(m),a*.69)
   if m==12:neckA=a*.69
   hx-=38*cos(radians(a));hy-=38*sin(radians(a))
  add('skull',skull-neckA)
  jaw=2+1.6*sin(u)-[23,8,17,13,31,11][j]*w-[0,6,12,29,3,25][j]*hit
  if j in [0,4]:jaw-=18*pulse(p-7,p-4,p-3,p)
  if dead:jaw-=13*ramp(6,42)
  add('jaw',jaw)
  for m,n in enumerate(['gillNear','gillFar']):
   spread=.49+.044*sin(u-.4-m*.4)+.32*w+.45*hit
   lag=pulse(p-3+m,p+2+m,p+3+m,31) if j>=0 else 0
   add(n,(spread,spread),'scale');add(n,(1-2*m)*(13+18*w+27*lag)+4*sin(u-.55*m)+fall*25)
  for m,k in enumerate(legs):
   far=m%2;front=m>=2;phase=u-m*1.33
   drag=(10 if move else 5)*sin(phase);swipe=pulse(p-7+far,p+far,p+2+far,31+far) if j>=0 else 0
   a=(-46+far*31 if front else -10+far*24)+drag
   b=(66-far*15 if front else -52+far*12)-.71*drag
   c=(-33 if front else -17)+.45*drag
   a+=(-26 if front else 15)*w+([62,6,42,7,49,53][j] if front else [-19,-44,-8,-13,-25,-48][j])*swipe
   b+=22*w-(48 if front else 8)*swipe
   c+=18*w+22*swipe
   settle=ramp(26+m*3,57+far*3) if dead else 0
   for name,v,target in zip([k,k+'Shank',k+'Paw',k+'Talon'],[a,b,c,8+.35*drag+17*w-26*swipe+16*hit],[-65+far*17 if not front else 44+18*far,-25 if not front else 36,-12,22]):
    add(name,v+(target-v)*settle)
  if dead:
   for n in ['dragonBody','jaw','skull','gillNear','gillFar']+[k+suffix for k in legs for suffix in ['','Shank','Paw']]:
    alpha(n,1-ramp(74,99))
  if j>=0:
   x,y=np.array(neck)+R(skull)@[130,-36]
   z=ramp(p-6,p+14);power=pulse(p-5,p,p+2,p+12)
   if j==0:fx(0,x-40,y-45-63*z,132+84*z,151+83*z,10-27*z,power)
   if j==1:fx(0,45+127*z,185-64*z,229,170,-60+82*z,power)
   if j==2:
    for m in range(3):
     q=pulse(9+m*3,15+m*3,17+m*3,29+m*3)
     fx(m+2,135+m*89,102*q+4,122+40*q,214*q,0,q)
   if j==3:
    q=pulse(5,12,24,34);ang=skull-9;L=q*(205+16*sin(t*1.33))
    fx(1,x+.47*L*cos(radians(ang)),y+.47*L*sin(radians(ang)),L,118+14*sin(t),ang,q)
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
 render(out,Path(tmp),qa,ss=2,camera=.57,only=only)
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
