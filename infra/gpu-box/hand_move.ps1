# One hand move in one remote call (tools/ingame/hand.sh): the stream check, the desktop job that runs hand.ps1, and
# the still, its side file and the build's stamp written back on stdout. The same steps hand.sh used to make as four
# calls (a check, a job, a fetch, a hash), with the same refusal and the same files.
#   hand_move.ps1 -A <base64 of hand.ps1's argument string>
# Out, line by line: HANDMOVE (this script ran), then either STREAMING <clients>, or the job's log lines as LOG <text>,
# STAMP <file> <sha256>, JSON <base64> and JPG <base64>.
# The stamp (the places plugin's, the world file's and the stations' proof plugin's sha256 as the game's Data holds them) is read once per game
# session: kept in C:\argonia\state\hand-stamp.json under a key of the game process's start time and each file's size
# and write time, and read again whenever any of them differ.
param([string]$A = '', [int]$WaitS = 240)
'HANDMOVE'
. C:\argonia\infra\stream-activity.ps1
$c = (Get-StreamActivity -ClientsOnly).clients -join ','
if ($c) { "STREAMING $c"; exit 0 }
$argStr = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($A))
$j = 'hand'; $logs = 'C:\argonia\logs'
Remove-Item "$logs\hand.jpg", "$logs\hand.json" -EA SilentlyContinue
# the desktop job as run.sh desktop starts it: a script, a hidden wscript launcher, a scheduled task, its done flag
Set-Content "C:\argonia\desktop-$j.ps1" "& C:\argonia\infra\hand.ps1$argStr"
$vbs = 'CreateObject("WScript.Shell").Run "powershell.exe -ExecutionPolicy Bypass -WindowStyle Hidden -Command ""try { & C:\argonia\desktop-J.ps1 *> C:\argonia\logs\desktop-J.log } catch { (''TERMINATING ERROR: '' + $_ + '' '' + $_.InvocationInfo.PositionMessage) | Add-Content C:\argonia\logs\desktop-J.log } finally { New-Item C:\argonia\logs\desktop-J.done -Force }""", 0, True' -replace 'desktop-J', "desktop-$j"
Set-Content "C:\argonia\desktop-$j.vbs" $vbs
$o = "$logs\desktop-$j.log"; Remove-Item $o -EA SilentlyContinue
Remove-Item "$logs\desktop-$j.done" -EA SilentlyContinue
$act = New-ScheduledTaskAction -Execute wscript.exe -Argument "//B //Nologo C:\argonia\desktop-$j.vbs"
Register-ScheduledTask -TaskName "argonia-desktop-$j" -Action $act -User Administrator -RunLevel Highest -Force | Out-Null
Start-ScheduledTask "argonia-desktop-$j"
for ($i = 0; $i -lt 4 * $WaitS -and -not (Test-Path "$logs\desktop-$j.done"); $i++) { Start-Sleep -Milliseconds 250 }
foreach ($l in (Get-Content $o -EA SilentlyContinue)) { "LOG $l" }
# the build the game holds, read once per game session
$data = 'C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data'
$files = 'ArgoniaNWPlaces.esp', 'ArgoniaNewWorld.esm', 'ArgoniaProvingGround.esp'
$game = Get-Process SkyrimSE -EA SilentlyContinue | Select-Object -First 1
$key = (@("$($game.StartTime.Ticks)") + ($files | ForEach-Object { $f = Get-Item "$data\$_" -EA SilentlyContinue; "$_ $($f.Length) $($f.LastWriteTimeUtc.Ticks)" })) -join ';'
$cache = 'C:\argonia\state\hand-stamp.json'
$st = $null; try { $st = Get-Content $cache -Raw -EA Stop | ConvertFrom-Json } catch { }
if (-not $st -or $st.key -ne $key) {
  $h = @{}; foreach ($f in $files) { $h[$f] = (Get-FileHash "$data\$f" -Algorithm SHA256 -EA SilentlyContinue).Hash }
  $st = [pscustomobject]@{ key = $key; hashes = $h }
  $st | ConvertTo-Json | Set-Content $cache
}
foreach ($f in $files) { "STAMP $f $($st.hashes.$f)" }
if (Test-Path "$logs\hand.json") { "JSON " + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$logs\hand.json")) }
if (Test-Path "$logs\hand.jpg") { "JPG " + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$logs\hand.jpg")) }
