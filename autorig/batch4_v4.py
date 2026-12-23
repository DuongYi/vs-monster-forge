"""Layer flexible sleeve hems and articulated dragon limbs on approved V3 motion."""
from standard import *;from copy import deepcopy
from math import sin,pi
D=ROOT.parent/'workspace/autorig'
def make(n):
 src=D/'batch4-v3'/str(n);out=D/'batch4-v4'/str(n);out.mkdir(parents=True,exist_ok=True)
 r=read(src/'rig.json');bones=r['bones'];slots=r['slots'];skin=r['skins'][0]['attachments']
 page=cv2.imread(str(src/'rig.png'),-1);atlas=(src/'rig.atlas.txt').read_text()
 sheet=cv2.imread(str(ROOT/'batch4_v4_parts.png'),-1)
 def part(row,col):
  h,w=sheet.shape[:2]
  a=sheet[int(h*[0,.333,.677][row]):int(h*[.333,.677,1][row]),col*w//3:(col+1)*w//3]
  _,lab,stats,_=cv2.connectedComponentsWithStats(np.uint8(a[:,:,3]>64))
  keep=cv2.dilate(np.uint8(lab==1+stats[1:,4].argmax()),np.ones((6,6),np.uint8))
  a=a.copy();a[keep==0]=0;x,y,b,c=cv2.boundingRect(keep)
  return a[y:y+c,x:x+b]
 x=6
 def bone(k,parent,u=0,v=0):bones.append(dict(name=k,parent=parent,x=u,y=v))
 def draw(k,img,rect,before=None,tip=None,color='ffffffff'):
  nonlocal x,atlas
  l,t,w,h=rect;name='v4_'+k
  page[1100:1100+h,x:x+w]=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
  atlas+=f'{name}\nbounds:{x},1100,{w},{h}\n';x+=w+6
  if before:
   slots.insert(next(j for j,s in enumerate(slots) if s['name']==before),dict(name=k,bone=k,attachment=k,color=color))
  mesh=dict(type='mesh',path=name,width=w,height=h)
  if not tip:
   mesh.update(vertices=[l,t,l+w,t,l+w,t-h,l,t-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],hull=4)
  else:
   indices=[next(j for j,b in enumerate(bones) if b['name']==key) for key in (k,tip)]
   dx,dy=bones[indices[1]]['x'],bones[indices[1]]['y']
   vs=[];uv=[];tris=[]
   for i in range(11):
    v=i/10
    for u in (0,1):
     a,b=l+w*u,t-h*v;z=np.clip((v-.28)/.57,0,1);z=float(z*z*(3-2*z))
     vs.extend([2,indices[0],a,b,1-z,indices[1],a-dx,b-dy,z]);uv.extend([u,v])
    if i:
     q=2*i;tris.extend([q-2,q-1,q,q,q-1,q+1])
   mesh.update(vertices=vs,uvs=uv,triangles=tris,hull=0)
  skin[k]={k:mesh}
 def series(k):
  return np.interp(ts,[a['time'] for a in k],[a['value'] for a in k])
 def rotation(k):
  return series(tracks[k]['rotate']) if 'rotate' in tracks.get(k,{}) else np.zeros_like(ts)
 def setrot(k,vals):
  frames=[dict(time=round(float(t),4),value=round(float(v),4)) for t,v in zip(ts,vals)]
  tracks.setdefault(k,{})['rotate']=[v for j,v in enumerate(frames) if j in (0,len(frames)-1) or not frames[j-1]['value']==v['value']==frames[j+1]['value']]
 if n==51:
  legs=['hind','hindFar','fore','foreFar']
  for m,k in enumerate(legs):
   fore=m>=2;far=m%2
   f=(1.12 if fore else .95)*(.89 if far else 1)
   joint=next(b for b in bones if b['name']==k)
   joint['x']+=(-12 if not far else 2) if fore else 12
   joint['y']-=10 if fore else 16
   tint='aa7973ff' if far else 'ffffffff'
   lower=k+'Shank';paw=k+'Paw';toe=k+'Talon'
   bone(lower,k,-8*f,-40*f);bone(paw,lower,1*f,-37*f);bone(toe,paw,20*f,-9*f)
   def size(*a):return tuple(round(v*f) for v in a)
   draw(k,part(0,0),size(-24,19,44,70))
   marker='gillFar' if far else 'jaw'
   draw(lower,part(0,1),size(-13,11,26,58),marker,color=tint)
   draw(paw,part(0,2),size(-10,13,61,44),marker,toe,tint)
 elif n!=45:
  i=[30,31,42].index(n)
  # The original open-side sleeve and fist were drawn for the weapon hand.
  skin['wristL']['wristL']['uvs']=[1,0,0,0,0,1,1,1]
  for side in 'LR':
   tail='silk'+side;tip='hem'+side;cuff='sleeve'+side
   bone(tail,'elbow'+side,0,-6);bone(tip,tail,-11,-31);bone(cuff,'elbow'+side,0,-1)
   draw(tail,part(1,i),(-39,7,[49,57,48][i],[68,84,61][i]),'arm'+side,tip)
   draw(cuff,part(2,i),(-20,16,40,42),'elbow'+side)
 for key,anim in r['animations'].items():
  tracks=anim['bones'];d=round(read(src/'qa.json')[key]['duration'],3)
  ts=np.arange(round(d*50)+1)/50;phase=ts*2*pi/d;loop=key in ('Idle','Move')
  def ease(u):
   u=np.clip(u,0,1);return u*u*(3-2*u)
  def delay(arr,frames):
   return np.r_[np.roll(arr[:-1],frames),arr[-1-frames]] if loop else arr[np.maximum(0,np.arange(len(arr))-frames)]
  if n==51:
   idx=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1 if key.startswith('S') else -1
   for m,k in enumerate(legs):
    fore=m>=2;far=m%2;lag=far*3
    wave=np.sin(phase-.6*m-1.4*far)*(9 if key=='Move' else 5) if loop else np.zeros_like(ts)
    prep=hit=0*ts
    if idx>=0:
     if 'Gong' in key:prep=ease(ts/d/.79)
     else:
      p=(ts-lag*.02)/d;t=[.46,.52,.39,.48,.43,.55][idx]
      prep=(ease(p/.23) if idx<2 else 1)-ease((p-(.23 if idx<2 else .02))/(t-(.23 if idx<2 else .02)))
      hit=ease((p-t+.17)/.17)-ease((p-t-.10)/.34)
    if fore:
     top=-49+far*34+wave-22*prep+[55,18,31,5,61,38][idx]*hit
     low=70-far*14-.63*delay(wave,2)+29*prep-46*hit
     wrist=-37+6*far+.55*delay(wave,4)+20*prep+32*hit
    else:
     top=-9+far*23+.75*wave+12*prep-21*hit
     low=-50+far*13+delay(wave,2)-10*prep+18*hit
     wrist=-19-10*far+delay(wave,3)+7*hit
    curl=10+delay(wave,4)*.6+14*prep-28*delay(hit,1)
    if key=='Die':
     anim['slots'][k+'Shank']=deepcopy(anim['slots'][k])
     anim['slots'][k+'Paw']=deepcopy(anim['slots'][k])
     anim['slots'].pop('plume',None)
     settle=ease((ts-.35)/.89);top=(1-settle)*top-settle*78;low*=1-settle;wrist*=1-settle
    setrot(k,top);setrot(k+'Shank',low);setrot(k+'Paw',wrist);setrot(k+'Talon',curl)
  elif n!=45:
   for side in 'LR':
    elbow='elbow'+side
    arm=rotation('body')+rotation('arm'+side);fore=arm+rotation(elbow)
    # Hang the silk in world space with two delayed folds, leaving the grip unchanged.
    if side=='L':
     lagHand=np.clip(delay(fore,2)-fore,-12,12)
     if key.endswith('Gong'):lagHand*=1-ease((ts-d+.08)/.08)
     setrot('wristL',-44+lagHand)
    lag=delay(fore,3)-fore;drag=delay(fore,5)-delay(fore,2)
    damp=1 if loop else ease(ts/.09)*(1-ease((ts-d+.14)/.14))
    theta=fore*.16+np.clip(lag*.52,-27,27)*damp
    if key=='Die':
     drop=ease((ts-.45)/.52)
     theta=theta*(1-drop)-55*drop
     anim['slots']['silk'+side]=dict(alpha=[dict(time=.44,value=1),dict(time=.94,value=0)])
    setrot('silk'+side,theta-fore)
    setrot('hem'+side,np.clip(drag*.57,-29,29)*damp+(.09*fore))
    setrot('sleeve'+side,-.37*rotation(elbow)+.12*lag*damp)
 if n!=45:r['skeleton']['hash']=f'story4-v4-{n}'
 (out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 cv2.imwrite(str(out/'rig.png'),page);(out/'rig.atlas.txt').write_text(atlas)
 qa=read(src/'qa.json')
 only=set(sys.argv[2:]) or None
 if not (out/'qa.json').exists():(out/'qa.json').write_text('{}')
 for k in only or qa:
  if (out/k).exists():shutil.rmtree(out/k)
 with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),qa,ss=2,camera=.65,only=only)
if __name__=='__main__':make(int(sys.argv[1]))
