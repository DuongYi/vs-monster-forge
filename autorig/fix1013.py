"""Motion revision built from each approved wave generator, preserving Idle, Move and the atlas."""
from audit1013 import *
import motion789 as motion
import hashlib,sys,os
from math import *
dest=out.parent/'fix1013'
families={'64':'wave10_v2','65':'wave10_v2','66':'wave11_v2','68':'wave11','68_TL':'wave11_v2','69':'wave12_v2','70':'wave12_v2','70_3':'wave12_v2'}
# knee landing, shoulder landing, pelvis at rest, lateral travel
poses={'64':(29,59,65,22),'65':(33,64,65,12),'66':(34,63,66,29),'68':(24,54,65,15),'68_TL':(28,58,66,22),'69':(28,55,59,1),'70':(33,62,63,-18),'70_3':(30,58,54,21)}
def settle_cloth(r,anim,P,t):
 # Resolve floor contact in world space and distribute the displacement back
 # to every influencing bone in Spine's weighted deform order.
 bones=[v['name'] for v in r['bones']]
 for slot in r['slots']:
  k=slot['name'];name=slot.get('attachment')
  if not k.startswith(('fold','panel','train','cuff','drape','under','lining','skirt','front','rearFold','hem','pendant','jade','sleeve')) or not name:continue
  mesh=r['skins'][0]['attachments'][k][name]
  v=mesh['vertices'];weighted=len(v)!=len(mesh['uvs']);off=[];i=0
  while i<len(v):
   if weighted:
    count=int(v[i]);i+=1
    parts=[(bones[int(v[h])],*v[h+1:h+4]) for h in range(i,i+count*4,4)]
    i+=count*4
   else:
    parts=[(slot['bone'],v[i],v[i+1],1)];i+=2
   point=0j;axes=[]
   for b,x,y,w in parts:
    z,angle=P[b];R=complex(cos(radians(angle)),sin(radians(angle)))
    scale=anim['bones'][b].get('scale',[{'x':1,'y':1}])[-1]
    X,Y=scale['x'],scale['y']
    point+=w*(z+complex(x*X,y*Y)*R);axes.append((R,X,Y))
   dy=0 if point.imag>=19 else 3+16*exp((point.imag-19)/16)-point.imag
   for R,X,Y in axes:
    d=complex(-.28*dy,dy)/R
    off.extend([round(d.real/X,4),round(d.imag/Y,4)])
  track=anim.setdefault('attachments',{}).setdefault('default',{}).setdefault(k,{}).setdefault(name,{'deform':[]})['deform']
  track.append(dict(time=t,vertices=off) if any(off) else dict(time=t))

