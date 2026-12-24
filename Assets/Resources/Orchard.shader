Shader "Ranbhoomi/Orchard" {
 Properties {
 _Tree("Tree",2D)="white"{}
 _Bush("Bush",2D)="white"{}
 _Tuft("Tuft",2D)="white"{}
 _Frond("Frond",2D)="white"{}
 _Cut("Cut",2D)="white"{}
 _BarkLeaf("BarkLeaf",2D)="white"{}
 _Mask("Mask",2D)="white"{}
 _Tint("Tint",Color)=(1,1,1,1)
 _Ring("Ring",Vector)=(0,0,5000,0)
 }
 SubShader { Pass {
 Cull Off
 CGPROGRAM
 #pragma target 3.0
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 sampler2D _Tree,_Bush,_Tuft,_Frond,_Cut,_BarkLeaf,_Mask;
 float4 _Ring,_Tint;
 struct V {float4 vertex:POSITION;float2 st:TEXCOORD0;float4 color:COLOR;float3 normal:NORMAL;};
 struct F {float4 pos:SV_POSITION;float3 world:TEXCOORD0;float2 st:TEXCOORD1;float4 shade:TEXCOORD2;float4 data:TEXCOORD3;};
 F vert(V v){
  F o;
  float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;
  float3 n=UnityObjectToWorldNormal(v.normal);
  o.world=w;o.st=v.st;o.shade=float4(v.color.rgb*_Tint.rgb,v.color.a);
  o.data=float4(saturate(dot(n,float3(-.53,.76,-.38))),1-abs(n.y),distance(w,_WorldSpaceCameraPos),1);
  w.x+=sin(w.z*1.4+w.x*.17+_Time.y*1.6)*.075*v.st.y;
  o.pos=UnityWorldToClipPos(w);
  return o;
 }
 float4 frag(F i):SV_Target {
  float tag=i.shade.a;
  float2 uv=i.st;
  float2 p=i.world.xz;
  float3 c=i.shade.rgb;
  float4 leaf;
  if(tag<.085)leaf=tex2D(_Tree,uv);
  else if(tag<.114)leaf=tex2D(_Bush,uv);
  else if(tag<.14)leaf=float4(tex2D(_BarkLeaf,uv).rgb,tex2D(_Mask,uv).r);
  else if(tag<.2){clip(54.0-i.data.z);leaf=tex2D(_Tuft,uv);}
  else leaf=float4(tex2D(_Frond,uv).rgb,tex2D(_Cut,uv).r);
  clip(leaf.a-.28);
  c*=(float3(.10,.17,.055)+leaf.rgb*.97)*(.87+.29*uv.y);
  c*=float3(.66,.69,.74)+float3(.51,.46,.34)*i.data.x;
  float edge=abs(length(p-_Ring.xy)-_Ring.z);
  c=lerp(c,float3(.08,.92,.91),1.0-smoothstep(.32,1.12,edge));
  return float4(lerp(c,float3(.77,.83,.84),smoothstep(72.0,188.0,i.data.z)),1.0);
 }
 ENDCG
 } }
}
