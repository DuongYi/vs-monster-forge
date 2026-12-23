from audit1013 import *
import numpy as np
def check(n):
 d=out/n;r=json.loads((d/'rig.json').read_text());w=json.loads((d/'world.json').read_text())
 b=[v['name'] for v in r['bones']]
 qa={'clips':len(w)}
 def bones(k):return np.array([x for _,x in w[k]['frames']])
 def pos(k,s):
  a=bones(k)[:,b.index(s),:2];return a[:,0]+1j*a[:,1]
 for k in ['Idle','Move']:
  qa[k+'Seam']=float(max(abs(pos(k,s)[0]-pos(k,s)[-1]) for s in b if not s.startswith(('fx','spark','aura','ray','wind','spirit'))))
 qa['join']=float(max(np.max(abs(bones(f'S{i}_Gong')[-1]-bones(f'S{i}_Tung')[0])) for i in range(1,5)))
 if 'foot1' in b:
  thigh='thigh' if 'thigh0' in b else 'leg'
  for i in '01':
   v=abs(pos('Die',thigh+i)-pos('Die','shin'+i));qa['leg'+i]=[round(float(t),2) for t in [v[0],min(v),max(v),v.argmin()]]
  for k in ['Attack_1','Attack_2','Move','S1_Tung','S2_Tung','S3_Tung','S4_Tung']:
   p=pos(k,'foot1');qa[k]=[round(float(x),3) for x in [np.ptp(p.real),np.ptp(p.imag),max(abs(np.diff(p.imag)))]]
 if n=='66':
  qa['linkDrift']=max(float(np.ptp(abs(pos(k,'link%d_%d'%(j,h))-pos(k,'link%d_%d'%(j,h+1))))) for j in range(2) for h in range(9) for k in w)
 (d/'motion.json').write_text(json.dumps(qa,indent=2))
 print(n,qa.get('leg0'),qa.get('leg1'),qa.get('Attack_1'),qa.get('Move'),round(qa['MoveSeam'],3),round(qa['join'],3),flush=True)
if __name__=='__main__':
 for n in cameras:
  if (out/n/'world.json').exists():check(n)
