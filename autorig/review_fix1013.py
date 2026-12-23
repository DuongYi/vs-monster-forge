from review1013 import *
from math import cos,sin
import sys
original=out;out=out.parent/'fix1013'
names.pop('52')
actions=['Die','Attack_1','Attack_2','Skill1','Skill2','Skill3','Skill4']
def renderBoss(n):
 d=out/n
 if n=='65_2':
  d.mkdir(exist_ok=True)
  for f in ['world.json','rig.json','qa.json']:shutil.copyfile(original/n/f,d/f)
 w=json.loads((d/'world.json').read_text());rig=json.loads((d/'rig.json').read_text())
 b=[v['name'] for v in rig['bones']];cam=cameras[n]*.7
 for key in actions:
  if n=="65_2" and not key.startswith("Skill"):continue
  fs=[];review=[]
  for k in ([f'S{key[-1]}_Gong',f'S{key[-1]}_Tung'] if key.startswith('Skill') else [key]):
   for j,(_,B) in enumerate(w[k]['frames'][:-1]):
    img=Image.open((original/n if n=='65_2' else d)/k/f'{j:03}.webp').convert('RGB');fs.append(img)
    im=Image.new('RGB',(896,385));im.paste(img);im.paste(img,(448,0));g=ImageDraw.Draw(im)
    label(im,14,9,names[n]+'   /   '+key+'   1×')
    label(im,462,9,'Xương   /   '+key+'   1×','#9ceee0')
    g.line((447,8,447,378),fill='#444e65')
    def point(s):
     x,y,_,a=B[b.index(s)]
     return complex(x,y)
    def screen(z):return round(672+cam*z.real),round(352.1-cam*z.imag)
    def line(seq,col):
     pts=[screen(point(s) if isinstance(s,str) else s) for s in seq if s in b or not isinstance(s,str)]
     if len(pts)<2:return
     g.line(pts,'#0f1d2e',4);g.line(pts,col,2)
     for x,y in pts:g.ellipse((x-3,y-3,x+3,y+3),fill=col,outline='#151724')
    line(['hip','chest','head'],'#fff3b3')
    for side,color in [('1','#ffbc69'),('0','#62f3dc')]:
     line(['hip','thigh'+side,'shin'+side,'foot'+side],color)
     line(['chest','arm'+side,'fore'+side,'wrist'+side,'hand'+side],color)
    if n=='66':
     for side in '01':line(['wrist'+side]+['link'+side+'_'+str(h) for h in range(10)]+['hook'+side],'#fca2df')
    if n=='65_2':line(['chest']+['flow'+str(h) for h in range(5)],'#bd9bff')
    if n in ['65','68','70_3','68_TL']:
     weapon='staff' if n=='65' else 'weapon'
     angle=B[b.index(weapon)][3];z=point(weapon);rotation=complex(cos(angle),sin(angle))
     back,tip={'65':(30-269j,22+142j),'68':(-91-35j,199+103j),'68_TL':(0,-29+55j),'70_3':(-116-93j,200+194j)}[n]
     line([z+back*rotation,weapon,z+tip*rotation],'#fca2df')
    for root,suffix in [('panel0','Seg'),('panel1','Seg'),('fold0','B'),('fold1','B'),('fold2','B'),('skirt','Bone'),('front','Bone')]:
     seq=[root]+[root+suffix+str(h) for h in range(3)]
     pts=[screen(point(t)) for t in seq if t in b]
     if len(pts)>1:g.line(pts,'#bd9bff',1)
    review.append(im)
  if key.startswith('Skill'):encode(d/(key+'.gif'),fs)
  encode(d/(key+'-rig.gif'),review)
 print(n,'done',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(renderBoss,sys.argv[1:] or list(names)))
