package game.dhara;
public class Warm {
 public static void main(String[] args){
  Residency r=new Residency();
  for(int t=0;t<90;t++){
   r.move(210,95+(float)Math.sin(.45*t),95+(float)Math.cos(.45*t),4,4,1,1,false);
   assert r.ex==1&&r.ez==1;
  }
  r.move(211,102,94,4,4,1,1,false);assert r.ex==0&&r.ez==1;
  r.move(211,102,94,4,4,1,1,true);assert r.ex==0&&r.ez==0;
  r.move(210,70,70,15,0,1,0,false);assert r.ex==1&&r.ez==0;
  for(int i=0;i<400;i++)for(int a:new int[]{1,28,50,72,99})for(int b:new int[]{1,28,50,72,99}){
   r.move(i,i%20*100-1000+a,i/20*100-1000+b,55,-55,1,-1,false);
   assert r.col+2*r.ex>=0&&r.col+2*r.ex<20&&r.row+2*r.ez>=0&&r.row+2*r.ez<20;
  }
  for(int x=10;x<=90;x+=10)for(int z=10;z<=90;z+=10){
   r.count=0;
   for(int i=9;i<=11;i++)for(int j=9;j<=11;j++)r.request(i+20*j,x,z,.7f,.7f);
   assert r.count==9;
   for(int i=1;i<9;i++)assert r.costs[i]>=r.costs[i-1];
   for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)assert r.order[i]!=r.order[j];
  }
  System.out.println("10,000 bounded warm plans and corner, crossing, trim and approach passed");
 }
}
