"""Move-only patch. Preserve V3 setup pose, original atlas and all other actions."""
from standard import *
from copy import deepcopy
from math import sin,cos,pi,radians,atan2,degrees
base=ROOT.parent/'workspace/autorig/guardians-v3'
D=base.with_name('guardians-v3.2')
def build_move(n):
 src=base/str(n);out=D/str(n);out.mkdir(parents=True,exist_ok=True)
 for f in ('rig.png','rig.atlas.txt'):shutil.copy2(src/f,out/f)
 rig=read(src/'rig.json');skin=rig['skins'][0]['attachments'];move=rig['animations']['Move'];tracks=move['bones']
 # Use the side-facing boot on both legs, with a matching ankle pivot.
 # Sample the trouser panel along its contour, excluding the hanging robe.
 # Extend the hidden side to the hip socket and overlap the upper boot.
 for j in range(2):
  name='leg'+str(j)+'_stride';k='leg'+str(j)
  m=deepcopy(skin['leg1']['leg1']);m['path']='leg1'
  width=m['vertices'][2]-m['vertices'][0];m.update(vertices=[],uvs=[],triangles=[],hull=0)
  rows=[(11,4,6,25,15),(0,14,7,26,18),(-17,27,8,29,19),(-33,43,10,32,18),(-45,56,11,32,16),(-53,61,11,30,14),(-60,63,11,29,10)]
  for row,(y,v,l,r,radius) in enumerate(rows):
   if n==58:l=max(l,15)
   if n==59:l=max(l,8)
   m['vertices'] += [-radius,y,radius,y]
   m['uvs'] += [l/width,v/80,r/width,v/80]
   a=2*row
   if row:m['triangles'] += [a-2,a-1,a+1,a+1,a,a-2]
  if j:m['color']='d1cdddff'
  skin[k][name]=m;move['slots'][k]={'attachment':[dict(time=0,name=name)]}
  for part in ('shin','foot'):
   k=part+str(j);name=k+'_stride';m=deepcopy(skin[part+'1'][part+'1']);m['path']=part+'1'
   if part=='shin':
    right=m['vertices'][2];left=m['vertices'][0];limit=14
    m['uvs'][2]=m['uvs'][4]=(limit-left)/(right-left);m['vertices'][2]=m['vertices'][4]=limit
   if j:m['color']='d1cdddff'
   skin[k][name]=m;move['slots'][k]={'attachment':[dict(time=0,name=name)]}
 # Heel and toe contacts sampled from the boot silhouette.
 lines=(src/'rig.atlas.txt').read_text().splitlines();x,y,w,h=map(int,lines[lines.index('foot1')+1][7:].split(','))
 yy,xx=np.where(cv2.imread(str(src/'rig.png'),-1)[y:y+h,x:x+w,3]>85)
 l,top=skin['foot1']['foot1']['vertices'][:2];pts=np.array([xx+l,top-yy])
 def R(a):
  a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
 i=n-58;stride=[43,49,46][i]
 for j in range(2):
  leg,shin,foot=[k+str(j) for k in ('leg','shin','foot')]
  tracks[leg]={'rotate':[],'translate':[]};tracks[shin]={'rotate':[]};tracks[foot]={'rotate':[]}
  offset=next(b['x'] for b in rig['bones'] if b['name']==leg)
  for f in range(49):
   t=f/48;u=(t+.5*j)%1;v=max(0,2*u-1);sec=round(f*.02,5)
   bob=-6-[3.3,4.4,3.6][i]*cos(4*pi*t-.55)
   x=stride*(1-4*u+4*(3*v*v-2*v**3))
   heel=max(0,cos(min(u,1-u)*pi/.22))**2 if min(u,1-u)<.11 else 0
   toe=sin(pi*min(1,max(0,(u-.41)/.34)))**2
   roll=6*heel-18*toe
   lift=[18,22,20][i]*sin(pi*v)**2*(1+.18*sin(2*pi*v))
   h=lift-28-(R(roll)@pts)[1].min()
   bend=sin(pi*v)**2*(1+.38*sin(2*pi*v))
   a=degrees(atan2(x,81))+6+18*bend+4*toe;b=-12-40*bend-11*toe
   # Keep hips on their own side. A trailing shin must descend below the
   # cloth rather than folding diagonally under the centre of the belt.
   side=(-1 if j==0 else 1)
   x+=side*6
   trail=max(0,-x/stride)
   a+=14*trail+2*side
   b+=5*trail-7*max(0,x/stride)
   tip=R(a)@[0,-54]+R(a+b)@[0,-29]
   for k,val in [(leg,a),(shin,b),(foot,roll-a-b)]:tracks[k]['rotate'].append(dict(time=sec,value=round(val,5)))
   tracks[leg]['translate'].append(dict(time=sec,x=round(x-offset-tip[0],5),y=round(-83-bob+h-tip[1],5)))
 for k in rig['animations']:
  if k!='Move':assert rig['animations'][k]==read(src/'rig.json')['animations'][k]
 rig['skeleton']['hash']=f'guardians-stride32-{n}'
 def write(): (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 all_actions=rig['animations'];rig['animations']={'Move':move};write()
 if (out/'Move').exists():shutil.rmtree(out/'Move')
 try:
  with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),{'Move':dict(duration=.96,loop=True,mode='bones')},ss=2,camera=.81)
 finally:rig['animations']=all_actions;write()
if __name__=='__main__':build_move(int(sys.argv[1]))
