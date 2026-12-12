# One hand action on the running game, then one still: the agent's hands and eyes for a check worked by hand.
# Run in the desktop session (tools/ingame/hand.sh wraps run.sh desktop). Never a sequence: one action per call.
#   hand.ps1 -Keys 'ENTER'              press keys in turn (names below, or 0xNN DirectInput codes); 'W:1.5' holds W 1.5 s
#   hand.ps1 -Console 'tgm|tcl'          open the console, enter each line ('|' between lines), close it again
#                                        (-KeepConsole leaves it open so the still shows the replies); a call must
#                                        start with the console closed: open/closed is state the game does not report
#   hand.ps1 -Mouse '400,0'              move the mouse by dx,dy (turns the camera); 'click' left-clicks;
#                                        'pick,x,y' clicks screen pixel x,y (with the console open: selects that reference;
#                                        it sets the Windows cursor, which only the console follows)
#                                        'menu,x,y' clicks pixel x,y of an open menu (the journal, the settings pages):
#                                        a menu's cursor moves only by the mouse's own movement, so it is pushed to the
#                                        top-left corner and moved from there by x,y
#                                        'park' pushes a menu's cursor into the bottom-right corner, off what the
#                                        menu shows (a filmed walk parks it after every move that leaves a menu open)
#                                        'hold:1500' holds the left button 1.5 s (a bow drawn and loosed, a power
#                                        attack); 'rclick' right-clicks; 'rhold:2000' holds the right button 2 s (block)
#                                        'wheel,10' scrolls 10 notches in (first person), 'wheel,-10' out
#   hand.ps1 -Type 'Check'               type text (a name box)
#   hand.ps1 -Cmd 'pos=x,y,z|drop=1|angle=ax,az|view=first' -Wait   (with -Console 'coc <cell>' first: into that room, then the stand)
#                                        a command to ArgoniaHandState (skse/ArgoniaHandState): move, seat on the surface
#                                        under the point, face, first or third person; 'hour=22' sets the hour;
#                                        'ref=selected' (the console's picked reference) or 'ref=<hex id>' reads that
#                                        reference's lock and owner into every state line after; -Wait then waits until the
#                                        plugin reports it applied and the game settled (no loading, every grid cell
#                                        attached, the player still for a second); no fixed wait; -Wait after -Keys or
#                                        -Console (a coc, a door) waits the same way for the load it starts
#   the plugin is laid by `stack.ps1 on -Hand` (tools/ingame/walk_ready.sh starts the game so), never on the owner's cards
#   every call ends with one JPEG still (-Width wide, 1280 by default; 1920 for detail) to -Out (Desktop Duplication,
#   as the stream sees it) and the game's state line at that moment beside it (-Out with .json: the plugin's
#   hand-state.json, or {"state": null} when the plugin is not loaded)
param([string]$Keys = '', [string]$Console = '', [string]$Mouse = '', [string]$Type = '', [string]$Cmd = '',
      [string]$Out = 'C:\argonia\logs\hand.jpg', [double]$Settle = 0.6, [int]$Width = 1280, [switch]$KeepConsole,
      [switch]$Wait, [int]$WaitCap = 180, [double]$StillMatch = 2)
