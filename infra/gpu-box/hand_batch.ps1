# A batch of stands, each one hand action and one still, in one desktop job (tools/ingame/batch.py sends it): the
# job is started once, the build's hashes are read once, and the stills are fetched together at the end.
#   hand_batch.ps1 -Dir C:\argonia\logs\batch
# Dir holds stands.jsonl: one stand a line, {"label": ..., "args": {hand.ps1's parameters}}. Each stand writes
# <label>.jpg and <label>.json (hand.ps1's still and side file) and then <label>.done; a stand with its .done is
# skipped (tools/ingame/batch.py also records each stand it has filed and never sends it again). The build's stamp is read before the first
# stand and after the last: stamp-start.txt and stamp-end.txt (the places plugin's and the world file's sha256).
param([string]$Dir = 'C:\argonia\logs\batch')
$Data = 'C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data'
function Stamp($path) {
  $lines = foreach ($f in 'ArgoniaNWPlaces.esp', 'ArgoniaNewWorld.esm') { "$f " + (Get-FileHash "$Data\$f" -Algorithm SHA256 -EA SilentlyContinue).Hash }
  Set-Content $path ($lines -join "`n")
}
Stamp "$Dir\stamp-start.txt"
foreach ($line in Get-Content "$Dir\stands.jsonl") {
  if (-not $line.Trim()) { continue }
  $stand = $line | ConvertFrom-Json
  $label = $stand.label
  if (Test-Path "$Dir\$label.done") { continue }
  New-Item -ItemType File -Force C:\argonia\state\busy | Out-Null   # the idle stop sees a working machine
  $params = @{ Out = "$Dir\$label.jpg" }
  foreach ($p in $stand.args.PSObject.Properties) {
    if ($p.Value -is [bool]) { if ($p.Value) { $params[$p.Name] = [switch]::Present } } else { $params[$p.Name] = $p.Value }
  }
  # each stand in its own PowerShell, as hand.sh runs it: one stand's failure never ends the batch
  $argv = @('-ExecutionPolicy', 'Bypass', '-File', 'C:\argonia\infra\hand.ps1')
  foreach ($k in $params.Keys) { if ($params[$k] -is [switch]) { $argv += "-$k" } else { $argv += "-$k"; $argv += [string]$params[$k] } }
  & powershell.exe @argv | Out-File -Append "$Dir\batch.log"
  New-Item -ItemType File -Force "$Dir\$label.done" | Out-Null
}
Stamp "$Dir\stamp-end.txt"
