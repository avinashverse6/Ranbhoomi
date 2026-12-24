using UnityEngine;
using V=System.Numerics.Vector2;
using System.Collections.Generic;

public sealed class Courtyard : MonoBehaviour
{
    enum Page { Camp,Loading,Match,Pause,Result,Settings,Map,Pack }
    Page page,back;
    Battle game;
    readonly Carving art=new Carving();
    readonly Dictionary<int,Mesh> active=new Dictionary<int,Mesh>();
    readonly Stack<Mesh> reserve=new Stack<Mesh>();
    readonly List<int> recycle=new List<int>();
    readonly Dictionary<Mesh,Transform> owners=new Dictionary<Mesh,Transform>();
    readonly Mesh[] props=new Mesh[15];
    readonly Carving.Guard[] people=new Carving.Guard[31];
    readonly Transform[] drops=new Transform[32];
    readonly MeshFilter[] models=new MeshFilter[32];
    Mesh fine,coarse;
    Material mat;
    Camera eye;
    Texture2D map;
    Color32[] terrain,chart;
    readonly Fingers hands=new Fingers();
    readonly int[] heights={432,540,720},counts={5,15,30};
    readonly string[] places=Valley.Names;
    readonly Color[] rarity={Color.white,new Color(.3f,.82f,1),new Color(.86f,.48f,1),new Color(1,.72f,.24f)};
    readonly Color ink=new Color(.038f,.079f,.093f,.86f),gold=new Color(.95f,.68f,.31f),teal=new Color(.1f,.5f,.45f,.87f);
    Vector2 anchor,stick,mouse;
    V momentum,marker;
    float yaw,pitch=13,zoom,refresh,timer,sample,started;
    int frames,fps,quality,rate,amount,site,attack=-1,sens,near=-1,played,wins,best,loadCount;
    bool sprint,aim,tap,marked,diag;
    string notice="";
    float W=>Screen.width*540f/Screen.height;
    float L=>Screen.safeArea.xMin*540/Screen.height+10;
    float R=>Screen.safeArea.xMax*540/Screen.height-10;
    float C=>W*.5f;
    double Hertz=>Screen.currentResolution.refreshRateRatio.value;
    static string Item(int k)=>k<0?"Empty":Battle.Items[k];
    void Start()
    {
        QualitySettings.vSyncCount=0;QualitySettings.antiAliasing=0;QualitySettings.shadows=ShadowQuality.Disable;
        Input.simulateMouseWithTouches=false;Input.multiTouchEnabled=true;
        quality=Mathf.Clamp(PlayerPrefs.GetInt("height",1),0,2);
        rate=PlayerPrefs.GetInt("cap",30);sens=Mathf.Clamp(PlayerPrefs.GetInt("look",2),1,4);
        diag=PlayerPrefs.GetInt("diag",0)>0;amount=Mathf.Clamp(PlayerPrefs.GetInt("rivals",1),0,2);
        played=PlayerPrefs.GetInt("runs");wins=PlayerPrefs.GetInt("wins");best=PlayerPrefs.GetInt("best");
        Apply();
        eye=new GameObject("Chase").AddComponent<Camera>();
        eye.clearFlags=CameraClearFlags.SolidColor;eye.backgroundColor=new Color(.77f,.83f,.84f);
        eye.nearClipPlane=.06f;eye.farClipPlane=191;eye.allowHDR=false;eye.allowMSAA=false;
        mat=new Material(Resources.Load<Shader>("Sandstone"));
        mat.SetTexture("_Land",Resources.Load<Texture2D>("grass_path_2"));
        mat.SetTexture("_Leaf",Resources.Load<Texture2D>("brown_mud_leaves_01"));
        mat.SetTexture("_Mason",Resources.Load<Texture2D>("sandstone_blocks_05"));
        mat.SetTexture("_Wood",Resources.Load<Texture2D>("wood_table_001"));
        for(int j=0;j<15;j++)props[j]=art.Relic(j);
        var foe=new Material(mat);foe.SetColor("_Tint",new Color(1,.64f,.57f));
        for(int j=0;j<people.Length;j++)
        {
            people[j]=new Carving.Guard(transform,j==0?mat:foe,art);Hide(j);
        }
        fine=Carving.Skin("Guard",people[0].bones);coarse=Carving.Skin("Scout",people[0].bones);
        for(int j=0;j<drops.Length;j++)
        {
            drops[j]=Carving.Node(transform,"Cache");models[j]=drops[j].gameObject.AddComponent<MeshFilter>();
            drops[j].gameObject.AddComponent<MeshRenderer>().sharedMaterial=mat;
        }
        BakeMap();Camp();
    }
    void Apply()
    {
        if(!Caps.Supports(rate,Hertz))rate=30;
        Application.targetFrameRate=rate;
        if(!Application.isMobilePlatform)return;
        int h=Mathf.Min(heights[quality],Mathf.Min(Display.main.systemWidth,Display.main.systemHeight));
        if(h>239 && Screen.height>0)Screen.SetResolution(Mathf.RoundToInt(h*Screen.width/(float)Screen.height),h,true);
    }
    void Save()
    {
        PlayerPrefs.SetInt("height",quality);PlayerPrefs.SetInt("cap",rate);PlayerPrefs.SetInt("look",sens);
        PlayerPrefs.SetInt("diag",diag?1:0);PlayerPrefs.SetInt("rivals",amount);
        PlayerPrefs.SetInt("wins",wins);PlayerPrefs.SetInt("runs",played);PlayerPrefs.SetInt("best",best);PlayerPrefs.Save();
    }
    void Hide(int i)
    {
        var a=people[i];a.Root.gameObject.SetActive(false);a.shadow.gameObject.SetActive(false);a.trace.gameObject.SetActive(false);
    }
    void Clear(){hands.Clear();attack=-1;stick=Vector2.zero;tap=false;momentum=V.Zero;}
    void Show(Page next){Clear();page=next;}
    void OnApplicationPause(bool asleep){if(asleep && page==Page.Match)Show(Page.Pause);}
    void OnApplicationFocus(bool focus){OnApplicationPause(!focus);}
    void Camp()
    {
        mat.SetVector("_Ring",new Vector4(0,0,5000,0));Show(Page.Camp);game=new Battle(1,0,5);
        for(int j=1;j<people.Length;j++)Hide(j);
        foreach(var t in drops)t.gameObject.SetActive(false);
        var g=people[0];g.Root.gameObject.SetActive(true);g.shadow.gameObject.SetActive(true);
        g.Pose(game.Hero,fine,props[0],.1f);g.skin.enabled=true;g.tool.gameObject.SetActive(true);g.Root.rotation=Quaternion.Euler(0,154,0);
        Vector3 pos=g.Root.position;
        eye.transform.position=pos+new Vector3(.59f,1.28f,3.1f);eye.transform.LookAt(pos+new Vector3(.59f,1,0));eye.fieldOfView=38;
        Stream(game.Hero.p,1);
    }
    void Begin()
    {
        game=new Battle(System.Environment.TickCount,site,counts[amount]);
        aim=sprint=marked=false;zoom=yaw=0;pitch=13;timer=refresh=0;loadCount=0;near=-1;
        Show(Page.Loading);
    }
    bool Stream(V p,int budget)
    {
        int tile=Valley.Tile(p),x=tile%20,z=tile/20;
        recycle.Clear();
        foreach(int key in active.Keys)if(Mathf.Abs(key%20-x)>2 || Mathf.Abs(key/20-z)>2)recycle.Add(key);
        foreach(int key in recycle)
        {
            Mesh m=active[key];owners[m].gameObject.SetActive(false);reserve.Push(m);active.Remove(key);
        }
        for(int r=0;r<=2;r++)for(int i=x-r;i<=x+r;i++)for(int j=z-r;j<=z+r;j++)
        {
            if(i<0 || j<0 || i>=20 || j>=20)continue;
            int k=i+j*20;if(active.ContainsKey(k))continue;
            if(budget--<=0)return false;
            Mesh m;
            if(reserve.Count>0){m=reserve.Pop();owners[m].gameObject.SetActive(true);}
            else{var t=Carving.Node(transform,"District");m=Carving.Holder(t,mat);owners.Add(m,t);}
            art.Build(k,m);active.Add(k,m);
        }
        return true;
    }
    void BakeMap()
    {
        map=new Texture2D(256,256,TextureFormat.RGBA32,false);
        terrain=new Color32[65536];chart=new Color32[65536];
        for(int i=0;i<terrain.Length;i++)
        {
            V p=new V(i%256-128,i/256-128)*7.8125f;
            float h=Valley.Ground(p);
            int tile=Valley.Tile(p);
            terrain[i]=Valley.Water(p)?new Color32(58,150,177,255):
                Valley.Tiles[tile].Count>20?new Color32(41,84,62,255):
                Color32.Lerp(new Color32(92,123,71,255),new Color32(192,155,102,255),h/51);
        }
        foreach(var p in Valley.Sites)for(int j=-3;j<=3;j++)for(int k=-3;k<=3;k++)
            terrain[MapIndex(p)+j+k*256]=new Color32(241,194,115,255);
    }
    static int MapIndex(V p)=>Mathf.Clamp(Mathf.RoundToInt(p.X*.128f)+128,0,255)+256*Mathf.Clamp(Mathf.RoundToInt(p.Y*.128f)+128,0,255);
    void Chart()
    {
        System.Array.Copy(terrain,chart,terrain.Length);
        for(int j=0;j<1000;j++)
        {
            V p=game.centre+Battle.Dir(j*.006283185f)*game.radius;
            if(Mathf.Abs(p.X)<1000 && Mathf.Abs(p.Y)<1000)chart[MapIndex(p)]=Color.cyan;
        }
        foreach(var cache in game.loot)if(cache.live)chart[MapIndex(cache.p)]=Color.white;
        foreach(var a in game.units)if(a!=game.Hero && a.hp>0 && V.Distance(a.p,game.Hero.p)<75 && a.trail>0)
            chart[MapIndex(a.p)]=Color.red;
        map.SetPixels32(chart);map.Apply(false);
    }
    void Scene(float dt)
    {
        var hero=game.Hero;
        for(int i=0;i<people.Length;i++)
        {
            if(i>=game.units.Length || game.units[i].hp<=0 || V.Distance(hero.p,game.units[i].p)>138)
            {if(people[i].Root.gameObject.activeSelf)Hide(i);continue;}
            var g=people[i];var a=game.units[i];float distance=V.Distance(hero.p,a.p);
            g.Root.gameObject.SetActive(true);g.shadow.gameObject.SetActive(distance<40);
            g.Pose(a,i==0?fine:coarse,props[a.weapon],dt);
        }
        if(refresh<=0)
        {
            mat.SetVector("_Ring",new Vector4(game.centre.X,game.centre.Y,game.radius,0));Chart();near=game.Nearby(hero,2.6f);
            int j=0;
            foreach(var d in game.loot)
            {
                if(!d.live || V.Distance(hero.p,d.p)>59)continue;
                var t=drops[j];t.gameObject.SetActive(true);
                t.position=Carving.Pos(d.p)+Vector3.up*.58f;
                t.localRotation=Quaternion.Euler(0,yaw,25);models[j].sharedMesh=props[d.id];
                if(++j==drops.Length)break;
            }
            for(;j<drops.Length;j++)drops[j].gameObject.SetActive(false);
            refresh=.16f;
        }
        zoom=Mathf.MoveTowards(zoom,aim?1:0,dt*6);
        Quaternion rot=Quaternion.Euler(pitch,yaw,0);
        Vector3 pivot=people[0].Root.position+Vector3.up*1.39f;
        Vector3 offset=rot*new Vector3(.48f,0,-Mathf.Lerp(3.54f,1.85f,zoom));
        Vector3 point=pivot;
        for(int j=1;j<=16;j++)
        {
            var test=pivot+offset*(j/16f);V v=new V(test.x,test.z);
            if(Valley.Block(v,.14f) || test.y<Valley.Ground(v)+.22f)break;
            point=test;
        }
        eye.transform.SetPositionAndRotation(point,rot);eye.fieldOfView=59-24*zoom;
        people[0].skin.enabled=(point-pivot).sqrMagnitude>.64f;
        people[0].tool.gameObject.SetActive(people[0].skin.enabled);
    }
    void Look(Vector2 delta)
    {
        float factor=(aim?.47f:1)*(.5f+sens*.25f);
        yaw+=delta.x*factor*194/Screen.width;
        pitch=Mathf.Clamp(pitch-delta.y*factor*104/Screen.height,-12,51);
    }
    void Update()
    {
        float dt=Time.deltaTime;
        frames++;sample+=Time.unscaledDeltaTime;
        if(sample>=1){fps=Mathf.RoundToInt(frames/sample);frames=0;sample=0;if(!Caps.Supports(rate,Hertz)){rate=30;Application.targetFrameRate=30;}}
        if(page==Page.Loading)
        {
            loadCount++;
            if(Stream(game.Hero.p,2) && loadCount>3){Show(Page.Match);Scene(.1f);started=Time.frameCount;}
            return;
        }
        if(Input.GetKeyDown(KeyCode.Escape))
        {
            if(page==Page.Match)Show(Page.Pause);
            else if(page==Page.Settings)Show(back);
            else if(page==Page.Map || page==Page.Pause || page==Page.Pack)Show(Page.Match);
            return;
        }
        for(int i=0;i<Input.touchCount;i++)
        {
            var t=Input.GetTouch(i);int id=t.fingerId;
            if(t.phase==TouchPhase.Ended || t.phase==TouchPhase.Canceled)
            {if(id==attack)attack=-1;if(id==hands.Move)stick=Vector2.zero;hands.End(id);continue;}
            if(t.phase==TouchPhase.Began)
            {
                var old=page;
                if(Layout(new Vector2(t.position.x,Screen.height-t.position.y)*(540f/Screen.height),id))
                {if(page!=old)return;continue;}
                if(page!=Page.Match)continue;
                hands.Begin(id,t.position.x<Screen.width*.49f);
                if(hands.Move==id)anchor=t.position;
            }
            if(hands.Move==id)stick=Vector2.ClampMagnitude((t.position-anchor)/(Screen.height*.125f),1);
            if(hands.Look==id && t.phase==TouchPhase.Moved)Look(t.deltaPosition);
        }
        Vector2 cursor=Input.mousePosition;
        if(!Application.isMobilePlatform)
        {
            if(Input.GetMouseButtonDown(0) && Layout(new Vector2(cursor.x,Screen.height-cursor.y)*540/Screen.height,-2))return;
            if(!Input.GetMouseButton(0) && attack==-2)attack=-1;
            if(Input.GetMouseButton(0) && !Input.GetMouseButtonDown(0) && page==Page.Match && attack!=-2)Look(cursor-mouse);
            mouse=cursor;
        }
        if(page==Page.Camp){Stream(game.Hero.p,1);return;}
        if(page!=Page.Match || started==Time.frameCount)return;
        if(Input.GetKeyDown(KeyCode.Space))game.Hero.Jump();
        if(Input.GetKeyDown(KeyCode.E))Pickup();
        if(Input.GetKeyDown(KeyCode.Q))game.Hero.Swap();
        if(Input.GetKeyDown(KeyCode.C))game.Hero.low=!game.Hero.low;
        if(Input.GetKeyDown(KeyCode.H))game.Hero.Heal();
        if(Input.GetKeyDown(KeyCode.M)){Show(Page.Map);return;}
        float x=stick.x+(Input.GetKey(KeyCode.D)?1:0)-(Input.GetKey(KeyCode.A)?1:0);
        float z=stick.y+(Input.GetKey(KeyCode.W)?1:0)-(Input.GetKey(KeyCode.S)?1:0);
        float heading=yaw*Mathf.Deg2Rad;
        momentum=V.Lerp(momentum,Battle.Dir(heading)*z+Battle.Dir(heading+Mathf.PI*.5f)*x,1-Mathf.Exp(-17*dt));
        game.Tick(momentum,heading,sprint || Input.GetKey(KeyCode.LeftShift),aim,tap || attack!=-1 || Input.GetKey(KeyCode.F),dt);
        tap=false;timer-=dt;refresh-=dt;
        Stream(game.Hero.p,1);Scene(dt);
        if(game.Over)
        {
            played++;if(game.Won)wins++;best=Mathf.Max(best,game.Hero.kills);Save();Show(Page.Result);
        }
    }
    void Pickup()
    {
        int index=game.Nearby(game.Hero,2.6f);
        if(index<0)return;
        var item=game.loot[index];
        notice=game.Take(game.Hero,index)?"Taken   "+Item(item.id):"Cannot carry";
        timer=1.45f;refresh=0;
    }
    void Box(Rect r,Color c){GUI.color=c;GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;}
    void Text(Rect r,string s,int size=17){GUI.skin.label.fontSize=size;GUI.Label(r,s);}
    Vector2 Point(Rect rect,V p)=>new Vector2(rect.center.x+p.X*rect.width/2000,rect.center.y-p.Y*rect.height/2000);
    void Map(Rect rect,bool large)
    {
        GUI.DrawTexture(rect,map);
        foreach(var p in Valley.Sites)
        {
            var a=Point(rect,p);
            if(large)Text(new Rect(a.x-48,a.y-11,96,22),places[System.Array.IndexOf(Valley.Sites,p)],12);
        }
        var dest=Point(rect,marked?marker:game.centre);
        Box(new Rect(dest.x-4,dest.y-4,8,8),marked?gold:Color.cyan);
        var player=Point(rect,game.Hero.p);var m=GUI.matrix;
        GUIUtility.RotateAroundPivot(yaw,player);
        Box(new Rect(player.x-2,player.y-11,4,14),Color.white);
        Box(new Rect(player.x-5,player.y-3,10,7),Color.black);
        Box(new Rect(player.x-3,player.y-2,6,5),Color.white);
        GUI.matrix=m;
    }
    void OnGUI()
    {
        if(game==null || Event.current.type!=EventType.Repaint)return;
        float scale=Screen.height/540f;
        GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
        GUI.skin.label.alignment=TextAnchor.MiddleCenter;Layout(Vector2.zero,-3);
    }
    bool Layout(Vector2 pt,int finger)
    {
        bool draw=finger==-3;
        bool Button(float x,float y,float w,float h,string label,bool activeState=false)
        {
            Rect r=new Rect(x,y,w,h);
            if(draw){Box(r,activeState?teal:ink);Text(r,label,w<80?14:17);}
            return !draw && r.Contains(pt);
        }
        bool Row(int n,string label)=>Button(C-155,142+57*n,310,49,label,n==0);
        var a=game.Hero;
        if(page==Page.Camp)
        {
            if(draw)
            {
                Box(new Rect(0,0,W*.43f,540),ink);
                Text(new Rect(L,60,W*.4f,64),"RANBHOOMI",34);
                Text(new Rect(L,118,W*.4f,35),"THE NINE VALLEYS",18);
                Text(new Rect(L,423,W*.4f,58),played+" matches   /   "+wins+" wins   /   Best "+best);
            }
            float w=W*.34f;
            if(Button(L+18,192,w,58,"Enter battle",true)){Begin();return true;}
            if(Button(L+18,261,w,56,"Spawn  /  "+places[site])){site=(site+1)%places.Length;return true;}
            if(Button(L+18,328,w,56,"Settings")){back=page;Show(Page.Settings);return true;}
            return false;
        }
        if(page==Page.Loading)
        {
            if(draw){Box(new Rect(0,0,W,540),ink);Text(new Rect(C-250,201,500,90),"Entering "+places[site],27);}
            return false;
        }
        if(page==Page.Map)
        {
            var rect=new Rect(C-231,12,462,462);
            if(draw){Box(new Rect(0,0,W,540),ink);Map(rect,true);}
            if(!draw && rect.Contains(pt))
            {
                marker=new V(pt.x-C,rect.center.y-pt.y)*(2000/462f);marked=true;Show(Page.Match);return true;
            }
            if(Button(C-166,480,332,52,"Clear marker   /   Return")){marked=false;Show(Page.Match);return true;}
            return false;
        }
        if(page!=Page.Match)
        {
            if(draw)
            {
                Box(new Rect(C-211,29,422,482),ink);
                string heading=page==Page.Settings?"SETTINGS":page==Page.Pack?"INVENTORY":page==Page.Pause?"PAUSED":game.Won?"VICTORY":"DEFEAT";
                Text(new Rect(C-190,50,380,46),heading,27);
                if(page==Page.Result)Text(new Rect(C-196,95,392,36),"Rank "+(game.Won?1:game.alive+1)+"   /   "+a.kills+" defeated   /   "+(int)game.time+" s");
            }
            if(page==Page.Settings)
            {
                if(Row(0,heights[quality]+"p resolution")){quality=(quality+1)%3;Apply();return true;}
                if(Row(1,rate+" FPS cap"))
                {
                    int idx=System.Array.IndexOf(Caps.Rates,rate);
                    do{idx=(idx+1)%4;}while(!Caps.Supports(Caps.Rates[idx],Hertz));
                    rate=Caps.Rates[idx];Apply();return true;
                }
                if(Row(2,"Look sensitivity   "+sens)){sens=sens%4+1;return true;}
                if(Row(3,counts[amount]+(amount==2?" rivals (experimental)":" rivals next match"))){amount=(amount+1)%3;return true;}
                if(Row(4,"FPS meter   "+(diag?"On":"Off"))){diag=!diag;return true;}
                if(Row(5,"Save & return")){Save();Show(back);return true;}
            }
            else if(page==Page.Pack)
            {
                if(Row(0,Battle.Tiers[a.tier]+"   "+Item(a.weapon)) || Row(1,"Swap   /   "+Item(a.spare))){a.Swap();Show(Page.Match);return true;}
                if(Row(2,"Use remedy   × "+a.meds)){a.Heal();Show(Page.Match);return true;}
                if(draw)Text(new Rect(C-189,325,378,51),Item(a.armour)+(a.helm?"   Helm":"")+(a.shield?"   Shield":""));
                if(Row(5,"Return")){Show(Page.Match);return true;}
            }
            else
            {
                if(Row(0,page==Page.Result?"Play again":"Resume")){if(page==Page.Result)Begin();else Show(Page.Match);return true;}
                if(Row(1,"Settings")){back=page;Show(Page.Settings);return true;}
                if(Row(2,"Back to camp")){Camp();return true;}
            }
            return false;
        }
        var mini=new Rect(L,10,138,138);
        if(!draw && mini.Contains(pt)){Show(Page.Map);return true;}
        if(Button(R-68,10,68,49,"Pause")){Show(Page.Pause);return true;}
        if(Button(R-145,10,70,49,"Pack")){Show(Page.Pack);return true;}
        if(Button(R-119,315,107,99,a.weapon<6?"STRIKE":"FIRE",attack!=-1)){attack=finger;tap=true;return true;}
        if(Button(R-100,236,85,65,"Aim",aim)){aim=!aim;return true;}
        if(Button(R-201,352,73,64,"Jump")){a.Jump();return true;}
        if(Button(R-176,431,82,66,"Crouch",a.low)){a.low=!a.low;sprint=false;return true;}
        if(Button(R-87,431,77,66,"Heal "+a.meds,a.heal>0)){a.Heal();return true;}
        if(Button(L+12,231,96,57,"Sprint",sprint)){sprint=!sprint;a.low=false;return true;}
        if(Button(C-100,461,200,54,Item(a.weapon)+"   /   Swap")){a.Swap();return true;}
        if(near>=0 && game.loot[near].live)
        {
            var drop=game.loot[near];
            if(Button(R-224,155,205,61,"Take   "+Item(drop.id),true)){Pickup();return true;}
            if(draw)Box(new Rect(R-224,212,205,4),rarity[drop.tier]);
        }
        if(!draw)return false;
        Map(mini,false);
        Box(new Rect(C-155,10,310,60),ink);
        Text(new Rect(C-155,11,310,29),game.alive+" alive    "+a.kills+" defeated    "+(int)game.time+" s");
        bool outZone=V.Distance(a.p,game.centre)>game.radius;
        V target=marked && !outZone?marker:game.centre;
        float turn=Mathf.DeltaAngle(yaw,Battle.Bearing(target-a.p)*Mathf.Rad2Deg);
        string guide=Mathf.Abs(turn)<18?"Ahead":turn>0?"Right":"Left";
        GUI.color=outZone?new Color(1,.45f,.29f):Color.white;
        Text(new Rect(C-155,39,310,27),(outZone?"Danger":marked?"Marker":"Centre")+"   "+guide+" "+(int)V.Distance(a.p,target)+"m   R "+(int)game.radius,15);GUI.color=Color.white;
        if(diag)Text(new Rect(L,149,138,28),fps+" FPS");
        Box(new Rect(R-119,407,107*Mathf.Clamp01(1-a.delay/Battle.Cadence[a.weapon]),6),gold);
        if(a.confirm>0)Text(new Rect(C-21,247,42,46),"×",32);
        if(game.time<45)Text(new Rect(C-145,72,290,29),"Zone closes in "+Mathf.CeilToInt(45-game.time)+" s",15);
        Box(new Rect(C-110,423,220,28),ink);
        Box(new Rect(C-106,427,a.hp*2.12f,10),a.hp<30?Color.red:teal);
        Box(new Rect(C-106,441,a.energy*2.12f,5),gold);
        Box(new Rect(C-100,511,200,4),rarity[a.tier]);
        Vector2 stickCentre=hands.Move==-1?new Vector2(L+111,406):new Vector2(anchor.x,Screen.height-anchor.y)*540/Screen.height;
        Box(new Rect(stickCentre.x-53,stickCentre.y-53,106,106),new Color(.04f,.09f,.11f,.32f));
        Box(new Rect(stickCentre.x-16+stick.x*49,stickCentre.y-16-stick.y*49,32,32),gold);
        Box(new Rect(C-7,269,14,2),Color.white);Box(new Rect(C-1,263,2,14),Color.white);
        if(game.time<9 && timer<=0 && a.heal<=0)Text(new Rect(C-194,365,388,54),"Tap Take for loot    /    Tap map to mark",16);
        if(timer>0 || a.heal>0)Text(new Rect(C-140,373,280,42),a.heal>0?"Healing":notice);
        if(a.hit>0 || outZone)Box(new Rect(0,0,W,540),new Color(1,.09f,0,a.hit*.5f+(outZone?.06f:0)));
        for(int i=1;i<game.units.Length;i++)
        {
            var b=game.units[i];
            if(b.hp<=0 || V.Distance(a.p,b.p)>48 || !Valley.Sight(a.p,b.p))continue;
            Vector3 t=eye.WorldToScreenPoint(people[i].Root.position+Vector3.up*2.1f);
            if(t.z>0)Box(new Rect(t.x*540/Screen.height-21,540-t.y*540/Screen.height,42*b.hp*.01f,4),Color.red);
        }
        return false;
    }
}
