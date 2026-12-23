"""The town ware: furniture, vessels, baskets and hung goods of our own, made with the owner's city kit's own
constructors and materials, so they are of one piece with the houses it builds (docs/design/skyrim-asset-methods.md)."""


def key_of(name: str) -> str:
    """The base of a piece by the word its maker gave it."""
    from tools.places.own_bases import KIT_STATICS
    for k, r in KIT_STATICS.items():
        if r.get("namespace") == "townware" and r.get("kit") == name:
            return k
    raise SystemExit(f"layout: no piece of the town ware is called '{name}' (tools/places/ware/pieces.py)")

