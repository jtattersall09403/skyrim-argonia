# The game-machine jobs, run by records_jobs.sh from the build VM. Inputs arrive in
# C:\argonia\records\in, outputs leave from C:\argonia\records\out. Nothing here is committed or shipped.
#   -Stage papyrus   compile in\papyrus\*.psc with the CK's PapyrusCompiler against the base sources from the CK's
#                    own Scripts.zip (unpacked once to records\base\Source\Scripts) and SKSE's (in\skse, before
#                    the game's), out\papyrus\*.pex + compile.log
#   -Stage bsarch    pack our own files (out\papyrus\*.pex as scripts\) into out\Argonia.bsa with BSArch
#   -Stage facegen   bake the faces of in\facegen\bake.txt (one form key a line, ArgoniaNWPlaces.esp:XXXXXX) with the
#                    Creation Kit's FaceGen export, run in the desktop session on the places plugin the NewWorld stack
#                    has laid in Data: CreationKit.exe -ExportFaceGenData:ArgoniaNWPlaces.esp, then each listed person's two files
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
    $plugin = 'ArgoniaNWPlaces.esp'; $held = "$Data\$plugin.bake-held"
    if (Test-Path $held) { Move-Item -Force $held "$Data\$plugin" }   # a cut-off run's held plugin put back
    Need "$Data\$plugin" "$plugin in Data (lay it first: places_deploy.sh)"
    $list = @(Get-Content "$In\facegen\bake.txt" | Where-Object { $_.Trim() })
    $geom = "$Data\meshes\actors\character\facegendata\facegeom\$plugin"
    $tint = "$Data\textures\actors\character\facegendata\facetint\$plugin"
    $dst = "$Out\facegen"; Remove-Item $dst -Recurse -Force -EA SilentlyContinue
    New-Item -ItemType Directory -Force "$dst\meshes\actors\character\facegendata\facegeom\$plugin", "$dst\textures\actors\character\facegendata\facetint\$plugin" | Out-Null
    # The kit takes most of an hour. A bake whose later step failed is read again, never baked again: once the kit is
    # done its files are moved out of Data to $kept (the game's next start lays Data afresh and would take them), then
    # its plugin's hash and start are written to $baked; a run on the same faces-only plugin starts from there.
    $baked = "$Root\facegen-baked.txt"; $kept = "$Root\facegen-kept"
    Need "$In\facegen\$plugin" "the faces-only $plugin (records_jobs.sh facegen makes it)"
    $inHash = (Get-FileHash "$In\facegen\$plugin").Hash
    $was = @(Get-Content $baked -EA SilentlyContinue)
    $again = $was.Count -eq 2 -and $was[0] -eq $inHash -and (Test-Path "$kept\geom") -and (Test-Path "$kept\tint")
    if ($again) { 'facegen: this plugin is baked already; its files are read again' }
    else { Remove-Item $baked, $kept, $geom, $tint -Recurse -Force -EA SilentlyContinue }   # only this plugin's bake is read back
    # Run in the desktop session (records_jobs.sh starts it there). Started by CreateProcess with the exact command
    # line: Start-Process left a trailing space on the argument, and the kit looked for "ArgoniaNWPlaces.esp " and
    # aborted ("MASTERFILE: Could not get file pointer"). The kit exports every person of the plugin, then stays
    # open on its last dialog: done when every listed person's two files exist and nothing new is written for 60 s.
    Add-Type -TypeDefinition @'