def build(n):
 fn=families[n];s=(ROOT/(fn+'.py')).read_text()
 def sub(a,b):
  nonlocal s
  assert a in s,a
  s=s.replace(a,b)
 def splice(a,b,v):
  nonlocal s
  start=s.index(a);s=s[:start]+v+s[s.index(b,start):]
 sub(' d=D/n;', ' d=dest/n;')
 sub('knee=ease(6,24)*dead;fall=ease(32,56)*dead;',"""land,impact,floorY,travel=poses[n]
   knee=ease(6,land)*dead;fall=ease(land+3,impact)*dead;""")
 sub('   hip+=1j*((91-hip.imag)*knee-25*fall+6*pulse(56,59,59,66)*dead)',"""   if on:
    hip=complex(.78*advance,hip.imag-7*strike-3*wind)
   if dead:
    restY=(469-cy-26)/2+5+39
    hip=complex(-19*shock-24*knee+travel*fall,(493-cy)*(1-knee)+restY*knee+(floorY-restY)*fall+4*pulse(impact,impact+4,impact+4,impact+13))
    lean+=5*pulse(impact,impact+4,impact+5,impact+14)""")
 splice('    foot=complex(x-cx','   assert len(P)',"""    L=(y-cy-26)/2+5
    # Plant the support foot while the forward foot takes an actual step.
    reach=[36,23,40,45,12,32][m]
    stepIn=pulse(hit-15,hit-2,hit+7,N-3) if on and j else 0
    toe=-10*strike*(not j)-6*sin(tau*stepIn)
    height=493-y
    foot=complex(x-cx+reach*stepIn,height+jump+15*sin(pi*stepIn)**2+motion.sole(toe,13,36,height))
    if dead:
     top=hip+(rest['thigh'+a]-rest['hip'])*(1-knee)+complex(21 if j else -21,-8)*knee
     kneePos,foot,toe=motion.fold(top,foot,L,j,knee,fall,height)
    else:
     kneePos,foot=motion.solve(top,foot,L)
    put('thigh'+a,top,angle(kneePos-top));put('shin'+a,kneePos,angle(foot-kneePos));put('foot'+a,foot,toe)
   if dead:settle_cloth(out,anim,P,time)
""")
 # Retain the complete original loop timelines, including their slot changes.
 sub("  walk=action=='Move';","  if action in ('Idle','Move'):continue\n  walk=action=='Move';")
 if n in ('64','65'):
  sub('1-.69*fall,1-.45*knee','1-.46*fall,1-.31*knee')
  sub('a.real*(1-.69*fall)','a.real*(1-.49*fall)')
  sub('38*knee','32*knee+8*dead*pulse(land,impact-5,impact,impact+9)')
  sub('loose=ease(10,36)*dead','loose=ease(14,38)*dead')
  sub('(1-ease(9,23)*dead)','(1-ease(14,28)*dead)')
  sub('complex(-78,46+8*pulse(36,39,39,45))','complex(-76-12*ease(36,50),46+6*pulse(38,41,41,47))')
  sub('complex(-34,-43)*fall','complex(-24,-27)*fall')
  sub('strike-4*step+12*knee)','strike-4*step+12*knee+40*fall)')
  sub("    put('hand0',z,W*(1-knee)-24*knee)", """    if dead:
     z+=(P['fore0'][0]+complex(-16,-37)-z)*ease(15,impact)
    put('hand0',z,W*(1-knee)-24*knee-47*fall)""")
  sub('lean*.82-7*knee','lean*.82-7*knee+7*dead*pulse(land+4,impact-4,impact-4,impact+6)')
 if n in ('66','68','68_TL'):
  sub('if ix==1 else -43','if ix==1 else -27')
  sub('lean*.87-10*knee','lean*.87-10*knee+8*dead*pulse(land+4,impact-4,impact-4,impact+6)')
  sub('complex(64+side*35+98*fall,29+8*j)','complex(67+side*35+(80+18*j)*fall,30+8*j+28*(1-fall))')
  if n=='66':
   sub('settle=dead*ease(5+8*(1-u),25+6*(1-u))','settle=dead*ease(9+9*u,land+8*u)')
   sub('wave=25*sin','wave=20*sin')
   sub('settle=dead*ease(9+9*u,land+8*u)','settle=dead*ease(3+3*u,24+3*u)')
   sub('(-90+side*(84+5*sin(9*u)))','(-90+side*(81+8*sin(11*u)+3*sin(17*u)))')
   sub('1-.69*knee','1-.53*knee')
  if n=='68':
   sub('rear=rear*(1-fall)+complex(37,21)*fall',"""release=ease(land+3,impact-3)*dead
    rear=rear*(1-release)+complex(46+18*ease(impact-5,impact+6),24+4*pulse(impact-3,impact,impact+1,impact+6))*release""")
   sub('if S:target=rear+j*(79+31j)*rot(pitch)',"""if S:
     target=rear+j*(79+31j)*rot(pitch)
     relax=dead*ease(land+6+j*4,impact+3+j*3)
     target=target*(1-relax)+complex(48+108*j,31+6*j)*relax""")
  if n=='68_TL':
   sub('maceA=-5*step+3*breath+35*wind','maceA=-5*step+3*breath+23*wind')
   sub('[-107,-149,-155,-83,-52,-129]','[-125,-139,-145,-99,-67,-131]')
   sub('if K:p+=60;v*=.75','if K:p+=66;v*=.55')
   sub("     upper=upper*(1-knee)", "     upper+=7*swing(1)\n     upper=upper*(1-knee)")
   sub('upper=upper*(1-knee)+knee*(14-12*fall)','upper=upper*(1-knee)+knee*(24-6*fall)')
   sub('lower=lower*(1-knee)+knee*(39-26*fall)','lower=lower*(1-knee)+knee*(45-15*fall)')
   sub("put('weapon',P['hand0'][0],A);center", """drop=dead*ease(land-3,impact-5)
    grip=P['hand0'][0]*(1-drop)+complex(36+22*ease(impact-6,impact+6),23+5*pulse(impact-5,impact-2,impact-1,impact+4))*drop
    put('weapon',grip,A*(1-drop)-122*drop);center""")
 if fn=='wave12_v2':
  splice('    hip=complex(-24*knee','   put(\'hip\'', '')
  sub('-73*u+6*sin(pi*u)','-67*u+8*sin(pi*u)')
  sub('-dx*.36-19*u+8*sin(u*pi)','-dx*.31-13*u+11*sin(u*pi)')
  sub('1-.32*knee-.31*fall,1-.52*knee+.41*fall','1-.24*knee-.29*fall,1-.43*knee+.34*fall')
  sub('target=target*(1-support)+brace*support','target=target*(1-support)+(brace+12j*(1-turn))*support')
  sub('max(14,lower.imag)','max(21,lower.imag)')
  sub('support=dead*ease(10+j*4,31+j*3) if not K else dead*ease(31+j*3,45+j*3)','support=dead*ease(10+j*4,31+j*3) if not K else dead*ease(32+j*3,45+j*3)')
  sub('reach=ease(33+4*j,57+6*j)','reach=ease((39 if K else 33)+4*j,57+6*j)')
 s=s.split(" (d/'rig.json').write_text")[0]+" return out\n"
 ns=dict(dest=dest,motion=motion,poses=poses,settle_cloth=settle_cloth)
 exec(compile(s,fn,'exec'),ns)
 r=ns['run'](n);p=dest/n;old=out/n
 base=json.loads((old/'rig.json').read_text())
 assert all(base[k]==r[k] for k in ['slots','bones','skins'])
 assert (source(n)/'rig_json.txt').read_bytes()==(old/'rig.json').read_bytes()
 for x in [*old.glob('*.png'),old/'rig.atlas.txt']:shutil.copyfile(x,p/x.name)
 base['animations'].update(r['animations'])
 base['skeleton']['hash']=hashlib.sha256(json.dumps(base['animations']).encode()).hexdigest()[:24]
 (p/'rig.json').write_text(json.dumps(base,separators=(',',':')))
 qa=json.loads((old/'qa.json').read_text())
 if not (p/'qa.json').exists():(p/'qa.json').write_text('{}')
 only=set(sys.argv[2:]) or set(r['animations'])
 for k in only:shutil.rmtree(p/k,ignore_errors=True)
 render(p,p,qa,ss=2,only=only,camera=cameras[n])
if __name__=='__main__':
 os.chdir(ROOT);build(sys.argv[1])
