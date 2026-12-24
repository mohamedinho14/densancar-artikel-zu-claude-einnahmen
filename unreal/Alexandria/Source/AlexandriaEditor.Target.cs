using UnrealBuildTool;
public class AlexandriaEditorTarget : TargetRules
{
	public AlexandriaEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("Alexandria");
	}
}
