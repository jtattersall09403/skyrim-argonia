#!/usr/bin/env python3
"""The owner inbox: the owner's GitHub issues, and every point he has made on them, answered where he made it.

Only the lead posts. A sub-agent never posts to the owner: it returns the text and the issue number it belongs on.
Every post goes through the `inbox` workflow, so it comes from github-actions[bot] and GitHub notifies the owner (the
build VM's `gh` is signed in as the owner). Every agent post carries AGENT_MARK; the readers here skip marked text,
so only the owner's own words count.

The rules the verbs enforce:
- Work that comes from something the owner wrote on an issue is acknowledged on that same issue and split into items
  of what he wrote. The items live in one tracked ledger, docs/owner-items.jsonl: the issue, his comment, the item in
  his own words, its state (open, doing, done, merged, dropped), the commit, the confirming comment's url.
- An item whose fix has landed and waits only for its look in the game is `doing` with that fix's commit
  (--item-state --commit): it counts as fixed and ready to check until --confirm makes it done. An item that is the
  same work as another of the issue is `merged` into it (--into K): counted once, as that item. An item his later
  words withdrew or overtook is `dropped`, with those words as its note. Neither is counted as work.
- When the lead acknowledges an owner comment it splits it into items (--item-add); --ack refuses a multi-point comment
  with no items recorded. A comment is multi-point when two or more of its lines start with a list or heading mark
  ("-", "*", "•", "#", "1.") or it has three or more paragraphs.
- Confirmation comes once, at the end (owner, 2026-12-11): nothing is posted when an item lands; at the close one
  comment per issue (--confirm N --item K,K,...) lists every item: what was done and where he can see it, and for an
  item not finished, why. No status comments, ever.
- A new issue is opened only for a topic no open issue covers: --post needs --on N (a comment on N) or --new-topic.
- Commit docs/owner-items.jsonl with the work: the ledger is the record.

  owner_inbox.py --items [N]                              items with their states (all open issues, or issue N)
  owner_inbox.py --item-add N --comment-id ID --item TEXT [--state open|doing|done] [--commit SHA] [--confirm-url U] [--one-off]
                                                          (an item from the text of an issue he opened: --comment-id 0)
  owner_inbox.py --item-state N --item K --state open|doing [--commit SHA] [--note TEXT]
                                                          (doing with --commit: the fix landed, its look owed)
  owner_inbox.py --item-state N --item K --state merged --into K2 --note WHY    the same work as item K2
  owner_inbox.py --item-state N --item K --state dropped --note "<his words>"   withdrawn or overtaken by him
  owner_inbox.py --ack N --body-file F                    "Acknowledged" + how each item will be actioned
  owner_inbox.py --confirm N --item K[,K...] --commit SHA --body-file F   at the close: the one comment on N for all its items
  owner_inbox.py --confirm N --item K[,K...] --confirm-url U          the confirming comment is already on N
  owner_inbox.py --post check|call --title T --body-file F (--on N | --new-topic WHY) [--part 0]
  owner_inbox.py --comment N --body-file F
  owner_inbox.py --done N --commit SHA [--body-file F]    what was done, then close (refused while items are open)
  owner_inbox.py --close N --commit SHA                   close an agent check or call once its answer is recorded
  owner_inbox.py --unread [--peek]                        owner comments and issues since the last read
  owner_inbox.py --watch                                  for the lead's Monitor: a line per unanswered comment of his
  owner_inbox.py --pending                                owner-opened issues with no acknowledgement yet
  owner_inbox.py --new-since 2026-10-28T18:00:00Z [--quiet]   exit 0 if the owner wrote since then, else 1
  owner_inbox.py --stop-check                             for agent_stop.sh: the items not yet settled
  owner_inbox.py --hook                                   for the PostToolUse hook (throttled): unread owner words,
                                                          missing acks
  owner_inbox.py --setup                                  labels and part milestones (idempotent)
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import uuid

REPO = "jtattersall09403/skyrim-argonia"
OWNER = "jtattersall09403"
AGENT_MARK = "<!-- argonia-agent"
ACK_MARK = "<!-- argonia-ack -->"
LABELS = {
    "owner-check": ("0e8a16", "Owner check: play something"),
    "owner-call": ("d93f0b", "Owner call: decide something"),
}
PARTS = {
    "0": "Part 0: Foundation",
    "1": "Part 1: The core loop",
    "2": "Part 2: The slice",
    "3": "Part 3: The game shell",
    "4": "Part 4: Build out sideways",
}
READ_MARK = pathlib.Path.home() / ".argonia" / "state" / "inbox-read"
ROOT = pathlib.Path(__file__).resolve().parents[1]
STATES = ("open", "doing", "done", "merged", "dropped")
SETTLED = ("done", "merged", "dropped")   # no longer work: never listed as left, never holding an issue open
MARK_RE = re.compile(r"^\s*([-*•#]|\d+[.)])\s")


def ledger_path():
    return pathlib.Path(os.environ.get("OWNER_ITEMS") or ROOT / "docs" / "owner-items.jsonl")


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gh(*args, data=None):
    out = subprocess.run(["gh", *args], input=data, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"gh {' '.join(args[:3])} failed: {out.stderr.strip()}")
    return out.stdout


def api(path, method="GET", fields=None, paginate=False):
    args = ["api", path, "-X", method]
    if paginate:
        args.append("--paginate")
    if fields is None and method == "GET":
        return get(path, paginate)
    if fields is None:
        return json.loads(gh(*args) or "null")
    return json.loads(gh(*args, "--input", "-", data=json.dumps(fields)) or "null")


GITHUB = pathlib.Path(os.environ.get("ARGONIA_GITHUB_CACHE") or pathlib.Path.home() / ".argonia" / "state" / "github")


def get(path, paginate=False):
    """A read of GitHub that costs nothing where nothing changed: each page is asked for with the tag of the copy held
    in GITHUB, and an answer of "not modified" is not counted against the hour's 5,000 requests, which every session
    under the owner's login shares (2026-12-23: the hour was spent in 45 minutes). Once GitHub says the hour is spent,
    no reader here asks again before the time it gives."""
    until = GITHUB / "spent-until"
    try:
        t = float(until.read_text())
    except (OSError, ValueError):
        t = 0
    if t > time.time():
        raise SystemExit(f"could not read GitHub: the hour's requests are spent until {datetime.datetime.fromtimestamp(t, datetime.timezone.utc):%H:%M} UTC")
    out, page = [], 1
    while True:
        got = _page(path if page == 1 else f"{path}{'&' if '?' in path else '?'}page={page}", until)
        if not paginate or not isinstance(got, list):
            return got
        out += got
        size = re.search(r"per_page=(\d+)", path)
        if len(got) < (int(size.group(1)) if size else 30):
            return out
        page += 1


def _page(path, until):
    f = GITHUB / (hashlib.sha1(path.encode()).hexdigest() + ".json")
    try:
        held = json.loads(f.read_text())
    except (OSError, ValueError):
        held = {}
    r = subprocess.run(["gh", "api", path, "-i", *(["-H", f"If-None-Match: {held['tag']}"] if held.get("tag") else [])],
                       capture_output=True, text=True)
    head, _, body = r.stdout.replace("\r\n", "\n").partition("\n\n")
    first, *lines = head.splitlines() or [""]
    h = {k.strip().lower(): v.strip() for k, _, v in (ln.partition(":") for ln in lines)}
    code = (first.split() + ["", ""])[1]
    if code == "304" and held:
        os.utime(f)
        return held["body"]
    if code != "200":
        if code in ("403", "429") and "rate limit" in r.stdout.lower() + r.stderr.lower():
            wait = float(h["retry-after"]) + time.time() if h.get("retry-after", "").isdigit() else \
                float(h.get("x-ratelimit-reset") or 0) if h.get("x-ratelimit-remaining") == "0" else time.time() + 60
            GITHUB.mkdir(parents=True, exist_ok=True)
            until.write_text(str(min(wait, time.time() + 3600)))
        raise SystemExit(f"could not read GitHub: {path.split('?')[0]}: {r.stderr.strip()[:200] or first}")
    got = json.loads(body or "null")
    if h.get("etag"):
        GITHUB.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{os.getpid()}")
        tmp.write_text(json.dumps({"path": path, "tag": h["etag"], "body": got}))
        tmp.replace(f)
        for old in GITHUB.glob("*.json"):   # a read whose dates have moved on is never asked for again
            try:
                if time.time() - old.stat().st_mtime > 3 * 86400:
                    old.unlink()
            except OSError:
                pass
    return got


def landed(sha):
    """True when the commit is on origin/main (fetched first)."""
    subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", "origin", "main"], capture_output=True)
    return subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", sha, "origin/main"],
                          capture_output=True).returncode == 0


# ---- the ledger ------------------------------------------------------------------------------------------------

def load():
    p = ledger_path()
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def save(rows):
    p = ledger_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def items_of(rows, issue=None):
    return [r for r in rows if r.get("kind", "item") == "item" and (issue is None or r["issue"] == issue)]


def find_item(rows, issue, k):
    for r in items_of(rows, issue):
        if r["k"] == k:
            return r
    raise SystemExit(f"no item {k} on #{issue}; see --items {issue}")


def touch(rows, issue, what, url=""):
    rows.append({"kind": what, "issue": issue, "at": now(), "url": url})


def last_touch(rows, issue):
    times = [r["at"] for r in rows if r.get("kind") in ("ack", "status") and r["issue"] == issue]
    times += [r["confirmed_at"] for r in items_of(rows, issue) if r.get("confirmed_at")]
    return max(times) if times else ""


def show(rows, issue=None):
    its = items_of(rows, issue)
    if issue is None:
        its = [r for r in its if r["state"] not in ("merged", "dropped") and (r["state"] != "done" or not r.get("confirm"))]
    if not its:
        print("no items" + (f" on #{issue}" if issue else " open"))
    for r in its:
        tail = f" {r['commit']}" if r.get("commit") else ""
        tail += f" into item {r['into']}" if r["state"] == "merged" else ""
        tail += " confirmed" if r.get("confirm") else (" NOT CONFIRMED" if r["state"] == "done" else "")
        print(f"#{r['issue']} item {r['k']} [{r['state']}]{tail}: {r['item']}")


def add_item(issue, comment_id, text, state="open", commit="", confirm="", one_off=False):
    rows = load()
    date = (api(f"repos/{REPO}/issues/comments/{comment_id}") or {}).get("created_at", "")[:10] \
        if comment_id else ""
    k = max([r["k"] for r in items_of(rows, issue)] or [0]) + 1
    rows.append({"kind": "item", "issue": issue, "k": k, "comment": comment_id, "date": date, "item": text,
                 "state": state, "commit": commit, "confirm": confirm} | ({"one_off": True} if one_off else {}))
    save(rows)
    print(f"#{issue} item {k} [{state}]: {text}")
    if not one_off and not os.environ.get("OWNER_ITEMS"):     # an issue item and its pile item are one act: the ask enters the pile (all three steps; trim
        try:            # with `work_status.py add` by hand where it has nothing to deploy or see)
            sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
            import work_status
            work_status.add_ask(f"i{issue}-{k}", " ".join(text.split())[:140], ["landed", "deployed", "seen"],
                                f"issue #{issue} item {k}", ROOT)
            print(f"pile: ask:i{issue}-{k} added (commit docs/asks.jsonl with the ledger)")
        except SystemExit as e:
            print(f"pile: ask not added ({e})")


def multi_point(body):
    marks = sum(1 for line in body.splitlines() if MARK_RE.match(line))
    paragraphs = [p for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
    return marks >= 2 or len(paragraphs) >= 3


def split_points(body, width=160):
    """The owner's own points: his list lines, else his paragraphs; headings dropped; each cut to a short quote."""
    lines = [ln for ln in body.splitlines() if ln.strip()]
    marked = [ln for ln in lines if MARK_RE.match(ln) and not ln.lstrip().startswith("#")]
    parts = marked if len(marked) >= 2 else [p for p in re.split(r"\n\s*\n", body.strip())
                                              if p.strip() and not p.lstrip().startswith("#")]
    out = []
    for p in parts:
        p = " ".join(MARK_RE.sub("", p, count=1).split())
        out.append(p if len(p) <= width else p[:width].rsplit(" ", 1)[0] + " ...")
    return out or [" ".join(body.split())[:width]]


