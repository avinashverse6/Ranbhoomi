Shader "Ranbhoomi/Sandstone" {
 SubShader {
  Tags { "RenderType"="Opaque" }
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   struct V { float4 vertex:POSITION; float3 normal:NORMAL; fixed4 color:COLOR; };
   struct F { float4 pos:SV_POSITION; fixed3 rgb:COLOR; };
   F vert(V v) {
     F o;
     o.pos=UnityObjectToClipPos(v.vertex);
     float sun=saturate(dot(UnityObjectToWorldNormal(v.normal),float3(-0.42,0.81,-0.4)));
     float3 base=v.color.rgb*(0.66+0.42*sun);
     o.rgb=lerp(base,float3(0.77,0.84,0.84),saturate((o.pos.w-13)*0.018));
     return o;
   }
   fixed4 frag(F i):SV_Target { return fixed4(i.rgb,1); }
   ENDCG
  }
 }
}
