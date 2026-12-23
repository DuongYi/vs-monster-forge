"""Run from workspace root. Inspect model GUIDs, including clips linked by controllers."""
import csv,re,subprocess
from pathlib import Path
from collections import Counter

out=Path('vs-monster-forge/workspace/autorig/unity10')
def scan(root):
    assets=Path(root)/'Assets'
    index={}
    for line in subprocess.check_output(['rg','--no-ignore','-H','--no-heading','-g','*.meta','^guid: ',str(assets)],text=True).splitlines():
        path,g=line.rsplit('.meta:guid: ',1)
        index[g.strip()]=Path(path)
    keys={}
    for group in (assets/'AddressableAssetsData/AssetGroups').glob('*.asset'):
        for g,k in re.findall(r'm_GUID: (\w+)\s+m_Address: (\S+)',group.read_text()):
            if re.fullmatch(r'(?:Monster_|Boss_|BossStory_)\d+\w*|BossStoryHinhTam',k):
                assert k not in keys,k
                keys[k]=index[g]
    def refs(s,name):
        return [index[g] for g in re.findall(r'\b'+name+r': \{[^}\n]*guid: (\w+)',s)]
    bodies=set(Path(p) for p in subprocess.check_output(['rg','--no-ignore','-l','-g','*.prefab','e0d741469e285e340b7885e5c8371c67',str(assets)],text=True).splitlines())
    rows={}
    for k,p in sorted(keys.items()):
        s=p.read_text()
        if k=='BossStoryHinhTam':
            parent,=refs(s,'m_SourcePrefab')
            assert not re.search('propertyPath: (m_Controller|skeletonDataAsset)',s)
            s=parent.read_text()
        rigs=refs(s,'skeletonDataAsset')
        data=[q for r in rigs for q in refs(r.read_text(),'skeletonJSON')]
        controls=refs(s,'m_Controller')
        clips={q for c in controls for q in refs(c.read_text(),'m_Motion') if q.suffix=='.anim'}
        swaps=[q.name for q in clips.union(controls) if re.search(r'attribute: m_Sprite\s*\n',q.read_text())]
        kind='Spine' if data and 'f9db98c60740638449864eb028fbe7ad' in s and 'SpriteRenderer:' not in s and all(q.stat().st_size for q in data) and not swaps else 'FBF' if swaps and not data else '?'
        rows[k]=[kind,str(p),'; '.join(map(str,data)),len(clips)+sum(c.read_text().count('--- !u!74 ') for c in controls),', '.join(sorted(swaps))]
    print(root,len(keys),Counter(r[0] for r in rows.values()),'outside',list(map(str,bodies-set(keys.values())))[:8])
    return rows

main=scan('fights-break-sphere-client')
season=scan('.wt-mua3')
extra={k:v for k,v in season.items() if k not in main}
for label,d in [('main',main),('extra',extra)]:
    print(label,Counter(k.split('_')[0] for k in d),[k for k,v in d.items() if v[0]!='Spine'])
    if label=='extra':print(list(d))
print('season older FBF', [k for k,v in season.items() if v[0]=='FBF' and k in main and main[k][0]=='Spine'])
with (out/'Audit-Spine.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Nguồn','Khóa','Thân','Prefab','Dữ liệu Spine','Clip ngoài và nhúng','Clip đổi sprite'])
    for label,d in [('Client chính',main),('Chỉ ở mùa 3',extra)]:
        for k,v in d.items():w.writerow([label,k,*v])
maps={}
templates={}
story={}
for line in Path('database/remake_server_1412_2348.sql').open():
    if line.startswith('INSERT INTO `fb_map_monster`'):
        for area,i in re.findall(r'\(\d+,(\d+),(\d+),',line):
            maps.setdefault(i,set()).add(area)
    if line.startswith('INSERT INTO `fb_boss_story`'):
        story.update(re.findall(r"\((\d+),\d+,\d+,\d+,'([^']*)'",line))
    for kind in ('monster','boss'):
        if line.startswith(f'INSERT INTO `fb_{kind}_template`'):
            for i,name in re.findall(r"\((\d+),'([^']*)'",line):
                templates[kind,i]=name
with (out/'Audit-SQL.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Loại','ID','Tên SQL 14/12','Khóa','Client chính','Nhánh mùa 3','Map quái'])
    for (kind,i),name in templates.items():
        key=(story.get(i) if kind=='boss' else None) or f'{kind.title()}_{i}'
        w.writerow([kind,i,name,key,main.get(key,['Thiếu'])[0],season.get(key,['Thiếu'])[0],', '.join(sorted(maps.get(i,[]))) if kind=='monster' else ''])
print('SQL',Counter(t for t,i in templates),'mapped',len(maps),'unlisted',maps.keys()-{i for t,i in templates if t=='monster'})
