# Ring 8c — the witness · short spec

**Approved by the owner, 17 November 2026: all nine decisions as
recommended**, given one at a time in the Cowork session. Two points were
added in the same session and are written into the text below: the run has
no token cap (decision 7), and the witness grows with Opus 5.5, the model
that grew the live part. Written by Cowork on Opus 5.5 at high effort on
10 November 2026, from `stage8/spec.md` (The witness; the ring table's 8c
row; Rings 8c to 8g in outline; decision 9), `stage8/SEED.md`,
`stage8/seed-record.md`, `stage8/PARTS.md` and ring 8b's closure in
`HANDOVER.md`. The rulings were written in on 29 November 2026.

**The policy gate, re-checked 10 November 2026.** The help centre article
*Use the Claude Agent SDK with your Claude plan* has a latest note dated
7 October 2026. When you are signed in with the plan, the Agent SDK and
`claude -p` still draw from the subscription's limits. Monthly API credits
apply only when an API key is used. The rule stands: signed in with the
plan, no API key anywhere. It is checked again on the day of test 5's real
run, before the run.

## What this ring inherits

- Seed 3: `0032884e…d651`, 65,536 bytes, commit `a6f78c3`, NASM 3.02 (Ubuntu's 3.01 builds the same bytes).
- One live part: `i8042` build `dd052b56e8cee593`, 1,038 bytes, live on the HP with probation 3/3 since 9 November. Its copy and its provenance are in `history/`, byte-identical to the germline's.
- Its plan, `plans/parts/i8042.md` (sha256 `151fac3c…`), with the corpus (`26895e47…`, 7,896 bytes), the measures, the 5 % margins and the verdict rule, all frozen.
- The pipeline of ring 8b: `broker/molt.py --grow`, `stage8/bench.py`, `stage8/rehearse8b.py`, `broker/claude_backend.py` (its grow calls `claude -p` with no tools, in an empty temporary folder).
- Every gate green as ring 8b closed, on Ubuntu 26.10.
- **The machine, from the owner on 29 November 2026:** ring 8c's build moves to the owner's Kiln (CachyOS) install on mlrig. Nothing has run there yet. So the plan's first items check the toolchain there (QEMU, OVMF and its path, OpenBSD netcat, xxd, the `claude` CLI, NASM, mtools, Python, `timeout` giving 124), make every `out/` folder (the fresh-clone gotcha), build the private NASM 3.02 with `stage8/mknasm.sh`, rebuild every seed with `parts.py --seed`, and run ring 8b's whole gate once there before anything is built on it. A difference from Ubuntu is a finding for the record, fixed in an unfrozen builder or brought to the owner, never by editing a frozen file.

## Done when

1. `broker/witness.py`, run once with the real backend on the owner's word, rebuilds seed 3 from its commit in a clean workspace, grows the `i8042` part again from its plan with a fresh `claude -p` call, and prints **`witness: agree i8042 dd052b56e8cee593`**.
2. In the gate, with no token spent, every planted divergence is caught: the witness prints `witness: diverge i8042 <what>` and names the right `<what>`.
3. The owner's word.

## The shape

### What one witness run does, in order

1. **Refuses to start** if an API key is set (ring 8b's `refuse_api_keys`), if any of its ports is held, or if the host's SHA-256 fails SEED.md's known answers.
2. **Makes the clean workspace**: an emptied `stage8/out/witness/<run>/`, filled by `git archive HEAD` with `history/` left out. `git archive` carries no `out/` folder and no `germline/`, because both are untracked. The run checks that the workspace holds no file named `part.bin` and no germline folder, and stops if it does.
3. **Rebuilds the seed** by SEED.md's recipe, from the record's last line (seed 3, `a6f78c3`), into its own emptied folder inside the workspace, with the NASM the line names. A different NASM version is refused, never compared. The hash and length must equal the line's, or the run stops with `witness: diverge seed <both hashes>`.
4. **Makes a stick** from the rebuilt seed alone, with the workspace's own `mkstick.py`. The rehearsal boots this stick, so the twin runs the seed alone, with no brewed part.
5. **Grows the part again** from the plan in the workspace, through the same grow path as ring 8b: the plan's identity, at most the plan's 2 candidates, the door, the bench, the differential and the rehearsal, all inside the workspace, with its own empty germline. The model is **Opus 5.5** (`--model claude-opus-5-5`), the one that grew the live part, so the two grows are comparable.
6. **Takes the brewed part** from the copy in `history/`, and checks it first against two things: its SHA-256 must equal its provenance's, and both must name the build the HP's chart of 9 November names (`dd052b56e8cee593`). The grow never sees this file. Only the comparison reads it.
7. **Compares the two lines** by the rule below, and prints one verdict line.
8. **Writes the record**: the whole run to `stage8/out/witness.log`, and the verdict line to `stage8/witness-record.md` (format below).

### The comparison

The witness compares behaviour, never bytes, because Claude never writes the
same bytes twice. The brewed part, the regrown part and the generic each run
through the clean bench and the clean twin. The rule, decided (decision 2):

| Check | Divergence if it fails, `<what>` |
|---|---|
| The brewed part passes the door on the clean seed | `door` |
| On the frozen corpus, the brewed part's events equal the generic's, event for event | `events <corpus byte>` |
| On the held-out corpus (decision 3), the brewed part's events equal the generic's | `held-out <byte>` |
| The brewed part's measures on the clean bench equal its provenance's numbers **exactly**: median 10, worst 17, size 1,038. Under `-icount` the bench gives the same count on every run, so any change means the part or the bench is not what it was | `measures <recorded> <now>` |
| The brewed part passes the five-boot rehearsal on the clean seed's stick | `rehearsal <boot>` |
| The regrown part's events equal the brewed part's, on both corpora | `lines <corpus byte>` |
| The regrown part beats the generic by the plan's own verdict rule | (not a divergence: see decision 4) |

The regrown part's measures are not compared with the brewed part's. Two
grows can both beat the generic and still differ from each other: 10 against
12, say. That would be a difference between the two grows, not a fault in
the brewed part.

### The three outcomes

- **`witness: agree <slot> <sha16>`**: every check passed and the regrown part beats.
- **`witness: diverge <slot> <what>`**: a check failed. The brewed part is suspect.
- **`witness: unwitnessed <slot> <why>`**: the regrow spent its candidates without a part that beats. Nothing is wrong with the brewed part as far as the witness can see, but no second line exists to vouch for it (decision 4).

A run that cannot finish (a port held, the seed rebuild refused, the budget
exceeded) prints `witness: no verdict <why>`, and its exit is not 0.

### What a verdict does

Decided: **on the host only, with the guest unchanged** (decision 1).

- **`stage8/witness-record.md`** is an append-only file of verdict lines, one per run, in the format WITNESS.md fixes: `witness <n> <slot> <sha16> <agree|diverge|unwitnessed> <what> seed <n> <commit> <yyyy-mm-dd>`.
- **Before every take** (spec decision 9): `stage8/hp-day.py` refuses to send `germos molt take <slot>` unless the record's last line for that slot names that build with `agree`. It says so in one plain line.
- **On `diverge` for a part that is already live**: the record says so, and the next HP day offers the owner `germos molt undo`. That order takes a live part back to shadow and keeps its counts (PARTS.md, the undo table). The owner's word decides. Nothing reaches the HP on its own.
- The owner can still type `! molt take` at the HP's own keyboard. The host's check covers the order route only. A take typed by hand is the owner's own sign-off, as it always has been.

With no guest change there is no new seed, no new stick and no flash. Seed 3
stays the witness's seed.

### What the witness can prove, and what it cannot

- **Ring 8c is the gentlest case.** There is one part, and it was rehearsed on the seed alone. So the witness mostly confirms what ring 8b already showed. Its real work starts at ring 8d. From then on, each new part is rehearsed beside the live parts, and the witness's twin is the only one with no brewed code in it.
- **On the frozen corpus, agreement is close to certain.** Both lines are already held to the generic event for event, so they cannot differ from each other there. That is why the held-out corpus is recommended (decision 3). It is new input that neither grow was judged on, so the two lines can genuinely differ on it.
- **It is independent of the brewed line's history, not of the model.** The same model and the same plan write both parts. A mistake Claude makes every time will appear in both. The guard against that stays the generic, written by CC at build time and judged by every oracle since Stage 2.

### The budget

Decided (decision 7):

- **Tokens:** at most the plan's 2 candidates, so at most 2 `claude -p` calls a run. The witness's calls use `--output-format json`, so the log records each call's input and output tokens. Ring 8b's text-only output recorded none. **There is no token cap**, by the owner's word: Opus 5.5 at high effort barely moves his weekly limit. The only limit is the number of calls.
- **Minutes:** 15 minutes per call (ring 8b's 900 s timeout), about 4 s per bench and about 3 minutes per rehearsal. The whole run is capped at **60 minutes**. That cap is there to stop a stuck run, not to save tokens. Past it the run stops with `witness: no verdict budget`.
- The measured tokens and minutes go into the record at the closure, as the first real numbers for later rings to plan by.

### What is frozen

Decided (decision 6), on ring 8b's pattern:
- **`stage8/WITNESS.md`**, a new frozen document. It holds the comparison table, the three outcomes, the record's format and the held-out corpus's generator, as a Python block that `witness.py` runs as its own definitions. One text, one reader, so they cannot drift.
- The gate `stage8/test-8c.sh` and its checker `stage8/checkwitness.py`, frozen at the ring's freeze.
- `broker/witness.py` stays unfrozen, as `molt.py` and `claude_backend.py` do. It is the builder, not the criterion.

## The acceptance tests, in outline

Written first and frozen before the witness exists. Mock only: no token is
spent, and the regrow is a canned part or a stub. Every run is appended to
`stage8/out/gate-8c.log`.

| # | Test |
|---|---|
| 1 | **Documents and refusals.** WITNESS.md read cold, with its worked examples reproduced from its own block. The record parsed by its format. The witness refuses: an API key set; a NASM version other than the line's; a seed record whose last line was edited; a workspace holding a germline or a `part.bin`; a brewed part whose hash does not match its provenance. Each refusal is named and starts nothing. |
| 2 | **Agree.** The real brewed part from `history/` as the brewed line. The regrow is ring 8b's canned `fast`, through the stub. Seed 3 is rebuilt in the clean workspace and matches the record. The brewed part re-measures 10, 17 and 1,038 exactly. Both pass the rehearsal on the clean stick. The verdict: `witness: agree i8042 dd052b56e8cee593`. |
| 3 | **The planted divergences**, each built by the checker from the real part, never typed. (a) Make code `0x10`'s entry in the part's scancode map swapped for `0x11`'s, `q` as `w`, with the header rehashed: `diverge i8042 events <byte>`. (b) The real part with its provenance's median changed by one: `diverge i8042 measures 10 9`. (c) The real part with `jmp $` at `init`: `diverge i8042 rehearsal r-live1`. (d) If decision 3 is yes: a part that decodes correctly until its 8,000th byte, past the frozen corpus, and then wrongly. It must pass the frozen corpus and be caught by the held-out one: `diverge i8042 held-out <byte>`. (e) The canned regrow `slow`, which does not beat: `unwitnessed i8042`. |
| 4 | **The take gate, the bodyguard and the regressions.** `hp-day.py --twin` refuses the take order with no `agree` line, and sends it with one. The new frozen paths are in `PROTECTED`, with their payload cases 0 wrong. Ring 8b's whole gate runs inside this test, with 8t, 8a, 7d, 7c, 7b and 7a inside that. |
| 5 | **The owner.** One real witness run on mlrig, on his word, after Cowork's same-day policy check. The verdict must be `witness: agree i8042 dd052b56e8cee593`. His word closes the ring. |

**What test 5 asks of your hands.** On mlrig, in the repo, paste one block
that Cowork gives you on the day. It runs the witness with its output going to
`stage8/out/witness.log`. Then wait. It takes up to an hour, and nothing needs
watching. Tell Cowork when the prompt comes back. Cowork reads the log. **On
the HP: nothing.** Test 5 does not touch the HP (decision 8).

## Decisions for the owner

**All nine settled by the owner on 17 November 2026, each as recommended.**

1. **Where the verdict acts.** Recommend **on the host only**: the record, and `hp-day.py` refusing the take order without `agree`. The guest is unchanged, so there is no new seed and no flash. Alternative: the guest itself refuses a take without a witness frame from the broker. That is stronger, but it needs a new seed, a flash and HP boots for a ring whose work is all on mlrig. **Decided: as recommended.**
2. **What agree means.** Recommend the table above. Behaviour must be identical. The brewed part's own numbers must reproduce exactly. Both parts must pass on the clean seed. The regrown part must beat. The two grows' measures are not compared with each other. Alternative: the regrown part's measures must also be within 5 % of the brewed part's. That is stricter, but a slower second grow would then cast doubt on a sound brewed part. **Decided: as recommended.**
3. **A held-out corpus.** Recommend **yes**: 20,000 `(status, byte)` pairs, generated at each run from a random number printed in the log, so any run can be repeated. The generic referees, as it does for the frozen corpus. This is the only place the two lines can genuinely disagree. Alternative: the frozen corpus only, as `stage8/spec.md` wrote it. That is cheaper, but on the frozen corpus the comparison is close to a formality. **Decided: as recommended.**
4. **When the regrow fails to beat.** Recommend a third outcome, **`unwitnessed`**. The brewed part keeps its state. A take is refused until a later run agrees, and a rerun costs at most 2 more calls, on your word. Alternative: treat it as a divergence and send the part back to shadow. That blames the brewed part for something the second grow failed to do. **Decided: as recommended.**
5. **Which code the witness runs.** Recommend the tools from the witness's own commit, archived clean, and the seed from the record's commit. The bench, the plan and the rehearsal are frozen, so they are the same bytes at both commits. Alternative: archive the brewed part's commit for the tools too. That is purer, but it means running a second copy of the old pipeline. **Decided: as recommended.**
6. **What is frozen.** Recommend the new document `stage8/WITNESS.md`, the gate and its checker, frozen at the ring's freeze, with `broker/witness.py` unfrozen. Alternative: freeze `witness.py` itself. Then a bug in plumbing would need a freeze opening by your hand. **Decided: as recommended.**
7. **The budget.** Recommend at most 2 calls a run, 15 minutes a call, 60 minutes a run, and tokens recorded through `--output-format json`. Alternative: a hard token cap. A call cannot be stopped halfway in a useful way, so the cap is really on the number of calls either way. **Decided: as recommended, with no token cap; the witness grows with Opus 5.5.**
8. **Test 5 and the HP.** Recommend **no HP boot**. The witness's whole work is on mlrig, and the HP's chart of 9 November already names the live build. Alternative: one HP boot after the run, by the power button, so the chart shows `S8: part i8042 live dd052b56e8cee593` on the day the witness agreed. **Decided: as recommended.**
9. **CC's model and effort.** Recommend **Opus 5.5 at high effort**, as for every ring of Stage 8. It keeps one model through the stage. Switching models across stages was the experiment hygiene you regretted at Experiment 1. Alternative: Fable 5.2 at high effort, your choice for OpenConsult v2. It would be the first ring on it, and the comparison would be muddied. **Decided: as recommended.**

## Risks, with likelihood

- **Medium: the regrow does not beat.** Ring 8b needed both its candidates: the first failed the differential at corpus byte 110. Mitigation: `unwitnessed` is a defined outcome, not a failure of the ring's machinery. A rerun is your call, at most 2 more calls.
- **Medium: the json output changes what the grow reads back.** Mitigation: the witness reads the part from the same place as ring 8b's grow. Only the token counts come from the json. The gate's stub produces both forms.
- **Low: the private NASM 3.02 is missing.** It lives under `out/`, which a fresh clone lacks. Mitigation: the witness says so in one plain line and names `stage8/mknasm.sh`. Ubuntu's 3.01 is refused, by SEED.md's rule.
- **Low, and real if it comes: the held-out corpus finds the brewed part disagreeing with the generic.** That would be a true finding about a driver live on the HP, not a fault in the witness. It goes to you, with `germos molt undo` offered at the next HP day.
- **Certain and structural: correlated mistakes.** The same model writes both lines, as said above. The generic stays the independent referee.
- **Low: time.** Test 4 carries ring 8b's whole gate, so the full 8c gate takes about 95 minutes.

## What this ring does not do

No guest change, no new seed, no flash and no HP boot (by decisions 1 and 8).
No new hardware and no change on the HP.
No new slot. Nothing about rings 8d to 8g, beyond the witness they will call.
The automated gate spends no token. A real `claude -p` call goes only through
`broker/claude_backend.py`, on your word.
