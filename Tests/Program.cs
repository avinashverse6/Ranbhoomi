using V=System.Numerics.Vector2;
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
        Expect(Caps.Supports(30,60) && !Caps.Supports(90,60) && Caps.Supports(120,120));
        Expect(Valley.Edge*2==2000 && Valley.Tiles.Length==400 && Valley.Block(new V(1001,0)));
        // Flood the full island on a 5m grid, checking each one-metre substep.
        var seen=new System.Collections.Generic.HashSet<V>();
        var q=new System.Collections.Generic.Queue<V>(); q.Enqueue(V.Zero); seen.Add(V.Zero);
        var directions=new[]{V.UnitX,-V.UnitX,V.UnitY,-V.UnitY};
        while(q.Count>0)
        {
            var p=q.Dequeue();
            foreach(var d in directions)
            {
                var end=p+d*5;
                if(seen.Contains(end))continue;
                bool open=true;
                for(int k=1;k<=5;k++)if(Valley.Block(p+d*k))open=false;
                if(open){seen.Add(end);q.Enqueue(end);}
            }
        }
        foreach(var site in Valley.Sites)Expect(seen.Contains(site));
        for(int i=0;i<400;i++)Expect(seen.Contains(Valley.Centre(i)));
        for(int i=-2;i<=2;i++)Expect(!Valley.Water(new V(200,i*400)));
        int halls=0,ruins=0;
        foreach(var tile in Valley.Tiles)foreach(var o in tile)
        {
            if(o.kind==6 || o.kind==8)
            {
                for(float z=-o.half.Y-.8f;z<o.half.Y+.81f;z+=.1f)
                    Expect(!Valley.Block(o.p+new V(0,z)));
                Expect(Valley.Block(o.p+new V(o.half.X-.22f,0)));
                if(o.kind==6)halls++;else ruins++;
            }
        }
        Expect(halls>=12 && ruins>=8);
        Expect(Valley.Ground(Valley.Well)+4<Valley.Ground(Valley.Well+new V(15,0)));
        Console.WriteLine($"Open halls {halls}, arches {ruins}");
        Console.WriteLine("Connected samples "+seen.Count);
        var game=new Battle(8,0);
        Expect(game.loot.Count==571);
        foreach(var bag in game.loot)Expect(!Valley.Block(bag.p));
        Expect(game.Take(game.Hero,game.Nearby(game.Hero,2.6f)) && game.Hero.weapon==6);
        game.Hero.Swap(); Expect(game.Hero.weapon==0 && game.Hero.spare==6);
        game.Hero.hp=20; game.Hero.Heal();game.Hero.Jump();
        game.Tick(V.UnitX,0,true,false,false,.05f);Expect(game.Hero.jump>0);
        for(int n=0;n<40;n++)game.Tick(V.Zero,0,false,false,false,.05f);
        Expect(game.Hero.meds==0 && game.Hero.hp==65);
        var duel=new Battle(9,0,1);
        duel.units[1].p=duel.Hero.p+V.UnitY;
        for(int n=0;n<100 && !duel.Over;n++)duel.Tick(V.Zero,0,false,false,true,.05f);
        Expect(duel.Won && duel.Hero.kills==1);
        foreach(int bots in new[]{5,15,30,50})
        {
            var watch=System.Diagnostics.Stopwatch.StartNew();
            game=new Battle(12,2,bots);
            for(int n=0;n<10600 && !game.Over;n++)
            {
                game.Tick(V.Zero,0,false,false,false,1f/30);
                if(n%30==0)foreach(var a in game.units)Expect(!Valley.Block(a.p));
            }
            int kills=0;
            foreach(var a in game.units) kills+=a.kills;
            Console.WriteLine($"{bots} rivals: time={game.time:F1}, kills={kills}, alive={game.alive}, host ms={watch.ElapsedMilliseconds}");
            Expect(game.Over && !game.Won);
        }
        // Play the unmodified full lobby from spawn using a deterministic test driver.
        int victories=0;
        foreach(int fps in new[]{15,30,60})
        {
            game=new Battle(33,0,15);
            Expect(game.Take(game.Hero,game.Nearby(game.Hero,2.6f)));
            int stage=0;
            var supplies=new[]{10,13,12,14};
            for(int tick=0;tick<335*fps && !game.Over;tick++)
            {
                var h=game.Hero;
                float near=68;V delta=game.centre-h.p;
                foreach(var enemy in game.units)
                {
                    float d=V.Distance(h.p,enemy.p);
                    if(enemy!=h && enemy.hp>0 && d<near && Valley.Sight(h.p,enemy.p))
                    {near=d;delta=enemy.p-h.p;}
                }
                if(h.hp<54 && near>13)h.Heal();
                V move=game.centre-h.p;
                if(near<40 && game.radius>V.Distance(h.p,game.centre)+10)move=V.Zero;
                if(stage<supplies.Length && game.time<18)
                {
                    int index=game.loot.FindIndex(d=>d.live && d.id==supplies[stage] && V.Distance(d.p,Valley.Sites[0])<22);
                    if(index<0 || game.Take(h,index))stage++;
                    else move=game.loot[index].p-h.p;
                }
                if(move.Length()>0 && Valley.Block(h.p+V.Normalize(move)*1.5f))
                    move=Battle.Dir(Battle.Bearing(move)+1.7f)*3;
                game.Tick(move,Battle.Bearing(delta),true,true,near<68,1f/fps);
            }
            TestResult(game,fps);
            if(game.Won)victories++;
        }
        Expect(victories>0);
    }
    static void TestResult(Battle game,int fps)
    {
        Console.WriteLine($"Full match {fps} Hz, pos={game.Hero.p}, center={game.centre}, t={game.time:F1}, won={game.Won}, kills={game.Hero.kills}, remaining={game.alive}");
        Expect(game.Over && game.alive==Array.FindAll(game.units,a=>a.hp>0).Length);
    }
}
