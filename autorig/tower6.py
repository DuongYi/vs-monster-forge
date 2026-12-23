from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';src=D/'tower-v51/45';out=D/'tower-v6/45';out.mkdir(parents=True,exist_ok=True)
r=read(src/'rig.json');qa=read(src/'qa.json');world=read(src.parent/'world.json')
for fn in src.glob('*.png'):shutil.copyfile(fn,out/fn.name)
shutil.copyfile(ROOT/'tower_magic.png',out/'aura.png')
atlas=(src/'rig.atlas.txt').read_text().rstrip()+'\n\naura.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
regions=['red','gold','cyan','ember','light','star','cloud','crack','debris']
for path,b in zip(regions,['0,0,422,436','424,5,410,426','836,0,418,438','56,453,318,337','451,444,351,354','882,450,318,339','0,912,414,269','416,825,415,429','836,833,418,407']):
 atlas+=path+'\nbounds:'+b+'\n'
r['skeleton']['hash']='tower6';skin=r['skins'][0]['attachments'];names=[b['name'] for b in r['bones']]
def E(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def setup(n,path,back):
 if n not in skin:
  r['bones'].append(dict(name=n,parent='root'))
  r['slots'].insert(0 if back else len(r['slots']),dict(name=n,bone=n,attachment=path,color='ffffff00'))
  skin[n]={}
 skin[n][path]=dict(type='mesh',path=path,width=1,height=1,uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[-.5,.5,.5,.5,.5,-.5,-.5,-.5],hull=4)
for key,clip in r['animations'].items():
 tr=clip['bones'];st=clip['slots'];dead=key=='Die';loop=qa[key]['loop'];move=key=='Move'
 N=qa[key]['samples'];elem=int(key[1])-1 if key.startswith('S') else -1
 if dead:
  for i in range(3):
   n='orb'+str(i)
   for c in ('translate','scale'):
    for k in tr[n][c]:
     k.update(x=0,y=0) if c=='translate' else k.update(x=1,y=1)
   st[n]=dict(alpha=[])
 for f,(_,bones) in enumerate(world[key]['frames']):
  t=f-30 if key.endswith('Gong') else f;u=tau*(f%N)/N
  def ramp(a,b):return E((t-a)/(b-a))
  def pulse(a,b,c,d):return ramp(a,b)*(1-ramp(c,d))
  def pt(n,x=0,y=0):
   X,Y,_,a=bones[names.index(n)];return X+x*cos(a)-y*sin(a),Y+x*sin(a)+y*cos(a)
  def fx(n,path,X,Y,w,h,angle,alpha,back=False):
   n='fx6_'+n
   if f==0:
    setup(n,path,back);st[n]=dict(alpha=[],attachment=[dict(time=0,name=path)])
    tr[n]=dict(rotate=[],translate=[],scale=[])
   for ch,vals in [('rotate',dict(value=angle)),('translate',dict(x=X,y=Y)),('scale',dict(x=max(.01,w),y=max(.01,h)))]:
    tr[n][ch].append(dict(time=f/50,**vals))
   st[n]['alpha'].append(dict(time=f/50,value=max(0,min(1,alpha))))
  charge=pulse(-29,-4,3,13) if elem>=0 else 0
  chest=pt('body',17,20)
  for i,m in enumerate([0,2,1]):
   n='orb'+str(m);p=regions[3+i];x,y=pt(n)
   k=charge if i==elem else 0
   v=.19+.09*sin(u+2*i) if loop else .19+.09*sin(2*i)
   fade=st[n]['alpha'][f]['value'] if n in st and not dead else 1
   if dead:
    peak=24+i*10;q=ramp(peak-8,peak+2);z=ramp(peak,peak+21)
    x,y=[(-137,310),(-150,190),(119,284)][m if m==0 else 3-m]
    x+=14*cos(m*tau/3);y+=19*sin(m*tau/3)
    tr[n]['translate'][f].update(x=14*cos(m*tau/3),y=19*sin(m*tau/3))
    fade=1-q;st[n]['alpha'].append(dict(time=f/50,value=fade))
    k=pulse(peak-12,peak-2,peak,peak+6)
    for j in range(5):
     a=tau*j/5+i
     fx('shatter%d%d'%(i,j),p,x+75*z*cos(a),y+61*z*sin(a)+[49,-58,12][i]*z,43-29*z,22-10*z,degrees(a),pulse(peak-2,peak+2,peak+6,peak+20))
    fx('break'+str(i),['red','debris','cyan'][i],x,y,54+119*z,54+119*z,86*z,pulse(peak-3,peak,peak+3,peak+13))
   fx('orb'+str(i),regions[i],x,y,92+38*k,92+38*k,90*i+(180*u/pi if loop else 120*k)*(-1 if i==1 else 1),(v+.73*k)*fade,True)
   fx('core'+str(i),p,x,y,59+58*k,54+46*k,0,(v+.64*k)*fade)
   if loop:
    for j in range(2):
     a=(u/tau+i*.28+j*.5)%1
     fx('dust%d%d'%(i,j),p,x-(137 if move else 33)*a,y+38*a+9*sin(a*tau),21,21,15,sin(pi*a)*.83,True)
   if elem==i:
    for j in range(4):
     q=((t+30+j*4)/16)%1
     fx('feed'+str(j),p,x+(chest[0]-x)*q,y+(chest[1]-y)*q-42*sin(pi*q),34,25,0,k*sin(pi*q))
  if elem>=0 or dead:
   a=charge if not dead else (1-ramp(4,26))*(.54+.45*cos(t*1.35))
   p=regions[3+elem] if not dead else 'light'
   for j,(pos,w,h) in enumerate([(pt('head',7,35),61,29),(pt('head',45,35),43,25),(chest,96,96),(pt('seal',0,-21),37,56),(pt('head',30,78),42,54)]):
    fx('beacon'+str(j),p,*pos,w,h,0,a)
   if not dead:
    fx('seal',regions[elem],*pt('body',0,25),290+70*a,290+70*a,2*t,.52*a,True)
    hand=pt('NearFist' if elem==1 else 'FarFist',18,3)
    fx('palm',regions[elem],*hand,129,129,t*4,pulse(-15,0,11,21)*.83)
    fx('blast',p,*hand,178,165,0,pulse(6,12,14,21))
  if loop or dead:
   for j in range(3):
    q=(u/tau+j/3)%1 if loop else ramp(35+j*6,96)
    x,y=pt('waft')
    fx('trail'+str(j),'cloud',x-32-(122 if move else 47)*q,y-19+18*sin(tau*q+j) if loop else 59+160*q,145+103*q,76+52*q,12*sin(q*tau),sin(pi*q)*(.59 if move or dead else .26),True)
  if key=='Attack_1':
   x,y=pt('NearFist',46,0);q=ramp(11,25)
   fx('air','cyan',x,y,39+87*q,87+143*q,19,pulse(9,16,17,26)*.76)
   fx('strike','light',x,y,159,153,0,pulse(12,16,17,21))
   fx('dash','cloud',x-112,y,221,80,0,pulse(9,14,16,23),True)
  if key=='Attack_2' or elem==1 or dead:
   b=52 if dead else 19 if elem==1 else 21;q=ramp(b-4,b+12);x=0 if dead else 149 if elem==1 else 67
   fx('floor','crack',x,27,94+266*q,38+72*q,0,pulse(b-4,b,b+6,b+16),True)
   fx('stones','debris',x,59+57*sin(pi*q),66+270*q,47+146*q,18*q,pulse(b-4,b,b+3,b+13))
  if elem==0:
   x,y=pt('FarFist',42,0);q=ramp(5,16)
   fx('fireball','red',x+(212-x)*q,y+(33-y)*q,88,88,15*t,pulse(2,6,13,17))
   fx('burn','ember',210,42,295,103,0,pulse(10,15,23,34))
   for j in range(7):
    q=ramp(11+j,28+j)
    fx('coal'+str(j),'ember',211+113*q*cos(4*j),61+q*(135+71*sin(j)),36,43,j*23,pulse(9+j,15+j,19+j,29+j))
  if elem==1:
   fx('stonearm','debris',*pt('NearFist'),137,125,-t*2,pulse(-13,1,13,19)*.83)
   for j in range(2):
    q=pulse(8+j*7,14+j*7,18+j*6,29+j*6)
    fx('ridge'+str(j),'rock',102+j*160,59*q+6,172,135*q,0,q,True)
  if elem==2:
   for j in range(3):
    q=ramp(3+j*2,25+j*2)
    fx('gust'+str(j),'cyan',85+143*q,168+j*60,96+81*q,56+35*q,13*t+50*j,pulse(j*2,9+j*2,14+j*2,25+j*2)*.72,True)
  if dead:
   fx('split','crack',*pt('body',5,6),126,139,5,pulse(27,42,49,60))
   fx('ash','cloud',0,49+101*ramp(53,96),285,168,-6,pulse(47,65,68,95)*.65)
   for j in range(2):
    fx('extinct'+str(j),'statichead',*pt('head',7+38*j,35),25-8*j,12,-14+42*j+degrees(bones[3][3]),pulse(13,21,48,64))
    if f==0:
     n='fx6_extinct'+str(j)
     pts=[(cos(i*tau/16),sin(i*tau/16)) for i in range(16)]
     skin[n]['statichead'].update(vertices=[v*.5 for p in pts for v in p],uvs=[v for x,y in pts for v in ((219+6*x)/500,(194-4*y)/500)],triangles=[v for i in range(1,15) for v in [0,i,i+1]],hull=16)
(out/'rig.json').write_text(json.dumps(r));(out/'rig.atlas.txt').write_text(atlas);(out/'qa.json').write_text(json.dumps(qa))
for k in (['Die'] if 'die' in sys.argv else qa):
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.516,only={"Die"} if "die" in sys.argv else set(qa))
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
