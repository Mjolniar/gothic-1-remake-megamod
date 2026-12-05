# The player's other mods on game version 1.1 (checked 2026-12-05, cloud)

Since the 1.1 hotfix the game refuses UE4SS (HANDOFF section 0). This lists, for each other mod the player had
installed (`docs/history/PLAN.md`, table "Still installed besides the megamod"), whether a version for 1.1 exists.
Source: web search results of 2026-12-05 (Nexus Mods pages and listings; the pages themselves could not be opened from
the cloud: the network does not reach nexusmods.com). Versions and dates are as the listings showed them: confirm on
the page before anything is installed. Installing or replacing another author's mod is the player's decision
(CLAUDE.md section 1); nothing here was installed.

## Status per mod

| Installed mod | Runs on 1.1? | Option found | Source |
|---|---|---|---|
| HUDMap (minimap, alexz006) | no: UE4SS only; version 1.4 of 2026-07-14, no newer version found | **HUD and Map Improvements** (Gregory1985), version 6.0.0, built with the ModKit: minimap with themes, compass, tracking of marked NPCs on map / minimap / compass (3 s), moving and resizing every HUD element; installed through the game's Mod Manager; users of its UE4SS version 5 or older should remove that one | https://www.nexusmods.com/gothic1remake/mods/445, https://www.nexusmods.com/gothic1remake/mods/671 |
| G1R_AutoPickUpItemNative (area auto loot) | yes, per the listing: a native release for 1.1 without UE4SS, updated 2026-11-14; area pickup on foot and mounted, loot filter, theft rules, HUD icon; the old focused auto loot was removed. Known issue in the comments: an item picked up by hand less than 5 s before an area loot can be doubled | update from the same page | https://www.nexusmods.com/gothic1remake/mods/126 |
| G1R_ShowItemValueNative | yes, per the listing: "For Gothic 1 Remake 1.1 (no UE4SS required)"; which file is the 1.1 one was not clear | update from the same page | https://www.nexusmods.com/gothic1remake/mods/100 |
| G1R_PutAwayTorchRedux | unknown: no page with a 1.1 version found | - | - |
| G1R_RenderBridge | goes with the native mods above (drawing helper); whether the 1.1 releases still need it: unknown | - | - |
| BystanderXP | unknown: version 1.3.0 of 2026-06-27 is the newest found | - | https://www.nexusmods.com/gothic1remake/mods/325 |
| PLuaModLoader + FocusNearbyPickups (F6 outlines) | no: UE4SS Lua; its repository's last change is of 2026-06-12 (version 1.8.0) | **Quick Loot** (ModKit, Feature Update 1): picks up the highlighted loose item with an extra key, no corpses or containers; **Loot Marker (highlight nearby stuff)**: not checked whether it needs UE4SS | https://github.com/rocky6777/G1R-FocusNearbyPickups, https://www.nexusmods.com/gothic1remake/mods/689, https://www.nexusmods.com/gothic1remake/mods/570 |
| SharedModMenu (F2 menu) | no: UE4SS Lua, no newer version found | not needed by the megamod any more: the ModKit port puts its settings into the game's Options | - |
| SB_P pak "Snappier Blocking" | unknown: a .pak, not UE4SS; whether it still loads on 1.1 is not known | - | - |

Also seen: Gothic UI Customizer 2.3.2 (1.1, no UE4SS; HUD layout, dialogue fonts, enemy health values; works with HUD
and Map Improvements): https://www.nexusmods.com/gothic1remake/mods/698. Quest2HUD 2.0.0 moved to the game's own mod
system (needs ChinMods 0.3.2 or newer): https://www.nexusmods.com/gothic1remake/mods/498.

## What the megamod fills (0.4.2, the player's decision of 2026-12-05: replace and update all)

| Gap | Filled by | Not filled |
|---|---|---|
| PutAwayTorchRedux (key T) | `Extras/MegaTorch.as`: tap draws / puts away the torch | hold to drop (no such call in the game's scripts) |
| FocusNearbyPickups (F6, outlines within 10 m) | `Extras/MegaOutline.as`: the game's own focus outline on every item within the distance; Quick Loot does the picking up | - |
| BystanderXP (100 %, 50 m) | `Extras/MegaBystander.as`: the dead one's kill experience when the hero did not get it | - |
| HUDMap's place in the top right | HUD and Map Improvements draws the minimap; the megamod's notes and timers boxes in that corner start below it (setting, 320 px) | the megamod's map name pins (not ported, `modkit/README.md`) |

All OFFLINE until the package compiles and a session shows them (HANDOFF P8, P9).

## UE4SS on 1.1

Three community ways around the game's check were found. All of them get past a check the developer put in on
purpose ("please use the provided API"); the megamod does not use them (HANDOFF section 0). Listed so the player can
decide; none replaces the rule "Keep the existing UE4SS AngelScript Fix 0.4 loader" without his word.
- "UE4SS with AngelScript Fix - G1R 1.1 ready with Console" (version 1.0.0-2): the runtime loads as `G1RUE4SS.dll`
  (the game checks for `UE4SS.dll` at start and in the main menu); the game's executable is not changed. Its page says
  a mod may load with it without working. https://www.nexusmods.com/gothic1remake/mods/677
- "UE4SS Unlocker": an add-on to an existing UE4SS in `G1R/Binaries/Win64`; comments report it working on 1.1a
  (CL 176207) and also not working with the latest hotfix. https://www.nexusmods.com/gothic1remake/mods/676
- "Gothic-1-Remake-UE4SS-Enabler": patches the game's executable (keeps a backup).
  https://github.com/BAH4EC/Gothic-1-Remake-UE4SS-Enabler

## The game and the ModKit

- The ModKit repository is unchanged since 2026-10-29 (one commit, 619c2e6d): the 1.1 hotfix's "modkit fixes and
  improvements" changed no published script or reference.
- No game patch after the 1.1 hotfix was found (patch lists of 2026-12-05).
- Launch options the ModKit documents (`Documentation/reference/commandline-reference.md`): `-ModManagementUI` (the mod
  list), `-Mods="A,B"` (enable for one start), `-as-development-mode` (compile scripts from source, show errors),
  `-as-exit-on-error`, `-no-intro-cinematic` (skips the new-game film: the same as the intro module's setting).