$Logs = 'C:\argonia\logs'
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Hand {
  [StructLayout(LayoutKind.Sequential)] struct MI { public int dx, dy; public uint data, flags, time; public IntPtr extra; }
  [StructLayout(LayoutKind.Sequential)] struct KI { public ushort vk, scan; public uint flags, time; public IntPtr extra; public uint pad1, pad2; }
  [StructLayout(LayoutKind.Explicit)] struct IN { [FieldOffset(0)] public uint type; [FieldOffset(8)] public MI mi; [FieldOffset(8)] public KI ki; }
  [DllImport("user32.dll")] static extern uint SendInput(uint n, IN[] i, int size);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  static void K(ushort scan, ushort vk, uint flags) { var i = new IN[1]; i[0].type = 1; i[0].ki.scan = scan; i[0].ki.vk = vk; i[0].ki.flags = flags; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
  // a key is its DirectInput code (DIK_*), as the game reads it: a code of 0x80 or more is an extended key, sent as its
  // scancode (the code less 0x80) with the extended flag (DIK_UP 0xC8 is E0 48); the bare code is no key at all
  public static void Down(ushort s) { uint f = 8; if (s >= 0x80) { f |= 1; s &= 0x7F; } K(s, 0, f); }
  public static void Up(ushort s) { uint f = 8 | 2; if (s >= 0x80) { f |= 1; s &= 0x7F; } K(s, 0, f); }
  public static void Char(char c) { K((ushort)c, 0, 4); K((ushort)c, 0, 4 | 2); }
  public static void Move(int dx, int dy) { var i = new IN[1]; i[0].type = 0; i[0].mi.dx = dx; i[0].mi.dy = dy; i[0].mi.flags = 1; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
  public static void Wheel(int n) { var i = new IN[1]; i[0].type = 0; i[0].mi.data = (uint)n; i[0].mi.flags = 0x800; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
  // a mouse button pressed, held ms and let go, by the same SendInput path as Click: left down 2 / up 4, right 8 / 16
  public static void Hold(uint down, uint up, int ms) { var i = new IN[1]; i[0].type = 0; i[0].mi.flags = down; SendInput(1, i, Marshal.SizeOf(typeof(IN))); System.Threading.Thread.Sleep(ms); i[0].mi.flags = up; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
  public static void Click() { var i = new IN[1]; i[0].type = 0; i[0].mi.flags = 2; SendInput(1, i, Marshal.SizeOf(typeof(IN))); System.Threading.Thread.Sleep(60); i[0].mi.flags = 4; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
}
'@
$sc = @{ ESC = 0x01; ENTER = 0x1C; TAB = 0x0F; SPACE = 0x39; TILDE = 0x29; E = 0x12; W = 0x11; A = 0x1E; S = 0x1F; D = 0x20
         R = 0x13; F = 0x21; Q = 0x10; T = 0x14; Y = 0x15; Z = 0x2C; X = 0x2D; C = 0x2E; V = 0x2F; M = 0x32; J = 0x24
         SHIFT = 0x2A; CTRL = 0x1D; ALT = 0x38; BACK = 0x0E; F5 = 0x3F; F9 = 0x43
         UP = 0xC8; DOWN = 0xD0; LEFT = 0xCB; RIGHT = 0xCD }
$sc.ESCAPE = $sc.ESC; $sc.RETURN = $sc.ENTER; $sc.BACKSPACE = $sc.BACK
# every key is known before any is pressed: a name neither in the table nor a hex scancode stops the call with the names
foreach ($k in ($Keys -split ',' | Where-Object { $_.Trim() })) {
  $n = ($k.Trim() -split ':')[0]
  if (-not $sc.ContainsKey($n) -and $n -notmatch '^(0x)?[0-9A-Fa-f]{1,2}$') {
    throw "unknown key $n (known: $(($sc.Keys | Sort-Object) -join ', '), or a hex DirectInput code)" } }
$g = Get-Process SkyrimSE -EA SilentlyContinue | Select -First 1
if ($g -and $g.MainWindowHandle -ne 0) { [Hand]::SetForegroundWindow($g.MainWindowHandle) | Out-Null }
function Press($tok) {
  $name, $hold = $tok -split ':'
  $s = if ($sc.ContainsKey($name)) { $sc[$name] } else { [Convert]::ToUInt16($name, 16) }
  [Hand]::Down($s); Start-Sleep -Milliseconds ([int](1000 * $(if ($hold) { [double]$hold } else { 0.08 })))
  [Hand]::Up($s); Start-Sleep -Milliseconds 150
}
if ($Keys) { foreach ($k in $Keys -split ',') { Press $k.Trim() } }
# Text goes in as scancodes: the game's text boxes and console read DirectInput, not the characters SendInput's
# Unicode events make (they arrive as nothing).
$row = @{}; $i = 0; foreach ($ch in '1234567890-='.ToCharArray()) { $row[$ch] = 0x02 + $i; $i++ }
$i = 0; foreach ($ch in 'qwertyuiop'.ToCharArray()) { $row[$ch] = 0x10 + $i; $i++ }
$i = 0; foreach ($ch in 'asdfghjkl;'.ToCharArray()) { $row[$ch] = 0x1E + $i; $i++ }
$i = 0; foreach ($ch in 'zxcvbnm,./'.ToCharArray()) { $row[$ch] = 0x2C + $i; $i++ }
$row[[char]' '] = 0x39; $row[[char]"'"] = 0x28
function TypeText($t) {
  foreach ($c in $t.ToCharArray()) {
    $lc = [char]::ToLower($c); $shift = ($c -cne $lc) -or ($c -eq '_')
    if ($c -eq '_') { $lc = [char]'-' }
    if (-not $row.ContainsKey($lc)) { continue }
    if ($shift) { [Hand]::Down(0x2A) }
    [Hand]::Down([uint16]$row[$lc]); Start-Sleep -Milliseconds 25; [Hand]::Up([uint16]$row[$lc])
    if ($shift) { [Hand]::Up(0x2A) }
    Start-Sleep -Milliseconds 25
  }
}
function State { try { Get-Content "$Logs\hand-state.json" -Raw -EA Stop | ConvertFrom-Json } catch { $null } }
if ($Type) { TypeText $Type }
if ($Console) {
  # opened only when the plugin says it is closed: a console left open (-KeepConsole) was closed by a blind press and
  # the line typed into the game (autorun, the clock moved, a dialogue started)
  $st0 = State; if (-not ($st0 -and $st0.console)) { Press 'TILDE'; Start-Sleep -Milliseconds 400 }
  # the game's console has no clear command ('clr' and 'cls' answer "not found"): such a line is dropped, and a console
  # read is the last lines of its history
  foreach ($line in $Console -split '\|') {
    if ($line.Trim() -in @('clr', 'cls', 'clear')) { Write-Host "hand: '$($line.Trim())' is no console command in this game; dropped"; continue }
    # typed in lower case: the console reads either, and a capital is a shifted key some mods bind (Shift+O opened
    # Open Animation Replacer's window over the console and every key after it went astray)
    TypeText $line.Trim().ToLowerInvariant(); Start-Sleep -Milliseconds 200; Press 'ENTER'; Start-Sleep -Milliseconds 500 }
  # closed only when the plugin says it is still open: a coc's load closes it by itself, and a blind second press
  # opened it again over every later still (the game paused under it)
  if (-not $KeepConsole) {
    Start-Sleep -Milliseconds 700; $st = State
    if (-not $st -or $st.console) { Press 'TILDE'; Start-Sleep -Milliseconds 300 } }
  # a console line and a command in one call (a coc into a room, then the stand's position in it): the command waits
  # for the load the console line started, or the position would be applied in the cell being left
  if ($Cmd -and $Wait) {
    Start-Sleep 1; $t0 = Get-Date
    while (((Get-Date) - $t0).TotalSeconds -lt $WaitCap) {
      $s = State; if ($s -and $s.settled -and -not $s.loading) { break }; Start-Sleep -Milliseconds 250 } }
}
if ($Mouse -eq 'click') { [Hand]::Click() }
elseif ($Mouse -match '^hold:(\d+)$') { [Hand]::Hold(2, 4, [int]$Matches[1]) }
elseif ($Mouse -eq 'rclick') { [Hand]::Hold(8, 16, 60) }
elseif ($Mouse -match '^rhold:(\d+)$') { [Hand]::Hold(8, 16, [int]$Matches[1]) }
elseif ($Mouse -like 'pick,*') { $p = $Mouse -split ','; [Hand]::SetCursorPos([int]$p[1], [int]$p[2]) | Out-Null; Start-Sleep -Milliseconds 100; [Hand]::Click() }
elseif ($Mouse -like 'menu,*') {
  # the menu's cursor reads relative movement (DirectInput), never the Windows cursor: push it into the corner, then
  # move it by the pixel's offset in small steps (a large one is clamped or dropped), then click where it stands
  $p = $Mouse -split ','; for ($i = 0; $i -lt 60; $i++) { [Hand]::Move(-100, -100); Start-Sleep -Milliseconds 5 }
  $x = [int]$p[1]; $y = [int]$p[2]
  while ($x -gt 0 -or $y -gt 0) { $mx = [math]::Min($x, 40); $my = [math]::Min($y, 40); [Hand]::Move($mx, $my); $x -= $mx; $y -= $my; Start-Sleep -Milliseconds 5 }
  Start-Sleep -Milliseconds 150; [Hand]::Click() }
elseif ($Mouse -eq 'park') { for ($i = 0; $i -lt 60; $i++) { [Hand]::Move(100, 100); Start-Sleep -Milliseconds 5 } }
elseif ($Mouse -like 'wheel,*') { $n = [int]($Mouse -split ',')[1]; for ($i = 0; $i -lt [math]::Abs($n); $i++) { [Hand]::Wheel([math]::Sign($n) * 120); Start-Sleep -Milliseconds 40 } }
elseif ($Mouse) { $dx, $dy = $Mouse -split ','; for ($i = 0; $i -lt 10; $i++) { [Hand]::Move([int]$dx / 10, [int]$dy / 10); Start-Sleep -Milliseconds 15 } }
$waited = 'no'
if ($Cmd) {
  $id = [int64]((Get-Date).ToUniversalTime() - [datetime]'2026-01-01').TotalSeconds
  Set-Content "$Logs\hand-cmd.tmp" ("id=$id`n" + ($Cmd -split '\|' -join "`n")) -NoNewline
  Move-Item "$Logs\hand-cmd.tmp" "$Logs\hand-cmd.txt" -Force
  if ($Wait) {
    # the plugin writes its state four times a second; this reads it until the command is applied and the game has
    # settled (the plugin's own test: no loading, every grid cell attached, the player still for a second). The cap
    # is a failure, never the wait: an answer after it says "not settled".
    $t0 = Get-Date; $waited = 'not settled'
    while (((Get-Date) - $t0).TotalSeconds -lt $WaitCap) {
      $s = State
      if ($s -and $s.done -ge $id -and $s.settled) { $waited = 'settled'; break }
      Start-Sleep -Milliseconds 250
    }
  }
} elseif ($Wait) {
  # keys or console lines (a coc, a door's E): the same settled test, read once the load has had a second to begin
  Start-Sleep 1; $t0 = Get-Date; $waited = 'not settled'
  while (((Get-Date) - $t0).TotalSeconds -lt $WaitCap) {
    $s = State
    if ($s -and $s.settled -and -not $s.loading) { $waited = 'settled'; break }
    Start-Sleep -Milliseconds 250
  }
}
Start-Sleep -Milliseconds ([int](1000 * $Settle))
$ff = 'C:\argonia\tools\ffmpeg\bin\ffmpeg.exe'
function Grab($path) { & $ff -hide_banner -loglevel error -y -f lavfi -i 'ddagrab=output_idx=0:framerate=10,hwdownload,format=bgra' -vf "scale=${Width}:-2" -frames:v 1 -q:v 3 $path }
# How much of the view changed between two stills, in percent of a 160 by 90 grey copy's pixels that moved by more
# than 24 grey levels: a thing still fading in after a move changes a patch a lot; rain, mist, water and leaves move
# every pixel a little (the old mean difference read 3.5 to 9 in any weather) and the shrink averages them away
Add-Type -AssemblyName System.Drawing
function Grey($path) { $b = New-Object System.Drawing.Bitmap 160, 90; $g = [System.Drawing.Graphics]::FromImage($b)
  $i = [System.Drawing.Image]::FromFile($path); $g.DrawImage($i, 0, 0, 160, 90); $i.Dispose(); $g.Dispose()
  $v = New-Object int[] (160 * 90); for ($y = 0; $y -lt 90; $y++) { for ($x = 0; $x -lt 160; $x++) { $c = $b.GetPixel($x, $y); $v[$y * 160 + $x] = [int](($c.R + $c.G + $c.B) / 3) } }
  $b.Dispose(); , $v }
function Differ($a, $b) { $t = 0; for ($k = 0; $k -lt $a.Length; $k++) { if ([math]::Abs($a[$k] - $b[$k]) -gt 24) { $t++ } }; 100.0 * $t / $a.Length }
# After a wait, the still is kept only when the scene has settled to the eye: two stills two seconds apart that match
# (refs loaded by a move fade in for a few seconds after the plugin calls the game settled); up to five tries
$stable = $null
Grab $Out
if ($Wait) {
  $prev = "$Out.prev.jpg"
  for ($k = 0; $k -lt 5; $k++) {
    Move-Item $Out $prev -Force; Start-Sleep 2; Grab $Out
    $stable = [math]::Round((Differ (Grey $prev) (Grey $Out)), 2)
    if ($stable -le $StillMatch) { break }
  }
  Remove-Item $prev -EA SilentlyContinue
}
$st = State
$side = [IO.Path]::ChangeExtension($Out, '.json')
@{ state = $st; wait = $waited; stable = $stable; taken = (Get-Date).ToUniversalTime().ToString('o') } | ConvertTo-Json -Depth 5 -Compress | Set-Content $side
"alive=$([bool]$g) grabbed=$(Test-Path $Out) wait=$waited"
