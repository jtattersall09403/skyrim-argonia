#!/usr/bin/env bash
# The git hooks, shared by every worktree (they live in the repository's common hooks directory): pre-commit is the
# no-assets guard; commit-msg asks the commit-line rules the lane check applies (tooling/card_marks.py), so a message
# is refused when it is written, naming the line to paste. Safe to run again.
set -eu
hooks=$(git rev-parse --git-common-dir)/hooks
mkdir -p "$hooks"
cat > "$hooks/pre-commit" <<'H'
#!/usr/bin/env bash
top=$(git rev-parse --show-toplevel)
python3 "$top/tooling/guards/no_assets.py" --staged || exit 1
H
cat > "$hooks/commit-msg" <<'H'
#!/usr/bin/env bash
top=$(git rev-parse --show-toplevel)
[ -f "$top/tooling/card_marks.py" ] && grep -q main_hook "$top/tooling/card_marks.py" || exit 0
python3 "$top/tooling/card_marks.py" msg "$1" || exit 1
H
chmod +x "$hooks/pre-commit" "$hooks/commit-msg"
echo "pre-commit and commit-msg hooks installed in $hooks"
