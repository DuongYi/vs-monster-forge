"""Spine bone-only build from static layered skins. Never load pose frames."""
from pathlib import Path
import json,sys,tempfile,math,subprocess
from math import sin,cos,pi,tau
from PIL import Image
import cv2,numpy as np
from engine import ROOT,read,rot,build,smooth
from standard import check,retime,render
from actions07 import pose07

def layers(n):
 path=ROOT/'assets05'
 imgs={f.stem:np.array(Image.open(f).convert('RGBA')) for f in (path/n).glob('*.png') if not (n=='27' and f.stem.startswith('leg'))}
 sheet=Image.open(path/'limbs.png').convert('RGBA')
 i=['27','28','32'].index(n)
 cell=sheet.crop((sheet.width*i//3,0,sheet.width*(i+1)//3,sheet.height))
 cell=cell.crop(cell.getchannel('A').point(lambda a:255 if a>32 else 0).getbbox())
 boxes={'27':[(176,362,86,132),(273,364,94,130)],'28':[(244,336,92,158),(328,335,93,156)],'32':[(64,219,130,225),(320,218,118,222)]}
 for j,(x,y,w,h) in enumerate(boxes[n]):
  name={'27':'leg1','28':'leg3','32':'arm3'}[n] if not j else {'27':'leg2','28':'leg4','32':'arm4'}[n]
  layer=np.zeros_like(imgs['body']);sprite=cell.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if j and n=='32' else cell
  layer[y:y+h,x:x+w]=np.array(sprite.resize((w,h),Image.Resampling.LANCZOS))
  if j:layer[:,:,:3]=(layer[:,:,:3]*.84).astype('uint8')
  imgs[name]=layer
 return imgs

def local(o,k,parent):
 x,r=o[k];y,s=o[parent[k]];a,b=rot(-s)@(x-y)
 return np.array([a,-b,-math.degrees(r-s)])

from effects09 import layout,animate
def make(n,out):
 p=read(ROOT/f'profiles/{n}-v04.json');p['version']='1.0';p['stable06']=True
 # Only the runtime state contract survives conversion.
 origin=np.array([{'27':272.4,'28':262.65,'32':259.05}[n],494.])
 a={k:dict(clip=k,duration=d,loop=k in ('Idle','Move','S1_Gong','S2_Gong'),mode='rig')
    for k,d in zip('Idle Move Attack_1 Attack_2 S1_Gong S1_Tung S2_Gong S2_Tung Die'.split(),
                   [1.66,1.7776,.575,.6,.5,.45,.5,.45,1.2333])}
 out.mkdir(parents=True,exist_ok=False)
 if n=='28':
  p['legs'][2:]=[[[292,363],[282,425],[294,471]],[[357,359],[365,425],[382,471]]]
 if n=='32':p['arms']=[[[146,248],[122,322],[132,396]],[[355,246],[386,318],[372,389]]]
 build(p,None,out,layers(n));rig=read(out/'rig.json');an=rig['animations'];an['Move']=an.pop('Walk')
 r={'root':np.array([250,494])};par={}
 for b in rig['bones'][1:]:
  k=b['name'];par[k]=b['parent'];r[k]=r[par[k]]+np.array([b['x'],-b['y']])
  if par[k]=='root':b['x']+=250-origin[0];b['y']+=origin[1]-494
 setup={k:(v,0.) for k,v in r.items()}
 layout(out,rig,n)
 for k,v in a.items():
  duration=v['duration'];base=k in ('Idle','Move')
  if base:
   tracks=an[k]['bones'];retime(tracks,duration/max(x['rotate'][-1]['time'] for x in tracks.values()))
  else:
   tracks={b:{'rotate':[],'translate':[]} for b in par}
   an[k]=dict(bones=tracks)

  count=round(60*duration)
  for i in range(count+1):
   t=i/count;time=round(t*duration,7)
   o=setup if base else pose07(p,k,t,r,par)
   if n=='32' and k=='Die':
    from fall08 import collapse
    o=collapse(o,r,t)
   if not base:
    for b in par:
     x,y,z=local(o,b,par)-local(setup,b,par)
     tracks[b]['rotate'].append(dict(time=time,value=round(z,5)))
     tracks[b]['translate'].append(dict(time=time,x=round(x,5),y=round(y,5)))
   animate(n,k,t,o,origin,an[k],time)
 check(set(an)==set(a),'missing animation')
 if n=='28':
  from jaw08 import attach
  attach(out,rig,a)
 # Keep only endpoints of constant segments. No approximation of curved motion.
 for clip in an.values():
  for tracks in clip['bones'].values():
   for channel,keys in tracks.items():
    val=lambda frame:{k:v for k,v in frame.items() if k!='time'}
    tracks[channel]=[f for i,f in enumerate(keys) if i==0 or i==len(keys)-1 or not val(keys[i-1])==val(f)==val(keys[i+1])]
 for obsolete in ['death','cuts','repairs','detection']:p.pop(obsolete,None)
 (out/'profile.json').write_text(json.dumps(p,ensure_ascii=False))
 (out/'actions.json').write_text(json.dumps(dict(name=p['name'],actions=a,version='1.0'),ensure_ascii=False))
 import hashlib
 rig['skeleton']['hash']=hashlib.sha256(json.dumps(rig,allow_nan=False).encode()).hexdigest()[:24]
 (out/'rig.json').write_text(json.dumps(rig,allow_nan=False))
 return a

if __name__=='__main__':
 out=Path(sys.argv[2]);a=make(sys.argv[1],out)
 from ground07 import ground
 with tempfile.TemporaryDirectory() as folder:
  ground(out,Path(folder))
  render(out,Path(folder),a,ss=2,camera=.88)
