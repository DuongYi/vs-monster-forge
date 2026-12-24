from npc_gestures import *
from review456 import encode
def montage(indices,title,clips):
 imgs=[]
 for clip in clips:
  fs=[Image.open(dest/dirs[i]/(clip+'.gif')) for i in indices];assert len(set(f.n_frames for f in fs))==1
  w,h=336,300
  for j in range(fs[0].n_frames):
   final=Image.new('RGB',(3*w,2*h),'#181e2d')
   for q,f in enumerate(fs):
    f.seek(j)
    final.paste(f.convert('RGB').resize((w,289),Image.Resampling.LANCZOS),(q%3*w,q//3*h+5))
   imgs.append(final)
 encode(dest/(title+'.gif'),imgs)
if __name__=='__main__':
 for title,clips in [('Idle',['Idle']),('Recovery',['Nga','Nam','Day']),('Attack',['Dung','Danh','Trung'])]:
  montage(ids2[:6] if title=='Idle' else ids2[6:],title,clips)
