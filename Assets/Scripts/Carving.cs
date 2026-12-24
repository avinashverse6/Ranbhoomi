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
        var tint=new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,255);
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
    public Transform Finish(Transform parent,Material mat,string title)
    {
        var obj=new GameObject(title);
        obj.transform.SetParent(parent,false);
        var mesh=new Mesh {name=title};
        mesh.SetVertices(points); mesh.SetColors(paint); mesh.SetTriangles(faces,0);
        mesh.RecalculateNormals();
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        obj.AddComponent<MeshRenderer>().sharedMaterial=mat;
        points.Clear(); paint.Clear(); faces.Clear();
        return obj.transform;
    }
    public void Fort(Transform parent,Material mat)
    {
        Form(0,-.25f,0,32,.25f,32,0xcf9c67,4);
        Form(0,.001f,0,5,.01f,28,0xe4bc83,4);
        Form(0,.012f,0,28,.01f,4,0xe4bc83,4);
        for(int i=0;i<4;i++)
        {
            int x=Relay.Cover[i,0],z=Relay.Cover[i,1];
            Form(x,0,z,3.2f,1.45f,2,0x984936,4);
            Form(x,1.45f,z,3.3f,.18f,2.1f,0xffd486,4);
            for(int j=-1;j<=1;j++) Form(x+j,0,z,.14f,1.45f,2.04f,0xbd7147,4);
        }
        foreach(int s in new[]{-1,1})
        {
            Form(14.5f*s,0,0,1,3.4f,29,0xb25e43,4);
            Form(0,0,14.5f*s,29,3.4f,1,0xb25e43,4);
            for(int k=-12;k<=12;k+=2)
            {
                Form(14.5f*s,3.4f,k,1,.7f,1,0xd58d56,4);
                Form(k,3.4f,14.5f*s,1,.7f,1,0xd58d56,4);
                if(k%4==0)
                {
                    Form(k,0,13.97f*s,.5f,3.5f,.12f,0xe29a64,4);
                    Form(13.97f*s,0,k,.12f,3.5f,.5f,0xe29a64,4);
                }
            }
            foreach(int t in new[]{-1,1})
            {
                float x=14*s,z=14*t;
                Form(x,0,z,3,5.7f,3,0x803828);
                Form(x,5.7f,z,3.6f,.4f,3.6f,0xf4b65e);
                for(int j=0;j<6;j++)
                {
                    float a=j*Mathf.PI/3;
                    Form(x+Mathf.Sin(a),6,z+Mathf.Cos(a),.25f,1.6f,.25f,0xffd789,5);
                }
                Form(x,7.6f,z,3.3f,1.4f,3.3f,0xe28538,10,.25f);
                Form(x,9,z,.25f,.85f,.25f,0xffd14a,6,.1f);
                Form(20*s,0,7*t,8,7,7,0x427258,7,.45f);
                Form(7*s,0,20*t,7,8,8,0x588150,7,.36f);
            }
        }
        for(int i=0;i<22;i++)
        {
            float a=i*2*Mathf.PI/22;
            Form(37*Mathf.Sin(a),-1,37*Mathf.Cos(a),20,9+(i*7)%13,20,0x587377,7,.1f);
        }
        Finish(parent,mat,"Fort of six winds");
    }
    public Transform Warrior(Transform root,Material mat,Transform[] limbs)
    {
        Form(0,.61f,0,.68f,.35f,.52f,0x167481,9,.72f);
        Form(0,.93f,0,.46f,.5f,.4f,0x123958,8,1.33f);
        Form(0,.92f,0,.57f,.09f,.45f,0xf5a834);
        Form(0,1.04f,-.22f,.13f,.38f,.09f,0xde6033,4);
        Form(0,1.42f,0,.39f,.36f,.39f,0x9d5637);
        Form(0,1.69f,0,.53f,.17f,.53f,0xeb5125,10,.88f);
        Form(0,1.85f,0,.43f,.09f,.43f,0xffa632,10,.56f);
        Form(-.17f,1.31f,-.21f,.12f,.45f,.09f,0xff7022,4);
        Transform body=Finish(root,mat,"Saffron scout");
        for(int i=0;i<4;i++)
        {
            int side=i%2==0 ? -1 : 1;
            bool arm=i>=2;
            Form(0,-.58f,0,.2f,.58f,.23f,arm?0xa96845:0x2a2a41,6,1.15f);
            if(arm) Form(0,-.18f,0,.29f,.22f,.32f,0xeb9c31,6);
            else Form(0,-.69f,.05f,.23f,.2f,.34f,0x57322a,6);
            limbs[i]=Finish(body,mat,arm?"Arm":"Boot");
            limbs[i].localPosition=new Vector3(side*(arm ? .36f : .15f),arm?1.38f:.72f,0);
        }
        return body;
    }
}
