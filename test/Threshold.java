package game.dhara;
import java.nio.file.*;
import java.util.*;
public class Threshold {
 public static void main(String[] args)throws Exception{
  Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
  Set<Basin.Feature> seen=new HashSet<>();
  float peak=0;int blocked=0;
  for(var group:b.grid)for(var f:group)if(f.kind==6&&Math.abs(f.x+350)<55&&Math.abs(f.z+186)<56&&seen.add(f)){
   for(int side:new int[]{-1,1})for(float line:new float[]{-.32f,0,.32f}){
    float prev=f.h+.31f;
    for(int i=0;i<=48;i++){
     float along=side*(f.d-.4f+i*.05f);
     float x=f.X(line,along),z=f.Z(line,along),y=b.floor(x,z);
     if(b.blocked(x,z,.28f)){blocked++;System.out.println(f.x+" "+side+" "+line+" "+i+" "+x+" "+z);}
     peak=Math.max(peak,Math.abs(y-prev));
     prev=y;
    }
   }
  }
  System.out.println("Shop thresholds "+seen.size()*2+" blocked samples "+blocked+" peak rise per 5cm "+peak);
  assert seen.size()==13&&blocked==0&&peak<.04f;
 }
}
