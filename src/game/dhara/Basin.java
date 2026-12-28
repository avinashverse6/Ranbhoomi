package game.dhara;
import java.nio.*;
import java.util.*;
import static java.lang.Math.*;

/** Coordinate system in metres east and north. Render conversion flips north to -Z. */
final class Basin {
 static final float[][] sites={{-350,-186},{-543,421},{425,196},{352,-500},{-468,-605},{-339,683},{648,-127},{371,653},{-780,7}};
 static final String[] names={"Dyers Lane","Bastion","Orchards","Ox Road","Mill","Fishers","Quarry","Pass","Watch"};
 static final int[][] bridges={{33,-645},{-63,-82},{-52,404}};
 final byte[] map;
 final ArrayList<Feature> galleries=new ArrayList<>();
 static class Feature {
  boolean upper;
  float X(float u,float v){return x+c*u-s*v;}
  float Z(float u,float v){return z+s*u+c*v;}
  float east(float X,float Z){return (X-x)*c+(Z-z)*s;}
  float north(float X,float Z){return (Z-z)*c-(X-x)*s;}
  boolean rebuilt(){
   return kind==6&&((abs(x+350)<100&&abs(z+186)<100)||
    (abs(x-425)<80&&abs(z-196)<80)||(abs(x-352)<65&&abs(z+500)<65)||
    (abs(x+468)<60&&abs(z+605)<60));
  }
  boolean steps(float X,float Z){return abs(east(X,Z)+2.2f)<.8f&&v(X,Z)<2;}

