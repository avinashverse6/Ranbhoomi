Shader "Ranbhoomi/Sandstone" {
 Properties { _Grain ("Surface",2D)="white" {} _Kind ("Surface type",Float)=0 }
 SubShader {
  Tags { "RenderType"="Opaque" }
  Pass {
   Cull Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _Grain;
   float _Kind;
   struct V { float4 vertex:POSITION; float3 normal:NORMAL; fixed4 color:COLOR; };
   struct F { float4 pos:SV_POSITION; half4 rgb:COLOR; float3 uv:TEXCOORD0; };
   F vert(V v) {
     F o;
     o.pos=UnityObjectToClipPos(v.vertex);
     float3 n=UnityObjectToWorldNormal(v.normal);
     float sun=saturate(dot(n,float3(-.53,.76,-.38)));
     float3 lit=v.color.rgb*(float3(.56,.6,.68)+float3(.56,.47,.32)*sun);
     float3 p=v.vertex.xyz;
     float wall=0;
     if(_Kind==1 && abs(v.normal.y)<.2 && p.y<7.6 && p.z<22) wall=1;
     o.uv=float3(wall>0?float2(abs(v.normal.x)>.7?p.z:p.x,p.y):p.xz+p.y*float2(.26,.87),wall);
     if(_Kind==2) {
       float shade=smoothstep(1.6,2.6,length(abs(p.xz-.65)-5));
       lit*=.67+.33*shade;
       lit*=1-.28*smoothstep(11,14,max(abs(p.x),abs(p.z)));
     }
     o.rgb=half4(lit,saturate((o.pos.w-10)*.023));
     return o;
   }
   fixed4 frag(F i):SV_Target {
     float2 uv=i.uv.xy;
     half3 grain=tex2D(_Grain,uv*(_Kind==0?2:.29)).rgb;
     half3 c=i.rgb.xyz*(.7+.41*grain.r+.22*grain.g);
     if(i.uv.z>.5){
       float2 block=uv*float2(1.32,3.7)+grain.g*.045;
       block.x+=floor(block.y)*.5;
       float2 edge=abs(frac(block)-.5);
       c*=.86+.24*tex2D(_Grain,(floor(block)+.5)/256).r;
       c*=1-.31*smoothstep(.43,.49,max(edge.x,edge.y));
     }
     if(_Kind==2) c*=.67+.57*tex2D(_Grain,uv*.071).b;
     return fixed4(lerp(c,float3(.91,.81,.68),i.rgb.a),1);
   }
   ENDCG
  }
 }
}
