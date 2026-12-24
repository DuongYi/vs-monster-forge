from npc_gview import *
from review456 import encode
def check():
 frames=[];foot=[]
 for i in [0,1,3]:
  d=dest/dirs[i];a=json.loads((d/'world.json').read_text())['Idle']['frames']
  assert a[0]==a[-1]
  if i==3:
   for m,b in a:foot.append(next(x[0] for x in m if x[-1]=='legs'))
   assert np.max(np.ptp(np.array(foot),axis=0))<.001
  else:assert not any('fist' in x[-1] or 'openHand' in x[-1] for m,b in a for x in m)
  frames.append(Image.open(d/'clean.gif'))
 shots=[];zoom=[]
 close=shot(3,"Idle",[j/150 for j in range(150)],1,210)
 for j in range(150):
  row=Image.new('RGB',(1176,336),'#181e2d')
  for x,f in enumerate(frames):
   f.seek(j);assert f.info['duration']==20
   row.paste(f.convert('RGB').resize((392,336),Image.Resampling.LANCZOS),(392*x,0))
  shots.append(row)
  zoom.append(Image.fromarray(close[-180:,210*j:210*(j+1)]).resize((420,360)))
 encode(dest/'Idle-hands-sword.gif',shots)
 encode(dest/'NPC_19'/'shoe-check.gif',zoom)
 print('150 frames checked')
if __name__=='__main__':check()
