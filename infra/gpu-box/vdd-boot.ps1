# Once per boot, at logon (chunk 0.0 §c): load the Virtual Display Driver with a fine grid of sizes in every shape a
# player's screen can have, make it the primary display, and point Sunshine at it. Each stream then only picks the
# closest size (sunshine-prep.ps1), with no driver reload: a reload renumbers \\.\DISPLAYn, and Sunshine reads its
# output_name only when it starts. Run by the scheduled task "argonia-vdd" (vdd-install.ps1); log in logs\vdd-boot.log.
# Each run reads back what it set. Until the display is proven (state\vdd-proven) it also goes back to the machine's own
# output once, the very way a fault does (the virtual display switched off), and reads the picture there. On any fault the virtual display is switched off, Sunshine captures the machine's own
# output again, and the next logon tries once more; vdd-install.ps1 reads the answer in state\vdd-result.txt.
$log = 'C:\argonia\logs\vdd-boot.log'
$conf = 'C:\Program Files\Sunshine\config\sunshine.conf'
$result = 'C:\argonia\state\vdd-result.txt'
function Set-Shape([string]$Device, [int]$Wide, [int]$High) {   # the desktop on this display alone, read back
  $r = [Disp]::SoleDisplay($Device, $Wide, $High, 60)
  $is = Get-CurrentMode $Device
  if ($r -ne 0 -or $is.W -ne $Wide -or $is.H -ne $High) { throw "$Device did not take ${Wide}x$High (answer $r, it is at $($is.W)x$($is.H))" }
}
function Get-VddPnp { Get-PnpDevice -Class Display -EA SilentlyContinue | ? { $_.FriendlyName -eq 'Virtual Display Driver' } | Select -First 1 }
# The way back: the virtual display off, the machine's own output at 1920x1080. The pin runs in a process of its own, as at
# logon: Windows Forms remembers the primary display it first saw. Returns what is then the desktop, or throws (Windows' own
# Basic Display output is no answer: it is never the stream's).
function Set-OwnOutput {
  Get-VddPnp | Disable-PnpDevice -Confirm:$false
  Start-Sleep 2
  $pin = powershell.exe -ExecutionPolicy Bypass -File C:\argonia\infra\display.ps1 pin
  Start-Sleep 1
  $now = "$([Disp]::ListDevices())"
  Add-Content $log "$(Get-Date -Format o) own output: $pin; $($now -replace "`r?`n", '; ')"
  foreach ($line in ($now -split "`r?`n")) {   # flags: 1 = part of the desktop, 4 = primary
    if ($line -notmatch '^(\S+) \[(.*)\] flags=(\d+)' -or ([int]$Matches[3] -band 5) -ne 5 -or $Matches[2] -match 'Virtual Display|Basic Display') { continue }
    $dev = $Matches[1]; $card = $Matches[2]; $is = Get-CurrentMode $dev
    if ($is.W -and $is.H) { return "$dev [$card] at $($is.W)x$($is.H)" }
  }
  throw "the machine's own output takes no picture with the virtual display off"
}
# The virtual display on, its monitor there: its \\.\DISPLAYn, which is another number each time.
function Start-Vdd {
  $pnp = Get-VddPnp
  if (-not $pnp) { throw 'no Virtual Display Driver' }
  Enable-PnpDevice -InstanceId $pnp.InstanceId -Confirm:$false
  for ($i = 0; $i -lt 40 -and -not (Get-VddDevice); $i++) { Start-Sleep -Milliseconds 300 }
  Start-Sleep 1
  $vdd = Get-VddDevice
  if (-not $vdd) { throw 'the virtual display did not come up' }
  # the card is listed before its monitor is, and only a monitor has sizes
  $mon = New-Object Disp+DISPLAY_DEVICE; $mon.cb = [Runtime.InteropServices.Marshal]::SizeOf($mon)
  for ($i = 0; $i -lt 40 -and -not ($has = [Disp]::EnumDisplayDevices($vdd, 0, [ref]$mon, 0)); $i++) { Start-Sleep -Milliseconds 300 }
  Add-Content $log "$(Get-Date -Format o) $vdd monitor: $(if ($has) { $mon.DeviceString } else { 'none' }); sizes before it is the desktop: $(@(Get-Modes $vdd).Count)"
  if (-not $has) { throw 'Windows lists the virtual display with no monitor on it' }
  $vdd
}
try {
  . C:\argonia\infra\display.ps1 -Cmd modes
  # Shapes (width / height): square, the Magic V5 unfolded (~1.08), 5:4, 4:3, 3:2, 16:10, 16:9, 2:1 and the V5
  # folded (~2.24), each at four widths: 37 sizes. The driver makes one mode of each size for its own rate and one more for
  # each rate under <global>, and above about 90 modes Windows refuses the monitor: the card is listed, with no size at all
  # (its issues 254 and 355; the maker's cure of 2026-12-03, 100 modes at most, is after 25.7.23). So <global> is taken out.
  $aspects = 1.0, 1.083, 1.25, 1.333, 1.5, 1.538, 1.6, 1.778, 2.0, 2.24   # 1.538: MacBook Air
  $widths = 1600, 1920, 2240, 2560
  $sizes = New-Object System.Collections.Generic.List[object]
  foreach ($a in $aspects) {
    foreach ($w in $widths) {
      $h = [int]([math]::Round($w / $a / 2) * 2)
      if ($h -ge 720 -and $w * $h -le 2560 * 1600 * 1.4) { $sizes.Add(@($w, $h)) }
    }
  }
  $sizes.Add(@(1920, 1080))
  $xmlPath = 'C:\VirtualDisplayDriver\vdd_settings.xml'
  $x = [xml](Get-Content $xmlPath)
  $x.vdd_settings.gpu.friendlyname = 'Tesla T4'
  $res = $x.vdd_settings.resolutions; $res.RemoveAll()
  $seen = @{}
  foreach ($s in $sizes) {
    $k = "$($s[0])x$($s[1])"; if ($seen[$k]) { continue }; $seen[$k] = 1
    $e = $x.CreateElement('resolution')
    foreach ($kv in @(@('width', $s[0]), @('height', $s[1]), @('refresh_rate', 60))) {
      $c = $x.CreateElement($kv[0]); $c.InnerText = "$($kv[1])"; [void]$e.AppendChild($c)
    }
    [void]$res.AppendChild($e)
  }
  $g = $x.vdd_settings.SelectSingleNode('global'); if ($g) { [void]$x.vdd_settings.RemoveChild($g) }
  $x.vdd_settings.SelectSingleNode('options/logging').InnerText = if (Test-Path 'C:\argonia\state\vdd-proven') { 'false' } else { 'true' }
  $x.Save($xmlPath)
  Add-Content $log "$(Get-Date -Format o) $($seen.Count) sizes at 60 written, $($x.SelectNodes('//g_refresh_rate').Count) rates for all"
  # The driver reads its settings only when it starts.
  $pnp = Get-VddPnp
  if (-not $pnp) { throw 'no Virtual Display Driver' }
  Disable-PnpDevice -InstanceId $pnp.InstanceId -Confirm:$false
  $vdd = Start-Vdd
  Set-Shape $vdd 1920 1080   # its sizes are read once it is the desktop, as sunshine-prep.ps1 reads them
  Add-Content $log "$(Get-Date -Format o) sizes as the desktop: $(@(Get-Modes $vdd).Count)"
  # the size the unfolded phone is given (2340x2160), chosen as sunshine-prep.ps1 chooses it
  $want = 2340 / 2160
  $best = @(Get-Modes $vdd | ? { $_.Hz -ge 59 -and $_.W * $_.H -le 2560 * 1600 * 1.4 }) |
    Sort-Object { [math]::Round([math]::Abs([math]::Log(($_.W / $_.H) / $want)), 3) }, { [math]::Abs($_.W * $_.H - 2340 * 2160) } |
    Select -First 1
  if (-not $best) { throw 'the virtual display offers no size' }
  if ([math]::Abs([math]::Log(($best.W / $best.H) / $want)) -gt 0.01) { throw "no size of the unfolded screen's shape: the nearest is $($best.W)x$($best.H)" }
  $own = 'proven before'
  if (-not (Test-Path 'C:\argonia\state\vdd-proven')) {
    Set-Shape $vdd $best.W $best.H
    $own = Set-OwnOutput
    $vdd = Start-Vdd
  }
  Set-Shape $vdd 1920 1080
  # Sunshine captures this display from now on.
  $lines = @(Get-Content $conf -EA SilentlyContinue | ? { $_ -notmatch '^(output_name|address_family|keep_sink_default)\s*=' })
  # keep_sink_default: the virtual audio device stays the default between streams, so a game left running keeps
  # its sound when a new session resumes it (each stream otherwise re-creates the device and the game goes quiet).
  ($lines + "output_name = $vdd" + 'keep_sink_default = enabled') | Set-Content $conf -Encoding ASCII
  Restart-Service SunshineService
  Start-Sleep 5
  if ((Get-Service SunshineService).Status -ne 'Running') { throw 'Sunshine did not start again' }
  $said = "proven: 2340x2160 gets $($best.W)x$($best.H); $($seen.Count) sizes loaded; own output: $own; $vdd primary at 1920x1080"
} catch {
  $said = "error: $_"
  try { Add-Content $log "$(Get-Date -Format o) displays: $([Disp]::ListDevices() -replace "`r?`n", '; ')" } catch { }
  try {
    if (Test-Path $conf) { $lines = @(Get-Content $conf | ? { $_ -notmatch '^output_name\s*=' }); $lines | Set-Content $conf -Encoding ASCII }
    try { [void](Set-OwnOutput) } finally { Restart-Service SunshineService }
  } catch { $said += "; going back to the machine's own output: $_" }
}
Add-Content $log "$(Get-Date -Format o) $said"
Set-Content $result $said
# The NVIDIA pop-up is handled by nv-popup.ps1 (its own logon task).
