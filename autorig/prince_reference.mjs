import * as S from '@esotericsoftware/spine-core';import fs from 'node:fs';
let atlas=new S.TextureAtlas(fs.readFileSync(process.argv[2]+'.atlas.txt','utf8'))
for(let p of atlas.pages)p.setTexture(new S.FakeTexture({width:p.width,height:p.height}))
let data=new S.SkeletonJson(new S.AtlasAttachmentLoader(atlas)).readSkeletonData(JSON.parse(fs.readFileSync(process.argv[2]+'.json')))
for(let a of data.animations.filter(a=>/\/(chay|idle|danhthuong_1)$|dead|die/i.test(a.name))){
 let s=new S.Skeleton(data); console.log(a.name,a.duration)
 for(let i=0;i<=12;i++){
 s.setToSetupPose();a.apply(s,0,i*a.duration/12,false,[],1,S.MixBlend.setup,S.MixDirection.mixIn);s.updateWorldTransform(S.Physics.update)
 console.log(i,...['hip_height','DuiR','banChanPhai','banChanTrai','head','banTayPhai'].map(n=>{let b=s.findBone(n);return b?Math.round(b.worldX)+','+Math.round(b.worldY):'-'}))
 }}
