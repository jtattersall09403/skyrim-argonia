# The virtual display the stream is captured from, installed once, proven, or taken off again. The T4's own output has no
# size near a phone's unfolded screen (for 2340x2160 the nearest is 1280x1024), so without it every stream has black bars
# there. The owner allowed exactly this driver, its publisher's trust, and its removal if it fails (#131,
# issuecomment-8123829049: "Yes to the driver"): Virtual Display Driver 25.7.23, MIT, signed by SignPath Foundation.
# Run by stream_display.sh, by itself or as the last step of every update (places_deploy.sh), and by setup.ps1. It always exits 0 and ends with
# one line, "display: OK ...", "display: SKIPPED ..." or "display: OFF ...": a failure never stops an update, and leaves
# the stream on the T4's own output as it was.
$Root = 'C:\argonia'; $Dl = "$Root\downloads"; $State = "$Root\state"
$Proven = "$State\vdd-proven"; $Failed = "$State\vdd-failed"; $Trusted = "$State\vdd-trusted"; $Result = "$State\vdd-result.txt"
$Conf = 'C:\Program Files\Sunshine\config\sunshine.conf'; $Kept = "$State\sunshine.conf.before-vdd"
$Url = 'https://github.com/VirtualDrivers/Virtual-Display-Driver/releases/download/25.7.23/VirtualDisplayDriver-x86.Driver.Only.zip'
$Sha = 'e24210692b442b39af763536330ce78b423f19342b7a7792c26de3944e418b3a'   # the x64 driver, for all its file's name
$Signer = '3CF8CF26D8BA266C3A483AB7D26D4A818E317D76'                         # SignPath Foundation, on its catalogue
$NefUrl = 'https://github.com/nefarius/nefcon/releases/download/v1.21.0/nefcon_v1.21.0.zip'   # as setup.ps1 has it
$NefSha = '4c8e68f6b663598d77b7c3f76459b16fad00994e53ea8af0bd106a805dd5c18b'
$Try = 'try 3'   # raised with each correction of these scripts: a failure of an earlier one is no reason not to try again
$BootLog = "$Root\logs\vdd-boot.log"
$HwId = 'Root\MttVDD'; $Class = '4D36E968-E325-11CE-BFC1-08002BE10318'

