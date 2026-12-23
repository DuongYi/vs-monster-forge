from engine import ROOT
from standard import render
from pathlib import Path
import shutil,json,concurrent.futures,re
out=ROOT.parent/'workspace/autorig/audit1013'
client=ROOT.parents[1]/'fights-break-sphere-client/Assets'
cameras=dict.fromkeys('64 65 65_2 66 68 68_TL 69 70 70_3'.split(),.66)|{'52':.184}
def source(n):
 return next((client/('Monster' if n in (61,63,67) else 'Boss/BossStory')).glob(f'{n} */AutoRig10'))
def run(n):
 d=source(n);p=out/str(n);p.mkdir(exist_ok=True,parents=True)
 for x in [*d.glob('*.png'),d/'rig_json.txt',d/'rig_atlas.txt']:
  shutil.copyfile(x,p/x.name.replace('_json.txt','.json').replace('_atlas','.atlas'))
 info={}
 for k in json.loads((p/'rig.json').read_text())['animations']:
  s=(d/(k+'.anim')).read_text()
  info[k]=dict(duration=float(re.search('m_StopTime: (.*)',s)[1]),loop=False,mode='rig')
  if (p/k).exists():shutil.rmtree(p/k)
 render(p,p,info,ss=2,camera=cameras[n])
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  for f in concurrent.futures.as_completed([pool.submit(run,n) for n in cameras]):
   if f.exception():print('ERROR',f.exception(),flush=True)
