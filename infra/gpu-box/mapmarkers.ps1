# The map markers' art on the play machine (decision 0014: derived there, never committed, never shipped).
# Copies SkyUI's interface\skyui\mapmarkerart.swf, replaces the shape inside each marker type's two sprites (the
# discovered one and the "<Type> Undiscovered" one) with our glyph by FFDec's command line (-replace, SVG), and lays
# the result as a loose file in the collected mod: <Out>\interface\skyui\mapmarkerart.swf.
#   mapmarkers.ps1 -Ffdec C:\argonia\tools\ffdec\ffdec.bat -Swf <SkyUI's mapmarkerart.swf> -Svg <folder> -Out <folder>
# -Svg holds <Type>.svg and <Type>Undiscovered.svg, made on the build VM by `python -m tools.newart.mapmarkers swfsvg`.
# Measured on the build VM (FFDec 1 CLI): `-replace in.swf out.swf <shapeCharacterId> <file>.svg` takes an SVG for a
# shape (warning "LineCap style not supported", harmless); each marker sprite holds one shape, whose character id is
# the one the sprite's exported frame names (ffdec:characterId).
# Not part of the update's copy list until the owner has approved the markers (his word: nothing of new art goes
# into the game before he approves it).
param(
  [Parameter(Mandatory = $true)][string]$Ffdec,
  [Parameter(Mandatory = $true)][string]$Swf,
  [Parameter(Mandatory = $true)][string]$Svg,
  [Parameter(Mandatory = $true)][string]$Out
)
$ErrorActionPreference = 'Stop'
# Skyrim sprite name of each of our types (tools/newart/mapmarkers_skyrim.json).
$Types = @{
  Camp = 'Camp'; Cave = 'Cave'; City = 'City00'; Clearing = 'Clearing'; DLC02TelvanniTower = 'DLC02TelvanniTower'
  Docks = 'Docks'; Dwemer = 'Dwemer'; Farm = 'Farm'; Fort = 'Fort'; ImperialTower = 'Imperial Tower'
  Landmark = 'Landmark'; Lighthouse = 'Lighthouse'; Mine = 'Mine'; NordicDwelling = 'Nordic Dwelling'
  NordicRuin = 'Nordic Ruin'; NordicTower = 'Nordic Tower'; Settlement = 'Settlement'; Shack = 'Shack_House'
  Shipwreck = 'Shipwreck'; Town = 'Town'; WoodMill = 'Wood Mill'
}
# The swf spells Docks' undiscovered sprite "Docs".
$Alias = @{ 'Docks Undiscovered' = 'Docs Undiscovered' }
$work = Join-Path $env:TEMP 'argonia-mapmarkers'
Remove-Item $work -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $work | Out-Null
# 1. the sprites exported to SVG, to read each sprite's shape id
& $Ffdec -format sprite:svg -export sprite (Join-Path $work 'sprites') $Swf | Out-Null
$shape = @{}   # normalised sprite name -> shape character id
Get-ChildItem (Join-Path $work 'sprites') -Directory | ForEach-Object {
  if ($_.Name -match '^DefineSprite_\d+_(.+)$') {
    $name = [uri]::UnescapeDataString($Matches[1]).Trim() -replace 'Marker', '' -replace '\s+', ' '
    $svg = Join-Path $_.FullName '1.svg'
    if (Test-Path $svg) {
      $m = [regex]::Match((Get-Content $svg -Raw), 'characterId="(\d+)"')
      if ($m.Success -and -not $shape.ContainsKey($name)) { $shape[$name] = $m.Groups[1].Value }
    }
  }
}
# 2. each shape replaced, the output of one the input of the next
$cur = Join-Path $work 'cur.swf'
Copy-Item $Swf $cur
$n = 0
foreach ($t in $Types.Keys) {
  foreach ($state in @('', ' Undiscovered')) {
    $key = ($Types[$t] + $state).Trim()
    if ($Alias.ContainsKey($key)) { $key = $Alias[$key] }
    $file = Join-Path $Svg ($t + $state.Trim() + '.svg')
    if (-not $shape.ContainsKey($key)) { throw "no sprite '$key' in $Swf" }
    if (-not (Test-Path $file)) { throw "no $file" }
    $next = Join-Path $work 'next.swf'
    & $Ffdec -replace $cur $next $shape[$key] $file | Out-Null
    if (-not (Test-Path $next)) { throw "FFDec did not write $next for $key" }
    Move-Item $next $cur -Force
    $n++
  }
}
$dest = Join-Path $Out 'interface\skyui'
New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item $cur (Join-Path $dest 'mapmarkerart.swf') -Force
Write-Output "mapmarkers: $n shapes replaced -> $dest\mapmarkerart.swf"
