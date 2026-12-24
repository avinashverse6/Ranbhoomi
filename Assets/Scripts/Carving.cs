using V=System.Numerics.Vector2;
using System.IO;
using UnityEngine;
using System.Collections.Generic;

// Flat-shaded solids share a single vertex-colour material, including the fort.
public sealed class Carving
{
    readonly List<Vector3> points=new List<Vector3>();
    readonly List<Color32> paint=new List<Color32>();
    readonly List<int> faces=new List<int>();
    void Tri(Vector3 a, Vector3 b, Vector3 c, Color32 tint)
    {
        int n=points.Count;
        points.Add(a); points.Add(b); points.Add(c);
        for(int i=0;i<3;i++){ paint.Add(tint); faces.Add(n+i); }
    }
    public void Form(float x,float y,float z,float width,float height,float depth,int rgb,
                     int sides=8,float taper=1)
    {
        var tint=new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,surface);
        var low=new Vector3(x,y,z);
        var high=low+Vector3.up*height;
        float step=2*Mathf.PI/sides;
        float radius=sides==4 ? .70710678f : .5f;
        for(int i=0;i<sides;i++)
        {
            float a=(i+.5f)*step,b=a+step;
            var u=new Vector3(width*Mathf.Sin(a),0,depth*Mathf.Cos(a))*radius;
            var v=new Vector3(width*Mathf.Sin(b),0,depth*Mathf.Cos(b))*radius;
            Tri(low+u,low+v,high+u*taper,tint);
            Tri(low+v,high+v*taper,high+u*taper,tint);
            Tri(high,high+u*taper,high+v*taper,tint);
            Tri(low,low+v,low+u,tint);
        }
    }
    byte surface=255;
    Color32 Dye(int c)=>new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,surface);
    public static Transform Node(Transform root,string name)
    {
        Transform t=new GameObject(name).transform;t.SetParent(root,false);return t;
    }
    public static Mesh Holder(Transform root,Material mat)
    {
        var m=new Mesh();
        root.gameObject.AddComponent<MeshFilter>().sharedMesh=m;
        root.gameObject.AddComponent<MeshRenderer>().sharedMaterial=mat;
        return m;
    }
    public void Flush(Mesh m)
    {
        m.Clear();
        m.SetVertices(points);m.SetColors(paint);m.SetTriangles(faces,0);m.RecalculateNormals();
        points.Clear();paint.Clear();faces.Clear();surface=255;
    }
    public static Vector3 Pos(V p)=>new Vector3(p.X,Valley.Ground(p),p.Y);
    static Vector3 Land(float x,float z)=>new Vector3(x,Valley.Height(x,z),z);
    void Grove(float x,float y,float z,System.Random rng)
    {
        surface=170;Form(x,y-1,z,.91f,7,.84f,0xb39069,7,.32f);
        surface=255;
        for(int i=0;i<7;i++)
        {
            float a=i*2.4f,bx=x+Mathf.Cos(a)*2,bz=z+Mathf.Sin(a)*2;
            float h=y+4+rng.Next(4);
            var stem=new Vector3(x,y+2,z);var tip=new Vector3(bx,h,bz);
            Tri(stem+Vector3.left*.22f,stem+Vector3.right*.22f,tip,Dye(0x543726));
            Tri(stem+Vector3.forward*.22f,stem-Vector3.forward*.22f,tip,Dye(0x473521));
            Form(bx,h-.5f,bz,3.9f,1.65f,3.7f,i%2==0?0x5b702c:0x455c31,7,.45f);
            for(int j=0;j<10;j++)
            {
                Vector3 leaf=tip+new Vector3(rng.Next(-19,20)*.1f,rng.Next(-9,9)*.1f,rng.Next(-19,20)*.1f);
                Tri(leaf,leaf+Vector3.up*.74f,leaf+new Vector3(Mathf.Sin(j),-.56f,Mathf.Cos(j)),Dye(j%2==0?0x819143:0x495724));
            }
        }
    }
    void House(Valley.Prop o,float y)
    {
        float x=o.p.X,z=o.p.Y,w=o.half.X*2,d=o.half.Y*2;
        bool tower=o.kind==3;
        int style=(int)Mathf.Abs(x*3+z*7)%5;
        float h=o.kind==4?3.3f:tower?13:o.kind==2?8:3.6f+style*.46f;
        surface=85;
        Form(x,y-4,z,w,h+4,d,o.kind==1?0xffd4a0:0xd79b78,tower?12:4);
        surface=255;
        Form(x,y+h,z,w+.53f,.31f,d+.53f,0xc9915a,tower?12:4);
        if(o.kind==4)
        {
            int n=(int)Mathf.Max(w,d);
            for(int j=0;j<n;j+=2)
                Form(x+(w>d?j-w*.5f+.5f:0),y+h+.29f,z+(w>d?0:j-d*.5f+.5f),1,.82f,1,0xd79662,4,.78f);
            return;
        }
        if(tower)
        {
            for(int j=0;j<8;j++)
                Form(x+Mathf.Sin(j*.7854f)*3,y+h,z+Mathf.Cos(j*.7854f)*3,.48f,3.6f,.48f,0xd8a26d);
            Form(x,y+h+3.6f,z,9,.42f,9,0xf1cd8a,12);
            Form(x,y+h+4,z,8,2.2f,8,0xa14829,12,.72f);
            Form(x,y+h+6.2f,z,5.8f,2,5.8f,0xc76738,12,.09f);
            return;
        }
        surface=170;
        Form(x,y+h+.32f,z,w+1,o.kind==2?.6f:1.9f,d+1,style%2==0?0xc07650:0xe3bd85,4,.42f);
        if(o.kind==2)
        {
            surface=255;
            Form(x,y+h+.83f,z,5,1,5,0xe9b076,12,.93f);
            Form(x,y+h+1.82f,z,4.7f,1.4f,4.7f,0xd98b58,12,.36f);
            Form(x,y+h+3.21f,z,1.81f,1.3f,1.81f,0xfbc679,10,.08f);
            for(int j=-4;j<=4;j+=2)
            {
                Form(x+j,y+4.66f,z-d*.5f,1.28f,1.7f,.17f,0x38201b,4);
                Form(x+j,y+4.51f,z-d*.5f,1.67f,.21f,.7f,0xfbd396,4);
                Form(x+j,y+6.39f,z-d*.5f,1.7f,.19f,.97f,0xfbd396,4);
            }
        }
        if(o.kind==6 || style%2==0)
        {
            surface=255;
            for(int j=0;j<9;j++)
                Form(x-4+j,y+2.88f,z-d*.5f-1,1,.15f,2.15f,j%2==0?0xd76235:0xffc47e,4);
        }
        for(int side=-1;side<=1;side+=2)
        {
            float front=z+side*(d*.5f+.04f);
            Form(x,y-1,front,1.8f,4,.13f,0x553527,4);
            Form(x,y+3,front,5,.16f,1.35f,0xa5633c,4);
            for(int j=-1;j<=1;j+=2)
            {
                Form(x+j*w*.31f,y+1,front,1.32f,1.54f,.16f,0x342826,4);
                Form(x+j*w*.31f,y+.91f,front,1.55f,.13f,.5f,0xe9ad76,4);
                Form(x+side*(w*.5f+.04f),y+1,z+j*2,.16f,1.54f,1.32f,0x352724,4);
            }
        }
    }
    public void Build(int index,Mesh m)
    {
        var c=Valley.Centre(index);var rng=new System.Random(137+index);
        surface=0;
        for(int i=-50;i<50;i+=5)for(int j=-50;j<50;j+=5)
        {
            float x=c.X+i,z=c.Y+j;
            bool road=(i==0 || j==0) && (index%4==0 || Valley.Tiles[index].Count>=16);
            var tint=Dye(road?0xffd49b:0xd4dfae);
            Tri(Land(x,z),Land(x,z+5),Land(x+5,z),tint);
            Tri(Land(x+5,z),Land(x,z+5),Land(x+5,z+5),tint);
        }
        if(c.X==150 || c.X==250)
        {
            surface=255;
            Form(c.X==150?192.5f:207.5f,-1.25f,c.Y,15,.05f,100,0x42838a,4);
            if(c.X==250 && Valley.Bridge(c.Y-50))
            {
                surface=170;Form(200,-.38f,c.Y-50,40,.6f,10,0xc98852,4);
                for(int j=-18;j<20;j+=3)for(int k=-1;k<=1;k+=2)
                    Form(200+j,-1.7f,c.Y-50+k*4.8f,.4f,2.65f,.4f,0x89553a,6);
            }
        }
        foreach(var o in Valley.Tiles[index])
        {
            float y=Valley.Ground(o.p);
            if(o.kind==0)Grove(o.p.X,y,o.p.Y,rng);
            else if(o.kind==5){surface=85;Form(o.p.X,y-1,o.p.Y,3.4f,3,3.4f,0xab9b86,7,.59f);}
            else House(o,y);
        }
        surface=255;
        bool farm=index%4==0;
        for(int k=0;k<(farm?580:160);k++)
        {
            V p=c+(farm?new V(k%29*1.2f-34,k/29-27):new V(rng.Next(-47,48),rng.Next(-47,48)));
            if(Valley.Water(p) || Valley.Block(p))continue;
            Vector3 a=Pos(p);
            for(int j=0;j<3;j++)
                Tri(a,a+new Vector3(.11f*j,.41f+j*.15f,-.18f),a+new Vector3(.2f-j*.12f,0,.16f),Dye(farm?0xc19e43:0x77823e));
        }
        Flush(m);
    }
    public static Mesh Skin(string name,Transform[] bones)
    {
        using var reader=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>(name).bytes));
        int n=reader.ReadInt32(),count=reader.ReadInt32()*3;
        var verts=new Vector3[n];var colors=new Color32[n];var weights=new BoneWeight[n];
        var bind=new Matrix4x4[9];var indices=new int[count];
        for(int i=0;i<9;i++)bind[i]=bones[i].worldToLocalMatrix*bones[0].localToWorldMatrix;
        for(int i=0;i<n;i++)
        {
            verts[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
            int c=reader.ReadInt32();colors[i]=new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,255);
            int a=reader.ReadByte(),b=reader.ReadByte();float w=reader.ReadSingle();
            weights[i]=new BoneWeight{boneIndex0=w>=.5f?a:b,boneIndex1=w>=.5f?b:a,weight0=Mathf.Max(w,1-w),weight1=Mathf.Min(w,1-w)};
        }
        for(int j=0;j<count;j++)indices[j]=reader.ReadUInt16();
        var mesh=new Mesh{name=name,vertices=verts,colors32=colors,triangles=indices,bindposes=bind,boneWeights=weights};
        mesh.RecalculateNormals();return mesh;
    }
    public class Guard
    {
        public readonly Transform[] bones=new Transform[9];
        public Transform Root=>bones[0];
        public SkinnedMeshRenderer skin;
        public Transform tool,shadow,trace;
        public MeshFilter held;
        public float last,blend,duck;
        public Guard(Transform parent,Material mat,Carving art)
        {
            bones[0]=Node(parent,"Rider");
            for(int i=1;i<=8;i++)
            {
                int s=i%2==1?-1:1;
                bones[i]=Node(i<5?Root:bones[i-4],"Joint");
                bones[i].position=i<=2?new Vector3(s*.118f,.932f,-.014f):i<=4?new Vector3(s*.18f,1.44f,-.011f):
                    i<=6?new Vector3(s*.169f,.485f,.007f):new Vector3(s*.335f,1.25f,-.013f);
            }
            skin=Root.gameObject.AddComponent<SkinnedMeshRenderer>();
            skin.bones=bones;skin.rootBone=Root;skin.sharedMaterial=mat;
            tool=Node(bones[8],"Equipped");tool.localPosition=new Vector3(.15f,-.2f,.22f);
            held=tool.gameObject.AddComponent<MeshFilter>();tool.gameObject.AddComponent<MeshRenderer>().sharedMaterial=mat;
            shadow=Node(parent,"Shade");art.Form(0,0,0,.92f,.012f,.55f,0x463e2c,12);art.Flush(Holder(shadow,mat));
            trace=Node(parent,"Trail");art.Form(0,0,0,.042f,1,.042f,0xffdd71,5);art.Flush(Holder(trace,mat));
        }
        public void Pose(Battle.Agent a,Mesh lod,Mesh prop,float dt)
        {
            if(skin.sharedMesh!=lod){skin.sharedMesh=lod;skin.localBounds=new Bounds(Vector3.up,Vector3.one*3);}
            held.sharedMesh=prop;
            float smooth=1-Mathf.Exp(-14*dt);
            blend=Mathf.Lerp(blend,Mathf.Clamp01((a.step-last)/Mathf.Max(.001f,dt*4)),smooth);last=a.step;
            duck=Mathf.Lerp(duck,a.low?1:0,smooth);
            float phase=a.step*2.35f,stride=Mathf.Sin(phase)*blend;
            float swing=Mathf.Sin(Mathf.PI*Mathf.Clamp01((Battle.Cadence[a.weapon]-a.delay)/.32f));
            Vector3 p=Pos(a.p);
            shadow.position=p+Vector3.up*.03f;
            Root.position=p+Vector3.up*(.025f+a.jump-.32f*duck+.045f*Mathf.Abs(stride));
            Root.rotation=Quaternion.Slerp(Root.rotation,Quaternion.Euler(6*blend+duck*12-a.hit*40,a.angle*Mathf.Rad2Deg-25*swing,0),smooth);
            for(int i=1;i<=4;i++)
            {
                int s=i%2==1?-1:1;
                float walk=stride*s*34;
                float bend=i<3?walk-46*duck-24*a.jump:-walk*.7f-(i==4?64*swing:0)-(a.weapon>=6?44:7);
                bones[i].localRotation=Quaternion.Euler(bend,0,s*(i<=2?-6:-28));
                bones[i+4].localRotation=Quaternion.Euler(i<=2?Mathf.Max(0,walk)*.86f+duck*82+44*a.jump:-19-14*blend,0,0);
            }
            trace.gameObject.SetActive(a.trail>0);
            if(a.trail>0)
            {
                Vector3 from=tool.position,to=Pos(a.shot)+Vector3.up;
                Vector3 d=to-from;trace.position=from+d*(1-a.trail/.18f);
                trace.up=d.normalized;trace.localScale=new Vector3(1,Mathf.Min(1.4f,d.magnitude*.4f),1);
            }
        }
    }
    public Mesh Relic(int i)
    {
        var mesh=new Mesh();
        if(i<6 || i==9)
        {
            Form(0,-.1f,0,.06f,.47f,.06f,0x703b27);
            Form(0,.3f,0,.24f,.05f,.082f,0xe3b751);
            Form(0,.35f,0,i==4?.27f:i==5?.33f:.12f,i==2?.22f:i==4?.24f:i==3?1.23f:.61f,.078f,0xbed6da,6,i==1?1.17f:.23f);
        }
        else if(i<10)
        {
            for(int k=0;k<22;k++)
            {
                float a=k*Mathf.PI/11;
                if(i!=8 && k>11)continue;
                Form(.27f*Mathf.Sin(a),.48f*Mathf.Cos(a),0,.095f,.152f,.06f,0xe4ad58);
            }
            if(i==7)Form(0,-.4f,0,.075f,.8f,.07f,0x7e4228);
        }
        else
        {
            Form(0,0,0,.44f,.38f,.42f,i==14?0x25987d:0x674c37,8,.72f);
            Form(0,.39f,0,.36f,.066f,.34f,0xf7cd6a);
        }
        Flush(mesh);return mesh;
    }
}
