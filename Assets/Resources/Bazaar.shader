Shader "Ranbhoomi/Bazaar" {
 Properties { _MainTex ("Detail",2D)="white"{} }
 SubShader { Pass {
 Cull Off
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 sampler2D _MainTex;
 struct F {float4 pos:SV_POSITION;float2 st:TEXCOORD0;half light:TEXCOORD1;};
 F vert(appdata_base v){
  F o;o.pos=UnityObjectToClipPos(v.vertex);o.st=v.texcoord.xy;
  o.light=.58+.65*saturate(dot(UnityObjectToWorldNormal(v.normal),float3(-.53,.76,-.38)));return o;
 }
 fixed4 frag(F i):SV_Target{return fixed4((half3(.19,.13,.085)+tex2D(_MainTex,i.st).rgb*.84)*i.light,1);}
 ENDCG
 } }
}
