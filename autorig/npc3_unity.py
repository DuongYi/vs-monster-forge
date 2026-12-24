"""Build only in the isolated project. Source prefabs and legacy FBF are kept in the original checkout."""
from npc3 import *
import shutil,uuid
root=Path('../../.npc-rig-stage/Assets')
assets=BASE.parents[1]
assert assets.name=='Assets' and root.exists()
template=assets/'Monster/53 Khoi Loi Thi Dau/AutoRig10'
def uid(path):return uuid.uuid5(uuid.NAMESPACE_URL,'monster-forge/npc3/'+str(path.relative_to(root))).hex
def guid(f):return re.search('^guid: (.*)',Path(str(f)+'.meta').read_text(),re.M)[1]
def write(f,s):
 f.parent.mkdir(exist_ok=True,parents=True)
 if isinstance(s,bytes):f.write_bytes(s)
 else:f.write_text(s)
def duplicate(src,dest,s=None):
 if s is None:s=src.read_bytes()
 write(dest,s)
 write(Path(str(dest)+'.meta'),Path(str(src)+'.meta').read_text().replace(guid(src),uid(dest)))
def build(i,r=None,key='NPC_22',data=None):
 r=r or Rig(i);folder=root/r.src.relative_to(assets);d=folder/'AutoRig10'
 d.mkdir(exist_ok=True)
 write(folder/'AutoRig10.meta',template.with_name('AutoRig10.meta').read_text().replace(guid(template),uid(d)))
 files=['rig.png','rig_atlas.txt','rig_json.txt','rig.mat','Skeleton.asset','Atlas.asset']
 for name in files:
  src=template/name
  if name in files[:3]:s=(r.dir/name.replace('_atlas.txt','.atlas.txt').replace('_json.txt','.json')).read_bytes()
  else:
   s=src.read_text()
   for n in files:s=s.replace(guid(template/n),uid(d/n))
   s=re.sub(r'(?m)^  scale: .*','  scale: 0.006060606',s)
  duplicate(src,d/name,s)
 if not i:
  src=next((assets/'NPC/Spine').glob('14 */ReferenceAssets/spear_idle_canh.asset'))
  s=src.read_text().replace('spear_idle_canh','Idle').replace('spear/idle_canh','Idle')
  s=re.sub('skeletonDataAsset: .*','skeletonDataAsset: {fileID: 11400000, guid: '+uid(d/'Skeleton.asset')+', type: 2}',s)
  duplicate(src,d/'Idle.asset',s)
  group=assets/'AddressableAssetsData/AssetGroups/NPC.asset'
  s=data or group.read_text()
  old=guid(r.src/(key+'.prefab'))
  entry=re.search('  - m_GUID: '+old+r'\n    m_Address: '+key+r'\n.*?FlaggedDuringContentUpdateRestriction: 0',s,re.S)[0]
  s=s.replace(entry,entry.replace(old,uid(d/'Skeleton.asset'))+'\n'+entry.replace(old,uid(d/'Idle.asset')).replace(key,key+'_Idle'))
  write(root/group.relative_to(assets),s)
  return s
 control=next(r.src.glob('*.controller'));ctrl=control.read_text()
 for k,a in json.loads((r.dir/'rig.json').read_text())['animations'].items():
  clip=next(r.src.glob('*_'+k+'.anim'));duration=re.search(r'm_StopTime: (.*)',clip.read_text())[1]
  text=(template/'Idle.anim').read_text().replace('m_Name: Idle','m_Name: '+k).replace('1.6',duration).replace('m_LoopTime: 1','m_LoopTime: '+str(int(k in ('Dung','Nam'))))
  dest=d/(k+'.anim');duplicate(template/'Idle.anim',dest,text)
  assert guid(clip) in ctrl
  ctrl=ctrl.replace(guid(clip),uid(dest))
 write(folder/control.name,ctrl)
 prefab=next(r.src.glob('*.prefab'));s=prefab.read_text();sample=(template.parent/'Monster_53.prefab').read_text()
 extra=sample[sample.index('--- !u!23 '):sample.index('--- !u!114 &8030384377325281829')]
 obj=re.search('--- !u!1 &(.*)',s)[1]
 extra=extra.replace('7100000000000001',obj).replace(guid(template/'Skeleton.asset'),uid(d/'Skeleton.asset')).replace('m_SortingLayerID: -1628607475','m_SortingLayerID: 0').replace('m_SortingLayer: 3','m_SortingLayer: 0')
 ids=re.findall('^--- !u![0-9]+ &([0-9]+)',extra,re.M)
 sprite=re.search('  m_Sprite: (.*)',s)[1];body=re.search('--- !u!212 &(.*)',s)[1]
 s=s[:s.index('--- !u!212 ')] + s[s.index('--- !u!95 '):]+extra
 s=s.replace('  - component: {fileID: '+body+'}', '\n'.join('  - component: {fileID: '+x+'}' for x in ids))
 s=s.replace('  body: {fileID: '+body+'}','  body: {fileID: 0}\n  rigPortrait: '+sprite).replace('m_CullingMode: 2','m_CullingMode: 0')
 write(folder/prefab.name,s)
def patch(rel,fn):
 s=(assets/rel).read_text();new=fn(s);assert s!=new,rel;write(root/rel,new)
if __name__=='__main__':
 for i in range(3):build(i)
 patch('NPC/Scripts/DongHanhFbf.cs',lambda s:s.replace('private SpriteRenderer body;', 'private SpriteRenderer body;\n    [SerializeField] private Sprite rigPortrait;').replace('body ? body.sprite : null','body ? body.sprite : rigPortrait'))
 for name in ['NpcFbfBuilder','DongHanhFbfBuilder']:
  patch('Editor/NPC/'+name+'.cs',lambda s:s.replace('private static void Build(string dir)\n    {','private static void Build(string dir)\n    {\n        if (File.Exists($"{dir}/AutoRig10/Skeleton.asset")) return; // giữ rig đã chuyển và khoá Addressables'))
 patch('Editor/Tests/NpcFbfTests.cs',lambda s:s.replace('using System.IO;', 'using System.IO;\nusing Spine.Unity;').replace('        var path = PrefabPath(id);','''        if (id == 22)
        {
            var rig = AssetDatabase.LoadAssetAtPath<SkeletonDataAsset>(Path.GetDirectoryName(PrefabPath(id)) + "/AutoRig10/Skeleton.asset");
            Assert.IsNotNull(rig.GetSkeletonData(false).FindAnimation("Idle"));
            var idle = AssetDatabase.LoadAssetAtPath<AnimationReferenceAsset>(Path.GetDirectoryName(PrefabPath(id)) + "/AutoRig10/Idle.asset");
            Assert.AreSame(rig.GetSkeletonData(false).FindAnimation("Idle"), idle.Animation);
            var entryIdle = AddressableAssetSettingsDefaultObject.Settings.FindAssetEntry(AssetDatabase.AssetPathToGUID(AssetDatabase.GetAssetPath(idle)));
            Assert.AreEqual("NPC_22_Idle", entryIdle.address);
            Assert.IsTrue(entryIdle.labels.Contains("preload"));
            return;
        }
        var path = PrefabPath(id);''').replace('AssetDatabase.AssetPathToGUID(PrefabPath(id))','AssetDatabase.AssetPathToGUID(id == 22 ? Path.GetDirectoryName(PrefabPath(id)) + "/AutoRig10/Skeleton.asset" : PrefabPath(id))'))
