using UnityEngine;
using UnityEditor;
using UnityEditor.AddressableAssets;
using Spine.Unity;
using System.Linq;
using System;
using System.IO;

[InitializeOnLoad]
public static class NpcSeasonThree {
 static NpcSeasonThree(){
  EditorApplication.update += ()=>{
   if(Application.isPlaying && EditorApplication.isPlaying && !EditorApplication.isCompiling && SessionState.GetBool("NpcThree",false)){
    SessionState.SetBool("NpcThree",false);
    Debug.Log("NPC3 Play"); Verify();
   }
  };
 }
 static void Need(bool b,string label){if(!b)throw new Exception("NPC3 failed "+label);}
 static void Step(Animator an,float seconds,string expected){
  for(int i=0;i<Mathf.RoundToInt(seconds*100);i++)an.Update(.01f);
  Need(an.GetCurrentAnimatorStateInfo(0).IsName(expected),expected+" actual "+an.GetCurrentAnimatorClipInfo(0).FirstOrDefault().clip?.name);
 }
 static T Asset<T>(string key,bool preload) where T:UnityEngine.Object {
  var e=AddressableAssetSettingsDefaultObject.Settings.groups.Where(g=>g).SelectMany(g=>g.entries).Single(a=>a.address==key);
  Need(e.labels.Contains("preload")==preload,key+" preload");
  T obj=AssetDatabase.LoadAssetAtPath<T>(e.AssetPath);Need(obj,key);return obj;
 }
 public static void Run(){
  UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene);
  SessionState.SetBool("NpcThree",true);
  EditorApplication.EnterPlaymode();
 }
 static void Verify(){
  try{
   foreach(var key in new[]{"NPC_22","DongHanh_BachLao","DongHanh_ThienLao"}){
    var go=key=="NPC_22"?null:UnityEngine.Object.Instantiate(Asset<GameObject>(key,false));
    var s=go?go.GetComponent<SkeletonMecanim>().skeletonDataAsset:Asset<SkeletonDataAsset>(key,true);
    var data=s.GetSkeletonData(false);
    Need(s.atlasAssets.All(a=>a.Materials.All(m=>m && m.mainTexture)),key+" atlas");
    Need(data.Animations.Count==(go?6:1),key+" clips");
    if(!go){
     var idle=Asset<AnimationReferenceAsset>("NPC_22_Idle",true);
     Need(idle.Animation==data.FindAnimation("Idle"),"dialogue idle");
    }else{
     var an=go.GetComponent<Animator>();var f=go.GetComponent<DongHanhFbf>();
     Need(f.Portrait && !go.GetComponent<SpriteRenderer>(),key+" portrait");
     foreach(var c in an.runtimeAnimatorController.animationClips){
      var a=data.FindAnimation(c.name);
      Need(a!=null && Mathf.Abs(c.length-a.Duration)<.001f && c.isLooping==(c.name=="Dung"||c.name=="Nam"),key+" "+c.name+" "+c.length);
      Need(AnimationUtility.GetObjectReferenceCurveBindings(c).Length==0,key+" sprite curves");
     }
     an.Rebind();Step(an,.02f,"Dung");
     var driver=go.GetComponent<SkeletonMecanim>();
     driver.Initialize(true);driver.Update(.02f);driver.LateUpdate();
     var mesh=go.GetComponent<MeshFilter>().sharedMesh;
     Need(mesh && mesh.vertexCount>0 && mesh.bounds.size.y>1.9f, key+" mesh");
     float old=driver.Skeleton.FindBone("spine").Rotation;
     f.Attack(Vector3.left);Step(an,.06f,"Danh");Step(an,.24f,"Danh");driver.Update(.3f);driver.LateUpdate();Debug.Log($"NPC3 {key} rotation {old} -> {driver.Skeleton.FindBone("spine").Rotation}");
     Need(Mathf.Abs(driver.Skeleton.FindBone("spine").Rotation-old)>5,key+" cast pose");
     Step(an,.59f,"Dung");f.Hit();Step(an,.05f,"Trung");Step(an,.46f,"Dung");
     f.SetDown(true);Step(an,.06f,"Nga");Step(an,.45f,"Nam");
     var clone=UnityEngine.Object.Instantiate(Asset<GameObject>(key,false));
     clone.GetComponent<DongHanhFbf>().Continue(f);Step(clone.GetComponent<Animator>(),.04f,"Nam");
     UnityEngine.Object.DestroyImmediate(clone);
     f.SetDown(false);Step(an,.06f,"Day");Step(an,.85f,"Dung");
     UnityEngine.Object.DestroyImmediate(go);
    }
    foreach(var a in data.Animations){
     var sk=new Spine.Skeleton(data);
     for(int i=0;i<=Mathf.CeilToInt(50*a.Duration);i++){
      sk.SetToSetupPose();a.Apply(sk,0,Mathf.Min(i*.02f,a.Duration),false,null,1,Spine.MixBlend.Setup,Spine.MixDirection.In);
      sk.UpdateWorldTransform(Spine.Skeleton.Physics.Update);
      foreach(var b in sk.Bones) Need(float.IsFinite(b.WorldX+b.WorldY),key+" NaN");
      foreach(var slot in sk.Slots) if(slot.Attachment is Spine.MeshAttachment m){
       var vs=new float[m.WorldVerticesLength];m.ComputeWorldVertices(slot,vs);Need(vs.All(float.IsFinite),"mesh");
      }
     }
    }
    Debug.Log($"NPC3 PASS {key} bones={data.Bones.Count} clips={data.Animations.Count}");
   }
   EditorApplication.Exit(0);
  }catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}
 }
}
