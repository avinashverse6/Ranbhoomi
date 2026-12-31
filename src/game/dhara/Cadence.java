package game.dhara;

/** Keep the fractional vsync remainder but never replay a missed render slot. */
final class Cadence {
 private int cap;
 private long due;
 void reset(){due=0;}
 boolean ready(long now,int rate){
  long interval=1000000000L/rate;
  if(rate!=cap||due==0){cap=rate;due=now;}
  if(now+500000<due)return false;
  // Preserve 60-on-90 alternation. A half-slot miss at 30-on-60 otherwise
  // produces a 50 ms then 16.7 ms pair. Never modify the simulation clock.
  if(rate==30&&now-due>500000||rate==60&&now-due>=interval/2-500000)due=now;
  due+=interval;
  return true;
 }
}
