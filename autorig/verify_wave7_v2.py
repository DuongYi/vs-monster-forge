from wave7_v2 import *
def verify(n):
 d=D/n;r=read(d/'rig.json');b=[i['name'] for i in r['bones']];s=[i['name'] for i in r['slots']]
 w=read(d/'world.json');assert len(w)==13
 for i in '01':
  chain=['arm'+i,'fore'+i,'wrist'+i,'hand'+i]
  for k,l in zip(chain,chain[1:]):assert r['bones'][b.index(l)]['parent']==k
  assert s.index('lining')<s.index('foot'+i)<s.index('sideNear')<s.index('tab')
  assert {e['name'] for e in r['animations']['Move']['slots']['foot'+i]['attachment']}=={'push','land','flat'}
 for k,v in w.items():
  p=np.array([a[1] for a in v['frames']])
  if k in ['Idle','Move']:assert np.allclose(p[0],p[-1],atol=.001)
  if k!='Die':
   if 'grip' in b:assert np.max(abs(np.linalg.norm(p[:,b.index('grip'),:2]-p[:,b.index('hand1'),:2],axis=1)-(25 if n=='Ung' else abs(22+4j))))<.01
   for i in '01':
    for a,c,L in [('thigh','shin',66),('shin','foot',66),('arm','fore',49),('fore','wrist',41)]:
     err=np.max(abs(np.linalg.norm(p[:,b.index(a+i),:2]-p[:,b.index(c+i),:2],axis=1)-L))
     assert err<.1,(n,k,i,a,err)
 print(n,len(b),'bones verified')
if __name__=='__main__':
 for n in names:verify(n)

def pose_test(n):
 d=D/n;r=read(d/'rig.json');w=read(d/'world.json')
 b=[x['name'] for x in r['bones']];s=[x['name'] for x in r['slots']]
 if n!='Ung':assert s.index('chest')<s.index('collar')<s.index('head')
 for i in '01':
  assert 'wrist'+i in b
  assert ('nearRef' if i=='0' else 'farRef') in r['skins'][0]['attachments']['hand'+i]
 for k,c in w.items():
  for j,(_,frame) in enumerate(c['frames']):
   pos=lambda x:complex(*frame[b.index(x)][:2])
   if k=='Die':continue
   for i in '01':assert abs(pos('wrist'+i)-pos('hand'+i))<.001
   if n=='Ho' and k not in ('Idle','Move'):
    a=frame[b.index('grip')][3]
    assert pos('grip').imag-max(193*cos(a),-172*cos(a)+36*abs(sin(a)))>-.5,(k,j)
   if n=='Ung' and ('_Gong' in k and j==28 or '_Tung' in k and j==0):
    for key in ['cord-1','cord1']:
     mag=r['animations'][k]['bones'][key]['scale'][j]['y']
     end=pos(key)-1j*mag*rot(degrees(frame[b.index(key)][3]))
     assert abs(end-pos('wrist0')-36)<.01
 print('pose test OK',n)
if __name__=='__main__':
 for n in names:pose_test(n)
