Shader "Ranbhoomi/Horizon" {
 Properties { _Sky ("Day",2D)="white"{} }
 SubShader { Tags {"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox"}
 Cull Off ZWrite Off
 Pass {
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 sampler2D _Sky;
 struct F {float4 pos:SV_POSITION;float3 d:TEXCOORD0;};
 F vert(float4 p:POSITION){F o;o.pos=UnityObjectToClipPos(p);o.d=p.xyz;return o;}
 half4 frag(F i):SV_Target{
  float3 d=normalize(i.d);
  float2 uv=float2(.5-atan2(d.z,d.x)*.159155,.5+asin(clamp(d.y,-1,1))*.31831);
  half3 c=tex2D(_Sky,uv).rgb;
  return half4(lerp(half3(.77,.83,.84),half3(.22,.34,.49)+.61*c/(c+.62),smoothstep(.01,.27,d.y)),1);
 }
 ENDCG
 } }
}
