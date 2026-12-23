import * as S from '@esotericsoftware/spine-core';import fs from 'node:fs';
let root='../../fights-break-sphere-client/Assets/Monster/',out='../workspace/autorig/season14/'
for(let line of fs.readFileSync(out+'states.txt','utf8').trim().split('\n')){
let [,id,state,clip,dur]=line.split(' '),dir=root+fs.readdirSync(root).find(x=>x.startsWith(id+' ')&&!x.endsWith('.meta'))+'/'
let path=dir+fs.readdirSync(dir,{recursive:true}).find(x=>x.endsWith('.atlas.txt'))
let atlas=new S.TextureAtlas(fs.readFileSync(path,'utf8'))
for(let p of atlas.pages)p.setTexture(new S.FakeTexture({width:p.width,height:p.height}))
let data=new S.SkeletonJson(new S.AtlasAttachmentLoader(atlas)).readSkeletonData(JSON.parse(fs.readFileSync(path.replace('.atlas.txt','.json'))))
let a=data.findAnimation(clip),s=new S.Skeleton(data),frames=[],map=new Map(),parts=[]
s.scaleX=[68,74,76].includes(+id)?-1:1
for(let i=0,n=Math.round(a.duration*50);i<=n;i++){
 s.setToSetupPose();s.update(i?a.duration/n:0);a.apply(s,0,i*a.duration/n,false,[],1,S.MixBlend.setup,S.MixDirection.mixIn);s.updateWorldTransform(S.Physics.update)
 let meshes=[]
 for(let slot of s.drawOrder){
 let m=slot.getAttachment(),v,t
 if(m instanceof S.MeshAttachment){v=new Float32Array(m.worldVerticesLength);m.computeWorldVertices(slot,0,v.length,v,0,2);t=m.triangles}
 else if(m instanceof S.RegionAttachment){v=new Float32Array(8);m.computeWorldVertices(slot,v,0,2);t=[0,1,2,2,3,0]}else continue
 let alpha=slot.color.a*m.color.a
 if(alpha<.003)continue
 if(!map.has(m)){map.set(m,parts.length);parts.push([Array.from(m.uvs),Array.from(t),m.region.page.name,m.name,slot.data.name,slot.data.blendMode,m.region.page.pma])}
 meshes.push([map.get(m),Array.from(v,x=>Math.round(x*100)/100),alpha,...['r','g','b'].map(k=>slot.color[k]*m.color[k])])
 }
 frames.push(meshes)
}
fs.writeFileSync(out+id+'-'+state+'.json',JSON.stringify({parts,frames,path,dur}))
}
