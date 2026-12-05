# G1R_MegaMod for the official ModKit (0.4.2, not compiled yet)

This is an unofficial modification. It is not made, endorsed or supported by THQ Nordic.

Written entirely by AI; it may have bugs. Report problems as GitHub issues.

Since the game's 1.1 hotfix (2026-11-05) the game exits when UE4SS is loaded, so the UE4SS mod in `G1R_MegaMod/`
cannot run any more. This folder is the port to the game's own mod system (the ModKit of Feature Update 1): an
AngelScript mod package that the game compiles at start, with its settings in the game's own Options.

**State: written in the cloud, never compiled.** There is no AngelScript compiler outside the game. What was checked:
every type and member name against the ModKit's scripts and its native reference (`tools/check_as.py`: 0 unknown
names); every member against the class it is used on, every override against the parent class, out parameters
against their declared type (`tools/check_types.py`: 0 problems; it found nine `float` variables passed where the game
wants `float32`, fixed in 0.4.1). Syntax, other types and behaviour are known only after the first start with
`-as-development-mode` (compile errors are then listed). Every claim below about the game is SOURCE (the ModKit's
scripts / reference) or UNKNOWN; nothing is IN-GAME yet.

## Package

`G1R_MegaMod/` goes to `<game>/G1R/Mods/G1R_MegaMod/` (`deploy/install_modkit.py`, game closed). The game loads only
enabled mods: start it once with the Steam launch option `-ModManagementUI`, tick "MegaMod (unofficial)", Start Game
(or `-Mods="G1R_MegaMod"`: enabled for that start only). First start: add `-as-development-mode`.

| Folder | What |
|---|---|
| `GothicMod.json` | the package's description (name G1R_MegaMod, version 0.4.2) |
| `Script/G1R_MegaMod/Core` | shared helpers (`Mega::`), the notes queue, the game's original numbers (`UMegaMemory`) |
| `Script/G1R_MegaMod/Settings` | one settings class per module, generated from the module's `schema.lua` (`tools/gen_settings.lua`) |
| `Script/G1R_MegaMod/<Module>` | the modules |

## Modules

| Module | File | How it reaches the game | Not ported |
|---|---|---|---|
| xp | `Xp/MegaXp.as` | each experience gain is looked at 4x a second; the extra part goes through the game's `GiveExperience` | - |
| mining | `Mining/MegaMining.as` | the mining config's class default (ore per swing) from Strength, Dexterity, skill | extra-ore chance, endless veins, longer veins |
| magic | `Magic/MegaMagic.as`, `MegaMagicRules.as` | spell configs and definitions (class defaults, from the game's own numbers); damage: inheritance injection over `UGE_Ex_Damage` | - |
| locks | `Locks/MegaLocks.as`, `MegaLockData.as` | the hero's `AttributeSet_Lockpicking` (precision, durability) by skill level; "half" / "safe" read the lock of the running chest / door ability | the "put back now" button |
| movement | `Movement/MegaMovement.as` | `SpeedModifier` of hero and scavenger; the swim speed table's class default | - |
| intro | `Intro/MegaIntro.as` | inheritance injection over `ULoadingScreen_Intro`: the film's loading screen says it does not fit | the logos (they play before any script: the settings app's Game.ini line). Fallback for the film: the game's own launch option `-no-intro-cinematic` |
| melee | `Melee/MegaMelee.as` | `m_FakeSloppyCombos` of the game's settings; freeze and shake tables of `UGenericMeleeFeedback` | storing the flow helper in the profile |
| regen | `Regen/MegaRegen.as` | Mana / Health with the game's `TrySetAttributeBaseValue`; `State.OutMana` taken off after a step from zero | method choice (one way only) |
| wait | `Wait/MegaWait.as` | `UGameTimeSubsystem.SkipTime` / `AdvanceToClockTime` on a key | menu buttons (keys only) |
| mount | `Mount/MegaMount.as` | whistle watch, auto fix (riding block, fear, idle routine); the name: a text override written by the installer | the "report now" button |
| repopulate: crime | `Repopulate/MegaCrime.as` | inheritance injection over `UCrimeProcessingSubsystem.GetCrimeDefinition` (stand-in rules, as crime.lua) | forgetting old crimes; owners who hear a chest / door |
| repopulate: herbs, items | `Repopulate/MegaRegrowth.as` (generated, not in the repository) + `MegaRegrowthHours.as` | the spawners given again with the settings' refill hours (`UGothicModExt_WorldPoints`) | - |
| repopulate: creatures, chests | - | - | not ported: needs facts only the game can give (how a respawned creature's id looks, mod state in saves, a container's inventory at run time). A way found in the reference: every creature spawner is a `UWorldPointScript` (`OnWorldStart` calls `SpawnAIAgent`, `OnAIAgentSpawned` reports each one); `UWorldPointManager.CallGlobalEvent(name)` calls an event on the spawners, so injected spawners could answer an own respawn event. Unknown: whether far-away spawners get the event, and how the dead are told apart after a load |
| general, timers, keys | `UI/MegaHud.as` | widget extension of the crosshair widget: notes box, effect timers (active effects with a duration), key list; boxes in the top right start below the room kept for a minimap | letters choice, test note, pause-menu key line, other mods' keys, text size |
| extras: torch key | `Extras/MegaTorch.as` | the inventory's `TakeOutTorch` / `UnEquipItem` on a key (default T); not while down, talking, in a cutscene, riding, swimming. Stands in for G1R_PutAwayTorchRedux | hold to drop the torch (no call in the game's scripts drops an item from the hand) |
| extras: loot outlines | `Extras/MegaOutline.as` | every item lying within the distance (default 10 m, as the player had it) gets the game's focus outline (`UOutlineSubsystem.AddOutline`, stencil `OutlineAction`); items found with `UNearbyActorsSubsystem`, fallback `GetAllActorsOfClass`; F6 switches. Stands in for FocusNearbyPickups | - |
| extras: bystander experience | `Extras/MegaBystander.as` | at a death within the distance (default 50 m) the dead one's `XPKillOrDefeatBounty` is looked at; if the hero's experience did not rise by it within 2 s, the share (default 100 %) is given with `GiveExperience`. Stands in for BystanderXP | - |
| markers (map pins) | - | - | not ported: its pictures are loose PNG files; the ModKit takes pictures only as cooked content (an Unreal project) |
| othermods | - | - | not needed (it kept UE4SS mods apart) |

