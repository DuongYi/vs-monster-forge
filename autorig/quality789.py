from audit789 import *
import numpy as np
for n in cameras:
 d=out/n
 if not (d/'world.json').exists():continue
 r=json.loads((d/'rig.json').read_text());bones=[b['name'] for b in r['bones']]
 w=json.loads((d/'world.json').read_text())
 def pos(k):return np.array([b for m,b in w[k]['frames']])
 def diff(b):
  ds=np.linalg.norm(np.diff(b[:,:,:2],axis=0),axis=2)
  for i,key in enumerate(bones):
   if key.startswith(('fx','cord')):ds[:,i]=0
  t,i=np.unravel_index(ds.argmax(),ds.shape)
  return (bones[i],int(t),round(ds.max(),1))
 print(n,'hips',bones[:12],'move',diff(pos('Move')),'die',diff(pos('Die')),'attack',diff(pos('Attack_1')), 'joins',max(abs(pos(f'S{i}_Gong')[-1]-pos(f'S{i}_Tung')[0]).max() for i in range(1,5)))
 for k in ('Idle','Move'):
  a=pos(k);delta=np.linalg.norm(a[-1,:,:2]-a[0,:,:2],axis=1);print(k,bones[delta.argmax()],round(delta.max(),1),end=' ')
 print('feet',[(j,round(x,1)) for j,x in enumerate(np.diff(pos('Move')[:,bones.index('foot0'),1])) if abs(x)>5])
