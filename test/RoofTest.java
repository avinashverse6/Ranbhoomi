package game.dhara;
import java.nio.file.*;
public class RoofTest {
 public static void main(String[] args)throws Exception{
  Roofs roofs=new Roofs(Files.readAllBytes(Paths.get("out/mobile/overhead")));
  int count=0;
  for(float[] f:roofs.tiles)for(int i=0;i<f.length;i+=9){
   float x=(f[i]+f[i+3]+f[i+6])/3,y=(f[i+1]+f[i+4]+f[i+7])/3,z=(f[i+2]+f[i+5]+f[i+8])/3;
   float a=f[i+3]-f[i],b=f[i+4]-f[i+1],c=f[i+5]-f[i+2];
   float d=f[i+6]-f[i],e=f[i+7]-f[i+1],h=f[i+8]-f[i+2];
   float nx=b*h-c*e,ny=c*d-a*h,nz=a*e-b*d;
   float scale=(float)Math.sqrt(nx*nx+ny*ny+nz*nz);
   nx/=scale;ny/=scale;nz/=scale;
   for(int sign:new int[]{1,-1}){
    float t=roofs.limit(x-sign*nx,y-sign*ny,z-sign*nz,2*sign*nx,2*sign*ny,2*sign*nz,1);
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
