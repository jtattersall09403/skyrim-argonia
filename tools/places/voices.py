"""The barks' voice files (tools/ArgoniaPlaces/Build/Barks.cs): check the manifest the place layer's write leaves beside
the plugin (<esp>.voices.json) against King of the Murkmire's loose voice files, and lay them for the play machine.

    python -m tools.places.voices check [manifest] [kotm mod dir]   every kept line's source file present, every path
                                                                    by the engine's rule; exit 1 naming each miss
    python -m tools.places.voices script [manifest]                 the PowerShell the deploy runs on the play machine:
                                                                    copies each file from the owner's KotM mod folder
                                                                    into ours\\derived-NewWorld\\argonia-voices

The files are the owner's own download, copied on the machine that holds them and never committed (decision 0003).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "out/places/plugin/ArgoniaNWPlaces.esp.voices.json"
KOTM = Path.home() / ".argonia/stack/MO2/mods/king-of-the-murkmire"
REMOTE_MOD = r"C:\argonia\MO2\mods\king-of-the-murkmire"
REMOTE_OUT = r"C:\argonia\ours\derived-NewWorld\argonia-voices"


def voice_path(plugin: str, voice: str, quest: str, topic: str, info: int, response: int) -> str:
    """Where the engine reads a line's audio (Barks.VoicePath)."""
    return f"sound/voice/{plugin}/{voice}/{quest[:10]}_{topic[:15]}_{info & 0xFFFFFF:08x}_{response}.fuz".lower()


def check(manifest: dict, mod_dir: Path) -> list[str]:
    misses = []
    for ln in manifest["lines"]:
        want = voice_path(manifest["plugin"], ln["voice"], ln["quest"], ln["topic"], int(ln["info"], 16), ln["response"])
        if ln["to"] != want:
            misses.append(f"path rule: {ln['to']} should be {want}")
        if not (mod_dir / ln["from"]).is_file():
            misses.append(f"no source file: {ln['from']} (for {ln['to']})")
    return misses


def script(manifest: dict) -> str:
    lines = [f"$src = '{REMOTE_MOD}'; $dst = '{REMOTE_OUT}'",
             "Remove-Item $dst -Recurse -Force -EA SilentlyContinue",
             "$pairs = @("]
    lines += [f"  @('{ln['from'].replace('/', chr(92))}', '{ln['to'].replace('/', chr(92))}')," for ln in manifest["lines"]]
    lines[-1] = lines[-1].rstrip(",")
    lines += [")", "$miss = 0",
              "foreach ($p in $pairs) { $f = Join-Path $src $p[0]; $t = Join-Path $dst $p[1]",
              "  if (-not (Test-Path -LiteralPath $f)) { $miss++; Write-Output \"missing $f\"; continue }",
              "  New-Item -ItemType Directory -Force (Split-Path $t) | Out-Null; Copy-Item -LiteralPath $f $t -Force }",
              "Write-Output \"voices laid: $($pairs.Count - $miss) of $($pairs.Count)\"; if ($miss) { exit 1 }"]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("check", "script"):
        print(__doc__)
        return 2
    m = json.loads(Path(argv[1] if len(argv) > 1 else MANIFEST).read_text())
    if argv[0] == "script":
        sys.stdout.write(script(m))
        return 0
    misses = check(m, Path(argv[2]) if len(argv) > 2 else KOTM)
    print("\n".join(misses[:40]))
    print(f"voices: {len(m['lines'])} files, {len(misses)} misses")
    return 1 if misses else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
