using System;
using System.IO;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
class Check
{
    static void Expect(bool ok){ if(!ok) throw new Exception("Regression"); }
    static void Main()
    {
        var options=new CSharpParseOptions(LanguageVersion.CSharp9,preprocessorSymbols:new[]{"UNITY_EDITOR","UNITY_ANDROID"});
        foreach(var path in Directory.GetFiles("Assets","*.cs",SearchOption.AllDirectories))
        {
            var parsed=CSharpSyntaxTree.ParseText(File.ReadAllText(path),options,path);
            foreach(var issue in parsed.GetDiagnostics())
                if(issue.Severity==DiagnosticSeverity.Error) throw new Exception(issue.ToString());
        }
        Console.WriteLine("PASS Roslyn syntax for Android and Editor source");
        var f=new Fingers();
        f.Begin(8,true); f.Begin(4,false); f.Begin(9,true);
        Expect(f.Move==8 && f.Look==4);
        f.End(8); Expect(f.Move==-1 && f.Look==4);
        f.Clear(); Expect(f.Look==-1);
        var game=new Relay();
        for(int i=0;i<300;i++) game.Tick(0,1,(float)Math.PI/2,.016f);
        Expect(game.X>13 && game.X<14);
        game.Reset();
        for(int i=0;i<180;i++) game.Tick(1,1,0,.016f);
        Expect(!Relay.Blocked(game.X,game.Z,.38f));
        game.Reset();
        game.X=5;
        for(int i=0;i<120;i++) game.Tick(0,1,0,1f/30);
        Expect(game.Z < -6.37f && game.Z > -6.6f);
        game.Tick(0,0,0,36); Expect(game.Over && !game.Won);
        foreach(int fps in new[]{15,30,60})
        {
            game.Reset();
            while(!game.Over)
            {
                game.Tick(game.TargetX-game.X,game.TargetZ-game.Z,0,1f/fps);
                Expect(!Relay.Blocked(game.X,game.Z,.38f));
            }
            Expect(game.Won && game.Left>10);
            Console.WriteLine("Six flags at simulated "+fps+" Hz, seconds remaining "+game.Left);
        }
        Console.WriteLine("PASS finger ownership, bounds, timeout, restart, completion");
    }
}
