using UnityEngine;
using System.IO;
using System.Collections.Generic;
using V=System.Numerics.Vector2;

// Small set dressing is visual only. Keep walk-through doors and loot lanes clear.
public sealed class Market
{
    public static readonly string[] Names={"wooden_crate_01","wooden_stool_02","small_wooden_table_01","brass_pot_01","wicker_basket_01","large_castle_door","barrel_03","ceramic_pot","wooden_ladder_02","rock_07"};
    public struct Piece
    {
        public int kind;
        public Vector3 at;
        public float yaw,size;
    }
    public static readonly List<Piece> Pieces=new List<Piece>();
    static Market()
    {
        foreach(var tile in Valley.Tiles)
        foreach(var o in tile)
        {
            var c=o.p;float w=o.half.X,d=o.half.Y;
            void Put(int id,float x,float z,float scale,float angle=0,float height=0)
            {
                V p=c+new V(x,z);
                Pieces.Add(new Piece{kind=id,at=Carving.Pos(p)+Vector3.up*height,yaw=angle,size=scale});
            }
            if(o.kind==6)
            {
                Put(2,3,0,2.05f,90);
                Put(1,2.08f,.5f,2.4f,17);
                Put(3,3,0,1.23f,32,1.095f);
                Put(4,3,.63f,1.41f,18,1.095f+Valley.Ground(c+new V(3,0))-Valley.Ground(c+new V(3,.63f)));
                Put(6,-w+1.4f,1,1.3f);
                Put(0,-w+1.4f,-.2f,1.6f);
                Put(7,-w+2.1f,1.8f,1.21f);
                Put(8,w-.98f,-1.25f,1.67f,90);
                Put(4,-2,-d-1,2.41f);
            }
            if(o.kind==1 || o.kind==2)
            {
                Put(5,0,-d-.15f,1.03f);
                Put(6,2.4f,-d-.68f,1.15f);
                Put(7,-2.4f,-d-.61f,1.2f);
                Put(0,-w-.71f,1,1.68f,77);
            }
            if(o.kind==7){Put(3,-1,-d-.5f,1.7f);Put(4,1,-d-.8f,2.1f);}
            if(o.kind==8 || o.kind==5)Put(9,w+.56f,d+.64f,3,42,-.08f);
            if(o.kind==10)for(int j=0;j<10;j++)Put(9,8,j*2-9,2+j%3,j*39,-.17f);
        }
    }
    readonly Material[] paint=new Material[10];
    readonly Mesh[] shapes=new Mesh[10];
    readonly Transform[] slots=new Transform[36];
    readonly MeshFilter[] filters=new MeshFilter[36];
    readonly MeshRenderer[] renderers=new MeshRenderer[36];
    readonly int[] nearest=new int[36];
    readonly float[] dist=new float[36];
    V last=new V(9000,9000);
    public Market(Transform root)
    {
        var shader=Resources.Load<Shader>("Bazaar");
        using var reader=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>("Market").bytes));
        for(int k=0;k<10;k++)
        {
            paint[k]=new Material(shader);paint[k].SetTexture("_MainTex",Resources.Load<Texture2D>(Names[k]));
            int n=reader.ReadInt32();
            var v=new Vector3[n];var uv=new Vector2[n];var index=new int[n];
            for(int j=0;j<n;j++)
            {
                v[j]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                uv[j]=new Vector2(reader.ReadSingle(),reader.ReadSingle());index[j]=j;
            }
            shapes[k]=new Mesh{name=Names[k],vertices=v,uv=uv,triangles=index};
            shapes[k].RecalculateNormals();
        }
        for(int j=0;j<slots.Length;j++)
        {
            slots[j]=Carving.Node(root,"Craft");
            filters[j]=slots[j].gameObject.AddComponent<MeshFilter>();
            renderers[j]=slots[j].gameObject.AddComponent<MeshRenderer>();
        }
    }
    public void Update(V eye)
    {
        if(V.DistanceSquared(eye,last)<4)return;last=eye;
        int count=0;
        for(int i=0;i<Pieces.Count;i++)
        {
            Piece piece=Pieces[i];
            float d=V.DistanceSquared(eye,new V(piece.at.x,piece.at.z));
            if(d>62*62)continue;
            int j=count;
            while(j>0 && dist[j-1]>d)
            {
                if(j<slots.Length){dist[j]=dist[j-1];nearest[j]=nearest[j-1];}
                j--;
            }
            if(j>=slots.Length)continue;
            dist[j]=d;nearest[j]=i;
            count=Mathf.Min(count+1,slots.Length);
        }
        for(int i=0;i<slots.Length;i++)
        {
            var t=slots[i];t.gameObject.SetActive(i<count);
            if(i>=count)continue;
            Piece piece=Pieces[nearest[i]];
            t.SetPositionAndRotation(piece.at,Quaternion.Euler(0,piece.yaw,0));
            t.localScale=Vector3.one*piece.size;
            filters[i].sharedMesh=shapes[piece.kind];renderers[i].sharedMaterial=paint[piece.kind];
        }
    }
}
