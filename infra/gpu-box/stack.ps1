# The Argonia profile on the game machine (chunk 0.2 §b), laid over Data and taken off exactly. stack.py stages and
# pushes C:\argonia\MO2\mods\<id>\ and the profile; this script does the machine's half.
#   stack.ps1 off                  Data back to the vanilla install exactly (every file not in vanilla-data-files.txt
#                                  removed, Plugins.txt cleared)
#   stack.ps1 on                   off, then every mod in the profile's modlist hard-linked into Data, lowest priority
#                                  first (a later mod's file replaces an earlier one), the controlmap, Plugins.txt
#   stack.ps1 pandora              on, Pandora run on that Data into the pandora-output mod, then on again (desktop session)
#   stack.ps1 menu                 the start proof: the card command, then the main menu, SKSE refusals, popups, plugin logs
#   stack.ps1 verify [-Full]       every laid file's hash against installed.json (cached by size and mtime; -Full rehashes)
#   stack.ps1 play-vanilla | play-modded [-Wait]   switch, then launch (the owner's stream cards)
#   stack.ps1 play-newworld [-Wait]  the same for the NewWorld profile (its own card, "Argonia: New World")
#   -Hand                          on, menu and the play cards also lay the agents' hand plugin (ours\derived-hand:
#                                  ArgoniaHandState, staged by deploy.sh; docs/design/agent-walks.md); never on the
#                                  owner's cards, so his game never holds it
#   -Proof                         with -Hand, NewWorld only: also lay the proving ground's stations plugin
#                                  (ours\proof\ArgoniaProvingGround.esp, last) and the recorder with its station files
#                                  (ours\derived-proof, staged by proof_plugin.sh; docs/design/block-test.md); never on
#                                  the owner's cards, and the next `on` without it takes both off again
#   -Bench <esp>                   play-newworld and menu only, never the owner's cards: after `on`, Data's places plugin
#                                  is replaced by this bench build (tools/places/bench.py, infra/gpu-box/bench_deploy.sh)
#                                  and stack-state\bench says so; every `on` lays the checked plugin back and clears it, and
#                                  a card that finds a bench game running closes it first, so the owner never plays one
#   -BenchScenes <esp>             with -Bench: Data's scenes plugin is replaced by this one (plugin.sh scenes built
#                                  over the bench's places plugin); `on` lays the deployed one back
#   -BenchWorld <esm>              with -Bench: Data's world file is replaced by this one too (a bench plugin written
#                                  against a world file newer than the deployed one); `on` lays the deployed one back
#   -World Argonia|NewWorld        the profile on/verify/menu use (default: the one laid last, else Argonia). NewWorld
#                                  is Argonia's stack plus the new-world rows, with ours\newworld\ArgoniaNewWorld.esm last
#   stack.ps1 play-modded -Shaders on|off [-Wait]   the same with Community Shaders' DLL laid or set aside (the
#                                  owner's on/off comparison, #16); the next `on` lays it again (exact undo)
param([Parameter(Mandatory)][string]$Cmd, [switch]$Wait, [switch]$Full, [ValidateSet('', 'on', 'off')][string]$Shaders = '',
      [ValidateSet('', 'Argonia', 'NewWorld')][string]$World = '', [string]$Coc = '', [switch]$MachineSaves, [switch]$Hand, [switch]$Proof, [string]$Bench = '', [string]$BenchWorld = '', [string]$BenchScenes = '')
$ErrorActionPreference = 'Stop'
$Game = 'C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition'
$Data = "$Game\Data"
$Root = 'C:\argonia'
$Mo2 = "$Root\MO2"
$State = "$Root\stack-state"
if (-not $World) { $World = if (Test-Path "$State\world") { (Get-Content "$State\world" -TotalCount 1).Trim() } else { 'Argonia' } }
$Profile = "$Mo2\profiles\$World"
$Installed = if ($World -eq 'Argonia') { "$Mo2\installed.json" } else { "$Mo2\installed-$World.json" }
# our own plugins this profile lays last, in order (Argonia.esp; the new world's master after it)
$OursPlugins = @(@{ name = 'Argonia.esp'; src = "$Root\ours\Argonia.esp" })
if ($World -eq 'NewWorld') { $OursPlugins += @{ name = 'ArgoniaNewWorld.esm'; src = "$Root\ours\newworld\ArgoniaNewWorld.esm" } }
# the world map's markers the world file lacks (plugin.sh markers), straight after it
if ($World -eq 'NewWorld' -and (Test-Path "$Root\ours\newworld\ArgoniaMapMarkers.esp")) { $OursPlugins += @{ name = 'ArgoniaMapMarkers.esp'; src = "$Root\ours\newworld\ArgoniaMapMarkers.esp" } }
# the place layer (places_deploy.sh): Helstrom and the other built places, an ESP over the world ESM, last
if ($World -eq 'NewWorld') { $OursPlugins += @{ name = 'ArgoniaNWPlaces.esp'; src = "$Root\ours\newworld\ArgoniaNWPlaces.esp" } }
# the places' town and arrival scenes (plugin.sh scenes): their speakers are the places plugin's people, so after it
if ($World -eq 'NewWorld') { $OursPlugins += @{ name = 'ArgoniaScenes.esp'; src = "$Root\ours\newworld\ArgoniaScenes.esp" } }
# the new world's quests (plugin.sh quests): their people and doors are the places plugin's, and the opening quest
# overrides Argonia.esp's MQ101, so after them all
# the block proof's lay leaves it out: its stations start from the world's own start, with no story running
if ($World -eq 'NewWorld' -and -not ($Proof -and $Hand) -and (Test-Path "$Root\ours\newworld\ArgoniaQuests.esp")) { $OursPlugins += @{ name = 'ArgoniaQuests.esp'; src = "$Root\ours\newworld\ArgoniaQuests.esp" } }
# the proving ground's stations (plugin.sh pg-test), for an agent's block proof only (-Proof): last, over them all
$Proof = $Proof -and $Hand -and $World -eq 'NewWorld'
if ($Proof) { $OursPlugins += @{ name = 'ArgoniaProvingGround.esp'; src = "$Root\ours\proof\ArgoniaProvingGround.esp" } }
# derived folders laid over every mod (decision 0014): ours\derived\<name> in both worlds; ours\derived-NewWorld\<name>
# (the new world's LOD, infra/gpu-box/lod.sh) in the NewWorld profile only
$Derived = @("$Root\ours\derived") + @(if ($World -eq 'NewWorld') { "$Root\ours\derived-NewWorld" }) + @(if ($Hand) { "$Root\ours\derived-hand" }) + @(if ($Proof) { "$Root\ours\derived-proof" })
$Prefs = "$env:LOCALAPPDATA\Skyrim Special Edition"
New-Item -ItemType Directory -Force $State, $Prefs | Out-Null

# Files the game or a mod writes into Data and must keep across off/on (else Community Shaders greets every launch
# as a new install): saved under $State\keep by off, put back by on, never hashed by verify.
$Keep = @('SKSE\Plugins\CommunityShaders\SettingsUser.json', 'SKSE\Plugins\CommunityShaders\SettingsDefault.json',
          'SKSE\Plugins\CommunityShaders_ImGui.ini')

