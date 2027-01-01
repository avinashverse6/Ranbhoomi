"""QA-only camera replay and exact mean of skinned vertices below 17 cm bind height."""
from pathlib import Path
import numpy as np,struct
d=Path('out/mobile/travel.mesh').read_bytes()
B,N,P=struct.unpack_from('<3I',d);i=12;parts=[]
for _ in range(N):
 i+=4+struct.unpack_from('<I',d,i)[0]
 i+=4+struct.unpack_from('<I',d,i)[0]*B*48
for _ in range(P):
 kind,flag,v,t,k=struct.unpack_from('<5I',d,i);i+=44+k
 if flag in (0,100):parts.append(np.frombuffer(d,'<f',v*20,i).reshape(v,20))
 i+=v*80+t*4
body=np.concatenate(parts)
terms=[]
for sign in [1,-1]:
 v=body[(body[:,1]<.17)&(body[:,0]*sign>0)]
 weights=np.zeros((B,4))
 for col in range(4):
  np.add.at(weights,v[:,12+col].astype(int),np.c_[v[:,:3],np.ones(len(v))]*v[:,16+col,None]/len(v))
 terms.append('+'.join(f'pose.get(row+{12*j+k})*{value:.10g}f' for (j,k),value in np.ndenumerate(weights) if abs(value)>1.e-9))
src=Path('src/game/dhara')
p=src/'Stage.java'
s=p.read_text().replace(' void animate(Mesh m,Rig.Draw d){','''
 float soleMean(boolean left,int row){return left?'''+terms[0]+':'+terms[1]+''';}
 void animate(Mesh m,Rig.Draw d){''')
s=s.replace('  pose.flip();','''  if(d.index==0&&m.name.equals("travel")&&app.profile&&app.getIntent().getBooleanExtra("footCheck",false)){
   String line="SOLE "+System.nanoTime()+" "+(d.clip.equals("Crouch")&&d.legs>=0?"LowWalk":d.clip)+" "+(d.legs>=0?d.legs:d.phase)+" "+mix+" "+d.x+" "+d.z;
   for(int foot=0;foot<2;foot++){
    float x=soleMean(foot==0,0),y=soleMean(foot==0,4),z=soleMean(foot==0,8);
    line+=" "+(model[12]+model[0]*x+model[4]*y+model[8]*z)+" "+(model[14]+model[2]*x+model[6]*y+model[10]*z);
   }
   Log.i("Dhara",line);
  }
  pose.flip();''')
assert 'SOLE ' in s
p.write_text(s)
p=src/'Match.java'
s=p.read_text().replace(' void tick(float dt){',''' boolean diagonalCheck,footCheck,lowCheck,oldLow,sideCheck,reverseCheck,forwardReplay;
 void tick(float dt){
  if(footCheck){
   float t=time-2;
   moveZ=t<0?0:t<2.8f?.37f:t<3.3f?0:t<7?1:0;
   if(lowCheck){hero.low=true;moveZ=t<0?0:t<7?.8f:0;}
   moveX=moveZ*.32f;
   if(diagonalCheck){
    aim=true;sprint=t>4;
    moveZ=t<0?0:t<4?.26f:t<7?.68f:0;
    moveX=(t<2||t>5.5f?1:-1)*moveZ;
   }
   if(sideCheck){aim=true;moveZ=0;moveX=t<0?0:t<2?.37f:t<6?-.37f:t<8?.37f:0;}
   if(reverseCheck){aim=true;moveX=0;moveZ=t<0?0:t<7?-.37f:0;}
   if(!diagonalCheck&&!sideCheck&&t>=7.6f&&t<7.6166f)hero.leap();
  }''')
s=s.replace('else if(aim&&!hero.low&&abs(cross)', 'else if(!forwardReplay&&aim&&!hero.low&&abs(cross)')
s=s.replace('lateral=aim&&','lateral=!forwardReplay&&aim&&')
s=s.replace('if(backpedal)phaseStep=-phaseStep;', 'if(backpedal&&!forwardReplay)phaseStep=-phaseStep;')
p.write_text(s)
p=src/'Hud.java'
s=p.read_text().replace('  if(app.profile&&app.getIntent().getBooleanExtra("merchant",false)){','''  match.reverseCheck=app.profile&&app.getIntent().getBooleanExtra("reverseCheck",false);
  match.sideCheck=app.profile&&app.getIntent().getBooleanExtra("sideCheck",false);
  match.diagonalCheck=app.profile&&app.getIntent().getBooleanExtra("diagonalCheck",false);
  match.forwardReplay=(match.diagonalCheck||match.sideCheck||match.reverseCheck)&&app.getIntent().getBooleanExtra("forwardReplay",false);
  match.lowCheck=app.profile&&app.getIntent().getBooleanExtra("lowCheck",false);
  match.oldLow=match.lowCheck&&app.getIntent().getBooleanExtra("oldLow",false);
  match.footCheck=app.profile&&app.getIntent().getBooleanExtra("footCheck",false);
  if(app.profile&&app.getIntent().getBooleanExtra("merchant",false)){''')
assert 'match.footCheck' in s
p.write_text(s)

p=src/'Rig.java'
if 'clip="LowWalk"' in p.read_text():
 s=p.read_text().replace('clip="LowWalk";phase=stride[i];p.legs=-1;', 'if(g.oldLow){clip="Crouch";phase=.5f;}else{clip="LowWalk";phase=stride[i];p.legs=-1;}')
 p.write_text(s)
