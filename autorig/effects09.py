from math import sin,cos,tau,pi
import numpy as np
from PIL import Image
from engine import smooth,rot
from fxart09 import sprite
styles={'27':['claw','scythe','spires','snow','snow','seal'],
        '28':['fang','rake','howl','dash','moon','seal'],
        '32':['burst','upper','beam','quake','coil','gear']}
def layout(out,rig,n):
 names=styles[n]+['shard','ring','burst']
 tex=np.array(Image.open(out/'rig.png'))
 with (out/'rig.atlas.txt').open('a') as f:
  for j,kind in enumerate(dict.fromkeys(names)):
   x=260+152*(j%4);y=388+152*(j//4)
   assert not tex[y:y+144,x:x+144,3].any()
   tex[y:y+144,x:x+144]=sprite(kind,n)
   f.write(f'fx_{kind}\nbounds:{x},{y},144,144\n')
 Image.fromarray(tex).save(out/'rig.png')
 for name,kind in [('hit'+str(i),v) for i,v in enumerate(names[:4])]+[('charge1',names[4]),('charge2',names[5]),('wave','ring'),('flash','burst')]+[('spark'+str(i),'shard') for i in range(6)]:
  name='fx_'+name;idx=len(rig['bones']);rig['bones'].append(dict(name=name,parent='root'))
  rig['slots'].append(dict(name=name,bone='root',attachment=name,color='ffffff00'))
  vs=[]
  for x,y in [(-72,72),(-72,-72),(72,-72),(72,72)]:vs.extend([1,idx,x,y,1])
  rig['skins'][0]['attachments'][name]={name:dict(type='mesh',path='fx_'+kind,vertices=vs,uvs=[0,0,0,1,1,1,1,0],triangles=[0,1,2,0,2,3],hull=4,width=144,height=144)}

def animate(n,k,t,o,origin,clip,time):
 if k in ('Idle','Move','Die'):return
 i={'Attack_1':0,'Attack_2':1}.get(k,2 if k.startswith('S1') else 3)
 gong=k.endswith('Gong')
 peak=[.52,.62,.43,.46][i] if not(n=='32' and i==3) else .52
 def put(tag,pos,w,h,angle,opacity):
  name='fx_'+tag;tr=clip['bones'].setdefault(name,dict(translate=[],rotate=[],scale=[]))
  a=clip.setdefault('slots',{}).setdefault(name,{'alpha':[]})['alpha']
  if t==0 and opacity==0:pos=origin;w=h=144;angle=0
  x,y=np.array(pos)-origin
  tr['translate'].append(dict(time=time,x=round(x,4),y=round(-y,4)))
  tr['rotate'].append(dict(time=time,value=round(angle,4)))
  tr['scale'].append(dict(time=time,x=max(.001,w/144),y=max(.001,h/144)))
  a.append(dict(time=time,value=round(min(1,max(0,opacity)),5)))
 def ramp(l,h):return smooth((t-l)/(h-l))
 def window(l,p,q,h):return ramp(l,p)*(1-ramp(q,h))
 def joint(b,x=0,y=0):
  v,a=o[b];return v+rot(a)@[x,y]
 wolf=n=='28';ice=n=='27'
 mouth=joint('head',65,41)
 hand=joint('leg4_2') if wolf else joint('arm4_2')
 if i>=2:
  phase=t if gong else 1+t
  p=([joint('arm4_2'),[260,461]] if ice else [mouth,[240,453]] if wolf else [joint('chest',0,5),hand])[i-2]
  w=(91 if i==2 else 290) if wolf else (120 if i==2 else 294) if ice else (91 if i==2 else 122)
  h=w*(.21 if i==3 and (ice or wolf) else 1)
  size=1+.095*sin(tau*phase)
  put('charge'+str(i-1),p,w*size,h*size,0 if h!=w else 360*phase,.78 if gong else .78*(1-ramp(.03,.37)))
  if gong:return
 u=ramp(peak-.12,.94);a=window(peak-.18,peak,peak+.10,.96)
 v=ramp(peak-.16,peak+.05)
 if ice:
  if i==0:pos=[438,228+158*v];w,h,ang=204,153,-53-29*v
  elif i==1:pos=[331+98*v,347-15*v];w,h,ang=300,165,9+14*v
  elif i==2:
   h=205*ramp(.34,.57);w=376;pos=[330,483-h*.37];ang=0;a=window(.34,.49,.72,.99)
  else:pos=[442,210-88*u];w=h=105+139*u;ang=-85*u
 elif wolf:
  if i==0:pos=mouth+[39,0];w,h,ang=87,115-72*v,-10;a=window(.31,.43,.56,.72)
  elif i==1:pos=hand+[10,-18];w,h,ang=174,136,52
  elif i==2:pos=mouth+[31+62*u,-18-40*u];w,h,ang=125+66*u,134+96*u,24
  else:pos=[112+55*u,326];w,h,ang=258,155,13
 else:
  if i==0:pos=hand+[11,0];w=h=98+23*u;ang=28*u
  elif i==1:pos=[451,331-113*v];w,h,ang=181,231,18+41*v
  elif i==2:pos=[397,288];w,h,ang=258*v,126-49*u,1
  else:pos=[423,461];w,h,ang=283,108,0
 put('hit'+str(i),pos,w,h,ang,a)
 hitpos={'27':[[442,389],[408,267],[329,466],[442,138]],'28':[[486,302],[453,372],[411,181],[446,418]],'32':[[520,307],[475,211],[481,283],[425,458]]}[n][i]
 if wolf and i==0:hitpos=mouth+[41,0]
 center=np.array(hitpos)
 ground=(ice and i==2) or (n=='32' and i==3) or (wolf and i==3)
 start=peak if not(wolf and i==3) else .68
 q=ramp(start-.04,1)
 env=window(start-.045,start+.035,start+.09,.997)
 put('flash',center,104-44*q,104-44*q,42*q,env*.86)
 rad=35+(304 if ground else 128)*q
 put('wave',center,rad,rad*(.22 if ground else 1),0,env*(.86 if ground else .48))
 for j in range(6):
  angle=(pi*(1.12+.76*j/5) if ground else tau*j/6+.26)
  distance=(33+q*(64+16*(j%3)))
  loc=center+[cos(angle)*distance,sin(angle)*distance+q*q*19]
  put('spark'+str(j),loc,9+4*(j%2),29+12*(j%3),90-angle*360/tau,env)
