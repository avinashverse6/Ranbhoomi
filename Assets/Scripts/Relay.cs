using System;

// Shared by the player and host-side regression tests. X,Z are metres.
public sealed class Relay
{
    public static readonly int[,] Route = {{0,-3},{10,0},{9,10},{-9,10},{-10,0},{0,-11}};
    public static readonly int[,] Cover = {{-5,-5},{5,-5},{-5,5},{5,5}};
    public float X, Z, Left, Travel;
    public int Next;
    public bool Won => Next == Route.GetLength(0);
    public bool Over => Won || Left <= 0;
    public float TargetX => Route[Math.Min(Next,Route.GetLength(0)-1),0];
    public float TargetZ => Route[Math.Min(Next,Route.GetLength(0)-1),1];
    public Relay() { Reset(); }
    public void Reset() { X=0; Z=-11; Next=0; Left=35; Travel=0; }
    public static bool Blocked(float x,float z,float radius)
    {
        if (Math.Abs(x)>14-radius || Math.Abs(z)>14-radius) return true;
        for(int i=0;i<Cover.GetLength(0);i++)
            if(Math.Abs(x-Cover[i,0])<1.6f+radius && Math.Abs(z-Cover[i,1])<1+radius)
                return true;
        return false;
    }
    public void Tick(float side,float forward,float yaw,float dt)
    {
        if(Over || dt<=0) return;
        Left=Math.Max(0,Left-dt);
        if(Over) return;
        float sin=(float)Math.Sin(yaw), cos=(float)Math.Cos(yaw);
        float scale=5.8f*Math.Min(dt,.075f)/Math.Max(1f,(float)Math.Sqrt(side*side+forward*forward));
        float x=X+(side*cos+forward*sin)*scale, z=Z+(forward*cos-side*sin)*scale;
        float oldX=X, oldZ=Z;
        if(!Blocked(x,Z,.38f)) X=x;
        if(!Blocked(X,z,.38f)) Z=z;
        Travel+=(float)Math.Sqrt((X-oldX)*(X-oldX)+(Z-oldZ)*(Z-oldZ));
        float dx=X-TargetX,dz=Z-TargetZ;
        if(dx*dx+dz*dz<1.65f) Next++;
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
