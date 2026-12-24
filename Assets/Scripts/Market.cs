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
        using var r=new BinaryReader(new MemoryStream(Valley.Furniture));
        while(r.BaseStream.Position<r.BaseStream.Length)
            Pieces.Add(new Piece{kind=r.ReadByte(),at=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle()),yaw=r.ReadSingle(),size=r.ReadSingle()});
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
