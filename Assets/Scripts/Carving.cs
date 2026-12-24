using V=System.Numerics.Vector2;
using System.IO;
using UnityEngine;
using System.Collections.Generic;

// Flat-shaded solids share a single vertex-colour material, including the fort.
public sealed class Carving
{
    readonly List<Vector3> points=new List<Vector3>();
    readonly List<Color32> paint=new List<Color32>();
    readonly List<Vector2> uv=new List<Vector2>();
    readonly List<int> faces=new List<int>();
    void Tri(Vector3 a, Vector3 b, Vector3 c, Color32 tint)
    {
        int n=points.Count;
        points.Add(a); points.Add(b); points.Add(c);
        for(int i=0;i<3;i++){ uv.Add(Vector2.zero); paint.Add(tint); faces.Add(n+i); }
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
    public static Mesh Holder(Transform root,Material mat,Material landscape=null,Material leaves=null)
    {
        var m=new Mesh();
        root.gameObject.AddComponent<MeshFilter>().sharedMesh=m;
        var renderer=root.gameObject.AddComponent<MeshRenderer>();
        if(landscape==null)renderer.sharedMaterial=mat;
        else renderer.sharedMaterials=new[]{mat,landscape,leaves};
        return m;
    }
    readonly List<int> land=new List<int>(),stone=new List<int>(),green=new List<int>();
    public void Flush(Mesh m,bool district=false)
    {
        m.Clear();
        m.SetVertices(points);m.SetUVs(0,uv);uv.Clear();m.SetColors(paint);if(district)
        {
            land.Clear();stone.Clear();green.Clear();
            foreach(int j in faces)
            {
                byte tag=paint[j].a;
                if(tag==0 || tag==244)land.Add(j);
                else if(tag==16 || tag==28 || tag==44 || tag==30 || tag==55)green.Add(j);
                else stone.Add(j);
            }
            m.subMeshCount=3;m.SetTriangles(stone,0);m.SetTriangles(land,1);m.SetTriangles(green,2);
        }
        else m.SetTriangles(faces,0);
        m.RecalculateNormals();
        points.Clear();paint.Clear();faces.Clear();surface=255;
    }
    public static Vector3 Pos(V p)=>new Vector3(p.X,Valley.Ground(p),p.Y);
    static Vector3 Land(float x,float z)=>new Vector3(x,Valley.Height(x,z),z);
    // Compressed in authoring, loaded once. UVs are in glTF top-left convention.
    readonly Vector3[][] samples=new Vector3[4][];
    readonly Vector2[][] coords=new Vector2[4][];
    void Stamp(int part,Vector3 anchor,float scale,float angle,byte tag,int tint)
    {
        if(samples[0]==null)
        {
            using var stream=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>("Grove").bytes));
            for(int k=0;k<4;k++)
            {
                int count=stream.ReadInt32();samples[k]=new Vector3[count];coords[k]=new Vector2[count];
                for(int j=0;j<count;j++)
                {
                    samples[k][j]=new Vector3(stream.ReadSingle(),stream.ReadSingle(),stream.ReadSingle());
                    coords[k][j]=new Vector2(stream.ReadSingle(),1-stream.ReadSingle());
                }
            }
        }
        surface=tag;
        var dye=Dye(tint);
        float c=Mathf.Cos(angle),s=Mathf.Sin(angle);
        for(int j=0;j<samples[part].Length;j++)
        {
            Vector3 p=samples[part][j];
            if(part==1)
            {
                int start=j-j%6;
                var mid=(samples[1][start]+samples[1][start+2])*.5f;
                // Compact foliage towards the simplified branch scaffold.
                p=Vector3.up*2.48f+(mid-Vector3.up*2.48f)*.72f+(p-mid)*.74f;
            }
            faces.Add(points.Count);uv.Add(coords[part][j]);paint.Add(dye);
            points.Add(anchor+new Vector3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)*scale);
        }
    }
    void Landmark(Valley.Prop o,float y)
    {
        float x=o.p.X,z=o.p.Y,a=o.half.X,b=o.half.Y;
        surface=85;
        if(o.kind==9)
        {
            // Each ring sits at the upper edge of the sloping terrain underneath.
            float lip=Valley.Height(x+15,z);
            for(int k=0;k<10;k++)
            {
                float r=15-1.5f*k,h=lip-k*.48f;
                foreach(int s in new[]{1,-1})
                {
                    Form(x+s*(r-.75f),h-.58f,z,1.5f,.61f,2*r,0xe6bb92,4);
                    if(k<9)Form(x,h-.58f,z+s*(r-.75f),2*r-3,.61f,1.5f,0xd8a87a,4);
                }
            }
            surface=244;Form(x,lip-4.35f,z,2.98f,.08f,2.98f,0x469491,4);
            surface=85;
            for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2)
            {
                float xx=x+13.7f*i,zz=z+13.7f*j;
                Form(xx,lip,zz,1.55f,.57f,1.55f,0xeecc8a,4);
                Form(xx,lip+.57f,zz,.72f,3.2f,.72f,0xb57941,8,.72f);
                Form(xx,lip+3.77f,zz,1.38f,.32f,1.38f,0xe6bd7a,4);
                Form(xx,lip+4.09f,zz,1.59f,1.15f,1.59f,0xb05c35,8,.09f);
            }
            return;
        }
        if(o.kind==10)
        {
            for(int j=0;j<10;j++)
            {
                float xx=x-8+j*1.7f;
                float top=Valley.Height(xx,z);
                Form(xx,top-2.83f,z,1.71f,2.89f,23,0xd8b08a,4);
            }
            return;
        }
        if(o.kind==8)
        {
            foreach(int s in new[]{1,-1})
            {
                float xx=x+s*(a-.76f);
                Form(xx,y-3,z,1.53f,8,2*b,0xb78b5c,4);
                for(int j=0;j<4;j++)
                    Form(xx-s*j*.38f,y+5+j*.38f,z,1.91f,.41f,2*b+.33f,0xebb675,4);
            }
            Form(x,y+6.51f,z,2*a+.5f,.88f,2*b,0xc39864,4);
            Form(x-a*.43f,y+7.34f,z,a,.59f,2*b,0x916b54,4);
            return;
        }
        if(o.kind==7)
        {
            surface=201;
            Form(x,y-2.6f,z,2*a,4.3f,2*b,0xae6041,4,.88f);
            Form(x,y+1.67f,z,2*a+.6f,2.6f,2*b+.6f,0xf8ce86,4,.11f);
            surface=170;Form(x,y+4.22f,z,.18f,1.35f,.18f,0x986442);
            surface=201;Tri(new Vector3(x,y+5.57f,z),new Vector3(x+2,y+5.4f,z),new Vector3(x,y+4.74f,z),Dye(0xbb3617));
            return;
        }
        // A two-door caravan hall. Collision and door width live in Valley.Block.
        foreach(int sign in new[]{1,-1})
        {
            surface=115;
            Form(x+sign*(a-.275f),y-3,z,.55f,8.5f,b*2,0xffdfaa,4);
            foreach(int t in new[]{1,-1})
            {
                float xx=x+t*(a+1.65f)/2,zz=z+sign*(b-.24f);
                Form(xx,y-3,zz,a-1.65f,8.5f,.48f,0xe7b07e,4);
                surface=170;
                Form(x+t*1.72f,y-2,zz,.19f,6,.81f,0xa76635,4);
                Form(xx,y+1.56f,zz,1.51f,1.69f,.67f,0x553623,4);
                surface=115;
            }
            Form(x,y+4,z+sign*(b-.24f),3.44f,1.51f,.52f,0xe7bd85,4);
            surface=170;
            Form(x,y+3.89f,z+sign*b,4.54f,.24f,1.15f,0xcd9963,4);
        }
        Form(x,y+5.48f,z,a*2+1,.32f,b*2+1,0x805332,4);
        surface=201;
        Form(x,y+5.78f,z,a*2+1,1.98f,b*2+1,0x9c4c31,4,.56f);
        for(int j=-4;j<=4;j++)Form(x+j,y+3.75f,z-b-1,.99f,.15f,2.37f,j%2==0?0xc24924:0xffde9f,4);
    }
    void Leaves(Vector3 basePos,float w,float h,float angle,byte kind,int color,int planes)
    {
        surface=kind;
        Color32 tint=Dye(color);
        for(int j=0;j<planes;j++)
        {
            float a=angle+j*Mathf.PI/planes;
            Vector3 side=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a))*w*.5f;
            Vector3 left=basePos-side,right=basePos+side,up=Vector3.up*h;
            int n=points.Count;
            Tri(left,right,right+up,tint);Tri(left,right+up,left+up,tint);
            uv[n]=uv[n+3]=Vector2.zero;uv[n+1]=new Vector2(1,0);
            uv[n+2]=uv[n+4]=new Vector2(1,1);uv[n+5]=new Vector2(0,1);
        }
    }
    void Grove(float x,float y,float z,System.Random rng)
    {
        float h=7.7f+rng.Next(6);
        surface=170;
        Form(x,y-1,z,.75f,h*.49f,.8f,0xa98165,7,.58f);
        Leaves(new Vector3(x,y-h*.105f,z),h,h,rng.Next(12),16,0xf0ffe1,3);
    }
    void House(Valley.Prop o,float y)
    {
        float x=o.p.X,z=o.p.Y,w=o.half.X*2,d=o.half.Y*2;
        bool tower=o.kind==3;
        int style=(int)Mathf.Abs(x*3+z*7)%5;
        float h=o.kind==4?3.3f:tower?13:o.kind==2?8:3.6f+style*.46f;
        surface=(byte)(o.kind==1?115:85);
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
            if(Valley.WellDistance(new V(x+2.5f,z+2.5f))<15)continue;
            if(x>=175 && x<190 && Mathf.Abs(z+2.5f-400*Mathf.RoundToInt((z+2.5f)/400))>=15 &&
                Mathf.Abs(z+2.5f-400*Mathf.RoundToInt((z+2.5f)/400))<35 && z+2.5f>400*Mathf.RoundToInt((z+2.5f)/400))continue;
            bool road=(i==0 || j==0) && (index%4==0 || Valley.Tiles[index].Count>=16);
            var tint=Dye(road?0xffd49b:0xd4dfae);
            Tri(Land(x,z),Land(x,z+5),Land(x+5,z),tint);
            Tri(Land(x+5,z),Land(x,z+5),Land(x+5,z+5),tint);
        }
        if(c.X==150 || c.X==250)
        {
            surface=255;
            surface=244;Form(c.X==150?192.5f:207.5f,-1.25f,c.Y,15,.05f,100,0x42838a,4);
            if(c.X==250 && Valley.Bridge(c.Y-50))
            {
                surface=170;Form(200,-.38f,c.Y-50,40,.6f,10,0xc98852,4);
                for(int j=-19;j<=19;j++)
                    Form(200+j,.22f,c.Y-50,.96f,.029f,9.85f,j%3==0?0xae7951:0xcc925d,4);
                for(int j=-18;j<20;j+=3)for(int k=-1;k<=1;k+=2)
                    Form(200+j,-1.7f,c.Y-50+k*4.8f,.4f,2.65f,.4f,0x89553a,6);
            }
        }
        bool InHall(V p)
        {
            foreach(var hall in Valley.Tiles[index])
                if(hall.kind==6 && Mathf.Abs(p.X-hall.p.X)<hall.half.X+1.7f &&
                   Mathf.Abs(p.Y-hall.p.Y)<hall.half.Y+1.7f)return true;
            return false;
        }
        int lush=0,rocks=0;
        foreach(var o in Valley.Tiles[index])
        {
            float y=Valley.Ground(o.p);
            if(o.kind>=6)Landmark(o,y);
            else if(o.kind==0 && lush<4)
            {
                float angle=o.p.X+o.p.Y,scale=1.74f+Mathf.Abs(Mathf.Cos(angle))*.62f;
                Vector3 anchor=Pos(o.p)-Vector3.up*.28f;
                Stamp(0,anchor,scale,angle,170,0x916640);
                Leaves(anchor-Vector3.up*.74f,5.65f*scale,5.65f*scale,angle,16,0xf9ffe3,3);
                Leaves(anchor+Vector3.right*1.65f,3,2,angle,28,0xebf5c4,2);
                if(lush<2)Stamp(3,anchor+Vector3.up*.31f+Vector3.right*.88f,3.2f,angle,55,0xffffff);
                lush++;
            }
            else if(o.kind==0)Grove(o.p.X,y,o.p.Y,rng);
            else if(o.kind==5 && rocks++<3)Stamp(2,Pos(o.p)-Vector3.up*.22f,1.37f,o.p.X,140,0xf0d0b6);
            else if(o.kind==5){surface=85;Form(o.p.X,y-1,o.p.Y,3.4f,3,3.4f,0xab9b86,7,.59f);}
            else House(o,y);
        }
        surface=255;
        bool farm=index%4==0 || c==Valley.Sites[5];
        for(int k=0;k<(farm?580:160);k++)
        {
            V p=c+(farm?new V(k%29*1.2f-34,k/29-27):new V(rng.Next(-47,48),rng.Next(-47,48)));
            if(Valley.Water(p) || Valley.Block(p) || Valley.WellDistance(p)<=15 || Valley.Ghat(p))continue;
            if(InHall(p))continue;
            Vector3 a=Pos(p);
            for(int j=0;j<3;j++)
                Tri(a,a+new Vector3(.11f*j,.41f+j*.15f,-.18f),a+new Vector3(.2f-j*.12f,0,.16f),Dye(farm?0xc19e43:0x77823e));
        }
        for(int k=0;k<470;k++)
        {
            var p=c+new V(rng.Next(-49,50),rng.Next(-49,50));
            if(Valley.Water(p) || Valley.Block(p) || Valley.WellDistance(p)<16 || Valley.Ghat(p) ||
               Mathf.Abs(p.X-c.X)<2.8f || Mathf.Abs(p.Y-c.Y)<2.8f || Mathf.Abs(p.X-200)<20)continue;
            bool bush=k<38;
            float h=bush?1.25f+rng.Next(7)*.19f:.52f+rng.Next(5)*.09f;
            if(InHall(p))continue;
            Leaves(Pos(p)-Vector3.up*h*.19f,h*(bush?1.25f:2.3f),h,k*1.83f,(byte)(bush?28:44),
                k%3==0?0xecd58a:0xc6e89f,2);
        }
        Flush(m,true);
    }
    // Hand-space frame measured on the common A pose. All variants use
    // the same closed hand relative to the prop, rescaled at the wrist.
    static readonly Vector3 palm=new Vector3(.490f,1.080f,.233f);
    static readonly Vector3 along=new Vector3(.504f,-.649f,.564f);
    static readonly Vector3 outward=new Vector3(.701f,.689f,.167f);
    static readonly Vector3 axis=new Vector3(-.497f,.310f,.802f);
    static float Project(Vector3 a,Vector3 b)=>a.x*b.x+a.y*b.y+a.z*b.z;
    static Vector3 Proportion(string name)
    {
        if(name=="Ranger" || name=="Runner")return new Vector3(.894f/1.01f,.102f/.107f,.915f/1.018f);
        if(name=="Court" || name=="Elder")return new Vector3(1.13f/1.01f,.11f/.107f,1.114f/1.018f);
        return Vector3.one;
    }
    public static Vector3 Socket(string name)
    {
        var scale=Proportion(name);
        return new Vector3(palm.x*scale.x,palm.y*scale.y,palm.z*scale.z)-outward*.025f;
    }
    static Vector3 ClosedHand(Vector3 v,string name)
    {
        var scale=Proportion(name);
        Vector3 delta=new Vector3(v.x/scale.x,v.y/scale.y,v.z/scale.z)-palm;
        float t=Project(delta,along),y=Project(delta,outward),z=Project(delta,axis);
        if(t<-.075f || Mathf.Abs(z)>.098f || Mathf.Abs(y)>.064f)return v;
        float blend=Mathf.Clamp01((t+.075f)/.038f);
        if(t>0)
        {
            float angle=Mathf.Min(3.87f,t*42);
            float r=Mathf.Max(.0156f,.025f+y+t*.119f);
            t=r*Mathf.Sin(angle);y=r*Mathf.Cos(angle)-.025f;
            z*=.91f;
        }
        else if(z>.035f)
        {
            // Rotate the thumb across the outside of the fingers without
            // collapsing its cross section at the joint.
            float thumb=Mathf.Clamp01((z-.035f)/.025f);
            float angle=thumb*1.55f;
            float turn=t+.031f,rise=z-.035f;
            t=-.031f+turn*Mathf.Cos(angle)+rise*Mathf.Sin(angle);
            z=.035f+rise*Mathf.Cos(angle)-turn*Mathf.Sin(angle);
            y-=thumb*.040f;
        }
        Vector3 bent=Socket(name)+along*t+outward*(y+.025f)+axis*z;
        return v+(bent-v)*blend;
    }
    public static Mesh Skin(string name,Transform[] bones)
    {
        using var reader=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>(name).bytes));
        int n=reader.ReadInt32(),count=reader.ReadInt32()*3;
        var verts=new Vector3[n];var colors=new Color32[n];var weights=new BoneWeight[n];
        var cloth=new Vector2[n];var bind=new Matrix4x4[bones.Length];var indices=new int[count];
        for(int i=0;i<bones.Length;i++)bind[i]=bones[i].worldToLocalMatrix*bones[0].localToWorldMatrix;
        for(int i=0;i<n;i++)
        {
            verts[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
            cloth[i]=new Vector2(verts[i].x*3+verts[i].z*.72f,verts[i].y*3);
            int c=reader.ReadInt32();
            // Stable coordinates in bind pose keep cloth detail attached to the skin.
            colors[i]=new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,203);
            int a=reader.ReadByte(),b=reader.ReadByte();float w=reader.ReadSingle();
            if(b==8 && w==0)verts[i]=ClosedHand(verts[i],name);
            weights[i]=new BoneWeight{boneIndex0=w>=.5f?a:b,boneIndex1=w>=.5f?b:a,weight0=Mathf.Max(w,1-w),weight1=Mathf.Min(w,1-w)};
        }
        for(int j=0;j<count;j++)indices[j]=reader.ReadUInt16();
        var mesh=new Mesh{name=name,vertices=verts,uv=cloth,colors32=colors,triangles=indices,bindposes=bind,boneWeights=weights};
        mesh.RecalculateNormals();return mesh;
    }
    public class Guard
    {
        public readonly Transform[] bones=new Transform[11];
        public Transform Root=>bones[0];
        public SkinnedMeshRenderer skin;
        public Transform tool,shadow,trace;
        public MeshFilter held;
        public float last,blend,duck,breath,dash,air;
        readonly MeshFilter[] gear=new MeshFilter[3];
        public void Wear(Battle.Agent a,Mesh[] shapes)
        {
            for(int i=0;i<3;i++)
            {
                int slot=i==0?a.armour:i==1?(a.shield?10:-1):(a.helm?13:-1);
                if(slot>=0)gear[i].sharedMesh=shapes[slot];
                gear[i].gameObject.SetActive(slot>=0);
            }
        }
        public Guard(Transform parent,Material mat,Carving art)
        {
            bones[0]=Node(parent,"Rider");
            bones[10]=Node(Root,"Spine");bones[10].localPosition=Vector3.up*1.02f;
            bones[9]=Node(bones[10],"Neck");bones[9].localPosition=Vector3.up*.52f;
            for(int i=1;i<=8;i++)
            {
                int s=i%2==1?-1:1;
                bones[i]=Node(i<3?Root:i<5?bones[10]:bones[i-4],"Joint");
                bones[i].position=i<=2?new Vector3(s*.118f,.932f,-.014f):i<=4?new Vector3(s*.18f,1.44f,-.011f):
                    i<=6?new Vector3(s*.169f,.485f,.007f):new Vector3(s*.335f,1.25f,-.013f);
            }
            skin=Root.gameObject.AddComponent<SkinnedMeshRenderer>();
            skin.bones=bones;skin.rootBone=Root;skin.sharedMaterial=mat;
            for(int j=0;j<3;j++)
            {
                Transform slot=Node(j==1?bones[7]:j==0?bones[10]:bones[9],"Equipment");
                slot.localPosition=j==0?new Vector3(0,.02f,0):j==1?new Vector3(-.16f,-.16f,.15f):new Vector3(0,.19f,.03f);
                if(j==1)slot.localRotation=Quaternion.Euler(0,-72,0);
                gear[j]=slot.gameObject.AddComponent<MeshFilter>();slot.gameObject.AddComponent<MeshRenderer>().sharedMaterial=mat;
                slot.gameObject.SetActive(false);
            }
            tool=Node(bones[8],"Equipped");tool.localRotation=Quaternion.Euler(71.8f,-31.8f,0);
            held=tool.gameObject.AddComponent<MeshFilter>();tool.gameObject.AddComponent<MeshRenderer>().sharedMaterial=mat;
            shadow=Node(parent,"Shade");art.Form(0,0,0,.92f,.012f,.55f,0x463e2c,12);art.Flush(Holder(shadow,mat));
            trace=Node(parent,"Trail");art.Form(0,0,0,.042f,1,.042f,0xffdd71,5);art.Flush(Holder(trace,mat));
        }
        public void Pose(Battle.Agent a,Mesh lod,Mesh prop,float dt)
        {
            if(skin.sharedMesh!=lod){tool.localPosition=Socket(lod.name)-new Vector3(.335f,1.25f,-.013f);skin.sharedMesh=lod;skin.localBounds=new Bounds(Vector3.up,Vector3.one*3);}
            held.sharedMesh=prop;
            float smooth=1-Mathf.Exp(-14*dt);
            blend=Mathf.Lerp(blend,Mathf.Clamp01((a.step-last)/Mathf.Max(.001f,dt*4)),smooth);last=a.step;
            duck=Mathf.Lerp(duck,a.low?1:0,smooth);
            dash=Mathf.Lerp(dash,a.running?1:0,smooth);
            air=Mathf.Lerp(air,a.jump>0?1:0,smooth);
            breath+=dt*2.32f;
            float phase=a.step*1.97f,stride=Mathf.Sin(phase)*blend*(1-air*.6f);
            float inhale=Mathf.Sin(breath)*(1-blend);
            float lean=dash*3+blend*2+duck*3;
            bool ranged=a.weapon>=6;
            float swing=Mathf.Sin(Mathf.PI*Mathf.Clamp01((Battle.Cadence[a.weapon]-a.delay)/.32f));
            float twist=-stride*9-swing*(ranged?4:17);
            bones[10].localRotation=Quaternion.Slerp(bones[10].localRotation,
                Quaternion.Euler(dash*9+duck*19+inhale*1.6f,twist,stride*2.7f),smooth);
            bones[9].localRotation=Quaternion.Slerp(bones[9].localRotation,
                Quaternion.Euler(-dash*8-duck*15,-twist*.75f+Mathf.Sin(breath*.57f)*3*(1-blend),-stride*2),smooth);
            Vector3 p=Pos(a.p);
            shadow.position=p+Vector3.up*.03f;
            Root.position=p+Vector3.up*(.02f+a.jump-.29f*duck+.027f*Mathf.Abs(stride)+inhale*.007f);
            Root.rotation=Quaternion.Slerp(Root.rotation,Quaternion.Euler(lean-a.hit*40,a.angle*Mathf.Rad2Deg-(ranged?3:14)*swing+stride*5,2.6f*stride),smooth);
            for(int i=1;i<=4;i++)
            {
                int s=i%2==1?-1:1;
                float walk=stride*s*(27+dash*13);
                float recovery=Mathf.Max(0,Mathf.Cos(phase)*s)*blend;
                float bend=i<=2?walk-lean-duck*46-air*(s==1?52:19):
                    -walk*.68f-lean-(ranged?(i==3?61:47):i==4?8+51*swing:11+16*swing)+inhale*2;
                float flex=i<=2?recovery*(27+dash*34)+duck*85+air*46:
                    ranged?(i==3?-15:-59+28*swing):i==4?-9-11*blend-13*swing:-17-30*blend;
                bones[i].localRotation=Quaternion.Slerp(bones[i].localRotation,
                    Quaternion.Euler(bend,i==4?16-swing*33:0,s*(i<=2?-6:-27+air*20)),smooth);
                bones[i+4].localRotation=Quaternion.Slerp(bones[i+4].localRotation,Quaternion.Euler(flex,0,0),smooth);
            }
            // Socket and fingers inherit exactly the same smoothed forearm motion.
            trace.gameObject.SetActive(a.trail>0);
            if(a.trail>0)
            {
                Vector3 from=tool.position,to=Pos(a.shot)+Vector3.up;
                Vector3 d=to-from;trace.position=from+d*(1-a.trail/.18f);
                trace.up=d.normalized;trace.localScale=new Vector3(1,Mathf.Min(1.4f,d.magnitude*.4f),1);
            }
        }
    }
    void Ribbon(Vector3 a,Vector3 b,float w,int c)
    {
        Vector3 r=new Vector3(b.y-a.y,a.x-b.x,0).normalized*w;
        Tri(a-r,a+r,b+r,Dye(c));Tri(a-r,b+r,b-r,Dye(c));
    }
    public Mesh Relic(int i)
    {
        var mesh=new Mesh();
        const int brass=0xf0bc55,iron=0x566672,jade=0x16af95;
        surface=255;
        if(i<6 || i==9)
        {
            if(i<2)
            {
                Form(0,-.109f,0,.032f,.211f,.032f,0x40291f,10);
                for(int k=0;k<8;k++)Form(0,-.094f+k*.024f,0,.034f,.006f,.034f,0x785038,10);
                Form(0,-.125f,0,.041f,.022f,.041f,0x806043);
                Form(0,.092f,0,.141f,.019f,.036f,0x96764b,4);
                for(int j=0;j<16;j++)
                {
                    float t=j/16f,u=(j+1)/16f,bow=i==0?.091f:.012f;
                    float len=i==0?.63f:.685f;
                    var a=new Vector3(t*t*bow,.109f+t*len,0);
                    var b=new Vector3(u*u*bow,.109f+u*len,0);
                    float w=(i==0?.019f:.026f)*Mathf.Min(1,(1-t)*5);
                    Ribbon(a,b,w,0x96a5ae);
                    Ribbon(a-Vector3.forward*.001f,b-Vector3.forward*.001f,w*.48f,0x556672);
                    Ribbon(a+Vector3.forward*.001f,b+Vector3.forward*.001f,w*.48f,0x556672);
                }
                Flush(mesh);return mesh;
            }
            float h=i==3?.87f:i==9?.69f:i==2?.11f:.29f;
            Form(0,-.14f,0,.054f,h+.14f,.054f,0x62352a);
            for(int k=0;k<4;k++)Form(0,-.13f+k*.055f,0,.059f,.012f,.059f,brass);
            if(i==4)
            {
                Form(0,h,0,.15f,.18f,.15f,brass,10,2);
                Form(0,h+.18f,0,.31f,.16f,.31f,iron,10,.44f);
                Form(0,h+.34f,0,.14f,.09f,.14f,jade,10,.17f);
            }
            else if(i==5)
            {
                for(int s=-1;s<=1;s+=2)
                {
                    Tri(new Vector3(0,h,0),new Vector3(s*.23f,h-.08f,0),new Vector3(s*.18f,h+.21f,0),Dye(iron));
                    Ribbon(new Vector3(s*.23f,h-.08f,0),new Vector3(s*.18f,h+.21f,0),.021f,brass);
                }
                Form(0,h,0,.12f,.13f,.12f,jade);
            }
            else
            {
                Form(0,h,0,i==3?.11f:.25f,.041f,.079f,brass);
                float len=i==0?.67f:i==1?.77f:i==9?.42f:.32f;
                for(int j=0;j<12;j++)
                {
                    float t=j/12f,u=(j+1)/12f,bow=i==0?.22f:0;
                    var a=new Vector3(t*t*bow,h+t*len,0);var b=new Vector3(u*u*bow,h+u*len,0);
                    Ribbon(a,b,(i==1?.071f:.049f)*(t<.75f?1:4-4*t),0xd3dfe1);
                    Ribbon(a-Vector3.forward*.003f,b-Vector3.forward*.003f,.009f,i==9?jade:brass);
                }
            }
        }
        else if(i<=10)
        {
            bool wheel=i==8 || i==10;
            float r=i==10?.29f:i==8?.19f:.53f;
            for(int k=0;k<32;k++)
            {
                float a=k*Mathf.PI/16,b=(k+1)*Mathf.PI/16;
                if(!wheel && k>=16)break;
                var u=new Vector3(Mathf.Sin(a)*(wheel?r:.22f),Mathf.Cos(a)*r,0);
                var v=new Vector3(Mathf.Sin(b)*(wheel?r:.22f),Mathf.Cos(b)*r,0);
                if(i==10)Tri(u,v,Vector3.forward*.09f,Dye(k%4==0?brass:iron));
                Ribbon(u,v,.021f,k%4==1?jade:brass);
            }
            if(!wheel)Ribbon(Vector3.up*r,Vector3.up*(-r),.005f,0xe4ddc7);
            if(i==7)Form(0,-.06f,0,.081f,.12f,.56f,0x77472a,4);
        }
        else if(i==11 || i==12)
        {
            surface=(byte)(i==11?221:255);
            for(int j=0;j<6;j++)Form(0,j*.057f,0,.432f+j*.013f,.063f,.387f+j*.012f,
                j==0 || j==5?brass:i==11?0x995131:iron,12,.96f);
        }
        else if(i==13)
        {
            Form(0,0,0,.285f,.053f,.326f,brass,16);
            Form(0,.05f,0,.291f,.144f,.328f,iron,16,.48f);
            Form(0,.19f,0,.138f,.046f,.159f,brass,12,.23f);
        }
        else
        {
            Form(0,0,0,.25f,.26f,.25f,0x25987d,10,.69f);
            Form(0,.26f,0,.18f,.05f,.18f,brass);
            Form(0,.37f,0,.04f,.21f,.04f,0xffffff,4);
            Form(0,.45f,0,.19f,.04f,.04f,0xffffff,4);
        }
        Flush(mesh);return mesh;
    }
}
