package game.dhara;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.*;
import com.google.android.filament.gltfio.*;
import com.google.android.filament.TransformManager;

/** Bounded resident square around observer. Scenery uses shared glTF instances. */
final class Districts {
 final Main app;
 final boolean[] resident=new boolean[400];
 final List<List<Decoration>> cells=new ArrayList<>();
 final List<List<FilamentInstance>> props=new ArrayList<>();
 final List<Decoration> candidates=new ArrayList<>();
 final int[] used=new int[12];
 int previous=-1;
 float east=9000,north=9000;
 static final class Decoration {
  int kind;float x,h,z,a,s,distance;
  Decoration(ByteBuffer b){kind=b.get();x=b.getFloat();h=b.getFloat();z=b.getFloat();a=b.getFloat();s=b.getFloat();}
 }
 static int column(float v){return Math.min(19,Math.max(0,(int)((v+1000)/100)));}
 static int cell(float x,float z){return column(x)+20*column(z);}
 Districts(Main main,byte[] data){
  app=main;
  for(int i=0;i<400;i++)cells.add(new ArrayList<>());
  for(int i=0;i<12;i++)props.add(new ArrayList<>());
  ByteBuffer b=ByteBuffer.wrap(data).order(ByteOrder.LITTLE_ENDIAN);
  while(b.hasRemaining()){Decoration d=new Decoration(b);cells.get(cell(d.x,d.z)).add(d);}
 }
 boolean stream(float x,float z){
  int tile=cell(x,z),cx=tile%20,cz=tile/20;
  if(tile!=previous){
   previous=tile;
   for(int i=0;i<400;i++)if(resident[i]&&(Math.abs(cx-i%20)>1||Math.abs(cz-i/20)>1)){
    app.drop(Integer.toString(i));resident[i]=false;
   }
  }
  int next=-1;float best=Float.MAX_VALUE;
  for(int ix=Math.max(0,cx-1);ix<=Math.min(19,cx+1);ix++)for(int iz=Math.max(0,cz-1);iz<=Math.min(19,cz+1);iz++){
   int i=ix+iz*20;if(resident[i])continue;
   float dx=ix*100-950-x,dz=iz*100-950-z;
   if(dx*dx+dz*dz<best){best=dx*dx+dz*dz;next=i;}
  }
  if(!app.streamCell(next))return false;
  if(next>=0){resident[next]=true;return false;}
  if(Math.abs(east-x)+Math.abs(north-z)<4)return true;
  east=x;north=z;candidates.clear();Arrays.fill(used,0);
  for(int i=0;i<400;i++)if(resident[i])for(Decoration d:cells.get(i)){
   d.distance=(d.x-x)*(d.x-x)+(d.z-z)*(d.z-z);
   if(d.distance<(d.kind<10?48*48:28*28))candidates.add(d);
  }
  candidates.sort((a,b)->Float.compare(a.distance,b.distance));
  for(int i=0;i<Math.min(app.light()?16:app.hud.quality==0?24:40,candidates.size());i++){
   Decoration d=candidates.get(i);
   List<FilamentInstance> slots=props.get(d.kind);
   int j=used[d.kind]++;
   if(j>=8)continue;
   if(j==slots.size())slots.add(app.instance("prop"+d.kind));
   app.place(slots.get(j).getRoot(),d.x,d.h,d.z,(float)Math.toDegrees(d.a),d.s);
  }
  for(int k=0;k<12;k++)for(int i=used[k];i<props.get(k).size();i++)app.place(props.get(k).get(i).getRoot(),0,-500,0,0,1);
  return true;
 }
}
