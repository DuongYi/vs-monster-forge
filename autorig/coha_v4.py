from standard import *
from math import *
from PIL import ImageDraw
out=ROOT.parent/'workspace/autorig/coha-v4/56'
out.mkdir(exist_ok=True,parents=True)
src=np.array(Image.open(ROOT/'coha_original.png').convert('RGBA'))
parts=[]
def part(k,parent,x,y,points,angle=0):
 m=np.zeros((500,500),np.uint8)
 cv2.fillPoly(m,[np.array(points,np.int32)],1)
 parts.append((k,parent,x,y,m,angle))
# Back to front, exact setup pose in source coordinates
part('hair','head',232,158,[(85,108),(256,108),(251,333),(192,408),(80,410)])
part('bootFar','root',301,437,[(251,397),(364,397),(364,500),(251,500)])
part('bootNear','root',215,439,[(171,403),(251,403),(251,500),(171,500)])
part('lining','hip',278,301,[(242,298),(311,291),(360,418),(328,445),(296,450),(243,455),(186,437),(156,420),(170,398)])
part('rear','hip',257,311,[(238,302),(279,307),(226,405),(183,434),(149,419),(174,392),(201,370)],.9)
part('ivory','hip',294,307,[(281,298),(306,302),(314,434),(279,444),(255,437)],.38)
part('right','hip',305,303,[(294,286),(317,291),(367,431),(311,438),(302,362)],.75)
part('left','hip',272,306,[(242,300),(284,296),(257,386),(245,430),(189,415),(173,417),(194,383)],1.1)
part('farArm','body',302,239,[(297,215),(329,241),(338,260),(313,299),(289,284)],.7)
part('drape','farArm',318,269,[(300,271),(353,249),(365,270),(360,328),(339,356),(317,332),(306,304)],1.1)
part('open','drape',343,264,[(337,260),(348,248),(383,239),(393,255),(368,276),(343,278)],-.45)
part('censer','open',360,256,[(321,189),(404,189),(402,230),(383,253),(378,247),(372,247),(367,255),(359,255),(357,249),(351,257),(342,256),(328,233)])
part('body','hip',277,299,[(218,197),(282,171),(318,205),(304,222),(317,229),(306,276),(306,303),(245,306),(242,282),(222,248)])
part('belt','hip',276,302,[(243,281),(280,272),(304,273),(316,314),(296,312),(284,306),(275,315),(234,315)])
part('tassel','belt',279,301,[(273,296),(285,298),(280,329),(286,372),(261,374),(266,336)],2.8)
part('sleeve','body',222,236,[(198,235),(232,242),(228,285),(221,316),(211,351),(155,355),(177,282)],1.15)
part('closed','sleeve',207,322,[(193,319),(212,315),(232,326),(229,352),(205,359),(196,343)])
part('guard','body',233,234,[(199,218),(247,210),(276,225),(280,250),(259,271),(244,260),(232,245),(191,252)])
part('head','body',266,193,[(176,55),(320,50),(346,127),(333,193),(316,204),(304,192),(289,201),(255,193),(247,199),(210,214),(174,212),(182,176),(180,146),(175,141)])
part('lock','head',261,135,[(264,112),(258,174),(244,212),(221,218),(235,202),(247,167)],1)
owner=np.zeros((500,500),np.int32)
for i,(_,_,_,_,mask,_) in enumerate(parts):owner[mask>0]=i
atlas='rig.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
tex=Image.new('RGBA',(2048,2048))
bones=[dict(name='root')];slots=[];skin={};piv={'root':(250,494)};tracks={}
def joint(k,parent,x,y,angle):
 px,py=piv[parent];piv[k]=(x,y)
 bones.append(dict(name=k,parent=parent,x=x-px,y=py-y))
 if angle:
  tracks[k]=dict(rotate=[dict(time=f/50,value=round(angle(f*pi/50),5)) for f in range(101)])
joint('hip','root',276,302,None)
joint('body','hip',277,299,lambda t:.55*sin(t))
# Define hierarchy separately from draw order
for name in ['head','hair','bootFar','bootNear','lining','rear','ivory','right','left','farArm','drape','open','censer','belt','tassel','sleeve','closed','guard','lock']:
 i=next(i for i,p in enumerate(parts) if p[0]==name)
 k,par,x,y,m,a=parts[i]
 func=lambda t,a=a,i=i:a*(sin(t-i*.27)-sin(-i*.27))
 if k=='head':func=lambda t:-.83*sin(t)+.38*sin(2*t)
 if k=='hair':func=lambda t:.43*sin(t)
 joint(k,par,x,y,func if a or k in ('head','hair') else None)
 if k=='hair':
  joint('hairMid','hair',174,248,lambda t:2.5*sin(t)-1.1*sin(2*t))
  joint('hairEnd','hairMid',148,322,lambda t:3.8*sin(t-.84)+2.83)
tracks['body']['translate']=[dict(time=f/50,x=0,y=round(2.9*sin(f*pi/50),4)) for f in range(101)]
for i,(k,par,x,y,m,a) in enumerate(parts):
 visible=(owner==i)&(src[:,:,3]>0)
 dist,lab=cv2.distanceTransformWithLabels((~visible).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
 buf=np.zeros_like(src);buf[visible]=src[visible]
 bleed=(owner>i)&(dist<=(9 if k=='hair' else 5))&(src[:,:,3]>0)
 lookup=np.zeros((lab.max()+1,4),np.uint8);lookup[lab[visible]]=src[visible]
 buf[bleed]=lookup[lab[bleed]]
 im=Image.fromarray(buf);box=im.getbbox();im=im.crop(box);w,h=im.size
 X,Y=i%5*403+4,i//5*480+4;tex.paste(im,(X,Y))
 atlas+=f'{k}\nbounds:{X},{Y},{w},{h}\n'
 slots.append(dict(name=k,bone=k,attachment=k));uv=[];vert=[];tri=[]
 rows=18 if k=='hair' else 1
 for j in range(rows+1):
  for u in range(2):
   v=j/rows;uv.extend([u,v]);xx=box[0]+w*u;yy=box[1]+h*v
   if k=='hair':
    a1=max(0,min(1,(yy-182)/89));a2=max(0,min(1,(yy-271)/90))
    weights=[('hair',1-a1),('hairMid',a1-a2),('hairEnd',a2)]
    vert.append(sum(wt>0 for _,wt in weights))
    for key,wt in weights:
     if wt>0:vert.extend([next(ii for ii,b in enumerate(bones) if b['name']==key),xx-piv[key][0],piv[key][1]-yy,wt])
   else:vert.extend([xx-x,y-yy])
  l=2*j
  if j:tri.extend([l-2,l-1,l+1,l-2,l+1,l])
 skin[k]={k:dict(type='mesh',uvs=uv,vertices=vert,triangles=tri,width=w,height=h,hull=0)}
tex.save(out/'rig.png');(out/'rig.atlas.txt').write_text(atlas)
r=dict(skeleton=dict(hash='coha-v4-source',spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations=dict(Idle=dict(bones=tracks)))
(out/'rig.json').write_text(json.dumps(r))
shutil.rmtree(out/'Idle',ignore_errors=True)
render(out,out,dict(Idle=dict(duration=2,loop=True,mode='spine')),ss=2,camera=1.04)
