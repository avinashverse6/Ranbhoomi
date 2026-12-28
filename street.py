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
