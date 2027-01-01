"""Use the runtime uniform cache with recording calls and a fixed seed."""
from pathlib import Path
import tempfile,subprocess
stage=Path('src/game/dhara/Stage.java').read_text()
body=stage[stage.index(' boolean reuseState;'):stage.index('  Program(boolean skin,boolean land)')]
code="""import java.util.*;
class StateTest {
 int copies=1;
 float[] placements=new float[24],model=new float[1];
 class State {int matrix,kind,coast;float r,g,b;}
 State current;
 void glUniformMatrix4fv(int id,int count,boolean transpose,float[] m,int offset){current.matrix=(int)m[0];}
 void glUniform1i(int id,int value){if(id==1)current.kind=value;else current.coast=value;}
 void glUniform3f(int id,float r,float g,float b){current.r=r;current.g=g;current.b=b;}
 """+body+"""
 }
 void check(){
  Random rng=new Random(81);
  Program[] programs={new Program(),new Program(),new Program()};
  State[] states={new State(),new State(),new State()};
  reuseState=true;
  for(int n=1;n<10001;n++){
   int id=rng.nextInt(3);Program p=programs[id];current=states[id];
   p.kind=1;p.coast=2;
   int style=rng.nextInt(3),kind=rng.nextInt(10),flag=rng.nextInt(12);
   float flash=rng.nextInt(5)*.05f;
   int serial=n%3==0?n:0;
   copies=serial==0?1:1+rng.nextInt(3);
   placements[0]=model[0]=serial;
   for(int j=0;j<4;j++){
    p.inputs(serial,kind,style,flash,flag,id==2);
    assert current.matrix==serial&&current.kind==kind;
    assert id!=2||current.coast==flag;
    assert current.r==(style==2?1.12f:1)+flash*.65f;
    assert current.g==(style==2?.91f:1)+flash*.24f;
    assert current.b==(style==1?1.16f:1);
   }
  }
  assert uniformSaved>uniformSent;
  System.out.println("40000 material state checks passed");
 }
 public static void main(String[] args){new StateTest().check();}
}
"""
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'StateTest.java'
 p.write_text(code)
 subprocess.run(['java','-ea',str(p)],check=True)
