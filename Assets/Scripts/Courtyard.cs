using UnityEngine;

public sealed class Courtyard : MonoBehaviour
{
    readonly Battle game=new Battle();
    readonly Fingers hands=new Fingers();
    readonly Transform[] actors=new Transform[6], drops=new Transform[10], ring=new Transform[48], shadows=new Transform[6];
    readonly Transform[][] limbs=new Transform[6][];
    Transform body=>actors[0];
    int attack=-1,cap=30;
    bool tapped;
    double Refresh=>Screen.currentResolution.refreshRateRatio.value;
    void Limit(int rate)
    {
        cap=Caps.Supports(rate,Refresh)?rate:30;
        Application.targetFrameRate=cap;
    }
    Camera eye;
    Material mat;
    Vector2 anchor,stick,previousMouse;
    float yaw,pitch=14;
    int quality=1;
    bool paused;
    readonly int[] heights={432,540,720};
    readonly string[] labels={"432p","540p","720p"};
    void Start()
    {
        Limit(PlayerPrefs.GetInt("cap",30));
        QualitySettings.vSyncCount=0;
        QualitySettings.antiAliasing=0;
        QualitySettings.shadows=ShadowQuality.Disable;
        Input.simulateMouseWithTouches=false;
        Input.multiTouchEnabled=true;
        eye=new GameObject("Chase").AddComponent<Camera>();
        eye.clearFlags=CameraClearFlags.SolidColor;
        eye.backgroundColor=new Color(.58f,.8f,.88f);
        eye.nearClipPlane=.08f; eye.farClipPlane=75;
        eye.allowHDR=false; eye.allowMSAA=false; eye.fieldOfView=60;
        mat=new Material(Resources.Load<Shader>("Sandstone"));
        var art=new Carving();
        var grain=new Texture2D(256,256,TextureFormat.RGBA32,true);
        var pixels=new Color32[65536];
        var rng=new System.Random(92);
        for(int k=0;k<pixels.Length;k++)
        {
            int x=k%256,y=k/256;
            pixels[k]=new Color32((byte)rng.Next(256),(byte)(255*Mathf.Clamp01(Mathf.PerlinNoise(x*.16f,y*.16f))),
                (byte)(255*Mathf.Clamp01(Mathf.PerlinNoise(x*.037f,y*.037f))),255);
        }
        grain.SetPixels32(pixels); grain.Apply(true,true);
        mat.SetTexture("_Grain",grain);
        var stone=new Material(mat); stone.SetFloat("_Kind",1);
        var earth=new Material(mat); earth.SetFloat("_Kind",2);
        art.Fort(transform,stone,earth);
        for(int i=0;i<6;i++)
        {
            limbs[i]=new Transform[8];
            actors[i]=art.Warrior(transform,mat,limbs[i],i);
            art.Form(0,0,0,.92f,.01f,.61f,0x67462f,16);
            shadows[i]=art.Finish(transform,mat,"Contact");
        }
        for(int i=0;i<drops.Length;i++)
        {
            art.Form(0,0,0,.34f,.31f,.34f,0x128478,10,.72f);
            art.Form(0,.31f,0,.24f,.085f,.24f,0xffce6a);
            art.Form(0,.51f,0,.073f,.33f,.07f,0xfaffcb,4);
            art.Form(0,.64f,0,.31f,.072f,.071f,0xfaffcb,4);
            drops[i]=art.Finish(transform,mat,"Remedy");
        }
        art.Form(0,-.3f,0,1,.52f,.045f,0x38dace,4);
        ring[0]=art.Finish(transform,mat,"Boundary");
        for(int i=1;i<ring.Length;i++) ring[i]=Instantiate(ring[0],transform);
        quality=Mathf.Clamp(PlayerPrefs.GetInt("height",1),0,2);
        ApplySize();
        Place();
    }
    void ApplySize()
    {
        if(!Application.isMobilePlatform) return;
        int h=Mathf.Min(heights[quality],Mathf.Min(Display.main.systemWidth,Display.main.systemHeight));
        if(h<240 || Screen.height<1) return;
        Screen.SetResolution(Mathf.RoundToInt(h*(float)Screen.width/Screen.height),h,true);
    }
    void Clear() { attack=-1; tapped=false; hands.Clear(); stick=Vector2.zero; }
    void OnApplicationPause(bool background) { if(background){ paused=true; Clear(); } }
    void OnApplicationFocus(bool focused) { if(!focused){ paused=true; Clear(); } }
    void Orbit(Vector2 delta)
    {
        yaw+=delta.x*175/Screen.width;
        pitch=Mathf.Clamp(pitch-delta.y*105/Screen.height,8,54);
    }
    void Select(int action)
    {
        Clear();
        if(action==0)
        {
            quality=(quality+1)%3;
            PlayerPrefs.SetInt("height",quality); PlayerPrefs.Save(); ApplySize();
        }
        else if(action==3)
        {
            int idx=System.Array.IndexOf(Caps.Rates,cap);
            do { idx=(idx+1)%4; } while(!Caps.Supports(Caps.Rates[idx],Refresh));
            Limit(Caps.Rates[idx]); PlayerPrefs.SetInt("cap",cap); PlayerPrefs.Save();
        }
        else if(action==2 && game.Over) Restart();
        else paused=!paused;
    }
    Rect Button(int action)
    {
        float scale=Screen.height/540f;
        float right=Screen.safeArea.xMax/scale-14;
        if(action==4) return new Rect(right-134,354,116,105);
        if(action==3) return new Rect(Screen.width/scale/2-105,343,210,54);
        if(action==2) return new Rect(Screen.width/scale/2-105,270,210,62);
        return new Rect(right-(action==0?198:98),15,action==0?92:98,52);
    }
    void DrawButton(int action,string title)
    {
        if(Application.isMobilePlatform) GUI.Box(Button(action),title);
        else if(GUI.Button(Button(action),title)) Select(action);
    }
    void Update()
    {
        if(Time.frameCount%30==0 && !Caps.Supports(cap,Refresh)) Limit(30);
        if(Input.GetKeyDown(KeyCode.Escape)){ paused=!paused; Clear(); }
        // Handle the first UI contact directly, independent of mouse emulation.
        for(int i=0;i<Input.touchCount;i++)
        {
            Touch down=Input.GetTouch(i);
            if(down.phase!=TouchPhase.Began) continue;
            Vector2 p=new Vector2(down.position.x,Screen.height-down.position.y)*(540f/Screen.height);
            if(paused && Button(3).Contains(p)){ Select(3); return; }
            if(Button(0).Contains(p)) { Select(0); return; }
            if(!game.Over && Button(1).Contains(p)) { Select(1); return; }
            if((game.Over || paused) && Button(2).Contains(p)) { Select(2); return; }
        }
        if(paused || game.Over) return;
        for(int i=0;i<Input.touchCount;i++)
        {
            Touch t=Input.GetTouch(i);
            int id=t.fingerId;
            if(t.phase==TouchPhase.Canceled || t.phase==TouchPhase.Ended)
            {
                if(attack==id) attack=-1;
                if(hands.Move==id) stick=Vector2.zero;
                hands.End(id);
                continue;
            }
            if(t.phase==TouchPhase.Began)
            {
                if(Button(4).Contains(new Vector2(t.position.x,Screen.height-t.position.y)*(540f/Screen.height)))
                { attack=id; tapped=true; continue; }
                if(t.position.y>Screen.height*.82f) continue;
                hands.Begin(id,t.position.x<Screen.width*.5f);
                if(hands.Move==id) anchor=t.position;
            }
            if(id==hands.Move) stick=Vector2.ClampMagnitude((t.position-anchor)/(Screen.height*.14f),1);
            if(id==hands.Look && t.phase==TouchPhase.Moved) Orbit(t.deltaPosition);
        }
        Vector2 mouse=Input.mousePosition;
        if(!Application.isMobilePlatform && Input.GetMouseButton(0) && !Input.GetMouseButtonDown(0))
            Orbit(mouse-previousMouse);
        previousMouse=mouse;
        float side=stick.x+(Input.GetKey(KeyCode.D)?1:0)-(Input.GetKey(KeyCode.A)?1:0);
        float forward=stick.y+(Input.GetKey(KeyCode.W)?1:0)-(Input.GetKey(KeyCode.S)?1:0);
        game.Tick(side,forward,yaw*Mathf.Deg2Rad,attack>=0 || tapped || Input.GetKey(KeyCode.Space),Time.deltaTime);
        tapped=false;
        Place();
        if(game.Over) Clear();
    }
    static Vector3 Land(float x,float z)=>new Vector3(x,Carving.Ground(x,z),z);
    void Place()
    {
        for(int i=0;i<6;i++)
        {
            var a=game.units[i];
            var actor=actors[i];
            bool live=a.hp>0;
            actor.gameObject.SetActive(live || i==0);
            shadows[i].gameObject.SetActive(live);
            if(!live && i!=0) continue;
            Vector3 pos=Land(a.x,a.z);
            shadows[i].position=pos+Vector3.up*.024f;
            Vector3 diff=actor.position-pos;
            diff.y=0;
            float stride=game.time==0?0:Mathf.Clamp01(diff.magnitude/Mathf.Max(.001f,Time.deltaTime*2.6f));
            float gait=Mathf.Sin(a.walk*3.4f)*32*stride;
            float swing=Mathf.Sin(Mathf.Clamp01(((i==0?.61f:.94f)-a.delay)/.4f)*Mathf.PI);
            actor.position=pos+Vector3.up*(.014f+Mathf.Abs(gait)*.001f);
            actor.rotation=Quaternion.RotateTowards(actor.rotation,Quaternion.Euler(a.hit*43,a.angle*Mathf.Rad2Deg-24*swing,0),game.time==0?360:820*Time.deltaTime);
            for(int j=0;j<4;j++)
            {
                float step=j%2==0?gait:-gait;
                limbs[i][j].localRotation=Quaternion.Euler(j<2?step:-step-16-(j==3?70*swing:0),0,j==2?-9:j==3?9:0);
                limbs[i][j+4].localRotation=Quaternion.Euler(j<2?Mathf.Max(0,step)*.85f:-47+(j==3?42*swing:0),0,0);
            }
        }
        for(int i=0;i<drops.Length;i++)
        {
            var bag=game.loot[i];
            drops[i].gameObject.SetActive(bag.live);
            if(bag.live) drops[i].SetPositionAndRotation(Land(bag.x,bag.z),Quaternion.Euler(0,yaw,0));
        }
        for(int i=0;i<ring.Length;i++)
        {
            float angle=360f*i/ring.Length;
            var q=Quaternion.Euler(0,angle,0);
            Vector3 p=q*Vector3.forward*game.radius;
            ring[i].SetPositionAndRotation(Land(p.x,p.z),q);
            ring[i].localScale=new Vector3(game.radius*.132f,1,1);
        }
        Vector3 target=body.position+Vector3.up*1.33f;
        Quaternion rot=Quaternion.Euler(pitch,yaw,0);
        Vector3 back=rot*Vector3.back;
        float distance=.45f;
        for(float d=.55f;d<=3.85f;d+=.12f)
        {
            Vector3 p=target+back*d;
            if(Battle.Blocked(p.x,p.z,.16f)) break;
            distance=d;
        }
        eye.transform.SetPositionAndRotation(target+back*distance,rot);
        body.gameObject.SetActive(distance>1.12f);
    }
    void Restart()
    {
        game.Reset(); paused=false; Clear(); yaw=0; pitch=14;
        body.rotation=Quaternion.identity; Place();
    }
    static void Panel(Rect rect,Color tint)
    {
        GUI.color=tint; GUI.DrawTexture(rect,Texture2D.whiteTexture); GUI.color=Color.white;
    }
    void OnGUI()
    {
        if(eye==null) return;
        float scale=Screen.height/540f, w=Screen.width/scale;
        GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
        Rect safe=Screen.safeArea;
        float x=safe.xMin/scale+14;
        GUI.skin.label.fontSize=20; GUI.skin.button.fontSize=19; GUI.skin.box.fontSize=19; GUI.skin.box.alignment=TextAnchor.MiddleCenter;
        GUI.skin.label.alignment=TextAnchor.MiddleCenter;
        var navy=new Color(.04f,.11f,.18f,.89f);
        Panel(new Rect(x,15,231,52),navy);
        var hero=game.Hero;
        GUI.Label(new Rect(x,12,231,43),game.alive+" alive    "+hero.kills+" defeated");
        Panel(new Rect(x+9,53,213,8),Color.black);
        Panel(new Rect(x+9,53,2.13f*hero.hp,8),hero.hp<32?Color.red:Color.green);
        bool danger=hero.Range(0,0)>game.radius;
        Panel(new Rect(w/2-100,15,200,45),danger?new Color(.7f,.12f,.05f):navy);
        GUI.Label(new Rect(w/2-100,15,200,45),danger?"Return to centre":"Zone   "+Mathf.CeilToInt(game.radius)+" m");
        DrawButton(0,labels[quality]);
        if(!game.Over) DrawButton(1,paused?"Resume":"Pause");
        if(paused || game.Over)
        {
            Panel(new Rect(w/2-200,175,400,240),navy);
            GUI.Label(new Rect(w/2-190,192,380,64),game.Won?"VICTORY":game.Over?"DEFEATED":"PAUSED");
            if(paused) DrawButton(3,cap+" FPS cap");
            DrawButton(2,game.Over?"Run again":"Continue");
            return;
        }
        Vector2 center=hands.Move<0 ? new Vector2(x+96,425) : new Vector2(anchor.x/scale,540-anchor.y/scale);
        Panel(new Rect(center.x-62,center.y-62,124,124),new Color(0,.12f,.19f,.29f));
        Panel(new Rect(center.x-20+stick.x*48,center.y-20-stick.y*48,40,40),new Color(1,.83f,.34f,.84f));
        Rect hit=Button(4);
        Panel(hit,attack>=0?new Color(.88f,.36f,.13f):navy);
        GUI.Label(hit,"STRIKE");
        Panel(new Rect(hit.x,hit.yMax-7,hit.width*(1-hero.delay/.61f),6),Color.yellow);
        for(int i=1;i<6;i++)
        {
            var enemy=game.units[i];
            if(enemy.hp<=0 || !Battle.Visible(hero,enemy)) continue;
            Vector3 pt=eye.WorldToScreenPoint(actors[i].position+Vector3.up*2);
            if(pt.z<=0) continue;
            Rect bar=new Rect(pt.x/scale-24,540-pt.y/scale,48,5);
            Panel(bar,Color.black); bar.width*=enemy.hp*.01f; Panel(bar,Color.red);
        }
        if(hero.hit>0) Panel(new Rect(0,0,w,540),new Color(1,0,0,hero.hit*.55f));
        if(danger || game.time<7)
        {
            Panel(new Rect(w/2-196,463,392,47),navy);
            float turn=Mathf.DeltaAngle(yaw,Mathf.Atan2(-hero.x,-hero.z)*Mathf.Rad2Deg);
            GUI.Label(new Rect(w/2-196,463,392,47),danger?(Mathf.Abs(turn)<25?"Run forward":turn>0?"Turn right":"Turn left"):"Hold Strike nearby   /   + heals");
        }
    }
}
