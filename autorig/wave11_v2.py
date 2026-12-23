from wave7_v2 import *
D=ROOT.parent/'workspace/autorig/batch11-v2'
names={'66':'Hiên Hộ Pháp','68':'Hồng Thần','68_TL':'Hồng Gia Trưởng Lão'}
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

 kit=Image.open(ROOT/'eleven.png').convert('RGBA')
 for index,label in zip([3*i,1,4,3*i+2,7],['sleeve','chain','guard','skirt','palm']):
  y,x=divmod(index,3);w,h=kit.size
  tile=kit.crop((x*w//3,y*h//3,(x+1)*w//3,(y+1)*h//3));xx,yy,ww,hh,_=max(cv2.connectedComponentsWithStats((np.asarray(tile)[:,:,3]>135).astype("uint8"))[2][1:],key=lambda v:v[4]);extra[label]=tile.crop((xx,yy,xx+ww,yy+hh))
 bones=[dict(name='root')];slots=[];skin={};imgs={};rest={'root':0j}
 out=dict(skeleton=dict(hash='batch11v2-'+n,spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations={})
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
   if src in extra:imgs[src]=extra[src]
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
 cx,cy=[(274,272),(237,336),(271,316)][i]
 b('hip','root',cx,cy);b('chest','hip',cx,cy-54)
 heads=[(276,179),(246,257),(267,231)]
 b('head','chest',*heads[i])
 b('tail','head',*[ (244,155),(215,200),(231,209)][i])
 part('tail','tail',['235 138 253 177 216 232 190 234 179 252 140 233 159 213 186 203 217 198 177 235 82 309 43 237 99 151 175 170','196 180 206 247 178 283 158 337 91 348 84 228 122 162 170 156','242 192 222 238 195 305 125 280 121 211 175 202'][i])
 legs=[[(220,469),(306,469)],[(174,469),(270,469)],[(224,469),(303,469)]][i]
 soles=[['192 498 214 448 235 435 228 496','292 450 309 444 325 476 349 484 347 498 284 498'],['151 451 192 454 189 498 139 497','249 448 281 442 312 477 307 499 241 499'],['203 444 240 448 236 496 190 498','278 441 318 445 344 492 282 499']][i]
 for j,(x,y) in enumerate(legs):
  a=str(j);b('thigh'+a,'hip',x+(12 if not j else -12),cy+26);b('shin'+a,'thigh'+a,x,408);b('foot'+a,'shin'+a,x,y)
  for key,bone in [('leg','thigh'),('calf','shin')]:
   fill(key+a,bone+a,'boot',40 if E else 48,(y-cy-26)/2+28,.5,.15)
   skin[key+a][key+a]['uvs']=[.08,.34,.52,.34,.52,.64,.08,.64]
  part('sole'+a,'foot'+a,soles[j])
  for key,ang in [('flat',0),('push',1)]:
   variant('sole'+a,key,62 if E else 68,53+ang*8,.34,.55)
 # Keep the original boot trim visible throughout the planted phase.
 import copy
 skin['sole0']['sole1']=copy.deepcopy(skin['sole1']['sole1'])
 for j in range(2):skin['sole'+str(j)].pop('flat')
 imgs.pop('flat')
 b('lining','hip',cx,cy)
 fill('lining','lining','skirt',*[ (188,194),(154,118),(174,141)][i],.5,.12)
 b('body','chest',cx,cy-42);fill('body','body','skirt',119,123,.5,.57)
 part('chest','chest',['224 182 299 172 330 215 322 272 262 294 223 241','202 255 259 258 281 303 252 316 206 338 190 288','220 241 282 222 324 258 318 331 241 329 234 304'][i])
 panels=[['254 271 282 266 243 387 172 468 87 484 133 439 170 426 173 406 200 375 248 332 272 319 274 302','285 274 310 259 324 327 336 333 343 373 371 464 330 447 307 426 278 435'],['217 373 242 351 217 447 133 424 161 386 191 372','246 348 261 347 272 344 312 431 267 438'],['240 321 266 321 241 435 156 435 192 365 207 349','286 322 316 317 372 440 301 432']][i]
 for j in range(2):sprite('panel'+str(j),'hip',cx+(-20 if not j else 20),cy,panels[j])
 sprite('belt','hip',cx,cy,['283 246 306 242 311 336 282 368 263 354 275 300','208 311 257 310 260 325 226 342 205 345','249 292 316 293 322 325 249 326'][i])
 shoulders=[[(231,221),(317,222)],[(191,291),(257,287)],[(220,275),(309,275)]][i]
 hands=[[(179,248),(364,256)],[(201,357),(280,326)],[(188,352),(316,350)]][i]
 for j in [1,0]:
  a=str(j);x,y=shoulders[j]
  b('arm'+a,'chest',x,y);b('fore'+a,'chest',x,y+41);b('wrist'+a,'chest',*hands[j]);b('hand'+a,'wrist'+a,*hands[j])
  fill('arm'+a,'arm'+a,'sleeve',59 if S else 67,80,.5,.22)
  fill('fore'+a,'fore'+a,'guard' if S else 'sleeve',38 if S else 60,56 if S else 72,.5,.2)
  if E:
   b('train'+a,'wrist'+a,*hands[j]);fill('train'+a,'train'+a,'sleeve',101 if not j else 64,187 if not j else 108,.75,.11)
   part('hand'+a,'hand'+a,['134 215 179 198 191 218 168 237 190 243 184 264 148 249','355 247 369 247 400 207 416 248 362 270'][j])
  if S:part('hand'+a,'hand'+a,['182 346 211 338 222 360 206 372 190 370','258 318 283 309 299 330 278 344 265 341'][j])
  if K:fill('hand'+a,'hand'+a,'palm',34,33,.5,.5)
 sprite('pauldron','chest',*shoulders[0],['199 218 221 168 269 192 259 230 230 214','164 300 190 258 231 278 207 302','189 288 207 228 260 221 263 268 245 262'][i])
 part('head','head',['140 159 146 46 340 41 356 167 306 183 265 167 280 249 258 274 239 174 198 181','78 210 124 71 311 66 332 240 287 276 233 256 201 249 158 160 114 241','166 193 131 78 321 65 341 232 321 256 284 233 252 222 222 239 194 173'][i])
 # A head attachment only, sourced from a closed-eye angle.
 original=ref;ref=Image.open(folder/'chet3.png').convert('RGBA')
 part('closed','head',['164 231 181 111 379 105 392 226 350 284 300 261 288 268 251 232 243 214','80 311 87 137 267 127 334 242 274 308 223 281 196 307 174 342 123 344','182 250 207 132 399 134 394 310 363 335 288 305 261 279'][i])
 ref=original;slots.pop();alt=skin.pop('closed')['closed'];skin['head']['closed']=alt
 w,h=[(189,174),(218,191),(195,198)][i]
 x=[-60,59,-65][i];y=[142,167,111][i]
 if S:w=-w
 alt['vertices']=[x,y,x+w,y,x+w,y-h,x,y-h];alt['triangles']=[0,2,1,2,0,3] if S else alt['triangles']
 if K:sprite('beard','head',298,222,'274 222 282 208 311 210 324 230 313 309 282 270 295 232 276 253')
 if E:
  for j in range(2):
   par='wrist'+str(j)
   for l in range(10):
    k='link%d_%d'%(j,l);b(k,par,0,0);fill(k,k,'chain',24,11 if l%2 else 16,.10,.5);par=k
    skin[k][k]['uvs']=[0,0,.367,0,.367,1,0,1]
   sprite('hook'+str(j),par,76,358,'70 345 91 358 93 409 53 423 49 382')
  skin['hook1']['hook1']['uvs']=[1,0,0,0,0,1,1,1]
 if S:
  b('weapon','chest',201,357)
  part('weapon','weapon','106 385 302 312 310 304 342 278 330 270 415 239 375 291 397 286 335 328 322 317 300 325 126 407 106 395')
 if K:sprite('weapon','hand0',188,352,'140 289 168 276 197 340 182 348 141 317')
 # Occlusion at rest, near fingers over the shaft.
 order=['tail','arm1','fore1','train1','hand1' if not S else '', 'body','lining','chest','panel0','panel1','belt','arm0','fore0','train0','pauldron','head','beard','weapon','hand0']+(['hand1'] if S else [])
 slots.sort(key=lambda a:order.index(a['name']) if a['name'] in order else 3.5 if a['name'].startswith(('link1','hook1')) else 13.5 if a['name'].startswith(('link','hook')) else 4.5)
 from aura11 import textures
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

 for key in ['panel0','panel1','tail']:
  x=rest[key].real;y=-rest[key].imag
  guide=chain(key+'Seg',key,[(x-(32*j if key=='tail' else 0),y+j*(28 if key=='tail' else (438-cy)/3)) for j in (1,2,3)])
  bend(key,guide,lambda X,Y,u,v:((x-X)*.66+(Y-y)*.5)/99 if key=='tail' else (Y-cy)/(438-cy))
 if K:
  # Rig one continuous bell sleeve. Straighten the painted diagonal in bind space.
  b('hem','wrist0',220,358)
  slots[:]=[slot for slot in slots if slot['name']!='fore0']
  del skin['fore0']
  mesh=skin['arm0']['arm0']
  guide=['arm0','fore0','hem']
  ids=[next(r for r,bone in enumerate(bones) if bone['name']==name) for name in guide]
  bend('arm0',guide,lambda x,y,u,v:v,8,16)
  weights=[]
  for u,v in zip(mesh['uvs'][::2],mesh['uvs'][1::2]):
   dx=(u-(.794-.443*v))*73
   depth=(v-.1)*107+.29*dx
   blend=smooth((depth-16)/47) if depth<45 else smooth((depth-45)/36)
   ix=0 if depth<45 else 1
   if ix==0:blend=smooth((depth-16)/29)
   weights.append(2)
   for q,w in [(ix,1-blend),(ix+1,blend)]:
    weights.extend([ids[q],dx,[0,45,83][q]-depth,w])
  mesh['vertices']=weights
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
   if dead and f==0:swap("head",[(0,"head"),(23,"closed")])
   breath=sin(t)*idle;step=cos(t)*walk;bob=-[3.4,3,4][i]*cos(2*t-.54)*walk
   jump=[[0,0,16,65,0,90],[0,0,0,32,0,26],[0,0,0,0,0,74]][i][m]*wind
   lean=1.1*breath+(-2+.65*cos(2*t))*walk+12*wind-[17,10,21,26,2,13][m]*strike+14*shock-24*knee-62*fall
   advance=[42,17,52,71,0,30][m]*strike-24*wind-29*shock
   hip=complex(advance-32*knee+16*fall,493-cy+bob-10*wind-11*strike+jump)
   hip+=1j*((91-hip.imag)*knee-25*fall+6*pulse(56,59,59,66)*dead)
   def alpha(k,value):
    anim['slots'].setdefault(k,{}).setdefault('alpha',[]).append(dict(time=time,value=max(0,min(1,value))))
   def delayed(d):
    return (smooth((f-hit+10-d)/10)-smooth((f-hit-4-d)/(N-hit-4-d)))*on
   put('hip',hip,-84*fall)
   put('chest',at('chest')+10j*fall,lean)
   follow('body');put('lining',at('lining')+12j*knee,-84*fall-3*step,(1-.4*fall,1-.24*knee))
   follow('belt');follow('pauldron',(-6*wind+9*strike+step*2) if K else 0)
   put('head',at('head')+1j*(.9*breath+[45,3,51][i]*fall),lean*.87-10*knee-8*strike-6*dead*pulse(14,25,33,51))
   if K:alpha("beard",1-dead*ease(20,23));follow('beard',4*breath+5*step-13*delayed(4)+8*wind+33*fall)
   for ix,key in enumerate(['panel0','panel1','tail']):
    baseA=P[parents[key]][1]
    if ix==2:
     baseA+=74*fall
     put(key,at(key)+complex(-3,[-4,26,-37][i])*fall,baseA)
    else:
     put(key,at(key)+18j*knee+1j*fall*(17 if ix==1 else -43),baseA)
    for l in range(3):
     k=key+'Seg'+str(l);u=(l+1)/3
     a=sin(t-.5*l+ix)*idle*2+walk*(8+2*ix)*cos(t-.4*l+ix*2.6)-6*wind+delayed(l*2+ix)*(-16 if ix!=2 else -22)
     put(k,at(k),baseA+u*(a+(-9 if ix==2 else 0)*fall))
   if S:
    # A rigid two-point grip in weapon space.
    pitch=2*breath-4*step+[9,25,43,-42,13,38][m]*wind+[-21,-42,-33,29,10,-46][m]*strike-22*fall
    rear=hip+complex(-36+6*step-39*wind+[74,54,63,68,17,64][m]*strike,-21+4*breath+28*wind+[48,37,44,29,72,28][m]*strike)
    rear=rear*(1-fall)+complex(37,21)*fall
    put('weapon',rear,pitch);center=rear+(199+103j)*rot(pitch)
   maceA=-5*step+3*breath+35*wind+[-107,-149,-155,-83,-52,-129][m]*(.78*strike+.22*trail)-116*knee
   for j in range(2):
    a=str(j);root=at('arm'+a);side=2*j-1
    if S:target=rear+j*(79+31j)*rot(pitch)
    elif E:
     target=hip+rest['hand'+a]-rest['hip']+complex(5*step-25*wind,6*breath+side*6*step+55*wind)
     thrust=complex([141,114,130,75,47,145][m],[23,55,-48,91,107,0][m])
     target+=thrust*strike*(1 if j==m%2 or m>=2 else .26)
    else:
     target=hip+rest['hand'+a]-rest['hip']+complex(4*step-14*wind,4*breath+45*wind)
     target+=complex([138,160,145,117,83,159][m],[62,33,18,93,129,42][m])*strike*(.42 if j else 1)
    if not S:target=target*(1-knee)+knee*complex(64+side*35+98*fall,29+8*j)
    if K and not j:
     # Near arm in shoulder space. Swing starts at the shoulder and reaches the grip later.
     def swing(d):
      return pulse(hit-15+d,hit-3+d,hit+4+d,N-6+d)*on
     upper=-29+4*step+2*breath-32*wind+[90,100,96,110,115,94][m]*swing(0)
     lower=-12+6*step+2*breath+26*wind+[103,80,72,129,145,92][m]*swing(3)
     upper=upper*(1-knee)+knee*(14-12*fall)
     lower=lower*(1-knee)+knee*(39-26*fall)
     elbow=root-45j*rot(upper)
     wrist=elbow-38j*rot(lower)
     target=wrist-13j*rot(lower)
     put('arm0',root,upper)
     put('fore0',elbow,(upper+lower)*.5)
     put('wrist0',wrist,lower)
     put('hand0',target,lower*.22+.32*maceA)
     put('hem',wrist,lower+7*step-10*wind+21*(swing(5)-swing(1)))
     continue
    d0=target-root
    elbow=root+.48*d0-1j*d0/max(.01,abs(d0))*min(27,sqrt(max(0,51**2-abs(d0)**2/4)))
    if (E or K) and not j:elbow=root+.5*d0+1j*d0/abs(d0)*19
    wrist=target-(target-elbow)/abs(target-elbow)*10
    for key,z,v,L in [('arm',root,elbow-root,51),('fore',elbow,wrist-elbow,39 if S else 50)]:
     put(key+a,z,angle(v))
     anim['bones'][key+a].setdefault('scale',[]).append(dict(time=time,x=1,y=max(.64,abs(v)/L)))
    # Separate independent attachments from inherited arm scaling.
    put('wrist'+a,wrist,angle(target-wrist))
    A=pitch if S else (-21*strike+11*wind-42*fall if E else 0)
    put('hand'+a,target,A)
    if E:
     put('train'+a,wrist,side*12+4*breath-9*step-28*delayed(4)-68*knee,(1,1-.69*knee))
     # Fixed-length links. Phase travels out from each cuff, then returns with a damped recoil.
     start=wrist
     for l in range(10):
      u=(l+.5)/10;k='link%d_%d'%(j,l)
      swing=sin(t-1.55*u+.43*j)*(7*idle+12*walk)
      restA=-90+side*(18+37*cos(4.8*u))+swing
      load=pulse(0,hit-12,hit-10+4*u,hit-1+3*u)*on
      drive=pulse(hit-19+7*u,hit-3+4*u,hit+3+5*u,N-6+5*u)*on
      active=j==m%2 or m>=2
      aim=[-6,18,-26,28,10,-8][m]+side*(12 if m>=2 else 0)
      if not active:aim=restA+side*27
      wave=25*sin(pi*u)*sin(5*u-5*strike)+8*sin(2*pi*u)*trail
      phi=(restA+side*18*load)*(1-drive)+(aim+wave)*drive
      # Let the chain settle outward on the ground, rotating rather than scaling.
      settle=dead*ease(5+8*(1-u),25+6*(1-u))
      phi=phi*(1-settle)+(-90+side*(84+5*sin(9*u)))*settle
      length=19.2
      limit=min(1,max(0,(start.imag-22)/length))
      if sin(radians(phi)) < -limit:
       phi=degrees(acos(limit))*(side if dead else (1 if phi>=-90 else -1))-90
      end=start+rot(phi)*length
      put(k,start,phi);start=end
     put('hook'+a,start,phi+90-5*side+5*sin(t-2)*idle)
     if j==m%2:center=start
   if K:
    A=maceA
    put('weapon',P['hand0'][0],A);center=P['weapon'][0]+(-29+55j)*rot(A)
   power=(1+.59*wind+.32*strike)*(1-dead*ease(6,46 if not K else 72))
   origin=complex(hip.real*.7,222+(.6*jump)+bob-46*knee)
   radius=[494,421,445][i]*(1+.027*sin(t)+.09*wind-.18*knee)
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
     A=[-27,26,-45,-61,0,19][m]+(j-4)*14;v=burst*.68*(m!=4)*(not E);w=153;h=183;p=center+complex(16*(j-4),0)
     if K:p+=60;v*=.75
     if E:
      A=60*(j-3)+180*q;w=62+114*q;h=w;p=center;v=.48*burst
    else:
     A=(j-6)*60+17*m;w=40;h=9;p=center+rot(A)*(24+97*q);v=burst
     if S and m in (0,3,5):
      A=(j-8.5)*8-(58 if m==3 else 0);w=77;p=center+rot(A)*(44+159*q)
     if K and m in (2,3,5):
      A=18+(j-6)*28 if m==2 else (j-8.5)*9;w=65;h=19;p=center+rot(A)*(22+147*q)
     if dead and (S or K):
      q=ease(32,54 if S else 81);v=sin(pi*q);p=center+rot(A)*(15+q*96)+q*85j
      if K:p=hip+complex(142*cos(radians(A)+q*3),q*215+14*j-97)
    if K and on and m in (2,4,5) and j>=6:
     p=center+complex(15*sin(4*j),43*(j-6));w=68;h=13;A=90+(-1)**j*29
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
     val='push' if .6<=u<.756 else 'sole1'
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
