"""Regenerate only selected animation timelines against the approved rig exports."""
from audit456 import *
import hashlib,sys,os
os.chdir(ROOT)
dest=out.parent/'fix456'
jobs={56:('coha_full42','Move'),59:('molan3_full','S3_Gong','S3_Tung'),63:('wave5_v32','Move','Die'),67:('wolf67_v32','Move','Die')}
def eyelids(r,n):
 # A separate face mesh for Die, sampling the same atlas. Collapse only the eye aperture.
 skin=r['skins'][0]['attachments']['head']
 head=skin['head'];w,h=(351,364) if n==63 else (376,363)
 xs=([(0,264,297,0),(181,264,297,0),(194,263,296,1),(219,264,297,1),(240,268,297,1),(250,273,297,1),(264,273,297,0),(274,277,297,1),(282,274,297,1),(290,268,297,1),(297,268,297,0),(351,268,297,0)] if n==63 else [(0,213,235,0),(246,213,235,0),(258,214,235,1),(270,218,238,1),(285,224,240,1),(300,229,237,1),(309,229,237,0),(376,229,237,0)])
 v=[];uv=[];tri=[];delta=[]
 for i,(x,a,b,g) in enumerate(xs):
  for j,y in enumerate([0,a-25,a-6,a,b,b+22,h]):
   u=x/w;t=y/h
   uv.extend([u,t]);v.extend([(u-.5)*head['width'],(.91-t)*head['height']])
   delta.extend([0,-g*(b-a)*[0,0,.42,.53,-.45,0,0][j]*head['height']/h])
   z=i*7+j
   if i*j:tri.extend([z-8,z-1,z,z-8,z,z-7])
 skin['restFace']=dict(head,path='head',vertices=v,uvs=uv,triangles=tri,hull=0)
 a=r['animations']['Die'];a['slots']['head']['attachment']=[dict(time=0,name='restFace')]
 a['attachments']['default']['head']={'restFace':{'deform':[dict(time=0),dict(time=.34),dict(time=.55,vertices=delta),dict(time=1.8,vertices=delta)]}}

