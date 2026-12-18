using UnrealBuildTool;

public class VirtualFittingRoomEditorTarget : TargetRules
{
    public VirtualFittingRoomEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("FittingRoom");
    }
}
