import cv2,numpy as np
def rebuild(r,out,page):
 sheet=cv2.imread(str(out.parent/'parts.png'),-1)
 skin=r['skins'][0]['attachments']
 names=['thigh','greave','boot','pauldron','brace','fist','palm','mane','lock']
 for i,name in enumerate(names):
  y,x=divmod(i,3);tile=sheet[418*y:418*y+418,418*x:418*x+418]
  a,b,w,h=cv2.boundingRect((tile[:,:,3]>14).astype('uint8'))
  tile=tile[b-3:b+h+3,a-3:a+w+3];h,w=tile.shape[:2]
  X=790+x*410;Y=650+y*410
  assert not page[Y:Y+h,X:X+w,3].any()
  page[Y:Y+h,X:X+w]=tile
  with (out/'rig.atlas.txt').open('a') as fp:fp.write(f'v7{name}\nbounds:{X},{Y},{w},{h}\n')
 def mesh(slot,name,x,y,w,h):
  skin[slot]={slot:dict(type='mesh',path='v7'+name,width=w,height=h,vertices=[x,y,x+w,y,x+w,y-h,x,y-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],hull=4)}
 B={b['name']:b for b in r['bones']}
 def joint(n,parent,x,y):B[n].clear();B[n].update(name=n,parent=parent,x=x,y=y)
 for m,s in enumerate('LR'):
  k=str(m)
  joint('leg'+k,'hip',(-30,30)[m],-39);joint('shin'+k,'leg'+k,0,-54);joint('foot'+k,'shin'+k,0,-49)
  mesh('leg'+k,'thigh',-17,13,34,75);mesh('shin'+k,'greave',-16,12,32,69);mesh('foot'+k,'boot',-14,16,49,34)
  joint('arm'+s,'body',(-34,37)[m],(37,34)[m]);joint('elbow'+s,'arm'+s,0,-41);joint('wrist'+s,'elbow'+s,0,-35)
  mesh('arm'+s,'pauldron',-22,16,43,66);mesh('elbow'+s,'brace',-12,11,24,54)
  for n in ('silk'+s,'sleeve'+s):
   r['slots']=[v for v in r['slots'] if v['name']!=n];skin.pop(n)
 mesh('wristL','palm',-30,12,43,23);mesh('wristR','fist',-12,22,24,36)
 joint('hair','head',-35,39)
 r['slots'].insert(0,dict(name='lock',bone='hair',attachment='lock'))
 mesh('lock','lock',-118,5,119,146)
 skin['hair']['hair']['path']='v7mane'
 # Constrain the robe mesh to its connected fabric, excluding stray old gold fragments.
 import re
 x,y,w,h=map(int,re.search(r'\ncoat\nbounds:([0-9,]+)',(out/'rig.atlas.txt').read_text())[1].split(','))
 _,labels,stats,_=cv2.connectedComponentsWithStats((page[y:y+h,x:x+w,3]>32).astype('uint8'))
 fabric=labels==(1+stats[1:,4].argmax())
 verts=[];uv=[];tri=[]
 for j in [0,15,30,45,55,60,64,68,72,76,80,84,88,94,100,112,124,137]:
  cols=np.where(fabric[max(0,j-4):j+5].any(axis=0))[0]
  for xx in (max(0,int(cols.min())-2),min(w,int(cols.max())+3)):
   verts.extend([xx-72,15-j]);uv.extend([xx/w,j/h])
  a=len(verts)//2-4
  if a>=0:tri.extend([a,a+1,a+2,a+2,a+1,a+3])
 skin['coat']['coat'].update(vertices=verts,uvs=uv,triangles=tri,hull=0)