def unitemised(issue):
    """The owner's comments on N since the last acknowledgement, multi-point and with no items in the ledger."""
    rows = load()
    have = {r.get("comment") for r in items_of(rows, issue)}
    owner_since_ack = []
    for c in api(f"repos/{REPO}/issues/{issue}/comments?per_page=100", paginate=True):
        body = c.get("body") or ""
        if ACK_MARK in body:
            owner_since_ack = []
        elif c["user"]["login"] == OWNER and AGENT_MARK not in body:
            owner_since_ack.append(c)
    return [c["id"] for c in owner_since_ack if multi_point(c.get("body") or "") and c["id"] not in have]


def owner_issues():
    """Open issues the owner opened or has written on: where a new point of work belongs."""
    out = []
    for i in api(f"repos/{REPO}/issues?state=open&per_page=100", paginate=True):
        if "pull_request" in i:
            continue
        mine = i["user"]["login"] == OWNER and AGENT_MARK not in (i.get("body") or "")
        if not mine and i.get("comments"):
            mine = any(c["user"]["login"] == OWNER and AGENT_MARK not in (c.get("body") or "")
                       for c in api(f"repos/{REPO}/issues/{i['number']}/comments?per_page=100"))
        if mine:
            out.append((i["number"], i["title"]))
    return out


