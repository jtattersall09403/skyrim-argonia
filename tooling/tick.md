# The 20-minute tick

The lead arms this in the same turn as its first subagent launch: `CronList` first (crons survive a resume; create
it only when none is listed, delete extras), then `CronCreate` with cron `7,27,47 * * * *` and the prompt below,
word for word.

```
Tick. The tick is a conversation with the lanes, not a look at their output. Ask EVERY running lane agent, by
SendMessage, how it is working: the loop it is in and what one round costs, what it waits on, what it has done
several times the same way, how it is finding what it works on, the part it expects to be slowest and its plan for
it, and what a tool does badly. A few lines back from each; the lane keeps working. Then reason about each answer:
is there a faster or surer approach, a cheaper check that would catch the fault earlier, one decision that could be
made once instead of each time, an order of work that avoids a rebuild, a tool that should exist? Guide the lane
with what you find, or make the tool. Working by hand and by eye is often exactly right (place drafting above
all): never treat hand work as waste in itself; look for the slow way of doing the right thing. A recent commit is
not evidence that a lane is working well. `python3 tooling/tick_jobs.py` gives the machine's side (results, run
times, slot waits, kernel memory kills): read it too, as a symptom list to ask the lanes about, never as the
check itself. Do not ask a lane the same questions again within the hour unless something changed; follow up on
what you advised. Where a lane is already working the best way, leave it alone: never invent an improvement.
Every 30 minutes, for any write/review loop: is its blocking count shrinking round over round; if not, change the
loop's pattern by replacement, never by adding process. Land finished lanes and send shortfalls straight back to
their agent. Do not read agent transcript files. Unattended: reply with a few-letter code plus one line naming
what was improved, or "fine" only after the lanes were asked. If no lane is running and nothing is left to do,
delete this cron.
```
