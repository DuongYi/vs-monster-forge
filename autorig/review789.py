from audit789 import *
from review456 import encode,font,Image,ImageDraw
import zipfile
names=dict(zip(cameras,['Xích Lão · Hổ','Thanh Lão · Sói','Hoàng Lão · Ưng','Xích Lão','Thanh Lão','Hoàng Lão','Nhạn Lạc Thiên','Hạt Sơn','Thiết Hộ Pháp']))
def get(n,k,j):return Image.open(out/n/k/f'{j:03}.webp').convert('RGB')
def label(im,x,y,txt,c='#ebf3fc'):
 ImageDraw.Draw(im).text((x,y),txt,font=font,fill=c)
def make(n):
 d=out/n;qa=json.loads((d/'qa.json').read_text())
 for i in range(1,5):
  fs=[]
  for k in [f'S{i}_Gong',f'S{i}_Tung']:
   for j in range(qa[k]['samples']):
    right=get(n,k,j);cut=k.endswith('Tung') and j>=23
    left=get(n,'Idle',j-23) if cut else right
    im=Image.new('RGB',(896,385));im.paste(left);im.paste(right,(448,0))
    label(im,15,9,names[n]+f'   /   Skill {i}    ·    1×')
    label(im,15,32,'Về Idle' if cut else 'Mô phỏng mốc 0,45 s','#ffbc83')
    label(im,463,9,'Spine   /   Trọn pha tung 1,12 s','#81f2d0')
    if k.endswith('Tung'):
     g=ImageDraw.Draw(im)
     for x,end,c in [(0,23,'#faac7a'),(448,56,'#78dcc0')]:g.rectangle((x,381,x+int(447*min(j+1,end)/56),384),fill=c)
    fs.append(im)
  encode(d/f'Skill{i}.gif',fs)
 print(n,flush=True)
def group(ns,k,file):
 fs=[]
 count=[json.loads((out/n/'qa.json').read_text())[k]['samples'] for n in ns]
 for j in range(max(count)):
  im=Image.new('RGB',(328*len(ns),352),'#181e2d')
  for i,n in enumerate(ns):
   img=get(n,k,min(j,count[i]-1));x=i*328
   im.paste(img.crop((60,38,388,375)),(x,15))
   label(im,x+12,6,names[n]+'   ·   '+k+'   1×')
  fs.append(im)
 encode(out/file,fs)
if __name__=='__main__':
 ns=list(cameras)
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(make,ns))
 for i in range(3):
  group(ns[i:i+1]+ns[i+3:i+4],'Move',f'Move{i}.gif')
  group(ns[i*3:i*3+3],'Die',f'Die{i+7}.gif')
 group(ns[6:],'Attack_1','Attack9.gif')
