from standard import *
from math import sin,pi
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-4/30';out=D/'prince-v8-4-all/30';out.mkdir(parents=True,exist_ok=True)
for n in ('rig.png','casts.png','rig.atlas.txt'):shutil.copyfile(src/n,out/n)
r=read(src/'rig.json');qa=read(D/'prince-v8-3/30/qa.json')
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
for k,a in r['animations'].items():
 if k=='Move':continue
 tr=a['bones'];N=round(qa[k]['duration']*50)
 for n,x,y,lag,amount in [('lining',0,4,3,.27),('tail',-5,5,5,.54),('front',0,1,3,.34),('jade',0,0,6,.58)]:
  root=tr[n];end=tr[n+'End'];root['translate']=[]
  angles=[v['value'] for v in root['rotate']]
  for i in range(N+1):
   f=i/50
   top=angles[i];tip=end['rotate'][i]['value']
   if k=='Die':
    knee=ease((i-16)/16);fall=ease((i-43)/23)
    wave=sin(pi*ease((i-32-lag)/13))*3+sin(pi*ease((i-65-lag)/(8 if n=='tail' else 18)))*4
    yoff=y*(1-knee)-fall*dict(tail=1,front=4,lining=4,jade=0)[n]
    tip-=wave+1.291*(1-knee)
    if n=='tail':
     settle=ease((i-43)/23)
     top+=settle*18
     tip+=ease((i-46)/23)*32
     root['scale'][i]['y']*=1-.28*settle
     root['scale'][i]['x']*=1+.16*settle
   elif k=='Idle':
    yoff=y
    top*=.65
    tip=1.8*sin(2*pi*i/N-.8)
   else:
    yoff=y
    fade=ease(i/5)*ease((N-i)/7)
    j=max(0,i-lag)
    speed=tr['body']['rotate'][j]['value']-tr['body']['rotate'][max(0,j-2)]['value']
    tip=-1.291+fade*(.38*(tip+1.291)+amount*speed+.33*(angles[j]-top))
    if n=='tail':top=.62*top+.38*tr['lining']['rotate'][i]['value']
   root['translate'].append(dict(time=f,x=x,y=yoff))
   root['rotate'][i]['value']=top
   end['rotate'][i]['value']=tip
r['skeleton']['hash']='prince-v84-full'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text(json.dumps(qa))
update={'Die'} if '--die' in sys.argv else set(qa)
for k in update:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.65,only=update)
 w=read(Path(tmp)/'world.json')
 for j in '123':
  b,c=[np.array(w['S'+j+'_'+k]['frames'][f][1]) for k,f in [('Gong',-1),('Tung',0)]]
  assert abs(b[:32]-c[:32]).max()<.001
 for n in ['lining','tail','front']:
  y=[min(m[0][1::2]) for ms,b in w['Die']['frames'] for m in ms if m[-1]==n]
  print(n,min(y),y[-1])
 assert all(f.read_bytes()==(out/'Move'/f.name).read_bytes() for f in (src/'Move').glob('*.webp'))
