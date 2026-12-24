Shader "Ranbhoomi/Monsoon" {
 Properties {
 _Meadow("Meadow",2D)="white"{}
 _Slope("Slope",2D)="white"{}
 _Stone("Stone",2D)="white"{}
 _Earth("Earth",2D)="white"{}
 _Sky("Sky",2D)="white"{}
 _Land("Land",2D)="white"{}
 _Leaf("Leaf",2D)="white"{}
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
 sampler2D _Meadow,_Slope,_Stone,_Earth,_Sky,_Land,_Leaf;
 float4 _Ring,_Tint;
 struct V {float4 vertex:POSITION;float2 st:TEXCOORD0;float4 color:COLOR;float3 normal:NORMAL;};
 struct F {float4 pos:SV_POSITION;float3 world:TEXCOORD0;float2 st:TEXCOORD1;float4 shade:TEXCOORD2;float4 data:TEXCOORD3;};
 F vert(V v){
  F o;
  float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;
  float3 n=UnityObjectToWorldNormal(v.normal);
  o.world=w;o.st=v.st;o.shade=float4(v.color.rgb*_Tint.rgb,v.color.a);
  o.data=float4(saturate(dot(n,float3(-.53,.76,-.38))),1-abs(n.y),distance(w,_WorldSpaceCameraPos),1);
  o.pos=UnityWorldToClipPos(w);
  return o;
 }
 float4 frag(F i):SV_Target {
  float tag=i.shade.a;
  float2 uv=i.st;
  float2 p=i.world.xz;
  float3 c=i.shade.rgb;
  if(tag<.02){
   float grain=tex2D(_Earth,p*.017).r;
   float2 lane=abs(frac((p+2.4*sin(p.yx*.09))*.01)*100.0-50.0);
   float track=1.0-smoothstep(1.1,3.4,min(lane.x,lane.y)+grain*1.87);
   float slope=smoothstep(.024,.088,i.data.y+grain*.025);
   float shore=1.0-smoothstep(17.0,27.0,abs(p.x-200.0)+grain*4.0);
   float3 grass=float3(.19,.27,.12)+.63*tex2D(_Meadow,p*.18).rgb+.19*tex2D(_Land,p*.044).rgb;
   float3 dirt=float3(.32,.21,.14)+.65*tex2D(_Earth,p*.117).rgb+.18*tex2D(_Leaf,p*.12).rgb;
   float3 dry=lerp(grass,dirt,saturate(track+.23*grain));
   dry=lerp(dry,float3(.24,.22,.20)+.75*tex2D(_Slope,p*.104).rgb,slope*.88);
   c*=lerp(dry,float3(.28,.25,.21)+.71*tex2D(_Stone,p*.184).rgb,shore);
  }else{
   float2 rip=tex2D(_Slope,p*.07+_Time.y*.013).rg-tex2D(_Slope,p.yx*.15-_Time.y*.022).gb;
   float3 sky=tex2D(_Sky,float2(.48,.61)+rip*.05).rgb;
   c=float3(.08,.32,.35)+.24*sky/(sky+1.0)+rip.x*.12;
  }
  c*=float3(.66,.69,.74)+float3(.51,.46,.34)*i.data.x;
  float edge=abs(length(p-_Ring.xy)-_Ring.z);
  c=lerp(c,float3(.08,.92,.91),1.0-smoothstep(.32,1.12,edge));
  return float4(lerp(c,float3(.77,.83,.84),smoothstep(72.0,188.0,i.data.z)),1.0);
 }
 ENDCG
 } }
}
