from standard import *
from zipfile import ZipFile
D=ROOT.parent/'workspace/autorig/coha-v41'
d=D/'56';r=read(d/'rig.json');w=read(d/'world.json');b=[i['name'] for i in r['bones']]
for k,v in read(D.parent/'coha-v4/56/rig.json')['animations']['Idle']['bones'].items():assert r['animations']['Idle']['bones'][k]==v
layers=[s['name'] for s in r['slots']]
order='backPanel lining rear thighFar calfFar bootFar thighNear calfNear bootNear inside ivory right left'.split()
assert sorted(order,key=layers.index)==order
for anim in r['animations'].values():
 for part in ['backPanel','calfNear','calfFar']:assert anim['slots'][part]['alpha'][0]['value']==1
assert len(w)==13
for k,clip in w.items():
 p=np.array([v for _,v in clip['frames']])
 hand=p[:,b.index('open')];pot=p[:,b.index('censer')]
 diff=pot[:,:2]-hand[:,:2]
 z=(diff[:,0]+1j*diff[:,1])*np.exp(-1j*hand[:,3])
 if k=='Die':z=z[:33]
 assert np.max(abs(z-17-8j))<.01
for k in ['bootNear','bootFar']:
 assert set(i['name'] for i in r['animations']['Move']['slots'][k]['attachment'])=={'push','flat','swing'}
for i in range(1,5):
 a=w[f'S{i}_Gong']['frames'][-1];z=w[f'S{i}_Tung']['frames'][0]
 assert np.allclose(a[1],z[1],atol=.01)
for k in ['Idle','Move']:
 a=w[k]['frames'][0];z=w[k]['frames'][-1]
 assert all(np.allclose(x[0],y[0],atol=.02) for x,y in zip(a[0],z[0]))
subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','1','-framerate','50','-i',str(d/'Move/%03d.webp'),'-vf','crop=168:120:155:245,scale=504:360:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer',str(D/'Boots.gif')],check=True)
a=Image.open(D/'Boots.gif');print(a.n_frames)
assert a.n_frames==120
with ZipFile(D/'CoHa-V4.1.zip','a') as z:
 if 'Boots.gif' not in z.namelist():z.write(D/'Boots.gif','Boots.gif')
 assert z.testzip()==None
 assert len([k for k in z.namelist() if k.endswith('.gif')])==19
print('pass')