def make(n):
 file,*keys=jobs[n]
 s=Path(file+'.py').read_text()
 s=re.sub("D=ROOT.parent/.*","D=ROOT.parent/'workspace/autorig/fix456'",s)
 p=dest/str(n);old=out/str(n)
 def splice(a,b,new):
  nonlocal s
  i=s.index(a);s=s[:i]+new+s[s.index(b,i):]
 if n==56:
  s=s.replace('1-4*phase if phase<=.5 else -cos(pi*sw)','1-4*phase if phase<=.5 else -1-2*sw+12*sw**2-8*sw**3')
  splice('    # Match ground','   if dead:',"""    # Roll around toe then heel using one continuous outline.
    toe=-14*(ease((phase-.415)/.16)-ease((phase-.575)/.18))+8*(ease((phase-.755)/.14)-ease((phase-.895)/.105))
    pivot=complex(29 if toe<0 else -10,-55)
    ankle+=complex(0,57-base['boot'+suf].imag)+pivot*(1-rot(toe))
""")
  splice("    variant='flat'","    a=anim", "    variant='flat'\n")
  s=s.split('only=set(sys.argv')[0]
 elif n==59:
  splice('      # Cut upward','     if die:',"""      # Shoulder leads, club trails, then carries past contact.
      def path(points):
       return points[0][1]+sum((b-a)*ease(t,u) for (t,a),(u,b) in zip(points,points[1:]))
      A=path([(0,lean+51),(22,10),(40,95),(45,102),(N,lean+51)])
      B=path([(0,lean+111),(25,51),(40,123),(46,135),(N,lean+111)])
      W=path([(0,lean+157),(24,172),(40,31),(46,21),(N,lean+157)])
""")
 else:
  splice('      x=base+stride','     else:\n      b=complex(sign',"""      x=base+stride*(1-4*u if u<=.5 else -1-2*swing+12*swing**2-8*swing**3)
      lift=(12 if wolf else 10)*sin(pi*swing)**2
      toe=-(10 if wolf else 13)*(E((u-.42)/.17)-E((u-.59)/.18))+7*(E((u-.77)/.13)-E((u-.9)/.1))
      tip=(32 if wolf else 25) if toe<0 else -10
      b=complex(x,17+lift+tip*sin(-radians(toe)))
""")
  s=s.replace('123-3.6*cos','122.5-3.1*cos')
  splice("    bone('hip','root',hip)","    chest=hip", """    if die:
     kneel=ease(4,27) if wolf else ease(6,31)
     fall=ease(24,51) if wolf else ease(33,60)
     recoil=pulse(0,8,9,21)
     settle=pulse(51,56,56,66) if wolf else pulse(60,65,65,76)
     if wolf:
      hip=complex(-10*recoil-16*kneel+32*fall,124-59*kneel-13*fall+4*settle)
      lean=12*recoil-9*kneel+91*fall-6*settle
     else:
      hip=complex(-9*recoil-16*kneel+30*fall,124-58*kneel-16*fall+3*settle)
      lean=9*recoil-21*kneel-60*fall+5*settle
    bone('hip','root',hip)
""")
  splice('      # Fold the femur','     thigh,shin,foot=',"""      # Keep the rear knee tucked; extend the outer leg on the back fall.
      a=hip+rot(base,0,(-14 if not wolf else 12)*fall)
      tuck=ease(8 if i else 3,34 if i else 26)
      if wolf:
       x=(38 if i else -38)+(31 if i else 24)*tuck+(64 if i else 101)*fall
       toe=(20 if i else 51)*fall
       b=complex(x,17+(4 if i else 7)*fall)
      else:
       x=(34 if i else -34)-(45 if i else 16)*tuck-(37 if i else 26)*fall
       toe=-36*tuck-24*fall
       b=complex(x,17+14*tuck-2*fall)
      diff=b-a
      knee=(a+b)/2+1j*diff/abs(diff)*sqrt(max(0,55**2-abs(diff)**2/4))
      if not wolf:
       # Land on the knees before sliding the boot back along the ground.
       knee=knee*(1-tuck)+complex((36 if i else 3)-((28 if i else 23)*fall),23+4*i)*tuck
""")
  s=s.replace("116*fall;B=B*(1-fall)+85*fall","(62 if wolf else 98)*fall;B=B*(1-fall)+(36 if wolf else 76)*fall")
  s=s.replace("hand=wrist+rot(0,-15,palm)","if die:palm=B\n     hand=wrist+rot(0,-15,palm)")
  s=s.replace('lean*.76-13*kneel-7*fall','lean*.84-12*kneel+(20 if wolf else -6)*fall-5*settle if die else lean*.76')
  s=s.replace('-17*kneel-56*ease(33,61)*fall','-17*kneel+(88 if wolf else -48)*fall')
  s=s.replace('A=A*(1-fall)+47*fall;B=B*(1-kneel)+59*kneel-14*fall;W=W*(1-kneel)-12*kneel+12*fall',"""A=A*(1-kneel)+(61 if wolf else 32)*kneel+(30 if wolf else -69)*fall
       B=B*(1-kneel)+(65 if wolf else 57)*kneel+(22 if wolf else -112)*fall
       W=W*(1-ease(4,27))+(-6 if wolf else -9)*pulse(4,27,27,41)""")
  splice('      release=ease(41,56)',"      bone('grip'", """      release=(ease(14,32) if wolf else ease(24,42)) if die else 0
      grip=hand
      if die:
       ground=complex(49+58*ease(27,47),51+6*pulse(32,36,36,42)) if wolf else complex(53+114*ease(29,61),15+5*pulse(42,46,46,52))
       grip=hand*(1-release)+ground*release
       grip=complex(grip.real,max(grip.imag,ground.imag-155*sin(radians(W))))
""")
 if n!=56:s=s.split(' for k in qa:shutil.rmtree')[0]+f'\nrun({n})\n'
 ns={'__name__':'regen'}
 exec(compile(s,file,'exec'),ns)
 r=json.loads((old/'rig.json').read_text());new=json.loads((p/'rig.json').read_text())
 assert r['bones']==new['bones'] and r['slots']==new['slots'] and r['skins']==new['skins'],n
 assert (old/'rig.json').read_bytes()==(source(n)/'rig_json.txt').read_bytes()
 for k in keys:
  r['animations'][k]=new['animations']['Walk' if n in [63,67] and k=='Move' else k]
  shutil.rmtree(p/k,ignore_errors=True)
 if n in [63,67]:eyelids(r,n)
 for x in [*old.glob('*.png'),old/'rig.atlas.txt']:shutil.copyfile(x,p/x.name)
 r['skeleton']['hash']=hashlib.sha256(json.dumps(r).encode()).hexdigest()[:24]
 (p/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 qa=json.loads((old/'qa.json').read_text());qa['Move']['loop']=True
 (p/'qa.json').write_text('{}')
 render(p,p,qa,ss=2,only=set(keys),camera=cameras[n])
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):make(n)
