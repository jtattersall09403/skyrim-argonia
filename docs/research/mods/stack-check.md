# Stack check (staged profile, read from files, game not run)

Made by `python3 -I tools/stack_check.py` on the build VM, 2026-11-05, over ~/.argonia/stack/MO2 (53 mods, 19 plugins) and out/Argonia.esp. Rules: SKSE 2.3.1 PluginManager, runtime 1.7.104 packed 0x01070680; the loader reads SKSEPlugin_Version (flags: signatures, address library, struct layout) and refuses Query-only DLLs on AE. The struct-layout bit positions are from SKSE's PluginAPI.h as remembered, so a verdict is a read of the file, not a game run. Modlist is MO2 order (first row wins).

**What proves a stack now.** Version flags alone do not prove a DLL. On 2026-12-01 (#117) two DLLs that this table's
rules passed stopped the owner's game. `EM03SpellCrafting.dll` was built in 2025 with a CommonLibSSE-NG that decides
SE or AE by the minor version alone, so on 1.7.104 it looked for `version-1-7-104-0.bin` and raised a fatal popup.
SKSE refused `DynamicPersistentForms.dll`. The check is now in three parts:
1. `tools/stack_check.py --gate --profile NewWorld`. `stack.py push` runs it first and refuses on any fault. It also
   refuses an Address Library DLL built (PE time stamp) before its runtime family existed (1.7: 2026-08-20) unless
   the DLL lists the runtime, and it checks that the Address Library file and SKSE's runtime DLL are laid.
2. `stack.py menu --world NewWorld --coc ANWHelstrom`, the start proof. Before anything starts, `stack.ps1` as laid
   on the machine is parsed there by `pscheck.ps1` (`stack.py pscheck <files>`; `deploy.sh` parses every script it
   lays, `places_deploy.sh` its `stack.ps1`), and a parse error stops the step by file and line; pscheck's other kinds
   are printed as advice. A desktop job that ends in a terminating error writes it, with its line, into its log
   (`run.sh desktop`), so a job never ends with no output. The proof then starts the owner's own card command and passes only when
   SKSE reports the data loaded, with no DLL refused, no window other than the game's and no new crash log; it then
   waits 20 s for the main menu to settle (`ARGONIA_MENU_SETTLE` sets it), types `coc ANWHelstrom` into the console
   (a still of the console before Enter is kept at C:\argonia\logs\start-proof-<cell>-console.png) and, 90 s later,
   requires the game to be running with no popup or crash. A game standing at the main menu also meets that, so the
   proof then holds the engine's own evidence that the world was entered: it types `save ArgoniaStartProof` into the
   console (the game makes no save at the main menu), sends the save's header to the build VM and deletes the save.
   `stack.py` passes ("IN-WORLD OK") only when the header names a location that contains the cell's name in the
   travel menu (`newworld/sources/travel/menu.json`, "Helstrom" for ANWHelstrom); with no save it fails with "main
   menu reached, world not entered", unless the Papyrus log read after the quit holds more than its header (scripts
   ran, which they never do at the main menu): then it fails as "save refused in the world". With another location
   it fails as entered elsewhere. The rule is
   `start_proof_verdict`, tested in `tools/tests/test_stack_start_proof.py`. The still of the world is kept at
   C:\argonia\logs\start-proof-<cell>.png, for a person to look at, never as the evidence. Both
   `deploy.sh` and `places_deploy.sh` end with it. It never moves the player: walks in the world are the owner's. Before it sends anything, `places_deploy.sh` holds the world file, the place layer and the proving ground's plugin to their borders (`nwborders check`).
   After the 90 s it quits the game by the console's `qqq`, because the game writes its Papyrus log out only when
   it quits (a killed game left a log of 4 lines). It then reads that log (`Logs\Script\Papyrus.0.log`; `stack.ps1`
   sets Skyrim.ini `[Papyrus] bEnableLogging=1` at every card) and fails on any line of a missing or unbound script
   ("Cannot open store for class", "Unable to bind script", "base types do not match", "cannot be bound", "missing
   script") whose script is in neither allow-list. It also fails when the game did not quit by the console or no log
   was written. A log that holds only its 4-line header is reported as "PAPYRUS NOT READ". Every such log so far
   came from a start whose coc had not entered the world (no script runs at the main menu), so it is a sign of that
   fault, which the save evidence now fails, not of a log written late. `PAPYRUS_ALLOW` in `tools/stack_check.py` accepts five property lines of the first read, each with
   its reason: four vanilla MQ101 scenes, whose aliases are empty because a coc start never runs the Helgen
   opening, and Odin's `ODN_PopulateList_Script`, whose Dawnguard spell list property points at a form of another
   type in Odin's own plugin.
3. The script check, part of the gate in 1. For every plugin in the profile's `plugins.txt`, every script its
   records attach (the VMAD of each record: its scripts, a quest's, topic's, package's, perk's or scene's fragment
   script, and a quest's alias scripts) must be laid as a compiled script: loose in a mod's `Scripts` folder, inside
   a BSA named after an active plugin, or in the game's `Skyrim - Misc.bsa`. Each laid script's parent, and that
   parent's parent, read from the `.pex` header, must be laid too. A script attached only to forms of Update.esm,
   the DLCs or the Creation Club masters is theirs, and it is trusted, because the build machine holds `Skyrim -
   Misc.bsa` but not their archives. The trust was proven on 2026-12-01: every such script of USSEP's (29, of the
   fishing, survival and ccBGSSSE025 masters) was found in the play machine's own archives. A missing script is a
   fault unless `SCRIPT_ALLOW` in `tools/stack_check.py` names the plugin and script with its reason. The
   allow-list holds eight entries today:
   - USSEP, `ccBGSSSE001_SpeedEnchScript`: the fishing master's script on a Skyrim.esm effect. It is in
     `ccBGSSSE001-Fish.bsa` on the play machine, and the build machine does not hold that archive.
   - USSEP, `QF_Caravans_0003ACDB`: no archive of the owner's install holds it. Bethesda's caravans quest names a
     fragment file that the game never shipped, and USSEP carries the record unchanged.
   - BosmerArmorMATY743.esm (laid by the BM&V row), six `TIF__0200BAA9` to `TIF__0200BAAE`: these are laid
     nowhere, on the play machine too. They are the end fragments of the pack's follower lines (hire and dismiss),
     and the author never shipped them. The lines play, but the follower does not join or leave. This is an open
     fault, held for a decision on a fix of ours or a change to the row, and it is not accepted.
4. A row whose DLL cannot run on the pin is set to `profile: held` with `held_why` in `mods/dependencies.json`, and
   it is not laid.

The script check's first run (2026-12-01) found two laid mods whose scripts did not bind:
- Ultimate Dodge Mod.esp (row `tudmr`): its 21 `UD*` scripts are in none of TUDMR's files. TUDMR is only roll
  clips for The Ultimate Dodge Mod, whose plugin scripts and behaviour are a download that is not on Nexus. The
  row laid the plugin from its first stage (2026-11-05), so its quests never bound. The dodge itself is TK Dodge RE
  (since 2026-11-06), which plays these clips and does not need the plugin. The row now lays `Data/meshes` alone.
- HarvestOverhaul_Redone.esp: the row picked `00 Required Files/Scripts/*`, and a pick ending in `/*` lays the
  folder's contents at the top of Data, so the five scripts landed beside the plugin, outside `Scripts`. The same
  happened to its Interface, Meshes and Textures files. This dated from the row's first stage (commit 14856e7f1,
  2026-11-30). The row now picks the four folders whole.

