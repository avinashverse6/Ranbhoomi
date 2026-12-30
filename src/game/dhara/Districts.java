package game.dhara;
import java.nio.*;
import java.util.*;
final class Districts {
 static int column(float v){return Math.min(19,Math.max(0,(int)((v+1000)/100)));}
 static int cell(float x,float z){return column(x)+20*column(z);}
 static final String[] names=new String[256];
 static {for(int i=0;i<names.length;i++)names[i]="prop"+i;}
 static final class Detail {
  boolean selected;int tree=-1;float cover;String name;float x,y,z,yaw,size,distance;
  Detail(ByteBuffer b){name=names[b.get()&255];x=b.getFloat();y=b.getFloat();z=b.getFloat();yaw=b.getFloat();size=b.getFloat();}
 }
 final List<List<Detail>> cells=new ArrayList<>();final List<Detail> chosen=new ArrayList<>();
 float x=5000,z;int quality;
 Districts(byte[] raw){
  for(int i=0;i<400;i++)cells.add(new ArrayList<>());
  ByteBuffer b=ByteBuffer.wrap(raw).order(ByteOrder.LITTLE_ENDIAN);
  int[] cursor=new int[400];
  while(b.hasRemaining()){
   Detail d=new Detail(b);int tile=cell(d.x,d.z);
   if(d.name.equals("prop10")||d.name.equals("prop17")||d.name.equals("prop18")){
    if(cursor[tile]>=96)throw new IllegalStateException("grove capacity");
    d.tree=tile*96+cursor[tile]++;
   }
   cells.get(tile).add(d);
  }
 }
 final ArrayList<Detail> active=new ArrayList<>(32);
 void add(Rig f,float a,float b,int q,float dt){
  for(int n=0;n<active.size();n++)active.get(n).selected=false;
  if(Math.abs(x-a)+Math.abs(z-b)>3||q!=quality){
   x=a;z=b;quality=q;chosen.clear();
   int c=cell(x,z);
   for(int i=0;i<400;i++)if(Math.abs(i%20-c%20)<=1&&Math.abs(i/20-c/20)<=1)
    for(Detail d:cells.get(i)){
     d.distance=(d.x-x)*(d.x-x)+(d.z-z)*(d.z-z);
     if(d.distance<45*45)chosen.add(d);
    }
   chosen.sort((d,e)->Float.compare(d.distance,e.distance));
  }
  int plants=5+q*4;
  int budget=q==0?16:q==1?24:40;
  int crowns=5+q*3,shrubs=3+q,prior=budget;
  for(Detail d:chosen)if(f.visible(d.x,d.z,47)){
   if(d.name.equals("prop15")){
    f.add(d.distance<144?"prop15":"prop16",d.x,d.y,d.z,d.yaw,d.size);
    continue;
   }
   boolean grass=d.name.equals("prop12")||d.name.equals("prop13")||d.name.equals("prop14");
   boolean guaranteed=!grass&&(prior-- > 0);
   if(grass){
    if(d.distance>169+q*120||plants<=0)continue;
    plants--;
   }else if(d.name.equals("prop10")||d.name.equals("prop17")||d.name.equals("prop18")){
    if(crowns--<=0&&!guaranteed&&d.distance>144)continue;
   }else if(d.name.equals("prop11")){
    if(shrubs--<=0&&!guaranteed&&d.distance>100)continue;
   }else if(budget--<=0&&!guaranteed&&d.distance>100)continue;
   if(grass||d.name.equals("prop11")||d.name.equals("prop10")||d.name.equals("prop17")||d.name.equals("prop18")){
    if(d.cover==0)active.add(d);
    d.selected=true;
   }else f.add(d.name,d.x,d.y,d.z,d.yaw,d.size);

  }

  // The surveyed billboard survives underneath, including while assets load.
  float step=Math.max(.001f,Math.min(.34f,dt*3.8f));
  int outgoing=0;
  for(int j=active.size()-1;j>=0;j--){
   Detail d=active.get(j);
   d.cover=d.selected?Math.min(1,d.cover+step):Math.max(0,d.cover-step);
   if(!d.selected&&(!f.visible(d.x,d.z,49)||outgoing++>=5))d.cover=0;
   if(d.cover==0){active.remove(j);continue;}
   Rig.Draw draw=f.add(d.name,d.x,d.y,d.z,d.yaw,d.size);draw.coverage=d.cover;draw.tree=d.tree;
  }
 }
}
