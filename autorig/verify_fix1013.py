from fix1013 import *
import numpy as np
stage=client.parent.parent/'.rig-unity10/Assets'
def check(n):
 d=dest/n;old=out/n;src=source(n);target=stage/src.relative_to(client)
 r=json.loads((d/'rig.json').read_text());orig=json.loads((old/'rig.json').read_text())
 assert (old/'rig.json').read_bytes()==(src/'rig_json.txt').read_bytes()
 assert all(r['animations'][k]==orig['animations'][k] for k in ['Move','Idle'])
 assert all((src/x.name).read_bytes()==x.read_bytes()==(target/x.name).read_bytes() for x in old.glob('*.png'))
 b=[v['name'] for v in r['bones']];w=json.loads((d/'world.json').read_text())
 qa={}
 def report(k,v):qa[k]=max(qa.get(k,0),float(v))
 for k,c in w.items():
  if k in ('Idle','Move'):continue
  B=np.array([v for _,v in c['frames']]);assert np.isfinite(B).all()
  def z(k):return B[:,b.index(k),0]+1j*B[:,b.index(k),1]
  def R(k):return np.exp(1j*B[:,b.index(k),3])
  if k.endswith('Gong'):assert np.allclose(B[-1],w[k[:3]+'Tung']['frames'][0][1],atol=.001)
  for j in '01':
   for x,y in [('thigh','shin'),('shin','foot')]:
    report('legLengthDrift',np.ptp(abs(z(x+j)-z(y+j))))
  if k!='Die':report('rearFootDrift',np.ptp(z('foot0').real))
  if k.startswith('Attack'):report('leadLift',np.ptp(z('foot1').imag))
  if n=='66':
   for j in '01':
    report('chainGrip',max(abs(z('link'+j+'_0')-z('wrist'+j))))
    for h in range(10):
     key='link'+j+'_'+str(h);nxt='link'+j+'_'+str(h+1) if h<9 else 'hook'+j
     report('linkError',max(abs(z(nxt)-z(key)-19.2*R(key))))
     if k=='Die':report('dieLinkAngleStep',np.degrees(abs(np.diff(np.unwrap(B[:,b.index(key),3])))).max())
  if n in ['65','68_TL','68','70_3']:
   key='staff' if n=='65' else 'weapon'
   for j,offset in enumerate({'65':[0],'68_TL':[0],'68':[0,79+31j],'70_3':[0,106+87j]}[n]):
    err=abs(z(key)+offset*R(key)-z('hand'+str(j)))
    stop={'65':14,'68_TL':25,'68':30,'70_3':32}[n]
    report('heldGrip',max(err[:stop+1] if k=='Die' else err))
 print(n,{k:round(v,4) for k,v in qa.items()},flush=True)
 return qa
if __name__=='__main__':
 qa={n:check(n) for n in families}
 (dest/'geometry.json').write_text(json.dumps(qa,indent=2))
 assert all(v<.01 for a in qa.values() for k,v in a.items() if k not in ['leadLift','dieLinkAngleStep'])
 if '--stage' in sys.argv:
  for n in families:shutil.copyfile(dest/n/'rig.json',stage/source(n).relative_to(client)/'rig_json.txt')
