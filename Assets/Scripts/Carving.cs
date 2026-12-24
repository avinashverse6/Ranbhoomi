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
        var mesh=new Mesh {name=title,indexFormat=points.Count>65534?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16};
        mesh.SetVertices(points); mesh.SetColors(paint); mesh.SetTriangles(faces,0);
        mesh.RecalculateNormals();
        obj.AddComponent<MeshFilter>().sharedMesh=mesh;
        obj.AddComponent<MeshRenderer>().sharedMaterial=mat;
        points.Clear(); paint.Clear(); faces.Clear();
        return obj.transform;
    }
    // A profile is a sequence of (height, half-width, half-depth) rings.
    void Loft(int color,float x,float z,float tilt,params float[] rings)
    {
        int start=points.Count;
        for(int k=0;k<rings.Length;k+=3)
        for(int j=0;j<16;j++)
        {
            float a=j*Mathf.PI/8;
            float u=rings[k+1]*Mathf.Sin(a);
            points.Add(new Vector3(x+u,rings[k]+tilt*u,z+rings[k+2]*Mathf.Cos(a)));
            paint.Add(new Color32((byte)(color>>16),(byte)(color>>8),(byte)color,255));
            if(k==0) continue;
            int i=start+k/3*16+j,b=i+(j==15?-15:1);
            faces.Add(i-16); faces.Add(b-16); faces.Add(i);
            faces.Add(b-16); faces.Add(b); faces.Add(i);
        }
    }
    void Oval(int c,float x,float y,float z,float w,float h,float d,float tilt=0)
    {
        Loft(c,x,z,tilt,y-h,0,0,y-h*.72f,w*.73f,d*.73f,y,w,d,
             y+h*.72f,w*.73f,d*.73f,y+h,0,0);
    }
    public Transform Warrior(Transform root,Material mat,Transform[] bones,int id)
    {
        int cloth=new[]{0x174656,0x713632,0x473657,0x5e602b,0x763f28,0x40364d}[id];
        int gold=0xe8b864,skin=0x995639,hide=0x4a2921,dark=0x231a1c,wrap=id==0?0xcf4d22:0xdec49c;
        Loft(cloth,0,0,0,.59f,.251f,.188f,.72f,.235f,.17f,.96f,.156f,.113f,
            1.09f,.148f,.11f,1.26f,.208f,.138f,1.37f,.222f,.125f,1.43f,.107f,.089f,1.45f,0,0);
        Loft(gold,0,0,0,.59f,.253f,.19f,.609f,.251f,.188f);
        Loft(hide,0,0,-.1f,.943f,.17f,.125f,1.035f,.162f,.124f);
        for(int j=0;j<3;j++)
            Loft(0x394048,0,0,0,1.06f+j*.056f,.169f+j*.017f,.126f+j*.009f,
                1.112f+j*.056f,.175f+j*.017f,.126f+j*.009f);
        for(int j=-1;j<=1;j+=2)
        {
            Oval(hide,.077f*j,1.28f,-.128f,.042f,.174f,.019f,j*.65f);
            Oval(gold,.077f*j,1.34f,-.148f,.021f,.021f,.009f);
            Oval(skin,.099f*j,1.568f,0,.022f,.037f,.024f);
            Oval(gold,.108f*j,1.526f,0,.011f,.019f,.009f);
            Oval(dark,.041f*j,1.593f,.102f,.026f,.008f,.009f);
            Oval(dark,.034f*j,1.53f,.106f,.042f,.012f,.014f,-.3f*j);
        }
        Oval(skin,0,1.46f,0,.076f,.118f,.076f);
        Oval(skin,0,1.59f,.004f,.103f,.139f,.112f);
        Oval(skin,0,1.563f,.115f,.019f,.036f,.019f);
        Oval(dark,0,1.51f,.052f,.087f,.065f,.064f);
        Oval(dark,0,1.604f,-.042f,.11f,.111f,.087f);
        for(int j=0;j<4;j++)
            Oval(j==2?0xac4826:wrap,0,1.66f+.027f*j,0,.148f-j*.005f,.046f,.151f,j%2==0?.21f:-.21f);
        Oval(gold,0,1.683f,.151f,.022f,.032f,.009f);
        Oval(wrap,0,1.419f,0,.167f,.052f,.15f,-.17f);
        Oval(wrap,-.125f,1.226f,-.159f,.051f,.222f,.024f,.32f);
        Oval(gold,-.125f,1.063f,-.181f,.039f,.007f,.005f,.32f);
        Transform body=Finish(root,mat,"Monsoon guard");
        for(int i=0;i<4;i++)
        {
            bool arm=i>=2;
            int side=i%2==0?-1:1;
            if(arm)
            {
                Oval(cloth,0,-.128f,0,.082f,.202f,.087f);
                Oval(0x41424a,0,0,0,.101f,.083f,.106f);
                Oval(gold,0,-.036f,0,.104f,.016f,.105f);
                Oval(skin,0,-.26f,0,.063f,.092f,.062f);
            }
            else Oval(0xe1c297,0,-.18f,0,.09f,.253f,.091f);
            bones[i]=Finish(body,mat,arm?"Shoulder":"Hip");
            bones[i].localPosition=new Vector3(side*(arm?.237f:.103f),arm?1.343f:.86f,0);
            if(arm)
            {
                Oval(skin,0,-.114f,0,.061f,.169f,.058f);
                Loft(hide,0,0,0,-.247f,.047f,.046f,-.106f,.065f,.062f);
                for(int j=0;j<3;j++) Oval(gold,0,-.218f+j*.045f,0,.056f+j*.005f,.009f,.056f+j*.005f);
                Oval(skin,0,-.306f,0,.048f,.074f,.059f);
                if(i==3)
                {
                    // Sun sigil carried on the knuckles.
                    for(int j=0;j<8;j++)
                        Oval(gold,.055f,-.3f+.086f*Mathf.Sin(j*.7854f),.086f*Mathf.Cos(j*.7854f),.018f,.039f,.039f);
                    Oval(0x36ccb6,.064f,-.30f,0,.024f,.067f,.067f);
                }
            }
            else
            {
                Oval(0xe1c297,0,-.072f,0,.079f,.15f,.079f);
                Loft(hide,0,0,0,-.36f,.06f,.068f,-.28f,.057f,.059f,-.17f,.079f,.08f,-.145f,.08f,.08f);
                Oval(0x936139,0,-.156f,0,.084f,.021f,.085f);
                Oval(hide,0,-.394f,.043f,.073f,.065f,.142f);
            }
            bones[i+4]=Finish(bones[i],mat,arm?"Fist":"Boot");
            bones[i+4].localPosition=Vector3.down*(arm?.305f:.404f);
        }
        return body;
    }
    public static float Ground(float x,float z) =>
        .19f*Mathf.Sin(x*.58f)*Mathf.Sin(z*.4f)+.11f*Mathf.Cos(z*.7f+x*.3f);
    static Vector3 Land(float x,float z)=>new Vector3(x,Ground(x,z),z);
    public void Fort(Transform parent,Material mat,Material earth)
    {
        var rand=new System.Random(1729);
        float R()=> (float)rand.NextDouble();
        for(int i=-28;i<28;i++) for(int j=-28;j<28;j++)
        {
            float x=i*.5f,z=j*.5f;
            Color32 c=Mathf.Abs(x)+R()<2 || Mathf.Abs(z)+R()<2 ?
                new Color32(222,184,130,255):new Color32(174,135,88,255);
            Tri(Land(x,z),Land(x,z+.5f),Land(x+.5f,z),c);
            Tri(Land(x+.5f,z),Land(x,z+.5f),Land(x+.5f,z+.5f),c);
        }
        for(int k=0;k<520;k++)
        {
            float x=R()*27-13.5f,z=R()*27-13.5f;
            if(Mathf.Abs(x)<2 || Mathf.Abs(z)<2 || Ground(x,z)<.06f) continue;
            for(int j=0;j<7;j++)
            {
                var p=Land(x+R()*.32f,z+R()*.32f);
                Tri(p,p+new Vector3(R()*.17f,.08f+R()*.31f,R()*.13f),p+new Vector3(.07f,0,.041f),
                    new Color32(124,(byte)(116+R()*37),61,255));
            }
        }
        Finish(parent,earth,"Worn paths");
        for(int i=0;i<4;i++)
        {
            float x=Battle.Cover[i,0],z=Battle.Cover[i,1];
            Form(x,-.4f,z,3.26f,1.6f,2,0xa86242,4);
            Form(x,1.2f,z,3.3f,.12f,2.1f,0xe4b778,4);
            Form(x,1.3f,z,.42f,2.8f,.43f,0x593525,8,.42f);
            for(int j=0;j<26;j++)
                Oval(j%2==0?0x647638:0x465a35,x+R()*3-1.5f,3.5f+R()*1.7f,z+R()*2-1,1,.65f,.94f);
            Finish(parent,mat,"Neem terrace");
        }
        for(int k=0;k<4;k++)
        {
            Form(0,-.48f,14.5f,29,3.32f,1,0xad6345,4);
            Form(0,2.84f,14.5f,29,.18f,1.32f,0xe0aa76,4);
            for(int j=-12;j<=12;j++)
                Form(j,3,14.5f,.63f,.57f,.87f,0xc58051,4,.84f);
            for(int j=-1;j<=1;j++)
            {
                float x=j*8;
                Form(x,2.9f,17,5,1.6f+R(),5,0xe3af79,4);
                Form(x,5.55f,17,5.6f,.25f,5.6f,0x874531,4);
                Form(x,4.35f,17,5,1.2f,5,0xd59964,4);
                for(int m=-1;m<=1;m++)
                {
                    Form(x+m*1.4f,3.6f,14.45f,.78f,1,.2f,0x412c29,4);
                    Oval(0x412c29,x+m*1.4f,4.6f,14.45f,.39f,.39f,.12f);
                }
            }
            Form(14,-.4f,14,3,6,3,0x9a5034,12);
            Form(14,5.6f,14,3.6f,.32f,3.6f,0xeabe83,12);
            for(int j=0;j<8;j++) Form(14+Mathf.Sin(j*.7854f)*1.24f,5.9f,14+Mathf.Cos(j*.7854f)*1.24f,.24f,1.68f,.24f,0xf1ce97);
            Form(14,7.52f,14,3.8f,.18f,3.8f,0xa25b36,12);
            Oval(0xeab97e,14,7.71f,14,1.53f,1.48f,1.53f);
            Form(14,9,14,.4f,1,.4f,0xdf9e3c,8,.07f);
            for(int j=-4;j<=4;j++)
                Form(j*6,-2,36+R()*6,17,12+R()*11,18,0x586d72,7,.09f+R()*.29f);
            Finish(parent,mat,"Rampart").localRotation=Quaternion.Euler(0,k*90,0);
        }
    }
}
