using System;
using System.IO;
using System.IO.Compression;
using System.Collections.Generic;
using V=System.Numerics.Vector2;
using static System.MathF;

// The 20x20 store is a streaming index. Actual shore, elevation, roads,
// architecture and plants come from the same metre-scale Blender export.
public static class Valley
{
    public const int Edge=1000,Size=100,Count=20;
    public static readonly string[] Names={"Dyers Lane","Bastion","Orchards","Ox Road","Mill","Fishers","Quarry","Pass","Watch"};
    public static readonly V[] Sites={new V(-350,-186),new V(-543,421),new V(425,196),new V(352,-500),new V(-468,-605),new V(-339,683),new V(648,-127),new V(371,653),new V(-780,7)};
    public static readonly V[] Bridges={new V(33,-645),new V(-63,-82),new V(-52,404)};
    public struct Prop
    {
        public V p,half;
        public int kind;
        public float angle,z,height;
        public V axis;
        public V Local(V p0)
        {
            V v=p0-p;
            return new V(v.X*axis.X+v.Y*axis.Y,v.Y*axis.X-v.X*axis.Y);
        }
    }
    public static readonly List<Prop>[] Tiles=new List<Prop>[400];
    static readonly List<Prop>[] obstacles=new List<Prop>[10000];
    public static V Centre(int i)=>new V(i%20*100-950,i/20*100-950);
    public static int Tile(V p)=>Math.Clamp((int)((p.X+1000)/100),0,19)+20*Math.Clamp((int)((p.Y+1000)/100),0,19);
    static int Sector(float x)=>Math.Clamp((int)((x+1000)/20),0,99);
    static List<Prop> Local(V p)=>obstacles[Sector(p.X)+100*Sector(p.Y)];
    static readonly byte[] grid;
    public static readonly byte[] Furniture;
    public static readonly int[] Counts=new int[400];
    static readonly byte[][] chunks=new byte[400][];
    static BinaryReader Decode(byte[] data)=>new BinaryReader(new DeflateStream(new MemoryStream(data),CompressionMode.Decompress));
    public static BinaryReader Chunk(int i)=>Decode(chunks[i]);
    static Valley()
    {
#if UNITY_5_3_OR_NEWER
        byte[] bytes=UnityEngine.Resources.Load<UnityEngine.TextAsset>("Dhara").bytes;
#else
        byte[] bytes=File.ReadAllBytes("Assets/Resources/Dhara.bytes");
#endif
        using var r=Decode(bytes);
        if(r.ReadUInt32()!=0x32524844)throw new InvalidDataException("Dhara format");
        grid=r.ReadBytes(501*501*7);
        for(int i=0;i<Tiles.Length;i++)Tiles[i]=new List<Prop>();
        for(int i=0;i<obstacles.Length;i++)obstacles[i]=new List<Prop>();
        int count=r.ReadInt32();
        for(int i=0;i<count;i++)
        {
            var o=new Prop{kind=r.ReadByte(),p=new V(r.ReadSingle(),r.ReadSingle()),z=r.ReadSingle(),
                half=new V(r.ReadSingle(),r.ReadSingle()),angle=r.ReadSingle(),height=r.ReadSingle()};
            o.axis=new V(Cos(o.angle),Sin(o.angle));
            Tiles[Tile(o.p)].Add(o);
            if(o.kind==2||o.kind==3||o.kind==4||o.kind==10)continue;
            float w=o.kind==0?2:o.half.Length()+2;
            Register(o,w);
        }
        Furniture=r.ReadBytes(r.ReadInt32()*21);
        for(int i=0;i<400;i++){
            Counts[i]=r.ReadInt32();chunks[i]=r.ReadBytes(r.ReadInt32());
        }
        // Ring segments, bastions and court piers mirror the approved model.
        var fort=Sites[1];
        for(int j=0;j<36;j++)
        {
            if(j==5||j==6||j==25||j==26||j==32||j==33)continue;
            float a=j*PI/18;V dir=new V(Cos(a),Sin(a));
            V p=fort+dir*64;
            Register(new Prop{p=p,axis=dir,half=new V(2,6.15f),kind=20},9);
            if(j==0||j==4||j==7||j==12||j==18||j==24||j==27||j==31||j==34)
                Register(new Prop{p=p,kind=21},10);
        }
        foreach(int angle in new[]{55,255,325}){
            float a=angle*PI/180;
            V dir=new V(Cos(a),Sin(a));
            for(int sign=-1;sign<=1;sign+=2)
                Register(new Prop{p=fort+dir*64+new V(-dir.Y,dir.X)*(sign*8.9f),axis=dir,half=new V(2.55f,2.8f),kind=20},6);
        }
        for(int j=-3;j<=3;j++)for(int sign=-1;sign<=1;sign+=2)
            Register(new Prop{p=new V(-588+sign*4.95f,421+j*5.3f),axis=V.UnitX,half=new V(.53f),kind=20},3);
        Register(new Prop{p=new V(-586.8f,412),axis=V.UnitX,half=new V(1.2f,4.4f),kind=20},7);
    }
    static void Register(Prop o,float w)
    {
        for(int j=Sector(o.p.Y-w);j<=Sector(o.p.Y+w);j++)
        for(int i=Sector(o.p.X-w);i<=Sector(o.p.X+w);i++)obstacles[j*100+i].Add(o);
    }
    static int Index(float x,float y)=>7*(Math.Clamp((int)((x+1002)*.25f),0,500)+501*Math.Clamp((int)((y+1002)*.25f),0,500));
    static float H(int i)=>unchecked((short)(grid[i]|grid[i+1]<<8))*.01f;
    public static int Tint(float x,float y){
        int i=Index(x,y);return grid[i+2]<<16|grid[i+3]<<8|grid[i+4];
    }
    public static int Zone(V p)=>grid[Index(p.X,p.Y)+5];
    static float Sample(float x,float y,bool limit)
    {
        x=Math.Clamp((x+1000)*.25f,0,499.9999f);y=Math.Clamp((y+1000)*.25f,0,499.9999f);
        int i=7*((int)x+501*(int)y);
        x-=(int)x;y-=(int)y;
        int j=x+y<=1?i:i+3514;
        int dx=j==i?7:-7,dy=j==i?3507:-3507;
        if(j!=i){x=1-x;y=1-y;}
        float a=limit?grid[j+6]-100:H(j),b=limit?grid[j+dx+6]-100:H(j+dx),c=limit?grid[j+dy+6]-100:H(j+dy);
        return a+(b-a)*x+(c-a)*y;
    }
    public static float Height(float x,float y)=>Sample(x,y,false);
    public static bool Inside(V p,float pad=0)=>Abs(p.X)<999 && Abs(p.Y)<999 && Sample(p.X,p.Y,true)>5+pad;
    public static bool Bridge(V p){
        foreach(var b in Bridges)if(Abs(p.X-b.X)<=57 && Abs(p.Y-b.Y)<=3.94f)return true;
        return false;
    }
    public static bool Jetty(V p)=>p.X>=-107 && p.X<=-90.6f && Abs(p.Y+101)<1.55f;
    public static bool Water(V p)=>!Bridge(p)&&!Jetty(p)&&Height(p.X,p.Y)<0;
    public static float Ground(V p)
    {
        if(Bridge(p))return 2.58f;
        float h=Max(-.64f,Height(p.X,p.Y));
        if(Jetty(p))return Max(h,.88f);
        if(Abs(p.X+588)<6 && Abs(p.Y-421)<17.5f)h=78.29f;
        foreach(var o in Local(p))if(o.kind==6)
        {
            V q=o.Local(p);
            if(Abs(q.X)<o.half.X+.14f && Abs(q.Y)<o.half.Y+.15f)return o.z+.31f;
            if(Abs(q.X)<1.4f && Abs(q.Y)<o.half.Y+1.1f)h=Max(h,o.z+.15f);
        }
        return h;
    }
    public static bool Block(V p,float pad=.38f)
    {
        if(!Inside(p,pad))return true;
        foreach(var b in Bridges)if(Abs(p.X-b.X)<54 && Abs(Abs(p.Y-b.Y)-3.78f)<.13f+pad)return true;
        foreach(var o in Local(p))
        {
            if(o.kind==11)continue;
            if(o.kind==0 || o.kind==21){
                float r=(o.kind==0?.35f:7.57f)+pad;
                if(V.DistanceSquared(p,o.p)<r*r)return true;
                continue;
            }
            V q=o.Local(p);float x=Abs(q.X),z=Abs(q.Y);
            if(x>=o.half.X+pad+.18f||z>=o.half.Y+pad+.18f)continue;
            if(o.kind==6 && x<o.half.X-.18f-pad && (z<o.half.Y-.18f-pad || x<.76f-pad))continue;
            return true;
        }
        return false;
    }
    public static V Clear(V p)
    {
        if(!Block(p,.7f)&&!Water(p))return p;
        for(int r=1;r<=640;r+=r>40?10:2)for(int k=0;k<24;k++)
        {
            V q=p+Battle.Dir(k*(PI/12))*r;
            if(!Block(q,.7f)&&!Water(q))return q;
        }
        return Sites[0];
    }
    public static bool Sight(V a,V b)
    {
        float d=V.Distance(a,b);
        float y=Ground(a)+1.6f,t=Ground(b)+1.4f;
        for(float j=.65f;j<d;j+=.72f)
        {
            var p=V.Lerp(a,b,j/d);
            if(Block(p,.12f) || Ground(p)>y+(t-y)*j/d) return false;
        }
        return true;
    }
}

