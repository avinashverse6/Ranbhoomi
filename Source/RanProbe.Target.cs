using UnrealBuildTool;
public class RanProbeTarget : TargetRules
{
    public RanProbeTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V2;
        ExtraModuleNames.Add("RanProbe");
    }
}
