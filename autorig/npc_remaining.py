"""Map idle & combat rigs in the original 512px pivot space."""
from npc3 import *
ids=[16,17,18,19,20,21,8,13,16,21]
labels=['Huân Nhi','Hổ Càn','Mang Thiên Xích','Lâm Tu Nhai','Liễu Kình','Tử Nghiên','Tiêu Lệ','Tiêu Đỉnh','Huân Nhi','Tử Nghiên']
keys=[('NPC_' if i<6 else 'DongHanh_')+str(n) for i,n in enumerate(ids)]
class Body(Rig):
 def __init__(self,i):
  self.src=next(p for p in BASE.glob(str(ids[i])+' *') if p.is_dir())
  self.i=0;self.num=i;self.dir=OUT/keys[i];self.dir.mkdir(exist_ok=True)
  if i>=6:self.src/='DongHanh'
  self.art=np.array(Image.open(self.src/('1.png' if i<6 else 'dung1.png')).convert('RGBA'))
  self.bones=[];self.loc={};self.parts=[];self.anim={};self.b('root',None,256,504)
# hip, head pivot, head contour, loose hair, far and near sleeve cuts
layout=[
(310,246,'170 50 350 50 310 185 300 218 287 229 284 284 274 281 266 248 242 248 229 250 197 244 207 281 191 280 190 214 157 203','287 78 417 80 416 432 341 420 310 359 305 291 268 270 281 207','155 273 218 260 215 311 196 392 161 383','264 276 278 267 291 284 299 299 326 351 305 395 284 381 281 348 271 325'),
(321,243,'150 46 371 46 367 241 307 236 261 244 212 255 175 246','', '153 253 184 269 202 315 187 405 139 405','304 281 349 274 392 378 325 414 291 392 293 337'),
(321,244,'160 46 383 46 342 180 319 247 273 253 235 249 190 243','311 164 400 164 410 448 338 430 350 384 359 375 326 278 292 236','154 283 204 256 228 251 235 277 220 287 218 329 201 401 149 409','286 282 322 286 372 397 333 418 288 400 290 366 282 322'),
(303,237,'166 50 349 50 322 205 293 227 267 239 234 251 199 259 175 231','291 46 413 46 405 371 329 327 294 265 264 241 281 222','141 230 198 231 199 275 215 282 220 320 208 364 208 503 187 503 172 342 145 317','276 270 308 269 365 355 382 420 325 402 286 387 277 349'),
(318,218,'150 44 390 44 377 223 314 212 279 210 238 218 196 218 158 200','','145 247 198 239 218 291 203 350 190 403 139 408','293 235 341 218 388 321 368 412 304 397 305 346 322 314 298 291'),
(316,244,'171 46 351 46 333 222 296 237 281 246 237 252 187 239 170 190','141 51 420 51 420 403 315 397 302 355 329 305 287 253 232 254 215 303 206 336 165 365 140 354','160 275 224 268 218 319 196 382 164 393','266 264 282 249 332 275 335 331 279 343 269 316 297 301'),
(393,323,'147 154 324 147 314 292 272 315 248 317 224 330 178 327 149 271','264 131 383 141 383 339 323 356 266 311','143 325 196 311 211 360 219 386 171 384','257 317 283 311 319 351 325 386 302 396 295 407 269 396 278 363 264 362'),
(345,268,'144 52 385 52 362 265 312 269 261 257 240 271 192 272 156 300','277 211 375 210 371 407 301 379 289 309 252 276','','204 269 225 276 239 309 264 310 286 301 291 324 268 355 253 357 237 330 211 323 199 302'),
(310,246,'170 50 350 50 310 185 300 218 287 229 284 284 274 281 266 248 242 248 229 250 197 244 207 281 191 280 190 214 157 203','287 78 417 80 416 432 341 420 310 359 305 291 268 270 281 207','134 194 174 188 185 253 210 288 217 304 205 344 187 389 157 372 161 290 126 276','264 276 278 267 291 284 299 299 326 351 305 395 284 381 281 348 271 325'),
(316,244,'171 46 351 46 333 222 296 237 281 246 237 252 187 239 170 190','141 51 420 51 420 403 327 397 307 349 330 303 284 253 217 251 200 287 154 352 140 345','145 262 209 252 225 266 232 311 206 345 146 343','266 264 282 249 332 275 335 331 279 343 269 316 297 301')]
def setup(r):
 i=r.num;h,n,face,tail,left,right=layout[i];p=r.part;b=r.b
 b('hip','root',256,h);b('chest','hip',256,h-12);b('head','chest',243,n)
 b('locks','head',298,n-63);b('ends','locks',332,n+48)
 b('belt','hip',244,h)
 for j,x in enumerate([218,295]):
  s=str(j);b('hem'+s,'hip',x,h+4);b('thigh'+s,'hip',x,h+25);b('knee'+s,'thigh'+s,x,(h+492)//2);b('foot'+s,'knee'+s,x,475)
  b('arm'+s,'chest',x,n+24);b('elbow'+s,'arm'+s,x+j*24-12,n+68);b('hand'+s,'elbow'+s,x+j*32-16,n+102)
 def trunk(x,y):
  u=ease((y-h+68)/62);v=ease((y-h-7)/96);a=ease((x-222)/65)
  return {'chest':1-u,'hip':u*(1-v),'hem0':v*(1-a),'hem1':v*a}
 def leg(x,y):
  a=ease((x-243)/25);u=ease((y-h-15)/46);v=ease((y-(h+492)/2+16)/31);w=ease((y-455)/27)
  q={'hip':1-u}
  for j,z in enumerate([1-a,a]):
   q['thigh'+str(j)]=u*z*(1-v);q['knee'+str(j)]=u*z*v*(1-w);q['foot'+str(j)]=u*z*v*w
  return q
 p('legs','hip',('143 400 246 392 290 413 326 462 370 481 376 512 120 512' if i==6 else '140 365 391 365 393 512 140 512' if i>=7 else None),4,blend=leg)
 if i>=6:
  shape=['184 327 227 307 269 338 286 404 212 408','211 264 274 262 292 356 212 359','216 275 271 267 286 329 202 332','219 255 278 245 298 317 220 336'][i-6]
  if i!=6:p('lining','chest',shape,0,blend=trunk,art=r.art)
  else:
   r.patch('tunic','chest','danh2',(-43,3),'217 360 254 361 266 400 220 397')
   r.patch('upper','chest','dung1',(1,18),'216 307 268 312 279 351 232 343')
 hem=[459,455,458,458,439,390,409,455,459,393][i]
 cut=f'110 {n-46} 400 {n-46} 400 {hem} 248 {hem+4} 110 {hem}'
 if i in (5,9):cut='196 228 302 220 312 330 387 412 340 451 298 405 255 383 224 381 185 441 151 417 198 325'
 if i==9:cut='209 238 300 226 311 326 395 406 361 442 297 402 249 384 217 384 188 444 164 419 192 335'
 if i==6:cut='176 292 302 291 301 397 281 414 225 423 178 449 139 422 183 383'
 p('coat','hip',cut,10,blend=trunk)
 if tail:p('hair','locks',tail,4,blend=gradient('locks','ends',n-6,n+123))
 for j,shape in enumerate([left,right]):
  if not shape:continue
  s=str(j)
  def arm(x,y,s=s):
   a=ease((y-n-29)/47);v=ease((y-n-76)/26)
   if i in [7,8,9] and (i==7 or s=='0'):a=ease((231-x)/41);v=ease((205-x)/21)
   if i==3 and s=='0':a=v=1
   return {'arm'+s:1-a,'elbow'+s:a*(1-v),'hand'+s:a*v}
  p('sleeve'+s,'arm'+s,shape,5,blend=arm)
 if i==6:
  b('spear','chest',240,372)
  p('lance','spear','19 181 134 210 154 287 152 302 178 328 192 327 203 340 201 348 275 399 286 394 301 407 300 416 380 469 380 488 330 473 290 419 278 416 272 413 268 404 195 359 189 358 178 349 176 340 129 308 118 331 30 300',2)
 if i==7:
  p('aura','hand1','140 272 199 277 199 331 143 339',2)
  r.patch('palmStrike','arm1','danh2',(-13,14),'117 232 148 245 156 269 186 292 215 293 232 289 244 299 250 324 211 329 188 353 176 347 157 318 101 335 48 286 38 215 130 213')
 if i==6:
  r.patch('thrust','spear','danh2',(0,7),'0 240 143 278 165 339 195 344 227 341 250 339 274 336 290 339 298 354 285 368 244 368 223 365 172 366 149 397 0 398')
 if i==8:
  b('muzzle','hand0',164,246)
  p('ember','muzzle','133 187 181 186 186 247 181 262 149 265 133 252',2)
 if i==7:b('muzzle','arm1',133,289)
 if i==2:p('beard','head','220 215 260 212 257 246 234 307 228 288 237 261 214 249',1,blend=gradient('head','belt',250,318))
 p('face','head',face,5)
 if i==2:p('touch','hand0','196 275 209 259 224 250 238 255 232 272 212 298',2)
 if i>=6:
  j=i-6
  X,Y=[(186,281),(232,225),(233,206),(235,201)][j]
  a=np.array(Image.open(r.src/'nam1.png').convert('RGBA'))
  x,y,t,dx,dy=[(304,354,44,3,13),(273,385,75,4,3),(258,397,51,0,2),(279,378,45,2,0)][j]
  M=cv2.getRotationMatrix2D((x,y),t,1);M[:,2]+=[X-x+dx,Y-y+dy]
  art=cv2.warpAffine(a,M,(512,512))
  for o,(l,w) in enumerate([[(-10,22),(24,37)],[(-34,20),(0,42)],[(-33,23),(9,39)],[(-37,21),(7,39)]][j]):
   u=X+l;v=Y-9
   p('lid'+str(o),'head',f'{u} {v} {u+w} {v} {u+w} {v+19} {u} {v+19}',0,art=art)
 # Keep only skin connected to each cut, excluding hidden edges of other parts.
 if i>=6:
  occupied=np.zeros((512,512),'uint8')
  for k,_,m,_,_,_,art in reversed(r.parts):
   if art is not None:continue
   visible=(m>0)&(occupied==0)&(r.art[:,:,3]>0)
   occupied|=m
   _,lab,stats,_=cv2.connectedComponentsWithStats(visible.astype('uint8'))
   if k not in ('face','hair','legs','lance'):
    m[(stats[:,4][lab]<95)&visible]=0
   if k=="legs" and i==9:m[(stats[:,4][lab]<950)&visible]=0
   if k=="legs" and i==6:m[(stats[:,4][lab]<1300)&visible]=0
   if k=='hair' and i==6:m[310:]=0
 r.bake()
 if i>=6:
  for sl in r.rig['slots']:
   if sl['name'] in ['lid0','lid1','thrust','palmStrike']:sl.pop('attachment')
def moves_all(r):
 i=r.num
 def rest(u):
  t=math.tau*u;v=math.sin(t);a=1-math.cos(t);q=.9+.18*(i%4)
  f=dict(chest=(.31*v,.34*v,-1.65*a*q),head=-.82*v,locks=.8*v,ends=1.25*a-.9*v,arm0=-.64*v,arm1=.52*v,elbow0=.51*a,elbow1=-.36*a,hem0=.47*v,hem1=-.35*a,belt=1.2*v)
  if i==6:f.update(spear=.65*v)
  if i==8:f.update(muzzle=(2*v,0,-1*a,1+.04*v,1+.05*a))
  if i==3:f['hand0']=(0,-.35*v,1.65*a*q)
  return f
 if i<6:sampled(r,'Idle',1.516667,rest);return
 c=i-6
 pre=dict(chest=6,head=-5,hip=(0,8,5),arm0=-8,arm1=-6,locks=-4,ends=-4,hem1=-2)
 blow=dict(chest=[-16,-10,-11,-17][c],head=[13,8,10,14][c],hip=(0,[-14,-9,-10,-14][c],[6,2,3,5][c]),arm1=6,ends=-6,locks=-2,hem1=-3,hem0=3)
 if i==6:
  pre.update(spear=(13,12,-7),arm1=-10)
  blow.update(spear=(14,-21,0),arm1=(12,-9,-6),elbow1=12,arm0=12)
 if i==7:
  pre.update(arm1=-12,elbow1=9)
  blow.update(arm1=(9,-6,-1),elbow1=(9,-12,0),hand1=-13)
 if i==8:
  pre.update(arm0=-7,muzzle=(0,0,-4,1.21,1.25))
  blow.update(arm0=(4,-8,-4),elbow0=(-10,-8,0),hand0=8,muzzle=(0,0,0,.3,.3),arm1=-3)
 if i==9:
  pre.update(arm0=-12)
  blow.update(arm0=(15,-10,-6),elbow0=(8,-5,-5),arm1=-3)
 def anchor(p):
  a,x,y,*_=unpack(p['hip'])
  for j in range(2):
   p['foot'+str(j)]=(0,-x,-y)
   p['knee'+str(j)]=(0,-x*.45,-y*.35)
   p['foot'+str(j)]=(0,-x-unpack(p['knee'+str(j)])[1],-y*.65)
  return p
 for f in [pre,blow]:anchor(f)
 follow=dict(blow,chest=blow['chest']*.79,ends=-8,hem1=-4)
 if i==6:follow['spear']=(12,-16,-1)
 sampled(r,'Dung',.896667,rest)
 sampled(r,'Danh',.756667,interp((0,{}),(.235,pre),(.397,blow),(.52,follow),(.89,dict(chest=1.6,locks=2,ends=4,hem1=2)),(1,{})))
 hit=dict(chest=10,head=4,arm0=12,arm1=-9,locks=-8,ends=-9,hem1=4,hem0=-3)
 sampled(r,'Trung',.376667,interp((0,{}),(.3,hit),(.75,dict(chest=-2,ends=4)),(1,{})))
 def fall(u):
  h=layout[i][0];t=ease((u-.15)/.85);a=ease((u-.28)/.72);b=math.sin(math.pi*t);ang=[84,86,88,88][c]*a
  rad=math.radians(ang)
  dh=(504-h)*(1-math.cos(rad))-[84,70,94,114][c]*a
  f=dict(hip=(ang,-[20,57,66,53][c]*a,dh),chest=10*b-4*a,head=-11*b-5*a,locks=4*b+([2,0,14,9][c])*a,ends=([0,0,13,16][c])*a,arm0=6*b+3*a,arm1=-4*b-3*a,hem1=-5*b,hem0=3*b)
  for j in range(2):
   f['thigh'+str(j)]=9*b+([-20,21] if i==6 else [-5,5])[j]*a;f['knee'+str(j)]=-17*b-8*a
   f['foot'+str(j)]=6*b+[4,-4][j]*a
  if i==6:f['spear']=(-27*b-109*a,46*a,16*a)
  if i==8:f['muzzle']=(0,0,0,1-.99*t,1-.99*t)
  return f
 sampled(r,'Nga',.366667,fall)
 sampled(r,'Nam',1.216667,lambda u:dict(fall(1),chest=(-4,0,-1.25*(1-math.cos(math.tau*u)))))
 sampled(r,'Day',.716667,lambda u:dict(fall(1-u),head=fall(1-u)['head']-10*math.sin(math.pi*u)**2))
 for name,anim in r.anim.items():
  blink={'Trung':[(0,0),(.05,1),(.25,0)],'Nga':[(0,0),(.08,1)],'Nam':[(0,1)],'Day':[(0,1),(.32,0)]}.get(name,[(0,0)])
  anim['slots']={'lid'+str(o):{'attachment':[dict(time=t,name='lid'+str(o) if v else None) for t,v in blink]} for o in range(2)}
  if i in (6,7):
   slots=anim['slots']
   for slot in (['sleeve0','sleeve1','lance','thrust'] if i==6 else ['aura','sleeve1','palmStrike']):
    visible=slot not in ['thrust','palmStrike']
    times=[(0,visible),(.245,not visible),(.46,visible)] if name=='Danh' else [(0,visible)]
    slots[slot]={'attachment':[dict(time=t,name=slot if v else None) for t,v in times]}
if __name__=='__main__':
 import sys
 for i in (map(int,sys.argv[1:]) if sys.argv[1:] else range(10)):
  r=Body(i);setup(r);moves_all(r);r.save()
