from standard import *
from math import *
out=ROOT.parent/'workspace/autorig/lam-v6/42';out.mkdir(exist_ok=True)
B=[dict(name='root')];pos={'root':(630,1204)};slots=[];skin={};pages={}
for name,page in [('Idle','rig'),('fill','casts')]:
 shutil.copyfile(out.parent/(name+'.png'),out/(page+'.png'))
 pages[page]=[page+'.png','size:1254,1254','filter:Linear,Linear','pma:false']
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def bone(n,p,x,y):
 pos[n]=(x,y);B.append(dict(name=n,parent=p,x=x-pos[p][0],y=pos[p][1]-y))
def layer(n,chain,rows,fit=None):
 page='casts' if fit else 'rig';pages[page].extend([n,'bounds:0,0,1254,1254'])
 slots.append(dict(name=n,bone=chain[0],attachment=n))
 uv=[];tr=[];v=[]
 for j,(y,l,r) in enumerate(rows):
  for x in [l,r]:
   uv.extend([x/1254,y/1254])
   X,Y=fit(x,y) if fit else (x,y)
   w=[1.]
   for b in chain[1:]:
    z=ease((Y-pos[b][1]+48)/96);w[-1]-=z;w.append(z)
   v.append(sum(a>0 for a in w))
   for b,a in zip(chain,w):
    if a>0:v.extend([list(pos).index(b),X-pos[b][0],pos[b][1]-Y,a])
  k=j*2
  if j:tr.extend([k-2,k-1,k,k-1,k+1,k])
 skin[n]={n:dict(type='mesh',vertices=v,uvs=uv,triangles=tr,hull=0,width=1254,height=1254)}
def rect(x,X,y,Y):return [(a,x,X) for a in range(y,Y,20)]+[(Y,x,X)]
bone('hip','root',640,700);bone('body','hip',640,700);bone('head','body',631,512)
bone('hair','head',500,249);bone('locks','hair',399,479);bone('ends','locks',355,655)
layer('pony',['hair','locks','ends'],[(48,250,670),(208,250,623),(360,250,526),(462,250,504),(539,250,520),(641,250,488),(740,250,444),(810,250,406)])
for s,x,e,w in [('L',566,556,546),('R',707,738,779)]:
 bone('arm'+s,'body',x,590);bone('elbow'+s,'arm'+s,e,716);bone('wrist'+s,'elbow'+s,w,798 if s=='R' else 828)
bone('blade','wristR',780,797);bone('tassel','blade',799,850)
def cloth(n,x):
 bone(n,'hip',x,700);bone(n+'Mid',n,x,831);bone(n+'Tip',n,x,950)
 return [n,n+'Mid',n+'Tip']
layer('back',cloth('back',642),rect(80,545,675,1199),lambda x,y:(640+(x-313)*.84,681+(y-685)*.745))
for i,x in [('1',692),('0',574)]:
 chain=[k+i for k in ['leg','shin','foot']]
 for b,p,y in zip(chain,['hip']+chain,[744,934,1124]):bone(b,p,x,y)
 layer('pants'+i,chain,rect(208,413,50,532),lambda a,b:(x+(a-306)*.91,1204+(b-524)*1.08))
layer('lining',cloth('lining',625),rect(80,545,675,1199),lambda x,y:(634+(x-313)*.65,680+(y-685)*.639))
layer('cloud',cloth('cloud',600),rect(791,1058,675,1199),lambda x,y:(588+(x-1008)*.89,686+(y-685)*.771))
layer('far',cloth('far',695),[(690,670,710),(760,655,726),(836,658,745),(930,678,777),(955,682,779),(1002,683,806),(1075,704,820)])
layer('near',cloth('near',622),[(714,624,667),(808,592,657),(877,549,648),(941,495,632),(1007,448,618),(1042,526,611),(1068,595,607)])
layer('sash',cloth('sash',668),[(711,636,695),(807,595,712),(895,608,709),(961,612,700),(1020,608,691),(1037,678,691)])
layer('under',['body'],rect(795,1089,85,474),lambda x,y:(642+(x-939)*.77,487+(y-100)*.82))
layer('chest',['body'],[(503,605,667),(544,562,702),(614,570,721),(675,589,713),(709,583,722),(730,610,697)])
bone('jade','hip',683,722)
layer('jade',['jade'],[(718,674,698),(766,671,700),(809,669,700),(839,680,690)])
bone('sheath','hip',633,720)
layer('sheath',['sheath'],[(704,621,661),(776,570,611),(776,570,611),(858,571,574),(867,509,540),(873,493,540),(939,438,488),(969,449,462)])
# Reuse unobstructed scabbard midsection beneath the near hand.
m=skin['sheath']['sheath']
for j,(y,l,r) in enumerate([(776,570,611),(858,502,544),(867,498,541)],2):
 for i,x in enumerate((l,r)):
  m['vertices'][j*10+i*5+2]=x-633
