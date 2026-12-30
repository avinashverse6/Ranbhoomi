package game.dhara;
import java.io.*;
import java.net.*;
import java.nio.*;
import java.security.SecureRandom;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

class Room implements AutoCloseable {
 static final int PORT=38271,MAGIC=0x44520101, SIZE=12+80*20;
 static final SecureRandom random=new SecureRandom();
 static InetAddress address(String text)throws IOException{
  String[] a=text.split("[.]",-1);byte[] b=new byte[4];
  if(a.length!=4)throw new IOException();
  for(int i=0;i<4;i++){
   if(!a[i].matches("[0-9]{1,3}")||Integer.parseInt(a[i])>255)throw new IOException();
   b[i]=(byte)Integer.parseInt(a[i]);
  }
  InetAddress ip=InetAddress.getByAddress(b);
  if(!ip.isSiteLocalAddress()||b[3]==-1)throw new IOException();
  return ip;
 }
 static String local()throws IOException{
  String candidate=null;
  for(NetworkInterface ni:Collections.list(NetworkInterface.getNetworkInterfaces())){
   if(!ni.isUp()||ni.isLoopback()||!ni.getName().matches("(wlan|ap|eth|swlan|softap).*"))continue;
   for(InetAddress ip:Collections.list(ni.getInetAddresses()))if(ip instanceof Inet4Address&&ip.isSiteLocalAddress()){
    if(ni.getName().startsWith("wlan"))return ip.getHostAddress();
    candidate=ip.getHostAddress();
   }
  }
  if(candidate==null)throw new IOException();
  return candidate;
 }
 static final class Input {
  final float x,z,yaw; final long at=System.nanoTime();
  Input(float a,float b,float c){x=a;z=b;yaw=c;}
 }
 final boolean host;
 final int pin;
 final long ticket=random.nextLong();
 final long[] tickets=new long[4];
 final AtomicReferenceArray<Input> motion=new AtomicReferenceArray<>(4);
 final AtomicReference<byte[]> incoming=new AtomicReference<>();
 final Set<Socket> open=ConcurrentHashMap.newKeySet();
 final Semaphore limit=new Semaphore(5);
 volatile String ip,status="Opening";
 volatile int seed,slot,mask=1,rtt,sequence;
 volatile boolean closing,started,joined;
 volatile ServerSocket listener;
 volatile byte[] latest=new byte[SIZE];
 volatile Input input=new Input(0,0,0);
 long next;
 Room(boolean server,String target,int code){
  host=server;ip=target;pin=server?100000+random.nextInt(900000):code;
  if(host)seed=random.nextInt();
 }
 void launch(){new Thread(host?this::listen:this::join,"local-room").start();}
 synchronized boolean begin(){if(!host||Integer.bitCount(mask)<2)return false;started=true;return true;}
 synchronized int reserve(long token){
  if(token==0)return 0;
  for(int i=1;i<4;i++)if(tickets[i]==token)return (mask&(1<<i))==0?claim(i,token):0;
  if(!started)for(int i=1;i<4;i++)if((mask&(1<<i))==0)return claim(i,token);
  return 0;
 }
 int claim(int i,long t){tickets[i]=t;mask|=1<<i;return i;}
 synchronized void release(int i){motion.set(i,null);mask&=~(1<<i);}
 InetAddress endpoint()throws IOException{return address(ip);}
 boolean allowed(InetAddress source){return source.isSiteLocalAddress();}
 void listen(){
  try(ServerSocket ss=new ServerSocket()){
   listener=ss;if(closing)return;
   if(ip==null)ip=local();
   ss.setReuseAddress(true);ss.bind(new InetSocketAddress(endpoint(),PORT),4);
   joined=true;status="Waiting";
   while(!closing){
    Socket s=ss.accept();
    if(!allowed(s.getInetAddress())||!limit.tryAcquire()){s.close();continue;}
    open.add(s);new Thread(()->serve(s),"room-peer").start();
   }
  }catch(Exception e){status="No local interface or port busy";}
 }
 void serve(Socket s){
  int id=0;
  try(Socket peer=s){
   peer.setTcpNoDelay(true);peer.setSoTimeout(3000);
   DataInputStream in=new DataInputStream(peer.getInputStream());
   DataOutputStream out=new DataOutputStream(new BufferedOutputStream(peer.getOutputStream()));
   if(in.readInt()!=MAGIC||in.readInt()!=pin){Thread.sleep(400);out.writeInt(0);out.flush();return;}
   id=reserve(in.readLong());out.writeInt(id);out.writeInt(seed);out.flush();if(id==0)return;
   while(!closing){
    float x=in.readFloat(),z=in.readFloat(),yaw=in.readFloat();
    if(!(Math.abs(x)<=1&&Math.abs(z)<=1&&Math.abs(yaw)<10000))break;
    motion.set(id,new Input(x,z,yaw));
    byte[] frame=latest;
    out.writeInt(mask);out.writeBoolean(started&&frame[0]==1);out.write(frame);out.flush();
    Thread.sleep(12);
   }
  }catch(Exception ignored){}finally{
   if(id!=0)release(id);open.remove(s);limit.release();
  }
 }
 void join(){
  int retries=0;
  while(!closing&&retries<12){
   Socket s=new Socket();open.add(s);
   try(Socket peer=s){
    peer.setTcpNoDelay(true);peer.setSoTimeout(3500);
    peer.connect(new InetSocketAddress(endpoint(),PORT),1800);
    DataInputStream in=new DataInputStream(new BufferedInputStream(peer.getInputStream()));
    DataOutputStream out=new DataOutputStream(new BufferedOutputStream(peer.getOutputStream()));
    out.writeInt(MAGIC);out.writeInt(pin);out.writeLong(ticket);out.flush();
    int id=in.readInt();
    if(id<1||id>3){if(slot==0){status="Code rejected or room full";return;}throw new IOException();}
    int world=in.readInt();if(started&&(world!=seed||id!=slot)){status="Room changed";return;}
    seed=world;slot=id;
    while(!closing){
     long sent=System.nanoTime();Input f=input;
     out.writeFloat(f.x);out.writeFloat(f.z);out.writeFloat(f.yaw);out.flush();
     int m=in.readInt();boolean live=in.readBoolean();byte[] frame=new byte[SIZE];in.readFully(frame);
     if(m<1||m>15||live&&!valid(frame))throw new IOException();
     mask=m;rtt=(int)((System.nanoTime()-sent)/1000000);
     if(live){incoming.set(frame);started=true;}
     retries=0;joined=true;status="Connected";Thread.sleep(50);
    }
   }catch(Exception e){joined=false;status="Reconnecting";retries++;}
   finally{open.remove(s);}
   try{Thread.sleep(600);}catch(InterruptedException e){return;}
  }
  status="Disconnected";
 }
 static boolean valid(byte[] data){
  if(data==null||data.length!=SIZE||(data[1]&255)>80)return false;
  ByteBuffer b=ByteBuffer.wrap(data);
  if(b.get()!=1)return false;
  b.position(8);float time=b.getFloat();if(!(time>=0&&time<=360))return false;
  for(int i=0;i<80;i++){
   if(!(Math.abs(b.getFloat())<=1100&&Math.abs(b.getFloat())<=1100&&Math.abs(b.getFloat())<10000))return false;
   if((b.get()&255)>100||(b.get()&255)>3)return false;
   if(Math.abs((int)b.getShort())>550||Math.abs((int)b.getShort())>4000||Math.abs((int)b.getShort())>300)return false;
  }
  return true;
 }
 void publish(Match g){
  long now=System.nanoTime();if(now<next)return;next=now+50000000;
  ByteBuffer b=ByteBuffer.allocate(SIZE);
  b.put((byte)1).put((byte)g.alive).putShort((short)0).putInt(++sequence).putFloat(g.time);
  for(Match.Unit u:g.units)b.putFloat(u.x).putFloat(u.z).putFloat(u.yaw).put((byte)Math.ceil(u.hp)).put((byte)u.weapon)
   .putShort((short)(u.level*100)).putShort((short)(u.speed*100)).putShort((short)(u.attack*100));
  latest=b.array();
 }
 // Guest only. Immediate first sample and reconnection, then a bounded
 // presentation interval. No collision or simulation is run on predicted data.
 final float[] target=new float[80*4];
 float remaining;
 long lastArrival;
 void display(Match g,float dt,long now){
  if(remaining>0){
   float step=Math.min(remaining,Math.max(0,dt)),t=step/remaining;
   for(int i=0;i<80;i++){
    Match.Unit u=g.units[i];int j=i*4;
    u.x+=(target[j]-u.x)*t;u.z+=(target[j+1]-u.z)*t;
    u.level+=(target[j+2]-u.level)*t;u.yaw+=(target[j+3]-u.yaw)*t;
   }
   remaining-=step;
  }
  apply(g,now);
 }
 boolean apply(Match g){return apply(g,System.nanoTime());}
 boolean apply(Match g,long now){
  byte[] bytes=incoming.getAndSet(null);if(!valid(bytes))return false;
  ByteBuffer b=ByteBuffer.wrap(bytes);int seq=b.getInt(4);if(seq<=sequence)return false;
  long delta=now-lastArrival;
  remaining=sequence!=0&&delta>0&&delta<200000000L?Math.min(.085f,Math.max(.025f,delta*1e-9f)):0;
  lastArrival=now;
  sequence=seq;g.alive=bytes[1]&255;b.position(8);g.time=b.getFloat();
  g.radius=g.time<45?1600:g.time<245?1600-(g.time-45)*7.2f:Math.max(0,160-(g.time-245)*2);
  for(int i=0;i<80;i++){
   int index=i==slot?0:i==0?slot:i,j=index*4;
   Match.Unit u=g.units[index];
   float x=b.getFloat(),z=b.getFloat(),yaw=b.getFloat();u.hp=b.get()&255;u.weapon=b.get();
   float level=b.getShort()*.01f;u.speed=b.getShort()*.01f;u.attack=b.getShort()*.01f;
   if(remaining==0||u.hp<=0||u.dist(x,z)>1.25f||Math.abs(u.level-level)>.55f||
      g.b.blocked((u.x+x)*.5f,(u.z+z)*.5f,.28f)){
    u.x=x;u.z=z;u.level=level;u.yaw=yaw;
   }
   target[j]=x;target[j+1]=z;target[j+2]=level;
   target[j+3]=u.yaw+(float)Math.IEEEremainder(yaw-u.yaw,2*Math.PI);
  }
  return true;
 }
 public void close(){
  closing=true;
  try{if(listener!=null)listener.close();}catch(IOException ignored){}
  for(Socket s:open)try{s.close();}catch(IOException ignored){}
 }
}
