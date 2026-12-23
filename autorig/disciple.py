"""Refit disciple costume with UV strips, continuous waist seam and hinged robe."""
from standard import *
from math import sin,cos,pi
from copy import deepcopy
base=ROOT.parent/'workspace/autorig/batch2-die/56'
out=base.parents[1]/'disciple-v3/56'
out.mkdir(exist_ok=True,parents=True)
rig=read(base/'rig.json');skin=rig['skins'][0]['attachments']
bones=rig['bones'];pos={'root':(230.35,494)}
for b in bones[1:]:
 x,y=pos[b['parent']];pos[b['name']]=(x+b['x'],y-b['y'])
page=cv2.imread(str(base/'rig.png'),-1)
src=cv2.imread(str(next((ROOT.parents[1]/'fights-break-sphere-client/Assets/Monster').glob('56 */1.png'))),-1)
atlas=(base/'rig.atlas.txt').read_text()
# Repack only used sprite regions. The bounds in each row follow the textile outline.
old=atlas.splitlines();atlas='rig.png\nsize:1024,1024\nfilter:Linear,Linear\npma:false\n'
textures={}
for k in ['fx_0','fx_1','fx_2','fx_3','head','hair','foot0','foot1','wand']:
 x,y,w,h=map(int,old[old.index(k)+1][7:].split(','));textures[k]=page[y:y+h,x:x+w].copy()
def strip(k,rows):
 # y, left and right sampling boundary, optional extended silhouette x0,x1 and y
 left=min(r[1] for r in rows)-1;right=max(r[2] for r in rows)+1;top=min(r[0] for r in rows)-1;bot=max(r[0] for r in rows)+1
 w=right-left;h=bot-top;textures[k]=src[top:bot,left:right]
 ox,oy=pos[k];v=[];uv=[];tr=[]
 for i,row in enumerate(rows):
  y,l,r=row[:3];a,b=row[3:5] if len(row)>3 else (l,r);z=row[5] if len(row)>5 else y
  v.extend([a-ox,oy-z,b-ox,oy-z]);uv.extend([(l-left)/w,(y-top)/h,(r-left)/w,(y-top)/h])
  j=2*i
  if i:tr.extend([j-2,j-1,j+1,j+1,j,j-2])
 skin[k]={k:dict(type='mesh',vertices=v,uvs=uv,triangles=tr,hull=0,width=w,height=h)}
strip('body',[(266,216,229,211,234),(277,220,237,193,252),(290,221,253,185,260),(312,220,262,180,266),(327,210,263,184,266),(336,207,261,188,265),(345,206,260,191,265),(354,205,260,191,262),(359,204,261,195,263)])
strip('arm0',[(266,183,207),(276,171,215),(288,161,222),(305,151,225),(317,147,222),(324,149,212),(330,160,207),(339,163,204),(346,166,201),(351,173,199,172,196)])
strip('hand0',[(340,175,190,177,191),(347,170,196),(359,170,197),(371,171,197),(381,171,201),(390,172,201),(396,174,199)])
strip('arm1',[(296,257,262,244,260),(311,260,273,241,275),(329,261,282,244,280),(339,262,278,249,277),(348,262,278,258,278),(353,265,278)])
strip('hand1',[(341,265,274,264,275),(351,262,278),(362,266,284),(370,272,289),(381,272,293),(388,274,286)])
# Keep the pendant, ochre outer panel and red placket on a single flared mesh.
pos['coat']=(230.35,347);b=next(b for b in bones if b['name']=='coat');b.update(parent='body',x=0,y=12)
strip('coat',[(345,208,260,196,261),(354,206,260,194,262),(366,201,264,187,265),(380,201,268,177,268),(392,199,274,171,274),(397,165,278),(411,155,281),(425,151,287),(437,151,286),(444,151,285),(451,152,281),(456,155,275)])
# The jade cord stays at its true horizontal coordinate. Blend the hidden
# upper-left fold into the exposed gold panel instead of stretching the charm.
m=skin['coat']['coat'];m.update(uvs=[],vertices=[],triangles=[])
for i,(y,left,right,sl) in enumerate([(350,195,260,207),(356,193,261,206),(365,188,264,201),(378,181,267,201),(390,174,272,200),(395,169,275,181),(400,164,276,166),(411,155,281,155),(425,151,287,151),(437,151,286,151),(444,151,285,151),(451,152,281,152),(456,155,275,155)]):
 for x,sx in ((left,sl),(215,215),(right,right)):
  m['vertices'] += [x-230.35,347-y];m['uvs'] += [(sx-150)/m['width'],(y-344)/m['height']]
 if i:
  for j in (0,1):
   a=3*i+j;m['triangles'] += [a-3,a-2,a+1,a+1,a,a-3]
# Map dark trouser folds underneath the overlap, with no belt or cuff fragments.
for j in range(2):
 x=[194,251][j]
 strip('leg'+str(j),[(427,260,269,x-18,x+18,402),(436,259,271,x-22,x+21,420),(445,256,274,x-24,x+23,442),(453,250,267,x-16,x+16,455),(457,247,263,x-11,x+11,461)])
 strip('shin'+str(j),[(451,244,268,x-14,x+15,447),(457,242,266,x-15,x+16,456),(464,242,265,x-15-5*(1-j),x+14,465),(473,243,266,x-13-7*(1-j),x+13,475),(478,244,266,x-10-8*(1-j),x+11,480)])
# Keep native shoe angle for stance and use the profile shoe when walking.
skin['foot0']['forward']=dict(skin['foot1']['foot1'],path='foot1')
# Bind shoulder and cuff overlap using the same sleeve coordinate at rest.
page[:]=0;x=y=4;row=0
for k,buf in sorted(textures.items(),key=lambda a:-a[1].shape[0]):
 h,w=buf.shape[:2]
 if x+w>1020:x=4;y+=row+8;row=0
 page[y:y+h,x:x+w]=buf;atlas+=f'{k}\nbounds:{x},{y},{w},{h}\n';x+=w+8;row=max(row,h)
cv2.imwrite(str(out/'rig.png'),page);(out/'rig.atlas.txt').write_text(atlas)
# Waist follows spine. Compensate only below the belt.
for name,act in rig['animations'].items():
 tracks=act['bones'];cloth=tracks.setdefault('coat',{})
 if name!='Die':
  for frame in cloth.get('rotate',[]):frame['value']*=.35
  if name.startswith(('Attack','S')):
   chest=tracks['body']['rotate']
   cloth['rotate']=[{'time':f['time'],'value':round(-.58*f['value'],4)} for f in chest]
  continue
 cloth.clear();cloth.update(rotate=[],scale=[])
 for f in range(101):
  t=round(f*.02,4)
  def e(a,b):
   z=max(0,min(1,(t-a)/(b-a)));return z*z*(3-2*z)
  kneel=e(.17,.68);tip=e(.78,1.39);sink=e(1.32,1.63)
  cloth['rotate'].append(dict(time=t,value=round(-8*kneel+16*tip-6*sink,4)))
  cloth['scale'].append(dict(time=t,x=1,y=round(1-.18*kneel+.14*tip,4)))
rig['skeleton']['hash']='disciple-3'
(out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
qa=read(base.parents[1]/'batch2/56/qa.json');qa['Die']['duration']=2
(out/'qa.json').write_text(json.dumps(qa))
only=sys.argv[1:] or list(qa)
for name in only:
 if (out/name).exists():shutil.rmtree(out/name)
with tempfile.TemporaryDirectory() as temp:render(out,Path(temp),qa,ss=2,only=only,camera=.92)
