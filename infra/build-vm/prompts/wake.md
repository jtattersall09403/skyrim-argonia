The owner wrote on GitHub (a new issue or a comment), or a job chain that asked for a wake when it was started ended; the "Woken by" line before this names which (the comment's url, or the job). This may be a fresh session: nothing of the last conversation is here, and everything needed is in the files. Following CLAUDE.md:

1. Read `~/.argonia/state/handover.md` (open lanes, jobs, the last lead's notes), then `cat ~/.argonia/state/agent-wake-pending`, act on it and delete the file.
2. Run `python3 tooling/owner_inbox.py --unread` and read every new owner comment, whatever it says; then the rest of CLAUDE.md's session start (PLAN, PROGRESS, the current phase file, `--items`, the studio notes, skill-fixes).
3. Act on the reply, record any ruling, close each answered issue (`owner_inbox.py --close N --commit SHA`), and continue the current phase. Expect interruption: commit small, keep `tooling/handover.py note` current, and resume from the tree.
4. Stop only when the work is complete or a blocker needs the owner; then post the owner issue and run `tooling/agent_stop.sh "<why>"`.
