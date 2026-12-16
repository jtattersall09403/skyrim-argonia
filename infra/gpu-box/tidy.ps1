# The play machine's C: tidied (owner, #128: "Tidy up the play machine disk, clear out everything not needed, and do
# that going forward too"). Run at each update's end (update_play_machine.sh) and at each LOD run's start (lod.ps1
# prepare). Deletes only what is remade or fetched again when wanted; never a mod's file (C:\argonia\MO2\mods), the
# game, the laid LOD, the tools, or the owner's saves (logs\saves.zip, My Games).
#   always: installers in downloads (setup.ps1 fetches again), the bench's world-file copy (bench_deploy.sh sends it
#   again), push leftovers, temp files and our logs older than 14 days
#   under the floor (-FloorGB, 30: lod.sh preflight's): the SKSE plugin's build tree (skse_build remakes it), then the
#   small world's LOD outputs (its proof is kept in proved.txt; a selftest makes them again)
param([int]$FloorGB = 30)
$ErrorActionPreference = 'Continue'
$free0 = (Get-PSDrive C).Free
function Drop($paths) { foreach ($p in $paths) { if ($p -and (Test-Path -LiteralPath $p)) {
  Remove-Item -LiteralPath $p -Recurse -Force -EA SilentlyContinue; "tidy: deleted $p" } } }
Drop @(Get-ChildItem C:\argonia\downloads -File -Include *.msi, *.exe, *.7z, *.zip -Recurse -EA SilentlyContinue | % FullName)
Drop @(Get-ChildItem C:\argonia\bench -File -Filter *.esm -EA SilentlyContinue | % FullName)
Drop @(Get-ChildItem C:\argonia\MO2\push -File -Filter *.tar -EA SilentlyContinue | % FullName)
$old = (Get-Date).AddDays(-1)
Drop @(Get-ChildItem C:\Windows\Temp, $env:TEMP -Force -EA SilentlyContinue | ? LastWriteTime -lt $old | % FullName)
Drop @(Get-ChildItem C:\argonia\logs -File -Filter *.log -Recurse -EA SilentlyContinue | ? LastWriteTime -lt (Get-Date).AddDays(-14) | % FullName)
# the small world's outputs only between selftests: its game folder stands while one runs (unlaid at its end)
$late = @('C:\argonia\skse\build') + $(if (Test-Path C:\argonia\lod-small\game) { @() } else { @('C:\argonia\lod-small\out', 'C:\argonia\lod-small\mod') })
foreach ($p in $late) {
  if ((Get-PSDrive C).Free -lt $FloorGB * 1GB) { Drop @($p) } }
$free1 = (Get-PSDrive C).Free
"tidy: C: free {0:N1} GB -> {1:N1} GB (floor $FloorGB GB)" -f ($free0 / 1GB), ($free1 / 1GB)
if ($free1 -lt $FloorGB * 1GB) { "tidy: STILL UNDER THE FLOOR" }
