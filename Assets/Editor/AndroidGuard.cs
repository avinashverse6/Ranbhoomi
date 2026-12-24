#if UNITY_ANDROID
using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using System.Xml.Linq;
using UnityEditor;
using UnityEditor.Android;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;
using UnityEngine.Rendering;

public sealed class AndroidGuard : IPreprocessBuildWithReport, IPostGenerateGradleAndroidProject, IPostprocessBuildWithReport
{
    public int callbackOrder => 1000;
    static readonly string[] programs={"Sandstone","Monsoon","Orchard","Horizon","Bazaar"};
    static string[] ArtFiles()=>Directory.GetFiles("Assets/Resources").Where(f=>f.EndsWith(".png") ||
        f.EndsWith(".jpg") || f.EndsWith(".hdr")).Select(f=>f.Replace((char)92,'/')).ToArray();

    public void OnPreprocessBuild(BuildReport report)
    {
        if(report.summary.platform!=BuildTarget.Android) return;
        var files=ArtFiles();
        if(AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/Resources/Dhara.bytes")==null)throw new BuildFailedException("Missing Dhara pack.");
        if(files.Length!=32)throw new BuildFailedException("Expected 32 surface and prop images.");
        long pixels=0;
        foreach(string path in files)
        {
            var map=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            if(map==null || map.width<128 || map.height<128)
                throw new BuildFailedException("Missing or reduced image "+path);
            var format=((TextureImporter)AssetImporter.GetAtPath(path)).GetPlatformTextureSettings("Android");
            if(!format.overridden || format.format!=(path.EndsWith(".png")?TextureImporterFormat.RGBA32:TextureImporterFormat.RGB24))
                throw new BuildFailedException("Unexpected Android image format "+path);
            pixels+=(long)map.width*map.height;
            Debug.Log("RAN_TEXTURE "+path+" "+map.width+"x"+map.height+" "+map.format);
        }
        foreach(string name in programs)
        {
            var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Resources/"+name+".shader");
            if(!shader || ShaderUtil.ShaderHasError(shader))
                throw new BuildFailedException("Check shader "+name);
        }
        Debug.Log("RAN_IMPORT pixels="+pixels+" images="+files.Length);
        if(EditorUserBuildSettings.buildAppBundle || EditorUserBuildSettings.exportAsGoogleAndroidProject)
            throw new BuildFailedException("Select APK, not AAB or Gradle export.");
        if(PlayerSettings.Android.targetArchitectures!=AndroidArchitecture.ARMv7 ||
           PlayerSettings.GetScriptingBackend(NamedBuildTarget.Android)!=ScriptingImplementation.IL2CPP)
            throw new BuildFailedException("Require ARMv7 IL2CPP for this test.");
        var apis=PlayerSettings.GetGraphicsAPIs(BuildTarget.Android);
        if(PlayerSettings.GetUseDefaultGraphicsAPIs(BuildTarget.Android) || apis.Length!=1 || apis[0]!=GraphicsDeviceType.OpenGLES3)
            throw new BuildFailedException("Expected GLES3 only.");
        if((int)PlayerSettings.Android.minSdkVersion>31 || !EditorBuildSettings.scenes.Any(s=>s.enabled && s.path=="Assets/Scenes/Courtyard.unity"))
            throw new BuildFailedException("Check minimum SDK and entry scene.");
    }
    public void OnPostGenerateGradleAndroidProject(string path)
    {
        var manifest=Path.Combine(path,"..","launcher","src","main","AndroidManifest.xml");
        var doc=XDocument.Load(manifest);
        XNamespace tools="http://schemas.android.com/tools";
        XNamespace android="http://schemas.android.com/apk/res/android";
        doc.Root.SetAttributeValue(XNamespace.Xmlns+"tools",tools.NamespaceName);
        foreach(string permission in new[]{"INTERNET","ACCESS_NETWORK_STATE","ACCESS_WIFI_STATE"})
        {
            string full="android.permission."+permission;
            doc.Root.Elements("uses-permission").Where(x=>(string)x.Attribute(android+"name")==full).Remove();
            doc.Root.AddFirst(new XElement("uses-permission",new XAttribute(android+"name",full),new XAttribute(tools+"node","remove")));
        }
        doc.Save(manifest);
    }
    public void OnPostprocessBuild(BuildReport report)
    {
        if(report.summary.platform!=BuildTarget.Android) return;
        var packed=report.packedAssets.SelectMany(a=>a.contents).ToArray();
        var expected=ArtFiles().Concat(new[]{"Assets/Resources/Dhara.bytes"}).Concat(programs.Select(n=>"Assets/Resources/"+n+".shader"));
        long total=0;
        foreach(var path in expected)
        {
            long bytes=packed.Where(a=>a.sourceAssetPath==path).Sum(a=>(long)a.packedSize);
            Debug.Log("RAN_PACK "+path+" bytes="+bytes);
            if(bytes==0)throw new BuildFailedException("Build report cannot confirm "+path);
            total+=bytes;
        }
        Debug.Log("RAN_ART packed="+total+" apk="+report.summary.totalSize);
        var file=report.summary.outputPath;
        using(var zip=ZipFile.OpenRead(file))
        {
            if(zip.GetEntry("lib/armeabi-v7a/libil2cpp.so")==null ||
               zip.GetEntry("lib/armeabi-v7a/libunity.so")==null ||
               zip.Entries.Any(e=>e.FullName.StartsWith("lib/",StringComparison.Ordinal) &&
                                  !e.FullName.StartsWith("lib/armeabi-v7a/",StringComparison.Ordinal)))
                throw new BuildFailedException("Missing ARMv7 runtime or wrong ABI.");
            using(var source=zip.GetEntry("AndroidManifest.xml").Open())
            using(var bytes=new MemoryStream())
            {
                source.CopyTo(bytes);
                byte[] data=bytes.ToArray();
                foreach(string forbidden in new[]{"android.permission.INTERNET","android.permission.ACCESS_NETWORK_STATE","android.permission.ACCESS_WIFI_STATE","com.google.android.gms.permission.AD_ID"})
                    if(Encoding.UTF8.GetString(data).Contains(forbidden) || Encoding.Unicode.GetString(data).Contains(forbidden) ||
                       Encoding.Unicode.GetString(data,1,data.Length-1).Contains(forbidden))
                        throw new BuildFailedException("Unexpected permission: "+forbidden);
            }
        }
        Debug.Log("RAN_RELAY_APK ARMv7 IL2CPP offline manifest screen passed. Bytes "+new FileInfo(file).Length);
    }
}
#endif
