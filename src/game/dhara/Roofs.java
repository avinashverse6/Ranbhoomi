package game.dhara;
import java.nio.*;
import static java.lang.Math.*;

/** Camera only. Indexed from final opaque roofs, including open-sided shelters. */
final class Roofs {
 final float[][] tiles=new float[400][];
 Roofs(byte[] bytes){
  ByteBuffer input=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN);
  for(int t=0;t<tiles.length;t++){
   int count=input.getInt();
   float[] faces=tiles[t]=new float[count*9];
   input.asFloatBuffer().get(faces);
   input.position(input.position()+count*36);
  }
  if(input.hasRemaining())throw new IllegalArgumentException("roof index");
 }
 float limit(float x,float y,float z,float dx,float dy,float dz,float end){
  int ix=min(19,max(0,(int)((x+1000)/100)));
  int iz=min(19,max(0,(int)((z+1000)/100)));
  return cast(tiles[ix+20*iz],x,y,z,dx,dy,dz,end);
 }
 // Segment vs two-sided triangle, keeping the closest contact in boom fractions.
 static float cast(float[] f,float x,float y,float z,float dx,float dy,float dz,float end){
  for(int i=0;i<f.length;i+=9){
   float ax=f[i],ay=f[i+1],az=f[i+2];
   if(abs(x-ax)>10+max(abs(f[i+3]-ax),abs(f[i+6]-ax))||
      abs(z-az)>10+max(abs(f[i+5]-az),abs(f[i+8]-az)))continue;
   float u=f[i+3]-ax,v=f[i+4]-ay,w=f[i+5]-az;
   float l=f[i+6]-ax,m=f[i+7]-ay,n=f[i+8]-az;
   float a=dy*n-dz*m,b=dz*l-dx*n,c=dx*m-dy*l,det=u*a+v*b+w*c;
   if(abs(det)<.00001f)continue;
   float rx=x-ax,ry=y-ay,rz=z-az;
   float s=(rx*a+ry*b+rz*c)/det;
   if(s<0||s>1)continue;
   float p=ry*w-rz*v,q=rz*u-rx*w,r=rx*v-ry*u;
   float t=(dx*p+dy*q+dz*r)/det;
   if(t<0||s+t>1)continue;
   float depth=(l*p+m*q+n*r)/det;
   if(depth>0&&depth<end)end=depth;
  }
  return end;
 }
}
