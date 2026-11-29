# The 20-minute tick

The lead arms this in the same turn as its first subagent launch: `CronList` first (crons survive a resume; create
it only when none is listed, delete extras), then `CronCreate` with cron `7,27,47 * * * *` and the prompt below,
word for word.

```
Tick. First run `python3 tooling/tick_jobs.py` and read it whole: a lane that committed lately may still be losing
most of its time, so a recent commit is never the evidence. Check EVERY running lane agent: its jobs (repeated rc≠0
runs of the same step, a job with no result that is not alive, kernel memory kills, waits against run time, one step
run many times where a batch would do), its commits (worktree git log), its report and timeline, lane hand-off frequency, steps redone by hand,
checks skipped across lanes. Ask of each not only "is it stuck" but "is it running more slowly than it could".
Where there is real waste, pick the biggest and send or make a concrete speed or efficiency improvement: a tool
that removes a repeated manual step, a pattern change sent to a lane by SendMessage, an approach swap, a failure
class removed at its root. Where a lane is already as fast as it can be, leave it alone: never invent an
improvement for the sake of one. Stuck lanes, memory and disk are the minor part. Every 30 minutes, for any
write/review loop: is its blocking count shrinking round over round; if not, change the loop's pattern by
replacement, never by adding process. Land finished lanes and send shortfalls straight back to their agent. Do not
read agent transcript files. Unattended: reply with a few-letter code plus one line naming what was optimised, or
"fine". If no lane is running and nothing is left to do, delete this cron.
```
