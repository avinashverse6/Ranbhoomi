package game.dhara;
import java.nio.file.*;
import java.net.*;
import java.util.*;
public class RoomTest {
 static class Loop extends Room{
  Loop(boolean serve,int code){super(serve,"loop",code);}
  InetAddress endpoint(){return InetAddress.getLoopbackAddress();}
  boolean allowed(InetAddress source){return source.isLoopbackAddress();}
 }
 interface Check{boolean ok();}
 static void waitFor(Check c)throws Exception{
  for(int i=0;i<150;i++){if(c.ok())return;Thread.sleep(40);}
  throw new AssertionError("Timed out");
 }
 public static void main(String[] args)throws Exception{
  for(String bad:new String[]{"example.com","8.8.8.8","192.168.1.255","127.0.0.1","172.32.1.4","192.168.0.256"}){
   try{Room.address(bad);throw new AssertionError();}catch(java.io.IOException expected){}
  }
  Room h=new Loop(true,0);ArrayList<Room> guests=new ArrayList<>();
  try{
   h.launch();waitFor(()->h.joined);assert !h.begin();
   try(Socket old=new Socket(InetAddress.getLoopbackAddress(),Room.PORT)){
    old.setSoTimeout(2000);
    java.io.DataOutputStream out=new java.io.DataOutputStream(old.getOutputStream());
    out.writeInt(Room.MAGIC-1);out.writeInt(h.pin);out.flush();
    assert new java.io.DataInputStream(old.getInputStream()).readInt()==0;
    assert h.mask==1;
   }
   for(int i=0;i<5;i++){
    Room g=new Loop(false,i==0?0:h.pin);guests.add(g);g.launch();
    if(i==0||i==4)waitFor(()->g.status.contains("rejected"));else waitFor(()->g.joined);
   }
   assert h.mask==15&&h.begin();
   Basin b=new Basin(Files.readAllBytes(Paths.get("assets/basin")));
   Match world=new Match(b,h.seed,0,79);h.publish(world);
   Room peer=guests.get(1);waitFor(()->peer.started);
   Match copy=new Match(b,peer.seed,0,79);assert peer.apply(copy);
   assert peer.seed==h.seed&&copy.hero.x==world.units[peer.slot].x;
   peer.incoming.set(h.latest);assert !peer.apply(copy);
   peer.input=new Room.Input(.5f,0,1);waitFor(()->h.motion.get(peer.slot)!=null&&h.motion.get(peer.slot).x==.5f);
   int slot=peer.slot;
   for(Socket s:peer.open)s.close();
   waitFor(()->!peer.joined);waitFor(()->peer.joined&&h.mask==15);
   assert peer.slot==slot;
   Room sim=new Loop(false,h.pin);sim.slot=1;
   Match playback=new Match(b,h.seed,0,79);
   long now=1000000000L;
   byte[] initial=h.latest.clone();
   java.nio.ByteBuffer buf=java.nio.ByteBuffer.wrap(initial);
   float x=world.hero.x,z=world.hero.z;
   while(b.blocked(x+.1f,z,.28f))x+=.5f;
   buf.putFloat(32,x).putFloat(36,z).putFloat(40,3.13f);
   sim.incoming.set(initial);sim.display(playback,0,now);
   assert playback.hero.x==x;
   buf.putInt(4,2).putFloat(32,x+.2f).putFloat(40,-3.13f);
   sim.incoming.set(initial);sim.display(playback,.05f,now+50000000L);
   sim.display(playback,.025f,now+75000000L);
   assert Math.abs(playback.hero.x-x-.1f)<.001f&&Math.abs(playback.hero.yaw)>3;
   sim.display(playback,.2f,now+275000000L);assert playback.hero.x==x+.2f;
   buf.putInt(4,3).putFloat(32,x+.45f);
   sim.incoming.set(initial);sim.display(playback,.01f,now+500000000L);
   assert playback.hero.x==x+.45f&&sim.remaining==0;
   assert !Room.valid(new byte[12]);buf.putFloat(32,Float.NaN);assert !Room.valid(initial);
   System.out.println("Version rejection, interpolation, wrap, pause and invalid frame OK");
   System.out.println("Four clients, code, capacity, input, stale snapshot and reconnect OK");
  }finally{for(Room g:guests)g.close();h.close();}
 }
}
