Shader "Ranbhoomi/Sandstone" {
 Properties {
 _Land("Meadow",2D)="white"{}
 _Mason("Fort",2D)="white"{}
 _Red("Rampart",2D)="white"{}
 _Leaf("Soil",2D)="white"{}
 _Wood("Wood",2D)="white"{}
 _Frond("Frond",2D)="white"{}
 _Cut("Cut",2D)="white"{}
 _BarkLeaf("BarkLeaf",2D)="white"{}
 _Mask("Mask",2D)="white"{}
 _Rock("Rock",2D)="white"{}
 _Weave("Weave",2D)="white"{}
 _Hide("Hide",2D)="white"{}
 _Plaster("Plaster",2D)="white"{}
 _Relief("Relief",2D)="white"{}
 _Ring("Ring",Vector)=(0,0,5000,0)
 _Tint("Tint",Color)=(1,1,1,1)
 }
 SubShader { Pass {
 Cull Off
 CGPROGRAM
 #pragma target 3.0
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 sampler2D _Red,_Land,_Mason,_Leaf,_Wood;
 sampler2D _Frond,_Cut,_BarkLeaf,_Mask,_Rock,_Weave,_Hide,_Plaster,_Relief;
 fixed4 _Tint; float4 _Ring;
 struct V { float4 vertex:POSITION; float2 st:TEXCOORD0; float3 normal:NORMAL; fixed4 color:COLOR; };
 struct F { float4 pos:SV_POSITION; half4 rgb:COLOR; float3 uv:TEXCOORD0; half fog:TEXCOORD1; float2 world:TEXCOORD2; half woven:TEXCOORD3; };
 F vert(V v) {
   F o;
   o.pos=UnityObjectToClipPos(v.vertex);
   float3 n=UnityObjectToWorldNormal(v.normal);
   float sun=saturate(dot(n,float3(-.53,.76,-.38)));
   o.rgb=v.color*_Tint;
   o.world=mul(unity_ObjectToWorld,v.vertex).xz;
   o.rgb.xyz*=float3(.58,.63,.7)+float3(.55,.47,.34)*sun;
   float3 p=v.vertex.xyz;
   o.uv=float3(abs(n.y)>.58?p.xz:float2(abs(n.x)>.7?p.z:p.x,p.y),v.color.a);
   if(abs(v.color.a-.79608)<.002 || abs(v.color.a-.11765)<.002 || abs(v.color.a-.21569)<.002 || abs(v.color.a-.549)<.002)o.uv.xy=v.st;
   o.woven=abs(v.color.a-.79608)<.002 && (v.color.r>v.color.g*1.35 && p.y>1.5 && p.y<1.7 || p.y<.31) ? 0 : 1;
   o.fog=smoothstep(62,192,o.pos.w);
   return o;
 }
 fixed4 frag(F i):SV_Target {
   half3 c=i.rgb.xyz;
   float2 uv=i.uv.xy;
   if(i.uv.z<.05){
     half3 a=tex2D(_Land,uv*.124).rgb;
     half3 b=tex2D(_Leaf,uv*.185).rgb;
     c*=1.46*lerp(a,b,.36+.24*sin(uv.x*.17+uv.y*.22));
   } else if(i.uv.z<.16){
     clip(tex2D(_Mask,uv).r-.43);
     c*=tex2D(_BarkLeaf,uv).rgb*1.38;
   } else if(i.uv.z<.26){
     clip(tex2D(_Cut,uv).r-.41);
     c*=tex2D(_Frond,uv).rgb*1.27;
   } else if(i.uv.z<.4){
     half2 relief=tex2D(_Relief,uv*.23).rg*2-1;
     c*=lerp(tex2D(_Mason,uv*.23).rgb,tex2D(_Red,uv*.172).rgb,smoothstep(.35,3.0,i.world.x*.01+1.1))*(1.48+dot(relief,half2(.34,.42)));
   } else if(i.uv.z<.5)c*=tex2D(_Plaster,uv*.22).rgb*1.49;
   else if(i.uv.z<.6)c*=tex2D(_Rock,uv).rgb*1.35;
   else if(i.uv.z<.72)c*=tex2D(_Wood,uv*.36).rgb*1.7;
   else if(i.uv.z<.84)c*=lerp(half3(1,1,1),.71+.59*tex2D(_Weave,uv*.86).rgb,i.woven);
   else if(i.uv.z<.94)c*=.68+.71*tex2D(_Hide,uv*2.86).rrr;
   else if(i.uv.z<.98)c*=.84+.27*tex2D(_Plaster,uv*.22+_Time.y*.033).r;
   else c*=.87+.25*tex2D(_Leaf,uv*1.67).r;
   float edge=abs(length(i.world-_Ring.xy)-_Ring.z);
   c=lerp(c,half3(.08,.92,.91),1-smoothstep(.32,1.12,edge));
   return fixed4(lerp(c,float3(.77,.83,.84),i.fog),1);
 }
 ENDCG
 } }
}