## Settings

In the game: Options, one page per module ("MegaMod: Experience", "MegaMod: Time", ...), "MegaMod: Extras" for the parts that stand in for other mods: 206 settings. Choices are
numbers (the text of the setting lists them: "1 as the game has it, 2 none, ..."). Keys are numbers:

| Number | Key |
|---|---|
| 0 | none |
| 1-26 | A-Z (Y = 25) |
| 27-36 | 0-9 |
| 37-48 | F1-F12 (F3 = 39) |
| 49-58 | number pad 0-9 |

Settings are stored by the game (GameUserSettings.ini). The UE4SS mod's `config.lua` files are not read: values have
to be set once in Options.

## Tools (`tools/`)

| Tool | What |
|---|---|
| `gen_settings.lua <module> [--check]` | settings class from the module's schema (Lua 5.4) |
| `gen_lockdata.py [--check]` | `Locks/MegaLockData.as` from the locks module's `lockdata.lua` |
| `gen_regrowth.py <G1R-Modkit/Script>` | `Repopulate/MegaRegrowth.as` from the ModKit's item spawner config (holds the game's item lists: made where the package is built, not committed) |
| `check_as.py <G1R-Modkit/Script> <reference site>` | every type and member name known to the ModKit or declared here |
| `check_types.py <G1R-Modkit/Script> <reference site>/script-reference` | members against the class they are used on (with the game's mixins), overrides and `Super::` against the parent class, variables passed to out parameters against the parameter's type |

## Changes

- 0.4.2 (2026-12-05): extras for mods without a version for game 1.1 (the player replaces the others: HUDMap by HUD
  and Map Improvements, FocusNearbyPickups by Quick Loot): torch key (T), outlines on loot within 10 m (F6),
  experience for kills by others within 50 m (100 %); notes and timers in the top right start below 320 pixels (room
  for the minimap). 12 settings on the page "MegaMod: Extras" (206 in all; this file said 234 before, a wrong count).
- 0.4.1 (2026-12-05): locks, movement, regen: the values read from the game's attributes are `float32` (the game's
  `TryGetAttributeCurrentValue` / `TryGetAttributeBaseValue` take `float32&`; `float` is a different type in this
  engine: nine certain compile errors). Package description without map pins (not ported). Install notes: how to
  enable the mod.
- 0.4.0 (2026-11-05): the port, never compiled.

## License notes (ModKit LICENSE.txt)

- The notice above is required in every mod (3.4).
- 3.8: no decompiling or disassembling of the game except through the ModKit's tools. Parts of this project's facts
  (DISASM, the research tools of the UE4SS era) came from such work; new work uses the ModKit's scripts and reference.
- 3.9: game content may not be used to train AI.
