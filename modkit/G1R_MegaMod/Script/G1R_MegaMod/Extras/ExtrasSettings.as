// MegaMod - settings of the parts that stand in for other mods that have no version for game 1.1 (2026-12-05):
// a torch key (as G1R_PutAwayTorchRedux had), outlines on loot further away (as FocusNearbyPickups had), experience
// for kills by others nearby (as BystanderXP had); and the room the MegaMod boxes leave for a minimap in the top right
// corner (where HUD and Map Improvements, the 1.1 replacement of HUDMap, shows it). Facts about what those mods did:
// research/othermods-1.1.md and docs/history/PLAN.md; none of their code is used. Defaults: the values the player had
// in those mods.
// This is an unofficial modification. It is not made, endorsed or supported by THQ Nordic.

UCLASS(Config=GameUserSettings)
class UMegaSettings_Extras : UGothicModExt_UserSettings
{
	default CategoryName = FText::FromString("MegaMod: Extras");

	// ---- Torch key ----

	UPROPERTY(Config)
	FModUserSettingsBool TorchEnabled = FModUserSettingsBool(
		Value = true,
		DefaultValue = true,
		DisplayText = FText::FromString("Torch key"));

	// a key number (Core/MegaCore.as KeyOf; 20 = T, the key of the torch mod)
	UPROPERTY(Config)
	FModUserSettingsInt TorchKey = FModUserSettingsInt(
		Value = 20,
		DefaultValue = 20,
		DisplayText = FText::FromString("Key: draw or put away the torch (key number, 20 = T, 0 = none)"),
		MinValue = 0,
		MaxValue = 58);

	// ---- Outlines on loot ----

	UPROPERTY(Config)
	FModUserSettingsBool OutlineEnabled = FModUserSettingsBool(
		Value = true,
		DefaultValue = true,
		DisplayText = FText::FromString("Outlines on loot further away"));

	// a key number (42 = F6, the key of the highlight mod)
	UPROPERTY(Config)
	FModUserSettingsInt OutlineKey = FModUserSettingsInt(
		Value = 42,
		DefaultValue = 42,
		DisplayText = FText::FromString("Key: outlines on / off (key number, 42 = F6, 0 = none)"),
		MinValue = 0,
		MaxValue = 58);

	UPROPERTY(Config)
	FModUserSettingsBool OutlineAtStart = FModUserSettingsBool(
		Value = true,
		DefaultValue = true,
		DisplayText = FText::FromString("Outlines on when a game is loaded"));

	// 10 m: the player's FocusNearbyPickups.ini had maxRadius=1000.0 (facts othermods.md OM1)
	UPROPERTY(Config)
	FModUserSettingsInt OutlineMeters = FModUserSettingsInt(
		Value = 10,
		DefaultValue = 10,
		DisplayText = FText::FromString("Outline items within (metres)"),
		MinValue = 5,
		MaxValue = 100);

	UPROPERTY(Config)
	FModUserSettingsBool OutlineThick = FModUserSettingsBool(
		Value = true,
		DefaultValue = true,
		DisplayText = FText::FromString("Thick outlines"));

	// ---- Room for a minimap ----

	// pixels from the top of the screen; notes and effect timers in the top right corner start below it
	UPROPERTY(Config)
	FModUserSettingsInt MinimapRoom = FModUserSettingsInt(
		Value = 320,
		DefaultValue = 320,
		DisplayText = FText::FromString("Boxes in the top right start below (pixels; room for a minimap, 0 = none)"),
		MinValue = 0,
		MaxValue = 1000);

	// ---- Experience for kills by others ----

	UPROPERTY(Config)
	FModUserSettingsBool BystanderEnabled = FModUserSettingsBool(
		Value = true,
		DefaultValue = true,
		DisplayText = FText::FromString("Experience when others kill nearby"));

	// of the experience the game gives for that kill (the dead one's XPKillOrDefeatBounty)
	UPROPERTY(Config)
	FModUserSettingsInt BystanderPercent = FModUserSettingsInt(
		Value = 100,
		DefaultValue = 100,
		DisplayText = FText::FromString("Share of the kill's experience (%)"),
		MinValue = 0,
		MaxValue = 200);

	UPROPERTY(Config)
	FModUserSettingsInt BystanderMeters = FModUserSettingsInt(
		Value = 50,
		DefaultValue = 50,
		DisplayText = FText::FromString("Kills within (metres)"),
		MinValue = 5,
		MaxValue = 200);

	UPROPERTY(Config)
	FModUserSettingsBool BystanderNote = FModUserSettingsBool(
		Value = true,
		DefaultValue = true,
		DisplayText = FText::FromString("Note on screen"));
}
