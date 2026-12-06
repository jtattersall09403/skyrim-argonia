# The two-hourly projection tick

The lead arms this at session start: `CronList` first (crons survive a resume; create it only when none is listed,
delete extras), then `CronCreate` with cron `17 */2 * * *` and the prompt below, word for word.

```
Projection tick (owner, 2026-12-04: "set up a tick every couple of hours to redo the time calculations and projections"). If tooling/projection.py is on main: run it (it recomputes from the logs, appends a row to docs/projection-history.jsonl and writes the dashboard's files), republish the dashboard artifact to its same URL, commit the history row by tooling/lane_commit.sh. Never guess a number.

Then the done-line duty (owner, 2026-12-05: "on each of the 2 hourly time measurement and estimation ticks, after the calculations have been done, look at the data behind the 'done' line. If it is not going up as it should be (e.g. it's been flat or very slowly rising), figure out why, identify the bottleneck and fix it. ... Do not guess. You have complete authority to totally overhaul or rewrite any test suites, gates, deploy process, landing processes or any other process equivalents to those things."). Read the done counts and hours per category in docs/projection-history.jsonl against the rows two and four hours back, and check that finished work is being counted. Where done is flat or slow, find the cause by measurement (job logs, landing and gate times, refusals, what finished work waited on), name the one bottleneck with its numbers, and replace the process at its root in this tick. Before replacing a process, read docs/design/process-history.md, never return to what it lists as found slow, and add the change as its row in the same commit. Reply in a few tokens unless something was changed, then one line: the bottleneck, its number, what replaced it.
```
