from wave7_v2 import *
D=ROOT.parent/'workspace/autorig/batch12'
names={'69':'Thẩm Vân','70':'Hồng Thiên Khiếu','70_3':'Phí Thiên'}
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


 kit=Image.open(ROOT/'twelve.png').convert('RGBA')
 cells=[(x,y,w,h) for x,y,w,h,z in cv2.connectedComponentsWithStats((np.asarray(kit)[:,:,3]>130).astype('uint8'))[2][1:] if z>6000 and (y+h//2)//418==i]
 for (x,y,w,h),label in zip(sorted(cells),['sleeve','coat','skirt']):extra[label]=kit.crop((x,y,x+w,y+h))
 bones=[dict(name='root')];slots=[];skin={};imgs={};rest={'root':0j}
 out=dict(skeleton=dict(hash='batch12-'+n,spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations={})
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
 cx,cy=[(253,310),(282,319),(253,318)][i]
 b('hip','root',cx,cy);b('chest','hip',cx,cy-54)
 b('head','chest',*[(259,216),(274,213),(254,230)][i])
 sprite('tail','head',*[(211,184),(230,174),(217,195)][i],['212 128 216 196 187 233 162 280 125 294 94 195 154 144','221 109 257 183 207 292 176 386 105 397 106 257 180 232 228 154 184 240 133 206','190 172 214 217 195 263 164 322 129 424 54 398 85 225 127 205 135 181'][i])
 legs=[[(189,469),(309,469)],[(237,469),(320,469)],[(200,469),(298,469)]][i]
 soles=[['148 497 178 462 211 469 205 498','294 459 319 456 358 483 358 497 289 497'],['206 497 227 471 251 472 269 497','301 473 334 470 364 497 304 497'],['170 497 187 447 219 448 216 496','277 446 314 445 340 494 284 499']][i]
 for j,(x,y) in enumerate(legs):
  a=str(j);b('thigh'+a,'hip',x+(12 if not j else -12),cy+26);b('shin'+a,'thigh'+a,x,408);b('foot'+a,'shin'+a,x,y)
  for key,bone in [('leg','thigh'),('calf','shin')]:
   fill(key+a,bone+a,'boot',32 if E else 36,(y-cy-26)/2+28,.5,.15)
   skin[key+a][key+a]['uvs']=[.08,.34,.52,.34,.52,.64,.08,.64]
  part('sole'+a,'foot'+a,soles[j])
  for key,ang in [('flat',0),('push',1)]:
   variant('sole'+a,key,62 if E else 68,53+ang*8,.34,.55)
 # Keep the original boot trim visible throughout the planted phase.
 import copy
 skin['sole0']['sole1']=copy.deepcopy(skin['sole1']['sole1'])
 for j in range(2):skin['sole'+str(j)].pop('flat')
 imgs.pop('flat')
 b('lining','hip',cx,cy);w,h=[(247,179),(268,178),(207,157)][i]
 fill('lining','lining','skirt',w*.86,h*.9,.5,.05)
 # Split the outer skirt along folds. Each side overlaps the underskirt.
 for j,(left,right) in enumerate([(0,.4),(.6,1),(.365,.635)]):
  key='fold'+str(j);x=cx+(left+right-1)*w/2
  b(key,'hip',x,cy);fill(key,key,'skirt',(right-left)*w,h,.5,.05)
  skin[key][key]['uvs']=[left,0,right,0,right,1,left,1]
 fill('body','chest','coat',*[ (151,148),(154,158),(161,148)][i],.47,.55)
 skin['body']['body']['uvs']=[0,0,1,0,1,.742,0,.742]
 skin['body']['body']['vertices']=[-74,62,79,62,79,-69,-74,-69]
 sprite('jade','hip',*[(282,304),(304,314),(272,312)][i],['264 297 286 288 300 305 291 325 302 357 324 415 295 419 282 367 274 317','288 311 306 293 326 315 310 331 327 429 298 420 292 353','258 321 282 306 279 330 262 384 259 419 235 414 252 363 251 337'][i])
 shoulders=[[(207,258),(302,256)],[(230,267),(312,263)],[(194,277),(299,269)]][i]
 grips=[[(224,306),(362,296)],[(277,316),(317,248)],[(218,357),(324,270)]][i]
 for j in range(2):
  a=str(j);x,y=shoulders[j]
  b('arm'+a,'chest',x,y);b('fore'+a,'arm'+a,x,y+44);b('wrist'+a,'fore'+a,x,y+88);b('hand'+a,'wrist'+a,*grips[j])
  b('cuff'+a,'wrist'+a,x,y+95)
  fill('arm'+a,'arm'+a,'sleeve',78,146,.56,.1)
  fill('drop'+a,'cuff'+a,'sleeve',66 if j else 83,101 if not K else 71,.58,.08)
  skin['drop'+a]['drop'+a]['uvs']=[0,.29,1,.29,1,1,0,1]
  if E:part('hand'+a,'hand'+a,['193 315 215 295 257 282 256 332 208 326','342 310 357 263 401 276 399 315'][j])
  if S:
   part('hand'+a,'hand'+a,'299 233 315 225 338 237 340 274 308 256')
   palm=skin['hand'+a]['hand'+a];palm['vertices']=[-17,18,17,18,17,-18,-17,-18]
  if K:part('hand'+a,'hand'+a,['196 350 221 337 239 358 217 375 203 369','307 273 323 253 340 263 332 288 322 292'][j])
 sprite('guard','chest',*shoulders[0],['181 229 223 230 255 266 223 259 204 269','200 294 220 230 247 241 278 278 253 265','164 292 185 247 237 258 231 282 192 303'][i])
 part('head','head',['159 117 170 47 327 55 339 198 299 236 268 235 248 221 206 192 182 150','152 120 150 49 349 54 351 202 328 224 291 220 247 199 212 193','160 161 155 68 302 70 329 225 294 249 256 241 230 228 180 196'][i])
 if S:
  sprite('beard','head',297,208,'276 214 290 202 322 201 327 226 301 234 304 260 316 271 298 319 286 265')
 if K:
  b('weapon','chest',218,357)
  # Shaft section sampled between the fingers, extended along the same axis.
  part('shaft','weapon','235 336 297 286 306 293 241 347')
  a=skin['shaft']['shaft'];a['vertices']=[-98,-67,136,126,143,118,-91,-75]
  a['uvs']=[.12,.79,.84,.1,.92,.21,.19,.91]
  part('blade','weapon','329 256 351 218 342 208 430 147 389 229 366 230 337 262')
  part('pommel','weapon','95 456 128 423 145 416 152 426 121 453')
  sprite('tassel','weapon',375,231,'368 226 381 230 388 256 405 298 360 303 370 254')
 original=ref;ref=Image.open(folder/'chet3.png').convert('RGBA')
 part('closed','head',['213 181 220 99 412 100 429 279 367 343 299 295 273 251','179 225 162 122 386 126 386 297 337 328 287 294 227 270','208 220 213 135 406 143 412 299 360 346 304 306 254 278'][i])
 ref=original;slots.pop();alt=skin.pop('closed')['closed'];skin['head']['closed']=alt
 x0,y0=[(-76,157),(-107,149),(-79,146)][i];w0,h0=[(175,190),(195,181),(180,182)][i]
 alt['vertices']=[x0,y0,x0+w0,y0,x0+w0,y0-h0,x0,y0-h0]
 order=['tail','arm1','drop1','lining','fold0','fold1','fold2','body','jade','arm0','drop0','guard','head','beard','hand1','tassel','shaft','blade','pommel','hand0']+(['hand1'] if K else [])
 if K:order.remove('hand1')
 slots.sort(key=lambda a:order.index(a['name']) if a['name'] in order else 2.5)
 if not K:
  # Keep the casting wrist and visible cuff on the same side of the face.
  order.remove('arm0');order.remove('drop0')
  atHand=order.index('hand0')
  order[atHand:atHand]=['arm0','drop0']
  slots.sort(key=lambda a:order.index(a['name']) if a['name'] in order else 2.5)
 from aura12 import textures,storm
 imgs['storm']=storm(i)
 for j in range(3):
  k=b('fx_storm'+str(j),'root',0,0);fill(k,k,'storm',1,1,.5,.5)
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
 from aura12 import strikes
 strikes(i).save(d/'fx.png')
 atlas+="\nfx.png\nsize:1024,256\nfilter:Linear,Linear\npma:false\nring\nbounds:2,2,250,250\nspark\nbounds:260,83,246,84\nslash\nbounds:514,2,252,250\n"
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

 for key in ['tail','fold0','fold1','fold2']+(['beard'] if S else [])+(['tassel'] if K else []):
  x=rest[key].real;y=-rest[key].imag
  length={'tail':142,'beard':98,'tassel':61}.get(key,159)
  guide=chain(key+'B',key,[(x-(j*26 if key=='tail' else 0),y+j*length/3) for j in (1,2,3)])
  bend(key,guide,lambda X,Y,u,v:(Y-y+.52*(x-X) if key=='tail' else Y-y)/length)
 ids={v['name']:r for r,v in enumerate(bones)}
 for j in range(2):
  a=str(j);guide=[k+a for k in ['arm','fore','wrist']]
  bend('arm'+a,guide,lambda X,Y,u,v:v,8,14)
  mesh=skin['arm'+a]['arm'+a];weights=[]
  for u,v in zip(mesh['uvs'][::2],mesh['uvs'][1::2]):
   dx=(u-.58+.12*v)*76
   depth=(v-.11)*100
   ix=0 if depth<44 else 1
   t0=smooth((depth-44*ix)/44)
   weights.append(2)
   for q,weight in [(ix,1-t0),(ix+1,t0)]:weights.extend([ids[guide[q]],dx,44*q-depth,weight])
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
   put('lining',hip+8j*knee,-84*fall,(1-.43*knee,1-.3*knee))
   put('head',at('head')+1j*(breath+35*fall),.85*lean-9*knee-7*strike-8*dead*pulse(11,24,32,52))
   follow('guard',5*strike-3*wind+step);alpha('guard',.08 if E else .96)
   follow('jade',-5*step+6*wind-13*delayed(4)-21*fall);alpha('jade',1-.34*knee)
   if K:
    # Pitch and midpoint drive two fixed points on the spear.
    pitch=1.6*breath-3*step+[17,31,-12,37,24,14][m]*wind+[-39,-58,-38,-62,9,-27][m]*strike-39.4*knee
    flurry=sin((f-hit)*.56)*pulse(hit-9,hit-4,hit+8,hit+17)*on*(m==2)
    midpoint=hip+complex(18+4*step-24*wind+[38,18,35,29,1,34][m]*strike+15*flurry,4+4*breath+33*wind+[20,24,20,12,51,21][m]*strike)
    midpoint=midpoint*(1-knee)+complex(57,31)*knee
    rear=midpoint-(53+43.5j)*rot(pitch)
    put('weapon',rear,pitch);center=rear+(200+194j)*rot(pitch)
   for ix,key in enumerate(['tail','fold0','fold1','fold2']+(['beard'] if S else [])+(['tassel'] if K else [])):
    A=P[parents[key]][1];p0=at(key)
    if key.startswith('fold'):
     p0=hip+(rest[key]-rest['hip'])*(1-.48*knee)*rot(A)+17j*knee+16j*fall
    if key=='tail':
     A+=36*fall;p0+=complex(-18,-56)*fall
    if key=='tassel':A=5*step+21*wind-38*strike+79*knee
    if key=='beard':A+=32*fall;alpha('beard',1-dead*ease(19,24))
    put(key,p0,A)
    for l in range(3):
     q=(l+1)/3;k=key+'B'+str(l)
     sway=1.6*idle*sin(t-.6*l+ix)+walk*(5 if ix else 8)*cos(t-.5*l+ix*2)+6*wind-13*delayed(l*2+ix)
     if key=='tassel':sway*=1.85
     if key.startswith('fold'):sway*=.63
     put(k,at(k),A+q*sway)
   for j in (0,1):
    a=str(j);root=at('arm'+a)
    if K:target=rear+j*(106+87j)*rot(pitch)
    else:
     home=hip+rest['hand'+a]-rest['hip']+complex(5*step,4*breath+(-1)**j*step*6)
     if S and j:home=P['beard'][0]+complex(21,-36)*rot(lean)+2j*breath
     powerhand=(j==m%2 or m in (2,5))
     target=home+complex(-19 if not j else -12,28 if j else 20)*wind
     goal=root+complex([123,101,117,91,106,113][m],[-23,-35,-24,22,26,-42][m])
     target+=(goal-target)*strike*(1 if powerhand else .23)
     target=target*(1-knee)+knee*complex(7+98*j+56*fall,34+4*j)
    d0=target-root;unit=d0/max(.1,abs(d0))
    elbow=root+.49*d0-1j*unit*min(34,sqrt(max(0,49**2-abs(d0)**2/4)))
    if S and j:elbow=root+complex(26,-30)+.4*d0+35j*knee+14*strike
    if K and j:elbow=root+complex(22,-35)+.36*d0+43j*knee
    wrist=target-14*(target-elbow)/max(.1,abs(target-elbow))
    aa=angle(elbow-root);ab=angle(wrist-elbow)
    ab=aa+(ab-aa+180)%360-180
    put('arm'+a,root,aa);put('fore'+a,elbow,(aa+ab)*.5);put('wrist'+a,wrist,ab)
    put('cuff'+a,wrist,(-32 if not j else 14)+5*step-8*delayed(4+j)+9*wind-56*knee,(1-.34*knee,1-.64*knee-.19*strike))
    handAngle=pitch if K else .45*breath-7*wind+[-9,-34,18,44,75,-18][m]*strike-41*knee
    put('hand'+a,target,handAngle)
    if S and not j:alpha('hand0',max(strike,wind,knee))
    if not K and j==m%2:center=target+85
   power=(1+.59*wind+.32*strike)*(1-dead*ease(6,46 if not K else 72))
   origin=complex(hip.real*.7,222+(.6*jump)+bob-46*knee)
   radius=[451,496,467][i]*(1+.027*sin(t)+.09*wind-.18*knee)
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
   for j in range(3):
    k='fx_storm'+str(j)
    live=on and m in (2,4,5)
    flash=pulse(hit-4+j*2,hit+j*2,hit+3+j*2,hit+12+j*2)*live
    if f==hit:impact=center
    z=(impact if f>=hit and live else center)+complex((j-1)*43,110)
    put(k,z,(j-1)*15,(69,246));alpha(k,flash*(.94 if j==1 else .58))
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
     if K:v*=.82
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
    if (E or K) and on and m in (2,4,5) and j>=6:
     p=center+rot(A)*(31+q*110);w=58;h=18
    if S and m in (2,4) and on and j<3:
     p=complex(center.real,18+j*22*q);w=100+q*(255-j*27);h=44+q*26
    if K and on and m==3 and j<3:
     p=complex(center.real,20);w=98+q*233;h=w*.26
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
