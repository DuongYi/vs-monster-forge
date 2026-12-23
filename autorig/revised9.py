import motion789 as motion
from wave7_v2 import *
D=ROOT.parent/'workspace/autorig/batch9-v2'
names={'60':'Nhạn Lạc Thiên','62':'Hạt Sơn','63':'Thiết Hộ Pháp'}
def run(n):
 i=list(names).index(n);E,S,K=[n==x for x in names]
 d=D.parent/'fix789'/n;d.mkdir(exist_ok=True,parents=True)
 folder=next(p for p in (ROOT.parent.parent/'.wt-mua3/Assets/Boss/BossStory').glob(n+' *') if p.is_dir())
 ref=Image.open(folder/'dung1.png').convert('RGBA')
 kit=Image.open(ROOT/'nine.png').convert('RGBA')
 cells=cv2.connectedComponentsWithStats((np.asarray(kit)[:,:,3]>150).astype('uint8'))[2]
 extra={}
 for x,y,w,h,z in cells[1:]:
  if (y+h//2)//418==i:extra[['tube','palm','boot','body'][(x+w//2)//314]]=kit.crop((x,y,x+w,y+h))
 kit2=Image.open(ROOT/'nineV2.png').convert('RGBA')
 for x,y,w,h,z in cv2.connectedComponentsWithStats((np.asarray(kit2)[:,:,3]>140).astype('uint8'))[2][1:]:
  if z>5000 and (y+h//2)//418==i:extra[['closed','flat','push'][(x+w//2)//418]]=kit2.crop((x,y,x+w,y+h))
 bones=[dict(name='root')];slots=[];skin={};imgs={};rest={'root':0j}
 out=dict(skeleton=dict(hash='batch9-'+n,spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations={})
 def b(k,p,x,y):
  rest[k]=complex(x,-y);bones.append(dict(name=k,parent=p));return k
 def part(k,bone,shape=None,src=None,dims=None):
  if shape:
   mask=Image.new('L',ref.size);ImageDraw.Draw(mask).polygon(list(map(int,shape.split())),fill=255)
   mask=Image.fromarray(np.minimum(np.asarray(mask),np.asarray(ref)[:,:,3]));l,t,r,bot=mask.getbbox()
   im=ref.crop((l,t,r,bot));im.putalpha(mask.crop((l,t,r,bot)))
   w,h=im.size;L=l-rest[bone].real;T=-t-rest[bone].imag;imgs[k]=im
  else:
   w,h,dx,dy=dims;L=-dx*w;T=dy*h
   if src in extra:imgs[k]=extra[src];src=None
  slots.append(dict(name=k,bone=bone,attachment=k))
  a=dict(type='mesh',vertices=[L,T,L+w,T,L+w,T-h,L,T-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],width=w,height=h,hull=0)
  if src:a['path']=src
  skin[k]={k:a}
 def sprite(k,p,x,y,poly):
  b(k,p,x,y);part(k,k,poly)
 def fill(k,p,src,*dims):part(k,p,src=src,dims=dims)
 def variant(slot,key,*dims):
  w,h,px,py=dims;L=-w*px;T=h*py
  imgs[key]=extra[key]
  skin[slot][key]=dict(type='mesh',vertices=[L,T,L+w,T,L+w,T-h,L,T-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],width=w,height=h,hull=0)
 cx,cy=[(289,319),(297,328),(265,330)][i]
 b('hip','root',cx,cy);b('chest','hip',cx,cy-29)
 if E:
  sprite('wingFar','chest',319,241,'303 143 476 153 453 225 382 300 350 316 308 267')
  sprite('wing','chest',196,234,'0 74 196 96 215 221 161 301 135 351 118 388 95 431 20 435')
  sprite('hair','chest',228,196,'138 319 130 259 195 224 218 162 254 185 238 240 191 277 175 327')
 if S:
  pts=[(206,313),(139,283),(106,242),(97,194),(116,147),(147,120),(181,116),(211,143),(201,190)]
  for j,(x,y) in enumerate(pts):b('tail'+str(j),'hip' if not j else 'tail'+str(j-1),x,y)
  part('tail','tail0','30 74 212 87 230 116 224 210 168 206 142 232 166 268 193 277 157 319 126 316 80 312')
  sprite('hair','chest',256,174,'156 257 205 221 230 190 250 130 286 211 224 244 187 266 173 279')
 if K:sprite('cape','hip',241,333,'130 413 200 371 211 303 263 346 216 415 136 470')
 b('inner','hip',cx,cy);fill('under','inner','body',170,188,.5,.45)
 legs=[[(232,469),(320,469)],[(207,469),(344,469)],[(203,466),(320,466)]][i]
 for j,(x,y) in enumerate(legs):
  a=str(j);b('thigh'+a,'hip',x+(12 if not j else -12),cy+26);b('shin'+a,'thigh'+a,x,408);b('foot'+a,'shin'+a,x,y)
  fill('leg'+a,'thigh'+a,'boot',64,98,.32,.13)
  fill('calf'+a,'shin'+a,'boot',64,87,.32,.12)
  fill('sole'+a,'foot'+a,'boot',73,67,.32,(67-(493-y))/67)
  h=53 if not K else 58
  variant('sole'+a,'flat',66 if not K else 74,h,.32,1-(493-y)/h)
  variant('sole'+a,'push',65 if not K else 71,h+10,.39,.52)
  for k in ['leg','calf']:skin[k+a][k+a]['uvs']=[0,0,.62,0,.62,.63,0,.63]
 def arm(j,pts):
  a=str(j);p='chest'
  for k,(x,y) in zip(['arm','fore','hand'],pts):p=b(k+a,p,x,y)
  fill('upper'+a,'arm'+a,'tube',66,95,.57,.24)
  fill('lower'+a,'fore'+a,'palm',50,72,.46,.28)
 arms=[ [[(231,252),(216,304),(227,340)],[(320,254),(337,301),(352,326)]], [[(245,254),(213,289),(213,320)],[(338,271),(355,317),(380,302)]], [[(187,254),(160,292),(142,327)],[(322,246),(353,290),(373,322)]] ][i]
 if not K:
  arm(1,arms[1])
  if E:
   part('farSleeve','fore1','313 263 357 307 348 330 355 349 344 379 319 319')
   sprite('weapon','hand1',363,329,'335 344 375 303 388 295 469 232 474 311 394 327 382 326 339 350')
   part('fingers','hand1','348 315 363 312 379 323 369 339 353 343 347 337')
  else:
   part('farSleeve','fore1','320 308 346 288 377 293 376 312 426 388 414 409 350 384')
   part('fingers','hand1','375 298 403 255 450 271 438 341 395 310 375 313')
 front=[
 ('184 409 265 312 292 317 248 432 164 455',None,'294 312 321 319 327 426 294 439'),
 ('133 445 226 365 282 328 220 451',None,'309 321 335 336 359 431 317 440'),
 ('205 371 240 325 275 335 260 416 236 450 207 428',None,'289 340 329 370 361 449 316 405')][i]
 sprite('rearFold','hip',cx+23,cy,['293 310 328 322 395 418 396 444 355 424 352 450 309 421','285 334 320 322 373 378 411 472 382 480 354 422 285 450','252 327 310 341 338 389 277 465 242 453'][i])
 sprite('lining','hip',cx,cy,['249 318 315 320 297 474 253 459 226 423','261 321 310 312 340 448 293 480 228 472','214 326 298 329 301 438 259 475 194 399'][i])
 sprite('front','hip',cx+10,cy,front[2])
 sprite('skirt','hip',cx-18,cy,front[0])
 part('chest','chest',['199 245 247 214 307 200 327 258 321 316 261 332 212 305','220 225 264 211 316 220 357 246 337 280 329 325 249 327 235 283','184 239 215 217 302 211 334 267 345 327 313 348 255 329 199 341 204 299'][i])
 sprite('pendant','hip',*[ (307,320,'293 305 319 304 318 389 302 399 299 338'),(283,322,'267 318 299 318 278 376 246 384 244 348'),(285,319,'274 313 295 315 313 401 268 413 266 365')][i])
 sprite('head','chest',*[(271,219,'192 42 337 53 370 176 343 201 343 247 305 237 260 218 217 181'),(289,228,'212 32 367 36 396 196 370 232 387 263 359 267 337 233 319 249 278 215 247 194'),(265,231,'120 80 311 64 329 213 287 242 237 236 199 214 153 234 113 190')][i])
 variant('head','closed',*[(176,182,.53,.866),(166,197,.49,.88),(183,152,.656,.9)][i])
 if K:
  arm(1,arms[1])
  sprite('guard','arm1',326,242,'290 260 309 230 361 187 401 190 420 247 321 284')
  sprite('shield','hand1',379,320,'313 218 383 175 440 248 460 465 430 476 364 445 344 337 338 260')
 arm(0,arms[0])
 if E:
  part('sleeve','arm0','112 450 101 406 164 350 194 288 226 258 257 268 246 330 214 343 214 365 145 432')
  part('cap','arm0','195 278 208 242 247 228 282 270 252 264 227 276')
  part('hand','hand0','209 335 234 330 247 350 236 367 215 361')
 if S:
  part('sleeve','arm0','81 374 143 328 183 283 211 266 242 234 268 264 245 297 220 304 205 357 165 405 86 462 67 435')
  part('hand','hand0','200 319 235 300 256 305 263 350 214 355')
 if K:
  part('cap','arm0','150 284 178 234 213 221 224 257 190 303')
  part('cuff','fore0','116 321 143 277 166 278 186 297 155 340')
  sprite('handle','hand0',142,330,'85 365 123 335 138 345 102 386 82 379')
  # Extend the leather-wrapped grip behind the fingers.
  a=skin['handle']['handle'];a['vertices']=[v+[6,6,16,5,0,0,0,0][ii] for ii,v in enumerate(a['vertices'])]
  part('hand','hand0','122 330 138 310 168 324 151 350 122 347')
  variant('hand','palm',48,53,.48,.23)
  # One physical pivot per link, with each mesh overlapping the next eyelet.
  for h in range(4):
   k='link'+str(h);sprite(k,'handle' if not h else 'link'+str(h-1),95,371,'82 378 91 366 103 366 105 380 91 395 79 399')
   mesh=skin[k][k]
   mesh['vertices']=[u for x,y in zip(mesh['vertices'][::2],mesh['vertices'][1::2]) for u in ((complex(x,y)*rot(20)*.72).real,(complex(x,y)*rot(20)*.72).imag)]
  sprite('flail','link3',86,402,'44 425 79 393 111 394 124 427 133 452 134 500 57 500')
  alpha=np.asarray(imgs['flail'])[:,:,3]
  hull=cv2.convexHull(cv2.findNonZero((alpha>80).astype('uint8'))).reshape(-1,2)
  x0,y0=skin['flail']['flail']['vertices'][:2]
  edge=hull[:,0]+x0+1j*(y0-hull[:,1])
 for j in range(12):
  k=b('fx_'+str(j),'root',0,0);fill(k,k,'ring' if j<3 else 'slash' if j<6 else 'spark',1,1,.5,.5)
 page=Image.new('RGBA',(2048,2048));x=y=4;row=0
 atlas='rig.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
 for k,im in sorted(imgs.items(),key=lambda kv:-kv[1].height):
  w,h=im.size
  if x+w>2044:x=4;y+=row+6;row=0
  assert y+h<2048
  page.paste(im,(x,y));atlas+=f'{k}\nbounds:{x},{y},{w},{h}\n';x+=w+6;row=max(row,h)
 page.save(d/'rig.png')
 fx=D.parent/'batch7-v2'/['Ung','Soi','Ho'][i];shutil.copyfile(fx/'fx.png',d/'fx.png')
 atlas+='\nfx.png'+(fx/'rig.atlas.txt').read_text().split('fx.png')[1].split('reference.png')[0]
 (d/'rig.atlas.txt').write_text(atlas)
 parents={v['name']:v.get('parent') for v in bones}
 if S:
  # Skin the curved tail to successive joints by projection onto its rest centreline.
  q=skin['tail']['tail'];l,t,r,_,_,bot,*_=q['vertices'];vs=[];uv=[];tri=[]
  path=[rest['tail'+str(j)] for j in range(9)]
  for y in range(31):
   for x in range(21):
    u=x/20;v=y/30;uv.extend((u,v));pt=path[0]+complex(l+(r-l)*u,t+(bot-t)*v)
    opts=[]
    for j,(a,c) in enumerate(zip(path,path[1:])):
     m=max(0,min(1,((pt-a)/(c-a)).real));opts.append((abs(pt-a-(c-a)*m),j,m))
    _,j,m=min(opts);vs.append(2)
    for ix,weight in [(j,1-m),(j+1,m)]:
     z=pt-path[ix];vs.extend((list(rest).index('tail'+str(ix)),z.real,z.imag,weight))
    if x*y:
     a=y*21+x;tri.extend((a-22,a-21,a,a,a-1,a-22))
  q.update(vertices=vs,uvs=uv,triangles=tri)
 qa={}
 for action,N in dict(Idle=110,Move=[64,58,72][i],Attack_1=54,Attack_2=60,Skill1=84,Skill2=84,Skill3=84,Skill4=84,Die=108).items():
  walk=action=='Move';idle=action=='Idle';dead=action=='Die';on=not(walk or idle or dead)
  m=int(action[-1])-1+(2 if action.startswith('Skill') else 0) if on else 0
  hit=40 if m>=2 else 23+m*4;anim=dict(bones={},slots={})
  for f in range(N+1):
   P={'root':(0j,0)};time=f/50;t=tau*f/N
   def put(k,z,a=0,scale=None):
    parent=parents[k];o,B=P[parent];delta=(z-o)*rot(-B)
    P[k]=(z,a)
    tr=anim['bones'].setdefault(k,dict(translate=[],rotate=[]))
    tr['translate'].append(dict(time=time,x=round(delta.real,4),y=round(delta.imag,4)))
    tr['rotate'].append(dict(time=time,value=round(a-B,4)))
    if scale:tr.setdefault('scale',[]).append(dict(time=time,x=scale[0],y=scale[1]))
   def at(k):
    p=parents[k];o,A=P[p];return o+(rest[k]-rest[p])*rot(A)
   def follow(k,a=0):put(k,at(k),P[parents[k]][1]+a)
   def ease(a,b):return smooth((f-a)/(b-a))
   def pulse(a,b,c,d):return ease(a,b)-ease(c,d)
   wind=pulse(0,hit-12,hit-9,hit+1)*on
   strike=pulse(hit-10,hit,hit+5,N-3)*on
   trail=pulse(hit-6,hit+4,hit+10,N)*on
   landAt=[29,32,26][i];impactAt=[61,65,55][i];knee=ease(6,landAt)*dead;fall=ease(landAt+3,impactAt)*dead;shock=pulse(0,6,8,21)*dead
   def swap(k,seq):anim['slots'][k]=dict(attachment=[dict(time=fr/50,name=nm) for fr,nm in seq])
   if dead and f==0:
    swap('head',[(0,'head'),([16,20,27][i],'closed')])

   breath=sin(t)*idle;step=cos(t)*walk;bob=-[3.4,3,4][i]*cos(2*t-.54)*walk
   jump=[[0,0,16,65,0,90],[0,0,0,32,0,26],[0,0,0,0,0,74]][i][m]*wind
   lean=1.1*breath+(-2+.65*cos(2*t))*walk+12*wind-[17,10,21,26,2,13][m]*strike+14*shock-24*knee-62*fall
   advance=[42,17,52,71,0,30][m]*strike-24*wind-29*shock
   hip=complex(advance-32*knee+16*fall,493-cy+bob-10*wind-11*strike+jump)
   if dead:
    peak=[104,100,98][i]
    hip=complex(hip.real+17*fall,hip.imag*(1-knee)+peak*knee+(64-peak)*fall+5*pulse(impactAt,impactAt+4,impactAt+4,impactAt+13))
    lean+=6*pulse(impactAt,impactAt+4,impactAt+5,impactAt+13)
   if on:
    hip=complex(hip.real*.79,hip.imag-7*strike-3*wind)
   put('hip',hip,-83*fall);put('chest',at('chest')+1j*(3*breath+11*fall),lean)
   put('inner',hip,-83*fall,(1-.51*fall,1-.37*knee))
   put('head',at('head')+1j*(9*fall+.9*breath),lean*.82-7*knee-8*strike-16*fall-9*dead*pulse(11,26,32,52)+4*shock)
   drag=-6*step+6*wind-12*trail+1.3*breath
   for j,k in enumerate(['lining','rearFold','skirt','front','pendant']):
    put(k,at(k),drag*[.3,.9,1,.6,1.3][j]-80*fall,(1-.48*fall,1-.31*knee))
   if not K:follow('hair',drag*.6)
   if E:
    beat=5*breath+6*walk*sin(t-.6)+[14,33,40,48,62,69][m]*wind-21*strike
    for j,k in enumerate(['wing','wingFar']):
     put(k,at(k)+(30j if k=="wingFar" else -37j)*fall,lean*.34+beat*(1 if j else -1)-[54,31][j]*knee+7*fall,(1-.29*fall,1-.33*knee))
   if S:
    for j in range(9):
     u=j/8
     a=(2.7*idle+5*walk)*sin(t-u*2)+[13,15,18,15,16,19][m]*wind*(1-u*.6)-[55,21,30,71,12,45][m]*strike*(1-u*.84)
     if m in [0,3]:
      whip=pulse(hit-14+j*.48,hit-3+j*.375,hit+4+j*.5,N-4+j*.5) if on else 0
      a=a*(1-whip)+whip*[-89,-113,-94,-75,-52,-29,-18,-40,-42][j]
     a+=(-24+u*31)*knee+93*fall+5*shock*sin(j)
     z=at('tail'+str(j))
     put('tail'+str(j),z,a)
   if K:follow('cape',drag+12*wind)
   for j,(x,y) in enumerate(legs):
    a=str(j);u=(f/N+j*.5)%1
    top=hip+rest['thigh'+a]-rest['hip']
    L=(y-cy-26)/2+5
    step=pulse(hit-15,hit-2,hit+7,N-3) if on and j else 0
    toe=-11*strike*(not j)-7*sin(tau*step)
    height=493-y
    foot=complex(x-cx+35*step,height+jump+15*sin(pi*step)**2+motion.sole(toe,13,32,height))
    if walk:
     foot,toe=motion.gait(u,[94,88,91][i],height,[19,17,16][i])
     foot+=(-10 if not j else 10)-5
     top=hip+complex(-18 if not j else 18,-17)
     L=hypot(y-cy-17+3,[51,48,51][i])*.5
     anim['slots']['sole'+a]=dict(attachment=[dict(time=0,name='flat')])
    if dead:
     top=hip+(rest['thigh'+a]-rest['hip'])*(1-knee)+complex(21 if j else -21,-8)*knee
     kneePos,foot,toe=motion.fold(top,foot,L,j,knee,fall,height)
    else:kneePos,foot=motion.solve(top,foot,L)
    put('thigh'+a,top,angle(kneePos-top));put('shin'+a,kneePos,angle(foot-kneePos));put('foot'+a,foot,toe)
   heavy=K and on and m in (0,3,5)
   if heavy:
    # Clockwise arc. Avoid angle wrapping and reversing the wrist on recovery.
    def curve(keys,x):
     for (l,p),(r,q) in zip(keys,keys[1:]):
      if x<=r:
       idx=keys.index((l,p))
       def tangent(j):
        if j in (0,len(keys)-1):return 0
        a,b,c=keys[j-1:j+2];v=(b[1]-a[1])/(b[0]-a[0]);w=(c[1]-b[1])/(c[0]-b[0])
        return 2*v*w/(v+w) if v*w>0 else 0
       u=(x-l)/(r-l)
       return p+(q-p)*smooth(u)+(r-l)*u*(1-u)*((1-u)*tangent(idx)-u*tangent(idx+1))
     return keys[-1][1]
    prep=hit-(16 if m==3 else 14)
    def sweep(peak,up,contact,over,back,x=f):
     return curve([(0,0),(prep,peak),(hit-7,up),(hit,contact),(hit+6,over),(N-9,back),(N,-360)],x)
   for j in (1,0):
    a=str(j);arm='arm'+a;fore='fore'+a;hand='hand'+a
    A=(3*breath+17*step)*(1 if j else -1);B=-A*.46
    if E:
     A+=([-23,21,-42,55,46,42][m] if j else [14,-24,28,-30,47,62][m])*wind+([73,28,68,38,53,40][m] if j else [-17,71,-18,-23,61,54][m])*strike
     B+=((23 if j else -13)*wind+(22 if j else 9)*strike)
    if S:
     A+=(-27 if j else 37)*wind+([18,61,72,22,4,85][m] if j else [-16,58,93,-22,12,80][m])*strike
     B+=24*wind+22*strike
    if K:
     A*=.45 if j else .7;B*=.5
     A+=([5,21,31,6,-9,27][m] if j else [-62,32,16,-97,-22,-78][m])*wind+([2,40,47,2,-21,13][m] if j else [109,51,-6,126,66,88][m])*strike
     B+=(-6 if j else -32)*wind+(4 if j else 17)*strike
    A=A*(1-knee)+(-16+21*j)*knee;B=B*(1-knee)+(-9 if j else 11)*pulse(landAt-4,landAt+6,landAt+8,impactAt)*dead
    z=at(arm)+complex(-17*fall,((61 if S else 45) if j else 18)*fall)
    if heavy and not j:
     shoulder=sweep(-58,-145,-235,-259,-369)
     elbow=curve([(0,0),(prep,-43),(hit-7,-35),(hit,-16),(hit+6,-13),(N-9,17),(N,0)],f)
     put(arm,z+strike*(22-9j),shoulder)
     follow(fore,elbow);follow(hand,-.38*elbow)
     continue
    put(arm,z,lean*(1-fall)+A+((-2 if K else -39)+76*j)*fall)
    follow(fore,B);follow(hand,-.35*B)
   if E:follow('weapon',-26*wind-[54,12,39,67,4,33][m]*strike-26*fall)
   if K:
    follow('guard',-P['arm1'][1]*.8)
    z=at('shield');put('shield',complex(z.real+40*fall,max(z.imag*(1-fall),150-84*fall)),lean*.22+11*wind-14*strike-71*fall)
    # Handle pivot is local to the closed fist. Solve the chain forward, never clamp individual joints.
    grip=at('handle')
    H=P['hand0'][1]+44*fall-15-12*walk*sin(t-.3)
    if heavy:H=sweep(-64,-151,-238,-223,-360)-15
    drop=ease(18,38)*dead
    if dead and f==0:swap('hand',[(0,'hand'),(18,'palm')])
    H=H*(1-drop)-44*drop
    put('handle',grip*(1-drop)+complex(-101,22+6*pulse(38,42,42,49))*drop,H)
    tip=at('link0')
    def arc(h):
     if heavy:
      delay=h*.39
      return curve([(0,-37),(prep+delay,-66),(hit-9+delay,-159),(hit-1+delay*.55,-283),(hit+4+delay,-332),(hit+12+delay,-410),(N-7,-398),(N,-397)],f)
     return -37+4*breath-13*walk*sin(t-.65-.22*h)+(-35*wind+42*trail)*(1-.07*h)
    # Settle toward the outside of the body if the hanging hook would intersect the floor.
    angles=[arc(h)*(1-drop)-97*drop for h in range(5)]
    def clearance(offset):
     z=tip-sum(14j*rot(a-offset) for a in angles[:4])
     return z.imag+(edge*rot(angles[-1]+8-offset)).imag.min()
    # Ease out before touching the ground, rather than snapping between contact branches.
    limit=88*smooth((202-tip.imag)/118)
    offset=max(0,limit+max(a if a>-180 else a+360 for a in angles)) if not heavy else max(0,limit-37)*(1-ease(0,prep)+ease(hit+3,hit+11))+30*pulse(hit+4,hit+9,hit+9,hit+13)
    offset*=1-drop
    if clearance(offset)<1:
     hi=offset+110
     for _ in range(12):
      mid=(offset+hi)/2
      if clearance(mid)<1:offset=mid
      else:hi=mid
     offset=hi
    assert clearance(offset)>=.9,(action,f,clearance(offset))
    z=tip
    for h in range(4):
     a=angles[h]-offset
     put('link'+str(h),z,a);z-=14j*rot(a)
    put('flail',z,angles[4]+8-offset)
   for j in range(12):
    k='fx_'+str(j);q=ease(hit,hit+20)*on;burst=pulse(hit-4,hit+1,hit+5,hit+17)*on
    center=P[('weapon' if E else 'tail8' if S and m in [0,3] else 'shield' if K and m in [1,2,4] else 'flail' if K else 'hand1')][0]
    center+=complex(54,19)
    if S and m in [0,3]:center=P['tail8'][0]+12
    if m in [4,5]:center=hip+complex(20 if m==4 else 166,45 if m==4 else 85)
    if heavy:
     center=P['flail'][0]+rot(P['flail'][1])*(6-26j)
     if f==hit:contact=center
     if f>hit:center=contact
    if j<3:
     v=sin(pi*ease(hit+3*j,hit+21+3*j))*on*(.65 if m>=2 else .24)*(j==0 or m>=2)
     w=38+238*q;h=w*[.55,.84,.38,.22,.96,.54][m];p=center+39*q+12j*j;A=0
    elif j<6:
     A=[-27,26,-45,-61,0,19][m]+(j-4)*14;v=burst*.71*(m!=4)*(0 if S and m in [0,2,3] else 1);w=153;h=183;p=center+complex(16*(j-4),0)
    else:
     A=(j-6)*60+17*m;w=41 if E else 26;h=10;p=center+rot(A)*(24+97*q);v=burst
     if S and m!=4:
      A=55*(j-8.5)/3;w=47;h=15;p=center+rot(A)*(23+155*q)+1j*(35*sin(q*pi)-60*q*q)
     if E and m in (2,5):
      A=(j-8.5)*12-(74 if m==5 else 5);w=68;p=center+rot(A)*(32+196*q)+(154j if m==5 else 0)
     if K and m in (2,5):
      A=18+(j-6)*28;w=65;h=17;p=center+rot(A)*(22+125*q)
    put(k,p,A,(w,h));anim['slots'].setdefault(k,dict(alpha=[]))['alpha'].append(dict(time=time,value=v))
   assert len(P)==len(bones)
   if dead:motion.drape(out,anim,P,time)
  def split(data,a,h):
   if isinstance(data,dict):return {k:split(v,a,h) for k,v in data.items()}
   return [dict(v,time=round(v['time']-a/50,4)) for v in data if a<=round(v['time']*50)<=h]
  for k,a,h in ([(action,0,N)] if m<2 else [('S'+action[-1]+'_Gong',0,28),('S'+action[-1]+'_Tung',28,N)]):
   out['animations'][k]=split(anim,a,h);qa[k]=dict(duration=(h-a)/50,loop=walk or idle,mode='spine')
 import hashlib
 obj=out
 obj['skeleton']['hash']=hashlib.sha256(json.dumps(obj['animations']).encode()).hexdigest()[:24]
 (d/'rig.json').write_text(json.dumps(out,separators=(',',':')))
 only=set(sys.argv[2:]) or None
 if only and not (d/'qa.json').exists():(d/'qa.json').write_text('{}')
 for k in (only or qa):shutil.rmtree(d/k,ignore_errors=True)
 render(d,d,qa,ss=2,camera=.69,only=only)
if __name__=='__main__':run(sys.argv[1])
