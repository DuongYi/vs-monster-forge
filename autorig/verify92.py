from wave9_v2 import *
def verify(n):
 d=D/n;rig=read(d/'rig.json');a=rig['animations'];b=[v['name'] for v in rig['bones']]
 assert len(a)==13
 for k,c in read(d/'world.json').items():
  B=np.array([v for _,v in c['frames']]);assert np.isfinite(B).all()
  pos=lambda key:B[:,b.index(key),0]+1j*B[:,b.index(key),1]
  if k in ('Move','Idle'):assert np.allclose(B[0],B[-1],atol=.001)
  if k=='Move':
   for i in range(2):
    x=pos('foot'+str(i));N=len(x)-1;t=(np.arange(int(.1*N)+1,int(.49*N))+i*N//2)%N
    assert np.ptp(x[t].imag)<.001 and np.ptp(np.diff(x[t].real))<.001
  for key,other in [('weapon','hand1'),('handle','hand0'),('fore1','arm1'),('fore0','arm0'),('hand0','fore0'),('hand1','fore1')]:
   if key=='handle' and k=='Die':continue
   if key in b:assert np.ptp(abs(pos(key)-pos(other)))<.003,(n,k,key)
  if n=='63':
   for ix in range(4):
    child='link'+str(ix+1) if ix<3 else 'flail'
    assert np.max(abs(abs(pos(child)-pos('link'+str(ix)))-14))<.005
   if k!='Die':assert np.ptp(abs(pos('link0')-pos('handle')))<.005
   im=Image.open(d/'rig.png')
   x,y,w,h=map(int,(d/'rig.atlas.txt').read_text().split('\nflail\nbounds:')[1].splitlines()[0].split(','))
   yy,xx=np.where(np.asarray(im.crop((x,y,x+w,y+h)))[:,:,3]>80)
   l,t=rig['skins'][0]['attachments']['flail']['flail']['vertices'][:2]
   pts=l+xx+1j*(t-yy)
   ground=np.min((pos('flail')[:,None]+pts*np.exp(1j*B[:,b.index('flail'),3,None])).imag)
   assert ground>=-.05,(k,ground)
 print(n,'13 clips verified')
if __name__=='__main__':
 for n in names:verify(n)
