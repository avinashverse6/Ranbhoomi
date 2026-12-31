package game.dhara;
import java.nio.file.*;
public class RoofTest {
 public static void main(String[] args)throws Exception{
  Roofs roofs=new Roofs(Files.readAllBytes(Paths.get("out/mobile/overhead")));
  int count=0;
  for(float[] f:roofs.tiles)for(int i=0;i<f.length;i+=9){
   float x=(f[i]+f[i+3]+f[i+6])/3,y=(f[i+1]+f[i+4]+f[i+7])/3,z=(f[i+2]+f[i+5]+f[i+8])/3;
   for(int sign:new int[]{1,-1}){
    float t=roofs.limit(x,y-sign,z,0,2*sign,0,1);
    assert t>0&&t<.502f:"roof miss "+t+" "+x+" "+z;
   }
   count++;
  }
  float[] sample={0,3,0,3,3,0,0,3,3};
  assert Roofs.cast(sample,1,2,1,0,1,0,.6f)==.6f;
  assert Roofs.cast(sample,2,2,2,0,2,0,1)==1;
  assert Roofs.cast(sample,0,2,0,1,2,1,1)==.5f;
  assert count>1000;
  System.out.println("Camera roof checks both directions "+count);
 }
}
