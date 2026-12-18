using UnrealBuildTool;

public class VirtualFittingRoomTarget : TargetRules
{
    public VirtualFittingRoomTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("FittingRoom");
    }
}
