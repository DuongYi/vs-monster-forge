"""NPC_18 v2, preview only. Control points in the 512px source."""
from npc_remaining import *
import npc_remaining_review as preview
folder=OUT/'NPC_18-v2'
def make():
 r=Body(2);r.dir=folder;folder.mkdir(exist_ok=True)
 # Keep the old base cuts except the chin and contacting arm.
 origb=r.b;origp=r.part;old=r.art.copy()
 under=np.array(Image.open(r.src/'3.png').convert('RGBA'))
 # Fill hidden collar and upper whiskers with the unobstructed texture.
 area=mask('204 265 208 249 235 242 246 254 238 290 219 295 207 289')
 r.art[area>0]=under[area>0]
 def bone(k,parent,x,y):
  if k=='arm0':x,y=207,270
  if k=='elbow0':x,y=180,328
  if k=='hand0':x,y=207,281
  origb(k,parent,x,y)
 r.b=bone
 def part(k,b,s,*args,**kw):
  if k in ('touch','sleeve0','beard'):return
  origp(k,b,s,*args,**kw)
 def bake():
  origb('whiskers','head',232,236);origb('tip','whiskers',230,276)
  origb('cuff','elbow0',202,285)
  origb('finger','hand0',222,264)
  def hair(x,y):
   q=ease((y-234)/24);v=ease((y-257)/47)
   return {'head':1-q,'whiskers':q*(1-v),'tip':q*v}
  origp('goatee','whiskers','216 242 226 232 238 237 251 249 248 270 235 293 242 318 227 312 218 303 213 278',4,blend=hair)
  def sleeve(x,y):
   w=(.45+.55*ease((x-167)/36))*(1-ease((y-294)/76));a=ease((y-278)/84)
   return {'cuff':w,'elbow0':(1-w)*(1-a),'arm0':(1-w)*a}
  origp('innerShoulder','chest','176 264 207 257 212 274 207 298 199 316 189 332 182 318 179 302',0,art=under)
  origp('sleeve0','arm0','142 273 191 269 205 267 208 281 217 287 215 313 211 325 211 359 201 395 144 390',4,blend=sleeve)
  origp('silk','cuff','186 279 204 268 216 282 220 286 215 300 207 316 203 343 184 350',0,blend=sleeve,art=old)
  origp('touch','hand0','204 274 211 258 218 252 230 250 237 252 238 257 233 258 238 264 237 270 232 271 225 270 221 281 210 288 205 285',0,blend=gradient('hand0','finger',212,230,0),art=old)
  for j,(x,y,w) in enumerate([(217,201,16),(261,201,35)]):
   # Closed lash line on a small skin plate sampled below the original eye.
   tex=old.copy();X=x-w//2
   for a in range(16):tex[193+a,X:X+w,:3]=old[210,X:X+w,:3]*(.89+.11*a/15)
   cv2.ellipse(tex,(x,199),(w//2-1,4),-5,0,180,(54,32,35,255),2,cv2.LINE_AA)
   origp('blink'+str(j),'head',f'{X} 193 {X+w-1} 193 {X+w-1} 208 {X} 208',0,art=tex)
  Rig.bake(r)
  for slot in r.rig['slots']:
   if slot['name'].startswith('blink'):slot.pop('attachment')
 r.part=part;r.bake=bake;setup(r)
 def pose(u):
  sec=u*5;t=math.tau*u*2;v=math.sin(t);a=1-math.cos(t)
  def ramp(start,end):return ease((sec-start)/(end-start))
  def stroke(delay):
   x=sec-delay
   return -6*ease((x-.65)/.52)+51*ease((x-1.28)/1.34)-45*ease((x-2.89)/1.21)
  y=stroke(0);q=y/45;ret=ramp(2.86,3.43)-ramp(3.43,4.12);draw=ramp(1.28,2.58)-ramp(2.69,3.21)
  tilt=ramp(.7,2.43)-ramp(2.72,3.98)
  x=2*math.sin(q*math.pi)-4*q-9*ret
  return dict(chest=(.25*v,.34*v,-1.55*a),head=-.65*v-3.2*tilt,locks=.9*v,ends=1.3*a,arm1=.55*v,elbow1=-.36*a,hem0=.47*v,hem1=-.35*a,
   arm0=(0,0,0),elbow0=(0,-2*q,.21*stroke(.1)),cuff=(0,x+2*q,y*.79),hand0=(3*q-9*ret,x+2*q,y*.79),finger=-4*draw+7*ret,
   whiskers=(3.4*draw-1.5*ret,0,1.7*draw,1,1+.06*draw),tip=(7*draw-6*ret+1.15*v,0,2*draw,1,1+.16*draw))
 sampled(r,'Idle',5,pose)
 r.anim['Idle']['slots']={k:{'attachment':[dict(time=t,name=k if on else None) for t,on in [(0,0),(2.31,1),(2.45,0),(4.54,1),(4.64,0)]]} for k in ('blink0','blink1')}
 r.save()
if __name__=='__main__':
 make()
 preview.keys=keys.copy();preview.keys[2]=folder.name;preview.render(2,True)
