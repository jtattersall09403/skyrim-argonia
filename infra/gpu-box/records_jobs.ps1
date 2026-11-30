# The game-machine jobs, run by records_jobs.sh from the build VM. Inputs arrive in
# C:\argonia\records\in, outputs leave from C:\argonia\records\out. Nothing here is committed or shipped.
#   -Stage papyrus   compile in\papyrus\*.psc with the CK's PapyrusCompiler against the base sources from the CK's
#                    own Scripts.zip (unpacked once to records\base\Source\Scripts) and SKSE's (in\skse, before
#                    the game's), out\papyrus\*.pex + compile.log
#   -Stage bsarch    pack our own files (out\papyrus\*.pex as scripts\) into out\Argonia.bsa with BSArch
#   -Stage facegen   bake the faces of in\facegen\bake.txt (one form key a line, ArgoniaNWPlaces.esp:XXXXXX) with the
#                    Creation Kit's FaceGen export, run on the places plugin the NewWorld stack has laid in Data:
#                    CreationKit.exe -ExportFaceGenData:ArgoniaNWPlaces.esp, then each listed person's two files
#                    copied to out\facegen\ (meshes\... and textures\...) and facegen.log naming what was made and missed
param([ValidateSet('papyrus', 'bsarch', 'facegen')][string]$Stage = 'papyrus')
$ErrorActionPreference = 'Stop'
$Game = 'C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition'
$Data = "$Game\Data"
$Root = 'C:\argonia\records'
$In = "$Root\in"; $Out = "$Root\out"
New-Item -ItemType Directory -Force $In, $Out | Out-Null

function Need($path, $what) { if (-not (Test-Path $path)) { throw "$what missing: $path" } }

switch ($Stage) {
  'papyrus' {
    $pc = "$Game\Papyrus Compiler\PapyrusCompiler.exe"
    Need $pc 'the Creation Kit (Steam: Skyrim Special Edition: Creation Kit)'
    # The compiler is built for CLR 2 (.NET 3.5), which the machine lacks (rc 0x80131700, game-9); it runs on CLR 4.
    $cfg = "$pc.config"
    if (-not (Test-Path $cfg)) {
      '<?xml version="1.0"?><configuration><startup useLegacyV2RuntimeActivationPolicy="true"><supportedRuntime version="v4.0"/></startup></configuration>' |
        Set-Content $cfg -Encoding ascii
    }
    # Unpacked outside Data, where stack.ps1 off (every deploy's fresh launch) would remove it.
    $base = "$Root\base\Source\Scripts"
    if (-not (Test-Path "$base\Actor.psc")) {
      Need "$Data\Scripts.zip" "the CK's Scripts.zip"
      Expand-Archive "$Data\Scripts.zip" -DestinationPath "$Root\base" -Force   # unpacks Source\Scripts
    }
    $flags = "$base\TESV_Papyrus_Flags.flg"; Need $flags 'the Papyrus flags file'
    $dst = "$Out\papyrus"; Remove-Item $dst -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory $dst | Out-Null
    & $pc "$In\papyrus" -all -f="$flags" -i="$In\papyrus;$In\skse;$base" -o="$dst" *> "$Out\compile.log"
    $rc = $LASTEXITCODE
    Get-Content "$Out\compile.log" -Tail 20
    $n = @(Get-ChildItem "$dst\*.pex").Count
    "papyrus: rc=$rc, $n .pex"
    if ($rc -ne 0) { exit 1 }
    # The compiler can exit 0 and write nothing for a script it failed: every source has its own non-empty .pex.
    $missing = @(Get-ChildItem "$In\papyrus\*.psc" | Where-Object { $p = "$dst\$($_.BaseName).pex"; -not (Test-Path $p) -or (Get-Item $p).Length -eq 0 } | ForEach-Object { $_.BaseName })
    if ($missing.Count -gt 0) { "papyrus: no .pex for $($missing -join ', ')"; exit 1 }
  }
  'facegen' {
    $ck = "$Game\CreationKit.exe"; Need $ck 'the Creation Kit (Steam: Skyrim Special Edition: Creation Kit)'
    $plugin = 'ArgoniaNWPlaces.esp'; Need "$Data\$plugin" "$plugin in Data (lay it first: places_deploy.sh)"
    $list = @(Get-Content "$In\facegen\bake.txt" | Where-Object { $_.Trim() })
    $geom = "$Data\meshes\actors\character\facegendata\facegeom\$plugin"
    $tint = "$Data\textures\actors\character\facegendata\facetint\$plugin"
    $dst = "$Out\facegen"; Remove-Item $dst -Recurse -Force -EA SilentlyContinue
    New-Item -ItemType Directory -Force "$dst\meshes\actors\character\facegendata\facegeom\$plugin", "$dst\textures\actors\character\facegendata\facetint\$plugin" | Out-Null
    Remove-Item $geom, $tint -Recurse -Force -EA SilentlyContinue   # only this run's bake is read back
    $t0 = Get-Date
    $p = Start-Process $ck -ArgumentList "-ExportFaceGenData:$plugin" -WorkingDirectory $Game -PassThru
    if (-not $p.WaitForExit(90 * 60 * 1000)) { $p.Kill(); "facegen: the Creation Kit did not finish in 90 minutes" | Tee-Object "$Out\facegen.log"; exit 1 }
    $secs = [int]((Get-Date) - $t0).TotalSeconds
    $made = @(Get-ChildItem "$geom\*.nif" -EA SilentlyContinue).Count
    $log = @("facegen: CreationKit.exe -ExportFaceGenData:$plugin rc=$($p.ExitCode) in $secs s; $made head meshes under $geom")
    $missing = @()
    foreach ($fk in $list) {
      $name = '00' + $fk.Split(':')[1].ToUpper().PadLeft(6, '0').Substring(0, 6)
      $n = "$geom\$name.nif"; $d = "$tint\$name.dds"
      if ((Test-Path $n) -and (Test-Path $d)) {
        Copy-Item $n "$dst\meshes\actors\character\facegendata\facegeom\$plugin\"
        Copy-Item $d "$dst\textures\actors\character\facegendata\facetint\$plugin\"
        $log += "made $fk $name ($((Get-Item $n).Length) + $((Get-Item $d).Length) bytes)"
      } else { $missing += $fk; $log += "missed $fk $name" }
    }
    $log += "facegen: $($list.Count - $missing.Count)/$($list.Count) listed faces made"
    $log | Set-Content "$Out\facegen.log"; $log | Select-Object -Last 12
    Remove-Item $geom, $tint -Recurse -Force -EA SilentlyContinue   # the made files live in ours\derived-NewWorld\argonia-faces, laid by stack.ps1
    if ($missing.Count -gt 0) { exit 1 }
  }
  'bsarch' {
    $ba = 'C:\argonia\tools\BSArch\BSArch.exe'; Need $ba 'BSArch (xEdit tools; setup.ps1 installs it)'
    $stage = "$Root\bsa"; Remove-Item $stage -Recurse -Force -EA SilentlyContinue
    New-Item -ItemType Directory -Force "$stage\scripts" | Out-Null
    Copy-Item "$Out\papyrus\*.pex" "$stage\scripts\"
    & $ba pack $stage "$Out\Argonia.bsa" -sse -z -mt
    if ($LASTEXITCODE -ne 0) { exit 1 }
    & $ba "$Out\Argonia.bsa" -list | Set-Content "$Out\bsa-contents.txt"
    "bsarch: $(@(Get-Content "$Out\bsa-contents.txt").Count) listed"
  }
}
