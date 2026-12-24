using System;
using System.Collections.Generic;
using V=System.Numerics.Vector2;
using static System.MathF;

public static class Valley
{
    public const int Edge=1000, Size=100, Count=20;
    public static readonly string[] Names={"Kesar Fort","Lotus Ford","Ochre Gate","Neem Bazaar","Copper Hill","Lake Farms","East Watch","Mango Grove","Dawn Court"};
    public static readonly V[] Sites={new V(-50,-50),new V(350,50),new V(-650,-650),new V(-450,350),new V(-750,750),new V(650,-550),new V(750,650),new V(-250,-550),new V(50,550)};
    public struct Prop
    {
        public V p,half;
        public int kind;
        public Prop(V pos,int type,float x,float z){p=pos;kind=type;half=new V(x,z);}
    }
    public static readonly List<Prop>[] Tiles=new List<Prop>[400];
    public static V Centre(int i)=>new V(i%20*100-950,i/20*100-950);
    public static int Tile(V p)=>Math.Clamp((int)((p.X+1000)/100),0,19)+20*Math.Clamp((int)((p.Y+1000)/100),0,19);
    public static bool Bridge(float z)=>Abs(z-400*Round(z/400))<=5;
    public static bool Ghat(V p)
    {
        float z=p.Y-400*Round(p.Y/400);
        return p.X>=173.15f && p.X<=190.15f && z>=12.5f && z<=35.5f;
    }
    public static bool Water(V p)=>Abs(p.X-200)<15 && !Bridge(p.Y);
    public static readonly V Well=new V(-780,750);
    public static float WellDistance(V p)=>Max(Abs(p.X-Well.X),Abs(p.Y-Well.Y));
    public static float Height(float x,float z)
    {
        float d=WellDistance(new V(x,z));
        if(d<=20)return Raw(Well.X,Well.Y)-Max(0,15-d)*.32f;
        return Raw(x,z);
    }
    static float Raw(float x,float z)
    {
        float bank=Abs(x-200);
        float h=17*Sin(x*.009f)*Cos(z*.008f)+8*Sin((x+z)*.017f)+2*Sin(z*.038f)*Cos(x*.037f);
        return (h+28)*Math.Clamp((bank-20)/150,0,1)-Math.Clamp((20-bank)*.32f,0,3);
    }
    public static float Ground(V p)
    {
        if(Abs(p.X-200)<20 && Bridge(p.Y)) return .25f;
        if(Ghat(p))return Height(174+Floor((p.X-173.15f)/1.7f)*1.7f,400*Round(p.Y/400)+24)+.06f;
        float wd=WellDistance(p);
        if(wd<15)return Raw(Well.X,Well.Y)-MathF.Floor((15-wd)/1.5f)*.48f;
        // Same diagonal and spacing as the terrain triangles.
        float x=Floor(p.X/5)*5,z=Floor(p.Y/5)*5,u=(p.X-x)/5,v=(p.Y-z)/5;
        float h=Height(x+5,z)*u+Height(x,z+5)*v;
        if(u+v<=1) h+=Height(x,z)*(1-u-v);
        else h=Height(x+5,z)*(1-v)+Height(x,z+5)*(1-u)+Height(x+5,z+5)*(u+v-1);
        return Max(h,-1.45f);
    }
    static Valley()
    {
        var rng=new Random(848);
        for(int i=0;i<400;i++)
        {
            var list=Tiles[i]=new List<Prop>();
            var c=Centre(i);
            int town=Array.IndexOf(Sites,c);
            if(town>=0)
            {
                // 6 open hall, 7 camp, 8 broken arch, 9 stepwell, 10 riverside terrace.
                void Add(float x,float z,int k,float w,float d)=>list.Add(new Prop(c+new V(x,z),k,w,d));
                if(town==4)Add(-30,0,9,15,15);
                foreach(int x in new[]{-1,1}) foreach(int z in new[]{-1,1})
                {
                    switch(town)
                    {
                        case 0:
                            Add(x*21,z*20,x==z?2:6,6,5); Add(x*36,z*34,3,5,5);
                            Add(x*40,z*19,4,1,12);Add(x*22,z*39,4,12,1);
                            break;
                        case 1:
                            Add(x*25,z*11,6,8,4);Add(x*34,z*34,1,5,5);
                            Add(x*11,z*23,7,4,4);break;
                        case 2:
                            Add(x*18,z*19,8,7,2);Add(x*33,z*29,8,5,2);
                            Add(x*23,z*36,5,2,2);break;
                        case 3:
                            Add(x*17,z*14,6,6,5);Add(x*17,z*29,6,6,5);
                            Add(x*36,z*22,1,6,8);break;
                        case 4:
                            if(x>0){Add(24,z*20,3,4,4);Add(37,z*9,7,4,4);}
                            Add(x*25,z*35,8,7,2);break;
                        case 5:
                            Add(x*37,z*29,1,5,5);Add(x*23,z*13,7,4,4);
                            Add(x*34,z*15,5,2,2);break;
                        case 6:
                            Add(x*25,z*25,3,4,4);Add(x*31,z*6,7,4,4);
                            Add(x*14,z*19,7,4,4);break;
                        case 7:
                            for(int j=0;j<4;j++)Add(x*(18+6*j),z*(12+j*6),0,.48f,.48f);
                            Add(x*18,z*31,6,6,4);break;
                        default:
                            Add(x*28,z*22,2,7,6);Add(x*15,z*12,8,5,2);
                            Add(x*13,z*35,3,4,4);break;
                    }
                    if(town!=4)Add(x*12,z*39,0,.48f,.48f);
                    if(town==0 || town==5 || town==1)Add(x*11,z*14,0,.48f,.48f);
                    if(town==0 || town==2)Add(x*33,z*9,0,.48f,.48f);
                }
            }
            else
            {
                if(c.X==150 && Bridge(c.Y-50))list.Add(new Prop(c+new V(32,-26),10,9,12));
                bool forest=i%5==1 || i%7==0;
                for(int j=0;j<(forest?33:9);j++)
                {
                    V p=c+new V(rng.Next(-43,44),rng.Next(-43,44));
                    if(Abs(p.X-200)<30 || Abs(p.X-c.X)<5 || Abs(p.Y-c.Y)<5) continue;
                    if(j==0 && i%3==0) list.Add(new Prop(p,1,5,4));
                    else if(j%6==1) list.Add(new Prop(p,5,1.6f,1.6f));
                    else list.Add(new Prop(p,0,.48f,.48f));
                }
            }
        }
    }
    public static bool Block(V p,float pad=.38f)
    {
        if(Abs(p.X)>Edge-pad || Abs(p.Y)>Edge-pad) return true;
        foreach(var o in Tiles[Tile(p)])
            {
                float x=Abs(p.X-o.p.X),z=Abs(p.Y-o.p.Y);
                if(o.kind==9 && Abs(x-13.7f)<.77f+pad && Abs(z-13.7f)<.77f+pad)return true;
                if(x>=o.half.X+pad || z>=o.half.Y+pad || o.kind>=9)continue;
                if(o.kind==6 && x<o.half.X-.55f-pad && (z<o.half.Y-.48f-pad || x<1.65f-pad))continue;
                if(o.kind==8 && x<o.half.X-1.55f-pad)continue;
                return true;
            }
        return false;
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
        centre=Valley.Sites[rng.Next(2)];
        units=new Agent[alive=1+Math.Clamp(rivals,1,50)];
        for(int i=0;i<units.Length;i++)
        {
            var loc=Valley.Sites[(site+i)%Valley.Sites.Length];
            V p=loc+new V(0,i==0?-9:i<9?8:34);
            if(i==1)p=Valley.Sites[site]+new V(0,100);
            if(i>=9)
            {
                int tile=(i*37)%400;
                while(Array.IndexOf(Valley.Sites,Valley.Centre(tile))>=0)tile=(tile+1)%400;
                p=Valley.Centre(tile);
            }
            units[i]=new Agent{p=p,goal=p,weapon=i%6,decide=i*.019f};
        }
        for(int i=0;i<400;i++)
        {
            V p=Valley.Centre(i);
            loot.Add(new Drop(p,rng.Next(15),Grade()));
            if(Array.IndexOf(Valley.Sites,p)>=0)
                for(int k=0;k<15;k++) loot.Add(new Drop(p+new V((k%3-1)*6,(k/3-2)*6),k,Grade()));
        }
        foreach(var tile in Valley.Tiles)foreach(var o in tile)
            if(o.kind==6 || o.kind==8 || o.kind==9)loot.Add(new Drop(o.p,rng.Next(6,15),2));
        loot.Add(new Drop(Hero.p+new V(0,1),6,1));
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
            a.goal=centre;
        else if(a.target>=0)
        {
            if(a.spare>=0 && ((near>7 && a.weapon<6 && a.spare>=6) || (near<3 && a.weapon>=6 && a.spare<6))) a.Swap();
            a.goal=units[a.target].p;
        }
        else
        {
            if(time<38 && (a.spare<0 || a.armour<0))a.seek=Nearby(a,62);
            a.goal=a.seek>=0?loot[a.seek].p:centre+Dir(i*2.4f+time*.02f)*Min(90,radius*.4f);
        }
    }
    void Walk(Agent a,V input,float dt,bool sprint)
    {
        float length=input.Length(); if(length>1)input/=length;
        a.running=sprint && length>.1f && !a.low && a.energy>1 && a.heal<=0;
        a.energy=Math.Clamp(a.energy+dt*(a.running?-8:6),0,100);
        float speed=(a.running?8.5f:a.low?2.3f:5.4f)*(Valley.Water(a.p)?.53f:1);
        V move=input*(speed*dt),old=a.p;
        if(!Valley.Block(old+move))a.p+=move;
        else if(a!=Hero)
        {
            float angle=Bearing(move);
            int sign=((int)(a.stuck/3)%2==0?1:-1);
            for(int k=1;k<=5;k++)
            {
                V q=old+Dir(angle+k*.44f*sign)*speed*dt;
                if(!Valley.Block(q)){a.p=q;break;}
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
