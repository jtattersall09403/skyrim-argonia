# Materials and methods: where the shared recipes are

Every kit of ours, for buildings, rooms, furniture or a street's dressing, makes its wood, stone, metal, cloth and
joints by one set of recipes, each given the place's own settings. They live in the kit repository
(`/home/ubuntu/codex-city-kit-builder`, branch main), and so does the page that explains them. This page only says
where to look, so that nothing is written twice.

| You want | Read or use, in the kit repository |
|---|---|
| Which recipe makes which surface, what it costs, and what makes a made thing look made | `docs/materials-and-methods.md` |
| Every kit, and what it may take from the others | `docs/kits.md`, and `python tools/register.py show <kit>` |
| How to start a kit, its budgets and its hand-over | `docs/light-kit.md` |
| What Skyrim itself does and costs | [skyrim-asset-methods](skyrim-asset-methods.md) |

**Furniture, ware and dressing match the house they stand in.** A made table takes the same timber recipe with the
same settings as the beams above it (`kits/core/sheets/wood.py`), a pot rack the same iron (`metal.py`), a mat or a
basket the same reed (`fibre.py`), a banner or an awning the same cloth (`cloth.py`). Its joints come from
`kits/core/lite/craft.py`, and a well, a winch or a cart's wheel from `hoist.py`. Take the settings from the city's
own sheets and never choose them again by eye.

**Where a lesson goes.** Each kit session writes `lessons.md` in its own build folder as it works. The lane that owns
the recipes (the kit lessons lane, or the kits lane when that one is closed) reads them, with `python
tools/register.py uptake`, once a day while a kit session is open and once when a city is finished. It moves what is
general into `kits/core` and the shared page. It comments on a session's pull request only when something that session
uses has changed. Our own furnishing and dressing lanes write theirs in their state file, and the same lane gathers
them.
