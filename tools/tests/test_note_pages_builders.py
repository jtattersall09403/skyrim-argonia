"""Every design page that takes notes is built by a builder in the repo (tools/newworld/note_pages.json `source`), never
from a scratch folder the tidy deletes (2026-12-15: round 3 of the main menu page was built in
~/.argonia/scratch/ui-design, which was gone when he asked for its sections to be overwritten)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_every_design_page_names_a_builder_in_the_repo():
    pages = json.loads((REPO / "tools/newworld/note_pages.json").read_text())["pages"]
    bad = [p["page"] for p in pages if p["page"] == "ui-design" and not (REPO / p["source"]).is_file()]
    assert not bad, f"pages whose builder is not a file of the repo: {bad}"