# ---- posting ---------------------------------------------------------------------------------------------------

def setup():
    have = {lab["name"] for lab in api(f"repos/{REPO}/labels?per_page=100")}
    for name, (colour, desc) in LABELS.items():
        if name not in have:
            api(f"repos/{REPO}/labels", "POST", {"name": name, "color": colour, "description": desc})
    have = {m["title"] for m in api(f"repos/{REPO}/milestones?state=all&per_page=100")}
    for title in PARTS.values():
        if title not in have:
            api(f"repos/{REPO}/milestones", "POST", {"title": title})
    print("labels and milestones ready")


def dispatch(op, find, **inputs):
    """Run the inbox workflow (posts as github-actions[bot]) and wait for the item carrying our nonce."""
    nonce = uuid.uuid4().hex[:12]
    fields = {"ref": "main", "inputs": {"op": op, "nonce": nonce, **{k: str(v) for k, v in inputs.items() if v}}}
    api(f"repos/{REPO}/actions/workflows/inbox.yml/dispatches", "POST", fields)
    for _ in range(45):  # the run takes 15-40 s
        time.sleep(3)
        url = find(nonce)
        if url:
            return url
    raise SystemExit(f"inbox workflow did not post within 135 s (nonce {nonce}); see the inbox workflow runs")


