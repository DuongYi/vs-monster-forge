"""Spine bone-only build from static layered skins. Never load pose frames."""
from pathlib import Path
import json,sys,tempfile,math,subprocess
from math import sin,cos,pi,tau
from PIL import Image
import cv2,numpy as np
from engine import ROOT,read,rot,build,smooth
from standard import check,retime,render
from actions06 import pose06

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

def effects(out,rig,n):
 # Single static effect texture. Radius, orbit and discharge are bone channels.
 im=np.array(Image.open(out/'rig.png'))
 y,x=np.mgrid[-80:80,-80:80]/80;d=np.hypot(x,y);angle=np.arctan2(y,x)
 col=np.array({'27':[53,181,255],'28':[73,242,168],'32':[13,228,224]}[n])
 light=np.exp(-d*d*6)*.82
 for j in range(3):
  a=angle*3+7*d+j*2.094
  light+=np.exp(-((d-.52-.19*np.sin(a))/.035)**2)*(.55+.4*np.cos(a))
 light+=np.exp(-((d-.78)/.022)**2)*.64+np.exp(-d*d*28)
 texture=np.zeros((160,160,4),np.uint8)
 texture[:,:,:3]=col+(255-col)*np.clip(light[:,:,None]-.45,0,1)
 texture[:,:,3]=255*np.clip(light,0,1)
 check(not im[860:1020,860:1020,3].any(),'No FX space')
 im[860:1020,860:1020]=texture;Image.fromarray(im).save(out/'rig.png')
 with (out/'rig.atlas.txt').open('a') as f:f.write('flux\nbounds:860,860,160,160\n')
 for name in ['pulse','wake']:
  index=len(rig['bones']);rig['bones'].append(dict(name=name,parent='root',scaleX=1,scaleY=1))
  rig['slots'].append(dict(name=name,bone='root',attachment=name))
  vs=[]
  for a,b in [(-80,80),(-80,-80),(80,-80),(80,80)]:vs.extend([1,index,a,b,1])
  rig['skins'][0]['attachments'][name]={name:dict(type='mesh',path='flux',vertices=vs,uvs=[0,0,0,1,1,1,1,0],triangles=[0,1,2,0,2,3],hull=4,width=160,height=160)}

def fxkeys(style,k,t,o):
 wolf=style=='wolf';ice=style=='ice'
 first=k.startswith('S1');second=k.startswith('S2')
 charge=k.endswith('Gong');strike=k=='Attack_2';cast=k=='Attack_1'
 start=np.array([424,270] if wolf else ([260,162] if ice else [280,248]))
 if first and wolf:start=np.array([318,166])
 if second:start=np.array([412,274] if wolf else [341,302])
 if cast or strike:start=np.array([399,257] if wolf else [413,300])
 if strike:start[1]+=90
 pulse=.0001;wake=.0001;ratio=1.;r=0;pos=start.astype(float)
 if charge:
  pulse=.55+.08*sin(tau*t);wake=.78+.08*cos(tau*t);r=360*t
 elif first or second:
  u=smooth(t/.38);v=sin(pi*t)**2
  target=np.array([315,457] if first else [472,271])
  if wolf and first:target=np.array([322,333])
  pos=pos*(1-u)+target*u
  pulse=.55*(1-smooth(t/.85))+.47*v
  wake=.86*(1-smooth(t/.98))+1.22*v
  ratio=1-(.79 if first else .86)*u
  r=360*t
 elif cast or strike:
  u=smooth((t-.22)/.65);v=sin(pi*smooth((t-.09)/.83))**2
  pos+=np.array([92*u,(-25 if not strike else 29)*u])
  pulse=v*.65;wake=v*1.16;ratio=.22 if strike else .46;r=270*t
 return [(pos,max(.0001,pulse),max(.0001,pulse),r),(pos,max(.0001,wake),max(.0001,wake*ratio),-r if charge else 0)]

def make(n,out):
 p=read(ROOT/f'profiles/{n}-v04.json');p['version']='0.6';p['stable06']=True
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
 effects(out,rig,n)
 for k,v in a.items():
  duration=v['duration'];base=k in ('Idle','Move')
  if base:
   tracks=an[k]['bones'];retime(tracks,duration/max(x['rotate'][-1]['time'] for x in tracks.values()))
  else:
   tracks={b:{'rotate':[],'translate':[]} for b in par}
   an[k]=dict(bones=tracks)
  for fx in ['pulse','wake']:tracks[fx]={'translate':[],'scale':[],'rotate':[]}
  count=round(60*duration)
  for i in range(count+1):
   t=i/count;time=round(t*duration,7)
   o=setup if base else pose06(p,k,t,r,par)
   if not base:
    for b in par:
     x,y,z=local(o,b,par)-local(setup,b,par)
     tracks[b]['rotate'].append(dict(time=time,value=round(z,5)))
     tracks[b]['translate'].append(dict(time=time,x=round(x,5),y=round(y,5)))
   for name,(pos,sx,sy,angle) in zip(['pulse','wake'],fxkeys(p['style'],k,t,o)):
    x,y=pos-origin
    tracks[name]['translate'].append(dict(time=time,x=x,y=-y))
    tracks[name]['scale'].append(dict(time=time,x=sx,y=sy))
    tracks[name]['rotate'].append(dict(time=time,value=angle))
 # No slot keys, deform tracks, image changes or hidden pose pages.
 check(set(an)==set(a) and all(set(v)=={'bones'} for v in an.values()),'not skeletal')
 check(len(rig['slots'])==7 and len(rig['skins'][0]['attachments'])==7,'unexpected layers')
 # Keep only endpoints of constant segments. No approximation of curved motion.
 for clip in an.values():
  for tracks in clip['bones'].values():
   for channel,keys in tracks.items():
    val=lambda frame:{k:v for k,v in frame.items() if k!='time'}
    tracks[channel]=[f for i,f in enumerate(keys) if i==0 or i==len(keys)-1 or not val(keys[i-1])==val(f)==val(keys[i+1])]
 for obsolete in ['death','cuts','repairs','detection']:p.pop(obsolete,None)
 (out/'profile.json').write_text(json.dumps(p,ensure_ascii=False))
 (out/'actions.json').write_text(json.dumps(dict(name=p['name'],actions=a,version='0.6'),ensure_ascii=False))
 (out/'rig.json').write_text(json.dumps(rig,allow_nan=False))
 return a

if __name__=='__main__':
 out=Path(sys.argv[2]);a=make(sys.argv[1],out)
 from ground05 import ground
 with tempfile.TemporaryDirectory() as folder:
  ground(out,Path(folder))
  render(out,Path(folder),a,ss=2)
