from npc3_unity import *
from npc_remaining import Body,ids,keys
group=assets/'AddressableAssetsData/AssetGroups/NPC.asset'
data=group.read_text()
paths=[]
def build_all():
 global data
 for j,key in enumerate(keys):
  r=Body(j);folder=root/r.src.relative_to(assets)
  if j<6:
   data=build(0,r,key,data)
  else:
   build(1,r)
   paths.extend([next(folder.glob('*.prefab')),next(folder.glob('*.controller'))])
  paths.extend([folder/'AutoRig10.meta',*(folder/'AutoRig10').glob('*')])
 write(root/group.relative_to(assets),data);paths.append(root/group.relative_to(assets))
 assert data.count('_Idle\n')>=23
 Path('/tmp/npc-nextpaths').write_text(''.join('Assets/'+str(p.relative_to(root))+'\n' for p in paths))
if __name__=='__main__':
 import inspect
 build_all()
