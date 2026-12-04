# The gate. `make check` runs only the checks the change can reach (tooling/gate.py, its map tooling/gate_map.toml):
# the working tree against HEAD, or GATE_BASE=origin/main for a lane's branch, or GATE_PATHS="a b" for given paths.
# `make check-all WHY=deploy|phase-close` runs every stage and every test, only for those two occasions; without
# one of them it, and `make unit`, refuse (a landing runs `make check GATE_BASE=origin/main`).
PY := $(firstword $(wildcard $(HOME)/.argonia/venv/bin/python) python3)
RUFF := $(firstword $(wildcard $(HOME)/.argonia/venv/bin/ruff) $(shell command -v ruff) python3 -m ruff)

.PHONY: land atlas storyexplorer consistency check check-all full-why guard lint unit adaptation questtext questform reach hooks deploy plugin plugin-check plugin-seed

# The landing gate (tooling/land_gate.py; docs/design/gate.md): what a lane_land, place_land and lane_commit run.
land:
	@$(PY) tooling/land_gate.py $(if $(GATE_BASE),--base $(GATE_BASE)) $(GATE_PATHS)

check:
	@GATE_PY=$(PY) $(PY) tooling/gate.py run $(if $(GATE_BASE),--base $(GATE_BASE)) $(GATE_PATHS)

full-why:
	@case "$(WHY)" in deploy|phase-close) ;; *) echo "make: refused: a full run is only for a deploy or a phase's close (WHY=deploy or WHY=phase-close); a landing runs \`make check GATE_BASE=origin/main\`, which picks what the change reaches" >&2; exit 2 ;; esac

check-all: full-why guard lint unit adaptation questtext questform reach storyexplorer atlas consistency editsvalid
	@echo "CHECK GREEN (all)"

guard:
	@python3 tooling/guards/no_assets.py --tree
	@python3 tooling/dead_paths.py

lint:
	@$(RUFF) check -q tooling tools infra .claude

unit: full-why
	@$(PY) -m pytest -q tooling/tests tools/tests; rc=$$?; [ $$rc -eq 0 ] || [ $$rc -eq 5 ]
	@bash skse/check.sh

# The adaptation ledger's whole-set checks (phase 2): places, edits, prerequisites, danger, capacity, lore, 0006, 0035.
adaptation:
	@$(PY) -m tools.argonia_world.adaptation_check

# The slice quests' player-visible text, from the story data (review-writing section E): see tools/argonia_world/quest_text_check.py.
questtext:
	@$(PY) -m tools.argonia_world.quest_text_check check

# Every staged quest record compiled to the quest form and checked, against story/data/questform_owed.json
# (docs/design/quest-form.md); the example form passes.
questform:
	@$(PY) -m tools.questform gate

# Those compiled forms played by the paper game's walker: every quest reaches a completed ending from a new game,
# but the quests parked on tools/playtest/reach_owed.json, each skipped with a line (docs/design/paper-playtest.md).
reach:
	@$(PY) -m tools.playtest reach --compiled --gate

# The owner's story explorer is published from the current story sources (tools/newworld/story_explorer.py); a
# landing's gate skips it (the lead publishes: tooling/pages.py), a deploy's checks it.
storyexplorer:
	@$(PY) -m tools.newworld.story_explorer check

# The Atlas (the map page) is published from the current place records (tools/newworld/atlas_state.py).
atlas:
	@python3 -m tools.newworld.atlas_state check

# Every new-world data record against every other (tools/newworld/consistency.py, decision 0040): fails on any
# finding; the counts per cause, then `python -m tools.newworld.consistency` for each finding with its evidence.
consistency:
	@$(PY) -m tools.newworld.consistency --summary

hooks:
	@bash tooling/guards/install_hooks.sh

# Our plugin (decision 0018): plugin/Argonia (Spriggit YAML, the source) -> out/Argonia.esp; the check adds the round
# trip (serialised back, no diff) and the read-back table docs/research/skyrim/argonia-esp-records.md.
plugin:
	@bash tools/ArgoniaPlugin/plugin.sh build

plugin-check:
	@bash tools/ArgoniaPlugin/plugin.sh check

# Regenerate plugin/Argonia from tools/ArgoniaPlugin/shutdown.json and the staged load order's winners.
plugin-seed:
	@bash tools/ArgoniaPlugin/plugin.sh seed

# Our plugin and compiled scripts onto the play machine (infra/gpu-box/deploy.sh); run under tooling/job_guard.sh.
deploy:
	@bash infra/gpu-box/deploy.sh $(DEPLOY_ARGS)

# Every saved edits file and notes file parses and has its fields (tools/places/edits_valid.py).
editsvalid:
	@$(PY) -m tools.places.edits_valid --all
