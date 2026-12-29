package game.dhara;

/** Pure CPU policy. Warm bands never change what is drawn. */
final class Residency {
 static final String[] ids=new String[400];
 static {for(int i=0;i<ids.length;i++)ids[i]=Integer.toString(i);}
 // Keep requests for the current and approaching surfaces ahead of
 // diagonally opposite corners. Rendering still uses its stable tile order.
 final int[] order=new int[9];final float[] costs=new float[9];int count;
 void request(int id,float x,float z,float dx,float dz){
  float east=id%20*100-950-x,north=id/20*100-950-z;
  float u=Math.max(0,Math.abs(east)-50),v=Math.max(0,Math.abs(north)-50);
  float cost=u*u+v*v+Math.max(0,-east*dx-north*dz)*8;
  int pos=count++;
  while(pos>0&&cost<costs[pos-1]){
   order[pos]=order[pos-1];costs[pos]=costs[pos-1];pos--;
  }
  costs[pos]=cost;order[pos]=id;
 }
 int col=-1,row=-1,ex,ez;
 static int band(float p,float speed,float gaze,int old){
  if(old!=0&&(p-50)*old>13)return old;
  float lead=Math.max(-24,Math.min(24,speed*1.25f))+4*gaze;
  if(speed<.5f&&p<35&&p+lead<20)return -1;
  if(speed>-.5f&&p>65&&p+lead>80)return 1;
  return 0;
 }
 void move(int tile,float x,float z,float vx,float vz,float dx,float dz,boolean trim){
  int i=tile%20,j=tile/20;
  ex=trim?0:band(x+1000-i*100,vx,dx,i==col?ex:0);
  ez=trim?0:band(z+1000-j*100,vz,dz,j==row?ez:0);
  if(i+2*ex<0||i+2*ex>=20)ex=0;
  if(j+2*ez<0||j+2*ez>=20)ez=0;
  col=i;row=j;
 }
}
