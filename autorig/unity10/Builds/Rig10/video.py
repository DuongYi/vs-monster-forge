from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,sys,csv
from functools import lru_cache
D=Path(__file__).resolve().parent
@lru_cache(None)
def font(size,bold):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',size)
names={27:'Tuyết Ma Vương',28:'Lang Vương Đầu Đàn',32:'Khôi Lỗi Hộ Viện'}
def hud(row):
 f,n,i,kind,ms,p,q,t,k,local,hit,summon,dmg=[int(x) if j!=8 else x for j,x in enumerate(row)]
 im=Image.open(D/'frames'/f'{f:05}.jpg').convert('RGB')
 g=ImageDraw.Draw(im,'RGBA')
 mint='#88f6ce';white='#f5f9ff';muted='#b7cadd';gold='#ffcb72';dark=(9,19,34,233)
 def txt(x,y,s,size=20,color=white,b=True,anchor='lm'):
  g.text((x,y),str(s),font=font(size,b),fill=color,anchor=anchor)
 g.rectangle((0,0,1280,75),fill=dark)
 txt(27,22,'VS AUTORIG   /   1.0      •      UNITY PLAY MODE     /     OFFLINE',14,mint)
 txt(27,51,str(n)+'   '+names[n],25)
 txt(640,38,['Đánh thường 1','Đánh thường 2','Kỹ năng 1','Kỹ năng 2','Mưa Băng Trùy'][i],26,white,True,'mm')
 wave=kind==6 and t>=2500
 if wave:t-=2500
 elapsed=max(0,t);active=t>=ms
 txt(1250,23,'HP THỬ NGHIỆM     '+str(1000-dmg*(int(wave)+int(active)))+' / 1000',16,white,True,'rm')
 g.rounded_rectangle((966,42,1250,53),5,fill='#3a485a')
 g.rounded_rectangle((966,42,1250-(dmg*.284*(int(wave)+int(active))),53),5,fill=mint)
 unit=720/940;bx=640-265*unit;tx=640+180*unit if kind==6 else bx+(249 if kind==0 else 450)*unit;fy=553
 if 0<=t<ms+280 and kind!=3:
  c=(255,189,87,225) if not active else (255,105,81,245)
  if kind==6:
   for pos in [-200,180,520]:
    x=640+pos*unit;r=p*unit;g.ellipse((x-r,fy-r,x+r,fy+r),fill=(*c[:3],23),outline=c,width=3)
  elif kind==0:
   g.line((bx,fy, bx+p*unit,fy),c,4)
   for xx in [bx,bx+p*unit]:g.line((xx,fy-11,xx,fy+11),c,3)
  else:
   xx=tx if kind==1 else bx
   w=p*unit if kind==1 else (tx-bx if kind==4 else p*unit)
   h=(p if kind==1 else q/2)*unit
   box=(xx-w if kind==1 else xx,fy-h,xx+w,fy+h)
   (g.ellipse if kind==1 else g.rectangle)(box,fill=(*c[:3],26),outline=c,width=3)
  g.ellipse((tx-6,fy-6,tx+6,fy+6),fill=white,outline='#152333',width=2)
 if active and t<ms+640:
  s='GỌI PHONG LINH LANG' if summon else '−'+str(dmg)+' HP'
  g.rounded_rectangle((1014,93,1248,136),12,fill=dark)
  txt(1131,115,s,18 if summon else 23,mint if summon else gold,True,'mm')
 g.rectangle((0,613,1280,720),fill=dark)
 desc={6:f'Đợt {2 if wave else 1}/2   •   3 vùng tròn   R = 150',0:'Tầm chọn mục tiêu   |Δx| ≤ 250',1:f'Vùng tròn   R = {p}',2:f'Đường thẳng   {p} × {q}',3:'Triệu hồi   •   Không gây sát thương trực tiếp',4:f'Lao   ≤ {p}   •   Rộng {q}'}[kind]
 txt(26,638,desc,20)
 txt(1253,638,('TRIỆU HỒI' if summon else 'MỐC SÁT THƯƠNG')+f'    {ms} ms',18,gold,True,'rm')
 g.rounded_rectangle((27,662,1253,668),3,fill='#445269')
 x=lambda t:27+1226*max(0,min(1,t/(ms+1000)))
 g.rounded_rectangle((27,662,x(elapsed)+1,668),3,fill=mint)
 g.line((x(ms),654,x(ms),676),gold,3)
 txt(27,693,k+'   /   '+str(local)+' ms',16,muted)
 txt(640,693,'Mục tiêu thử  •  Công cơ sở 100  •  Chưa tính phòng thủ',16,muted,False,'mm')
 txt(1253,693,('Chuẩn bị' if t<0 else f'{t} ms'),18,mint,True,'rm')
 return im
rows=list(csv.reader(open(D/'frames.csv')))
if len(sys.argv)>1:
 hud(rows[int(sys.argv[1])]).save('/tmp/hud10.jpg',quality=92);quit()
assert len({(r[1],r[2]) for r in rows})==13
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate','50','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(D/'Unity-Review.mp4')],stdin=subprocess.PIPE)
for r in rows:proc.stdin.write(hud(r).tobytes())
proc.stdin.close();assert proc.wait()==0
