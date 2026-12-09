"""A place's goods reach its band (owner, 2026-12-09: a place "needs to be worth going to as a low-level player and as
a high-level player and everything in between"; nothing reads the player's level, decision 0035). Read from the
place's stock source: the best tier its traders' lists reach, how many sellers reach the band's top, and the best
lock that holds goods, each against its wealth band's minimum (reach.json `traders.reach` and `security_reach`: read by
this check alone, never by the build, so the minimums never make a place's built plan stale).

    python3 -m tools.places.stock.spread [place_id ...]              the reach of each place and its shortfalls
    python3 -m tools.places.stock.spread --baseline place_id ...     write the place's shortfalls as owed

A shortfall the place owes (`spread_owed.jsonl`: "lists", "sellers", "store"), written when the rule came in, is
said, not failed; the place's agent cures it and deletes the row (a ratchet, as edges and sellers' use are).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STOCK = ROOT / "newworld" / "sources" / "stock"
WEALTH = ROOT / "newworld" / "story" / "data" / "db" / "place_wealth.jsonl"
PLACES = ROOT / "newworld" / "places"
OWED = "spread_owed.jsonl"
SECURITY_RANK = {"S0": 0, "S1": 1, "S2": 2, "S3": 3, "S4": 4, "S5": 5}
TIER = re.compile(r"\bT([1-6])\b")


def scale() -> dict:
    return json.loads((STOCK / "reach.json").read_text())


def band_of(place_id: str) -> str | None:
    for line in WEALTH.read_text().splitlines():
        r = json.loads(line) if line.strip() else {}
        if r.get("place_id") == place_id:
            return r.get("place_wealth_band_id")
    return None


def tiers_of_items() -> dict[str, int]:
    rows = json.loads((STOCK / "items.json").read_text())["items"]
    return {r["id"]: int(r["stock_tier_id"][1]) for r in rows if str(r.get("stock_tier_id") or "").startswith("T")}


def row_tier(row: dict, tiers: dict[str, int]) -> int:
    """A list row's tier: the ladder's, else the tier its reason states, else 1."""
    if row.get("item") in tiers:
        return tiers[row["item"]]
    m = TIER.search(str(row.get("why") or ""))
    return int(m.group(1)) if m else 1


def reach(stock: dict, tiers: dict[str, int]) -> dict:
    """The best list tier, the sellers reaching each tier, and the best goods-holding container's security and tier."""
    sellers = {}
    for t in stock.get("traders") or []:
        sellers[t.get("person")] = max([row_tier(r, tiers) for r in t.get("items") or []] or [0])
    held = [c for c in stock.get("containers") or [] if c.get("items")]
    top = max(held, key=lambda c: (SECURITY_RANK.get(c.get("security"), 0), int(str(c.get("tier") or "T0")[1:] or 0)),
              default=None)
    return {"best_list": max(sellers.values(), default=0), "sellers": sellers,
            "top_security": (top or {}).get("security"), "top_tier": (top or {}).get("tier")}


def owed(place_id: str, places: Path = PLACES) -> set[str]:
    p = places / place_id / OWED
    return {json.loads(line)["key"] for line in p.read_text().splitlines() if line.strip()} if p.exists() else set()


def faults(place_id: str, stock: dict | None = None, sc: dict | None = None, band: str | None = None,
           tiers: dict[str, int] | None = None, places: Path = PLACES) -> list[str]:
    o = owed(place_id, places)
    return [f for k, f in shortfalls(place_id, stock, sc, band, tiers) if k not in o]


def shortfalls(place_id: str, stock: dict | None = None, sc: dict | None = None, band: str | None = None,
               tiers: dict[str, int] | None = None) -> list[tuple[str, str]]:
    sc = sc or scale()
    band = band or band_of(place_id)
    want = (sc["traders"].get("reach") or {}).get(band or "")
    lock = (sc.get("security_reach") or {}).get(band or "")
    if stock is None:
        p = STOCK / "places" / f"{place_id}.json"
        if not p.exists():
            return []
        stock = json.loads(p.read_text())
    if not stock.get("traders") and not stock.get("containers"):
        return []
    r = reach(stock, tiers if tiers is not None else tiers_of_items())
    bad = []
    if want:
        top = int(want["tier"][1])
        at_top = [p for p, t in r["sellers"].items() if t >= top]
        if r["sellers"] and r["best_list"] < top:
            bad.append(("lists", f"{place_id} ({band}): its traders' lists reach T{r['best_list']}, its band's open sale reaches "
                       f"{want['tier']} (place-stock, Traders' lists)"))
        elif r["sellers"] and len(at_top) < want.get("sellers", 1):
            bad.append(("sellers", f"{place_id} ({band}): {len(at_top)} seller(s) reach {want['tier']}, its band wants "
                       f"{want['sellers']} (place-stock, Traders' lists)"))
    if lock and SECURITY_RANK.get(r["top_security"] or "S0", 0) < SECURITY_RANK[lock]:
        bad.append(("store", f"{place_id} ({band}): its best store holding goods is {r['top_security'] or 'none'}, its band "
                   f"owes one at {lock} (place-stock, Containers' contents)"))
    return bad


def baseline(place_id: str, places: Path = PLACES) -> int:
    keys = sorted({k for k, _ in shortfalls(place_id)})
    (places / place_id / OWED).write_text("".join(json.dumps({"key": k}) + "\n" for k in keys))
    return len(keys)


def main(argv: list[str]) -> int:
    if argv[:1] == ["--baseline"]:
        for pid in argv[1:]:
            print(f"{pid}: {baseline(pid)} shortfall(s) owed")
        return 0
    pids = argv or sorted(p.stem for p in (STOCK / "places").glob("*.json"))
    tiers = tiers_of_items()
    for pid in pids:
        p = STOCK / "places" / f"{pid}.json"
        st = json.loads(p.read_text()) if p.exists() else {}
        r = reach(st, tiers)
        print(f"{pid}\t{band_of(pid)}\tlists to T{r['best_list']}\tbest store {r['top_security']} {r['top_tier']}")
        o = owed(pid)
        for k, f in shortfalls(pid, st, tiers=tiers):
            print(f"  SHORT {f}" + ("  (owed)" if k in o else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