## 1. SKSE DLLs for runtime 1.7.104 (SKSE 2.3.1 loader rules)

| DLL | mod (wins) | plugin name / version | verdict | reason |
|---|---|---|---|---|
| AnimationMotionRevolution.dll | amr-1.7.104 | AnimationMotionRevolution 1.5.4 | loads | signatures; struct-safe flag set. Shadows: amr (loads). |
| AnimationQueueFix.dll | animation-queue-fix | AnimationQueueFix 1.0.2 | loads | signatures; struct-safe flag set. |
| CommunityShaders.dll | community-shaders | CommunityShaders 1.9.1 | loads | signatures; struct-safe flag set. |
| ConsoleUtilSSE.dll | consoleutilsse-ng | ConsoleUtilSSE 1.6.1 | loads | signatures; struct-safe flag set. |
| CrashLogger.dll | crash-logger | CrashLogger 1.27.0 | loads | signatures; struct-safe flag set. |
| dTryHitStop.dll | stop-on-slash-1.7 | dTryHitStop 2.2.1 | loads | signatures; struct-safe flag set. Shadows: stop-on-slash (refused). |
| EldenCounter.dll | elden-counter-1.7 | EldenCounter 1.3.1 | loads | signatures; struct-safe flag set. Shadows: elden-counter (refused). |
| EngineFixes.dll | engine-fixes | EngineFixes 7.0.0 | loads | signatures; struct-safe flag set. |
| FreeClimb.dll | freeclimb | FreeClimb 0.2.67 | loads | lists 1.7.104 in compatibleVersions. |
| Fuz Ro D'oh.dll | fuz-ro-doh | Fuz Ro D'oh 2.6.1004 | loads | lists 1.7.104 in compatibleVersions. |
| MCMHelper.dll | mcm-helper | MCMHelper 1.6.3 | loads | signatures; struct-safe flag set. |
| msdia140.dll | crash-logger | -  | unknown | not an SKSE plugin (no SKSEPlugin_Version or _Query export). |
| OpenAnimationReplacer.dll | open-animation-replacer | OpenAnimationReplacer 3.2.1 | loads | signatures; struct-safe flag set. |
| PapyrusUtil.dll | papyrusutil | PapyrusUtil 0.0.0 | loads | lists 1.7.104 in compatibleVersions. |
| PayloadInterpreter.dll | payload-interpreter-1.7.104 | PayloadInterpreter 1.0.0 | loads | signatures; struct-safe flag set. Shadows: payload-interpreter (loads). |
| po3_PapyrusExtender.dll | po3-papyrus-extender | powerofthree's Papyrus Extender 6.5.2 | loads | lists 1.7.104 in compatibleVersions. |
| po3_SpellPerkItemDistributor.dll | spid | Spell Perk Item Distributor 7.0.0 | loads | signatures; struct-safe flag set. |
| po3_Tweaks.dll | po3-tweaks | powerofthree's Tweaks 1.17.1 | loads | signatures; struct-safe flag set. |
| SKSEMenuFramework.dll | skse-menu-framework | SKSEMenuFramework 3.14.0 | loads | signatures; struct-safe flag set. |
| SmoothCam.dll | smoothcam | SmoothCam 0.0.1 | loads | signatures; struct-safe flag set. |
| SSEDisplayTweaks.dll | ssedisplaytweaks | SSEDisplayTweaks 0.0.81 | loads | signatures; struct-safe flag set. |
| TrueDirectionalMovement.dll | true-directional-movement | TrueDirectionalMovement 2.3.1 | loads | signatures; struct-safe flag set. |
| TrueHUD.dll | truehud | TrueHUD 1.1.10 | loads | signatures; struct-safe flag set. |

