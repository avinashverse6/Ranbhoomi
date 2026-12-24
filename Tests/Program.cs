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
        Expect(Caps.Supports(30,59.94) && Caps.Supports(60,59.94) && !Caps.Supports(90,60));
        Expect(Caps.Supports(90,90) && Caps.Supports(120,120) && !Caps.Supports(90,120));
        var game=new Battle();
        game.Hero.x=3; game.Hero.z=-8; game.Hero.hp=30;
        game.Tick(0,0,0,false,.02f);
        Expect(game.Hero.hp==62 && !game.loot[7].live);
        game.Reset();
        game.Hero.x=5; game.Hero.z=-6.45f;
        game.units[1].x=5; game.units[1].z=-3.55f;
        Expect(!Battle.Visible(game.Hero,game.units[1]));
        for(int i=0;i<8;i++) game.Tick(0,1,0,true,.04f);
        Expect(game.Hero.z < -6.38f && game.units[1].hp==100);
        int wins=0, losses=0;
        game.Reset(); game.time=40; game.Tick(0,0,0,false,.05f);
        Expect(game.Hero.hp<100 && game.radius<4);
        foreach(int fps in new[]{15,30,60,90,120})
        foreach(bool fight in new[]{false,true})
        {
            game.Reset();
            Expect(game.alive==6 && !game.Over && game.Hero.hp==100);
            for(int i=0;i<fps*70 && !game.Over;i++)
            {
                game.Tick(0,fight && game.Hero.z<-.3f?1:0,0,fight,1f/fps);
                foreach(var a in game.units) Expect(!Battle.Blocked(a.x,a.z,.34f));
            }
            Expect(game.Over);
            if(game.Won) wins++; else losses++;
            Expect(game.alive==Array.FindAll(game.units,a=>a.hp>0).Length);
            if(!fight) Expect(!game.Won);
            Console.WriteLine($"{fps}Hz attack={fight} win={game.Won} kills={game.Hero.kills} alive={game.alive} t={game.time:F1}");
        }
        Expect(wins>0 && losses>0);
    }
}
