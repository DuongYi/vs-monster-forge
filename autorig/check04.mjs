import * as S from '@esotericsoftware/spine-core';import fs from 'node:fs';
let atlas=new S.TextureAtlas(fs.readFileSync(process.argv[2]+'.atlas.txt','utf8'))
for(let p of atlas.pages)p.setTexture(new S.FakeTexture({width:p.width,height:p.height}))
let data=new S.SkeletonJson(new S.AtlasAttachmentLoader(atlas)).readSkeletonData(JSON.parse(fs.readFileSync(process.argv[2]+'.json')))
let out={}
for(let a of data.animations){
 let s=new S.Skeleton(data),frames=[]
 for(let i=0,n=Math.round(a.duration*50);i<=n;i++){
 s.setToSetupPose();a.apply(s,0,i*a.duration/n,false,[],1,S.MixBlend.setup,S.MixDirection.mixIn);s.updateWorldTransform(S.Physics.update)
 let meshes=s.drawOrder.filter(slot=>slot.getAttachment()).map(slot=>{let m=slot.getAttachment(),vs=new Float32Array(m.worldVerticesLength);m.computeWorldVertices(slot,0,vs.length,vs,0,2);return [Array.from(vs),Array.from(m.uvs),m.triangles,slot.color.a,m.region.page.name,m.name]})
 frames.push([meshes,s.bones.map(b=>[b.worldX,b.worldY,b.parent?.data.index??0,Math.atan2(b.c,b.a)])])
 }
 out[a.name]={duration:a.duration,frames};console.log(a.name,frames.length,frames[0][1].length,frames[0][0].length)
}
fs.writeFileSync(process.argv[3],JSON.stringify(out))
