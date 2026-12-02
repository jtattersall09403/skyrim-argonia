// The wake poll on the play switch, without AWS or GitHub:   node infra/cloudflare/test/wake.mjs
// The owner's comment, an agent-marked comment, someone else's comment, an issue he opens, words from before the
// machine stopped, a failed read, a refused start (tried again next run), a running machine, and the cron routing.
import assert from "node:assert/strict"
import worker, { wakePoll, stoppedAt, WAKE_CRON } from "../play-switch.js"

const OWNER = "jtattersall09403", STOP = "2026-12-02 16:30:00", NOW = Date.parse("2026-12-02T16:50:00Z")  // a tenth minute: issues are read too
const inst = (state, stop) => `<reservationSet><item><instancesSet><item><instanceId>i-0b0d</instanceId><instanceState><code>80</code><name>${state}</name></instanceState>` +
  `<reason>${stop ? `User initiated (${stop} GMT)` : ""}</reason><launchTime>2026-12-02T08:00:00.000Z</launchTime></item></instancesSet></item></reservationSet>`
const issue = (o) => ({ number: 117, user: { login: OWNER }, labels: [], created_at: "2026-11-30T10:00:00Z", comments: 3, body: "", ...o })
const comment = (login, at, body = "please look") => ({ user: { login }, created_at: at, body })
let calls
const stub = ({ state = "stopped", stop = STOP, issues = [], comments = [], ghStatus = 200, startStatus = 200 } = {}) => async (input) => {
  const u = typeof input === "string" ? input : input.url
  calls.push(u)
  if (u.includes("amazonaws.com")) {
    if (u.includes("Action=DescribeInstances")) return new Response(inst(state, stop))
    if (u.includes("Action=StartInstances") && startStatus !== 200)
      return new Response(startStatus === 403 ? "<Code>UnauthorizedOperation</Code>" : "<Code>InsufficientInstanceCapacity</Code>", { status: startStatus })
    return new Response("<ok/>")
  }
  if (u.startsWith("https://api.github.com/")) {
    if (ghStatus !== 200) return new Response("{}", { status: ghStatus, headers: { "x-ratelimit-limit": "60", "x-ratelimit-remaining": "0", "x-ratelimit-reset": "1" } })
    if (u.includes("/issues/comments")) return Response.json(comments.map((c) => ({ issue_url: "https://api.github.com/repos/x/y/issues/117", ...c })))
    if (u.includes("/issues/117")) return Response.json(issues[0] || issue())
    return Response.json(issues.filter((i) => i.user.login === OWNER))
  }
  throw new Error("unexpected fetch " + u)
}
const env = { AWS_KEY_ID: "k", AWS_SECRET: "s" }
const started = () => calls.some((u) => u.includes("Action=StartInstances"))
const prime = (o = {}) => { calls = []; globalThis.fetch = stub(o) }
const run = async (o = {}, now = NOW) => { prime(o); return wakePoll(env, now) }
const log = console.log
const logs = async (o) => { prime(o); const out = []; console.log = (...a) => out.push(a.join(" ")); await worker.scheduled({ cron: WAKE_CRON }, env); console.log = log; return out.join("\n") }
let n = 0, r

// the stop time: from the state reason, else the last launch
assert.equal(stoppedAt(inst("stopped", STOP)), Date.parse("2026-12-02T16:30:00Z")); assert.equal(stoppedAt(inst("stopped", null)), Date.parse("2026-12-02T08:00:00Z")); n += 2
// 1. his comment on his issue after the stop: started
r = await run({ issues: [issue()], comments: [comment(OWNER, "2026-12-02T16:41:14Z")] })
assert.equal(r, "started for the owner's words of 2026-12-02T16:41:14.000Z"); assert.ok(started()); n += 2
// on someone else's issue labelled owner-check: also a start
await run({ issues: [issue({ user: { login: "other" }, labels: [{ name: "owner-check" }] })], comments: [comment(OWNER, "2026-12-02T16:41:14Z")] })
assert.ok(started()); n += 1
// 2. an agent-marked comment under his login: nothing
r = await run({ issues: [issue()], comments: [comment(OWNER, "2026-12-02T16:41:14Z", "done\n<!-- argonia-agent -->")] })
assert.equal(r, "stopped, nothing new"); assert.ok(!started()); n += 2
// 3. someone else's comment, and his comment on an issue that is neither his nor labelled: nothing
await run({ issues: [issue()], comments: [comment("someone", "2026-12-02T16:41:14Z")] }); assert.ok(!started()); n += 1
await run({ issues: [issue({ user: { login: "other" } })], comments: [comment(OWNER, "2026-12-02T16:41:14Z")] }); assert.ok(!started()); n += 1
// his words from before the stop (the agent was up to read them): nothing
await run({ issues: [issue()], comments: [comment(OWNER, "2026-12-02T16:20:00Z")] }); assert.ok(!started()); n += 1
// 4. an issue he opens: started; outside a tenth minute the issue list is not read (36 reads an hour at most)
r = await run({ issues: [issue({ created_at: "2026-12-02T16:45:00Z", comments: 0 })] })
assert.match(r, /started for the owner's words of 2026-12-02T16:45:00/); n += 1
r = await run({ issues: [issue({ created_at: "2026-12-02T16:45:00Z", comments: 0 })] }, NOW + 2 * 60e3)
assert.equal(r, "stopped, nothing new"); assert.ok(!calls.some((u) => u.includes("creator="))); n += 2
// 5. a failed read (rate limited): nothing started; the handler logs it with the rate-limit headers and never throws
assert.match(await logs({ ghStatus: 403 }), /wake poll error: GitHub read failed 403 \/issues\/comments x-ratelimit-limit=60 x-ratelimit-remaining=0/)
assert.ok(!started()); n += 2
// 6. a refused start: a plain line, and the stop time is unchanged so the next run starts it
const his = { issues: [issue()], comments: [comment(OWNER, "2026-12-02T16:41:14Z")] }
assert.match(await logs({ ...his, startStatus: 403 }), /AWS refused the start: the IAM user argonia-play-switch lacks the studio-start policy/); n += 1
assert.match(await logs({ ...his, startStatus: 500 }), /wake poll error: EC2 StartInstances 500/); n += 1
assert.match(await run(his), /started/); n += 1
// 7. running or starting: GitHub is not read
for (const state of ["running", "pending", "stopping"]) { r = await run({ state, ...his }); assert.equal(r, `build machine ${state}`); assert.ok(!calls.some((u) => u.includes("github"))); n += 2 }
// 8. the other crons never poll; the wake cron never touches the play machine
prime(his); await worker.scheduled({ cron: "*/10 * * * *" }, env)
assert.ok(!calls.some((u) => u.includes("github") || u.includes("eu-west-2"))); n += 1
await logs(his); assert.ok(!calls.some((u) => u.includes("eu-west-3"))); n += 1
// a dry run reads and says, never starts
r = await (async () => { prime(his); return wakePoll({ ...env, WAKE_DRY_RUN: "1" }, NOW) })()
assert.match(r, /^would start/); assert.ok(!started()); n += 2
console.log(`wake poll: ${n} checks pass`)
