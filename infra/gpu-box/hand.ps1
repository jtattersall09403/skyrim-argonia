# One hand action on the running game, then one still: the agent's hands and eyes for a check worked by hand.
# Run in the desktop session (tools/ingame/hand.sh wraps run.sh desktop). Never a sequence: one action per call.
#   hand.ps1 -Keys 'ENTER'              press keys in turn (names below, or 0xNN scancodes); 'W:1.5' holds W 1.5 s
#   hand.ps1 -Console 'tgm|tcl'          open the console, enter each line ('|' between lines), close it again
#                                        (-KeepConsole leaves it open so the still shows the replies); a call must
#                                        start with the console closed: open/closed is state the game does not report
#   hand.ps1 -Mouse '400,0'              move the mouse by dx,dy (turns the camera); 'click' left-clicks;
#                                        'pick,x,y' clicks screen pixel x,y (with the console open: selects that reference)
#                                        'wheel,10' scrolls 10 notches in (first person), 'wheel,-10' out
#   hand.ps1 -Type 'Check'               type text (a name box)
#   every call ends with one JPEG still (-Width wide, 1280 by default; 1920 for detail) to -Out (Desktop Duplication, as the stream sees it) and the game's state line
param([string]$Keys = '', [string]$Console = '', [string]$Mouse = '', [string]$Type = '',
      [string]$Out = 'C:\argonia\logs\hand.jpg', [double]$Settle = 0.6, [int]$Width = 1280, [switch]$KeepConsole)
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
  public static void Down(ushort s) { uint f = 8; if (s > 0xFF) { f |= 1; s &= 0xFF; } K(s, 0, f); }
  public static void Up(ushort s) { uint f = 8 | 2; if (s > 0xFF) { f |= 1; s &= 0xFF; } K(s, 0, f); }
  public static void Char(char c) { K((ushort)c, 0, 4); K((ushort)c, 0, 4 | 2); }
  public static void Move(int dx, int dy) { var i = new IN[1]; i[0].type = 0; i[0].mi.dx = dx; i[0].mi.dy = dy; i[0].mi.flags = 1; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
  public static void Wheel(int n) { var i = new IN[1]; i[0].type = 0; i[0].mi.data = (uint)n; i[0].mi.flags = 0x800; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
  public static void Click() { var i = new IN[1]; i[0].type = 0; i[0].mi.flags = 2; SendInput(1, i, Marshal.SizeOf(typeof(IN))); System.Threading.Thread.Sleep(60); i[0].mi.flags = 4; SendInput(1, i, Marshal.SizeOf(typeof(IN))); }
}
'@
$sc = @{ ESC = 0x01; ENTER = 0x1C; TAB = 0x0F; SPACE = 0x39; TILDE = 0x29; E = 0x12; W = 0x11; A = 0x1E; S = 0x1F; D = 0x20
         R = 0x13; F = 0x21; Q = 0x10; T = 0x14; Y = 0x15; Z = 0x2C; X = 0x2D; C = 0x2E; V = 0x2F; M = 0x32; J = 0x24
         SHIFT = 0x2A; CTRL = 0x1D; ALT = 0x38; BACK = 0x0E; F5 = 0x3F; F9 = 0x43
         UP = 0x1C8; DOWN = 0x1D0; LEFT = 0x1CB; RIGHT = 0x1CD }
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
if ($Type) { TypeText $Type }
if ($Console) {
  Press 'TILDE'; Start-Sleep -Milliseconds 400
  foreach ($line in $Console -split '\|') { TypeText $line.Trim(); Start-Sleep -Milliseconds 200; Press 'ENTER'; Start-Sleep -Milliseconds 500 }
  if (-not $KeepConsole) { Press 'TILDE'; Start-Sleep -Milliseconds 300 }
}
if ($Mouse -eq 'click') { [Hand]::Click() }
elseif ($Mouse -like 'pick,*') { $p = $Mouse -split ','; [Hand]::SetCursorPos([int]$p[1], [int]$p[2]) | Out-Null; Start-Sleep -Milliseconds 100; [Hand]::Click() }
elseif ($Mouse -like 'wheel,*') { $n = [int]($Mouse -split ',')[1]; for ($i = 0; $i -lt [math]::Abs($n); $i++) { [Hand]::Wheel([math]::Sign($n) * 120); Start-Sleep -Milliseconds 40 } }
elseif ($Mouse) { $dx, $dy = $Mouse -split ','; for ($i = 0; $i -lt 10; $i++) { [Hand]::Move([int]$dx / 10, [int]$dy / 10); Start-Sleep -Milliseconds 15 } }
Start-Sleep -Milliseconds ([int](1000 * $Settle))
$ff = 'C:\argonia\tools\ffmpeg\bin\ffmpeg.exe'
& $ff -hide_banner -loglevel error -y -f lavfi -i 'ddagrab=output_idx=0:framerate=10,hwdownload,format=bgra' -vf "scale=${Width}:-2" -frames:v 1 -q:v 3 $Out
"alive=$([bool]$g) grabbed=$(Test-Path $Out)"
