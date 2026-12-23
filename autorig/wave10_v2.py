from wave7_v2 import *
D=ROOT.parent/'workspace/autorig/batch10-v2'
names={'64':'Mạc Thiên Hành','65':'Địa Ma Lão Quỷ','65_2':'Ma Viêm Cự Nhân'}
def run(n):
 i=list(names).index(n);E,S,K=[n==x for x in names]
 d=D/n;d.mkdir(exist_ok=True,parents=True)
 folder=next(p for p in (ROOT.parent.parent/'.wt-mua3/Assets/Boss/BossStory').glob(n+' *') if p.is_dir())
 ref=Image.open(folder/'dung1.png').convert('RGBA')
 kit=Image.open(ROOT/'nine.png').convert('RGBA')
 cells=cv2.connectedComponentsWithStats((np.asarray(kit)[:,:,3]>150).astype('uint8'))[2]
 extra={}
 for x,y,w,h,z in cells[1:]:
  if (y+h//2)//418==(0 if S else i):extra[['tube','palm','boot','body'][(x+w//2)//314]]=kit.crop((x,y,x+w,y+h))
 kit2=Image.open(ROOT/'nineV2.png').convert('RGBA')
 for x,y,w,h,z in cv2.connectedComponentsWithStats((np.asarray(kit2)[:,:,3]>140).astype('uint8'))[2][1:]:
  if z>5000 and (y+h//2)//418==i:extra[['closed','flat','push'][(x+w//2)//418]]=kit2.crop((x,y,x+w,y+h))
 kit3=Image.open(ROOT/'ten.png').convert('RGBA')
 pix=np.asarray(kit3);_,groups,cells,_=cv2.connectedComponentsWithStats((pix[:,:,3]>128).astype('uint8'))
 for label,(x,y,w,h,z) in enumerate(cells[1:],1):
  if z>5000 and (y+h//2)//418==i:
   piece=kit3.crop((x,y,x+w,y+h));piece.putalpha(Image.fromarray(np.where(groups[y:y+h,x:x+w]==label,pix[y:y+h,x:x+w,3],0).astype('uint8')))
   extra[['closed','robe','supply'][(x+w//2)//418]]=piece
 atlasParts=Image.open(ROOT/'tenV2.png').convert('RGBA')
 for index,label in enumerate(('redHair','lining','lowSmoke','cloud')):
  x=index%2*627;y=index//2*627
  tile=atlasParts.crop((x,y,x+627,y+627));extra[label]=tile.crop(tile.getbbox())
 bones=[dict(name='root')];slots=[];skin={};imgs={};rest={'root':0j}
 out=dict(skeleton=dict(hash='batch10v2-'+n,spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations={})
 def b(k,p,x,y):
  rest[k]=complex(x,-y);bones.append(dict(name=k,parent=p));return k
 def part(k,bone,shape=None,src=None,dims=None):
  if shape:
   mask=Image.new('L',ref.size);ImageDraw.Draw(mask).polygon(list(map(int,shape.split())),fill=255)
   if S:
    g=ImageDraw.Draw(mask)
    if k in ('mane','head','chest','upper0','sleeve0','locks','rearFold','skirt'):
     g.polygon([(111,97),(195,65),(206,104),(162,148),(143,156),(183,219),(191,378),(200,493),(179,493),(159,290),(133,188)],fill=0)
    if k in ('head','mane','locks','chest','upper0','sleeve0'):
     g.rectangle((138,195,179,249),fill=0)
    if k in ('skirt','rearFold','front'):
     g.polygon([(118,401),(164,404),(183,424),(179,495),(119,495)],fill=0)
     g.rectangle((251,431,330,500),fill=0)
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
 cx,cy=[(250,313),(228,300),(264,359)][i]
 b('hip','root',cx,cy);b('chest','hip',cx,cy-54)
 if S:
  b('mane','chest',231,168);fill('mane','mane','redHair',214,203,.746,.32)
  b('locks','mane',141,222);fill('locks','locks','redHair',181,144,.36,.59)
 if K:
  sprite('mist','chest',220,228,'15 263 21 150 126 62 280 66 363 182 255 300 94 260 46 296')
  sprite('wisp','mist',144,190,'5 162 112 84 205 111 117 206 31 258')
  b('base','root',246,481);fill('base','base','cloud',311,302,.54,.97)
  b('curl','base',222,438);fill('curl','curl','lowSmoke',327,114,.5,.62)
  for j in range(3):
   k='fog'+str(j);fill(k,'curl','curl',185+30*j,54+13*j,.5,.5)
   a=skin[k][k];dx=(j-1)*62;dy=-25+j*9
   a['vertices']=[q+(dy if ix%2 else dx) for ix,q in enumerate(a['vertices'])]
  b('inner','hip',cx,cy);fill('under','inner','robe',345,307,.58,.66)
 else:
  b('inner','hip',cx,cy);fill('under','inner','robe',153 if E else 217,213,.5,.46)
  if E:
   skin['under']['under']['vertices']=[-72,98,72,98,72,-22,-72,-22]
   skin['under']['under']['uvs']=[0,0,1,0,1,.57,0,.57]
 legs=[[(197,469),(282,469)],[(153,469),(277,469)],[]][i]
 for j,(x,y) in enumerate(legs):
  a=str(j);b('thigh'+a,'hip',x+(12 if not j else -12),cy+26);b('shin'+a,'thigh'+a,x,408);b('foot'+a,'shin'+a,x,y)
  fill('leg'+a,'thigh'+a,'boot',36,85,.5,.12)
  fill('calf'+a,'shin'+a,'boot',34,74,.5,.12)
  part('sole'+a,'foot'+a,(['185 442 218 445 213 499 174 499 175 475','257 446 296 439 310 466 330 473 334 499 262 499'] if E else ['136 441 171 439 179 495 118 495','248 450 301 437 334 474 333 497 246 497'])[j])
  h=53 if not K else 58
  variant('sole'+a,'flat',66 if not K else 74,h,.32,1-(493-y)/h)
  variant('sole'+a,'push',65 if not K else 71,h+10,.39,.52)
  for k in ['leg','calf']:skin[k+a][k+a]['uvs']=[.08,.34,.52,.34,.52,.64,.08,.64]
 if E:
  b('rearFold','hip',246,314);fill('drape','rearFold','lining',193,129,.55,.018)
  skin['drape']['drape']['uvs']=[.35,0,.65,0,.65,1,.35,1]
  skin['drape']['drape']['vertices']=[-26,0,37,0,68,-128,-77,-128]
  sprite('front','hip',278,315,'274 316 291 310 320 374 340 427 286 446 281 392')
  sprite('skirt','hip',228,314,'138 419 179 374 228 317 252 314 217 442 155 433')
  part('chest','chest','183 217 267 206 308 225 301 265 292 321 212 323 206 271')
  sprite('pendant','hip',261,319,'253 316 268 315 270 341 269 366 282 408 254 410 258 370 250 366 251 337')
  sprite('arm0','chest',201,254,'161 286 197 237 232 265 215 307 219 329 204 352 155 327')
  sprite('cap','chest',212,246,'161 291 173 237 211 233 247 268 250 288 218 270')
  sprite('head','chest',248,222,'160 35 331 42 321 205 300 221 295 265 274 253 262 230 219 211 168 221')
  variant('head','closed',147,198,.545,.79)
  b('arm1','chest',292,259);b('fore1','arm1',324,300);b('hand1','fore1',327,266)
  fill('upper','arm1','supply',53,76,.43,.2)
  part('sleeve','fore1','291 300 309 264 341 254 366 270 344 348 300 323')
  part('fingers','hand1','303 246 316 203 339 204 343 256 334 271 319 272')
 if S:
  sprite('rearFold','hip',243,304,'176 343 249 296 295 316 331 386 342 471 154 466')
  sprite('skirt','hip',209,296,'79 453 128 331 189 283 222 289 190 402 143 409')
  sprite('front','hip',244,300,'208 285 260 289 307 356 333 412 279 411 265 382 273 442 214 444')
  part('chest','chest','164 196 226 166 314 217 311 271 266 294 232 311 169 262')
  sprite('pendant','hip',236,286,'205 267 259 274 267 390 235 398 219 340')
  b('arm1','chest',293,251);b('fore1','arm1',316,306);b('hand1','fore1',357,302)
  part('upper','arm1','271 237 307 226 332 282 341 307 320 351 278 322')
  part('sleeve','fore1','286 310 307 283 361 296 353 422 303 395')
  b('orb','hand1',389,274)
  sprite('plume','orb',392,255,'371 255 396 184 437 188 425 242 401 258')
  part('orb','orb','362 278 365 255 384 245 405 250 413 265 404 289 383 301 369 290')
  part('orbHand','hand1','341 300 358 294 360 269 376 271 366 283 383 298 395 294 388 271 408 288 403 259 425 265 426 292 393 317 341 319')
  sprite('head','chest',278,223,'169 179 188 119 239 73 337 54 393 195 359 224 346 269 309 238 261 213 235 190 202 178')
  variant('head','closed',218,210,.51,.7)
  sprite('strand','head',289,185,'269 190 310 175 295 228 275 283 288 313 264 296 264 236')
  b('arm0','chest',203,211);b('fore0','arm0',163,269);b('hand0','fore0',161,226)
  part('upper0','arm0','166 195 202 182 234 202 216 249 180 271 154 249')
  part('sleeve0','fore0','83 406 109 331 98 294 131 239 161 219 158 319 149 354')
  sprite('staff','hand0',161,224,'105 149 122 94 175 59 210 67 201 111 166 117 154 126 144 147 162 178 170 205 168 240 184 263 178 296 187 349 187 392 200 493 181 493 176 438 167 389 166 353 160 312 166 273 154 243 150 211 137 177')
  # Wooden shaft continues under the fingers, exposed after release.
  a=skin['staff']['staff'];L,T,_,_,_,_,_,_=a['vertices'];w,h=imgs['staff'].size
  slots.append(dict(name='shaft',bone='staff',attachment='shaft'))
  u,v=(15-L)/w,(T+65)/h
  skin['shaft']={'shaft':dict(type='mesh',path='staff',vertices=[-15,24,4,24,16,-24,-4,-24],uvs=[u-6/w,v,u+5/w,v,u+5/w,v+34/h,u-6/w,v+34/h],triangles=[0,1,2,2,3,0],width=20,height=48,hull=0)}
  part('grip','hand0','141 242 143 208 172 196 183 225 174 242 158 242 145 263')
  variant('grip','palm',43,46,.45,.45)
 if K:
  sprite('chestplate','chest',266,310,'165 304 199 235 268 209 365 234 388 325 326 417 206 404')
  sprite('head','chest',282,225,'91 75 240 54 357 80 389 165 346 227 349 267 280 246 235 212 152 202 195 162')
  variant('head','closed',301,240,.72,.62)
  for j in [1,0]:
   a=str(j);b('arm'+a,'chest',335 if j else 157,309 if j else 296)
   b('fore'+a,'arm'+a,385 if j else 92,401 if j else 393)
   b('hand'+a,'fore'+a,439 if j else 125,334 if j else 318)
   if j:
    part('vapor1','fore1','340 388 403 340 482 373 480 471 371 474 336 438')
    part('fist1','hand1','383 336 400 263 488 275 490 384 472 433 413 421')
   else:
    part('vapor0','fore0','12 260 65 268 98 331 152 368 167 450 104 489 5 438')
    part('fist0','hand0','35 342 76 256 128 243 193 275 212 333 159 401 100 428 49 389')
   b('core'+a,'hand'+a,436 if j else 96,401 if j else 395)
   fill('ember'+a,'core'+a,'ring',85,85,.5,.5)
 from aura10 import textures
 imgs.update(textures(i))
 for j in range(13):
  k=b('fx_aura'+str(j),'root',0,0)
  fill(k,k,('bloom','sigil','sigil')[j] if j<3 else 'mote',1,1,.5,.5)
 slots[:]=slots[-13:]+slots[:-13]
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
 # Longitudinal weights in setup coordinates. All slots sharing a seam use the same guide.
 def bend(key,guide,param,nx=7,ny=11):
  ids={v["name"]:j for j,v in enumerate(bones)}
  mesh=skin[key][key]
  anchor=next(s['bone'] for s in slots if s['name']==key)
  l,t,r,_,_,bt,*_=mesh['vertices'];l0,t0,r0,_,_,bt0,*_=mesh['uvs']
  va=[];uv=[];tri=[]
  for y in range(ny+1):
   for x in range(nx+1):
    u=x/nx;v=y/ny;pt=rest[anchor]+complex(l+u*(r-l),t+v*(bt-t))
    p=min(1.,max(0.,param(pt.real,-pt.imag,u,v)))*(len(guide)-1)
    j=min(int(p),len(guide)-2);s=p-j
    va.append(2)
    for bone,w in [(guide[j],1-s),(guide[j+1],s)]:
     delta=pt-rest[bone];va.extend([ids[bone],delta.real,delta.imag,w])
    uv.extend([l0+u*(r0-l0),t0+v*(bt0-t0)])
    if x and y:
     a=y*(nx+1)+x;tri.extend([a-nx-2,a-nx-1,a,a,a-1,a-nx-2])
  mesh.update(vertices=va,uvs=uv,triangles=tri)
 def chain(prefix,parent,points):
  seq=[parent]
  for j,(x,y) in enumerate(points):seq.append(b(prefix+str(j),seq[-1],x,y))
  return seq
 if E:
  for key,x in zip(('rearFold','skirt','front'),(248,208,296)):
   guide=chain(key+'Bone',key,[(x,354),(x,395),(x,436)])
   if key!="rearFold":bend(key,guide,lambda x,y,u,v:(y-315)/121)
  bend('drape',['rearFold','rearFoldBone0','rearFoldBone1','rearFoldBone2'],lambda x,y,u,v:(y-315)/121)
  bend('pendant',chain('jade','pendant',[(262,358),(267,399)]),lambda x,y,u,v:(y-320)/79,3,7)
 if S:
  guide=chain('hair','mane',[(193,174),(157,192),(125,221),(93,256)])
  for key in ('mane','locks'):bend(key,guide,lambda x,y,u,v:((228-x)*.72+(y-157)*.45)/141,13,10)
  bend('strand',chain('temple','strand',[(282,231),(275,274)]),lambda x,y,u,v:(y-189)/92,4,9)
 if K:
  guide=chain('flow','chest',[(264,342),(254,378),(243,415),(237,451),(241,488)])
  for key in ['under','base','chestplate','curl']:
   bend(key,guide,lambda x,y,u,v:(y-305)/183,11,16)
  for j in range(3):bend('fog'+str(j),guide,lambda x,y,u,v:(y-305)/183,10,6)
  tufts=chain('tuft','mist',[(161,182),(103,167),(43,173)])
  for key in ['mist','wisp']:bend(key,tufts,lambda x,y,u,v:(225-x)/178,12,7)
 parents={v['name']:v.get('parent') for v in bones}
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
   knee=ease(6,24)*dead;fall=ease(32,56)*dead;shock=pulse(0,6,8,21)*dead
   def swap(k,seq):anim['slots'][k]=dict(attachment=[dict(time=fr/50,name=nm) for fr,nm in seq])
   if dead and f==0:
    if S:swap('grip',[(0,'grip'),(14,'palm')])
    swap('head',[(0,'head'),([16,20,27][i],'closed')])

   breath=sin(t)*idle;step=cos(t)*walk;bob=-[3.4,3,4][i]*cos(2*t-.54)*walk
   jump=[[0,0,16,65,0,90],[0,0,0,32,0,26],[0,0,0,0,0,74]][i][m]*wind
   lean=1.1*breath+(-2+.65*cos(2*t))*walk+12*wind-[17,10,21,26,2,13][m]*strike+14*shock-24*knee-62*fall
   advance=[42,17,52,71,0,30][m]*strike-24*wind-29*shock
   hip=complex(advance-32*knee+16*fall,493-cy+bob-10*wind-11*strike+jump)
   hip+=1j*((91-hip.imag)*knee-25*fall+6*pulse(56,59,59,66)*dead)
   if K:
    mistWave=(idle+walk)*sin(t-.45)
    lift=8*breath+12*walk*sin(t)-20*wind+9*strike
    hip=complex(advance+9*step,134+lift+jump-65*fall)
    lean=3*breath-5*walk+11*wind-14*strike-22*knee
    put('base',complex(-16*step,12),0)
    put('curl',at('curl')-14*step,0)
   put('hip',hip,0 if K else -83*fall);put('chest',at('chest')+1j*(3*breath+11*fall),lean)
   put('inner',hip+17j*knee,lean*.42 if K else -83*fall,(1-.51*fall,1-.37*knee))
   put('head',at('head')+1j*((96 if S else 4)*fall+.9*breath),lean*.82-7*knee-8*strike-16*fall-9*dead*pulse(11,26,32,52)+4*shock)
   drag=-6*step+6*wind-12*trail+1.3*breath
   def lag(delay):
    def e(a,b):return smooth((f-delay-a)/(b-a))
    return (e(hit-10,hit)-e(hit+5,N-4))*on*(1-ease(N-6,N))
   if E:
    for j,key in enumerate(('rearFold','skirt','front')):
     rootZ=at(key)+15j*knee;rootA=-80*fall
     put(key,rootZ,rootA)
     for ix in range(3):
      q=(ix+1)/3;delay=(6,5,4)[j]*q
      phase=t-tau*delay/N
      drive=walk*cos(phase)*[3,-14,15][j]
      swing=drive+walk*(-6+2*sin(2*phase))+(idle*2.2*sin(phase+.4*j))
      sweep=(wind*8-lag(delay)*[16,25,9][j]+5*trail)
      dx=q**1.65*(swing+sweep)*(1-knee)
      dy=q*q*(abs(drive)*.48+7*wind+3*trail+38*knee)
      k=key+'Bone'+str(ix);a=rest[k]-rest[key]
      put(k,rootZ+rot(rootA)*(complex(a.real*(1-.69*fall),a.imag)+complex(dx,dy)),rootA+.58*dx)
    put('pendant',at('pendant')+14j*knee,-79*fall)
    for ix in range(2):
     a=-79*fall+(1-knee)*(walk*7*cos(t-.35-.29*ix)+2*breath+6*wind-14*lag(2+ix*2))
     key='jade'+str(ix);put(key,at(key)+rot(-79*fall)*14j*knee,a)
   if S:
    for j,k in enumerate(['rearFold','skirt','front','pendant']):
     put(k,at(k)+18j*knee,drag*[.7,1,.4,1.25][j]-80*fall,(1-.69*fall,1-.45*knee))
   def alpha(k,value):
    anim['slots'].setdefault(k,{}).setdefault('alpha',[]).append(dict(time=time,value=max(0,min(1,value))))
   if E:
    follow('arm0',2*breath-4*step+7*wind-5*strike);follow('cap',.4*drag)
    A=[29,50,21,67,49,41][m];B=[-77,-19,-68,-98,15,-56][m]
    beat=sin((f-hit)*.68)*pulse(hit-10,hit-2,hit+9,hit+19) if on and m==5 else 0
    put('arm1',at('arm1')+50j*fall,lean-17*wind+A*strike+3*step+2*breath+8*beat+15*knee+39*fall)
    put('fore1',at('fore1'),lean*.38+23*wind+B*strike+2.1*breath-5*step+21*beat-96*knee+44*fall)
    follow('hand1',12*wind-5*trail-10*beat+27*fall)
    center=P['hand1'][0]+52j*rot(P['hand1'][1])
   if S:
    put('mane',P['head'][0]+rot(P['head'][1])*(rest['mane']-rest['head']),P['head'][1])
    follow('locks',0);follow('strand',.28*drag)
    for ix in range(4):
     key='hair'+str(ix);u=(ix+1)/4
     phase=t-tau*(1+u*6)/N
     impulse=lag(1+4*u)*[27,9,15,10,17,30][m]
     recoil=on*(ease(hit+6,hit+13)-ease(hit+14,N-3))*8
     a=lean+u*((3*idle+7*walk)*sin(phase)+impulse-recoil-13*wind+11*shock)
     put(key,at(key),a)
    for ix in range(2):
     key='temple'+str(ix);put(key,at(key),P['head'][1]+(ix+1)*(1.7*breath-3*walk*cos(t-.6)-10*lag(2+ix*3)+5*wind))
    A=[12,36,3,65,-18,36][m];B=[4,1,-26,47,31,-35][m]
    put('arm1',at('arm1')+49j*knee+88j*fall,lean+A*strike-16*wind+4*step+breath-16*knee+54*fall)
    put('fore1',at('fore1'),lean*.28+B*strike+16*wind-2*step-44*knee)
    put('hand1',at('hand1'),3*breath+6*wind-13*strike-28*knee)
    cast=[0,1,.15,.65,.36,1][m]*pulse(hit-4,hit+12,hit+14,hit+28)*on
    z=at('orb')+complex(145*cast,cast*[0,25,100,92,170,5][m]+3*breath)
    drop=ease(13,34)*dead
    z=z*(1-drop)+complex(169,28)*drop
    put('orb',z,5*breath+10*wind)
    follow('plume',-9*sin(tau*f/N)+7*wind)
    alpha('orb',1-dead*ease(34,38));alpha('plume',1-dead*ease(19,35))
    follow('arm0',-9*wind+[48,3,14,15,38,45][m]*strike-4*step+12*knee)
    put('fore0',at('fore0'),lean*.34+9*wind-[54,5,18,6,37,49][m]*strike+2*step-29*knee)
    W=2*step+[16,3,-6,9,25,58][m]*wind-[65,4,1,14,32,56][m]*strike
    z=at('hand0')
    lift=[22,0,54,12,21,40][m]*wind+walk*12*(1+cos(t))
    z=complex(z.real,max(z.imag+lift,(1-ease(9,23)*dead)*(269*cos(radians(W))-30*sin(radians(W)))))
    z+=complex(-34,-43)*fall+complex(47,5)*strike*(m==0)
    put('hand0',z,W*(1-knee)-24*knee)
    loose=ease(10,36)*dead;W=W*(1-loose)-90*loose
    staff=z*(1-loose)+complex(-78,46+8*pulse(36,39,39,45))*loose
    put('staff',complex(staff.real,max(staff.imag,269*cos(radians(W))-30*sin(radians(W)))),W)
    if dead:
     for k in ['mane','locks','strand']:alpha(k,1-ease(18,27))
    center=P['staff'][0]+rot(W)*(22+142j) if m==0 else P['staff'][0]+rot(W)*(29-264j) if m==2 else P['orb'][0]
    if dead:center=P['orb'][0]
    elif m==0:center+=27
   if K:
    follow('chestplate')
    follow('mist',2*mistWave-5*trail+4*wind)
    follow('wisp',0)
    for ix in range(3):
     key='tuft'+str(ix)
     put(key,at(key),lean*.78+(ix+1)*(2.9*sin(t-.65*ix)*(idle+walk)+6*wind-7*lag(2*ix+2)))
    for ix in range(5):
     key='flow'+str(ix);q=(ix+1)/5
     phase=t-tau*(8*q)/N
     anchor=P['chest'][0]*(1-q)+complex(-17*step,6)*q
     amp=sin(pi*q)
     dx=(idle*14+walk*27)*sin(phase-3.2*q)+12*wind-34*lag(8*q)+15*trail+33*fall*sin(6*q+2*t)
     dy=(7*idle+11*walk)*cos(phase-2.8*q)
     put(key,anchor+amp*complex(dx,dy),lean*(1-q)+amp*(8*sin(phase-2*q)*(idle+walk)-8*trail))
    for j in (1,0):
     a=str(j);extension=[(282,-45),(62,124),(241,-53),(12,68),(196,-15),(218,22)][m] if not j else [(17,-21),(80,124),(35,-66),(12,67),(-104,-20),(45,50)][m]
     reach=complex(*extension)*strike
     raised=complex(-42 if not j else 27,[21,-52,81,30,11,45][m])*wind
     offset=reach+raised+complex(13*step*(1 if j else -1),12*mistWave*(1 if j else -1))
     follow('arm'+a,0)
     fore=at('fore'+a)+.76*offset
     fore+=complex(89 if j else -44,74)*fall
     fore=complex(fore.real,max(fore.imag,107))
     turn=(19*wind-[56,17,74,-15,32,54][m]*strike)*(1 if not j else .55)
     put('fore'+a,fore,turn*.45+5*mistWave)
     hand=at('hand'+a)+.24*offset
     hand=complex(hand.real,max(hand.imag,112))
     put('hand'+a,hand,turn+7*mistWave)
     put('core'+a,at('core'+a),360*f/N)
     alpha('ember'+a,(.16+.08*sin(3*t)+wind*.49+strike*.22)*(1-knee))
    center=P['hand'+str(int(m==1))][0]+complex(48,8)
    if m==3:center=P['head'][0]+complex(122,25)
    if m==4:center=hip+complex(111,20)
    for j in range(3):
     alpha('fog'+str(j),(.42+.19*(idle+walk)*sin(t+j))*(1-dead*ease(40,74)))
    if dead:
     for slot in slots:
      key=slot['name']
      if key.startswith(('fx_','ember','fog')):continue
      delay=0 if key.startswith(('fist','vapor')) else 12 if key in ['under','head','chestplate'] else 24
      alpha(key,1-ease(24+delay,60+delay))
   power=(1+.59*wind+.32*strike)*(1-dead*ease(6,46 if not K else 72))
   origin=complex(hip.real*.7,222+(.6*jump)+bob-46*knee)
   radius=[396,487,580][i]*(1+.027*sin(t)+.09*wind-.18*knee)
   for j in range(13):
    key='fx_aura'+str(j)
    if j==0:
     p=origin;w=radius*1.21;h=524;auraAngle=0;v=.61+.085*sin(t)
    elif j==1:
     p=origin;w=h=radius;auraAngle=[8,-18,9][i]*sin(t)+22*wind;v=[.58,.74,.63][i]
    elif j==2:
     p=complex(hip.real*.65,12);w=radius*(1+.055*cos(t));h=70;auraAngle=0;v=.69
    else:
     u=(j*.61803399+f/N)%1
     side=(-1)**j
     # Smooth periodic rise with zero brightness at wrap.
     phase=.5-.5*cos(tau*u)
     p=origin+complex(side*radius*(.30+.068*sin(2*t+j)+.043*cos(5*j)),(phase-.5)*422)
     w=36+16*sin(j*21);h=w*[.82,1.45,.47][i];auraAngle=74+side*18*sin(t+j)
     v=max(0,sin(tau*u))**.65
    put(key,p,auraAngle,(w,h));alpha(key,power*v)
   for j in range(12):
    k='fx_'+str(j);q=ease(hit,hit+20)*on;burst=pulse(hit-4,hit+1,hit+5,hit+17)*on
    if on:
     if f==hit:contact=center
     if f>hit:center=contact
    if j<3:
     v=sin(pi*ease(hit+3*j,hit+21+3*j))*on*(.64 if m>=2 else .28)*(j==0 or m>=2)
     w=42+216*q;h=w*[.82,.45,.27,1,.94,.45][m];p=center+29*q+14j*j;A=0
     if E and m in (2,4):v+=wind*.46;w+=73*wind;h=w*.95
    elif j<6:
     A=[-27,26,-45,-61,0,19][m]+(j-4)*14;v=burst*.68*(m!=4)*(not S);w=153;h=183;p=center+complex(16*(j-4),0)
     if S:
      A=60*(j-3)+180*q;w=62+114*q;h=w;p=center;v=.48*burst
    else:
     A=(j-6)*60+17*m;w=40;h=9;p=center+rot(A)*(24+97*q);v=burst
     if E and m in (0,3,5):
      A=(j-8.5)*8-(58 if m==3 else 0);w=77;p=center+rot(A)*(44+159*q)
     if K and m in (2,3,5):
      A=18+(j-6)*28 if m==2 else (j-8.5)*9;w=65;h=19;p=center+rot(A)*(22+147*q)
     if dead and (S or K):
      q=ease(32,54 if S else 81);v=sin(pi*q);p=center+rot(A)*(15+q*96)+q*85j
      if K:p=hip+complex(142*cos(radians(A)+q*3),q*215+14*j-97)
    put(k,p,A,(w,h));alpha(k,v)
   for j,(x,y) in enumerate(legs):
    a=str(j);u=(f/N+j*.5)%1
    top=hip+rest['thigh'+a]-rest['hip']
    foot=complex(x-cx+strike*(35 if j else -9)-15*wind*(not j),493-y+jump)
    toe=0
    if walk:
     # Footfall in world space. Matched velocity on both sides of contact.
     stance=.6;v0=max(0,(u-stance)/(1-stance));reach=[96,90,94][i]
     dx=reach*(.5-u/stance if u<=stance else -.5+smooth(v0)+(1-stance)/stance*v0*(1-v0)*(2*v0-1))
     lift=sin(pi*v0**.82)**2*[20,17,16][i]
     roll=smooth((u-.5)/.12)*(1-smooth((u-.64)/.18))
     heel=smooth((u-.82)/.14) if u>.6 else 1-smooth(u/.09)
     toe=-14*roll+8*heel
     height=493-y
     top=complex((-18 if not j else 18)+hip.real,hip.imag-17)
     foot=complex(dx+(-10 if not j else 10)-5,height+lift+roll*9+heel*2.8)
     name='sole'+a;track=anim['slots'].setdefault(name,dict(attachment=[]))['attachment']
     val='push' if .6<=u<.756 else 'flat'
     if not track or track[-1]['name']!=val:track.append(dict(time=time,name=val))
    v=foot-top;L=(y-cy-26)/2+5
    if walk:L=hypot(y-cy-17+3,[51,48,51][i])*.5
    if abs(v)>2*L-.15:top+=v*(1-(2*L-.15)/abs(v));v=foot-top
    kneePos=top+v*.5+1j*v/abs(v)*sqrt(max(0,L*L-abs(v)**2/4))
    kneePos=kneePos*(1-knee)+knee*(hip+complex(53-115*fall+18*j,44-hip.imag))
    foot=foot*(1-knee)+knee*(kneePos-L+6j)
    put('thigh'+a,top+9j*knee,angle(kneePos-top));put('shin'+a,kneePos,angle(foot-kneePos));put('foot'+a,foot,toe-32*knee)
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
 render(d,d,qa,ss=2,camera=.66,only=only)
if __name__=='__main__':run(sys.argv[1])