# Progress of a profile switch for the splash (splash.ps1): "phase|done|total" in $State\progress.txt, replaced
# whole (write then rename), at most four times a second; phase 'files' while files are laid or removed, 'done' after.
$script:ProgT = [DateTime]::MinValue
function Set-Progress($Phase, $Done, $Total, [switch]$Force) {
  if (-not $Force -and ([DateTime]::UtcNow - $script:ProgT).TotalMilliseconds -lt 250) { return }
  $script:ProgT = [DateTime]::UtcNow
  $f = "$State\progress.txt"; $t = "$f.tmp"
  [IO.File]::WriteAllText($t, "$Phase|$Done|$Total")
  if (Test-Path $f) { [IO.File]::Replace($t, $f, [NullString]::Value) } else { [IO.File]::Move($t, $f) }
}
# The written key of "this profile, for this start, is laid in Data" ($State\laid-key): the profile, the flags that
# change what is laid (-Hand, -Proof) and a fingerprint of every source the lay reads outside the mod folders' files
# (profile lists, installed record, our plugins, ini, SEQ, scripts, controlmap, each derived folder's send marks).
# Written last by `on`; removed first by `on`, by `off` and by everything else that writes into Data afterwards (a
# bench lay, Shaders off, the LOD tools' links, a deploy). Only the owner's play-newworld start reads it: equal means
# Data is what the check would make it, so the whole-folder check is skipped (item 4 of #131).
function Get-LayKey {
  $p = [Collections.Generic.List[string]]::new()
  $p.Add("$World|hand=$([bool]$Hand)|proof=$([bool]$Proof)")
  $files = @("$Profile\modlist.txt", "$Profile\plugins.txt", $Installed, "$Root\infra\vanilla-data-files.txt", "$Root\ours\Argonia.ini", "$Root\ours\newworld\ArgoniaCatchUp.txt", "$Root\controls\controlmap.txt") +
    @($OursPlugins | % { $_.src }) + @(Get-ChildItem "$Root\ours\SEQ\*.seq", "$Root\ours\newworld\SEQ\*.seq", "$Root\ours\scripts\*.pex" -EA SilentlyContinue | % FullName)
  foreach ($d in @($Derived | % { Get-ChildItem $_ -Directory -EA SilentlyContinue })) { $files += @(Get-ChildItem $d.FullName -Force -File -EA SilentlyContinue | ? { $_.Name -in '.sent', '.stamp' } | % FullName) }
  foreach ($f in $files) { $i = Get-Item -LiteralPath $f -EA SilentlyContinue; $p.Add($(if ($i) { "$f|$($i.Length)|$($i.LastWriteTimeUtc.Ticks)" } else { "$f|none" })) }
  $sha = [Security.Cryptography.SHA256]::Create()
  ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes(($p -join "`n")))) -replace '-', '').ToLower()
}
function Clear-LayKey { Remove-Item "$State\laid-key" -Force -EA SilentlyContinue }
function Get-Mode { if (Test-Path "$State\mode-on") { 'on' } else { 'off' } }
function Wait-Steam {
  # Steam restarts itself to apply an update about 5–6 min after a boot (bootstrap_log "Checking for available
  # updates" then "Startup"); every launch before that died within 30 s with no SKSE log, every launch after it
  # lived (2026-11-02, nine launches). So: the client (steamwebhelper) must be up and steam.exe itself at least
  # 150 s old; a Steam restart resets its start time and the wait begins again. Up to 12 min. Every launch path.
  # Steam gone altogether (its self-update restart sometimes never comes back: no steam.exe for an hour on Paris,
  # 2026-11-03 04:20, two launches lost to a 12 min wait): start it after 30 s without one.
  $w = 0; $age = 0
  while ($w -lt 720) {
    $st = Get-Process steam -EA SilentlyContinue | Sort-Object StartTime | Select-Object -First 1
    if (-not $st -and $w -ge 30) {
      $exe = "C:\Program Files (x86)\Steam\steam.exe"
      if (Test-Path $exe) { Start-Process $exe -ArgumentList '-silent'; "steam: not running, started it" }
    }
    $age = if ($st) { ((Get-Date) - $st.StartTime).TotalSeconds } else { 0 }
    if ($st -and (Get-Process steamwebhelper -EA SilentlyContinue) -and $age -ge 150) { break }
    Start-Sleep 5; $w += 5
  }
  "steam: client up, steam.exe $([int]$age) s old, waited $w s"
}