public sealed class Battle
{
    public static readonly string[] Items={"Sun talwar","Khanda","Katar","Bhala","Gada","Axe","Rain bow","Star crossbow","Chakram","Cloud javelin","Shield","Leather","Mail","Helm","Remedy"};
    public static readonly string[] Tiers={"Common","Rare","Epic","Legendary"};
    public static readonly float[] Reach={2.6f,2.9f,2,3.8f,2.5f,2.7f,69,82,38,51};
    static readonly float[] Power={24,33,16,25,44,36,23,39,19,32};
    public static readonly float[] Cadence={.56f,.76f,.34f,.66f,1.12f,.88f,.82f,1.45f,.59f,1.07f};
    public static V Dir(float ang)=>new V(Sin(ang),Cos(ang));
    public static float Bearing(V d)=>Atan2(d.X,d.Y);
    public class Agent
    {
        public V p,goal,shot;
        public float confirm;
        public float hp=100,energy=100,delay,angle,step,hit,jump,vy,decide,heal,trail,guard,stuck;
        public int attempts,weapon,spare=-1,tier,otherTier,kills,meds=1,target=-1,seek=-1,armour=-1;
        public bool helm,shield,low,running;
        public void Swap()
        {
            if(spare<0) return;
            (weapon,spare)=(spare,weapon); (tier,otherTier)=(otherTier,tier);
            delay=Max(.25f,delay);
        }
        public void Heal(){ if(hp<100 && meds>0 && heal<=0) heal=1.8f; }
        public void Jump(){ if(jump<=0 && energy>=18 && !low){vy=5.7f;energy-=18;} }
    }
    public class Drop
    {
        public V p;
        public int id,tier;
        public bool live=true;
        public Drop(V point,int kind,int grade=0){p=point;id=kind;tier=grade;}
    }
    public readonly List<Drop> loot=new List<Drop>();
    public readonly Agent[] units;
    public Agent Hero=>units[0];
    public int alive;
    public float time,radius=1600;
    public V centre;
    public bool Over=>Hero.hp<=0 || alive==1;
    public bool Won=>Hero.hp>0 && alive==1;
    readonly Random rng;
    public Battle(int seed,int site,int rivals=15)
    {
        rng=new Random(seed);
        centre=Valley.Clear(Valley.Sites[rng.Next(2)*2]);
        units=new Agent[alive=1+Math.Clamp(rivals,1,50)];
        for(int i=0;i<units.Length;i++)
        {
            V loc=Valley.Sites[(site+i)%9];
            if(i==1)loc=Valley.Sites[site]+new V(0,96);
            if(i>=9)loc+=Dir(i*2.4f)*(48+i*2);
            V p=Valley.Clear(loc);
            units[i]=new Agent{p=p,goal=p,weapon=i%6,decide=i*.019f};
        }
        loot.Add(new Drop(Hero.p,6,1));
        for(int i=0;i<400;i++){
            V p=Valley.Centre(i)+new V(rng.Next(-25,26),rng.Next(-25,26));
            if(Valley.Inside(p))loot.Add(new Drop(Valley.Clear(p),rng.Next(15),Grade()));
        }
        foreach(var p in Valley.Sites)for(int k=0;k<15;k++)
            loot.Add(new Drop(Valley.Clear(p+new V((k%3-1)*8,(k/3-2)*8)),k,Grade()));
        foreach(var tile in Valley.Tiles)foreach(var o in tile)
            if(o.kind==6)loot.Add(new Drop(Valley.Clear(o.p),rng.Next(6,15),2));
    }
    // Select a crossing by total approach length, then commit through its rails.
    public V Route(V p,V target)
    {
        foreach(var bridge in Valley.Bridges)
            if(Abs(p.Y-bridge.Y)<3.3f && Abs(p.X-bridge.X)<59 && Abs(target.X-bridge.X)>62)
                return bridge+new V(Sign(target.X-bridge.X)*64,0);
        if(p.X*target.X>=0 || Abs(p.X-target.X)<150)return target;
        float best=float.MaxValue;V gate=target;
        foreach(var b in Valley.Bridges){
            float cost=V.Distance(p,b)+V.Distance(target,b);
            if(cost<best){best=cost;gate=b;}
        }
        float side=Sign(target.X);
        if((p.X-gate.X)*side>57)return target;
        if(Abs(p.Y-gate.Y)<2.5f && Abs(p.X-gate.X)<67)return gate+new V(side*64,0);
        return gate-new V(side*60,0);
    }
    int Grade(){int n=rng.Next(100);return n<55?0:n<84?1:n<97?2:3;}
    public int Nearby(Agent a,float range)
    {
        int found=-1;
        float best=range*range;
        for(int i=0;i<loot.Count;i++)
        {
            var d=loot[i]; if(!d.live) continue;
            float score=V.DistanceSquared(a.p,d.p);
            if(score>=best) continue;
            if(a!=Hero && ((a.spare>=0 && d.id<10) || d.id==a.weapon || d.id==a.spare || (d.id==14 && a.meds>=3) ||
               (d.id==13 && a.helm) || (d.id==10 && a.shield) || (d.id==11 && a.armour>=11) || (d.id==12 && a.armour==12))) continue;
            found=i;best=score;
        }
        return found;
    }
    public bool Take(Agent a,int n)
    {
        if(n<0 || n>=loot.Count) return false;
        var d=loot[n];
        if(!d.live || V.Distance(a.p,d.p)>2.6f || !Valley.Sight(a.p,d.p)) return false;
        if(d.id<10)
        {
            if(a.spare<0){a.spare=a.weapon;a.otherTier=a.tier;}
            else loot.Add(new Drop(a.p,a.weapon,a.tier));
            a.weapon=d.id;a.tier=d.tier;
        }
        else if(d.id==14){ if(a.meds>=3)return false; a.meds++; }
        else if(d.id==10) a.shield=true;
        else if(d.id==13) a.helm=true;
        else a.armour=d.id;
        d.live=false;return true;
    }
    void Damage(Agent b,float amount,Agent source)
    {
        if(b.hp<=0)return;
        if(source!=null)
        {
            amount*=1-(b.shield?.09f:0)-(b.helm?.07f:0)-(b.armour==12?.23f:b.armour==11?.13f:0);
            b.hit=.26f;
        }
        b.hp=Max(0,b.hp-amount);
        if(b.hp>0)return;
        alive--;
        if(source!=null)source.kills++;
        loot.Add(new Drop(b.p,b.weapon,b.tier));
        loot.Add(new Drop(b.p+new V(0,.5f),14));
    }
    void Attack(Agent a,float heading,bool aim)
    {
        if(a.delay>0 || a.heal>0)return;
        int w=a.weapon;
        float range=Reach[w],best=range+1;
        Agent victim=null;
        foreach(var b in units)
        {
            if(b==a || b.hp<=0)continue;
            var delta=b.p-a.p;float d=delta.Length();
            if(d>range || d>=best)continue;
            float facing=V.Dot(delta,Dir(heading))/Max(.01f,d);
            if(facing<(w<6?-.32f:aim?.993f:.959f) || !Valley.Sight(a.p,b.p))continue;
            best=d;victim=b;
        }
        a.delay=Cadence[w]*(a==Hero?1:1.32f);
        a.angle=victim==null?heading:Bearing(victim.p-a.p);
        // Give ranged rivals a visible miss cycle. Sprinting increases evasion.
        if(victim!=null && a!=Hero && w>=6)
        {
            a.attempts++;
            if(a.attempts%3==1 || (victim.running && a.attempts%2==0))
            {
                victim=null;
                a.angle+=.14f;
                heading=a.angle;
            }
        }
        a.shot=victim==null?a.p+Dir(heading)*range:victim.p;
        a.trail=.18f;
        if(victim!=null)
        {
            a.confirm=.22f;
            Damage(victim,Power[w]*(1+.12f*a.tier)*(a==Hero?1:.76f),a);
        }
    }
    void Decide(int i,Agent a)
    {
        a.decide=.25f+(i%4)*.055f;
        float near=112;
        a.target=-1;
        for(int k=0;k<units.Length;k++)
        {
            var b=units[k]; if(k==i || b.hp<=0)continue;
            if(k==0 && time<16 && a.hp==100 && V.Distance(a.p,b.p)>20)continue;
            float d=V.Distance(a.p,b.p);
            if(d<near && (!b.low || d<43) && Valley.Sight(a.p,b.p)){near=d;a.target=k;}
        }
        a.seek=-1;
        float centreDist=V.Distance(a.p,centre);
        if(a.hp<55 && near>10)a.Heal();
        if(near<2 && a.weapon>=6 && a.spare>=0 && a.spare<6)a.Swap();
        if(centreDist>radius-35 || (centreDist>130 && time>34 && near>55))
            a.goal=Route(a.p,centre);
        else if(a.target>=0)
        {
            if(a.spare>=0 && ((near>7 && a.weapon<6 && a.spare>=6) || (near<3 && a.weapon>=6 && a.spare<6))) a.Swap();
            a.goal=units[a.target].p;
        }
        else
        {
            if(time<38 && (a.spare<0 || a.armour<0))a.seek=Nearby(a,62);
            a.goal=a.seek>=0?loot[a.seek].p:Route(a.p,centre+Dir(i*2.4f+time*.02f)*Min(90,radius*.4f));
        }
    }
    void Walk(Agent a,V input,float dt,bool sprint)
    {
        float length=input.Length(); if(length>1)input/=length;
        a.running=sprint && length>.1f && !a.low && a.energy>1 && a.heal<=0;
        a.energy=Math.Clamp(a.energy+dt*(a.running?-8:6),0,100);
        float speed=(a.running?8.5f:a.low?2.3f:5.4f)*(Valley.Water(a.p)?.53f:1);
        V move=input*(speed*dt),old=a.p;
        if(!Valley.Block(old+move) && !Valley.Block(old+move*.5f))a.p+=move;
        else if(a!=Hero)
        {
            float angle=Bearing(move);
            int sign=((int)(a.stuck/3)%2==0?1:-1);
            for(int k=1;k<=5;k++)
            {
                V q=old+Dir(angle+k*.44f*sign)*speed*dt;
                if(!Valley.Block(q) && !Valley.Block((old+q)*.5f)){a.p=q;break;}
            }
            a.stuck+=dt;
        }
        else
        {
            if(!Valley.Block(a.p+new V(move.X,0)))a.p.X+=move.X;
            if(!Valley.Block(a.p+new V(0,move.Y)))a.p.Y+=move.Y;
        }
        a.step+=V.Distance(old,a.p);
        if(old!=a.p && a.trail<=0)a.angle=Bearing(a.p-old);
    }
    float ai;
    public void Tick(V input,float heading,bool sprint,bool aim,bool attack,float dt)
    {
        if(Over || dt<=0)return;
        dt=Min(.08f,dt);time+=dt;ai+=dt;
        radius=time<45?1600:time<245?1600-(time-45)*7.2f:Max(0,160-(time-245)*2);
        for(int i=0;i<units.Length && !Over;i++)
        {
            var a=units[i];if(a.hp<=0)continue;
            a.confirm=Max(0,a.confirm-dt);a.delay=Max(0,a.delay-dt);a.hit=Max(0,a.hit-dt);a.trail=Max(0,a.trail-dt);
            if(a.heal>0 && (a.heal-=dt)<=0){a.hp=Min(100,a.hp+45);a.meds--;}
            if(V.Distance(a.p,centre)>radius || radius==0)Damage(a,dt*(radius==0?25:time<245?1.6f:6),null);
            if(a.hp<=0)continue;
            if(i==0)
            {
                a.vy-=15*dt;a.jump=Max(0,a.jump+a.vy*dt);
                if(a.jump==0)a.vy=0;
                Walk(a,input,dt,sprint);
                if(aim)a.angle=heading;
                if(attack)Attack(a,heading,aim);
                continue;
            }
            if(ai<.08f)continue;
            a.decide-=ai;if(a.decide<=0)Decide(i,a);
            if(a.seek>=0 && Take(a,a.seek)){a.seek=-1;a.decide=0;}
            var b=a.target>=0?units[a.target]:null;
            bool close=b!=null && b.hp>0 && V.Distance(a.p,b.p)<Reach[a.weapon]*.92f && Valley.Sight(a.p,b.p);
            if(close)Attack(a,Bearing(b.p-a.p),false);
            if(!close || V.Distance(a.p,centre)>radius)
                Walk(a,a.goal-a.p,ai,V.Distance(a.p,a.goal)>30);
        }
        if(ai>=.08f)ai=0;
    }
}
public sealed class Fingers
{
    public int Move=-1, Look=-1;
    public void Begin(int id,bool left)
    {
        if (left && Move<0) Move=id;
        if (!left && Look<0) Look=id;
    }
    public void End(int id)
    {
        if(id==Move) Move=-1;
        if(id==Look) Look=-1;
    }
    public void Clear() { Move=Look=-1; }
}

public static class Caps
{
    public static readonly int[] Rates={30,60,90,120};
    public static bool Supports(int cap,double hz)
    {
        if(cap==30) return true;
        // Android rounds down when the requested cadence cannot divide the active refresh.
        return Array.IndexOf(Rates,cap)>=0 && hz+.5>=cap && Math.Abs(hz/cap-Math.Round(hz/cap))<.01;
    }
}
