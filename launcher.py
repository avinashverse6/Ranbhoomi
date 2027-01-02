"""Original Ranbhoomi dawn citadel. Rasterize both icon layers at build time."""
from PIL import Image, ImageDraw
from pathlib import Path
import math
out=Path('out/launcher')
def write(folder,name,data):
    path=out/folder/name
    path.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(data,str):path.write_text(data)
    else:data.save(path)
n=1080
fg=Image.new('RGBA',(n,n))
p=ImageDraw.Draw(fg)
ink='#10232D'
gold='#FFC65D'
# Sun disc behind the battlements. Critical features inside the adaptive mask.
for i in range(13):
    a=math.pi*i/12
    def ray(r,t):return (540+r*math.cos(a+t),478-r*math.sin(a+t))
    p.polygon([ray(172,-.064),ray(224 if i%2==0 else 202,0),ray(172,.064)],fill=gold)
p.ellipse((390,328,690,628),fill='#EF813A')
p.ellipse((407,345,673,611),fill=gold)
p.polygon([(284,438),(383,438),(383,499),(443,499),(443,438),(637,438),(637,499),(697,499),(697,438),(796,438),(775,668),(540,837),(305,668)],fill=ink)
p.polygon([(303,459),(363,459),(363,519),(464,519),(464,459),(616,459),(616,519),(717,519),(717,459),(777,459),(755,653),(540,808),(325,653)],fill='#D96A32')
p.polygon([(303,459),(363,459),(363,519),(464,519),(464,459),(616,459),(616,519),(717,519),(717,459),(777,459),(769,548),(311,548)],fill='#FFDC8A')
p.polygon([(325,552),(540,552),(540,808),(325,653)],fill='#F89E43')
p.polygon([(354,586),(396,586),(396,662),(354,632)],fill=ink)
p.polygon([(726,586),(684,586),(684,662),(726,632)],fill=ink)
p.polygon([(442,769),(442,683),(453,641),(483,607),(540,570),(597,607),(627,641),(638,683),(638,769),(540,839)],fill=ink)
p.polygon([(486,730),(490,667),(540,616),(590,667),(594,730),(540,692)],fill=gold)
bg=Image.new('RGBA',fg.size,ink)
legacy=Image.alpha_composite(bg,fg).crop((151,151,929,929))
for dpi,px in zip(('mdpi','hdpi','xhdpi','xxhdpi','xxxhdpi'),(48,72,96,144,192)):
    write('mipmap-'+dpi,'ranbhoomi.png',legacy.resize((px,px),Image.Resampling.LANCZOS))
    write('drawable-'+dpi,'crest.png',fg.resize((px*9//4,)*2,Image.Resampling.LANCZOS))
write('values','colors.xml','<resources><color name="night">#10232D</color></resources>')
write('mipmap-anydpi-v26','ranbhoomi.xml','<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/night"/><foreground android:drawable="@drawable/crest"/></adaptive-icon>')
