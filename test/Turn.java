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
   p.tick(2,1f/rate,false);assert p.weight==0;
  }
  System.out.println("Standing turn cycles: both directions x six cadences, stance and rest passed");
 }
}
