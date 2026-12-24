Shader "Ranbhoomi/Sandstone" {
 Properties {
 _Land("Meadow",2D)="white"{}
 _Mason("Fort",2D)="white"{}
 _Leaf("Soil",2D)="white"{}
 _Wood("Wood",2D)="white"{}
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
 sampler2D _Land,_Mason,_Leaf,_Wood;
 fixed4 _Tint; float4 _Ring;
 struct V { float4 vertex:POSITION; float3 normal:NORMAL; fixed4 color:COLOR; };
 struct F { float4 pos:SV_POSITION; half4 rgb:COLOR; float3 uv:TEXCOORD0; half fog:TEXCOORD1; float2 world:TEXCOORD2; };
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
   o.fog=smoothstep(62,192,o.pos.w);
   return o;
 }
 fixed4 frag(F i):SV_Target {
   half3 c=i.rgb.xyz;
   float2 uv=i.uv.xy;
   if(i.uv.z<.2){
     half3 a=tex2D(_Land,uv*.124).rgb;
     half3 b=tex2D(_Leaf,uv*.185).rgb;
     c*=1.46*lerp(a,b,.36+.24*sin(uv.x*.17+uv.y*.22));
   } else if(i.uv.z<.5)c*=tex2D(_Mason,uv*.23).rgb*1.58;
   else if(i.uv.z<.8)c*=tex2D(_Wood,uv*.36).rgb*1.7;
   else c*=.87+.25*tex2D(_Leaf,uv*1.67).r;
   float edge=abs(length(i.world-_Ring.xy)-_Ring.z);
   c=lerp(c,half3(.08,.92,.91),1-smoothstep(.32,1.12,edge));
   return fixed4(lerp(c,float3(.77,.83,.84),i.fog),1);
 }
 ENDCG
 } }
}
