from pathlib import Path
import json,numpy as np
from PIL import Image,ImageSequence
D=Path('../workspace/autorig/elder-full')
w=json.load(open(D/'world.json'))
for k in ['Idle','Move']:
 assert all(f.read_bytes()==(D.parent/'elder-v87'/'31'/k/f.name).read_bytes() for f in (D/'31'/k).glob('*.webp'))
for j in '123':
 a,b=[np.array(w['S'+j+'_'+n]['frames'][i][1]) for n,i in [('Gong',-1),('Tung',0)]]
 assert np.max(abs(a-b))<.001
for k,d in w.items():
 v=np.array([b for ms,b in d['frames']]);pos=v[:,8,:2]-v[:,7,:2];z=v[:,8,3]
 if k!='Die':assert abs(pos[:,0]*np.cos(z)+pos[:,1]*np.sin(z)).max()<1.01
 with Image.open(D/'31'/(k+'.gif')) as a:
  assert abs(sum(p.info['duration'] for p in ImageSequence.Iterator(a))*.001-d['duration'])<.001
  print(k,a.n_frames)
