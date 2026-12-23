from standard import *
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-5/30';out=D/'prince-v8-6/30';out.mkdir(exist_ok=True)
r=read(src/'rig.json');qa=read(src/'qa.json')
shutil.copyfile(src/'rig.png',out/'rig.png')
atlas=(src/'rig.atlas.txt').read_text()
page=cv2.imread(str(src/'casts.png'),-1);sheet=cv2.imread(str(out.parent/'parts.png'),-1)
page[1260:]=0
for n,x,y,w,h,X,left,width in [('front',193,35,304,660,8,-35,53),('lining',836,40,483,543,330,-56,112),('tail',1594,41,434,605,832,-22,88)]:
 page[1280:1280+h,X:X+w]=sheet[y:y+h,x:x+w]
 atlas=re.sub('v8'+n+r'\nbounds:[0-9,]+',f'v86{n}\nbounds:{X},1280,{w},{h}',atlas)
 m=r['skins'][0]['attachments'][n][n];m.update(path='v86'+n,width=width)
 v=m['vertices'];i=0
 for u in m['uvs'][::2]:
  count=v[i];i+=1
  for j in range(count):
   v[i+1]=-left-u*width;i+=4
cv2.imwrite(str(out/'casts.png'),page);(out/'rig.atlas.txt').write_text(atlas)
r['skeleton']['hash']='prince-panels86'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),qa,ss=2,camera=.65,only=set(qa))
