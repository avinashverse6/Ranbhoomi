using UnityEngine;

public sealed class Courtyard : MonoBehaviour
{
    readonly Relay game=new Relay();
    readonly Fingers hands=new Fingers();
    readonly Transform[] limbs=new Transform[4];
    Transform body, beacon;
    Camera eye;
    Material mat;
    Vector2 anchor,stick,previousMouse;
    float yaw,pitch=22;
    int quality=1;
    bool paused;
    string status="";
    int lastSecond=-1,lastNext=-1;
    readonly int[] heights={432,540,720};
    readonly string[] labels={"432p","540p","720p"};
    void Start()
    {
        Application.targetFrameRate=30;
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
        art.Fort(transform,mat);
        body=art.Warrior(transform,mat,limbs);
        art.Form(0,0,0,1.8f,.08f,1.8f,0xffdb46,12);
        art.Form(0,.08f,0,1.52f,.06f,1.52f,0x0e6662,12);
        art.Form(0,.12f,0,.11f,3,.11f,0x753424);
        art.Form(.56f,2,0,1.1f,.93f,.12f,0x00e7cb,4);
        art.Form(.54f,2.31f,0,.38f,.31f,.14f,0xffe665,4);
        art.Form(0,3,0,.38f,.5f,.38f,0xffd047,6,.08f);
        beacon=art.Finish(transform,mat,"Relay standard");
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
    void Clear() { hands.Clear(); stick=Vector2.zero; }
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
        else if(action==2 && game.Over) Restart();
        else paused=!paused;
    }
    Rect Button(int action)
    {
        float scale=Screen.height/540f;
        float right=Screen.safeArea.xMax/scale-14;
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
        if(Input.GetKeyDown(KeyCode.Escape)){ paused=!paused; Clear(); }
        // Handle the first UI contact directly, independent of mouse emulation.
        for(int i=0;i<Input.touchCount;i++)
        {
            Touch down=Input.GetTouch(i);
            if(down.phase!=TouchPhase.Began) continue;
            Vector2 p=new Vector2(down.position.x,Screen.height-down.position.y)*(540f/Screen.height);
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
                if(hands.Move==id) stick=Vector2.zero;
                hands.End(id);
                continue;
            }
            if(t.phase==TouchPhase.Began)
            {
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
        Vector3 old=body.position;
        game.Tick(side,forward,yaw*Mathf.Deg2Rad,Time.deltaTime);
        Place();
        Vector3 motion=body.position-old;
        if(motion.sqrMagnitude>.000001f)
            body.rotation=Quaternion.RotateTowards(body.rotation,Quaternion.LookRotation(motion),720*Time.deltaTime);
        float gait=motion.sqrMagnitude>.000001f?Mathf.Sin(game.Travel*3.3f)*35:0;
        for(int i=0;i<4;i++) limbs[i].localRotation=Quaternion.Euler((i==0 || i==3)?gait:-gait,0,0);
        if(game.Over) Clear();
    }
    void Place()
    {
        body.position=new Vector3(game.X,0,game.Z);
        beacon.position=new Vector3(game.TargetX,.025f,game.TargetZ);
        beacon.rotation=Quaternion.Euler(0,yaw,0);
        Vector3 target=body.position+Vector3.up*1.4f;
        Quaternion rot=Quaternion.Euler(pitch,yaw,0);
        Vector3 back=rot*Vector3.back;
        float distance=.45f;
        for(float d=.55f;d<=4.8f;d+=.12f)
        {
            Vector3 p=target+back*d;
            if(Relay.Blocked(p.x,p.z,.16f)) break;
            distance=d;
        }
        eye.transform.SetPositionAndRotation(target+back*distance,rot);
        body.gameObject.SetActive(distance>1.12f);
    }
    void Restart()
    {
        game.Reset(); paused=false; Clear(); yaw=0; pitch=22;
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
        int sec=Mathf.CeilToInt(game.Left);
        if(lastSecond!=sec || lastNext!=game.Next)
        {
            lastSecond=sec; lastNext=game.Next;
            status="FLAGS  "+game.Next+"/6     "+sec+" s";
        }
        GUI.Label(new Rect(x,15,231,52),status);
        DrawButton(0,labels[quality]);
        if(!game.Over) DrawButton(1,paused?"Resume":"Pause");
        if(paused || game.Over)
        {
            Panel(new Rect(w/2-200,175,400,190),navy);
            GUI.Label(new Rect(w/2-190,192,380,64),game.Won?"RELAY COMPLETE":game.Over?"TIME UP":"PAUSED");
            DrawButton(2,game.Over?"Run again":"Continue");
            return;
        }
        Vector2 center=hands.Move<0 ? new Vector2(x+96,425) : new Vector2(anchor.x/scale,540-anchor.y/scale);
        Panel(new Rect(center.x-62,center.y-62,124,124),new Color(0,.12f,.19f,.29f));
        Panel(new Rect(center.x-20+stick.x*48,center.y-20-stick.y*48,40,40),new Color(1,.83f,.34f,.84f));
        Vector3 relative=beacon.position-body.position;
        float angle=Mathf.DeltaAngle(yaw,Mathf.Atan2(relative.x,relative.z)*Mathf.Rad2Deg);
        Vector2 pivot=new Vector2(w/2,50);
        Panel(new Rect(pivot.x-30,20,60,60),navy);
        GUIUtility.RotateAroundPivot(angle,pivot);
        Panel(new Rect(pivot.x-3,30,6,38),Color.cyan);
        for(int i=0;i<6;i++) Panel(new Rect(pivot.x-2-i*2,29+i*3,4+i*4,3),Color.cyan);
        GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
        if(game.Next==0)
        {
            Panel(new Rect(w/2-224,463,448,54),navy);
            GUI.Label(new Rect(w/2-224,463,448,54),"Left: move    Right: look    Reach the flag");
        }
    }
}