def prose_warnings(body):
    """Print the prose linter's warnings (B27 'names' as a verb of saying, B28 process words) for a text the owner
    will read; they never block the post."""
    import importlib.util
    path = pathlib.Path(__file__).resolve().parents[1] / ".claude/skills/dialogue-write/lint.py"
    spec = importlib.util.spec_from_file_location("dialogue_lint", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(mod)
    for w in mod.owner_text_warnings(body):
        print(f"prose lint: {w}", file=sys.stderr)


def post(kind, title, body, part):
    prose_warnings(body)
    def find(nonce):
        for i in api(f"repos/{REPO}/issues?state=all&sort=created&direction=desc&per_page=10"):
            if nonce in (i.get("body") or ""):
                return i["html_url"]
    url = dispatch("post", find, title=title, label=f"owner-{kind}", milestone=PARTS[part], body=body)
    print(url)
    return url


def comment(number, body, op="comment"):
    prose_warnings(body)
    def find(nonce):
        for c in api(f"repos/{REPO}/issues/{number}/comments?per_page=100"):
            if nonce in (c.get("body") or ""):
                return c["html_url"]
    url = dispatch(op, find, number=number, body=body)
    print(url)
    return url


def _cure_rows(card):
    """The cure rows of an item: under its own card (item:N.K) or its pile card (ask:iN-K), which lanes cure by."""
    f = ledger_path().parent / "red-lessons.jsonl"   # beside the owner items: docs/
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
    cards = {card}
    if card.startswith("item:") and "." in card:
        n, k = card[5:].split(".", 1)
        cards.add(f"ask:i{n}-{k}")
    return f, rows, [r for r in rows if r.get("kind") == "cure" and r.get("card") in cards]


def guard_gaps(issue, ks):
    """Each item whose cure in the ledger names no guard (none, or no cure row at all), one line each."""
    out = []
    for k in ks:
        _, _, cures = _cure_rows(f"item:{issue}.{k}")
        guarded = [r for r in cures if r.get("guard") and not str(r["guard"]).lower().startswith("none")]
        if not guarded and not any(r.get("guard_ok") for r in cures):
            why = "no cure row" if not cures else f"its cure {cures[-1].get('cure')} says Guard: {cures[-1].get('guard')}"
            out.append(f"item:{issue}.{k}: nothing stops a repeat ({why})")
    return out


def accept_gaps(issue, ks, why):
    """The lead's word on an unguarded cure, written into the ledger beside it."""
    for k in ks:
        f, rows, cures = _cure_rows(f"item:{issue}.{k}")
        if cures:
            cures[-1]["guard_ok"] = why
        else:
            rows.append({"id": f"cure-item:{issue}.{k}-accepted", "kind": "cure", "state": "cure",
                         "key": f"cure: item:{issue}.{k} accepted", "card": f"item:{issue}.{k}", "guard": "none",
                         "guard_ok": why, "accepted": why, "at": now()})
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def confirm(issue, ks, sha, body, url=""):
    """Confirm one item, or several that finished together in one comment (K,K,...). With `url`, the confirming
    comment is already on the issue (one comment written for several items) and nothing is posted."""
    rows = load()
    rs = [find_item(rows, issue, k) for k in ks]
    if sha and not landed(sha):
        raise SystemExit(f"{sha} is not on origin/main: an item is confirmed once its work has landed")
    if not url:
        head = "; ".join(r["item"] for r in rs)
        url = comment(issue, f"**Done: {head}**" + (f" ({sha})" if sha else "") + f"\n\n{body}")
    for r in rs:
        r.update(state="done", commit=sha or r.get("commit", ""), confirm=url, confirmed_at=now())
    save(rows)


def owner_items(since):
    """The owner's own comments and opened issues (not agent posts), oldest first."""
    found, seen = [], {}
    for c in api(f"repos/{REPO}/issues/comments?since={since}&per_page=100", paginate=True):
        if c["user"]["login"] != OWNER or AGENT_MARK in (c["body"] or "") or c["created_at"] <= since:
            continue
        number = int(c["issue_url"].rsplit("/", 1)[1])
        issue = seen.get(number) or seen.setdefault(number, api(f"repos/{REPO}/issues/{number}"))
        if any(lab["name"] in LABELS for lab in issue["labels"]) or issue["user"]["login"] in (OWNER, "github-actions[bot]"):
            found.append((c["created_at"], number, issue["title"], c["body"], c["html_url"], "comment"))
    for i in api(f"repos/{REPO}/issues?state=all&since={since}&per_page=100", paginate=True):
        if ("pull_request" not in i and i["user"]["login"] == OWNER and i["created_at"] > since
                and AGENT_MARK not in (i.get("body") or "")):
            found.append((i["created_at"], i["number"], i["title"], i.get("body") or "", i["html_url"], "new issue"))
    return sorted(found)


def unread(peek):
    since = READ_MARK.read_text().strip() if READ_MARK.exists() else "2026-10-01T00:00:00Z"
    found = owner_items(since)
    for at, number, title, body, url, kind in found:
        print(f"--- {kind} #{number} {title} ({at}) {url}\n{body}\n")
    if not found:
        print(f"nothing from the owner since {since}")
    elif not peek:
        READ_MARK.parent.mkdir(parents=True, exist_ok=True)
        READ_MARK.write_text(found[-1][0] + "\n")
    p = pending()
    if p:
        print("NOT YET ACKNOWLEDGED (split into --item-add rows, then --ack):", ", ".join(f"#{n} {t}" for n, t in p))


def pending():
    """Open issues the owner opened that carry no agent acknowledgement."""
    out = []
    for i in api(f"repos/{REPO}/issues?state=open&creator={OWNER}&per_page=100", paginate=True):
        if "pull_request" in i or AGENT_MARK in (i.get("body") or ""):
            continue
        comments = api(f"repos/{REPO}/issues/{i['number']}/comments?per_page=100")
        if not any(ACK_MARK in (c.get("body") or "") for c in comments):
            out.append((i["number"], i["title"]))
    return out


def hook():
    """Claude Code PostToolUse hook: remind the working agent of the owner's words and its owed replies."""
    stamp = READ_MARK.parent / "inbox-hook-checked"
    if not READ_MARK.exists():   # no lead has read the inbox on this machine: a cloud session, which never posts to him
        return
    try:
        if stamp.exists() and time.time() - stamp.stat().st_mtime < 60:
            return
        stamp.parent.mkdir(parents=True, exist_ok=True)
        stamp.touch()
        since = READ_MARK.read_text().strip()
        items, waiting = owner_items(since), pending()
    except (SystemExit, Exception):
        return
    if not (items or waiting):
        return
    lines = [f"{kind} on #{n} {title}: {url}" for _, n, title, _, url, kind in items]
    lines += [f"#{n} {title} has no acknowledgement yet" for n, title in waiting]
    note = ("The owner's issues need you. Read new words with `python3 tooling/owner_inbox.py --unread`; split each "
            "owner comment into items (`--item-add`) and acknowledge it on the same issue (`--ack N`); confirmation "
            "comes once, at the close, one comment per issue (`--confirm N --item K,K`); no status comments. Only the lead posts.\n- "
            + "\n- ".join(lines))
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": note}}))


def watch(every=120, again=1200):
    """For the lead's Monitor: one line for each comment or new issue of the owner's from the last two days with no later
    reply of ours on that issue, said again every 20 minutes until there is one."""
    told, failed = {}, ""
    while True:
        try:
            since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=2)).strftime("%Y-%m-%dT00:00:00Z")
            ours = {}
            for c in api(f"repos/{REPO}/issues/comments?since={since}&per_page=100", paginate=True):
                if AGENT_MARK in (c["body"] or "") and c["user"]["login"] in (OWNER, "github-actions[bot]"):
                    n = int(c["issue_url"].rsplit("/", 1)[1])
                    ours[n] = max(ours.get(n, ""), c["created_at"])
            for at, n, title, body, url, kind in owner_items(since):
                if at > ours.get(n, "") and time.time() - told.get(url, 0) > again:
                    told[url] = time.time()
                    text = (body or title)[:160].replace("\n", " ")
                    print(f"OWNER REPLY UNANSWERED #{n} at {at}: {text}", flush=True)
            failed = ""
        except (SystemExit, Exception) as e:  # noqa: BLE001  said once, not at every round
            if str(e) != failed:
                failed = str(e)
                print(f"owner watch: {failed}", flush=True)
        if every is None:
            return
        time.sleep(every)


