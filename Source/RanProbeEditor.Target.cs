using UnrealBuildTool;
public class RanProbeEditorTarget : TargetRules
{
    public RanProbeEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V2;
        ExtraModuleNames.Add("RanProbe");
    }
}
