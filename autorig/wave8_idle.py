from wave8_layout import *
def run(n):
 d=D/n;d.mkdir(exist_ok=True,parents=True)
 left,right,rows=layout(n)
 ref=source_image(n)
 center=rows['hip'][1];scale=.85
 h,w=500,500
 fg=np.array(ref)[:,:,3]>15
 own=np.full((h,w),list(rows).index('chest'),np.int32)
 for i,(k,(p,x,y,poly)) in enumerate(rows.items()):
  if poly:cv2.fillPoly(own,[np.array(poly.split(),np.int32).reshape(-1,2)],i)
 own[~fg]=-1
 bones=[dict(name='root')];points={'root':(center,493)}
 def add(k):
  if k in points:return
  p,x,y,_=rows[k];add(p);points[k]=(x,y)
  bones.append(dict(name=k,parent=p,x=(x-points[p][0])*scale,y=(points[p][1]-y)*scale))
 for k in rows:add(k)
 skin={};slots=[];anim={'bones':{}}
 r=dict(skeleton=dict(hash='molan-human-'+n,spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations={'Idle':anim})
 tex=Image.new('RGBA',(2048,2048));atlas='rig.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
 step=10
 grid=np.zeros((len(rows),h//step+2,w//step+2),float)
 masks={}
 for i,k in enumerate(rows):
  if k.startswith('wrist') or k=='hip':continue
  mask=(own==i).astype(np.uint8)
  if not np.any(mask):continue
  masks[k]=mask
  grid[i,:len(mask[::step]),:len(mask[0,::step])]=cv2.GaussianBlur(mask.astype('float32'),(35,35),7)[::step,::step]
 from functools import lru_cache
 @lru_cache(None)
 def weights(x,y):
  if y>=450:
   anchor='weapon' if n=='Ho' and x>=350 else 'foot0' if x<center else 'foot1'
   px,py=points[anchor]
   return [1,list(points).index(anchor),(x-px)*scale,(py-y)*scale,1]
  m=grid[:,y//step,x//step].copy()
  if not m.any():
   a,b=y//step,x//step;m=grid[:,max(0,a-1):a+2,max(0,b-1):b+2].sum((1,2))
  if not m.any():m[1]=1
  ids=np.argsort(-m)[:4];ids=ids[m[ids]>.015*m.max()]
  vals=[len(ids)]
  for i in ids:
   key=list(rows)[i];px,py=points[key]
   vals.extend([list(points).index(key),(x-px)*scale,(py-y)*scale,float(m[i]/sum(m[ids]))])
  return vals
 X=Y=4;line=0
 for k,mask in masks.items():
  mask=cv2.dilate(mask,np.ones((5,5),np.uint8))*fg
  l,t,W,H=cv2.boundingRect(mask);R=ceil((l+W+1)/step)*step;B=ceil((t+H+1)/step)*step;l=(l-1)//step*step;t=(t-1)//step*step
  W=R-l;H=B-t
  if X+W+4>2048:X=4;Y+=line+6;line=0
  assert Y+H<2048
  part=ref.crop((l,t,R,B));part.putalpha(Image.fromarray(mask[t:B,l:R]*np.asarray(part)[:,:,3]))
  tex.paste(part,(X,Y));atlas+=f'{k}\nbounds:{X},{Y},{W},{H}\n';line=max(line,H);X+=W+6
  vs=[];uv=[];tri=[];ids={}
  for y in range(t,B,step):
   for x in range(l,R,step):
    if not np.any(mask[y:y+step,x:x+step]):continue
    q=[]
    for u,v in [(x,y),(x+step,y),(x+step,y+step),(x,y+step)]:
     if (u,v) not in ids:
      ids[u,v]=len(ids);vs.extend(weights(u,v));uv.extend([(u-l)/W,(v-t)/H])
     q.append(ids[u,v])
    tri.extend([q[0],q[1],q[2],q[2],q[3],q[0]])
  slots.append(dict(name=k,bone=k,attachment=k))
  skin[k]={k:dict(type='mesh',vertices=vs,uvs=uv,triangles=tri,width=W,height=H,hull=0)}
 N={'Ho':112,'Soi':100,'Ung':120}[n]
 for k in rows:
  a=[];z=[]
  for f in range(0,N+1,2):
   t=tau*f/N
   wave=lambda lag:sin(t-lag)+sin(lag)
   v=0;x=y=0
   if k=='chest':y=2.35*sin(t);v=.63*sin(t)
   if k=='head':v=-1.15*wave(.43);y=.65*wave(.45)
   if k in ('mane','tail','wing'):v=1.6*wave(.6)
   if k in ('wingMid','maneTip','tailTip','wingTip'):v=(3 if k=='tailTip' else 1.5)*wave(1.15)
   if k in ('braid','ribbon','tassel'):v=2.6*wave(.86)
   if k in ('front','nearFlap','farFlap'):v=1.1*wave(.75+list(rows).index(k)*.09)
   if k=='arm0':v=1.5*sin(t)
   if k=='fore0':v=-1.8*wave(.32)
   if k=='arm1':v=-1.3*sin(t)
   if k=='fore1':v=.65*wave(.35)
   if k=='collar':v=.6*wave(.28);y=.55*sin(t)
   if k=='weapon' and n=='Ung':v=1.1*wave(.5)
   if k=='wrist1' and n=='Ho':x=-1.1*sin(t);y=-2.7*sin(t)
   a.append(dict(time=f/50,value=round(v,5)));z.append(dict(time=f/50,x=round(x,5),y=round(y,5)))
  tr={}
  if any(i['value'] for i in a):tr['rotate']=a
  if any(i['x'] or i['y'] for i in z):tr['translate']=z
  if tr:anim['bones'][k]=tr
 if n=='Soi':bones[0]['scaleX']=-1
 tex.save(d/'rig.png');(d/'rig.atlas.txt').write_text(atlas);(d/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 shutil.rmtree(d/'Idle',ignore_errors=True)
 render(d,d,{'Idle':dict(duration=N/50,mode='spine',loop=True)},ss=2,camera=1.16)
if __name__=='__main__':run(sys.argv[1])
