using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Spine.Unity;
using U=UnityEngine.Object;

[InitializeOnLoad]
public static class RigReview10 {
 const string D="Builds/Rig10/", Flag="AutoRig10.capture";
 static RigReview10(){EditorApplication.update+=Check;}
 static void Check(){if(Application.isPlaying&&EditorApplication.isPlaying&&!EditorApplication.isCompiling&&SessionState.GetBool(Flag,false)){Debug.Log("RIG10 PLAY");Run();}}
 public static void Start(){
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  SessionState.SetBool(Flag,true); EditorApplication.EnterPlaymode();
 }
 static Camera cam; static RenderTexture rt;static Texture2D pixels;static int frame;static StreamWriter log;
 static Texture2D Load(string p){var t=new Texture2D(2,2,TextureFormat.RGBA32,false);if(!t.LoadImage(File.ReadAllBytes(p)))throw new Exception(p);return t;}
 static SpriteRenderer Layer(string name,string file,float x,float y,float w,float h,int order,Color col){
  var t=file==null?Texture2D.whiteTexture:Load("Assets/Map/Sprites/"+file+".png");
  var sr=new GameObject(name).AddComponent<SpriteRenderer>();sr.sprite=Sprite.Create(t,new Rect(0,0,t.width,t.height),new Vector2(.5f,.5f),1,0,SpriteMeshType.FullRect);
  sr.sortingOrder=order;sr.transform.position=new Vector3(x,y,0);sr.transform.localScale=new Vector3(w/t.width,h/t.height,1);sr.color=col;return sr;
 }
 static SkeletonAnimation Actor(SkeletonDataAsset asset,int order){
  var a=SkeletonAnimation.NewSkeletonAnimationGameObject(asset);a.GetComponent<MeshRenderer>().sortingOrder=order;
  a.timeScale=0;return a;
 }
 static SkeletonAnimation Boss(int n,float scale){
  string key=BossStoryModelResolver.Resolve(n==27?"BossStory_27":"",n,k=>k==(n==27?"BossStory_27":"Boss_"+n),false).Key;
  var path=Directory.GetFiles("Assets/Boss/BossStory",key+".prefab",SearchOption.AllDirectories).Single();
  var src=AssetDatabase.LoadAssetAtPath<GameObject>(path);
  var root=new GameObject(key+" • preview");root.SetActive(false);
  var go=U.Instantiate(src,root.transform);
  foreach(var b in go.GetComponentsInChildren<Behaviour>(true))b.enabled=false;
  foreach(var b in go.GetComponentsInChildren<Renderer>(true))b.enabled=false;
  var file=D+n+"/rig";var t=Load(file+".png");t.name="rig";
  var m=new Material(Shader.Find("Spine/Skeleton"));m.EnableKeyword("_STRAIGHT_ALPHA_INPUT");m.SetFloat("_StraightAlphaInput",1);
  var atlas=SpineAtlasAsset.CreateRuntimeInstance(new TextAsset(File.ReadAllText(file+".atlas.txt")),new[]{t},m,true);
  var skel=SkeletonDataAsset.CreateRuntimeInstance(new TextAsset(File.ReadAllText(file+".json")),atlas,true,.008f);
  var a=Actor(skel,3);a.transform.SetParent(go.transform,false);root.SetActive(true);
  a.transform.localScale=Vector3.one*scale;Debug.Log("RIG10 loaded "+key+" animations="+a.Skeleton.Data.Animations.Count);
  if(a.Skeleton.Data.Animations.Count!=9)throw new Exception("Invalid rig");
  return a;
 }
 static void Pose(SkeletonAnimation a,string k,float time,bool loop=false){
  var s=a.Skeleton;s.SetToSetupPose();var anim=s.Data.FindAnimation(k);if(anim==null)throw new Exception(k);
  anim.Apply(s,0,time,loop,null,1,Spine.MixBlend.Replace,Spine.MixDirection.In);s.UpdateWorldTransform(Spine.Skeleton.Physics.Update);a.LateUpdateMesh();
 }
 static void Run(){
  SessionState.SetBool(Flag,false);
  try{Capture();Debug.Log("RIG10 DONE "+frame);EditorApplication.Exit(0);}
  catch(Exception e){Debug.LogException(e);EditorApplication.Exit(2);}
 }
 static void Capture(){
  if(!Application.isPlaying)throw new Exception("Play Mode required");
  Directory.CreateDirectory(D+"frames");
  log=new StreamWriter(D+"frames.csv");log.AutoFlush=true;
  cam=new GameObject("Arena camera").AddComponent<Camera>();cam.orthographic=true;cam.orthographicSize=4.7f;cam.transform.position=new Vector3(0,.25f,-20);cam.transform.position=new Vector3(0,.25f,-20);cam.clearFlags=CameraClearFlags.SolidColor;
  rt=new RenderTexture(1280,720,24);cam.targetTexture=rt;pixels=new Texture2D(1280,720,TextureFormat.RGB24,false);
  Layer("Arena","04DoThi_BigPicture/bg33",0,0,19.5f,9.75f,-15,Color.white);
  Layer("Atmosphere",null,0,0,18,10,-12,new Color(.035f,.09f,.16f,.46f));
  Layer("Ground","03RungRam_BigPicture/LandXL_1",0,-5.02f,19,6,-10,new Color(.64f,.69f,.75f));
  var line=Layer("Floor",null,0,-2.29f,18,.018f,-3,new Color(.92f,.95f,1,.38f));
  var heroPath="Assets/Character/SpineNu/main_nu_normal/main_nu_normal";
  var main=Load(heroPath+".png");main.name="main_nu_normal";
  var extra=Load(heroPath+"_2.png");extra.name="main_nu_normal_2";
  var mat=new Material(Shader.Find("Spine/Skeleton"));mat.EnableKeyword("_STRAIGHT_ALPHA_INPUT");mat.SetFloat("_StraightAlphaInput",1);
  var charAtlas=SpineAtlasAsset.CreateRuntimeInstance(new TextAsset(File.ReadAllText(heroPath+".atlas.txt")),new[]{main,extra},mat,true);
  var hero=Actor(SkeletonDataAsset.CreateRuntimeInstance(new TextAsset(File.ReadAllText(heroPath+".json")),charAtlas,true,.007f),6);
  var skin=new Spine.Skin("Review");foreach(var k in new[]{"body/bodygirl1","head/headgirl1"})skin.AddSkin(hero.Skeleton.Data.FindSkin(k));hero.Skeleton.SetSkin(skin);
  hero.transform.localScale=new Vector3(-1.25f,1.25f,1);
  var pet=Actor(AssetDatabase.LoadAssetAtPath<SkeletonDataAsset>("Assets/Monster/24 Phong Linh Lang/Spine/PhongLinhQuang_SkeletonData.asset"),4);
  pet.transform.localScale=Vector3.one*.41f;pet.gameObject.SetActive(false);
  VfxClip FX(string key){
   var v=U.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Vfx/Prefabs/Vfx_Boss_"+key+".prefab")).GetComponent<VfxClip>();
   v.ApplySorting(0,10);v.gameObject.SetActive(false);return v;
  }
  void Show(VfxClip v,float age,float duration,float x,float w,float h){
   bool on=age>=0&&age<duration;v.gameObject.SetActive(on);if(!on)return;
   v.transform.position=new Vector3(x,-2.27f,0);v.transform.localScale=new Vector3(w,h,1);v.Sample(age);
  }
  var circle=FX("NoTron");var band=FX("VetThang");
  var ice=new[]{FX("BangTruy"),FX("BangTruy"),FX("BangTruy")};
  var waves=File.ReadAllLines(D+"rain.csv").Select(l=>int.Parse(l.Split(',')[0])).ToArray();
  var lines=File.ReadAllLines(D+"hits.csv").Select(l=>l.Split(',').Select(int.Parse).ToArray()).Where(v=>v[6]==0).ToArray();
  foreach(int n in new[]{27,28,32}){
   var b=Boss(n,n==27?1:1.8f);var rows=lines.Where(v=>v[0]==n).ToArray();
   var cfg=new BossStoryConfig();cfg.ApplyPhase(0,rows.Skip(2).Select(v=>new BossStorySkill(v[2],v[1]-1,v[3],v[4],v[5])).ToArray());
   if(n==27) rows=rows.Concat(new[]{new[]{27,4,6,waves[0],150,0,0,1,0,150}}).ToArray();
   foreach(var row in rows){
    int id=row[1],type=row[2],ms=row[3];bool basic=id<2,rain=id==4;
    var plan=BossStoryCast.Plan(cfg,rain?1:basic?0:id-1,true);
    if(!rain&&(plan.Type!=type||(!basic&&plan.Warn!=ms)))throw new Exception("cast mismatch");
    string anim=basic?"Attack_"+(id+1):BossStoryPose.TungState(plan.Anim);
    float dur=b.Skeleton.Data.FindAnimation(anim).Duration;
    float peak=dur*(id==0?.52f:id==1?.62f:id==2?.43f:n==32?.52f:n==28?.68f:.46f);
    float deadline=ms/1000f;float start=basic?0:deadline-peak;
    float bx=-2.65f,tx=rain?1.8f:bx+(basic?2.49f:4.5f);
    int end=rain?waves[1]+1020:ms+1020;
    Debug.Log($"RIG10 {n} {anim} {ms} ms peak={peak}");
    for(int tick=-480;tick<end;tick+=20){
     int since=rain&&tick>=2500?tick-2500:tick;
     float tm=since*.001f;bool landed=since>=ms;
     float time=basic?(tm<deadline?tm*peak/deadline:peak+tm-deadline):tm-start;
     string k=anim;
     if(tm<0||time>=dur){k="Idle";time=tm<0?tm+.48f:time-dur;}
     else if(!basic&&time<0){k=BossStoryPose.GongState(plan.Anim);time=tm;}
     else if(!basic&&tm<start){k=BossStoryPose.GongState(plan.Anim);time=tm;}
     if(rain&&since<0){time=.48f+tm;k="Idle";}
     float dash=type==4?Mathf.SmoothStep(0,1,Mathf.InverseLerp(start,deadline,tm)):0;
     b.transform.position=new Vector3(bx+dash*(tx-bx),-2.27f,0);
     hero.transform.position=new Vector3(tx,-2.27f,0);
     Pose(b,k,time,k=="Idle"||k.EndsWith("Gong"));Pose(hero,"normal/idle",frame*.02f,true);
     if(landed&&row[7]>0&&since<ms+200){hero.Skeleton.G=.35f;hero.Skeleton.B=.35f;hero.LateUpdateMesh();}
     else{hero.Skeleton.G=1;hero.Skeleton.B=1;hero.LateUpdateMesh();}
     pet.gameObject.SetActive(type==3&&landed);
     if(pet.gameObject.activeSelf){pet.transform.position=new Vector3(.1f,-2.25f,0);Pose(pet,"Idle",tm,true);}
     Show(circle,type==1?tm-deadline:-1,.52f,tx,plan.P0/160f,plan.P0/160f);
     Show(band,type==2?tm-deadline:-1,.45f,bx,plan.P0/360f,1);
     for(int a=0;a<3;a++)Show(ice[a],rain?tm-deadline+.23f:-1,2.23f,new[]{-2f,1.8f,5.2f}[a],1.25f,1.25f);
     cam.Render();RenderTexture.active=rt;pixels.ReadPixels(new Rect(0,0,1280,720),0,0);pixels.Apply();
     File.WriteAllBytes(D+"frames/"+frame.ToString("00000")+".jpg",pixels.EncodeToJPG(94));
     log.WriteLine(string.Join(",",frame,n,id,type,ms,row[4],row[5],tick,k,Mathf.RoundToInt(time*1000),row[7],row[8],row[9]));
     frame++;
    }
   }
   b.transform.root.gameObject.SetActive(false);
  }
  RenderTexture.active=null;cam.targetTexture=null;rt.Release();log.Close();
 }
}
