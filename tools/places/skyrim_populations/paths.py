"""One work folder for every file the measurement reads and writes (never the repo)."""
import os
from pathlib import Path

DEFAULT = Path.home() / ".argonia" / "scratch" / "skyrim-populations"


def work() -> Path:
    return Path(os.environ.get("ARGONIA_POP_WORK", DEFAULT))


def db_dir() -> Path:
    """The repo's story database (place.jsonl, place_danger.jsonl)."""
    return Path(__file__).resolve().parents[3] / "newworld" / "story" / "data" / "db"
