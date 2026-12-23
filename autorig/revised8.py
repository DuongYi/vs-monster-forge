import motion789 as motion
from wave8_layout import *
import copy
from wave7_v2 import rot,angle,smooth
source=D
D=D.parent/'batch8-v2'
def run(n):
 H,S,U=(n==x for x in names);idx=list(names).index(n)
 d=D.parent/'fix789'/(['61_3','61','61_2'][idx]);d.mkdir(exist_ok=True,parents=True)
 left,right,rows=layout(n)
 orig=source/n;parts=D.parent/'batch7-v2'/n
 ref=source_image(n)
 r=read(orig/'rig.json')
 skin=r['skins'][0]['attachments'];atlas=(orig/'rig.atlas.txt').read_text()
 for path in ['rig.png','rig.atlas.txt']:shutil.copyfile(orig/path,d/path)
 for path in ['fx.png','reference.png']:shutil.copyfile(parts/path,d/path)
 atlas+='\nfx.png'+(parts/'rig.atlas.txt').read_text().split('\nfx.png')[1].split('\nreference.png')[0]
 if U:atlas+='\nreference.png\nsize:1024,512\nfilter:Linear,Linear\npma:false\npinch\nbounds:4,130,507,382\n'
 sheet=Image.open(ROOT/('eight'+n+'.png')).convert('RGBA')
 pix=np.array(sheet)
 seg=cv2.connectedComponentsWithStats((pix[:,:,3]>110).astype('uint8'))
 images={};reg={}
 keys='sleep j_chest cape j_tool j_upper j_fore gripFist j_palm j_thigh j_shin j_flat j_push j_side j_front j_back j_belt'.split()
 for num,(x,y,w,h,size) in enumerate(seg[2][1:],1):
  if size<5000:continue
  key=keys[4*int((y+h/2)/313.5)+int((x+w/2)/313.5)]
  im=sheet.crop((x,y,x+w,y+h));alpha=seg[1][y:y+h,x:x+w]==num
  im.putalpha(Image.fromarray(np.where(alpha,pix[y:y+h,x:x+w,3],0).astype('uint8')))
  if S and key in ['sleep','j_tool','j_flat','j_push','j_side','cape','j_chest','j_upper']:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
  images[key]=im
 assert len(images)==16,images.keys()
 def raw(k):return rows[k][3]
 def pt(k):return rows[k][1:3]
 hipx,hipy=pt('hip')
 def offset(k,parent):
  x,y=pt(k);a,b=pt(parent);return complex(x-a,b-y)*.85
 def sprite(key,raw,anchor,exclude=[]):
  mask=Image.new('L',ref.size);g=ImageDraw.Draw(mask)
  for shape in [raw]+exclude:g.polygon(list(map(int,shape.split())),fill=255 if shape==raw else 0)
  mask=Image.fromarray(np.minimum(np.asarray(mask),np.array(ref)[:,:,3]))
  x,y,R,B=mask.getbbox();img=ref.crop((x,y,R,B));img.putalpha(mask.crop((x,y,R,B)));images[key]=img
  reg[key]=((R-x)*.85,(B-y)*.85,(anchor[0]-x)/(R-x),(anchor[1]-y)/(B-y))
 skull=['175 141 223 123 242 71 321 100 338 175 334 234 310 269 266 249 220 219 193 178','212 157 215 61 314 58 358 122 358 221 315 232 301 267 270 249 238 209 230 176','211 111 232 62 296 43 362 72 365 190 333 236 301 210 264 190 225 167'][idx]
 sprite('face',skull,pt('head'))
 sprite('bib',raw('collar'),pt('chest'),[skull])
 sprite('sash',raw('belt'),pt('hip'),[raw('hand0')])
 sprite('outer','160 399 232 321 285 307 239 399 212 433' if U else raw('nearFlap'),pt('hip'),[raw('hand0'),raw('fore0')])
 sprite('apron',raw('front'),pt('hip'))
 # Measured in unmirrored source coordinates, relative to 75,140.
 arms=[
 [((87,110),(83,170),(87,213),'0 129 30 78 76 46 128 43 156 78 165 122 158 146 136 132 116 143 109 168 52 181 22 210 0 186','54 171 81 164 111 174 117 212 70 225','62 218 81 207 106 206 117 216 118 235 108 249 78 252 67 244'),((229,119),(245,166),(275,145),'213 112 246 105 271 132 255 179 219 178','225 149 244 127 276 124 283 161 257 184 238 180','270 130 278 118 303 117 315 122 317 147 310 163 285 163 274 153')],
 [((88,109),(73,160),(49,193),None,None,None),((237,130),(260,169),(294,196),None,None,None)],
 [((135,98),(122,154),(133,190),'44 179 79 124 91 89 120 70 146 76 166 112 153 166 131 145 104 150','95 152 119 138 139 149 156 179 122 203','120 198 132 184 153 174 167 186 166 201 146 214 129 215'),((272,112),(286,156),(311,166),'261 107 285 100 298 130 287 161 263 154','273 156 291 126 317 147 312 182 288 180','306 157 320 146 345 153 348 166 336 192 316 194 305 183')]][idx]
 def poly(st):return ' '.join(str(int(v)+(75 if l%2==0 else 140)) for l,v in enumerate(st.split()))
 lengths=[]
 for i,(a,b,c,up,lo,fingers) in enumerate(arms):
  j=str(i);vec=lambda a,b:complex(b[0]-a[0],a[1]-b[1])*.85
  e,f=vec(a,b),vec(b,c);lengths.append((abs(e),abs(f),angle(e),angle(f)))
  for k,z in [('arm',a),('fore',b),('wrist',c)]:
   par,_,_,shape=rows[k+j];rows[k+j]=(par,z[0]+75,z[1]+140,shape)
  sprite('handRef'+j,poly(fingers) if fingers else raw('hand'+j),pt('wrist'+j))
  if not S:
   sprite('cap'+j,poly(up),pt('arm'+j))
   sprite('wrap'+j,poly(lo),pt('fore'+j))
 if not S:
  sprite('implement','344 30 458 41 455 221 397 247 381 324 391 498 356 498 359 313 359 246 362 169 322 179 331 103' if H else '380 65 482 68 485 478 378 450 378 405 383 351 398 310 396 284 393 273 405 257 380 167',(372,280) if H else (402,311),[poly(arms[1][-1])])
 if U:
  sprite('arrows',raw('quiver'),pt('quiver'))
  sprite('pendant',raw('tassel'),pt('tassel'))
 else:
  sprite('hair',raw('mane'),pt('head' if H else 'mane'),[skull])
 if not H:sprite('plait','25 339 70 273 120 217 169 194 189 90 244 43 300 59 229 105 214 187 145 232 137 254 118 272 100 282 94 302 103 343 88 349 87 363 54 367' if U else raw('braid'),pt('braid'),[skull])
 
 atlas+='\nwardrobe.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
 page=Image.new('RGBA',(2048,2048));X=Y=3;line=0
 for key,img in sorted(images.items(),key=lambda j:-j[1].height):
  w,h=img.size
  if X+w>=2046:X=3;Y+=line+6;line=0
  assert Y+h<2046
  page.paste(img,(X,Y));atlas+=f'{key}\nbounds:{X},{Y},{w},{h}\n';X+=w+6;line=max(line,h)
 page.save(d/'wardrobe.png');(d/'rig.atlas.txt').write_text(atlas)
 old=[s['name'] for s in r['slots']];new={}
 def slot(k,b,part,*dims):
  dims=dims or reg[part]
  w,h,x,y=dims;L=-w*x;T=h*y
  if k not in new:
   new[k]=part;r['slots'].append(dict(name=k,bone=b));skin[k]={}
  skin[k][part]=dict(type='mesh',vertices=[L,T,L+w,T,L+w,T-h,L,T-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],width=w,height=h,hull=0)
 def add(k,p):r['bones'].append(dict(name=k,parent=p))
 if not S:add('mantle','chest')
 if not S:add('grip','hand1');add('tip','grip')
 for j in range(12):add('fx_'+str(j),'root')
 if U:
  for j in [-1,1]:add('cord'+str(j),'grip')
  slot('feathers','wing','cape',148,184,.9,.12);slot('bolts','quiver','arrows')
 else:
  slot('maneFill','mane','cape',161,217 if H else 156,.83,.16)
  slot('locks','head' if H else 'mane','hair')

 slot('inner','lining','j_back',150,96,.5,.11)
 for i in '10':
  slot('upperLeg'+i,'thigh'+i,'j_thigh',73,99,.52,.16)
  slot('lowerLeg'+i,'shin'+i,'j_shin',49,89,.5,.15)
  skin['lowerLeg'+i]['j_shin']['uvs']=[0,.14,1,.14,1,.93,0,.93]
  for part,w,h,x,y in [('j_flat',76,49,.32,.55),('j_push',65,64,.29,.52),('land',74,48,.32,.55)]:
   key='paw'+i;slot(key,'foot'+i,part,w,h,x,y)
   if part=='land':skin[key][part]['path']='j_flat'
 for i in '10':
  if i=='0':
   slot('core','chest','j_chest',132,120,.5,.93)
   if not S:skin['core']['j_chest']['uvs']=[.19,.08,.81,.08,.81,.96,.19,.96]
   slot('chestDress','chest','bib')
   slot('farSkirt','farFlap','j_side',-95,113,.5,.12)
   slot('innerSkirt','front','j_back',177,116,.5,.1)
   slot('foldCover','nearFlap','j_side',105,115,.88,.06)
   slot('skirt','nearFlap','outer');slot('center','front','apron')
   slot('waist','belt','sash')
   if U:slot('knot','tassel','pendant')

   slot('expression','head','face')
   slot('expression','head','sleep',156 if H else 121,143,.56,.74)
   if not H:slot('braided','braid','plait')
  L,F,R,T=lengths[int(i)]
  slot('shoulder'+i,'arm'+i,'j_upper',67 if S else 44,L+23,.51,.22)
  skin['shoulder'+i]['j_upper']['uvs']=[0,.1,1,.1,1,.81,0,.81]
  slot('cuff'+i,'fore'+i,'j_fore',48 if S else 31,F+16,.5,.21)
  if not S:
   for art,pivot,rest in [('wrap','fore',T),('cap','arm',R)]:
    k=art+i;slot(k,'mantle' if k=='cap0' else pivot+i,k)
    q=skin[k][k];a=q['vertices'];q['vertices']=[u for x,y in zip(a[::2],a[1::2]) for u in ((complex(x,y)*rot(-rest)).real,(complex(x,y)*rot(-rest)).imag)]
  if i=='1' and not S:
   slot('handle','grip','j_tool',14,52,.5,.5)
   skin['handle']['j_tool']['uvs']=[.32,.46,.43,.46,.43,.58,.32,.58] if H else [.59,.66,.72,.66,.72,.76,.59,.76]
   slot('weaponSkin','grip','implement')
   if U:
    for j in [-1,1]:slot('string'+str(j),'cord'+str(j),'line',1.5,1,.5,0)
  key='glove'+i;part='handRef'+i
  slot(key,'hand'+i,part)
  if i=='1' and not S:
   slot(key,'hand1','j_palm',42,44,.46,.20)
  if U and i=='0':slot(key,'hand0','pinch',51,35,.18,.5)
 if not S:
  for oldk in ['handle','weaponSkin']:
   k='lost'+oldk;new[k]=None
   r['slots'].append(dict(name=k,bone='grip'));skin[k]=copy.deepcopy(skin[oldk])
 for j in range(12):
  key='fx_'+str(j);slot(key,key,'ring' if j<3 else ('arrow' if U else 'slash') if j<6 else 'spark',1,1,.5,.5)
 parents={b['name']:b.get('parent') for b in r['bones']}
 restpos={b['name']:complex(b.get('x',0),b.get('y',0)) for b in r['bones']}
 qa={'Idle':dict(duration=[2.24,2,2.4][idx],loop=True,mode='spine')}
 for action,N in dict(Move=[66,56,62][idx],Attack_1=52,Attack_2=58,Skill1=84,Skill2=84,Skill3=84,Skill4=84,Die=106).items():
  walk=action=='Move';dead=action=='Die';on=not(walk or dead);m=int(action[-1])-1+(2 if action.startswith('Skill') else 0) if on else 0
  anim=dict(bones={},slots={k:dict(attachment=[]) for k in old+list(new)});hit=40 if m>=2 else 22+4*m
  for f in range(N+1):
   T=f/50;t=tau*f/N;P={'root':(0j,0)};visible=dict(new)
   def E(a,b):return smooth((f-a)/(b-a))
   def pulse(a,b,c,d):return E(a,b)-E(c,d)
   def bone(k,z,A=0,scale=None):
    p,b=P[parents[k]];P[k]=(z,A);v=(z-p)*rot(-b)-restpos[k]
    tr=anim['bones'].setdefault(k,dict(translate=[],rotate=[]));tr['translate'].append(dict(time=T,x=round(v.real,4),y=round(v.imag,4)));tr['rotate'].append(dict(time=T,value=round(A-b,4)))
    if scale:tr.setdefault('scale',[]).append(dict(time=T,x=max(.001,scale[0]),y=max(.001,scale[1])))
   wind=pulse(0,hit-14,hit-11,hit) if on else 0
   strike=pulse(hit-10,hit,hit+5,N) if on else 0
   follow=pulse(hit-7,hit+4,hit+9,N) if on else 0
   landAt=[38,32,40][idx];impactAt=landAt+[29,27,32][idx]
   knee=E(8,landAt) if dead else 0;fall=E(landAt+2,impactAt) if dead else 0
   stagger=pulse(0,10,12,32) if dead else 0
   reach=[[17,32,32,4,17,25],[45,31,50,0,28,41],[4,32,7,0,40,2]][idx][m]
   jump=([0,0,39,0,0,0] if not U else [0,9,33,0,65,18])[m]*wind
   hip=complex(-16*wind+reach*strike-23*stagger-27*knee+27*fall,(493-hipy)*.85-3*cos(2*t-.4)*walk-12*wind-13*strike+jump)
   span=[64,70,73][idx]
   if dead:
    # Fold over the knees, then let the shoulders settle after contact.
    restY=span+31
    hip=complex(hip.real+16*fall,hip.imag*(1-knee)+restY*knee+(53-restY)*fall+4*pulse(impactAt,impactAt+4,impactAt+4,impactAt+13))
   if walk:hip=complex(0,min(hip.imag,22+2*span-9)-1.3*cos(2*t))
   if on:
    hip=complex(hip.real,min(hip.imag,22+jump+sqrt((2*span-1)**2-(24+abs(hip.real))**2)))
   lean=10*wind+[-12,-21,-26,13,-10,-17][m]*strike+14*stagger-20*knee-66*fall+1.8*walk*sin(t)
   if U:lean+=12*strike
   if dead:lean+=5*pulse(impactAt,impactAt+5,impactAt+6,impactAt+14)
   bone('hip',hip)
   centerTorso=hip+offset('chest','hip')*rot(lean)+14j*fall
   bone('chest',centerTorso,lean)
   def target(k):return centerTorso+offset(k,'chest')*rot(lean)
   head=target('head')+complex(0,18*fall)
   bone('head',head,lean*.78-8*knee+9*pulse(landAt+3,impactAt-4,impactAt-4,impactAt+5)*dead-7*fall+(-8 if m!=3 else 12)*strike)
   if dead and f>25:
    visible['expression']='sleep'
    if not U:visible['locks']=None
    if not H:visible['braided']=None
   drag=-8*follow+4*wind+walk*(3*sin(t-.85)-4)
   if U:
    bone('wing',target('wing'),drag-37*wind-22*strike-65*fall-25*knee*(1-fall),(1-.31*fall,1-.38*fall-.1*knee*(1-fall)))
    bone('quiver',target('quiver'),lean)
   else:
    bone('mane',target('mane'),lean*.48+drag-19*fall,(1,1-.42*fall))
   if not H:bone('braid',head+offset('braid','head')*rot(P['head'][1]),lean*.68+drag)
   bone('lining',hip,-83*fall,(1-.5*fall,1-.2*knee))
   for i in [1,0]:
    suf=str(i);sg=2*i-1;ph=(f/N+i*.5)%1;sw=max(0,2*ph-1)
    L=[64,70,73][idx]
    a=hip+sg*(9 if walk else 30)
    step=pulse(hit-14,hit-2,hit+7,N-2) if on and i else 0
    toe=-9*(not i)*strike-7*sin(tau*step)
    b=complex(sg*54+step*reach,22+jump+15*sin(pi*step)**2+motion.sole(toe,16,39,22))
    if walk:
     b,toe=motion.gait(ph,82,22,16)
     b+=sg*8
     visible['paw'+suf]='j_flat'
    if dead:
     a=hip+sg*(30-12*knee)
     j,b,toe=motion.fold(a,b,L,i,knee,fall,22)
    else:j,b=motion.solve(a,b,L)
    bone('thigh'+suf,a,angle(j-a));bone('shin'+suf,j,angle(b-j));bone('foot'+suf,b,toe)
   for k,A in [('nearFlap',drag),('front',drag*.56),('farFlap',drag*.32)]:
    bone(k,hip+(43 if k=='farFlap' else 0)*rot(-83*fall),A-(78 if k=='nearFlap' else 88)*fall+9*dead*pulse(landAt,impactAt-3,impactAt,impactAt+9),(1-.48*fall,1-.24*knee))
   bone('belt',hip,-84*fall,(1-.48*fall,1))
   if U:bone('tassel',hip+offset('tassel','hip')*rot(-84*fall)+26j*fall+10j*knee*(1-fall),drag-81*fall)
   for i in [1,0]:
    suf=str(i);sh=target('arm'+suf)+complex(-12,42 if i else 14)*fall
    L,F,A0,B0=lengths[i]
    lift=pulse(0,round(hit*.42),hit+3,N-3) if U and on else 0
    pull=pulse(round(hit*.42),hit-5,hit,hit+10) if U and on else 0
    direction=[0,-17,13,5,-31,24][m]*lift
    A=A0+walk*(4 if i and not S else 19)*cos(t)*(1 if i else -1)
    B=B0+walk*(3 if i and not S else 12)*cos(t-.32)*(1 if i else -1)
    if U:
     if i:
      A+=(38+42*pull+direction-A)*lift;B+=(118-14*pull+direction-B)*lift
      sh+=complex(-24+28*pull,20)*lift
     else:sh+=complex(33-21*pull,8)*lift
    elif H and i:
     A+=[41,18,70,32,54,12][m]*wind+[31,60,49,42,60,31][m]*strike
     B+=43*wind+[-21,-10,-35,26,14,-17][m]*strike
    else:
     strong=(i==m%2 or m>=3)
     A+=(-20 if strong else 14)*wind+([106,66,108,37,128,74][m] if strong else 15)*strike
     B+=([116,26,82,15,45,112][m] if strong else 5)*wind+([55,83,48,113,101,30][m] if strong else -16)*strike
    if dead:
     sh+=1j*(28 if S else 9)*knee*(1-fall)
     brace=pulse(landAt-9,landAt+7,landAt+10,impactAt+2)
     A+=(9-A)*knee+((57 if H else 63) if i else -42)*fall+(18 if i else 9)*brace
     B+=(15-B)*knee+(63 if i else -65)*fall+(27 if i else 15)*brace
    if i and not S:
     W=(0 if H else 2+6*lift)+2*cos(t)*walk
     W+=([38,53,68,12,62,78][m]*wind-[26,70,109,3,68,43][m]*strike) if H else direction
     if H and (not dead or f<=14):
      y=max(181*cos(radians(W))+7*abs(sin(radians(W))), -186*cos(radians(W))+45*abs(sin(radians(W))))-(complex(18.7,-4.25)*rot(W)).imag
      sh+=1j*max(0,y+L*cos(radians(A))-F*.91-sh.imag)
      B=max(B,degrees(acos(np.clip((sh.imag-L*cos(radians(A))-y)/F,-1,1))))
    if U and not i and on:
     aim=bow+rot(direction)*complex(-11-80*pull-18*pulse(hit,hit+3,hit+4,hit+10),13)-30*rot(direction)
     v=aim-sh;v*=min(1,(L+F-.3)/max(.1,abs(v)))
     solve=sh+v*(.5+(L**2-F**2)/(2*max(1,abs(v)**2)))
     joint=solve-1j*v/max(.1,abs(v))*sqrt(max(0,L**2-abs(solve-sh)**2))
     mix=pulse(0,round(hit*.42),hit+2,N-6)
     A+=(angle(joint-sh)-A)*mix;B+=((angle(sh+v-joint)-B+180)%360-180)*mix
    elbow=sh-L*1j*rot(A);wrist=elbow-F*1j*rot(B)
    bone('arm'+suf,sh,A);bone('fore'+suf,elbow,B);bone('wrist'+suf,wrist,B)
    if not S and not i:bone('mantle',sh,A0+lean+(A-A0-lean)*(.25 if H else .52)+(53 if H else 45)*fall-3*follow)
    handAngle=B-B0
    if i and not S:
     release=E(14,35) if dead else 0
     handAngle=W*(1-release)+handAngle*release
    if U and not i and on and round(hit*.34)<=f<hit+3:visible['glove0']='pinch';handAngle=direction
    bone('hand'+suf,wrist,handAngle)
    if i and not S:
     grip=wrist+rot(handAngle)*(complex(18.7,-4.25) if H else complex(13.6,-4.25))
     grip=grip*(1-release)+complex((147 if H else 118)+18*E(31,49),34+7*pulse(35,39,39,45))*release
     if dead and f>=14:
      visible['glove1']='j_palm'
      for oldk in ['handle','weaponSkin']:
       visible['lost'+oldk]=visible[oldk];visible[oldk]=None
     W+=(-90-W)*release
     if dead:
      low=max(181*cos(radians(W))+5*abs(sin(radians(W))),34*release) if H else max(90*cos(radians(W))+26*sin(radians(W)),47*release)
      grip=complex(grip.real,max(low,grip.imag))
     bone('grip',grip,W);tip=grip+rot(W)*169j;bone('tip',tip,W)
     bow=grip
   if U:
    hold=pulse(round(hit*.31),round(hit*.42),hit,hit+3) if on else 0
    rest=bow+rot(W)*complex(.5,13)
    if on and f<=hit:anchor=wrist+30*rot(handAngle)
    draw=rest*(1-hold)+(anchor if on else rest)*hold
    if on and f<=hit:
     releaseAngle=direction
     releasePos=rest
    for l in [-1,1]:
     end=bow+rot(W)*(complex(40,166) if l==1 else complex(-26,-90));k='cord'+str(l)
     bone(k,end,angle(draw-end),[1,abs(draw-end)])
   for j in range(12):
    v=0;p=0j;W=0;w=h=1;part='ring' if j<3 else 'slash' if j<6 else 'spark'
    if U and 3<=j<6:part='arrow'
    if on:
     u=E(hit-2,hit+20);burst=pulse(hit-4,hit+1,hit+4,hit+16)
     center=complex([185,186,200,112,210,187][m],[190,146,18,234,251,121][m])
     if H and m in [1,2,4,5]:center=tip
     if H and m==3:center=head+69
     if S:center=P['hand'+str(int(m%2==1))][0]+(98 if m in (2,3,4) else 62)
     if U:center=bow+rot([0,-17,13,5,-31,24][m])*(44+126*u)
     if j<3:
      q=E(hit+4*j,hit+22+4*j);p=center+complex(55*q,7*j)
      v=sin(pi*q)*(.68 if m>=2 else .25)*(j==0 or m>=2)
      w=52+234*q;h=w*[.9,.4,.17,1,.53,.24][m]
      if m==3:p=head+complex(80+q*138,0);w*=.45
     elif j<6:
      W=[-14,29,-49,0,37,-6][m]+(j-4)*11
      w=142;h=186;p=center+complex((j-4)*16,0);v=burst*.72
      if U:
       q=max(0,f-hit-3)/12;W=releaseAngle+(j-4)*(14 if m in [2,5] else 5)*E(hit,hit+4)
       p=(draw if f<hit else anchor+(releasePos-anchor)*E(hit,hit+3))+rot(W)*(77+218*q);h=21;w=154
       v=pulse(round(hit*.42),round(hit*.6),hit+6,hit+14)*(1 if j==4 else E(hit,hit+3)*(m>=2))
      elif H and m in (2,3):v=0
     else:
      W=(j-6)*60+13*m+15*sin(j*3);w=22+11*(j%3);h=7;p=center+rot(W)*(16+54*u+6*(j%3));v=burst*.74
    if U and j>=6 and on:v*=.48
    if dead and j<3:
     q=E(64+j*2,83+j*2);p=complex(78,9+j*6);v=sin(pi*q)*.5;w=253*q;h=27*q
    k='fx_'+str(j);bone(k,p,W,(max(.01,w),max(.01,h)));anim['slots'][k].setdefault('alpha',[]).append(dict(time=T,value=v))
   for k in anim['slots']:
    anim['slots'][k]['attachment'].append(dict(time=T,name=visible.get(k)))
   if dead:motion.drape(r,anim,P,T)
  def split(x,start,end):
   if isinstance(x,dict):return {k:split(v,start,end) for k,v in x.items()}
   return [dict(v,time=round(v['time']-start/50,4)) for v in x if start<=round(v['time']*50)<=end]
  clips=[(action,0,N)] if m<2 else [('S'+action[-1]+'_Gong',0,28),('S'+action[-1]+'_Tung',28,N)]
  for k,a,b in clips:
   clip=split(anim,a,b)
   for slot in clip['slots'].values():
    track=slot['attachment'];slot['attachment']=[v for i,v in enumerate(track) if not i or v['name']!=track[i-1]['name']]
   r['animations'][k]=clip;qa[k]=dict(duration=(b-a)/50,loop=k in ['Idle','Move'],mode='spine')
 import hashlib
 obj=r
 obj['skeleton']['hash']=hashlib.sha256(json.dumps(obj['animations']).encode()).hexdigest()[:24]
 (d/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 only=set(sys.argv[2:]) or None
 if only and not (d/'qa.json').exists():(d/'qa.json').write_text('{}')
 for k in (only or qa):shutil.rmtree(d/k,ignore_errors=True)
 render(d,d,qa,ss=2,camera=.79,only=only)
if __name__=='__main__':run(sys.argv[1])