m['uvs'][8:20]=[val/1254 for val in (497,874,537,874,448,931,489,931,447,934,487,934)]
layer('armNear',['armL','elbowL','wristL'],[(535,582,603),(554,510,618),(616,487,635),(650,470,595),(715,440,592),(770,403,583),(817,381,573),(858,374,566),(865,380,552),(887,385,482),(935,390,435),(982,389,410)])
layer('armFar',['armR','elbowR','wristR'],[(550,690,735),(607,704,751),(650,709,760),(725,708,822),(776,731,801),(814,754,799),(826,776,790)])
layer('sword',['blade'],[(766,813,856),(800,791,866),(837,768,882),(858,810,888),(929,876,942),(1006,947,970)])
layer('tassel',['tassel'],[(837,787,808),(901,793,811),(947,793,840),(958,800,830)])
layer('face',['head'],[(126,579,871),(217,496,865),(340,420,850),(455,455,856),(501,509,853),(531,594,847),(541,718,832),(566,763,821),(635,741,809)])
atlas=pages['rig']+['']+pages['casts']
qa={}
for key,N in [('Idle',90),('Move',56)]:
 walk=key=='Move';tr={}
 def add(n,v,ch='rotate'):
  fields={'value':v} if ch=='rotate' else {'x':v[0],'y':v[1]}
  tr.setdefault(n,{}).setdefault(ch,[]).append(dict(time=f/50,**fields))
 for f in range(N+1):
  t=f*tau/N;u=2*t if walk else t;q=sin(u);c=cos(t-.25)
  h=-10-8*cos(u-.65) if walk else -6+3*q
  add('hip',(0,h),'translate')
  a=-1.7+.6*q if walk else -.45*q
  for n,v in dict(body=a,head=-.86*a+.38*sin(u-.4),hair=(-3 if walk else 0)+1.3*sin(u-.7),locks=2*sin(u-1.3),ends=2*sin(u-1.7),jade=4*sin(t-.6),sheath=-2*c).items():add(n,v)
  for j,n in enumerate(['back','lining','cloud','far','near','sash']):
   swing=[-4,1,-6,6,-7,-2][j]*c if walk else .45*sin(t-j*.3)
   add(n,swing*.34)
   add(n+'Mid',swing*.54+(.9*sin(u-.45*j) if walk else .45*q))
   add(n+'Tip',swing*.35+1.5*sin(u-.36*j-.7))
  for s,sign in [('R',1),('L',-1)]:
   A=sign*(11*c if walk else .95*q)
   E=sign*(3*sin(t) if walk else .65*q)
   add('arm'+s,A);add('elbow'+s,E)
   if s=='R':
    add('blade',-A*.53-E*.7-a);add('tassel',-A*.47+4*sin(t-.7))
  for i in range(2):
   z=(f+28*i)%56;v=max(0,(z-34)/22)
   x=(103-206*z/34+56*206/34*ease(v)) if walk else 0
   roll=(5*(1-ease(z/5))-10*ease((z-27)/8)+15*ease((z-35)/18)) if walk else 0
   r=radians(roll);p=77 if roll<0 else -37
   dx=x+p*(1-cos(r))-80*sin(r)
   dy=460+h-80*cos(r)+p*sin(r)-(42*sin(pi*v)**2 if walk else 0)
   rise=min(0,sqrt(379**2-dx*dx)-dy)
   add('leg'+str(i),((1-2*i)*(39 if walk else 0),rise),'translate')
   dy+=rise;k=degrees(acos(hypot(dx,dy)/380));b=k+degrees(atan2(dx,dy))
   for n,l in zip(['leg','shin','foot'],[b,-2*k,roll+2*k-b]):add(n+str(i),l)
 qa[key]=dict(bones=tr)
(out/'rig.atlas.txt').write_text('\n'.join(atlas)+'\n')
(out/'rig.json').write_text(json.dumps(dict(skeleton=dict(hash='lam42v6',spine='4.2.43'),bones=B,slots=slots,skins=[dict(name='default',attachments=skin)],animations=qa)))
(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),{k:dict(duration=n/50,samples=n,loop=True,mode='bones') for k,n in [('Idle',90),('Move',56)]},ss=2,camera=.228,only=set(qa))
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
