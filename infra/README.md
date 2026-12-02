# Infrastructure

What runs where, and how to rebuild it. Decision [0008](../docs/decisions/0008-infrastructure-aws-under-150-a-month.md) holds the budget (AWS under $150 a month since the owner raised it on 2026-11-10). Update this file in place when anything changes.

## Machines

| Name | Role | Where and type | Notes |
|---|---|---|---|
| `argonia-build` | Claude Code agents, mod staging | eu-west-2 (London), m7i-flex.xlarge **on demand**, Ubuntu 24.04, 120 GiB gp3 | run about 8–10 h a day: idle-stop after 20 min, `tooling/agent_stop.sh` when done, started by the owner's GitHub words (below); VS Code tunnel `argonia-build`; SSM as break-glass; no inbound rules |
| `argonia-play` | Skyrim SE on Windows Server 2022, streamed to the owner | eu-west-3b (Paris), g4dn.xlarge **on demand** (~$0.80/h), i-003a8d8e08142cc5b, 150 GiB gp3 ([0039](../docs/decisions/0039-the-play-machine-is-a-g4dn-on-demand.md)) | No image or snapshot kept (the g6 and its image retired 2026-11-07). Recreate with `gpu-box/create.sh`, then `gpu-box/setup.ps1` and `gpu-box/stack.py` |

Build-VM agents assume frequent interruption: every job is resumable (`tooling/job_guard.sh`), work is committed small, and `build-vm/resume.sh` plus `prompts/resume.md` restart the session after a stop.

## The mod stack

`mods/dependencies.json` lists every mod. `gpu-box/stack.py fetch` finds each archive in this order: local `~/.argonia/mods`, then `s3://argonia-private-050977237313/mods/`, then the Nexus API (key in `~/.argonia/secrets.env`). Then `stack.py` stages, pushes to the play machine, and `gpu-box/stack.ps1 on` switches the stack on. Game and mod files are never committed (decision 0003).

## The owner's play path