# Skyrim fills the current desktop (sunshine-prep.ps1 sized it to the client) and keeps running without focus,
# so a reconnect or a click elsewhere never pauses it.
function Set-GameWindow {
  # The display's real pixels (Screen.Bounds is DPI-scaled), from the mode sunshine-prep.ps1 set.
  . C:\argonia\infra\display.ps1 -Cmd modes
  Add-Type -AssemblyName System.Windows.Forms
  $cur = Get-CurrentMode ([System.Windows.Forms.Screen]::AllScreens | ? Primary).DeviceName
  $b = @{ Width = $cur.W; Height = $cur.H }
  $docs = "$env:USERPROFILE\Documents\My Games\Skyrim Special Edition"
  # A machine where the Skyrim launcher never ran has no ini files yet; make them as the launcher does, from the game's
  # own presets (a fresh g4dn had none, and every card failed here, 2026-11-06).
  New-Item -ItemType Directory -Force $docs | Out-Null
  if (-not (Test-Path "$docs\SkyrimPrefs.ini")) { Copy-Item "$Game\High.ini" "$docs\SkyrimPrefs.ini" }
  if (-not (Test-Path "$docs\Skyrim.ini")) { Copy-Item "$Game\Skyrim_Default.ini" "$docs\Skyrim.ini" }
  $set = {
    param($file, $section, $values)
    # The key is set inside its own section, and a copy of it under any other section is dropped: the first match
    # anywhere had put bShowCompass=0 under [Display], and the game kept [Interface]'s bShowCompass=1 (game-7).
    $lines = [System.Collections.Generic.List[string]](Get-Content $file)
    foreach ($k in $values.Keys) {
      $pat = "^$([regex]::Escape($k))="
      $cur = ''; $kept = [System.Collections.Generic.List[string]]::new()
      foreach ($l in $lines) { if ($l -match '^\[(.+)\]$') { $cur = $Matches[1] }; if (-not ($l -match $pat -and $cur -ne $section)) { $kept.Add($l) } }
      $lines = $kept
      $s = $lines.IndexOf("[$section]"); if ($s -lt 0) { $lines.Add("[$section]"); $s = $lines.Count - 1 }
      $e = $s + 1; while ($e -lt $lines.Count -and -not ($lines[$e] -match '^\[')) { $e++ }
      $i = -1; for ($j = $s + 1; $j -lt $e; $j++) { if ($lines[$j] -match $pat) { $i = $j; break } }
      if ($i -ge 0) { $lines[$i] = "$k=$($values[$k])" } else { $lines.Insert($s + 1, "$k=$($values[$k])") }
    }
    $lines | Set-Content $file -Encoding ASCII
  }
  & $set "$docs\SkyrimPrefs.ini" 'Display' @{ 'iSize W' = $b.Width; 'iSize H' = $b.Height; 'bFull Screen' = 0; 'bBorderless' = 1 }
  & $set "$docs\Skyrim.ini" 'General' @{ 'bAlwaysActive' = 1 }
  # Saves (owner, #124: "Don't overwrite my saves"): a start the machine makes for itself (stack.py menu: the start
  # proof's console save, the update's new game and whatever the game autosaves meanwhile) saves into a folder of its
  # own, ArgoniaMachineSaves, beside the owner's Saves; his own cards (no -MachineSaves) set the game back to Saves.
  # The key is the game's own: SkyrimSE.exe holds the setting sLocalSavePath:General, default "Saves".
  & $set "$docs\Skyrim.ini" 'General' @{ 'sLocalSavePath' = $(if ($MachineSaves) { 'ArgoniaMachineSaves\' } else { 'Saves\' }) }
  # The main menu plays the owner's Black Marsh Overture, the soundtrack's theme slot as laid (Data\Music\argonia\theme.wav),
  # in place of the engine's default \Data\Music\Special\MUS_MainTheme.xwm: the game's own setting sMainMenuMusic names the
  # file, so no game file is replaced (read from SkyrimSE.exe: sMainMenuMusic:General and that default)
  & $set "$docs\Skyrim.ini" 'General' @{ 'sMainMenuMusic' = '\Data\Music\argonia\theme.wav' }
  # the auto-vanity camera: after fAutoVanityModeDelay seconds idle the camera orbits the player and no first-person
  # switch takes; never in the studio
  & $set "$docs\Skyrim.ini" 'Camera' @{ 'fAutoVanityModeDelay' = 1000000 }
  # Quest markers start off on the map and over the target in the world; the places' own map markers stay (owner,
  # chat, 2026-12-12: "Make default settings be quest markers off ... Keep normal map markers for places on"). The
  # Argonia page's "Quest markers" switch (default off, mcm/MCM/Config/Argonia/settings.ini) sets the same two keys.
  # Subtitles for what people say to each other as well as to the player (general subtitles), so that unvoiced lines
  # overheard in a town (hellos, a place's arrival and town scenes, timed by Fuz Ro D-oh) are read at walking distance
  # (docs/design/town-character.md).
  # The compass bar starts off (owner, 2026-12-06): Simple Compass Hud Widget's small dial shows the facing instead, and
  # the settings page "Argonia" (ARG_Settings, switch "Compass bar") turns the bar back on.
  & $set "$docs\SkyrimPrefs.ini" 'Interface' @{ 'bShowCompass' = 0; 'bDialogueSubtitles' = 1; 'bGeneralSubtitles' = 1 }
  # Light shafts: the engine's volumetric lighting, linked per weather (WTHR HNAM, lane 1.15-r6-light); off by default in the prefs the stack writes.
  & $set "$docs\SkyrimPrefs.ini" 'Display' @{ 'bVolumetricLightingEnable' = 1 }
  & $set "$docs\SkyrimPrefs.ini" 'GamePlay' @{ 'bShowQuestMarkers' = 0; 'bShowFloatingQuestMarkers' = 0 }
  # Draw distances: Bethesda's own Ultra preset (the game's Ultra.ini; the machine ran High's LOD switch distances and
  # lower fades): distant LOD switches to coarser levels later, and objects, items and actors fade later inside the
  # loaded cells. bEnableLandFade=0 stops terrain flickering
  # as new areas load (sheson, dyndolod.info Help/xLODGen). Owner walk 5, 2026-11-10 (LOD lane).
  & $set "$docs\SkyrimPrefs.ini" 'TerrainManager' @{ 'fBlockLevel0Distance' = '60000.0000'; 'fBlockLevel1Distance' = '90000.0000'; 'fBlockMaximumDistance' = '250000.0000'; 'fTreeLoadDistance' = '75000.0000'; 'fSplitDistanceMult' = '1.5000' }
  & $set "$docs\SkyrimPrefs.ini" 'LOD' @{ 'fLODFadeOutMultObjects' = '30.0000'; 'fLODFadeOutMultItems' = '10.0000'; 'fLODFadeOutMultActors' = '15.0000' }
  # The game's own grass reaches the edge of the loaded cells, where the far landscape's grass begins (8,192 to 12,288
  # units off). At Ultra's 7000 with its fade of 1000 the near grass ends 8,000 units off and a player at eye height sees a
  # bare ring of ground, then far grass (seen at two open stands, 2026-12-27, #131 item 24).
  foreach ($f in 'SkyrimPrefs.ini', 'Skyrim.ini') {
    & $set "$docs\$f" 'Grass' @{ 'fGrassStartFadeDistance' = '13000.0000'; 'fGrassMaxStartFadeDistance' = '13000.0000'; 'fGrassFadeRange' = '2000.0000' }
  }
  & $set "$docs\Skyrim.ini" 'Display' @{ 'bEnableLandFade' = 0 }
  # Skyrim does not declare DPI awareness, so on a scaled desktop Windows enlarges its window past the screen edge.
  $layers = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers'
  New-Item -Path $layers -Force | Out-Null
  Set-ItemProperty -Path $layers -Name "$Game\SkyrimSE.exe" -Value '~ HIGHDPIAWARE'
  # Third person only (owner, 2026-10-29): scrolling in stops before first person.
  & $set "$docs\Skyrim.ini" 'Camera' @{ 'fMinCurrentZoom' = '0.1' }
  # The third-person camera's near plane (owner #118 item 6, the camera showing through walls and ceilings indoors).
  # The camera collision (the engine's camera caster, which SmoothCam calls with a 15-unit sphere) holds the camera's
  # centre 15 units off a wall, but at the game's default near plane of 15 the corners of the near plane lie about
  # 22 units out at a 16:9 screen (15 x 1.46 at the default 70-degree field of view), so the screen's edges cut into
  # the wall. At 10 the corners lie at about 14.6, inside the sphere, so nothing the collision keeps out is drawn.
  & $set "$docs\Skyrim.ini" 'Display' @{ 'fNearDistance' = '10.0000' }
  # The Papyrus log, so a smoke run can read script errors (a missing native from a cut helper mod reads
  # "Unable to bind" or "Cannot call"); a dev machine's setting, never a player's.
  & $set "$docs\Skyrim.ini" 'Papyrus' @{ 'bEnableLogging' = 1; 'bEnableTrace' = 1; 'bLoadDebugInformation' = 1 }
}

function Focus-Skyrim {
  $p = Get-Process SkyrimSE -EA SilentlyContinue | Select -First 1
  if (-not $p) { return $false }
  Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Fg { [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c); }
'@
  [void][Fg]::ShowWindow($p.MainWindowHandle, 9); [void][Fg]::SetForegroundWindow($p.MainWindowHandle)
  return $true
}

# Processes that hold Data's files open: wait at most 30 s for them to exit, then fail naming them (game-12: the
# deploy's and LOD's fresh lay died on an IOException deleting SkyUI_SE.bsa that a leftover xLODGen held).
function Wait-DataFree {
  $names = 'SkyrimSE', 'skse64_loader', 'xLODGenx64', 'TexGenx64', 'DynDOLODx64', 'LODGenx64*', 'Texconv*'
  for ($i = 0; $i -lt 30; $i++) { if (-not (Get-Process $names -EA SilentlyContinue)) { return }; Start-Sleep 1 }
  $held = (Get-Process $names -EA SilentlyContinue | % { "$($_.ProcessName) ($($_.Id))" }) -join ', '
  throw "Data is held by $held after 30 s; quit or kill it first"
}

switch ($Cmd) {
  'on' {
    Wait-DataFree
    Clear-LayKey
    # One Community Shaders cache per card: the cards lay different shader sources (the New World card adds height
    # fog), so one shared Data\ShaderCache was recompiled (~11 min) at every switch of card. The leaving card's cache
    # is parked in $Root\shadercache\<card> and the arriving card's laid back; Data\ShaderCache\argonia-card names it.
    $sc = "$Data\ShaderCache"; $was = if (Test-Path "$sc\argonia-card") { (Get-Content "$sc\argonia-card" -TotalCount 1).Trim() } elseif (Test-Path "$State\world") { (Get-Content "$State\world" -TotalCount 1).Trim() } else { '' }
    if ($was -and $was -ne $World -and (Test-Path $sc)) {
      New-Item -ItemType Directory -Force "$Root\shadercache" | Out-Null; Remove-Item "$Root\shadercache\$was" -Recurse -Force -EA SilentlyContinue
      Set-Content "$sc\argonia-card" $was -Encoding ASCII; Move-Item $sc "$Root\shadercache\$was"
      if (Test-Path "$Root\shadercache\$World") { Move-Item "$Root\shadercache\$World" $sc; "shader cache: $was parked, $World laid" } else { "shader cache: $was parked; none kept for $World" }
    }
    New-Item -ItemType Directory -Force $sc | Out-Null; Set-Content "$sc\argonia-card" $World -Encoding ASCII
    # Laid in place (game-12): what the profile lays is mapped first (the highest priority wins); a Data file that
    # already is that file (a hard link to it: the same length and write time) is left alone, so an unchanged file
    # is never deleted; everything else that is not vanilla goes, as `off` does.
    foreach ($k in $Keep) { if (Test-Path "$Data\$k") {
      New-Item -ItemType Directory -Force (Split-Path "$State\keep\$k") | Out-Null; Copy-Item "$Data\$k" "$State\keep\$k" -Force } }
    Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class HL {
      [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
      public static extern bool CreateHardLink(string link, string target, IntPtr sa); }'
    $order = @(Get-Content "$Profile\modlist.txt" | ? { $_ -like '+*' } | % { $_.Substring(1) })
    [array]::Reverse($order)  # modlist.txt lists the highest priority first; lay the lowest first
    $want = @{}
    foreach ($m in $order) {
      $src = "$Mo2\mods\$m"
      if (-not (Test-Path $src)) { continue }
      foreach ($f in [IO.Directory]::EnumerateFiles($src, '*', 'AllDirectories')) { $want[$f.Substring($src.Length).ToLower()] = $f }
    }
    # Derived folders (decision 0014: made at install on the build VM from the player's mods, sent by deploy.sh to
    # ours\derived\<name>, e.g. argonia-ground's textures with mips and normals): over every mod
    foreach ($d in @($Derived | % { Get-ChildItem $_ -Directory -EA SilentlyContinue })) {
      # a folder's own send marks (.sent, .stamp) stay in the folder, never laid
      foreach ($f in [IO.Directory]::EnumerateFiles($d.FullName, '*', 'AllDirectories')) { if ([IO.Path]::GetFileName($f) -in '.sent', '.stamp') { continue }
        $want[$f.Substring($d.FullName.Length).ToLower()] = $f } }
    $vanilla = @{}; Get-Content "$Root\infra\vanilla-data-files.txt" | % { $vanilla[$_.ToLower()] = 1 }
    # what goes and what is laid are listed first, so the splash can count them (a file that goes is never wanted)
    # The player's own settings, written in Data by the game's menus (MCM Helper's MCM\Settings\<mod>.ini, a plugin's
    # ini or json in SKSE\Plugins), are his: no lay deletes one that no mod lays (2026-12-13, card
    # tool:update-wipes-mcm-settings: the lay deleted his fRollDistance from MCM\Settings\Argonia.ini)
    $playerSettings = '^\\?(mcm\\settings\\|skse\\plugins\\.+\.(ini|json|toml)$)'
    $playerKept = 0
    $gone = @(foreach ($f in @([IO.Directory]::EnumerateFiles("\\?\$Data", '*', 'AllDirectories'))) {
      $rel = $f.Substring($f.IndexOf('\Data\') + 5).ToLower()   # with its leading \, as $want's keys
      if (-not $want.ContainsKey($rel) -and $rel -match $playerSettings) { $playerKept++; continue }
      if (-not ($want.ContainsKey($rel) -or $vanilla[$rel.Substring(1)] -or $rel.StartsWith('\shadercache\') -or $rel -match '^\\skse\\[^\\]+\.log$')) { $f } })  # a plugin's own log (FreeClimb.log) outlives a re-lay
    "player's settings: $playerKept file(s) in MCM\Settings and SKSE\Plugins left alone"
    $lay =@(foreach ($rel in $want.Keys) {
      $f = $want[$rel]; $a = [IO.FileInfo]::new("\\?\$f"); $b = [IO.FileInfo]::new("\\?\$Data" + $f.Substring($f.Length - $rel.Length))
      if (-not ($b.Exists -and $b.Length -eq $a.Length -and $b.LastWriteTimeUtc -eq $a.LastWriteTimeUtc)) { $rel } })
    $total = $gone.Count + $lay.Count; $done = 0
    if ($total) { Set-Progress files 0 $total -Force }
    $removed = 0
    foreach ($f in $gone) {
      [IO.File]::SetAttributes($f, 'Normal'); [IO.File]::Delete($f); $removed++; $done++; Set-Progress files $done $total
    }
    $n = 0; $kept = $want.Count - $lay.Count
    foreach ($rel in $lay) {
      $f = $want[$rel]; $dst = "\\?\$Data" + $f.Substring($f.Length - $rel.Length)  # the mod's or derived folder's own case
      $b = [IO.FileInfo]::new($dst); $done++; Set-Progress files $done $total
      [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
      if ($b.Exists) { [IO.File]::SetAttributes($dst, 'Normal'); [IO.File]::Delete($dst) }
      if (-not [HL]::CreateHardLink($dst, "\\?\$f", [IntPtr]::Zero)) { throw "link failed: $f" }
      $n++
    }
    Get-ChildItem $Data -Recurse -Directory | Sort { $_.FullName.Length } -Descending |
      ? { -not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -and [IO.Directory]::Exists($_.FullName) -and -not (Get-ChildItem -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue) } | % { Remove-Item -LiteralPath ("\\?\" + $_.FullName) -Force }
    # SKSE's loader and DLLs beside the game (inert unless launched through skse64_loader.exe)
    if (Test-Path "$Mo2\root") { Copy-Item "$Mo2\root\*" $Game -Force }
    # the gamepad layout (a pad layout made on the machine, if any): loose in Data, which
    # Skyrim reads over its archive; ControlMap_Custom.txt in My Games was not read (2026-10-29)
    if (Test-Path "$Root\controls\controlmap.txt") {
      New-Item -ItemType Directory -Force "$Data\Interface\Controls\PC" | Out-Null
      Copy-Item "$Root\controls\controlmap.txt" "$Data\Interface\Controls\PC\controlmap.txt" -Force
    }
    foreach ($k in $Keep) { if (Test-Path "$State\keep\$k") {
      Remove-Item -LiteralPath "$Data\$k" -Force -EA SilentlyContinue   # never write through a hard link into a mod
      New-Item -ItemType Directory -Force (Split-Path "$Data\$k") | Out-Null; Copy-Item "$State\keep\$k" "$Data\$k" -Force } }
    # Community Shaders' first-run modal ("choose a hotkey ... Press Escape or Enter") takes no scripted key, so a
    # fresh profile starts with its setup marked done (Menu.FirstTimeSetupCompleted, read over SettingsDefault.json)
    $csUser = "$Data\SKSE\Plugins\CommunityShaders\SettingsUser.json"
    if ((Test-Path "$Data\SKSE\Plugins\CommunityShaders.dll") -and -not (Test-Path $csUser)) {
      New-Item -ItemType Directory -Force (Split-Path $csUser) | Out-Null
      '{"Menu":{"FirstTimeSetupCompleted":true}}' | Set-Content $csUser -Encoding ASCII
    }
    Copy-Item "$Profile\plugins.txt" "$Prefs\Plugins.txt" -Force
    # Our own plugin (enabled, last in Plugins.txt), its ini and compiled scripts, laid with the profile so the laid
    # Data can be read back before any launch (2026-11-06; until then only the Argonia card's launch laid them).
    # Argonia.esp (decision 0038); the dead total conversion's ArgoniaWorld.esm/Argonia.esm are never laid.
    foreach ($o in $OursPlugins) { $e = $o.name; if (Test-Path $o.src) {
      Copy-Item $o.src "$Data\$e" -Force
      $lines = @(Get-Content "$Prefs\Plugins.txt" | ? { $_.TrimStart('*') -ne $e }); $lines += "*$e"
      $lines | Set-Content "$Prefs\Plugins.txt" -Encoding ASCII } }
    if (Test-Path "$Root\ours\Argonia.ini") { Copy-Item "$Root\ours\Argonia.ini" "$Data\Argonia.ini" -Force }
    $seq = @(Get-ChildItem "$Root\ours\SEQ\*.seq" -EA SilentlyContinue)   # its SEQ (Seq.cs): start-game quests a new game starts first
    if ($World -eq 'NewWorld') { $seq += @(Get-ChildItem "$Root\ours\newworld\SEQ\*.seq" -EA SilentlyContinue) }  # the place layer's
    if ($seq) { New-Item -ItemType Directory -Force "$Data\SEQ" | Out-Null; $seq | Copy-Item -Destination "$Data\SEQ" -Force }
    # every script value of our plugins, which ArgoniaCatchUp gives a running save after its load (skse/ArgoniaCatchUp)
    if ($World -eq 'NewWorld' -and (Test-Path "$Root\ours\newworld\ArgoniaCatchUp.txt")) {
      New-Item -ItemType Directory -Force "$Data\SKSE\Plugins" | Out-Null
      Copy-Item "$Root\ours\newworld\ArgoniaCatchUp.txt" "$Data\SKSE\Plugins\ArgoniaCatchUp.txt" -Force }
    $pex = @(Get-ChildItem "$Root\ours\scripts\*.pex" -EA SilentlyContinue)
    # the block proof walks the generic scripts of the tree it was built from (proof_plugin.sh), laid with the derived
    # folders above (hard links): the deployed copies of those are left out, a copy over a link writes into its source
    if ($Proof) { $proofPex = @(Get-ChildItem "$Root\ours\derived-proof\argonia-proof\Scripts\*.pex" -EA SilentlyContinue | % Name)
      $pex = @($pex | ? { $_.Name -notin $proofPex }) }
    if ($pex) { New-Item -ItemType Directory -Force "$Data\Scripts" | Out-Null; $pex | Copy-Item -Destination "$Data\Scripts" -Force }
    "argonia: $((Get-Content "$Prefs\Plugins.txt" | ? { $_.TrimStart('*') -in $OursPlugins.name }) -join ', '); $($pex.Count) .pex"
    New-Item -ItemType File -Force "$State\mode-on" | Out-Null
    # the checked places plugin was laid above (ours\newworld): no bench build is left in Data
    if (Test-Path "$State\bench") { Remove-Item "$State\bench" -Force; 'bench: the checked places plugin laid back' }
    if (Test-Path "$State\bench-world") { Remove-Item "$State\bench-world" -Force; 'bench: the deployed world file laid back' }
    Set-Content "$State\world" $World -Encoding ASCII
    Set-Content "$State\laid-key" (Get-LayKey) -Encoding ASCII
    "$World profile on: $n files laid, $kept already laid, $removed removed, from $($order.Count) mods"
  }
  'off' {
    Clear-LayKey
    # Independent of any record: everything in Data that the vanilla install does not have goes (the game's own
    # shader cache stays). Vanilla Data has no loose files the mods replace, so nothing needs restoring.
    Wait-DataFree
    foreach ($k in $Keep) { if (Test-Path "$Data\$k") {
      New-Item -ItemType Directory -Force (Split-Path "$State\keep\$k") | Out-Null; Copy-Item "$Data\$k" "$State\keep\$k" -Force } }
    $vanilla = @{}; Get-Content "$Root\infra\vanilla-data-files.txt" | % { $vanilla[$_.ToLower()] = 1 }
    $removed = 0; $done = 0
    # The \\?\ form reaches paths that ordinary Windows paths cannot (names ending in a dot or space); .NET's
    # enumeration, not cmd's dir, whose OEM code page mangled non-ASCII names so they were never removed (2026-10-29).
    $gone = @(foreach ($f in @([IO.Directory]::EnumerateFiles("\\?\$Data", '*', 'AllDirectories'))) {
      $rel = $f.Substring($f.IndexOf('\Data\') + 6).ToLower()
      if (-not ($vanilla[$rel] -or $rel.StartsWith('shadercache\'))) { $f } })
    if ($gone.Count) { Set-Progress files 0 $gone.Count -Force }
    foreach ($f in $gone) {
      $rel = $f.Substring($f.IndexOf('\Data\') + 6).ToLower(); $done++; Set-Progress files $done $gone.Count
      try { [IO.File]::SetAttributes($f, 'Normal'); [IO.File]::Delete($f); $removed++ } catch { "not removed: $rel ($($_.Exception.Message))" }
    }
    Get-ChildItem $Data -Recurse -Directory | Sort { $_.FullName.Length } -Descending |
      ? { -not ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -and [IO.Directory]::Exists($_.FullName) -and -not (Get-ChildItem -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue) } | % { Remove-Item -LiteralPath ("\\?\" + $_.FullName) -Force }
    Remove-Item "$Prefs\Plugins.txt", "$State\mode-on" -Force -EA SilentlyContinue
    "argonia profile off (vanilla): $removed files removed"
  }
  'nemesis' {
    Clear-LayKey   # these write into Data
    # Nemesis 0.84-beta (DSC sets B and B2 only: Pandora did not wire DSC's FNIS list, game-10). Its output goes in
    # the same pandora-output mod, so the profile, verify and pandora-check read it unchanged. Nemesis has no output
    # path: it writes into Data, and a file there is a hard link into a mod, so every file it may write is first made
    # a copy (never write through a link). Its own bundled patches (mod\tkuc and 15 more) are never laid: it
    # generates only the codes our stack laid.
    $out = "$Mo2\mods\pandora-output"; Remove-Item $out -Recurse -Force -EA SilentlyContinue
    & $PSCommandPath on -World $World | Out-Null
    $codes = @(Get-ChildItem "$Data\Nemesis_Engine\mod" -Directory -EA SilentlyContinue | % Name)
    $tool = "$Mo2\tools\nemesis\Nemesis_Engine"
    foreach ($f in [IO.Directory]::EnumerateFiles($tool, '*', 'AllDirectories')) {
      $rel = $f.Substring($tool.Length + 1)
      if ($rel -like 'mod\*') { continue }
      $dst = "$Data\Nemesis_Engine\$rel"; [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst))
      [IO.File]::Copy($f, $dst, $true)
    }
    $unlinked = 0
    foreach ($f in @([IO.Directory]::EnumerateFiles("$Data\meshes", '*', 'AllDirectories') | ? { $_ -match '\\(behaviors|characters|character assets)[^\\]*\\[^\\]+\.hkx$|\.txt$' }) +
                   @(Get-ChildItem "$Data\scripts" -Filter 'fnis*.pex' -EA SilentlyContinue | % FullName)) {
      $tmp = "$f.unlink"; [IO.File]::Copy($f, $tmp, $true); [IO.File]::Delete($f); [IO.File]::Move($tmp, $f); $unlinked++
    }
    $t0 = (Get-Date).ToUniversalTime().AddSeconds(-2)
    $exe = "$Data\Nemesis_Engine\Nemesis Unlimited Behavior Engine.exe"
    $log = "$Root\logs\pandora-engine.log"
    "engine: Nemesis 0.84-beta; codes $($codes -join ' '); $unlinked files made copies" | Set-Content $log
    foreach ($na in @('-update', ('-generate ' + ($codes -join ' ')))) {
      $p = Start-Process $exe -WorkingDirectory (Split-Path $exe) -ArgumentList $na -PassThru
      $null = $p.Handle  # PowerShell 5.1 keeps ExitCode only when the handle was taken before the exit
      if (-not $p.WaitForExit(900000)) { $p.Kill(); "nemesis $na did not finish in 900 s" | Add-Content $log; throw "Nemesis $na did not finish in 900 s" }
      "nemesis $na exit $($p.ExitCode)" | Add-Content $log
    }
    Get-ChildItem "$Data\Nemesis_Engine" -Recurse -File -Include *.txt, *.log -EA SilentlyContinue |
      ? { $_.LastWriteTimeUtc -ge $t0 -and $_.FullName -notlike '*\mod\*' } |
      % { "== $($_.Name)"; Get-Content $_.FullName -TotalCount 400 } | Add-Content $log
    # Its output: every file in Data written since the run began, outside its own engine folder
    $n = 0
    foreach ($f in @([IO.Directory]::EnumerateFiles($Data, '*', 'AllDirectories'))) {
      $rel = $f.Substring($Data.Length + 1)
      if ($rel -like 'Nemesis_Engine\*' -or $rel -like 'shadercache\*') { continue }
      if ([IO.File]::GetLastWriteTimeUtc($f) -lt $t0 -and [IO.File]::GetCreationTimeUtc($f) -lt $t0) { continue }
      $dst = "$out\$rel"; [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dst)); [IO.File]::Copy($f, $dst, $true); $n++
    }
    if ($n -eq 0) { throw "Nemesis wrote no behaviours; see $log" }
    & $PSCommandPath on -World $World | Out-Null
    "nemesis: $n output files from $($codes.Count) mods ($($codes -join ', '))"
  }
  'pandora' {
    Clear-LayKey   # these write into Data
    if (Test-Path "$Mo2\tools\nemesis") { & $PSCommandPath nemesis; break }  # the DSC sets' engine (stack.py lays it)
    # Pandora (a GUI app: run in the desktop session) writes to the outputPath in its Settings.json and, with
    # --auto_run, patches the mods cached in <output>\Pandora_Engine\ActiveMods.json (code, active, priority).
    $out = "$Mo2\mods\pandora-output"; Remove-Item $out -Recurse -Force -EA SilentlyContinue
    & $PSCommandPath on -World $World | Out-Null   # Data must be this profile without an older output
    New-Item -ItemType Directory -Force "$out\Pandora_Engine" | Out-Null
    $tool = "$Mo2\tools\pandora"
    $settings = @{ app = @{ theme = 0 }; games = @{ SkyrimSE = @{ gameDataPath = $Data; outputPath = $out } } }
    $settings | ConvertTo-Json -Depth 5 | Set-Content "$tool\Settings.json" -Encoding ASCII
    $codes = @(Get-ChildItem "$Data\Nemesis_Engine\mod", "$Data\Pandora_Engine\mod" -Directory -EA SilentlyContinue | % Name)
    $i = 0; $entries = foreach ($c in $codes) { [ordered]@{ code = $c; active = $true; priority = ++$i } }
    ConvertTo-Json @($entries) | Set-Content "$out\Pandora_Engine\ActiveMods.json" -Encoding ASCII
    $exe = Get-ChildItem $tool -Recurse -Filter 'Pandora Behaviour Engine+.exe' | Select -First 1
    $p = Start-Process $exe.FullName -WorkingDirectory $exe.DirectoryName -ArgumentList "--tesv:`"$Game`" --auto_run --auto_close" -PassThru
      $null = $p.Handle  # PowerShell 5.1 keeps ExitCode only when the handle was taken before the exit
    if (-not $p.WaitForExit(600000)) { $p.Kill(); throw 'Pandora did not finish in 600 s' }
    $n = (Get-ChildItem "$out\meshes" -Recurse -File -EA SilentlyContinue).Count
    if ($n -eq 0) { throw "Pandora wrote no behaviours (exit $($p.ExitCode)); see $out\Engine.log" }
    Remove-Item "$out\Pandora_Engine" -Recurse -Force -EA SilentlyContinue
    Move-Item "$out\Engine.log" "$Root\logs\pandora-engine.log" -Force -EA SilentlyContinue
    & $PSCommandPath on -World $World | Out-Null
    "pandora: $n behaviour files from $($codes.Count) mods ($($codes -join ', '))"
  }
  'menu' {
    # The start proof (deploy.sh and places_deploy.sh end with it, through stack.py menu): the game is started by the
    # owner's own card command (play-newworld for NewWorld, play-modded for Argonia), and the start passes only when
    # SKSE reports the data loaded (the main menu) with the game still running, no SKSE DLL refused, no window other
    # than the game's own open (a plugin's fatal popup, SKSE's Address Library prompt) and no new crash log.
    Get-Process SkyrimSE -EA SilentlyContinue | % { $_.Kill(); $_.WaitForExit(60000) | Out-Null }
    $skse = "$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\SKSE"
    Remove-Item "$skse\skse64.log", "$skse\CommunityShaders.log" -EA SilentlyContinue   # each is then this start's own
    $crashes = @(Get-ChildItem "$skse\crash-*.log" -EA SilentlyContinue).Count
    Add-Type @'
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class Wins {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr p, EnumProc f, IntPtr l);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  static string Text(IntPtr h) { var s = new StringBuilder(1024); GetWindowText(h, s, 1024); return s.ToString(); }
  static string Cls(IntPtr h) { var s = new StringBuilder(256); GetClassName(h, s, 256); return s.ToString(); }
  // every visible top-level window of these processes: "title | its text controls"
  public static List<string> Of(int[] pids) {
    var r = new List<string>(); var want = new HashSet<uint>(); foreach (var p in pids) want.Add((uint)p);
    EnumWindows((h, l) => { uint pid; GetWindowThreadProcessId(h, out pid);
      if (want.Contains(pid) && IsWindowVisible(h)) { var t = new List<string>();
        EnumChildWindows(h, (c, l2) => { if (Cls(c) == "Static") { var x = Text(c); if (x.Length > 0) t.Add(x); } return true; }, IntPtr.Zero);
        r.Add(Text(h) + " | " + string.Join(" ", t)); }
      return true; }, IntPtr.Zero);
    return r; } }
'@
    $card = if ($World -eq 'NewWorld') { 'play-newworld' } else { 'play-modded' }
    $t0 = Get-Date
    $sh = @{}; if ($Shaders) { $sh.Shaders = $Shaders }
    if ($Bench) { $sh.Bench = $Bench }
    if ($BenchWorld) { $sh.BenchWorld = $BenchWorld }
    & $PSCommandPath $card -World $World -MachineSaves -Hand:$Hand -Proof:$Proof @sh | Out-Null
    $ok = $false; $popup = @(); $seenAt = -1
    $procWait = 90   # s the card command gets to start a SkyrimSE process; the time it took is printed so the figure can be re-measured
    for ($i = 0; $i -lt 420; $i++) {
      Start-Sleep 1
      $pids = @(Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % Id)
      if ($seenAt -lt 0 -and (Get-Process SkyrimSE -EA SilentlyContinue)) { $seenAt = $i + 1 }
      if ($seenAt -lt 0 -and $i -ge $procWait) { break }
      if ($pids) { $popup = @([Wins]::Of($pids) | ? { $_ -notmatch '^Skyrim Special Edition \|' }) }
      if ($popup) { Start-Sleep 2; $popup = @([Wins]::Of(@(Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % Id)) | ? { $_ -notmatch '^Skyrim Special Edition \|' }); if ($popup) { break } }
      if ((Test-Path "$skse\skse64.log") -and (Select-String -Path "$skse\skse64.log" -Pattern 'dispatch message \(8\)' -Quiet)) { $ok = $true; break }
      if ($i -gt 60 -and -not (Get-Process SkyrimSE -EA SilentlyContinue)) { break }
    }
    if ($ok) { Start-Sleep 5 }   # a popup raised just after the data-loaded message (a plugin's kDataLoaded handler)
    $more = @([Wins]::Of(@(Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % Id)) | ? { $_ -notmatch '^Skyrim Special Edition \|' })
    if ($more) { $popup = $more }
    if ($seenAt -lt 0) {
      "START FAILED: the game process never started (no SkyrimSE after $procWait s)"
      foreach ($f in @(Get-ChildItem "$Root\logs\desktop-*.log" -EA SilentlyContinue | Sort LastWriteTime | Select -Last 2) + @(Get-Item "$skse\skse64_loader.log" -EA SilentlyContinue)) {
        "--- $($f.FullName)"; Get-Content $f.FullName -Tail 15 -EA SilentlyContinue }
      return
    }
    "game process appeared after $seenAt s"
    $alive = [bool](Get-Process SkyrimSE -EA SilentlyContinue)
    "card $card; data loaded after $([int]((Get-Date) - $t0).TotalSeconds) s: $ok; running: $alive"
    $log = @(Get-Content "$skse\skse64.log" -EA SilentlyContinue)
    $log | ? { $_ -match '^plugin ' }
    $last = @($log | ? { $_ -match '^loading plugin ' } | Select -Last 1)
    if (-not $ok -and $last) { "LAST LOADED: $($last[0])" }
    foreach ($w in $popup) { "POPUP: $w" }
    # each plugin's own log written by this start: its fatal and error lines
    Get-ChildItem $skse -Filter *.log -EA SilentlyContinue | ? { $_.LastWriteTime -ge $t0 -and $_.Name -notmatch '^(skse64|skse64_loader|crash-.*)\.log$' } | % {
      $n = $_.Name; Select-String -LiteralPath $_.FullName -Pattern '\[(critical|error|E|C)\]|fatal|failed to' -EA SilentlyContinue |
        Select -First 5 | % { "PLUGIN LOG $n`: $($_.Line.Trim())" } }
    $new = @(Get-ChildItem "$skse\crash-*.log" -EA SilentlyContinue | Sort LastWriteTime)
    if ($new.Count -gt $crashes) { "CRASH: $($new[-1].Name)"; Get-Content $new[-1].FullName -TotalCount 40 }
    elseif ($ok -and $alive -and -not $popup) {
      'MAIN-MENU OK'
      # -Coc <cell>: the game is entered from the main menu by the console (`coc`, typed as scan codes, which the
      # game's DirectInput reads), as a fresh character; after 90 s it holds the engine's own evidence that the world was
      # entered (a console save and the location its header names, read by stack.py), never a judgement of the still.
      # It stands; it never walks the player: walks in the world are the owner's (#117). The cell is typed in lower
      # case: a capital letter is typed with Shift, and Shift with a letter can open a mod's panel over the menu
      # (Open Animation Replacer's window took `coc ANWOutpostM13M65`), so the coc never reaches the console.
      if ($Coc) {
        $cmd = "coc $($Coc.ToLower())"
  Add-Type @"
using System; using System.Runtime.InteropServices;
public static class Kb {
  [StructLayout(LayoutKind.Sequential)] struct KI { public ushort vk, sc; public uint fl, t; public IntPtr x; }
  [StructLayout(LayoutKind.Explicit, Size=40)] struct IN { [FieldOffset(0)] public uint type; [FieldOffset(8)] public KI ki; }
  [DllImport("user32.dll")] static extern uint SendInput(uint n, IN[] i, int s);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  public static void Key(ushort sc, bool shift) {
    var l = new System.Collections.Generic.List<IN>();
    if (shift) l.Add(Mk(0x2A, 8));
    l.Add(Mk(sc, 8)); l.Add(Mk(sc, 8|2));
    if (shift) l.Add(Mk(0x2A, 8|2));
    SendInput((uint)l.Count, l.ToArray(), Marshal.SizeOf(typeof(IN))); System.Threading.Thread.Sleep(40); }
  static IN Mk(ushort sc, uint fl) { var i = new IN(); i.type = 1; i.ki.sc = sc; i.ki.fl = fl; return i; } }
"@
  $sc = @{ ' '=0x39; '~'=0x29; "`n"=0x1C }
  $row = 'qwertyuiop'; for ($k=0;$k -lt 10;$k++) { $sc[[string]$row[$k]] = 0x10+$k }
  $row = 'asdfghjkl'; for ($k=0;$k -lt 9;$k++) { $sc[[string]$row[$k]] = 0x1E+$k }
  $row = 'zxcvbnm'; for ($k=0;$k -lt 7;$k++) { $sc[[string]$row[$k]] = 0x2C+$k }
  $row = '1234567890'; for ($k=0;$k -lt 10;$k++) { $sc[[string]$row[$k]] = 0x02+$k }
  Add-Type -AssemblyName System.Drawing, System.Windows.Forms
  function Save-Still($path) { $bd = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $bmp = New-Object System.Drawing.Bitmap $bd.Width, $bd.Height
    [System.Drawing.Graphics]::FromImage($bmp).CopyFromScreen($bd.Location, [System.Drawing.Point]::Empty, $bd.Size); $bmp.Save($path) }
  function Send-Text($t) { foreach ($ch in $t.ToCharArray()) { $c = [string]$ch; $up = $c -cmatch '[A-Z]'; [Kb]::Key($sc[$c.ToLower()], $up) } }
  # the main menu takes the console only once it has faded in and its news panel has settled
  Start-Sleep ([int]$(if ($env:ARGONIA_MENU_SETTLE) { $env:ARGONIA_MENU_SETTLE } else { 20 }))
  $g = Get-Process SkyrimSE | Select -First 1; [void][Kb]::SetForegroundWindow($g.MainWindowHandle); Start-Sleep 3
  # the command typed but not yet entered: this still shows whether the console opened and what it holds
  Send-Text ("~" + $cmd); Start-Sleep 1; Save-Still "$Root\logs\start-proof-$Coc-console.png"; "console still $Root\logs\start-proof-$Coc-console.png"
  Send-Text "`n"
        $w0 = Get-Date
        for ($i = 0; $i -lt 45 -and (Get-Process SkyrimSE -EA SilentlyContinue); $i++) { Start-Sleep 2 }
        $pop2 = @([Wins]::Of(@(Get-Process SkyrimSE -EA SilentlyContinue | % Id)) | ? { $_ -notmatch '^Skyrim Special Edition \|' })
        foreach ($w in $pop2) { "POPUP: $w" }
        $still = "$Root\logs\start-proof-$Coc.png"; Save-Still $still; "still $still"
        $new2 = @(Get-ChildItem "$skse\crash-*.log" -EA SilentlyContinue).Count
        if ((Get-Process SkyrimSE -EA SilentlyContinue) -and -not $pop2 -and $new2 -eq $new.Count) { "STANDING: $cmd, $([int]((Get-Date) - $w0).TotalSeconds) s, no popup or crash" }
        # The evidence that the world was entered: the console's `save`, which the game refuses at the main menu, and
        # the player's location the save's header names (stack.py reads it: start_proof_verdict). The save is
        # deleted at once, its SKSE co-save with it. A coc from the main menu always raises the "Enable Survival
        # Mode?" box within the wait, the box closes the console, and the game refuses a save while it is open; letters
        # typed then reach the box and the Enter answers its default, Yes. So the box is answered No first (Tab moves
        # the choice to No, Enter takes it: the owner's setting is untouched), then the console opened by ~ and the save
        # typed; a second try types into the console left open, a third closes and opens it again (~~).
        $saveDirs = @("$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\ArgoniaMachineSaves")
        $ess = $null
        # With the hand plugin laid (a bench or a walk), its state says whether the coc took: at the main menu the
        # player has no cell, and an Enter there is Continue, which loads the last save; nothing is typed then
        $hs = Get-Item "$Root\logs\hand-state.json" -EA SilentlyContinue
        $atMenu = $false
        if ($hs -and ((Get-Date) - $hs.LastWriteTime).TotalSeconds -lt 10) {
          $atMenu = -not ((Get-Content $hs.FullName -Raw | ConvertFrom-Json).cell) }
        if ($atMenu) { "MAIN MENU still standing after coc $Coc (the hand plugin reports no cell): nothing typed" }
        elseif (Get-Process SkyrimSE -EA SilentlyContinue) {
          [void][Kb]::SetForegroundWindow((Get-Process SkyrimSE | Select -First 1).MainWindowHandle); Start-Sleep 1
          [Kb]::Key(0x0F, $false); Start-Sleep 1; Send-Text "`n"; Start-Sleep 2; 'survival box answered No (Tab, Enter)'
          foreach ($q in @("~save ArgoniaStartProof`n", "save ArgoniaStartProof`n", "~~save ArgoniaStartProof`n")) {
            [void][Kb]::SetForegroundWindow((Get-Process SkyrimSE | Select -First 1).MainWindowHandle); Start-Sleep 1
            Send-Text $q
            for ($i = 0; $i -lt 30 -and -not $ess; $i++) { Start-Sleep 1
              $ess = Get-ChildItem $saveDirs -Filter 'ArgoniaStartProof*.ess' -EA SilentlyContinue | ? { $_.LastWriteTime -ge $w0 } | Select -First 1 }
            if ($ess) { Start-Sleep 3; break }
          }
        }
        if ($ess) {
          $fs = [IO.File]::OpenRead($ess.FullName); $buf = New-Object byte[] 4096; $n = $fs.Read($buf, 0, 4096); $fs.Close()
          "SAVE HEADER $([Convert]::ToBase64String($buf, 0, $n))"
        } else { 'SAVE: none written (the console save is refused at the main menu)' }
        Get-ChildItem $saveDirs -Filter 'ArgoniaStartProof*' -EA SilentlyContinue | Remove-Item -Force -EA SilentlyContinue
        # The Papyrus log of this start (Set-GameWindow sets Skyrim.ini [Papyrus] bEnableLogging=1 at every card):
        # each line of a script that is missing or does not bind; stack.py menu fails on any beyond stack_check's
        # allow-list. The game writes the log out only when it quits, so it is quit by the console's `qqq` first
        # (the console is still open after the coc; a second try opens it), never killed.
        if (-not $env:ARGONIA_KEEP -and (Get-Process SkyrimSE -EA SilentlyContinue)) {
          foreach ($q in @("qqq`n", "~qqq`n")) {
            [void][Kb]::SetForegroundWindow((Get-Process SkyrimSE | Select -First 1).MainWindowHandle); Start-Sleep 1
            Send-Text $q
            for ($i = 0; $i -lt 30 -and (Get-Process SkyrimSE -EA SilentlyContinue); $i++) { Start-Sleep 1 }
            if (-not (Get-Process SkyrimSE -EA SilentlyContinue)) { "game quit by qqq ($($q.Trim()))"; break }
          }
        }
        $plog = "$env:USERPROFILE\Documents\My Games\Skyrim Special Edition\Logs\Script\Papyrus.0.log"
        # the log is written out a little after the process ends: wait (up to 60 s) for more than its 4-line header
        for ($i = 0; $i -lt 60 -and @(Get-Content $plog -EA SilentlyContinue).Count -le 20; $i++) { Start-Sleep 1 }
        if ((Test-Path $plog) -and (Get-Item $plog).LastWriteTime -ge $t0) {
          "PAPYRUS LOG: $(@(Get-Content $plog).Count) lines"
          Select-String -LiteralPath $plog -Pattern 'cannot be bound|base types do not match|missing script|Cannot open store for class|Unable to bind script' |
            % { "PAPYRUS: $($_.Line.Trim())" }
        } else { 'PAPYRUS LOG: none written by this start' }
      }
      # Community Shaders' own log of this start, read to its end: each different line of a shader that did not compile,
      # with how often it stands; stack.py menu fails on any (2026-12-24: one missing include, 2,000 lines a minute)
      $csLog = "$skse\CommunityShaders.log"
      if (Test-Path $csLog) {
        $bad = @(Select-String -LiteralPath $csLog -Pattern 'Shader compilation failed|Failed to compile|error X\d+' | % { $_.Line -replace '^\[[\d:.]+\] \[\d+ *\] ', '' })
        "SHADER LOG: $($bad.Count) lines of a failed compile"
        $bad | Group-Object | Sort-Object Count -Descending | Select-Object -First 20 | % { "SHADER FAIL: $($_.Count) x $($_.Name.Trim())" }
      } elseif (Test-Path "$Data\SKSE\Plugins\CommunityShaders.dll") { 'SHADER LOG: none written by this start' }
    }
    if (-not $env:ARGONIA_KEEP) { Stop-Process -Name SkyrimSE, skse64_loader -Force -EA SilentlyContinue }
  }
  'verify' {
    # Fast and visible (2026-10-29: the serial pass printed nothing for 17 min over 69k files). A file whose size
    # and mtime match the hash cache of the last pass takes its cached hash (a hard link shares both with its mod
    # file, so the cache holds across off/on); the rest are hashed on every core, with progress every 500.
    # -Full ignores the cache.
    $t0 = Get-Date
    $inst = Get-Content $Installed -Raw -Encoding UTF8 | ConvertFrom-Json  # 5.1 reads ANSI otherwise
    $rec = @{}; foreach ($p in $inst.files.PSObject.Properties) { $rec[$p.Name.ToLower()] = $p.Value }
    $cacheFile = "$State\hashcache.tsv"; $cache = @{}
    if (-not $Full -and (Test-Path $cacheFile)) {
      foreach ($l in [IO.File]::ReadLines($cacheFile)) { $c = $l.Split("`t"); if ($c.Count -eq 4) { $cache[$c[0]] = $c } } }
    Add-Type -TypeDefinition @'
using System; using System.IO; using System.Security.Cryptography; using System.Threading; using System.Threading.Tasks;
public static class ParHash {
  public static string[] Run(string[] paths, int every) {
    var res = new string[paths.Length]; int done = 0;
    Parallel.For(0, paths.Length, new ParallelOptions { MaxDegreeOfParallelism = 8 }, i => {
      try {
        using (var s = new FileStream(paths[i], FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1 << 20))
        using (var h = SHA256.Create()) res[i] = BitConverter.ToString(h.ComputeHash(s)).Replace("-", "").ToLower();
      } catch (Exception e) { res[i] = "error: " + e.Message; }
      int d = Interlocked.Increment(ref done);
      if (d % every == 0) Console.WriteLine("hashed " + d + " of " + paths.Length);
    });
    return res;
  }
}
'@
    # Pandora's outputs replace some mods' behaviour files in Data: those paths hold Pandora's file, not the mod's;
    # the machine-made outputs are not in installed.json
    # our own files, laid by `on` from C:\argonia\ours (Argonia.esp, Argonia.ini, scripts\*.pex): expected, not extra
    $ours = @{}; foreach ($f in @(Get-ChildItem "$Root\ours" -Recurse -File -EA SilentlyContinue | ? { $_.FullName -notlike "$Root\ours\derived\*" -and $_.FullName -notlike "$Root\ours\derived-*" })) {
      $ours[$f.FullName.Substring("$Root\ours\".Length).ToLower()] = 1 }
    foreach ($o in $OursPlugins) { $ours[$o.name.ToLower()] = 1 }
    $pandora = @{}; foreach ($gen in 'pandora-output') { if (Test-Path "$Mo2\mods\$gen") {
      Get-ChildItem "$Mo2\mods\$gen" -Recurse -File | % { $pandora[$_.FullName.Substring("$Mo2\mods\$gen\".Length).ToLower()] = 1 } } }
    # Files a derived folder lays over every mod (DynDOLOD Resources, LOD, TexGen; decision 0014) win by design:
    # a recorded mod file under one is the derived folder's, so it is neither compared nor counted as unrecorded.
    $derivedSet = @{}; foreach ($d in $Derived) { foreach ($g in @(Get-ChildItem $d -Directory -EA SilentlyContinue)) {
      foreach ($f in [IO.Directory]::EnumerateFiles($g.FullName, '*', 'AllDirectories')) { $derivedSet[$f.Substring($g.FullName.Length + 1).ToLower()] = 1 } } }
    $bad = 0; $n = 0; $todo = New-Object System.Collections.Generic.List[object]; $hits = 0
    $out = New-Object System.Collections.Generic.List[string]
    foreach ($k in $rec.Keys) {
      if ($k.StartsWith('..\')) { $f = "\\?\$Game\" + $k.Substring(3) } else { $f = "\\?\$Data\" + $k }
      $n++
      if ($pandora[$k] -or $derivedSet[$k]) { continue }
      # Files a mod rewrites while the game runs (Engine Fixes' enginefixes_snct.ini, 2026-11-06): present is enough.
      if ($k -like 'skse\plugins\*_snct.ini') { if (-not (Test-Path -LiteralPath $f)) { "missing: $k"; $bad++ }; continue }
      $fi = New-Object IO.FileInfo $f
      if (-not $fi.Exists) { "missing: $k"; $bad++; continue }
      $c = $cache[$k]
      if ($c -and $c[1] -eq "$($fi.Length)" -and $c[2] -eq "$($fi.LastWriteTimeUtc.Ticks)") {
        $hits++; if ($c[3] -ne $rec[$k][1]) { "differs: $k ($($rec[$k][0]))"; $bad++ }
        $out.Add(($c -join "`t")); continue }
      $todo.Add(@($k, $f, $fi.Length, $fi.LastWriteTimeUtc.Ticks))
    }
    "$n recorded: $hits from the cache, $($todo.Count) to hash ($([int]((Get-Date) - $t0).TotalSeconds) s)"
    if ($todo.Count) {
      $hs = [ParHash]::Run([string[]]($todo | % { $_[1] }), 500)
      for ($i = 0; $i -lt $todo.Count; $i++) {
        $k = $todo[$i][0]
        if ($hs[$i] -ne $rec[$k][1]) { "differs: $k ($($rec[$k][0])) $($hs[$i])"; $bad++ }
        if (-not $hs[$i].StartsWith('error')) { $out.Add("$k`t$($todo[$i][2])`t$($todo[$i][3])`t$($hs[$i])") }
      }
      [IO.File]::WriteAllLines($cacheFile, $out)  # UTF-8, as ReadLines reads it
    }
    $vanilla = @{}; Get-Content "$Root\infra\vanilla-data-files.txt" | % { $vanilla[$_.ToLower()] = 1 }
    $keepSet = @{}; $Keep | % { $keepSet[$_.ToLower()] = 1 }
    $extra = 0
    # .NET's enumeration, not cmd's dir: dir prints in the OEM code page, which mangles non-ASCII names
    foreach ($f in [IO.Directory]::EnumerateFiles("\\?\$Data", '*', 'AllDirectories')) {
      $rel = $f.Substring($f.IndexOf('\Data\') + 6).ToLower()
      if ($vanilla[$rel] -or $pandora[$rel] -or $rec[$rel] -or $keepSet[$rel] -or $ours[$rel] -or $rel.StartsWith('shadercache\') -or $rel.StartsWith('mcm\settings\') -or $rel -eq 'interface\controls\pc\controlmap.txt' -or
          ($rel -match '^skse\\(plugins\\.+\.(ini|json|toml)|[^\\]+\.log)$')) { continue }  # inis and logs the plugins write at first run
      if ($derivedSet[$rel]) { continue }  # a derived folder's (on)
      "unrecorded: $rel"; $extra++
    }
    "$n recorded files checked, $bad bad, $extra unrecorded, $($pandora.Count) Pandora outputs, $([int]((Get-Date) - $t0).TotalSeconds) s"
    if ($bad -eq 0 -and $extra -eq 0) { 'VERIFY OK' }
  }
  { $_ -in 'play-vanilla', 'play-modded', 'play-newworld' } {
    # A bench game (bench_deploy.sh) is never handed on: it is closed, and `on` below lays the checked plugin back.
    if ((Test-Path "$State\bench") -and (Get-Process SkyrimSE -EA SilentlyContinue)) {
      Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % { $_.Kill(); $_.WaitForExit(60000) | Out-Null }; 'bench game closed' }
    # Already running (a reconnect, or the other card): bring it to the front; never start a second copy.
    if (Focus-Skyrim) {
      'Skyrim already running: brought to the front'
      if ($Wait) { while (Get-Process SkyrimSE -EA SilentlyContinue) { Start-Sleep 2 } }
      break
    }
    Set-GameWindow
    Remove-Item "$State\progress.txt" -Force -EA SilentlyContinue
    Start-Process powershell.exe -WindowStyle Hidden -ArgumentList '-ExecutionPolicy', 'Bypass', '-File', "$Root\infra\splash.ps1", '-Parent', $PID, '-World', $(switch ($Cmd) { 'play-newworld' { 'NewWorld' } 'play-vanilla' { 'vanilla' } default { 'Argonia' } })
    if ($Cmd -eq 'play-vanilla') { & $PSCommandPath off; Set-Progress done 0 0 -Force; Wait-Steam | Out-Null; Start-Process "$Game\SkyrimSE.exe" -WorkingDirectory $Game }
    else {
      # The owner's start (no walk flag, no bench, no shader switch) skips the whole-folder check when the written key
      # says this profile is laid and no source has changed since; any other start lays, and its key differs after.
      $playKey = if ($Cmd -eq 'play-newworld' -and -not ($Hand -or $Proof -or $Bench -or $BenchScenes -or $BenchWorld -or $Shaders) -and (Test-Path "$State\mode-on") -and (Test-Path "$State\laid-key")) { Get-LayKey } else { '' }
      if ($playKey -and $playKey -eq (Get-Content "$State\laid-key" -TotalCount 1).Trim() -and (Get-Content "$State\world" -TotalCount 1).Trim() -eq 'NewWorld') { 'NewWorld profile already laid: check skipped' }
      else { & $PSCommandPath on -World $(if ($Cmd -eq 'play-newworld') { 'NewWorld' } else { 'Argonia' }) -Hand:$Hand -Proof:$Proof }
      if ($Bench -and $Cmd -eq 'play-newworld') {
        Copy-Item $Bench "$Data\ArgoniaNWPlaces.esp" -Force; Set-Content "$State\bench" $Bench -Encoding ASCII
        "bench: $Bench laid as ArgoniaNWPlaces.esp" }
      if ($BenchScenes -and $Bench -and $Cmd -eq 'play-newworld') {
        Copy-Item $BenchScenes "$Data\ArgoniaScenes.esp" -Force; Set-Content "$State\bench-scenes" $BenchScenes -Encoding ASCII
        "bench: $BenchScenes laid as ArgoniaScenes.esp" }
      if ($BenchWorld -and $Bench -and $Cmd -eq 'play-newworld') {
        Copy-Item $BenchWorld "$Data\ArgoniaNewWorld.esm" -Force; Set-Content "$State\bench-world" $BenchWorld -Encoding ASCII
        "bench: $BenchWorld laid as ArgoniaNewWorld.esm" }
      # our own plugin, its ini and scripts are laid by `on` itself (above), so Data is checkable before a launch
      # Shaders off: only CS's DLL leaves Data (a hard link: its mod file stays); its settings files stay ($Keep)
      $cs = "$Data\SKSE\Plugins\CommunityShaders.dll"
      if ($Shaders -eq 'off' -and (Test-Path $cs)) { Remove-Item -LiteralPath $cs -Force; 'community shaders: off (DLL set aside)' }
      elseif ($Shaders) { "community shaders: $(if (Test-Path $cs) { 'on' } else { 'on asked, DLL not in the profile' })" }
      if ($Bench -or $BenchScenes -or $BenchWorld -or $Shaders) { Clear-LayKey }   # Data now differs from the lay
      Set-Progress done 0 0 -Force
      Wait-Steam | Out-Null
      Start-Process "$Game\skse64_loader.exe" -WorkingDirectory $Game
    }
    if ($Wait) {
      for ($i = 0; $i -lt 60 -and -not (Get-Process SkyrimSE -EA SilentlyContinue); $i++) { Start-Sleep 1 }
      while (Get-Process SkyrimSE -EA SilentlyContinue) { Start-Sleep 2 }
    }
  }
  default { throw "unknown command $Cmd" }
}
