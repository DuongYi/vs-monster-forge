from npc_gestures import *
# Hips, floor, planted palm, and isolated near sleeve / bent knee / rear boot contours.
braces={
6:(298,395,499,218,'204 363 224 360 249 364 248 397 240 464 249 498 176 501 205 478 216 427','275 401 308 385 347 394 362 417 334 437 358 501 281 502 293 459','250 434 283 409 305 433 290 488 245 488|328 431 366 422 409 489 350 490'),
7:(280,412,502,186,'199 371 223 376 235 413 224 466 210 475 220 498 145 499 192 461 176 452','251 408 310 404 335 440 342 509 277 509 284 479 259 460','220 484 246 434 256 417 295 464 374 454 402 432 422 495 226 499'),
8:(266,402,503,161,'180 372 206 383 217 426 203 490 120 496 136 465 157 459 166 421','236 378 262 369 301 401 327 453 292 461 302 505 229 505 221 478','226 426 273 404 347 438 417 465 439 499 205 499'),
9:(251,378,503,267,'245 323 271 311 290 331 279 467 299 504 234 504 255 457 251 397','167 376 231 373 238 409 218 414 235 501 147 501 157 466 192 448','206 393 261 374 319 403 373 432 423 449 419 501 287 497 248 436'),
11:(235,383,503,296,'245 323 303 299 355 413 336 458 357 505 242 505 260 453 249 430','131 373 190 367 200 477 206 503 116 503 123 454','196 410 277 399 375 412 407 496 201 502'),
12:(268,416,503,312,'283 377 334 363 420 481 372 496 344 492 352 505 273 505 284 456','230 403 261 393 295 430 282 502 218 502 220 454','182 479 221 430 270 428 333 446 379 501 163 499')}
def rise(r):
 i=r.num;hx,hy,ground,px,arm,knee,rear=braces[i]
 # Independent load-bearing sleeve and hand; two legs fold in depth.
 sx=256-hx;sy=504-ground
 def cut(n,b,poly,weights):
  pts=[]
  for contour in poly.split('|'):
   pts.append(' '.join(str(int(a)+(sx if j%2==0 else sy)) for j,a in enumerate(contour.split())))
  add(r,n,b,'day1','|'.join(pts),sx,sy,weights)
 bx=px+sx
 r.b('support','root',bx,501);r.b('braceElbow','support',bx,427);r.b('braceShoulder','braceElbow',bx,hy-43)
 r.b('toe','root',218,503);r.b('bentKnee','toe',215,hy+10);r.b('fold','root',325,500)
 def armweights(x,y):
  a=ramp(y,hy-35,444);v=ramp(y,436,482)
  return {'braceShoulder':1-a,'braceElbow':a*(1-v),'support':a*v}
 cut('foldedLeg','fold',rear,gradient('hip','fold',hy-4,475))
 r.parts.insert(0,r.parts.pop())
 cut('bentLeg','bentKnee',knee,gradient('bentKnee','toe',hy+26,479))
 cut('plant','support',arm,armweights)
 # Keep the folded thigh behind the pushing sleeve and the upper arm overlapped.
 if i in [6,7,8]:
  poly={6:'201 363 227 365 248 363 243 398 208 398',7:'203 382 228 388 235 410 200 431 192 422',8:'186 388 207 388 211 428 181 436'}[i]
  shifted=' '.join(str(int(a)+(sx if j%2==0 else sy-19)) for j,a in enumerate(poly.split()))
  add(r,'shoulderPad','braceShoulder','day1',shifted,sx,sy-19)
  r.parts.insert(-2,r.parts.pop())
  show(r,'Day','shoulderPad',[(0,0),(.115,1),(.486,0)])
 if i==6:
  r.b('laid','root',226,481)
  add(r,'groundSpear','laid','nam1','0 468 36 462 62 463 96 440 119 442 152 456 120 456 142 464 207 464 328 464 357 455 393 469 358 485 329 478 146 479 160 490 112 507 54 493 73 489 19 487',0,3)
  art=r.parts[-1][-1]
  for x in range(198,303):art[462:481,x]=art[462:481,170+x%18]
  r.parts.insert(0,r.parts.pop())
  for k,times in [('Nga',[(0,0),(.306,1)]),('Nam',[(0,1)]),('Day',[(0,1),(.486,0)])]:
   show(r,k,'groundSpear',times);show(r,k,'lance',[(t,1-v) for t,v in times])
 start=.115;end=.486
 hidden={6:['legs','sleeve0'],7:['legs','sleeve1'],8:['legs','sleeve0','ember'],9:['legs','sleeve1','released'],11:['shoe0','shoe1','fist','nearSleeve','palm','farSleeve','armInside','underarm'],12:['farSleeve','shoe0','shoe1','hand1','nearSleeve','trailing','backPanel','farHem','nearHem']}[i]
 for n in ['bentLeg','foldedLeg','plant']:show(r,'Day',n,[(0,0),(start,1),(end,0)])
 for n in hidden:
  show(r,'Day',n,[(0,1),(start,0),(end,1)])
 if i==11:
  add(r,'kneePalm','bentKnee','day1','135 359 167 345 204 365 215 388 184 400 151 396',sx,sy)
  show(r,'Day','kneePalm',[(0,0),(start,1),(end,0)])
 if i==9:show(r,'Day','released',[(0,1),(start,0)]);show(r,'Day','sleeve0',[(0,0),(end,1)])
 lying=poseat(r.anim['Nam'],0)
 # Keep a distinct, forward lean while the palm carries the load.
 h=r.loc['hip'][1];dy=hy-h+sy
 def kneel(u):
  v=ramp(u,.29,.49);lift=ramp(u,.55,.73);shift=(1-v)*8;sy2=dy+shift-33*lift
  p=dict(hip=(0,4-9*v,sy2),chest=(-12-6*v,0,0),head=(-6+8*v),braceShoulder=(0,-8*v,shift-31*lift),braceElbow=(-4*v,0,-3*lift),bentKnee=(-4*v,-4*v,-13*lift),locks=5*v,ends=7*v)
  if i<10:
   p.update(hem0=(7,0,-sy2*.83),hem1=(-16,8,-sy2*.78),arm1=-3,arm0=3)
   if i==8:p['muzzle']=(0,0,0,.03,.03)
   if i==9:
    p.update(hem0=(0,0,-sy2*.27),hem1=(-3,0,-sy2*.26))
   if i==7:p.update(hem1=(-7,5,-sy2*.96))
  else:
   p.update(coat=(0,0,0,1,1-sy2/172),sash=(0,0,0,1,.7),flap1=-15,flap0=12,upper0=16,lower0=-7,upper1=-8,beard=-7)
   if i==12:p.update(shaft=6,whisk=-10,silk=5,coat=(0,0,0,1,.39),sash=(0,0,0,1,.45))
  return p
 def fn(u):
  p=kneel(u)
  if u<.376:
   a=ramp(u,.042,.376);p=blend(lying,p,a)
   if u<start/.716667:
    p['head']=unpack(p.get('head',0))[0]-9*math.sin(a*math.pi)
  if 0<u<.34:
   cut=ramp(u,.018,.2)*(1-ramp(u,.2,.33))
   for j in range(2):
    k=('thigh' if i<10 else 'shin')+str(j)
    a0,x0,y0,xs,ys=unpack(p.get(k,0))
    p[k]=(a0,x0,y0-cut*(40 if i!=6 else 16),xs,ys)
   # Pin the palm as the head rolls up.
   p['support']=0;p['toe']=0;p['fold']=0
  if i in (6,7,8):
   p['braceShoulder']=(0,(16 if i==6 else 13 if i==7 else 8)+22*(1-ramp(u,.13,.31)),unpack(p['braceShoulder'])[2]-9)
  if i==7 and u<.35:p['fold']=(0,0,-7*(1-ramp(u,.12,.29)))
  if u>.55:
   a=ramp(u,.55,.92);p=blend(p,{},a)
   if u>=.614:
    y=unpack(p['hip'])[2]
    for j in range(2):
     s=str(j)
     if i<10:p['knee'+s]=(0,-.29*y,-.45*y);p['foot'+s]=(0,.29*y,-.55*y)
     else:p['shin'+s]=(0,0,-y)
   if i==8:p['muzzle']=(0,0,0,a,a)
   for b,amount in [('chest',-4),('head',-7),('locks',6)]:
    q=unpack(p.get(b,0));p[b]=(q[0]+amount*bump(u,.56,.74,.75,.98),*q[1:])
  if i==6:
   take=ramp(u,.52,.72)
   p['laid']=(18*take,5*take,-112*take)
   if u>=.63:p['spear']=(-12*(1-take),0,8*(1-take))
  if i==12 and .13<u<.76:p['cloth0']=(0,0,-35*bump(u,.13,.24,.59,.76))
  if u>.85:p['hip']=(0,0,unpack(p.get('hip',0))[2]-2*bump(u,.85,.92,.93,1))
  return p
 track(r,'Day',.716667,fn)
