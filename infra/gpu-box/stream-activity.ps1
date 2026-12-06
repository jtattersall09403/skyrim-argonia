# Is anyone streaming, and with what? Dot-sourced by idle-stop.ps1.
#   Get-StreamActivity  -> @{ streaming; clients; outKbps }
#   Get-StreamActivity -ClientsOnly  -> the same without the 3-second traffic reading (outKbps 0): for a caller that asks
#                                       only whether a person is connected (tools/ingame/hand.sh)
# Signals, any of which means a stream is live:
#   - Sunshine's log: a CLIENT CONNECTED with no CLIENT DISCONNECTED after it (Moonlight-Web and the Moonlight app
#     both stream through Sunshine; Moonlight-Web reaches it from localhost, the app from the internet);
#   - DCV: a live connection to the console session (dcv list-connections);
#   - traffic: the network adapter sending over 300 kbps (an idle machine sends a few kbps).
# Not TCP connections: Sunshine's TCP connections exist only while a stream is set up, not while it plays, so the
# first idle-stop stopped a live session after 15 minutes (2026-10-29).
function Get-StreamActivity([switch]$ClientsOnly) {
  $clients = @()
  $log = 'C:\Program Files\Sunshine\config\sunshine.log'
  if (Test-Path $log) {
    $last = Get-Content $log -Tail 4000 | Select-String -Pattern 'CLIENT (CONNECTED|DISCONNECTED)' | Select -Last 1
    if ($last -and $last.Line -match 'CLIENT CONNECTED') {
      # Moonlight-Web's page posts metrics every second; a Sunshine client without them is the Moonlight app.
      $recent = Get-ChildItem 'C:\argonia\logs\stream-metrics\*.jsonl' -EA SilentlyContinue | Sort LastWriteTime | Select -Last 1
      if ($recent -and $recent.LastWriteTime -gt (Get-Date).AddSeconds(-30)) { $clients = @('moonlight-web') } else { $clients = @('moonlight-app') }
    }
  }
  $dcv = 'C:\Program Files\NICE\DCV\Server\bin\dcv.exe'
  if (Test-Path $dcv) {
    $out = (& $dcv list-connections console 2>$null) -join ' '
    if ($out -and $out -notmatch 'no clients') { $clients += 'dcv' }
  }
  if ($ClientsOnly) { return @{ streaming = ($clients.Count -gt 0); clients = $clients; outKbps = 0 } }
  $a = (Get-NetAdapterStatistics | Measure-Object -Property SentBytes -Sum).Sum
  Start-Sleep -Seconds 3
  $b = (Get-NetAdapterStatistics | Measure-Object -Property SentBytes -Sum).Sum
  $outKbps = [math]::Round(($b - $a) * 8 / 3000)
  # the owner's stream is a connected viewer (Moonlight through Sunshine, or DCV); outbound traffic alone is not: an
  # agent's walk sends its stills and films over SSH, which read as a stream and refused updates (2026-12-06)
  @{ streaming = ($clients.Count -gt 0); clients = $clients; outKbps = $outKbps }
}
