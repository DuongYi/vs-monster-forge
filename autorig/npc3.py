"""Season 3 NPCs. Authored cut lines and rest-space meshes, coordinates in the 512px source."""
import math,json,hashlib,subprocess,re
from pathlib import Path
import cv2,numpy as np
from PIL import Image
BASE=Path('../../fights-break-sphere-client/Assets/NPC/FBF')
OUT=Path('../workspace/autorig/npc3')
names=['22 Thien Hoa Ton Gia','BachLao','ThienLao']
def ease(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
def mask(s):
 a=np.zeros((512,512),'uint8')
 for poly in s.split('|'):
  cv2.fillPoly(a,[np.fromstring(poly,dtype='i',sep=' ').reshape(-1,2)],255)
 return a
def grow(m,n):
 return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,)*2))
class Rig:
 def __init__(self,i):
  self.i=i;self.dir=OUT/names[i].split()[0];self.dir.mkdir(parents=True,exist_ok=True)
  self.src=BASE/names[i]
  if i:self.src/='DongHanh'
  self.art=np.array(Image.open(self.src/('dung1.png' if i else '1.png')).convert('RGBA'))
  self.bones=[];self.loc={};self.parts=[];self.anim={};self.b('root',None,256,504)
 def b(self,k,p,x,y):
  self.loc[k]=(x,y);b=dict(name=k)
  if p:b.update(parent=p,x=x-self.loc[p][0],y=self.loc[p][1]-y)
  self.bones.append(b)
 def part(self,k,b,s,over=3,fill=None,blend=None,art=None):
  self.parts.append((k,b,mask(s) if s else np.full((512,512),255,'uint8'),over,mask(fill) if fill else None,blend,art))
 def patch(self,k,b,frame,delta,shape,blend=None):
  src=np.array(Image.open(self.src/(frame+'.png')).convert('RGBA'))
  canvas=np.roll(src,(delta[1],delta[0]),(0,1))
  self.part(k,b,shape,0,blend=blend,art=canvas)
 def bake(self):
  # Resolve visible areas from front to back. Extrude cut edges underneath neighbouring pieces.
  used=np.zeros((512,512),'uint8');pieces=[]
  for k,b,m,n,f,blend,art in self.parts[::-1]:
   source=self.art if art is None else art
   show=cv2.bitwise_and(m,255-used) if art is None else m
   if art is None:used|=m
   pix=(show>0)&(source[:,:,3]>0)
   if pix.any() and k in ('nearHem','lining','trailing','farSleeve','torso','chestPanel','nearSleeve','ponytail','shoe0','shoe1','face','skirt','farHem','mantle','locks'):
    _,lab,stats,_=cv2.connectedComponentsWithStats(pix.astype('uint8'))
    pix=lab==(1+stats[1:,4].argmax())
   region=(grow(pix.astype('uint8'),n)>0)&(used>0)&(source[:,:,3]>0)
   if f is not None:region|=f>0
   region|=pix
   if not pix.any():raise ValueError(k)
   assert pix.any(),k
   x,y,w,h=cv2.boundingRect(region.astype('uint8'))
   cut=source.copy()
   if n or f is not None:
    _,labels=cv2.distanceTransformWithLabels((~(pix&(source[:,:,3]>100))).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    idx=labels[pix&(source[:,:,3]>100)]
    lut=np.zeros((labels.max()+1,4),'uint8');lut[idx]=source[pix&(source[:,:,3]>100)]
    ext=region&~pix;cut[ext]=lut[labels[ext]]
    cut[ext,3]=np.where(source[ext,3]>0,source[ext,3],255)
    deep=ext&(grow(pix.astype('uint8'),4)==0)
    cut[deep,:3]=(cv2.GaussianBlur(cut,(9,9),2)[deep,:3]*.87).astype('uint8')
   if art is None and self.i:
    # Avoid a texture from a different garment appearing at a clipped joint.
    if k in ('shoe0','shoe1','nearHem','skirt','farSleeve','nearSleeve','grip','mantle','trailing','chestPanel','torso','farHem','jade','beard'):
     _,lab,stats,_=cv2.connectedComponentsWithStats(region.astype('uint8'))
     region=lab==(1+stats[1:,4].argmax())
   cut[~region]=0
   pieces.append((k,b,x,y,w,h,cut[y:y+h,x:x+w],blend))
  atlas=np.zeros((1024,1024,4),'uint8');lines=['rig.png','size:1024,1024','filter:Linear,Linear','pma:false']
  X=Y=4;row=0
  for k,b,x,y,w,h,tex,blend in sorted(pieces,key=lambda a:-a[5]):
   if X+w+4>1024:X=4;Y+=row+8;row=0
   assert Y+h+4<=1024
   atlas[Y:Y+h,X:X+w]=tex
   lines.extend([k,f'bounds:{X},{Y},{w},{h}']);X+=w+8;row=max(row,h)
  Image.fromarray(atlas).save(self.dir/'rig.png')
  (self.dir/'rig.atlas.txt').write_text('\n'.join(lines)+'\n')
  slots=[];attachments={};keys=list(self.loc)
  for k,b,x,y,w,h,tex,blend in reversed(pieces):
   slots.append(dict(name=k,bone=b,attachment=k))
   uv=[];v=[];tri=[]
   nx,ny=(max(2,math.ceil(w/17)),max(2,math.ceil(h/15))) if blend else (1,1)
   for j in range(ny+1):
    for i in range(nx+1):
     X=x+w*i/nx;Y=y+h*j/ny;uv.extend([round(i/nx,6),round(j/ny,6)])
     weights=blend(X,Y) if blend else {b:1}
     weights={a:t for a,t in weights.items() if t>.000001}
     v.append(len(weights))
     for a,t in weights.items():
      ax,ay=self.loc[a];v.extend([keys.index(a),round(X-ax,4),round(ay-Y,4),round(t,6)])
     if i<nx and j<ny:
      q=j*(nx+1)+i;r=q+nx+1;tri.extend([q,r,r+1,q,r+1,q+1])
   attachments[k]={k:dict(type='mesh',uvs=uv,vertices=v,triangles=tri,width=w,height=h)}
  self.rig=dict(skeleton={'spine':'4.2.43'},bones=self.bones,slots=slots,skins=[dict(name='default',attachments=attachments)],animations=self.anim)
 def save(self):
  self.rig['skeleton']['hash']=hashlib.sha256(json.dumps(self.rig).encode()).hexdigest()[:24]
  (self.dir/'rig.json').write_text(json.dumps(self.rig,separators=(',',':')))
  subprocess.run(['node','check04.mjs',self.dir/'rig',self.dir/'world.json'],check=True)
def gradient(a,b,start,end,axis=1):
 def blend(x,y):
  t=ease(((x,y)[axis]-start)/(end-start));return {a:1-t,b:t}
 return blend
def ghost(r):
 b=r.b;p=r.part
 b('spirit','root',224,284);b('chest','spirit',222,258);b('head','chest',230,204)
 b('topknot','head',263,115);b('hair','head',271,175);b('hairEnd','hair',317,225)
 b('beard','head',210,181);b('beardEnd','beard',199,247)
 b('ember','spirit',232,314);b('flame','ember',247,406)
 for i,x in enumerate([184,277]):
  b('shoulder'+str(i),'chest',x,224);b('elbow'+str(i),'shoulder'+str(i),[167,294][i],279);b('cuff'+str(i),'elbow'+str(i),[178,320][i],315)
 b('sash','spirit',194,289);b('hem','spirit',232,292)
 p('locks','hair','260 151 396 146 394 328 326 311 292 242 251 193',3,blend=gradient('hair','hairEnd',183,264))
 p('farSleeve','shoulder0','120 203 200 202 212 300 186 322 130 310',3,blend=gradient('shoulder0','elbow0',245,286))
 def stream(x,y):
  a=ease((y-310)/151);b=ease((y-283)/62)*(1-ease((x-177)/47))*(1-a)
  h=ease((y-285)/84)*(1-a-b)*.65
  return {'ember':1-a-b-h,'flame':a,'sash':b,'hem':h}
 p('fire','ember','108 309 181 284 266 282 340 358 366 505 124 505',5,blend=stream)
 p('torso','chest','177 194 264 174 298 240 268 296 259 301 233 294 190 303 176 277 154 253',5,blend=gradient('spirit','chest',290,232))
 p('sleeve','shoulder1','261 258 310 240 333 268 334 299 368 354 361 401 339 386 330 369 301 356 256 306',5,blend=gradient('elbow1','cuff1',270,348))
 p('mantle','shoulder1','244 227 261 211 289 215 325 255 324 276 305 260 282 256 264 263 261 277 246 260',4,blend=gradient('chest','shoulder1',247,296,0))
 p('face','head','147 83 278 53 339 60 325 149 289 193 239 205 204 211 163 235',5,blend=gradient('head','topknot',130,89))
 p('whiskers','beard','197 168 225 169 240 187 239 214 227 244 232 259 212 238 220 277 217 308 198 309 177 274 169 237 188 208',0,blend=gradient('beard','beardEnd',200,273))
def elder(r):
 t=r.i==2
 b=r.b;p=r.part
 b('hip','root',254,334);b('spine','hip',254,330);b('chest','spine',254,285)
 b('head','chest',252,232 if t else 256)
 b('beard','head',234 if t else 227,210 if t else 231);b('tips','beard',230,265)
 b('locks','head',281,207);b('ends','locks',345,306)
 b('sash','hip',242 if t else 219,330);b('coat','hip',252,349)
 for j in range(2):
  s=str(j);x=214+j*86
  b('thigh'+s,'hip',x,358);b('shin'+s,'thigh'+s,x,422);b('boot'+s,'shin'+s,x,476)
  b('flap'+s,'coat',x,362)
  b('upper'+s,'chest',208+83*j,268 if t else 286)
  x,y=([(191,324),(310,322)] if t else [(177,340),(338,338)])[j]
  b('lower'+s,'upper'+s,x,y)
  x,y=([(210,310),(257,315)] if t else [(163,301),(315,347)])[j]
  b('wrist'+s,'lower'+s,x,y);b('cloth'+s,'lower'+s,x,334)
 if t:
  b('shaft','wrist0',215,309);b('whisk','shaft',180,274);b('silk','whisk',161,332)
  r.patch('backHair','locks','dung1',(0,0),'268 160 340 186 448 329 437 410 359 422 337 311 306 279 281 244',gradient('locks','ends',224,366))
  p('ponytail','locks','287 168 355 170 449 325 433 428 357 439 328 287 289 255',5,blend=gradient('locks','ends',214,368))
  r.patch('trailing','coat','dung1',(0,0),'302 437 352 416 373 440 389 466 354 484 315 480',gradient('hip','flap1',338,446))
 for j,x in enumerate([195,321]):
  s=str(j);y=480 if t else 477
  p('shoe'+s,'boot'+s,f'{x-53} {y-5} {x+47} {y-5} {x+47} 510 {x-53} 510',3,f'{x-19} 469 {x+16} 469 {x+16} 484 {x-19} 484',gradient('shin'+s,'boot'+s,465,477))
 # Covered leg fabric and jacket lining.
 r.patch('lining','hip','danh2' if t else 'danh3',(-56,-36) if t else (15,-13),'220 339 265 336 289 367 317 396 293 433 223 440 187 415 211 370',gradient('hip','coat',330,397))
 if t:
  r.patch('innerCoat','hip','danh2',(-55,-42),'216 238 249 224 295 245 305 269 288 280 265 292 279 341 301 392 269 429 215 417 201 382 223 331',gradient('chest','coat',272,402))
  p('skirt','coat','205 360 260 335 303 382 313 486 242 488 168 475 154 465 169 435',5,blend=gradient('hip','coat',342,460))
  r.patch('farHem','flap0','danh2',(-40,-28),'212 344 225 333 224 387 202 434 173 432 163 407 169 386 183 365',gradient('hip','flap0',346,447))
  r.patch('backPanel','flap1','danh2',(-67,-27),'236 334 281 351 319 372 349 397 356 422 309 445 272 418',gradient('hip','flap1',338,446))
  p('nearHem','flap1','251 331 292 319 356 389 369 419 397 450 395 487 280 480',5,blend=gradient('hip','flap1',338,446))
  p('torso','chest','193 227 297 209 322 273 301 343 216 355 192 318',4,'228 236 252 217 288 220 296 239 288 280 271 309 249 323 230 300',gradient('hip','chest',335,255))
  def silkArm(x,y):
   u=ease((y-252)/62);a=ease((x-203)/42)*(1-u)
   return {'chest':a,'upper0':1-u-a,'lower0':u}
  r.patch('armInside','upper0','danh2',(1,-22),'191 251 205 248 221 254 240 272 252 298 242 318 222 338 212 329 200 300',silkArm)
  p('farSleeve','upper0','199 273 218 271 222 297 204 362 186 403 173 421 164 424 167 394 177 373 184 335 184 301',2,blend=gradient('upper0','cloth0',266,329))
  p('knot','sash','235 321 258 317 258 424 230 424',2,blend=gradient('hip','sash',328,378))
  p('nearSleeve','upper1','264 277 313 243 339 305 344 358 363 397 359 450 302 411 277 385 264 358 251 307',4,blend=gradient('upper1','cloth1',280,393))
  p('mantle','upper1','260 302 264 247 283 219 304 215 307 236 343 237 317 260 335 282 300 272',3,blend=gradient('chest','upper1',266,322,0))
  p('hand1','wrist1','236 303 249 302 255 307 258 316 242 326',1)
  r.patch('collar','chest','dung1',(0,0),'189 229 218 218 222 259 210 284 193 272 197 261 184 249 202 249')
  p('grip','shaft','177 269 183 263 216 298 223 308 210 312 184 281',1)
  p('hand0','wrist0','199 298 216 296 228 309 227 324 208 319 203 315',1)
  p('tassel','whisk','128 252 174 250 187 262 186 275 180 285 182 309 181 332 177 363 161 387 159 409 125 399',1,blend=gradient('whisk','silk',293,376))
  face='201 110 244 57 346 60 341 138 341 200 297 223 272 228 249 238 214 230 194 195'
  beard='221 205 248 202 252 220 240 213 229 301 223 299 220 250'
 else:
  r.patch('innerCoat','hip','danh3',(16,-13),'208 283 239 261 277 282 307 327 275 352 306 401 267 443 200 447 184 413 209 350',gradient('chest','coat',268,401))
  r.patch('underSkirt','coat','dung1',(0,0),'194 369 230 338 266 345 304 385 333 448 299 463 214 471 178 435',gradient('hip','coat',339,446))
  p('skirt','coat','170 399 238 310 268 343 301 480 233 487 155 474',4,blend=gradient('hip','coat',354,453))
  p('farHem','flap0','195 334 218 329 169 458 131 421 159 379',5,blend=gradient('hip','flap0',346,431))
  p('nearHem','flap1','249 320 302 323 386 410 390 479 289 481',7,blend=gradient('hip','flap1',337,434))
  p('chestPanel','chest','176 251 253 228 306 242 332 318 286 348 188 343',6,'194 260 282 245 319 311 287 338 207 333',gradient('hip','chest',334,267))
  p('brocade','hip','220 330 245 329 250 437 229 460 204 450',3,blend=gradient('hip','coat',332,443))
  p('jade','sash','211 330 228 331 217 428 199 423',1,blend=gradient('hip','sash',333,378))
  r.patch('armInside','upper0','danh3',(17,-9),'158 277 207 274 208 327 194 350 162 358 143 325',gradient('upper0','lower0',277,333))
  r.patch('underarm','upper0','danh2',(-7,-6),'160 278 207 277 226 303 223 329 180 346 173 316',gradient('upper0','lower0',270,331))
  p('farSleeve','upper0','179 247 211 257 214 311 200 352 182 378 152 379 135 311 159 280',3,'171 289 193 262 217 283 204 326 181 354 162 340',blend=gradient('upper0','cloth0',258,326))
  p('palm','wrist0','137 237 171 235 178 287 175 303 164 314 138 300',3)
  p('nearSleeve','upper1','269 290 342 268 375 310 353 393 318 373 286 348',5,'279 287 332 286 348 333 300 345',blend=gradient('upper1','cloth1',290,362))
  p('mantle','upper1','247 315 256 247 285 235 362 257 369 304 322 294 279 296',4,blend=gradient('chest','upper1',262,327,0))
  p('fist','wrist1','280 340 298 329 311 331 324 342 321 359 307 368 290 365 282 354',2)
  face='176 85 341 79 347 226 339 263 292 248 254 267 205 273 180 218'
  beard='198 223 222 218 259 236 273 222 280 244 274 260 254 270 229 291 202 274 193 248'
 p('face','head',face,6)
 p('beard','beard',beard,1,blend=gradient('beard','tips',230,293))
 # A blink only swaps a small eye plate. Sample skin on either side of the lid.
 for j,(x,y,w,h) in enumerate(([(216,188,13,9),(242,186,22,10)] if t else [(208,209,15,13),(244,205,29,16)])):
  art=r.art.copy();Y=y-h//2;X=x-w//2
  for z in range(h+2):
   art[Y+z,X:X+w,:3]=art[Y+h+2,X:X+w,:3].astype(float)*(.86+.14*z/h)
  cv2.ellipse(art,(x,y-1),(w//2-1,3),-5,0,180,(65,34,34,255),2,cv2.LINE_AA)
  p('lid'+str(j),'head',f'{X} {Y} {X+w-1} {Y} {X+w-1} {Y+h+1} {X} {Y+h+1}',0,art=art)
# Rotation is clockwise in design coordinates. Translate offsets convert to Spine y-up.
def sampled(r,k,d,fn,blink=None):
 N=round(d*40);a={'bones':{}};times=[round(i*d/N,6) for i in range(N+1)]
 poses=[fn(i/N) for i in range(N+1)]
 for b in r.loc:
  keys={}
  for op,fields in [('rotate',['value']),('translate',['x','y']),('scale',['x','y'])]:
   track=[]
   for t,p in zip(times,poses):
    angle,x,y,sx,sy=unpack(p.get(b,0))
    vals={'rotate':[-angle],'translate':[x,-y],'scale':[sx,sy]}[op]
    track.append(dict(time=t,**{f:round(v,5) for f,v in zip(fields,vals)}))
   if any(any(fr[f]!=(1 if op=='scale' else 0) for f in fields) for fr in track):keys[op]=track
  if keys:a['bones'][b]=keys
 if r.i:
  a['slots']={'lid'+str(j):{'attachment':[dict(time=round(u*d,6),name=('lid'+str(j) if closed else None)) for u,closed in (blink or [(0,False)])]} for j in (0,1)}
 r.anim[k]=a
def unpack(v):
 if isinstance(v,(int,float)):return (v,0,0,1,1)
 return tuple(v)+(0,0,0,1,1)[len(v):]
def interp(*keys):
 def f(u):
  for (a,A),(b,B) in zip(keys,keys[1:]):
   if u<=b:
    t=ease((u-a)/(b-a))
    return {k:tuple(x+(y-x)*t for x,y in zip(unpack(A.get(k,0)),unpack(B.get(k,0)))) for k in A.keys()|B.keys()}
  return keys[-1][1]
 return f
def moves(r):
 if r.i==0:
  def floatPose(u):
   a=2*math.pi*u;s=math.sin(a);c=1-math.cos(a)
   return dict(spirit=(0,1.1*s,-5*c),chest=.9*s,head=-1.5*s,topknot=1.2*c,hair=2.1*c, hairEnd=5*s,beard=-2.4*s,beardEnd=3*c,ember=1.3*s,flame=5*c-4*s,hem=-3*s,sash=3*c,shoulder0=-1*s,shoulder1=-1.3*s,elbow1=2*s,cuff1=-2*c)
  sampled(r,'Idle',1.516667,floatPose);return
 t=r.i==2
 for s in r.rig['slots']:
  if s['name'].startswith('lid'):s.pop('attachment')
 def stand(u):
  a=math.pi*2*u;c=1-math.cos(a);s=math.sin(a)
  return dict(chest=(.38*s,0,-1.15*c),head=-.6*s,beard=-1.3*s,tips=.9*c,locks=.6*s,ends=1.5*c,upper0=-.55*s,upper1=.36*c,cloth1=.74*s,sash=1.4*s,flap0=.6*s,flap1=-.5*c,**(dict(whisk=1.8*s,silk=1.5*c) if t else {}))
 sampled(r,'Dung',.896667,stand)
 if t:
  pre=dict(spine=6,head=-7,upper0=-8,lower0=(0,4,-12),shaft=35,whisk=-26,silk=-16,upper1=-8,cloth1=5,beard=-6,ends=4,flap1=-5)
  blow=dict(spine=-12,head=10,chest=-3,upper0=45,lower0=(0,-9,12),wrist0=-40,shaft=-45,whisk=126,silk=38,upper1=-4,lower1=-5,cloth1=-4,locks=-8,ends=-13,beard=-9,tips=-11,flap1=-3,sash=-7)
  end=dict(blow,spine=-8,head=9,upper0=36,shaft=-61,whisk=29,silk=22,beard=1,tips=-8,ends=-15)
 else:
  pre=dict(spine=8,head=-6,upper0=-10,lower0=(0,9,4),upper1=7,sash=7,flap1=-4,beard=4)
  blow=dict(spine=-15,head=10,chest=-4,upper0=27,lower0=(-12,-44,-10),wrist0=1,cloth0=-3,upper1=-5,lower1=-4,flap0=3,flap1=-2,sash=-3,beard=-8,tips=-6)
  end=dict(blow,spine=-12,head=9,upper0=21,lower0=(-7,-42,-10),wrist0=2,beard=2,sash=-12)
 sampled(r,'Danh',.756667,interp((0,{}),(.21,pre),(.40,blow),(.57,end),(.83,dict(spine=1,beard=4,sash=6,upper0=1,**(dict(whisk=-12,silk=10) if t else {}))),(1,{})))
 hit=dict(spine=10,chest=3,head=6,beard=-13,tips=-8,sash=7,upper0=-12,upper1=8,cloth0=-5,cloth1=6,locks=-8,ends=-5)
 sampled(r,'Trung',.376667,interp((0,{}),(.28,hit),(.72,dict(spine=-2,head=-3,tips=3,flap0=3)),(1,{})),[(0,False),(.14,True),(.6,False)])
 def fall(u):
  tilt=interp((0,{}),(.19,hit),(.49,dict(spine=14,head=-22,beard=-6,upper0=-18,upper1=23,flap0=4,flap1=-5)),(.8,dict(spine=78,head=-27,upper0=-14,upper1=28,beard=-16,locks=-14)),(1,dict(spine=98 if t else 96,head=-5,beard=5,upper0=-102,upper1=9,lower1=-4,cloth1=6,locks=-104 if t else 0,ends=9)))(u)
  q=ease((u-.15)/.85);z=ease((u-.35)/.65);bend=ease((u-.12)/.5)*(1-z)
  dx=-65*z+6*bend;dy=61*q+41*bend
  tilt.update(hip=(0,dx,dy),coat=(84*z,3*z,-6*z,1-.38*z,1-.39*bend-.09*z),sash=82*z)
  tilt['sash']=(76*z,34*z,-12*z,1-.18*z,1-.34*bend-.21*z)
  tilt['chest']=(0,0,-6*z)
  tilt['flap0']=(4*z,0,-4*z)
  if t:
   tilt['locks']=(39*z,0,-6*z,1-.66*z,1-.31*z)
   tilt['ends']=19*z
   tilt['shaft']=-8*z
   tilt['whisk']=3*z
  for j in [0,1]:
   side=2*j-1
   # Fixed femur and tibia, knees point left. Keep planted ankles until the roll.
   ax=-dx*(1-z)+(-85-side*25)*z
   ay=118-dy+(side*8-38)*z
   dist=min(118,max(10.01,math.hypot(ax,ay)))
   angle=math.atan2(-ax,ay)
   thigh=angle+math.acos(min(1,(64**2+dist**2-54**2)/(128*dist)))
   shin=angle-math.acos(min(1,(54**2+dist**2-64**2)/(108*dist)))
   tilt['thigh'+str(j)]=math.degrees(thigh)
   tilt['shin'+str(j)]=math.degrees(shin-thigh)
   tilt['boot'+str(j)]=side*7*bend+78*z-math.degrees(shin)
  tilt['upper0']=(-101*z if t else -119*z,10*z,7*z,1,1-.22*z)
  tilt['upper1']=(7*z,-5*z,0,1,1-.22*bend)
  tilt['wrist0']=28*z if not t else 0
  tilt['lower1']=(-6*z,0,0,1,1-.22*bend)
  tilt['head']=(-10*bend-5*z-13*math.sin(math.pi*z),0,1*z)
  return tilt
 sampled(r,'Nga',.366667,fall,[(0,False),(.19,True)])
 sampled(r,'Nam',1.216667,lambda u:dict(fall(1),chest=(0,1.4*(1-math.cos(u*math.tau)),-6),tips=1.4*math.sin(math.tau*u)),[(0,True)])
 def rise(u):
  p=fall(1-u);v=math.sin(math.pi*u)**2
  for k,x in [('head',-6),('upper1',-9),('upper0',-10),('spine',-9)]:
   a,*rest=unpack(p[k]);p[k]=(a+x*v,*rest)
  return p
 sampled(r,'Day',.716667,rise,[(0,True),(.34,False)])
if __name__=='__main__':
 for i in range(3):
  r=Rig(i);(elder if i else ghost)(r);r.bake();moves(r);r.save()
