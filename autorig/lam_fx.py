from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';src=D/'lam-v6-full/42';out=D/'lam-fx/42';out.mkdir(exist_ok=True,parents=True)
if not (out/'wind.png').exists():shutil.copyfile(ROOT/'lam_wind.png',out/'wind.png')
r=read(src/'rig.json');qa=read(src/'qa.json');world=read(src.parent/'world.json')
atlas=(src/'rig.atlas.txt').read_text().split('flick.png')[0]
for n in atlas.splitlines():
 if n.endswith('.png'):shutil.copyfile(src/n,out/n)
old={'flick','return','gale','crescent','cyclone'}
r['skeleton']['hash']='lam6-jade-wind'
r['bones']=[b for b in r['bones'] if b['name'] not in old]
r['slots']=[s for s in r['slots'] if not s['name'].startswith('fx_')]
skin=r['skins'][0]['attachments']
for n in old:skin.pop('fx_'+n)
atlas+='wind.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
for name,bounds in zip(['cut','dart','orbit','moon'],['160,8,376,592','604,152,650,321','0,790,640,283','658,582,596,672']):
 atlas+=name+'\nbounds:'+bounds+'\n'
def layer(n,path,front):
 r['bones'].append(dict(name=n,parent='root'))
 r['slots'].insert(len(r['slots']) if front else 0,dict(name='fx_'+n,bone=n,attachment=n,color='ffffff00'))
 skin['fx_'+n]={n:dict(type='mesh',path=path,width=1,height=1,uvs=[0,0,1,0,1,1,0,1],vertices=[-.5,.5,.5,.5,.5,-.5,-.5,-.5],triangles=[0,1,2,2,3,0],hull=4)}
for i in range(6):layer('wind'+str(i),'orbit',i==0)
for i in range(9):layer('ray'+str(i),'dart',i<3)
for i in range(3):layer('slash'+str(i),'cut',i==0)
layer('wave','moon',False)
def E(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
only=set()
for key,a in r['animations'].items():
 if key in ['Idle','Move','Die']:continue
 only.add(key)
 for n in old:a['bones'].pop(n,None)
 a['slots']={}
 for f,(_,bones) in enumerate(world[key]['frames']):
  x,y,_,ang=bones[13];A=degrees(ang);tx=x+510*cos(ang);ty=y+510*sin(ang)
  t=f-30 if key.endswith('Gong') else f
  def fx(n,x,y,w,h,rot,alpha):
   tr=a['bones'].setdefault(n,dict(rotate=[],translate=[],scale=[]))
   for k,d in [('translate',dict(x=x,y=y)),('rotate',dict(value=rot)),('scale',dict(x=max(w,.1),y=max(h,.1)))]:
    tr[k].append(dict(time=f/50,**d))
   a['slots'].setdefault('fx_'+n,dict(alpha=[]))['alpha'].append(dict(time=f/50,value=max(0,min(1,alpha))))
  def pulse(lo,pk,end):return E((t-lo)/(pk-lo))*E((end-t)/(end-pk))
  if key=='Attack_1':
   for i in range(3):
    z=E((t-10-1.5*i)/12)
    fx('slash'+str(i),637-43*i+154*z,834-447*z,290+151*z,490+315*z,46-72*z,pulse(9+i,16+i,23+i)*(1-.3*i))
  if key=='Attack_2':
   fx('ray0',x+368*cos(ang),y+368*sin(ang),615,210,A,1.0*pulse(15,21,28))
   for i in range(1,4):
    z=E((f-18-i)/9)
    fx('ray'+str(i),948+250*z,522+(-1)**i*z*(42+i*37),255-169*z,44,(-1)**i*(7+i*7),pulse(17+i,21+i,29+i))
  if key.startswith('S'):
   charge=E((t+27)/24)*E((9-t)/9)
   fx('ray0',x+263*cos(ang),y+263*sin(ang),485,97+25*sin(t*.42),A,charge*.84)
   for i in range(4):
    z=((t+30+4*i)%16)/16
    p=pi*.5*i+t*.085
    fx('ray'+str(i+5),tx+185*(1-z)*cos(p),ty+185*(1-z)*sin(p),112-48*z,38,degrees(p)+180,charge*sin(pi*z))
  if key.startswith('S1'):
   for i in range(3):
    z=E((t-9-i)/20)
    fx('ray'+str(i+1),563+621*z,476+[0,1,-1][i]*z*164,461+154*z,189 if i else 310,[0,14,-14][i],pulse(7+i,16+i,30+i)*(1 if i==0 else .78))
   fx('wind0',802,472,270+338*E((t-12)/13),169,88,pulse(11,17,25)*.7)
  if key.startswith('S2'):
   z=E((t-9)/22)
   fx('wave',493+480*z,366+396*z,355+389*z,500+650*z,-40+68*z,pulse(9,19,34))
   for i in range(2):
    u=E((t-9-i)/16)
    fx('slash'+str(i),562+234*u-66*i,317+527*u,355,563+244*u,-51+85*u,pulse(10+i,17+i,26+i)*.8)
  if key.startswith('S3'):
   for i in range(6):
    z=E((t+5-i*2)/22);p=t*.29+i*1.8
    width=(395+95*i+84*sin(p))*(.75+z*.45)
    fx('wind'+str(i),83+z*296+sin(p)*54,95+z*(73+166*i)+25*cos(p),width,width*.45,8*sin(p),pulse(-18+i*4,12+i*2,31+i)*(.69 if i==0 else .93))
   for i in range(1,5):
    z=E((t-i)/23);p=t*.28+i*pi/2
    fx('ray'+str(i),269+z*115+(160+z*293)*cos(p),172+z*840+90*sin(p),195,60,90+54*sin(p),pulse(i,12+i,26+i)*.8)
(out/'rig.atlas.txt').write_text(atlas);(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text(json.dumps(qa))
for k in only:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.184,only=only)
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