using System; using System.Collections.Generic; using System.Text; using System.Runtime.InteropServices;
public static class FgW {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr p, EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr SendMessage(IntPtr h, int m, IntPtr w, StringBuilder l);
  [DllImport("user32.dll")] public static extern IntPtr SendMessage(IntPtr h, int m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, int m, IntPtr w, IntPtr l);
  public static string Cls(IntPtr h) { var s = new StringBuilder(256); GetClassName(h, s, 256); return s.ToString(); }
  public static string Text(IntPtr h) { int n = (int)SendMessage(h, 0x000E, IntPtr.Zero, IntPtr.Zero); var s = new StringBuilder(n + 1); SendMessage(h, 0x000D, (IntPtr)(n + 1), s); return s.ToString(); }
  public static List<IntPtr> Tops(int pid) { var r = new List<IntPtr>(); EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid && IsWindowVisible(h)) r.Add(h); return true; }, IntPtr.Zero); return r; }
  public static List<IntPtr> Kids(IntPtr t) { var r = new List<IntPtr>(); EnumChildWindows(t, (h, l) => { r.Add(h); return true; }, IntPtr.Zero); return r; }
}
'@
    function Windows($proc) {
      foreach ($t in [FgW]::Tops($proc.Id)) {
        "window [$([FgW]::Cls($t))] '$([FgW]::Text($t))'"
        foreach ($k in [FgW]::Kids($t)) { if ([FgW]::IsWindowVisible($k)) { "  [$([FgW]::Cls($k))] '$([FgW]::Text($k))'" } }
      }
    }
    function Named($fk) { '00' + $fk.Split(':')[1].ToUpper().PadLeft(6, '0').Substring(0, 6) }
    # The kit bakes from the faces-only copy of the plugin (in\facegen\, ArgoniaPlacesBuild faces): the laid plugin
    # needs ArgoniaNewWorld.esm, whose references overflow the kit's handle table and stall it at loading. The laid
    # plugin is held aside meanwhile and put back after, also by the next run if this one was cut off.
    $t0 = Get-Date; $why = ''; $p = $null
    if ($again) { $t0 = [datetime]::Parse($was[1], $null, 'RoundtripKind') } else {
    Move-Item -Force "$Data\$plugin" $held
    Copy-Item "$In\facegen\$plugin" "$Data\$plugin"
    Remove-Item "$Game\EditorWarnings.txt" -EA SilentlyContinue
    try {
    $si = New-Object Diagnostics.ProcessStartInfo($ck, "-ExportFaceGenData:$plugin")
    $si.WorkingDirectory = $Game; $si.UseShellExecute = $false
    $p = [Diagnostics.Process]::Start($si); $null = $p.Handle   # keeps ExitCode readable after the kit exits
    $why = ''; $last = -1; $still = Get-Date; $cpuAt = 0; $busy = Get-Date
    while (-not $p.HasExited) {
      Start-Sleep 5
      foreach ($t in [FgW]::Tops($p.Id)) {   # the one known prompt: Scripts.zip is new, unpack? No (records_jobs keeps its own copy)
        $kids = [FgW]::Kids($t)
        if ($kids | Where-Object { [FgW]::Text($_) -match 'Scripts\.zip' }) {
          $no = $kids | Where-Object { ([FgW]::Text($_) -replace '&', '') -eq 'No' } | Select-Object -First 1
          if ($no) { [void][FgW]::PostMessage($no, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero) }
        }
      }
      $n = @(Get-ChildItem "$geom\*.nif", "$tint\*.dds", "$tint\*.tga" -EA SilentlyContinue).Count
      if ($n -ne $last) { $last = $n; $still = Get-Date }
      $quiet = ((Get-Date) - $still).TotalSeconds
      $all = -not ($list | Where-Object { $m = Named $_; -not ((Test-Path "$geom\$m.nif") -and ((Test-Path "$tint\$m.dds") -or (Test-Path "$tint\$m.tga"))) })
      if ($all -and $quiet -ge 60) { break }
      if ($n -gt 0 -and $quiet -ge 600) { $why = 'nothing new written for 10 minutes'; break }
      if ((Test-Path "$Game\EditorWarnings.txt") -and (Select-String -Quiet 'OUT OF HANDLE ARRAY' "$Game\EditorWarnings.txt")) { $why = 'its handle table overflowed (OUT OF HANDLE ARRAY ENTRIES)'; break }
      if ($p.HasExited) { break }
      $cpu = $p.TotalProcessorTime.TotalSeconds
      if ($n -eq 0) { if ($cpu - $cpuAt -gt 10) { $cpuAt = $cpu; $busy = Get-Date } elseif (((Get-Date) - $busy).TotalMinutes -ge 5) { $why = 'idle for 5 minutes before writing a face'; break } }
      if (((Get-Date) - $t0).TotalMinutes -ge 90) { $why = 'not finished in 90 minutes'; break }
    }
    $wins = @(); if (-not $p.HasExited) { $wins = @(Windows $p); $p.Kill(); [void]$p.WaitForExit(30000) }
    } finally {
      Get-Process CreationKit -EA SilentlyContinue | Stop-Process -Force
      Start-Sleep 2; Move-Item -Force $held "$Data\$plugin"
    }
    if ($why) { (@("facegen: the Creation Kit stopped: $why; its windows:") + $wins) | Tee-Object "$Out\facegen.log"; exit 1 }
    New-Item -ItemType Directory -Force $kept | Out-Null
    Move-Item $geom "$kept\geom"; Move-Item $tint "$kept\tint"
    $inHash, $t0.ToString('o') | Set-Content $baked
    }
    $geom = "$kept\geom"; $tint = "$kept\tint"
    # The kit writes each skin tint as a .tga; the game reads a .dds: made with DirectX's texconv (DynDOLOD's copy),
    # 512 x 512 uncompressed 32-bit with no mipmaps, as the Creation Kit writes Skyrim's own (1 048 704 bytes).
    $tc = 'C:\argonia\tools\dyndolod\DynDOLOD\Edit Scripts\Texconvx64.exe'; Need $tc 'texconv (DynDOLOD, setup.ps1 installs it)'
    $tgas = @(Get-ChildItem "$tint\*.tga" -EA SilentlyContinue)
    if ($tgas.Count) {
      # 50 a call: Windows refuses a command line over 32 767 characters, which about 200 of these paths reach
      for ($i = 0; $i -lt $tgas.Count; $i += 50) {
        & $tc -nologo -y -f R8G8B8A8_UNORM -m 1 -ft dds -o $tint @($tgas[$i..([Math]::Min($i + 49, $tgas.Count - 1))] | ForEach-Object FullName) | Out-Null
      }
      foreach ($f in $tgas) { if (Test-Path ($f.FullName -replace '\.tga$', '.dds')) { Remove-Item $f.FullName } }
    }
    $secs = [int]((Get-Date) - $t0).TotalSeconds
    $nifs = @(Get-ChildItem "$geom\*.nif" -EA SilentlyContinue); $made = $nifs.Count
    $log = @("facegen: CreationKit.exe -ExportFaceGenData:$plugin in $secs s; $made head meshes under $geom ($(($nifs | Select-Object -First 4 | ForEach-Object Name) -join ', ')); the kit $(if (-not $p) { 'had run before' } elseif ($p.HasExited) { "exited rc=$($p.ExitCode)" } else { 'was closed' })")
    $missing = @()
    foreach ($fk in $list) {
      $name = Named $fk
      $n = "$geom\$name.nif"; $d = "$tint\$name.dds"
      if ((Test-Path $n) -and (Test-Path $d)) {
        Copy-Item $n "$dst\meshes\actors\character\facegendata\facegeom\$plugin\"
        Copy-Item $d "$dst\textures\actors\character\facegendata\facetint\$plugin\"
        $log += "made $fk $name ($((Get-Item $n).Length) + $((Get-Item $d).Length) bytes)"
      } else { $missing += $fk; $log += "missed $fk $name" }
    }
    $log += "facegen: $($list.Count - $missing.Count)/$($list.Count) listed faces made"
    if (Test-Path "$Game\EditorWarnings.txt") { $log += @(Get-Content "$Game\EditorWarnings.txt" | Select-String 'aborting|file pointer' | ForEach-Object { "kit: $_" }) }
    $log | Set-Content "$Out\facegen.log"; $log | Select-Object -Last 12
    $raw = "$Out\facegen-raw"; Remove-Item $raw -Recurse -Force -EA SilentlyContinue   # what the kit wrote, as it wrote it
    New-Item -ItemType Directory -Force $raw | Out-Null
    Copy-Item $geom, $tint "$raw\" -Recurse -EA SilentlyContinue
    if ($missing.Count -eq 0) { Remove-Item $baked, $kept -Recurse -Force -EA SilentlyContinue }   # the made files live in ours\derived-NewWorld\argonia-faces, laid by stack.ps1
    # The kit also writes faces of other plugins' people the plugin touches; nothing it wrote is left in Data.
    $stray = @(Get-ChildItem "$Data\meshes\actors\character\facegendata\facegeom", "$Data\textures\actors\character\facegendata\facetint" -Recurse -File -EA SilentlyContinue | Where-Object { $_.LastWriteTime -ge $t0 })
    $stray | Remove-Item -Force
    "facegen: $($stray.Count) other plugins' face files the kit wrote removed from Data" | Add-Content "$Out\facegen.log"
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
