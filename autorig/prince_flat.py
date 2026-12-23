from standard import *
D=ROOT.parent/'workspace/autorig'
src=D/'prince-v7-all/30';out=D/'prince-flat/30';out.mkdir(parents=True,exist_ok=True)
for n in ['rig.png','rig.atlas.txt']:shutil.copyfile(src/n,out/n)
r=read(src/'rig.json');qa=read(src/'qa.json')
bones=r['bones'];skin=r['skins'][0]['attachments']
for slot in skin.values():
 for m in slot.values():
  v=m['vertices']
  if len(v)==len(m['uvs']):continue
  i=0
  while i<len(v):
   n=int(v[i]);i+=1
   for j in range(n):
    if v[i]>=3:v[i]+=1
    i+=4
bones.insert(3,dict(name='neck',parent='body',x=0,y=58,length=12,rotation=90))
B={b['name']:b for b in bones}
B['head'].update(parent='neck',x=12,y=-7,rotation=-90)
B['root']['scaleX']=-1
for k in ('chest','coat','socket0','socket1','armL'):
 m=skin[k][k];v=m['vertices']
 for i in range(0,len(v),2):
  v[i]=-v[i]
  if k=='chest':v[i]+=3
  if k=='armL':v[i]-=1
 for i in range(0,len(m['triangles']),3):
  m['triangles'][i:i+3]=m['triangles'][i:i+3][::-1]
B['coat']['x']=3
B['armL']['x']=-35
B['armR']['x']=34
# Anchor belt to hips, let the lower hem trail.
m=skin['coat']['coat'];v=m['vertices'];w=[]
base=bones.index(B['coat'])
for name,y in [('panel',-39),('edge',-84)]:
 bones.append(dict(name=name,parent='coat',x=0,y=y))
for x,y in zip(v[::2],v[1::2]):
 t=max(0,min(2,(-y-12)/46));weights=[(idx,offset,1-abs(j-t)) for j,(idx,offset) in enumerate([(base,0),(len(bones)-2,39),(len(bones)-1,84)]) if abs(j-t)<1]
 w.append(len(weights))
 for idx,offset,value in weights:w.extend([idx,x,y+offset,value])
m['vertices']=w
for key,a in r['animations'].items():
 tr=a['bones'];head=tr['head']['rotate']
 tr['neck']={'rotate':[dict(time=p['time'],value=.34*p['value']) for p in head]}
 for p in head:p['value']*=.66
 if key=='Move':
  tr['coat']['scale']=[dict(time=0,x=1,y=.92)]
 for k,phase,amp in [('panel',.4,5),('edge',1.1,9)]:
  tr[k]={'rotate':[]}
  for p in tr['coat']['rotate']:
   t=p['time']/qa[key]['duration']
   val= -amp*(1+.55*math.sin(t*math.tau-phase)) if key=='Move' else .22*p['value']*math.sin(math.pi*t)**2
   tr[k]['rotate'].append(dict(time=p['time'],value=val))
r['skeleton']['hash']='prince-flat-left'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
keys={'Idle','Move','Attack_1','S1_Tung'} if '--sample' in sys.argv else set(qa)
for k in keys:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),qa,ss=2,camera=.65,only=keys)
