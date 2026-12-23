"""Rebuild review rigs from --special output. Only new angles use atlas space below row 1024."""
from standard import *
from copy import deepcopy
from math import sin,pi
D=ROOT.parent/'workspace/autorig'
def cell(sheet,i):
 a=cv2.imread(str(ROOT/('batch3_'+sheet+'.png')),-1)
 h,w=a.shape[:2];row,col=divmod(i,2)
 a=a[row*h//2:(row+1)*h//2,col*w//2:(col+1)*w//2]
 x,y,w,h=cv2.boundingRect((a[:,:,3]>65).astype('uint8'))
 return a[y:y+h,x:x+w]
def make(n):
 i=[29,33,34,35].index(n)
 src=D/'batch3-special'/str(n);out=D/'batch3-hair'/str(n);out.mkdir(parents=True,exist_ok=True)
 r=read(src/'rig.json');skin=r['skins'][0]['attachments'];slots=r['slots']
 page=cv2.imread(str(src/'rig.png'),-1);atlas=(src/'rig.atlas.txt').read_text()
 x=6
 def add(k,name,img,rect):
  nonlocal x,atlas
  l,t,w,h=rect
  page[1030:1030+h,x:x+w]=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
  atlas+=f'{name}\nbounds:{x},1030,{w},{h}\n';x+=w+6
  a=deepcopy(skin['head']['head'])
  a.update(vertices=[l,t,l+w,t,l+w,t-h,l,t-h],width=w,height=h)
  skin.setdefault(k,{})[name]=a
 def slot(k,bone,before):
  slots.insert(next(j for j,s in enumerate(slots) if s['name']==before),dict(name=k,bone=bone,attachment=k,color='ffffff00'))
 m=skin['head']['head']
 l,t=m['vertices'][:2];w,h=m['width'],m['height']
 add('head','defeat',cell('faces',i),(l,t,w,h))
 death=r['animations']['Die']
 death['slots'].setdefault('head',{})['attachment']=[dict(time=[.16,.48,.22,.34][i],name='defeat')]
 def ease(t,a,b):
  z=np.clip((t-a)/(b-a),0,1);return float(z*z*(3-2*z))
 def track(anim,k,ch,fn):
  times=[round(v*.02,3) for v in range(round(d*50)+1)]
  keys=[dict(time=t,**{key:round(float(val),5) for key,val in fn(t).items()}) for t in times]
  dest=anim['slots'] if ch=='alpha' else anim['bones']
  dest.setdefault(k,{})[ch]=[z for j,z in enumerate(keys) if j in [0,len(keys)-1] or any(keys[j-1][a]!=b or keys[j+1][a]!=b for a,b in z.items() if a!='time')]
 def fade(anim,k,fn):track(anim,k,'alpha',lambda t:dict(value=fn(t)))
 d=2
 # Keep the hair socket in head coordinates. Floor correction must not pull it loose.
 if n!=35:
  attach=death['slots']['head']['attachment'][0]['time']
  dx,dy=[(4,-15),(12,-21),(-14,-14)][i]
  track(death,'hair','translate',lambda t:dict(x=dx*ease(t,attach-.10,attach),y=dy*ease(t,attach-.10,attach)))
  track(death,'hair','rotate',lambda t:dict(value=(23*ease(t,.28,.85)+16*ease(t,1.20,1.65)) if n==34 else 0))
 if n in (29,33):
  start,end=[(1.11,1.54),(1.28,1.77)][i]
  add('drape','drape',cell('drape',i),(-189 if not i else -207,142 if not i else 118,252 if not i else 195,142 if not i else 118))
  r['bones'].append(dict(name='drape',parent='root'));slot('drape','drape','blade')
  fade(death,'cape',lambda t:1-ease(t,start,end-.16))
  fade(death,'drape',lambda t:ease(t,start+.03,end-.12))
  if n==29:fade(death,'vest',lambda t:1-ease(t,start,end-.13))
  if n==33:fade(death,'flag',lambda t:1-ease(t,start,end-.08))
  track(death,'drape','translate',lambda t:dict(x=34*(1-ease(t,start,end)),y=75*(1-ease(t,start,end))+3*sin(pi*ease(t,end,end+.14))))
  track(death,'drape','scale',lambda t:dict(x=.64+.36*ease(t,start,end),y=1.17-.17*ease(t,start,end)))
 if n==33:
  add('head','rearHead',cell('drape',2),(-78,150,139,153))
  add('rearCoat','rearCoat',cell('drape',3),(-93,106,184,202))
  slot('rearCoat','body','hand1')
  spin=r['animations']['S2_Tung'];d=.66
  def turn(t):return ease(t,.10,.12)-ease(t,.32,.34)
  def pivot(t):return ease(t,.02,.17)-ease(t,.18,.38)
  def sweep(t):return ease(t,.19,.39)-ease(t,.44,.66)
  spin['slots']['head']=dict(attachment=[dict(time=.12,name='rearHead'),dict(time=.34,name='head')])
  fade(spin,'rearCoat',turn)
  for k in ['hair','flag','arm0','hand0','coat','lining','body','cape','train','train1']:
   fade(spin,k,lambda t:1-turn(t))
  track(spin,'head','scale',lambda t:dict(x=1-.18*(sin(pi*ease(t,.06,.18))+sin(pi*ease(t,.27,.39))),y=1))
  track(spin,'body','rotate',lambda t:dict(value=21*(1-ease(t,0,.22))-24*sweep(t)))
  track(spin,'head','rotate',lambda t:dict(value=-16*(1-ease(t,0,.17))+14*sweep(t)))
  track(spin,'arm1','translate',lambda t:dict(x=-91*pivot(t),y=12*turn(t)))
  track(spin,'arm1','rotate',lambda t:dict(value=12-56*pivot(t)+83*sweep(t)-12*ease(t,.44,.66)))
  track(spin,'hand1','rotate',lambda t:dict(value=15*(1-ease(t,0,.38))+4*sweep(t)))
  track(spin,'hand1','scale',lambda t:dict(x=1-.13*pivot(t)+.12*sweep(t),y=1-.13*pivot(t)+.12*sweep(t)))
  track(spin,'blade','scale',lambda t:dict(x=1,y=1-.47*sin(pi*ease(t,.20,.34))))
  def weapon(t):
   world=72+21*pivot(t)-199*sweep(t)-72*ease(t,.44,.66)
   return world-(21*(1-ease(t,0,.22))-24*sweep(t))-(12-56*pivot(t)+83*sweep(t)-12*ease(t,.44,.66))-(15*(1-ease(t,0,.38))+4*sweep(t))
  track(spin,'blade','rotate',lambda t:dict(value=weapon(t)))
  track(spin,'tassel','rotate',lambda t:dict(value=-28*pivot(t)+58*sweep(t)))
  fade(spin,'fx_3',lambda t:.07*(1-ease(t,0,.12))+.87*(ease(t,.25,.35)-ease(t,.4,.55)))
  track(spin,'fx_3','rotate',lambda t:dict(value=64-139*ease(t,.24,.47)))
 r['skeleton']['hash']=f'story3-finish-{n}'
 cv2.imwrite(str(out/'rig.png'),page)
 (out/'rig.atlas.txt').write_text(atlas);(out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 (out/'qa.json').write_text('{}')
 actions={'Die'}|({'S2_Gong','S2_Tung'} if n==33 else set())
 for key in actions:
  if (out/key).exists():shutil.rmtree(out/key)
 with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),{k:dict(duration={'Die':2,'S2_Gong':.60,'S2_Tung':.66}.get(k),loop=False,mode='bones') for k in r['animations']},ss=2,camera=.65,only=actions)
if __name__=='__main__':make(int(sys.argv[1]))
