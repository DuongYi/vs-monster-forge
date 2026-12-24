from npc_stand import rise
from npc_gestures import *
def active(r,n,start,end,clip='Danh',invert=False):
 show(r,clip,n,[(0,int(invert)),(start,int(not invert)),(end,int(invert))])
def strike(r):
 i=r.num; k='Danh';old=r.anim[k];d=.756667
 blink(r,'Dung')
 if i in (6,7,8,9):
  maskhit={6:'66 218 163 252 217 229 249 268 212 320 80 345',7:'75 199 195 201 200 343 111 369',8:'95 185 197 187 239 294 151 343 83 360',9:'215 246 249 241 231 277 247 312 216 290'}[i]
  r.b('impact','chest',208,292)
  add(r,'hitFlash','impact','trung1',maskhit)
  n,b,m,o,f,w,art=r.parts[-1]
  u=art.astype(float);art[:,:,3]=np.where((u[:,:,2 if i!=8 else 0]>174)&(u[:,:,1]>96),art[:,:,3],0)
  active(r,'hitFlash',.044,.21,'Trung')
  opacity(r,'Trung','hitFlash',[(0,0),(.052,1),(.105,.98),(.21,0)])
  t=r.anim['Trung']
  track(r,'Trung',.376667,lambda u:dict(poseat(t,.376667*u),impact=(12*u,-35*u,0,.36+u*1.65,.38+u*1.6)))
 if i==6:
  r.b('glint','spear',78,345)
  add(r,'glow','glint','danh2','0 291 113 298 156 339 123 388 0 393',0,7)
  active(r,'glow',.25,.454)
  opacity(r,k,'glow',[(0,0),(.26,0),(.313,.81),(.452,0)])
 if i==7:
  r.b('vortex','chest',302,332)
  add(r,'gather','vortex','danh1','251 293 322 282 383 304 387 376 327 390 256 365 238 337')
  n,b,m,o,f,w,art=r.parts[-1];u=art.astype(float);art[:,:,3]=np.where((u[:,:,2]>125)&(u[:,:,1]>u[:,:,0]*.99),art[:,:,3],0)
  active(r,'gather',.018,.27)
  opacity(r,k,'gather',[(0,0),(.15,.95),(.208,1),(.27,0)])
  show(r,'Nam','aura',[(0,0)]);show(r,'Nga','aura',[(0,1),(.125,0)]);show(r,'Day','aura',[(0,0),(.59,1)])
 if i==8:
  r.patch('underBelt','chest','dung1',(0,0),'206 283 260 276 295 297 284 364 194 347')
  r.parts.insert(0,r.parts.pop())
  r.b('cast','chest',211,283);r.b('throw','cast',160,267)
  add(r,'castHand','cast','danh2','119 237 132 233 151 259 191 259 214 280 213 319 202 351 183 327 150 307 139 277 115 274 121 261 132 258 127 248',weights=gradient('cast','throw',205,144,0))
  add(r,'palmFlame','throw','danh2','57 207 105 193 156 216 136 234 117 247 124 266 138 274 137 308 80 300')
  add(r,'receive','arm1','danh1','263 276 322 249 356 273 364 350 314 367 270 336')
  add(r,'give','cast','danh1','105 278 149 279 186 279 214 292 204 339 180 389 147 357 139 324 107 321')
  for name in ['sleeve0','ember']:active(r,name,.082,.515,invert=True)
  active(r,'sleeve1',.082,.237,invert=True);active(r,'receive',.082,.237);active(r,'give',.082,.237)
  for name in ['castHand','palmFlame']:active(r,name,.237,.515)
  opacity(r,k,'palmFlame',[(0,1),(.305,1),(.48,.52),(.514,0)])
  # muzzle follows the new palm on release.
 if i==9:
  r.patch('backSkin','chest','dung1',(0,0),'219 273 249 274 249 309 225 318')
  r.parts.insert(0,r.parts.pop())
  r.b('punch','chest',241,287);r.b('knuckle','punch',135,283)
  add(r,'punchArm','punch','danh2','93 251 142 258 179 269 216 272 236 260 253 262 257 292 241 308 190 299 143 313 93 318',weights=gradient('punch','knuckle',218,142,0))
  add(r,'power','knuckle','danh2','33 208 122 200 153 244 173 270 122 269 104 277 104 291 129 305 170 302 144 350 65 349')
  active(r,'sleeve0',.21,.49,invert=True)
  for n in ['power','punchArm']:active(r,n,.21,.49)
  opacity(r,k,'power',[(0,1),(.32,1),(.49,0)])
  add(r,'relax','arm0','trung1','154 300 179 297 187 264 208 251 237 270 238 286 203 311 201 339 166 338 151 319',-178,-29)
  active(r,'relax',.49,.605)
  show(r,k,'sleeve0',[(0,1),(.21,0),(.605,1)])
  add(r,'released','arm0','day1','188 244 214 241 213 295 229 327 166 328 179 290',-69,-172)
  show(r,'Nam','sleeve0',[(0,0)]);show(r,'Nam','released',[(0,1)])
  for k2,events in [('Nga',[(0,0),(.14,1)]),('Day',[(0,1),(.52,0)])]:
   show(r,k2,'released',events);show(r,k2,'sleeve0',[(t,1-v) for t,v in events])
 if i==11:
  r.b('push','chest',232,282);r.b('palmHeel','push',139,289)
  add(r,'spread','push','danh2','49 211 110 222 122 276 155 278 193 284 221 300 247 330 220 350 163 371 98 320 54 317',weights=gradient('push','palmHeel',221,125,0))
  for n in ['palm','farSleeve','armInside','underarm']:active(r,n,.197,.498,invert=True)
  active(r,'spread',.197,.498)
 if i==12:
  r.b('sweep','chest',235,273);r.b('handle','sweep',177,287);r.b('tail','handle',123,276);r.b('fiber','tail',48,274)
  add(r,'sweepSleeve','sweep','danh2','145 270 181 263 213 267 238 267 250 322 252 359 216 386 184 338 176 302 145 295',weights=gradient('sweep','handle',233,175,0))
  add(r,'sweepWhisk','handle','danh2','0 230 113 235 145 263 165 280 157 294 116 304 59 318 0 298',weights=gradient('tail','fiber',123,28,0))
  for n in ['grip','hand0','tassel','farSleeve','armInside']:active(r,n,.186,.485,invert=True)
  for n in ['sweepWhisk','sweepSleeve']:active(r,n,.186,.485)
 def fn(u):
  p=poseat(old,u*d);z=bump(u,.21,.414,.48,.82);v=bump(u,.29,.49,.52,.88);recoil=bump(u,.02,.21,.22,.365)
  def plus(k,a=0,x=0,y=0):
   A,X,Y,s,t=unpack(p.get(k,0));p[k]=(A+a,X+x,Y+y,s,t)
  step={6:11,7:12,8:6,9:13,11:12,12:14}[i]
  dy={6:5,7:5,8:1,9:6,11:9,12:8}[i]
  plus('hip',0,-step*z,dy*z)
  if i==9:
   p['hem1']=(-3*v,7*z,0)
  for j in range(2):
   s=str(j);dx=(-1 if j==0 else 1)*(step+6)
   if i<10:
    plus('knee'+s,0,(step+dx)*.48*z,-dy*z*.52)
    plus('foot'+s,0,(step+dx)*.52*z,-dy*z*.48-(15 if i==8 and j else 0)*v)
   else:
    plus('thigh'+s,0,(step+dx)*.55*z,-dy*z*.55)
    plus('shin'+s,0,(step+dx)*.45*z,-dy*z*.45)
  if i==6:p.update(glint=(0,0,0,1+.1*z,1+.16*z))
  if i==7:p.update(vortex=(u*330,-53*recoil,-24*recoil,.7+.38*recoil,.7+.38*recoil),hem1=-7*v)
  if i==8:
   p.update(cast=(8*z,14*recoil,0),throw=(0,-4*z,0),muzzle=(0,-55*z,15*z,1-.9*z,1-.9*z),ends=-9*v)
  if i==9 and .487<u*d<.612:p.update(arm0=(0,11,4),elbow0=0)
  if i==9:p.update(punch=(16*z,9*recoil,-3*z),knuckle=(0,0,0),ends=-12*v)
  if i==11:p.update(push=(16*z+6*recoil,13*recoil,1),palmHeel=(8*recoil,-8*z,0),flap1=-8*v)
  if i==12:
   p.update(sweep=(24+30*recoil-18*v,0,4),tail=(21*recoil-12*v),fiber=24*bump(u,.23,.34,.39,.56)-12*v,flap1=-7*v)
  return p
 track(r,'Danh',d,fn)
def combat(r):
 strike(r)
 if 'rise' in globals():rise(r)
if __name__=='__main__':
 import npc_gestures as g
 g.combat=combat
 for i in map(int,sys.argv[1:]):g.run(i)