1. `play.<domain>` sits behind Cloudflare Access (owner's email only; `gpu-box/cloudflare_gate.py`).
2. The Worker `cloudflare/play-switch.js` starts the machine if it is stopped.
3. Moonlight-Web and Sunshine (`gpu-box/moonlight-web.ps1`, `sunshine-apps.json`) stream it, with our touch pad `argonia.js` (`stream-client/`: `src/`, `build.sh`, `deploy.sh`, `install.ps1`).
4. The owner picks a card, "Argonia: New World" or "Vanilla Skyrim" (`gpu-box/make-cards.ps1`), which runs `stack.ps1 play-newworld` or `play-vanilla`. `deploy.sh` replaces the machine's Sunshine app list with `gpu-box/sunshine-apps.json` and the cards with `make-cards.ps1`'s, so a card dropped from either goes at the next deploy.
5. `gpu-box/saves-sync.ps1` copies saves to the saves bucket every 5 minutes.
6. `gpu-box/idle-stop.ps1` stops the machine after 15 minutes idle.

## The owner's studio path

1. `studio.<domain>` sits behind Cloudflare Access (owner's email only; `build-vm/studio_gate.py`), a tunnel to the studio on the build VM.
2. The same Worker, `cloudflare/play-switch.js`, is routed on the studio's page: if the build VM is stopped it checks the owner's sign-in, tags the instance `argonia-studio-start` and starts it; the page turns into the studio when it answers.
3. At boot `build-vm/resume.sh` reads that tag and resumes no agent for a studio start.
4. The VM stops itself as always: the studio's Awake job, then the owner's CPU alarm, about 30 minutes after the last tab closes.

## Waking the build VM from the owner's GitHub words

The owner never starts the build VM by hand. If it is stopped, any of the following starts it: his comment on one of his issues (an issue he opened, or one labelled owner-check or owner-call, open or closed), or a new issue he opens. Agent posts carry the marker `<!-- argonia-agent -->` and never count. Two paths start it, each on its own, and both apply the same rule:

1. `.github/workflows/wake.yml` runs on GitHub's issue_comment and issues events. It assumes the role `argonia-github-wake` through GitHub's OIDC, so no keys are stored. It usually starts the VM within a minute. It waits on GitHub delivering the event, though, and GitHub can run it late: during GitHub's "Incident with Webhooks and Actions" on 2026-12-02 the owner's comment ran its wake seven minutes late. "Run workflow" on the wake workflow (GitHub mobile too) starts the VM as well.
2. The wake poll in the Worker `cloudflare/play-switch.js` (cron `*/2 * * * *`) does not depend on any event arriving. While the VM is stopped, it reads the public repo every two minutes: the repo's newest comments, and every tenth minute the issues he opened. It uses no token unless a `GH_TOKEN` binding is set, and keeps under the 60 unauthenticated reads an hour. When he has written since the VM's own stop time (the state reason "User initiated (time)"), it starts the VM, using the same IAM user `argonia-play-switch` and the same `studio-start` policy as the studio start. Last-seen is the stop time itself, so no store is needed. A failed read or a refused start starts nothing, and the next run tries again. While the VM runs, the poll reads nothing. Its log lines begin "wake poll" and can be seen in the Cloudflare dashboard (Workers, argonia-play-switch, Logs). The other crons and the pages do not change. Tests: `node infra/cloudflare/test/wake.mjs`.

At boot, `build-vm/resume.sh` reads the inbox and starts a wake session; while Claude is alive, `owner-wake.sh` types the wake into it (docs/machine-moves.md).

Deploying the Worker: `python3 infra/gpu-box/cloudflare_gate.py worker`. It records the live version's id in `~/.argonia/state/play-switch-previous-version` before it uploads. To roll a bad deploy back at once, use the Cloudflare dashboard (Workers, argonia-play-switch, Deployments, that version, Deploy), or run `curl -X POST -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" -H "Content-Type: application/json" "https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/workers/scripts/argonia-play-switch/deployments" -d '{"strategy":"percentage","versions":[{"version_id":"<id>","percentage":100}]}'`.

## Setup scripts

- Build VM: `build-vm/install.sh` installs `idle-stop.sh` (timer, 20 minutes idle), `resume.sh` (at boot), `watchdog.sh` and `owner-wake.sh`; `setup.sh` and `smoke.sh` check it.
- Play machine: `gpu-box/create.sh` (launch), `setup.ps1` (stages), `run.sh` (SSH from the build VM), `display.ps1`, `gpu-bind.ps1`, `vdd-boot.ps1`, `sunshine-prep.ps1`, `pair_moonlight_web.py`.
- Recreating the play machine, in order: `gpu-box/create.sh` (on demand by default; `AMI=<our image>` to launch from an image), `run.sh setup all` (skip from an image), `run.sh setup redist` once Skyrim is on disk (DirectX June 2010, the VC++ runtimes and Media Foundation: without them the game stops at a missing XINPUT1_3.dll, 2026-11-06), `stream-client/deploy.sh` (our page and the heartbeat collector: without it the Worker finds no heartbeat and stops the machine 30 minutes after every start, as it did three times on 2026-11-05/06), `cloudflare_gate.py tunnel argonia-play`, `pair_moonlight_web.py` and `default_user.py`, the Administrator's auto sign-in (`setup.ps1 -Stage autologon -Password <GAME_WINDOWS_PASSWORD>`: without a signed-in session Sunshine can start no card), then `stack.py install`.

## Accounts and secrets

- AWS Budget `argonia-monthly`: $100, alerts at 50/80/100%. IAM role `argonia-build-ssm` on the build VM; the `argonia-agent` policy is in [OWNER-SETUP](OWNER-SETUP.md).
- Secrets live only in `~/.argonia/secrets.env` on the build VM (mode 600, never in the repo): Nexus API key, Cloudflare tokens, Fal key.
- Steam: the owner's account, logged in once on the play machine with Steam Guard, offline mode; updates off for the pinned Skyrim (decision 0002, build 24914197, runtime 1.7.104.0).
- Never reset the play machine's Windows password: Windows drops Steam's saved sign-in.
- The domain and Cloudflare account are the owner's (about $10 a year, outside the AWS budget).
