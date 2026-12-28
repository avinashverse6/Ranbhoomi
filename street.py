"""Identical opt-in test spawn for the control and trial renderers."""
from pathlib import Path
p=Path('src/game/dhara/Hud.java')
s=p.read_text()
key='    android.util.Log.i("Dhara","MERCHANT_ROOM");'
assert s.count(key)==1
p.write_text(s.replace(key,'''    if(app.getIntent().getBooleanExtra("street",false)){
     match.hero.x=f.X(2,-11);match.hero.z=f.Z(2,-11);
     match.yaw=(float)Math.atan2(-f.s-.18f*f.c,f.c-.18f*f.s);
    }
'''+key))
# Apply identical fixed cameras to both builds at surveyed gallery centres.
s=p.read_text()
assert s.count(key)==1
s=s.replace('for(Basin.Feature f:match.b.galleries)if(Math.abs(f.x+384.84f)<.2f&&Math.abs(f.z+216.79f)<.2f){','''int ward=app.getIntent().getIntExtra("ward",0);
   float[] east={-384.84f,441.29f,317.25f,-443.88f,-443.88f};
   float[] north={-216.79f,216.90f,-484.72f,-630.95f,-630.95f};
   if(ward<0||ward>=east.length)ward=0;
   for(Basin.Feature f:match.b.galleries)if(Math.abs(f.x-east[ward])<.2f&&Math.abs(f.z-north[ward])<.2f){''')
assert 'int ward=' in s
p.write_text(s.replace(key,'''    if(ward>0&&ward<4){
     match.hero.x=f.X(5,18);match.hero.z=f.Z(5,18);
     match.yaw=(float)Math.atan2(f.s-.24f*f.c,-f.c-.24f*f.s);
     match.pitch=-.14f;
    }
    if(ward==4){
     match.hero.x=f.X(-2.2f,-2.65f);match.hero.z=f.Z(-2.2f,-2.65f);
     match.yaw=(float)Math.atan2(-f.s,f.c);
    }
'''+key))
