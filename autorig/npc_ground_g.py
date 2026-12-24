from npc_gestures import *
def adjust(i):
 r=Rig.__new__(Rig);r.dir=dest/dirs[i];r.rig=json.loads((r.dir/'rig.json').read_text())
 allvals=dict(bottoms(r.dir))
 for key,duration in [('Day',.716667),('Nam',1.216667),('Nga',.366667)]:
  raw=np.array(allvals[key],float);n=len(raw)
  a=r.rig['animations'][key]
  raw[raw<0]=0
  if key=='Day':
   # Lock the brace in world space. Raise only the torso and loose cloth on contact.
   raw=np.maximum(raw,np.convolve(np.pad(raw,1,mode='edge'),[.26,.48,.26],mode='valid'))
   raw[0]=max(0,allvals['Nam'][-1]);raw[-1]=0
  if key=='Nam':raw[:]=max(0,allvals[key][0])
  old=a['bones']['hip']['translate']
  ts=np.linspace(0,duration,n)
  pos=np.array([np.interp(ts,[f['time'] for f in old],[f[k] for f in old]) for k in ['x','y']])
  a['bones']['hip']['translate']=[dict(time=round(float(t),6),x=round(float(pos[0,j]),4),y=round(float(pos[1,j]+raw[j]),4)) for j,t in enumerate(ts)]
 r.save()
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):adjust(i)
