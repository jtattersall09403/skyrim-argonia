#!/usr/bin/env bash
# The game's load order as it numbers forms, read on the play machine from Plugins.txt and each plugin's header:
# {plugin: [index, light]} (a light plugin's index is its FE slot), written to the file given. The update writes it to
# ~/.argonia/state/loadorder.json (start states type form ids by it: tools/questform/startstate.py); the bench to its own.
#   infra/gpu-box/load_order.sh <out.json>
set -euo pipefail
gpu=$(cd "$(dirname "$0")" && pwd); run="${HAND_RUN:-$gpu/run.sh}"
out=$1; tmp=$out.tmp
"$run" ps '$g="C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data"; $names=@("Skyrim.esm","Update.esm","Dawnguard.esm","HearthFires.esm","Dragonborn.esm"); if (Test-Path "$g\..\Skyrim.ccc") { $names += @(Get-Content "$g\..\Skyrim.ccc" | ? { Test-Path "$g\$_" }) }; $names += @(Get-Content "$env:LOCALAPPDATA\Skyrim Special Edition\Plugins.txt" | ? { $_ -like "[*]*" } | % { $_.Substring(1) }); $seen=@{}; $rows=@(); foreach ($n in $names) { if ($seen[$n.ToLower()] -or -not (Test-Path "$g\$n")) { continue }; $seen[$n.ToLower()]=1; $fs=[IO.File]::OpenRead("$g\$n"); $b=New-Object byte[] 12; [void]$fs.Read($b,0,12); $fs.Close(); $f=[BitConverter]::ToUInt32($b, 8); $rows += ,@($n, (($f -band 1) -or $n -match "\.es[ml]$"), (($f -band 0x200) -or $n -match "\.esl$")) }; $o=[ordered]@{}; $i=0; $l=0; foreach ($r in @($rows | ? { $_[1] }) + @($rows | ? { -not $_[1] })) { if ($r[2]) { $o[$r[0]]=@($l,$true); $l++ } else { $o[$r[0]]=@($i,$false); $i++ } }; $o | ConvertTo-Json -Compress' \
  | tr -d '\r' > "$tmp"
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert isinstance(d, dict) and d' "$tmp" && mv "$tmp" "$out"
