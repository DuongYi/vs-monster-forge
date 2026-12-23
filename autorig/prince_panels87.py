from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-5/30';out=D/'prince-v8-7/30';out.mkdir(exist_ok=True,parents=True)
r=read(src/'rig.json');qa=read(src/'qa.json')
for n in ('rig.atlas.txt','casts.png','rig.png'):shutil.copyfile(src/n,out/n)
skin=r['skins'][0]['attachments']
for n in ('belt','front','jade','tail'):del skin[n]
r['slots']=[s for s in r['slots'] if s['name'] in skin]
r['slots'].insert(next(i for i,s in enumerate(r['slots']) if s['name']=='lining'),r['slots'].pop(next(i for i,s in enumerate(r['slots']) if s['name']=='chest')))
# Preserve exact original robe artwork and bind its zones continuously.
uv=[];tri=[];vs=[];bones=r['bones']
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
rows=[(0,46,99),(8,45,104),(18,44,109),(28,43,110),(40,36,116),(53,28,126),(65,25,141),(74,19,148),(84,10,157),(94,4,166),(104,0,173),(113,2,166),(120,10,154),(128,20,139)]
for j,(y,l,h) in enumerate(rows):
 for i in range(25):
  x=l+(h-l)*i/24;Y=min(y, np.interp(x,[0,24,57,64,85,106,124,148,173],[115,125,127,124,126,124,123,121,106]))
  X=(80-x)*.93;Z=(16-Y)*.97
  uv.extend([x/173,Y/137]);d=smooth((Y-23)/87)
  left=1-smooth((x-49)/33);right=smooth((x-90)/37)
  w={23:1-d}
  for idx,fraction in [(24,left),(26,1-left-right),(28,right)]:
   q=smooth((Y-57)/67)
   w[idx]=fraction*d*(1-q);w[idx+1]=fraction*d*q
  w={n:v for n,v in w.items() if v>0}
  vs.append(len(w))
  for n,v in w.items():
   b=bones[n];bx=bones[n-1]['x'] if n in (25,27,29) else b['x']
   vs.extend([n,X-bx,Z-b['y'],v])
  a=j*25+i
  if i and j:tri.extend([a-26,a-1,a-25,a-25,a-1,a])
skin['lining']['lining']=dict(type='mesh',path='coat',width=173,height=137,uvs=uv,vertices=vs,triangles=tri,hull=0)
for k,a in r['animations'].items():
 t=a['bones'];N=round(qa[k]['duration']*50)
 for n in ['front','lining','tail']:
  for c in ('scale','translate'):t[n].pop(c,None)
  for i in range(N+1):
   top=t[n]['rotate'][i];tip=t[n+'End']['rotate'][i]
   if k=='Die':
    q=smooth((i-13)/19);fall=smooth((i-44)/23)
    top['value']=-5*q-57*fall;tip['value']=-4*q-7*fall
    t[n].setdefault('scale',[]).append(dict(time=i/50,x=1-.2*q-.17*fall,y=1-.31*q-.08*fall))
   else:
    top['value']*=.43;tip['value']*=.5
r['skeleton']['hash']='prince-original-87'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
keys={'Move','Idle'} if '--test' in sys.argv else set(qa)
for k in keys:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as t:render(out,Path(t),qa,ss=2,camera=.65,only=keys)
