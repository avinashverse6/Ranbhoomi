package game.dhara;

/** A visual-only pair of alternating ankle contacts for standing turns. */
final class Pivot {
 private static final float CYCLE=1.04f;
 float cycle,weight;
 // Keep the outgoing ankle pose for the first walking samples instead
 // of discarding an elevated foot on the first nonzero stride.
 void walkOut(float dt){
  weight*=(float)Math.exp(-Math.max(0,dt)*22);
  if(weight<.001f){weight=0;cycle=0;}
 }
 void tick(float radians,float dt,boolean standing){
  if(!standing){weight=0;cycle=0;return;}
  cycle+=radians/CYCLE;cycle-=(float)Math.floor(cycle);
  float target=Math.min(1,Math.abs(radians)/Math.max(.0001f,dt)*1.6f);
  weight+=(target-weight)*(1-(float)Math.exp(-dt*(target>weight?22:14)));
 }
 static float pulse(float time){
  if(time<=0||time>=.20f)return 0;
  float u=time*5;
  return .009f*(1-u)*(1-u)*(float)Math.sin(u*2*Math.PI);
 }
 static float turn(float phase){
  float t=Math.max(0,(phase-.5f)*2);
  return CYCLE*(phase-.25f-t*t*(3-2*t));
 }
 static float lift(float phase){
  float t=Math.max(0,(phase-.5f)*2);
  return .053f*16*t*t*(1-t)*(1-t);
 }
}
