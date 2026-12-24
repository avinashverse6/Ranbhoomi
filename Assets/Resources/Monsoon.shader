Shader "Ranbhoomi/Monsoon" {
 Properties {
 _Meadow("Grass",2D)="white"{}
 _Stone("Ghat",2D)="white"{}
 _Slope("Rock",2D)="white"{}
 _Earth("Path",2D)="white"{}
 _Tree("Canopy",2D)="white"{}
 _Bush("Thicket",2D)="white"{}
 _Tuft("Bermuda",2D)="white"{}
 _Sky("Clouds",2D)="white"{}
 _Ring("Ring",Vector)=(0,0,5000,0)
 }
 SubShader { Pass {
 Cull Off
 CGPROGRAM
 #pragma target 3.0
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 sampler2D _Meadow,_Stone,_Slope,_Earth,_Tree,_Bush,_Tuft,_Sky;
 float4 _Ring;
 struct V {float4 vertex:POSITION;float2 st:TEXCOORD0;half4 color:COLOR;float3 normal:NORMAL;};
 struct F {float4 pos:SV_POSITION;float3 world:TEXCOORD0;float2 st:TEXCOORD1;half4 data:TEXCOORD2;half4 shade:COLOR;};
 F vert(V i) {
  F o;
  float3 w=mul(unity_ObjectToWorld,i.vertex).xyz;
  o.world=w;o.st=i.st;o.shade=i.color;
  float3 n=UnityObjectToWorldNormal(i.normal);
  o.data.x=1-abs(n.y);
  o.data.y=saturate(dot(n,float3(-.53,.76,-.38)));
  o.data.z=distance(w,_WorldSpaceCameraPos);
  if(i.color.a>.02 && i.color.a<.22)
   w.x+=sin(w.z*1.4+w.x*.17+_Time.y*1.6)*.08*i.st.y;
  o.pos=UnityWorldToClipPos(w);
  o.data.w=smoothstep(45,181,o.data.z);
  return o;
 }
 half4 frag(F i):SV_Target {
  float2 p=i.world.xz;
  half3 c;
  if(i.shade.a<.02) {
   half3 grass=tex2D(_Meadow,p*.18).rgb;
   half3 earth=tex2D(_Earth,p*.117).rgb;
   half3 noise=tex2D(_Earth,p*.017).rgb;
   float2 lane=abs(frac((p+2.4*sin(p.yx*.09))/100)*100-50);
   half trail=1-smoothstep(1.1,3.4,min(lane.x,lane.y)+noise.r*1.87);
   half slope=smoothstep(.024,.088,i.data.x+noise.g*.025);
   half shore=1-smoothstep(17,27,abs(p.x-200)+noise.r*4);
   c=lerp(grass*half3(.91,1.14,.83),earth, saturate(trail+.36*noise.r));
   c=lerp(c,tex2D(_Slope,p*.104).rgb,slope*.83);
   c=lerp(c,tex2D(_Stone,p*.184).rgb,shore);
   c*=i.shade.rgb*(.71+.57*i.data.y)*(.79+.55*noise.r);
  } else if(i.shade.a>.87) {
   float t=_Time.y;
   half2 rip=tex2D(_Slope,p*.069+float2(t*.021,0)).rg-tex2D(_Slope,p.yx*.157+float2(0,t*.035)).gb;
   float3 v=normalize(_WorldSpaceCameraPos-i.world);
   half fresnel=pow(1-saturate(v.y),3);
   half bank=smoothstep(9,15,abs(p.x-200)+rip.x*2);
   half3 haze=tex2D(_Sky,float2(.5+v.x*.24,.56+v.y*.23)+rip*.061).rgb;
   half3 bed=tex2D(_Stone,p*.2+rip*.08).rgb;
   c=lerp(half3(.085,.31,.34),bed*half3(.66,.93,.79),bank*.52);
   c=lerp(c,haze/(haze+1.0),.18+.61*fresnel)+rip.x*.12;
   c+=pow(saturate(dot(reflect(-v,normalize(float3(rip.x*.31,1,rip.y*.31))),float3(-.53,.76,-.38))),65)*.85;
  } else {
   half4 leaf;
   if(i.shade.a<.085)leaf=tex2D(_Tree,i.st);
   else if(i.shade.a<.14)leaf=tex2D(_Bush,i.st);
   else {clip(54-i.data.z);leaf=tex2D(_Tuft,i.st);}
   clip(leaf.a-.28);
   c=leaf.rgb*i.shade.rgb*(.86+.35*i.st.y);
  }
  half edge=abs(length(p-_Ring.xy)-_Ring.z);
  c=lerp(c,half3(.07,.83,.94),1-smoothstep(.22,1.03,edge));
  return half4(lerp(c,half3(.77,.83,.84),i.data.w),1);
 }
 ENDCG
 } }
}
