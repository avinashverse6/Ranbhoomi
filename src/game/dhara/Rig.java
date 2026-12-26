package game.dhara;
import android.opengl.Matrix;
import com.google.android.filament.TransformManager;
import com.google.android.filament.gltfio.FilamentInstance;
import static java.lang.Math.*;

final class Rig {
 final FilamentInstance body;
 final TransformManager tm;
 final float[][] rest=new float[11][16];
 final float[] m=new float[16],world=new float[16];
 final int[] joints;
 float stride,swing,run,crouch,ranged,seat;
 Rig(FilamentInstance actor,TransformManager tm){
  this.tm=tm;body=actor;joints=actor.getJointsAt(0);
  for(int i=0;i<11;i++){
   joints[i]=tm.getInstance(joints[i]);tm.getTransform(joints[i],rest[i]);
  }
 }
 void bend(int i,float x,float y,float z){
  System.arraycopy(rest[i],0,m,0,16);
  Matrix.rotateM(m,0,y,0,1,0);Matrix.rotateM(m,0,x,1,0,0);Matrix.rotateM(m,0,z,0,0,1);
  tm.setTransform(joints[i],m);
 }
 void pose(float t,float dt,float speed,float jump,boolean seated,boolean low,boolean bow,float attack,int prop,int style){
  float f=1-(float)exp(-12*dt);
  seat+=((seated?1:0)-seat)*f;
  if(seated)speed=0;
  stride+=(min(speed/4,1)-stride)*f;run+=(max(0,min(1,(speed-4)/4))-run)*f;
  crouch+=((low?1:0)-crouch)*f;ranged+=((bow?1:0)-ranged)*f;
  swing+=dt*speed*(2.76f-run*.86f);
  float airborne=min(1,jump*3),phase=stride*(float)sin(swing)*(1-.75f*airborne);
  float hit=(float)sin(PI*min(1,attack/.36f)),breath=(float)sin(t*2.32);
  bend(10,-8*run-17*crouch-breath,phase*9+hit*17+breath*.94f,phase*2);
  bend(9,7*run+14*crouch+.8f*breath,-phase*7-hit*10+2*(float)sin(t*.69),-phase*2);
  for(int side=-1;side<=1;side+=2){
   int hip=side<0?1:2;
   float leg=phase*side*(27+run*13);
   bend(hip,-leg+82*seat+44*crouch+airborne*(side>0?48:18),0,-side*(6-19*seat));
   bend(hip+4,-max(0,(float)cos(swing)*side)*stride*(26+run*33)-seat*98-crouch*84-airborne*40,0,0);
   float hand=side>0?3+hit*56:1+16*hit;hand+=seat*47;
   bend(hip+2,(leg*(side>0?.37f:.69f)+hand)*(1-ranged)+ranged*(side>0?53:62),
     side>0?-10+hit*39:0,-side*(31-6*run));
   bend(hip+6,(side>0?10+15*stride+hit*14:18+30*stride)*(1-ranged)+ranged*(side>0?59-28*hit:15),0,0);
  }
  body.getAnimator().updateBoneMatrices();
  if(prop!=0){
   tm.getWorldTransform(joints[8],world);
   float sx=style==1?.885f:style==2?1.119f:1,sy=style==1?.953f:style==2?1.028f:1,sz=style==1?.899f:style==2?1.094f:1;
   Matrix.translateM(world,0,.49f*sx-.3525f,1.08f*sy-1.267f,-.233f*sz-.009f);
   Matrix.rotateM(world,0,31.8f,0,1,0);Matrix.rotateM(world,0,-71.8f,1,0,0);
   tm.setTransform(tm.getInstance(prop),world);
  }
 }
}
