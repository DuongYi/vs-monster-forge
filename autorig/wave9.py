from wave7_v2 import *
D=ROOT.parent/'workspace/autorig/batch9'
names={'60':'Nhạn Lạc Thiên','62':'Hạt Sơn','63':'Thiết Hộ Pháp'}
def run(n):
 i=list(names).index(n);E,S,K=[n==x for x in names]
 d=D/n;d.mkdir(exist_ok=True,parents=True)
 folder=next(p for p in (ROOT.parent.parent/'.wt-mua3/Assets/Boss/BossStory').glob(n+' *') if p.is_dir())
 ref=Image.open(folder/'dung1.png').convert('RGBA')
 kit=Image.open(ROOT/'nine.png').convert('RGBA')
 cells=cv2.connectedComponentsWithStats((np.asarray(kit)[:,:,3]>150).astype('uint8'))[2]
 extra={}
 for x,y,w,h,z in cells[1:]:
  if (y+h//2)//418==i:extra[['tube','palm','boot','body'][(x+w//2)//314]]=kit.crop((x,y,x+w,y+h))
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
  sprite('handle','hand0',142,330,'85 365 139 320 166 318 165 339 102 386 82 379')
  part('hand','hand0','122 330 138 310 168 324 151 350 122 347')
  sprite('chain','handle',98,372,'73 407 85 371 108 366 103 384 89 408')
  sprite('flail','chain',86,402,'44 425 79 393 111 394 145 432 141 500 57 500')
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
   knee=ease(9,37)*dead;fall=ease(41,72)*dead;shock=pulse(0,10,12,30)*dead
   breath=sin(t)*idle;step=cos(t)*walk;bob=-3*sin(2*t)*walk
   jump=[[0,0,16,65,0,90],[0,0,0,32,0,26],[0,0,0,0,0,74]][i][m]*wind
   lean=1.1*breath+1.5*step+12*wind-[17,10,21,26,2,13][m]*strike+14*shock-24*knee-62*fall
   advance=[42,17,52,71,0,30][m]*strike-24*wind-29*shock
   hip=complex(advance-32*knee+16*fall,493-cy+bob-10*wind-11*strike+jump)
   hip+=1j*((91-hip.imag)*knee-25*fall+6*pulse(72,74,74,81)*dead)
   put('hip',hip,-83*fall);put('chest',at('chest')+1j*(3*breath+11*fall),lean)
   put('inner',hip,-83*fall,(1-.51*fall,1-.37*knee))
   put('head',at('head')+1j*(14*fall+.9*breath),lean*.82-7*knee-8*strike-16*fall)
   drag=-6*step+6*wind-12*trail+1.3*breath
   for j,k in enumerate(['lining','rearFold','skirt','front','pendant']):
    put(k,at(k),drag*[.3,.9,1,.6,1.3][j]-80*fall,(1-.69*fall,1-.45*knee))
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
      a=a*(1-strike)+strike*[-89,-127,-90,-75,-52,-24,-10,-45,-42][j]
     a+=(-24+u*31)*knee+93*fall+5*shock*sin(j)
     z=at('tail'+str(j))+(26+14j)*strike*(j==0);put('tail'+str(j),complex(z.real,max(z.imag,34)),a)
   if K:follow('cape',drag+12*wind)
   for j,(x,y) in enumerate(legs):
    a=str(j);u=(f/N+j*.5)%1;swing=smooth(max(0,2*u-1))
    lift=sin(pi*max(0,2*u-1))**2*walk
    reach=[84,72,90][i]
    dx=walk*reach*(.5-2*u if u<.5 else swing-.5)
    top=hip+rest['thigh'+a]-rest['hip']
    foot=complex(x-cx+dx+strike*(35 if j else -9)-15*wind*(not j),493-y+lift*24+jump)
    v=foot-top;L=(y-cy-26)/2+5
    if abs(v)>2*L-.15:top+=v*(1-(2*L-.15)/abs(v));v=foot-top
    kneePos=top+v*.5+1j*v/abs(v)*sqrt(max(0,L*L-abs(v)**2/4))
    kneePos=kneePos*(1-knee)+knee*(hip+complex(53-115*fall+18*j,44-hip.imag))
    foot=foot*(1-knee)+knee*(kneePos-L+6j)
    put('thigh'+a,top+9j*knee,angle(kneePos-top));put('shin'+a,kneePos,angle(foot-kneePos));put('foot'+a,foot,-17*lift+11*lift*swing-32*knee)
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
    A=A*(1-knee)+(-16+21*j)*knee;B=B*(1-knee)
    z=at(arm)+complex(-17*fall,((61 if S else 45) if j else 18)*fall)
    put(arm,z,lean*(1-fall)+A+((-2 if K else -39)+76*j)*fall)
    follow(fore,B);follow(hand,-.35*B)
   if E:follow('weapon',-26*wind-[54,12,39,67,4,33][m]*strike-26*fall)
   if K:
    follow('guard',-P['arm1'][1]*.8)
    z=at('shield');put('shield',complex(z.real+40*fall,max(z.imag*(1-fall),150-84*fall)),lean*.22+11*wind-14*strike-71*fall)
    follow('handle',-16*wind+10*strike+44*fall)
    z=at('chain');put('chain',complex(z.real,max(z.imag,112-65*knee)),6*breath-12*walk*sin(t-.5)-57*wind+81*trail-52*knee+98*fall)
    z=at('flail');put('flail',complex(z.real,max(z.imag,90-23*knee)),6*breath-10*step-52*wind+91*trail-84*knee+144*fall)
   for j in range(12):
    k='fx_'+str(j);q=ease(hit,hit+20)*on;burst=pulse(hit-4,hit+1,hit+5,hit+17)*on
    center=P[('weapon' if E else 'tail8' if S and m in [0,3] else 'shield' if K and m in [1,2,4] else 'flail' if K else 'hand1')][0]
    center+=complex(54,19)
    if S and m in [0,3]:center=P['tail8'][0]+12
    if m in [4,5]:center=hip+complex(20 if m==4 else 166,45 if m==4 else 85)
    if K and m==5:center=hip+128-98j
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
  def split(data,a,h):
   if isinstance(data,dict):return {k:split(v,a,h) for k,v in data.items()}
   return [dict(v,time=round(v['time']-a/50,4)) for v in data if a<=round(v['time']*50)<=h]
  for k,a,h in ([(action,0,N)] if m<2 else [('S'+action[-1]+'_Gong',0,28),('S'+action[-1]+'_Tung',28,N)]):
   out['animations'][k]=split(anim,a,h);qa[k]=dict(duration=(h-a)/50,loop=walk or idle,mode='spine')
 (d/'rig.json').write_text(json.dumps(out,separators=(',',':')))
 only=set(sys.argv[2:]) or None
 if only and not (d/'qa.json').exists():(d/'qa.json').write_text('{}')
 for k in (only or qa):shutil.rmtree(d/k,ignore_errors=True)
 render(d,d,qa,ss=2,camera=.69,only=only)
if __name__=='__main__':run(sys.argv[1])
