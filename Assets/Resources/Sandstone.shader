Shader "Ranbhoomi/Sandstone" {
 Properties {
 _Mason("Mason",2D)="white"{}
 _Red("Red",2D)="white"{}
 _Relief("Relief",2D)="white"{}
 _Wood("Wood",2D)="white"{}
 _Rock("Rock",2D)="white"{}
 _Plaster("Plaster",2D)="white"{}
 _Weave("Weave",2D)="white"{}
 _Hide("Hide",2D)="white"{}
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
 sampler2D _Mason,_Red,_Relief,_Wood,_Rock,_Plaster,_Weave,_Hide;
 float4 _Ring,_Tint;
 struct V {float4 vertex:POSITION;float2 st:TEXCOORD0;float4 color:COLOR;float3 normal:NORMAL;};
 struct F {float4 pos:SV_POSITION;float3 world:TEXCOORD0;float2 st:TEXCOORD1;float4 shade:TEXCOORD2;float4 data:TEXCOORD3;};
 F vert(V v){
  F o;
  float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;
  float3 n=UnityObjectToWorldNormal(v.normal);
  o.world=w;o.st=v.st;o.shade=float4(v.color.rgb*_Tint.rgb,v.color.a);
  o.data=float4(saturate(dot(n,float3(-.53,.76,-.38))),1-abs(n.y),distance(w,_WorldSpaceCameraPos),1);
  if(v.color.a>.31 && v.color.a<.75 && abs(v.color.a-.549)>.004)
   o.st=abs(n.y)>.58?w.xz:float2(abs(n.x)>.7?w.z:w.x,w.y);
  if(v.vertex.y>1.48 || v.vertex.y<.31)o.data.w=0;
  o.pos=UnityWorldToClipPos(w);
  return o;
 }
 float4 frag(F i):SV_Target {
  float tag=i.shade.a;
  float2 uv=i.st;
  float2 p=i.world.xz;
  float3 c=i.shade.rgb;
  // Vertex colour carries the base value even if all textures return zero.
  if(tag>.368 && tag<.395){
   float rib=frac(uv.x*5.2);
   float seam=frac(i.world.y*6.4);
   c*=(.76+.42*tex2D(_Red,uv*.43).rgb)*(.81+.19*smoothstep(.0,.16,seam))*(.87+.13*sin(rib*6.283));
  }else if(tag<.40){
   float3 block=lerp(tex2D(_Mason,uv*.23).rgb,tex2D(_Red,uv*.172).rgb,smoothstep(-75.0,225.0,p.x));
   float2 normalXY=tex2D(_Relief,uv*.23).rg-float2(.5,.5);
   c*=.56+block*(1.02+dot(normalXY,float2(.36,.32)));
  }else if(tag<.50)c*=.51+tex2D(_Plaster,uv*.22).rgb*.95;
  else if(tag<.60)c*=.38+tex2D(_Rock,uv).rgb*.97;
  else if(tag<.72)c*=.49+tex2D(_Wood,uv*.36).rgb*1.05;
  else if(tag<.84)c*=1.0+i.data.w*(.57*tex2D(_Weave,uv*.86).rgb-.21);
  else if(tag<.94)c*=.74+.54*tex2D(_Hide,uv*2.86).r;
  c*=float3(.66,.69,.74)+float3(.51,.46,.34)*i.data.x;
  float edge=abs(length(p-_Ring.xy)-_Ring.z);
  c=lerp(c,float3(.08,.92,.91),1.0-smoothstep(.32,1.12,edge));
  return float4(lerp(c,float3(.77,.83,.84),smoothstep(72.0,188.0,i.data.z)),1.0);
 }
 ENDCG
 } }
}
