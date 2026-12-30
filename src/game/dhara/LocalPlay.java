package game.dhara;
import android.widget.*;
import android.app.AlertDialog;
import android.util.Log;

final class LocalPlay {
 final Main app;final Room room;
 String previous="";boolean live,logged,wasJoined,moved;int mask;
 LocalPlay(Main a,Room r){app=a;room=r;a.local=this;r.launch();a.hud.invalidate();}
 static void prompt(Main a){
  EditText field=new EditText(a);
  field.setHint("192.168.1.7:123456");field.setSingleLine();
  field.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
  AlertDialog dialog=new AlertDialog.Builder(a).setTitle("Join a trusted local room").setMessage("Host IPv4 address and six-digit code").setView(field)
   .setNegativeButton("Cancel",null).setPositiveButton("Join",(d,w)->{
    try{
     String[] parts=field.getText().toString().trim().split(":",-1);
     if(parts.length!=2||!parts[1].matches("[0-9]{6}"))throw new Exception();
     Room.address(parts[0]);new LocalPlay(a,new Room(false,parts[0],Integer.parseInt(parts[1])));
    }catch(Exception e){Toast.makeText(a,"Enter a private IPv4 address and room code",0).show();}
   }).show();
  field.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE);
  field.setOnEditorActionListener((v,action,event)->{
   if(action==android.view.inputmethod.EditorInfo.IME_ACTION_DONE||event!=null&&event.getKeyCode()==66){
    dialog.getButton(AlertDialog.BUTTON_POSITIVE).performClick();return true;
   }
   return false;
  });
  field.requestFocus();
 }
 void leave(){
  app.local=null;app.hud.setContentDescription(null);room.close();app.hud.camp();Log.i("Dhara","LOCAL_LEFT");
 }
 void frame(float dt){
  if(!room.status.equals(previous)){previous=room.status;Log.i("Dhara","LOCAL_LINK "+previous);}
  if(room.joined!=wasJoined||mask!=room.mask){
   if(room.host&&room.joined)app.hud.setContentDescription("Local room "+room.ip+":"+room.pin);
   mask=room.mask;wasJoined=room.joined;
   Log.i("Dhara","LOCAL_STATE joined="+wasJoined+" peers="+Integer.bitCount(mask));
  }
  if(!live&&room.started){
   live=true;Match g=app.game=new Match(app.basin,room.seed,0,79);
   for(int i=0;i<4;i++)if((room.mask&(1<<i))!=0||room.host&&room.tickets[i]!=0){
    Match.Unit u=g.units[i];u.human=true;u.x=g.hero.x+(i==0?0:i==1?1.8f:i==2?-1.8f:0);u.z=g.hero.z-(i==0?0:i==3?4:2);
    if(g.b.blocked(u.x,u.z,.45f)){Match.Item p=g.clear(u.x,u.z,0,0);u.x=p.x;u.z=p.z;}
   }
   if(!room.host)room.apply(g);
   app.hud.enter(Hud.LOAD);
  }
  if(!live||app.hud.page!=Hud.PLAY){app.hud.invalidate();return;}
  Match g=app.game;
  if(room.host){
   for(int i=1;i<4;i++)if(g.units[i].human){
    Match.Unit u=g.units[i];Room.Input f=room.motion.get(i);
    if(f==null||System.nanoTime()-f.at>350000000L){u.intentX=u.intentZ=0;continue;}
    u.intentX=f.x;u.intentZ=f.z;u.yaw=f.yaw;
    if(!moved&&u.speed>.2f){moved=true;Log.i("Dhara","REMOTE_MOVED");}
   }
   g.accum+=dt;
   while(g.accum>=1f/60&&g.time<90){g.tick(1f/60);g.accum-=1f/60;}
   room.publish(g);
  }else{
   room.input=new Room.Input(g.moveX,g.moveZ,g.yaw);room.display(g,dt,System.nanoTime());
   if(!moved&&g.hero.speed>.2f){moved=true;Log.i("Dhara","MOVE_CONFIRMED rttMs="+room.rtt);}
  }
  if(!logged&&room.sequence>1){logged=true;Log.i("Dhara","LOCAL_PLAY units="+g.units.length);}
  if(g.time>=90){leave();Toast.makeText(app,"Local run complete",0).show();}
 }
}
