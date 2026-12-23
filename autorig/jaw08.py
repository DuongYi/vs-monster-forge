from PIL import Image
from engine import ROOT
def attach(out,rig,a):
 tex=Image.open(out/'rig.png').convert('RGBA')
 jaw=Image.open(ROOT/'assets08/jaw.png').convert('RGBA')
 jaw=jaw.crop(jaw.getchannel('A').point(lambda v:255 if v>30 else 0).getbbox()).resize((144,46),Image.Resampling.LANCZOS)
 tex.paste(jaw,(20,600))
 for y in range(32):
  for x in range(32):tex.putpixel((200+x,600+y),(44+int(y*2.3),14+y//3,27+y//2,255))
 tex.save(out/'rig.png')
 with (out/'rig.atlas.txt').open('a') as f:f.write('\n'.join(['mandible','bounds:20,600,144,46','mouth','bounds:200,600,32,32','']))
 names=[b['name'] for b in rig['bones']]
 head=names.index('head');hinge=len(names)
 rig['bones'].append(dict(name='jaw',parent='head',x=20,y=-32))
 def mesh(name,path,pts,uv,tri):
  vs=[]
  for x,y,j in pts:vs.extend([1,hinge if j else head,x-(378 if j else 358),(271 if j else 239)-y,1])
  rig['slots'].append(dict(name=name,bone='head',attachment=name))
  rig['skins'][0]['attachments'][name]={name:dict(type='mesh',path=path,vertices=vs,uvs=uv,triangles=tri,hull=len(pts),width=72,height=23)}
 quad=[0,1,2,0,2,3];uv=[0,0,0,1,1,1,1,0]
 mesh('throat','mouth',[(377,270,0),(379,271,1),(421,281,1),(426,280,0)],uv,quad)
 mesh('lowerJaw','mandible',[(361,271,1),(361,294,1),(428,294,1),(428,271,1)],uv,quad)
 for i,poly in enumerate([[(391,274),(390,311),(399,304),(407,281)],[(424,279),(413,305),(420,304),(432,281)],[(377,263),(377,269),(406,281),(430,280),(430,262)]]):
  mesh('upper'+str(i),'body',[(x,y,0) for x,y in poly],[v for x,y in poly for v in ((x-59)/382,(y-124)/338)],quad+([0,3,4] if len(poly)>4 else []))
 curves={'Attack_1':[(0,0),(.15,9),(.32,34),(.43,39),(.54,0),(.62,0),(.71,5),(1,0)],
 'S1_Gong':[(0,6),(.5,8),(1,6)],'S1_Tung':[(0,6),(.17,14),(.37,46),(.57,48),(.73,40),(.94,4),(1,0)],
 'Attack_2':[(0,0),(.45,6),(.63,15),(.8,0),(1,0)],'S2_Tung':[(0,0),(.43,22),(.61,4),(1,0)]}
 for k,curve in curves.items():
  rig['animations'][k]['bones']['jaw']={'rotate':[dict(time=round(t*a[k]['duration'],7),value=-deg) for t,deg in curve]}
