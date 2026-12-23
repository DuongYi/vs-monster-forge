from standard import *
from math import sin,cos,tau
D=ROOT.parent/'workspace/autorig';src=D/'prince-flat/30';out=D/'prince-v8/30';out.mkdir(exist_ok=True)
r=read(src/'rig.json');qa=read(src/'qa.json')
skin=r['skins'][0]['attachments'];bones=r['bones'];B={b['name']:b for b in bones}
B['head']['y']=-4
B['armR'].update(x=30,y=40);B['armL'].update(x=-30,y=41)
names=['tunic','belt','jade','front','lining','tail','near','far','bracer']
sheet=cv2.imread(str(out.parent/'parts.png'),-1)
page=np.zeros((2048,2048,4),np.uint8)
atlas=(src/'rig.atlas.txt').read_text()+'\n\ncasts.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
for i,name in enumerate(names):
 j,k=divmod(i,3);tile=sheet[418*j:418*j+418,418*k:418*k+418]
 a,b,w,h=cv2.boundingRect((tile[:,:,3]>8).astype('uint8'))
 tile=tile[b-3:b+h+3,a-3:a+w+3];h,w=tile.shape[:2]
 x=8+420*k;y=8+420*j;page[y:y+h,x:x+w]=tile
 atlas+=f'v8{name}\nbounds:{x},{y},{w},{h}\n'
cv2.imwrite(str(out/'casts.png'),page);shutil.copyfile(src/'rig.png',out/'rig.png')
(out/'rig.atlas.txt').write_text(atlas)
def joint(n,parent,x,y):
 bones.append(dict(name=n,parent=parent,x=x,y=y));return len(bones)-1
def part(n,art,left,top,w,h,parent=None,offset=0):
 # Left-facing artwork. Counter the inherited root reflection in local mesh coordinates.
 uv=[];v=[];tr=[];rows=10 if parent else 1
 if parent:
  anchor=joint(n,parent,offset,0);tip=joint(n+'End',n,0,-h*.54)
 for j in range(rows+1):
  t=j/rows
  for u in [0,1]:
   uv.extend([u,t]);x=-left-u*w;y=top-h*t
   if parent:
    q=min(1,max(0,(t-.26)/.62));q=q*q*(3-2*q)
    v.extend([2,anchor,x,y,1-q,tip,x,y+h*.54,q])
   else:v.extend([x,y])
  a=2*j
  if j:tr.extend([a-2,a,a-1,a,a+1,a-1])
 skin[n]={n:dict(type='mesh',path='v8'+art,width=w,height=h,uvs=uv,vertices=v,triangles=tr,hull=0)}
part('chest','tunic',-39,82,78,95)
part('belt','belt',-43,17,86,31);joint('belt','hip',0,0)
part('front','front',-46,4,66,104,'hip',17)
part('lining','lining',-65,6,130,91,'hip')
part('tail','tail',-20,6,102,108,'hip',-20)
part('jade','jade',-10,0,20,59,'hip',-6)
for side,art in [('L','far'),('R','near')]:
 part('arm'+side,art,-23,18,46,68)
 part('elbow'+side,'bracer',-13,12,26,53)
slots={s['name']:s for s in r['slots']}
order='lock hair leg1 shin1 foot1 leg0 shin0 foot0 tail armL elbowL wristL lining chest front belt jade armR elbowR blade wristR head orb'.split()
r['slots']=[slots.get(n,dict(name=n,bone=n,attachment=n)) for n in order]
for n in list(skin):
 if n not in order:del skin[n]
for n in ['leg1','shin1','foot1','armL','elbowL']:slots[n]['color']='c6bac4ff'
r['animations']={k:r['animations'][k] for k in ['Idle','Move']}
qa={k:qa[k] for k in r['animations']}
for key,anim in r['animations'].items():
 tr=anim['bones'];run=key=='Move';N=34 if run else 66
 for n in ['coat','panel','edge','silkL','silkR','hemL','hemR','sleeveL','sleeveR']:tr.pop(n,None)
 for n in ['tail','lining','front','jade','belt']:
  tr[n]={'rotate':[]}
  if n!='belt':tr[n+'End']={'rotate':[]}
  for i in range(N+1):
   t=tau*i/N
   a,b={'tail':(-18+6*cos(2*t-1),-12+9*cos(2*t-2.3)),'lining':(-10+4*sin(2*t),-5+5*sin(2*t-1)),'front':(-8+10*cos(t-1.4),-8+9*cos(t-2.1)),'jade':(-16+8*cos(2*t-1),-6+9*cos(2*t-2)),'belt':(-4+sin(2*t),0)}[n] if run else (1.4*sin(t),1.8*sin(t-.8))
   tr[n]['rotate'].append(dict(time=i/50,value=a))
   if n!='belt':tr[n+'End']['rotate'].append(dict(time=i/50,value=b))
# Keep only live joints, then remap weighted vertex indices.
keep={slot['bone'] for slot in r['slots']}
weighted=[]
for attachments in skin.values():
 for mesh in attachments.values():
  v=mesh['vertices']
  if len(v)==len(mesh['uvs']):continue
  i=0
  while i<len(v):
   links=int(v[i]);i+=1
   for _ in range(links):
    keep.add(bones[v[i]]['name']);weighted.append((v,i));i+=4
for b in reversed(bones):
 if b['name'] in keep and 'parent' in b:keep.add(b['parent'])
live=[b for b in bones if b['name'] in keep]
for v,i in weighted:v[i]=live.index(bones[v[i]])
r['bones']=live
for a in r['animations'].values():a['bones']={k:v for k,v in a['bones'].items() if k in keep}
r['skeleton']['hash']='prince-v8-flat'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),qa,ss=2,camera=.65,only=set(qa))
