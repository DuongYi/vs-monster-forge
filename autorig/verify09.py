"""Validate exported Spine rigs and quantify temporal variation on a fixed canvas."""
from pathlib import Path
import sys,json,subprocess,tempfile
import numpy as np
from PIL import Image
root=Path(sys.argv[1])
def variation(folder):
 frames=np.stack([np.asarray(Image.open(f).convert('L'),dtype=np.float32) for f in sorted(folder.glob('*.webp'))])
 return round(float(np.mean(np.abs(np.roll(frames,1,0)-2*frames+np.roll(frames,-1,0)))),4)
for n in ('27','28','32'):
 folder=root/n
 rig=json.loads((folder/'rig.json').read_text())
 assert len(rig['animations'])==9 and all(set(v)<={'bones','slots'} for v in rig['animations'].values())
 assert len(rig['slots'])==(24 if n=='28' else 19) and not (folder/'casts.png').exists()
 assert (folder/'rig.atlas.txt').read_text().count('bounds:')==(16 if n=='28' else 13)
 with tempfile.TemporaryDirectory() as tmp:
  target=Path(tmp)/'samples'
  subprocess.run(['node','check04.mjs',folder/'rig',target],stdout=subprocess.DEVNULL,check=True)
  data=json.loads(target.read_text())
 names=[b['name'] for b in rig['bones']]
 qa={'id':n}
 for key,anim in rig['animations'].items():
  assert all(slot.startswith('fx_') and set(v)=={'alpha'} for slot,v in anim.get('slots',{}).items())
  fs=data[key]['frames']
  lights=[[m[3] for m in f[0] if m[5].startswith('fx_')] for f in fs]
  active=key not in ('Idle','Move','Die')
  if active:assert np.max(lights)>.6,(key,np.max(lights))
  else:assert np.max(lights)==0,key
  if key.endswith('Gong'):
   other=data[key[:2]+'_Tung']['frames'][0][0]
   assert np.allclose(lights[-1],[m[3] for m in other if m[5].startswith('fx_')],atol=.0001)
  elif active:
   assert max(lights[-1])<.001
  qa[key+'_lit_samples']=sum(max(row)>.01 for row in lights)

 if n=='28':
  assert rig['bones'][names.index('jaw')]['parent']=='head'
  for k in ('Attack_1','S1_Tung'):
   angles=np.array([f[1][names.index('jaw')][3]-f[1][names.index('head')][3] for f in data[k]['frames']])
   qa[k+'_opening']=float(-np.degrees(angles.min()))
   assert qa[k+'_opening']>35 and abs(angles[-1])<.001
 if n=='32':
  qa['fall_angle']=float(np.degrees(data['Die']['frames'][-1][1][names.index('chest')][3]))
  assert 85<abs(qa['fall_angle'])<95
  for k,v in data.items():
   pts=np.array([next(m for m in f[0] if m[-1]=='body')[0] for f in v['frames']]).reshape(len(v['frames']),-1,2)
   distance=np.linalg.norm(pts-pts[:,:1,:],axis=2)
   err=float(np.ptp(distance,axis=0).max())
   assert err<.01, (k,'warped armor',err)
   qa[k+'_rigid_error']=err
 if n in ('28','32'):
  bone=names.index('head' if n=='28' else 'chest')
  for k in ['Idle','Move','S1_Gong','S2_Gong']:
   angle=float(np.degrees(np.ptp([f[1][bone][3] for f in data[k]['frames']])))
   assert angle<1.25,(k,'excessive swing',angle)
   qa[k+'_swing_degrees']=angle
 for k in ['S1','S2']:
  a,b=data[k+'_Gong']['frames'][-1][0],data[k+'_Tung']['frames'][0][0]
  error=max(float(np.abs(np.subtract(x[0],y[0])).max()) for x,y in zip(a,b))
  assert error<.02
  qa[k+'_seam_px']=error
 f=data['Move']['frames'];drift=[]
 for i in range(4 if n=='28' else 2):
  ix=names.index('leg%d_2'%(i+1))
  ys=[b[ix][1] for j,(_,b) in enumerate(f) if (j/(len(f)-1)-([.09,.59,.46,.96][i] if n=='28' else .5*i))%1>.46]
  drift.append(float(np.ptp(ys)))
 qa['stance_y_px']=max(drift);assert max(drift)<.1
 for k in data:
  with Image.open(folder/(k+'.gif')) as im:
   assert im.n_frames>1
   for j in range(im.n_frames):im.seek(j);im.load()
 qa['idle_second_difference']=variation(folder/'Idle')
 if len(sys.argv)>2:qa['old_idle_second_difference']=variation(Path(sys.argv[2])/n/'Idle')
 (folder/'checks09.json').write_text(json.dumps(qa,indent=2))
 print(qa,flush=True)
