"""Draw the new-art candidates' need against their cost, for the proposal and the asset explorer.

usage: python3 tools/newart/need_plot.py            reads docs/research/new-art/candidates.json, writes
                                                    docs/research/new-art/need-plot.svg (committed, drawn in the
                                                    proposal) and, when the workshop's venv has playwright, a PNG of it
                                                    to out/newart/explorer/img/lineup.need-plot.jpg for the explorer

Each candidate has `id`, `name`, `need` (0-10: how much the game needs it, by the owner's three tests), `cost` (0-10:
how hard and dear it is to make, fees and agent days together), `test` (a, b or c) and `order` (its place in the
recommended programme, or null when it is not recommended). Need runs up, cost runs right: the top left is
"most needed for least cost"."""
import json, subprocess, sys
from pathlib import Path
from html import escape
ROOT = Path(__file__).resolve().parents[2]
SRC, SVG = ROOT / "docs/research/new-art/candidates.json", ROOT / "docs/research/new-art/need-plot.svg"
W, H, L, R, T, B = 1100, 840, 90, 40, 70, 160
COL = {"a": "#2f7d6d", "b": "#b8742a", "c": "#7a4fa0"}
TEST = {"a": "a: promised and cannot be rewritten or dropped", "b": "b: placed often, nothing fitting held or sourceable", "c": "c: would substantially add to the feel"}


def svg(cands):
    x = lambda c: L + c / 10 * (W - L - R)
    y = lambda n: H - B - n / 10 * (H - T - B)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Inter, Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#fbfaf7"/>',
         f'<rect x="{L}" y="{T}" width="{(W - L - R) / 2}" height="{(H - T - B) / 2}" fill="#e9f3ef"/>',
         f'<text x="{L + 10}" y="{T + 22}" font-size="14" fill="#2f7d6d" font-weight="600">Most needed, least cost: do first</text>',
         f'<text x="{W / 2}" y="34" font-size="20" text-anchor="middle" fill="#222" font-weight="600">New art: how much we need each piece, against what it costs to make</text>']
    for i in range(11):
        o.append(f'<line x1="{x(i)}" y1="{T}" x2="{x(i)}" y2="{H - B}" stroke="#ddd"/><line x1="{L}" y1="{y(i)}" x2="{W - R}" y2="{y(i)}" stroke="#ddd"/>')
        o.append(f'<text x="{x(i)}" y="{H - B + 18}" font-size="12" text-anchor="middle" fill="#555">{i}</text><text x="{L - 10}" y="{y(i) + 4}" font-size="12" text-anchor="end" fill="#555">{i}</text>')
    o.append(f'<text x="{(L + W - R) / 2}" y="{H - B + 44}" font-size="15" text-anchor="middle" fill="#222">Cost and difficulty (0 cheap and sure, 10 dear and unproven)</text>')
    o.append(f'<text transform="translate(28 {(T + H - B) / 2}) rotate(-90)" font-size="15" text-anchor="middle" fill="#222">Need (0 none, 10 the game is wrong without it)</text>')
    for qx, qy, anchor, text in ((L + 10, T + 22, "start", ""), (W - R - 10, T + 22, "end", "Needed but dear: do once the cheap pieces are in"),
                                 (L + 10, H - B - 12, "start", "Cheap, little needed: only as fill-ins"), (W - R - 10, H - B - 12, "end", "Dear and little needed: not now")):
        if text:
            o.append(f'<text x="{qx}" y="{qy}" font-size="14" text-anchor="{anchor}" fill="#777" font-weight="600">{escape(text)}</text>')
    path = sorted((c for c in cands if c.get("order")), key=lambda c: c["order"])
    if path:
        o.append('<polyline fill="none" stroke="#2f7d6d" stroke-width="2" stroke-dasharray="6 5" stroke-opacity="0.7" points="' + " ".join(f'{x(c["cost"]):.0f},{y(c["need"]):.0f}' for c in path) + '"/>')
    placed = [(x(c["cost"]) - 10, y(c["need"]) - 10, x(c["cost"]) + 10, y(c["need"]) + 10) for c in cands]
    for c in sorted(cands, key=lambda c: -c["need"]):
        cx, cy = x(c["cost"]), y(c["need"])
        r = 9 if c.get("order") else 6
        o.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{COL[c["test"]]}" fill-opacity="{0.95 if c.get("order") else 0.4}" stroke="#fff" stroke-width="1.5"><title>{escape(c["name"])}: need {c["need"]}, cost {c["cost"]}</title></circle>')
        lab = (f'{c["order"]}. ' if c.get("order") else '') + c["name"]
        w = 6.9 * len(lab)
        def box(side, dy):
            x0 = cx + 13 if side == "start" else cx - 13 - w
            return (x0, cy + 4 + dy - 12, x0 + w, cy + 4 + dy + 3)
        def free(b):
            return b[0] > L and b[2] < W - R and all(b[2] < p[0] or b[0] > p[2] or b[3] < p[1] or b[1] > p[3] for p in placed)
        tries = [(s, dy) for dy in (0, 15, -15, 30, -30, 45, -45) for s in (("start", "end") if cx < W - 260 else ("end", "start"))]
        anchor, dy = next(((s, d) for s, d in tries if free(box(s, d))), tries[0])
        b = box(anchor, dy); placed.append(b); ty = cy + 4 + dy
        tx = cx + 13 if anchor == "start" else cx - 13
        o.append(f'<text x="{tx:.0f}" y="{ty:.0f}" font-size="12.5" text-anchor="{anchor}" fill="#222">{escape(lab)}</text>')
    lx, ly = L, H - B + 70
    for i, k in enumerate("abc"):
        o.append(f'<circle cx="{lx + 7}" cy="{ly + i * 20}" r="7" fill="{COL[k]}"/><text x="{lx + 21}" y="{ly + 5 + i * 20}" font-size="12.5" fill="#222">{escape(TEST[k])}</text>')
    o.append(f'<text x="{lx + 520}" y="{ly + 5}" font-size="12.5" fill="#555">Solid and numbered: recommended; the dashed line is the order.</text>')
    o.append(f'<text x="{lx + 520}" y="{ly + 25}" font-size="12.5" fill="#555">Faint: not recommended now.</text>')
    o.append('</svg>')
    return "\n".join(o)


if __name__ == "__main__":
    cands = json.loads(SRC.read_text())["candidates"]
    SVG.write_text(svg(cands))
    print(f"{len(cands)} candidates drawn to {SVG}")
    py = Path(subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True).stdout.strip()).parent / "out/newart"
    if len(sys.argv) == 1 and (py / ".venv/bin/python").exists():
        out = py / "explorer/img/lineup.need-plot.jpg"
        code = f"from playwright.sync_api import sync_playwright\nwith sync_playwright() as p:\n b=p.chromium.launch(); pg=b.new_page(viewport={{'width':{W},'height':{H}}}); pg.goto('file://{SVG}'); pg.screenshot(path='{out}', type='jpeg', quality=92); b.close()"
        subprocess.run([str(py / ".venv/bin/python"), "-c", code], check=True)
        print(f"and {out}")
