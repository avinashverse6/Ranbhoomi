package game.dhara;
public class Turn {
 public static void main(String[] args){
  for(int rate:new int[]{5,10,15,30,60,120})for(int sign:new int[]{-1,1}){
   Pivot p=new Pivot();
   for(int i=0;i<rate*3;i++){
    float prev=p.cycle,step=sign*1.2f/rate;
    p.tick(step,1f/rate,true);
    for(float phase:new float[]{p.cycle,(p.cycle+.5f)%1}){
     assert Pivot.lift(phase)<=.05301f&&Math.abs(Pivot.turn(phase))<.31f;
    }
    if(prev<.5f&&p.cycle<.5f&&p.weight>.9999f)
     assert Math.abs(Pivot.turn(p.cycle)-Pivot.turn(prev)-step)<.00001f;
   }
   for(int i=0;i<rate;i++)p.tick(0,1f/rate,true);
   assert p.weight<.0001f;
   p.tick(.18f,.12f,true);
   float held=p.cycle,w=p.weight;
   for(int i=0;i<rate;i++){
    p.walkOut(1f/rate);
    assert p.weight<=w;
    if(i==0)assert p.weight>0&&p.cycle==held;
    if(p.weight>0)assert Math.abs(p.weight-w*Math.exp(-22.0/rate))<1e-6;
    w=p.weight;
   }
   assert p.weight==0&&p.cycle==0;
   p.tick(2,1f/rate,false);assert p.weight==0;
  }
  for(int k=-10;k<=240;k++)assert Math.abs(Pivot.pulse(k*.001f))<=.009f;
  assert Pivot.pulse(0)==0&&Pivot.pulse(.2f)==0&&Pivot.pulse(.04f)>0&&Pivot.pulse(.14f)<0;
  System.out.println("Standing turn cycles: both directions x six cadences, stance and rest passed");
 }
}