function Get-Vdd { @(Get-PnpDevice -Class Display -EA SilentlyContinue | ? { $_.FriendlyName -eq 'Virtual Display Driver' }) }
function Get-Checked([string]$From, [string]$To, [string]$Hash) {   # a download, used only when it is the file that was checked
  if (-not (Test-Path $To)) { Invoke-WebRequest $From -OutFile $To -UseBasicParsing -TimeoutSec 120 }
  if ((Get-FileHash $To -Algorithm SHA256).Hash -ne $Hash) { Remove-Item $To -Force; throw "$(Split-Path $To -Leaf) is not the file that was checked" }
}
function Invoke-Bounded([string]$Exe, [string[]]$Arguments) {   # a program that never holds the update: two minutes at most
  $p = Start-Process $Exe -ArgumentList $Arguments -PassThru -WindowStyle Hidden
  $null = $p.Handle
  if (-not $p.WaitForExit(120000)) { $p.Kill(); throw "$(Split-Path $Exe -Leaf) $($Arguments[0]) did not end" }
  if ($p.ExitCode -notin 0, 3010) { throw "$(Split-Path $Exe -Leaf) $($Arguments[0]) ended with $($p.ExitCode)" }
}
# Everything this script put on the machine, off again: each part by itself, so one that fails leaves none of the rest.
# Returns what could not be undone.
function Remove-Vdd {
  $left = @()
  $parts = [ordered]@{
    'its logon task' = { Get-ScheduledTask -TaskName argonia-vdd -EA SilentlyContinue | % { Stop-ScheduledTask $_.TaskName -EA SilentlyContinue; Unregister-ScheduledTask $_.TaskName -Confirm:$false } }
    'the device' = { Get-Vdd | % { Invoke-Bounded pnputil.exe @('/remove-device', "`"$($_.InstanceId)`"") } }
    'the driver' = { Get-WindowsDriver -Online | ? { $_.OriginalFileName -like '*\mttvdd.inf' } | % { Invoke-Bounded pnputil.exe @('/delete-driver', $_.Driver, '/uninstall', '/force') } }
    "the publisher's trust" = { if (Test-Path $Trusted) { Remove-Item "Cert:\LocalMachine\TrustedPublisher\$Signer" -EA SilentlyContinue
        if (Test-Path "Cert:\LocalMachine\TrustedPublisher\$Signer") { throw 'still trusted' }; Remove-Item $Trusted } }
    'the settings' = { if (Test-Path C:\VirtualDisplayDriver) { Remove-Item C:\VirtualDisplayDriver -Recurse -Force } }
    "Sunshine's settings" = { if (Test-Path $Kept) { Copy-Item $Kept $Conf -Force; Remove-Item $Kept } }
    "the T4's output" = { Enable-ScheduledTask -TaskName argonia-display | Out-Null; Start-ScheduledTask -TaskName argonia-display; Start-Sleep 5; Restart-Service SunshineService }
  }
  foreach ($k in $parts.Keys) { try { $null = & $parts[$k] } catch { $left += "$k ($_)" } }
  Remove-Item $Proven -EA SilentlyContinue
  $left
}

# What the machine and the driver themselves said of this run, for the log of whoever ran it: read before all is taken off.
function Show-Said([int]$From) {
  @(Get-Content $BootLog -EA SilentlyContinue) | Select -Skip $From | % { "display said: $_" }
  $own = @(Get-ChildItem C:\VirtualDisplayDriver\Logs -Filter *.txt -EA SilentlyContinue | Get-Content)
  if ($own) { $own | Set-Content "$Root\logs\vdd-driver.log"; $own | Select -Last 40 | % { "driver said: $_" } } else { 'driver said: nothing (it wrote no log)' }
}

$ErrorActionPreference = 'Stop'
$began = $false; $from = 0
try {
  New-Item -ItemType Directory -Force $Dl, $State | Out-Null
  if ((Test-Path $Proven) -and (Get-Vdd)) { "display: OK, in place since $(Get-Content $Proven -TotalCount 1)"; exit 0 }
  $before = if (Test-Path $Failed) { "$(Get-Content $Failed -TotalCount 1)" }
  if ($before -like "$Try *") { "display: OFF, not tried again: $before (delete $Failed to try again)"; exit 0 }
  if (Get-Process SkyrimSE -EA SilentlyContinue) { 'display: SKIPPED, a game is running; the next update tries'; exit 0 }
  if (-not (Get-Process explorer -EA SilentlyContinue)) { 'display: SKIPPED, nobody is logged on at the desktop; the next update tries'; exit 0 }
  if (-not (Get-ScheduledTask -TaskName argonia-display -EA SilentlyContinue)) { 'display: SKIPPED, the T4 output has no logon task to go back to (setup.ps1)'; exit 0 }
  Get-Checked $Url "$Dl\vdd-25.7.23.zip" $Sha
  Expand-Archive "$Dl\vdd-25.7.23.zip" "$Dl\vdd-25.7.23" -Force; $dir = "$Dl\vdd-25.7.23\VirtualDisplayDriver"
  $sig = Get-AuthenticodeSignature "$dir\mttvdd.cat"
  if ($sig.SignerCertificate.Thumbprint -ne $Signer -or "$($sig.Status)" -in 'HashMismatch', 'NotSigned') {
    throw "the driver is signed by $($sig.SignerCertificate.Subject) ($($sig.Status)), not the publisher that was checked" }
  Get-Checked $NefUrl "$Dl\nefcon-1.21.0.zip" $NefSha
  Expand-Archive "$Dl\nefcon-1.21.0.zip" "$Dl\nefcon-1.21.0" -Force; $nef = "$Dl\nefcon-1.21.0\x64\nefconc.exe"

  $began = $true   # from here on, a failure takes everything off again
  if (-not (Test-Path "Cert:\LocalMachine\TrustedPublisher\$Signer")) {
    Set-Content $Trusted $Signer
    $store = New-Object Security.Cryptography.X509Certificates.X509Store('TrustedPublisher', 'LocalMachine')
    $store.Open('ReadWrite'); $store.Add($sig.SignerCertificate); $store.Close()
  }
  New-Item -ItemType Directory -Force C:\VirtualDisplayDriver | Out-Null
  Copy-Item "$dir\vdd_settings.xml" C:\VirtualDisplayDriver\ -Force
  if ((Test-Path $Conf) -and -not (Test-Path $Kept)) { Copy-Item $Conf $Kept }
  if (-not (Get-Vdd)) {
    Invoke-Bounded $nef @('--create-device-node', '--hardware-id', $HwId, '--class-name', 'Display', '--class-guid', $Class)
    Invoke-Bounded $nef @('--install-driver', '--inf-path', "`"$dir\MttVDD.inf`"")
    for ($i = 0; $i -lt 60 -and -not (Get-Vdd); $i++) { Start-Sleep -Milliseconds 500 }
    if (-not (Get-Vdd)) { throw 'Windows shows no virtual display after the install' }
  }
  if (-not (Get-ScheduledTask -TaskName argonia-vdd -EA SilentlyContinue)) {
    $a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-ExecutionPolicy Bypass -WindowStyle Hidden -File $Root\infra\vdd-boot.ps1"
    Register-ScheduledTask -TaskName argonia-vdd -Action $a -Trigger (New-ScheduledTaskTrigger -AtLogOn -User Administrator) -User Administrator -RunLevel Highest | Out-Null
  }
  # loaded and proven in the desktop's own session, where alone a display can be set: vdd-boot.ps1 writes what it read back
  Remove-Item $Result -EA SilentlyContinue
  $from = @(Get-Content $BootLog -EA SilentlyContinue).Count
  Start-ScheduledTask -TaskName argonia-vdd
  for ($i = 0; $i -lt 360 -and -not (Test-Path $Result); $i++) { Start-Sleep -Milliseconds 500 }
  $said = if (Test-Path $Result) { "$(Get-Content $Result -TotalCount 1)" } else { 'no answer from the desktop in three minutes' }
  if ($said -notlike 'proven:*') { throw $said }
  Disable-ScheduledTask -TaskName argonia-display | Out-Null   # at logon the virtual display takes its place
  Set-Content $Proven "$(Get-Date -Format o) $said"
  Remove-Item $Failed -EA SilentlyContinue
  Show-Said $from
  "display: OK, $said"
} catch {
  $why = "$_"
  if (-not $began) { "display: SKIPPED, nothing was installed: $why"; exit 0 }
  try { Show-Said $from } catch { "display said: could not be read ($_)" }
  $left = @(Remove-Vdd)
  $end = if ($left) { "NOT ALL TAKEN OFF, still there: $($left -join '; ')" } else { "taken off again with its publisher's trust" }
  Set-Content $Failed "$Try $(Get-Date -Format o) $why; $end"
  "display: OFF, the stream is on the T4's own output: $why; $end"
}
exit 0
