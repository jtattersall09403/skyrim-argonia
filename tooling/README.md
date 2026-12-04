# tooling

| File | What it does |
|---|---|
| `guards/no_assets.py` | Refuses game or mod files, retail magic bytes, files over 1 MB and decompiler text (`--staged`, `--tree`; decision 0003) |
| `guards/allowlist.txt` | The only paths allowed over 1 MB |
| `guards/install_hooks.sh` | Installs the guard as the git pre-commit hook (`make hooks`) |
| `shell_guard.py` | Claude Code Bash hook: no sleep or polling, no destructive git, no pkill, no reading secrets |
| `lane_commit.sh` | Commits exact paths and lands them on main; never stashes or checks out; a deliberate revert (`git revert --no-commit`, then `LANE_ALLOW_REVERT=1 tooling/lane_commit.sh`) commits in one call, deletions included, and while that variable is set the gate's stale-leftover check and the level step leave the reverted files alone |
| `job_guard.sh`, `job_resume.sh` | Long jobs in the background that survive a spot reclaim and resume at boot (decision 0037); the play-machine lock |
| `agent_stop.sh` | Records a clean stop and writes the handover; the machine then idle-stops |
| `session_tidy.sh` | Closes tmux windows with no Claude under them and no client attached (the watchdog, resume.sh) |
| `handover.py` | The lead's handover for the fresh session a wake starts (open lanes, jobs, notes) and the wake rule: fresh, or continue while the prompt cache is warm |
| `worktree.sh` | A clean worktree at origin/main for a parallel agent |
| `land_ready.sh` | Is a lane ready to land: clean tree, merges squashed, a trial merge naming conflicts, ruff, generated files and stale built checks cured; seconds, no gate |
| `land_queue.sh` | One landing at a time, in order: `add [--place] <worktree>`, `status`, `wait <worktree>` |
| `pages.py` | The published pages (Atlas, story explorer): what landings owe, built and marked by the lead only |
| `lane_land.sh` | Lands a lane: land_ready first, rebase on main, the gate (skipped when this very tree ran green: its stamp), push, the main tree fast-forwarded, the worktree and branch removed |
| `disk.sh`, `tidy.py` | What fills the build VM's disk, and the one tidy of disk, lane worktrees and bucket; runs by itself (docs/machine-moves.md) |
| `owner_inbox.py` | The lead's only way to post to, ack, confirm and close owner issues, and the ledger of his items (`docs/owner-items.jsonl`) |
| `session_tokens.py` | Tokens and list-price dollars per model from the transcripts (`--brief`, `--last N`) |
| `plan_find.py` | What the plan already says about a topic: one search over the rulings, decisions, plan, story database, story lines, lore, design and research, grouped by layer (`--map` lists where each kind of answer lives) |
| `brief_template.py` | Writes and checks a short brief for a delegated agent (`--write`, `--check`) |
| `check_links.py` | Every relative markdown link under docs/, story/ and CLAUDE.md resolves |
| `gate.py`, `gate_map.toml` | The scoped gate behind `make check`: only the stages and tests a change reaches, a map edit included (the docstring is the recipe); `make check-all WHY=deploy|phase-close` runs everything, for those two occasions only |
| `tests/` | Unit tests for the above; run by `make check` when their code changes |