Refused: none.

## 2. Masters (load order = plugins.txt, then Argonia.esp)

20 plugins checked; 0 with a problem.

## 3. Files laid by two mods (winner over loser = higher priority over lower)

| winner | loser | files |
|---|---|---|
| amr-1.7.104 | amr | 1 |
| elden-counter-1.7 | elden-counter | 1 |
| payload-interpreter-1.7.104 | payload-interpreter | 1 |
| stop-on-slash-1.7 | stop-on-slash | 1 |

- amr-1.7.104 over amr: SKSE/Plugins/AnimationMotionRevolution.dll
- elden-counter-1.7 over elden-counter: SKSE/Plugins/EldenCounter.dll
- payload-interpreter-1.7.104 over payload-interpreter: SKSE/Plugins/PayloadInterpreter.dll
- stop-on-slash-1.7 over stop-on-slash: SKSE/Plugins/dTryHitStop.dll

## Findings

- No DLL is refused and no master is missing or out of order; no fix to make.
- Each of the four shadowed pairs (amr, elden-counter, payload-interpreter, stop-on-slash) is won by the 1.7 build. The shadowed 1.6-era Elden Counter and Stop On Slash are the refused ones, so the 1.7 rows must stay above them; the old rows can be dropped (a row to drop, not done).
- msdia140.dll (Crash Logger) is a support DLL, not a plugin.
- No loose file is laid by two mods beyond those four DLLs: no .esp/.esm/.hkx overrides.
- Address Library: versionlib-1-7-104-0.bin is staged (address-library mod), so the address-library DLLs have their bin.
