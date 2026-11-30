# Stage 8, ring 8c — the witness · implementation plan

**Approved by the orchestrator, 29 November 2026 (the owner's ruling 2, ORCHESTRATION.md), after two reviews by
Kiln's reviewer (Opus 5.5, max): review 1 CONCERNS, ten findings, all carried in with the orchestrator's eleven
rulings; review 2 CONCERNS, six small points, made amendments A1 to A6 below. The plan text that follows is the
builder's, unedited; where an amendment and the text differ, the amendment holds.**

**The owner's word on finding 9, 29 November 2026:** "I would go with your recommendation": when the regrown part
disagrees with the generic on the held-out corpus, the verdict is `unwitnessed i8042 regrow differs held-out <byte>`,
not `diverge` (the approved table changes there only). The owner's word on `measures 9 10`, the same day: "Yes
correct it". Item 5 may now run.

### Approval amendments

- **A1 (the sweep and the generator).** Item 3 records the draft generator's SHA-256 and the corpus hash for
  WITNESS.md's two example seeds. Item 5's frozen block must reproduce both exactly; if it does not, item 10 re-runs
  the brewed part's sweep on the block's generator before choosing the held-out seed.
- **A2 (git's ceiling).** `GIT_CEILING_DIRECTORIES` is set to an absolute path (git ignores relative entries); item
  3.3's probe shows git refusing inside a workspace with it set.
- **A3 (item 5 stops the night).** Item 5 creates `stage8/witness-record.md`, which the orchestrator watches; item 5
  joins the list of stops.
- **A4 (the brief's hash).** Each tree's brief is hashed in its own `python3` process (a second import in one
  process returns the first module).
- **A5 (hp-day.py's group).** The checker starts `hp-day.py --twin` in its own session or process group, kills the
  whole group on a timeout, and the ten-second port rule applies after those runs too.
- **A6 (the budget case).** Test 1's budget case also checks the log shows the rehearsal had started before
  `no verdict budget`, so the group kill is really exercised.
- **A7 (the kill, from item 3's probe 3.9, 29 November 2026).** GNU `timeout` moves itself and QEMU into a
  process group of their own, so `os.killpg` on a step's group leaves them running. Each witness step starts in a
  session of its own (`start_new_session=True`), and a timeout or failure kills every process in that session
  (`pkill -KILL -s <sid>`, or the same by reading `/proc/*/stat`), then the ten-second port rule applies. Test 1's
  budget case shows no process of the step's session left.
- **A8 (the workspace's bytecode, from probe 3.4).** Every Python step in a witness workspace runs with
  `PYTHONDONTWRITEBYTECODE=1`, so no `__pycache__` is left in `tree/`; the clean check stays strict.
- **A9 (from the reviewer of item 4, 29 November 2026; done in item 13, the watched-tool stop then covers it).**
  `json_shape` exits 0 only when the usage is there too, as its docstring says. `grow_part`'s `nasm` call gets a
  timeout and a try/except, so a missing or hung assembler returns a refusal string instead of raising or hanging
  ("Never an exception"). Item 4's deviation is accepted on record: usage reaches the caller through `on_round`,
  so `grow_part`'s return contract is ring 8b's.
- **A10 (the freeze review of item 11, 30 November 2026).** Test 4's take cases also cover, before the freeze:
  a part-form `diverge` for the build (refused at preflight with `take_refusal` and the block's `undo_line`, once
  each, exit 1, the line never opened, the record unchanged) and an `agree` followed by a seed-form line (refused at
  preflight with `take_refusal` and no undo line). Shown on item 10's draft day; the proposal is re-made with the new
  hash; the PROTECTED lines and payload rows are unchanged.
- **A11 (the same review, optional point taken).** Test 3 gains case (h): the brewed part with one body byte flipped
  and the header not rehashed, expecting `witness: diverge i8042 door`, with no bench and no rehearsal run.
- **On the plan's questions:** Q2 agreed (fails safe), with a worked recovery example (agree, a seed-form line,
  agree gives yes), the parser refusing a part-form line whose slot is `seed`, and the undo decision inside the
  frozen block so test 3(g) checks "no undo line". Q3 agreed: keep the stop; choose the drop point from a run with
  margin; the counter lives inside the part. Q4: the token reaches Claude Code as `CLAUDE_CODE_OAUTH_TOKEN`, which
  `refuse_api_keys` does not match; keep the stop clause as a guard. Q5: the sweep runs as one command with an
  explicit timeout under the 3-hour cap; `fast` may use fewer seeds, the brewed part keeps 100.
- **Nits.** `.gitignore` has no `history/*` rule: only `*.bin`, `*.log` and `*.img` files there need force-adding.
  The token is handed in by systemd from the owner's root-only file; the orchestrator never touches it.


**Written in two planning runs (read-only tools only), 29 November 2026, the second with the reviewer's findings and the orchestrator's rulings. The orchestrator commits it as `stage8/plan-8c.md`, with its approval line (the owner's ruling 2). No item runs before then.**

**The model note:** the builder is Opus 5.5 at high effort, as for every ring of Stage 8 (spec decision 9). The witness's regrow also uses Opus 5.5 (`--model claude-opus-5-5`), the model that grew the live part. HANDOVER records both at item 1.

**One point waits for the owner:** the reviewer's finding 9 (deviation 15). The plan is written with the reviewer's option. Item 5 writes WITNESS.md and does not run until the owner has given his word.

## Context

Ring 8b put a grown `i8042` driver live on the HP: build `dd052b56e8cee593`, 1,038 bytes, probation 3/3 since 9 November. Ring 8c builds the **witness**, which checks that live part with work that never touches it:
- it rebuilds seed 3 from its commit in a clean workspace;
- it grows the part again from the same frozen plan;
- it runs the brewed part, the regrown part and the generic through the clean bench and the clean twin;
- it prints one verdict.

**Done when** (spec-8c):
1. `broker/witness.py`, run once with the real backend, prints **`witness: agree i8042 dd052b56e8cee593`**.
2. In the gate, with no token spent, every planted divergence is caught and named.
3. The closing word (deviation 12).

**What changed since the spec was approved.** On 29 November the work moved to the owner's Kiln (CachyOS) install on mlrig. The builder now runs as the account `germos` in a sealed unit (ORCHESTRATION.md). Nothing has run on this machine yet.

**The owner's word, 29 November 2026:** test 3(b)'s planted line is `measures 9 10` (deviation 3).

### What the planning runs read (no command was run)

| Fact | Where |
|---|---|
| Seed 3 is `0032884e…d651`, 65,536 bytes, commit `a6f78c3`, `nasm 3.02`. It is the record's last line | `stage8/seed-record.md:18` |
| The brewed part's provenance: median 10, worst 17, size 1,038; generic 17, 27, 1,152; null decoder 13; key `molt i8042\|abi3\|cpu 000306a9 pci 8086:1e47:04`; plan `151fac3c…`; corpus `26895e47…` | `history/2026-11-09-ring8b-molt-35d7499b36033b1b-provenance.json` |
| `stage8/mknasm.sh` needs `curl` even when the source is already in place. It prints the tarball's SHA-256 but never compares it | `stage8/mknasm.sh:25`, `:34` |
| `parts.py --seed` rebuilds every line and refuses a NASM version that differs from the line's. Its git calls run with `cwd=REPO`, its own tree's root | `stage8/parts.py:705-796` |
| `grow_part` calls with `--output-format text` and allows **3 assembly rounds per candidate**; each round is one `claude -p` call | `broker/claude_backend.py:36`, `:462` |
| The brief reads four gotchas from CLAUDE.md by name. Ring 8b's test 1 fails if they move | `broker/claude_backend.py:372-409` |
| `bench.run_bench(candidate, plan)` reads only `plan["corpus"]` and `plan["pairs"]`. A held-out corpus can therefore be fed through the frozen bench without editing it. The corpus counter is 64-bit | `stage8/bench.py:156-189`, `bench.asm:242-256` |
| The rehearsal uses broker 9999, its own listener 9998 and relay 9997. Its boots are `r-blank`, `r-fetch`, `r-shadow`, `r-live1`, `r-sitting`, and its threshold is 1 boot, 60 keys, 60 packets | `stage7/checkmetal.py:107-109`, `stage8/rehearse8b.py:44` |
| No gate uses KVM. The bench is `-icount` under TCG at `-smp 1` | `stage8/bench.py:123-127` |
| `hp-day.py` sends the take at one place, with no witness check | `stage8/hp-day.py:263` |
| `germline/` and `history/*` are gitignored (`history/*.png` excepted), so files under `history/` are force-added | `.gitignore:33-37` |

## What the sealed unit changes

| Spec says | In the unit | What the plan does |
|---|---|---|
| Check the toolchain, install what is missing | No sudo, no installs | Item 1 records each tool. If one is missing, the item stops and names it for the orchestrator |
| The cages on 9997-9999 | Loopback only. The orchestrator fixed the filter on 29 November so that established replies pass | Item 1 runs a ten-second round trip on 9997, 9998 and 9999 and stops if any fails. 9995 is never touched |
| Build NASM 3.02 with `mknasm.sh` | No download. The source is placed under `stage8/out/toolchain/src` | Item 1 checks the tarball against the pinned SHA-256 `87336eba53b4acfe917424ab5d500d2b0054d9f5148d35c2273ccf2cfb712f0d`. `mknasm.sh` (unfrozen) is changed to refuse a mismatch and to need `curl` only for a download |
| QEMU | No devices, so no KVM | No change: every gate is TCG already. Item 2 compares gate times with Ubuntu's |
| Test 5: the owner pastes one block | Builder-written code runs only as germos, and real calls run freely (ruling 1) | The builder runs test 5 at item 16, after the orchestrator's policy check that day |
| The regrow is comparable with ring 8b's grow | Every `claude -p` here loads Kiln's managed rules and the builder notice | Item 4 measures it: the brief's hash at HEAD and at ring 8b's grow commit, and the hash of the managed rules file the regrow loads. Item 16 hashes them again |
| Login for `claude -p` | A token handed in by the orchestrator | Item 4's one call proves it reaches a `claude -p` started from inside the session. The token's value is never read, printed or logged |
| `payloads.py` 0 wrong | Kiln's disk guard refuses it typed by hand | The builder never types it. The gates run it. The new rows are proposals until the orchestrator applies them |
| The HP and its LAN | No LAN, no serial port | Untouched. `hp-day.py`'s real branch is never run |
| Run lengths | A 3-hour cap per command | Item 2a's times decide whether item 15's gate fits (about 110 min expected). Item 15 is not split now |

## The design

### One witness run, in order

```
PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py i8042 --model claude-opus-5-5
```

A run lives in `stage8/out/witness/<n>/`, laid out like this:
- `tree/` is the clean workspace;
- `brewed/` holds the brewed part's scratch;
- `regrown/` holds the regrown part's scratch after the grow.

Scratch never goes inside `tree/` (ruling 3).

**How every step runs (ruling 4).**
- Each subprocess starts in its own session (`start_new_session=True`). A timeout, or the budget, kills the whole process group, so QEMU, the mock broker and the relay die with it.
- After each step that used a port, the witness checks that 9997-9999 are free again. If not, the run ends `no verdict ports held after <step>`.
- **Every git step runs at the repo root**, through the repo's own `parts.py` git helpers: the archive, the record's history, commit resolution, ancestry and dates. No git step runs in a workspace copy.
- Steps in `tree/` run with `GIT_CEILING_DIRECTORIES` set to `stage8/out/witness/<n>`, so a git call there finds no repository rather than the parent repo. Item 3 checks that no workspace step needs git.

1. **Refusals, before anything is made.** Each prints `witness: no verdict <why>`, exits 3 and spawns nothing. The run refuses when:
   - an API key is set;
   - any of 9999, 9998 or 9997 is held;
   - SEED.md's SHA-256 known answers fail;
   - the seed record fails its own rules, or fails `append_only` against the repo-root git history of `stage8/seed-record.md` (so an edited last line is caught);
   - `nasm -v` is not the version the line names (the plain line names `stage8/mknasm.sh` and the PATH to use);
   - the brewed part's SHA-256 is not its provenance's;
   - the provenance's build is not the live build that `parts.py`'s serial reader finds in the HP's chart of 9 November;
   - the provenance's key, plan hash or corpus hash differ from the plan at HEAD;
   - in a real run, the tracked tree has uncommitted changes.
2. **The workspace.** An emptied `tree/`, filled from `git archive HEAD` without `history/`. Then `mkdir -p` of every `out/` folder inside it (the fresh-clone gotcha). **The clean check:** no `germline/` folder and no file named `part.bin` anywhere in `tree/`. Failing it gives `no verdict`.
3. **The seed.** `git archive a6f78c3` (run at the repo root) goes into `tree/seed/3/`, then that tree's `mkimage.sh` builds it.
   - A failed build gives `no verdict seed rebuild failed`.
   - A hash or length that differs from the line gives `witness: diverge seed <line's hash> <rebuild's hash>`, in full, and the record's seed form (below).
4. **The stick.** The rebuilt EFI becomes `tree/stage8/out/BOOTX64.EFI`, and `tree/`'s own `mkstick.py` packs it. No part is brewed into it.
5. **The brewed part, checked first** (deviation 1).
   - It is read from `history/`. It is copied only into `brewed/`: the bench's `candidate.bin`, and the rehearsal's workdir with its `germline/` and disk.
   - The tools are `tree/`'s own files, loaded by path: the door (`check_part`); the frozen corpus through the bench, events against the generic's; the held-out corpus, the same way; the measures from the frozen-corpus boot, which must equal the provenance's exactly; the five-boot rehearsal on the clean stick.
   - The first check that fails gives `witness: diverge i8042 <what>`, and the run stops. No call is spent.
6. **The clean check again, then the regrow.** The run repeats step 2's check (ruling 3). Then it runs `tree/`'s `broker/molt.py --grow i8042 --model claude-opus-5-5 --output-format json`, with cwd, germline, grow folder and stick all in `tree/`.
   - It is the same grow path as ring 8b: at most 2 candidates, each with up to 3 assembly rounds.
   - Each round's tokens are logged apart from the candidate's verdict.
   - If it ends `the generic stays`, the run prints `witness: unwitnessed i8042 no candidate beats in 2`.
7. **The lines.** The regrown part, read from `tree/germline/`, goes through both corpora with its scratch in `regrown/`.
   - `lines frozen <byte>` stays in the table as approved. By finding 9 it cannot fire once step 5 and the grow's differential have passed, and no test plants it.
   - On the held-out corpus, a regrown part that differs prints **`witness: unwitnessed i8042 regrow differs held-out <byte>`** (deviation 15, awaiting the owner). If the owner keeps the approved table, it prints `witness: diverge i8042 lines held-out <byte>` instead.
8. **The record.**
   - The whole run is appended to `stage8/out/witness.log` under a dated header. The log includes the held-out seed, every bench number, every rehearsal line, each round's tokens and each step's minutes.
   - One verdict line goes into `stage8/witness-record.md` (the gate gives a scratch record).
   - A `no verdict` run writes nothing to the record.

**The budget.**
- At most 2 candidates, at most 6 calls.
- 900 s per call.
- 60 minutes per run, wall clock. Every subprocess gets a timeout from the time left. Past the cap, the group is killed, the ports are checked, and the run ends `witness: no verdict budget`.

**The held-out corpus.**
- 20,000 `(status, byte)` pairs from WITNESS.md's generator, seeded by a 32-bit number drawn at the start of each run and printed in the log. `--held-out-seed N` repeats a run.
- It is realistic mixed traffic: every make and break code, shifts, `E0` before any byte, the `E1` pause, typematic runs, mouse packets with every button, sign and overflow bit, lost bytes and resyncs, keyboard bytes inside packets and inside an `E0`, and a small share of free noise. The status bytes are the values the plan's corpus uses.
- The generic referees.

### `stage8/WITNESS.md` (frozen)

One frozen text. `broker/witness.py` and `stage8/hp-day.py` each execute its Python block themselves, as `parts.py` does with SEED.md (ruling 5). The block uses only the standard library. It holds:
- **The comparison table, in order**, and what each check names:
  - `door`;
  - `events <byte>` (the frozen corpus);
  - `held-out <byte>`;
  - `measures <recorded> <now>`, for the first of median, worst and size that differs. **The measures come from the frozen-corpus boot** (ruling 11);
  - `rehearsal <boot>`, the first boot not ok, or `start` if none ran;
  - `lines frozen <byte>`;
  - the held-out lines outcome of deviation 15.
- **The outcomes and their exits:** `agree <slot> <sha16>` 0; `diverge <slot> <what>` 1; `unwitnessed <slot> <why>` 2; `no verdict <why>` 3; and `diverge seed <hash> <hash>` 1.
- **The record.** One bare fence. Parsed from both ends. Append-only against repo-root git history. `<n>` counts up from 1, and the date is the run's, in UTC.
  - The part form: `witness <n> <slot> <sha16> <agree|diverge|unwitnessed> <what> seed <n> <commit> <yyyy-mm-dd>`, where `<what>` is `-` for agree.
  - **The seed form** (ruling 8): `witness <n> seed <line's sha16> diverge rebuild <rebuild's sha16> <bytes> seed <n> <commit> <yyyy-mm-dd>`. It names no part, so it never says the live part diverged and never prompts the undo line.
- **`take_allowed(records, slot, sha16)`.** Yes only if the record's last line for that slot names that build with `agree` **and** no seed-form line comes after it. A seed that does not rebuild vouches for nothing.
- **`held_out(seed)`**, the generator.
- **Worked examples reproduced from the block**, every number from a run:
  - a held-out corpus's SHA-256 for two seeds;
  - a record parsed;
  - five records refused;
  - `take_allowed` on seven records: none; agree; agree then diverge; unwitnessed; agree for another build; diverge then agree; agree then a seed-form line.

### The take gate in `stage8/hp-day.py` (unfrozen, watched)

- **At preflight:** if `take_allowed` says no, the run prints one plain line, for example *"The witness has not agreed with i8042 build dd052b56e8cee593 (the record's last line for it: none). The take is refused."*, then `Nothing was started.`
- **Again just before sending `germos molt take`**, against the record as it is at that moment.
- **When the last line for the live build is a part-form `diverge`,** preflight also says: *"The witness disagrees with the live part i8042 dd052b56e8cee593 (<what>). Whether it goes back to shadow is the owner's decision."* The line does not suggest that this program can send anything about it (deviation 9).
- A new `--witness-record FILE` option exists for the gate. Nothing else in the day changes.

## The acceptance tests

`stage8/test-8c.sh` (executable) and `stage8/checkwitness.py` (not executable), written first and frozen before `broker/witness.py` exists.
- Mock only. The regrow is a stub, `python3 stage8/checkwitness.py --stub …`, that prints a part's source as text or as the CLI's json.
- Every run is appended to `stage8/out/gate-8c.log`, with `8c test <n>: PASS|FAIL` lines and a last line `8c gate: PASS|FAIL`.
- The gate refuses to run while 9999, 9998 or 9997 is held. It runs alone, and every witness run in it must leave the three ports free within 10 s.
- Every planted part is built by the checker from a real part. Every expected `<byte>` comes from the frozen bench's own differential, run by the checker, and is never typed.
- The real `stage8/witness-record.md` and `stage8/seed-record.md` must be byte for byte unchanged by any gate run.
- A passing gate removes its workspaces. A failing one keeps them for diagnosis.

| # | Test | Red until |
|---|---|---|
| 1 | **Documents and refusals.** WITNESS.md read cold, its worked examples reproduced from its own block. `stage8/witness-record.md` parsed. Refusals, each named, with no workspace made and no stub called: an API key under three names; a fake `nasm` that says 3.01, first on PATH; a seed record whose last line was edited; a held port; a provenance with another plan hash; a brewed part whose hash differs from its provenance. Then a `tree/` tar holding `germline/`, and one holding `part.bin`, refused at the clean check before any spawn. Then `--budget-s`, set (by item 10's run) to expire mid-rehearsal: `no verdict budget`, with the ports free within 10 s | item 12 |
| 2 | **Agree**, at the fixed `--held-out-seed` chosen at item 10 (ruling 2). The real part, provenance and chart from `history/`. The regrow is ring 8b's `fast` in flat-body form, built by the checker from `fast.asm`, through the stub's json; the stub's first answer does not assemble. The log must show: seed 3 rebuilt and matching; the brewed part at 10, 17 and 1,038 from the frozen-corpus boot; both rehearsals PASS on the clean stick; no `part.bin` or `germline/` in `tree/` at the second clean check; the stub called twice (candidate 1, rounds 1 and 2, logged apart), with `--output-format json` and `--model claude-opus-5-5`; each round's tokens; `witness: agree i8042 dd052b56e8cee593`; one line in the scratch record. The stub's text form stores the same part through `molt.py --grow`, so ring 8b's path is unchanged | item 13 |
| 3 | **The planted divergences.** (a) The map entries for make codes `0x10` and `0x11` swapped, header rehashed: `diverge i8042 events <byte>`. (b) The real part, provenance median 9: `diverge i8042 measures 9 10` (the owner's word, 29 November 2026). (c) `jmp $` at `init`: `diverge i8042 rehearsal r-live1`. (d) A wrapper that drops every byte from its 8,000th call on: it passes the frozen corpus (7,896 pairs) and is caught at `diverge i8042 held-out <byte>`. (e) `slow` through the stub, both candidates: `unwitnessed i8042 no candidate beats in 2`. (f) A wrapper like (d) around the brewed part's body, served as the stub's regrow. It drops bytes only past both the frozen corpus and the most bytes one rehearsal boot feeds it (item 3 measures this), so it beats, passes the grow and rehearses: `unwitnessed i8042 regrow differs held-out <byte>`, or `diverge i8042 lines held-out <byte>` if the owner keeps the table. (g) Through `--seed-record`, a copy with a line appended naming `a6f78c3` with a wrong hash: `diverge seed <hash> <hash>`, a seed-form line in the scratch record, no brewed check, no stub call, and `take_allowed` for i8042 says no after an earlier agree, with no undo line. For (a)-(d) and (g), the stub is never called. Each planted brewed part has its own provenance and a copy of the chart naming its build | item 12; (e) and (f) item 13 |
| 4 | **The take gate, the bodyguard and the regressions.** The checker starts `hp-day.py` only with `--twin` and a unix socket under `stage8/out/` that it serves itself, and refuses any other start (ruling 7). On that socket, a replay of the HP's own chart of 9 November; `take` is piped into stdin. Three cases: an empty record (refused at preflight, nothing started, no take on the socket); `agree` at the start and a `diverge` appended when boot 4 is served (refused before the send, no take on the socket); `agree` (take sent, the replay through to `probation 3/3`, `parts.py --serial` reading the driver's log). Then: the three new paths in `PROTECTED` and denied to Write and Edit; the payload table 0 wrong; `WITNESS_8C_DRAFT` unset. Then `./stage8/test-8b.sh` whole, with 8t, 8a, 7d, 7c, 7b and 7a inside it | the freeze (item 11), then item 14 |
| 5 | **The real run.** Once, with the real backend, after the orchestrator's policy check that day. The verdict must be `witness: agree i8042 dd052b56e8cee593` | item 16 |

**About 115 minutes for the whole gate:** test 1 about 3 min, 2 about 8, 3 about 16, 4 about 88. Item 3 measures the pieces, and item 2a's times decide whether this fits under the 3-hour cap.

## Every deviation from the spec

| # | Deviation | Reason |
|---|---|---|
| 1 | The brewed checks run **before** the regrow. Their scratch stays in `brewed/`, beside `tree/`, and the clean check is repeated just before the regrow (ruling 3). The workspace is therefore `<run>/tree/`, not `<run>/` | The verdict is the same in every case, and no call is spent on a suspect part. The grow never sees the brewed part or its scratch |
| 2 | **At most 6 calls a run, normally 2**, where the spec says 2. Rounds are logged apart from candidates | Ring 8b's grow path gives 3 assembly rounds per candidate, and the spec asks for the same path. Under ruling 1 there is no token cap |
| 3 | Test 3(b) expects **`measures 9 10`**, not `measures 10 9` | By the spec's format `<recorded> <now>`. **Approved by the owner, 29 November 2026** |
| 4 | Gate seams: `--tree-tar`, `--brewed`, `--provenance`, `--chart`, `--seed-record`, `--witness-record`, `--held-out-seed`, `--workdir`, `--log`, `--backend-cmd`, `--budget-s` | The gate plants what `git archive` cannot carry, and runs before commits. A real run uses only `--model`, and refuses a dirty tracked tree |
| 5 | `checkwitness.py` reads `WITNESS_8C_DRAFT` for item 10's draft. It accepts only a path under `stage8/out/probe8c/draft/` and logs it in `gate-8c.log` | The draft proves every clause able to pass before the freeze. Test 4 fails if the variable is set |
| 6 | `<what>` is spelled out: `events <byte>` for the frozen corpus, `rehearsal start`, `-` for agree, the `unwitnessed` reasons | The spec leaves these open |
| 7 | The take gate is proven against a replay of the HP's chart of 9 November on `--twin`'s socket, not a QEMU twin day | The gate is the host's alone, the boots have not changed since ring 8b item 18, and the replay is the HP's own lines |
| 8 | The take is also refused at preflight | No boots are spent on a day that cannot take |
| 9 | Undo is one plain line, which does not suggest the program can send it | No HP day in 8c, and `hp-day.py` is watched |
| 10 | Item 4's json plumbing comes before its frozen test, with one real call | The frozen stub must print what the real CLI prints |
| 11 | The builder runs test 5 with `env -u CLAUDECODE`, and so does item 4's call | Ruling 1, and the orchestrator's ruling 1 of this review |
| 12 | The orchestrator closes the ring, unless it judges the owner's word essential | Ruling 1 comes after the spec's "the owner's word" |
| 13 | Additions to test 1 (held port, plan-hash mismatch, budget mid-rehearsal) and test 2 (a first round that does not assemble) | Refusals and paths the text names. Cheap |
| 14 | Stages 0 to 6 run once on Kiln (item 2b) | A new machine |
| 15 | **Awaiting the owner (finding 9):** a regrown part that differs on the held-out corpus is `unwitnessed i8042 regrow differs held-out <byte>`, not `diverge i8042 lines held-out <byte>`. Test 3(f) plants it | Once the brewed part matches the generic on both corpora, `lines held-out` fires exactly when the regrown part disagrees with the generic. `diverge` would refuse the take and suggest undo for a part that matched the generic |
| 16 | `diverge seed` has a record form that names no part. A later seed-form line also refuses the take. Test 3(g) plants it | Ruling 8. A seed that does not rebuild vouches for nothing, but it says nothing against the part |
| 17 | `hp-day.py` executes WITNESS.md's block itself | Ruling 5: the day driver must not depend on the witness's plumbing |

## Conventions for every item

- One item per run and one commit per item, through `git commit -F` from a file written with the Write tool. HANDOVER is updated in the same commit.
- Gates that should pass are green before each commit. The whole gate runs alone.
- A frozen file that turns out wrong is never edited. Stop, write the diff unapplied under `stage8/out/`, and report.
- Two honest attempts per obstacle, with a diagnosis between them. A gate red twice on one item is a stop.
- Real calls only at items 4 and 16, each after that day's policy check, each with `env -u CLAUDECODE`. Never in a gate.
- `broker/witness.py` and `stage8/checkwitness.py` stay non-executable and run as `python3 <file>`. Only `test-8c.sh` is executable.
- No item adds a line to `stage8/seed-record.md`. Only item 16 adds a line to `stage8/witness-record.md`.
- Any block by Kiln's guard or rules that does not say how to comply ends the item, quoted word for word.

## Part 1 — the machine, before anything is built

**Item 1 — the toolchain on Kiln, the ports, the folders, the private NASM, the seeds.**
- Record each tool's version in `stage8/out/toolchain-8c.log`:
  - QEMU; OVMF at `/usr/share/ovmf/OVMF.fd`, with the link followed and readable;
  - OpenBSD netcat with `-N`; `xxd`; the `claude` CLI;
  - the system `nasm`, if there is one; `mtools`; Python;
  - `timeout 1 sleep 5` giving 124;
  - `gcc`, `make`, `xz`, `curl`, `git`, `tar`.
- **A ten-second round trip** on each of 9997, 9998 and 9999 (a small Python server and client on 127.0.0.1). Stop if any fails.
- `mkdir -p stage{0..8}/out trials/out stage7/out/metal`.
- The pinned-hash check, and the `mknasm.sh` change. Then `stage8/mknasm.sh`, then `PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 stage8/parts.py --seed`.
- HANDOVER: ring 8c's section opened, the "Where we are" rows, and the owner's word on `measures 9 10` with its date.
- **Done when** the ports round-trip, and all four seeds rebuild and agree, exit 0.
- **Stop** on a missing tool, a failed port, NASM failing to build, or a seed that disagrees.

**Item 2a — ring 8b's whole gate, once, alone.** `./stage8/test-8b.sh`. HANDOVER records each gate's last line and time against Ubuntu's.
- **Done when** `8b gate: PASS`.
- If its time leaves less than about 30 min under the 3-hour cap for 8c's other tests, stop for the orchestrator before item 6.
- A difference from Ubuntu is fixed in an unfrozen builder, or else the item stops.

**Item 2b — Stages 0 to 6, once each.** Each one green, with its time recorded.

**Item 3 — the probes, private, under `stage8/out/probe8c/`.**
1. The bench on the brewed part, three times: 10, 17, 1,038, null 13, identical each time. **If it differs, stop.**
2. **The seed sweep** (ruling 2). A draft generator at 20,000 pairs through `run_bench` with a substituted plan dict, over at least 100 seeds, for both the brewed part and `fast`, each against the generic. Record the wall time per boot.
   - **Any seed where the brewed part disagrees: stop.** It is a true finding about a live driver, and it goes to the orchestrator and the owner before anything is frozen.
   - Seeds where `fast` disagrees are recorded as a finding about the fixture.
3. The workspace: `git archive HEAD` without `history/`, its size, its out folders. Seed 3 rebuilt in `tree/seed/3/` **with `GIT_CEILING_DIRECTORIES` set**, still matching. A record check run from inside `tree/` is shown to find no repository.
4. `tree/`'s `rehearse8b.py` on the brewed part, with its workdir in `brewed/` and the clean stick: PASS, and how long it takes. Afterwards, no `part.bin` or `germline/` in `tree/`.
5. **The most bytes one rehearsal boot feeds a part**, from the rehearsal's inputs. Confirmed with a draft (f)-wrapper around the brewed body: it passes at the chosen threshold and fails at a far lower one. The wrapper must beat the generic by the plan's rule (median at most 16) and still be caught inside 20,000 held-out pairs. **If no threshold does all of this, stop:** test 3(f) cannot be built as ruled.
6. `tree/`'s `molt.py --grow --canned` with `fast` and an empty germline gives `beats`, and the flat-body `fast` through a draft stub gives the same.
7. `parts.py`'s serial reader on the history chart, and on a copy with the sha16 replaced. If the copy reads differently, the seam becomes `--expect-build`, and HANDOVER says so.
8. Drafts of planted parts (a), (c), (d) and (g), each with its expected `<what>`. The map is found by matching the generic's 128 bytes, once only.
9. **Process groups.** A rehearsal killed mid-boot by `os.killpg` leaves 9997-9999 free within 10 s.
10. The hook's verdict on every new command shape, checked through the hook's own `tool_verdict` (never `payloads.py`).
11. Disk use per witness run, and per gate.

**Item 4 — the backend's json form (unfrozen; a watched tool — the launcher stops).**
- `grow_part(..., output_format="json")` reads `result` as the source and returns `usage`.
- `molt.py --output-format json` prints `candidate <n> round <r>: tokens in <a> out <b> cache-read <c> cache-write <d>, <s> s` for each call. Text stays the default.
- `env -u CLAUDECODE python3 broker/claude_backend.py --json-shape` makes **one real call** (one word, no tools) and prints only the json's keys and the usage. It runs after that day's policy check. A success proves the handed-in token reaches a `claude -p` started from inside the session. A refusal by `refuse_api_keys`, or a login failure, is a stop, quoted word for word. Nothing is renamed and the token is never read.
- **The regrow's context, measured** (no call):
  - the SHA-256 of the system brief and of the user prompt (no failure) at HEAD, and at ring 8b's grow commit, found from git as the last commit before `2026-11-09T07:16:17Z`. Each is computed from that commit's own `claude_backend.py`, archived at the repo root into `stage8/out/probe8c/brief/`;
  - the SHA-256 of `/etc/claude-code/CLAUDE.md`, read only;
  - the builder notice's text as the hook gives it.
- **Gate:** `./stage8/test-8b.sh 1 2` green.

**STOP for the owner's word on finding 9 (deviation 15)** before item 5.

**Item 5 — `stage8/WITNESS.md` and `stage8/witness-record.md`.** The document as in the design, with the outcome the owner chose. Its worked examples come from runs of its own block. The record starts as an empty fence.

**Item 6 — `test-8c.sh` (executable — the launcher stops on its mode) and `checkwitness.py`, test 1.** Red.

**Item 7 — test 2, and the stub (text and json, the shape from item 4).** Red.

**Item 8 — test 3, the planted parts (a) to (g).** Red.

**Item 9 — test 4: the chart replay, the take cases with the start rule, the cage, ring 8b's gate.** Red.

**Item 10 — the draft.** A private `witness.py` and a copy of `hp-day.py` under `stage8/out/probe8c/draft/`, run through `WITNESS_8C_DRAFT`.
- This item chooses test 2's **fixed held-out seed** from item 3.2's sweep: one where the brewed part and `fast` both match the generic, and where (d) and (f) are each caught.
- It also chooses the `--budget-s` that expires mid-rehearsal.
- Done when every clause of tests 1 to 3 and test 4's take cases has been shown able to pass. A wrong expectation is corrected before the freeze, and recorded.

**Item 11 — the freeze proposal. STOP for the orchestrator.**
- `stage8/out/freeze-8c.md` holds:
  - the `PROTECTED` lines: `stage8/WITNESS.md`, `stage8/test-8c.sh`, `stage8/checkwitness.py`;
  - the payload rows, on ring 8b's pattern:
    - denied: Write and Edit on each path; `sed -i` and `echo >>` on WITNESS.md; Python writing the checker; the directory rule on `stage8` globs;
    - allowed: `./stage8/test-8c.sh 1 2`; the real witness command; Write on `broker/witness.py` and `stage8/witness-record.md`; `rm -rf stage8/out/witness`;
  - the paths for Kiln's `scripts/germos-frozen.txt`.
- The reviewer reads it. The orchestrator applies it and commits it. Its 0 wrong is first seen in test 4.

## Part 2 — the implementation

**Item 12 — `broker/witness.py`** (not executable): refusals, the process groups, repo-root git, the workspace and both clean checks, the seed and its record form, the stick, the brewed checks with their scratch beside `tree/`, the record. Tests 1 and 3(a)-(d) and (g) green.

**Item 13 — the regrow, the lines, `unwitnessed`, the budget.** Tests 1 to 3 green.

**Item 14 — the take gate in `stage8/hp-day.py`, executing WITNESS.md's block.** Test 4's take cases green. **A watched tool, so the launcher stops the night.** The orchestrator clears it with the reviewer.

**Item 15 — the whole gate, and the paperwork.**
- `./stage8/test-8c.sh`, alone: `8c gate: PASS`, and its workspaces removed.
- CLAUDE.md gains `./stage8/test-8c.sh # about 115 min; ports free: 9999 9998 9997`. **The launcher stops on the CLAUDE.md change.** The four named gotchas stay where they are.
- GATES.md, README, HANDOVER.
- **STOP: green pending the oracle,** for the reviewer.

**Item 16 — test 5, the real witness run.** After that day's policy check:

```
env -u CLAUDECODE PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py i8042 --model claude-opus-5-5
```

- Before the run, the item hashes the brief and the managed rules file again.
- One commit holds: the record's new line; the log force-added as `history/<date>-ring8c-witness.log`; HANDOVER (the verdict, each round's tokens, each step's minutes).
- **The launcher stops on the record line and on the force-added file.** The orchestrator checks the line against the log.
- On `unwitnessed`, a rerun is the orchestrator's decision. On `diverge`, the owner hears.

**Item 17 — the closure, after the closing word.**
- Force-added into `history/`: the regrown part and its provenance from `tree/germline/`, and the grow's lines (**a launcher stop**).
- The measured tokens and minutes in the record, as the first real numbers for later rings.
- README and HANDOVER.

## Real calls

| Item | Calls | What |
|---|---|---|
| 4 | 1 | one word through `claude_backend.py --json-shape`, with `env -u CLAUDECODE`, proving the token |
| 16 | 2 normally, at most 6 | the regrow, `--model claude-opus-5-5`, json, with `env -u CLAUDECODE` |
| any gate | 0 | the stub only |

## The stops

1. This plan: the reviewer, then the orchestrator's approval and commit.
2. Items 1 and 2: a missing tool, a failed port round trip, a seed that disagrees, a red gate on Kiln, or item 2a's time leaving no room under the 3-hour cap.
3. Item 3: the bench not exact; the brewed part disagreeing with the generic on any swept seed; no threshold that makes 3(f) buildable.
4. Item 4: the policy check before the call; the call failing to log in; **the launcher's stop on watched tools.**
5. **Before item 5: the owner's word on finding 9.**
6. Item 6: **the launcher's stop on `test-8c.sh`'s executable mode.**
7. Item 11: the freeze, applied by the orchestrator.
8. Item 14: **the launcher's stop on `hp-day.py`.**
9. Item 15: **the launcher's stop on CLAUDE.md**, then green pending the oracle.
10. Item 16: the policy check before the run; **the launcher's stops on the witness-record line and the force-added log**; the verdict to the orchestrator.
11. Item 17: **the launcher's stop on the force-added files**, then the closing word.
12. Any new line in `stage8/witness-record.md` or `stage8/seed-record.md` stops the night and is checked against that run's log in `history/` (ruling 6). The gate never writes either file.

## Verification

- `./stage8/test-8c.sh`, whole and alone, ends `8c gate: PASS`, with ring 8b's gate passing inside it and the ports free afterwards.
- `PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 stage8/parts.py --seed` agrees on all four seeds.
- The real run's log ends `witness: agree i8042 dd052b56e8cee593`, and the record's last line for `i8042` names that build with `agree`, with no seed-form line after it.
- `hp-day.py --twin` against the chart replay refuses without that line and sends the take with it.

## Risks

| Risk | Likelihood | What absorbs it |
|---|---|---|
| The regrow does not beat | Medium | `unwitnessed`; a rerun is the orchestrator's call |
| The brewed part disagrees with the generic on held-out input | Low, real if it comes | Item 3's sweep finds it before any freeze |
| 3(f) has no threshold that beats, rehearses and is caught | Low to medium | Item 3.5 stops before the tests are written |
| `-icount` differs under Kiln's QEMU | Low | Item 3 stops before anything is frozen |
| The real json differs from the stub's | Low after item 4 | The part is read from `result` only |
| A newer `gcc` will not build NASM 3.02 | Low to medium | A fix in `mknasm.sh`; the seed hashes are the proof |
| The gate passes 3 hours under the unit's limits | Unknown | Item 2a's times, before item 6 |
| A stray process holds a port | Low after ruling 4 | Process groups, the port check after each step, item 3.9 |
| Correlated mistakes | Certain, structural | The generic stays the independent referee |

## For the orchestrator

1. **Finding 9 waits for the owner** before item 5. Items 1 to 4 can run first. If he keeps the approved table, only the outcome's words change (to `diverge i8042 lines held-out <byte>`, exit 1), and test 3(f) expects that line.
2. **A design choice beyond ruling 8, for the reviewer:** `take_allowed` also refuses when a seed-form line comes after the slot's last `agree`. It never names the part, and it never prompts the undo line.
3. **Test 3(f) depends on item 3.5.** The wrapper goes round the brewed body, because round `fast` it could not beat the 5 % rule (13 plus about 4). If no threshold works, the item stops and test 3(f) needs a ruling.
4. **The token and `refuse_api_keys`.** If the handed-in token's variable name contains `API_KEY` or is `ANTHROPIC_AUTH_TOKEN`, every grow refuses. Item 4 shows this as a refusal that names only the variable, and stops. The token is never read.
5. **The sweep's time.** At least 100 seeds for two parts, at about 9 s a boot, is about 30 minutes inside item 3.
6. **The launcher stops on the plan's path:** items 4, 6, 14, 15, 16 and 17, plus the stop for the owner before item 5. That is seven stops at least, before counting the reviews.