  int kind;float x,z,h,w,d,c,s;
  Feature(int k,float X,float Z,float y,float a,float b,float t){
   kind=k;x=X;z=Z;h=y;w=a;d=b;c=(float)cos(t);s=(float)sin(t);
  }
  float u(float X,float Z){return abs((X-x)*c+(Z-z)*s);}
  float v(float X,float Z){return abs((Z-z)*c-(X-x)*s);}
 }
 final ArrayList<ArrayList<Feature>> grid=new ArrayList<>();
 static int index(float x){return max(0,min(99,(int)((x+1000)/20)));}
 ArrayList<Feature> near(float x,float z){return grid.get(index(x)+100*index(z));}
 void insert(Feature f){
  float r=f.w+f.d+2;
  for(int i=index(f.x-r);i<=index(f.x+r);i++)for(int j=index(f.z-r);j<=index(f.z+r);j++)grid.get(j*100+i).add(f);
 }
 Basin(byte[] data){
  map=data;ByteBuffer b=ByteBuffer.wrap(data).order(ByteOrder.LITTLE_ENDIAN);
  if(b.getInt()!=0x32524844)throw new IllegalArgumentException("Survey");
  b.position(4+501*501*7);
  for(int i=0;i<10000;i++)grid.add(new ArrayList<>());
  int count=b.getInt();
  while(count-->0){
   int k=b.get();float x=b.getFloat(),z=b.getFloat(),h=b.getFloat(),w=b.getFloat(),d=b.getFloat(),t=b.getFloat(),height=b.getFloat();
   if(k==6&&d>3.55f&&w>5.8f&&height<8){
    Feature home=new Feature(k,x,z,h,w,d,t);home.upper=true;galleries.add(home);insert(home);continue;
   }
   if(k==0||k==5||k==6||k==7||k==8||k==12)insert(new Feature(k,x,z,h,k==0?max(.35f,.054f*height):w,k==0?max(.35f,.054f*height):d,t));
  }
  while(b.hasRemaining())insert(new Feature(b.get(),b.getFloat(),b.getFloat(),b.getFloat(),b.getFloat(),b.getFloat(),b.getFloat()));
  for(int i=0;i<36;i++){
   if(i==5||i==6||i==25||i==26||i==32||i==33)continue;
   float t=(float)(i*PI/18),x=-543+64*(float)cos(t),z=421+64*(float)sin(t);
   insert(new Feature(20,x,z,78,2,6.15f,t));
   if(i==0||i==4||i==7||i==12||i==18||i==24||i==27||i==31||i==34)insert(new Feature(21,x,z,78,7.57f,7.57f,t));
  }
  for(int angle:new int[]{55,255,325}){
   float t=(float)toRadians(angle),x=(float)cos(t),z=(float)sin(t);
   for(int side:new int[]{-1,1})insert(new Feature(20,-543+64*x-side*z*8.9f,421+64*z+side*x*8.9f,78,2.55f,2.8f,t));
  }
  for(int i=-3;i<=3;i++)for(int side:new int[]{-1,1})insert(new Feature(20,-588+side*4.95f,421+i*5.3f,78,.53f,.53f,0));
  insert(new Feature(20,-586.8f,412,78,1.2f,4.4f,0));
 }
 float value(int i,boolean edge){return edge?(map[i+6]&255)-100:((map[i]&255)+(map[i+1]<<8))*.01f;}
 float sample(float x,float z,boolean edge){
  x=max(0,min(499.9999f,(x+1000)*.25f));z=max(0,min(499.9999f,(z+1000)*.25f));
  int i=4+7*((int)x+501*(int)z),sign=1;
  x-=(int)x;z-=(int)z;
  if(x+z>1){i+=3514;sign=-1;x=1-x;z=1-z;}
  float a=value(i,edge);return a+x*(value(i+7*sign,edge)-a)+z*(value(i+3507*sign,edge)-a);
 }
 boolean bridge(float x,float z){for(int[] p:bridges)if(abs(x-p[0])<=57&&abs(z-p[1])<=3.94)return true;return false;}
 boolean wet(float x,float z){return !bridge(x,z)&&sample(x,z,false)<0&&!(x>=-107&&x<=-90.6&&abs(z+101)<1.55);}
 float floor(float x,float z){
  if(bridge(x,z))return 2.58f;
  float h=max(-.64f,sample(x,z,false));
  if(x>=-107&&x<=-90.6&&abs(z+101)<1.55)h=max(h,.88f);
  if(abs(x+588)<6&&abs(z-421)<17.5)h=78.29f;
  ArrayList<Feature> local=near(x,z);
  for(int i=0;i<local.size();i++){
   Feature o=local.get(i);
   if(o.kind!=6)continue;
   float u=o.u(x,z),v=o.v(x,z);
   if(u<o.w+.14&&v<o.d+.15)return o.h+.31f;
   if(u<1.57f&&v<o.d+1.55f&&o.rebuilt()){
    float weight=min(1,(o.d+1.55f-v)/1.4f)*min(1,(1.57f-u)/.65f);
    return h+weight*(o.h+.31f-h);
   }
  }
  return h;
 }
 Feature gallery(float x,float z){
  ArrayList<Feature> group=near(x,z);
  for(int i=0;i<group.size();i++){
   Feature f=group.get(i);if(f.upper&&f.u(x,z)<f.w&&f.v(x,z)<f.d)return f;
  }
  return null;
 }
 float level(float x,float z,float previous){
  Feature f=gallery(x,z);
  if(f==null)return 0;
  if(f.steps(x,z))return .8f*(2+f.north(x,z));
  return previous>1.6f?3.2f:0;
 }
 boolean floorStep(float ox,float oz,float prev,float x,float z,float pad){
  Feature f=gallery(x,z);
  if(f==null)return prev==0;
  float next=level(x,z,prev);
  if(abs(next-prev)>.19f)return false;
  if(next>0&&(f.u(x,z)>f.w-.2f-pad||f.v(x,z)>f.d-.2f-pad))return false;
  float u=abs(f.east(x,z)+2.2f),v=f.north(x,z);
  if(abs(v)<2&&abs(u-.8f)<pad)return false;
  if(u<.8f+pad&&((v>=2&&v<2+pad&&prev==0)||(v<=-2&&v>-2-pad&&prev>1.6f)))return false;
  return true;
 }
 boolean blocked(float x,float z,float pad){
  if(abs(x)>999||abs(z)>999||sample(x,z,true)<=5+pad)return true;
  for(int[] p:bridges)if(abs(x-p[0])<54&&abs(abs(z-p[1])-3.78f)<.13f+pad)return true;
  ArrayList<Feature> local=near(x,z);
  for(int i=0;i<local.size();i++){
   Feature f=local.get(i);float u=f.u(x,z),v=f.v(x,z);
   if(u>=f.w+pad+.18f||v>=f.d+pad+.18f)continue;
   if(f.kind>=30){
    float a=max(0,u-f.w),b=max(0,v-f.d);
    if(a*a+b*b<(pad+.015f)*(pad+.015f))return true;
    continue;
   }
   if(f.kind==6&&u<f.w-.18-pad&&(v<f.d-.18-pad||u<.76-pad))continue;
   if((f.kind==0||f.kind==21)&&u*u+v*v>(f.w+pad)*(f.w+pad))continue;
   return true;
  }
  return false;
 }
}
