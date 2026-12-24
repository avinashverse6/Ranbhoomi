// Deterministic fake device for menu routing, streaming, mesh buffers and touch tests.
// No Unity graphics, skin deformation, persistence across processes or real Android APIs.
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;
namespace UnityEngine {
 public class MonoBehaviour{public Transform transform=new Transform();}
 public struct Vector2 {
 public float x,y; public Vector2(float a,float b){x=a;y=b;}
 public static Vector2 zero=>default;
 public static Vector2 operator*(Vector2 v,float a)=>new Vector2(v.x*a,v.y*a);
 public static Vector2 operator/(Vector2 v,float a)=>v*(1/a);
 public static Vector2 operator-(Vector2 a,Vector2 b)=>new Vector2(a.x-b.x,a.y-b.y);
 public static Vector2 ClampMagnitude(Vector2 v,float m)=>v/Math.Max(1,MathF.Sqrt(v.x*v.x+v.y*v.y)/m);
 }
 public struct Vector3 {
 public float x,y,z;public Vector3(float a,float b,float c){x=a;y=b;z=c;}
 public static Vector3 one=>new Vector3(1,1,1);
 public static Vector3 right=>new Vector3(1,0,0);
 public static Vector3 left=>right*(-1);
 public static Vector3 up=>new Vector3(0,1,0);
 public static Vector3 forward=>new Vector3(0,0,1);
 public static Vector3 operator*(Vector3 v,float a)=>new Vector3(v.x*a,v.y*a,v.z*a);
 public static Vector3 operator+(Vector3 a,Vector3 b)=>new Vector3(a.x+b.x,a.y+b.y,a.z+b.z);
 public static Vector3 operator-(Vector3 a,Vector3 b)=>a+b*(-1);
 public float sqrMagnitude=>x*x+y*y+z*z;
 public float magnitude=>MathF.Sqrt(sqrMagnitude);
 public Vector3 normalized=>this*(1/Math.Max(.001f,magnitude));
 public static implicit operator Vector2(Vector3 p)=>new Vector2(p.x,p.y);
 }
 public struct Quaternion {
 public static Quaternion Euler(float a,float b,float c)=>default;
 public static Quaternion Slerp(Quaternion a,Quaternion b,float f)=>a;
 public static Vector3 operator*(Quaternion q,Vector3 v)=>v;
 }
 public struct Color32 {public byte r,g,b,a;public Color32(byte x,byte y,byte z,byte t){r=x;g=y;b=z;a=t;}
 public static Color32 Lerp(Color32 a,Color32 b,float f)=>a;
 public static implicit operator Color32(Color c)=>default;}
 public struct Color {public Color(float a,float b,float c,float d=1){}
 public static Color white,black,red,cyan;}
 public struct Rect {public float x,y,width,height;public Rect(float a,float b,float c,float d){x=a;y=b;width=c;height=d;}
 public float xMin=>x;public float xMax=>x+width;
 public Vector2 center=>new Vector2(x+width/2,y+height/2);
 public bool Contains(Vector2 v)=>v.x>=x && v.x<xMax && v.y>=y && v.y<y+height;}
 public static class Mathf {
 public const float PI=MathF.PI,Deg2Rad=PI/180,Rad2Deg=180/PI;
 public static float Cos(float f)=>MathF.Cos(f);
 public static float Sin(float f)=>MathF.Sin(f);
 public static float Exp(float f)=>MathF.Exp(f);
 public static float Abs(float f)=>MathF.Abs(f);
 public static float Min(float a,float b)=>MathF.Min(a,b);
 public static int Min(int a,int b)=>Math.Min(a,b);
 public static int Max(int a,int b)=>Math.Max(a,b);
 public static float Max(float a,float b)=>MathF.Max(a,b);
 public static float Clamp01(float a)=>Math.Clamp(a,0,1);
 public static float Clamp(float a,float b,float c)=>Math.Clamp(a,b,c);
 public static int Clamp(int a,int b,int c)=>Math.Clamp(a,b,c);
 public static int CeilToInt(float f)=>(int)Math.Ceiling(f);
 public static int RoundToInt(float a)=>(int)Math.Round(a);
 public static float Lerp(float a,float b,float c)=>a+(b-a)*c;
 public static float MoveTowards(float a,float b,float c)=>b;
 public static float DeltaAngle(float a,float b)=>b-a;
 }
 public class GameObject {
 public bool activeSelf=true;public Transform transform;
 public GameObject(string n){transform=new Transform{gameObject=this};}
 public T AddComponent<T>() where T:new()=>new T();
 public void SetActive(bool state){activeSelf=state;}
 }
 public class Transform {
 public Vector3 position,localPosition,up,localScale;public Quaternion rotation,localRotation;
 public GameObject gameObject;public Matrix4x4 worldToLocalMatrix,localToWorldMatrix;
 public void SetParent(Transform p,bool f){} public void LookAt(Vector3 v){}
 public void SetPositionAndRotation(Vector3 v,Quaternion q){position=v;rotation=q;}
 }
 public struct Matrix4x4 {public static Matrix4x4 Scale(Vector3 a)=>default;public static Matrix4x4 operator*(Matrix4x4 a,Matrix4x4 b)=>default;}
 public struct Bounds {public Bounds(Vector3 a,Vector3 b){}}
 public struct BoneWeight {public int boneIndex0,boneIndex1;public float weight0,weight1;}
 public class Mesh {
 public string name;public Vector3[] vertices;public Color32[] colors32;public int[] triangles;public Matrix4x4[] bindposes;public BoneWeight[] boneWeights;
 public Vector2[] uv;public void SetUVs(int n,List<Vector2> u){uv=u.ToArray();}public void Clear(){}public void SetVertices(List<Vector3> v)=>vertices=v.ToArray();
 public void SetColors(List<Color32> v)=>colors32=v.ToArray();
 public int subMeshCount;
 public void SetTriangles(List<int> v,int n){
 if(n==0)triangles=v.ToArray();else {var a=new List<int>(triangles);a.AddRange(v);triangles=a.ToArray();}}
 public void RecalculateNormals(){
 if(vertices.Length>=65535 || colors32!=null && colors32.Length!=vertices.Length || triangles.Length%3!=0)throw new Exception("mesh");
 foreach(int i in triangles)if(i<0 || i>=vertices.Length)throw new Exception("index");
 }}
 public class MeshFilter{public GameObject gameObject=new GameObject("gear");public Mesh sharedMesh;}
 public class MeshRenderer{public Material[] sharedMaterials;public Material sharedMaterial;}
 public class SkinnedMeshRenderer:MeshRenderer{public Transform[] bones;public Transform rootBone;public Mesh sharedMesh;public Bounds localBounds;public bool enabled;}
 public class Shader{}
 public struct Vector4{public Vector4(float a,float b,float c,float d){}} public class Material{public void SetVector(string n,Vector4 v){}public Material(object source){}public void SetColor(string n,Color c){}public void SetTexture(string n,Texture2D t){}}
 public class TextAsset{public byte[] bytes;}
 public static class Resources{public static T Load<T>(string s) where T:new(){
 if(typeof(T)==typeof(TextAsset))return (T)(object)new TextAsset{bytes=File.ReadAllBytes("Assets/Resources/"+s+".bytes")};
 return new T();}}
 public class Camera{public Transform transform=new Transform();public CameraClearFlags clearFlags;public Color backgroundColor;public float nearClipPlane,farClipPlane,fieldOfView;public bool allowHDR,allowMSAA;public Vector3 WorldToScreenPoint(Vector3 v)=>v;}
 public enum TextureFormat{RGBA32}public enum CameraClearFlags{SolidColor,Skybox} public static class RenderSettings{public static Material skybox;}public enum ShadowQuality{Disable}
 public class Texture2D{public Texture2D(){} public Texture2D(int i,int j,TextureFormat t,bool b){} public static Texture2D whiteTexture;public void SetPixels32(Color32[] a){} public void Apply(bool b){}}
 public class Style{public int fontSize;public TextAnchor alignment;}public class Skin{public Style label=new Style();}
 public enum TextAnchor{MiddleCenter} public enum EventType{Repaint}
 public class Event{public static Event current=new Event();public EventType type;}
 public static class GUI{public static Color color;public static Matrix4x4 matrix;public static Skin skin=new Skin();public static void DrawTexture(Rect r,Texture2D t){}public static void Label(Rect r,string s){}}
 public static class GUIUtility{public static void RotateAroundPivot(float y,Vector2 v){}}
 public static class Time{public static int frameCount;public static float deltaTime=1f/30,unscaledDeltaTime=deltaTime;}
 public static class PlayerPrefs{
 static Dictionary<string,int> state=new Dictionary<string,int>();
 public static int GetInt(string k,int d=0)=>state.TryGetValue(k,out int n)?n:d;
 public static void SetInt(string k,int n)=>state[k]=n;public static void Save(){}
 }
 public static class Application{public static bool isMobilePlatform=true;public static int targetFrameRate;}
 public class Display{public static Display main=new Display();public int systemWidth=1600,systemHeight=720;}
 public class Rate{public double value=60;}public class Resolution{public Rate refreshRateRatio=new Rate();}
 public static class Screen{public static Resolution currentResolution=new Resolution();public static int height=540,width=960;public static Rect safeArea=>new Rect(0,0,width,height);public static void SetResolution(int w,int h,bool b){height=h;width=w;}}
 public static class QualitySettings{public static int vSyncCount,antiAliasing;public static ShadowQuality shadows;}
 public enum KeyCode{Escape,Space,E,Q,C,H,M,LeftShift,F,D,A,W,S}
 public enum TouchPhase{Began,Moved,Ended,Canceled}
 public struct Touch{public Vector2 position,deltaPosition;public int fingerId;public TouchPhase phase;}
 public static class Input{
 public static Touch[] touches=Array.Empty<Touch>();public static int touchCount=>touches.Length;
 public static bool simulateMouseWithTouches,multiTouchEnabled;public static Vector3 mousePosition;
 public static bool GetKey(KeyCode k)=>false;public static bool GetKeyDown(KeyCode k)=>false;
 public static bool GetMouseButton(int k)=>false;public static bool GetMouseButtonDown(int k)=>false;
 public static Touch GetTouch(int i)=>touches[i];}
}
class Smoke
{
 const BindingFlags flags=BindingFlags.NonPublic|BindingFlags.Instance;
 static Courtyard app=new Courtyard();
 static object Field(string s)=>typeof(Courtyard).GetField(s,flags).GetValue(app);
 static void Call(string s)=>typeof(Courtyard).GetMethod(s,flags).Invoke(app,null);
 static void Frame(params Touch[] t){Time.frameCount++;Input.touches=t;Call("Update");Call("OnGUI");}
 static Touch T(int id,float x,float y,TouchPhase phase=TouchPhase.Began)=>new Touch{fingerId=id,position=new Vector2(x,540-y)*(Screen.height/540f),phase=phase,deltaPosition=new Vector2(15,0)};
 static void Tap(float x,float y){Frame(T(2,x,y));Frame(T(2,x,y,TouchPhase.Ended));}
 static void Test(bool p){if(!p)throw new Exception("Smoke failure on "+Field("page")+" frame "+Time.frameCount);}
 static void Main(){
 using(var propsFile=new BinaryWriter(File.Create(Path.Combine(Path.GetTempPath(),"market-poses.bin"))))foreach(var item in Market.Pieces){propsFile.Write(item.kind);propsFile.Write(item.at.x);propsFile.Write(item.at.y);propsFile.Write(item.at.z);propsFile.Write(item.yaw);propsFile.Write(item.size);} Console.WriteLine("Market placements "+Market.Pieces.Count);
 var gen=new Carving();
 using(var writer=new BinaryWriter(File.Create(Path.Combine(Path.GetTempPath(),"hand.bin"))))
 {
     void Export(Mesh m)
     {
         writer.Write(m.vertices.Length);writer.Write(m.triangles.Length);
         for(int j=0;j<m.vertices.Length;j++){
             var v=m.vertices[j];var c=m.colors32[j];
             writer.Write(v.x);writer.Write(v.y);writer.Write(v.z);writer.Write(c.r);writer.Write(c.g);writer.Write(c.b);
         }
         foreach(int id in m.triangles)writer.Write(id);
     }
     Export(gen.Relic(0));
     var actor=new Carving.Guard(app.transform,new Material(null),gen);
     foreach(string name in new[]{"Guard","Ranger","Court","Scout","Runner","Elder"})
     {
         var p=Carving.Socket(name);writer.Write(p.x);writer.Write(p.y);writer.Write(p.z);
         Export(Carving.Skin(name,actor.bones));
     }
 }
 var mesh=new Mesh();int peak=0;
 using var well=new BinaryWriter(File.Create(Path.Combine(Path.GetTempPath(),"well-mesh.bin")));
 using var river=new BinaryWriter(File.Create(Path.Combine(Path.GetTempPath(),"river-mesh.bin")));
 using var fort=new BinaryWriter(File.Create(Path.Combine(Path.GetTempPath(),"valley-mesh.bin")));
 for(int i=0;i<400;i++){
 gen.Build(i,mesh);peak=Math.Max(peak,mesh.vertices.Length);
 BinaryWriter file;
 if(Math.Abs(i%20-9)<=1 && Math.Abs(i/20-9)<=1)file=fort;
 else if(Math.Abs(i%20-2)<=1 && Math.Abs(i/20-17)<=1)file=well;
 else if(Math.Abs(i%20-12)<=1 && Math.Abs(i/20-10)<=1)file=river;
 else continue;
 for(int j=0;j<mesh.vertices.Length;j++){
 var v=mesh.vertices[j];var c=mesh.colors32[j];file.Write(v.x);file.Write(v.y);file.Write(v.z);file.Write(c.r);file.Write(c.g);file.Write(c.b);file.Write(c.a);file.Write(mesh.uv[j].x);file.Write(mesh.uv[j].y);}
 }
 Console.WriteLine("400 districts, max vertices "+peak);

 Call("Start");Frame();Tap(700,494);Test(PlayerPrefs.GetInt("outfit")==1);Tap(700,494);Test(PlayerPrefs.GetInt("outfit")==2);Tap(115,358);Tap(480,220);Tap(480,448);
 Test(PlayerPrefs.GetInt("cap")==60);
 Tap(123,218);for(int i=0;i<16;i++)Frame();
 Test(Field("page").ToString()=="Match");
 var g=(Battle)Field("game");
 Tap(806,180);Test(g.Hero.weapon==6);
 Frame(T(1,120,404),T(2,616,292),T(3,877,361));
 Frame(T(1,120,321,TouchPhase.Moved),T(2,660,292,TouchPhase.Moved),T(3,877,361,TouchPhase.Moved));
 Test(g.Hero.step>0 && (float)Field("yaw")>0 && g.Hero.delay>0);
 Frame(T(1,120,321,TouchPhase.Ended),T(2,660,292,TouchPhase.Ended),T(3,877,361,TouchPhase.Ended));
 Tap(46,60);Tap(504,240);Test((bool)Field("marked"));
 Tap(922,37);Test(Field("page").ToString()=="Pause");Tap(490,160);
 g.Hero.hp=0;Frame();Test(Field("page").ToString()=="Result");Tap(460,160);
 for(int i=0;i<16;i++)Frame();
 Test(((Battle)Field("game")).Hero.hp==100);
 foreach(int height in new[]{432,540,720}){
 Screen.height=height;Screen.width=height*20/9;Frame();Tap(60,60);Test(Field("page").ToString()=="Map");Tap(500,250);Test(Field("page").ToString()=="Match");
 }
 var actors=(Carving.Guard[])Field("people");
 var shapes=(Mesh[])Field("props");
 for(int i=0;i<10;i++)
 {
 var a=((Battle)Field("game")).Hero;
 a.weapon=i;a.helm=a.shield=true;a.armour=i%2==0?11:12;
 Frame();Test(actors[0].held.sharedMesh==shapes[i]);
 }
 Console.WriteLine("PASS host entry, settings, loading, pickup, 3-finger input, marker, pause, result, restart");
 }
}
