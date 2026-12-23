from standard import *
from math import sin,cos,tau
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-3/30';out=D/'prince-v8-4/30';out.mkdir(exist_ok=True)
shutil.copyfile(src/'rig.png',out/'rig.png')
r=read(src/'rig.json');qa=read(src/'qa.json')
page=cv2.imread(str(src/'casts.png'),-1);sheet=cv2.imread(str(out.parent/'parts.png'),-1)
atlas=(src/'rig.atlas.txt').read_text()
for name,x,y,w,h,X,Y in [('lining',101,201,799,528,8,1290),('tail',1064,165,615,580,820,1290)]:
 assert not page[Y:Y+h,X:X+w,3].any()
 page[Y:Y+h,X:X+w]=sheet[y:y+h,x:x+w]
 atlas=re.sub('v8'+name+r'\nbounds:[0-9,]+',f'v8{name}\nbounds:{X},{Y},{w},{h}',atlas)
cv2.imwrite(str(out/'casts.png'),page);(out/'rig.atlas.txt').write_text(atlas)
tr=r['animations']['Move']['bones']
for n in ['lining','tail','front','jade']:
 for k in [n,n+'End']:tr[k]['rotate']=[]
 tr[n]['translate']=[]
for f in range(57):
 t=tau*f/56
 def swing(lag):return sin(2*t-tau*lag/28)
 for name,top,end,x,y in [
 ('lining',-2+1.65*swing(3),-1.4+2.1*swing(5),0,4),
 ('tail',-3+2*swing(3),-2+3.1*swing(6),-5,5),
 ('front',1+3.7*cos(t-.5),-2+2.8*cos(t-.95),0,1),
 ('jade',-2+4*cos(t-.85),-2+3*cos(t-1.25),0,0)]:
  tr[name]['translate'].append(dict(time=f/50,x=x,y=y))
  for b,a in [(name,top),(name+'End',end)]:tr[b]['rotate'].append(dict(time=f/50,value=a))
r['skeleton']['hash']='prince-walk84'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
if (out/'Move').exists():shutil.rmtree(out/'Move')
with tempfile.TemporaryDirectory() as t:
 render(out,Path(t),qa,ss=2,camera=.65,only={'Move'})
 data=read(Path(t)/'world.json')['Move']['frames']
 assert all(abs(min(min(m[0][1::2]) for m in ms if m[-1] in ('foot0','foot1')))<.01 for ms,b in data)
