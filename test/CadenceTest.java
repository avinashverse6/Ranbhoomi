package game.dhara;
public class CadenceTest {
 public static void main(String[] args){
  for(int hz:new int[]{60,90,120})for(int rate:new int[]{30,60,90,120}){
   if(rate>hz)continue;
   Cadence c=new Cadence();
   int count=0;
   for(int i=0;i<30*hz;i++)if(c.ready(1000000000L+Math.round(i*1e9/hz),rate))count++;
   assert Math.abs(count-30*rate)<=1:hz+" / "+rate+" got "+count;
   c.reset();
   long last=0;int delivered=0;
   for(int i=0;i<hz*30;i++){
    if(i%hz==10*(hz/30))continue;
    long t=1000000000L+Math.round(i*1e9/hz);
    if(!c.ready(t,30))continue;
    assert t-last>=33000000;
    last=t;delivered++;
   }
   assert delivered>=870;
   assert c.ready(last+1000000,60);
  }
  System.out.println("Cadence passed steady and interrupted vsync replays");
 }
}