def stop_check():
    """The items not yet settled, for the closing message; never refuses: confirmation comes at the close."""
    rows = load()
    for r in items_of(rows):
        if r["state"] not in SETTLED:
            print(f"still {r['state']}: #{r['issue']} item {r['k']}: {r['item']}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--setup", action="store_true")
    g.add_argument("--post", choices=["check", "call"])
    g.add_argument("--comment", type=int)
    g.add_argument("--ack", type=int)
    g.add_argument("--done", type=int)
    g.add_argument("--close", type=int)
    g.add_argument("--unread", action="store_true")
    g.add_argument("--watch", action="store_true")
    g.add_argument("--pending", action="store_true")
    g.add_argument("--new-since")
    g.add_argument("--hook", action="store_true")
    g.add_argument("--items", type=int, nargs="?", const=0)
    g.add_argument("--item-add", type=int)
    g.add_argument("--item-state", type=int)
    g.add_argument("--confirm", type=int)
    g.add_argument("--stop-check", action="store_true")
    p.add_argument("--title")
    p.add_argument("--body-file")
    p.add_argument("--part", default="0", choices=PARTS)
    p.add_argument("--commit")
    p.add_argument("--guard-ok", default="", help="--confirm of an item whose cure names no guard: why that is accepted "
                   "(written into the ledger of cures, docs/red-lessons.jsonl)")
    p.add_argument("--on", type=int, help="with --post: comment on this open issue instead of opening one")
    p.add_argument("--new-topic", help="with --post: why no open issue covers this topic")
    p.add_argument("--item", help="with --item-add: the item in the owner's words; else its number K")
    p.add_argument("--comment-id", "--from", dest="comment_id", type=int, help="the owner's comment id")
    p.add_argument("--state", choices=STATES, default=None)
    p.add_argument("--note", default="")
    p.add_argument("--into", help="with --item-state --state merged: the item of the same issue it is the same work as")
    p.add_argument("--confirm-url", default="")
    p.add_argument("--one-off", action="store_true", help="with --item-add or --item-state: a fault with one fix, not a "
                   "standing ruling of a place (tools/places/rulings.py --audit asks no rulings row for it)")
    p.add_argument("--peek", action="store_true", help="with --unread: do not mark as read")
    p.add_argument("--quiet", action="store_true")
    a = p.parse_args()
    body = pathlib.Path(a.body_file).read_text().rstrip() if a.body_file else ""
    if a.hook:
        hook()
    elif a.watch:
        watch()
    elif a.setup:
        setup()
    elif a.items is not None:
        show(load(), a.items or None)
    elif a.item_add:
        if a.comment_id is None:
            p.error("--item-add N needs --comment-id ID (the owner's comment); --item TEXT adds one item, without it "
                    "the comment is split by its own bullets or paragraphs (edit with --item-state or the ledger)")
        if not a.item:
            src = api(f"repos/{REPO}/issues/comments/{a.comment_id}") if a.comment_id else api(f"repos/{REPO}/issues/{a.item_add}")
            for part in split_points(src.get("body") or ""):
                add_item(a.item_add, a.comment_id, part, a.state or "open", one_off=a.one_off)
            return
        add_item(a.item_add, a.comment_id, a.item, a.state or "open", a.commit or "", a.confirm_url, a.one_off)
    elif a.item_state:
        if a.state not in ("open", "doing", "merged", "dropped") or not a.item:
            p.error("--item-state N needs --item K and --state open|doing|merged|dropped (done is reached by --confirm)")
        if a.commit and a.state != "doing":
            p.error("--commit goes with --state doing: the fix that landed, its look in the game owed")
        if a.state == "merged" and not (a.into and a.note):
            p.error("--state merged needs --into K (the item it is the same work as) and --note (why)")
        if a.state == "dropped" and not a.note:
            p.error("--state dropped needs --note with the owner's words that withdrew or overtook it")
        if a.commit and not landed(a.commit):
            raise SystemExit(f"{a.commit} is not on origin/main: an item counts as fixed once its fix has landed")
        rows = load()
        r = find_item(rows, a.item_state, int(a.item))
        if a.state == "merged":
            if int(a.into) == r["k"]:
                p.error("--into names another item")
            find_item(rows, a.item_state, int(a.into))
        r.update(state=a.state, note=a.note or r.get("note", ""), **({"one_off": True} if a.one_off else {}),
                 **({"commit": a.commit} if a.commit else {}), **({"into": int(a.into)} if a.state == "merged" else {}))
        if a.state != "merged":
            r.pop("into", None)
        save(rows)
        show(rows, a.item_state)
    elif a.confirm:
        if not (a.item and ((a.commit and body) or a.confirm_url)):
            p.error("--confirm N needs --item K[,K...] and either --commit SHA (landed on main) with --body-file F "
                    "(what was done, where he can see it, what is still open), or --confirm-url U of the comment "
                    "already on the issue that confirms them")
        gaps = guard_gaps(a.confirm, [int(k) for k in a.item.split(",")])
        if gaps and not a.guard_ok.strip():
            print("\n".join(gaps))
            p.error("an item is told fixed only on its cure's row: name what stops a repeat (the cure's `Guard:`), or "
                    "accept the gap with --guard-ok \"<why>\"")
        if gaps:
            accept_gaps(a.confirm, [int(k) for k in a.item.split(",")], a.guard_ok.strip())
        confirm(a.confirm, [int(k) for k in a.item.split(",")], a.commit or "", body, a.confirm_url)
    elif a.stop_check:
        sys.exit(stop_check())
    elif a.post:
        if not (a.title and body):
            p.error("--post needs --title and --body-file")
        if a.on:
            comment(a.on, f"**{a.title}**\n\n{body}")
        elif a.new_topic:
            post(a.post, a.title, body, a.part)
        else:
            listed = "\n".join(f"  #{n} {t}" for n, t in owner_issues()) or "  (none)"
            raise SystemExit("--post refused: say where it belongs. Post on the open issue it comes from with "
                             "--on N, or, only when no open issue covers the topic, --new-topic \"why\".\n"
                             f"Open issues the owner has written on:\n{listed}")
    elif a.comment:
        comment(a.comment, body)
    elif a.ack:
        if not body:
            p.error("--ack needs --body-file: how each item will be actioned")
        bare = unitemised(a.ack)
        if bare:
            raise SystemExit(f"--ack refused: the owner's comment(s) {', '.join(map(str, bare))} on #{a.ack} make "
                             "several points and have no items in the ledger. Record each point first: "
                             f"--item-add {a.ack} --comment-id ID --item \"his words\"")
        comment(a.ack, f"**Acknowledged.** {body}\n\n{ACK_MARK}")
        rows = load()
        touch(rows, a.ack, "ack")
        save(rows)
    elif a.done or a.close:
        if not a.commit:
            p.error("--done and --close need --commit")
        n = a.done or a.close
        left = [r for r in items_of(load(), n)
                if r["state"] not in ("merged", "dropped") and (r["state"] != "done" or not r.get("confirm"))]
        if left:
            raise SystemExit(f"#{n} still has {len(left)} item(s) not done and confirmed; see --items {n}")
        text = f"**Done** in {a.commit}. {body}" if a.done else f"Answer recorded in {a.commit}. Closing."
        comment(n, text, op="close")
    elif a.unread:
        unread(a.peek)
    elif a.pending:
        for n, t in pending():
            print(f"#{n} {t}")
    elif a.new_since:
        found = owner_items(a.new_since)
        if not a.quiet:
            for at, number, title, _, url, kind in found:
                print(f"{kind} #{number} {title} {at} {url}")
        sys.exit(0 if found else 1)


if __name__ == "__main__":
    main()
