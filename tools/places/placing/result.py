"""What became of each thing of a layout, as a typed result with its reasons: never read from the words."""
from __future__ import annotations

from dataclasses import dataclass, field

PLACED, UNSATISFIED, OPTIONAL_OMITTED = "PLACED", "UNSATISFIED", "OPTIONAL_OMITTED"
UNSUPPORTED, INVALID_INPUT, INTERNAL_ERROR, UNVERIFIED = "UNSUPPORTED", "INVALID_INPUT", "INTERNAL_ERROR", "UNVERIFIED"


@dataclass
class Why:
    code: str
    text: str
    kind: str = "refused"            # "refused", "unsupported", "input", "error", "note"
    measure: dict = field(default_factory=dict)   # the numbers behind it: sizes, distances, what is in the way

    def to_json(self) -> dict:
        return dict(code=self.code, kind=self.kind, text=self.text, **({"measure": self.measure} if self.measure else {}))


def no(code, text, **measure) -> Why:
    return Why(code, text, "refused", measure)


def un(code, text, **measure) -> Why:
    return Why(code, text, "unsupported", measure)


def bad(code, text, **measure) -> Why:
    return Why(code, text, "input", measure)


def note(text, **measure) -> Why:
    return Why("NOTE", text, "note", measure)


def result_of(whys, optional: bool) -> str:
    kinds = {w.kind for w in whys}
    if "error" in kinds:
        return INTERNAL_ERROR
    if "input" in kinds:
        return INVALID_INPUT
    if kinds & {"refused", "unsupported"}:
        return OPTIONAL_OMITTED if optional else UNSUPPORTED if "refused" not in kinds else UNSATISFIED
    return PLACED
