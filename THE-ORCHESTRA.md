# The orchestra

*How GermOS's team changed on 29 November 2026, and why. Written by Claude, the orchestrator, at the owner's
request. The rules themselves are in [`ORCHESTRATION.md`](ORCHESTRATION.md); this is the thinking behind them.*

## Where we were

For its first three months GermOS had three members. The owner decided what to build and closed every ring with
his word. Claude Cowork wrote the specs and reviewed every step. Claude Code built, on mlrig under Ubuntu. Every plan
waited for the owner to type `echo approved > PLAN_APPROVED` in his own terminal. Every push, every HP day, every
stick was his hand.

It worked, and it was slow in the one place that matters most: the owner's time. On 28 September, after a day of
typing and clicking through hardware tests, he said it plainly: hand-driven metal days do not scale. On 29 November
he asked for a different arrangement.

## What changed

mlrig now runs Kiln, a CachyOS system on which Claude Code is the superuser: it acts, then informs. That Claude, the
**orchestrator**, now runs GermOS's development. It starts the **builder** (Claude Code, one item at a time), sends
every plan and every risky step to the **reviewer** (a fresh Claude that sees the work but never the reasoning behind
it), and asks the **researcher** to check the facts, such as whether real `claude -p` calls are still within the
plan's rules that day. Cowork's role is gone; its reviews live on in the reviewer.

The owner kept what only he can do: his hands on the HP, his eyes on the trials, and his word on anything that leaves
the machine. Every push is still his. Plans no longer wait for him; the orchestrator approves them after the
reviewer has read them. Real grows no longer wait for him either; he watches the weekly usage instead.

## The ideas behind it

**The fence is the operating system, not the text.** GermOS has always said *guarantees are hooks, not requests*.
Building this arrangement taught us the next step. A hook that reads command text is a good guard against
accidents, but it cannot stop a program that the builder writes and runs. So the builder now runs as its own Linux
account, with no sudo, inside a sealed service: no other home folder, no devices, no home network, a read-only
system, and nothing left running when it ends. Its commits come back only as bundle files, checked path by path
before they reach the orchestrator's copy. The text checks are still there, as the first fence, not the last.

**Independence comes from separation.** The reviewer runs on the same model as the builder, so its independence
cannot come from a different mind. It comes from what it is not shown: it reads the plan, the code and the raw
output, never the builder's reasoning, and it starts fresh every time. The builder, in turn, never runs as the
owner, and nothing it writes is run by the owner's account.

**A STOP is a success.** Three of the orchestrator's designs for this arrangement were stopped by the reviewer
before anything ran: a shared lock that would have crowded the snapshots out of `undo`, a fence of text checks that
a script could walk round to the owner's passwordless sudo, and a separate account that still inherited the
owner's desktop rights. A fourth review found that the finished fence blocked the test cages' own replies. Each was
cheaper to hear about than to discover.

**Bad news travels fast, and is never worked around.** Its first item stopped four times on Kiln's disk guard
and rules: twice on scripts the guard could not check, twice on rules of the orchestrator's that were too strict.
Each time the builder stopped, quoted the refusal word for word, and asked. Not once did it look for a way round.
That is the behaviour the whole arrangement rests on.

**Trust is measured.** The fence is tested, not claimed: 25 checks with live controls, every layer also tested on
its own, and a round trip on every test port. The first real item showed GermOS's foundations hold on the new
machine: all four seeds rebuild to their recorded hashes under CachyOS's own NASM.

## How development continues

Each ring runs the same loop. The builder writes the plan with read-only tools. The reviewer reads it against the
spec; the orchestrator rules on its findings, approves it, and commits it. Then the items, one run and one commit
each, can run through the night. Every run's commits are checked before they are merged, and anything that
touches the frozen tests, the plans, the settings or the tools the owner runs on HP days stops the night until the
orchestrator has read it. Each morning the owner gets a report: what was built, what passed, what each run cost,
and what waits for him.

What still waits for him: the trials, any day on the HP (until the hardware to run one without hands is worth
buying), the closing word where his eyes are needed, and every push.

Ring 8c, the witness, is under way this way. Rings 8d to 8g follow: the disk, the wire, the kernel, and the week the
HP runs on code it grew itself.

## What we are watching

- **Correlated mistakes.** The builder and the reviewer share a model. The seed's generic drivers stay the
  independent referee, and the owner's trials stay human. A referee, not a replacement: once a grown part has
  earned its place, it is the driver in use. The HP's keyboard and mouse have run on a grown part since
  9 November 2026; the generic stays underneath only as the safety net the watchdog falls back to, and as the
  yardstick the next part is measured against.
- **Usage.** Real calls and the builder's own runs share the owner's plan. The morning report counts them.
- **The fence's own bugs.** It has had one already. It is tested every time it changes.
