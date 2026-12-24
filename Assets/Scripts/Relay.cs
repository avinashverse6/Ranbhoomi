using System;

// Metres in the horizontal plane. No Unity dependencies in the simulation.
public sealed class Battle
{
    public sealed class Fighter
    {
        public float x,z,hp=100,walk,delay,hit,angle;
        public int kills;
        public float Range(float a,float b) => (float)Math.Sqrt((a-x)*(a-x)+(b-z)*(b-z));
    }
    public sealed class Cache { public float x,z; public bool live; }
    public readonly Fighter[] units=new Fighter[6];
    public readonly Cache[] loot=new Cache[10];
    public static readonly int[,] Cover={{-5,-5},{5,-5},{-5,5},{5,5}};
    public Fighter Hero=>units[0];
    public float time,radius;
    public int alive;
    public bool Won=>alive==1 && Hero.hp>0;
    public bool Over=>alive<=1 || Hero.hp<=0;
    public Battle(){ Reset(); }
    public void Reset()
    {
        time=0; radius=14; alive=6;
        for(int i=0;i<6;i++)
        {
            double a=i*Math.PI/3;
            units[i]=new Fighter{x=10*(float)Math.Sin(a),z=-10*(float)Math.Cos(a)};
            loot[i]=new Cache();
        }
        for(int i=6;i<10;i++)
            loot[i]=new Cache{live=true,x=i%2==0?-3:3,z=i<8?-8:8};
    }
    public static bool Blocked(float x,float z,float r)
    {
        if(Math.Abs(x)>14-r || Math.Abs(z)>14-r || (Math.Abs(x)>12.5f-r && Math.Abs(z)>12.5f-r)) return true;
        for(int i=0;i<4;i++)
            if(Math.Abs(x-Cover[i,0])<1.65f+r && Math.Abs(z-Cover[i,1])<1.05f+r) return true;
        return false;
    }
    public static bool Visible(Fighter a,Fighter b)
    {
        for(int j=1;j<12;j++)
            if(Blocked(a.x+(b.x-a.x)*j/12,a.z+(b.z-a.z)*j/12,.05f)) return false;
        return true;
    }
    bool Free(Fighter a,float x,float z)
    {
        if(Blocked(x,z,.34f)) return false;
        foreach(var b in units) if(a!=b && b.hp>0 && b.Range(x,z)<.74f) return false;
        return true;
    }
    void Move(Fighter a,float dx,float dz,float step)
    {
        float s=step/Math.Max(1,(float)Math.Sqrt(dx*dx+dz*dz));
        float x=a.x,z=a.z;
        if(Free(a,x+s*dx,z)) a.x+=s*dx;
        if(Free(a,a.x,z+s*dz)) a.z+=s*dz;
        float moved=a.Range(x,z);
        if(moved>.0001f && a.delay<.43f) a.angle=(float)Math.Atan2(a.x-x,a.z-z);
        a.walk+=moved;
    }
    void Damage(int index,float amount,Fighter attacker)
    {
        var b=units[index];
        b.hp=Math.Max(0,b.hp-amount);
        if(attacker!=null) b.hit=.24f;
        if(b.hp>0) return;
        alive--;
        if(attacker!=null) attacker.kills++;
        loot[index]=new Cache{x=b.x,z=b.z,live=true};
    }
    public void Tick(float side,float forward,float yaw,bool strike,float dt)
    {
        if(Over || dt<=0) return;
        dt=Math.Min(dt,.075f);
        time+=dt; radius=Math.Max(0,14-Math.Max(0,time-4)*.32f);
        for(int i=0;i<6 && !Over;i++)
        {
            var a=units[i];
            if(a.hp<=0) continue;
            a.delay=Math.Max(0,a.delay-dt); a.hit=Math.Max(0,a.hit-dt);
            if(a.Range(0,0)>radius || radius==0) Damage(i,dt*(radius==0?25:9),null);
            if(a.hp<=0) continue;
            foreach(var bag in loot)
                if(bag.live && a.hp<=85 && a.Range(bag.x,bag.z)<1)
                { bag.live=false; a.hp=Math.Min(100,a.hp+32); break; }
            if(i==0)
            {
                float c=(float)Math.Cos(yaw),s=(float)Math.Sin(yaw);
                Move(a,side*c+forward*s,forward*c-side*s,dt*4.6f);
            }
            int target=-1;
            float near=100;
            for(int j=0;j<6;j++)
            {
                var b=units[j];
                if(i==j || b.hp<=0) continue;
                float d=a.Range(b.x,b.z);
                if(d<near && (d>2.3f || Visible(a,b))) { near=d; target=j; }
            }
            if(target<0) continue;
            var enemy=units[target];
            if(i!=0)
            {
                float x=enemy.x,z=enemy.z;
                if(a.Range(0,0)>radius-.6f){ x=0; z=0; }
                else if(near>5 && time<9+i*1.6f)
                {
                    double patrol=i*Math.PI/3+time*.105;
                    x=9*(float)Math.Sin(patrol); z=-9*(float)Math.Cos(patrol);
                }
                else if(near<2.2f && a.delay>.51f)
                {
                    x=a.x+(a.z-enemy.z)*.62f+(a.x-enemy.x)*.7f;
                    z=a.z-(a.x-enemy.x)*.62f+(a.z-enemy.z)*.7f;
                }
                else if(near<1.48f){ x=a.x; z=a.z; }
                else if(a.hp<55)
                    foreach(var bag in loot)
                        if(bag.live && a.Range(bag.x,bag.z)<4 && near>2){ x=bag.x; z=bag.z; break; }
                // Route around the first obstructing rectangle using its near corner.
                for(int k=0;k<4;k++)
                {
                    float cx=Cover[k,0],cz=Cover[k,1];
                    for(int n=1;n<=32;n++)
                    {
                        float px=a.x+(x-a.x)*n/32,pz=a.z+(z-a.z)*n/32;
                        if(Math.Abs(px-cx)>=2 || Math.Abs(pz-cz)>=1.4f) continue;
                        if(Math.Abs(a.x-cx)>=2)
                        { x=cx+Math.Sign(a.x-cx)*2.25f; z=cz+(a.z+z>=2*cz?1.7f:-1.7f); }
                        else
                        { z=cz+Math.Sign(a.z-cz)*1.7f; x=cx+(a.x+x>=2*cx?2.25f:-2.25f); }
                        break;
                    }
                }
                Move(a,x-a.x,z-a.z,dt*(2.05f+i*.11f));
            }
            if((i!=0 || strike) && a.delay<=0 && a.Range(enemy.x,enemy.z)<=(i==0?2.25f:1.8f) && Visible(a,enemy))
            {
                a.angle=(float)Math.Atan2(enemy.x-a.x,enemy.z-a.z);
                a.delay=i==0?.61f:.94f;
                Damage(target,i==0?23:11,a);
            }
            else if(i==0 && strike && a.delay<=0){ a.angle=yaw; a.delay=.61f; }
        }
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
