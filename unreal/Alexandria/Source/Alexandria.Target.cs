using UnrealBuildTool;
public class AlexandriaTarget : TargetRules
{
	public AlexandriaTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Alexandria");
	}
}
