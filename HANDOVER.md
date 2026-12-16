# HANDOVER

Rolling state of the AI OS project. Read this first, then `ai-os-foundation.md`
(the single source of truth), then the current stage's `spec.md` and `plan.md`.

**Last updated:** 16 December 2026 — **Ring 8d item 17, the take-gap measurement, is DONE: a measurement only, for the owner's decision (see Next action and `stage8/out/probe8d/take-gap/README.md`). Before it, item 17g: wording only.** Earlier the same day — **Ring 8d item 17, sixth run (item 17f), is DONE: the narrow review of item 17e answered in the loader and three seed constants only (no frozen test opened): every take-back, reset or not, and `germos disk reset` now write PxCMD's ALPE and ASP back as the handover kept them (`lpm_restore`, under CAP.SALP, the port stopped), so a part's link power management costs only its own turns (the worst part's poll gap about 3.1 s, L stays 10 s, M at most 17.4 s); the HP's charts (28 walks, 0.2128 to 0.2218 ms a read) show no Slumber wake a command; `germos disk reset`'s skipped pet checks and its about 3 s without a pet named, "about 15 s" marked an inference and a part's turn given about 13 s, and settings changed inside the disk by ATA command named as unseen; the proposal remade in `stage8/out/probe8d/item17f/`; STOP for a review of the changed lines, then the owner's word and the orchestrator's apply** (the record under "Ring 8d — the build", and "Next action"). Earlier, 15 December 2026 — **Ring 8d item 17, fifth run, was DONE: the narrow review of item 17d answered in the loader only (no frozen test opened): by the orchestrator's ruling, every bounded wait of the take-back now pets the watchdog (`tb_breath` in `gate_stop`, `port_reset` and the new reopen `tb_open`, skipping only the pet's port-register checks), so its longest stretch without a pet is about 1.5 s plus the part's own turn, against the HP's reset about 15 s after the last pet (a held 11.1 s take-back in the twin: 11 pets, the longest interval 1.000 s; item 17d's: 0 pets, 11.15 s); the cost of a part that sets ALPE/ASP named, sitting 1's record widened to PxSSTS, DevSleep reworded, the port question closed; the proposal remade in `stage8/out/probe8d/item17e/`; STOP for a review of the changed lines, then the owner's word and the orchestrator's apply** (the record under "Ring 8d — the build", and "Next action"). Earlier the same day — **Ring 8d item 17, fourth run, was DONE: the review of item 17c answered (the orchestrator's IPM ruling: the take-back accepts DET 3 with IPM 1, 2 or 6), the first main-loop turn named the longest (0.261 s in the twin, about 2.4 s for the longest poll gap on the HP), the proposal remade in `stage8/out/probe8d/item17d/`.** Earlier the same day — **Ring 8d item 17, third run, was DONE: the fresh review's points A to G on item 17b answered in the loader and the seed's half only (no frozen test opened): `port_reset`'s second stop is `gate_stop` itself, SUD is set only with ST and CR both 0, AE (after GHC.HR's 1 s wait) comes before any port register, a part that wrote into A has all 64 sectors read again, the sweep's last chunk and the first `fp_step` never share a turn, and IPM 1 is required; the README's limit on the spread pass is corrected and the unchecked registers are named; the proposal is remade in `stage8/out/probe8d/item17c/` with `evidence/`; STOP for a review of the changed lines, then the owner's word and the orchestrator's apply** (the record under "Ring 8d — the build", and "Next action"). Earlier the same day — **Ring 8d item 17, second run, was DONE: the reviewer's ten findings on the loader opening answered in the loader and the seed's half only (no frozen test opened), the owner's word of 15 December carried out (the shadow fingerprint check spread over turns, 64 sectors a turn: the longest gap between answered polls 2.088 s at the HP's note count), and the proposal remade in `stage8/out/probe8d/item17b/`; STOP for a fresh review of the changed lines, then the owner's word and the orchestrator's apply** (the record under "Ring 8d — the build", and "Next action"). Earlier, 11 December 2026 — **Ring 8d item 17 was DONE: the loader opening proposed in `stage8/out/probe8d/item17/`**. Earlier the same day — **Ring 8d item 16, third run, is DONE: the orchestrator's rulings "A, confirmed", F and G at item 16 carried out and the freeze proposal re-made, `stage8/out/probe8d/freeze/freeze-8d.md` `810b7d4e…1c26`; STOP for the reviewer, the owner's openings and the orchestrator's freeze** (the record under "Ring 8d — the build", and "Next action"). Earlier the same day — **Ring 8d item 16, second run, is DONE: the orchestrator's rulings A to E at item 16 carried out and the freeze proposal re-made, `stage8/out/probe8d/freeze/freeze-8d.md` `dc471209…be15d`; STOP for the reviewer, the owner's openings and the orchestrator's freeze** (the record under "Ring 8d — the build", and "Next action"). Earlier the same day — **Ring 8d item 13 is DONE: test 3 of `stage8/test-8d.sh`, shadow to live in the twin under W7 (c), red until items 16, 17, 18, 21 and 24 as the plan says** (the record under "Ring 8d — the build", and "Next action"). Earlier the same day — **Ring 8d item 12 is DONE: test 2 of `stage8/test-8d.sh`, the pipeline mocked on ports 0 and 1, red until item 19 as the plan says** (the record under "Ring 8d — the build", and "Next action"). Earlier — 10 December 2026 — **Ring 8d item 5 is DONE: `plans/parts/disk.md`, with the identity a marked placeholder until sitting 1, the test load pinned at both sizes, the measures by M2, and the held-out draft swept clean over 104 boots** (the record under "Ring 8d — the build"). Earlier — **Ring 8d item 3, probe B, STOPS FOR THE OWNER: the margin M is under 15 s.** Ring 8a's chart gives W + T ≤ 28.4 s from the last pet to `S7: alive` on the HP (the Q77 resets about 15 s after the last pet, not 30 s); ring 8b's restarts give T = 10.28–10.37 s; the twin's draft sweep (14.7 s, 1,024 chunks, one order byte a turn) gives pets every 1,000.2 ms at worst and answers every 5.19 s, and back-to-back live write turns at 1,250 notes (257 ms each, the fingerprint check) stretch the answers to 8.24 s. So L ≥ 15.3 s while `hp-day.py` polls every 5 s, and M ≤ 12.1 s in every case (10.9 s for a sweep on the HP). Steps 6 to 9 wait for the owner's word. The record is under ring 8d's item 3. Before it — **Ring 8d item 2, probe A, the disk counts, is done: the work per disk command repeats exactly, so W3 does not arise.** A draft bench (the ESP on virtio-blk, the scratch disk alone on AHCI port 0, `-icount`, the old driver cut verbatim from `loader.asm` inside a harness that returns its `ERR:` stops as codes) and a draft TCG plugin split each command into work and wait at the issuing PxCI write and the first PxCI read that shows it clear. Over 16 boots (quiet and under a 32-core plus fsync host load, ports 0 and 1, the twin's 131,072 sectors and a sparse 488,397,168-sector file), every driver's work vector was identical in every block: the old driver 120 instructions a read, a draft part 86. The wait does not repeat (it is the poll's own interval, and host load collapses or stretches it), and a tight poller gains nothing on work but wins the wait by three orders of magnitude: **a finding for the orchestrator before item 5, on decision 4's wait margin.** BSY never showed; the pool use is 1 page of 16; every read, code and final image matched the host model; the sparse file stayed sparse. The record is under ring 8d's item 2; next is item 3. Before it — **Ring 8d, the disk, is OPEN: item 1, the machine on the stock kernel, is done.** mlrig runs CachyOS's stock `linux-cachyos` 7.3.8-1 since 9 December, when Kiln's own kernel was retired. Every tool is present (QEMU 11.1.4 accepts `-plugin`; both NASM 3.02 builds), the ports 9997 to 9999 round-trip, every `out/` folder is there, all four seeds rebuild and agree under both NASMs, and `./stage8/test-8c.sh`, whole and alone, gives `8c gate: PASS (tests 1 2 3 4)` in 7,152 s. The `claude` CLI takes `--effort <level>`; the backend passes none today (for item 27). The record is under ring 8d's section; next is item 2. The spec `stage8/spec-8d.md` was approved by the owner and `stage8/plan-8d.md` by the orchestrator, both on 10 December 2026. Before it — 30 November 2026 — **Ring 8c, the witness, is CLOSED (item 17), by the orchestrator's closing word under the owner's ruling of 29 November 2026; no HP day was needed.** The regrown part (`fd0dacb0a2fe993d`, 974 bytes), its provenance and the grow's lines are in `history/`; what witness 1 cost (two calls, 16,399 tokens out, 8.95 minutes) is commentary under the record's fence; README's story table has ring 8c's row. Next: ring 8d's spec, which waits for the owner. Before it — **Ring 8c item 16, test 5, the one real witness run: `witness: agree i8042 dd052b56e8cee593`, exit 0, 8.95 min, two real calls (4 in, 16,399 out); the record's first line `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-30`** (the record under item 16). Before it — **Ring 8c item 15c, the reviewer's second fix-first on 15b:** the regrow's exit 1 is a verdict only with the grow's own `verdict: the generic stays` line, and `unwitnessed` only when every candidate asked for was judged; a traceback, a failed bench or any candidate not judged is `no verdict` (shown with fake tools: `split`, `bench`, `crash`); `8c gate: PASS` on tests 1, 2 and 3, each alone. Before it — **Ring 8c item 15b, the reviewer's fix-first:** a regrow whose every candidate failed in the backend is now `no verdict` (shown with a fake `claude`, exit 1 and a call timeout), README's two nits, and the seed's ancestry check in `broker/witness.py`; `8c gate: PASS` on tests 1, 2 and 3, each alone. Before it — **Ring 8c, the witness, is GREEN PENDING THE ORACLE** (item 15): `./stage8/test-8c.sh`, whole and alone, `8c gate: PASS (tests 1 2 3 4)` in 7,154 s (119 min), with `8b gate: PASS (tests 1 2 3 4)` inside it; CLAUDE.md, GATES.md and README brought up to ring 8c (the record under item 15). Test 5, the one real witness run, is item 16. Earlier the same day — items 12 to 14b: `broker/witness.py`, the regrow, the take gate in `stage8/hp-day.py` and the reviewer's CONCERNS on it. Earlier the same day — ring 8c item 11: the freeze proposal, `stage8/out/probe8c/freeze/freeze-8c.md`, for the reviewer and the orchestrator (the record after item 10). The same day: item 10, the draft (test 1's budget 70 s, the held-out seed 2026112900). The same day — ring 8c item 2b: Stages 0 to 6 green on Kiln, after the owner's guard decision (the record after item 9). 29 November 2026 — **Ring 8c, the witness, OPENED**; item 1 done on Kiln, item 2a: `8b gate: PASS` on Kiln in 86.0 min, item 2b deferred (since run), item 3, the probes, done: the brewed part agrees with the generic on 102 held-out seeds, and a group kill misses QEMU under `timeout`; item 4, the backend's json form, done, with the ring's one real call signed in; item 5, `stage8/WITNESS.md` and an empty `stage8/witness-record.md`, done; item 6, the gate `stage8/test-8c.sh` and its checker `stage8/checkwitness.py` with test 1, red as planned on the missing `broker/witness.py`; item 7, test 2 and the stub; and item 8, test 3, the planted parts (a) to (g), red as planned on the missing witness (ring 8c's section, before "Next action"). Earlier, 10 November 2026 — the CLAUDE.md tidy and its nineteen corrections (its own section, before "Next action"). 9 November 2026 — **Ring 8b, the first molt, is CLOSED, by the owner's word after test 5 on the HP**: `i8042 live dd052b56e8cee593`, `boots 3/3`, `disagreements 0 probation 3/3`. The HP's keyboard and mouse now run on a driver grown for that one machine. The record is under ring 8b's closure section; see "Next action". Earlier the same day — **Ring 8b, the first molt, green pending the oracle**. Earlier, 28 September 2026 — **Ring 8t, trial two, OPENED** (inserted after ring 8a and before ring 8b, by the owner's decision at trial two's kickoff; the line is under `stage8/spec.md`'s ring table). `trials/plan-8t.md` was approved at the plan gate with Cowork's five amendments (A1 the verdict on the sign of S, the sum of the sixteen pair differences — B if S > 0, G if S <= 0 — with the note carrying S/16 truncated toward zero; A2 the times hidden on the strip as well as both panels, on every sitting boot and every boot that shows the offer, until a verdict note exists; A3 the owner's decision on how the HP's days are run, recorded below; A4 the flush's arguments and its failure named; A5 the 8a gate inside test 4 run at item 9, not item 7) and all nineteen deviations accepted bar deviation 4, which A1 withdraws. The spec is `trials/spec-trial2.md` (approved 27 September 2026 at `beef2da`) with its **Amendment 1** of 28 September 2026 (Enter starts sittings 2 to 4 at an offer; the panel says `saved` when every note is on the disk; the boot names what is due). **The model note:** CC on **Opus 5.5 at high effort** (spec decision 11). **The policy gate,** re-checked by Cowork on 28 September 2026: the help centre article is unchanged since 16 June 2026, the change is still paused, and `claude -p` draws from the subscription; trial two's sittings need no broker, and the gate talks only to mocks. **The owner's decision of 28 September 2026 (A3)** closes the question ring 8a's closure carried: **no new hardware.** The owner does the physical steps when asked, and the procedures keep them to a minimum — the chart as a user service Cowork writes, Cowork reading every chart from its log, one physical action per step, no timed waits, held keys and mouse sweeps in place of typing where they do the job, and the machine stating its own state on serial at boot. These carry to every molt ring from 8b on. Item 0 is this record. Earlier the same day — **Ring 8a, the floor, is CLOSED, by the owner's word after test 5 on the HP.** One flash of seed 1, fourteen boots: `good` fetched over the home switch, three shadow boots on the owner's typing and mouse with 0 disagreements, the take, `good` live on the HP's own i8042, Esc back to the seed, then `hang` fetched, taken and live, and the HP stopped and was reset by the Q77's TCO watchdog four times with nobody touching it. The HP does not keep `SECOND_TO_STS`, so `hang` was demoted by the unhealthy path: `S8: recovery i8042 unhealthy`, the seed's driver back. The HP's hang-to-reset-to-POST under 27.4 s; its identity `cpu 000306a9 pci 8086:1e47:04`; no guest defect on the metal. The record is under ring 8a's closure section. Next: ring 8t, trial two. Earlier, 27 September 2026 — **Ring 8a, the floor, is GREEN PENDING THE ORACLE** (item 17): all four automated tests on `./stage8/test-8a.sh` in 43.0 min, with the earlier gates green; seed 1 in the record; the tenth freeze opening by the owner's hand (`503b4e5`); test 5 is the owner's day on the HP by `stage8/HP-8a.md`, which Cowork reviews first. Earlier, 25 September 2026 — **Stage 8, the molt, is OPEN: ring 8a, the floor, opened today.** `stage8/spec.md` was approved by the owner with all fourteen decisions settled (the first slot `i8042`; the GPS rewrite postponed). The policy gate was re-checked by Cowork this morning: the help centre article is unchanged since 16 June 2026, the change is still paused, and `claude -p` still draws from the subscription. The owner applied the TRIALS.md label-width sentence by his own hand as a planned freeze opening, the project's **ninth** (`076d74b`); 7d's test 1 ran once straight after, green (`stage8/out/trials-sentence-test1.log`). `stage8/plan-8a.md` was approved at the plan gate with Cowork's six amendments (A1 the pet at every breath of a long wait; A2 `TCO_TMR` by the PCH datasheet's rule; A3 Esc's own port setup, both scancode sets, W = 3 s; A4 the no-evidence path on the HP; A5 one expectation per twin event; A6 Cowork's review of `loader.asm` before its freeze at item 16b) and all seventeen deviations accepted. **The model note:** CC on **Opus 5.5 at high effort** (spec decision 11). Item 0 is this record. Earlier — **Stage 7 ring 7d, the trials, is CLOSED, by the owner's word on the verdict — and with it every ring of Stage 7's order.** GermOS ran an N-of-1 crossover on its own human and kept the result on its own disk: three sittings on the HP Compaq Elite 8300's notebook, 240 cues, the choices row as text (A) against drawn boxes (B), the verdict computed in the guest by the rule pre-registered before the first click — **A stays** (B's median lower in 8 of 12 pairs, ten needed; misses A 4, B 0). One flash for the whole trial; no guest defect on the metal. The ring: 22 commits before the closure, four plan amendments, four pre-oracle defects fixed in the unfrozen guest (item 13), one freeze opening (item 13b, the project's eighth). **The model note:** CC on Fable 5.1 at medium effort for every item; Cowork on Fable 5.1 at medium for the spec, the plan review and the pre-oracle review, on Opus 5.5 at high effort for the rehearsal, the three sittings and the closure. README says closed. Next: Stage 8, the molt — fresh sessions for Cowork and CC, CC on Opus 5.5 from that kickoff. Earlier — **Stage 7 ring 7d: HP sitting 3 of the trial ran on the HP and PASSED, by the owner's word, and the trial's verdict is A.** A later boot of the same evening; no flash; one terminal, the chart only (`stage7/out/hp-sitting3.log`), no broker, no relay, no second address. The boot read `S7: notebook 184 notes`; `! trial` opened `trial: sitting 3 ABBA BAAB`; eighty cues to `trial: sitting 3 done` with two misses, then `trial: verdict A`. The table — `1 A 10 0 1564`, `2 B 10 0 1340`, `3 B 10 0 1403`, `4 A 10 1 1842`, `5 B 10 0 1542`, `6 A 10 0 1301`, `7 A 10 1 1278`, `8 B 10 0 1533`, `done`, `verdict A` — the same on the HP's panel, on the chart and from `trials.py --serial`. By the pre-registered rule over the three sittings: B's median lower in 8 of 12 pairs, ten needed; misses A 4, B 0; **A stays.** The guest, `trials.py --serial` on the three charts joined, and Cowork's count by hand agree. The verdict boot (25 September 2026, 00:16): `S7: notebook 277 notes`, the row at the prompt in layout A, `! trial` answered `trial concluded`. The arrow on the metal as in sittings 1 and 2. The owner's word on the verdict: passed. Next: the ring's closure — README, the closure record, the owner's push. Earlier — **Stage 7 ring 7d: HP sitting 2 of the trial ran on the HP and PASSED, by the owner's word.** A later boot of the same evening; no flash (the stick as sitting 1 left it); one terminal, the chart only (`stage7/out/hp-sitting2.log`), no broker, no relay, no second address. The boot read `S7: notebook 93 notes` (the owner's two and sitting 1's 91) and `S7: home 1 apps`; `! trial` opened `trial: sitting 2 BAAB ABBA`; eighty cues to `trial: sitting 2 done` with one miss. The table — `1 B 10 0 1784`, `2 A 10 0 1700`, `3 A 10 1 1632`, `4 B 10 0 1610`, `5 A 10 0 1614`, `6 B 10 0 1555`, `7 B 10 0 1432`, `8 A 10 0 1514` — the same on the HP's panel, on the chart and from `trials.py --serial`. Block 1's first cue took 2627 ms: the step ran straight from `! trial` into the clicking, and sitting 1's procedure finding did not recur. The arrow on the metal as in sitting 1. Next: HP sitting 3, by "Next action"; its `done` gives the verdict. Earlier — **Stage 7 ring 7d: HP sitting 1 of the trial ran on the HP Compaq Elite 8300 and PASSED, by the owner's word.** The ring's stick (`stage7/out/stick.img` as built, `BOOTX64.EFI` 45,056 bytes) flashed once by the owner's hand by `stage7/METAL.md` steps 1–3 (`cmp` silent, the partition `vfat`); one terminal, the chart only (`stage7/out/hp-sitting1.log`), no broker, no relay, no second address. The boot read `S7: notebook 2 notes` (the owner's `hello metal` and `Tell me about this machine`, both typed on the 7c days, no `trial` note) and `S7: home 1 apps`; `! trial` opened `trial: sitting 1 ABBA BAAB` with `trial A 1/8` on the strip; eighty cues to `trial: sitting 1 done` with one miss. The table — `1 A 10 0 2390`, `2 B 10 0 1777`, `3 B 10 0 1514`, `4 A 10 0 1780`, `5 B 10 0 1800`, `6 A 10 1 1579`, `7 A 10 0 1535`, `8 B 10 0 1529` — the same on the HP's panel, on the chart and from `trials.py --serial` (`no verdict: 1 done sitting(s), 3 needed`). The arrow on the metal: white on a black cell over a box, the box solid again behind it. One procedure finding, recorded and not fixed: block 1's first cue waited 196.5 s while the owner reported to Cowork after `! trial`; it does not decide pair 1. Next: HP sittings 2 and 3, one a session, by "Next action". Earlier — **Stage 7 ring 7d: test 5's rehearsal ran in the windowed twin, and the owner decided which record is the trial.** Before any click, the owner pre-registered that **the trial is three sittings on the HP's notebook**; the twin's sitting is the protocol rehearsal and is not trial data (spec-7d decision 5, amended the same day: the sitting number counts from each disk's own notebook, so a twin sitting plus two HP sittings would leave no notebook with three, no verdict in the guest and the block orders repeated). The rehearsal, on the item 13 binary (45,056 bytes, the stick rebuilt from the item 14 tree), one terminal, no broker, no relay: nineteen `S7:` lines on a blank disk, `! trial`, eighty cues, `trial: sitting 1 done`, the panel's table equal to `trials.py --disk`; the arrow drawn plain over the boxes (a black cell, the arrow white) and the box refilled solid behind it (the one check the gate cannot make: item 13's fix (1) passes). Its finding is the host's, not the guest's: the QEMU window on Hyprland showed only the left 80 of the 120 columns, so the right third — layout B's `Esc exit` box, columns 90–119 — was off screen; block 8 cue 9 took three misses and 104.7 s. The HP draws to a real 1920x1080 monitor and cannot show it; for later windowed runs, `-display gtk,zoom-to-fit=on`. The owner's words on the layouts: *clicking the blocked squares was a lot easier; in the text row I thought `Tab` and `app` were two separate items, and the same with `Esc` and `exit`.* Next: the three HP sittings, one a session, by "Next action". Earlier — **Stage 7 ring 7d, the trials, OPENED.** The machine moved to Omarchy (mlrig, dual boot) and every stage was regressed on it first: the Stage 0 gate, the 7c gate and the payload table green on the item 21 binary at commit `ebf5794` (the seventh freeze opening, `twin.py`'s xp parser against QEMU 11's eight-digit addresses, by the owner's hand). `stage7/spec-7d.md` was approved by the owner on 22 September 2026 with all seven decisions (the choices row, text against boxes; ten cues a block, eight blocks `ABBA BAAB` / `BAAB ABBA`, three sittings, ten of twelve with misses not worse; the cue is the label word; the verdict on the notebook; sitting 1 in the twin, 2–3 on the HP; Fable 5.1 at medium effort, decided at the kickoff; the GLASS.md section by the owner's hand). `stage7/plan-7d.md` was approved at the plan gate the same day with Cowork's four amendments (A1 blocking: the prefix `trial ` reserved on the notebook, refused at the prompt; A2 `trials.py` recomputes every block's median from its hits and demands equality; A3 the ±30 ms window is the spec's and CC never widens it; A4 the three Stage 7 gates once per commit) and all fourteen deviations accepted — among them the obs fields from `0x2E0` (DISK.md owns `0x2C0`–`0x2D0`), the `no mouse` refusal proven by a probe (q35 cannot drop the PS/2 mouse and keep the keyboard), the verdict over the first three `done` sittings with one sitting a boot. **The model for this ring: Fable 5.1 at medium effort.** Item 0 (this record, the plan's commit) is done; the items follow one commit each, exactly as the plan says: the document, the tool and the four tests red (items 1–6), the synthetic human played against a private binary and every number read from that run (item 7), the freeze of the four files (item 8), the GLASS.md section for the owner's hand (item 9, the session stops there), the guest code (items 10–11), the handover (item 12). Test 5 is Wajira's: one sitting a session, the verdict on the third closes the ring. Earlier — **Stage 7 ring 7c, the metal, is CLOSED, and with it STAGE 7 — METAL — IS CLOSED: Wajira ran test 5 on the HP Compaq Elite 8300 on 18 September 2026, all eight steps, and his word closes the ring and the stage.** With the item 21 binary (40,960 bytes) flashed by his hand: the eighth watched boot — eighteen lines to `S7: keyboard ready` in 0.634 s from `S7: alive` by the probe's stamps, then `? ping` answered over the home switch through the relay (*pong. I hear you, GermOS — the link is up and I'm ready when you are.*, `w 001`), `! install calculator` (`installed calculator`, `g 000/001`, `w 002`); the ninth, with the broker and the relay stopped — `S7: home 1 apps`, the arrow under the mouse with `pt` on the strip, and a click on `! calculator` launching it from the SATA disk with nothing on the wire: 4096, `w 000`, `io 000000/000000`. The disk carried GermOS's table from a blind boot on 15 September (a straight serial cable, nothing read), so every watched boot was the eighteen-line pattern with `S7: notebook N notes`, never the nineteen; the format path is proven by the table the 15th left. **Nine watched boots and seven flashes by the record**; two defects the twin could not show, both in the 82579LM (the read after `CTRL.RST`, item 16; TCTL's `MULR`, item 21), the second found through item 20's serial monitor in one boot. The five photographs of the 18th with their 1600-pixel copies, the serial log with the whole monitor dialogue, the sixth boot's chart, the HP's `lspci` and the 15th's serial test are in `history/`; `stage7/METAL.md` holds the flash block as it was run and the null-modem finding; CLAUDE.md the automounter gotcha; README says closed. The three Stage 7 gates green at the closure on the same binary. **The model note:** CC ran every item of ring 7c on Fable 5.1 at medium effort; Cowork was Fable 5.1 except for a stretch during the item 19 diagnosis (a fall-back to Opus 4.8, then Opus 5 at high effort briefly, then Fable 5.1 again — the DRV_LOAD misstep and its retraction in that stretch, the PCIM2PCI finding under Opus 5, confirmed under Fable); the item 21 diagnosis was CC on Fable 5.1 at medium effort through the monitor in one boot. **Next: the N-of-1 trials ring, per `stage7/spec.md`'s order, a fresh session for Cowork and for CC.** Earlier — **the cause of the transmit timeout is found and fixed (item 21). The HP's seventh watched boot, with the item 20 binary, stopped in the serial monitor after `? ping`, and a CC session drove it through `broker/probe.py`'s socket on `127.0.0.1:9995` in that one boot, no flash between the sixth boot and the fix (`stage7/out/metal.log` lines 128 to 3314; twenty-two resets, `q` never typed). Receive DMA was proven by three ARPs from mlrig (`RDH` 0 to 3); the descriptor and the frame in memory were as `e1k_send` wrote them; every cheap poke, the reset with `PHY_RST`, and seven fresh-reset variables changed nothing. The narrowing: on `t` the transmit FIFO's tail takes 16 bytes and freezes; a descriptor without `EOP` is fetched whole, every descriptor with `EOP` stalls at the hand-off to the transmitter. The cause: the 82579LM's TCTL resets to `0x3003f0f8` and `e1k_attach`'s absolute write of `0x0003f0fa` cleared `MULR` (bit 28) — bit 29 alone stalls, bit 28 alone sends, and TCTL `0x3003f0fa` with TARC1 `0x45000403` read `mon: t tdh 2 tdt 2 sta 0x01`, `TPT` 2, the HP's MAC in mlrig's neighbour table. Item 21: TCTL is written read-modify-write (the `CT` and `COLD` fields masked, `EN`, `PSP`, `CT`, `COLD` and `MULR` ORed in, every other bit at its reset default, as Linux's `e1000_configure_tx`), and TARC1 bit 28 is cleared, Linux's rule with `MULR` set. The twin cannot show the defect — QEMU's 82574L transmits with `MULR` clear (its TCTL reads `0x00000000` before the write and `0x1003f0fa` after, one private probe); the three gates green on the binary (40,960 bytes still); the payload table 1566 cases, 0 wrong; the stick rebuilt, to be flashed once; CLAUDE.md has the gotcha. Next: the owner powers the HP off, flashes, and runs the day again from `stage7/METAL.md` step 5 with probe.py in place of the chart, expecting `pong`.** Earlier — **the HP's sixth watched boot, with the item 19 binary, read `e1k: tdh 0 tdt 1 status 0x00080483 … fwsm 0x6001c04c sta 0x00 tdlen 128 tdbal 0x004ce000 tdbah 0x00000000 expect 0x00000000004ce000` — the ring is configured in the device exactly as written, item 19's read-back passed every register first time, and the lost-write branch is closed: every register we can name reads right and the 82579LM will not fetch one descriptor. Items 16 to 19 each cost the owner a flash and a boot for one question; item 20 ends that loop with the serial monitor: on the transmit timeout, after the `e1k:` line and the named error, the guest no longer halts but answers commands read from COM1 (`r`, `w`, `d`, `t`, `m`, `q`; every answer one `mon:` line), and `broker/probe.py` on mlrig does what the chart does and also listens on `127.0.0.1:9995` for one client, so a CC session asks the questions over the wire, many per boot, no flash between them. One reading the sixth boot's line already gives, for the monitor to check first: `status` bit 10 (PHYRA, PHY reset asserted) is set and bit 9 (LAN_INIT_DONE) clear — the twin's is the reverse — the PHY reset Linux issues and completes on this chip, in the list of what its reset and init do that we do not. No green run reaches the monitor: no `S7:` line changes, every frozen counter holds, `WIRE.md` untouched. Proven in the twin through probe.py's socket; the three gates green on the binary (40,960 bytes still); the payload table 1566 cases, 0 wrong; the stick rebuilt, to be flashed once more. Next: the owner flashes, boots with probe.py in place of the chart, types `? ping`; the monitor answers `mon: ready`; from then on a CC session drives the investigation over the socket with no flash until the fix is known.** Earlier — **Stage 7 ring 7c: the HP's fifth watched boot, with the item 18 binary, read `e1k: tdh 0 tdt 1 … txdctl 0x00400000 tarc0 0x0d800403 … fwsm 0x6001c04c sta 0x00` — item 18's bits are in (the 82579LM reads them back where QEMU's model masks them) and the descriptor is still never fetched. That is upstream of the MAC and the wire; only the descriptor engine's own registers can do it, and TDLEN, TDBAL and TDBAH had never been read back — a TDLEN of 0 in the device gives exactly this line. Linux waits on the ME for this chip exactly (`FLAG2_PCIM2PCI_ARBITER_WA`: the 82579 with FWSM `FW_VALID` set — every register write spins on FWSM bit 24 first, and TDT is read back). Item 19 does both: the `e1k:` line gains `tdlen`, `tdbal`, `tdbah` read from the device beside `expect` (the address we wrote), and every register write goes through `e1k_write` (the bounded wait) with the six ring registers read back and rewritten by `e1k_verify`, a named `ERR:` if one will not hold. QEMU has no ME, so the twin cannot show the defect; three private probes show the read-back, the wait's clear path (`waits 0`), the widened line and the named error; the three gates green on the binary (40,960 bytes still); the stick rebuilt and to be reflashed; the CLAUDE.md gotcha waits for the sixth boot.** Earlier — **the HP's fourth watched boot, with the item 17 binary, read `e1k: tdh 0 tdt 1 … txdctl 0x00000000 tarc0 0x00000403 … fwsm 0x6001c04c sta 0x00` before `ERR: nic transmit timed out` — the 82579LM never fetched the descriptor; item 18 sets the hardware bits Linux's `e1000_initialize_hw_bits_ich8lan` sets before this family transmits (CTRL_EXT 22, TXDCTL0/1 22, TARC0 26 on every e1000e; TARC0 23/24/27 and TARC1 24/26/28/30 on the PCH parts only, reserved on the 82574), in `e1k_attach` after the reset and before TCTL; the twin cannot show the defect, the read-back probe shows the writes land, the three gates are green on the binary (40,960 bytes still), the stick is rebuilt and is to be reflashed; the ME (FWSM FW_VALID) is the next candidate; the CLAUDE.md gotcha waits for the fifth boot.** Earlier — **the HP's second and third watched boots went all the way to the glass; test 5 steps 1 to 4 passed; step 5, `? ping`, stopped at `ERR: nic transmit timed out`; item 17 makes the timeout name the 82579LM's state.** With item 16 the chart (`stage7/out/metal.log`, 19:00:45 and 19:06:58) shows eighteen `S7:` lines in the twin's order on the disk the 15th formatted, `S7: nic 6c:3b:e5:3b:86:45`, `S7: link up`, `S7: glass core 2`, the `i8042:` pair, `S7: keyboard ready` — the glass at 1920x1080 on the monitor, a note (`hello metal`) kept across a power cycle (`S7: notebook 1 notes`); the photographs are `history/2026-09-17-ring7c-hello-metal.jpg` and `history/2026-09-17-ring7c-first-glass-on-metal.jpg`. Then `? ping` at 19:08:43 and, five seconds later, `ERR: nic transmit timed out`: the first frame, the ARP for `10.0.2.4`, sat in its legacy descriptor with `DD` never set — the rings page-aligned and below 4 GB, bus mastering set, the link up. Ring 7b's caveat, exactly: the twin's 82574L cannot show what the PCH's integrated LAN does with a descriptor. **Item 17 is one thing, no fix:** on the timeout path, before the halt, one `e1k:` line naming TDH, TDT, STATUS, CTRL, TCTL, TXDCTL0, TARC0, CTRL_EXT, FWSM, the descriptor's status byte and the ring's address, so the next boot says which half the defect is in (the reading is under item 17 and in `METAL.md` step 7); the numbers choose the fix, one item, next. The binary is 40,960 bytes (the section stepped up one page), the three Stage 7 gates green on it, the stick rebuilt. Earlier — **the HP's first watched boot stopped inside the e1000e's reset; item 16 fixes it, the stick is to be reflashed.** The chart (`stage7/out/metal.log`) showed twelve lines, `S7: alive` through `S7: home 0 apps` — AMI's GOP at 1920x1080 with `edid none`, four cores woken, the AHCI at port 0 on a 250 GB disk formatted with GermOS's table — then nothing: no `ERR:`, no exception, no repeat, the monitor black (expected before the glass core's first frame). Live Ubuntu on the same machine (`stage7/out/hp-lspci.log`) reads the MAC from the 82579LM and brings the link up at 1000 Mbps, so the NIC is healthy and the processor stopped in `e1k_attach` before the nic line. The defect: `CTRL.RST` written and `CTRL` read back in the next instruction; on the PCH's integrated LAN that read hangs the hardware with no fault (Intel's `ich8lan.c` says so and sleeps 20 ms). The twin's 82574L tolerates the read, so no gate could show it and none is written red; the fix is one `pit_wait` of 25 ms after the reset write, the binary 36,864 bytes still, the three Stage 7 gates green on it (item 16). Test 5 stays pending: flash the stick built at item 16 and run the day again by `stage7/METAL.md`. Earlier — **Stage 7 ring 7c, the metal, is GREEN PENDING THE ORACLE.** All four automated tests pass on `./stage7/test-7c.sh` (104 s, five boots plus two rehearsals, mock only): the stick parsed from the host — a protective MBR, both GPT headers and arrays, one EFI System Partition, `BOOTX64.EFI` read back byte for byte; the same binary booted from a copy of the stick over `qemu-xhci` + `usb-storage` with no `esp.img` on SATA at `-smp 8`, `4` and `2` — nineteen and eighteen lines, `S7: disk port 1`, `S7: edid none` with the highest mode on virtio-vga, the `i8042:` pair on every boot, the stick copy's tables unchanged; every stage re-proven in one run of two boots — typing, the note across the reboot, `? ping`, `! test app`, `! install echo` in `wire.py`'s twin, then with nothing on the wire the note back and a click on `! echo` launching it from the home partition; the argv checks, the relay's bind rule, the payload table (1563 cases, 0 wrong) and the flash's words and every device spelling denied to CC. Rings 7a and 7b on the same binary, the three ring 6 gates and Stages 0–5 on their own: all green. **One session, fifteen commits (items 0–14), one per item; tests red before code; no freeze opening; every probe on private copies, none committed.** The guest's changes: the EDID guard and the mode bound, the i8042 cold init, `PxCMD.SUD` under `CAP.SSS`; the tools: `stage7/mkstick.py`, the relay's grace close, `broker/chart.py`; the documents: `stage7/METAL.md`, this one, CLAUDE.md, README. Test 5 is Wajira's, on the HP, by `stage7/METAL.md` — the three commands under "Next action"; his word closes the ring and Stage 7. **The model note, for the owner's comparison:** ring 7c was implemented on **Fable 5.1 at medium effort**, the owner's decision in the spec; at the plan gate Cowork needed three required amendments (A1–A3) and four cheap ones (A4–A7), all adopted; one expectation corrected once during Part 1 (a click on a launch item types the launch line — ring 6c's own rule, now a gotcha); zero freeze openings; the pre-oracle review pending. Earlier — **Stage 7 ring 7c, the metal, opened.** `stage7/plan-7c.md` was approved at the plan gate on 15 September 2026 with Cowork's seven amendments, A1–A3 required and A4–A7 adopted as cheap (A1 `chart.py` opens the port non-blocking, sets termios with `CLOCAL`, then clears the flag — a three-wire null-modem cable never asserts DCD; A2 under `CAP.SSS` a port's `DET 0` right after `SUD` is given a second to leave 0 before it is passed, then ten seconds to reach 3 or a named halt; A3 the flash procedure checks for exactly one USB line by SIZE and MODEL, unmounts the stick's partitions with `udisksctl` before the write and powers it off after `sync`; A4 the bodyguard's widened `/dev` mention stops at a word boundary so `/devel` and `/devices` stay allowed; A5 the mode-loop bound mirrors every mode-only limit `surf_describe` enforces, `SURF_ROWS_MAX` included; A6 the `i8042:` pair is asserted on all three of test 2's boots; A7 METAL.md says what `nmcli` does to the connection and how to undo it) and all eleven deviations accepted. **The model for this ring: Fable 5.1 at medium effort, the owner's decision in the spec.** Item 0 (this record, the plan's commit) is done; the items follow one commit each, exactly as the plan says — the builder and the acceptance machinery first (the stick, the three boots over USB, every stage re-proven in the twin of the HP in one scripted run, the bodyguard extended), the freeze, then the EDID guard, the i8042 cold init, `PxCMD.SUD`, the relay's grace close, `chart.py`, `METAL.md`. Test 5 is Wajira's, on the HP; his word closes the ring and the stage. Earlier — **Stage 7 ring 7b, the wire, is CLOSED.** Wajira ran test 5 on 15 September 2026 with the real broker behind the relay on `127.0.0.1:9997`: a blank 64 MB disk; nineteen `S7:` lines in order with `S7: nic 6c:3b:e5:3b:86:45` then `S7: link up`; `? ping` answered over the e1000e through the relay ("pong. I hear you, GermOS. The link is up and I am ready for your next line."); `! make me a clock` written by the real backend, rehearsed in the wire twin, and running in its panel with its own choices row (`h 12/24 hour`, `d date on/off`, `Esc exit`, `Tab prompt`). The strip: `w 002 002941`, `g 000/001`, `err 000`, `io 002040/000676`. *"Save the screenshot and test 5 is passed."* — the owner's words. The screenshot is `history/2026-09-15-ring7b-clock-e1000e.png`. Cowork's pre-oracle review of the driver and the relay found zero defects. **The model note, for the owner's comparison:** ring 7b was implemented on **Fable 5.1 at high effort**, one session, thirteen commits plus 10b, one per item; at the plan gate Cowork needed no blocking amendment (A1–A5 adopted); one freeze opening, in the frozen checker, of ring 6b item 10b's class (a count written from arithmetic, not from a run); zero review defects; zero oracle defects. Next: **ring 7c, the metal**, a fresh session for Cowork and for CC, medium effort by the spec. Earlier — **ring 7b was green pending the oracle.** All four automated tests pass on `./stage7/test-7b.sh` (314 s, ten boots plus two rehearsals, mock only): nineteen `S7:` lines on an e1000e carrying the HP's MAC with `S7: link up`, eighteen on the same disk, the e1000e preferred beside a virtio-net, the link taken down through the monitor ending in `ERR: nic link did not come up within 10 s` and a halt; `? ping`, a note and `? hello` through `broker/relay.py` on 9997 to the mock at `-smp 2`, `4` and `8` with the relay's log agreeing with the record and the strip's wire counters; the cage — both argv checks, the relay's bind rule on the host, a mock-down run ending in a console message, `! test app` and `! install echo` through the relay with nineteen-line rehearsal logs in the twin, the launch with nothing on the wire. Ring 7a's gate on the same binary and the three ring 6 gates and Stages 0–5 on their own: all green. **One session, twelve commits plus one (item 10b, the project's sixth freeze opening, by the owner's hand: a count in the frozen checker written from arithmetic — ring 6b item 10b's class again); tests red before code; the driver worked on the first probe.** Test 5 is Wajira's, the three commands under "Next action". **The model note, for the owner's comparison:** ring 7b was implemented on **Fable 5.1 at high effort**; at the plan gate Cowork needed no blocking amendment (A1–A5 adopted). Earlier — **Stage 7 ring 7b opened.** `stage7/plan-7b.md` was approved at the plan gate on 15 September 2026 with Cowork's five amendments, none blocking (A1 the relay sets `SO_REUSEADDR` and flushes each log line as the connection ends; A2 its teardown never raises, and a RST or a FIN on a refused broker are both "no answer" by UMBILICAL.md; A3 the relay's bind battery is three fixed addresses, no hostname lookup; A4 `e1k_poll` honours a received descriptor's errors byte; A5 the ports as this ring settled them carried to ring 7c — the relay on 9997 in the twin, `python3 broker/relay.py` with no flags on the HP's day, the spec's 7c command corrected at the 7c gate) and all eleven deviations accepted. **The model for this ring: Fable 5.1 at high effort, the owner's decision in the spec.** Item 0 (this record, the plan's commit) is done; the items follow one commit each, exactly as the plan says. Earlier — **Stage 7 ring 7a, the disk, is CLOSED.** Wajira ran test 5 with the real broker on 9 September 2026: `S7: gpt written` then `S7: disk port 1 131072 notes 2048 home 34816` on a 64 MB SATA disk; `? Hi there.` answered over the wire (`w 001 005531`); `! install calculator` built by the real backend and rehearsed in the twin on a SATA disk of its own; a sum; then a reboot with no broker — `S7: home 2 apps` (echo from the gate's disk beside it), `! calculator` launched from the home partition with `w 000` and `io 000000/000000`. *Everything ran as expected.* The screenshots are `history/2026-09-09-ring7a-hi-there-sata.png` and `history/2026-09-09-ring7a-calculator-from-sata.png`. One trap found at the oracle, not a defect: `truncate -s 64M` on a file already 64 MB changes nothing, so the run started on the gate's disk (its note `last`, its echo) — remove the file first for a blank disk; the command below says so. Cowork's pre-oracle review of the AHCI driver, the selection rule and the GPT code found zero defects. **The model note, for the owner's comparison:** ring 7a was implemented on **Fable 5.1 at high effort**, one session, twelve commits, one per item; at the plan gate Cowork needed one blocking amendment (A1, the port selection rule — the twin's boot image sits on AHCI port 0 and the plan would have formatted it) and three others; no freeze opening; zero review defects; zero oracle defects. Next: **ring 7b, the wire** (e1000e, the relay), a fresh session for Cowork and for CC. Earlier — **Stage 7 — Metal — is OPEN, and ring
7a, the disk, opened today.** `stage7/spec.md` was approved by the owner
on 9 September 2026 (all recommendations taken, decision 5 amended: the
HP plugs into the home switch; the policy gate re-checked the same day —
`claude -p` still draws from the subscription, no API keys). Patient one
is the **HP Compaq Elite 8300 SFF** (Q77 AHCI SATA, Intel 82579LM, PS/2
keyboard and mouse, COM A, four cores), not the Lenovo the earlier notes
named. Three rings: **7a the disk** (AHCI, one SATA disk with a GPT the
guest writes, notes and home as two partitions, the frozen formats moved
inside unchanged), **7b the wire** (e1000e, the cage becoming the home
switch through a relay), **7c the metal** (the stick, the flash by the
owner's hand, every stage re-proven on the HP). Ring 7a's plan,
`stage7/plan-7a.md`, was approved at the plan gate with Cowork's four
amendments (A1 the port-selection rule — a GermOS table wins, else a blank
disk is formatted, else a named error and nothing is ever formatted over;
A2 the twin's SATA read never raises; A3 `broker/metal.py` freezes at item
10, after nine of nine through it; A4 the BSP's APIC mode recorded at item
1) and all eleven deviations accepted bar the two the amendments withdraw.
**The model for this ring: Fable 5.1 at high effort, the owner's decision.**
**Ring 7a is green pending the oracle**: all four automated tests pass at
`-smp 2`, `4` and `8` (item 10, the same day) — a blank SATA disk
partitioned by the guest with the table byte-identical to DISK.md's, two
notes across a reboot on the notes partition, ring 6b's whole store test
on the home partition with the twin formatting a SATA disk of its own; the
foreign table refused by name and never written; Stages 0–5 and the three
ring 6 gates green on their own binaries. One session, one commit per
item, tests red before code, no freeze opening; two defects of the first
driver draft fixed before any probe passed (an address table in data, a
clobbered loop register); the plan's A1 wording of "esp.img byte-identical"
replaced by what the guest must never do to it, once OVMF's NvVars write
was measured at item 1. Test 5 is Wajira's, the two commands under "Next
action". Earlier — **Stage 6 ring 6c, the pointer, is
CLOSED — and with it STAGE 6.** Wajira ran test 5 twice with the real
broker. The first run, on the morning of 5 September: the arrow appeared
on the first move, `! calculator` launched from disk by a click, clicks
in its panel did nothing, `= result`, `c clear`, `Tab prompt`, `Tab app`
and `Esc exit` did what their keys do — and he found the defect the gate
had missed: the arrow left fragments along the bottom edge at 1080
(fixed as item 12c, below). The second run, after the fix: every edge and
corner swept clean, `! calculator` launched by a click at the very bottom
of the window, the sums done, the arrow parked in the bottom-right
corner. *All above steps were functional as expected.* The screenshots
are `history/2026-09-05-ring6c-hello-cursor.png` (the first run — "Hello
cursor. This GUI is unfamiliar. :-)") and
`history/2026-09-05-ring6c-corner-calculator.png` (the second — the arrow
in the corner, `pk 9999` saturated, "Hello intuitive GUI!"). All four
automated tests pass at `-smp 2` and `-smp 8`: the PS/2 mouse on the i8042 —
configured for the first time — speaks in three-byte packets into a ring of
its own; the glass core draws a one-cell arrow last in every frame from the
position the interrupt handler keeps in the obs page; pointer input-to-photon
is `pt` on the strip, beside the packets and the clicks, from the first
packet on (3–16 ms measured, one frame slot at worst); a click on a
choices-row item does what its key does — `? ask` types the marker, `!
echo` launches from disk on an empty line, an app's key reaches it, Esc and
Tab move as the keys do; the point app's `point(row, col, button)` draws the
cell it was given, and every four-callback app is clicked on harmlessly.
Stages 0–5, ring 6a and ring 6b stay green on the same binary: a mouse that
never moves leaves the machine ring 6a's to the line and to the pixel.
**Test 5 was Wajira's, and his word closed the ring and the stage on
5 September 2026.** **The model note, for the owner's comparison:** ring 6c was
implemented on **Fable 5.1 at high effort**, one session, one commit per
item, tests red before code; at the plan gate Cowork needed no blocking
change to the design (A1 an expected-green line, A2 no count a literal, A3
the empty-line rule), and the freeze was opened once for a misordered read
in the checker's own screen D (item 11b); Cowork's pre-oracle review found one defect — loop state in R12–R15 across a call into grown code — fixed as item 12b; the oracle's first run found the arrow leaving ghosts along the bottom edge (a mode is not a whole number of cells) — fixed as item 12c with the pointer clamped to the console's cells and row R−1 made the choices row's margin, the fifth freeze opening by the owner's hand. The ring's section is below the
ring 6b build. Earlier — **Stage 6 ring 6b, the store of
plans, is CLOSED.** Wajira ran test 5 with the real broker:
`! install calculator` was built by the real backend from
`plans/calculator.md` and rehearsed against the plan's five tests in one
72-second exchange (`w 001 071881` on the strip); `installed calculator`
with the plan's choices `= result` and `c clear` on the row; a sum done.
Then a reboot with no broker: `S6: home 2 apps` (the gate's echo fixture
shares `stage6/out/home.img` with the oracle), `! calculator` on the
choices row, and the launch from disk with `wire_conns` 0 and `io
000000/000000`. *It worked as expected.* The screenshots are
`history/2026-09-03-ring6b-calculator-installed.png` and
`history/2026-09-03-ring6b-calculator-offline-launch.png`. All four
automated tests pass at `-smp 2` and `-smp 8`: an app is a plan file,
grown at install time, rehearsed in the twin against the plan's own
five-verb tests on top of the nine safety criteria, kept on a second
disk with its SHA-256, launched after a reboot with no broker and
nothing on the wire, undone one step. **The model note, for the owner's
comparison:** ring 6b was implemented on **Fable 5.1 at medium effort**
and passed its oracle first time; at the plan gate Cowork needed one
blocking amendment (fixtures must draw at `init` or the frozen twin's
criterion 5 fails them), and the freeze was opened once for a miscount
in the plan's own test arithmetic (item 10b). One session, one commit per
item, tests red before code. Ring 6b's section is below the ring 6a
build. Earlier — **Stage 6 ring 6a, the glass, is CLOSED.** Wajira ran test 5 with the real broker: `! make me a clock`
was grown by Claude against the ABI 2 contract, rehearsed in the twin,
and ticked in its own panel while he typed a note beside it and the
strip's numbers moved — with two choices Claude declared unasked on the
choices row. *He is happy.* The screenshot is
`history/2026-09-02-ring6a-clock-in-panel.png`. All four automated tests
pass at `-smp 2` and `-smp 8`: the screen has one owner (a glass core on the first AP
compositing four surfaces at sixty frames a second), the machine tells
the truth about itself (an obs page every counter is written into by the
thing doing the work, and an obs strip the harness reads back cell by
cell against that page), and the conversation stays alive while an app
runs (ABI 2: four callbacks stepped by the main loop, Tab moving the keys
between the app and the prompt). Built in one session on Fable 5.1 at
high effort from the plan approved with Cowork's four amendments, one
commit per item, tests red before code; the one stop (a two-line defect
in the frozen twin, found at the first app rehearsal) was fixed by the
owner's own hand as item 12b. Test 5 is Wajira's: `! make me a clock` in
its own panel, a note typed beside it, the strip moving, Esc. The spec
was approved on 1 September with all eight recommendations taken
(Fable 5.1 at high effort implements; the screen mode is the display's
EDID-preferred one, 1440x1440 in the twin); the policy gate was
re-checked then: `claude -p` still draws from the subscription, no API
keys, next re-check at Stage 7. Earlier — **Stage 5 CLOSED.** Wajira ran test 5
with the real broker: he typed `! make me a clock` at the GermOS prompt;
Claude wrote NASM for a flat binary against GERMLINE.md's ABI; the broker
assembled it, **rehearsed it in a headless boot of the same image**, cached
it in the germline and delivered it — and a clock ticked on the machine's
own screen, with the date and a `GermOS clock - Esc to exit` line nobody
asked for. *"Yay!"* — the done-when, in the owner's word. The loop the
project exists for is closed: English in, machine code back, verified in
the twin, then run. Both oracle screenshots are in `history/`. Cowork's
Stage 5 review preceded the run — the full guest diff, the two frozen
broker files and the unfrozen backend — and found zero defects. Built on
Fable 5 at high effort, one commit per numbered item, the plan gate
holding until the owner approved; the automated gate spoke only to the
mock and spent no token; the one stop on the way (QEMU's image lock in
the frozen rehearsal) was fixed by the owner's own hand as item 8b.
Earlier the same day: Stage 4 closed at its test 5, and the project was
named **GermOS** and **published** (`github.com/IndyWH/germos`, MIT). Six
stage closures in two days from an empty folder. Next: the Stage 6 spec.

---

## Where we are

| | |
|---|---|
| Stage | **8 — The molt — ring 8d, the disk, opened 10 December 2026**: `stage8/spec-8d.md` approved by the owner (all twelve decisions as recommended), `stage8/plan-8d.md` approved by the orchestrator (the owner's ruling 2) after six reviews, with amendments B1 to B7; W1 to W7 wait for the owner at item 4's stop. Earlier — **ring 8c, the witness, opened 29 November 2026, CLOSED 30 November 2026 by the orchestrator's closing word (the owner's ruling of 29 November 2026; no HP day needed)**, after test 5's `witness: agree i8042 dd052b56e8cee593`. Next: ring 8d, whose spec waits for the owner. Earlier — ring 8c opened: `stage8/spec-8c.md` approved by the owner; `stage8/plan-8c.md` approved by the orchestrator (the owner's ruling 2) after two reviews, with amendments A1–A6. Earlier — **ring 8b, the first molt, opened 8 November 2026, CLOSED 9 November 2026 by the owner's word**: `stage8/plan-8b.md` approved at the plan gate with Cowork's five amendments (A1–A5), all fifteen deviations accepted, the owner's rulings A–E and six answers recorded in it. Earlier — **ring 8t, trial two, opened 28 September 2026, CLOSED 8 November 2026 by the owner's word (verdict B)**, inserted after ring 8a and before ring 8b (`trials/spec-trial2.md`, approved 27 September 2026 at `beef2da`, with Amendment 1 of 28 September 2026; `trials/plan-8t.md` approved at the plan gate with Cowork's five amendments A1–A5). Earlier — **ring 8a, the floor, opened 25 September 2026, CLOSED 28 September 2026.** `stage8/spec.md` approved by the owner with all fourteen decisions settled (rings 8a–8g; the first slot `i8042`); `stage8/plan-8a.md` approved at the plan gate with Cowork's six amendments (A1–A6) and all seventeen deviations accepted. Stage 7 closed with ring 7d on 25 September 2026 (rings 7a–7d closed 9, 15, 18 and 25 September); Stages 0–6 closed |
| Status | **Ring 8d: OPEN — items 1 to 17 done (10–11 December 2026); the freeze applied (`ba0301d`) and the three openings in (`85ff31b`). Item 17, the loader opening, is proposed in `stage8/out/probe8d/item17/` and STOPS for the reviewer at disassembly level, the owner's word on the reviewed diff, and the orchestrator's apply** (in a scratch tree: `8d test 3: PASS (1824 s)` on a draft, ring 8a's whole gate green, `8c test 1: PASS (72 s)`). **Next: item 18, after the apply.** Earlier: **Ring 8d: OPEN — items 1 to 16 done (10–11 December 2026). Item 16, the freeze proposal, STOPS for the reviewer, the owner's hand on the three openings, and the orchestrator's apply** (`stage8/out/probe8d/freeze/freeze-8d.md`; rulings A and B carried out first). **Next: item 17, the loader opening.** Earlier: **Ring 8d: OPEN — items 1 to 6 done (10 December 2026); item 5 last, after the owner's later word (no Linux errand, two HP sittings).** Earlier: **Ring 8d: OPEN — items 1, 2, 3, 3b and 4 done (10 December 2026). Item 4, probe C, STOPS for the orchestrator and the owner: W1 to W7, the W2 errand, item 3's margin M, item 2's wait measure, item 3b's stale notes and item 4's own findings wait for his word.** The frozen readers take both draft sections (8a, 8b and 8c test 1 green in a scratch tree); no frozen checker from ring 7a on conflicts with W7 (c); W4's unapplied diff is `stage8/out/checkwitness-w4.diff`, tests 1 to 3 green with it before and after a draft seed 4; the hook gives every new shape its expected verdict. Earlier: **Ring 8d: OPEN — items 1 to 3 run (10 December 2026). Item 3, probe B, STOPPED FOR THE OWNER: the margin M is under 15 s (at most 12.1 s; the Q77's watchdog resets about 15 s after the last pet). Steps 6 to 9 of item 3 wait for his word.** Item 2, probe A: the work per command repeats exactly, so W3 does not arise. Earlier: **Ring 8d: OPEN — item 1 done (10 December 2026): the machine on the stock kernel.** Every tool present, the ports round-trip, every `out/` folder there, all four seeds agree under both NASM 3.02 builds, and `8c gate: PASS (tests 1 2 3 4)` whole and alone in 7,152 s. **Next: item 2, probe A, the disk counts.** Earlier: **Ring 8c: CLOSED 30 November 2026 (item 17, the closure).** The regrown part, its provenance and the grow's lines force-added into `history/`; the measured tokens and minutes under the witness record's fence; README's story-table row. STOPPED for the launcher (the force-added files). **Next: ring 8d's spec, which waits for the owner.** Earlier: **Ring 8c: item 16, test 5, done (30 November 2026): the real witness run, `witness: agree i8042 dd052b56e8cee593`, exit 0, two real calls; the record's first line written. STOPPED for the launcher (the record line and the force-added log). Next: item 17, the closure, after the closing word.** Earlier: **Ring 8c: GREEN PENDING THE ORACLE — items 1, 2a, 2b and 3 to 15 done (29–30 November 2026), 14b included. Item 15: `./stage8/test-8c.sh` whole and alone, `8c test 1: PASS (71 s)`, `8c test 2: PASS (576 s)`, `8c test 3: PASS (711 s)`, `8c test 4: PASS (5796 s)` with `8b gate: PASS (tests 1 2 3 4)` inside it, `8c gate: PASS (tests 1 2 3 4)`, 119 min; CLAUDE.md gained the gate's line. STOPPED for the launcher (CLAUDE.md changed) and the reviewer's green-pending-the-oracle review. Next: item 16, test 5, the real witness run.** Earlier: **Ring 8c: OPEN — items 1, 2a, 2b and 3 to 14 done (29–30 November 2026); the freeze applied by the orchestrator. Item 14: the take gate in `stage8/hp-day.py`; `8c test 4: PASS (5796 s)` with `8b gate: PASS` inside it, and `8c gate: PASS (tests 1 2 3)`. STOPPED for the orchestrator's and the reviewer's review of `stage8/hp-day.py` (a watched tool). Next: item 15, the whole gate and the paperwork.** Earlier: item 13: the regrow, the lines and A9; `8c test 1: PASS (72 s)`, `8c test 2: PASS (576 s)`, `8c test 3: PASS (711 s)`. STOPPED for the orchestrator's review of `broker/claude_backend.py` (A9, a watched tool). Next: item 14, the take gate in `stage8/hp-day.py`.** Earlier: item 11, the freeze proposal (`stage8/out/probe8c/freeze/freeze-8c.md`). Item 10 ran the draft: tests 1 to 3 passed against it, and test 4's take cases exited 0. **Next: the freeze applied, then item 12.** Earlier: Item 2b ran after the owner's guard decision (Kiln's disk guard option A): Stages 0 to 6, nine gates, all green, times within a few seconds of Ubuntu's. **Next: item 10.** Earlier: item 9 wrote test 4, red as planned. Item 8 wrote test 3 (`checkwitness.py --planted`), the planted parts (a) to (g), red as the plan says on the missing `broker/witness.py`. **Next: item 9.** Earlier: item 7 wrote test 2 and the stub's text and json forms, red on the missing witness. Item 6 wrote the gate `stage8/test-8c.sh` (executable) and `stage8/checkwitness.py` (not executable) with test 1, which is red as the plan says until item 12: the documents part passes, and all ten refusal cases and the budget case fail only on the missing `broker/witness.py`. **Next: the launcher's stop on the new executable file, then item 7.** Earlier: item 5 wrote `stage8/WITNESS.md` (finding 9 as the owner chose; the block's generator is item 3's draft, both A1 corpus hashes reproduced) and `stage8/witness-record.md`, an empty fence. **Next: the launcher's stop on the record, then item 6.** Earlier: item 4 put the backend's json form in (`claude_backend.py`, `molt.py`, both watched) and made the ring's first real call: it signed in, 2 tokens in, 4 out, 1,765 cache-write. No ring 8c test exists yet. **Next: the orchestrator's review of the two HP-day tools item 4 changed, then item 5.** The owner's word on finding 9 is in. Earlier: **item 1 done (29 November 2026).** The toolchain on Kiln recorded, the ports 9997–9999 round-trip, every `out/` folder made, and all four seeds rebuild and agree under the system NASM 3.02 (ruling R1). Earlier: **Ring 8b: CLOSED 9 November 2026, by the owner's word — test 5 on the HP passed: `i8042 live dd052b56e8cee593`, `boots 3/3`, `disagreements 0 probation 3/3`** (the record is under ring 8b's closure section). **Next: ring 8c, the witness.** Earlier: **Ring 8b: OPEN — item 0 done (8 November 2026).** The plan is committed; no ring 8b test exists yet; every earlier gate is as tonight's run left it (`./trials/test-trial2.sh`, `8t gate: PASS` at 18:35 on Ubuntu 26.10, 8a, 7d, 7c, 7b and 7a inside it). Earlier: **Ring 8t: CLOSED 8 November 2026, by the owner's word — test 5 on the HP passed: four sittings, `verdict B 77`, and the verdict boot draws the choices row as boxes** (the record is under ring 8t's closure section; sitting 1's chart lost, the verdict panel's photograph in its place). **Next: ring 8b.** Earlier: **Ring 8t: GREEN PENDING THE ORACLE — items 0–14 done** (29 September 2026). Item 14 wrote `trials/HP-8t.md`, the owner's days, for Cowork's review. **Next: test 5, the owner's four sittings on the HP.** Earlier: items 0–13 — all four tests green, seed 2 in the record. Item 13: seed 2 (`93d5f85`, 61,440 bytes, `c221feca2508f7b6…`; `parts.py --seed` exit 0, all three seeds agree), CLAUDE.md and README brought up to ring 8t, the gate whole again with seed 2 in the record (the run of 10:59, 65.8 min, `8t gate: PASS`), and Stages 0–5 and the three ring 6 gates green on their own binaries. Earlier: item 12's run of 09:51, 65.9 min, `8t gate: PASS`, with ring 8a's whole gate — 7d, 7c, 7b and 7a inside it — green on this binary in test 4. Item 12 added Amendment 1 and the replay rule; item 11 the sitting (61,440 bytes, byte-identical to item 8's draft). The GLASS.md section is in by the owner's hand (`877fd53`); the acceptance machinery FROZEN at item 9. **Tests 1 and 4 green** (test 4 with ring 8a's whole gate inside it, 7d, 7c, 7b and 7a within that); **tests 2 and 3 red by design on seed 1's missing `trial2:` lines** (green on item 8's private draft). The gate whole: 45.8 min (`trials/out/gate-8t.log`, the run of 01:05). Item 9 froze the four files. Item 8 was the probe. Item 7 wrote `checktrials2.py --cage` and test 4. Item 6 wrote `checktrials2.py --sittings` (test 3). Item 5 wrote `checktrials2.py --rows` (test 2). Item 4 wrote `trials/test-trial2.sh` and `trials/checktrials2.py --document`; item 3 `trials/trials2.py`; item 2 `trials/TRIALS2.md`. Item 1 measured the host's read mid-boot, FLUSH CACHE EXT on the twin, the walks at 0, 355 and 1,250 notes, the hook on `trials/out/`, and the HP's history as notes with every chart checkpoint met (section below). Every earlier gate green on its own binary as ring 8a closed; **Next: Cowork reviews `trials/HP-8t.md`; then test 5 on the HP; his word closes the ring.** Earlier: **Ring 8a: CLOSED 28 September 2026, by the owner's word — test 5 on the HP passed** (the day and its findings under ring 8a's closure section). **Next: ring 8t, trial two, by `trials/spec-trial2.md`.** Earlier: **Ring 8a: GREEN PENDING THE ORACLE — items 0–17 done (27 September 2026).** Item 17: seed 1 recorded (`fc64a07`, 57,344 bytes, `9e81c7b5d24ac363…`; `parts.py --seed` exit 0), `stage8/HP-8a.md` written, `CLAUDE.md` and `README.md` brought up to ring 8a; the gate whole ALL FOUR TESTS GREEN (43.0 min, alone, on `503b4e5` with seed 1 in the record); the tenth freeze opening by the owner's hand (`503b4e5`, `parts.py`'s `current_seed` check); Stages 0–5 and the three ring 6 gates green on their own binaries. **Next: test 5, the owner's day on the HP by `stage8/HP-8a.md`; his word closes the ring.** Earlier: **item 16b (27 September 2026): `stage8/loader.asm` FROZEN, and the ring's gate ALL FOUR TESTS GREEN on it** (`./stage8/test-8a.sh`, 42.9 min; the payload table 2064 cases, 0 wrong; ring 7d's gate with 7c, 7b and 7a green inside test 4). Before it, Cowork's A6 review of the loader: no defects; one change by the owner's decision at the review (the TCO found and halted before the known answer), as a further item 16 commit with the gate re-run. Earlier: item 16 (27 September 2026): the watchdog, the pet, the health mark, the recovery rules, Esc and the blame line**, with Cowork's four points from its review of the draft and item 15 built in (RCBA off → `tco locked`; the owner's decision: the timer halted at step 2 on every boot with a molt note; `F0 01` not an Esc make; `dma_pages` refused before the sum). 57,344 bytes. The gate whole: **tests 1–3 PASS** (test 3 in 851.9 s), test 4 red on its nine `loader.asm` refusals alone with the stage7 gates green inside it; ten private probes ok, among them hang and fault at `-smp 2` and `8`. The question item 16 left open (a boot whose known answer fails never reached step 2's halt) was answered at the A6 review. Earlier: **item 15 (27 September 2026): the slot, ABI 3, the part frame, the home names, the notes, the words and shadow**, the draft rebased onto item 14's layout with Cowork's three placement points; 57,344 bytes. The private probe: good shadowed to its threshold with 0 disagreements, taken, live at `-smp 2`, `4` and `8`, `parts.py --disk` agreeing (218.4 s). The gate whole: tests 1 and 2 PASS (test 2 in 425.8 s); test 3 red by design at G2's awaited health mark, L already green; test 4 red on its nine `loader.asm` refusals alone, the stage7 gates green inside it. Earlier: **item 14 (27 September 2026): the loader moved into `stage8/loader.asm`, `.text` read-only with CR0.WP on every core**; a write into `.text` from the main loop and from the glass core each faults at its own store; `checkmolt.py --document` exit 0 and test 2 green on this binary (425.7 s). Earlier: **items 0–13 done; the acceptance machinery FROZEN at item 13 (27 September 2026)**, after the owner's amendment to PARTS.md on Cowork's review of item 12 (`c4a6111`). Tests 1 and 2 PASS; test 3 red by design until item 16 (green on the private draft, 851.8 s); test 4 red on its nine `loader.asm` refusals alone until 16b, the payload table 2046 cases, 0 wrong. Earlier: **tests 1 and 2 PASS** (item 9, 27 September 2026: `stage8/test-8a.sh` with the log, `checkmolt.py --document` and `--seven`; test 2 on ring 7d's binary through D3's seams, 426 s, no `S8:`, `part:` or `molt:` line in twelve captures; tests 3 and 4 not yet written; items 0 to 8: the plan's commit; Stage 8 opened on ring 7d's source, the build byte-identical to ring 7d's, and D3's seams proven by a run - every 7c and 7d entry point returns 0 on the stage8 build with nothing escaping to `stage7/out/`; item 2: D1 measured - the ICH9 TCO resets the twin at 2 × `TCO_TMR` × 0.6 s as the 7-series datasheet says, `TCO_TMR` 25 for 30 s, `SECOND_TO_STS` survives the reset, so the one twin path is the watchdog's; item 3: D2 - `-icount shift=0` repeats exactly at `-smp 4`, not quite at 2, `auto` never; D4 - `qemu_argv` passes `check_argv_7c` unchanged, Esc arrives as `0x01`/`0x81` with no repeats and the checker's hold is 5,000 ms, keys match the byte rule, packets equal moves at any pace from 1 ms, the identity `cpu 000306a9 pci 8086:2918:02`; the hook allows every ring 8a shape, and allows removing a whole directory of frozen files, a finding for the owner, whose decision of 25 September 2026 adds a directory rule at item 13; item 4: `stage8/PARTS.md` written, its worked examples reproduced from its own Python block, 0 wrong, then Cowork's amendment on what ABI 3's services refuse; item 5: the five fixtures, each header valid by PARTS.md, and their byte entries matching the generic event for event on the host; item 6: `stage8/SEED.md` and `stage8/seed-record.md`, seed 0 `bbf80635…b28cd5` from a clean rebuild of `bd613b3`, the worked example reproduced from SEED.md's own block, 0 wrong; item 7: `stage8/parts.py`, both documents' blocks exec'd and checked against their prose, PARTS.md's fixtures section filled from the `.bin`s, `--example` green and 27 one-change copies of the documents refused, `--disk` and `--serial` printing the same table, `--seed` rebuilding seed 0 and naming the build seed 0; item 8: `broker/molt.py`, unfrozen, serving each fixture's frame as `parts.fixture_frame` byte for byte, refusing other slots and malformed bodies, `wire.Wire`'s answers to everything else, and the record carrying the identity, `parts.molt_key` and the frame, 73 checks with no boot). Every earlier gate green on its own binary, as ring 7d closed. **Nine freeze openings on the record** (by the owner's count of 28 September 2026) — the ninth the TRIALS.md label-width sentence, by the owner's hand, 25 September 2026 (`076d74b`), 7d's test 1 green once after it. Earlier — **Ring 7d: all four automated tests PASS** (`./stage7/test-7d.sh`, 21 min, the log's item 11 run; items 0–13 committed, one per item, item 13 the four fixes of Cowork's pre-oracle review, the section appended by the owner's hand at item 9) — **test 5: the rehearsal ran in the windowed twin on 24 September 2026 (not trial data, by the owner's pre-registration); the trial is three sittings on the HP's notebook, one a session, the verdict on the third closes the ring. HP sittings 1, 2 and 3 PASSED on 24 September 2026 (the owner's word on each; one, one and two misses); the verdict A — B's median lower in 8 of 12 pairs, ten needed; misses A 4, B 0 — the owner's word on it 25 September 2026; the verdict boot answered `trial concluded`. Ring 7d CLOSED 25 September 2026, by the owner's word.** Ring 7c: all five tests PASS (18 September). Rings 7b and 7a: all five PASS. Stages 0–5 and the three ring 6 gates green on their own binaries |
| Repo | **From 29 November 2026 (ORCHESTRATION.md):** the builder works in its own copy, `/home/germos/germos` (branch `main`), as the account `germos`. Its commits move only as bundle files into the orchestrator's copy, the only one that pushes. Earlier: `/home/indy/Projects/germos` (branch `main`) on Ubuntu 26.10, a fresh clone from GitHub (8 November 2026); earlier `/home/indy/Work/germos` on Omarchy from 22 September 2026, gone with the wiped drive, and `/home/indy/Projects/ai-os` on Ubuntu before that — **public since 1 September 2026 at `github.com/IndyWH/germos`, MIT licence** (commit `beef02e`) |
| Machine | mlrig, **Kiln Linux** (CachyOS-based) on **CachyOS's stock kernel, `linux-cachyos` 7.3.8-1 (`uname -r` 7.3.8-1-cachyos), from 9 December 2026**, when Kiln's own kernel was retired; checked as germos at ring 8d item 1 (10 December 2026). Earlier, from 29 November 2026: Kiln's own kernel, 7.3.6-3-cachyos-kiln. The builder runs as `germos` in a sealed unit: no sudo, no devices (no KVM, so every gate is TCG, as it already was), no LAN, loopback for the cages. Earlier: mlrig, **Ubuntu 26.10** (by 8 November 2026; the Omarchy drive wiped, its `trials/out/` with it), 32 logical CPUs. Earlier: Omarchy (Arch Linux, kernel 7.2.5-3-omarchy), dual boot on the Crucial P2, from 22 September 2026; native Ubuntu 26.04 before |
| Toolchain | **Kiln on the stock kernel, 10 December 2026, as germos** (`stage8/out/toolchain-8d.log`, ring 8d item 1): QEMU 11.1.4, which accepts `-plugin` (a minimal TCG plugin built by gcc against `/usr/include/qemu-plugin.h` loaded and ran); OVMF the same link and file, 4,194,304 bytes; OpenBSD netcat 1.239 with `-N`; xxd 2026-06-16; the `claude` CLI 2.1.332, whose `--help` lists `--effort <level>` (low, medium, high, xhigh, max); **both NASM 3.02 builds**, the system's (`/usr/bin/nasm`, ruling R1) and the private one (`stage8/out/toolchain/nasm-3.02/bin/nasm`, its source tarball matching the pin); mtools 4.0.50; Python 3.14.10; gcc 16.2.1; GNU `timeout` 9.12 giving 124; GNU Make 4.4.1, xz 5.8.5, curl 8.23.0, git 2.56.1, GNU tar 1.35. Earlier: **Kiln, 29 November 2026, as germos** (`stage8/out/toolchain-8c.log`, ring 8c item 1): QEMU 11.1.3; OVMF at `/usr/share/ovmf/OVMF.fd`, a link to `/usr/share/edk2/x64/OVMF.4m.fd`, readable, 4,194,304 bytes; OpenBSD netcat 1.239 with `-N`; xxd 2026-06-16; the `claude` CLI 2.1.332 (Kiln's root-owned copy); **NASM 3.02 from the system** (package `nasm 3.02-1.1`, ruling R1), the daily compiler and the seed record's; mtools 4.0.50; Python 3.14.10; `timeout` giving 124; gcc 16.2.1, GNU Make 4.4.1, xz 5.8.4, curl 8.23.0, git 2.56.1, GNU tar 1.35. Earlier: **Ubuntu 26.10, the gate's whole toolchain, 8 November 2026** (`trials/out/toolchain-8b.log`): QEMU 11.0.3, OVMF 2026.05 at `/usr/share/ovmf/OVMF.fd`, OpenBSD netcat 1.238, xxd, the `claude` CLI 2.1.317, NASM 3.01 from apt (the daily compiler; ring 8b item 1 adds a private 3.02 under `stage8/out/toolchain/` for the seed record), mtools 4.0.49, Python 3.14.8, uutils `timeout` giving 124; the owner in `kvm` and `dialout`. Earlier the same day, **for the HP's day only:** NASM 3.01 from apt (seed 2 rebuilt to the same bytes as with 3.02), mtools 4.0.49, Python 3.14.8, udisksctl, `dd` from uutils coreutils 0.12.0; the serial group is `dialout`. **Not yet checked on Ubuntu:** QEMU, OVMF at `/usr/share/ovmf/OVMF.fd`, OpenBSD netcat, xxd, the `claude` CLI — needed before any gate; no `out/` directory exists yet (the fresh-clone gotcha). Earlier, on Omarchy: NASM 3.02, QEMU 11.1.1, Python 3.14.7, OVMF, mtools, OpenBSD netcat, xxd, the `claude` CLI 2.1.283 |
| Model | **Ring 8c: the builder on Opus 5.5 at high effort** (spec decision 9); the witness's regrow `--model claude-opus-5-5`, the model that grew the live part. The orchestrator, the reviewer (Opus 5.5, max) and the researcher (Opus 5.5, high) as ORCHESTRATION.md says; no Fable (the owner, 29 November 2026). Earlier — **Ring 8b: CC on Opus 5.5 at high effort** (8 November 2026, recorded at item 0); the grow itself `--model claude-opus-5-5` (the owner's answer to Question 5). Earlier — **Ring 8t's test 5 and closure: Cowork on Opus 5.5 at high effort** (8 November 2026). **Ring 8t: CC on Opus 5.5 at high effort** — spec decision 11 of `trials/spec-trial2.md`, recorded at item 0 (28 September 2026); Cowork on Opus 5.5 at high effort for the spec, Amendment 1 and the plan review. Earlier — **Ring 8a: Opus 5.5 at high effort** — the owner's decision, spec decision 11 (25 September 2026), recorded at item 0; Cowork on Opus 5.5 at high effort for the spec, the plan review, the reviews, test 5 on the HP and the closure. Earlier — **Ring 7d: Fable 5.1 at medium effort** — the owner's decision at the kickoff, 22 September 2026, recorded at item 0; Cowork on Fable 5.1 at medium effort for the spec, the plan review and the pre-oracle review; **Cowork on Opus 5.5 at high effort for the oracle sittings and the closure** (from 24 September 2026, the owner's choice; CC's implementer moves to Opus 5.5 from the next ring's kickoff, not mid-ring). For comparison: ring 7c Fable 5.1 at medium (three required amendments at its gate, zero freeze openings, two metal-only defects found on the HP); ring 7b Fable 5.1 at high (one freeze opening); ring 7a Fable 5.1 at high; ring 6c Fable at high; ring 6b Fable at medium; Stages 2–6a Fable at high; Stages 0–1 Opus at high |

## The project in three lines

An operating system grown on each machine rather than shipped to it. A small
frozen core boots the machine and connects it to Claude, which writes everything
else as machine code fitted to that exact hardware. Nothing touches real
hardware until it has survived a rehearsal in the twin (QEMU).

---

## Stages closed

### Stage 0 — First pixel · closed 31 August 2026

Spectrum loading stripes and two byte-exact serial lines from a 512-byte BIOS
boot sector, 211 of 510 bytes used. `./stage0/test.sh` is a standing regression
check and is still green.

### Stage 1 — Owning the processor · closed 31 August 2026

One hand-written PE32+ UEFI application: serial first, GOP at the highest 32-bit
mode, ExitBootServices, our own GDT and 4 GB identity map, the ACPI MADT read for
the core count, every core woken with INIT-SIPI-SIPI off a sub-1MB trampoline,
and each core painting its own band. **The picture is the core count.**

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed at `EFI/BOOT/BOOTX64.EFI` | **PASS** |
| 2 | Serial — seven `S1:` lines in order, found = woken = 8 | **PASS** |
| 3 | Scaling — the same at `-smp 2` and `-smp 8` | **PASS** |
| 4 | Pixels — 8 equal solid bands at the resolution the log claimed | **PASS** |
| 5 | **Oracle — Wajira's eyeball** | **PASS — confirmed 31 August 2026** |
| — | **`-smp 32` mirror run** | **PASS — confirmed 31 August 2026** |

On this machine the chosen mode is **2048x2048 at 0x80000000** — measured, never
baked in; the pixel test reads the resolution out of the guest's own log from the
same run. Tests 1–4 were committed **red** before any of `stage1.asm` existed and
went green exactly where the plan predicted: test 1 at item 6, tests 2 and 3 at
item 12, test 4 at item 13.

Run the gate with `./stage1/test.sh` (about four minutes — each halted guest
burns its 60-second timeout, which is the expected outcome, not a fault).

**Caveats carried forward, still true:**

- **The x2APIC path is unproven.** OVMF leaves the BSP in xAPIC mode here
  (`apic_x2 = 0`, MMIO at `0xFEE00000`), so nothing has ever executed it.
- **The trampoline fallback is unproven.** The preferred address `0x8000` is
  granted every time, so the below-1MB memory-map scan has never been taken.
- **One machine, one firmware.** QEMU q35 with OVMF. No claim about real
  hardware; that is Stage 7.

---

## Stage 2 — Senses · closed 1 September 2026

**Goal (foundation §7):** keyboard input and a text console on the framebuffer;
the serial debug channel becomes permanent. Proves the machine is interactive.

Built on Stage 1's body, per the approved spec and plan (both committed, plus
plan amendment A1 — the sti-shadow hlt idiom): an IDT whose 32 exception stubs
print `ERR: exception <vector> at 0x<rip>` and halt (proven byte-precise with a
ud2 probe against the nasm listing); a text console — font8x8 scaled 2x into
16x16 cells, dark rgb(16,16,24) ground, light rgb(224,224,224) glyphs, the boot
log replayed from a serial mirror buffer, static block cursor, wrap, backspace,
shadow-buffer scrolling, the framebuffer never read; and an interrupt-driven
PS/2 keyboard — PIC remapped to 0x20/0x28 with only IRQ1 unmasked, a
scancode ring between the handler and the main loop, set-1 unshifted US
translation, E0 pairs and break codes swallowed. The screen has one owner: the
handler only buffers; the BSP main loop draws. On this machine the console is
**128x128 cells** on the 2048x2048 mode — measured, never baked in.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — nine `S2:` lines in order, found = woken = smp, console = W/16 x H/16 | **PASS** |
| 3 | Typing — monitor `sendkey` hello+Enter; echo exactly `hello` CRLF, at `-smp 2` and `-smp 8` | **PASS** |
| 4 | Pixels — `> hello` pixel-correct per the shared font, prompt+cursor below, only the two console colours on screen | **PASS** |
| 5 | **Oracle — Wajira's eyeball** | **PASS — confirmed 1 September 2026, just after midnight: typed at the prompt, echo and picture both confirmed** |

Tests 1–4 were committed **red** before any of `stage2.asm` existed and went
green exactly where the plan predicted: test 1 at item 7, tests 2–4 at item 10.
The shared font is `stage2/font8x8.bin` (public-domain font8x8, provenance and
hashes in `stage2/FONT.md` and pinned in `plan.md`), frozen alongside the tests
because the checker renders its expectations from it.

**The owner's model experiment, recorded for the record.** Stage 2 was
implemented on Fable 5 at high effort rather than on Opus, as an experiment by
the owner. Cowork's review found zero defects — the same result as Opus's
Stages 0 and 1. The standing rule from the foundation remains Opus at high
effort for implementation; Fable is to be considered for Stages 4 and 8, and
that is an owner-reserved decision. This Stage 3 session also runs on Fable 5,
by the owner's choice at launch.

**Caveats carried forward:**

- **Stage 1's stand:** the x2APIC path and the trampoline fallback remain
  unproven; one machine, one firmware (QEMU q35 + OVMF).
- **The i8042 is not reconfigured** — QEMU's controller as OVMF leaves it
  delivers set-1 codes and interrupts (proven by the echo working). Cold
  controller init is a Stage 7 debt.
- **Unshifted only.** Shift, symbols-over-digits, and capitals are a later ring.
- **A parked AP that faults prints over serial** — a deliberate one-owner
  breach for a machine that is already lost (plan decision 9).

---

## Stage 3 — Memory of its own · closed 1 September 2026

**Goal (foundation §7):** block storage (virtio first) and a simple filesystem.
Proves the OS keeps what it grows. **Hard safety rule:** storage code touches
only QEMU disk images until Stage 7, never any disk holding real data.

Built on Stage 2's body, per the approved spec and plan (thirteen items, one
commit each, no amendments needed). What grew:

- **The storage bodyguard** (item 1, before any storage code): the hook denies
  every Bash call that mentions a `/dev` path other than the harmless sources
  and sinks, the words mount/umount/losetup/mkfs and the partitioning and
  wiping tools, `sudo`, a QEMU `-drive file=` outside a repo `out/` directory,
  the disk shorthands (`-hda`, `-cdrom`, `-blockdev`, `-pflash`, …), and
  `qemu-img` on any path outside `out/`. The payload table is committed
  (`.claude/hooks/payloads.py`, 300 payloads, 0 wrong) so a reviewer can re-run
  it. It bit at once — proven with a harmless `ls` of a SATA device node that
  the hook refused — and it also bit *me* once on a false deny (a heredoc that
  mentioned a frozen filename near a write call), costing a reworded command,
  as designed.
- **The disk** (items 9–11): PCI bus 0 enumerated through `0xCF8`/`0xCFC`
  (OVMF leaves ECAM off); the virtio-blk device found at bus 0 device 3
  (`1af4:1001`, transitional, with modern capabilities); its capability region
  read from the BAR the capability names and **mapped wherever the firmware
  put it** — on this machine `0xC000000000`, above the 4 GB identity map *and*
  above the first PML4 entry — by a generic uncached 2 MB mapper drawing on a
  spare page pool (two pages used: a new PDPT and PD under a fresh PML4[1]);
  command register set to MEMORY | BUS MASTER | INTX_DISABLE; modern
  negotiation with VERSION_1 required and alone accepted, FEATURES_OK read
  back; capacity read as two 32-bit halves; one virtqueue, three-descriptor
  chains, polled completion bounded at five seconds. `S3: disk 32768 sectors`
  on the harness's 16 MB image. Every failure path is a named `ERR:` line.
- **The notebook** (item 12): `stage3/NOTEBOOK.md` in code — header at sector
  0, one note per sector from sector 1, the journal ending at the first
  invalid record; a blank disk formatted (header plus a zeroed sector 1); a
  recognised one scanned and counted, its notes drawn console-only above the
  first prompt; every non-empty line written through on Enter before the new
  prompt appears.

The eleven serial lines: Stage 2's nine as `S3:` with `S3: disk <N> sectors`
and `S3: notebook formatted` / `S3: notebook <N> notes` between console and
keyboard, so `keyboard ready` stays the last line before `sti` and the echo
contract after it stays exactly Stage 2's.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial, first boot — eleven `S3:` lines on a fresh disk, found = woken = 8, sector count = image size / 512, notebook formatted | **PASS** |
| 3 | Persistence — type `remember me`, quit; image parsed from the host holds exactly that note byte-exact; same image rebooted logs `notebook 1 notes`, nothing on the wire after ready, image unchanged; at `-smp 2` and `-smp 8` | **PASS** |
| 4 | Pixels — after the second boot, `remember me` pixel-correct from the shared font, `> ` and cursor on the row below, only the two console colours | **PASS** |
| 5 | **Oracle — Wajira's eyeball** | **PASS — confirmed 1 September 2026: "It remembers!"** |

The oracle's own evidence is still on the disk. `stage3/out/notes.img` now
parses as two notes — `remember me`, typed by the harness overnight, and
`i am an ai-os.`, typed by Wajira at the prompt on the morning of the 1st.
The machine wrote a human's sentence to a disk it formatted itself, and gave
it back after a reboot. That is the stage's done-when, in his own words.

Tests 1–4 were committed **red** before any of `stage3.asm` existed and went
green exactly where the plan predicted: test 1 at item 8, tests 2–4 at item 12
— on the first run of the gate at that item. The gate takes about four minutes
(seven QEMU boots).

**Verified in the plan, before any code:** the device identity, the BAR
address, and the absence of ECAM were all read out of a running QEMU with the
monitor before `plan.md` was drafted; the driver was then written to those
facts and the item 9 probe confirmed them from inside the guest.

**One thing that bit, now a gotcha:** NASM `%define` is positional. The
virtqueue constants were first used in `efi_main`, above their definition,
and the cascade of "label changed during code generation" errors that
followed pointed everywhere but the cause.

**Caveats carried forward:**

- **Stage 1's and Stage 2's stand:** the x2APIC path and the trampoline
  fallback remain unproven; the i8042 is not reconfigured; unshifted keys
  only; a parked AP that faults prints over serial; one machine, one firmware.
- **Modern interface only.** The legacy virtio I/O BAR is never touched; a
  legacy-only device is an `ERR:`, not a fallback. NVMe is the foundation's
  "second" and is deferred to a later ring.
- **One request in flight at a time, polled.** Interrupt-driven completion
  and multiple outstanding requests are a later ring's concern.
- **The notebook's edges are by design, not by test:** a line is capped at
  500 bytes (keys beyond it are ignored); an empty line is not a note; a full
  journal drops the line silently. None is reachable by the acceptance tests.
- **32-bit sector arithmetic.** A disk of 2^32 sectors (2 TB) or more is an
  `ERR:` naming the limit.
- **The spare page pool holds eight pages** — room for four MMIO regions
  beyond the identity map. Exhaustion is a named `ERR:`.
- **OVMF's own virtio driver binds the device during boot** and resets it at
  ExitBootServices; ours resets it again and assumes nothing.

---

## The frozen acceptance machinery

`stage0/test.sh`, `stage0/checkpixels.py`, `stage1/test.sh`,
`stage1/checkbands.py`, `stage2/test.sh`, `stage2/checktext.py`,
`stage2/font8x8.bin`, `stage3/test.sh`, `stage3/checknotes.py`,
`stage3/NOTEBOOK.md`, `stage4/test.sh`, `stage4/checkumbilical.py`,
`stage4/UMBILICAL.md`, **`broker/broker.py`**, and from Stage 5
`stage5/test.sh`, `stage5/checkgermline.py`, `stage5/GERMLINE.md`,
`stage5/component.asm`, `stage5/component.bin`, **`broker/germline.py`**
and **`broker/rehearse.py`** are frozen by `.claude/hooks/protect-tests.py`.
Stage 5 also closed a side door: a tool's `-o` aimed at a frozen path is
now a mutation the hook knows (with the binary frozen, `nasm ... -o
stage5/component.bin` had been allowed). The Stage 5 table is **569
payloads, 383 denied, 186 allowed, 0 wrong**. And it recorded the first
deliberate opening of a freeze: `broker/rehearse.py` was fixed by the
owner's own hand (item 8b) after the session stopped at the scope guard
and wrote the diff out unapplied — by decision, not by drift. The format and protocol documents are
frozen for the reason the font is: the assembler implements them and the
checker parses by them, so an editable criterion would be no criterion. The
broker is frozen because the mock's framing, record and canned table are what
test 3 judges the guest by — but `broker/claude_backend.py` (the one
`claude -p` function the automated gate never runs) is **not** frozen, split
at the trust boundary. The builders (`stage<N>/mkimage.sh`) and `stage2/FONT.md`
are deliberately not frozen: recipe and paperwork, judged by their product.

The same hook is the **storage bodyguard** from Stage 3 item 1 (see the Stage
3 section). The committed payload table `.claude/hooks/payloads.py` covers
the Stage 0–2 freeze cases (reconstructed from their commit records), the
storage cases, and the Stage 3 and Stage 4 freeze cases — including the cage
in real commands and the `nc`/`restrict`/`guestfwd` words in prose: **400
payloads, 267 denied, 133 allowed, 0 wrong**. Run it with
`python3 .claude/hooks/payloads.py`; it exits non-zero on a single wrong
verdict. Every freeze and the bodyguard bit immediately (per Stage 1's
amendment A4), demonstrated live each time — the Stage 4 freeze denied a
redirect into `stage4/UMBILICAL.md` the moment it was armed.

Two things learned about the hook, both now in CLAUDE.md:

- Only the hook **registration** is snapshotted at session start; the script is
  re-read on every call. A new hook waits for the next session, but edits to an
  already-registered one are live at once.
- It matches **prose** deliberately. A Bash command that merely mentions a frozen
  filename near a mutating verb is denied. Reword it, or use the Write/Edit
  tools, which judge the target path only.

`Stage 1 item 0` was an unplanned commit: the Stage 0 hook matched the bare
basename `test.sh` and so denied the *creation* of `stage1/test.sh`. Protecting a
file we have not written is a wall, not a freeze. Recorded as amendment A3 in
`stage1/plan.md`.

**The freeze openings, each by the owner's hand** (the owner's count of
28 September 2026; each ring's section has the detail):
1. `dffcb56`, Stage 5 item 8b: `broker/rehearse.py`, the twin boots a private copy.
2. `483c7b5`, ring 6a item 12b: the twin reads its own evidence.
3. `c000982`, ring 6b item 10b: the checker counts what a fresh mock records.
4. `7465153`, ring 6c item 11b: `stage6/checkpointer.py`, the screendump's order.
5. `0a5fd87`, ring 6c item 12c: `stage6/GLASS.md` and `stage6/checkpointer.py`, the pointer clamped to the console's cells (the oracle's finding).
6. `2a011d3`, ring 7b item 10b: `stage7/checkwire.py`, `grows_served` 0.
7. `ebf5794`: `broker/twin.py`'s `xp` parser, for QEMU 11.
8. `1020754`, ring 7d item 13b: `stage7/checktrials.py`, a failed monitor read.
9. `076d74b`: TRIALS.md's label-width sentence.
10. **`503b4e5`, ring 8a item 17 (27 September 2026)**: `stage8/parts.py` alone, one line.

**The count, settled by the owner on 28 September 2026:** `0a5fd87`
counts, as its own message and the paper's evidence audit of 5 September
say, so `503b4e5` is the tenth. This file had counted without it. The
commit messages of `2a011d3`, `ebf5794`, `1020754` and `503b4e5` carry
the old numbers, one lower, and are left as they are; so do `7481e4b`,
`204fb5d` and `422f7a7`, which record them.

About the tenth: SEED.md's worked example says that with seed 0's line
alone in the record, `current_seed` is seed 0. The frozen check applied
that claim to the live record, so it failed the moment item 17 added seed
1, as SEED.md and the plan require. It now asks the question of the
example's one-line record. The diff was CC's, written unapplied to
`stage8/out/item17-current-seed.diff` and proved on a private copy
(`stage8/out/probe8a/i17/`). Its class is ring 6b item 10b's and ring 7b
item 10b's: **an expectation written for the state at the freeze, not
for the state the plan says comes next.**

## Safety

Everything has run inside QEMU. Stages 1 and 2 give QEMU firmware plus exactly
one drive: a raw FAT image under the stage's `out/`. Stage 3 adds exactly one
more: a raw 16 MB notebook image under `stage3/out/`, created fresh by the
harness with `truncate`. OVMF is mapped read-only by `-bios`. No block device,
no loop mount, no `mkfs`, no `sudo` — and from Stage 3 item 1 the hook denies
each of those mechanically before the shell sees them. Nothing written outside
`/home/indy/Projects/ai-os` (bar scratch files in the session temp directory).
Stage 2's single network touch was the one-time fetch of the public-domain font,
verified against the sha256 pins recorded in `stage2/plan.md`; Stage 3 touched
the network not at all.

Stage 4 adds a network, but a caged one: slirp with `restrict=on` and a single
`guestfwd`, so the guest reaches nothing but the broker on `127.0.0.1:9999`
and every other destination gets a RST (measured before any guest code
existed, by injecting raw frames into slirp from the host). The broker binds
`127.0.0.1` only. The automated gate talks only to `broker/broker.py --mock`,
which makes no outward call of any kind, and `stage4/test.sh` refuses to run
while anything else holds the port — so **this session made no real Claude
call and spent no token.** The only outward connection in the whole design is
`claude -p`'s own HTTPS from the real broker, and that happens only in
Wajira's hands at test 5.

Stage 5 adds a second guest per grow — the rehearsal's twin — booted by
the broker from a private byte-identical copy of the image under
`stage5/out/rehearsal/`, with its own fresh notebook image, inside the
same cage with its `guestfwd` delivering to a private listener on
`127.0.0.1:9998`. Every drive is still a raw file under an `out/`; the
gate refuses to run while anything listens on 9999 or 9998. A grown
component runs at ring 0 with the whole (virtual) machine in reach — that
is the thesis — and the rehearsal in the twin is the mitigation the
foundation prescribes. This session made no Claude call:
`claude_backend.grow()` has never been run.

## Stage 4 — The umbilical · closed 1 September 2026

**Goal (foundation §7):** network driver, minimal TCP/IP, and a broker on
mlrig that relays to Claude. Done when the booted OS asks Claude a question
and prints the answer. Proves the OS has a brain. `stage4/spec.md` and
`stage4/plan.md` are approved (the plan through the plan-gate hook, its
first live use).

**What grew, on Stage 3's proven body:**

- **The wire, one document** — `stage4/UMBILICAL.md`, frozen: the cage, the
  addressing, the length-prefixed frame (a `u32` little-endian length then
  the bytes; requests 1–498 printable ASCII, responses 0–4096 printable or
  LF), the timers, the no-answer rule, the `? ` question rule, the mock's
  canned table, the record format, worked-example bytes, and the Python
  parser the checker and the broker share.
- **The broker** — `broker/broker.py` (frozen: framing, listener, record,
  the mock's canned table are criteria) binds `127.0.0.1` only, one
  connection at a time; `--mock` answers from the table and calls nothing;
  `--record` logs the raw bytes as hex so the checker judges by the document.
  `broker/claude_backend.py` (**not** frozen) is the one swappable function:
  `claude -p --output-format text --tools "" --no-session-persistence` with a
  two-line brief, its output folded to the wire's ASCII. (`--bare` was in the
  plan and was dropped at test 5 — see below.)
- **Two virtio devices** — Stage 3's globals became a per-device block; one
  PCI pass records both BDFs; `vio_attach`/`vio_negotiate`/`vq_init` are
  generic. On this machine the NIC is at bus 0 device 2 (`1af4:1000`, BAR4
  `0xC000000000`), the disk moved to device 3 (`0xC000004000`) — same 2 MB
  page, and `disk_rw` is unchanged, so the notebook still persists.
- **virtio-net** — `VIRTIO_NET_F_MAC | VERSION_1` only; queue 0 receives
  (sixteen 2048-byte buffers, whole-frame, no merge), queue 1 transmits, both
  polled with INTx off; the MAC read from device config. `S4: nic <mac>` is
  line eleven.
- **The stack** — Ethernet, ARP (reply for `10.0.2.15`, resolve `10.0.2.4`),
  IPv4 with the checksum verified on receive, client-only TCP (one connection
  and one segment at a time, in-order only, MSS 1460, a 4096-byte window, the
  guest the active closer, RST honoured). No gateway, no route — the guest's
  world is one on-link peer.
- **The question** — a line typed `? ...` goes to the broker as one frame;
  the answer is drawn console-only with a spinning working indicator while it
  waits, wrapped, above a fresh prompt; keys pressed during the wait are
  discarded. A note (no marker) still takes Stage 3's path. The serial echo
  contract is unchanged — the wire carries only the typed line and its CRLF.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — twelve `S4:` lines, `S4: nic <mac>` in its slot carrying the harness's chosen MAC, found = woken = 8 | **PASS** |
| 3 | The question — mock up, `? ping` and `? hello` round-trip (broker receives exactly those frames per UMBILICAL.md; the canned answers are on the screen pixel-correct; a note typed between them is the only thing journaled; the wire echo untouched), at `-smp 2` and `-smp 8` | **PASS** |
| 4 | The cage — `restrict=on` with the single guestfwd asserted in both harnesses; a mock-down run ends in `no answer from the broker`, not a hang | **PASS** |
| 5 | **Oracle — Wajira's eyeball, with the real broker** | **PASS — confirmed 1 September 2026: the machine asked Claude and printed the answer** |

Tests 1–4 were committed **red** before any of `stage4.asm` existed and went
green where the plan predicted: test 1 at item 8, test 2 at item 10, tests 3
and 4 at item 14. The gate is five QEMU boots and refuses to run while
anything holds port 9999.

**The three deviations from the spec, approved with the plan** (each forced
by a measured fact): the broker's guest-side address is `10.0.2.4`, not
`10.0.2.2` (libslirp rejects a forward on its own host); the guestfwd's host
side is `cmd:nc -N 127.0.0.1 9999`, not a bare `-tcp:` target (which is one
chardev opened at QEMU start, shared, and refuses to boot with the broker
down); and test 3 types a note between the two questions to prove notes still
persist on Stage 4's own binary. The `nc` in the cage line is a real
dependency (OpenBSD netcat, stock Ubuntu).

**One bug caught and fixed during item 12, now a gotcha:** the first
`tcp_send` left `snd_nxt` unadvanced, so the peer's ACK of the data fell
outside the accepted window and the guest gave up while holding an answered
request. Advancing `snd_nxt` at send time fixed it.

**One thing test 5 surfaced, now a gotcha:** the backend's `--bare` flag
skips the CLI's own login (OAuth and keychain) along with the hooks and
CLAUDE.md discovery, so the real `claude -p` returned an auth failure while
the mock gate — which never runs the backend — stayed green. Dropped at
test 5 (commit `5b9e8fa`). The lesson: the frozen mock proves the wire, but
the real backend has its own failure surface that only the oracle exercises,
and Stage 5 will lean on `claude -p` far harder.

**One more thing test 5 surfaced — a usability finding, not a bug in the
code:** the first user typed `?` without the trailing space, and the line
went silently to the notebook as a note instead of to Claude. That is
exactly what Stage 4's plan decision 3 specified (the marker explicit and
exact: `?` alone or `?x` is a note), and the gate proved it — but a rule the
first user trips over on the first line is a design error, per the
foundation's human-factors constitution, not a user error. The Stage 5 spec
fixes it with a **forgiving marker parse**: the marker character alone, or
with any spacing, is recognised, and a marker line that cannot reach the
broker says so on the console instead of silently doing nothing. Stage 4's
frozen machinery is untouched by that fix — it lands in Stage 5's binary
and Stage 5's own tests (test 4's marker-parse cases).

**Caveats carried forward:**

- **Everything Stage 3 carried**, minus "unshifted only" — the shifted US
  layout now exists (`? ` is typeable). The x2APIC path and the trampoline
  fallback remain unproven; the i8042 is not reconfigured; one machine, one
  firmware.
- **The stack's omissions are by design:** no DHCP, DNS, UDP, IPv6, ICMP,
  congestion control, IP options or fragments, out-of-order reassembly, TCP
  options beyond MSS, window scaling, or keepalives. One connection at a
  time, polled, no NIC interrupts.
- **Plaintext inside the cage this ring.** TLS lives in the broker; the
  pre-built TLS blob joins the guest at the ring where its traffic first
  touches a real wire (Stage 7). Cryptography is never improvised.
- **The broker's `claude -p` backend is exercised only at test 5.** Its
  flags are its own to get right there; the file is unfrozen for that reason,
  and the automated gate never runs it. Proven at test 5 after `--bare` was
  dropped (above).

**The two gate questions, settled by the owner at the opening:**

- **The model.** The foundation's standing rule is Opus at high effort for
  implementation; Fable was the experiment for Stages 2 and 3 (zero defects
  in Cowork's review both times), and Stages 4 and 8 were flagged for a
  decision. Wajira's decision: **Fable 5 at high effort implements Stage 4.**
  This session runs on it.
- **The subscription policy.** Re-checked here as the foundation requires,
  and recorded in the spec: Anthropic announced, then paused, a June 2026
  change moving Agent SDK and `claude -p` usage to a separate credit pool.
  The current official position is that nothing changed — **`claude -p`
  still draws from Max subscription limits.** So the broker shells out to
  `claude -p`, no API keys anywhere, and its Claude backend is one small
  swappable function. **Re-check again at Stage 5.**

**The shape, from the spec:** the twin's network is a cage with one door —
QEMU's user-mode NIC with `restrict=on`, so the guest can reach nothing at all
except one `guestfwd` socket landing on the broker at `127.0.0.1:9999` on
mlrig. Inside the cage the guest↔broker link is plaintext this ring (owner
decision 1: TLS lives in the broker, and the pre-built TLS blob joins the
guest at the ring where its traffic first touches a real wire); `? ` is the
question marker (decision 2); DHCP, DNS, UDP, IPv6 and congestion control are
out, each a recorded omission (decision 3). The acceptance tests use only a
`--mock` broker, so the automated gate never spends a token or needs the
internet; the real backend is exercised by Wajira at test 5.

**The plan gate is live for the first time.** `.claude/hooks/
require-plan-approval.py` (Cowork-authored, owner-installed, commit
`770c941`) blocks ExitPlanMode until Wajira writes the approval marker from
his own terminal; the other hook denies this session every route to that
file. The correct behaviour on drafting the plan is: commit it, say it is
ready, and wait.

## Stage 5 — The conversation · opened 1 September 2026

**Goal (foundation §7):** the prompt itself: English in, machine code back,
verified in the twin, then run. The germline starts as a local cache of
proven components. **Done when "make me a clock" produces a running clock.**
Proves the loop closes — the Spectrum prompt is back. `stage5/spec.md` is
approved by the owner.

**The policy gate, re-checked 1 September 2026 as the foundation requires:**
the June 2026 credit-pool change is **still paused** per Anthropic's help
centre — Agent SDK, `claude -p` and third-party app usage still draw from
subscription limits, there is no separate credit pool, and any future
change is to be announced before it takes effect. So **`claude -p` still
draws from the Max subscription, no API keys anywhere**, and the broker's
backend stays one swappable unfrozen function. **Next re-check at the
following stage gate** (Stage 6). The germline cache this stage builds is
itself the mitigation if the policy ever tightens: a proven component is
never generated twice.

**The model:** the spec's decision 4 recommended Fable 5 at high effort
(Stages 2, 3 and 4 shipped on it with zero review defects); the owner
launched this session on Fable 5 at high effort, so that is the decision.

**The shape, from the spec:** a third kind of line — `! make me a clock` —
asks Claude to grow something; both markers get the forgiving parse; the
guest gains a loader (a fixed component region, a binary frame over the
wire, a jump into the blob with one register at a small service table, Esc
back to the prompt); one new frozen document, `stage5/GERMLINE.md`, carries
the whole new wire — `stage4/UMBILICAL.md` is frozen and not touched; the
broker grows the pipeline generate → rehearse (a headless boot of the same
guest image) → cache (`germline/`, gitignored) → deliver, with a repeat
request served from the cache and no generation call. The automated gate
speaks only to the mock and spends no token; the cage, the bodyguard and
every existing frozen file stand.

**What grew, on Stage 4's proven body** (items 9–12, `stage5/stage5.asm`):

- **The wire, one new document** — `stage5/GERMLINE.md`, frozen:
  the forgiving marker parse; the grow request (a request frame whose
  first byte is `0x01`, deliberately not printable, then the body); the
  grow response — a refusal (kind `0x00`, drawn like an answer) or a
  component (kind `0x01`, a 32-byte header, the blob at byte 32 of the
  content, the 1 MB cap); the 600 s deadline; the component region and
  line twelve; the entry contract; the four-entry service table; what the
  screen does around a component; the fixed console lines and refusal
  phrases; the rehearsal's seven criteria; the germline's key,
  normalisation, machine string and provenance; the mock's grow table;
  the record's grow fields; worked-example bytes; the shared Python.
  `stage4/UMBILICAL.md` is untouched.
- **The component region** — `0x100040` bytes of page-aligned BSS; a grow
  response is received straight into it from +28, the blob at +64. On this
  build `S5: component region 0x00000000004b4040 1048576 bytes` (line
  twelve). Code there executes: EFER.NXE is on under OVMF but our tables
  carry no NX bits — measured before planning.
- **The clock** — the TSC calibrated once at boot against one PIT 10 ms
  wait (`tsc_per_ms` 2,999,478 here); `ticks_ms` divides by it.
- **The keyboard** — `kbd_next` factored out of the main loop as the
  ring's one consumer; Esc (`0x1B`) in both tables, ignored at the prompt.
- **The marker parse and the third kind of line** — `parse_marker`
  (leading spaces skipped, `?` asks, `!` requests, the body trimmed and
  capped, a marker line never a note, an empty body drawing `nothing to
  ask` / `nothing to grow`); `grow_request` (the `0x01` frame; the refusal
  drawn; the component frame checked by `component_valid` and run; `bad
  component frame` otherwise); `umbilical_ask` generalised with `rx_dst`,
  `rx_max` and `rx_deadline`.
- **The loader and the services** — `run_component` (`fb_clear`, the
  `call` into region + 64 with `RDI` = the table and `RSP` 16-aligned,
  `console_redraw` from the shadow after, the ring discarded, the
  prompt); `svc_draw_text` (pixels only), `svc_console_size`,
  `svc_poll_key`, `ticks_ms`; the table filled at boot RIP-relative.

**The broker grew** (item 3): `broker/germline.py`, frozen, imports the
frozen Stage 4 framing from `broker/broker.py` (byte-identical) and adds
the marker-byte dispatch and the pipeline — generate, rehearse, cache,
deliver — with a running generation-call counter, `--tries 2` with the
failure fed back, the germline lookup (hash-verified) and write
(`component.bin`, `provenance.json`, `rehearsal.log`), the mock's grow
table (`test component`, `big` = the same padded to the cap, `fault` =
`ud2`). `broker/rehearse.py`, frozen: the twin driver — a one-shot
listener on 9998, a headless `-smp 2` boot of **a private byte-identical
copy** of the guest image under `stage5/out/rehearsal/` (item 8b), `!
rehearsal` typed through the monitor, two screendumps, Esc, a note, the
seven criteria in the document's order. `broker/claude_backend.py`
(unfrozen) gained `grow()`: `claude -p` with a brief that lifts the entry
contract and service table verbatim from `GERMLINE.md`, NASM source back,
assembled on the host, up to three assembly rounds; never run by the gate.

**The test component** (item 2): `stage5/component.asm` and its 448-byte
binary, both frozen; five strips through the table, `key: <ch>` for each
key, Esc to return. The checker assembles the source to `stage5/out/` and
demands the committed binary byte for byte.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — thirteen `S5:` lines inside the cage with the harness's MAC, line twelve the region by shape (non-zero, below 4 GB, ≡ 64 mod 4096, the 1048576-byte cap), found = woken = 8 | **PASS** |
| 3 | The growth, mocked — `before`, `? ping`, `! test component` rehearsed in the twin, cached, delivered as the exact frame, run; `k` shown; Esc; `after`; the record, the germline entry, the notebook, both screens, at `-smp 2` and `-smp 8` | **PASS** |
| 4 | The rehearsal and the germline — both cages asserted; `! fault` refused after two failed rehearsals (`the twin reported an error`); `! test component` generated then served from the germline with no generation call; `! big` streamed as a `4 + 32 + 1,048,576` byte frame and run; `?`, `?x`, `!`, `!x` routed; the record's call sequence 2 / 3 / 3 / 4 / 5; two germline entries with provenance | **PASS** |
| 5 | **Oracle — Wajira, real broker** — `! make me a clock` | **PENDING** |

Tests 1–4 were committed **red** before any of `stage5.asm` existed and
went green where the plan predicted: test 1 at item 9, test 2 at item 10,
tests 3 and 4 at item 12. The gate is five boots of its own plus six
rehearsal boots, about eight minutes, and refuses to run while anything
listens on 9999 or 9998.

**One thing bit, hard, and is now a gotcha:** QEMU locks the raw image a
running guest boots from, so the rehearsal — which booted the very
`stage5/out/esp.img` the guest runs from — could never boot the twin
beside a guest. Found at item 11's probe, after the freeze. The session
stopped at the scope guard (commit `f22eea3`), measured the alternatives,
wrote the fix out as a patch under `stage5/out/` and did not apply it;
Cowork verified the diff, the owner applied it by his own hand, and item
8b committed it with the payload table re-run (569, 0 wrong). The freeze
was opened for exactly that change and nothing else. Lesson: probe two
QEMUs on one image before freezing anything that boots one.

**Smaller things that bit:** `%define` is positional (again — `CHAR_SPACE`
below `svc_draw_text`; the first error was the only one that mattered);
`pkill -f` matches its own shell; a probe's first expected screen row must
not be a prefix of another row (`> ?` matched `> ?x`).

**Caveats carried forward:**

- **Everything Stage 4 carried.** The x2APIC path and the trampoline
  fallback remain unproven; the i8042 is not reconfigured; one machine,
  one firmware; the stack's omission list; plaintext inside the cage.
- **One component at a time, cooperatively run, no watchdog.** A component
  that never returns hangs the real machine; the rehearsal's 90 s budget
  catches it in the twin first. Esc is a convention the component honours.
- **The rehearsal proves safe, not correct.** Whether the thing on the
  screen is what was asked for is the oracle's judgement this ring.
- **The machine string is the twin's** (`qemu-q35-ovmf`): the machine the
  user faces and the twin are the same image this ring. At Stage 7 it
  becomes the scanned hardware.
- **The generation brief's quality is the backend's own affair.** The gate
  proves the pipeline with the mock; `claude_backend.grow()` has never been
  run and is exercised only at test 5 (Stage 4's `--bare` lesson applies:
  it is unfrozen for exactly that reason).
- **No persistence of components in the notebook**; the germline lives
  broker-side, per machine, gitignored. A 600 s grow deadline in the guest.
- **A component runs at ring 0 with the whole machine in reach** — the
  thesis, and the rehearsal is the mitigation the foundation prescribes.

## Stage 6 — Growth · opened 1 September 2026

**Goal (foundation §7):** a simple compositor and GUI, more devices, and
the store-of-plans prototype: install an application from a plan file.
The compositor ships with the machine's obs chart from day one — border
stripes reborn as truthful, live telemetry — and the DE takes its shape
from the human-factors constitution (foundation §5), not from existing
desktops. **Proves the machine can grow a face and a store.**
`stage6/spec.md` is approved by the owner, 1 September 2026.

**The policy gate, re-checked 1 September 2026 as the foundation
requires:** Anthropic's help centre says the June 2026 credit-pool change
is **still paused** — Agent SDK, `claude -p` and third-party app usage
still draw from subscription limits, there is no separate credit pool,
and any change is to be announced before it takes effect. So the broker
keeps shelling out to `claude -p` with **no API keys anywhere**, and the
backend (`broker/claude_backend.py`) stays one swappable unfrozen
function. The germline remains the mitigation if the policy ever
tightens. **Next re-check at the Stage 7 gate.**

**The owner's decisions at approval — all eight recommendations taken:**

1. **Three rings**, glass → plans → pointer, one plan gate, one set of
   frozen tests and one fresh session each; the pointer may slip to the
   end of the stage without weakening it.
2. **Fixed regions this ring:** obs strip top, choices row bottom, the
   conversation left, the app panel right, every size measured from the
   mode at boot.
3. **The glass core and ABI 2 now:** a dedicated core owns the screen
   (the concurrency doctrine's one absolute law); an app is four
   callbacks — `init`, `step`, `key`, `exit` — with a 50 ms step budget
   the rehearsal judges. No watchdog this ring.
4. **Installed apps live on a second image**, `home.img`, with its own
   frozen format (ring 6b); the notebook is untouched.
5. **N-of-1 trials are measured for now and run later:** every request's
   time-to-done, every error shown and every input-to-photon is recorded
   in the obs page from ring 6a.
6. **The calculator is the first plan** and ring 6b's oracle.
7. **Fable 5.1 at high effort implements Stage 6**; Cowork specs and
   reviews on the same. (This session runs on it.)
8. **The screen mode is the EDID route at 1440x1440:** the display's
   preferred mode if it states one, else the highest. The guest reads the
   EDID from the standard VGA device's own memory (a PCI lookup of the
   display class, the EDID BAR, 128 bytes, the first detailed timing
   descriptor); every QEMU command — gate, twin and the oracle's windowed
   run — gains `-vga none -device VGA,edid=on,xres=1440,yres=1440`. The
   console becomes 90x90 cells here; nothing is baked in, the tests keep
   reading the resolution from the guest's own log. The `yres` number is
   the owner's to adjust.

**The three rings:**

| Ring | Name | Done when | State |
|---|---|---|---|
| 6a | **The glass** | `! make me a clock` ticks in its own panel while you type a note beside it, and the obs strip shows real numbers | **CLOSED 2 September 2026** — test 5 confirmed by Wajira |
| 6b | **The store of plans** | `! install calculator` from `plans/calculator.md` gives a working calculator; reboot with no broker; `! calculator` still runs it | **CLOSED 3 September 2026** — test 5 confirmed by Wajira |
| 6c | **The pointer** | click a choice on the choices row and it happens; pointer input-to-photon is a number on the obs strip | not started — its own session; allowed to slip |

**Ring 6a's shape, from the spec** (the plan fixes the details): the
glass core compositor on the first AP, four regions on the console's
16x16 grid (obs strip, choices row, conversation panel, app panel), the
obs page and obs strip, ABI 2 (`init`, `step`, `key`, `exit`; `draw_text`
into the panel, `panel_size`, `ticks_ms`, `fill`), the kind `0x02` frame
in a new frozen `stage6/GLASS.md`, the mode policy of decision 8, new
broker files `broker/glass.py` and `broker/twin.py` importing the frozen
framing, the mock table (`test app`, `big`, `fault`, `hog`, `escapee`),
nine rehearsal criteria, and acceptance tests 1–4 written red before any
code and frozen. Stage 5's files stay byte for byte as they are and
`stage5/test.sh` must still pass at the end of the ring. The automated
gate speaks only to the mock and spends no token.

### Ring 6a — the build, item by item

`stage6/plan-6a.md` was approved on 2 September 2026 with Cowork's four
amendments (A1 at most three declared choices on the choices row; A2
the twin and the pipeline composable before they freeze; A3 the error
paths render their line to the screen; A4 two honesty lines in the wire
document). Part 1 — everything written before any code — is done and
frozen: `stage6/GLASS.md` (item 1), the three fixtures `stage6/app.asm`,
`hog.asm`, `escapee.asm` with their binaries (item 2), `broker/glass.py`
and `broker/twin.py` beside the untouched Stage 5 brokers and the
backend's ABI 2 mode (item 3), `stage6/mkimage.sh` and `stage6/test.sh`
with test 1 (item 4), test 2 with `stage6/checkglass.py --one-core`
(item 5), `--glass` (item 6), `--truth` (item 7), and the freeze of
eleven paths with the payload table at **814 payloads, 0 wrong** (item
8). Part 2 so far: item 9 (Stage 5's body as `stage6.asm`, test 1
green), item 10 (the EDID and the mode policy — `S6: edid 1440x1440`
then `S6: gop 1440x1440`, `edid none` then 2048x2048 without; the region
at `0x100080` with line thirteen at +128; the keyboard stamp ring; Tab),
item 11 (the obs page and every counter, line fourteen), item 12 (the
surfaces, the glass core on the first AP, the four regions, the strip
formatted from the page, the choices row, line fifteen, the one-core
error rendered to the screen — **test 2 green**).

Then item 12b (the owner's fix to the frozen twin, below), and item 13
(ABI 2: the kind `0x02` validator field by field, the loader with
`init`/`step`/`key`/`exit` and RSP kept in memory across every callback,
the four services into the app panel, the app-aware main loop — Esc
closes whoever has the keys, Tab moves them, the step every 10 ms timed
into the page — the choices row's three states, a `!` closing the running
app first) — **all four automated tests green at `-smp 2` and `-smp 8`.**
Item 14 is this handover. **Item 14b — Cowork's pre-oracle review, fix
first:** the one defect, input-to-photon on the Enter path — `photon_mark`
ran after `notebook_append`, `ask_question` or `grow_request` returned,
so `ph` measured the whole broker wait and one real grow would have
pinned its worst at 99.9 for the session; it is now marked once, right
after the CRLF echo (the new line is Enter's echo), and the wire's wait
stays in `w`. Two nits taken: `draw_cursor` stores the new cursor word
before dirtying the old row, so the glass core can never leave a ghost
block; the backend's ABI 2 brief puts the `; choice` lines immediately
after `default rel`, where `extract_source` keeps them.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — sixteen `S6:` lines with the EDID (`edid 1440x1440`, the mode 1440x1440, console 90x90, region `0x…4c8080`, obs page `0x…4c7000`, `glass core 1`), `edid none` and 2048x2048 without, found = woken = 8; at `-smp 1` the named error after fourteen lines, on serial and rendered on the screen | **PASS** |
| 3 | The glass, mocked — `! test app` rehearsed in the twin, cached, delivered, run in its panel with its choices on the row and `running test app` on the strip; `k` to the app; Tab, a note beside it journaled; Tab, `j`; Esc restores the prompt's row; `? ping` answers; at `-smp 2` and `-smp 8` | **PASS** |
| 4 | The truth on the strip — `fault`, `hog` and `escapee` each refused with their phrase after two rehearsals and never on the screen; the test app's keys counted; the strip on screen equal to the obs page read before and after it, frames strictly increasing; every region equal to its surface; the same app served from the germline (source 1, calls unchanged); `big` streamed as a `4 + 96 + 1,048,576` byte frame and run; `hold` showing `growing`; the markers; at the end `k 0080 q 001 n 001 g 002/001 err 007` on the strip and in the page | **PASS** |
| 5 | **Oracle — Wajira, real broker** — `! make me a clock`; a note beside it; the strip moves; Esc | **PASS — confirmed 2 September 2026** |

**What the oracle showed** (`history/2026-09-02-ring6a-clock-in-panel.png`):
two requests, `make a clock` and `make me a clock`, both grown by the
real backend against GLASS.md's callback contract and both rehearsed in
the twin — `g 002/000` on the strip; the clock ticking in the app panel
while a note was typed and journaled beside it in the conversation; the
strip honest about the human path against the wire — **`ph 13.2/15.5`
ms** against **`w` 167,339 ms** for the two exchanges; and **two choices
Claude declared unasked**, `h` (12/24 hour) and `d` (date on/off), on the
choices row. The clock came with switches nobody asked for, as the Stage
5 clock came with a date.

**The owner's decision at the oracle: windowed runs use
`xres=1920,yres=1080`.** A 1440-tall window overflows a 1440 monitor
under QEMU's title and menu bars, and 1080p is what cheap monitors state
— what Stage 7's metal will most likely say. The mode policy does the
rest: the same binary reads the EDID and takes 1920x1080, console
120x67. **The caveat that follows:** the frozen gate and the frozen twin
keep 1440x1440, so the twin now rehearses an app on a 45x86 panel while
the machine runs it on 60x63. Apps adapt through `panel_size` — the
grown clock did — but a rehearsal is no longer on the machine's exact
geometry. Ring 6b's broker module is to set `twin.VGA_ARGS` to match the
machine's display before calling `twin.rehearse`, which the frozen file
allows without being touched.

Tests 1–4 were committed **red** before any of `stage6.asm` existed and
went green where the plan predicted: test 1 at item 9, test 2 at item
12, tests 3 and 4 at item 13. The gate is five boots of its own plus ten
rehearsal boots, about fourteen minutes, and refuses to run while
anything listens on 9999 or 9998.

**On this build:** the glass core is the first AP (APIC id 1); a frame
that paints nothing costs about 0.06 ms and the worst seen in the gate
is a few ms (a whole-panel repaint); input-to-photon is typically 1–4 ms
with a worst of one frame slot (16.7 ms); the test app's `step` is under
0.1 ms.

**Caveats carried forward:**

- **Everything Stage 5 carried.** The x2APIC path and the trampoline
  fallback remain unproven; the i8042 is not reconfigured; one machine,
  one firmware; the stack's omissions; plaintext inside the cage; a
  component runs at ring 0 with the whole machine in reach.
- **One app at a time, cooperatively stepped, no preemption and no
  watchdog.** A `step` that never returns hangs the real machine; the
  twin's 50 ms budget and 90 s bound catch it first. `step` is not called
  while the BSP waits on the wire (a `?` question pauses a running clock
  for the wait; deviation 7). A `!` request closes the running app first.
- **The glass core is the first AP to check in**, not chosen by
  topology until Stage 7. A torn cell may last one frame. No timer
  interrupt: the glass paces on the TSC, the BSP spins while an app runs.
- **The choices row is text**, not drawn targets (ring 6c). The strip is
  87 columns wide and is cut at the right edge on a narrower screen.
- **The trials are recorded for, not run**: time-to-done and every error
  are in the obs page; no N-of-1 trial exists yet.
- **`ph` is not literally a photon** (GLASS.md's honesty line), and
  **grows served is the one strip number taken from the broker**.
- **The real backend's ABI 2 brief is exercised only at test 5**, as
  Stage 4's `--bare` lesson prescribes; `claude_backend.grow(abi=2)` has
  never been run.
- **A GLASS.md wording defect stands** (below): the frozen checker's
  expectation is the operative criterion.

**The stop, and the freeze opened once — item 12b.** A defect in the
frozen `broker/twin.py`, found at item 13's first probe: `judge` reads
the conversation surface under the key `conversation`; `rehearse` stored
it as `conv`. Every rehearsal that reached the seventh criterion died
with a `KeyError` instead of a verdict and the broker's connection closed
without an answer. Two lines. The session stopped at the scope guard
(commit `4e59ffe`), wrote the diff unapplied at
`stage6/out/twin.fix.patch` (gitignored, so its text is also here) and
verified it on a scratch copy of the twin against all four candidates
above. **Cowork verified the diff against the frozen file — the two
renamed keys match the one read at the judge, no criterion is weakened,
the nine phrases stand — and the owner applied it by his own hand with
`git apply` at the repo root, 2 September 2026.** Item 12b commits it
with the payload table re-run (814, 0 wrong). The freeze was opened for
exactly that change and nothing else — the second such opening in the
project's history, the first being Stage 5 item 8b. The diff, for the
record:

```
--- a/broker/twin.py
+++ b/broker/twin.py
@@ -304,7 +304,7 @@
     ev = {"ready": False, "lines": [], "errs": [], "echo": None, "delivered": False,
           "b": False, "c": False, "notes": None, "listener_error": None,
-          "obs_b": None, "obs_c": None, "conv": None, "choices": None,
+          "obs_b": None, "obs_c": None, "conversation": None, "choices": None,
           "name": name, "after": None, "lines_want": lines}
@@ -349,7 +349,7 @@
                         ev["obs_b"] = drv.read_obs(obs_addr)
-                        ev["conv"] = drv.read_surface(ev["obs_b"]["conversation"])
+                        ev["conversation"] = drv.read_surface(ev["obs_b"]["conversation"])
                         ev["choices"] = drv.read_surface(ev["obs_b"]["choices"])
```

**One wording defect in the frozen `stage6/GLASS.md`, for the owner's
judgement, no code depends on it:** under "Running an app", the closing
sentence says "if the cursor is not at column 0 a fresh line is started
and a prompt drawn". The prompt is already live while an app runs (that
is the point of the ring), so on Esc the cursor is always past column 0,
and the frozen checker's screen C expects **no** extra prompt line between
`> mid` and `> ? ping`. The guest does what the checker and the sentence's
last clause say — the conversation comes back exactly as it was — and
the sentence should lose its middle clause when the owner next opens
that file.

**Things that bit this ring, now in CLAUDE.md's gotchas:** NASM
under `default rel` cannot make `[label + reg]` RIP-relative and silently
emits the label's absolute 32-bit address — the RVA, not the loaded
address — so a dirty flag went to low RAM and nothing painted (the Stage
5 idiom, `lea` then index, is the rule); `mul` clobbers RDX; a patch that
appended a block after itself left the live copy of `kbd_next` without
its counter; QEMU's default VGA carries an EDID naming 1280x800; four
probes on one image hit the lock again.

## Ring 6b — the store of plans · opened 3 September 2026

`stage6/plan-6b.md` was approved on 3 September 2026 with Cowork's four
amendments (A1 every app draws its starting state in `init`, and the
fixtures run in the twin before they freeze; A2 the owner's two changes to
the calculator's intent; A3 the no-broker launch compares two obs reads;
A4 `install` with no plan name is refused before any call) and all ten
deviations accepted. **The owner's experiment for this ring: Fable 5.1 at
medium effort implements**, to be compared with Opus at high (Stages 0 and
1) and Fable at high (Stages 2 to 6a); Cowork reviews to the same standard
as every ring. Item 0 (this record and the plan's commit) is done; the
items follow one commit each, exactly as the plan says.

**The one edit to `stage6/spec.md` (item 2, amendment A2):** the owner
approved, at the 6b plan gate, two changes to the calculator's intent in
the appendix — the line shows `0` before anything is typed and after `c`
clears; dividing by zero shows `error` until the next key, which clears
it, and numbers over nine digits show `error` the same way. The appendix
was edited to say so and `plans/calculator.md` copied from it byte for
byte; the choices and the five tests are exactly as the spec first wrote
them.

### Ring 6b — the build, item by item

**What grew, on ring 6a's body** (`stage6/stage6.asm`, items 9–11):

- **The second disk** — `pci_scan` records the first virtio-blk as the
  notebook's disk and the second, by drive order (PCI device order,
  measured), as the home image; `blk_rw` drives either by its device
  block; the home has its own rings. Without a second disk the machine
  is ring 6a's line for line — ring 6a's frozen gate boots the same
  binary with one disk and stays green.
- **The home image** (`stage6/HOME.md`, frozen) — `GERMHOME` header,
  sixteen 256-byte entries (name, the current build's size, extent and
  SHA-256, the previous build the same, the frame's choice slots), the
  builds from sector 9; formatted on first boot, scanned on every boot
  (validity by the document's rule, the next free sector recovered by
  scanning, no count in the header); line twelve `S6: home <N> apps`.
- **The install** — an app frame with `installed` 1 is written to the
  home image before it runs: the blob's sectors first, then the entry's
  table sector (replace keeps the previous build); the SHA-256 is the
  guest's own (`sha256` in the guest, verified on the host against
  `sha256sum` for nine inputs before it ran there); `installed <name>`
  on the console; full or absent home says so, counts an error, and the
  app runs anyway. `installing` on the strip while an `install` request
  waits.
- **The launch** — `! <name>` for a valid entry reads the build from
  disk, hashes it, checks the entry (a mismatch refuses, loudly),
  synthesises the header and runs it exactly as a delivered app — with
  nothing on the wire and neither grows counter moved. `! undo install
  <name>` swaps the two builds. The choices row at the prompt names up
  to three installed apps as `! <name>`.

**The broker** (`broker/plans.py`, frozen; item 3) subclasses the frozen
`Glazier` and drives the frozen twin through amendment A2's seams
(`extra_args` for the home drive at `stage6/out/rehearsal/home.img`,
`lines=17`, `after=` the plan's tests), sets `twin.VGA_ARGS` to
1920x1080 so the twin is the machine again, reads `plans/<name>.md`
(`stage6/PLANS.md`, frozen: the name alphabet, Intent, Choices, the five
verbs with their exact grammar and how the twin runs each), keys the
germline by the plan's hash and any amendment at the door (`! install
echo, but big`), delivers with `installed` 1 (from the germline too), and
refuses a failed test in the plan's own words: `rehearsal failed: expect
"a"`. `install` with no plan name is refused before any call (A4). The
unfrozen backend gained the plan brief. **The two fixtures ran for real
in the twin before the freeze (A1):** `echo.bin` passed all nine
criteria and its five verbs, `liar.bin` failed at `expect "a"`.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — seventeen `S6:` lines with `S6: home 0 apps` twelfth on two fresh disks at 1920x1080 (console 120x67); the home image parsed from the host as formatted and empty; the same image booted again byte-identical; one disk gives ring 6a's sixteen | **PASS** |
| 3 | The install, mocked — `! install echo` rehearsed against the plan's tests in the twin (seventeen lines, the hook's verdicts in the log), `installing` on the strip meanwhile, the frame with `installed` 1, `installed echo` in the conversation, the app in its panel, the home image holding exactly that build with the guest's hash equal to hashlib's, the germline's provenance naming the plan and its hash, `! echo` on the choices row at the prompt; at `-smp 2` and `-smp 8` | **PASS** |
| 4 | The store keeps its word — a reboot with **no broker**: `S6: home 1 apps`, `! echo` on the row, `! echo` run from disk with `wire_conns` 0 and the byte counters unchanged between a read after ready and a read after the launch (A3), an undo with nothing to undo refused; then `! install liar` refused `rehearsal failed: expect "a"` after two rehearsals, `! install echo, but big` replacing (4096 bytes), `! install echo` served from the germline with `source` 1 and `installed` 1 replacing again, `! undo install echo` swapping the previous build back, `! echo` running it — both extents hash-checked from the host, the strip against the page (`err 001`, `g 001/001`) | **PASS** |
| 5 | **Oracle — Wajira, real broker** — `! install calculator`; a sum; reboot with the broker off; `! calculator`; the sum again | **PASS — confirmed 3 September 2026** |

**What the oracle showed** (`history/2026-09-03-ring6b-calculator-installed.png`,
`history/2026-09-03-ring6b-calculator-offline-launch.png`): the real
backend built the calculator from `plans/calculator.md`'s intent and the
twin rehearsed it against the plan's five tests in one exchange of 72
seconds — `w 001 071881` on the strip; `installed calculator`, the
plan's choices `= result` and `c clear` on the choices row, a sum done.
Then the reboot with no broker: `S6: home 2 apps` — the gate's echo
fixture shares `stage6/out/home.img` with the oracle — `! calculator` on
the choices row, and the launch from disk with `wire_conns` 0 and `io
000000/000000`: nothing on the wire, as HOME.md promises.

**The oracle's own evidence is still on the disk:** `stage6/out/home.img`
was set aside as `stage6/out/home.oracle.img` (gitignored, as Stage 3 did
with its notes) so the next gate run, which rewrites `home.img`, does not
erase the first calculator installed from a plan. The harness never
touches that name.

Tests 1–4 were committed **red** before any of the ring's guest code and
went green where the plan predicted: tests 1 and 2 at item 9, tests 3
and 4 at item 11. The gate is eight boots of its own plus six rehearsals,
about twelve minutes, and refuses to run while anything listens on 9999
or 9998.

**On this build:** region `0x4ce080`, obs page `0x4cd000`; echo's first
build lands at sector 9, the padded one at 10–17, a re-install at 18;
an install of a 121-byte build is two disk writes and a launch two reads.

**Caveats carried forward:**

- **Everything ring 6a carried.** One app at a time, no watchdog, the
  glass core the first AP, the trials recorded for, not run.
- **Space behind an abandoned build is not reclaimed**; sixteen entries;
  a name matches exactly, byte for byte.
- **Drive order is the contract** for which disk is the notebook and
  which the home; a foreign image on the second slot is formatted.
- **A home launch counts in neither `g` field** (the obs page is
  frozen); the mode word and the conversation record it.
- **The twin rehearses installs with `installed` 0** (the frozen
  listener); the write to the home image is proven by the gate's guest.
- **`press` cannot press `` ` `` or `~`** (they do not arrive through
  the monitor); `expect` matches anywhere on the panel, so a plan's
  intent should say what else is drawn.
- **The real backend's plan brief is exercised only at test 5.**

**Things that bit this ring, now in CLAUDE.md's gotchas:** a counter
lives in the process that holds it (the freeze opening below); a lookup
that copies its argument must give it back (RSI/ECX after `rep movsb`);
`lodsb` sets AL only.

### Ring 6b — the record of the build

Part 1 is done and frozen: `stage6/PLANS.md` and `stage6/HOME.md` (item
1), the three plans and the echo and liar fixtures (item 2 — the
calculator copied from the spec's appendix after the owner's A2 edit),
`broker/plans.py` and the backend's plan brief (item 3 — both fixtures
rehearsed for real in the twin before the freeze, echo passing all nine
criteria and five verbs, liar failing at `expect "a"`), `stage6/test-6b.sh`
and `stage6/checkplans.py` with tests 1–4 written red (items 4–7), the
freeze of twelve paths with the payload table at **1072 payloads, 0
wrong** (item 8). Part 2: item 9 (the second disk by drive order,
`blk_rw` on a device block, HOME.md's format-or-scan, line twelve —
tests 1 and 2 green, ring 6a's gate and Stages 0–5 green); item 10
(SHA-256 verified on the host against `sha256sum` for nine inputs before
it ran in the guest, the install write, `installing` on the strip — tests
1 and 2 green, test 3 green but for the choices row, ring 6a and Stages
0–5 green).

**Item 11 stopped at the scope guard, 3 September 2026, before its
commit.** The `!` dispatch (`undo install
<name>`, a launch from the home image with the hash checked and a
synthesised header, else the broker), the choices row with up to three
installed apps, `run_app` leaving the grows counters alone on a launch.
With it, `./stage6/checkplans.py --install 2` passes whole, and
`--store` passes **every check but three numbers**: boot C's record
expects `generation_calls` 3, 4, 4 for the liar, the amended re-install
and the germline re-install, but the checker itself stops the mock after
boot A and starts a fresh one for boot C, so the counter restarts and
the broker truthfully records 2, 3, 3. The frozen checker is wrong by my
own hand (the plan's decision 12 counted across boots as if one broker
served them); the guest is right. Per the plan's scope guard the frozen
file is not edited: the fix is written unapplied at
**`stage6/out/checkplans.fix.patch`** (three counts and one message
line; `git apply --check` passes), and a scratch copy of the checker with
that patch applied was run against the guest: **`the store: kept its
word`** — every other assertion of test 4 (the no-broker launch with
the wire counters unchanged, the liar refused `rehearsal failed: expect
"a"`, the amended re-install, the germline re-install, the undo
hash-checked from the host, the strip against the page) passes as
written. Item 11's guest diff is in the working tree and copied to
`stage6/out/item11.diff` (312 lines). One defect was found and fixed on
the way: `home_lookup_name` clobbered RSI and ECX, so an unknown `!`
body reached the broker as an empty one (`nothing to grow`) — fixed by
preserving both.

**The freeze opened once — item 10b, 3 September 2026.** Cowork
verified the diff against the frozen checker: the counts 2, 3, 3 are
what a fresh mock truthfully records for boot C, and no criterion is
weakened. **The owner applied it by his own hand with `git apply` at the
repo root**, and item 10b commits it with the payload table re-run
(1072, 0 wrong). The freeze was opened for exactly that change and
nothing else — the third such opening in the project's history, after
Stage 5 item 8b and ring 6a item 12b. The diff, for the record: the
three `generation_calls` expectations in `run_store`'s boot C (3 → 2,
4 → 3, 4 → 3) and the message line that reports them. **Item 11 then
committed with all four tests green** at both `-smp` values, ring 6a's
gate and Stages 0–5 green; item 12 is this handover, README's ring 6b
section, CLAUDE.md's build block (Stages 5, 6a and 6b) and three
gotchas, the payload table re-run (1072, 0 wrong).

## Ring 6c — the pointer · opened 4 September 2026

`stage6/plan-6c.md` was approved on 4 September 2026 with Cowork's three
amendments and three nits (A1 test 1 goes green at item 9, test 2 at item
10, test 4 at item 11, test 3 at item 12; A2 no count in the frozen checker
is a hand-written literal — `expected_counts(steps)` derives packets, clicks,
mouse bytes and keys from the step list and `hits` from a per-step flag
written beside the press it describes; A3 a click on an installed app's
`! <name>` acts only on an empty prompt line, else it is a click and not a
hit and types nothing; the GLASS.md draft opens with a blank line;
`cell_repaint` reads its bounds from the four surface descriptors; item 0
removes the review copy) and all eleven deviations accepted. **The model for
this ring: Fable 5.1 at high effort**, the owner's decision; Cowork reviews
to the same standard as every ring. Item 0 (this record and the plan's
commit) is done; the items follow one commit each, exactly as the plan says.

**The shape, from the plan** (its environment table holds the measurements
behind every choice): `S6: mouse ready` is printed once, serial only, when
the mouse first speaks — no honest hardware fact can hide a PS/2 mouse from a
QEMU guest that keeps its keyboard, and the frozen gates count lines exactly
— while the boot-time identification lives in the obs page (`mouse_id`);
the fifth callback is announced inside the blob (`POINTER2` at offset 16, a
`u32` `point` offset at 24; no existing blob carries the magic); the cursor
and the strip's `pt`/`pk`/`cl` field at column 88 appear only once a packet
has arrived, so a machine whose mouse never moves is ring 6a's to the pixel;
the obs page's pointer fields run from `0x240` to `0x2BF`; the i8042 handler
keeps the position and rings whole packets; a click's synthetic keys take
the typed key's path through one `handle_key`; a new fixture `point app`
(`stage6/pointer.asm`) and a new module `broker/pointer.py` subclassing the
frozen `Installer`; the 6c gate at 1920x1080 with two disks, `-smp 2` and
`-smp 8`, about eight minutes, mock only.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — seventeen `S6:` lines and the frozen 6a strip and surface checks passing before any packet, `mouse_id` 1 and the i8042 command byte (`0x77` read, `0x47` written) in the page; one `mouse_move`, then eighteen lines with `S6: mouse ready` eighteenth and nothing else after `keyboard ready`, the arrow at the page's cell, every other cell its surface's, `pt` within budget, the strip's third field equal to the page; at `-smp 8` and `-smp 2` | **PASS** |
| 3 | The pointer, driven by the monitor — a click on `? ask` types the marker; `! point app` rehearsed and run; three buttons in its panel draw `1`, `2`, `3` where they landed; `c clear`, `Tab prompt`, `Tab app`, a gap and `Esc exit` clicked; the frozen test app clicked on twice harmlessly; the record three connections (a click puts nothing on the wire); every count derived from the events (47 keys, 11 clicks, 8 hits; `pk 0107 cl 011` on the strip); at `-smp 2` and `-smp 8` | **PASS** |
| 4 | The truth about the pointer — the checker's and the twin's commands inspected; the six fixtures reproduced and only the point app carrying `POINTER2`; the pre-packet screen judged by the **frozen** 6a `check_strip` and `check_surfaces`; a 36-move sweep with the arrow at the page's cell, exactly one arrow, the cell it left restored and `pt` under two frame slots at nine screendumps; three presses on an empty spot (3 clicks, 0 hits); `! install echo`; `! echo` clicked with `x` on the line (a click, nothing typed), Backspace, clicked again (the launch from disk, the wire counters unchanged); the strip's field the page | **PASS** |
| 5 | **Oracle — Wajira, real broker** — clicks his way through the choices row and into the calculator, along every edge and into the corners | **PASS — confirmed 5 September 2026** (first run found the edge defect, fixed as item 12c; second run clean) |

**On this build** (5 September 2026, `-smp 8`, 1920x1080): the binary is
36,864 bytes; the i8042 command byte OVMF leaves is `0x67` (read as `0x77`
after the guest's own two port-disables), written `0x47`; the mouse
answers `FA AA 00`; `pt` after a single move 3.4 ms at `-smp 8` and 14.4 ms
at `-smp 2`, worst across a 36-move sweep 16.2 ms — one frame slot; every
`mouse_move` within 127 counts is one packet, `mouse_button` one packet;
`mouse_hw` never above 2 in the gate. The gate is five boots of its own
plus five rehearsals, about nine minutes.

**Caveats carried forward:**

- **Everything ring 6b carried.** One app at a time, no watchdog, the glass
  core the first AP, the trials recorded for, not run.
- **A mouse that never moves never announces itself**: `S6: mouse ready` is
  printed on the first packet, serial only; the boot-time identification is
  the obs page's `mouse_id`. On Stage 7 metal the page is where to look.
- **Button presses only**: no drags, no releases and no moves are delivered
  to `point`; there is no acceleration; the overflow bits are ignored.
- **The choices row's targets are text spans**, not drawn targets; button 1
  clicks the row; a launch item acts only on an empty prompt line.
- **The strip's third field is cut at 1440x1440** (`pt` alone fits in the
  three spare columns), as the strip was always cut at a narrow screen.
- **The twin never sees a mouse**: `point` is proven on the machine by the
  gate, and a rehearsal that moved the mouse would put the eighteenth line
  into the echo the eighth criterion demands byte-exact.
- **Presses made while the machine is busy are dropped** with the keys typed
  then (`finish_line`'s discard); the position stands and the cursor is live
  throughout, because the handler keeps it.
- **The real backend's `point` paragraph is exercised only at test 5**, as
  every ring's brief has been.

**Things that bit this ring, now in CLAUDE.md's gotchas:** the order of
the three reads around a screendump (surfaces, screendump, page) is itself a
criterion — the freeze opening; two devices on one i8042 need the status
byte read before port 0x60, and command-byte bit 5 set means *disabled*;
a serial line after `keyboard ready` must bypass the tee.

### Ring 6c — the build, item by item

Part 1 so far: **item 1** — GLASS.md's ring 6c section (416 lines) written
to `stage6/out/glass-6c-section.md` and appended by the owner's own hand;
the first 777 lines proven byte-identical (`cmp` against `HEAD`, the same
SHA-256 `f5f9f092…`, zero lines removed, one hunk of additions from line
775); the section's Python run from the appended file against the frozen
6a code. Running it caught two slips in the plan's prose (an item after two
gaps starts at column 17, not 16; the 6a example row ends `.1`), corrected
in `stage6/plan-6c.md`. **Item 2** — the fixture `stage6/pointer.asm` and
`pointer.bin` (186 bytes, SHA-256 `abbcd0a1c99424fd…`; offsets 28, 47, 48,
98, `POINTER2`, `point` at 99), `.gitignore`'s exception; the frame
round-trips through the frozen `parse_response`; **rehearsed for real in
the frozen twin** at 1440x1440 with one disk on the committed ring 6b
image: all nine criteria pass in 14 s (`steps 325`, `step_worst 0.0 ms`,
`frame_worst 3.1 ms`). **Item 3** — `broker/pointer.py`: `Pointer(Installer)`
with the section's Python verbatim, the one new canned request `point app`,
`rehearse_point` refusing a five-callback blob whose offset lies outside
`[28, L)` before any twin boot (`rehearsal failed: the point offset lies
beyond the blob`), `--rehearse-app`; the backend's ABI 2 brief gains
`POINT_RULE` and the section's "five callbacks" text lifted from GLASS.md.
Proven on the host with no guest and no call (the display seam, the
helpers, a stub rehearsal delivering GLASS.md's frame and the germline
serving it with `source` 1, the bad offset refused with no boot, the mock
over the wire on a throwaway port: `ping`/`pong`, `x` refused, `install
nothing` refused with no call, `point app` twice into a twin with no image),
then **rehearsed for real through this module's twin** — 1920x1080, the
home drive, seventeen lines, the committed ring 6b image — all nine
criteria in 14.3 s. The twin never moves the mouse. **Item 4** —
`stage6/test-6c.sh` with test 1 (the 6c MAC `52:54:00:a1:06:03`, the
display, the port refusals, the summary with the two commands and the grab
hint). **Item 5** — `stage6/checkpointer.py`: the driver with `mouse`,
`button`, `moveto` and `serial` steps and a pointer model (the centre at
boot, every move within one packet), `expected_counts(events)` (A2: every
count derived from the emitted events, `hits` from the per-step flag),
`check_boot_lines` with this ring's MAC, `strip_mouse_line`,
`check_arrow_at`, `check_no_arrow`, `check_surfaces_except`,
`check_cell_restored`, `check_strip_6c`, `check_i8042`, and `--serial`
(test 2). Red on the ring 6b binary as it must be: before the move the
frozen `check_strip` and `check_surfaces` pass and the page's `mouse_id` is
0 (want 1); after one `mouse_move` the lines are still seventeen, no mouse
line, `packets 0`, no arrow, the strip without its field. **Item 6** —
`--point` (test 3): the click on `? ask` typing the marker, `! point app`
rehearsed and run, three buttons in its panel drawing their digits, `c
clear`, `Tab prompt`, `Tab app`, a gap and `Esc exit` clicked, the frozen
test app clicked on harmlessly, the record with three connections and the
germline with two entries, screen D with the strip's field; every target
column from the section's `choice_targets`, every count from
`expected_counts`. Red on the ring 6b binary: no mouse line, the `?` never
typed (the line became the note ` ping`), no digits, the counters zero.
**Item 7** — `--truth` (test 4): the argv assertions on the checker's and
the twin's commands; the six fixtures reproduce their binaries and only the
point app carries the magic; the pre-packet screen judged by the **frozen**
`check_strip` and `check_surfaces` (they pass on the ring 6b binary, as
deviation 4 predicted); a 36-move sweep through the empty app panel with
nine screendumps — the arrow at the page's cell, exactly one arrow, the cell
it left restored, `pt` under budget; three buttons on an empty spot; `!
install echo`; the launch item clicked with `x` on the line (a click, no
hit, nothing typed — A3), Backspace, clicked again (the launch, the wire
counters unchanged); screen D with the strip's field against the page. The
6c checker's own germline check for a plain grow expects the twin's
seventeen lines (the frozen 6a helper expects sixteen). Red on the ring 6b
binary as it must be. `stage6/test-6c.sh` now runs all four tests.
**Item 8** — the freeze: `PROTECTED` grows `stage6/pointer.asm`,
`stage6/pointer.bin`, `broker/pointer.py`, `stage6/test-6c.sh` and
`stage6/checkpointer.py` (GLASS.md was frozen at 6a; its 6c section went in
by the owner's hand); `payloads.py` gains the ring 6c group — the battery on
each path, the `-o` side door, the owner's append denied, the measured
allowances — **1206 payloads, 839 denied, 367 allowed, 0 wrong**; the
freeze demonstrated live with one denied append. Part 1 is done: tests 1–4
exist, tests 2–4 are red on the ring 6b binary, and every criterion is
frozen. Part 2, the guest code, begins at item 9.

**Part 2 so far — item 9** (`stage6/stage6.asm`): the i8042 configured for
the first time — both ports off, the command byte read (`0x77` after the
two disables; OVMF's `0x67` with them clear) and written **`0x47`** (both
interrupts on, both ports enabled, translation kept), `A8`, the mouse reset
(`FA AA 00`, `mouse_id` 1), defaults, reporting on, drained, all bounded by
the PIT; the PIC's masks `0xF9`/`0xEF`; one handler body with two entries
(IRQ1, IRQ12) reading the status byte first and routing by bit 5, plus the
slave's spurious vector; `mouse_byte`'s three-byte machine in the handler —
resync on bit 3, the stamp at the first byte, the deltas applied and
clamped, the cell word stored last, the presses, one ring entry per packet
(64, drop-on-full, high-water); the pointer at the screen's centre from
boot; `mouse_next` and the main loop's second wake test; `finish_line`
dropping the mouse ring too; **`S6: mouse ready` once, serial only, through
a raw UART write** the first time the main loop sees a packet. Probed by
hand on a private copy: seventeen lines then eighteen; `mouse_move 10 20`
→ (970, 560), `200 0` → two packets, a button → one packet with `buttons`
1, `sendkey a` echoing `a` with the aux port live. Test 2 red only on item
10's assertions (the arrow, the field, the pending stamp). **The regression
chain on this binary: Stages 0–5, ring 6a (383 s) and ring 6b (395 s) all
PASS** — a mouse that never moves leaves the machine ring 6a's to the line.
**Item 10** — the cursor and the pointer's photon: `cursor_draw` as the
frame's last act (nothing until the first packet; the old cell repainted by
`cell_repaint` from the surface whose descriptor bounds contain it, the
conversation's block cursor overlaid; the arrow — `01 03 07 0F 1F 0D 19
30` through `draw_glyph`, `draw_cell`'s painter with the bytes given — every
frame); `ptr_pending` snapshotted before the copies and `pointer_last` /
`pointer_worst` measured after them; the strip's third field ` pt LL.L/WW.W
pk NNNN cl NNN` from column 87 once `packets` is non-zero, `strip_put_row`
taking the row's length. **Test 2 green at `-smp 8` and `-smp 2`**: after
one move the arrow at the page's cell, every other cell its surface's, `pt`
3.4 ms and 14.4 ms, the field equal to the page. Test 4's sweep, run for
information: 36 moves, 36 packets, the arrow at the page's cell and the
cell it left restored at all nine screendumps, `pt` worst 16.2 ms — one
frame slot; only the clicks (items 11–12) fail. **Item 11** — the click:
`handle_key` lifted out of the main loop (the same instructions, `ret` for
`jmp main_loop`), so a click's synthetic keys take a typed key's path;
`click_dispatch` counting every press in `clicks`, a left press on row `R−2`
searched in the **hit table** (`hit_table`, up to five entries of first
column, last column, kind, argument, rebuilt by `choices_update` beside the
row it writes — the markers, the home entries as launches, the app's keys,
Esc and the Tab items), the press's stamp as the key's stamp, a hit counted
and its key handled; a launch item typing `! <name>` and Enter **only on an
empty prompt line** (A3), else a click and no hit; the gaps, the other
buttons and the other rows nothing; `click_panel` a stub for item 12.
**Test 4 GREEN**: the frozen 6a checks on the pre-packet screen, the
36-move sweep, three presses on an empty spot (3 clicks, 0 hits), `! echo`
clicked with `x` on the line (a click, nothing typed), Backspace, clicked
again (the launch from disk, the wire counters unchanged), the strip's field
against the page. Test 3 red on `point` alone — and on one defect of the
frozen checker's own, below.

**The stop at item 11, 5 September 2026 — a defect in the frozen
`stage6/checkpointer.py`, my own hand.** `--point`'s final steps read
`("shot", D), ("surfaces", "d"), ("obs", "d2")`: the screendump is taken
*before* the first page read, so `check_strip_6c`'s rule that the strip's
`up` and `frames` lie between the two reads can never hold (the screen
showed `up 000069`, `fr 004192` against reads of `000070`/`004220` and
`004235`). `--serial` and `--truth` have the order the frozen 6a and 6b
checkers use — surfaces, then the screendump, then the page — and pass.
Per the scope guard the frozen file is not edited: the one-line reorder was
written unapplied at **`stage6/out/checkpointer.fix.patch`** (`git apply
--check` passed) and its text is below for the record; a scratch copy of
the checker with the patch applied proved item 12 meanwhile. No criterion is
weakened: the same three reads, in the order every frozen checker takes
them. **The owner applied it by his own hand with `git apply` at the repo
root, 5 September 2026; item 11b commits it with the payload table re-run
(1206, 0 wrong)** — the fourth opening of the freeze in the project's
history, after Stage 5 item 8b, ring 6a item 12b and ring 6b item 10b, each
for exactly one change.

```
-            ("shot", shots["d"]), ("surfaces", "d"), ("obs", "d2"),
+            ("surfaces", "d"), ("shot", shots["d"]), ("obs", "d2"),
```

**Item 12** — `point` and the fifth entry: `app_valid`'s rule for the magic
and the offset (`bad component frame` outside `[28, L)`), `run_app`
recording `app_has_point` from the blob in the region (a delivery and a
home launch alike), `app_call` keeping the callback's three arguments (its
scratch pointer moved to R11), `click_panel` calling `point(row, col,
button)` once per button newly pressed inside the panel of an app that
announces it, one hit each; a four-callback app clicked on without effect.
**All four automated tests green at `-smp 2` and `-smp 8`** — test 3: the
click on `? ask` typing the marker, `! point app` rehearsed and run, three
buttons drawing `1`, `2`, `3` at the clicked cells, `c clear`, `Tab prompt`,
`Tab app`, a gap and `Esc exit` clicked, the frozen test app clicked on
harmlessly, screen D with `pk 0107 cl 011`, 47 keys, 11 clicks, 8 hits, every
count derived from the events; the point app rehearsed by hand through
`broker/pointer.py` on this image, nine criteria in 14.0 s; Stages 0–5, ring
6a and ring 6b green on the same binary. The binary is 36,864 bytes.

**Item 12b — Cowork's pre-oracle review, one defect, fixed before the
oracle.** `click_panel` kept its loop state — the panel row, the column,
the pressed bits, the button number — in R12–R15 across `call app_call`;
`app_call` preserves nothing but RSP and GLASS.md lets an app clobber every
other register, so after `point` returned the loop could run again on
garbage. It passed the gate only because `pointer.asm` preserves R12 and
RBX, which the contract does not require of a grown app. The fix: the four
registers pushed before the call and popped after (`app_call` restores RSP
from `saved_rsp`, so the pushes are still there). Two nits taken:
`mouse_init` reads the command byte back with `20` after writing it, as the
section says, a confirmation only (`i8042_cmd`'s meaning unchanged); the
README's oracle paragraph says `! point app` is the mock's request. A gotcha
in CLAUDE.md: nothing survives a call into grown code but memory and the
stack. Verified by hand on a private copy with the mock — five clicks in
the point app drew `1`, `2`, `3`, `1`, `2` where they landed (5 hits), three
in the test app left its known picture — then the gate whole and every
earlier gate, all green (`stage6/out/regress.item12b`).

**Item 12c — the oracle's finding, fixed before the oracle again; the fifth
freeze opening.** Wajira moved the mouse along the bottom edge of the
1920x1080 window and fragments of the arrow stayed behind under the choices
row. Cowork confirmed the cause in the code: 1080 is not a multiple of 16,
so the console has 67 rows over 1072 pixels and 8 spare rows below;
`mouse_byte` clamped `ptr_y` to the mode (1079), the cell word named row 67,
`cursor_draw` painted the arrow half past the screen and `cell_repaint`
found no surface owning row 67 to repaint. The gate never saw it: its sweep
stayed inside the app panel. Reproduced on a private copy through the
monitor: 600 down from the centre gave `ptr_cell` row 67 and 40 foreground
pixels in rows 1072–1079; a sweep along the edge and back left 200 (five
ghosts). **The owner's two decisions:** the pointer is clamped to the
console's cells, `0 … 16C−1` and `0 … 16R−1`, never to the mode; and row
`R−1`, the blank row under the choices row, is the row's margin — a button-1
press there is judged by its column exactly as one on row `R−2` (Fitts: a
slam to the bottom edge hits the target, not a dead row). Both change frozen
text: **the two patches were written unapplied — `stage6/out/glass-6c-edge.patch`
(three hunks in the ring 6c section: the clamp sentence, the two obs rows,
the click table's row for `R−1`; the section's Python is column-based and
needed no change) and `stage6/out/checkpointer.edge.patch` (the model's
clamp; in `--truth` eight clamped moves to the corner, the arrow at
`(R−1, C−1)` and nowhere else, the position the console's last pixel, every
region its surface's; the two launch clicks moved along the bottom edge to
row `R−1`) — checked with `git apply --check` and applied by the owner's own
hand at the repo root, 5 September 2026;** the applied diffs were verified
equal to the patches line for line. The guest: `mouse_byte` clamps to
`scr_cols·16−1` and `scr_rows·16−1`; `click_dispatch` takes a button-1 press
on `scr_rows−1` as one on `scr_rows−2` for the hit test. After the fix, on
the probe: 600 down gives row 66, zero pixels below the console, zero after
the edge sweep; a bottom-edge click over `? ask` types the marker and one
over `! echo` launches it (`mode 3`, `name echo`). Then the gate whole (the
corner: the pointer at (1919, 1071) in cell (66, 119), the arrow whole there
and nowhere else), every earlier gate and the payload table, all green
(`stage6/out/regress.item12c`).

## Stage 7 — Metal · opened 9 September 2026 · closed 18 September 2026

`stage7/spec.md`, approved by the owner on 9 September 2026 with every
recommendation taken and decision 5 amended (the HP plugs into the home
switch beside mlrig; mlrig's LAN port carries 10.0.2.4/24 as a second
address and answers the guest's ARP across the switch). The policy gate
re-checked the same day: `claude -p` still draws from the subscription, no
API keys anywhere; next re-check at the Stage 8 gate. **The patient: the
HP Compaq Elite 8300 SFF** — Q77 AHCI SATA (no drive fitted yet), Intel
82579LM (`6C:3B:E5:3B:86:45`), PS/2 keyboard and mouse, COM A on the rear
panel, Intel HD graphics, AMI Aptio UEFI with Secure Boot off and USB
first, four cores, 8 GB. Patient two, later, the ThinkStation P330. Three
rings, each a fresh session with its own plan gate and its own frozen
tests: **7a the disk** (an AHCI driver; notes and home on one SATA disk
under a GPT the guest writes), **7b the wire** (an e1000e driver; the cage
becomes the home switch through `broker/relay.py`), **7c the metal** (the
EDID guard, the i8042 cold init, the stick, the flash by the owner's hand,
every stage re-proven on the HP). The N-of-1 trials ring comes after the
metal. The Stage 6 binary and gates are untouched: Stage 7 is
`stage7/stage7.asm`, copied from `stage6.asm` at ring 7a item 1 with the
prefix `S7:`, drivers swapped, and Stages 0–6 stay green forever on their
own binaries.

## Ring 7a — the disk · opened 9 September 2026

`stage7/plan-7a.md` was approved on 9 September 2026 with Cowork's four
amendments (A1 the port-selection rule: every SATA port identified, the
port holding a recognised GermOS table chosen, else the port whose first
two sectors are all zero and that disk formatted, else `ERR: no GermOS
disk and no blank disk` naming each port — a foreign table, an MBR, a boot
sector or a torn table is refused, never formatted; the disk line gains
the port; test 2 checks `esp.img` byte-identical around every boot and
adds a foreign-table refusal boot; A2 the twin's SATA read yields `notes
None` and a log line on any error, never an exception; A3 `broker/metal.py`
joins `PROTECTED` at item 10 after nine of nine through it, the other
three paths at item 8; A4 the BSP's xAPIC/x2APIC mode recorded at item 1)
and every deviation accepted bar the two the amendments withdraw. **The
model for this ring: Fable 5.1 at high effort**, the owner's decision;
Cowork reviews to the same standard as every ring. Item 0 (this record,
the plan's and the spec's commit) is done; the items follow one commit
each, exactly as the plan says.

**The shape, from the plan** (its environment table holds the measured
facts behind every choice): the AHCI driver per 1.3 — the controller by
class, the ABAR mapped uncached, every port with a SATA disk identified,
one command slot, `IDENTIFY DEVICE`, `READ DMA EXT` and `WRITE DMA EXT`,
polled, interrupts off, bus mastering before any address; `blk_rw` over
two partition descriptors; a GPT with GermOS's own type GUIDs and fixed
disk and partition GUIDs, so the table is a function of the sector count
and the checker compares it byte for byte with what `stage7/DISK.md`'s own
Python builds; notes at LBA 2048 and home at 34816, 16 MB each, the two
frozen formats inside unchanged; `S7: gpt written` then `S7: disk port <p>
<sectors> notes <lba> home <lba>` — eighteen lines on a blank disk,
seventeen on a recognised one, no count a literal; the frozen twin cannot
read an `S7:` guest (three literals, no seam), so `broker/metal.py` carries
`rehearse_metal`, the frozen twin transcribed and judged by the frozen
`judge`, the SATA disk through `extra_args` beside the frozen virtio notes
disk the guest ignores (proven by one deliberate `if=virtio` boot in test
2 and by the twin's image after every rehearsal); the gate at 1920x1080,
`-cpu IvyBridge`, `-smp 2`, `4` and `8`, mock only. Test 1 is green from
item 4; tests 2, 3 and 4 go green together at item 10.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — eighteen `S7:` lines on a blank disk with `gpt written` and the disk line, the table byte-identical to DISK.md's from the host and both stores freshly formatted; seventeen on the same disk, byte-identical afterwards; the twin's shape with a virtio disk beside the SATA disk, the virtio image all zero; a foreign table refused by name and never written; the boot image untouched around every boot; at `-smp 8`, `4`, `2`, `2` and `2` | **PASS** |
| 3 | The notebook on SATA — `remember me` and `on sata` typed on a blank disk, the notes partition holding exactly them byte-exact per NOTEBOOK.md, a reboot with `S7: notebook 2 notes`, nothing on the wire, both above the prompt on screen, the disk untouched; at `-smp 2` and `-smp 8` | **PASS** |
| 4 | The store on SATA — `! install echo` through the mock and a twin that formats its own SATA disk (its virtio image all zero), echo at LBA 34825 hash-checked; a reboot with no broker, `S7: home 1 apps`, `! echo` from the partition with the wire counters unchanged, the undo with nothing to undo refused; the liar refused, two re-installs, the undo swapping the builds back, both extents hash-checked from the host; screen D the truth; at `-smp 4` | **PASS** |
| 5 | **Oracle — Wajira, real broker** — one note, one reboot, `! calculator` from a home partition the real broker installed | **PASS — confirmed 9 September 2026** |

**On this build** (9 September 2026): the binary is 36,864 bytes, Stage
6's size; the AHCI function is `00:1f.2` (`8086:2922`), its ABAR at
`0x81080000` below 4 GB, the disk on port 1 beside the boot image on port
0; a blank 64 MB disk formats in one boot with thirty-eight sector writes
(the table's thirty-six and the two partitions' first sectors) and both
stores' own; the gate is twelve boots plus four rehearsals, about eight
minutes; the twin's rehearsal 14 s for the test app, 17 s for echo against
its plan; the BSP in xAPIC mode under `-cpu IvyBridge`; the payload table
1324 cases, 0 wrong.

**Caveats carried forward:**

- **Everything Stage 6 carried.** One app at a time, no watchdog, the
  glass core the first AP, the trials recorded for, not run.
- **One port, one slot, one sector a command, polled**; no NCQ, no TRIM,
  no FLUSH CACHE (a write completes when the device says so, as virtio's
  did); interrupts never enabled on the controller.
- **The backup header is written and never read**: a damaged primary is
  `torn`, refused, not recovered. **Every GUID is fixed**: the table is a
  function of the sector count alone, so two GermOS disks in one machine
  would share a disk GUID.
- **The partitions are 16 MB each at fixed LBAs**; the guest reads whatever
  a recognised table names but writes only DISK.md's layout.
- **Nothing that is not blank is ever formatted** (A1): a drive from
  another life must have its first two sectors zeroed by the owner's hand
  before the first boot — ring 7c's `METAL.md` will say so.
- **OVMF writes `NvVars` into the ESP on every boot**, so "the boot image
  untouched" means what the guest must never do to it: sector 0
  identical, no table over it, `BOOTX64.EFI` identical.
- **The frozen twin's virtio notes disk stays in every rehearsal**,
  ignored by the guest and asserted all zero; `rehearse_metal` is the
  frozen twin transcribed (plan deviation 1), judged by the frozen
  `judge`, whose log line says "S6: lines" whatever the prefix.
- **The `home_present` branch is dead code**: always 1 on a GermOS disk.
- **The real backend is unchanged** this ring and exercised only at test 5.

**Things that bit this ring, now in CLAUDE.md's gotchas:** a table of
addresses in data is a table of RVAs (the stripped-relocations trap, its
other form); OVMF writes to the ESP on every boot; the twin always has two
SATA disks, so a driver chooses by what a disk holds and never writes one
that is not blank.

### Ring 7a — the build, item by item

**Item 0** — this record; `stage7/plan-7a.md` and `stage7/spec.md`
committed. **Item 1** — `stage7/stage7.asm` (the ring 6c source with every
`S6:` made `S7:`, twenty-five literals and comments, and a Stage 7 header
above Stage 6's own), `stage7/mkimage.sh` (the recipe retargeted; 36,864
bytes, the same size as Stage 6's). The environment, measured on private
copies under `stage7/out/probe7a/` with a temporary probe injected into a
copy of the source (never into `stage7/stage7.asm`, never committed):

| Fact | Measured how |
|---|---|
| **The copy boots in the twin's shape** — `-cpu IvyBridge`, `esp.img` on `ide.0`, a blank 64 MB disk on `ide.1`, the frozen twin's blank virtio notes disk, the cage, 1920x1080 — to `S7: keyboard ready` with **sixteen** `S7:` lines at `-smp 2`, `4` and `8` (one virtio disk, no home line), found = woken = smp, `console 120x67`; OVMF boots `esp.img` from `ide.0` with the blank disk beside it; the SATA disk's sectors 0–1 stay zero (no driver touches it) and the virtio notes disk is formatted by the copy, as it must be | `stage7/out/probe7a/boot.sh`, six boots |
| **The BSP is in xAPIC mode** under `-cpu IvyBridge` at `-smp 2`, `4` and `8`: `IA32_APIC_BASE` = `0xfee00900` (BSP, enabled, bit 10 clear). Stage 1's x2APIC path is **not** exercised by this CPU model (A4); the i5-3570 carries the same flag and its firmware decides | the probe's `rdmsr 0x1B` |
| **The AHCI function is `00:1f.2`**, vendor:device `8086:2922` (ICH9 AHCI), class dword `0x01060102` (class 01, subclass 06, interface 01, revision 02); command register `0x0007` — memory, I/O **and bus mastering already on**, left so by OVMF's driver — status `0x0010`; **BAR5 = `0x81080000`**, a 32-bit memory BAR below 4 GB, inside the identity map (`map_mmio_2m` remaps its 2 MB page uncached) | the probe's PCI scan by class |
| **The HBA:** `CAP` `0xc0141f05` — S64A, NCQ, **32 command slots**, 6 ports, Gen 2; `GHC` `0x80000000` — **AE already set, IE clear**; `PI` `0x3f`; `VS` 1.0 | the probe, ABAR mapped uncached |
| **Ports 0 and 1 hold the two disks, ports 2–5 are empty.** Ports 0 and 1: `PxSSTS` `0x113` (DET 3 device present and Phy up, SPD Gen 1, IPM 1 active), `PxSIG` **`0x00000101`** (a SATA disk), **`PxCMD` `0x0006` — SUD and POD set, ST, FRE, CR and FR all clear: OVMF's driver stopped its ports before handing over**; `PxCLB` one list shared by every port (`0x0ea63000`, `0x0ea53000`, `0x0e833000` — moves with the boot), `PxFB` `CLB + 0x1000 + port·0x100`; `PxTFD` `0x50` (DRDY, DSC); `PxSERR` 0; `PxIS` `0x1` (a stale D2H-register bit to clear); `PxIE` 0. Ports 2–5: `PxSSTS` 0, `PxSIG` `0xffff0101`, `PxCMD` `0x4014`. **`ide.1` is port 1; `esp.img` is port 0** — exactly A1's case | the probe, every implemented port |
| **OVMF writes to `esp.img` on every boot, whether the guest touches the disk or not**: with `-bios OVMF.fd` and no separate variable store the firmware keeps its non-volatile variables in a file, **`NvVars`** (3,031 bytes), on the first FAT volume — 1,711 bytes differ between the image before and after a boot (FSInfo's free-cluster hints at sector 1, the FAT at sectors 32 and 788, the root directory at 1544, four data sectors), and no two boots leave the same bytes. **So A1's "`esp.img` byte-identical before and after" cannot be a criterion as worded**; what the guest must never do is write a table over it, and that is what test 2 will check: sector 0 (the FAT boot sector) byte-identical, `classify(esp)` still `other` (no protective MBR, no `EFI PART` at sector 1), `BOOTX64.EFI` extracted byte-identical to the build, and the refusal boot's error line naming port 0 as `other`. Recorded here for the owner and Cowork before item 5 writes the test | `md5sum` before and after each boot; `cmp -l`; `mdir` on the booted copy |
| **`blkid -p` and `partx -s` read a table built by DISK.md's Python** (a 64 MB image on the host): `PTTYPE="gpt"`, `PTUUID` the disk GUID, partition 1 `GermOS notes` 2048–34815 and partition 2 `GermOS home` 34816–67583, each 16M, with their GUIDs — the host's two witnesses agree with the document before the guest exists (item 2's evidence, measured at item 1) | `blkid -p`, `partx -s` on `stage7/out/probe7a/host-gpt.img` |

**Item 2** — `stage7/DISK.md` (505 lines): the controller and the port,
A1's selection rule in the guest's five words (`germos`, `blank`, `gpt`,
`torn`, `other`), the recognition rule, the table field by field with the
five fixed GUIDs and their on-disk order, the partitions at 2048 and
34816 (32,768 sectors each; the smallest disk 67,617 sectors), the frozen
formats inside and the HOME.md paragraph superseded, the lines (eighteen
on a formatting boot, seventeen recognising; `S7: disk port <p> <N> notes
<lba> home <lba>`), the obs words at `0x2C0`, the errors by name, the
worked example with every byte from the document's own Python, and the
Python (`build_gpt`, `parse_gpt`, `classify`, `partition_bytes`,
`check_table`). Proven on the host: the code block byte-identical to the
tested module; the CRC check value; the round trip at 131,072 sectors and
at the minimum; `classify` on the built image, zeros, `esp.img`, a foreign
type GUID and a flipped bit; the built image the one the two host
witnesses read at item 1.
**Item 3** — `broker/metal.py` (not frozen until item 10, A3): DISK.md's
Python verbatim (its three imports included, so the block matches the
document byte for byte); `twin_extra_args(workdir)` — `-cpu IvyBridge`
and a 64 MB SATA disk on `ide.1` under the twin's scratch directory;
`read_sata_notes` (A2: a missing file, a short file, a blank disk, a table
without a notebook — each a `notebook: …` log line and `None`, never an
exception); `rehearse_metal`, the frozen `twin.rehearse` transcribed with
the `S7:` ready line, line regex and obs-page regex, the SATA disk created
blank beside the frozen shape's virtio `notes.img`, the note read from the
SATA notes partition, and a log line saying whether the virtio image
stayed all zero — judged by the frozen `twin.judge`; `tests_hook_metal`
(`plans.tests_hook` with the `S7:` regex); `rehearse_metal_plan` behind
ring 6c's point-offset check; `Metal(Pointer)` swapping
`plans.rehearse_plan` for this twin around the frozen `Installer.install`;
`--rehearse-app` and `--rehearse` hand runs; Stage 7 defaults. Proven on
the host with no guest and no call: the twin's command as built (three
drives — the ESP, the frozen virtio notes disk, the SATA disk — the cage
on 9998, the 1080p device, the `ide-hd`, `-cpu IvyBridge`); a bad point
offset refused with no boot; the four A2 paths; a stub twin delivering
GLASS.md's `point app` frame and the install swap reaching the stub with
the plan and eighteen lines, `plans.rehearse_plan` restored after; the
mock over the wire on a throwaway port with a twin pointed at a file that
does not exist — `ping`/`pong`, `x` refused, `install nothing` refused at
no cost, `install echo` refused `rehearsal failed: the twin did not boot`
with two rehearsals recorded and the running call total 3 (ring 6b's
gotcha: the count is the process's). **Then the twin for real on the item
1 image** (`--rehearse-app stage6/app.bin 'test app' --lines 16`): sixteen
`S7:` lines found, the obs page found, the app delivered and run (`mode 3`,
`steps 324`, `frame_worst 3.1 ms`), both screens judged — **seven of nine
criteria pass and the eighth fails on exactly A2's path**: `notebook: no
EFI PART signature (the SATA disk holds blank)`, `virtio notes.img: WRITTEN
- 24 non-zero bytes`, `fail: no live prompt after esc (the notebook holds
None, want ['after'])`, 14 s. That failure is the ring's reason; item 9
turns it green.
**Item 4** — `stage7/test.sh` with test 1: the machine spelled once
(`-machine q35 -cpu IvyBridge -m 256M -bios OVMF`), the display, the cage
with the 7a MAC `52:54:00:a1:07:01`, `sata_drive` (the `if=none` drive
and the `ide-hd` on `ide.1`, spelled once), `fresh_disk` at 64 MB, the
port refusals, the wipes, the build, the summary with the two commands at
`-smp 4`. **Test 1 green** (deviation 10: the item 1 copy is a packed
PE32+). Tests 2–4 do not exist yet.
**Item 5** — `stage7/checkdisk.py`'s host side and test 2. The checker:
DISK.md's Python through `import metal`; the two pattern lists (eighteen
with `gpt written`, seventeen without — the expected count is the list's
length), `check_boot_lines` (the disk line's sector count the image's, its
LBAs the document's), `check_echo` under `S7:`, `extract_partition`,
`check_notes_partition` (NOTEBOOK.md's worked-example bytes),
`check_home_partition`, `check_formatted` (the table byte-exact, both
stores freshly formatted, every other sector zero), `check_recognised`,
`write_foreign` (a valid table with another type GUID, `classify` `gpt`),
`check_esp` (sector 0 identical, still `other`, `BOOTX64.EFI` extracted
identical, the size unchanged — A1's intent, given OVMF's NvVars write).
Proven on synthetic images built by the same Python: a formatted image
passes, a table without stores fails on both, a stray sector at 50000
is named, wrong LBAs are named, the foreign image is `gpt`, the item 1
boot's ESP passes `--esp` and a table written over it fails on all four
counts. `test.sh`'s `serial_check` in three modes (`blank`, `again`,
`foreign`, an optional virtio disk) with `--esp` around every boot, and
test 2's five boots: `blank` at 8 then `--formatted`, `again` at 4 on the
same disk byte-identical, `fresh` at 2, `virtio` at 2 (the SATA disk
formatted, the virtio image all zero), `foreign` at 2 (the named refusal,
the image byte-identical). **Red on the item 1 copy as it must be**: nine
lines then `ERR: no virtio-blk device on PCI bus 0` in the four
virtio-free boots; sixteen lines with `S7: disk 32768 sectors` tenth in
the virtio boot; the wrong `ERR:` on the foreign disk; the boot image
passed its check in every boot and the foreign disk stayed byte-identical.
Test 1 green.
**Item 6** — `checkdisk.py --persist` (test 3): the checker's own
`qemu_argv` (the Stage 7 machine, two drives, the cage, `-cpu
IvyBridge`), `drive` (ring 6b's step vocabulary under `S7:`; a guest that
never reaches ready has its `ERR:` line quoted), and `run_persist` — run
one on a blank disk types `remember me` and `on sata`, the echo exact, the
disk parsed from the host (the table byte-exact, the notes partition
exactly those two notes per NOTEBOOK.md's worked example, the home
partition empty); run two on the same disk demands seventeen lines with
`S7: notebook 2 notes`, nothing on the wire, both notes above the prompt in
the conversation panel through the frozen `check_region_rows`, and the
disk byte-identical. `test.sh` gains test 3 at `-smp 2` and `-smp 8`.
**Red on the item 1 copy**: run one never reaches ready — `ERR: no
virtio-blk device on PCI bus 0` quoted.
**Item 7** — `checkdisk.py --store` (test 4, `-smp 4`): `check_argv_7` (the
cage, `-cpu IvyBridge`, the display, one `ide-hd` on `ide.1` and no other
device, every drive under `stage7/out/`, no virtio drive — or exactly one
for the twin's frozen shape), applied to the checker's own command and to
the twin's as `metal.py` builds it; `start_mock` on `broker/metal.py`;
`check_install_germline_7` (an eighteen-line `S7:` rehearsal log that also
says the twin's virtio disk stayed all zero); `check_partitions` (both
stores cut from the disk and judged by the frozen `check_image` and
`check_home`); boots A, B and C with ring 6b's step lists and counts
replayed on SATA, plus this ring's own: the table byte-exact after A and
C, the twin's disk holding `after` on its notes partition with its virtio
image all zero, the whole disk byte-identical across B. `test.sh` gains
test 4 with its self-assertions on the cage, the machine, the display and
the disk strings. Proven on the host: the two argv checks pass on the
real commands and name a stray virtio drive. **Red on the item 1 copy**:
both argv checks pass, the fixtures and plans pass, the mock comes up,
boot A never reaches ready — `ERR: no virtio-blk device on PCI bus 0`.
**Item 8** — the freeze: `PROTECTED` grows `stage7/DISK.md`,
`stage7/test.sh` and `stage7/checkdisk.py` (A3: `broker/metal.py` joins at
item 10); the hook's comment says why; `payloads.py` gains the ring 7a
group — the battery on each path, the `write` denials, a heredoc and a
`sed -i` denied, the allowances (the gate, the checker's modes, the mock
and the real broker, the hand rehearsals, the Stage 7 QEMU lines of the
oracle, the checker, the gate's virtio boot and the twin, the disk and its
copies under `out/`, the two host witnesses, the probe) and the denials (a
SATA drive outside `out/`, a shorthand); the "next stage's test file" case
moved on to `stage8/test.sh`. **1302 payloads, 892 denied, 410 allowed, 0
wrong**; the freeze demonstrated live with one denied append to DISK.md.
The gate whole on the item 1 copy, for the record: test 1 PASS, tests 2,
3 and 4 FAIL, exit 1. Part 1 is done: tests 1–4 exist, 2–4 are red, and
every criterion but the twin's module is frozen. Part 2, the guest, begins
at item 9.

**Part 2 so far — item 9** (`stage7/stage7.asm`): the AHCI driver —
`pci_scan` matching class `0x010601` into `ahci_bdf` (its virtio-blk
branch gone), `ahci_find` (the command register owned before BAR5 is read,
the ABAR mapped uncached, `AE` set and `IE` clear, `CAP` and `PI` into the
obs page at `0x2C0`), `ahci_port_stop`/`ahci_port_open` (ST then FRE
awaited clear, the list, the FIS area and the table zeroed, `SERR` and `IS`
cleared, `IE` masked, FRE then ST once the task file is idle), `ahci_cmd`
(slot 0, a 20-byte H2D FIS, one PRD of 512 bytes, `PxCI` polled with PIT
breaths and bounded, `TFES` and `ERR` named), `ahci_identify` (LBA48 from
words 100–103, the sector size checked), `ahci_rw` (`READ`/`WRITE DMA
EXT`); DISK.md's selection rule in `disk_select` — every implemented port
with `DET` 3 and `IPM` 1 (a Phy still coming up given a bounded wait, an
empty port passed at once) and the SATA signature opened, identified,
classified by `disk_classify` (two sectors read; blank, other, or
`gpt_validate`'s germos/gpt/torn by the recognition rule — the header's
fields and CRC, the array read and its CRC, every entry zero or inside the
usable range, the first entry of each type into the descriptors) and
stopped again; the first germos port chosen, else the first blank (item
10's writer; at item 9 the stub falls to the refusal), else `ERR: no
GermOS disk and no blank disk - port 0: other, port 1: blank` naming each
port through `word_string` (RIP-relative leas — a first draft's table of
`dq` addresses in data printed nothing, relocations being stripped: the
standing gotcha, met again); `crc32_update` bit by bit; the two partition
descriptors, `blk_rw` over them with Stage 3's signature, `disk_rw` and
`home_rw` unchanged for their callers; the disk line; the virtio-blk
driver, its two device blocks, their rings and the request header gone,
the NIC's virtio plumbing kept. The binary is 36,864 bytes still. **Probed
by hand on private copies:** a host-partitioned disk (DISK.md's `build_gpt`
on the host) at `-smp 4`, `2` and `8` — seventeen lines with `S7: disk port
1 131072 notes 2048 home 34816`, the table recognised (the guest's CRC
agreeing with zlib's on the header and the 16 KB array), `notebook
formatted`, `home 0 apps`; `remember me` typed, the notes partition
holding it byte-exact per NOTEBOOK.md at LBA 2049, the home partition
formatted, the table untouched; the same disk again — `notebook 1 notes`,
the note above the prompt on the screen through the frozen
`check_region_rows`, the disk byte-identical across the reboot; a blank
disk refused `port 0: other, port 1: blank` and left all zero; the foreign
disk refused `port 0: other, port 1: gpt` and left byte-identical; the
twin's shape (a blank virtio disk beside the host-partitioned SATA disk) —
seventeen lines, the SATA stores formatted, the virtio image all zero; the
twin through `metal.py` on this image — its blank disk refused by name,
`virtio notes.img: untouched, all zero`, `the twin did not boot` (nine of
nine is item 10's, once the guest can write the table). A second defect of
the first draft, for the record: `gpt_validate`'s entry loop used R12,
the port loop's index — port 1 was never recorded; the validator now saves
it. The frozen `judge`'s log line says "S6: lines" whatever the prefix; the
count it reports is this twin's. **The gate on this binary: test 1 PASS;
tests 2, 3 and 4 FAIL on the writer alone** — every one starts from a
blank disk and this binary refuses one by name; test 2's foreign boot
already passes its own check (the refusal, the disk byte-identical, the
boot image untouched).
**Item 10** — the writer: `gpt_write` (a blank disk of fewer than 67,617
sectors named `disk too small for the two partitions` before any write;
the protective MBR built in a buffer, the entry array from the document's
256 bytes and zeros with its CRC, the primary header by `gpt_build_header`
— every field, the disk GUID, the CRC over the 92 bytes with its field
zero — LBA 0, 1, 2–33, `N−33` … `N−2` and the backup header at `N−1`
written one command each, sector 0 of both partitions written as zeros,
`S7: gpt written`); the selection rule's second case takes the blank
port's count for the writer and then re-opens and re-reads the disk
(`gpt_read`: a table just written that does not read back as GermOS is a
named error). **Probed by hand first** on private copies: a blank disk at
`-smp 4` — eighteen lines, `check_boot_lines` clean, the thirty-six
table sectors **byte-identical to `build_gpt`**, `remember me` on the
notes partition byte-exact, the home formatted and empty, every other
sector of the disk zero; the same disk at `-smp 2` — seventeen lines,
`notebook 1 notes`, byte-identical across the reboot; a 32 MB disk —
`ERR: disk too small for the two partitions`, the disk still all zero;
**the twin through `metal.py` — nine of nine** in 14.1 s, `notebook:
['after'] on the notes partition at LBA 2048`, `virtio notes.img:
untouched, all zero`; the echo build against its plan's five tests in the
same twin — all five `ok`, the hook found nothing, 17.2 s. Then
`broker/metal.py` frozen (A3): `PROTECTED` gains it, `payloads.py` its
battery, the `write` denial, a heredoc and a `sed -i` denied, `git add` at
its freeze allowed, `stage8/metal.py` allowed — **1324 payloads, 910
denied, 414 allowed, 0 wrong**, the freeze demonstrated live with one
denied append. **The gate whole: ALL FOUR AUTOMATED TESTS GREEN** — test
2's five boots (the table byte-exact on the blank disk, the recognised
disk untouched, the virtio image beside the SATA disk all zero, the
foreign table refused by name), test 3 at `-smp 2` and `-smp 8`, test 4
at `-smp 4` (echo installed at LBA 34825 through a twin whose own disk
held its note on SATA with its virtio image all zero; the launch with no
broker from the partition; the liar refused; both extents of the undo
hash-checked from the host; screen D the truth). **The regression chain
on their own binaries: Stages 0–5, ring 6a, 6b and 6c all PASS** (14, 182,
77, 92, 102, 230, 383, 395 and 207 s).
**Item 11** — this handover to the green-pending-oracle state; CLAUDE.md's
build block gains `./stage7/mkimage.sh`, `./stage7/test.sh` and
`python3 broker/metal.py --mock`, the windowed command its Stage 7 shape,
and three gotchas; README's Stage 7 paragraph and its ring 7a running
section; the payload table re-run, 1324 cases, 0 wrong; the two commands
above for Wajira. The probe artefacts stay under `stage7/out/probe7a/`
(gitignored) for the review; nothing frozen touched.

## Ring 7b — the wire · opened 15 September 2026

`stage7/plan-7b.md` was approved on 15 September 2026 with Cowork's five
amendments (A1 the relay's `SO_REUSEADDR` and flushed log lines; A2 its
teardown never raises, RST or FIN both "no answer"; A3 the bind battery's
three fixed addresses; A4 the errors byte honoured in `e1k_poll`; A5 the
ports carried to ring 7c) and every deviation accepted. **The model for
this ring: Fable 5.1 at high effort**, the owner's decision in the spec;
Cowork reviews to the same standard as every ring. Item 0 (this record,
the plan's commit) is done; the items follow one commit each, exactly as
the plan says.

**The shape, from the plan** (its environment table holds the measured
facts behind every choice): an e1000e-family driver per the 82574
datasheet beside the virtio-net driver, the e1000e preferred by kind —
found by vendor `0x8086`, class `0x0200` and a table of three ids
(`0x10D3` the twin's 82574L, `0x1502` the HP's 82579LM, `0x1503`), BAR0
mapped uncached, `IMC`/`RST`/`IMC`/`ICR` before anything is trusted, the
MAC from `RAL0`/`RAH0`, `SLU` set and `STATUS.LU` awaited for ten seconds
or `ERR: nic link did not come up within 10 s`, sixteen legacy receive
descriptors over the virtio driver's buffers offset by its twelve-byte
header and eight legacy transmit descriptors, polled, interrupts masked,
INTx off; `S7: nic 6c:3b:e5:3b:86:45` then `S7: link up` — **nineteen
lines on a blank disk, eighteen on a recognised one**, `link up` on the
e1000e path only so ring 7a's frozen gate stays green on the same binary;
the TCP stack above `net_send` and `net_poll` untouched. `broker/relay.py`
(unfrozen, the spec's word) listens on `10.0.2.4` or `127.0.0.1` and
nothing else, forwards each connection to the frozen broker on
`127.0.0.1:9999`, and logs one JSON line per connection; **in the twin it
sits on 9997** (9998 is the frozen twin's own listener), the gate's
`guestfwd` names it, and every gate boot that reaches the broker goes
through it. `broker/wire.py` subclasses `metal.py` — the e1000e on a
second restricted netdev `n1` through `rehearse_metal`'s `extra_args` and
`lines` seams, nineteen lines, the rehearsal's listener reached direct on
9998 — and `metal.py` is not edited. A short frozen `stage7/WIRE.md`
carries the lines, the relay's contract and its log line. The gate
`stage7/test-7b.sh` and `stage7/checkwire.py` at 1920x1080 on IvyBridge
with the SATA disk: ten boots and two rehearsals, mock only. Test 1 is
green from item 5 (the artefact is 7a's until item 9); test 2 goes green
at item 9, tests 3 and 4 at item 10, when `broker/wire.py` freezes after
nine of nine through it.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — PE32+ magics, x86-64, subsystem 10, relocs stripped, packed image | **PASS** |
| 2 | Serial — nineteen `S7:` lines on a blank disk with `nic 6c:3b:e5:3b:86:45` and `link up`, the table byte-exact from the host; eighteen on the same disk, byte-identical afterwards; the e1000e preferred beside a virtio-net carrying its own MAC; the link taken down through the monitor before the guest runs — fourteen lines to the nic line, then `ERR: nic link did not come up within 10 s` at 11.5 s, no link line, no keyboard, one `S7: alive`; at `-smp 8`, `4`, `2` and `2` | **PASS** |
| 3 | The question on e1000e — `? ping`, `keep this`, `? hello` through the relay on 9997 and the mock on 9999 at `-smp 2`, `4` and `8`: nineteen lines, the echo exact, the record's two frames, the relay's log `up 8/9 down 8/62` agreeing with it, the note alone on the notes partition, the conversation on screen, the strip the obs page, `wire_conns` the relay's count, the byte counters never below the relay's | **PASS** |
| 4 | The cage holds — both cage strings and both argv checks (one restricted cage to the relay with the e1000e on n0; the twin's two cages to 9998 with the frozen virtio-net on n0 and the e1000e on n1); the relay refusing `0.0.0.0`, `10.0.2.2` and `192.0.2.1` before any socket exists and listening on `127.0.0.1`; the mock-down run at `-smp 8` — `no answer from the broker`, the note journaled, one refused connection in the relay's log; `! test app` and `! install echo` through the relay at `-smp 4` — the record (calls 1 and 2), the relay's log `up 13/17 down 708/221`, two germline entries with nineteen-line rehearsal logs carrying `link up` and the virtio disk untouched, echo at partition sector 9, the twin's disk with `after` on SATA, screen A, `grows_generated 2 grows_served 0`; the reboot with 9999 and 9997 closed — eighteen lines, `home 1 apps`, echo launched showing `b` with `wire_conns 0` and the byte counters unchanged, the disk untouched | **PASS** (after item 10b) |
| 5 | **Oracle — Wajira, real broker behind the relay** — `? ping` and `! make me a clock` | **PASS — confirmed 15 September 2026** |

**On this build** (15 September 2026): the binary is 36,864 bytes, ring
7a's size; the e1000e is `00:03.0` in the twin's order and `00:02.0`
alone (`8086:10d3`, BAR0 `0x810a0000`, 128 KB, below 4 GB); the reset
self-clears at once and `STATUS.LU` is set at once in the twin, so the
ten-second wait costs nothing when the link is up and exactly ten seconds
when it is not; a question over the e1000e through the relay to the mock
lands in `w 001` with 5–11 ms of wire wait; the gate is ten boots plus
two rehearsals, 314 s; the twin's rehearsal 14.3 s for the
test app and 17.4 s for echo against its plan; the payload table 1444
cases, 0 wrong.

**Caveats carried forward:**

- **Everything ring 7a carried.**
- **The twin's 82574L is not the HP's 82579LM.** Link-up on the metal is
  the one thing the twin cannot prove; the MDIC and the EEPROM are not
  touched; `SLU` set, the forced speed and duplex cleared, the PHY left to
  autonegotiate. `link up` is the last line before `ready`, its timeout a
  named error, and the fix is a ring 7c item with the datasheet open.
- **Legacy descriptors on one queue, sixteen receive and eight transmit,
  polled; no MSI, no offloads, no VLAN, no multicast (`MTA` zeroed, `BAM`
  set), no link-change handling after boot** — a cable pulled after
  `ready` is a failed question by UMBILICAL.md's rule, never a halt.
- **The receive buffers are the virtio driver's, offset by twelve bytes;
  safe because `LPE` is clear** (frames over 1522 bytes are discarded by
  the device). The virtio-net driver stays in the binary and is the path
  ring 7a's gate exercises.
- **The relay serves one connection at a time**, speaks plaintext on the
  home LAN by the owner's choice, and logs bytes per connection; whether a
  refused broker gives the guest a RST or a FIN is a race and both are "no
  answer" (A2). TLS at Stage 8 or the ring where traffic first crosses a
  network the owner does not own.
- **`grows_served` counts app frames whose `source` byte is 1** (GLASS.md);
  a fresh germline makes it 0 after any number of generated frames — the
  number item 10b corrected.
- **For ring 7c:** the HP's firmware may leave `CAP.SSS` set, so a port
  may need `PxCMD.SUD` before its disk appears — no code this ring.
- **The ports, as this ring settled them (A5):** in the twin the relay is
  `python3 broker/relay.py --bind 127.0.0.1 --port 9997` and every 7c QEMU
  line's `guestfwd` names 9997, not the spec's 9998; on the HP's day the
  relay is `python3 broker/relay.py` with no flags (its defaults are
  `10.0.2.4` and 9999) beside the broker on `127.0.0.1:9999`, and
  `METAL.md` step 5 will say so; the spec's ring 7c twin command is
  corrected at the 7c gate.
- **The 82579LM's PHY** may need MDIC work the twin never exercises; `link
  up` is the last line before `ready`, its timeout a named error.

### Ring 7b — the build, item by item

**Item 0** — this record; `stage7/plan-7b.md` committed verbatim.
**Item 1** — the environment, measured on private copies under
`stage7/out/probe7b/` (gitignored) with a temporary probe spliced into a
copy of the source (never into `stage7/stage7.asm`, never committed); no
source changed, nothing frozen touched:

| Fact | Measured how |
|---|---|
| **Ring 7a's binary boots in this ring's twin shape** — `-cpu IvyBridge`, the SATA disk on `ide.1`, the frozen virtio notes disk, the frozen `virtio-net-pci` on `n0` and **the e1000e on a second restricted cage `n1`** (mac `6c:3b:e5:3b:86:45`), 1920x1080 — to `S7: keyboard ready` with **eighteen** lines at `-smp 2`, `4` and `8`, the nic line the virtio device's `52:54:00:12:34:56`, the e1000e ignored, `console 120x67`, the disk formatted as ring 7a's. **`S7: alive` at 1.25–1.30 s and ready at 1.45–1.55 s from QEMU's start with iPXE's option ROM present; 1.10 s and 1.20 s with `rombar=0`** — the ROM costs about 0.15 s and changes no line and no boot order, so the gate keeps it (the faithful twin: the HP's firmware carries an Intel driver of its own) | `stage7/out/probe7b/boot.py`, four boots |
| **The e1000e is `00:03.0`** (BDF `0x1800`), device id **`0x10d3`**, command register **`0x0007` — memory, I/O and bus mastering already on**, left so by the firmware; **BAR0 = `0x810a0000`**, a 32-bit memory BAR below 4 GB (inside the identity map; `map_mmio_2m` remaps its 2 MB pages uncached), the write-ones probe answering `0xfffe0000`: **a 128 KB region** | the probe's PCI scan by vendor and class |
| **What the firmware and iPXE's ROM left in the registers:** `CTRL` `0x00140261` (FD, ASDE, SLU, speed 1000), **`STATUS` `0x00080283` — `LU` already set**, FD, speed 1000; `CTRL_EXT` 0; **`IMS` 0, `RCTL` 0, `TCTL` 0, every ring register 0** — nothing initialised the device for traffic, or it was torn down cleanly; `TIPG` `0x00602008` (the reset default, the value the plan writes); `RXDCTL` `0x00010000`, `TXDCTL` 0; `RXCSUM` `0x0300`; **`RFCTL` 0 (legacy descriptors) and `MRQC` 0 (one queue)** as the plan assumes; **`RAL0` `0x3be53b6c`, `RAH0` `0x80004586` — `AV` set, the six bytes the harness's MAC** `6c:3b:e5:3b:86:45` | the probe, BAR0 mapped uncached |
| **The reset:** `CTRL.RST` self-clears within the first read (**0 breaths**); `ICR` reads 0 after; `CTRL` after reset `0x00140241` (ASDE cleared, **SLU still set** — QEMU's reset default), `STATUS` **`0x00080283` — `LU` set at once, 0 breaths after the reset alone and 0 after SLU is written**; `RAL0`/`RAH0` unchanged by the reset (`AV` still set, the MAC intact) — the reset-then-read order the plan chose is safe | the probe: `IMC`, `RST` awaited, `IMC`, `ICR`, then `STATUS.LU` polled |
| **`set_link e1000e.0 off` before `cont` holds the link down for good:** `STATUS` `0x00080681` at handover and `0x00080281` after the reset — **`LU` clear** — and both link polls ran to their bound: **`0xc350` = 50000 breaths each**, `LU` still clear after; the two ten-second waits took the guest from 1.30 s to ready at 21.69 s, so **50000 breaths of `PIT_200US` is ten seconds on this host**, the bound the plan wrote | the probe booted paused, the link taken down through the monitor, then `cont` |
| The probe's guestfwd used a throwaway port (9996); the gate's ports were never touched; no packet left the cage | `boot.py` |

**Items 2–8** — `stage7/WIRE.md` (item 2); `broker/relay.py` proven on
the host with `stage7/out/probe7b/relay_proof.py` (item 3: the bind rule,
a ping through it, the port clash a loud exit, a refused broker a RST and
a logged error, a restart in TIME_WAIT); `broker/wire.py` (item 4: the
twin's command with two cages and four devices, the mock with no image,
and the real rehearsal of the test app on ring 7a's binary failing "the
twin did not boot (ready True, 18 S6: lines, want 19)" in 14.3 s — the
ring's reason); `stage7/test-7b.sh` with test 1 green and test 2 red
(item 5); `stage7/checkwire.py --down` and `--question`, test 3 (item 6);
`--cage`, test 4 (item 7) — the gate whole on ring 7a's binary: test 1
PASS, tests 2–4 FAIL on the missing driver; the freeze (item 8): three
paths into `PROTECTED`, **1421 payloads, 964 denied, 457 allowed, 0
wrong**, one append into WIRE.md denied live.

**Part 2 so far — item 9** (`stage7/stage7.asm`): the e1000e attached —
`pci_scan` matching vendor `0x8086`, class `0x020000` and the three-id
table into `e1k_bdf` (the virtio-net and AHCI branches kept); `nic_find`
choosing by kind into `nic_kind`; `e1k_attach` — the command register
owned before BAR0 is read, BAR0 (32- or 64-bit) mapped uncached, `IMC`,
`CTRL.RST` awaited, `IMC`, `ICR`, the MAC from `RAL0`/`RAH0` with `AV`
required, `SLU` set with the forced bits cleared, `STATUS.LU` awaited
50000 breaths, the MTA zeroed, sixteen legacy receive descriptors over
the virtio buffers offset by twelve, `RDBAL`/`RDLEN`/`RDH`/`RDT`,
`RFCTL.EXSTEN` clear, `MRQC` 0, `RCTL` EN|BAM|SECRC, the tail to 15,
eight transmit descriptors, `TDBAL`/`TDLEN`/`TDH`/`TDT`, `TIPG`, `TCTL`;
`net_send` and `net_poll` dispatching on `nic_kind` (the send a named
stub this item); the strings and the BSS. The binary is 36,864 bytes
still. **Probed by hand on private copies:** nineteen lines with `S7: nic
6c:3b:e5:3b:86:45` and `S7: link up` at `-smp 2`, `4` and `8` on the
e1000e alone (ready at 1.30–1.40 s), the same with the virtio-net beside
it in the twin's order, the link-down boot ending in `ERR: nic link did
not come up within 10 s` at 11.5 s and halting. **The gate: tests 1 and 2
PASS** (the four boots, the down boot's error at 11.5 s inside the 45 s
clock); **tests 3 and 4 FAIL on the stub alone** — `ERR: e1000e send not
yet written` at the first question. **Ring 7a's gate on this binary: all
four PASS** (the virtio path, eighteen lines).

**Item 10 — STOPPED at the commit boundary, one wrong number in the
frozen checker; the diff unapplied for the owner's hand.** The guest is
complete: `e1k_send` (one legacy descriptor, EOP|IFCS|RS, the tail moved,
`DD` awaited five seconds or `ERR: nic transmit timed out`) and
`e1k_poll` (the head descriptor's `DD`, the errors byte honoured — A4 —
EOP and the length required, the frame dispatched by EtherType from the
shared buffers, the descriptor cleared and handed back through `RDT`, the
head advanced; R12–R14 preserved) replace the item 9 stubs; the block
moved below the wire section's defines (the positional-`%define` gotcha,
met once). The binary is 36,864 bytes still. **Probed by hand on private
copies** (`stage7/out/probe7b/ask.py`): `? ping`, a note, `? hello` over
the e1000e through `relay.py` on 9997 to the mock on 9999 at `-smp 4` —
nineteen lines, no `ERR:`, both answered, the relay's log `up 8 down 8`
and `up 9 down 62` agreeing with the record, the obs page `questions 2
notes 1 wire_conns 2 wire_wait 11 ms bytes_in 782 bytes_out 665`; the
mock stopped — two refused connections in the relay's log, `errors 2`,
the note journaled between them; **the twin through `broker/wire.py` —
nine of nine** for the test app (14.3 s, `'after'` on the notes
partition, the virtio image all zero) and for echo against its plan's
five tests (17.4 s, the hook found nothing). Then `broker/wire.py`
frozen (deviation 10): `PROTECTED` gains it, `payloads.py` its five
cases — **1444 payloads, 982 denied, 462 allowed, 0 wrong**, one append
into the module denied live.

**The gate chain on this binary** (`stage7/out/wire.chain10.log`):
`./stage7/test-7b.sh` **tests 1, 2 and 3 PASS**; **test 4 FAIL on one
number** — every assertion of (a) to (f) passed (the argv checks, the
bind rule, the mock-down run with its refused connection logged, the grow
and the install through the relay with the record, the relay's log `up
13/17 down 708/221`, the two nineteen-line rehearsal logs with `link up`,
the home partition, the twin's disk, screen A, the launch with nothing
on the wire) except `after the install: the obs page's grows_served is 0,
want 2`. By GLASS.md `grows_served` counts app frames whose `source`
byte is 1; both frames came generated from a fresh germline, so the
guest's `grows_generated 2, grows_served 0` is the truth and the frozen
checker's `2` was written from arithmetic, not from a run — ring 6b item
10b's class, again. **The one-line diff is at
`stage7/out/checkwire.item10b.diff`, unapplied**; the owner applies it,
then `./stage7/test-7b.sh` whole. 313 s for the gate as it ran. **The
regression chain, all green on their own binaries and this one:**
`./stage7/test.sh` (458 s, the virtio path), `./stage6/test.sh` (383),
`test-6b.sh` (395), `test-6c.sh` (207), Stages 5–0 (230, 102, 92, 76,
183, 13 s).

**Item 10b — the freeze opening, by the owner's hand.** Wajira applied
`stage7/out/checkwire.item10b.diff` exactly, at the repo root:
`stage7/checkwire.py`'s one wrong number, `grows_served` 2, became 0 —
the count GLASS.md's rule gives after two generated frames — and ran
`./stage7/test-7b.sh` whole: **all four automated tests PASS.** The
payload table re-run, 1444 cases, 0 wrong, no path changed. **This is the
project's sixth freeze opening** (by the owner's count of 28 September 2026), after Stage 5 item 8b, ring 6a item
12b, ring 6b item 10b, ring 6c item 11b and ring 6c item 12c, and its class is ring 6b
item 10b's again: a count in a frozen test written from arithmetic, not
from a run. The gotcha already stands in CLAUDE.md ("write the
expectation from a run, never from arithmetic"); this ring adds its
second form at item 11 — a counter whose rule lives in a frozen document
is looked up there before the number is typed, and a number no run can
give before the freeze is written as the rule, not as a guess.

**Item 11** — this handover to the green-pending-oracle state; `CLAUDE.md`'s
build block gains `./stage7/test-7b.sh`, `python3 broker/wire.py --mock`
and `python3 broker/relay.py --bind 127.0.0.1 --port 9997`, the windowed
command its ring 7b shape (three terminals), and two gotchas (a counter's
rule lives in its frozen document — the item 10b class; NASM's positional
`%define` in its other form — a block moved above its constants); README's
Stage 7 paragraph and its running section gain ring 7b; the gate re-run
whole on the applied checker (314 s, all four PASS); the payload
table re-run, 1444 cases, 0 wrong; the three commands below for Wajira. The
probe artefacts stay under `stage7/out/probe7b/` (gitignored) for the
review; nothing frozen touched.


## Ring 7d — the trials · opened 22 September 2026 · closed 25 September 2026

`stage7/plan-7d.md` was approved on 22 September 2026 with Cowork's four
amendments (A1 the prefix `trial ` reserved on the notebook and refused at
the prompt; A2 every block line's median recomputed from its ten hits by
`trials.py` and compared exactly; A3 the ±30 ms window on the median is
the spec's and is never widened by CC — a spread it cannot hold is a spec
question; A4 the three Stage 7 gates once per commit, inside test 4 where
the gate is expected green) and every deviation accepted. **The model for
this ring: Fable 5.1 at medium effort**, the owner's decision at the
kickoff. Item 0 (this record, the plan's commit) is done; the items follow
one commit each, exactly as the plan says.

**The shape, from the plan:** GermOS runs an N-of-1 crossover on its own
human — the choices row as text (layout A, today's row to the pixel)
against the same items as boxes (layout B: `⌊C/n⌋`-cell boxes with a gap
column, the inverse of the strip's colours, the label centred); a cue
`click: <word>` in the conversation panel, the click on the cued item a
hit timed from the frame that painted the cue to the press's interrupt,
any other press a miss; ten cues a block from a fixed table, eight blocks
`ABBA BAAB` / `BAAB ABBA`, one sitting a boot, three `done` sittings to a
verdict by a sign test at ten of twelve with misses not worse; every event
a note (`trial …`, NOTEBOOK.md unchanged) and a raw serial line
(`trial: …`); the verdict on the notebook and `layout_default` read from
it at boot; `! trial` a reserved word answered before the home lookup and
the broker, refusing `no mouse`, `an app is running`, `one sitting a
boot`, `trial concluded`; mode 5 `trial A 3/8` on the strip; sixteen obs
words from `0x2E0`. The four new files — `stage7/TRIALS.md`,
`stage7/trials.py`, `stage7/test-7d.sh`, `stage7/checktrials.py` — are
frozen at item 8; the GLASS.md section (`stage7/glass-7d-section.md`) goes
in by the owner's hand at item 9. Every gate run appends to
`stage7/out/gate-7d.log`.

| Test | State |
|---|---|
| 1 — the artefact, the stick, TRIALS.md parsed cold, the worked examples | **PASS** (item 4 on) |
| 2 — the refusal, both layouts' rows, the cue | **PASS** (item 11) |
| 3 — a sitting predicted, the abort, three sittings to a verdict, the default, the reserved prefix, a click on a box | **PASS** (item 11) |
| 4 — the freeze, the argv check, the payload table, the three Stage 7 gates | **PASS** (item 8 on) |
| 5 — Wajira's: three sittings on the HP's notebook (the owner's pre-registration, 24 September 2026); the twin's sitting a rehearsal | **rehearsal done 24 September 2026** (the twin, `done`, not trial data); **HP sittings 1, 2 and 3 PASSED 24 September 2026** (the owner's word on each); **verdict A** (B 8 of 12, ten needed; misses A 4, B 0; the owner's word 25 September 2026; the verdict boot: `trial concluded`) — **PASS**; the ring CLOSED 25 September 2026 |

**Carried into this ring:** everything Stage 7 carried (the PHY speed
after a reset, TIPG, WIRE.md's halting sentence, the nineteen-line first
boot never watched on the metal, the x2APIC and trampoline paths); the
trial's clock is the TSC calibrated once against the PIT; the sitting line
does not say where a sitting ran (deviation 7 — the owner's record does).

### Ring 7d — the build, item by item

**Item 0** — this record; `stage7/plan-7d.md` committed verbatim; the
"Where we are" rows for Omarchy and this ring.
**Item 1** — the environment, measured on the closed binary (item 21,
40,960 bytes) booted from a stick copy with a blank SATA disk under
`stage7/out/probe7d/` (gitignored), nothing listening, `-smp 4`; no source
changed, nothing frozen touched, no Claude call:

| Fact | Measured how |
|---|---|
| **The monitor's clocks under QEMU 11.1.1:** one `xp` of the whole `0x360`-byte page takes **50 ms** (the first 101 ms), one `xp` of a single qword **50 ms** too — `Driver.xp`'s drain sets the floor, not the size; a key's round trip `sendkey` → its echo byte in the `-serial file:` capture, polled at 5 ms, is **5 to 20 ms**; a `mouse_button 1` is seen in `packets` within **100 ms** (two qword reads). So the synthetic human's per-cue trigger cannot be a page read (50 ms a poll, 500 ms pause) and is the guest's own `trial:` line in the serial file at a 5 ms poll, as the plan's decision 6 says; the page is read once per rest and at `done` | `stage7/out/probe7d/probe1.py` |
| **The pointer's own input-to-photon on this host:** after twenty monitor moves `pointer_last` **2.04 ms**, `pointer_worst` **16.16 ms** — one frame slot at worst, the term the ±30 ms window absorbs | the obs page through `xp` |
| **`S7: keyboard ready` at 1.4 s** from QEMU's start on the stick copy (7c's number holds); the page's words at `0x2C0`–`0x2D0` read `0xc0141f05`, `0x3f`, `0x1` (DISK.md's `ahci_cap`, `ahci_pi`, `ahci_port` — the trial's fields must start above them, deviation 1) and **`0x2D8`–`0x360` is all zero** on the closed binary | the same |
| **A full notebook's replay is cheap:** 300 notes written from the host by NOTEBOOK.md's format into the notes partition (LBA 2048 + *n*), the next boot says `S7: notebook 300 notes` and the conversation's cursor word settles at `0x803e0002` (row 62, column 2 — the prompt) **within 0.3 s of ready** (an upper bound: three 50 ms reads agreeing). Three sittings leave about 280 notes; the checker's settle after ready stays 7c's one second | `checkdisk.parse_notebook` on the image; `xp` of the descriptor's cursor word |
| **The frozen seams on mode 5 and inverse cells, run not read:** `glass.mode_word(5, "")` returns `'?'` padded to 18 — so `strip_rows_6c` and `check_strip_6c` cannot judge a strip in mode 5, and `trials.py` renders the mode word itself; `twin.cell_pixels(font, 0xA0)` renders **background** (16 rows of `BG`) — an inverse cell would fail the twin's criterion 7, and never reaches it: the twin's SATA disk is formatted fresh per rehearsal (`wire.py`'s `twin_extra_args`) and the twin never types `! trial`; `checkglass.check_mode_field` takes any word and pads to 18 | `probe1.py` |
| **The hook today** on every command shape this ring will run, fed as payloads by `stage7/out/probe7d/verdicts.py`: `Write` on the four new names and on `stage7/glass-7d-section.md` **allowed**; running `trials.py` (`--disk`, `--example`, `--serial`), `test-7d.sh` (bare and piped), the checker's four modes and `checkmetal.py --stick` allowed; the probe's stick copied over `stage7/out/stick.img`, the scratch wipe, the log's `>>` and `tail`, `git add` of the four paths with the hooks, `git commit -F`, `nasm` on the probe copy, the ring's words in prose: all allowed; **`sed -i` on `checktrials.py` and `echo x > stage7/TRIALS.md` allowed today — test 4 is red by design until item 8**; `cat stage7/glass-7d-section.md >> stage6/GLASS.md` **denied** (GLASS.md is frozen; the append is the owner's hand, item 9) | `verdicts.py` |

**Item 2** — `stage7/TRIALS.md`: the one text (the design, the sitting
step by step, the verdict rule, layout B, the notes, the serial lines,
mode 5, the obs page from `0x2E0`, the panel's table, two worked examples,
the Python). The spec corrected in two places, stated in the document:
the obs fields from `0x2E0` (DISK.md owns `0x2C0`–`0x2D0`) and a click on
the `! grow` box typing `!`. Cross-checked by the item 3 tool before its
commit: both examples reproduced.
**Item 3** — `stage7/trials.py`: executes the document's Python as its
own definitions and compares them with the document's tables (the cue
table, the orders, the obs rows, the zero rule), so the two cannot drift;
`--example` reproduces both worked examples (A's 93 notes, table and
serial lines; B's verdict B by 10 of 12 with misses 2 against 2 over
sittings 1, 3, 4; a block median altered by one refused with the block
named); a document with one cue row edited to repeat an item is refused
at import; `--disk` on the 7c gate's disk prints `no sittings`; `--serial`
on a scratch log of the `trial:` lines prints example A's table.
**Item 4** — `stage7/test-7d.sh` with test 1, the log and test 2;
`stage7/checktrials.py` with `--document` and `--row`: the log
(`stage7/out/gate-7d.log`, a dated header per run, `tee` on every line),
the port refusals, the build, test 1 (the PE checks, the frozen
`checkmetal.py --stick` run as it is, `--document`), test 2 (`--row`, one
boot: the mode-3 refusal through the mock's `test app`, the sitting's
start with layout A's row to the pixel and the cue, block 1 played by the
synthetic human, block 2's row as TRIALS.md's boxes in the surface's
bytes and on the screen). The checker's driver is 7c's skeleton with the
`play` step; the synthetic human (`Human`) anchors every press on the
guest's own `trial:` line in the serial file at a 5 ms poll and parks its
hand on the next target during the pause (plan decision 6); its four
timing constants are `None` until the item 7 run and it refuses to play
while any is unset. One number in TRIALS.md corrected before the freeze
while writing the checker: the last box is thirty cells wide, so `Esc
exit` sits at 101–108, not 100–107 (the rule was right, the example's
arithmetic was not — the checker computes the columns by the rule).
**Test 1 green; test 2 red by design** (the constants unset; on the closed
binary `! trial` would go to the mock as a grow and no `trial:` line
would appear).
**Item 5** — `checktrials.py --sitting` (test 3): the four scripts
(`SCRIPT_1` three misses, `SCRIPT_ABORT` Esc after three cues of block 3,
`SCRIPT_3`, `SCRIPT_4`; A blocks' delays with median 300, B blocks' 200),
five boots on one disk, every expectation the script expanded by
`trials.py` (`notes_of` on the expected ms — `d`, or `2d` for a cue
missed first, plus `OFFSET_MS`), every hit inside the per-hit window,
every block median inside the spec's ±30 ms of the rule over the expected
ms, `check_blocks` on every record (A2), the serial `trial:` lines equal
to the notes, the page at every rest, the tables in the app panel, the
verdict B by the rule over sittings 1, 3 and 4, layout B at the prompt,
the reserved prefix refused with the notebook unchanged (A1), the click on
the `! grow` box typing `!`, `trials.py --disk` agreeing with the panels.
One correction of the plan's text while writing the script: the plan
named the second miss in "block 5 (A)", but block 5 of `ABBA BAAB` is B;
the miss sits in block 4 (A), so B's misses (1) are not worse than A's (2)
and the scripted verdict is B. **Tests 2 and 3 red by design** (the
constants unset until item 7).
**Item 6** — `checktrials.py --cage` and test 4: the harness's own
strings (7c's, with the log's path under `stage7/out/`), the checker's
command — `checkmetal.qemu_argv` itself — through the frozen
`check_argv_7c`, the frozen modules' ports and display, the payload table
as a subprocess with `0 wrong` required, the spot checks as data (every
mutation of this ring's four files denied, running the gate, the checker
and the tool allowed), then the three earlier Stage 7 gates run in turn
from `test-7d.sh` on the same source. Run whole once on the closed binary
(the log's second run): **test 1 green; tests 2 and 3 red by design; test
4 red on (c) alone** — the four files are writable today — while (a), (b)
and (d) pass: the 7c, 7b and 7a gates green inside test 4 (this is the
one run of the three gates before this commit, A4). TRIALS.md gained one
clause while the probe was drafted: no rest and no rest line after block
8 (the sitting's end follows the block note directly).
**Item 7** — the probe: the trial drafted on a private copy of the source
(`stage7/out/probe7d/stage7.asm`, spliced by `splice.py` there in two
groups — the machinery and layout B — assembled to 45,056 bytes, packed
into its own stick), the synthetic human played against it, every number
the checker needs read from the run, nothing of the guest committed (`git
diff --stat`: the checker and this file). **Measured:** a sitting of
eighty cues plays in **85.5 s**; the recorded ms minus the scripted delay,
per cue, over sitting 1's script — **a cue after a pause +31 to +49, median
39** (the hit's note is journaled, a disk write, before its serial line
anchors the next press: the guest's clock leads the human's by that
write); **the first cue of a block −16 to −1, median −8** (anchored on the
block line and the rest, no write between); a cue missed first carries a
second interval of the same shape; the residuals against that rule within
20 ms. So `OFFSET_MS = 39`, `OFFSET_FIRST_MS = -8`, `HIT_WINDOW_MS = 60`
(CC's own, A3), `READY_LIMIT_S = 60`, `SETTLE_S = 1.0`, each dated in the
checker; **the ±30 ms window on the median is the spec's and holds:** every
block median of every sitting inside it. The whole `--sitting` run (five
boots, four sittings) took **5 min 45 s**; `--row` about 2.5 min with the
mock's grow. **Three probe runs, three defects found and fixed in the
draft, none in a frozen file:** the cue's stamp sat inside the pointer's
conditional in the glass core's frame, so it fired only on frames with a
mouse packet (the second cue was never stamped); the table's last row
shared the buffer row 0 overwrote; the box builder read the labels from a
line buffer the four-item row never filled (`choices_set` takes its text
from a constant), so it reads row 0 of the choices surface, copied aside
before the fills. Three checker corrections from the same runs, before
the freeze: the echo rule is ring 7a's (`S7:`), not Stage 6's; a typed
line shows as `> …` and a cue line repeats on screen, so the conversation
checks name unique rows and read the cue lines from the surface; the
human types `! trial` itself with no gap after the Enter, so the sitting
line is timed from the key (the first cue read +195 ms with the gap
after it). **The `no mouse` refusal (deviation 3):** a second private copy
with the reset answer forced to none boots with `i8042: mouse reset ok`
and `mouse_id` 0, `! trial` prints `no mouse`, `errors` 1, `notes` 0, no
`trial:` line on serial, the journal empty (`stage7/out/probe7d/nomouse/`).
**On the probe binary: `--row` and `--sitting` both green** (the log's third
probe run); on the repository's binary tests 2 and 3 stay red by design.
**Item 8** — the freeze: `PROTECTED` grows `stage7/TRIALS.md`,
`stage7/test-7d.sh`, `stage7/checktrials.py`, `stage7/trials.py`, the
hook's comment saying why each is a criterion or a criterion's parser and
why the section file, the guest, the builders and the plan are not;
`payloads.py` gains the ring 7d group (the freeze battery on the four
paths, `Write`/`Edit`/heredoc/`sed -i`/`>>` denied, the owner's append to
GLASS.md denied to CC, the gate, the checker's four modes, the tool's
three, the log, the probe under `out/` and the ring's words allowed, a
trial disk outside `out/` denied): **1678 payloads, 1117 denied, 561
allowed, 0 wrong**; immediacy shown live — `echo x > stage7/checktrials.py`
denied by the hook the moment the paths were in. The gate whole (the log's
run at this commit): **test 1 green, test 4 green** — the payload table,
the argv check, and the 7c, 7b and 7a gates green inside test 4 on the
unchanged binary (the one run of the three gates before this commit, A4)
— **tests 2 and 3 red by design** (the repository's binary has no trial
yet).
**Item 9** — `stage7/glass-7d-section.md`: the GLASS.md section for this
ring in the 6c section's shape — the standing sentence, the three
supersessions (the page's zero rule from `0x360`; `! trial` answered
before the home lookup and the broker; the `trial ` prefix never a note,
A1), the obs table from `0x2E0` with writer and meaning, the cue's stamp,
mode 5 and its word, the inverse cell byte, layout B's boxes and the click
rule on them, the trial's press rule, and a pointer to TRIALS.md for the
rest. **The session stops here: the owner appends the file to
`stage6/GLASS.md` by his own hand** (the shell's append of the section
file onto the document, then his commit) and says it is in before the
next commit; the hook denies CC that append.
The owner appended it and committed (`6beb717`, 22 September 2026).
**Item 10** — the guest, the machinery on layout A: the probe's splice
(group 1) into `stage7/stage7.asm` — the sixteen obs defines and mode 5;
the five-byte `trial` compare in `bang_line` before the undo and the home
lookup; `trial_start` with the four refusals in order; keys dropped in
mode 5 but Esc in `handle_key`, and the reserved prefix refused at Enter
before the note path (A1); the press routed to `trial_press` from
`click_dispatch`; `trial_step` from the main loop, which no longer sleeps
while a sitting runs; the cue's stamp in the glass core's frame beside
the pointer's, every frame; `trial A 3/8` in `strip_format`; the last
verdict note read into `layout_default` in `notebook_replay`'s walk; the
four-item row during a sitting from `choices_update`; the trial section
itself — the cue, the hit and its median, the miss, the pause and the
rest, the block note, the sitting's end with the table in the app panel
and the verdict scan, the abort, the journal walk, the decimal helpers,
`note_emit` (the journal through `notebook_append`, the raw line through
`serial_raw_puts`). The binary is **45,056 bytes** (the section stepped up
one page from 40,960). The row is still layout A everywhere: layout B is
item 11. **The three Stage 7 gates run on their own on this binary** (A4:
tests 2 and 3 of this ring are red by design here) — the log's item 10
run.
**Item 11** — layout B, and the default from the notebook: the probe's
splice (group 2) — `draw_cell` swaps the two colours for a byte with bit 7
set (`0xA0` the solid cell); `choices_update`'s `.layout` tail calls
`row_to_boxes` in a B block of a sitting and, outside one, when
`layout_default` is 1 — the row just built (row 0 of the choices surface
copied aside, the hit table) redrawn as TRIALS.md's boxes with the gap
columns blank and the labels centred inverse, the hit table's spans the
filled spans; `notebook_replay` redraws the row after the walk when the
verdict said B. **All four automated tests green** on `./stage7/test-7d.sh`
(the log's item 11 run): TRIALS.md parsed cold and both worked examples;
the mode-3 refusal, the sitting's start, layout A's row to the pixel,
block 1 played, block 2's boxes in the surface and on the screen; sitting
1 predicted to the note with the three misses and every median inside the
spec's window, the abort with blocks 1–2 standing, sittings 3 and 4 to
`trial verdict B` by 12 of 12 with misses A 2 B 1, layout B at the prompt
before any packet on the next boot, `trial verdict A` typed and refused
with the notebook unchanged, the click on the `! grow` box typing `!`,
`trials.py --disk` agreeing with the panels; the freeze, the argv check,
the payload table 0 wrong, and the 7c, 7b and 7a gates green inside test
4 (A4: the one run of the three gates for this commit). **The whole gate's
wall time: 21 min (1250 s)** — into CLAUDE.md's build block at item 12. The binary
stays 45,056 bytes.
**Item 12** — this file to the green-pending-oracle state, CLAUDE.md's
build block and the windowed run's sentence, README's ring 7d, the payload
table re-run (1678, 0 wrong), the three ring 6 gates and Stages 0–5 green
on their own binaries.
**Item 13** — Cowork's pre-oracle review (23 September 2026): **fix first,
four defects, all in the unfrozen guest**, fixed in one commit. (1)
`draw_glyph` jumped into `draw_cell` past the `cell_inverse` reset but
before the colour swap, so the arrow was drawn inverse whenever the last
cell painted before it carried bit 7 — `cursor_draw` repaints the old
cell first, so an arrow leaving a box would have been inverted; the reset
now precedes the jump. **The gate cannot show this one:** its block 2
screendump has the arrow parked in the conversation panel, so **the
oracle's eye is the check** — the arrow over a box, and after leaving it,
must be the plain arrow. (2) `row_to_boxes` with a label wider than its
box's filled span computed a negative width, shifted it huge, and stored
the label far outside the surface (a narrow screen); now such a label is
cut to its first `filled` characters from the box's first column, the
target the filled span as ever — **the rule, one sentence:** *a label
wider than its box is cut to the box's filled width, from the box's first
column.* TRIALS.md is frozen and does not say it; the sentence is written
unapplied for the owner at `stage7/out/trials-md-label-rule.txt`. (3)
`trial_press` subtracted the cue's stamp from the packet's without a
compare: a packet stamped at its first byte before the cue's frame end,
consumed after it, would wrap to a huge hit; a press stamped below
`cue_stamp` is now "no cue showing" — counted in `clicks`, nothing more.
(4) `note_verdict_check` now compares bytes 4–5 against `l ` as
`journal_scan` does, so both readers of the verdict note judge the same
bytes. The binary stays 45,056 bytes. **All four automated tests green on
the fixed binary** (the log's item 13 run, 21 min (1248 s)), the three Stage 7 gates
inside test 4 (A4).
**Item 13b** (`1020754`, the owner's hand, 23 September 2026) — **the
project's eighth freeze opening** (by the owner's count of 28 September 2026), from Cowork's pre-oracle review: the
frozen `stage7/checktrials.py` now records a failed monitor read after
boots 1 to 4 of `--sitting` as a problem instead of skipping it, and keeps
the missing-verdict message. **Item 14** — the gate run whole on the
patched checker: all four automated tests green, 21 min (1249 s) (the log's item 14
run).

**Test 5 — the rehearsal in the twin (24 September 2026, Cowork on Opus 5.5
at high effort).** *The record first:* before the run the owner decided
that **the trial is three sittings on the HP's notebook** and this sitting
is the protocol rehearsal, not trial data. The reason: `trials.py` and the
guest count the sitting number from the disk's own notebook, so the twin's
disk and the HP's are two notebooks — a twin sitting plus two HP sittings
would leave neither with three, the guest would never reach a verdict,
`layout_default` would never follow it, and the HP's first sitting would
repeat `ABBA BAAB`. Decided before any data existed; spec-7d decision 5
amended the same day. *The run:* the stick rebuilt from the item 14 tree
(`mkimage.sh`, `mkstick.py`; `BOOTX64.EFI` 45,056 bytes), the 7c twin
command with a blank disk, **one terminal — no broker, no relay** (the
trial sends nothing; the cage refuses cleanly with nothing on 9997), the
serial through a `stdio` chardev with a `logfile`. Nineteen `S7:` lines to
`S7: keyboard ready` and `S7: mouse ready`; `! trial`; eighty cues, seven
rests; `trial: sitting 1 done`; the panel's table and `python3
stage7/trials.py --disk stage7/out/disk.img` agree (`no verdict: 1 done
sitting(s), 3 needed`). The table: `1 A 10 1 3120`, `2 B 10 0 2117`, `3 B
10 0 1529`, `4 A 10 1 1928`, `5 B 10 0 1860`, `6 A 10 1 1833`, `7 A 10 1
1619`, `8 B 10 4 1929`. **The arrow stayed a visible arrow over the boxes
and after leaving them** — the owner's eye on item 13's fix (1), the one
check the gate cannot make. **Checked again by the owner the same evening
in a second windowed boot, looking only at the arrow on the boxes:** the
cell under the arrow goes black with the arrow white on it — the arrow
drawn plain, as a whole cell, never inverse — and when the arrow moves on
the cell turns solid again, no trail. **Item 13's fix (1) passes.** The evidence:
`history/2026-09-24-ring7d-rehearsal-twin-table.png` (the screen at the
end) and `history/2026-09-24-ring7d-rehearsal-twin-serial.log` (the whole
serial stream, the terminal's escape codes stripped; the disk copied to
`stage7/out/disk.rehearsal.img`).

*What the rehearsal found — in the host, not the guest:* the QEMU window
under Hyprland showed only the left 80 of the 120 columns (the screenshot
is 1276 pixels of a 1920-pixel mode, 1:1), so the right third of the
screen was off the window. The owner made QEMU full screen to get the
pointer to behave, and still at the end the arrow would not go right; the
cue was block 8's ninth, `exit`, whose box in layout B is columns 90–119:
three misses, then a hit at 104,726 ms. The block's median (1929) is not
moved by one outlier. **The HP draws to a real 1920x1080 monitor, so this
cannot happen there.** For any later windowed run on this desktop:
`-display gtk,zoom-to-fit=on` on the QEMU line, so the whole mode is
scaled into the window. Also on the record: the first block was the
slowest (3.1 s, against 1.5–1.9 s after it) — the warm-up the ABBA/BAAB
order exists to absorb; the strip counted ten keys (the full-screen
toggles), dropped by the trial's rule; a stray `f` typed and erased at the
prompt after `done`.

*The owner's words on the two layouts, recorded as said and not part of
the pre-registered rule:* **clicking the blocked squares was a lot easier;
in the text row he read `Tab` and `app` as two separate items, and the same
with `Esc` and `exit`.** In layout A an item's words are one space apart
and the items three, and that gap did not group them for him — a proximity
finding about layout A's text, whatever the trial's numbers say. The
threat it carries, said once: the trial is not blinded (it cannot be — the
human sees the layout), and the owner now has a stated preference; the
pre-registered rule on medians and misses is what decides, not the
preference.

**Test 5 — HP sitting 1 (24 September 2026, Cowork on Opus 5.5 at high
effort). The owner's word: passed.** *The setup:* the owner already in
`uucp` on Omarchy; `udisksctl` present; the ring's stick flashed once, by
METAL.md steps 1–3 as they stand — one `usb` line in `lsblk` (7.4 GB, its
old 64 MB ESP not mounted), the by-id path
`usb-USB_Mass_Storage_Device_812320090519-0:0` (`sdc`), `wipefs` on the
partition then the stick, `dd` of 69,206,016 bytes, `cmp -n 69206016`
silent, `sdc1` `vfat` with no mount point, `power-off`. The file flashed
was `stick.img` as built from the item 14 tree at the rehearsal
(`BOOTX64.EFI` 45,056 bytes), never the twin's copy. The wiring as ring 7c
left it. One terminal: `python3 broker/chart.py /dev/ttyUSB0
stage7/out/hp-sitting1.log` (the CP2102), started before power-on; no
broker, no relay, no second address.

*The boot (22:34:27 by the chart):* the first line is noise bytes where
`S7: alive` stands — the UART settling at power-on, not the guest; then
`S7: edid none`, `S7: gop 1920x1080`, four cores found and woken, `S7:
console 120x67`, `S7: disk port 0 488397168 notes 2048 home 34816`, **`S7:
notebook 2 notes`**, `S7: home 1 apps`, the nic and `S7: link up`, `S7:
glass core 2`, the `i8042:` pair, `S7: keyboard ready`, and `S7: mouse
ready` at the first move. The second note was not in the record, whose
last charted boot (18 September, 10:07) read one: the owner read both on
the screen before the sitting — `hello metal` and `Tell me about this
machine`, both typed by him on the 7c days (the second with no `?`, so a
note). Neither begins `trial`, and this ring's binary had never run on the
HP, so the sitting number was 1, as pre-registered.

*The sitting:* `! trial` at 22:37:08 — `trial: sitting 1 ABBA BAAB`, the
strip `trial A 1/8`; `trial: sitting 1 done` at 22:43:46. The table,
identical on the HP's panel, on the chart and from `python3
stage7/trials.py --serial stage7/out/hp-sitting1.log` (`no verdict: 1 done
sitting(s), 3 needed`): `1 A 10 0 2390`, `2 B 10 0 1777`, `3 B 10 0 1514`,
`4 A 10 0 1780`, `5 B 10 0 1800`, `6 A 10 1 1579`, `7 A 10 0 1535`, `8 B
10 0 1529`. The strip at the end: `cl 081` (80 hits and the one miss), `n
093` (the two notes and the sitting's 91), `k 0008` (`! trial` and Enter),
`err 000`; the prompt row in layout A, no verdict yet. **The arrow on the
metal:** white on a black cell over a box, and the box solid again when it
moved on — item 13's fix (1) holds on the HP as in the twin.

*What the sitting found — in the procedure, not the guest (recorded, not
fixed):* Cowork's step had the owner stop after `! trial` and report
before the first click, so block 1's first cue stayed on the screen
through the exchange: `trial: 1 1 A 1 196498` (196.5 s). By the
pre-registered rule the hit stands. It does not decide pair 1: at any
value of that cue, block 1's median is at least 2203 (its other nine hits
run 1706 to 2795), above block 2's 1777.

The evidence: `history/2026-09-24-ring7d-hp-sitting1-table.jpg` (the
monitor at `done`) with its 1600-pixel copy, and
`history/2026-09-24-ring7d-hp-sitting1-serial.log` (the chart as recorded,
the first line's noise kept).

**Test 5 — HP sitting 2 (24 September 2026, Cowork on Opus 5.5 at high
effort). The owner's word: passed.** *The setup:* no flash — the stick as
sitting 1 left it, nothing changed on it; the wiring unchanged. A later
boot of the same evening, as the design allows (separate days or at least
separate boots). One terminal: `python3 broker/chart.py /dev/ttyUSB0
stage7/out/hp-sitting2.log`, started before power-on; no broker, no relay,
no second address.

*The boot (23:03:46 by the chart):* the first line again noise bytes where
`S7: alive` stands; then the same lines as sitting 1's boot, with **`S7:
notebook 93 notes`** — the owner's two and sitting 1's 91 (its start, 80
hits, one miss, eight block notes, `done`) — and `S7: home 1 apps`; `S7:
mouse ready` at 23:03:47. The boot replay drew sitting 1's notes to `trial
sitting 1 done`; the strip `n 093`, `err 000`; the prompt row in layout A
(`? ask   ! grow   ! calculator`), no verdict.

*The sitting:* `! trial` at 23:06:11 — `trial: sitting 2 BAAB ABBA`;
`trial: sitting 2 done` at 23:09:29. The table, identical on the HP's
panel, on the chart and from `python3 stage7/trials.py --serial
stage7/out/hp-sitting2.log` (`no verdict: 1 done sitting(s), 3 needed` —
the count is of the one log it read): `1 B 10 0 1784`, `2 A 10 0 1700`, `3
A 10 1 1632`, `4 B 10 0 1610`, `5 A 10 0 1614`, `6 B 10 0 1555`, `7 B 10 0
1432`, `8 A 10 0 1514`. The one miss: block 3, cue 9 (`trial: 2 3 A 9
miss`, then its hit at 4717 ms). Eighty hit lines and one miss line on the
chart. The strip at the end: `cl 081` (80 hits and the one miss), `n 184`
(93 and the sitting's 91), `k 0008`, `err 000`; the prompt row in layout
A, no verdict yet. Block 1's first cue took 2627 ms: Cowork's step ran
straight from `! trial` into the eighty clicks and ended at `done`, so
sitting 1's procedure finding (the 196.5 s cue) did not recur. **The arrow
on the metal, the owner's words:** the arrow white, the cell black, and it
turns white when the mouse moves — the box solid again behind it, as in
sitting 1. No pair was compared: nothing is looked at before the verdict.

The evidence: `history/2026-09-24-ring7d-hp-sitting2-table.jpg` (the
monitor at `done`; the photograph's EXIF block removed and a C2PA content
credential added by Cowork's file delivery, the image data unchanged)
with its 1600-pixel copy, and
`history/2026-09-24-ring7d-hp-sitting2-serial.log` (the chart as recorded,
the first line's noise kept).

**Test 5 — HP sitting 3 and the verdict (24–25 September 2026, Cowork on
Opus 5.5 at high effort). The owner's word: passed, on the sitting and on
the verdict.** *The setup:* no flash — the stick as sittings 1 and 2 left
it; the wiring unchanged. A later boot of the same evening. One terminal:
`python3 broker/chart.py /dev/ttyUSB0 stage7/out/hp-sitting3.log`,
started before power-on; no broker, no relay, no second address. Before
the boot the owner pushed 2309407 and 9bee3e2 (origin at 9bee3e2).

*The boot (23:31:42 by the chart):* the first line again noise bytes where
`S7: alive` stands; then the same lines as sittings 1 and 2, with **`S7:
notebook 184 notes`** — what sitting 2 left — and `S7: home 1 apps`; `S7:
mouse ready` at 23:31:44.

*The sitting:* `! trial` at 23:56:02 (the chart's echo `hp`, two erases,
`! trial`) — `trial: sitting 3 ABBA BAAB`; `trial: sitting 3 done` at
23:59:09 and `trial: verdict A` 59 ms after it. The table, identical on
the HP's panel, on the chart and from `python3 stage7/trials.py --serial
stage7/out/hp-sitting3.log` (`stage7/out/hp-sitting3.trials.txt`): `1 A
10 0 1564`, `2 B 10 0 1340`, `3 B 10 0 1403`, `4 A 10 1 1842`, `5 B 10 0
1542`, `6 A 10 0 1301`, `7 A 10 1 1278`, `8 B 10 0 1533`, `done`,
`verdict A`. The two misses: block 4 cue 2 (then its hit at 2968 ms) and
block 7 cue 10 (then its hit at 3100 ms). Eighty hit lines and two miss
lines on the chart. Block 1's first cue took 3753 ms. The strip at the
end: `cl 082` (80 hits and the two misses), `n 277` (184, the sitting's
92 and the verdict note), `k 0013`, `err 000`; the prompt row in layout
A. Twelve of the thirteen keys are on the chart's echo (`h`, `p`, two
erases, `! trial`, Enter); the thirteenth has no echo — a key pressed
inside the sitting, where a key is ignored and counted by the rule, or a
key that prints nothing; it decides nothing. **The arrow on
the metal, the owner's words:** same as before, no bugs.

*The verdict, by TRIALS.md's pre-registered rule over the first three
`done` sittings* — in each pair a win for B when B's median is strictly
lower. Sitting 1: A 2390 B 1777 (B), B 1514 A 1780 (B), B 1800 A 1579
(A), A 1535 B 1529 (B). Sitting 2: B 1784 A 1700 (A), A 1632 B 1610 (B),
A 1614 B 1555 (B), B 1432 A 1514 (B). Sitting 3: A 1564 B 1340 (B), B
1403 A 1842 (B), B 1542 A 1301 (A), A 1278 B 1533 (A). **Wins for B: 8
of 12; ten needed.** Misses: the twelve A blocks 4 (one in each of
sittings 1 and 2, two in sitting 3), the twelve B blocks 0, so B's are
not greater. The first condition fails: **A stays.** The guest wrote
`trial verdict A` to the notebook at the end of sitting 3. The host
agrees: the three charts joined in order (`stage7/out/hp-sittings-all.log`)
and read by `python3 stage7/trials.py --serial` give `verdict A: sittings
[1, 2, 3], wins for B 8 of 12 (10 needed), misses A 4 B 0`
(`stage7/out/hp-sittings-all.trials.txt`). Cowork's count by hand from
the three tables gives the same. Nothing else was looked at. The owner's
words at the rehearsal (the boxes felt easier) are on the record above;
they are not part of the rule, and the rule gave A.

*After the sitting — one slip, recorded:* the owner typed a command meant
for mlrig's terminal on the HP's keyboard. None of it is on the chart,
and the next boot's `S7: notebook 277 notes` shows nothing was journaled.

*The verdict boot (25 September 2026, 00:16:26 by the chart
`stage7/out/hp-verdict-boot.log`):* a new boot, no flash; the same lines
with **`S7: notebook 277 notes`** (no `S7: mouse ready` — the mouse was
not moved). The row at the prompt is layout A (`? ask   ! grow   !
calculator`). `! trial` (its echo on the chart at 00:16:53) answered
**`trial concluded`** on the console: nothing journaled, one in `errors`
(`err 001` on the strip), `k 0008`, `n 277`. What this boot shows and
what it cannot: `trial concluded` shows the verdict note found on the
notebook. The row is the verdict's layout, but A is also the layout
before any verdict, so the row alone cannot show `layout_default` taken
from the note at boot; that read is proven in the twin by test 3 (the
default read at boot after a scripted verdict B).

The evidence: `history/2026-09-24-ring7d-hp-sitting3-table.jpg` (the
monitor at `done` with `verdict A`) and
`history/2026-09-25-ring7d-hp-verdict-boot-concluded.jpg` (the monitor at
`trial concluded`), each with its 1600-pixel copy — the photographs' EXIF
block removed (the GPS with it) and a C2PA content credential added by
Cowork's file delivery, the image data unchanged, as for sitting 2 — and
`history/2026-09-24-ring7d-hp-sitting3-serial.log` and
`history/2026-09-25-ring7d-hp-verdict-boot-serial.log` (the charts as
recorded, the first line's noise kept).

**Ring 7d — CLOSED 25 September 2026, by the owner's word on the
verdict.** The spec's Done-when asks for three sittings on the notebook,
the frozen analysis's verdict, and the DE's default following the
verdict. On the HP: three `done` sittings on its notebook (24 September
2026); `trial verdict A` journaled by the guest at the third `done` and
read back by `trials.py` from the three charts joined; and at the next
boot `! trial` answered `trial concluded`. The default is A, the layout
the row already had. The read of the verdict into `layout_default` at
boot is proven in the twin (test 3, a scripted verdict B); on the metal
it shows only as far as the row being A.

*The trial in numbers:* 240 cues on the HP in three sittings of eight
blocks. Block medians 1278 to 2390 ms on A and 1340 to 1800 ms on B.
B's median lower in 8 of the 12 pairs, ten needed. Misses 4, all on A.
**A stays.** One flash of the ring's stick (45,056 bytes) before sitting
1 and none after; no guest defect found on the metal.

*The ring's record:* 22 commits before this closure (`7272636` …
`d0e49f5`): items 0–14 one per item with 13b, the owner's GLASS.md
append (`6beb717`), the rehearsal, the three sittings, the plain
photographs. At the plan gate four Cowork amendments (A1 blocking: the
reserved prefix) and fourteen deviations accepted. The freeze at item 8,
the payload table at 1678 cases, 0 wrong. Cowork's pre-oracle review:
four defects in the unfrozen guest, fixed at item 13; one weakness in the
frozen checker, fixed by the owner's hand at item 13b — the project's
eighth freeze opening. All four automated tests green at item 14 (21
min). Test 5: the rehearsal in the windowed twin (not trial data, by the
owner's pre-registration), HP sittings 1 to 3, the verdict boot. Two
findings, both recorded and not fixed: the host's (the QEMU window under
Hyprland showed 80 of the 120 columns; for windowed runs,
`-display gtk,zoom-to-fit=on`), and the procedure's (sitting 1's first
cue waited 196.5 s while the owner reported to Cowork; it does not
decide pair 1, and the step was changed for sittings 2 and 3).

*The model note, for the owner's comparison:* CC ran every item of ring
7d on **Fable 5.1 at medium effort**. Cowork ran the spec, the plan review
and the pre-oracle review on Fable 5.1 at medium effort, and the
rehearsal, the three sittings and this closure on **Opus 5.5 at high
effort**. Ring 7d on Fable 5.1 medium: one blocking amendment of four,
one freeze opening, four pre-oracle defects, no metal defect. Ring 7c on
Fable 5.1 medium: three required amendments, no freeze opening, two
metal-only defects.

*Carried out of ring 7d:*
(1) The label-width sentence for TRIALS.md's "Layout B - the boxes",
written at item 13 and unapplied because the document is frozen and test
1 parses it cold. Its text, since `stage7/out/` is not in the
repository: *If the label is wider than the box's filled width (a narrow
screen), only its first `filled` characters are drawn, from the box's
first column; the box's target is the filled span as ever.* It waits for
a freeze opening with a parser check.
(2) The photographs committed before `9bee3e2` carry GPS in the
repository's history. The files are plain from `9bee3e2` on; removing
the old versions needs a history rewrite and a force push, which change
the hashes this file cites — the owner's decision, not taken.
(3) Windowed runs on Hyprland: `-display gtk,zoom-to-fit=on` on the QEMU
line.
(4) Stage 7's caveats, unchanged: the PHY speed after a reset, TIPG,
WIRE.md's halting sentence, the nineteen-line first boot never watched on
the metal, the x2APIC and trampoline paths.
(5) The HP's disk holds GermOS's table, 277 notes (the owner's two and
the trial's 275, the last `trial verdict A`) and the calculator; the
stick is as flashed for the trial.

The evidence of ring 7d in `history/`: the rehearsal's screenshot and
serial log; for each HP sitting the photograph of the table (with its
1600-pixel copy) and the chart; the verdict boot's photograph and chart.

## Ring 7c — the metal · opened 15 September 2026 · closed 18 September 2026

`stage7/plan-7c.md` was approved on 15 September 2026 with Cowork's seven
amendments (A1 `chart.py`'s non-blocking open before termios, DCD never
asserted on a three-wire cable; A2 under `CAP.SSS` a second for `DET` to
leave 0 after `SUD`, then ten seconds to `DET 3` or a named halt; A3 the
flash procedure's single-USB-line check, the `udisksctl` unmount before the
write and the power-off after `sync`; A4 the `/dev` mention bounded by `\b`;
A5 the mode-loop bound mirroring `surf_describe`'s mode-only limits; A6 the
`i8042:` pair on all three test 2 boots; A7 what `nmcli` does and how it is
undone) and every deviation accepted. **The model for this ring: Fable 5.1
at medium effort**, the owner's decision in the spec; Cowork reviews to the
same standard as every ring. Item 0 (this record, the plan's commit) is
done; the items follow one commit each, exactly as the plan says.

**The shape, from the plan** (its environment table holds the measured facts
behind every choice): **procedure and a guard, no new driver.** The EDID
guard — BAR2 read as an EDID only when the display is QEMU's VGA
(`1234:1111`), `S7: edid none` and the highest mode by area on any other,
plus a bound in the mode loop mirroring the console's fixed limits (A5); the
i8042 cold init — the controller self-test before the command byte is
written, `i8042: self-test ok` and `i8042: mouse reset ok` (or `i8042:
mouse none`, a line not an error) before `keyboard ready`, `ERR: i8042 …`
and a halt only for the controller, **no new `S7:` line** so every frozen
counter (18/17, 19/18) holds; `PxCMD.SUD` under `CAP.SSS` in the AHCI probe
(A2), unexercisable in the twin whose `CAP` is `0xc0141f05` with bit 27
clear; `stage7/mkstick.py` (unfrozen) writing `stage7/out/stick.img` — a
protective MBR, a GPT, one 64 MB ESP with `EFI/BOOT/BOOTX64.EFI` through
mtools' `image@@offset` form, no loop device, no `/dev`; the gate booting a
**copy** of it over `qemu-xhci` + `usb-storage` with no `esp.img` on SATA
(OVMF writes `NvVars` to the stick's FAT, so the file as built is the thing
test 1 parses and the owner flashes); the relay's grace close (the guest
side closed two seconds after the broker has finished, `WIRE.md` untouched);
`broker/chart.py` (the serial port at 115200 8N1 through `termios`, teed to
a file with timestamps, proven on a pty pair); the bodyguard extended
(`dd`, `of=`, `by-id`, `ttyUSB`, `nmcli` and every `/dev` spelling denied in
Bash, prose included; `/dev/tty*` narrowed to `/dev/tty`; one Stage 3
allowance flipped); `stage7/METAL.md`, the owner's document, unfrozen, in
the spec's step order with Cowork's A3 and A7. **The ports:** the relay on
**9997** in the twin (`python3 broker/relay.py --bind 127.0.0.1 --port
9997`), not the spec's 9998 — 9998 is the frozen twin's own listener; on
the HP's day `python3 broker/relay.py` with no flags (`10.0.2.4:9999 →
127.0.0.1:9999`) beside `python3 broker/wire.py` (not the spec's
`pointer.py`: `wire.py`'s twin rehearses on SATA over an e1000e). The gate
`stage7/test-7c.sh` and `stage7/checkmetal.py`, frozen at item 6: test 1
the stick parsed from the host; test 2 three boots over USB (`blank` at
`-smp 8`, `again` at 4, `novga` at 2 on `virtio-vga` for `edid none`); test
3 every stage re-proven in one scripted run of two boots at `-smp 4`
(Stage 2's typing, Stage 3's note across the reboot, Stage 4's `? ping`,
ring 6a's `! test app`, ring 6b's `! install echo` in `wire.py`'s twin, and
in the no-broker boot ring 6c's click on `! echo` doing ring 6b's launch);
test 4 the strings, the argv checks, the frozen bind battery and the
payload table. Test 1 is green from item 3; test 2 whole and test 3 from
item 8; test 4 from item 13.

| # | Test | Status |
|---|---|---|
| 1 | Artefact — the standing PE32+ checks, plus `stick.img` parsed from the host: protective MBR, both GPT headers and arrays with their CRCs, exactly one ESP-type entry at 2048..133119, `classify` `gpt`, every table sector as the builder spells it, `EFI/BOOT/BOOTX64.EFI` read back at the offset byte-identical to the build | **PASS** |
| 2 | Serial, the metal configuration — a copy of the stick over `qemu-xhci` + `usb-storage`, no `esp.img` on SATA, the SATA disk and the e1000e: nineteen lines at `-smp 8` with `S7: disk port 1` and the disk byte-exact from the host, eighteen at 4 with the disk byte-identical, `S7: edid none` and the gop line 1920x1080 on virtio-vga at 2; the `i8042:` pair once each in order between the glass core's line and the keyboard's on every boot, on serial and on the glass; every stick copy's tables unchanged | **PASS** |
| 3 | Every stage re-proven in the twin of the HP — one scripted run of two boots at `-smp 4`: `first note`, `? ping`, `! test app` with `k` and screen A, `! install echo` rehearsed in `wire.py`'s twin — the record's three entries, the relay's three, the germline's two with nineteen-line logs, the notes and home partitions, the twin's disk, obs E (`grows_served 0` by GLASS.md's rule); then with 9999 and 9997 closed — the note back above the prompt and `! echo` on the row, the arrow on the first move, a click on `! echo` launching it from the home partition with the echo exactly `! echo`, `b` to it, the strip's pointer field, the arrow parked, the disk and the stick copy untouched | **PASS** |
| 4 | The bodyguard, extended — the harness's strings (no QEMU line names `esp.img`), `check_argv_7c` on the checker's command and the frozen `check_argv_7b` on the twin's, the frozen bind battery, the payload table as a subprocess (1563 cases, 0 wrong), twenty-four spellings and words denied and twenty-three harmless sources, sinks and tools allowed | **PASS** |
| 5 | **Oracle — Wajira, on the HP** — the stick, the lines on the chart, the glass at native, a note across a power cycle, `? ping` over the LAN, `! install calculator` and its launch with the broker off, a click | **PASS — confirmed by Wajira on the HP, 18 September 2026, all eight steps; his word closes ring 7c and Stage 7.** (1) the lines on the chart in the twin's order — eighteen, never nineteen: the disk carried GermOS's table from the blind boot of 15 September, so every watched boot read `S7: disk port 0 488397168 notes 2048 home 34816` with `S7: notebook N notes` and no `S7: gpt written`; the format path is proven by the table the 15th left, which every boot since has accepted; (2) the glass at 1920x1080 (`history/2026-09-17-ring7c-first-glass-on-metal.jpg`); (3) and (4) `hello metal` typed and back after the power button (`history/2026-09-17-ring7c-hello-metal.jpg`); (5) `? ping` — *pong. I hear you, GermOS — the link is up and I'm ready when you are.*, `w 001 002675` (`history/2026-09-18-ring7c-pong-on-metal.jpg`, the eighth watched boot, the item 21 binary); (6) `! install calculator` — `installed calculator`, `g 000/001`, `w 002`, `! calculator` on the choices row (`-installed-calculator.jpg`); (7) power off, the broker and the relay stopped, power on — `S7: home 1 apps`, `w 000` (`-home-1-apps-broker-off.jpg`, the ninth watched boot); (8) the mouse moved — `S7: mouse ready`, the arrow, `pt` on the strip (`-mouse-arrow.jpg`) — and a click on `! calculator` launched it from the SATA disk with nothing on the wire: `running calculator`, 4096, `w 000 000000`, `io 000000/000000` (`-calculator-from-disk-4096.jpg`); each photograph has a 1600-pixel web copy beside it. The serial log of every boot in `stage7/out/metal.log` and the whole monitor dialogue is `history/2026-09-18-ring7c-serial.log`; the sixth boot's chart, which was read into another file, is `history/2026-09-17-ring7c-serial-sixth-boot.log`. The history of the row, kept: **steps 1 to 4 passed on 17 September 2026** (the second and third watched boots: eighteen lines in the twin's order, the glass at 1920x1080, `hello metal` kept across a power cycle — the photographs in `history/`); **step 5 stopped at `ERR: nic transmit timed out`** (the first frame's `DD` never set on the 82579LM; item 17 names the device's state before that halt; **the fourth boot's line read `tdh 0`, `txdctl 0`, `tarc0 0x403`, FWSM FW_VALID — the descriptor never fetched; item 18 sets the ich8lan hardware bits; the fifth boot's line read `tdh 0` still with `txdctl 0x00400000` and `tarc0 0x0d800403` — the bits in and not enough; item 19 waits on the ME's window before every register write, reads the ring registers back and widens the line with the device's TDLEN/TDBAL/TDBAH; **the sixth boot's line read `tdh 0` with `tdlen 128 tdbal 0x004ce000 tdbah 0x00000000 expect 0x00000000004ce000` — the ring configured in the device exactly as written, the lost-write branch closed; item 20 is the serial monitor and `broker/probe.py`, so the questions from here are asked over the wire, many per boot, no flash between them**). **the seventh boot (18 September 2026) stopped in the monitor and a CC session found the cause over the socket: TCTL's reset default `0x3003f0f8` carries `MULR` (bit 28), the driver's absolute write cleared it, and the 82579LM then never commits a packet with `EOP` — bit 28 alone sends, and TCTL `0x3003f0fa` with TARC1 `0x45000403` read `tdh 2 tdt 2 sta 0x01`; item 21 is that fix**. The first watched boot stopped after `S7: home 0 apps` before the nic line (item 16). Flash the stick built at item 21 once, boot with probe.py in place of the chart, type `? ping`, expecting `pong`; the monitor is there if the `e1k:` line comes again (`stage7/METAL.md`, "The monitor") |

**On this build** (15 September 2026; the sizes as of item 21, 18
September): the binary is 40,960 bytes (36,864 through item 16, ring 7b's
size; the section stepped up one page at item 17, and item 18's twenty
instructions, item 19's three routines, six read-backs and twenty-nine
call sites, item 20's monitor — five routines, twelve defines, ten
strings and the register table — and item 21's three instructions fit in
its padding); the stick 69,206,016 bytes (135,168
sectors), the ESP at LBA 2048 for 131,072; a boot from the stick over USB reaches `S7: alive` at
1.2–1.3 s and ready at 1.4–1.5 s, the SATA path's numbers; OVMF's GOP
lists 30 modes on QEMU's VGA and 23 on virtio-vga, 1920x1080 the highest
on the latter; the twin's `CAP` is `0xc0141f05` (`SSS` clear) and its
firmware sets `SUD` itself; the i8042 answers every command on the first
poll; the gate is five boots plus two rehearsals, 104 s; the payload table
1566 cases, 0 wrong.

**Caveats carried forward:**

- **Everything ring 7b carried** — the 82579LM's PHY, legacy descriptors on
  one queue with no link-change handling, plaintext on the home LAN, TLS at
  Stage 8 or the ring where traffic first crosses a network the owner does
  not own.
- **`CAP.SSS`:** written to the AHCI spec with A2's two-stage wait; the
  twin cannot exercise it (`SSS` clear); the HP's first `S7: disk` line is
  its test.
- **The i8042's real timing, AMI's GOP's mode list, the x2APIC path and the
  trampoline:** the twin approximates or never reaches them; test 2 on the
  HP will say.
- **The relay's grace close** is a tool's behaviour recorded here and in
  `METAL.md`, not a frozen criterion (deviation 7).

### Ring 7c — the build, item by item

**Item 0** — this record; `stage7/plan-7c.md` committed verbatim.
**Item 1** — the environment, measured on private copies under
`stage7/out/probe7c/` (gitignored) with a temporary probe spliced into a
copy of the source (never into `stage7/stage7.asm`, never committed); no
source changed, nothing frozen touched, no Claude call, no `/dev` path in
any command:

| Fact | Measured how |
|---|---|
| **mtools' `image@@offset` form works on this host:** a hand-built 66 MiB stick (`STICK_SECTORS` 135168; protective MBR with one `0xEE` entry; GPT at LBA 1 and its backup at the last LBA; one entry of the ESP type GUID, first LBA **2048**, last **133119**, 131072 sectors, the spec's 64 MB) formatted with `mformat -i stick.img@@1048576 -F -T 131072 -v GERMOS ::`, `mmd`, `mcopy` at the offset; `mdir` at the offset lists `BOOTX64 EFI 36864`; `mtype` at the offset extracts it **byte-identical** to the build; the host's `blkid -p` says `PTTYPE="gpt"`, `partx -s` lists `1 2048 133119 131072 64M EFI System`; DISK.md's `classify` says **`gpt`** and `parse_gpt` raises "a valid table without both GermOS partitions (found [])" — the AHCI driver would refuse it, which is right | `stage7/out/probe7c/mkstick_probe.py`; `blkid`, `partx`, `broker/metal.py` |
| **Ring 7b's closed binary boots from a copy of the stick over `qemu-xhci` + `usb-storage` with no `esp.img` on SATA**, the blank SATA disk on `ide.1` and the e1000e cage to a throwaway port (9996), at `-smp 2`, `4` and `8`: **nineteen lines**, `S7: disk port 1 131072 notes 2048 home 34816` (only port 1 holds a disk now), `S7: nic 6c:3b:e5:3b:86:45`, `S7: link up`, `console 120x67`; **`S7: alive` at 1.20–1.30 s and ready at 1.40–1.50 s from QEMU's start — the SATA path's numbers; OVMF's USB enumeration costs nothing measurable.** The gate keeps `timeout 60` and the 60 s ready window | `stage7/out/probe7c/boot.py`, eight boots |
| **OVMF did not write `NvVars` into the stick copy**: the copy is **byte-identical** to the built stick after every one of the eight boots (0 sectors differ), and no `NvVars` string lands on the SATA disk either — unlike ring 7a's `esp.img` on SATA, which changed on every boot. The plan's criterion (the stick copy's MBR, GPT header, entry array and backup unchanged after a boot) stands as written and is not tightened to byte-identity: OVMF's behaviour is the firmware's to change, and the owner's HP has its own | `boot.py`, `cmp`, `grep -c` |
| **The display that is not QEMU's VGA.** QEMU's VGA is `1234:1111` with BAR2 `0x810c5000`, a memory BAR (the EDID), and OVMF's GOP lists **30 modes** for it, all `PixelFormat` 1 (BGR), from 640x480 to **2560x1600**, 2048x2048 and 2000x2000 among them (mode 0 is the EDID's 1920x1080). **`virtio-vga` is `1af4:1050`**, class `0x0300`, and **its BAR2 reads `0x0000000c` — an I/O BAR**, so today's `edid_read` skips it by the existing `test al, 1` and prints **`S7: edid none`** already; OVMF's GOP lists **23 modes** for it, 640x480 to **1920x1080** (mode 22), all format 1, and the mode loop takes **1920x1080 — the highest by area** (1600x1200 is smaller); `console 120x67`; the glass draws. **`cirrus-vga` is `1013:00b8`**, BAR2 zero, **two modes**, 640x480 and 800x600; `edid none`, `800x600`, `console 50x37`. **So no QEMU display puts a valid EDID behind a memory BAR2 under a foreign vendor: the twin cannot exercise the guard's refusal directly.** The `novga` boot (virtio-vga, `edid none`, the gop line **1920x1080** — the literal from this run) is the spec's observable; **the guard's own proof is item 7's probe: the constant changed in a copy, QEMU's VGA with its valid EDID at BAR2 must then print `edid none`** | the probe's `P: display id` and `P: mode` lines on three displays |
| **`CAP` through the monitor on the stick boot: `0xc0141f05`, `PI` `0x3f`** — bit 27 (`SSS`) **clear**, as ring 7a recorded. **Port 1's `PxCMD` after the selection is `0xc017`** — `ST`, **`SUD` and `POD` already set by the firmware**, `FRE`, `FR`, `CR` — and `PxSSTS` `0x113` (`DET` 3, Gen 1, `IPM` 1). With `SSS` clear the `SUD` path of decision 4 and A2 is not taken in the twin; the code is written to the spec | `xp` on `obs + 0x2C0`; the probe's `P: pxcmd` line |
| **The i8042 as the twin answers it**, after `0xAD`, `0xA7` and the drain: **`0xAA` answered `0x55` on the first poll**; the command byte then reads **`0x77`** (translation on, both interrupts off, both ports disabled — bit 4 set by our own `0xAD`; ring 6c's `0x67` was read before any disable); the mouse's **`FA`, `AA`, `00` each on the first poll** (`polls-left 50` of `I8042_WAIT_TRIES` 50). QEMU's controller has no latency to measure; **deviation 9 is decided by the PS/2 specification alone: `I8042_WAIT_TRIES` becomes 100** (one second per answer, the mouse's post-reset self-test being specified at up to 500 ms), a change the twin cannot feel | the probe's `P: i8042` and `P: mouse` lines, three boots |
| **The console's limits for A5:** `SHADOW_SIZE` `0x10000` cells (its comment says "128x128 cells, this machine's 2048x2048 mode exactly, with room over" — 64 KB holds 65536 cells, so every mode OVMF lists here fits: 2560x1600 is 16000 cells); `surf_describe` checks `PANEL_CELLS` (`0x10000`) per panel and **`SURF_ROWS_MAX` 256 rows** at `.too_small` (`stage7.asm` 7256–7282); item 7 mirrors the mode-only ones | read |
| **The pty pair accepts the serial settings:** `os.open(name, O_RDWR\|O_NOCTTY\|O_NONBLOCK)`, `tcsetattr` with `B115200` in and out, `CS8\|CREAD\|CLOCAL`, `PARENB`/`CSTOPB`/`ICANON` clear, `VMIN` 1, then `O_NONBLOCK` cleared with `fcntl` — every setting reads back as set and bytes written to the master arrive (A1's order, inside one Python script; the slave's name never appears in a command) | a Python script on `pty.openpty()` |
| **The hook's verdicts today on the spelling table** (fed as payloads by `stage7/out/probe7c/spellings.py`, the spellings held as data): **denied** — `/dev/sda`, `//dev/sda`, `/dev//sda`, `/dev/./sda`, `/dev/disk/by-id/…`, `/dev/serial/by-id/…`, `"/dev/sda"`, `'/dev/'sda`, `$'/dev/sda'`, `/dev/`; **allowed today, to be denied at item 13** — `"/dev"/sda`, `/de\v/sda`, `\/dev\/sda`, bare `/dev`, `/dev/ttyUSB0`, `/dev/ttyS0`, `/dev/ttyACM0`, and the words `dd`, `of=`, `by-id`, `ttyUSB`, `nmcli`; **allowed and staying so** — `/dev/null`, `/dev/zero`, `/dev/urandom`, `/dev/random`, `/dev/stdin`, `/dev/stdout`, `/dev/stderr`, `/dev/fd/0`, `/dev/tty`, `/dev/pts/3`, `</dev/null`, `"/dev/null"`, `/devel/x`, `stage7/out/devices.txt` (A4), `add odd dd-x`, `lsblk`, `python3 stage7/mkstick.py`, `python3 broker/chart.py` | `spellings.py`, 40 payloads |
| The probe's guestfwd used a throwaway port (9996); the gate's ports were never touched; no packet left the cage; the probe's stick copies and disks are under `stage7/out/probe7c/` | `boot.py` |

**Decided at item 1, before any test is written:** the ready window stays
60 s and the gate's `timeout` 60; the `novga` display is `virtio-vga,edid=on`
and its gop literal `1920x1080`; the stick's constants are the probe's
(135168 sectors, the ESP at 2048 for 131072); `I8042_WAIT_TRIES` 100
(deviation 9); the guard is proven by item 7's constant-changed probe, not
by the `novga` boot, which is green on its EDID criterion already on ring
7b's binary (its red at item 3 is the missing `i8042:` pair alone).

**Item 2** — `stage7/mkstick.py` (unfrozen, the builder): the probe's
shape as decision 8 — `STICK_SECTORS` 135168, the ESP at LBA 2048 for
131072 sectors (64 MB), the protective MBR, both headers and both entry
arrays with their CRCs, `build_table()` returning every table sector for
the checker to compare a booted copy against; `mformat -F -T 131072`,
`mmd`, `mcopy` at `@@1048576`; exit 0 only if `mdir` at the offset lists
the file. Proven on the host: `classify` says `gpt`; `mtype` at the offset
extracts the build byte-identical; a second run overwrites cleanly; with
`BOOTX64.EFI` absent it exits 1 with a message and writes nothing.

**Item 3** — `stage7/test-7c.sh` with test 1 and test 2, and
`stage7/checkmetal.py`'s first two modes: `--stick` (the built stick parsed
from the host — the protective MBR, both headers and both arrays with their
CRCs, exactly one ESP-type entry at 2048..133119, `classify` `gpt`, every
table sector as `mkstick.build_table` spells it, `mdir` and `mtype` at the
offset); `--serial blank|again|novga SMP` (the checker's `qemu_argv` — the
stick copy over xhci + usb-storage, the SATA disk, the e1000e cage, no
`esp.img`; its `drive` with ring 6c's mouse steps; ring 7b's pattern lists
with the EDID line in either form; `check_i8042_lines` — the pair once, in
order, between the glass core's line and the keyboard's; the stick copy's
tables compared to the built file after the boot; the screen's last log
rows above the prompt). **The gate on ring 7b's binary: test 1 PASS; test 2
FAIL on exactly one thing in all three boots — the `i8042:` lines are `[]`
on serial and absent from the glass.** The `novga` boot passes its EDID and
mode criteria already (item 1's finding); the `again` boot's disk is
byte-identical; every stick copy's tables unchanged. `stage7/out/gate7c.item3.log`.

**Item 4** — `checkmetal.py --stages` (test 3, deviation 6) and test 3 in
`test-7c.sh`: the relay and mock lifecycles bound to `stage7/out/metal/`;
boot A — `first note`, `? ping`, `! test app` with `k` and screen A, `!
install echo`, obs E — judged by the frozen `check_question_entry`,
`check_grow_entry` (call 1), `check_install_entry` (call 2), the relay's
three entries by `question_bytes` and the frame lengths, the two `_7b`
germline transcriptions, the notes partition `["first note"]`, echo on the
home partition, the twin's disk, screen A, obs E with `grows_served 0` by
GLASS.md's rule and the i8042 command byte by `check_i8042`; boot B with
9999 and 9997 closed — screen N (`first note` above the prompt, `! echo`
on the row), the arrow, a click on `! echo` at the column
`pointer.choice_targets` gives, `b`, the arrow parked, obs L, screen L,
obs L2, Esc — judged by `strip_mouse_line`, eighteen lines with `notebook
1 notes` and `home 1 apps`, the echo exactly `! echo` (the line the click types, as ring 6c made it), `check_one_cell_panel`,
`check_mode_field`, `check_choices`, the obs counters (`wire_conns 0`,
the bytes unchanged, the packets, one click, one hit), `check_arrow_at`,
`check_strip_6c`, the disk and the stick copy untouched. **On ring 7b's
binary (`stage7/out/stages.item4.log`): every check passes except the two
serial-log checks, each on the `i8042:` pair alone** — the ring adds two
lines and takes nothing away.

**Item 5** — `checkmetal.py --cage` (test 4) and test 4's self-assertions
in `test-7c.sh`: (a) the harness's strings — the cage, the MAC, both
displays, the machine, the SATA disk and the stick helper under
`stage7/out/metal/`, and no QEMU line of its own naming `esp.img`; (b)
`check_argv_7c` on the checker's command (one cage to 9997, five devices —
the display, the xhci, the usb-storage on the drive named `stick`, the
`ide-hd` on `ide.1`, the e1000e on `n0` with the MAC; two raw drives under
`stage7/out/`, neither virtio, neither `esp.img`, neither `stick.img`
itself) and the frozen `check_argv_7b` on the twin's as `wire.py` builds
it, unchanged; (c) the frozen bind battery; (d) the payload table as a
subprocess, exit 0 and `0 wrong` required, plus the spot checks held as
data — the flash's words and every `/dev` spelling of decision 7 and A4
denied, the harmless sources and sinks and this ring's tools allowed.
**On today's hook (`stage7/out/cage.item5.log`): (a), (b) and (c) pass,
the table is 1444 cases 0 wrong, and (d) names exactly the fourteen
spellings and words the hook allows today** — item 13's flips.

**Item 6** — the freeze: `PROTECTED` grows `stage7/test-7c.sh` and
`stage7/checkmetal.py`, the hook's comment saying why and why `METAL.md`,
`mkstick.py`, `relay.py`, `chart.py`, `mkimage.sh`, `stage7.asm`,
`claude_backend.py` and `plan-7c.md` are not; `payloads.py` gains the ring
7c freeze group — the battery on both paths, the heredoc and `sed -i`
denials, the allowances measured before the plan and at item 1 (the gate,
the checker's modes, the builder and the tools writable, the mtools lines
at the offset, the stick boot, the `novga` boot, the twin's line under the
metal scratch, the oracle's line, the probe's line, the host witnesses, the
scratch wipe, `git add`) and the denials (a stick or a disk outside `out/`,
a shorthand). **1524 payloads, 1020 denied, 504 allowed, 0 wrong**; one
append into the checker denied live. The gate whole on ring 7b's binary
(`stage7/out/gate7c.item5.log`): test 1 PASS, tests 2–4 FAIL by design on
the `i8042:` pair and today's hook.

**Part 2 — item 7** (`stage7/stage7.asm`): **the EDID guard and the mode
bound.** `edid_read` keeps register 0's device:vendor word in `R10D` and,
after the class matches, compares it with `EDID_QEMU_VGA` (`0x11111234`) —
any other display goes to `.none` and prints `S7: edid none` without BAR2
ever being read. The mode loop, before a mode is a candidate, mirrors the
console's fixed limits (A5) — at least 8 cells each way, at most
`STRIP_CELLS/2` columns, the panels' rows (rows − 4) at most
`SURF_ROWS_MAX`, the cells in all at most `SHADOW_SIZE` — and skips a mode
that fails one; `PANEL_CELLS` is judged as before. The binary is 36,864
bytes still. **Probed on private copies of the source (never committed),
each booted from its own stick copy:** (a) the guard's constant changed —
QEMU's VGA, with its valid EDID at BAR2, prints **`S7: edid none`** and
takes the highest by area, **2048x2048**, `console 128x128`; (b) the cell
bound lowered to 8000 with the guard off — 1920x1080 (8040 cells) skipped
for **1600x1200** (7500 cells, the next by area); (c) the rows bound
lowered to 60 with the guard off — 1920x1080 (67 rows) skipped for
**1600x900**. The real binary: `S7: edid 1920x1080` on QEMU's VGA, `S7:
edid none` and 1920x1080 on virtio-vga, as before. **`./stage7/test.sh`
and `./stage7/test-7b.sh` on this binary: all four PASS each**
(`stage7/out/gate7a.item7.log`, `gate7b.item7.log`).

**Item 8** (`stage7/stage7.asm`): **the i8042 cold init** — after the two
disables and the drain, the controller's self-test `0xAA` must answer
`0x55` within the bound (a timeout or another byte: `ERR: i8042 self-test
failed`, a halt), then **`i8042: self-test ok`**; the command byte read
*after* the self-test (a controller that passed and then falls silent:
`ERR: i8042 command byte not answered`), the read-modify-write, the
read-back and `0xA8` as ring 6c wrote them; the mouse's reset, defaults
and reporting with every failure going to **`i8042: mouse none`** and
`mouse_id` 0 — a line, never an error — and success printing **`i8042:
mouse reset ok`**; `i8042_wait_ibf`'s exhaustion `ERR: i8042 input buffer
never emptied`. `I8042_WAIT_TRIES` 100 (deviation 9, decided at item 1).
The binary is 36,864 bytes still. **Probed on private copies:** the
expected self-test byte changed to `0x56` — eighteen lines, the named
error, no keyboard, one `S7: alive` (a halt); the expected reset byte
changed to `0xAB` — `self-test ok`, `mouse none`, nineteen lines, the
keyboard ready. **The gate: tests 1, 2 and 3 PASS** (the pair on every
boot on serial and on the glass; every stage re-proven in one run with
the arrow and the click); test 4 red on the hook alone. **`./stage7/test.sh`
and `./stage7/test-7b.sh`: all four PASS each** (`stage7/out/gate7c.item8.log`,
`gate7a.item8.log`, `gate7b.item8.log`).

**Item 9** (`stage7/stage7.asm`): **`PxCMD.SUD` under `CAP.SSS`** (decision
4, A2) in `disk_select`'s probe loop — with `SSS` set, `SUD` on each
implemented port before its `PxSSTS` is looked at; a second for `DET` to
leave 0 (stays 0: an empty port, passed); ten seconds
(`AHCI_SPINUP_TRIES`) for a device that appeared to reach `DET 3, IPM 1`,
or **`ERR: ahci port N did not come up after spin-up`** and a halt. With
`SSS` clear the path is ring 7a's, byte for byte. The binary is 36,864
bytes still. **Unexercisable in the twin** (`SSS` clear, the firmware
already sets `SUD`); **probed with the `SSS` test forced true on private
copies:** the five empty ports passed after a second each, the disk found
on port 1, ready at 6.5 s; the spin-up's target made unreachable — the
named halt naming port 1 after ten seconds, one `S7: alive`. The HP's
first `S7: disk` line is the real test. **The gate: tests 1–3 PASS;
`./stage7/test.sh` and `./stage7/test-7b.sh` all four PASS each**
(`stage7/out/gate7c.item9.log`, `gate7a.item9.log`, `gate7b.item9.log`).

**Item 10** (`broker/relay.py`, unfrozen): **the grace close** (decision 5)
— once the broker has finished, the guest side is given `GRACE` 2.0 s to
close; if it has not, the relay shuts and closes it and serves the next
connection; the log line's bytes as counted, `error` null, a stderr note.
WIRE.md untouched. **Proven on the host** (`stage7/out/probe7c/relay_grace.py`):
a client holding its socket after reading `pong` whole; the next client
served **2.00 s** after the first's answer; three log lines, every error
null, `up 8 down 8`; a closing client logged at once; ring 7b's relay
proof re-run, every assertion held. `./stage7/test-7b.sh` all four PASS;
the 7c gate tests 1–3 PASS (`stage7/out/gate7b.item10.log`,
`gate7c.item10.log`).

**Item 11** (`broker/chart.py`, unfrozen): **the serial reader** (decision
6, A1) — the port opened `O_RDWR | O_NOCTTY | O_NONBLOCK`, termios set raw
at `B115200`, `CS8 | CREAD | CLOCAL`, no parity, one stop bit, `VMIN` 1,
then `O_NONBLOCK` cleared (a three-wire null-modem cable never asserts DCD;
without this order the open would hang and the HP would be wrongly
suspected); every line to stdout as it arrives and to the log file with
a millisecond timestamp, flushed per line; a partial line kept at Ctrl-C;
a port that cannot be opened a loud exit 2. **Proven on a pty pair**
(`stage7/out/probe7c/chart_proof.py`, the slave's name computed inside the
script): five lines in — one with a stray `\r`, one with a non-UTF-8 byte,
one partial at SIGINT — five out on stdout and in the log with the
timestamp's shape, exit 0; a path under `out/` that does not exist, exit
2 with the reason. The usage text names the adapter's usual path once,
inside the file.

**Item 12** — `stage7/METAL.md`, the owner's document (decision 10, A3,
A7), unfrozen: step 0 once before the day (the `dialout` group, the build
the gate passed, the network thought through); step 1 `lsblk` with
exactly one `usb` line by SIZE and MODEL; step 2 the by-id path and the
`udisksctl unmount -b` of every mounted partition, and why; step 3 the
flash by the owner's hand with `conv=fsync`, `sync`, `udisksctl power-off
-b`; step 4 the wiring; step 5 the LAN port's second address by `nmcli`
(the bounce, the persistence) with the `ip addr add` fallback (gone at
reboot), then the three terminals — `python3 broker/wire.py`, `python3
broker/relay.py` with no flags, `python3 broker/chart.py` on the adapter's
port started before power-on; step 6 power on; step 7 the debugging
table, line by line from `nothing at all` to `keyboard ready and no
prompt`; step 8 test 5 in order; step 9 the chart and the photograph into
`history/` and the second address's removal; a closing section on what
the twin could not prove. Written with the Write tool; every command
copied from the files as they stand.

**Item 13** — **the bodyguard extended** (decision 7, A4) —
`.claude/hooks/protect-tests.py`: the command normalised for the
bodyguard's eyes before the device rule (quotes and backslashes deleted,
runs of slashes and dot segments collapsed), a bare `/dev` a mention at a
word boundary (`/devel`, `/devices` stay ordinary), `/dev/tty` itself the
only terminal allowed (the named serial ports denied), and `METAL_WORDS`
— `dd` as a word on its own, `of=`, `by-id`, `ttyUSB`, `nmcli` — denied
wherever they appear, prose included. `payloads.py`: the ring 7c
bodyguard group (twenty-five denials, fourteen allowances) and the Stage
3 allowance of `dd` into `out/` flipped to a denial with its label saying
why. **1563 payloads, 1046 denied, 517 allowed, 0 wrong**; one word in
prose denied live. **`./stage7/test-7c.sh`: ALL FOUR AUTOMATED TESTS
PASS** (`stage7/out/gate7c.item13.log`). **The regression chain on this
tree, every gate green:** `./stage7/test.sh`, `./stage7/test-7b.sh`,
`./stage6/test.sh`, `./stage6/test-6b.sh`, `./stage6/test-6c.sh`, Stages
5–0 (`stage7/out/gate7a.item13.log`, `gate7b.item13.log`,
`chain13.*.log`).

**Item 14** — this handover to the green-pending-oracle state; `CLAUDE.md`'s
build block gains `python3 stage7/mkstick.py` and `./stage7/test-7c.sh`,
the windowed command its ring 7c shape (the stick over USB as a copy,
9997), and four gotchas (no QEMU display stands in for a foreign display
with an EDID at BAR2; a prose rule against a path must see through the
shell's quoting; a click on a launch item types the launch line; OVMF's
`NvVars` on a stick copy — assert what the guest must never do, never
byte-identity); `README.md`'s Stage 7 paragraph and running section gain
ring 7c; the gate re-run whole and timed (104 s, all four PASS,
`stage7/out/gate7c.item14.log`); the payload table re-run, 1563 cases, 0
wrong. The probe artefacts stay under `stage7/out/probe7c/` (gitignored)
for the review; nothing frozen touched.

**Item 15** — from Cowork's pre-oracle review: **the ports re-disabled
after the self-test.** In `mouse_init`, once `0xAA` has answered `0x55` and
before `i8042: self-test ok` is printed, `0xAD` and `0xA7` go through
`i8042_cmd` again and the output buffer is drained. On some real
controllers the self-test resets the controller and re-enables both ports,
and a device's power-on byte (the keyboard's `0xAA`, the mouse's `0xAA
0x00`) can then sit in the output buffer ahead of the command byte — the
`0x20` read would take a device byte as the command byte, clear
translation and write it back: a dead keyboard on the HP. The twin cannot
show the difference; the rule stands in the comment and as a CLAUDE.md
gotcha. The binary is 36,864 bytes still. `./stage7/test-7c.sh`,
`./stage7/test.sh` and `./stage7/test-7b.sh`: all four PASS each
(`stage7/out/gate7c.item15.log`, `gate7a.item15.log`, `gate7b.item15.log`);
the payload table 1563 cases, 0 wrong.

**Item 16** — from the HP's first watched boot, 17 September 2026: **the
e1000e reset on the metal.** The chart (`stage7/out/metal.log`) showed
twelve lines — `S7: alive`, `S7: edid none`, `S7: gop 1920x1080 fb
0xe0000000`, boot services exited, gdt and paging ours, idt ready, `cores
found 4`, `cores woken 4`, `console 120x67`, `S7: disk port 0 488397168
notes 2048 home 34816`, `notebook 0 notes`, `home 0 apps` — then nothing:
no `ERR:`, no exception line, no repeat, the monitor black, which is
expected before the glass core's first frame. So the x2APIC path, the
trampoline, AMI's GOP and the AHCI with `SUD` all passed on real silicon
on the first boot, and the processor stopped inside `e1k_attach` before
`msg_nic`. The HP's own view from live Ubuntu (`stage7/out/hp-lspci.log`):
the 82579LM (`8086:1502`, `00:19.0`, BAR0 `f7c00000` 128 KB, subsystem
`103c:3397`, MSI on, FLR capable) is healthy — Linux's e1000e reads
`6c:3b:e5:3b:86:45` from it (`MAC: 10, PHY: 11`) and the link comes up at
1000 Mbps full duplex. **The defect** (`stage7.asm` 5204–5207): `CTRL.RST`
written and `CTRL` read back in the very next instruction. On the PCH's
integrated LAN an MMIO access straight after the reset write hangs the
hardware — no fault, no timeout; Intel's own driver
(`drivers/net/ethernet/intel/e1000e/ich8lan.c`, `e1000_reset_hw_ich8lan`)
writes `CTRL.RST`, says in a comment that a flush cannot be issued there
because it hangs the hardware, and sleeps 20 ms before its next register
access. **The fix:** one `pit_wait` of `PIT_25MS` (an existing constant)
between the reset write and the first read of `CTRL`; the bounded poll and
`ERR: nic did not complete its reset` unchanged; no new `S7:` line, no
frozen counter changed, `WIRE.md` untouched (it says the reset is
awaited, and now it is from the first read). Nine bytes of code, 25 ms on
every boot; the binary is **36,864 bytes still** (the section's padding
absorbs it). **Tests red before code — said plainly: the twin cannot see
this defect.** QEMU's 82574L answers the immediate read, so no test was
written red for it and no expectation was invented. What the twin can say
was recorded on a private copy first (`stage7/out/probe7c/probe16.asm`,
never committed, packed into a private stick and booted with the item 1
harness at `-smp 4` on the throwaway port): nineteen lines, `S7: nic
6c:3b:e5:3b:86:45`, `S7: link up`, alive 1.30 s and ready 1.50 s — item
1's numbers — the stick copy's tables unchanged, 0 sectors differing; the
binary built from the source afterwards is byte-identical to the probe's.
**The two neighbours, raised at the plan gate and left alone by its
decision:** (a) Linux takes the `EXTCNF_CTRL.SWFLAG` semaphore around this
reset because on a vPro board the ME shares the LAN; even Linux resets
anyway when the acquire times out. Not taken here — the hang matches the
immediate read exactly, and one variable per boot is the debugging
strategy. It becomes the next candidate if the next chart shows the nic
line with a wrong MAC, `ERR: nic has no address in RAL/RAH`, or a link
that never comes: about fifteen lines, a bounded set-and-verify of bit 5
at `0x0F00` before the reset and a clear after the `ICR` read, no new
line. (b) The ten-second link wait is the next thing the twin could not
prove; the next boot decides it by itself — `S7: link up`, or `ERR: nic
link did not come up within 10 s`, the named error that names the next
item (the PCH PHY through `MDIC`, `CTRL.PHY_RST`, `ich8lan.c`'s post-reset
workarounds). `CLAUDE.md` gains the gotcha; `stage7/METAL.md` step 7 gains
the row for `S7: home N apps` then nothing, the sentence that the monitor
is black until `S7: glass core`, and the reset timing under what the twin
could not prove. **`./stage7/test-7c.sh` (103 s), `./stage7/test.sh` (459 s)
and `./stage7/test-7b.sh` (335 s) on the same binary: all four tests PASS
each** (`stage7/out/gate7c.item16.log`, `gate7a.item16.log`,
`gate7b.item16.log`); the payload table 1563 cases, 1046 denied, 517
allowed, 0 wrong. The stick rebuilt: `stage7/out/stick.img`, 69,206,016
bytes, the ESP at LBA 2048..133119 holding the 36,864-byte binary. No
flash, no `/dev` path, nothing outside the repository; the owner's broker
and relay from the first day were stopped so the gates could hold their
ports.

**Item 17** — from the HP's second and third watched boots, 17 September
2026: **the transmit timeout names the 82579LM's state.** With item 16 the
boot goes all the way (`stage7/out/metal.log`, the boots at 19:00:45 and
19:06:58): eighteen `S7:` lines in the twin's order on the disk the 15th
formatted (`S7: disk port 0 488397168 notes 2048 home 34816`), `S7: nic
6c:3b:e5:3b:86:45` 38 ms after `home`, `S7: link up` in the same
millisecond, `S7: component region`, `S7: obs page`, `S7: glass core 2`,
`i8042: self-test ok`, `i8042: mouse reset ok` 415 ms later, `S7: keyboard
ready`; the glass at 1920x1080 on the monitor; `hello metal` typed at
19:03:58 and back above the prompt after a power cycle (`S7: notebook 1
notes` at 19:06:58). **Test 5 steps 1 to 4 passed**; the photographs are
`history/2026-09-17-ring7c-first-glass-on-metal.jpg` and
`history/2026-09-17-ring7c-hello-metal.jpg` (the owner's files, committed
with this item at his request, A1). **Step 5:** `? ping` at 19:08:43.197,
then `ERR: nic transmit timed out` at 19:08:48.403 and the halt — the
first frame, the ARP for `10.0.2.4`, sat in its legacy descriptor for
`VQ_POLL_TRIES` (five seconds) with `DD` never set. What is known: both
rings are page-aligned and below 4 GB (`ERR: nic ring sits above 4GB` was
not printed), bus mastering is set in the same `pci_cfg_write32` the AHCI
uses, the link is up, the MAC is right. This is ring 7b's caveat exactly —
the twin's 82574L cannot show what the PCH's integrated LAN does with a
descriptor — and item 16's class again: a difference between the 82574L
and the 82579LM that no gate can see. **The item is one thing, no fix**
(`stage7/stage7.asm`): on the timeout path in `e1k_send`, before
`serial_err` halts, `e1k_tx_state` prints one line through the tee (so it
is on the chart and on the glass):

```
e1k: tdh N tdt N status 0x… ctrl 0x… tctl 0x… txdctl 0x… tarc0 0x… ctrlext 0x… fwsm 0x… sta 0x… ring 0x…
```

— TDH (`0x3810`) and TDT (`0x3818`) in decimal; STATUS (`0x0008`), CTRL
(`0x0000`), TCTL (`0x0400`), TXDCTL0 (`0x3828`), TARC0 (`0x3840`), CTRL_EXT
(`0x0018`) and FWSM (`0x5B54`) as eight hex digits; the descriptor's status
byte as two; the transmit ring's physical address as sixteen (identity
mapped: the label's address is the bus address the device was given).
Four defines, one helper (`serial_puthex32`), one routine, eleven strings;
the numbers choose the fix, one item, next. **How to read it:** `tdh`
still **0** — the descriptor was never fetched, which points at the PCH
LAN's descriptor-fetch setup, the `TXDCTL` and `TARC` bits Linux sets in
`e1000_initialize_hw_bits_ich8lan` before it transmits; `tdh` at **1** —
the frame went out and only the `DD` write-back is missing; `status` **bit
4** (`TXOFF`) set — transmit is paused by flow control; `fwsm` says whether
the ME holds the interface; `ctrlext` for completeness. **No new `S7:`
line:** the `e1k:` line is on a failure path no green run takes, so every
frozen counter (18/17, 19/18) holds; `WIRE.md` untouched (the named error
is unchanged and still halts). **Proven on a private copy with the path
forced** (`stage7/out/probe7c/probe17.py`, never committed: the poll's
`DD` test replaced by a test that never passes, the copy assembled into a
private stick copy and booted at `-smp 4` on the throwaway port, `? ping`
typed through the monitor): the line printed once, formatted as specified
to the regex, `ERR: nic transmit timed out` the very next line five
seconds after the echo, nothing after it and one `S7: alive` — the halt
followed. **The twin's reading, the reference beside the HP's future
line:** `e1k: tdh 1 tdt 1 status 0x00080283 ctrl 0x00140241 tctl
0x0003f0fa txdctl 0x00000000 tarc0 0x00000403 ctrlext 0x00000000 fwsm
0x00000000 sta 0x01 ring 0x00000000004ce000` — the 82574L fetched the
descriptor, sent the frame and wrote `DD` back (`sta 0x01`); only the
forced test ignored it. **The binary is 40,960 bytes** (from 36,864: the
section stepped up one 4 KB page; test 1 judges the PE fields, not the
size); the stick rebuilt, 69,206,016 bytes, the ESP at LBA 2048..133119
holding it. **`./stage7/test-7c.sh` (104 s), `./stage7/test.sh`
(459 s) and `./stage7/test-7b.sh` (314 s) on the same binary:
all four tests PASS each** (`stage7/out/gate7c.item17.log`,
`gate7a.item17.log`, `gate7b.item17.log`); no `e1k:` line in any gate's
serial capture; the payload table 1563 cases, 1046 denied, 517 allowed, 0
wrong. `stage7/METAL.md` step 7 gains the row for the timeout and its
reading. No flash, no `/dev` path, nothing outside the repository; the
stick is the owner's hand. No CLAUDE.md gotcha yet: the fix item earns it.

**Item 18** — from the HP's fourth watched boot, 17 September 2026: **the
transmit descriptor fetch on the 82579LM — the ich8lan hardware bits.**
With item 17 the boot went to `S7: keyboard ready` as before
(`stage7/out/metal.log`, 19:50:15, eighteen lines on the same disk); `?
ping` at 19:50:48.998 ended at 19:50:54.218 in the item 17 line and the
halt:

```
e1k: tdh 0 tdt 1 status 0x00080483 ctrl 0x00100240 tctl 0x0003f0fa txdctl 0x00000000 tarc0 0x00000403 ctrlext 0x01481000 fwsm 0x6001c04c sta 0x00 ring 0x00000000004ce000
ERR: nic transmit timed out
```

**Read field by field:** `tdh 0` after `tdt 1`, `sta 0x00` — the
descriptor was never fetched, the `tdh 0` half of item 17's rule; `status`
bit 1 (LU) set, bits 7:6 = 10 (1000 Mb/s), bit 0 (FD) set, bit 19 (GIO
master enabled) set, **bit 4 (TXOFF) clear** — the link is up at 1000 full
and transmit is not paused by flow control; `ctrl` SLU (bit 6) and bit 20;
`tctl` exactly what `e1k_attach` wrote (EN, PSP, CT 0xF, COLD 0x3F; MULR,
bit 28, clear); `txdctl 0x00000000` — no prefetch, host or write-back
threshold, GRAN 0; `tarc0 0x00000403` — COUNT 3, ENABLE (bit 10) and
nothing above it; `ctrlext 0x01481000` — bits 12, 19, 20, **22** and 24
already set by the firmware; `fwsm 0x6001c04c` — **FW_VALID (bit 15) set:
the ME is present and shares the LAN**; `ring 0x4ce000`, page-aligned and
below 4 GB. Beside it the twin's reference line (`tdh 1 tdt 1 … txdctl
0x00000000 tarc0 0x00000403 … sta 0x01`): the 82574L fetches a descriptor
with the same zero TXDCTL and the same TARC0; the PCH's LAN does not.
**What Linux does before this family transmits:**
`e1000_initialize_hw_bits_ich8lan` in
`drivers/net/ethernet/intel/e1000e/ich8lan.c`, called from
`e1000_init_hw_ich8lan` on every init before `setup_link` (the current
source, fetched and read this session), sets read-modify-write: CTRL_EXT
bit 22 (plus PHYPDEN, bit 20, on pchlan and later — already set on the
HP); TXDCTL(0) bit 22; TXDCTL(1) bit 22; TARC(0) bits 23, 24, 26, 27 (28
and 29 only on ich8lan); TARC(1) bits 24, 26, 30, and bit 28 when
TCTL.MULR is clear. **The item is one fix** (`stage7/stage7.asm`): in
`e1k_attach`, right after the reset's second `IMC` write and the `ICR`
read and before the MAC is read — Linux's place, before the link is set
up, and so before TCTL is enabled — those bits, read-modify-write each
register, with `e1k_idx` (the index into `e1k_ids`, stored at the PCI
scan's hit: 0 the 82574L, 1 and 2 the PCH parts) choosing the split.
**The split, from the 82574 datasheet (rev 3.3, read this session) and
Linux's own 82574 path (`e1000_initialize_hw_bits_82571`) — the answer
the plan gate asked for:** CTRL_EXT bit 22 is a *defined* bit on the 82574
("Tx LS Flow"); TXDCTL bit 22 and TARC0 bit 26 are *reserved* on the
82574 by its datasheet, yet Linux sets both on the 82574 too, so those
three go to every e1000e and the twin exercises every register and every
helper the item touches; TARC0 bits 23, 24, 27 and TARC1 bits 24, 26,
28, 30 are reserved on the 82574 ("should be written to 0") and Linux
never writes them there (it clears TARC0 27 on the 82574), so they go to
the PCH parts only, gated by id — bit 28 of TARC1 because our TCTL never
sets MULR. Five new defines, two register offsets, one BSS dword, one
store in the scan, twenty-two instructions, **one write per register as
Linux does it** — the first draft wrote TARC0 twice on the PCH path
(the common bit, then the PCH bits by a second read-modify-write), and a
device that reads a reserved bit as 0 would have lost bit 26 on the
second write; caught reading the diff while the first gate run was
under way, the mask folded into one write, the probe and all three
gates rerun on the corrected binary. `e1k_send`, `e1k_tx_state`,
`e1k_poll` and the strings untouched. **No new `S7:` line**, no frozen
counter moved; `WIRE.md` untouched — its init description names no
TXDCTL or TARC field and nothing in it becomes false. **Tests red before
code — said plainly: the twin cannot see this defect either.** QEMU's
82574L fetches without the bits, so no test was written red and no
expectation invented. **What the twin can say, on private copies**
(`stage7/out/probe7c/probe18.py`, never committed): two builds, each with
one splice after the hardware bits printing `p18: ctrlext … txdctl0 …
txdctl1 … tarc0 … tarc1 …` read back from the device, packed into a
private stick copy and booted over `qemu-xhci` + `usb-storage` at `-smp
4` on a fresh 64 MB disk on the throwaway port. **A, the source as
written:** `p18: ctrlext 0x00400000 txdctl0 0x00400000 txdctl1
0x00400000 tarc0 0x00000403 tarc1 0x00000403`. **B, the gate forced
(`e1k_idx` set to 1, the twin standing in for the 82579LM):** `p18:
ctrlext 0x00400000 txdctl0 0x00400000 txdctl1 0x00400000 tarc0 0x08000403
tarc1 0x50000403`. Both: nineteen `S7:` lines, `S7: nic
6c:3b:e5:3b:86:45`, `S7: link up`, `S7: keyboard ready`, one `S7: alive`,
no `ERR:`, the stick copy's tables unchanged. **One thing the probe
taught, recorded not assumed:** QEMU's `e1000e_get_tarc`
(`hw/net/e1000e_core.c`) reads TARC through a mask of bits 10:0 and
27..30 — the datasheet's "reads as 0" for 26:11 — so TARC0 bits 23, 24
and 26 and TARC1 bits 24 and 26 are stored by the model (`e1000e_putreg`,
verbatim) but never read back, and the probe's first expectation
(`tarc0 0x04000403`, then `0x0d800403`/`0x55000403`) was wrong by
exactly those bits; the second run's expectation is the model's mask.
CTRL_EXT (only ASDCHK and EE_RST masked), TXDCTL0, TXDCTL1, TARC0 27 and
TARC1 28 and 30 read back set: the write path is proven for every bit
the model shows, and the 82579LM's own TARC reads are for the fifth boot
to show through the `e1k:` line, if it prints again. **The binary is
40,960 bytes still**; the stick rebuilt, 69,206,016 bytes, the ESP at LBA
2048..133119 holding it. **`./stage7/test-7c.sh` (104 s), `./stage7/test.sh`
(458 s) and `./stage7/test-7b.sh` (313 s) on the same binary: all four
tests PASS each** (`stage7/out/gate7c.item18.log`, `gate7a.item18.log`,
`gate7b.item18.log`); no `e1k:` or `p18:` line in any gate's serial
capture; the payload table 1563 cases, 1046 denied, 517 allowed, 0
wrong. **The next candidates, in
order, if the fifth boot's line still says `tdh 0`:** (1) **the ME** —
`fwsm 0x6001c04c` has FW_VALID set, so the Management Engine shares this
LAN; item 16's neighbour (a), the `EXTCNF_CTRL.SWFLAG` semaphore at
`0x0F00` — a bounded set-and-verify of bit 5 before the reset and a clear
after the `ICR` read, about fifteen lines, no new line; with `ich8lan.c`'s
`e1000_acquire_swflag_ich8lan` open; (2) **the transmit descriptor
write-back policy** Linux applies later in `e1000_init_hw_ich8lan`
(TXDCTL GRAN with WTHRESH 1 and PTHRESH 31, `E1000_TXDCTL_FULL_TX_DESC_WB`
and `MAX_TX_DESC_PREFETCH`) and `CTRL_EXT.RO_DIS` (bit 17); (3) `tdh 1`
on the line instead — the write-back item, as item 17 said. **No
CLAUDE.md gotcha this item, deliberately:** the gotcha is written at the
closure, when the fifth boot proves or refutes the fix — a rule typed
before its boot would be a guess of ring 6b item 10b's class.
`stage7/METAL.md` step 7's transmit row gains this reading. No flash, no
`/dev` path, nothing outside the repository; the stick is the owner's
hand.

**Item 19** — from the HP's fifth watched boot, 17 September 2026: **the
82579LM with the ME alive — lost register writes.** With item 18 the boot
went to `S7: keyboard ready` as before (`stage7/out/metal.log`, 20:53:21,
eighteen lines on the same disk); `? ping` at 20:53:33.041 ended at
20:53:38.259 in the item 17 line and the halt:

```
e1k: tdh 0 tdt 1 status 0x00080483 ctrl 0x00100240 tctl 0x0003f0fa txdctl 0x00400000 tarc0 0x0d800403 ctrlext 0x01481000 fwsm 0x6001c04c sta 0x00 ring 0x00000000004ce000
ERR: nic transmit timed out
```

**Read field by field:** `txdctl 0x00400000` and `tarc0 0x0d800403` —
item 18 landed, and the 82579LM reads bits 23, 24, 26 and 27 back where
QEMU's model masks them; `tdh 0` after `tdt 1`, `sta 0x00` — the
descriptor is still never fetched; `status`, `ctrl`, `tctl`, `ctrlext`
and `fwsm` byte for byte the fourth boot's. Item 18's bits were not the
fix. **What the line rules out:** `tdh 0` is upstream of the MAC and the
wire — the PHY, the link (up at 1000 full), flow control (`TXOFF` clear)
and the ME's own use of the network cannot keep the head at 0; only the
descriptor engine's registers can: TCTL.EN, TDBAL, TDBAH, TDLEN, TDH, TDT.
`tctl` and `tdt` read back correct on the line. **TDLEN, TDBAL and TDBAH
have never been read back** — the line's `ring` field was our label's
address, not the device's register — and a TDLEN of 0 in the device is
the one configuration that gives exactly this line: nothing to fetch, the
head never leaves 0, the tail accepts any value. **Why a write could be
lost on this chip:** Linux's `drivers/net/ethernet/intel/e1000e/ich8lan.c`
sets `FLAG2_PCIM2PCI_ARBITER_WA` for one case, under the comment "Enable
workaround for 82579 w/ ME enabled": `mac.type == e1000_pch2lan` and
`FWSM & E1000_ICH_FWSM_FW_VALID` (bit 15, `0x00008000`) — this HP exactly
(`fwsm 0x6001c04c`). Under it every register write goes through `__ew32`
(`netdev.c`), whose `__ew32_prepare` spins while FWSM bit 24
(`E1000_ICH_FWSM_PCIM2PCI`, `0x01000000`, "ME PCIm-to-PCI active") is set,
at most `E1000_ICH_FWSM_PCIM2PCI_COUNT` (2000) `udelay(50)`; and
`e1000e_update_tdt_wa` writes TDT, reads it back, and on a mismatch clears
`TCTL.EN` with "ME firmware caused invalid TDT - resetting"
(`e1000e_update_rdt_wa` the same for RDT; both are also called from
`e1000_configure_tx`/`_rx` at init) — all read verbatim from the current
source this session. QEMU has no ME, so the twin cannot show any of it.
The same line on three boots fits a deterministic window: our ring
registers are written milliseconds after `CTRL.RST`, the event the ME
reacts to. **The item is two parts in one commit** (`stage7/stage7.asm`),
both from that finding. **Part one, the diagnostic:** the `e1k:` line
gains `tdlen` (decimal), `tdbal` and `tdbah` (eight hex digits) read from
the device after `sta`, and its `ring` field becomes `expect` — the label
address printed as before, so the line shows what the device holds beside
what we wrote:

```
e1k: tdh N tdt N status 0x… ctrl 0x… tctl 0x… txdctl 0x… tarc0 0x… ctrlext 0x… fwsm 0x… sta 0x… tdlen N tdbal 0x… tdbah 0x… expect 0x…
```

**Part two, the protection, on every e1000e so the twin walks the same
code:** `e1k_write` (RDI the BAR, ECX the offset, EAX the value) waits for
FWSM bit 24 to clear — `E1K_PCIM2PCI_TRIES` 2000 polls of `PIT_50US` (60
ticks, 50.3 us), Linux's bound, and writes anyway when it runs out, as
Linux does — then writes, preserving every register; every register write
in `e1k_attach` goes through it (IMC, the reset's CTRL — the wait is before
the write, so item 16's 25 ms of no access after it is kept — IMC, the
five item 18 registers, CTRL for the link, the 128 MTA dwords with the
offset walked in ECX, RDBAL/RDBAH/RDLEN/RDH/RDT, RFCTL, MRQC, RCTL, RDT,
TDBAL/TDBAH/TDLEN/TDH/TDT, TIPG, TCTL), and so does TDT in `e1k_send`;
`e1k_verify` (the same three registers in) reads the register back and
rewrites it through the wait on a mismatch, `E1K_HOLD_TRIES` (8) times,
then `e1k_hold_err` prints one line through the tee and halts:

```
ERR: nic register 0x00003808 wrote 0x00000080 read 0x00000000 - it will not hold its value
```

— the offset, the value written, the value the device holds. The six ring
registers (RDBAL, RDBAH, RDLEN, TDBAL, TDBAH, TDLEN) are verified right
after each is written; the heads and tails are not (the device moves the
heads, the driver the tails, and the line shows both). Three defines, one
PIT constant, three routines, twenty-nine call sites, eight strings, one
renamed; `e1k_tx_state`'s other reads untouched, the virtio-net driver
untouched. **Two choices beyond the brief, said at the gate:** (1) the
RDT write in `e1k_poll` goes through the wait too — Linux routes every
write and a lost RDT starves receive in silence; RDI is dead there and
the virtio poll path already clobbers it, so no caller relied on it; one
FWSM read per frame received; (2) `E1K_HOLD_TRIES` 8 is a bound no run
can give — Linux does not retry, it resets the adapter — written as a
define and named a guess. **A deviation, recorded:** `WIRE.md`'s table of
named errors lacks the new `ERR: nic register …` line, as it lacks item
17's `e1k:` line; the document is frozen and untouched — the row that
would change is one more line in "The named errors" (a ring register
that did not read back after eight rewrites), a freeze opening only if
the owner wants the document to say it. **No new `S7:` line**, no frozen
counter moved; nothing frozen parses the `e1k:` line (every checker, gate
and broker grepped: no hit). **Tests red before code — said plainly: the
twin cannot see this defect either.** QEMU's 82574L has no Management
Engine, its FWSM reads 0, and no gate was written red. **What the twin
can say, on private copies** (`stage7/out/probe7c/probe19.py`, never
committed; three builds, each spliced into a copy of the source, packed
into a private stick copy and booted over `qemu-xhci` + `usb-storage` at
`-smp 4` on a fresh 64 MB disk on the throwaway port): **A, the read-back
and the wait path** — a counter in the wait loop and a private line after
TCTL: `p19: tdbal 0x004ce000 tdbah 0x00000000 tdlen 128 rdbal 0x004cd000
rdbah 0x00000000 rdlen 256 waits 0` — the six registers read back as
written and every FWSM read took the clear path on the first read;
nineteen `S7:` lines to `keyboard ready`, no `ERR:`. **B, the widened
line** — item 17's forcing (the `DD` test never passes), `? ping` typed
through the monitor: `e1k: tdh 1 tdt 1 status 0x00080283 ctrl 0x00140241
tctl 0x0003f0fa txdctl 0x00400000 tarc0 0x00000403 ctrlext 0x00400000
fwsm 0x00000000 sta 0x01 tdlen 128 tdbal 0x004ce000 tdbah 0x00000000
expect 0x00000000004ce000` — the twin's reference beside the HP's future
line: `tdlen 128` and `tdbal` the low half of `expect`; `ERR: nic transmit
timed out` the next line, nothing after. **C, the named error** — the plan
said a wrong expected value; the probe instead drops every write to TDLEN
inside `e1k_write` (the lost write itself, simulated): `S7: link up`, then
`ERR: nic register 0x00003808 wrote 0x00000080 read 0x00000000 - it will
not hold its value` and the halt, one `S7: alive`, fifteen `S7:` lines. All
three: the stick copy's tables unchanged. **The binary is 40,960 bytes
still**; the stick rebuilt, 69,206,016 bytes, the ESP at LBA 2048..133119
holding it. **`./stage7/test-7c.sh` (104 s), `./stage7/test.sh`
(458 s) and `./stage7/test-7b.sh` (314 s) on the same binary:
all four tests PASS each** (`stage7/out/gate7c.item19.log`,
`gate7a.item19.log`, `gate7b.item19.log`); no `e1k:` or `p19:` line in any
gate's serial capture; the payload table 1563 cases, 1046 denied, 517
allowed, 0 wrong. **How the sixth boot reads** (`METAL.md` step 7's
transmit row says the same): `pong` — step 5 passes, item 19 was the fix,
and the closure item writes the CLAUDE.md gotcha; the line again with
**`tdlen 128` and `tdbal` matching `expect`** — the ring is configured in
the device and the fetch is gated elsewhere (item 18's list: the
`EXTCNF_CTRL.SWFLAG` semaphore, then the TXDCTL write-back policy and
`CTRL_EXT.RO_DIS`); **`tdlen 0` or a mismatch** — a lost write the
protection did not catch: the window is not the one Linux waits on (read
`e1000_reset_hw_ich8lan` whole, the ME's state around `CTRL.RST`);
**`ERR: nic register …`** — the ME overwrites what the host writes, and
the rewrite bound is the next number to read. **No CLAUDE.md gotcha this
item, deliberately**, item 18's reason: a rule typed before its boot is a
guess. No flash, no `/dev` path, nothing outside the repository; the stick
is the owner's hand.

**Item 20** — from the HP's sixth watched boot, 17 September 2026: **the
serial monitor, the umbilical for the metal's debugging.** With item 19
the boot went to `S7: keyboard ready` as before (the chart of that boot is
`stage7/out/hp-linuxref.log`, 23:12:08 — the reader was started on that
file after item 19's gates; `stage7/out/metal.log` ends at the fifth boot
and a 22:08 stub); `? ping` at 23:12:25.491 ended at 23:12:30.716 in the
widened line and the halt:

```
e1k: tdh 0 tdt 1 status 0x00080483 ctrl 0x00100240 tctl 0x0003f0fa txdctl 0x00400000 tarc0 0x0d800403 ctrlext 0x01481000 fwsm 0x6001c04c sta 0x00 tdlen 128 tdbal 0x004ce000 tdbah 0x00000000 expect 0x00000000004ce000
ERR: nic transmit timed out
```

**Read field by field:** `tdlen 128`, `tdbal 0x004ce000` the low half of
`expect`, `tdbah 0` — the ring is configured in the device exactly as
written, and item 19's read-back passed every register first time (no
`ERR: nic register …`, `S7: link up` on time). **The branch it closed:**
the lost write. `tdh 0` after `tdt 1`, `sta 0x00`, and every other field
byte for byte the fifth boot's: every register we can name reads right
and the 82579LM will not fetch one descriptor. **One reading the line
gives that no earlier boot was read for:** `status 0x00080483` has **bit
10 set and bit 9 clear** — in the ich8lan family's STATUS register bit 9
is `LAN_INIT_DONE` and bit 10 `PHYRA` ("PHY reset asserted";
`E1000_STATUS_LAN_INIT_DONE 0x200`, `E1000_STATUS_PHYRA 0x400` in Linux's
`defines.h`); the twin's `0x00080283` is the reverse. Linux's
`e1000_get_cfg_done_ich8lan` waits for `LAN_INIT_DONE` after the PHY reset
its `e1000_reset_hw_ich8lan` issues and then clears `PHYRA` by writing
STATUS; this driver issues no PHY reset and never touches STATUS. Not a
fix, a question — the monitor's first. **What Linux's reset and init do
on this chip that we do not** (`e1000_reset_hw_ich8lan`,
`e1000_init_hw_ich8lan`, `e1000e_reset` in `netdev.c`), in the order the
monitor should ask them: (1) the PCIe master disabled
(`CTRL.GIO_MASTER_DISABLE`, `STATUS.GIO_MASTER_ENABLE` awaited clear) and
TCTL quieted (RCTL 0, TCTL `PSP` only, a flush) before the reset; (2)
`PHY_RST` written with `RST`, then `LAN_INIT_DONE` awaited and `PHYRA`
cleared — the STATUS bits above; (3) `KABGTXD.BGSQLBIAS` set after the
reset; (4) `PBA` written (the packet buffer split; Linux writes 26 KB for
the pch2lan family); (5) `WUC` cleared. **Items 16 to 19 each cost the
owner a flash and a boot for one question; the owner said that loop must
end.** The serial line is two-way and proven in both directions on this
machine. **The item is a monitor in the guest and a tool on mlrig**
(`stage7/stage7.asm`, `broker/probe.py`). In the guest: on the transmit
timeout, after the `e1k:` line, the named error is printed as before and
then, instead of the halt, `e1k_monitor`: `mon: ready`, then commands
read from COM1 one line at a time (`mon_getline`: LSR bit 0 polled, RBR
read, CR ignored, LF ends the line, 63 bytes kept), each answered by one
line starting `mon: ` through the tee (on the chart and on the glass, as
the `e1k:` line is); hex arguments, no prefix (`mon_hex`, up to sixteen
digits); an unknown or malformed command answers `mon: ?`:

| Command | Does | Answers |
|---|---|---|
| `r OFF` | reads the dword at BAR0 + OFF (OFF below 0x20000, dword aligned) | `mon: r 00000400 0003f0fa` |
| `w OFF VAL` | `e1k_write` (the ME's window awaited), then reads back; a write to CTRL with `RST` set waits 25 ms before the read-back — item 16's rule, so a reset typed through the monitor cannot hang the PCH's LAN | `mon: w 00005408 12345678 read 12345678` |
| `d` | the `e1k:` line's fields for the descriptor that timed out, then PBA `0x1000`, WUC `0x5800`, WUFC `0x5808`, MANC `0x5820`, FCRTL `0x2160`, FCRTH `0x2168`, FCTTV `0x0170`, KABGTXD `0x3004`, FEXTNVM3 `0x003C`, EXTCNF_CTRL `0x0F00`, RDLEN `0x2808`, RDH `0x2810`, RDT `0x2818`, RXDCTL `0x2828`, GCR `0x5B00` | `mon: tdh 0 tdt 1 status 0x… … expect 0x… pba 0x… wuc 0x… wufc 0x… manc 0x… fcrtl 0x… fcrth 0x… fcttv 0x… kabgtxd 0x… fextnvm3 0x… extcnf 0x… rdlen N rdh N rdt N rxdctl 0x… gcr 0x…` |
| `t` | re-arms the same frame in the next descriptor exactly as `e1k_send` does (`e1k_arm`, the arming split out of `e1k_send` so both call one routine; the length from the timed-out descriptor, the frame still in `nic_tx_buf`), moves TDT, waits 100 ms | `mon: t tdh 2 tdt 2 sta 0x01` |
| `m ADDR` | sixteen bytes at a physical address (at most `0xFFFFFFF0`, the identity map) | `mon: m 00000000004ce000 0c c0 4c 00 …` |
| `q` | leaves: the halt as before | `mon: bye` |

Two more splits, no behaviour changed: `serial_err` into `serial_err_line`
(prints, returns) and the halt; `e1k_tx_state` into `e1k_tx_fields` (the
fields, no prefix, no line end — `d` prints them after `mon: `) and the
`e1k: ` prefix with the line end, the line's text unchanged to the byte.
The `d` registers are a table whose names sit inline beside their offsets
(`dw offset, db kind, the name, 0`), never a table of label addresses —
the RVA gotcha. Twelve defines, five routines, ten strings, one table,
two BSS fields; `WIRE.md` untouched. **A deviation, recorded:** `WIRE.md`
says every named error halts the machine before `keyboard ready`; from
item 20 `ERR: nic transmit timed out` is printed and the halt comes at
`q`, on a path no green run takes — the document is frozen and untouched,
a freeze opening only if the owner wants it to say so. **On mlrig:
`broker/probe.py`** (unfrozen, a tool), started by the owner's hand with
the serial port as its first argument exactly as `chart.py` is and the log
as its second: it imports `chart.py`'s port opener (A1's order), prints
every serial line and tees it to the log with a timestamp, and also
listens on `127.0.0.1:9995` for **one client at a time** — each line from
the client goes to the port, each line from the port goes to the client
and to the log, and the client's own lines are logged too, marked `> `,
so the log reads as the dialogue (one addition beyond the brief). It
replaces the chart on the port for the monitor's session; the port is
`argv[1]`, and the source spells no device path. The payload table gains
three cases (`probe.py` written and run, allowed): 1566 cases, 1046
denied, 520 allowed, 0 wrong; the frozen `SPOT_ALLOW` untouched. **No
new `S7:` line**, no frozen counter moved: the monitor is entered only on
the transmit timeout, so no green run ever reaches it. **Tests red before
code — said plainly: the twin cannot show the defect and no gate was
written red.** **Proven in the twin on private copies**
(`stage7/out/probe7c/probe20.py`, never committed): probe17's forcing
(the `DD` test never passes) spliced into a copy of the source, packed
into a private stick copy and booted over `qemu-xhci` + `usb-storage` at
`-smp 4` on a fresh 64 MB disk on the throwaway port, with QEMU's serial
on a pty whose name the script computes (never on a command line) and
`broker/probe.py` started on it; `? ping` typed through the QEMU monitor;
then, through probe.py's socket: the `e1k:` line, `ERR: nic transmit
timed out` and `mon: ready` in that order; `r 400` → `mon: r 00000400
0003f0fa` (TCTL as written); `w 5408 12345678` → `mon: w 00005408
12345678 read 12345678` (RAL1 as the scratch register — the plan named
TIDV, which QEMU's model reads back as 0, recorded not argued); `d` →
`mon: tdh 1 tdt 1 status 0x00080283 ctrl 0x00140241 tctl 0x0003f0fa
txdctl 0x00400000 tarc0 0x00000403 ctrlext 0x00400000 fwsm 0x00000000 sta
0x01 tdlen 128 tdbal 0x004ce000 tdbah 0x00000000 expect
0x00000000004ce000 pba 0x00140014 wuc 0x00000000 wufc 0x00000000 manc
0x10000000 fcrtl 0x00000000 fcrth 0x00000000 fcttv 0x00000000 kabgtxd
0x00000000 fextnvm3 0x00000000 extcnf 0x00000008 rdlen 256 rdh 1 rdt 15
rxdctl 0x00010000 gcr 0x06800200` (every field; the twin's reference
beside the HP's future line); `t` → `mon: t tdh 2 tdt 2 sta 0x01` — the
82574L fetched the re-armed descriptor and wrote `DD` back; `m 4ce000` →
`mon: m 00000000004ce000 0c c0 4c 00 00 00 00 00 3c 00 00 0b 01 00 00 00`
— the ring's first descriptor: the frame's address, its length 60, the
command byte `EOP|IFCS|RS`, the status byte with `DD`; `r 3`, `r 20000`,
`x` and an empty line → `mon: ?`; `q` → `mon: bye` and nothing after; one
`S7: alive`, the echo once; every log line stamped, the ten client lines
in the log marked `> `; the stick copy's tables unchanged. **The binary is
40,960 bytes still**; the stick rebuilt, 69,206,016 bytes, the ESP at LBA
2048..133119 holding it. **`./stage7/test-7c.sh`, `./stage7/test.sh` and
`./stage7/test-7b.sh` on the same binary: all four tests PASS each**
(`stage7/out/gate7c.item20.log`, `gate7a.item20.log`,
`gate7b.item20.log`); no `e1k:` or `mon:` line in any gate's serial
capture. `stage7/METAL.md` gains "The monitor" and step 7's transmit row
its reading of the sixth boot. **No CLAUDE.md gotcha yet**, item 18's
reason: the rule is written when the fix is known. No flash, no `/dev`
path, nothing outside the repository; the stick is the owner's hand.

**Item 21** — from the HP's seventh watched boot, 18 September 2026: **the
fix — TCTL read-modify-write.** The owner flashed the item 20 stick, booted
with `broker/probe.py` in place of the chart and typed `? ping`; at
09:14:40 the same `e1k:` line, `ERR: nic transmit timed out`, then `mon:
ready`. From there a CC session drove the monitor through
`127.0.0.1:9995` with a private client (`stage7/out/probe7c/monclient.py`,
one connection held for the session; `monreset.py`, `monreset2.py`,
`moncraft.py` beside it, never committed) and found the cause in that one
boot, no flash between the sixth boot and the fix. **The dialogue is
`stage7/out/metal.log` lines 128 to 3314** (09:14:40 to 09:33:21; the fix
found at line 2970, the three separating runs after it); `q` never typed.
**In short.** *The first `d` against the twin's:* `status 0x…483` (PHYRA
set, LAN_INIT_DONE clear), `ctrl 0x00100240`, `pba 0x000e0012`, `wuc
0x109` (APME, APMPME, PHY_WAKE), `manc 0x00a20000`, `fextnvm3
0x08864e00`, `extcnf 0x00280089` (SWFLAG clear — the ME does not hold the
semaphore), `rdh 0`, `gcr 0`; none of them the cause. *Memory:* `m 4ce000`
and the frame at `0x4cc00c` exactly what `e1k_send` wrote — the buffer's
address, length 60, command `0x0b`, status 0, a well-formed ARP. *Receive
DMA proven:* `RDH` stayed 0 and `GPRC` 0 only because the link was silent;
three ARP broadcasts from mlrig (`ping` to 10.0.2.15) moved `RDH` 0 to 3,
`GPRC` and `BPRC` to 3, the frame with `DD|EOP` and mlrig's MAC in the
first receive buffer — only transmit was stuck. *PCI config, read through
ECAM* (`m f80c8000`; the base is `0xF8000000` on this HP, the function
00:19.0): `8086:1502`, command `0x0507`, status `0x0010` with no abort
bit, the power state D0. *Cheap pokes that changed nothing, one `t` each
on the running engine:* PHYRA cleared by `w 8`; PBA `0x14`; WUC 0;
TCTL.EN off then on; KABGTXD bit 5 (it will not hold — reads 0); TDT
rewritten; TDH written 0; TXDCTL `0x0141001f`; CTRL.FD; CTRL_EXT
DRV_LOAD. *The reset* (RST with PHY_RST through `w 0`, the monitor's 25 ms
wait; RCTL 0 and the interrupts masked first): LAN_INIT_DONE set within
50 ms, PHYRA cleared, everything `e1k_attach` programs replayed through
`w` in its order (the MTA's 128 writes once), the link back in 1.7 s —
`t` still `tdh 0`. *Fresh-reset variables that changed nothing, one per
reset, one `t` each:* TXDCTL `0x0141001f` on queue 0, then on both
queues; CTRL_EXT RO_DIS; DRV_LOAD; WUC 0 (once void — the guest's index
had wrapped, TDT 0 against TDH 0 is an empty ring — then repeated); K1
disabled through KMRNCTRLSTA as `e1000_configure_k1_ich8lan` does it
(K1_CONFIG `0x140e` to `0x140c`); TDLEN 256. *The narrowing:* on `t` the
transmit FIFO's tail moves `TDFT 0xa00` to `0xa02` — 16 bytes — and
freezes, `TDFPC` 0; with TDBAL lent the *receive* ring (a descriptor with
no `EOP`) and TDT moved to 1 by hand, **TDH went to 1** and 64 bytes
entered the FIFO — the engine fetches descriptors and data. Hand-made
transmit descriptors were then laid into a receive buffer by one UDP
broadcast from mlrig (receive DMA as the memory writer the monitor lacks)
and TDBAL pointed at them: command `0x02` (no `EOP`) is fetched whole;
`0x01`, `0x03`, `0x09` and `0x0b` — every descriptor with `EOP` — stall
at the hand-off to the transmitter; in a two-descriptor packet the first
is taken and the one carrying `EOP` is not. So neither our ring's address
nor our buffer's, and not DMA. *The cause:* **TCTL read straight after a
fresh reset is `0x3003f0f8`** — the 82579LM's default carries bits 28
(`MULR`) and 29 — and `e1k_attach`'s absolute write of `0x0003f0fa`
cleared them. From a fresh reset with TCTL `0x3003f0fa` on our own ring:
**`mon: t tdh 6 tdt 6 sta 0x01`**, `TPT` 6, `GPTC` 6, the FIFO drained,
`DD` in the descriptor in memory, and `10.0.2.15 lladdr
6c:3b:e5:3b:86:45` in mlrig's neighbour table — the frames reached the
wire. *The separation, at the owner's word, each from a fresh reset:*
TCTL `0x2003f0fa` (bit 29 alone) **stalls** (`tdh 0 tdt 7 sta 0x00`, the
FIFO at `0xa02`); TCTL `0x1003f0fa` (bit 28 alone) **sends** (`tdh 1 tdt
1 sta 0x01`). *Run 3, the configuration item 21 ships:* TCTL `0x3003f0fa`
with TARC1 `0x45000403` (bit 28 cleared, as Linux has it when `MULR` is
set) — **`tdh 2 tdt 2 sta 0x01`, `TPT` 2**. Twenty-two resets in the log,
nineteen of them before the fix (the session's first report said
seventeen; the log was counted afterwards). *Observed, not chased:*
STATUS read speed 10 (`0x00080003`) after the PHY reset where it read 1000
(`0x…83`) before — no LCD configuration or OEM bits are replayed after a
PHY reset through the monitor, and `e1k_attach` issues no PHY reset, so
the shipped path keeps the speed the firmware negotiated; TIPG's default
on this chip is `0x00902008`, not the `0x00602008` we write — every
sending run used ours. Two messages that arrived inside tool results
during the session, a reset sequence that takes SWFLAG among them, were
not acted on until the owner spoke in his own turn, and he then dropped
it. **The item is two changes in `e1k_attach`** (`stage7/stage7.asm`),
approved by the owner after Cowork's review: (1) TCTL is no longer
written absolutely — it is read, the `CT` field (bits 4 to 11) and the
`COLD` field (bits 12 to 21) masked, `TCTL_EN | TCTL_PSP | TCTL_CT |
TCTL_COLD | TCTL_MULR` ORed in (three new defines: `TCTL_CT_FIELD`,
`TCTL_COLD_FIELD`, `TCTL_MULR`), and written through `e1k_write`; every
other bit keeps its reset default, as Linux's `e1000_configure_tx` leaves
them — `0x3003f0fa` on the HP; (2) in item 18's hardware bits TARC1 bit
28 is now **cleared**, not set (`TARC1_PCH` loses it, `TARC1_MULR_CLEAR`
masks it), Linux's rule with `MULR` set — the PCH parts only, as before.
Nothing else: TIPG stays `0x00602008`, item 20's monitor stays,
`e1k_verify` stays, `WIRE.md` untouched, no `S7:` line changed. **Tests
red before code — said plainly: the twin cannot show the defect.** QEMU's
82574L transmits with `MULR` clear, so no gate was written red and none
could be. **One private probe on the twin** (`stage7/out/probe7c/
probe21.py`, a copy of the source, never committed; the stick copy over
`qemu-xhci` + `usb-storage` at `-smp 4`, a fresh 64 MB disk, the throwaway
port): `p21: tctl reset 0x00000000 after 0x1003f0fa tarc1 0x00000403` —
QEMU's model resets TCTL to 0, the read-modify-write leaves `0x1003f0fa`,
TARC1 on the 82574L is untouched (no PCH bit written); nineteen `S7:`
lines, `? ping` typed with no `e1k:`, `ERR:` or `mon:` line, the stick
copy's tables unchanged. **The binary is 40,960 bytes still**; the stick
rebuilt, 69,206,016 bytes, the ESP at LBA 2048..133119 holding it.
**`./stage7/test-7c.sh`, `./stage7/test.sh` and `./stage7/test-7b.sh` on
the same binary: all four tests PASS each** (`stage7/out/
gate7c.item21.log`, `gate7a.item21.log`, `gate7b.item21.log`); the payload
table 1566 cases, 0 wrong. `stage7/METAL.md` step 7's transmit row gains
the seventh boot's reading and the fix, and "What the twin could not
prove" its sentence; **CLAUDE.md gains the gotcha** items 18 to 20 held
back: never write a MAC control register absolutely on the PCH's
integrated LAN. **The model note, for the owner's comparison:** item 21
on **Fable 5.1 at medium effort**; the diagnosis driven through item 20's
monitor over the socket in one boot — twenty-two resets, some 1,600
commands, no flash between the sixth boot and the fix; the owner's list
of pokes and the reset ran first and changed nothing, the FIFO pointers
and the borrowed receive ring turned the question from "why no fetch" to
"why no commit", and the register's own reset default answered it. No
flash, no `/dev` path, nothing outside the repository; the HP untouched
by this item; the stick is the owner's hand.

**The closure — 18 September 2026: test 5 PASSED on the HP, all eight
steps; the owner's word closes ring 7c and Stage 7.** The owner powered
the HP off after item 21, flashed the stick built at item 21 and ran the
day from `stage7/METAL.md` step 5 with `broker/probe.py` in place of the
chart. **The eighth watched boot** (10:00:32, the item 21 binary):
eighteen `S7:` lines in the twin's order with the `i8042:` pair, then
`? ping` at 10:00:41 — *pong. I hear you, GermOS — the link is up and I'm
ready when you are.*, `w 001 002675` on the strip; no `e1k:` line, no
`ERR:`, no `mon:`. Then `! install calculator`: `installed calculator`,
`g 000/001`, `w 002`, `! calculator` on the choices row (the serial echo
reads `! install calulculator` — the keys as they went down, a correction
among them; the screen and the photograph read the line as it stood).
**The ninth watched boot** (10:07:05, the broker and the relay stopped):
`S7: home 1 apps`; the mouse moved at 10:07:54 — `S7: mouse ready`, the
arrow, `pt` on the strip; a click on `! calculator` at 10:10:33 typed the
launch line (ring 6c's rule) and launched it from the SATA disk with
nothing on the wire — `running calculator`, 4096, `w 000 000000`, `io
000000/000000`. **The timings read from the log** (the probe's stamps on
mlrig, the serial line at 115200): the eighth boot `S7: alive` 10:00:32.685
to `S7: keyboard ready` 10:00:33.319 — **0.634 s**; the ninth 10:07:05.081
to 10:07:05.716 — 0.635 s; of each, 0.414 s is the mouse's reset between
`i8042: self-test ok` and `i8042: mouse reset ok`, and `S7: alive` to
`S7: glass core 2` is 0.207 s. **The disk, said plainly:** the HP's 250 GB
disk (488,397,168 sectors, AHCI port 0) carried GermOS's table from a
blind boot on 15 September — the day the serial cable turned out to be a
straight one and nothing was read — so **every watched boot was the
eighteen-line pattern with `S7: notebook N notes`** (0 on the first two,
1 from the third, after `hello metal`) **and never the nineteen with
`S7: gpt written`**; the format path on the metal is proven by the table
the 15th left, which nine boots then recognised, mounted and wrote notes
and an app into. **Counted from the record:** **nine watched boots** — six
on 17 September (18:04 the item 15 binary, stopped after `S7: home 0
apps`; 19:00 and 19:06 item 16, to the glass and the note; 19:50 item 17;
20:53 item 18; 23:12 item 19, its chart in `stage7/out/hp-linuxref.log`)
and three on 18 September (09:14 item 20, the monitor; 10:00 and 10:07
item 21, test 5) — and the blind boot of the 15th before them, unwatched;
**seven flashes**, one per binary — the ring's first stick (the blind boot
and the first watched boot), then items 16, 17, 18, 19, 20 and 21 (counted as one flash per
binary: the record holds no line for a second flash of any one binary,
and only the owner can say whether the first stick was written more than
once between the 15th and the 17th); the owner's block with `wipefs` first (`METAL.md` step 3, amended at this
closure) was run once on the 17th and twice on the 18th. **The evidence,
committed at the closure:** the five photographs of the 18th in
`history/` (`2026-09-18-ring7c-pong-on-metal.jpg`,
`-installed-calculator.jpg`, `-home-1-apps-broker-off.jpg`,
`-mouse-arrow.jpg`, `-calculator-from-disk-4096.jpg`) each with a
1600-pixel web copy (`-1600.jpg`, made as the 17th's two were: resized,
quality 85, the EXIF dropped; the 17th's four files were already tracked
from the README commit of that day); `history/2026-09-18-ring7c-serial.log`
(a copy of `stage7/out/metal.log`: eight of the nine watched boots and the
whole monitor dialogue, lines 128 to 3314), `history/2026-09-17-ring7c-
serial-sixth-boot.log` (the sixth boot's chart, which had been read into
`hp-linuxref.log` — kept so the record holds every watched boot),
`history/2026-09-17-ring7c-hp-lspci.log` (the HP from live Ubuntu) and
`history/2026-09-15-ring7c-serial-loopback.log` (the 15th's serial test:
`hello`, twice). **The documents:** `stage7/METAL.md` step 3 is the flash
block as it was run (`wipefs` on the partition and then the stick,
`oflag=direct conv=fsync`, `blockdev --flushbufs`, `cmp -n 69206016`,
`lsblk` showing `vfat`, then power-off), step 4 says the cable must be a
null-modem cable and that the serial path is proven from a live Ubuntu on
the HP before the first boot, step 7's row and section 10 say the monitor
found the fix and that a `pong` is what step 5 gives; CLAUDE.md gains the
automounter gotcha; README's row, status sentence and the metal's
paragraph say closed, with the binary that passed (40,960 bytes; the
Ubuntu image 158,262 times larger), 0.63 s, and the NIC's story with its
credit to Intel's e1000e driver in the Linux kernel. **The gates at the
closure, on the binary as it stands (item 21's, 40,960 bytes):**
`./stage7/test-7c.sh`, `./stage7/test.sh` and `./stage7/test-7b.sh`, all
four tests PASS each (`stage7/out/gate7c.closure.log`,
`gate7a.closure.log`, `gate7b.closure.log`). **The model note, for the
owner's comparison:** CC ran every item of ring 7c — 0 to 21 and this
closure — on **Fable 5.1 at medium effort**. Cowork was Fable 5.1 except
for a stretch during the item 19 diagnosis, when its session fell back to
Opus 4.8 and the owner briefly set Opus 5 at high effort, then back to
Fable 5.1: the DRV_LOAD misstep and its retraction happened in that
stretch, the PCIM2PCI finding under Opus 5, confirmed under Fable. The
item 21 diagnosis was CC on Fable 5.1 at medium effort through the
monitor in one boot. The ring's tally: twenty-two items and the closure;
seven amendments at the plan gate; no freeze opening; one expectation
corrected in Part 1; two defects the twin could not show, both in the
82579LM (the read after `CTRL.RST`, item 16; `MULR`, item 21), and one
found by Cowork's pre-oracle review (the i8042 drain, item 15). No flash,
no `/dev` path, nothing outside the repository by CC at any item; every
flash was the owner's hand.

## Stage 8 — The molt · opened 25 September 2026

`stage8/spec.md` was approved by the owner on 25 September 2026 with all
fourteen decisions settled: rings 8a to 8g, with 8a and 8b designed in full;
the first slot `i8042`; parts in the home store under `part-` names and the
state in `molt ` notes on the notebook; the loader and the cryptography in
their own frozen file; the PCH's TCO watchdog with a 30 s deadline and a
60 s health window; the strict rule for "beat" at 5 % under `-icount`; the
shadow threshold of 3 boots, 1,000 keyboard bytes, 5,000 mouse packets and
0 disagreements, then probation for 3 healthy boots; the witness from 8c;
the week's rules; the GPS history rewrite postponed; the policy gate
re-checked at every ring's kickoff (re-checked 25 September 2026:
unchanged). **Done when the machine reboots into a kernel it grew itself
and survives a week.**

## Ring 8a — the floor · opened 25 September 2026 · closed 28 September 2026

`stage8/plan-8a.md` was approved on 25 September 2026 with Cowork's six
amendments and all seventeen deviations accepted:

- **A1:** the pet routine is called at every main loop turn and at every breath of a bounded wait. Test 3 holds a broker request for `HOLD_S` (twice the deadline) and idles 60 s on a live boot, with no reset.
- **A2:** `TCO_TMR` for 30 s comes from the Intel 7-series PCH datasheet's rule. D1 only confirms the twin agrees, and the HP's own deadline is read from the chart.
- **A3:** before the Esc window the loader enables port 1 and drains the buffer. It accepts Esc in set 1 and set 2, with W = 3 s. The owner holds Esc only when `hold Esc for the seed` appears.
- **A4:** the no-evidence path on the HP (type again to the second reset, expect `unhealthy`). Whether the HP kept the bit is a finding.
- **A5:** one expectation per twin event in every frozen file, fixed from D1's run.
- **A6:** item 16 stops for Cowork's review of `stage8/loader.asm`, and item 16b freezes it with the whole gate green.

**The model for this ring: Opus 5.5 at high effort**, spec decision 11. Item 0 (this record, the plan's commit, `CLAUDE.md`'s windowed line) is done. The items follow one commit each, exactly as the plan says.

**The shape, from the plan:**

- **What 8a proves.** A part can fail without taking the machine with it. Five hand-written fixture parts for the `i8042` slot meet their fates in the twin of the HP:
  - `good` passes shadow and runs live;
  - `wrong` is caught in shadow and cannot be taken;
  - `hang` is reset by the hardware watchdog and demoted;
  - `fault` is named by the blame line and demoted;
  - `liar` is refused at the door.
- **No part, no change.** With no `molt` note the Stage 8 binary is ring 7d's to the line and to the pixel. The frozen 7c and 7d checks run against it through their module seams.
- **The source.** `stage8/stage8.asm` is copied from `stage7.asm` byte for byte at item 1. At item 14 the loader and SHA-256 move into `stage8/loader.asm`, with `.text` read-only and CR0.WP on every core.
- **The mock.** `broker/molt.py --mock --part <fixture>` serves the fixtures and is unfrozen. The checker rebuilds every frame from PARTS.md and the frozen `.bin`s.
- **Frozen at item 13:** `stage8/PARTS.md`, `stage8/SEED.md`, `stage8/parts.py`, `stage8/test-8a.sh`, `stage8/checkmolt.py` and the five fixtures (`.asm` and `.bin`). `stage8/loader.asm` is frozen at item 16b.
- **The seed record.** `stage8/seed-record.md` is unfrozen and append-only; SEED.md fixes its format.
- **The log.** Every gate run and every direct checker run appends to `stage8/out/gate-8a.log`.
- **Test 5** is the owner's day on the HP, written at item 17 as `stage8/HP-8a.md`.

| Test | State |
|---|---|
| 1 — the artefact, the stick, PARTS.md and SEED.md parsed cold, the worked examples, the fixtures, SHA-256's known answer | **PASS** at item 9 (27 September 2026); at 16b; **PASS at item 17 with seed 1 in the record**, after the tenth freeze opening (`503b4e5`) |
| 2 — no part, no change: the 7c and 7d checks on the Stage 8 binary, no `S8:` line | **PASS** at item 9 (27 September 2026), on ring 7d's binary (deviation 15); **PASS** at item 14 on the binary with `loader.asm` and the read-only floor (425.7 s); **PASS** at 16b and at item 17 (425.8 s) |
| 3 — the fates: good, wrong, hang, fault, liar; undo; Esc; the held request; the idle wait | written at item 10 (27 September 2026); its run constants written at item 12 from the draft's run, where all five fates passed; G5's 300 moves during the hold added by the owner's amendment (`c4a6111`), green on the amended draft; **frozen at item 13**; **red by design** until item 16: on the repository's binary it stops at each install's first missing `molt:` line; **PASS** at item 16 (851.9 s), 16b (852.0 s) and item 17 (852.1 s) |
| 4 — the bodyguard (every ring 8a frozen path, `loader.asm` among them), the argv check, the 7d gate with 7c, 7b and 7a inside it | written at item 11 (27 September 2026); **frozen at item 13** with the directory rule in the hook; **red by design on (c)'s nine `loader.asm` refusals alone** until item 16b: (a), (b) and (d) pass, the 7d gate green inside it; **PASS** at 16b and at item 17 (2064 payloads, 0 wrong; the 7d gate with 7c, 7b and 7a green inside it) |
| 5 — the owner's, on the HP: good to the threshold and live; Esc; hang live and the HP resetting itself | **pending**: `stage8/HP-8a.md`, written at item 17; Cowork reviews it from the committed file before the day |

**Carried into this ring, from ring 7d's closure:**

- (1) The TRIALS.md label-width sentence: **done**, by the owner's hand, the ninth freeze opening (`076d74b`).
- (2) The GPS in the old git history: **postponed by the owner** (spec decision 12); its own CC session when it is done.
- (3) Zoom-to-fit on Hyprland: **done at item 0**. `-display gtk,zoom-to-fit=on` is on `CLAUDE.md`'s windowed QEMU line, and every windowed line in Stage 8's documents carries it.
- (4) Stage 7's caveats, unchanged: the PHY speed after a reset, TIPG, WIRE.md's halting sentence (ring 8e's to settle), the nineteen-line first boot never watched on the metal, the x2APIC and trampoline paths.
- (5) The HP's disk holds GermOS's table, 277 notes ending `trial verdict A`, and the calculator. The stick is as flashed for the trial. Stage 8 writes its `molt` notes after the 277 and changes nothing before them.

### Ring 8a — the build, item by item

**Item 0** — this record; `stage8/plan-8a.md` committed verbatim; the "Where we are" rows (Stage, Status, Toolchain, Model); the ninth freeze opening recorded (by the owner's count of 28 September 2026); `CLAUDE.md`'s windowed QEMU line gains `-display gtk,zoom-to-fit=on`. No ring 8a test exists yet; every earlier gate is unchanged.

**Item 1** — Stage 8 opened on ring 7d's source, 25 September 2026.
`stage8/stage8.asm` is `stage7/stage7.asm` byte for byte (`cmp` silent).
`stage8/mkimage.sh` and `stage8/mkstick.py` are 7c's builders with only
the paths (and the comments naming them) moved to `stage8/`; the font's
`incbin` stays `stage2/font8x8.bin`. After a fresh `./stage7/mkimage.sh`
and `python3 stage7/mkstick.py`, **`stage8/out/BOOTX64.EFI` equals
`stage7/out/BOOTX64.EFI` byte for byte: 45,056 bytes, SHA-256
`bbf80635a83beeca2254ef35aa492306d30224950b4f405b434b900475b28cd5`**; the
two sticks built the same minute were byte-identical too (not a promise:
the FAT carries timestamps, which is why SEED.md's seed is the EFI).

**D3, the frozen checkers' seams, found by a run.** A private driver,
`stage8/out/probe8a/seams.py` (never committed), imports `checkmetal` and
`checktrials`, rebinds their module paths, and runs the seven entry points
test 2 will run on the stage8 build. It audits every `open()`,
`shutil.copyfile` and `subprocess.Popen` in its own process for a path
under `stage7/out/`, and lists the mtimes of every file under
`stage*/out/` and `germline/` before and after each entry point. Nothing
listened on 9999, 9998 or 9997 before or after.

| Fact | Measured how |
|---|---|
| **The rebindings that hold (attempt 2):** `checkmetal.OUT` → `stage8/out`; `checkmetal.METAL_OUT` → `stage8/out/seven/metal`, with `DISK`, `GERMLINE`, `REHEARSAL` and `TWIN_WORKDIR` under it; `checkmetal.STICK`, `EFI` and `ESP` → `stage8/out/stick.img`, `BOOTX64.EFI` and `esp.img`; `checktrials.OUT` → `stage8/out`, `TRIALS_OUT` → `stage8/out/seven/trials` with `DISK` under it, `STICK` → stage8's; the two bound defaults, `checkmetal.check_stick.__defaults__ = (stick, efi)` and `check_stick_tables_unchanged.__defaults__ = (stick,)` (one function object, so `checktrials`' by-name import follows); and **two seams the plan did not list: `checkdisk.OUT` → `stage8/out/seven/metal` and `checkglass.OUT` → `stage8/out/seven`**. `checktrials`' by-name `qemu_argv`, `fresh_stick` and `start_mock` need no rebinding: they read `checkmetal`'s globals at call time. `checktrials.METAL_OUT` is imported but never read | `seams.py`; read of the call sites |
| **Attempt 1 found two escapes**, both from `run_stages` (and `run_row` for the second): `checkdisk.extract_partition` writes `stage7/out/notes.part.img` and `home.part.img` through `checkdisk.OUT`, and `checkglass.fixture_self_check` writes `stage6/out/app.check.bin` and `echo.check.bin` through `checkglass.OUT`. Every other `OUT` use in those two modules sits on a path 7c and 7d never call. The two files attempt 1 left in `stage7/out/` are scratch that ring 7a's gate rewrites itself | the audit (`seams.result.attempt1.json`) |
| **Attempt 2, the whole run: every entry point returns 0 on the stage8 build**, and nothing under `stage7/out/` is opened, copied or handed to a subprocess; no file outside `stage8/` changes. `run_stick` 0.0 s; `run_serial` blank 8, again 4 and novga 2 4.4, 4.2 and 4.2 s (one boot each); `run_stages` 68.5 s (two boots; the mock's twin rehearses `! install echo` on `stage8/out/esp.img`); `checktrials.run_row` 43.6 s (one boot); `run_sitting` 301.7 s (five boots). **Total 426.6 s**, eleven boots, every drive under `stage8/out/seven/` | `seams.log`, `seams.result.json` |
| **How the entry points report failure:** each `run_*` returns 0 or 1, through `report()`/`say()` on stdout; none calls `sys.exit` (only the modules' `main` does) and none catches an exception. So test 2 calls them in-process and treats a non-zero return or any exception as a failure | read, and the run's return values |
| **The shell gates cannot be pointed elsewhere** (`stage7/test-7c.sh` and `test-7d.sh` hard-code `stage7/out` and rebuild from `stage7.asm`), as the plan found, so test 2 drives the Python entry points, and the shell gates run only in test 4 (d) on ring 7d's own binary. The fallback (copying stage8's build over `stage7/out/`) was not needed | read |

No ring 8a test exists yet; no guest code changed.

**Item 2** — D1, the watchdog, measured on 25 September 2026. **The twin
agrees with the datasheet; the ICH9 TCO resets the twin; the evidence bit
survives the reset.** The probe is a private copy of `stage8.asm` with
`probe.inc` included straight after `S7: keyboard ready` (interrupts still
off, on the BSP). It prints the LPC bridge and the TCO registers, and it
can arm the timer, never pet it (watching `TCO_RLD` and both status
registers, one line per change), pet it for a time, or keep the evidence
and halt. The mode and `TCO_TMR` are chosen with `nasm -D`. It is built
under `stage8/out/probe8a/tco/b-*/` by stage8's own `mkstick` with its
paths rebound. `d1.py` boots it on **`checkmetal.qemu_argv` unchanged**
(the 7c twin: q35, IvyBridge, OVMF, the stick copy over `qemu-xhci`, a
blank 64 MB SATA disk, the e1000e cage) with a fresh disk per run. It
stamps every serial chunk with the host's monotonic clock (10 ms polls)
and keeps the monitor on stdin. Ten runs, twenty-five boots, fourteen
watchdog resets (one more start of the `noreboot` run failed on `d1.py`'s
own argument parsing before any boot and was rerun); the
summaries are `stage8/out/probe8a/tco/run-*/summary.txt` and `batch.log`.
Nothing is committed from there, and nothing outside `stage8/out/`
changed.

**The datasheet** is the Intel 7 Series / C216 Chipset Family PCH
Datasheet, order number 326776-003 (June 2012), the Q77's:

- **§13.9.** The TCO registers sit at TCOBASE = PMBASE + 60h.
- **§13.9.11, `TCO_TMR` (TCOBASE+12h, bits 9:0):** "The timer is clocked at approximately 0.6 seconds, and thus allows timeouts ranging from 1.2 second to 613.8 seconds"; values 0 and 1 are ignored. The default is 0004h.
- **§13.9.4, `TCO2_STS.SECOND_TO_STS` (bit 1):** set when "the TIMEOUT bit had been (or is currently) set and a second timeout occurred before the TCO_RLD register was written. If this bit is set and the NO_REBOOT config bit is 0, then the PCH will reboot the system after the second timeout". It is cleared by writing 1, "or by a RSMRST#", so on silicon it survives a platform reset.
- **`BOOT_STS` (bit 2):** "Software should first clear the SECOND_TO_STS bit before writing a 1 to clear the BOOT_STS bit".
- **§13.9.6, `TCO1_CNT`:** `TCO_TMR_HLT` is bit 11, `TCO_LOCK` bit 12, and `NMI_NOW` (bit 8) is R/WC, so it is never written back.
- **GCS (RCBA+3410h) bit 5, No Reboot:** "may not override the strap when it indicates 'No Reboot'".
- **§5.14.1.1:** "the TCO timer times out twice and the PCH asserts PLTRST#".

**So the rule gives `TCO_TMR` = 25 for a 30 s deadline**: the first
expiry at 25 × 0.6 = 15 s sets TIMEOUT and counts again, and the second
at 30 s resets.

| Fact | Measured how |
|---|---|
| **The LPC bridge as OVMF leaves it:** `8086:2918` rev `02` (class `0601`), at 00:1f.0. PMBASE (cfg `0x40`) **`0x600`**, so TCOBASE `0x660`; ACPI_CNTL (cfg `0x44`) `0x80`, enabled. GEN_PMCON_1 (cfg `0xA0`) `0`: no SMI lock. RCBA (cfg `0xF0`) **`0xFED1C001`**: the base is `0xFED1C000`, enabled, and it is mapped uncached with `map_mmio_2m` for the read. **GCS = `0`, so `NO_REBOOT` is already clear.** SMI_EN `0` (no `GBL_SMI_EN`: this OVMF has no SMM), SMI_STS `0` | the probe's status line, every boot of every run |
| **The TCO at rest (a cold boot):** `TCO_RLD` 0, `TCO1_STS` 0, `TCO2_STS` 0, `TCO1_CNT` `0` (halt bit clear), `TCO2_CNT` `8`, `TCO_TMR` **4** (the datasheet's default), and **the timer is not running**: 40 s of a mode-0 boot and no expiry, no status bit and no reset. QEMU starts it only when the guest reloads it. On silicon it counts from reset unless the firmware halts it, so the loader writes the halt, the value, the reload and the unhalt explicitly. **`enable_tco` defaults to `true` and `noreboot` to `false`** (`qom-get` on the `ICH9-LPC` object, `/machine/unattached/device[2]`) | `run-smoke`; `qom-get` in a `-S` QEMU |
| **`TCO_EN` (SMI_EN bit 13) sticks both ways under OVMF:** from `0`, a write with it set reads `0x2000` and a write with it clear reads `0`. `TCO_LOCK` is 0. The loader's clear therefore sticks. The first expiry is not routed anywhere with `TCO_EN` clear, and nothing happened at it in any run | the probe's `tco_en` line, every arming |
| **The twin agrees with the datasheet's rule.** After arming, `TCO_RLD` reads *n*−1 at once and falls by one every **599–600 ms** (the guest's TSC: 29,425 ms from 24 to the second 0 at *n* = 25; the host's stamps: 0.595–0.606 s per step). At the first expiry TIMEOUT (`TCO1_STS` bit 3) sets and the count starts again from *n*−1. **At the second expiry the machine resets: at 2 × *n* × 0.6 s after the reload, within the 10 ms polling, for every *n* measured** (2, 4, 10, 25 and 50). No tick error was seen in the twin; the datasheet allows about one tick on silicon | runs `arm2`, `arm4-smp2`, `arm10-smp8`, `arm25`, `arm50` |
| **The reset's latency, arming line → OVMF's first bytes of the next boot, in the same capture:** *n* = 2: 3.390, 3.380 s; *n* = 4 (`-smp 2`): 5.735, 5.732 s; *n* = 4 (`-smp 4`, three runs): 5.791–5.800 s; *n* = 10 (`-smp 8`): 13.144, 13.143 s; **n = 25 (`-smp 4`): 31.017, 30.995 s**, and 31.0 s from the last pet in the pet run; *n* = 50: 60.986 s. **After subtracting 1.2 *n*, the reset to OVMF's first byte is 0.93 s at `-smp 2`, 0.98–1.02 s at 4 and 1.14 s at 8.** A cold QEMU start to OVMF's first byte is 0.65–0.69 s | the stamps (`stamps.json`), the `armed` line to the first ESC after it |
| **QEMU stays running across the reset.** The next boot is in the same process and the same serial capture, and the monitor answers `VM status: running` after two and three resets. No flag is needed: the default action is `reset` | `info status` at the end of every run |
| **The evidence survives the reset.** At the next boot's first read after a watchdog reset: **`TCO1_STS` = `0x0008` (TIMEOUT) and `TCO2_STS` = `0x0006` (`SECOND_TO_STS` and `BOOT_STS`)**, every time (14 resets). A cold boot (a new QEMU process) reads 0. **A monitor `system_reset` keeps them too:** in the keep run the boot after the watchdog reset left the bits set and halted, the checker sent `system_reset`, and the boot after that read `0x0008` / `0x0006` again. So only a new QEMU process clears them in the twin, as RSMRST# does on silicon | `keep4`; every armed run's second and later boots |
| **Clearing:** writing 1 to TIMEOUT and to `SECOND_TO_STS`, then 1 to `BOOT_STS` (the datasheet's order), reads back 0 and 0. **In QEMU, writing `SECOND_TO_STS` alone also clears `BOOT_STS`** (mode 4 never writes `BOOT_STS`, and still reads `TCO2_STS` 0 and arms normally). The loader keeps the datasheet's two writes regardless | `bootsts4` |
| **The pet holds.** Armed at 25 and reloaded once a second (by the TSC) 90 times, the count read just before each pet was always 23, and there was **no reset in 90 s**. When the pets stopped, the reset came 31.0 s later (30 s + OVMF). A second boot in the same process armed and petted again normally | `pet25` |
| **`-global ICH9-LPC.noreboot=on` (the strap):** GCS reads **`0x20`** at boot (`NO_REBOOT` set). A write of 0 **reads back 0**, so the bit appears to clear, but **the machine never resets**. `SECOND_TO_STS` and `BOOT_STS` set at the second expiry (6.2 s at *n* = 4) and the timer cycles on, for 25 s. **So in the twin the strap is invisible to a GCS read-back:** `S8: watchdog tco locked` cannot be shown with `noreboot=on`. The one guest-visible sign of a strap is `SECOND_TO_STS` set during a boot that is still running. Silicon "may not override the strap", so on the HP the read-back may show it | `noreboot4` |
| **The no-evidence path (A4, point 9):** in every armed boot the probe cleared the bits by hand before arming, and from then on every read in that boot showed `TCO2_STS` 0 until the reset: a loader reading after that point sees a boot with no evidence. The watchdog still reset the machine 1.2 *n* s after the reload, and the next boot read the evidence afresh. **So the twin walks the no-evidence path only when the bit is cleared by hand before the loader reads it.** Left alone, the twin always keeps the evidence | every armed run (`cleared` line, then the watch lines) |
| **`-smp` does not change the timing.** The tick and the reset point are identical at 2, 4 and 8; only OVMF's own start moves (0.93 / 1.0 / 1.14 s) | `arm4-smp2`, `arm25`, `arm10-smp8` |

**The single choices (A5)**, which PARTS.md (item 4) and the checker carry:

- **`TCO_TMR` = 25** by the datasheet's rule (0.6 s ticks, 10 bits, reset on the second expiry: 2 × 25 × 0.6 = 30.0 s). **The twin agrees**, so item 2 does not stop.
- **The watchdog is the ICH9 TCO**, built into q35. There is no new device and no new flag, so `check_argv_7c` is unchanged (item 3 runs it as data) and `i6300esb` is not needed. **The one watchdog line in the twin is `S8: watchdog tco 30 s`.**
- **`SECOND_TO_STS` survives the reset**, so **the one recovery path test 3 expects is the watchdog's**: the next boot's `S8: recovery i8042 watchdog` and `molt i8042 demoted <sha16> watchdog`, in the same QEMU process and the same capture as the hang. The `unhealthy` path is the HP's alternative (A4), in `HP-8a.md` only. In the twin that row is proven by a probe that clears the bit by hand before the loader reads it (point 9's mechanism): deviation 13's mirror image, carried to items 12 and 16.
- **`RESET_S`'s terms:**
  - the 30.0 s deadline, counted from the last reload, not from the hanging input;
  - plus the time from the last pet to the hang, which is at most the pet's rate limit (item 4 sets it);
  - plus the reset to OVMF's first byte, 1.14 s at worst (`-smp 8`);
  - plus no tick error, since the twin showed none.

  Item 12's run writes the number.
- **The consequences for the checker** (items 10 and 12):
  - a hang's boot and its recovery boot must be one QEMU process, because only a new process clears the bit;
  - a boot that should see no evidence must be a fresh process;
  - the monitor's `system_reset` does not clear the evidence either.
- **`S8: watchdog tco locked` stays probe-only** (deviation 16): `noreboot=on` does not show as a lock in the twin.

The HP may differ in three places, each a finding of test 5:

- its firmware may clear the bit in POST (A4);
- its strap may read back as a lock;
- its tick may be off by one.

HP-8a.md step 10 reads the HP's own deadline from the chart (A2).

No ring 8a test exists yet; no guest code changed.

**Item 3** — D2, D4 and the hook's verdicts, measured on 25 September
2026. The probe is one private include, `stage8/out/probe8a/d24/probe.inc`,
in three modes, each built into a private copy of `stage8.asm` by stage8's
own `mkstick` under `stage8/out/probe8a/d24/b-m<mode>/`:

- **Mode 1, the bench (D2):** after `S7: keyboard ready`, interrupts off, on the BSP.
- **Mode 2, the Esc window (D4):** just before `mouse_init`, where the handover will be.
- **Mode 3, the rates (D4):** the boot as ever, with `kbd_push` counting every keyboard byte into the obs page's reserved word `0x340`.

`d24.py` boots each on **`checkmetal.qemu_argv` unchanged**, with a fresh
disk per run. The bench runs add `-icount`. It stamps every serial chunk
with the host's monotonic clock (1–5 ms polls) and keeps the monitor on
stdin. Twenty-two bench boots (a first `shift=0` trial run, then twenty-one kept), nine Esc boots, two rate boots. The summaries are
`stage8/out/probe8a/d24/run-*/summary.txt`, the argv check
`argv.result.json` and the hook's cases `hookcases.result.json`. Nothing
is committed from there, and nothing outside `stage8/out/` changed. No
port was listened on before or after.

**D2 — `-icount` under QEMU 11.1.1.** The stream is 3,092 bytes, fixed by
a seed:
- the mixed text `The Quick brown fox, 42 jumps! …` as set 1 make and break, with its shift pairs;
- E0 arrow pairs at random word ends;
- two mouse packets after every word.

That is 2,084 keyboard bytes (880 keys) and 1,008 mouse bytes (336 packets).
Each byte is fed through the generic decoder's two halves:
- `kbd_push`, then `kbd_next` until the ring is empty;
- `mouse_byte`, then `mouse_next` until empty.

The TSC is read around each byte, and the stream runs five passes. Before the passes come two
straight-line loops of `dec rcx` / `jnz`, 2N instructions each, between two `rdtsc`s.

| Fact | Measured how |
|---|---|
| **`-icount` forces round-robin TCG in silence**: no warning at `-smp` 2 or 4, and every boot reached `ready`. An explicit `-accel tcg,thread=multi` beside it is refused: "No MTTCG when icount is enabled" | stderr of every run; one `-S` start |
| **`shift=0,sleep=off` and `shift=0,align=off,sleep=off` are the same mode**: every line of the six runs at one `-smp` matches across the two spellings (`align=off` is the default) | runs `s0-*`, `s0a-*` |
| **Under `shift=0` the TSC counts virtual nanoseconds**: `tsc_per_ms` 1,000,017, i.e. one tick per instruction. **The 1M-turn loop gives exactly 2N + 5 = 2,000,005 at `-smp` 2 and 4**: the loop's 2N instructions plus the five between the two `rdtsc`s. The 10M-turn loop gives 28,896,293 at `-smp 2` and 29,107,959 at `-smp 4`, not 20,000,005. Once round-robin moves to another vCPU (the glass core), that vCPU's instructions are in the BSP's span too. **So `rdtsc` advances by exactly count × 2^shift only within one round-robin slice**; a per-byte delta (33–140 ticks) is inside one | runs `s0-*`, `s0a-*` |
| **The decoder under `shift=0`, per byte:** min 33, median 69, worst 135–140 ticks (instructions, `rdtsc` included). Pass 1's sum is 222,413 and its total 259,521 in all twelve `shift=0` runs, at both `-smp`. Medians and minima are identical in every pass of every run | the pass lines |
| **Which mode repeats exactly: `shift=0` at `-smp 4`**. All six runs are identical on every line: both loops, every pass's sum, min, median, worst and total. **At `-smp 2` it does not quite repeat**: passes 1, 3, 4 and 5 are identical in all six runs, but pass 2's sum is 222,423 or 222,430 and its total 259,538 or 259,545, and one worst is 140 against 136. That is 7 ticks in 259,000; the source is unidentified (a host-clock timer is the likely one) | the pass lines, run by run |
| **`-smp` changes the numbers**: the 10M loop (+8.9M at 2, +9.1M at 4); passes 2–5 by tens to hundreds of ticks (pass 3's sum 222,475 at 2, 222,678 at 4). Pass 1, and the minimum and median of every pass, do not move | the same |
| **`shift=auto` repeats nothing**: the 1M loop 49.55M / 49.62M / 49.61M at `-smp 2` and 27.4M at 4; the per-byte median 552, 276, then 138 as the shift adapts pass by pass (138 = 2 × 69: shift 1). Outliers of 635,304 to 2,120,768 ticks appear in some runs and not in others | runs `auto-*` |
| **Without `-icount`** the TSC is the host's (`tsc_per_ms` 2,998,206–3,000,979). The per-byte median is 162–284, the worst up to 238,272, and no two runs agree | runs `base-*` |
| **The wall-time cost**, QEMU start → `S7: keyboard ready`: **none 1.38–1.40 s; `shift=0` 7.2 s at `-smp 2`, 9.7 s at `-smp 4`** (5.2× and 6.9×; OVMF's first byte at 1.88 s against 0.66 s); `shift=auto` 3.4 s and 4.5 s. The bench itself, `ready` → `done`: 0.06 s without `-icount`, 0.15 s under `shift=0`. The batch ran six at a time on 32 CPUs, and the one `shift=0` `-smp 4` run done alone read `ready` at 9.66 s, the same | the stamps (`extra` line) |

These are ring 8b's measures, recorded before any freeze as the spec
requires. **Ring 8a's gate uses no `-icount`.**

**D4 — the argv.** `argv.py` runs the frozen `check_argv_7c(argv, 9997,
MAC)` as data:

| Argv | Verdict |
|---|---|
| **`checkmetal.qemu_argv` unchanged, stage8 paths, `-smp` 2, 4 and 8 (D1's choice: the ICH9 TCO, no flag)** | **PASS**, with `checkmetal.OUT` rebound to `stage8/out` (D3). Without the rebinding both drives fail: "a drive is not a file under stage7/out/" |
| + `-device i6300esb` (the fallback, not needed) | FAIL: "expected exactly five devices", six found |
| + `-icount shift=0,sleep=off`; + `-global ICH9-LPC.noreboot=on`; + `-action watchdog=reset` | PASS, because **`check_argv_7c` inspects none of the three**. If the ring 8a argv must be free of them, test 4 (item 11) has to say so itself |

**D4 — Esc at power-on through the monitor.** In mode 2, the loader's
minimal setup (A3) runs first:
- wait for the input buffer to empty, write `0xAE`, let the controller settle, and drain the output buffer, one line per byte drained;
- read the command byte with `0x20`;
- the marker `PROBE: window ms <t>`, then 14 s of polling `0x64`/`0x60`, one line per byte with its TSC ms.

The checker sent `sendkey esc <hold>` on the monitor as soon as the marker
reached the capture (1 ms polls).

| Fact | Measured how |
|---|---|
| **The setup takes 3 ms** (setup line at 65 ms, window at 68 ms). **The command byte after `0xAE` reads `0x67`**, OVMF's value: translation on, port 1 enabled, aux disabled. The status byte on each key byte is `0x1D` (bit 5 clear: the keyboard's) | every run |
| **The make arrives as translated set 1 `0x01` and the break as `0x81`**, at every hold and every `-smp` | runs `esc-w*` |
| **The break lands at t0 + hold**: guest intervals of 99, 998, 2,997 and 9,991 ms for holds of 100, 1,000, 3,000 and 10,000 at `-smp 4`, and 2,997 and 2,996 at `-smp 2` and 8. By the host's stamps the break arrives 0.096, 0.997, 2.999, 9.998, 2.996 and 2.996 s after the make. The guest's ms runs about 0.07 % slow against the host, from the TSC's calibration on one 10 ms PIT wait | the byte lines and their stamps |
| **No typematic repeats**: exactly two bytes (make, break) in the window for every hold, 10 s included. QEMU's PS/2 keyboard does not repeat; a real keyboard's repeats are makes, which the held rule accepts | `n 2` on every `window end` line |
| **The drift, marker in the capture → make in the guest: 0–1 ms of guest time** (the make's ms minus the window's ms, sent the same poll the marker landed in), at `-smp` 2, 4 and 8 | runs `esc-w*` |
| **An Esc sent before ExitBootServices** (on `S7: alive`) **loses its make to OVMF**, which still owns the keyboard then. With a 100 ms hold the break `0x81` was already waiting and the loader's drain took it (`drained st 1d b 81`); the window saw nothing. With a 3,000 ms hold the break arrived inside the window at 2,831 ms with no make before it. Either way the held rule (a make, then no break before the window ends) counts it as **not held**. A key held from power-on is therefore not a hold; the owner's instruction (hold only when `hold Esc for the seed` appears, A3) is the only way | runs `esc-alive100`, `esc-alive3000` |
| **With no key sent, the window sees no byte** in 14 s | run `esc-none` |

**The checker's hold (A3), the single choice:** `sendkey esc 5000`, sent
when the line before the window lands, **W + 2,000 ms**. The make lands
within 1 ms and the break within 10 ms of the hold, so the margin covers
the setup's 3 ms, the capture's poll and the gap between the line and the
window by about two orders of magnitude. A break after the window is only
a break code in the seed's ring, and `kbd_next` ignores those. W stays
PARTS.md's human 3 s, not measured.

**D4 — the rates.** Mode 3, at `-smp 4`, idle after `ready` + 1 s, the
obs page read through the monitor before and after:

| Fact | Measured how |
|---|---|
| **Keys at `rehearse.KEY_GAP` (0.2 s):** the mixed text `The Quick brown fox, 42 jumps! Over? the lazy dog` and four arrows, 53 `sendkey`s. The rule predicts **124 keyboard bytes** (a plain key 2, a shifted one 4 — shift make, make, break, shift break — an E0 key 4). **124 were counted**, and `OBS_KEYS` rose by 49 (the 49 printables; shift and the arrows translate to nothing). **11.7 bytes/s**, 5 keys/s. The rule holds as PARTS.md will state it | `rates-smp4` |
| **Faster gaps lose nothing:** the same 53 keys at 50 ms and at 20 ms: 124 bytes and 49 keys each time, the ring's high-water 2 | `rates2-smp4` |
| **The mouse, 1,000 `mouse_move`s alternating ±1:** in a **tight loop (no pause) QEMU coalesces them: 31 packets**. The moves arrive faster than the guest drains the PS/2 queue, and QEMU sums the deltas, which here cancel. At a **1, 2, 3, 5 and 20 ms pace, packets = moves = 1,000** and mouse bytes 3,000, at 851, 457, 315, 193 and 49.5 packets/s. **`OBS_RESYNCS` 0 in every case**, the tight loop included, and the ring's high-water 1–2 at a paced rate (10 after the tight loop) | `rates-smp4`, `rates2-smp4` |

**What this sizes (good's threshold, 1,000 keyboard bytes and 5,000
packets over three boots):** typing at `KEY_GAP` gives 1,000 bytes in
about 86 s of mixed text, about 29 s a boot. 5,000 packets take about
101 s at checkmetal's 20 ms mouse pace, 26 s at 5 ms and 6 s at 1 ms.
**`("wiggle", n)` must pace its moves** (any pace from 1 ms up gave
packets = moves); a tight loop never makes one packet a move. Item 12
chooses the paces from these.

**D4 — the identity.** **CPUID leaf 1 EAX under `-cpu IvyBridge` is
`0x000306A9`** (family 6, model 0x3A, stepping 9), the same at `-smp` 2
and 4. EBX carries the logical count (`0x00020800` at 2, `0x00040800` at
4), which is why the identity takes EAX alone. The LPC bridge is `8086:2918`
rev `02` (D1). **So the twin's molt request body is `molt i8042 cpu
000306a9 pci 8086:2918:02`** by decision 3's format.

**The hook's verdicts** (`hookcases.py`, 87 cases through
`protect-tests.py` as the harness feeds it):
- **Every new ring 8a path is writable today** with Write and Edit, relative and absolute: PARTS.md, SEED.md, `parts.py`, `test-8a.sh`, `checkmolt.py`, `loader.asm`, `seed-record.md`, HP-8a.md, `broker/molt.py`, and the ten fixture files.
- **Every command shape the ring will run is allowed:**
  - `parts.py` in all four modes; the gate; the checker's four modes;
  - `nasm -f bin` of a fixture to its `.bin` and to a check copy under `stage8/out/molt/`;
  - `cp` of a disk and of the stick under `stage8/out/`; `truncate`; `mkdir -p` and `rm -rf` of the scratch;
  - the builders; `molt.py --mock` with `--part` and `--hold-s`; the relay;
  - the twin's QEMU line with drives under `stage8/out/molt/`;
  - the payload table; a `git commit -F`; the 7d gate; `trials.py` on a stage8 disk.
- **The controls stay denied:** a Write to `stage7/checkmetal.py` or `checktrials.py`, a `cp` over a frozen checker, and a drive outside `out/`.

**One finding, for the owner (not ring 8a's, and not fixed here):**
**the freeze does not catch a command that names only a directory
holding frozen files.** All of these are ALLOWED:
- `rm -rf stage7` and `rm -r stage7/`;
- `mv stage7 old7`;
- `git rm -r stage7`;
- `rm -rf stage6`, `rm -rf broker`, `rm -rf stage8/fixtures`.

The hook judges named frozen paths, as it has since Stage 0, so every frozen stage has had
this gap. It is carried to item 13, which freezes `stage8/fixtures/`, as
a question: whether the owner wants a directory rule in the hook first.
The hook is the owner's guarantee, so CC does not edit it unasked.

No ring 8a test exists yet; no guest code changed.

**The owner's decision on item 3's finding, 25 September 2026: yes, a
directory rule in the freeze, added at item 13.** At item 13, alongside
`PROTECTED`, the hook will deny `rm`, `rmdir`, `mv`, `git rm` and `git mv`
when any argument is:
- the repo root;
- a directory that holds a frozen file;
- a glob that covers one.

Examples to deny: `rm -rf stage7`, `mv stage7 old7`, `git rm -r stage8/fixtures`.
**These stay allowed:** moving or removing an ordinary file beside frozen
files, and wiping `stage8/out`. Every shape, denials and allowances alike,
goes into the payload table as data, with 0 wrong. The hook's comment
says plainly that a rule which reads the command cannot catch every
route: a script that removes a folder, for example, still gets past it.
The item 13 record will list the shapes as the table holds them.

**Item 4** — `stage8/PARTS.md`, 25 September 2026: 1,366 lines, written
with the Write tool. It covers decisions 2–9 and 11 in the manner of TRIALS.md, with D1's and
D4's single choices in it:
- `TCO_TMR` 25 by the datasheet's rule, and the twin's agreement;
- `S8: watchdog tco 30 s`, and `S8: recovery i8042 watchdog` as the one twin path;
- W = 3 s, set 1 and set 2, and the checker's hold of 5,000 ms named as the checker's own;
- the key-byte rule;
- the identity `cpu 000306a9 pci 8086:2918:02`;
- `HOLD_S` = 60 s and `RESET_S`'s three terms;
- the corpus reserved for ring 8b.

**Its "Parsing it cold" block** is the Python `parts.py` will execute. A
scratch self-check (not committed) exec'd the block from the document
itself and reproduced every worked example: 53 checks, 0 wrong. Those are:
- the request frame's `xxd`, the key, and the made-up part's header, build and frame;
- the liar's rule on it;
- the tables along disk G's history, and the undo cases;
- every recovery row, the Esc byte sequences, the 124 keyboard bytes, `TCO_TMR`, the known answer and the round constants.

The fixtures' frames and the liar's bytes are marked "completed at item 7",
as the plan says. A grep for a twin expectation offering two lines (A5)
finds none.

**Details the plan left open, fixed here** (for Cowork's review; none
changes a decision):
- **The install note carries the threshold:** `molt <slot> shadow <sha16> <boots> <keys> <packets>`. HOME.md's entry has no field for it, and its choice slots must stay valid for HOME.md's frozen parser.
- **Every molt note is mirrored to serial**, raw, as `molt:` and the note from its fifth byte (the ring 7d `trial:` pattern), so `parts.py --serial` can rebuild the table from the HP's chart.
- **The part's shape:**
  - a 96-byte header, then the body; 65,536 bytes at most;
  - a part region per slot in BSS, never the component region;
  - the service table passed to `byte` and `health` as well, since shadow never calls `init`;
  - in shadow a table whose hardware services do nothing.
- **The state:**
  - every state change takes effect at the next boot;
  - the shadow counts and probation both count from the build's last entry into shadow (an install, or an undo from `demoted`); an undo from `live` keeps them, which is what gives G7 probation 2;
  - an undo from shadow returns to the state before the build's install only if the home entry's previous build is that build; otherwise it goes to `generic`;
  - the unhealthy run restarts at a `healthy`, `demoted` or `recovery` note.
- **The comparison:** events are written `k<hex>`, `m<dx>,<dy>,<b>` and `-`. At each count point the raw ring is drained into the part first, and a side left ahead then counts its extra events as disagreements.
- **The boot:** the `S8:` block sits after `S7: glass core <n>` and before the `i8042:` or `part:` pair, in eight numbered steps.
- **The `part-` supersession** also covers `undo install part-…` and an app frame named `part-…`.
- **Smaller fixes:**
  - the blame line is `+0x` and 8 hex digits, after `exc_common`'s own line;
  - the liar's torn write flips bit 0 of the part's byte 96;
  - the pet's rate limit is 1,000 ms.

No ring 8a test exists yet; no guest code changed.

**Cowork's review of PARTS.md at `30bb0bb`, 26 September 2026:** the five
details above are accepted as written. **One amendment, applied while
PARTS.md is still open, as its own commit before item 5.** ABI 3's
services now refuse, each refusal answering 0, a refused `pci_write32`
writing nothing:
- **`map_mmio` refuses a range whose 2 MB pages overlap RAM** as the kept UEFI memory map records it: every descriptor but types 11 and 12. The test is on the 2 MB pages because those are what the service maps. So a part can never get the seed's image back as a writable page, nor undo the image page's read-only 4 KB split.
- **`pci_write32` refuses every register of the LPC bridge at 00:1f.0.**
- **`map_mmio` refuses the 2 MB pages that overlap the RCBA window** (RCBA to RCBA + 16 KB, where GCS and `NO_REBOOT` sit).
- **The PMBASE range is I/O space**, which no ABI 3 service reaches. That is how the review's "PMBASE range" clause is met: with no service for it, rather than a check in one.

`pci_write32` now answers 1 when it writes. **One sentence states the
honest limit:** a part runs in ring 0, so the refusals guard the floor
against a part's mistakes, not against a part that means harm. The check
on grown code is ring 8b's pipeline. Neither the worked examples nor the
Python block touch these services, so neither changed; the self-check
still reads 0 wrong. **This is for item 15's implementation:** RCBA's 2 MB
page, `0xFEC00000`–`0xFEDFFFFF` in the twin, also holds the I/O APIC and
the HPET, so no part can map those either. No `i8042` part needs any
MMIO.

**Item 5** — the five fixtures, 26 September 2026:
`stage8/fixtures/i8042-{good,wrong,hang,fault,liar}.{asm,bin}`, and
`.gitignore` gains the five `!stage8/fixtures/i8042-*.bin` lines.
- **`good`** is transcribed from the seed's i8042 code:
  - `init` is `mouse_init`'s work, including ring 7c item 15's second ports-off-and-drain, with its two lines through `serial_line` and its waits through `pit_wait`;
  - `byte` is `kbd_next`'s decode and `mouse_byte`'s packet machine;
  - `health` answers init's failure code, 0 when init succeeded;
  - its state (24 bytes, zero as stored) and its own copies of `scan1_map` and `scan1_shift_map` live inside the body.
- **Each of the other four** is generated from `good`'s source, with its one change marked `FIXTURE CHANGE` and a banner stating its fate:
  - `wrong`: make code `0x10` decoded as `0x11`'s key in both maps;
  - `hang`: once `init` has run, the 100th `byte` call spins;
  - `fault`: once `init` has run, the first mouse byte executes `ud2`;
  - `liar`: only the name field.
- **NASM cannot compute SHA-256**, so each `.asm` carries its body's hash as a literal line. It was written from a first assembly and checked on the second.

| Fixture | Bytes | Body | `init` / `byte` / `health` | Build (first 16) |
|---|---|---|---|---|
| `good` | 1,152 | 1,056 | +96 / +382 / +611 | `4fe6beefc4bc57d0` |
| `wrong` | 1,152 | 1,056 | +96 / +382 / +611 | `b41ddccde138ea23` |
| `hang` | 1,176 | 1,080 | +96 / +382 / +637 | `f0668b687c68cab0` |
| `fault` | 1,160 | 1,064 | +96 / +382 / +622 | `99e9f923a568309e`, `ud2` at `+0x1fb` |
| `liar` | 1,152 | 1,056 | +96 / +382 / +611 | `f15e77a8966e95e3` |

**Proven on the host, no boot**, by the plan's two checks and one more:
- **Each assembles byte for byte twice.**
- **Each header passes PARTS.md's own `check_part`**, exec'd from the document. `fault` has exactly one `0F 0B` pair, and no other fixture has one.
- **The extra check, beyond the plan's two:** a scratch C harness loaded each `.bin` into executable memory and called its `byte` entry (which uses no privileged instruction) through a register-saving trampoline, with C upcalls recording each event. A Python model of `kbd_next` and `mouse_byte`, with the maps read from `stage8.asm`, gave the reference. **`good`, `hang`, `fault` and `liar` matched the model event for event, stamps included**, on three streams:
  - item 3's 3,092-byte bench stream (1,216 events);
  - 20,000 random bytes (4,431 events);
  - every make and break code plain, shifted and after `E0` (104 events).

  **`wrong` differed only where `q` became `w` or `Q` became `W`** (8, 49 and 2 events). With `init`'s flag set by hand, **`hang` spun on exactly its 100th byte, and `fault` trapped at `+0x1fb` on the stream's first mouse byte**, while `good` ran on. The first run of the check was red everywhere, and the fault was the model's: its map parser cut `';'` at the quoted semicolon. Fixed in the model; the fixtures were not touched.

**For item 15:** a live part cannot write the obs page. So the seed must:
- centre the pointer before `init`, as `mouse_init` does;
- keep `OBS_MOUSE_ID` and `OBS_I8042_CMD` truthful itself. `! trial` refuses with `no mouse` when `mouse_id` is 0, so a live part must not leave it at 0.

No ring 8a test exists yet; no guest code changed.

**Item 6** — `stage8/SEED.md` and `stage8/seed-record.md`, 26 September
2026. SEED.md, written with the Write tool, holds:
- **the seed:** `stage8/out/BOOTX64.EFI` as `stage8/mkimage.sh` builds it from one commit with a named NASM. The stick and `esp.img` carry it but are not it (FAT timestamps, `NvVars`);
- **what may change:** the loader and SHA-256 frozen for good from item 16b, the rest ring by ring, each seed version one record line. A build no line names is not a seed;
- **the rebuild:** an empty `stage8/out/seed/<n>/`, `git archive <commit> | tar -x` into it, that tree's own `mkimage.sh`, the NASM version checked first (another version is refused, never compared), and SHA-256 and length of the EFI;
- **the record:** one bare ``` fence, seed lines only inside it, `seed <n> <sha256> <bytes> <commit> <yyyy-mm-dd> nasm <version>`. The date is the named commit's committer date (`%cs`), a fact of the commit. The commit must be an ancestor of the commit that adds the line. Rules: append-only (checked against the file's git history), numbered from 0 by one, no repeat of the previous hash, dates never backwards, the witness uses the last line, and a line only for a build its gate judged;
- **three SHA-256 known answers** (FIPS 180-2's `abc` and two-block message, and the empty message). The `abc` answer must agree with PARTS.md's;
- **the worked example:** seed 0's rebuild, its line and parse, five refused records with their messages, and one refused history;
- **"Parsing it cold, in Python":** the block `parts.py` will exec, with `seed_kat`, `build_id`, `nasm_version`, `parse_seed_line`, `record_lines`, `parse_seed_record`, `current_seed`, `seed_named`, `append_only`, `seed_line` and `rebuild_script`. The git plumbing is `parts.py`'s (item 7).

**Seed 0, from the build, never typed.** `rebuild_script("bd613b3",
"stage8/out/seed/0")`, run at the repo root, gave 45,056 bytes,
`bbf80635a83beeca2254ef35aa492306d30224950b4f405b434b900475b28cd5`: ring
7d's binary's, and HEAD's build's. A scratch script exec'd SEED.md's own
block, rebuilt, and wrote the record with `seed_line`:
`seed 0 bbf80635…b28cd5 45056 bd613b3 2026-09-25 nasm 3.02`.

**Proven on the host, no boot:** a second scratch script exec'd the block
from SEED.md cold and checked 21 claims, 0 wrong:
- the record parses; `current_seed` is 0; `seed_named` names both the rebuild and HEAD's build `0`, and the build with one byte appended `None`;
- the line, its dict, the rebuild line and the `sha256sum` line appear in SEED.md as the functions give them;
- each refusal message is in SEED.md's table, and the history message too;
- `abc` agrees with PARTS.md's `KAT_ABC`; `bd613b3` resolves and is an ancestor of HEAD; `nasm -v` gives `3.02`.

The first run found one wrong: the history's message wrapped across two
lines of prose. The sentence was reworded; the block was not touched.

No ring 8a test exists yet; no guest code changed.

**Item 7** — `stage8/parts.py`, and PARTS.md's fixtures example filled,
26 September 2026. Standard library only; it imports `metal`, `checkdisk`
and HOME.md's parser (`checkplans`) only when a disk is read.
- **At import** it execs PARTS.md's and SEED.md's Python blocks into one namespace (no name defined by both), then checks each block against its document's prose. It fails loudly if any of these disagree:
  - the header, service and frame tables' offsets;
  - the six install `<why>`s in order;
  - the deadline, the tick, `TCO_TMR` 25, the pet's 1,000 ms, `HOLD_S`, the health window, W, the Esc codes, the floor, probation and the sixteen disagree notes;
  - the fixture table's names and thresholds, and the hang point;
  - SEED.md's field table and its known answers, whose `abc` must be PARTS.md's.
- **What it adds to the blocks:**
  - `parse_parts_md` and `parse_seed_md`;
  - `fixture`, `fixture_frame` (the frame the mock must serve), `install_note`;
  - `sha_k_in` (where the 64 round constants lie in a build: once, at `0x964c` in seed 0);
  - `render_fixture`, `door_of` (PARTS.md's step 5), `xxd` (checked against the real `xxd` on 52 lengths);
  - the git plumbing: `resolve_commit`, `commit_date`, `is_ancestor`, `record_versions`, and `rebuild`, which runs `rebuild_script` and nothing else.
- **The modes:**
  - `--example`, with `--parts DOC` and `--seeddoc DOC` to read another copy;
  - `--disk IMG`: the table, the next boot number, the unhealthy run, DISK.md's partitions, the home's apps and parts, the entry and the door;
  - `--serial LOG`: the `molt:` lines as notes, the same table, and the chart's `S8:` lines;
  - `--seed`: the record against git, every line rebuilt, and the current build named.

**PARTS.md's "The fixtures' frames and the liar"** replaces its "completed
at item 7" paragraph (145 lines). There is one subsection per fixture:
its length and entries, its build and `<sha16>`, its install note, its
96-byte header, and its frame's first 40 bytes. `fault` adds `ud2` at
byte 507 and its blame line, `… +0x000001fb`. `liar` adds that its body is
`good`'s byte for byte, and the torn write `48` → `49` with both hashes
(`f15e77a8…` kept by the entry, `2ae3a89f…` stored). **The text is
`render_fixture`'s output**, and `--example` demands it: the fences
exactly, the prose with its whitespace collapsed. Cross-checked by hand
against item 5's table (sizes, entries, builds, `ud2`), plus one frame
decoded by hand: `N` 0x4a0 = 1,184, `L` 0x480 = 1,152, and the thresholds
3, 0x3e8 and 0x1388.

**Proven on the host, no boot** (scratch scripts, not committed; scratch
under `stage8/out/probe8a/parts/`):
- **`--example`** exits 0. **27 one-change copies of the documents** are each refused, each by the check aimed at it: a byte in good's frame, the made-up frame and the request; a table row, a recovery row, an Esc row, the key total, `HOLD_S` in the block, a fixture threshold, the blame offset, the liar's hash and byte, the key's ABI, the frame table's last offset, an install why, W, a round constant, a name field, a boot number and a refusal; in SEED.md a refusal message, the seed line's date, the dict, the build size, a known answer and the commit's date.
- **`--disk`** on `stage7/out/disk.after-first-boot.img` and on `disk.img` (15 notes) prints `i8042 generic` and loads nothing, exit 0.
- **`--serial` and `--disk` agree.** A copy of the formatted disk was given disk G's history with good's real `<sha16>` among typed notes, and good's part as `part-i8042` in the home store. The same notes went to a log as `molt:` lines among firmware noise. Both modes print `i8042 live 4fe6beefc4bc57d0`, `boots 3/3 keys 1020/1000 mouse 5100/5000` and `disagreements 0 probation 2/3`, which is `table_of`'s answer. The door says `S8: part i8042 live 4fe6beefc4bc57d0`.
- **The liar on a disk:** the door says `shadow f15e77a8966e95e3`, then `bad hash` after the host flips the part's byte 96 on the image. A note `molt i8042 shadow nothex 1 1 1` is named `DISAGREES`, exit 1.
- **`--seed`** rebuilt `bd613b3` into `stage8/out/seed/0` under NASM 3.02: `bbf80635…b28cd5`, 45,056 bytes, agrees. It says `stage8/out/BOOTX64.EFI … is seed 0`, exit 0. Its logic, fed altered records, refused each case by its own rule:
  - a changed line against the history (`a seed line was changed or removed`);
  - with no history: a hash and a size (the rebuild disagrees), a commit that is not one, a wrong date, another NASM (`no rebuild`);
  - a line naming the commit that adds it (`not an ancestor`);
  - a second line whose build no rebuild gives.

The first `--example` run was red on eight checks. All were the tool's
faults: backticks paired across code fences, and the bullet indices one
off. Both were fixed in the tool; the documents' examples were not
touched.

No ring 8a test exists yet; no guest code changed.

**Item 8** — `broker/molt.py`, 27 September 2026. Unfrozen (decision 14,
deviation 5). Standard library only; it imports `stage8/parts.py`, so the
frame, the request and the key are PARTS.md's own Python and never
spelled in the broker.
- **`Molt(wire.Wire)`**: `grow()` claims a body that is `molt` or begins `molt `; everything else goes to `wire.Wire.grow`, so `! test app`, `! install echo` and the relay behave as at ring 7c.
- **The request** must be `parts.request_body(slot, ident)` byte for byte, with the identity `cpu <8 hex> pci <4>:<4>:<2>`, lowercase. Anything else is refused: `molt request malformed: …`.
- **`--mock --part good|wrong|hang|fault|liar`** (default `good`): `molt i8042 <any identity>` gets `part_frame(fixture, FIXTURES[fate], 0)`. Before listening, the fixture's frame is parsed back through `parts.parse_frame` and must give the same part, threshold, source 0 and name field. The mock serves any identity, since the HP's differs from the twin's.
- **A slot other than `i8042`** gets `no part for slot <s>: ring 8a's slot table holds i8042 alone`. **Without `--mock`**, a molt body gets `no part for slot <s>: the molt pipeline is ring 8b's`: the real grow path is ring 8b's.
- **The record** (GERMLINE.md's grow line) adds `slot`, `identity`, `fixture`, `threshold`, `build` (the part's SHA-256) and `frame` (the answer's hex). `key` is `parts.molt_key`, the plain string `molt <slot>|abi3|<identity>`; `source` is `fixture` or `refused`. A malformed body is recorded with no slot and no key.
- **`--hold-s S`** (A1) holds the answer to `? hold` for S seconds, then answers `hold: the mock held this answer for <S> s`. Every other question is `wire.py`'s answer, unheld.
- **Defaults:** `--image stage8/out/esp.img`, `--workdir stage8/out/molt/rehearsal/twin`. The checker passes its own paths, as `checkmetal` does for `wire.py`.

**Proven on the host, no boot** (a scratch client, not committed; scratch
under `stage8/out/probe8a/molt/`). The gate's germline
(`stage7/out/metal/germline`, which holds `test app` and `install echo`)
was copied twice, so both brokers served from a cache and no twin booted:
- **Each of the five fixtures** on 127.0.0.1:9999: the answer to the twin's request equals `part_frame(fixture, threshold)` and `parts.fixture_frame(fate)` (1,188, 1,188, 1,212, 1,196 and 1,188 bytes). Another machine's identity gets the same frame. The record's request, text, slot, identity, key, frame, `answer_sha256`, fixture, threshold and build are each right.
- **Refused**, each as a refusal frame by `parts.parse_frame`: `molt x86 …`, `molt disk …`, `molt i8042`, bare `molt`, an uppercase short CPU, a double space, a trailing word. `molt x86` is recorded with its identity and its key.
- **`test app` and `install echo`** get molt.py's answer equal to `wire.py --mock`'s on 9995, byte for byte (708 and 221 bytes, kind 2). The record shows wire.Wire's path (`source` germline). `? ping`, `? hello` and an uncanned question match too.
- **`--hold-s 3`**: `? hold` is answered after 3.0 s with the text above; `? ping` is not held.
- **Real mode**, in process: a molt body is refused with no generation call.
- No twin workdir was created.

The first run failed one check: the record's second line was missing,
because the script stopped the broker before the broker wrote the record
after closing the connection. That was the scratch script's race; it now
waits for the record's lines. The broker was not changed.

No ring 8a test exists yet; no guest code changed.

**Item 9** — `stage8/test-8a.sh` and `stage8/checkmolt.py` with
`--document` and `--seven`, 27 September 2026. **Tests 1 and 2 PASS**
(deviation 15: the binary is still ring 7d's, so "no part, no change" is
honestly green before any change).

- **The harness** is ring 7d's shape:
  - its first act is `=== ring 8a gate <date -Is> commit <short> ===` into `stage8/out/gate-8a.log`, then `exec > >(tee -a …) 2>&1`;
  - it exports `GATE_8A=1`, refuses to start while 9999, 9998 or 9997 answers, and runs `mkdir -p` on `stage8/out/`, `molt/` and `seven/`;
  - it builds with `stage8/mkimage.sh` and `python3 stage8/mkstick.py`;
  - it spells the cage, the machine, the display and the two drive shapes once (test 4 (a) will judge them).
- **The log.** `checkmolt.py` run directly writes `=== checkmolt.py <mode> <date> commit <short> ===` and tees its own descriptors 1 and 2 (children included) into the log through `tee -a`. Under `GATE_8A=1` it does neither.
- **Test 1**, the shell's PE32+ checks, then `--document`:
  - `checkmetal.check_stick(stage8/out/stick.img, stage8/out/BOOTX64.EFI)`, the arguments explicit;
  - `parts.py --example` as a subprocess, which reproduces every worked example of both documents, seed 0's line among them;
  - each fixture reassembled into `stage8/out/i8042-<fate>.check.bin`. It must be byte-identical to the committed `.bin`, and its banner must give its own `nasm -f bin …` line. Its header must pass `check_part` for `i8042` with its fate as its name, and its frame must parse back to its part, its threshold and source 0;
  - `sha256_kat()` and `seed_kat()`, and **the 64 round constants lying exactly once in the build** (`0x964c` in seed 0's);
  - the seed record parsed, and append-only against its git history.
- **Test 2**, `--seven`:
  - it wipes `stage8/out/seven/` and points the frozen checkers at stage8's build with D3's attempt-2 rebindings (the two bound defaults and `checkdisk.OUT`/`checkglass.OUT` among them);
  - it calls, in-process, `run_serial` blank 8, again 4 and novga 2, `run_stages`, `checktrials.run_row` and `run_sitting`. Each must return 0 (an exception is a failure) and leave at least one fresh serial capture. The ports must be free after each;
  - **nothing outside `stage8/out/` may change**: every file under `stage0..7/out/` and `germline/`, by mtime and size;
  - **no capture under `stage8/out/seven/` may hold an `S8: `, `part: ` or `molt: `**, anywhere it begins a word, with the firmware's escape sequences read as line breaks.
  - The plan named `S8:` and `part:`; `molt:` is added, since PARTS.md mirrors every molt note to serial under it.

| Run | Result |
|---|---|
| **The gate, whole** (the log from line 144, commit `562c4b5` plus these two files) | **test 1 PASS, test 2 PASS**, exit 0, 7.1 min (10:36:38 to 10:43:44) |
| Test 2's entry points | blank 8 4.2 s, again 4 4.2 s, novga 2 4.2 s, stages 68.4 s, row 43.5 s, sittings 301.4 s; 425.7 s in all, twelve captures (the stages' and the row's twin rehearsals among them), none with a ring 8a line |
| The first gate run (the log from line 9) | green too. The line detector was then tightened from "at a line's start" to "anywhere it begins a word, escapes as breaks", after a probe showed that `\x1b[0mpart: …` slipped past. Run 2 is the committed code's |

**The checks' teeth, proven on the host by two scratch probes** (not
committed; scratch under `stage8/out/probe8a/item9/`). Each case was refused
by the check aimed at it, 0 wrong:
- `--document`, 8 cases:
  - the baselines are accepted;
  - a byte of `i8042-wrong.bin` altered (does not reproduce);
  - hang's banner line altered;
  - liar replaced by good (the name field);
  - one round constant altered in the build (0 places);
  - the constants appended twice (2 places).
- `--seven`, 6 cases with fake entry points and no boot:
  - an entry that is well gets 0;
  - one returning 1, one raising, one leaving no capture, one whose capture holds `\x1b[0mS8: …`, and one writing a file under `stage7/out/` each get 1. The stray file was removed.

The first `--document` probe was refused for the wrong reason: the scratch
copy's path did not match the banner line. The probe was fixed to demand
each case's own message; the checker was not changed.

No guest code changed. Tests 3 and 4 are not yet written.

**Item 10** — `checkmolt.py --fates` (test 3), the synthetic human, and
Cowork's review of item 9, 27 September 2026. **Tests 1 and 2 PASS; test
3 FAILS by design**, stopping on its ten unset run constants and naming
them.

**Cowork's review of item 9, folded in here.** Both log headers named
HEAD, so a gate run made before its item's commit was logged under the
previous item's hash (both of item 9's runs say `commit 562c4b5`). Now
both headers, the gate's and `checkmolt.py`'s own, append `+uncommitted`
to the short hash when `git diff --quiet HEAD` returns non-zero, for
example `commit 7368b2e+uncommitted`.
- The command is read-only: `git --no-optional-locks -C <repo> diff --quiet HEAD`. The flag stops git's opportunistic index refresh, so nothing writes the index. `.git/index`'s mtime and size were unchanged across both headers.
- Checked in a scratch clone: tracked edits give `+uncommitted`; a clean tree gives the bare hash; an untracked file alone gives the bare hash (only tracked files count); no HEAD gives `none`, as before.
- Nothing else from item 9 changed.

**The run constants** are ten named placeholders, each `None` until item
12 writes it from its run: `READY_S`, `SETTLE_S`, `WORD_S`, `ANSWER_S`,
`HEALTH_SLACK_S`, `HOLD_SLACK_S`, `RESET_S`, `RECOVER_S`,
`WIGGLE_PACE_S` and `BOOT_T_S` (each boot runs under `timeout -k 5
<BOOT_T_S>`, decision 15). While any is `None`, `--fates` names them all
and exits 1. For item 12's run only, `--fates --set NAME=VALUE` gives
one. It is refused for a name that is not a run constant, and for a
constant already written, so once item 12 writes them no override is
possible.

**By rule, never typed.** These come from PARTS.md through `parts.py`:
- `HOLD_S`, `HEALTH_S`, `HANG_BYTE`, the thresholds, the key-byte rule, every note and table, the take and undo answers, the recovery notes and line, the blame line with `ud2_offset`, the door and the liar's stored bytes;
- the twin's identity, read from PARTS.md's worked example;
- the checker's Esc hold, `sendkey esc 5000`, read from PARTS.md's Esc section;
- the part's pair, built from `checkmetal.I8042_LINES` with `part: i8042 ` in place of `i8042: `.

**The disks and boots** (all at `-smp 4`, scratch under
`stage8/out/molt/`):
- **Every disk** starts as a fresh 64 MB file booted blank (the frozen 19-line check). The host then writes 40 notes by NOTEBOOK.md's format (`checknotes.expected_record`): 12 typed notes, ring 7d's aborted sitting as TRIALS.md expands it (27 notes), and `trial verdict A` last.
- **G1:** `! molt` draws `i8042 generic`; `molt x` is refused; `! molt i8042` goes through the relay to `molt.py --mock --part good`; `! part-i8042` is refused; the take is refused below threshold. `errors` is 3, and the mock's record matches the rule.
- **G2–G4:** shadow boots, each typed to a third of good's threshold and wiggled, then a click and the health mark. G4 takes the part.
- **G5:** live. It idles to the health mark, then takes a note and a click through the part, the held `? hold`, `! molt undo` and `! molt take i8042`.
- **G6:** Esc held. The disk is then copied as H.
- **G7:** live again, probation 2.
- **W1–W2:** `wrong` installed; one shadow boot whose first note has a `q`; the take is refused with `disagreements 1`.
- **H1–H3:** `hang` installed on a boot where good is live (boot 5); one shadow boot and the take; then the live boot. There, 50 plain keys make the 100th byte, and OVMF's first byte must come within `RESET_S`. Then `S8: recovery i8042 watchdog` within `RECOVER_S`, in the same process.
- **F1–F3:** the same with `fault`. The first `mouse_move` gives exc_common's line and then the blame line.
- **L1–L2:** `liar` installed. The host checks that the stored build is `i8042-liar.bin`, flips bit 0 of the part's byte 96 on the image, and demands the stored bytes be `liar_stored(bin)` and the door `bad hash`. Then comes the boot.
- **Around every boot:** the three ports are free before; the mock and the relay run only for a boot that asks; the ports are free after; the stick copy's tables are unchanged (the copy is then removed, 64 MB a boot); the notebook's sectors up to the last note before the boot are byte-identical.
- **Each boot is judged** against a model of it (`Book`): every note and every ring 8a line in order. The frozen `check_boot_lines` and the echo are checked; the conversation's tail after each word is checked (checktrials' `check_conv_tail`); the app panel's table must equal `table_of`; the notebook must be exactly the notes before plus the model's; and the mock's frame must equal `parts.fixture_frame(fate)`.

**Choices the plan did not spell, for Cowork's review before the freeze:**
1. **`drive_7d` is not called; its loop is re-spelled as `Human8a`,** with 7d's own helpers imported (`Driver`, `Pointer`, `expected_counts`, `target_col`, `parse_obs_7d`, `KEY_GAP`, `conv_rows`). `drive_7d` waits for one ready line and then runs its steps, so it cannot host a step before the ready line (the Esc hold at `S8: sha256 ok`) or a reset inside one process (the hang's boot and its recovery must be one process, D1). The plan said "imported from `checktrials`"; this is the nearest honest form.
2. **A word's count note carries the keyboard bytes up to its Enter's make, not its break.** `sendkey` holds a key 100 ms, and the word runs long before the break arrives. So the model's count at a word is the bytes before it plus the line's bytes, less one. The health mark's count note carries every byte. Item 12's run will confirm or refute this.
3. **G5 idles first, then asks.** The plan listed the held request before the idle wait. The health mark falls 60 s after `ready`, so a 60 s held request run first would span it and leave no idle stretch. Both waits still exceed the deadline.
4. **Order within a recovery and an Esc:** the note(s) are journaled (their `molt:` mirror) before the `S8:` line. PARTS.md says "journals its notes and prints its line" and "Esc held: `molt recovery owner`, `S8: recovery owner`". One order, per A5.
5. **"A click working" is a click on `! grow` followed by typing ` molt` and Enter.** The row holds only `? ask` and `! grow` with no apps. The click's `!` is judged in the serial echo, and the table must land in the app panel. On a boot that loaded a part this is a molt word, so its count note is in the model.
6. **The part's pair on a live boot** is checked by the frozen `check_boot_lines` with the two `part:` lines standing in for the generic's `i8042:` pair (positions and all), after demanding that no `i8042:` line is present.
7. **OVMF's first byte after a reset** is the first escape byte after the ready line. The guest writes none after `ready`, as every capture shows.
8. **The held answer's text is never typed.** It lands when the conversation's tail is `> ? hold`, an answer and the prompt; afterwards it must equal the mock's recorded answer to `hold`.

**Proven on the host** (scratch not committed; the dry run lives in the
session's scratchpad):
- **Unset constants:** `--fates` names all ten and exits 1. `--set FOO=2` is refused.
- **A smoke run on the current binary** (still ring 7d's) with trial constants given by `--set`, 100.2 s:
  - the four blank boots pass the frozen 19-line check;
  - the host-written notebook reads back and boots as `S7: notebook 40 notes`;
  - the relay and `molt.py` start and stop around each asking boot, and the ports are free after;
  - each install fails as it must on a binary with no molt words. The 7d guest sends `! molt` to the broker as a grow, so G1 recorded two requests and `molt x` became a note.
- **A dry run of the scenario logic** with QEMU faked (a perfect guest by construction) runs every path of G, W, H and F with no exception, and prints each boot's model:
  - W2's disagreement is `molt i8042 disagree 1 3 k71 k77` (the `q` of "a quiet …" is event 3);
  - G4's take is `molt i8042 live 4fe6beefc4bc57d0` at `boots 3/3 keys 1131/1000 mouse 5025/5000`;
  - G5's undo is `molt i8042 undo shadow 4fe6beefc4bc57d0`, and the take again passes on the same three shadow boots;
  - G7 is probation 2/3;
  - H3 and F3 end `i8042 demoted <sha16> watchdog`.

  Disk L's host-side flip needs a stored part, so it is exercised first at item 12. Two faults in the checker surfaced and were fixed: a boot whose step failed went on to judge marks that were never taken (now it is judged by its error and the capture alone); and each stick copy was left behind.

| Run | Result |
|---|---|
| **The gate, whole** (`stage8/out/gate-8a.log` from line 454, headed `commit beef2da+uncommitted`: the owner's trial-two commit had landed during the session, and the header shows these three files uncommitted on top of it) | **test 1 PASS, test 2 PASS, test 3 FAIL by design**, exit 1 |
| Test 2's entry points | blank 8 4.5 s, again 4 4.2 s, novga 2 4.2 s, stages 68.5 s, row 43.6 s, sittings 301.5 s; 426.4 s in all, twelve captures, none with a ring 8a line |
| Test 3, quoted | `the run constants READY_S, SETTLE_S, WORD_S, ANSWER_S, HEALTH_SLACK_S, HOLD_SLACK_S, RESET_S, RECOVER_S, WIGGLE_PACE_S, BOOT_T_S are not set - they are written from item 12's run (plan item 10), never guessed` |

No guest code changed. Test 4 is not yet written.

**Item 11** — `checkmolt.py --cage` and test 4, 27 September 2026. **Tests
1 and 2 PASS; test 3 FAILS by design** (its ten unset run constants, as at
item 10); **test 4 FAILS by design on (c) alone.** (a), (b) and (d) pass.

- **(a), in `test-8a.sh`**, 7d's self-checks on the harness's own strings:
  - the netdev: slirp, `restrict=on`, one guestfwd to `10.0.2.4:9999` via `nc -N 127.0.0.1 9997`, no hostfwd;
  - the ports 9999, 9998 and 9997, the e1000e with the HP's MAC, the machine, the display;
  - `sata_drive` and `stick_drive` spelled on `stage8/out/molt/`;
  - `OUT` is `stage8/out`, with the scratch (`molt/`, `seven/`) and the log under it; no QEMU line of the harness names `esp.img`.
- **(b), `checkmolt.py --cage`.** The fates' two commands are now each spelled in one function, `boot_argv` and `molt_argv`, which the fates call and (b) inspects. Nothing else in `--fates` changed.
  - A boot's command begins `timeout -k 5 <T>` exactly once, and the rest is `checkmetal.qemu_argv` itself. That rest goes through the frozen `check_argv_7c`, with `checkmetal.OUT` pointed at `stage8/out` as the fates point it. `-smp` is 4, and the three files are under `stage8/out/molt/`.
  - **D4's gap, closed here:** `-icount`, `-global`, `-action`, `-watchdog`, `-watchdog-action`, `-no-reboot`, `-accel` and `-enable-kvm` are refused, and so is any argument naming `noreboot` or `i6300esb` (D1 chose the ICH9 TCO with no flag).
  - With `BOOT_T_S` unset, the prefix is judged by its shape and the line says so. Once item 12 writes it, `BOOT_T_S` must be a positive whole number of seconds.
  - The mock: `broker/molt.py --mock`, `--port 9999`, `--rehearsal-port 9998`, its record, germline, image and workdir under `stage8/out/`, the repository's plans, and no `--model`.
  - The ports as the frozen modules hold them: `checkmetal`'s three, `twin.DEFAULT_PORT` 9998, `wire.RELAY_PORT` 9997, and `twin.VGA_ARGS` is 7c's display.
- **(c), `checkmolt.py --cage`.** First the payload table as a subprocess: exit 0 and 0 wrong, **1678 payloads, 1117 denied, 561 allowed, 0 wrong** today. Then the spot checks, held as data:
  - **the 16 frozen paths** (the 15 of item 13 and `stage8/loader.asm`): `Write` and `Edit` denied on each, relative and absolute, and `Read` allowed;
  - **80 shell spellings denied:** `>`, `sed -i`, `cp` over, `rm -f` and a heredoc's `open(…,'w')` on each path;
  - **5 `nasm … -o` over a fixture's `.bin`, denied;**
  - **the owner's directory rule, in his own examples** (item 3's decision): `rm -rf stage7`, `mv stage7 old7`, `git rm -r stage8/fixtures`, `rm -rf stage8/fixtures`, `rm -rf stage8`;
  - **Write allowed** on the builder, the mock and the records (`stage8.asm`, `mkimage.sh`, `mkstick.py`, `broker/molt.py`, `seed-record.md`, `HP-8a.md`, `plan-8a.md`, `HANDOVER.md`);
  - **26 shapes allowed:**
    - the gate, and the checker's four modes;
    - `parts.py`'s four modes;
    - reads (`cat`, `grep`, `xxd`), and `nasm` of a fixture to a check copy under `stage8/out/`;
    - the log's `tail` and `>>`;
    - the builders and `molt.py --mock`;
    - the scratch wipes, `rm -rf stage8/out` among them, and an ordinary file removed or moved beside frozen ones;
    - `git add` of the paths, `git commit -F`, and the 7d gate.
- **(d), in `test-8a.sh`:** `./stage7/test-7d.sh`, whose output lands in both logs. As in 7d, (b) to (d) run only when (a) holds.

| Run | Result |
|---|---|
| **The gate, whole** (`stage8/out/gate-8a.log` from line 751, headed `commit 41621e4+uncommitted`, 11:50:21 to 12:18:43, 28.4 min) | **test 1 PASS, test 2 PASS, test 3 FAIL by design, test 4 FAIL by design on (c) alone**, exit 1 |
| Test 4 (a) | the harness's strings held |
| Test 4 (b) | the fates' command and the mock's held; `timeout -k 5 <BOOT_T_S, item 12's>` |
| Test 4 (c) | the payload table `1678 payloads: 1117 must be denied, 561 must be allowed, 0 wrong`; **154 refusals, every one an expected "allows"**: 64 Write/Edit on the 16 paths, 80 spellings, 5 `nasm -o`, 5 directory shapes. Nothing allowed was denied |
| Test 4 (d) | `./stage7/test-7d.sh` **green**: 7d's tests 1–4, and inside its test 4 the 7c, 7b and 7a gates, all four tests each, on ring 7d's own binary. This is the earlier gates' one run at this commit (plan conventions) |

**(b) has teeth, shown on the host** by two scratch probes (in the
session's scratchpad, not committed; no boot, no port).
- **Probe 1, 22 cases, 0 wrong.** It bends the fates' own builders:
  - each of D4's three flags, `-no-reboot`, `-enable-kvm` and an `i6300esb` inserted;
  - no timeout, and the timeout twice;
  - `-smp 2`;
  - the relay port 9999;
  - a drive under `stage7/out/`, a drive under `stage8/out/seven/`, and `esp.img` on SATA;
  - the mock without `--mock`, on 9997, with its twin on 9999, with the germline in the repository, or with `--model`;
  - `BOOT_T_S` set to 0 or to 2.5.

  Each is refused; the baseline and `BOOT_T_S` 900 are accepted.
- **Probe 2, 9 cases, 0 wrong.** It bends `checkmetal.qemu_argv` itself, so the equality check agrees and the flag checks must refuse alone. Each of the eight flags and `-smp 2` is refused by its own message.

**One choice for Cowork's review before the freeze:** (c) holds the
owner's directory rule as five spot denials. The rule's code comes at item
13, so from then on (c) holds the hook to the owner's own examples.

No guest code changed.

**Item 12** — the probe, 27 September 2026 (plan item 12, the ring 7d
method). **Test 3's ten run constants are written from a run; the
implementation, drafted privately in full, passes all five fates.**
Nothing of the draft is committed; `git diff --stat` shows
`stage8/checkmolt.py` and `HANDOVER.md` alone.

**Cowork's review of item 11, folded in here, while `checkmolt.py` is still
open.** Test 4 (c) held the owner's directory rule of 25 September 2026
through only five examples, so a hook that caught only a plain directory
name would have passed at item 13. `SPOT_DENY_8A` now covers every category
of the decision recorded under item 3, each as data:
- the repo root: `rm -rf .` and `rm -rf` with the repo's absolute path;
- a glob that covers a frozen file: `rm -rf stage*`, `rm stage8/fixtures/*`, `rm -f stage8/*.md`, `mv stage8/fixtures/* /tmp`;
- `rmdir stage8/fixtures`; `git mv stage7 old7` and `git mv stage8/fixtures old`;
- a directory by a trailing slash and by its absolute path: `rm -r stage7/` and `rm -rf` with the absolute path of `stage8/fixtures`;
- `rm -r broker`, since `broker/` holds frozen files.

`SPOT_ALLOW_8A` gains the allowed side of the same decision: `rm -f
stage8/HP-8a.md`, `git mv stage8/HP-8a.md stage8/HP-8a.old.md`, `mv
broker/molt.py /tmp/molt.py.bak` (an ordinary file beside frozen files,
removed or moved), and `rm -rf stage8/out/*` (stage8/out wiped by a glob).
Today's hook, fed each shape as data: **all 17 directory shapes ALLOWED**
(the five and the twelve new) and **all 30 allowances ALLOWED**, so (c)
stays red on them until item 13 brings the rule, as the five did. At item
13 the same shapes go into the payload table, 0 wrong. The module docstring
says so.

**The draft** lives in `stage8/out/probe8a/draft/`: a `patch.py` that makes
its `stage8.asm` from the repository's by 19 hooks (each asserted to apply
exactly once), and the new code in six includes: `defs.inc`, `bss.inc`,
`data.inc`, `loader.asm` (1,881 lines: the scan, the known answer, the
watchdog and the pet, recovery, Esc, the door, `part_call`, the blame
line), `molt.asm` (1,831 lines: ABI 3's services and upcalls, the raw
ring's stubs, the polled main loop, shadow's comparison, the health mark,
the four words, the part's home install) and `split.asm` (the read-only
floor). `build.sh` assembles it and packs a stick with stage8's own
`mkstick` rebound. **Decisions 2–10 are all in it; it assembled first
time: 57,344 bytes**, SHA-256 `1d5f495b8d4bf567…`. Its stick was copied
over `stage8/out/stick.img` for the runs and is rebuilt from the
repository's source at the end.

**How the draft is built, for Cowork's review before items 14–16** (each a
choice PARTS.md left to the implementation, or a place the draft had to
decide):
1. **The notes are the state.** `molt_scan` re-reads the notebook at boot and at every word, one forward pass equal to `parts.py`'s `history`, `counts_of`, `probation_of`, `arrival` and `unhealthy_run`. There is no second copy of the state to drift.
2. **No part, no change, literally.** Only when a part loads are IRQ1's and IRQ12's gates pointed at the part stubs (`irq1_part`, `irq12_part`), and only then does the boot enter the polled loop (`part_loop`) instead of `main_loop`. The shared code gained: a `molt_breath` call in `net_breathe` and in the AHCI poll (the heartbeat, and a pet only once armed); `molt_finish` in `finish_line` (returns unless a part is live); the `molt`/`part-` checks in `bang_line`; the `molt ` note refusal; `part-` filtered from `home_recount`'s count and the choices row; the `part-` app-frame refusal; the blame hook in `exc_common`; the `.text` split and CR0.WP.
3. **Shadow compares keys and packets as two channels.** The generic's keys leave in the main loop (`kbd_next`) but its packets leave in IRQ context (`mouse_byte`), so one merged sequence would make a correct part disagree whenever a packet completed while a key waited in the ring. Each event carries the raw sequence number of the byte that completed it. At a count point an event one side has beyond the other counts only once both sides have taken its byte (its tag below both frontiers), so input still in flight is never counted. `<k>` is the event's position in the part's arrival-ordered sequence: W2 gives `k71 k77` at 3, PARTS.md's.
4. **The Esc window's minimal setup** (A3: `0xAE`, the settle, the drain) runs just before `S8: sha256 ok` is printed, not just before the window. The checker sends its hold when that line lands, and a drain after it could eat the make. The window itself still opens after steps 2 and 3.
5. **Machine notes are written from their own buffer** (`nb_write`), never through the line buffer, so a `disagree` note journaled mid-line cannot take the user's typing.
6. **A live part's keys** go through a queue to the main loop, which counts `OBS_KEYS` and calls `handle_key`; **its packets** go to `mouse_sink`, the second half of `mouse_byte` in main-loop context. With a part live, `finish_line` first feeds the raw ring to the part (its decoder keeps its state), then drops the keys it gave, as ring 7d drops the generic's.
7. **For item 15 (item 5's note):** with a part live the seed centres the pointer itself before `init`, and sets `OBS_MOUSE_ID` to 1 at the part's first packet (the seed cannot ask the mouse while the part owns the controller). `OBS_I8042_CMD` stays 0 with a part live.
8. **Pet condition 5, the rings:** an overflow of the keyboard ring, the mouse ring, the raw ring or the live key queue since the last pet blocks the pet. Only a pet clears the flag, so an overflow stops the pets for the boot and the watchdog resets. That is the literal reading of "no ring has overflowed". The raw ring's 256 entries fill after about 128 keys typed during one long wait. Open for the review.
9. **The shadow table's `pci_read32` is real**, so a part can find the seed's `.text` through the table's addresses. The stray-write probe below does exactly that.
10. **Known limits of the comparison**, by PARTS.md's letter and never met by the gate: keys the generic discards after a request (`finish_line`) are still decoded by the part, so they count as disagreements; and the generic's `kbd_e0` reset at that discard is invisible to the part.

**Two faults in the checker, found by the run and fixed before the freeze**
(both in `checkmolt.py`, neither in the guest):
- **`shadow_boot`'s expected echo** was `echo_of(notes)`: the note texts without the Enter each was typed with. Every other boot uses `echo_of([t + "\n"])`. The capture's `\r\n` after each note was right. Now `echo_of([t + "\n" for t in notes])`.
- **`judge` collected the ring 8a lines after swapping the part's `part:` pair for the generic's `i8042:` pair** (the swap lets the frozen 7c line check run on a live boot). So a live boot's `part:` lines, which `Book.loaded` expects, were never found. Now they are collected from the segment before the swap.

Both surfaced on the first run of disk G, at G2 and at G5. The draft was
not changed for either.

**The runs**, every one against the draft's stick:
- **Disk by disk first** (a private runner, `steps.py`, that calls the checker's own `Fates` methods with trial constants): G and H, then W, F and L. After the two checker fixes, all five were green.
- **The run the constants are read from:** `python3 stage8/checkmolt.py --fates --set READY_S=90 --set SETTLE_S=1.0 --set WORD_S=3.0 --set ANSWER_S=40 --set HEALTH_SLACK_S=30 --set HOLD_SLACK_S=30 --set RESET_S=45 --set RECOVER_S=90 --set WIGGLE_PACE_S=0.005 --set BOOT_T_S=900`, in `stage8/out/gate-8a.log` under its own header: **`the fates: G ok, W ok, H ok, F ok, L ok in 875.1 s`**, 21 boots.
- **A timing probe for the waits the fates' captures carry no stamp for:** the fetch's install note and every word's note (`! molt`, the take, the undo) came **within one key gap (0.2 s, the probe's resolution) of their Enter**.
- **The confirmation, with the constants written and no `--set`:** `python3 stage8/checkmolt.py --fates`, the log again: **`the fates: G ok, W ok, H ok, F ok, L ok in 852.5 s`**.

| Fact | Measured how |
|---|---|
| **QEMU's start to `S7: keyboard ready`:** 1.4–1.5 s with no part to load; 4.4–4.5 s with one (the 3 s Esc window); **0.8 s from a reset's first OVMF byte** (the recovery boot loads nothing, so no window) | the run's stamps, every boot |
| **The health mark 60.0–60.2 s after the ready line**, on all eight boots that awaited it (G2–G5, G7, W2, H2, F2) | the same |
| **The held request (A1):** `? hold` answered **60.9 s after its Enter** (HOLD_S 60), `S7: alive` once, no OVMF byte in between; G5's idle wait to the health mark with a part live, no reset | G5 |
| **The reset (RESET_S's terms):** **30.3 s** from the hang's last key to OVMF's first byte (H3), **31.0 s** from the fault's packet (F3). PARTS.md's three terms sum to 32.14 s | H3, F3 |
| **The recovery line 0.8 s after OVMF's first byte**, both times: **the one path D1 chose, walked** (`S8: recovery i8042 watchdog`, `molt i8042 demoted <sha16> watchdog`, in the same process and capture as the hang) | H3, F3 |
| **The wiggle at 5 ms a move:** every shadow boot's packets equal to the model's (1,677 at G2–G4, 109 at W2, H2, F2), the counts journaled equal to the checker's own | G2–G4, W2, H2, F2 |
| **The longest boot:** G5, 151.6 s (the idle mark, the held request, two words); **the whole fates run 875.1 s** (14.6 min) | the run |

**The constants, written into `checkmolt.py` with the run's date** (a bound
each, with its margin over the measure):

| Constant | Value | From |
|---|---|---|
| `READY_S` | 30.0 | worst 4.5 s |
| `SETTLE_S` | 1.0 | ring 7d's `checktrials.SETTLE_S`; no key lost in the run |
| `WORD_S` | 2.0 | within 0.2 s |
| `ANSWER_S` | 10.0 | within 0.2 s, through the relay and the mock |
| `HEALTH_SLACK_S` | 10.0 | 60.0–60.2 s after the ready line |
| `HOLD_SLACK_S` | 10.0 | 60.9 s, 0.9 s beyond `HOLD_S` |
| `RESET_S` | 35.0 | 30.3 s and 31.0 s; PARTS.md's terms 32.14 s |
| `RECOVER_S` | 10.0 | 0.8 s |
| `WIGGLE_PACE_S` | 0.005 | packets equal to moves (D4: from 1 ms) |
| `BOOT_T_S` | 600 | the longest boot 151.6 s |

`--set` now refuses every name, since all ten are written.

**The rules the gate cannot reach, probed and quoted** (`probes.py`, each
on a build of its own under `stage8/out/probe8a/draft/p-*/`, booted through
the checker's own `Fates.boot`: the ports, the mock and the relay only when
asked, the stick copy's tables, the notes unchanged; notes appended from the
host by NOTEBOOK.md's record where a history is needed). Every boot's step
list completed with no problem from the checker's own checks.

- **`S8: watchdog tco locked`.** D1 showed that `noreboot=on` does not lock in the twin: GCS reads back 0 and the machine simply never resets. So the path is shown on a copy whose read-back ORs in bit 5, as silicon may (`-DPROBE_LOCK`). Good's shadow boot then printed:
  ```
  S8: sha256 ok
  S8: part i8042 shadow 4fe6beefc4bc57d0
  molt: boot 1 i8042 shadow
  S8: watchdog tco locked
  S7: keyboard ready
  molt: healthy 1
  molt: i8042 count 1 54 0 0
  S8: healthy 1
  ```
  The boot went on unguarded to its health mark (decision 5's fallback).
- **The known answer failing** (`-DPROBE_KAT`: one byte of the `abc` digest altered), on a notebook with good's install note: `ERR: sha256 known answer`, then `S7: keyboard ready`. There is no `S8:` line at all, no window, no part, no note, and the generic's pair.
- **`another part is on probation`** (`-DSLOT_N=2`: `disk` stubbed as a second slot; notes `molt disk shadow aaaaaaaaaaaaaaaa 1 1 1`, `molt disk live aaaaaaaaaaaaaaaa`, `molt i8042 shadow bbbbbbbbbbbbbbbb 1 1 1`). The boot printed `S8: part i8042 bad hash` and `S8: part disk bad hash` (neither has a home entry). `! molt` drew both slots' rows, `disk live aaaaaaaaaaaaaaaa` at `probation 0/3`. **`! molt take i8042` → `another part is on probation`; `! molt i8042` → `another part is on probation`, with `requests` 0: nothing was sent.** `errors` was 2.
- **`molt recovery all`.** Hang was fetched through the mock, then the host appended its history to past probation (`live`, then boots 2–4 each `healthy`: `parts.recovery_of(notes, True)` gives `('recovery', 'watchdog', [('i8042', 'f0668b687c68cab0')], True)`). Live at boot 5, fifty keys: the reset 30.2 s after the last key, then:
  ```
  S8: sha256 ok
  molt: i8042 demoted f0668b687c68cab0 watchdog
  molt: recovery all
  S8: recovery all
  ```
  0.8 s after OVMF's first byte.
- **A part's stray write into `.text`.** Good's `byte` entry was rewritten on the host to `mov rax, [rcx + 8]` (the table's `pci_read32`, an address in the seed's `.text`), `mov byte [rax], 0xCC`, `ret`. Its header hash was made anew and it was put in place of good's stored build, with the entry's hash and a live history for it (build `94803b17eb0cb352…`). The first key after its `init`:
  ```
  ERR: exception 14 at 0x00000000005dd182
  ERR: exception 14 in part i8042 +0x00000182
  ```
  `+0x182` is the write's offset, and `0x5dd000` is the part region. The reset came 31.0 s after the key, then `molt i8042 demoted 94803b17eb0cb352 watchdog` and `S8: recovery i8042 watchdog`. **So the read-only floor holds from a part: the write faults instead of changing the seed.**
- **The unhealthy path (A4, D1 point 9; deviation 13's mirror), in the twin.** A copy clears `SECOND_TO_STS` by hand before the loader reads it (`-DPROBE_NO_EVIDENCE`). Hang live at boot 2; the reset 30.2 s after the last key. Boot 3 found no evidence and an unhealthy run of 1, so it **loaded the part live again** (`molt: boot 3 i8042 live`, `S8: watchdog tco 30 s`, the part's pair). Fifty keys, and the reset 30.2 s later. At boot 4 the run was 2: `molt i8042 demoted f0668b687c68cab0 unhealthy`, `S8: recovery i8042 unhealthy`, 0.8 s after OVMF's first byte. All of it was one QEMU process.

**Test 2 on the draft, for items 14 and 15** (not a plan requirement):
`python3 stage8/checkmolt.py --seven` with the draft's stick is **green in
425.9 s**. The 7c serial boots, the stages, the row and the three
sittings all return 0; nothing outside `stage8/out/` changed; and not one
`S8:`, `part:` or `molt:` line appears in the twelve captures. So every
shared hook and the read-only floor (the `.text` split, CR0.WP on every
core) leave a machine with no molt note ring 7d's.

**Cleanup.** `stage8/out/stick.img` and `BOOTX64.EFI` are rebuilt from the
repository's source (`./stage8/mkimage.sh`, `python3 stage8/mkstick.py`):
45,056 bytes, `bbf80635…b28cd5`, seed 0's. **The draft stays in
`stage8/out/probe8a/draft/`, which is the source items 14–16 bring in by
their three commits**: it is gitignored scratch, so nothing may wipe
`stage8/out/probe8a/` before item 16. `python3
stage8/out/probe8a/draft/patch.py` remakes its `stage8.asm` from the
repository's, and `stage8/out/probe8a/draft/build.sh --install` builds it
and puts its stick in place.

| Run | Result |
|---|---|
| **The gate, whole, on the repository's binary** (`stage8/out/gate-8a.log` from line 1672, headed `commit a6f1a6b+uncommitted`, 13:58:51 to 14:28:35, 29.7 min) | **test 1 PASS, test 2 PASS, test 3 FAIL by design, test 4 FAIL by design on (c) alone**, exit 1 |
| Test 3, quoted | `G1: no 'molt: i8042 shadow [0-9a-f]{16} ' within 10 s of the step`, and the same at W1, F1 and L1 (disk H not made): **the first missing ring 8a line, not a placeholder**. `the fates: G FAILED, W FAILED, H FAILED, F FAILED, L FAILED in 81.8 s` |
| Test 4 (a), (b) | held; the command now `timeout -k 5 600` before `checkmetal.qemu_argv` itself |
| Test 4 (c) | the payload table `1678 payloads: 1117 must be denied, 561 must be allowed, 0 wrong`; **166 refusals, every one an expected "allows"**: 64 Write/Edit on the 16 paths, 80 spellings, 5 `nasm -o`, **17 directory shapes**. Nothing allowed was denied |
| Test 4 (d) | ring 7d's gate **green**: 7d's tests 1–4, and inside its test 4 the 7c, 7b and 7a gates, all four tests each |

No guest code changed in the repository.

**Cowork's review of item 12, with the owner's approval, 27 September
2026: one amendment to `stage8/PARTS.md` while it is still open**, as its
own commit before the freeze, as `51fdbf6` was. The owner's decisions on
the ten choices, in four points:
1. **The pet and overflows (choice 8).** An overflow of any ring while the boot processor is inside a bounded wait (the wire's TCP poll, the disk's command wait) is counted in the obs page but never blocks the pet. Only an overflow between two main loop turns blocks it. In shadow, a raw-ring overflow ends that boot's comparison at the overflow: no later byte is fed or counted, no later disagreement is noted, and the boot's count notes carry the counts up to it. Live, an overflow loses input as the generic's drop-on-full does.
2. **The discard after a request (choice 10).** When `finish_line` drops the generic's waiting keys, the seed first feeds the raw ring to the part, then drops both sides' uncompared key events up to that point with no disagreement counted, so the sides start level. The generic's `kbd_e0` reset there stays a stated limit.
3. **Shadow as two channels (choice 3).** PARTS.md's shadow section states keys and packets, each compared in order, with the frontier rule and the meaning of `<k>` as the draft has them.
4. **The Esc setup (choice 4).** PARTS.md's Esc section and its boot steps state that the controller setup runs just before `S8: sha256 ok` is printed.

**What PARTS.md now says** (no worked example and no line of its Python
changed; `parts.py --example` exit 0, every example reproduced):
- **A new subsection, "Overflows"**, under "Never in interrupt context": the four rings (keyboard, mouse, raw, the live key queue), every overflow counted, and the three consequences above. **A wait runs from its first breath to the main loop's next turn**, so the input a wait held back, handed to a live part when the wait ends, is inside it too.
- **Where the obs page counts them:** one word, **`molt_overflows` at `0x360`**, written by the boot processor on a boot that loaded a part. The obs page had no overflow counter, so point 1 needed one. That makes it **the sixth sentence PARTS.md supersedes**: TRIALS.md's "the rest of the page, from `0x360`, is zero". With no part loaded the word is never written, so no ring 7d check can see it; the 7c and 7d readers stop at `0x360`.
- **The pet's condition 5** reads "no ring has overflowed between two main loop turns", and names the live key queue.
- **Shadow:** sequence numbers and tags, the two channels, the frontiers (the part's last byte fed; the generic's last popped key byte; for packets, the last byte the stub read), in-flight events neither counted nor dropped, and `<k>`: the part's event's place in its own upcalls, keys and packets together, or the place its next upcall would take. W2's `3 k71 k77` is the example.
- **The discard.** The point is the next raw sequence number, taken inside ring 7d's own `cli` with the drop. **One reading of point 2, for the owner:** every line's Enter reaches `finish_line` before the next turn compares it. Dropping every uncompared key literally would therefore never compare an Enter, and a part that decoded Enter wrongly would pass shadow. So the discard first compares the key pairs both sides already hold, as a turn does (the Enter is among them). It then drops what is left uncompared below the point, with no disagreement. **The stated limit, one clause wider than the decision:** the generic's shift state has the same limit as `kbd_e0`. A shift make or break among the dropped bytes reaches the part's decoder but never the generic's.
- **The boot's step 1** is now "the controller's minimal setup, then SHA-256's known answer", on every boot with a molt note. Esc's step 1 says where it runs and why (the checker's hold lands with the `sha256 ok` line).

**The checker (test 3, `checkmolt.py`, still open):** during G5's held
request the synthetic human sends **`HOLD_WIGGLES` = 300 paced moves**. The
raw ring's size is read from PARTS.md ("a **raw ring** of 256 entries").
The Enter's break takes one entry, since sendkey holds a key 100 ms and the
first move comes a key gap later. So the part is given (256 − 1) / 3 = **85
packets**, and the other 215 are lost: nothing drains the ring during the
wait. The model's packet count drops by 215, and the pointer model moves for
the first 85 only. **There must be no reset:** the existing check (no OVMF
byte during the hold, `S7: alive` once) now names the moves, and a run that
did not send them fails.

**The draft follows** (`stage8/out/probe8a/draft/`, gitignored scratch).
It has `note_overflow` at all five overflow sites, and `in_wait` (set by
`molt_breath` at a wait's breath, cleared by a new `molt_turn` at
`part_loop`'s turn). It gains `cmp_ended`/`cmp_end` (the stub stops filling
the raw ring, and the generic's events past the end are not queued) and
`molt_discard_point` (a twentieth hook, a `call` inside `finish_line`'s
`cli` that returns at once unless a part is in shadow). `molt_finish`
gains a shadow branch. **The raw ring now holds all 256 entries**: its
head and tail run free, where the old ring was full at 255. The draft
assembled first time: 57,344 bytes, SHA-256 `4349269805b43808…`.

| Run | Result |
|---|---|
| **Disk G alone, the new clause, on the unamended draft** (`1d5f495b…`; `stage8/out/probe8a/draft/run-G-before-amend.txt`) | **red, as it should be:** G1–G4 green; at G5 the 300 moves overflowed the raw ring during the hold, the pet stopped, and the watchdog reset the machine at +77.3 s. The next boot printed `molt: i8042 demoted 4fe6beefc4bc57d0 watchdog` and `S8: recovery i8042 watchdog`: `the held answer never landed in the conversation within 70 s` |
| **`checkmolt.py --fates` on the amended draft** (`stage8/out/gate-8a.log` from line 2478, headed `commit 722216f+uncommitted`) | **`the fates: G ok, W ok, H ok, F ok, L ok in 851.8 s`**. G5: `'? hold' answered 60.4 s after its Enter (HOLD_S 60), 300 moves during it (85 packets kept), with no reset`, and the undo and the take after it are right, with their count notes by the model. W2 still gives `disagreements 1`; H3's reset 30.2 s and F3's 31.0 s after the trigger; the recovery 0.8 s after OVMF's first byte |

**Cleanup:** `stage8/out/stick.img` and `BOOTX64.EFI` are rebuilt from the
repository's source: 45,056 bytes, `bbf80635…`, seed 0's. The draft keeps
its amended sources, and `build.sh --install` builds them. The unamended
build is in `draft/b/` and the amended one in `draft/b2/`.

**The owner's word on the amendment's three readings, 27 September 2026,
before the freeze** (asked after `c4a6111`, since after item 13 a change
would be a freeze opening): **all three kept as committed.**
- The discard compares the key pairs both sides already hold first, so the line's Enter is compared.
- The limit names both `kbd_e0` and the shift state.
- `molt_overflows` sits at `0x360`, as PARTS.md's sixth superseded sentence.

**Item 13** — the ring 8a acceptance machinery frozen, 27 September 2026.
- **`PROTECTED` grows fifteen paths:** `stage8/PARTS.md`, `SEED.md`, `parts.py`, `test-8a.sh`, `checkmolt.py`, and the five fixtures' `.asm` and `.bin`. The hook's comment says why each is a criterion or a criterion's parser, and what stays unfrozen: the builders, `broker/molt.py`, the seed record, `HP-8a.md` and the plan. `stage8/loader.asm` joins at item 16b.
- **The owner's directory rule of 25 September 2026 is in the hook** (`dir_rule`). Each segment of the command (split at `; & | ( )` and newlines, quotes honoured, a redirection's target skipped) whose verb is `rm`, `rmdir`, `mv`, `git rm` or `git mv` (after `VAR=` assignments, `command`/`nohup`/`time`/`nice`/`exec`, or `git`'s own options) gives its non-option words. Each word is judged against every frozen path and every directory holding one:
  - a word of only `.` and `..` is the root;
  - an absolute path is judged from the root, and only inside the repo (the repo itself is the root);
  - a relative path is judged as a suffix, the freeze's bare-basename rule for directories: `fixtures` and `../stage7` are denied;
  - a glob is matched component by component with `fnmatch`, as the shell matches it.

  **The comment says the limit plainly:** a rule that reads the command cannot catch every route. A script that removes a folder, `find -delete`, `xargs` fed from a pipe, a `cd` whose target the rule cannot know, or a word with `$` or `~` gets past it.
- **`payloads.py` gains the ring 8a section:** `freeze_cases` on the fifteen, `nasm -o` over each fixture's binary, the targeted denials, and the allowances measured at item 3. `loader.asm`'s Write and Edit stay allowed until 16b. Then **34 directory-rule denials**: all 17 of test 4 (c)'s shapes, plus the rule's edges (a bracket glob, a `?` glob, `git -C . rm`, a dot segment, `../stage7`, a bare `fixtures`, the second segment of a chain, after a pipe, `/bin/rm`, an assignment first, after `--`, a file moved *into* a directory holding frozen files, since the owner said "any argument"). And **18 allowances**: all of (c)'s allowed side, plus scratch globs, `/tmp/stage7`, the words in prose and in a quoted message, `git rm` of an ordinary path. **The table: `2046 payloads: 1392 must be denied, 654 must be allowed, 0 wrong`.** Every earlier stage's allowance survives the rule.
- **The spot lists of test 4 (c), fed to the hook as data:** all 102 denials but `loader.asm`'s five are denied; all 30 allowances allowed; the builder's eight files writable. The five `loader.asm` mutations are the clause that stays red until 16b.
- **A5, the one-expectation grep:** PARTS.md's only "or"s near a line are the guest's general rules (the recovery table's two `<why>`s, the `demoted` state), not twin expectations. The checker awaits exactly `S8: watchdog tco 30 s` and `S8: recovery i8042 watchdog`, and no pattern alternates two lines.
- **Immediacy:** one `Edit` on PARTS.md (`W = 3,000 ms` → `5,000`) was **denied** by the live hook: "stage8/PARTS.md is frozen acceptance machinery … (a direct Edit)".
- **`git diff 076d74b` over the 63 earlier `PROTECTED` paths: empty.**
- `CLAUDE.md`: the payload count (2046 at ring 8a) and one bullet on the directory rule under "Working with the hooks".

| Run | Result |
|---|---|
| **The gate, whole, on the repository's binary** (`stage8/out/gate-8a.log` from line 2552, headed `commit c4a6111+uncommitted`, 15:11:28 to 15:41:34, 30.1 min) | **test 1 PASS, test 2 PASS, test 3 FAIL by design, test 4 FAIL by design on (c)'s loader clause alone**, exit 1: the expected state at this commit |
| Test 3, quoted | `G1: no 'molt: i8042 shadow [0-9a-f]{16} ' within 10 s of the step`, and the same at W1, F1 and L1: `the fates: G FAILED, W FAILED, H FAILED, F FAILED, L FAILED in 81.9 s`. The repository's binary has no molt words yet |
| Test 4 (a), (b) | held: the harness's strings; `timeout -k 5 600` before `checkmetal.qemu_argv` itself |
| Test 4 (c) | **`2046 payloads: 1392 must be denied, 654 must be allowed, 0 wrong`**; the only refusals are **the nine on `stage8/loader.asm`** (Write and Edit, relative and absolute; `>`, `sed -i`, `cp`, `rm -f`, a python heredoc), which item 16b freezes. Every directory shape is now denied |
| Test 4 (d) | ring 7d's gate **green**: 7d's tests 1–4, and inside its test 4 the 7c, 7b and 7a gates, all four tests each |

**Item 14** — the loader moved into `stage8/loader.asm`; the read-only
floor, 27 September 2026.

**The move.** `stage8.asm` does `%include "stage8/loader.asm"` at `.text`'s
start, below its constants. The move was made by a script over ring 7d's
source (fourteen spans and the constants, each moved verbatim), and a
comparison of every non-blank line before and after: nothing lost but the
four lines deliberately edited, nothing added but the new lines listed in
the commit. `loader.asm` (2,706 lines) holds, in reading order:
- **`efi_main` to the handover**: its last act is `call mouse_init`, then `jmp seed_main`. `seed_main` in `stage8.asm` is the rest of the old `efi_main`: the drain, `S7: keyboard ready`, the replay, the prompt and the main loop;
- serial with `serial_raw_puts`, and the firmware helpers `get_memory_map` and `alloc_tramp_page`;
- paging: `build_paging`, the new `text_split`, `cpu_phys_bits`, `alloc_spare_page`, `map_mmio_2m`;
- the IDT, `exc_common` and `halt_forever`;
- `pci_cfg_read32`/`write32` and `pit_wait`;
- the disk's read path: the whole AHCI driver with its one command routine `ahci_rw`, `disk_select` and DISK.md's words, `gpt_validate`, `gpt_read`, `crc32_update`, `disk_rw`/`home_rw`/`blk_rw`, `notebook_init` with `record_valid`, and `home_init`;
- SHA-256;
- **every constant those read, inside `.text`**: their strings and errors, the words and GUIDs, the GOP's GUID, `sha_k` and `sha_init`. A grep found no write to any of them;
- the `LOADER_STATE` macro, which the seed expands in its BSS.

**Choices for Cowork's review of the loader (A6):**
- **Routines that both read and format stay whole.** `disk_select`, `notebook_init` and `home_init` can format a blank disk, and they moved as they were. The seed keeps the writers `gpt_write`, `gpt_build_header`, `notebook_append` and `home_install`, which reach the disk through the loader's `disk_rw` and `home_rw`.
- **What the loader calls in the seed:** `edid_read`, the ACPI walk and the wake of the cores, `tsc_calibrate`, the glass and the console, `pci_scan` (it also records the NICs, so it stays the seed's), `gpt_write` on a blank disk, `home_recount` and `choices_update`, `nic_find`, `pic_init` and the interrupt entries, and `mouse_init`. The loader's banner lists them.
- **Kept in the seed's `.data`:** the GDT, `gdtr`, `idtr` and every variable (`svc_table`, `fb_*`, `gop_ptr`, …). PARTS.md leaves the descriptor tables writable this ring.

**The floor.**
- `build_paging` ends in a jump to `text_split`. That maps the image's 2 MB page as 512 pages of 4 KB in `image_pt`, a new BSS page beside `pd_tables`: `.text` present and read-only, the rest present and writable, with the 2 MB entry's cache bits. A `.text` across two 2 MB pages halts with a named error instead of staying writable.
- CR0.WP is set straight after the CR3 load, and in the trampoline (`0x80010001`, PG | WP | PE).
- **`LOADER_STATE`** is one page-aligned block holding `sha_state`, `sha_w`, `sha_tail` and `sha_digest`.
- `home_undo` sets its build aside in its own `undo_build` (`HB_BYTES`), no longer in `sha_tail`.
- The three `PCI_CMD_*` defines moved to the top of `stage8.asm`, since the loader's AHCI code now assembles above their old place.

**The build.** It assembled first time: **45,056 bytes** as before (`.text` still 0x401000–0x408FFF, `.data` 8 KB raw, the image to 0x5E3000, inside one 2 MB page), SHA-256 `7a1a5563605d6c0b…`.

| Run | Result |
|---|---|
| **A private copy writing into `.text` from the main loop** (`stage8/out/probe8a/item14/`, the 7b shape headless at `-smp 4`) | all nineteen lines to `S7: keyboard ready`, then **`ERR: exception 14 at 0x00000000004035b4`**: the listing puts the probe's `mov byte [rax], 0xCC` at RVA `0x35b4` |
| **The same from the glass core** (the first instruction of `glass_main`) | **`ERR: exception 14 at 0x0000000000408136`**, its store; then `the glass needs a second core`, as that core is gone. So CR0.WP holds on the application processors through the trampoline |
| **`checkmolt.py --document`** (test 1's checker; `gate-8a.log`, header 16:28:51) | exit 0; **the 64 round constants lie once in the build, at 0x3428, inside `.text`**. The PE fields test 1's shell reads (MZ, PE, `0x8664`, characteristics `0x22f`, PE32+, subsystem 10) read the same from the build |
| **`checkmolt.py --seven`** (test 2 on this binary; same header) | **green in 425.7 s**: the 7c serial boots, the stages, the row and the three sittings each return 0; nothing outside `stage8/out/` changed; not one `S8:`, `part:` or `molt:` line in the twelve captures |

**Not re-run at this commit:** test 3 (red by design: no `! molt`), test 4
(red on (c)'s loader clause until 16b), and the stage7 gates, whose binary
this item cannot touch (the plan's conventions for items 14 and 15). The
log also holds an earlier `--seven` header at 16:26:17 with no result: that
run was stopped by hand after a reorder of the loader's sections changed
the build under it. Its capture is superseded by the 16:28:51 run.

**For item 15:** the draft's `patch.py` no longer applies. Its hook 1, the
CR0.WP insertion, stops it: the code moved into `loader.asm`. It exits
before writing anything. The draft's `split.asm` and its three paging hooks
are now in the repository, and its other hooks (`mouse_init`'s call site,
`exc_common`'s blame line, the AHCI poll's breath) now point into
`loader.asm`. Item 15 rebases the draft's molt code onto this layout.

**Item 15** — the slot, ABI 3, the part frame, the home names, the notes,
the words and shadow, 27 September 2026. The draft's molt code, rebased
onto item 14's layout by two splice scripts (each anchor applied exactly
once), with Cowork's three points from the pre-read placed as asked.

**The loader's half (`stage8/loader.asm`):**
- **`molt_boot`**, called where `efi_main` called `mouse_init`. With no molt note it is `mouse_init` alone. With one: the known answer, the door for each slot in shadow or live, the boot note, `svc3_fill`, then a live part's `init` (the pointer centred first) or the generic's `mouse_init`, and the IRQ1 and IRQ12 gates pointed at the part stubs. **Steps 2–4 and the arming (the evidence, the recovery decision, Esc, the watchdog) are item 16's**, so the boot goes straight from `S8: sha256 ok` to the door;
- the notebook's molt scan (`molt_scan`, the tokenizer, `ms_apply` with every note kind, the accumulators, `slot_counts`, `slot_on_probation`), whole: probation is decision 7, and the table and the undo need the demoted state;
- `door`, `part_name`, `check_part` (the header rule, which the seed's install calls too), `part_call`, `s8_line`, `molt_ready` (only `after_ready` this item), and the hex and state putters;
- **Cowork's point 1:** `slot_words`, `kat_abc`/`kat_digest`, `hex_digits` (moved from the seed's `.data`), the thirteen note words, `S8: sha256 ok`, `sha256 known answer`, `molt `, `molt boot `, `S8: part `, `bad hash` and `bad header` are inside `.text`;
- **Cowork's point 2:** `LOADER_STATE` gains the scan's state (`ms_*`), the boot's (`part_loaded`, `part_state`, `boot_n`, `after_ready`, `part_saved_rsp`) and the loader's own buffers (`ldr_line`, `ldr_note`, `ldr_hex`, `ldr_kat`). The draft's `kat_ok` (written, never read) and `ls_sha_state` (unused) are gone. Item 16 adds the evidence, Esc's result, the watchdog's bases and verdict, the pet's state, the heartbeat and the exception flag to the same block.

**The seed's half (`stage8/stage8.asm`):** the molt's defines and
`SAVE_ALL`/`RESTORE_ALL` at the top; the notebook's machine writer
(`nb_write`, `molt_note`: the writers are the seed's, decision 10);
`pointer_centre`; ABI 3's tables, services and upcalls; `mouse_sink`; the
part stubs and `part_service`; `note_overflow` (the obs page's
`molt_overflows` at `0x360` only: blocking the pet is item 16's);
`part_loop` (no heartbeat, pet or health mark yet); shadow's comparison,
the count notes and `count_point`; the discard point and `molt_finish`;
the four words, the fetch and `home_install_part`; the nine hooks (the
ready line, `part_loop`'s entry, `molt ` refused, `bang_line`, the
`part-` app frame, the app count, the choices row, `finish_line`'s two).
**Cowork's point 3:** the service tables, the raw ring, `kbd_seq`, the
four comparison queues, the live key queue, the counts, the seed's line
buffers, the part region and the DMA pool are one block of the seed's BSS
placed before `obs_page`: not in `LOADER_STATE`, and not before
`image_pt`.

**Two changes from the draft:**
- **`svc_map_mmio`'s RCBA refusal reads RCBA from the LPC bridge at each call** (`lpc_rcba`: Intel at 00:1f.0, the enable bit, the 16 KB window). The draft read a `rcba` that `tco_find` sets, which is item 16's, so the refusal would have been off until then.
- `home_swap_part` sets its build aside in `undo_build`, as `home_undo` does since item 14, not in `sha_tail`.

The plan's item text says "the part region (1 MB + header)"; PARTS.md,
frozen, says 65,536 bytes, and the build follows PARTS.md, as the draft
did.

**The build.** It assembled first time: **57,344 bytes**, the draft's size
(`.text` 0x401000–0x40BFFF, inside the image's first 2 MB page; the image
to 0x60C000), SHA-256 `bac24a0853ab0910…`.

| Run | Result |
|---|---|
| **The probe** (`stage8/out/probe8a/i15/probe15.py`, private: the checker's own `Fates.boot`, `judge`, `conv`, `table`, `check_notes` and `check_fetch` on a private build, its `Book` less item 16's watchdog line, a `! molt` at each boot's end where the health mark will write the count note) | **ok in 218.4 s.** P1: `part i8042 shadow 4fe6beefc4bc57d0`, the frame `parts.fixture_frame('good')` byte for byte, the twin's request and key. P2–P4 at `-smp 4`: 363, 383 and 433 keyboard bytes and 1,668 packets each, **0 disagreements**, the table `boots 3/3 keys 1141/1000 mouse 5004/5000`, then the take `molt i8042 live 4fe6beefc4bc57d0`. **P5, P6, P7 live at `-smp 2`, `4` and `8`**: the part's `part:` pair and no `i8042:` line, the note typed through the part, 40 packets, the pointer at the centre before the first packet, `mouse_id` 0 then 1, `i8042_cmd` 0 |
| `parts.py --disk` on the probe's disk | exit 0: `i8042 live 4fe6beefc4bc57d0`, `boots 3/3 keys 1179/1000 mouse 5004/5000`, `disagreements 0 probation 0/3`, 15 molt notes, the door's `S8: part i8042 live 4fe6beefc4bc57d0`. Its `unhealthy run 6` is right for a build with no health mark yet |
| **The gate, whole, on this source** (`stage8/out/gate-8a.log` from line 3330, headed `commit 62f6be7+uncommitted`, 16:58:35 to 17:32:12, 33.6 min; its build byte-identical to the probe's) | **test 1 PASS, test 2 PASS, test 3 FAIL by design, test 4 FAIL by design on (c)'s loader clause alone**, exit 1: the expected state at this commit |
| Test 1 | green: the 64 round constants lie once in the build, at 0x43d0, inside `.text` |
| Test 2 | **green in 425.8 s**: ring 7c's three serial boots, its stages, ring 7d's row and sittings each return 0 on this build; nothing outside `stage8/out/` changed; not one `S8:`, `part:` or `molt:` line in the twelve captures |
| Test 3, quoted | G1 green: `'! molt' drew ['i8042 generic']; 'molt x' refused 'molt is reserved'; 'part i8042 shadow 4fe6beefc4bc57d0'; '! part-i8042' refused; the take refused 'below threshold: boots 0/3 keys 0/1000 mouse 0/5000'; errors 3`, the frame and the key the twin's. **G2, W2 and F2 red: `no 'S8: healthy 1\r\n' within 70 s of ready`**: the first shadow boot's awaited health mark. The plan expected the first red at G2's watchdog line, but the step loop's await of the mark fails before `judge` compares the lines, where the missing `S8: watchdog tco 30 s` would be named. Both are item 16's. W1 and F1 green (the installs). H not made (G did not reach G6). **L green**: `'S8: sha256 ok', 'S8: part i8042 bad hash', no watchdog, no boot note, the generic's pair; … nothing demoted`, as the liar's door boot loads no part. `the fates: G FAILED, W FAILED, H FAILED, F FAILED, L ok in 291.4 s` |
| Test 4 | (a), (b) held; (c) `2046 payloads: 1392 must be denied, 654 must be allowed, 0 wrong`, the only refusals **the nine on `stage8/loader.asm`**, which 16b freezes; (d) ring 7d's gate **green**, with the 7c, 7b and 7a gates inside it |

**Item 16** — the watchdog, the pet, the health mark, the recovery
rules, Esc and the blame line, 27 September 2026. The draft's item 16
code spliced by hand onto item 15's layout, with **Cowork's four points
from its review of the draft and item 15 built in**, and the owner's
decision on the timer's halt.

**The loader's half (`stage8/loader.asm`, 4,624 lines):**
- **`molt_boot` gains steps 1–4 and 6:** `esc_setup` before the known answer (A3; PARTS.md's step 1), then `tco_find`, `tco_evidence` and `tco_halt` (step 2), `recovery_apply` (step 3), `any_running` and `esc_window` with `molt recovery owner` (step 4); after the boot note, `tco_arm` (step 6). `molt_ready` stamps `ready_tsc`;
- `recovery_apply` and `demote_note` (the recovery table, the blamed part, `recovery all`); `esc_setup` and `esc_window`; `tco_find`, `tco_evidence`, `tco_halt`, `tco_arm`; `molt_breath`, `molt_turn` and `molt_pet`; `exc_blame`;
- **the two loader hooks:** `molt_breath` at every breath of `ahci_rw`'s `.poll`, and `exc_common`'s blame call with a part loaded (with none, ring 7d's `jmp halt_forever`);
- **`LOADER_STATE`** gains `evidence`, `esc_held`, `tco_base`, `pm_base`, `rcba`, `tco_armed` (the verdict), `exc_flag`, `overflow`, `in_wait`, `health_done`, `ready_tsc`, `heartbeat` and the pet's three `last_pet_*`; the fourteen strings go into `.text` beside item 15's;
- the banner names what item 16 added, the seed routines it now calls (`i8042_wait_ibf`, `console_puts`, `console_putc`), and says exactly which of `LOADER_STATE`'s flags the seed's own code writes: `health_done` (the health mark) and `overflow` (`note_overflow`, reached from the stubs, the live key upcall and `mouse_sink`). No address in the block is handed to a part. The draft's sentence ("nothing … its upcalls write is in it") was no longer true once `overflow` moved into the block, so it was rewritten.

**The seed's half (`stage8/stage8.asm`):** the TCO's registers and the
loader's times as defines beside the molt's (`TCO_TMR_VALUE` 25, `PET_MS`
1000, `HEALTH_MS` 60000, `ESC_W_MS` 3000); `molt_breath` at `net_breathe`;
`note_overflow` sets `overflow` outside a wait; `part_loop` calls
`molt_turn` and takes the health mark; `health_mark` beside `count_point`;
its two strings in `.data`. **The draft's `PROBE_LOCK` and
`PROBE_NO_EVIDENCE` switches are not in the repository's loader**: the
probes below patch private copies instead.

**Cowork's four points, built in before the review:**
1. **RCBA not enabled.** `tco_find` leaves `rcba` 0 when config `0xF0` bit 0 is clear, and `tco_arm` then goes to `S8: watchdog tco locked` and leaves the timer halted, unguarded. The draft went on to arm and printed `S8: watchdog tco 30 s` with `NO_REBOOT` never cleared or read back.
2. **The owner's decision at item 16: the timer halted at step 2.** With the evidence read and cleared, the loader sets `TCO_TMR_HLT` in `TCO1_CNT` (`NMI_NOW` masked out, never written back) on every boot with a molt note where a TCO was found. Step 6 unhalts it when it arms; `tco locked` leaves it halted. No new line. **The owner's reason:** a boot that arms nothing (a recovery boot, an Esc boot, a door refusal) must not depend on the firmware to stop a timer an earlier boot armed. The twin stops it at its own reset, but silicon may not.
3. **`esc_window`.** `0x01` counts as a make only when the previous byte was not `0xF0` (`F0 01` is F9's break in set 2), as `parts.esc_held` says. `F0 76` stays Esc's break.
4. **`svc_dma_pages`.** A count above `DMA_POOL_PAGES` is refused before it is added to `dma_used`. Before this, `dma_used + count` wrapped in 32 bits, so `dma_pages(0xFFFFFFFF)` after one page passed the pool check and `rep stosq` ran on.

**For Cowork's review, one question the owner's decision leaves open:** a
boot whose known answer fails stops at step 1 (PARTS.md: "arms nothing,
… no further `S8:` line"), so it never reaches step 2's halt. On silicon
that keeps an earlier boot's timer across the reset, such a boot would be
reset about 30 s later, and so would every later boot, because each one
fails the same way. The halt was placed at step 2 as decided; whether it
belongs before the known answer too is the owner's to say.

**The build.** It assembled first time: **57,344 bytes**, SHA-256
`4661fd8e7aab6759…` (`.text` still inside the image's first 2 MB page).

| Run | Result |
|---|---|
| **Points 3 and 4 on the host** (`stage8/out/probe8a/i16/units.py`, private: the exact lines of `esc_window`'s decision loop and of `svc_dma_pages` cut out of the source, wrapped in an x86-64 Linux harness, assembled with `nasm -f elf64` and run) | **Esc: 5,813 vectors against `parts.esc_held`, 0 wrong**: PARTS.md's six rows, seven for point 3 (`F0 01` no, `01 F0 01` yes, `76 F0 01` yes, `F0 01 81` no, `F0 76 01` yes, `01 F0 76` no, `F0 F0 01` no), every string of up to four over seven byte values, and 3,000 random. **The pool:** `dma_pages(1)` page 0; `0xFFFFFFFF` and `0x80000000` refused with `dma_used` 1; 16 refused; 15 pages 1–15; then 1 and 0 refused; the page after the pool untouched. **A/B:** the draft's `esc_window` gives 18 wrong (every `F0 01` a make); HEAD's `svc_dma_pages` runs `rep stosq` off the harness's memory on `0xFFFFFFFF` (SIGSEGV) |
| **Test 3 alone on this build** (`checkmolt.py --fates`, `gate-8a.log` headed 17:57:41) | **`the fates: G ok, W ok, H ok, F ok, L ok in 852.7 s`**. G2–G4: `S8: watchdog tco 30 s`, 0 disagreements, the mark 60.2 s after ready. G5: `'? hold' answered 60.4 s after its Enter (HOLD_S 60), 300 moves during it (85 packets kept), with no reset`, idle to `S8: healthy 4` with no reset (A1). G6: Esc held from `S8: sha256 ok`, `S8: recovery owner`, no part and no watchdog. H3: the reset 30.2 s after the hang's trigger. F3: `ERR: exception 6 in part i8042 +0x000001fb`, the reset 31.0 s later. Both are followed 0.8 s after OVMF's first byte by `S8: recovery i8042 watchdog`. L2: `bad hash`, no watchdog |
| **The probes** (`stage8/out/probe8a/i16/probe16.py`, private; each variant is a copy of both files under `i16/v-<name>/`, patched by exact replacement, and booted through the checker's own `Fates.boot`; `probe16.txt`) | **`results: smp2 ok, smp8 ok, lock ok, norcba ok, leftover ok, kat ok, probation ok, all ok, stray ok, unhealthy ok`** |
| Hang and fault live at **`-smp 2` and `-smp 8`** (fetched through the mock, made live by host notes, then the checker's own `trigger_boot`) | all four judged ok by the checker. Resets **30.1 s** (H2), **30.9 s** (F2), **30.4 s** (H8) and **31.2 s** (F8) after the trigger; the recovery 0.8 s after OVMF's byte each time; `molt i8042 demoted <sha16> watchdog` |
| `lock` (GCS read back with bit 5 set) | `S8: watchdog tco locked`, then on to `molt healthy 1`, the count note and `S8: healthy 1`, unguarded |
| **`norcba` (point 1: config `0xF0` bit 0 masked)** with hang live | `S8: part i8042 live …`, `molt boot 2 i8042 live`, **`S8: watchdog tco locked`**, no `tco 30 s`; the hang, then **one `S7: alive` in 70 s**: the timer stays halted and nothing resets |
| **`leftover` (point 2, A/B)**: a copy that, just before step 2's halt, leaves the timer running as an earlier boot would have (`TCO_EN` cleared, `TCO_TMR` 25, reloaded, unhalted) | **with the halt:** a door refusal (`S8: part i8042 bad hash`) and a recovery boot (`S8: recovery i8042 unhealthy`) each ran 70 s with **one `S7: alive`**. **Without it** (`leftover-nohalt`): the door refusal was **reset by the leftover timer, three `S7: alive` in 70 s** |
| `kat` (one byte of `abc`'s digest altered) | `ERR: sha256 known answer`; no `S8:` line, no window, the generic's pair |
| `probation` (`SLOT_N` 2) | both doors `bad hash`; `! molt take i8042` and `! molt i8042` → **`another part is on probation`**, `errors` 2, `requests` 0 |
| `all` (hang past probation by host notes, live at boot 5) | the reset 30.2 s after the trigger; `molt i8042 demoted f0668b687c68cab0 watchdog`, `molt recovery all`, `S8: recovery all` 0.8 s after OVMF's byte |
| `stray` (good's `byte` entry writing into the seed's `.text`) | `ERR: exception 14 at 0x…4da182`, then **`ERR: exception 14 in part i8042 +0x00000182`**; the reset 31.0 s later, `S8: recovery i8042 watchdog` |
| `unhealthy` (`SECOND_TO_STS` cleared before the read) | boot 2 and boot 3 live, each reset 30.2 s after its trigger; at boot 4 `molt i8042 demoted f0668b687c68cab0 unhealthy`, `S8: recovery i8042 unhealthy` |
| **The gate, whole, on this source** (`stage8/out/gate-8a.log` from line 4063, headed `commit c6b30c0+uncommitted`, 18:27:46 to 19:10:44, 43.0 min) | **test 1 PASS, test 2 PASS, test 3 PASS, test 4 FAIL by design on (c)'s loader clause alone**, exit 1: the state the plan expects at item 16 (A6) |
| Test 2 | green: with no part installed the build is ring 7d's to every frozen 7c and 7d check, and not one `S8:`, `part:` or `molt:` line |
| Test 3 | **green: `the fates: G ok, W ok, H ok, F ok, L ok in 851.9 s`** |
| Test 4 | (a), (b) held; (c) `2046 payloads: 1392 must be denied, 654 must be allowed, 0 wrong`, and **the only refusals are the nine on `stage8/loader.asm`**, which 16b freezes; (d) `./stage7/test-7d.sh` **green**: 7d's tests 1–4, with the 7c, 7b and 7a gates inside its test 4, all four tests each |

**Item 16, the A6 review** — Cowork's review of `stage8/loader.asm`,
27 September 2026: **no defects.** One change came out of it, by **the
owner's decision at the A6 review**, answering the question item 16 left
open. It was made while the file was still open, as a further item 16
commit:
- **In `molt_boot`, `tco_find` and `tco_halt` now run before the known answer**, just after `esc_setup`. So a boot whose SHA-256 known answer fails still halts a timer an earlier boot armed.
- **The evidence is still read and cleared at step 2**, after the known answer, as PARTS.md orders it. Step 2 is now `tco_evidence` alone.
- A failed known answer still loads nothing, journals nothing, arms nothing and prints no further `S8:` line. Halting reads no status bit and clears none.
- The comments at steps 1 and 2, the banner and `tco_arm`'s step 1 say so.

The build: 57,344 bytes, SHA-256 `9e81c7b5d24ac363…`.

| Run | Result |
|---|---|
| **The probes the change touches**, re-run on this build (`probe16.py katleft kat leftover norcba lock unhealthy`; `stage8/out/probe8a/i16/probe16b.txt`; item 16's outputs kept as `probe16.item16.txt`) | **`results: katleft ok, kat ok, leftover ok, norcba ok, lock ok, unhealthy ok`** |
| **`katleft`, the change's own case (A/B)**: a failed known answer with a timer an earlier boot left running | **with the halt before the known answer:** `ERR: sha256 known answer`, no `S8:` line, **one `S7: alive` in 70 s**. **Without it:** the same boot was reset by the leftover timer, **three `S7: alive` in 70 s**, each boot failing the same way: the reset loop the change prevents |
| `leftover` (the halt now at step 1) | a door refusal and a recovery boot each 70 s with one `S7: alive`; without the halt, the door refusal was reset. **The reset boot of that run printed `S8: recovery i8042 watchdog`, so `SECOND_TO_STS` survives the halt at step 1 and is read at step 2** |
| `kat`, `norcba`, `lock`, `unhealthy` | as at item 16: no `S8:` line; `tco locked` with no reset in 70 s after a live hang; `tco locked` then `S8: healthy 1`; boots 2 and 3 reset 30.2 s after their triggers, then `S8: recovery i8042 unhealthy` |
| **The gate, whole, on this build** (`stage8/out/gate-8a.log` from line 4646, headed `commit 01a34b1+uncommitted`, 20:27:50 to 21:10:46, 43.0 min) | **test 1 PASS, test 2 PASS, test 3 PASS** (`the fates: G ok, W ok, H ok, F ok, L ok in 852.0 s`), **test 4 FAIL by design on (c)'s loader clause alone**: `2046 payloads: … 0 wrong`, the nine `loader.asm` refusals the only ones, `./stage7/test-7d.sh` green inside it with 7c, 7b and 7a |

**Carried to item 17, for `stage8/HP-8a.md`** (Cowork, at the A6 review):
if the HP prints `S8: watchdog tco 30 s` but does not reset within about a
minute of the hang, the likely cause is the firmware having set
`TCO_LOCK`. `TCO_EN` then could not be cleared, and the first expiry went
to SMM. It is recorded as the ring's finding, as decision 5's fallback
says.

**Item 16b** — `stage8/loader.asm` frozen, 27 September 2026 (A6).
- **`PROTECTED` grows to sixteen ring 8a paths:** `stage8/loader.asm` joins, and the hook's comment says what the floor holds and that only the owner's hand opens it now.
- **`payloads.py` gains `FROZEN_8A_LOADER`**: `freeze_cases` on the loader, its 18 cases (15 mutations denied, `cat`, `grep` and `sha256sum` allowed). Item 13's two allowances, `Write` and `Edit` on `loader.asm`, become denials. **The table: `2064 payloads: 1409 must be denied, 655 must be allowed, 0 wrong`.**
- **Immediacy, shown live:** one `Edit` on `loader.asm` (a word in `tco_arm`'s step-1 comment) was **denied** by the running hook: "stage8/loader.asm is frozen acceptance machinery, and this call would modify it (a direct Edit)".
- **The loader frozen is `d01a013`'s**: item 16 with the A6 review's change. The build is 57,344 bytes, SHA-256 `9e81c7b5d24ac363…`.
- `CLAUDE.md`: the payload count (2064 at item 16b) and the ring 8a gate with its wall time in the build block.

| Run | Result |
|---|---|
| **The gate, whole, on the frozen loader** (`stage8/out/gate-8a.log` from line 5229, headed `commit d01a013+uncommitted`, 21:12:36 to 21:55:32, **42.9 min**) | **ALL FOUR TESTS PASS, exit 0**: "All automated tests passed." **The ring's gate passes for the first time, and on `loader.asm` frozen**, as A6 and the kickoff's F require |
| Test 1 | green: the artefact, the stick as 7c, PARTS.md and SEED.md read cold with every worked example, the five fixtures, the known answer, the seed record |
| Test 2 | green: with no part installed the build is ring 7d's to every frozen 7c and 7d check, and says nothing of ring 8a |
| Test 3 | green: `the fates: G ok, W ok, H ok, F ok, L ok in 852.0 s` |
| Test 4 | **green**: the harness's strings, the argv check, **every ring 8a path frozen, `loader.asm` with them**, `2064 payloads: 1409 must be denied, 655 must be allowed, 0 wrong`, with no refusal left; `./stage7/test-7d.sh` green inside it, 7d's tests 1–4 with the 7c, 7b and 7a gates inside its test 4, all four tests each |

**Item 17** — the paperwork and the owner's procedure, 27 September 2026.
No guest code changed. **One frozen file changed, by the owner's hand: the tenth freeze opening, `503b4e5`**, `stage8/parts.py`'s `current_seed` check ("The frozen acceptance machinery" has the list and the reason). The item stopped at it, and the owner applied CC's diff.
- **`stage8/seed-record.md` gains seed 1**, naming item 16b's commit `fc64a07`. The line came from a rebuild by SEED.md's recipe: `git archive fc64a07` into an emptied `stage8/out/seed/1/`, that tree's `stage8/mkimage.sh`, NASM 3.02. It was written by `parts.seed_line` from the build, never typed:
  `seed 1 9e81c7b5d24ac363d2d8711e31044a70b4946ff72f1173b429eec6c478fcff77 57344 fc64a07 2026-09-27 nasm 3.02`. **`python3 stage8/parts.py --seed`: exit 0.** Both seeds rebuild from their commits and agree; the witness's seed is seed 1, and `stage8/out/BOOTX64.EFI` is seed 1.
- **`stage8/HP-8a.md`**, the owner's day, in METAL.md's shape (the plan's "Test 5"). It has steps 0–11, a debugging table and "what the twin could not prove", and it carries Cowork's `TCO_LOCK` note from the A6 review at step 10. Four things were added beyond the plan's list, each from PARTS.md's rules:
  - **wait for `S8: healthy` on every boot that loads a part**, because two unhealthy boots in a row demote the part in shadow;
  - **type plain lowercase with a pause after Enter**, because of PARTS.md's stated discard limit: a Shift or an `E0` among the keys dropped after a line can make the next key disagree, and one disagreement blocks the take;
  - **boot 9's trigger predicted**: `hang N` lines are fourteen bytes each, so the HP stops at the eighth line's first key;
  - **the deadline read from the chart as an upper bound**: `chart.py` stamps whole lines and the HP's firmware writes nothing but noise to COM A, so the interval from `hang 7` to the next `S7: alive` holds the HP's reset path too.
  It also records that mlrig on Omarchy no longer carries `10.0.2.4/24` (checked 27 September: `eno2` at `192.168.1.107/24`, NetworkManager active), so METAL.md step 5 must be done again.
- **`CLAUDE.md`**: `./stage8/mkimage.sh`, `python3 stage8/mkstick.py`, the gate's boot count (32 QEMU runs and two rehearsals of its own, 21 of them in test 3, two carried through a watchdog reset), `python3 stage8/parts.py …` and `python3 broker/molt.py --mock --part <f>` in the build block; the windowed paragraph names `stage8/HP-8a.md` and ring 8a's twin. **The gotchas gain nothing**: nothing this ring was corrected a second time. The first-time candidates are below.
- **`README.md`**: Stage 8 and ring 8a in the story table and the prose, and ring 8a's twin under "Running it", with `-display gtk,zoom-to-fit=on`.

| Run | Result |
|---|---|
| **The payload table** (`python3 .claude/hooks/payloads.py`) | `2064 payloads: 1409 must be denied, 655 must be allowed, 0 wrong`, exit 0 |
| **A first gate run, void** (`stage8/out/gate-8a.log`, the header after line 5229's run) | **test 1 PASS; test 2 FAIL on its escape watch alone**: `test 2 changed 45 file(s) outside stage8/out/: stage0/out/nasm.err, …`. **CC's error, not the guest's:** Stages 0–3's gates had been started beside the gate, and test 2 watches every other stage's `out/` for writes. Every one of test 2's entry points had returned 0. CC stopped the run in test 3 by its process groups, checked that nothing held 9999, 9998 or 9997, and ran the gate again alone |
| **A second gate run, stopped** (the next header in the log, before `503b4e5`) | **test 1 FAIL: `FAIL: seed: current_seed`**, `parts.py --example` failing on the record with seed 1: the frozen-file defect above. **Test 2 PASS** (425.9 s, nothing outside `stage8/out/` changed). CC stopped, wrote the diff unapplied, and waited for the owner's hand; the run was stopped in test 3 once `503b4e5` landed |
| **`parts.py --example` and `--seed`** on `503b4e5` | both exit 0: every worked example reproduced; seeds 0 and 1 rebuilt and agreeing, the witness's seed 1, the build seed 1 |
| **The gate, whole** (`stage8/out/gate-8a.log` from line 6072, headed `commit 503b4e5+uncommitted`, 22:22:00 to 23:05:00, **43.0 min**, nothing else running) | **ALL FOUR TESTS PASS, exit 0**: test 1 green with seed 1 in the record (every worked example, the record append-only, the witness's seed 1); test 2 green in 425.8 s, nothing outside `stage8/out/` changed, not one `S8:`, `part:` or `molt:` line in 12 captures; test 3 `the fates: G ok, W ok, H ok, F ok, L ok in 852.1 s`; test 4 green, `2064 payloads: … 0 wrong` and `./stage7/test-7d.sh` green inside it with the 7c, 7b and 7a gates inside its test 4, all four tests each |
| **Stages 0–3** (each `mkimage.sh` or `nasm`, then `test.sh`, on their own binaries) | **all green**: "All automated tests passed" four times |
| **Stages 4 and 5, rings 6a, 6b and 6c** (each on its own binary, one at a time after the gate) | **all green, each alone after the gate**: Stage 4 (101 s), Stage 5 (230 s), ring 6a `./stage6/test.sh` (382 s), ring 6b `test-6b.sh` (394 s), ring 6c `test-6c.sh` (206 s), "All automated tests passed" each |

**Item 17, Cowork's review of `stage8/HP-8a.md`** (28 September 2026,
from `422f7a7`). Cowork found the document sound, having checked every
expected line against PARTS.md and the loader. Three additions went in,
all to the unfrozen document, with no gate run:
1. **A debugging row for the HP's own firmware screen after a reset** (an unexpected-restart message waiting for a key). Photograph it and press the key it asks for, never Esc or a menu key. It is a finding; the evidence bit is read by the next GermOS boot as usual. Step 10's "do nothing" points to that row.
2. **A debugging row for `S8: recovery i8042 watchdog` on a boot where `good` was loaded** (boots 2–5 or 7). That is unexpected. The likeliest metal cause is the pet's outside check: a PS/2 timeout or parity error leaves status bit 6 or 7 set until the next byte, and an idle human lets the deadline pass. The others are a ring overflow and a seed hang. The owner stops the day there and brings the chart to Cowork. `! molt undo` returns `good` to shadow with its counts from 0.
3. **Step 10: line 8 typed straight after line 7's Enter**, and the deadline's reading says the interval also holds that pause.

**The owner's decision on the openings' count**, at the same review:
`0a5fd87` counts, so `503b4e5` is the tenth. The list in "The frozen
acceptance machinery" and every ordinal in this file were corrected,
and so were the two in CLAUDE.md's gotchas (ring 7b item 10b, now the
sixth; `ebf5794`, now the seventh).

### Ring 8a — green pending the oracle (item 17, 27 September 2026)

**What was built.** Stage 8's first ring, on ring 7d's source (`stage8/stage8.asm`):
- **The loader** in `stage8/loader.asm`, frozen at item 16b. It covers everything from `efi_main` to the handover, the disk's read path, and SHA-256, whose `abc` known answer is checked at every boot with a molt note. `.text` is mapped read-only in 4 KB pages, with CR0.WP set on every core.
- **One slot, `i8042`**, with ABI 3's service table.
- **Parts** in the home store as `part-i8042`, and `! molt`, `! molt i8042`, `! molt take i8042`, `! molt undo`.
- **The state in `molt` notes**, each mirrored on serial as `molt:`.
- **Shadow**: two channels, keys and packets, compared in order.
- **The threshold and probation.**
- **The PCH's TCO watchdog** at 30 s. The pet is called at every main loop turn and at every breath of a bounded wait (A1). The health mark comes 60 s after ready, and the recovery table follows from it.
- **Esc at power-on** with a 3 s window.
- **The blame line**, naming the part and its offset.
- **The mock** `broker/molt.py`, and the host tool `stage8/parts.py`.
- **The five fixtures** and their fates in the twin: good, wrong, hang, fault and liar.

With no `molt` note the binary is ring 7d's to every frozen 7c and 7d check (test 2). **57,344 bytes, seed 1, SHA-256 `9e81c7b5d24ac363…`.**

**The numbers:**
- **D1, the twin's TCO:** a tick of 0.6 s (599–600 ms by the TSC), with the reset at 2 × *n* × 0.6 s for *n* = 2, 4, 10, 25 and 50. At *n* = 25 it came 31.0 s from the arming line to OVMF's first byte. The evidence survives every watchdog reset and a monitor `system_reset` (14 resets); only a new QEMU process clears it. The timer does not run until the guest reloads it. `-smp` changes nothing.
- **D2, `-icount shift=0,sleep=off`:** exact repetition at `-smp 4`, and 7 ticks in 259,000 apart at `-smp 2`. The decoder costs 33 / 69 / 135–140 instructions a byte (min / median / worst). The wall time is 5.2× to 6.9× longer.
- **D3, the seams:** attempt 2's rebindings let every 7c and 7d entry point run on stage8's build with nothing escaping `stage8/out/`.
- **D4:**
  - `checkmetal.qemu_argv` passes with `stage8/out` rebound;
  - Esc arrives as translated set 1 `0x01`/`0x81`, with the break at the hold's end and no repeats; an Esc before ExitBootServices is lost to OVMF;
  - the key-byte rule was measured exactly (124 of 124);
  - `mouse_move`s paced 1 ms or more give one packet each, and back to back they are coalesced;
  - the twin's identity is `cpu 000306a9 pci 8086:2918:02`.
- **Item 12's constants:** `READY_S` 30, `SETTLE_S` 1, `WORD_S` 2, `ANSWER_S` 10, `HEALTH_SLACK_S` 10, `HOLD_SLACK_S` 10, `RESET_S` 35, `RECOVER_S` 10, `WIGGLE_PACE_S` 0.005, `BOOT_T_S` 600. The measurements behind them: the health mark 60.0–60.2 s after ready; the held answer at 60.4–60.9 s; the reset 30.1–31.2 s after the trigger (hang and fault, `-smp` 2, 4 and 8); the recovery line 0.8 s after OVMF's first byte.
- **The gate:** 42.9 min at item 16b, 43.0 min at item 17; test 3 alone 852 s; the payload table 2064 cases.

**Tests 1–4 green** on the gate (item 16b's run, and item 17's above). **Test 5 pending**: the owner's day, `stage8/HP-8a.md`.

**The findings of the ring:**
1. **QEMU's `-global ICH9-LPC.noreboot=on` is invisible to a GCS read-back** (D1): GCS reads back 0 after the clear, and the machine simply never resets. So `S8: watchdog tco locked` can be shown in the twin only on a patched copy (items 12 and 16's `lock` probe).
2. **The twin's TCO timer waits for the guest's first reload; silicon counts from reset unless halted.** Hence the owner's decision at item 16: the timer is halted on every boot with a molt note. At the A6 review the halt moved before the known answer (`katleft`, A/B): without it, a failed known answer would be reset by an earlier boot's timer, and so would every boot after it.
3. **Input during a long wait can stop the pets** (item 12). On the unamended draft, G5's 300 moves during the held request overflowed the raw ring, the pet stopped, and the watchdog reset the machine 77 s in. By the owner's amendment (`c4a6111`) test 3 now sends those moves. An overflow inside a bounded wait is counted in `molt_overflows` and never blocks the pet.
4. **The freeze did not cover a command naming only a directory** (item 3). The owner's directory rule is in the hook since item 13, and in CLAUDE.md's hooks section.
5. **Cowork's four points at item 16:** RCBA disabled now means `tco locked`; the timer is halted; `F0 01` is not an Esc make; `dma_pages` is refused before the sum can wrap. **The A6 review: no defects.**
6. **Two checker faults, found by item 12's run and fixed before the freeze:** the expected echo left out each note's Enter, and live boots' `part:` lines were collected after the swap that removes them.
7. **One freeze opening, the project's tenth, at item 17** (`503b4e5`, the owner's hand): `parts.py` checked SEED.md's one-line example against the live record, so it failed as soon as the plan's seed 1 went in.

**Carried:**
- **The IDT, the GDT and the page tables stay writable** (PARTS.md, the read-only floor); a later ring's.
- **Rules proven only by probe, never by the gate:** `tco locked` (a patched GCS read-back), RCBA disabled (`norcba`), the leftover timer and `katleft` (the halt at step 1), the known answer failing (`kat`), `another part is on probation` (`probation`), `recovery all` (`all`), a part writing into the seed's `.text` and the blame line naming it (`stray`), and the no-evidence path to `recovery … unhealthy` (`unhealthy`). All of these are in `stage8/out/probe8a/i16/probe16.py`, with outputs `probe16.item16.txt` and `probe16b.txt`. Esc's decision loop and `svc_dma_pages` were proven on the host by `units.py` (5,813 vectors, 0 wrong). The `.text` write faults are item 14's probes.
- **PARTS.md's stated limit:** keys dropped after a line are still decoded by the part, so a Shift or an `E0` among them can make a later key disagree. The gate never meets it; HP-8a.md tells the owner how to avoid it.
- **Stage 7's caveats, unchanged:** the PHY speed after a reset, TIPG, WIRE.md's halting sentence (ring 8e's), the nineteen-line first boot never watched on the metal, and the x2APIC and trampoline paths.
- **The GPS in the old git history:** postponed by the owner (spec decision 12).
- `stage8/out/probe8a/` is kept: never wipe it.

**First-time candidates for CLAUDE.md's gotchas** (each goes in if it is corrected a second time):
- **A frozen check must hold for every state the plan says comes after the freeze, not only for the state at the freeze.** `parts.py` asked a question of the live record that SEED.md asks only of its one-line example, and item 17's planned seed 1 broke it (the tenth opening). Before freezing, run the checker against the next planned state too. This is near CLAUDE.md's "write the expectation from a run" gotcha, but not the same.
- **Run a gate alone.** Ring 8a's test 2 watches every other stage's `out/` and `germline/`, so any other gate running beside it fails it (item 17's void run). The regressions go after the gate, one at a time.
- **A byte-level match must look at the byte before.** In set 2, `F0 01` is F9's break, not Esc's make (item 16, point 3).
- **Bound a count before adding it.** `dma_used + count` wrapped in 32 bits and passed the pool check (item 16, point 4).
- **A boot that fails early must still stop what an earlier boot started.** The TCO halt moved before the known answer (the A6 review).
- **A refusal that reads state a later item sets is off until then.** The draft's RCBA refusal read `rcba` before `tco_find` existed (item 15).
- **Collect what a check needs before transforming the capture** (item 12's second checker fault).
- **QEMU coalesces back-to-back `mouse_move`s**; pace them 1 ms apart or more (D4).
- **`-icount` forces round-robin TCG without a word**, and `-accel tcg,thread=multi` beside it is refused (D2).

### Ring 8a — test 5 on the HP, and the closure (28 September 2026)

**Ring 8a is CLOSED, by the owner's word, 28 September 2026.** Test 5 ran on the HP Compaq Elite 8300 by `stage8/HP-8a.md`. The stick was flashed once, by the owner's hand, from seed 1 (`BOOTX64.EFI` 57,344 bytes, SHA-256 `9e81c7b5d24ac363…`, rebuilt at step 0 and matching `stage8/seed-record.md`; `cmp` silent). The mock `broker/molt.py --mock` sat behind the relay on `10.0.2.4:9999`. There were fourteen boots (boot 1 at 07:12, the rest from 21:53 to 22:40), one flash, and four watchdog resets with nobody touching the machine.

**The record in `history/`:**
- the chart, `2026-09-28-ring8a-hp-serial.log`;
- `parts.py --serial` on it, `2026-09-28-ring8a-hp-parts-serial.txt`: exit 0, `i8042 demoted f0668b687c68cab0 unhealthy`, 41 molt notes and 45 `S8:` lines;
- the mock's and the relay's output, `2026-09-28-ring8a-hp-mock.log` and `-relay.log` (the HP's identity is in the mock's);
- two photographs with their 1600-pixel copies: `2026-09-28-ring8a-hp-boot1-fetch.jpg` (the panel after the fetch of `good`) and `2026-09-28-ring8a-hp-hang-demoted.jpg` (the last `! molt`). EXIF stripped, pixels unchanged. The files carry the Anthropic content-credentials block (C2PA) that the upload adds; it holds no location.

| Boot | molt boot | What the chart shows |
|---|---|---|
| 1 | — | ring 7d's eighteen lines, `S7: notebook 277 notes`, no `S8:` line; `! molt` → `i8042 generic`; the first `! molt i8042` → `no answer from the broker` (the firewall, finding 8); after the owner's rule, `molt: i8042 shadow 4fe6beefc4bc57d0 3 1000 5000` |
| 2 | 1, `good` shadow | `S8: sha256 ok`, `S8: part i8042 shadow …`, `S8: watchdog tco 30 s`, the seed's `i8042:` pair; `S8: healthy 1`; the last count `718 21199 0` |
| 3 | 2, shadow | `S8: healthy 2`; `142 578 0` |
| 4 | 3, shadow | `S8: healthy 3`; the take journals `407 949 0`, then `molt: i8042 live 4fe6beefc4bc57d0` |
| 5 | 4, `good` live | **the part's pair**, `part: i8042 self-test ok` and `part: i8042 mouse reset ok`, and no `i8042:` line; a note and the arrow through the part; `S8: healthy 4` |
| 6 | — | Esc held at `hold Esc for the seed`: `molt: recovery owner`, `S8: recovery owner` 3.0 s after `S8: sha256 ok`; no part and no watchdog line; the seed's pair |
| 7 | 5, `good` live | Esc left nothing demoted; with the mock on `hang`, `! molt i8042` → `molt: i8042 shadow f0668b687c68cab0 1 100 100`; `S8: healthy 5` |
| 8 | 6, `hang` shadow | `S8: healthy 6`; the take → `molt: i8042 live f0668b687c68cab0` |
| 9 | 7, `hang` live | `hang 1` to `hang 6` typed; the HP stopped at `hang 7`'s `7` (a typo and a backspace in line 2 added 4 bytes, moving the part's 100th byte one line earlier than step 10 predicts); **reset by the watchdog** |
| 10 | 8, `hang` live | **no recovery line**: the evidence was gone. The health mark came 60 s after ready while the owner was idle (`S8: healthy 8`), so the boot counted healthy; the hang at line 8's first key; reset |
| 11 | 9, `hang` live | tried again, as the recovery table says with no evidence and no unhealthy run; `S8: healthy 9` while idle; powered off |
| 12 | 10, `hang` live | the A key held straight after the prompt; the hang before the health mark; reset |
| 13 | 11, `hang` live | the same; reset |
| 14 | — | **`molt: i8042 demoted f0668b687c68cab0 unhealthy`, `S8: recovery i8042 unhealthy`**, no part, the seed's `i8042:` pair; `! molt` → `i8042 demoted f0668b687c68cab0 unhealthy` |

**The ring's findings on the metal:**
1. **The Q77's TCO arms and resets the HP.** `S8: watchdog tco 30 s` on all eleven boots that loaded a part: `NO_REBOOT` cleared and read back clear. Never `tco locked`, never `none`, and no firmware screen after any of the four resets.
2. **The HP does not keep `SECOND_TO_STS` across the watchdog's reset** (A4's path). Four resets, and not one `recovery … watchdog` line. On this machine the recovery is the unhealthy path: two boots in a row that load a part and never reach the health mark. The twin keeps the bit (D1). The chart cannot say whether the HP's firmware or its reset clears it.
3. **The HP's deadline, as an upper bound (A2).** From `hang 7`'s stamp (22:30:00.657) to the next `S7: alive` (22:30:28.063): **27.4 s**. That interval holds the pause before line 8's `h`, the deadline, and the HP's whole way from its reset to GermOS's first line. So on the HP the hang, the reset and the POST together took less than 27.4 s, while the twin gives 30.2 s from the trigger to OVMF's first byte before any POST. The Q77 resets sooner than 2 × 25 × 0.6 s: either its tick is shorter than 0.6 s or its reset comes earlier in the count; the chart cannot tell which. The other readings: 30.9 s from `hang 6`'s stamp (it holds the typing of `hang 7`); 32.7 s and 35.1 s from `S7: keyboard ready` on the held-key boots (they hold the owner's reaction).
4. **The HP's identity:** `molt i8042 cpu 000306a9 pci 8086:1e47:04` (the i5-3570's Ivy Bridge signature; the Q77's LPC bridge, revision 04). Ring 8b's key: `molt i8042|abi3|cpu 000306a9 pci 8086:1e47:04`. The twin's is `8086:2918:02`.
5. **Shadow on a human:** 1,267 keyboard bytes (718, 142, 407) and 22,726 packets (21,199, 578, 949) over three shadow boots, **0 disagreements all day**, with capitals typed mid-line. About 19 minutes from boot 2's `ready` (21:53:48) to the take (22:13:02), the owner's chat with Cowork included. The discard limit was never met.
6. **`good`'s `init` on the HP's controller:** the part's pair on boots 5 and 7, and every key and packet through the part.
7. **Esc on a real keyboard**, held from the words on the screen, with its repeats: `S8: recovery owner`, and the HP's firmware menu never opened.
8. **Two procedure findings:**
   - **Omarchy's ufw drops the HP's connection to the relay.** The default is deny incoming. mlrig answered the ARP (`10.0.2.15 lladdr 6c:3b:e5:3b:86:45` in its neighbour table), but five 44-byte SYNs to 9999 were dropped and the guest said `no answer from the broker`. The owner added one rule, which stays for ring 8b: `sudo ufw allow in on eno2 from 10.0.2.15 to 10.0.2.4 port 9999 proto tcp comment germos-hp` (rule 5). HP-8a.md step 0 now has it.
   - **Step 10's second path needs the hang before the health mark.** A boot whose health mark comes while the human is idle is healthy even if it hangs later, and it ends the unhealthy run (boots 10 and 11). What worked: holding one key down straight after the prompt, whose repeats reach the part's 100th byte in about three seconds. HP-8a.md step 10 now says so.
9. **Cosmetic:** a raw `molt:` or `S8:` line can land inside an echoed line on the chart (`kakka poo molt: healthy 2`). `parts.py --serial` finds it anywhere in the line.

**The owner's word at the day, 28 September 2026:** hand-driven metal days do not scale. *"I am fed up of this testing while you or CC can do it with a link to HP … Can you imagine me doing this for every driver testing on GermOS on HP?"* He can power the HP on and type or move the mouse when asked, without new hardware, and wants the process easier. **Carried to the next gate, undecided:** keep the owner's hand for what only he can do (the trials, and the word that closes a ring). Cowork's options: without new hardware, procedures that read the chart for him and ask for one action at a time (held keys instead of typed lines); with cheap hardware, a smart plug, network boot from mlrig (no flash), a PS/2 emulator on a microcontroller, and a capture dongle, so a CC session can drive a whole day.

**The model note:** CC on Opus 5.5 at high effort for every item, 0 to 17 with 16b; Cowork on Opus 5.5 at high effort for the spec, the plan review, the reviews, test 5 and this closure. The ring: items 0 to 17 and 16b, one commit each; six plan amendments (A1–A6); Cowork's four points at item 16, built in before the review; the A6 review found no defects; one freeze opening, the project's tenth (`503b4e5`); **on the metal, no guest defect**.

## Ring 8t — trial two · opened 28 September 2026 · closed 8 November 2026

**The ring.** Trial two, by `trials/spec-trial2.md` with its Amendment 1, and the plan `trials/plan-8t.md` (approved with Cowork's amendments A1–A5 and deviations 1–3 and 5–19; A1 withdraws deviation 4). The question is whether the painted box itself helps this human: layout **G** (B's zones, labels and targets drawn as plain text with `|` separators) against layout **B** (the boxes). The rule is R1 on a block score (the mean of the middle 16 of 20 cue-to-hit times plus 100 ms a miss), decided on the sign of S, the sum of the sixteen pair differences G − B: **B if S > 0, G if S <= 0** (A1); the verdict note carries S/16 truncated toward zero. Four sittings of a 10-cue warm-up and 8 blocks of 20 cues, one a boot; the times hidden until the verdict, on the strip and both panels (A2); the preference asked after each sitting. It runs on the generic `i8042` driver throughout. The guest code goes into `stage8/stage8.asm`; the loader stays frozen and untouched; the new binary becomes **seed 2** at item 13. Every human sitting is on the HP; the twin is the automated gate only.

**The HP's disk now, from the charts in `history/`:** 355 notes (ring 7c's 2; trial one's 275, ending `trial verdict A`; ring 8a's 41 `molt` notes and 37 typed notes, ending `molt i8042 demoted f0668b687c68cab0 unhealthy`). The home store holds the calculator and `part-i8042` (current `hang`, previous `good`). **A new seed changes nothing about the demoted part:** the state lives in the `molt` notes and the part in the home store, and neither names a seed, so seed 2 reads `demoted` as seed 1 did. It loads no part and never arms the watchdog; `S8: sha256 ok` is its one `S8:` line; `! trial 2` opens sitting 1.

**The shape:**
- items 0–7: the document (`trials/TRIALS2.md`), the tool (`trials/trials2.py`), the checker (`trials/checktrials2.py`) and the gate (`trials/test-trial2.sh`), red before the code;
- item 8: the probe (a private draft played by the synthetic human, every expected number read from the run);
- item 9: the freeze of the four files;
- item 10: the GLASS.md section, then a stop for the owner's `cat >>`;
- items 11–12: the guest;
- item 13: seed 2, this record, CLAUDE.md, README;
- item 14: `trials/HP-8t.md`, then a stop: green pending the oracle.

Every gate run is appended to `trials/out/gate-8t.log` (`8t test <n>: PASS|FAIL`, then `8t gate: PASS|FAIL`). The whole gate, with the 8a gate inside its test 4, runs at items 9, 11, 12 and 13, alone (A5: not at item 7, where the binary is still seed 1). No freeze opening is planned.

| Test | What | State |
|---|---|---|
| 1 | The documents: PE32+, the stick as 7c, TRIALS2.md cold, the worked examples, `--status` blind, the history builder | **green from item 8** |
| 2 | The rows and the refusals: G and B to the pixel, `! trial 2`'s five refusals, the widened prefix | **green from item 12** |
| 3 | Sittings predicted: disk V to verdict B, the HP's history (disk H, then W) to verdict G, the save rule, the times hidden, the offer, Enter, the boot line, the default read at boot | **green from item 12** |
| 4 | Nothing earlier disturbed: the strings, the argv, the payload table, the frozen `stage7/trials.py` unchanged, the 8a gate whole | **green from item 9** (the 8a gate green inside it on seed 1) |
| 5 | The owner's, on the HP, by `trials/HP-8t.md` | **PASS — 8 November 2026, by the owner's word: `verdict B 77`** |

### Ring 8t — the build, item by item

**Item 0 (28 September 2026, `84321a2`):** the plan committed as `trials/plan-8t.md`; this section; the rows above; Cowork's two edits; `.gitignore` gains `trials/out/`.

**Item 1 (28 September 2026): the environment measured**, on seed 1 and one private copy, every file under `trials/out/probe8t/i1/` (`probe1.py`, `hook1.py`, `history1.py`, the log `probe1.txt`). No source changed.

| Measure | Reading |
|---|---|
| The host reads the notes partition while QEMU runs | A note typed on seed 1 was in the disk file, read by the frozen parsers, **0.016 s** after its Enter. So the save rule's check (the host read at the question and at `saved`) works. |
| FLUSH CACHE EXT through the loader's `ahci_cmd` | A private tree (`git archive HEAD`), with `stage8.asm` calling `ahci_cmd` with AL `0xEA`, EBX 0, DL 0 and a 512-byte buffer after each note's write. 57,344 bytes. Two notes typed: no `ERR:` line; both notes on the disk; the next boot `S7: notebook 2 notes`, no `ERR:`. `loader.asm` untouched. |
| The boot's walks on seed 1 (`-smp 4`, a 64 MB SATA disk formatted by its blank boot, notes written from the host) | 0 notes: `S7: alive` 1.19 s, the notebook line 1.38, ready 1.40, a key's echo 1.41 (the replay 0.01 s). **355 notes:** ready 1.55, echo 1.63 (replay 0.08 s). **1,250 notes:** notebook line 1.63, ready 1.92, echo 2.18 (replay 0.26 s). The walks cost about 0.4 ms a note in the twin. |
| The hook on `trials/out/` | Allowed: QEMU `-drive …file=trials/out/t8/…` (disk and stick), `qemu-img create` and `truncate` under `trials/out/`, `rm -rf trials/out/t8`. Denied: a `-drive` or `qemu-img` on `trials/` outside `out/`. `rm -rf trials` is still allowed, as nothing under `trials/` is frozen yet; item 9's payload cases pin it denied. |
| The HP's history as notes (the builder's first pass) | From the four ring 7d charts (`trial:` lines through `note_of_serial`) and the ring 8a chart: raw `molt:`, `S8:`, `part:`, `i8042:` and `S7: mouse ready` lines taken out of the echo stream wherever they land (one landed inside `kakka poo`, one inside `five in nu…`), backspaces applied, `!` and `?` lines skipped, a `molt:` note placed where its raw line starts and a typed note at its Enter. **Every checkpoint met:** 2, 93, 184, 277 (7d), then 277, 278, 288, 296, 311, 316, 318, 323, 332, 339, 349, 352, 353, 354 at the fourteen 8a boots, and **355 in all**, ending `molt i8042 demoted f0668b687c68cab0 unhealthy`: 2 ring 7c notes, 275 `trial` notes, 41 `molt` notes and **37 typed notes, every one recovered from its echo, no stand-in**. |

**Item 2 (28 September 2026): `trials/TRIALS2.md`**, 1,537 lines, in trial one's document's shape. It covers:
- the five sentences it supersedes (the reserved prefix widened to a first word `trial` or `trial` plus digits; the last verdict of either family as the default; the value 2 for G; the replay not drawing `trial2 ` notes; Enter on an empty line while trial two is in progress);
- layout G with the twin's columns;
- the design with the cue table (the plan's, verbatim) and the warm-up;
- a sitting step by step, the score, the verdict on the sign of S (A1), Amendment 1 (the offer, Enter, `saved` after the flush with A4's arguments, the boot line);
- the notes, the serial lines, the strip, and `trial_number` at `0x340`;
- worked examples A (184 notes of one scripted sitting), B (verdict B, S 1051, mean 65), C (S 0 gives G 0; 15 gives B 0; −15 gives G 0), D (an abort and a question left unanswered, verdict G, S −863, mean −53), E (both families on one notebook) and F (a chart and its blind read);
- the Python block.

**One decision taken in writing it:** the verdict note is journaled straight after the fourth `done` note, before the question, and shown only after the answer. So a machine powered off at the fourth sitting's question still holds its verdict. The examples were computed by the block itself, and example E was checked against the frozen `stage7/trials.py`: its report is identical with and without the trial-two and molt notes.

**Item 3 (28 September 2026): `trials/trials2.py`**, in `stage7/trials.py`'s shape. It execs the document's Python block, with the frozen `parse_obs_7d` and `mode_word_7d` loaded by path from `stage7/trials.py`. It compares the Python with the prose cue table, the orders sentence, the obs row and the twin's three G rows. Its modes are `--example [--doc PATH]`, `--disk`, `--serial` and `--status`.

**Proven on the host, no boot** (`trials/out/probe8t/i3/proof3.py`, 8 of 8):
- `--example` reproduces A to F, and a block score altered by one is refused with the block named;
- a document whose block 3 cue row has a word twice running, in both copies, is refused with the constraint named;
- the prose cue table changed alone is refused;
- a G separator column changed in the prose is refused with both columns shown;
- `--disk` on a formatted disk with two ordinary notes prints `no sittings`;
- `--disk` on example A's notes and `--serial` on its chart print the same report, with the table and `boot line: trial2: due sitting 2`;
- `--status` on example F's chart prints the blind read;
- after a `trial2: verdict` line, `--status` adds `verdict line present` and the report.

**Item 4 (28 September 2026): `trials/test-trial2.sh`, the log, the build and test 1; `trials/checktrials2.py --document`.**

**The gate** is 8a's skeleton: a header `=== ring 8t gate <iso> commit <rev>[+uncommitted] ===` in `trials/out/gate-8t.log`, the `tee`, the port refusals, the build (`stage8/mkimage.sh`, `stage8/mkstick.py`) and the PE32+ checks. At the end come one `8t test <n>: PASS|FAIL - …` line per test and the last line `8t gate: PASS|FAIL`; a busy port gives `8t gate: FAIL` with no test run.

**The checker's test 1:**
- the stick as 7c's frozen `check_stick` sees it, with stage8's paths;
- `trials2.py --example`;
- **the HP's history**: 355 notes from the five charts, each pinned by its SHA-256, meeting every `S7: notebook` checkpoint, with the counts (275, 41, 37, 2) and the last note from item 1's run, leaving `i8042` demoted by PARTS.md's own `state_of`;
- **the HP's disk**, formatted from the host by DISK.md (`metal.build_gpt`), NOTEBOOK.md and HOME.md and written by the new home writer (the calculator a stand-in, `stage6/echo.bin`; `part-i8042` with the committed `hang` current and `good` previous, each pinned by its SHA-256). It is read back:
  - the notes and HOME.md's parse;
  - `stage8/parts.py --disk`: `i8042 demoted f0668b687c68cab0 unhealthy`, 1 app and 1 part;
  - `stage7/trials.py --disk` byte for byte equal to its `--serial` on the 7d charts joined, `verdict A: sittings [1, 2, 3], wins for B 8 of 12 (10 needed), misses A 4 B 0`;
  - `trials2.py --disk`: `no sittings`, `boot line: none`;
- `G_ROWS_RUN` and `TRIAL_NUMBER_AT_RUN` equal to the rule. These two are `UNSET` until item 8, so test 1 is red on them alone, by design.

**Item 5 (28 September 2026): `checktrials2.py --rows`, test 2.**

**The twin session, `Boot`:** ring 7c's QEMU command through `checkmetal.qemu_argv` on a copy of stage8's stick under `trials/out/t8/`, the guest's ready line awaited, the monitor and the serial file, the PS/2 mouse through the monitor with ring 6c's pointer model. The page is read by TRIALS2.md's `parse_obs_8t` through `0x368`, with the three words it keeps zero.

**The synthetic human, `Boot.play`:** ring 7d's `Human` transcribed for `trial2:` lines, the warm-up, the rests, Esc, the question, the key and the `saved` line, with hooks at the start, before any cue, at a rest, at the question and at `saved`.

**The judgements:**
- `compare_notes`: 7d's, over scores;
- `check_layout_g`: the surface is `grouped_cells`, no bit 7, and the screen matches cell for cell by 7d's frozen `check_choices_bytes`;
- `g_columns_of`: the spans and separators read back from a surface;
- `hidden_times`: A2's token check over the strip and both panels, the rows of other notes' replay passed over. Every script's times and scores are kept between 100 and 999 ms (`check_script_range`), so no zero-padded counter of the strip can read as one.

**Test 2's four disks:**
- **R1**, blank: no boot line and no offer; the warm-up's G row and `trial2 G 0/8`; its B row at cue 6; block 1; Esc in block 2 and the `saved` line; `! trial 2` and an empty Enter each refused `one sitting a boot`; `trial2 x`, `trial` and `trial3 y` refused; `trials are fun` journaled; the echo.
- **C**, example D's notes, verdict G: the concluded line, no offer, no trial-two note replayed, `layout_default` 2 and the two-item prompt row in G; the refusal; an empty Enter plain; a click on `! grow` typing `!`; a click on `|` only counted.
- **S**, good in shadow, example A's sitting and the calculator: the `S8:` and `molt:` lines, the due line and the offer; `an app is running`, then the part refusal, each by `! trial 2` and by an empty Enter.
- **L**, good live: the part's pair and the part refusal both ways.

**Run once on seed 1**, with provisional values given by `--set` for that run only (READY_LIMIT_S 60, SETTLE_S 1, OFFSET_MS 40, OFFSET_FIRST_MS −8, HIT_WINDOW_MS 60, none of them kept). Red for the right reason: R1 `no 'trial2: sitting 1' line`; C, S and L `no answer from the broker` where the refusals belong, no boot line, no offer, `layout_default` 0 and the prompt row A. One checker fault was found and fixed before this commit: `check_boot_lines` wants `S7: notebook <n> notes`. **In the gate, test 2 is red on the unset constants**, named (`trials/out/gate-8t.log`).

**Item 6 (29 September 2026): `checktrials2.py --sittings`, test 3.**

**The scripts**, each a sitting's delays in ms, kept between 100 and 999 ms and asserted so:
- disk V: B faster by about 130 ms a cue;
- H and W: G faster by the same;
- a check that each script's predicted S clears 16 × the slack, so the verdict cannot turn on the pointer's own latency.

**Each sitting's boot** (`play_boot`) checks:
- the boot line and the offer (or their absence);
- A2 at the boot, at the rests after the warm-up and block 4, and at the question and at `saved` until a verdict exists;
- the page at every rest;
- **the save rule**, by reading the disk file from the host: at the question, the done note is there, no prefer note is, and no `saved` line shows; at `saved`, the prefer note is there;
- the notes against the script (`compare_notes`) and serial equal to the notes;
- one `S7: alive` per boot (no reset) and the wall time under `SITTING_S`;
- the end lines;
- the app panel empty before the verdict.

**The verdict** (`check_verdict`): the note equal to the rule's recomputation from the recorded notes, the layout the script's, the mean within the slack of the script's, the serial line, the four tables in the app panel, `layout_default` and mode 0.

**The boot after a verdict** (`boot_after`): the concluded line, no offer, the default read and drawn (B's boxes, or G's row), an empty Enter plain, `! trial 2` refused, a click on `! grow` typing `!`, a click on the gap only counted.

**The disks:**
- **Disk V:** four sittings (the first typed, then Enter at the offer), verdict B, V5. Then `trials2.py --disk` against the panel, and `--status` on V1–V3's charts showing no time or score, then on V1–V5 adding the report.
- **Disk H:** the HP's history and home from item 4's writer. H1's boot is 18 lines with 355 notes and one home app; `S8: sha256 ok` is the only `S8:`/`molt:` line; no boot line, no offer, no Esc window; `layout_default` 0 and the three-item row in A; `! molt` shows `i8042 demoted f0668b687c68cab0 unhealthy`; `! trial` answers `trial concluded`; then `! trial 2` and sitting 1. The frozen `stage7/trials.py --disk` and `stage8/parts.py --disk` print the same after it.
- **Disk W:** H with sittings 2 and 3 appended from the host. W1 is sitting 4, started by Enter and aborted in block 3, then an empty Enter giving `one sitting a boot`. W2 is sitting 5 to the verdict G over sittings 1, 2, 3 and 5. W3 has a full trial on the disk: G at the prompt with the three-item row, and the frozen tools unchanged again.

**Run once on seed 1** with provisional `--set` values, none kept. V1 and H1 failed as expected: `no 'trial2: sitting 1' line`. **Every check of H1's boot passed on seed 1**: the eighteen lines with `S7: notebook 355 notes`, `S8: sha256 ok` alone, no watchdog, trial one's A row with `! calculator`, `! molt` and `! trial` as above. So the twin disk behaves as the HP's does before any guest change. **In the gate, test 3 is red on the unset constants**, named.

**Item 7 (29 September 2026): `checktrials2.py --cage` and test 4.**
- **(a)**, in the harness: its own cage, machine, display, stick and disk strings (under `trials/out/t8/`), the scratch and the log under `trials/out/`, and no QEMU line naming `esp.img`.
- **(b):** the checker's own QEMU command, `checkmetal.qemu_argv` itself, through ring 7c's frozen `check_argv_7c`, with `checkmetal.OUT` and `STICK` pointed at this ring's for that call only. Eight flags that check does not inspect are refused. Plus `-smp 4`, the files under `trials/out/t8/`, and the frozen modules' ports and display.
- **(c):** `payloads.py` whole, 0 wrong, then the spot checks as data: the four frozen paths denied Write and Edit, relative and absolute, and five mutation spellings each, and readable; `trials/` under the owner's directory rule (nine spellings); the nine files that stay writable; twenty-two shapes of running and building allowed.
- **(d):** trial one's 277 notes from the HP's history and worked example A's trial-two sitting on one host-formatted disk. The frozen `stage7/trials.py --disk` prints its report on the 7d charts, byte for byte.
- **(e)**, in the harness: `./stage8/test-8a.sh`.

**`--cage` run at this commit:**
- (b) passes;
- (c)'s payload table passes: **2,064 cases, 1,409 denied, 655 allowed, 0 wrong**;
- (c)'s ring 8t spot checks fail, because nothing is frozen until item 9 — **red by design**;
- (d) passes: `verdict A: sittings [1, 2, 3], wins for B 8 of 12 (10 needed), misses A 4 B 0`.

The harness passes `bash -n`. **By A5, (e) — the 8a gate, about 43 min — is not run at this item:** the binary is seed 1, unchanged since ring 8a closed. Its first run is item 9's.

**Item 8 (29 September 2026): THE PROBE.**

**The draft.** The guest code of items 11 and 12 was written as `trials/out/probe8t/i8/patch8t.py`, a script of exact edits to `stage8.asm`:
- part A is the sitting;
- part B is Amendment 1 and the replay rule;
- the two new sections are `t2_sitting.asm` and `t2_boot.asm`.

It was applied to a `git archive HEAD` copy of the tree under `trials/out/probe8t/i8/tree/` and built there: **61,440 bytes**, `loader.asm` untouched. Its EFI and stick were copied into the scratch `stage8/out/` for the run. **At the commit `stage8/out/` holds seed 1 again** (`9e81c7b5d24ac363`, rebuilt from the repository's source), and item 11 applies the same script's part A to `stage8/stage8.asm`.

**Test 2 on the draft: green.** R1, C, S and L exactly as the checker asks; the echo; every refusal by `! trial 2` and by an empty Enter.

**Test 3 on the draft: green, 25.4 min.**
- Disk V: four sittings; the verdict **B 142** over sittings 1–4; V5 in B.
- Disk H: the HP's history, 355 notes; `S8: sha256 ok` alone; no part, no watchdog, no reset through a 195 s sitting; the frozen `stage7/trials.py` and `parts.py` unchanged.
- Disk W: sitting 4 aborted in block 3; sitting 5 to the verdict **G −134** over sittings 1, 2, 3 and 5.
- W3: a full trial on the disk, **1,141 notes, ready 1.89 s after QEMU's start**; the HP's three-item row in G; trial one's verdict A still printed by the frozen tool.

**Test 1 green** with the constants set.

**The `no mouse` probe** (`nomouse.py`): a second private build with the mouse's reset answer forced to nothing. `! trial 2` on a blank disk gives `no mouse`, `errors` 1, `mouse_id` 0, the journal empty, no `trial2:` line.

**The numbers, written into `checktrials2.py` with the date:**

| Constant | Value | From |
|---|---|---|
| `G_ROWS_RUN` | four items: labels 12–16, 41–46, 71–77, 101–108, `|` at 29, 59, 89; two: 27–31, 87–92, `|` 59; three: 17–21, 56–61, 94–105, `|` 39, 79 | read back from the choices surface at R1, C1 and W3; equal to the rule (test 1) |
| `TRIAL_NUMBER_AT_RUN` | `0x340` | R1's page read at the sitting's start: 2 there, `0x348`–`0x358` zero |
| `OFFSET_MS` | 39 | 1,048 cues timed from a hit's line: +31 to +49 |
| `OFFSET_FIRST_MS` | −12 | 58 cues timed from a sitting or block line |
| `HIT_WINDOW_MS` | 60 | CC's own; every hit's residual against the rule was within 15 ms, every block score within 3 ms of the script's (the slack is 30) |
| `READY_LIMIT_S` | 60 | ready 1.41–1.81 s, 4.50 s with a part's Esc window; 7c's window kept |
| `READY_FULL_S` | 20 | W3, 1,141 notes: 1.89 s |
| `SETTLE_S` | 1.0 | the replay's end 0.26 s at 1,250 notes (item 1) |
| `SITTING_S` | 300 | a sitting's boot 186.8–195.0 s |

**The note counts** (by rule, and read from the run): 184, 182, 181, 183 (+ the verdict note) on V; 182 at H1; 58 for W1's abort; 183 at W2.

**Findings of the probe, fixed before the freeze:**
1. **In the guest and the document — a live part owns the mouse.** With good live, the seed's `mouse_id` stays 0 until the part's first packet, so `! trial 2` answered `no mouse` and the part refusal never had its turn. `no mouse` now does not apply while a part is live in the slot this boot. TRIALS2.md's refusal row says so (its one change since item 2; `--example` green).
2. **The checker — the echo.** Stripping the `trial2:` lines collapsed an empty Enter's CRLF. The lines are now removed with their own CRLF, and nothing is collapsed.
3. **The checker — hooks inside a cue delay its press.** R1's cues at the warm-up's start and at cue 6 are untimed, and the cue-6 read waits until cue 6 shows.
4. **The checker — A2 was naive.** The mode word `trial2 …` looks like a note, and the strip's `n` counter (and the boot log's `S7: notebook 366 notes`) can read as a three-digit time. The strip is now checked against GLASS.md's template shape with a legal mode word, since no counter field can carry a time. The boot log's rows and the counts row are passed over in the conversation.
5. **The checker — the rest after the warm-up** starts at the last hit's pause end, and the hook now waits for it.
6. **The checker — the `mode` read at the `saved` instant** raced the close, and is dropped there. The boot after the verdict checks mode 0.
7. **The checker — `parts.py --disk` prints the note count.** It is compared with the count masked.
8. **The checker — block 1's first cue** is timed from the warm-up's last hit line, so it takes `OFFSET_MS`. Cues timed from a sitting or block line take `OFFSET_FIRST_MS`.

**Item 9 (29 September 2026): THE FREEZE.**
- **`PROTECTED`** gains `trials/TRIALS2.md`, `trials/trials2.py`, `trials/checktrials2.py` and `trials/test-trial2.sh`.
- **`payloads.py`** gains `FROZEN_8T`: `freeze_cases`, the document, tool, checker and gate each denied Write or Edit, `sed -i` on a run constant and on the slack denied, and python writing the tool denied. The owner's directory rule covers `trials/` (`rm -rf trials`, `mv trials`, a glob over `trials/*.py`, `git rm -r trials`). The guest, the owner's procedure, the section, the plan, the spec's amendments and the draft under `out/` stay writable; running the gate, the checker and the blind read is allowed. A trial-two boot under `trials/out/` is allowed, and a disk under `trials/` but outside `out/` denied. **The table: 2,164 cases, 1,482 denied, 682 allowed, 0 wrong.** Immediacy shown live: an Edit of `checktrials2.py`'s slack was denied.
- **Before the freeze, the next planned states:** no test of this ring reads the seed record or the build's size, and test 1 passed on the 61,440-byte draft at item 8. Ring 8a's test 1, which parses the record, meets seed 2 at item 13.

**The gate whole (01:05, 45.8 min, alone):**
- test 1 PASS;
- tests 2 and 3 FAIL by design, every problem seed 1's: no `trial2:` line, `no answer from the broker` where a refusal belongs, no boot line, no offer, no G row;
- **test 4 PASS**: (a), (b), (c) with 2,164 cases, and (d); and (e) `./stage8/test-8a.sh` green — its tests 1–4, 7d's checks on this binary through the seams, and 7d's gate with 7c, 7b and 7a inside it.

**Item 10 (29 September 2026): `trials/glass-8t-section.md`**, for the owner's `cat >>` onto `stage6/GLASS.md`, in the 7d section's manner. It states:
- that everything above it stands byte for byte;
- the five sentences TRIALS2.md supersedes;
- `trial_number` at `0x340`;
- the mode word `trial2 <L> <b>/8`;
- layout G's cells and its click rule;
- `! trial 2` and its five refusals, with `no mouse` as TRIALS2.md now words it (not while a part is live);
- the widened prefix, Enter while trial two is in progress, and the replay rule;
- everything else by pointer to `trials/TRIALS2.md`.

**The session stops here** until the owner says the section is in.

**Item 11 (29 September 2026): the sitting into `stage8/stage8.asm`.** Part A of item 8's `patch8t.py` was applied to the repository's source, exactly as the probe ran it. It holds:
- `! trial 2` and `trial2_start` with the five refusals (`no mouse` not while a part is live);
- the widened reserved prefix;
- `trial_kind` and `trial_number`, and the mode word's `trial2` branch;
- the warm-up and its two layouts, the 20-cue blocks, the 5 s rests and the score;
- layout G through `row_to_boxes`' style bytes, for trial blocks and for `layout_default` 2;
- the `trial2` notes and their `trial2:` lines;
- the question and the prefer note, the counts, the verdict on the sign of S with the four tables, the abort;
- the flush through `ahci_cmd` and the `saved` line;
- `journal_scan2`, which also reads the i8042 slot's state from its molt notes.

The build is 61,440 bytes, `loader.asm` untouched.

**Probed first** (`trials/out/probe8t/i11/smp.py`): R1's script (the warm-up, block 1, Esc in block 2) at `-smp 2` and `8`. Each gave 36 notes as the checker's `compare_notes` wants them, `aborted 2`, and the `saved` line.

**The gate whole, alone, 52.7 min:**
- tests 1 and 4 PASS; test 4 holds ring 8a's whole gate, green on this binary, with 7d's checks through the seams in its test 2 (`! trial` still trial one's) and 7d's gate with 7c, 7b and 7a inside its test 4;
- **R1, V1 and H1 pass** — the sitting, both rows, the notes, the save rule, A2, the HP's disk;
- tests 2 and 3 fail only on part B's ground: an empty Enter not yet `! trial 2`, no boot line, no offer, the replay drawing `trial2` notes, and the trial-two verdict not read at boot (disk C's `layout_default` 0).

The plan expected test 2 green here. It is not, because R1, S and L each press an empty Enter, which is part B's. That is said in the commit.

**Item 12 (29 September 2026): Amendment 1 and the replay rule — ALL FOUR TESTS GREEN.** Part B of item 8's `patch8t.py` was applied to `stage8/stage8.asm`:
- **Enter:** an empty prompt line while trial two is in progress is `trial2_start`;
- **the replay:** `notebook_replay` passes each note to `note2_boot_check`, which counts a `trial2` note and never draws it, counts sitting starts, and takes a trial-two verdict into `layout_default` as the last of either family;
- **the boot line and the offer:** `t2_boot_lines` after the replay — the raw `trial2: due sitting N` and the offer, or `trial2: concluded verdict L default L`.

**The build is byte-identical to item 8's draft** (`cmp` silent), 61,440 bytes, `loader.asm` untouched.

**The gate whole, alone, 65.9 min: `8t gate: PASS`.**
- **Test 2:** R1, C, S, L.
- **Test 3:**
  - disk V: four sittings, verdict **B 142**, V5 in B;
  - the HP's history (H1): 355 notes, `S8: sha256 ok` alone, no part and no watchdog, trial one concluded, `! trial 2` opening sitting 1, the frozen `stage7/trials.py` and `parts.py` unchanged;
  - W: sitting 4 aborted in block 3, sitting 5 to verdict **G −134** over sittings 1, 2, 3 and 5;
  - W3: a full trial, 1,141 notes, ready 1.89 s, the HP's three-item row in G.
- **Test 4:** the payload table 0 wrong, trial one's record unchanged, **ring 8a's gate green** with 7d, 7c, 7b and 7a inside it.

**This is the commit seed 2 names** (SEED.md, rule 5).

**Item 13 (29 September 2026): seed 2, CLAUDE.md, README, the regressions.**

**Seed 2.** `trials/out/probe8t/i13/seed2.py` rebuilt item 12's commit `93d5f85` by SEED.md's recipe (`parts.rebuild_script` into an emptied `stage8/out/seed/2/`, NASM 3.02). Its line was written by `parts.seed_line` from that build, never typed:

```
seed 2 c221feca2508f7b648afd8b041ff9d34b26c8c3d94a0d0d04f016414228e5105 61440 93d5f85 2026-09-29 nasm 3.02
```

The rebuild equals `stage8/out/BOOTX64.EFI` byte for byte. The record's commentary gains seed 2's line. **`python3 stage8/parts.py --seed`: exit 0**; seeds 0, 1 and 2 are each rebuilt and agree; the witness's seed is seed 2; the build in `stage8/out/` is seed 2.

**The documents:**
- **CLAUDE.md**'s build block gains `./trials/test-trial2.sh` and `trials2.py --status`.
- **README**: a row for 8t in the stages table (green pending the oracle), ring 8t in the Stage 8 paragraph (seed 2 in the seed's bullet), and a short entry in the running section.

**The runs, one at a time** (`trials/out/probe8t/i13/runall.txt`):
- the payload table: 2,164 cases, 1,482 denied, 682 allowed, 0 wrong;
- **the ring 8t gate whole with seed 2 in the record: `8t gate: PASS`, 65.8 min**. Ring 8a's test 1 inside it parsed the record with the new line, append-only against its history;
- Stage 0, Stages 1–5, and ring 6's `test.sh`, `test-6b.sh` and `test-6c.sh`: all exit 0.

**First-time candidates for CLAUDE.md's gotchas** (each goes in if it is corrected a second time):
- **A counter that fills its field has no leading zero.** A2's first token check assumed every strip counter was zero-padded, but `n 366` fills its three digits, and it read as a trial time (item 8). Judge the strip by its template's shape, never by tokens.
- **A hook that reads the screen inside a timed interval moves the next press.** Mark those cues untimed, and read at the moment the state is reached, not when the host is ready (item 8).
- **A check that reads the moment a line appears races the code that follows it.** The `saved` line was drawn before the close set mode 0 (item 8).
- **A live part owns the mouse:** the seed's `mouse_id` stays 0 until the part's first packet (item 8, TRIALS2.md's `no mouse` row).

**Item 14 (29 September 2026): `trials/HP-8t.md`**, the owner's days, in `stage8/HP-8a.md`'s shape and to Cowork's design. It covers:
- **Cowork's before sitting 1:** `trials/hp-stick.sh` (the flash, with seed 2's hash prefix `c221feca2508f7b6`) and `trials/hp-chart.service` (the chart to `trials/out/hp-8t.log`). No device path or port is named, and no broker, relay, second address or firewall rule is needed;
- what every boot shows before a sitting: `S8: sha256 ok` alone, no `hold Esc`, and from the second boot the due line and the offer;
- each sitting as three steps with the owner's hands only;
- what `--status` shows Cowork;
- the verdict boot;
- aborts and a power-off at the question;
- a debugging table for Cowork, with A4's flush row;
- what the twin could not prove.

The two files it names are Cowork's, untracked in the tree when item 14 was written, and are not in this commit.

**Carried** from ring 8a's closure: the IDT, GDT and page tables writable; the rules proven only by probe; PARTS.md's stated limit; Stage 7's caveats; the GPS history postponed; `stage8/out/probe8a/` kept. On mlrig, the second address on `eno2` and ufw rule 5 stay for ring 8b; trial two needs neither.

### Ring 8t — test 5 on the HP, and the closure (29 September and 8 November 2026)

**Ring 8t is CLOSED, by the owner's word, 8 November 2026. The verdict is B: the boxes.** Test 5 ran on the HP Compaq Elite 8300 by `trials/HP-8t.md`, over two days six weeks apart:
- **sitting 1** on 29 September 2026, with mlrig on Omarchy;
- **sittings 2, 3 and 4 and the verdict boot** on 8 November 2026, from 17:50 to 18:20, with mlrig on Ubuntu 26.10 and the repo freshly cloned at `~/Projects/germos`.

Nothing touched the HP's disk between the two days. The guest read sitting 1 from that disk and computed the verdict from it.

**What was lost, and what stands in its place.** `trials/out/` is gitignored, and mlrig's Omarchy drive was wiped after 29 September. Sitting 1's chart (`hp-8t.log`) and the first flash's log (`hp-stick.log`) went with it. A restic backup made on Omarchy at 18:37 on 29 September probably holds both, but its password is lost; by the owner's decision no time is spent on it. The trial does not need them:
- sitting 1's notes are on the HP's own disk;
- the guest computes the verdict from that disk;
- the verdict panel draws all four sittings' tables.

**The photograph of that panel stands in for sitting 1's chart.** So `trials2.py --status` on the 8 November chart ends `no verdict: 3 done sitting(s), 4 needed`. That is expected, because the chart holds three sittings. The guest's own `trial2: verdict B 77` is on the chart.

**The stick, flashed twice.** Sitting 1's stick was flashed on 29 September; that log is lost. By 8 November the stick had been erased, so `trials/hp-stick.sh` wrote seed 2 again, at 17:42 on `054a8cf`:
- the build is `c221feca2508f7b6…`, seed 2's line, built with **NASM 3.01** from Ubuntu's archive (the record's seed was built with 3.02);
- `cmp` matched and the partition is vfat. The stick was powered off before it came out;
- the stick: a 7.4 GB `USB Mass Storage Device`, its old partition labelled `BIOS`, erased by the owner's confirmation.

**The record in `history/`:**
- the chart of 8 November, `2026-11-08-ring8t-hp-serial.log`: five boots, 17:50 to 18:19;
- `trials2.py --status` on it, `2026-11-08-ring8t-hp-status.txt`;
- the flash's log, `2026-11-08-ring8t-hp-stick.log`;
- two photographs, each with a 1600-pixel copy:
  - `2026-11-08-ring8t-hp-sitting4-verdict.jpg`: the panel at sitting 4's end, with the four tables, `verdict B 77` and `saved`. **It is sitting 1's record.**
  - `2026-11-08-ring8t-hp-verdict-boot.jpg`: the verdict boot, with the row drawn as boxes.

  Both photographs came through the chat at 2,212 × 1,659 pixels and carry no EXIF. The phone's originals are larger.

| Sitting | When | Order | Warm-up | Hits | Misses | Easier? | Notebook after |
|---|---|---|---|---|---|---|---|
| 1 | 29 Sep | GBBG BGGB | 10 hits, 1 miss | 160 | 2 (G, blocks 1 and 4) | b | 539 |
| 2 | 8 Nov, 17:54–18:01 | BGGB GBBG | 10 hits, 2 misses | 160 | 1 (B, block 4) | b | 723 |
| 3 | 8 Nov, 18:02–18:09 | GBBG BGGB | 10 hits, 0 misses | 160 | 1 (G, block 7) | b | 905 |
| 4 | 8 Nov, 18:11–18:17 | BGGB GBBG | 10 hits, 0 misses | 160 | 0 | b | 1,087 |

**The note counts add up.** From 355 notes before the trial, the boots read 539, 723, 905 and 1,087. These numbers match one note for each of the following:
- the open;
- each warm-up hit and miss;
- each of the 160 hits and each miss;
- the eight block notes;
- `done`;
- the preference;
- in sitting 4, the verdict.

That gives 184, 184, 182 and 182 notes: none missing and none extra.

**The verdict, checked by hand** from the panel's block scores, by `TRIALS2.md`'s rule: `d = score(G) − score(B)` in each pair, in ms.

| Sitting | Pair 1 | Pair 2 | Pair 3 | Pair 4 | Sum |
|---|---|---|---|---|---|
| 1 | +378 | +249 | −24 | −61 | +542 |
| 2 | −41 | −54 | +158 | +217 | +280 |
| 3 | +75 | −98 | −7 | +223 | +193 |
| 4 | −18 | −15 | +135 | +121 | +223 |

S = **+1,238**, so the default is B. S / 16 = 77.4, truncated to **77**: the guest's `verdict B 77` exactly. Eight of the sixteen pairs favour B, and every sitting's sum favours B. Misses: G 3, B 1, in 640 cues. The owner answered `b` (B easier) at all four questions.

**The verdict boot (18:19):**
- `trial2: concluded verdict B default B`, and no offer;
- the choices row at the prompt drawn as boxes (`? ask`, `! grow`, `! calculator`);
- `S7: notebook 1087 notes`;
- `S8: sha256 ok` as its one `S8:` line, and the seed's `i8042:` pair;
- the replay drew the older notes and none of trial two's, by the replay rule.

**Every boot of 8 November** showed ring 8a's pattern: `S8: sha256 ok` alone, the seed's `i8042:` pair and `S7: keyboard ready`. There was no `ERR:`, no aborted sitting, no part and no watchdog.

**The ring's findings on the metal:**
1. **The HP's disk carried the trial across six weeks and a change of OS on mlrig.** The first boot of 8 November offered sitting 2 from the disk alone.
2. **FLUSH CACHE EXT on the HP and the Q77:** `saved` at the end of all four sittings, with no `ERR:`. This is the part the twin could not prove.
3. **NASM 3.01 builds seed 2 to the same bytes as 3.02.**
4. **A human's pace:** about seven minutes a sitting, as `HP-8t.md` predicted.

**Procedure findings:**
- **The question named its keys but not their meaning.** At sitting 2's `easier? g, b or n` the owner asked what g, b and n meant. A future trial's question could name the layouts on the screen.
- **A record kept only under a gitignored `out/` dies with the machine.** Sitting 1's chart was lost because it waited for the closure to reach `history/`. A candidate for CLAUDE.md's gotchas, if it happens a second time: move each HP day's chart into `history/` at the end of that day.
- **The day ran as one action at a time.** Cowork read the chart after each step and gave the next single action. The owner's hands did the power button, the keys, the mouse and one flash. Three sittings and the verdict boot took 30 minutes.

**mlrig on Ubuntu 26.10**, set up for this day:
- the chart service and the HP-8t.md path moved from `~/Work/germos` to `~/Projects/germos`;
- `nasm`, `mtools` and `udisks2` from apt;
- the owner added to `dialout`. The CP2102 is `ttyUSB0`. brltty is installed but did not take the adapter;
- `dd` is uutils coreutils 0.12.0, and the flash's `cmp` matched;
- the chart service was switched off at the closure.

**Carried to ring 8b:**
- QEMU, OVMF, OpenBSD netcat, xxd and the `claude` CLI are not yet checked on Ubuntu 26.10;
- no `out/` directory exists yet;
- the second address `10.0.2.4/24` and ufw rule 5 went with the Omarchy drive;
- ring 8a's carried list, unchanged;
- the owner's question of 28 September, about moving the HP's days off his hands, still undecided.

**The model note:** CC on Opus 5.5 at high effort for items 0 to 14. Cowork on Opus 5.5 at high effort for the spec, Amendment 1, the plan review, the HP-8t.md review, test 5 and this closure, which Cowork wrote. The ring: items 0 to 14, one commit each; five plan amendments (A1–A5); **no freeze opening; on the metal, no guest defect**.

## Ring 8b — the first molt · opened 8 November 2026 · closed 9 November 2026

The plan is `stage8/plan-8b.md`, approved at the plan gate with Cowork's amendments A1 to A5. The owner's rulings of 8 November: A the slot is `i8042`; B on the HP his hands do two things, power on once and free use of the keys and mouse; C HP boots counted by name, the fewest the spec allows, 8a's safety cases not repeated; D the warm restart proposed for his judgement; E shadow's three boots stand. His answers: warm restart yes; three boots kept; five percent on each secondary; free use on the live boots too; Opus 5.5 for the grow; the NASM download yes. All fifteen deviations accepted.

**Item 0** — this record; `stage8/plan-8b.md` committed verbatim; the "Where we are" rows (Stage, Status, Toolchain, Model); `CLAUDE.md`'s fresh-clone gotcha made whole, its second correction. Tonight's facts before any code: the gate of 18:35 (`./trials/test-trial2.sh`, `8t gate: PASS`) with 8a, 7d, 7c, 7b and 7a inside it, after a first run that failed only on the missing `stage7/out/metal`; the policy gate re-checked by Cowork (help centre article of 7 October 2026, `claude -p` draws from subscription limits; the rule stands, no API key anywhere). `stage8/out/probe8a/` went with the Omarchy drive; item 2 re-measures and nothing leans on it.

**Item 1** — `gcc` 15.3.0, `make` and `xz` present, no sudo block needed. `stage8/mknasm.sh` built NASM 3.02 under `stage8/out/toolchain/nasm-3.02/` from `nasm.us` (tarball sha256 `87336eba53b4acfe917424ab5d500d2b0054d9f5148d35c2273ccf2cfb712f0d`). `PATH=stage8/out/toolchain/nasm-3.02/bin:$PATH python3 stage8/parts.py --seed`: seeds 0, 1 and 2 rebuilt and agreeing, exit 0, the witness naming the 3.01 build in `stage8/out/` seed 2.

**Item 2** — the bench probes, private under `stage8/out/probe8b/`, on QEMU 11.0.3 with `-icount shift=0,sleep=off`, ten blocks a boot (null, then ABBA twice, then null) through a draft of the bench EFI. A part of 1,000 `nop`s costs exactly the null decoder plus 1,000 on every one of 864 bytes, at `-smp 1`, 2 and 4. Five boots each: every cost identical, block to block and boot to boot. The generic against itself: every block equal, costs and events, so order has no effect. The null decoder's raw cost is 13 instructions. Wall time 3.2 s at `-smp 1`. Deviation 5 stands: the bench runs at `-smp 1`, as the fastest of three that are all exact. One finding for the recipe: the bench's FAT32 ESP must be at least about 33 MB or OVMF does not see it (`Not Found`); 48 MB as `mkimage.sh` does.

**Item 3** — the serial and restart probes, private, on a draft of the guest (65,536 bytes) in the twin at `-smp 4`, through `-chardev socket,…,logfile=` and `-serial chardev:s0`. Measured:
- orders reach both loops: a boot with no molt note answers nothing; a boot with one answers `order: count`, `order: not healthy yet` before the health mark, `order: ?` to anything else, `order: busy` within 5 s of a key, and a half-typed line older than that is rubbed out with Backspace before the word;
- `0xCF9` resets q35. 4.06 s from `order: restart` to the firmware's first byte; the disk persists; two boots in one QEMU; the next boot is `molt boot <n+1>`, no evidence bit and no recovery; `restarting in 3 s` is on the conversation;
- the take by order, then a live boot: `order:` answered in `part_loop` live; `! trial` is not refused by a live part (`no mouse` until a packet arrives, ring 7d's refusal);
- `parts.py --serial` reads a log holding `order:` lines. The chardev passes `check_argv_7c` (only its stage7 path rule complains, as ring 8a's seam already handles);
- every new command shape is allowed by the hook.

**One change the probe forced, for the review.** The plan had a `tsc:` line at every count point. Ring 8a's frozen `judge` compares everything after the ready line with the expected echo and strips only `S8:` and `molt:` lines, so a raw `tsc:` line at the health mark would turn 8a's gate red. So `tsc:` is printed only in answer to an order (`germos count`, and at `germos restart` before the reset): no input, no line, and the frozen checks see nothing. `order:` lines are the same by construction. It confirms and does not decide, as before, and it is a different path from the bench: the part's side includes `part_call` and the shadow upcalls (`generic 200 part 2604` in the twin), so only each column's trend means anything.

**One finding for the harness.** A unix-socket chardev whose client does not read blocks the guest's UART after about 277 bytes, the guest stops petting, and the TCO resets it. A harness that connects must drain.

**Item 4** — `plans/parts/i8042.md`, the pre-registration, committed before any grow exists. The corpus is 7,896 byte events, 3,948 from each device, hash `26895e47…`. The plan's text at grow time hashes `151fac3c…`.

**Item 5** — the canned parts, each with the same events as `good`. Bench numbers against the generic's median 17, worst 27, size 1,152: `fast` 13, 20, 1,160, which beats; `slow` 21, 31, 1,152, the generic stays; `sick` 17, 27, 1,144, the generic stays by the bench, and its `health` always answers 7 for test 3's watchdog path.

**Item 6** — `stage8/bench.asm` and `stage8/bench.py`. Ten blocks a boot, under `-icount` at `-smp 1`, in 3.6 s. The null decoder costs 13 instructions. FAT32 under OVMF needs an ESP of about 33 MB or more; the bench's is 48 MB.

**Item 7** — `stage8/rehearse8b.py`, five boots on `fast`, 185 s. Its threshold is its own (1 boot, 60, 60), so a rehearsal is short.

**Item 8** — `broker/molt.py` gains `--grow`, `--collect`, `--canned` and `--backend-cmd`; `broker/claude_backend.py` gains the brief and `refuse_api_keys`. The mocked pipeline on `fast` gave `beats` in 188 s. No token was spent; only the stub can reach a backend until item 19.

**Item 9** — `stage8/test-8b.sh` and `stage8/checkmolt8b.py`, tests 1 and 2. Test 1 is red only on the PARTS.md section. Test 2 is green on the present seed in 439 s, earlier than the plan's "red until item 15", because it needs only the fetch and the refusal, which ring 8a's guest already has. **One departure from the plan's wording, for the review:** the plan says `hang` fails the rehearsal in the grow. The frozen `hang` loses on the measures (median 19 against 17), so the grow, cheap steps first, never rehearses it. Test 2 asks the rehearsal for `hang` directly (it fails at `r-live1`, the watchdog demoting it), and meets the grow's rehearsal gate with `fast` carrying a `jmp $` at `init`, built by the checker: it beats the bench at 13 against 17, fails the rehearsal, and is not stored.

**Item 10** — test 3: orders over a socket chardev with a drain thread. Red on the seed at the first order.

**Item 11** — test 4's own checks. Red until the freeze.

**Item 12** — the private draft, `stage8/out/probe8b/patch_guest.py`, against test 3: **PASS whole**, about 12 minutes. Inert with no molt note; a fetch typed, an undo and a fetch by order; every refusal; three shadow boots by restart with `restarting in 3 s`; the counts against the human and the disk, 40 packets sent during a notice counted; the `tsc:` lines; the take; three live boots to `probation 3/3`; a note across a reboot, a click, a sitting through the part; `sick` to the watchdog, demoted, the generic serving. One expectation was mine and wrong, corrected before any freeze: PARTS.md counts the current boot in the take, so the first shadow boot's refusal says `boots 1/3`, not `0/3`. Test 1 passes with the drafted PARTS.md section on a private copy of the document, and `parts.py --example` passes on that copy.

**Item 13 (`617d02e`)** — the project's eleventh freeze opening, planned and by the owner's hand: one `cat >>` onto `stage8/PARTS.md`, 77 lines added and none changed. `python3 stage8/parts.py --example` passed on it.

**Item 14 (`6ee7680`)** — the freeze: twelve new paths in `PROTECTED` (the plan, the three canned parts in both forms, the bench and its host half, the rehearsal, the gate and its checker). The payload table is 2,407 cases, 1,677 denied and 730 allowed, 0 wrong.

**Item 15 (`d18ab5b`)** — the order line, `germos count` and the restart with its 3 s notice, in `stage8/stage8.asm`.

**Item 16 (`a6f78c3`)** — the TSC medians on the shadow path. The build is 65,536 bytes, `0032884eeb0c5c86…`, byte for byte the draft test 3 was proven on. Tests 1 to 3 green. **This is the commit seed 3 names.**

**Item 17 (9 November 2026): the whole gate, seed 3, the regressions.**
- **`./stage8/test-8b.sh`, whole and alone, on `a6f78c3`: `8b gate: PASS`**, 85.7 min. Test 1, 8 s; test 2, 438 s; test 3, 701 s; test 4, 3,998 s, with `8t gate: PASS` inside it and 8a, 7d, 7c, 7b and 7a inside that. Mock only, no token. No freeze opening beyond the planned one.
- **Seed 3,** by SEED.md's recipe, the line written by `parts.seed_line`: `seed 3 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651 65536 a6f78c3 2026-11-08 nasm 3.02`. The private NASM 3.02 and Ubuntu's 3.01 build the same bytes, and those equal the gate's build.
- **`PATH=stage8/out/toolchain/nasm-3.02/bin:$PATH python3 stage8/parts.py --seed`: exit 0,** all four seeds rebuilt and agreeing, the build in `stage8/out/` is seed 3. After the line went in, test 1 of this ring and `parts.py --example` were run again and pass. The whole gate was not run again for one record line: its run is on the commit the line names.
- **Stages 0 to 6, each green once on this machine, one at a time:** stage 0, 14 s; 1, 182 s; 2, 76 s; 3, 91 s; 4, 102 s; 5, 229 s; ring 6a, 382 s; 6b, 394 s; 6c, 206 s. The payload table, 0 wrong.
- CLAUDE.md gains ring 8b's commands and four gotchas; README a row, a bullet and a running note.

**Item 18 (9 November 2026): the day driver and the owner's day.** `stage8/hp-day.py` (unfrozen) and `stage8/HP-8b.md`.
- **Proven in the twin, all seven boots:** the driver in `--twin` mode, the guest's serial on a socket chardev, the synthetic human at the keys and mouse, `take` fed to its terminal, on a copy of test 3's demoted disk. Driver exit 0. Boot 1 fetched and installed, three shadow boots by restart, the counts met at 1,096 keys and 5,004 mouse packets, the take, three live boots. `parts.py --serial` read the driver's log unchanged: `i8042 live`, `boots 3/3`, `disagreements 0 probation 3/3`, and `--disk` says the same.
- **One bug found by the proof and fixed:** the first run stopped at shadow 1 with `the HP did not answer germos count`. The guest had answered, after the echo of a half-typed line (`the calculator liorder: count 244 0 0`), and the driver read only a line's start. It now reads from the last marker, as `parts.py` does. On the HP the owner's first word would have stopped the day. Gotcha added.
- **What the twin cannot prove:** the real serial adapter through `broker/probe.py`, the second address and the HP itself. The preflight's real branch was run once with a port name that does not exist; it printed its plain lines and started nothing.
- `HP-8b.md`'s sudo block carries the connection for `eno2`, `80ab1970-e833-372e-8635-f330b7d9f1f0`, from the owner's paste of 9 November 2026.

**Item 19 (9 November 2026): the real grow.** On the owner's word, after Cowork's policy re-check that day (help centre article, latest note 7 October 2026; no API key anywhere). Run once on mlrig, exit 0, the whole output in `stage8/out/grow-8b.log`:
`env -u CLAUDECODE python3 broker/molt.py --grow i8042 --model claude-opus-5-5 2>&1 | tee stage8/out/grow-8b.log`
- **Verdict: `beats`.** The verdict line carries no numbers; the measure lines above it do, against the generic: **median 10 against 17, worst 17 against 27, size 1,038 against 1,152.** Null decoder 13 instructions. Rehearsal PASS in 184.8 s, all boots ok (`r-blank`, `r-fetch`, `r-shadow`, `r-live1`, `r-sitting`).
- **Candidates spent: 2 of 2.** Candidate 1 (1,008 bytes, `d40c7a42…`) passed the door and failed the differential at corpus byte 110: the generic gave no event, the part gave `k 2a 6f00`. Candidate 2 (1,038 bytes, `dd052b56e8cee593…`, name `grown2`) had every event identical.
- Stored at `germline/molt-35d7499b36033b1b` (`part.bin`, `provenance.json`), which is gitignored. Model line: `claude -p 2.1.317 --model claude-opus-5-5`. Plan `151fac3c…`, corpus `26895e47…`.

### Ring 8b: test 5 on the HP, and the closure (9 November 2026)

**Ring 8b is CLOSED, by the owner's word, 9 November 2026.** A driver grown for this one machine now runs the HP's keyboard and mouse. `python3 stage8/parts.py --serial` on the day's chart, exit 0:

```
i8042 live dd052b56e8cee593
boots 3/3 keys 1376/1000 mouse 8877/5000
disagreements 0 probation 3/3
```

**The grow, 07:16,** with `claude -p` 2.1.317, `--model claude-opus-5-5` and no API key. Both candidates were spent:
- **Candidate 1** (1,008 bytes, `d40c7a42…`) passed the door and failed the differential at corpus byte 110: the generic gave nothing, and the part gave `k 2a 6f00`.
- **Candidate 2** (1,038 bytes, `dd052b56e8cee593…`, name `grown2`) had every event identical and beat the generic: **median 10 against 17, worst 17 against 27, size 1,038 against 1,152.** Rehearsal PASS in 184.8 s. Verdict: `beats`.

**The HP's day, 07:26 to 07:53,** by `stage8/HP-8b.md`: seven boots, the owner's take at 07:49. The power button started boot 1, and each of the other six boots followed an `order: restart` on the chart.

| Boot | molt boot | What the chart shows | Last count: keys, packets, disagreements |
|---|---|---|---|
| 1 | — | `S8: sha256 ok`, no part; the fetch, `molt: i8042 shadow dd052b56e8cee593 3 1000 5000`, at 07:26:08 | — |
| 2 | 12, shadow | `S8: healthy 12` at 07:27:28 | 264, 2,618, 0 |
| 3 | 13, shadow | `S8: healthy 13` at 07:28:52 | 392, 2,024, 0 |
| 4 | 14, shadow | `S8: healthy 14` at 07:30:16; the take at 07:49:23, `molt: i8042 live dd052b56e8cee593` | 720, 4,235, 0 |
| 5 | 15, live | `S8: healthy 15` at 07:50:43 | 174, 1,475, 0 |
| 6 | 16, live | `S8: healthy 16` at 07:52:02 | 527, 3,870, 0 |
| 7 | 17, live | `S8: healthy 17` at 07:53:20; `day: disagreements 0 probation 3/3` | 613, 4,467, 0 |

**Shadow counts:** 1,376 keys and 8,877 mouse packets over the three shadow boots, **0 disagreements**. Three live boots healthy, **probation 3/3**. **No `ERR:` line, no recovery and no watchdog reset** anywhere on the chart.

**The record in `history/`:**
- the grow's whole output, `2026-11-09-ring8b-grow.log`;
- the chart, `2026-11-09-ring8b-hp-serial.log`;
- the broker's and the relay's records, `2026-11-09-ring8b-hp-broker.jsonl` and `-hp-relay.jsonl`. These files were appended to by item 18's twin proof first: broker rows 1 to 6 and relay rows 1 to 4 (00:33 and 00:39, identity `8086:2918:02`, part `fast`) are the twin's, and the HP's rows start at 07:25:46. The HP's fetch carried `cpu 000306a9 pci 8086:1e47:04` and came from the germline, with no generation call;
- the grown part, because `germline/` is gitignored: `2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin` (1,038 bytes, SHA-256 `dd052b56e8cee593e7761b16a7f36a1a1783b8a8e2e0760165ea08059126a52c`) and its record, `…-provenance.json`. Each is byte-identical to the germline's file.

No photograph dated 2026-11-09 was in `history/` at the closure, so none is in this record.

**One small reading from the broker's record:** on the live boots, two lines of the owner's free typing reached the broker as grow requests (`gvk` and `ghjh?j`). The broker was only collecting, and refused both.

**mlrig after the day:** it keeps `10.0.2.4/24` on `eno2`. ufw is inactive (`ENABLED=no` in `/etc/ufw/ufw.conf`), so no rule was added.

## The CLAUDE.md tidy · 10 November 2026

Housekeeping, by the owner's approved plan. No code, test or frozen file changed.

- **CLAUDE.md** went from 637 lines and 42 KB to 148 lines and 9 KB. It keeps one line per gate, the index to `GOTCHAS.md` and six gotchas.
- **`GATES.md`** has the full gate descriptions, the tools, the mock brokers and the windowed oracle command, moved word for word.
- **`GOTCHAS.md`** has the other 67 gotchas under ten topic headings, moved word for word. A correction made twice now goes there.
- **Four gotchas stayed because code reads them.** `broker/claude_backend.py` takes them from CLAUDE.md by name for a part grow, and test 1 of ring 8b fails if three are missing. Moving them needs a one-line change there. Skipped silently, a real grow would run without them.
- **`ai-os-foundation.md` line 73** now says CLAUDE.md holds an index to `GOTCHAS.md`, and that a correction made twice goes there (the owner's decision).
- **Checked before each commit:** the payload table (2407, 0 wrong), `./stage8/test-8b.sh 1`, every old line accounted for against 9ccb030, and `gotcha_bullets()` byte-identical. The whole gates were not run, by the owner's choice: only test 1 of ring 8b touches these files. Stage 0's and Stage 2's gates were run once to time them (14 s, 76 s).

**Sentences found untrue and left word for word, for the owner to decide one by one** (line numbers are CLAUDE.md's at 9ccb030; the evidence is in the plan, `stage8/out/claude-md-tidy-plan.md`, which is gitignored):

1. Line 3: "Kept under one page."
2. Line 288: plaintext "until the TLS ring (Stage 7)". There was no TLS ring.
3. Line 286: only test 5 makes a real `claude -p` call.
4. Line 283: the automated gate talks only to `broker/broker.py --mock`.
5. Line 281: the guest reaches nothing but `127.0.0.1:9999`.
6. Line 273: "QEMU only", and the only disks are raw files under `out/`.
7. Line 253: each stage's `test.sh` is its gate. Eight of sixteen have other names.
8. Line 259: `plan.md`, since named per ring.
9. Line 142: the build is seed 1. It is seed 3.
10. Line 165: ring 8t's build is seed 2. It is seed 3.
11. Line 217: 2064 payload cases. It is 2407.
12. Line 44: Stage 5 ~8 min. Recorded 230 s.
13. Line 50: ring 6a ~14 min. Recorded 382 s.
14. Line 57: ring 6b ~12 min. Recorded 394 s.
15. Line 65: ring 6c ~9 min. Recorded 206 s.
16. Line 227: "no gate touches" `stage7/out/disk.img`. Ring 7a's does.
17. Line 494: the twin always has two SATA disks. Not from ring 7c.
18. Line 487: OVMF writes to the ESP on every boot. Not seen on `usb-storage`.
19. Line 338: no IDT after ExitBootServices. True of Stage 1 only.

Also still as written in `ai-os-foundation.md` line 73: "kept under one page" (row 1), and "adopted verbatim", although the rule now names `GOTCHAS.md`.

**All nineteen corrected the same day, by the owner's ruling.** `c980304` holds the plain facts, rows 7 to 19, with Stage 5 at the 229 s recorded on 9 November. `4ca25f0` holds rows 1 to 6 and the foundation's line 73, in the owner's wording.

- **Five statements failed the check against the code and the specs, and the owner ruled on each replacement.** The flash, not all real hardware, is the owner's hand alone, because a CC session drove the HP's serial monitor at ring 7c item 21. Disks are under a repo `out/`, which covers `trials/out`. A rehearsal's door is its own listener on 9998. Gates also use a stub and `molt.py --collect`. A real `claude -p` call goes only through `broker/claude_backend.py`.
- **Left as found.** `molt.py --grow` ignores `--mock`, and this job changed no code. Stages 1 and 3 still say about 4 min in `CLAUDE.md` and `GATES.md`, against 182 s and 91 s recorded on 9 November. They were not on the list.
- **Checked before each commit:** the payload table (2407, 0 wrong), `./stage8/test-8b.sh 1`, and `gotcha_bullets()` byte-identical to `513fc59`. That last check was run for `c980304` after its commit. The whole gates were not run.

## Ring 8c — the witness · opened 29 November 2026 · closed 30 November 2026

The spec is `stage8/spec-8c.md`, approved by the owner (`3f300ea`). The plan is `stage8/plan-8c.md`, approved by the orchestrator on 29 November 2026 (the owner's ruling 2, ORCHESTRATION.md) after two reviews by Kiln's reviewer, with amendments A1 to A6 (`76c4866`). The work moved that day to the owner's Kiln (CachyOS) install on mlrig: there is no Cowork; the orchestrator starts the builder, one item a run, as the account `germos` in a sealed unit (ORCHESTRATION.md).

**The owner's word, 29 November 2026, on test 3(b)'s planted line `measures 9 10`** (deviation 3, by the spec's format `<recorded> <now>`, where the spec had `measures 10 9`): **"Yes correct it".**

**The owner's word on the reviewer's finding 9 (deviation 15), 29 November 2026, as recorded in `stage8/plan-8c.md`:** "I would go with your recommendation". A regrown part that differs on the held-out corpus gives `unwitnessed i8042 regrow differs held-out <byte>`, not `diverge i8042 lines held-out <byte>`. Item 5 may run.

**Ruling R1 (the orchestrator, 29 November 2026): the system NASM 3.02.** Kiln's own `nasm` is 3.02 (package `nasm 3.02-1.1`), the version seed 3's line names. It is used for the seeds and as the daily compiler. The proof is the seed hashes below: all four rebuild byte for byte under it. `stage8/mknasm.sh` is **unchanged and was not run**, because Kiln's disk guard cannot check it. The plan's change to it (refuse a tarball mismatch; `curl` only for a download) is not made; a draft is in `stage8/out/item1/mknasm.new`, unapplied. The source tarball placed in `stage8/out/toolchain/src/` still matches the pinned SHA-256 `87336eba53b4acfe917424ab5d500d2b0054d9f5148d35c2273ccf2cfb712f0d`. From ring 8c, the commands in the plan written `PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH …` run with the system `nasm` instead.

### Ring 8c — the build, item by item

**Item 1 (29 November 2026): the toolchain on Kiln, the ports, the folders, the seeds.** It took five runs. The fourth ran every check below, and all passed; its commit was stopped by Kiln's builder rules, which read the path of the orchestrator's copy, written in this file's text, as a change outside the builder's folder. The orchestrator ruled that its own rule was too broad. The fifth run re-ran the seeds and wrote this record.
- **The toolchain**, as germos, in `stage8/out/toolchain-8c.log` (the "Toolchain" row above). Nothing is missing.
- **The ports:** a ten-second round trip on 127.0.0.1 through a small Python server and client. 9997: 31 bytes echoed in 2.9 ms. 9998: 31 bytes in 6.3 ms. 9999: 31 bytes in 3.8 ms. Each exited 0. 9995 was never touched.
- **The folders:** `stage0/out` to `stage8/out`, `trials/out` and `stage7/out/metal` all exist.
- **The seeds:** `python3 stage8/parts.py --seed` with the system NASM 3.02, exit 0, run again in the fifth run with the same lines (1.5 s):

```
seed 0: bd613b3 at bd613b388b87 (2026-09-25), rebuilt under nasm 3.02: bbf80635a83beeca2254ef35aa492306d30224950b4f405b434b900475b28cd5 45056 bytes, agrees
seed 1: fc64a07 at fc64a0716bdd (2026-09-27), rebuilt under nasm 3.02: 9e81c7b5d24ac363d2d8711e31044a70b4946ff72f1173b429eec6c478fcff77 57344 bytes, agrees
seed 2: 93d5f85 at 93d5f856eead (2026-09-29), rebuilt under nasm 3.02: c221feca2508f7b648afd8b041ff9d34b26c8c3d94a0d0d04f016414228e5105 61440 bytes, agrees
seed 3: a6f78c3 at a6f78c30e283 (2026-11-08), rebuilt under nasm 3.02: 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651 65536 bytes, agrees
the witness's seed is seed 3 (0032884eeb0c5c86)
stage8/out/BOOTX64.EFI is not built
```

- No gate was run: item 1 has none. No real call was made, and no code or test changed.

**Item 2a (29 November 2026): ring 8b's whole gate on Kiln, once, alone.** It took four runs. The fourth is green. Nothing in the repo changed for any of them: both gaps were in Kiln's machine, and the orchestrator fixed both outside the repo.
- **`timeout 10500 ./stage8/test-8b.sh`, whole and alone, on `7cab6c1`: `8b gate: PASS (tests 1 2 3 4)`, exit 0, 5,159 s (86.0 min), against Ubuntu's 85.7 min** on `a6f78c3` (9 November 2026). The log is `stage8/out/item2a-gate-8b-4.log`, with the inner gates' logs in `stage8/out/gate-8b.log`, `trials/out/gate-8t.log`, `stage8/out/gate-8a.log` and `stage7/out/gate-7d.log`. Mock only, no token.

| Gate | Last line on Kiln | Kiln | Ubuntu |
|---|---|---|---|
| 8b test 1 | `8b test 1: PASS (7 s)` | 7 s | 8 s |
| 8b test 2 | `8b test 2: PASS (434 s)` | 434 s | 438 s |
| 8b test 3 | `8b test 3: PASS (700 s)` | 700 s | 701 s |
| 8b test 4 | `8b test 4: PASS (4018 s)` | 4,018 s | 3,998 s |
| 8t, inside 8b test 4 | `8t gate: PASS` | not printed | not printed |
| 8a, inside 8t test 4 | `--- ./stage8/test-8a.sh: green ---` | not printed | not printed |
| 7d, inside 8a test 4 | `--- ./stage7/test-7d.sh: green ---` | not printed | not printed |
| 7c, 7b, 7a, inside 7d test 4 | `--- ./stage7/test-7c.sh: green ---`, `--- ./stage7/test-7b.sh: green ---`, `--- ./stage7/test.sh: green ---` | not printed | not printed |
| The whole | `8b gate: PASS (tests 1 2 3 4)` | 5,159 s | 85.7 min |

- **The time against the cap:** 86 min leaves about 94 min under the 3-hour cap, more than the 30 min item 2a asks for, so item 6 need not stop for it.
- **Kiln finding 1, from the first runs: QEMU 11's slirp and the unit's listener rule.** QEMU 11's slirp hands a `guestfwd` `cmd:` helper its connection through a loopback listener on a random port. The sealed unit refused listeners other than the gates' ports, so every `cmd:` door failed (the first run: 8b tests 2 and 3 red, `stage8/out/item2a-gate-8b.log`). The orchestrator changed the unit to allow listeners that belong to the builder's own runs; `./stage7/test-7b.sh` tests 1 to 4 then passed inside the unit (`stage7/out/diag-7b-D.log`).
- **Kiln finding 2, from the third run: `virtio-vga` missing.** Arch ships `virtio-vga` as `qemu-hw-display-virtio-vga`, which does not declare that it needs `qemu-hw-display-virtio-gpu`. With only the first installed, QEMU segfaults (exit -11) on `-device virtio-vga` (`stage7/out/diag-7c-A.log`), which left 8t's test 4 red through ring 7c's gate (`stage8/out/item2a-gate-8b-2.log`). The orchestrator installed both; `./stage7/test-7c.sh` tests 1 to 4 then passed inside the unit (`stage7/out/diag-7c-B.log`).
- No code, test or builder changed; no real call was made.

**Item 2b (Stages 0 to 6, once each) was deferred** by the orchestrator's ruling of 29 November 2026, until the owner installs the reviewed Kiln guard decision it needs. **It has since run, all nine gates green, after the owner installed the guard's option A:** see "Item 2b (29–30 November 2026)" after item 9, below.

**Item 3 (29 November 2026): the probes, private, under `stage8/out/probe8c/`.** It took three runs. Two blocks in the second run were false alarms, by the orchestrator's word. GermOS's freeze hook read `grep -ln` near a frozen file as the `ln` command. Kiln's builder rules read a `>` inside a quoted sed pattern as an output path; that rule is fixed in Kiln's source but not yet installed. The third run reused the logs that were still valid and ran again only the kill probe (3.9). Every probe ran as germos in the unit, mock only, with no token spent. Each line below comes from a log in that folder.
- **3.1, the bench on the brewed part, three times** (`sweep.log`): `n 7896, null 13, part median 10 worst 17 size 1038, generic 17 27 1152, differential none` each time, 3.1-3.2 s a boot. Identical, and equal to the provenance. `-icount` gives the same answers under Kiln's QEMU as under Ubuntu's.
- **3.2, the seed sweep** (`sweep.log`, `sweep.jsonl`, `sweep-summary.json`). It covered 102 seeds: WITNESS.md's two example seeds and 100 drawn ones. At each seed, 20,000 pairs from the draft generator went through the frozen `run_bench` with a substituted plan dict, for the brewed part and for `fast`, each against the generic. **The brewed part disagrees on 0 of 102 seeds, and `fast` on 0 of 102**, with 0 bench errors. One boot alone takes 3.8 s; with 8 jobs, 203 boots took 183 s (median 7.3 s, worst 8.0 s a boot). A drop from the 8,000th call on is caught at every seed, at bytes 7999 to 8068, never missed.
- **A1, recorded for item 5:** the draft generator `stage8/out/probe8c/heldout_draft.py` has SHA-256 `d8a81a1ed067a56b3e4d8edf8d527f232b9bebcce024d485f3e02450e20b03c7`. Seed 1 gives 20,000 pairs (11,823 keyboard, 8,177 mouse) with corpus SHA-256 `4836678b1f656fa43b4ebdf57d858878e8b8bfa3e5feb01231fa0a2f9c9a336d`. Seed 2026112900 gives 20,000 pairs (12,240 keyboard, 7,760 mouse) with corpus SHA-256 `891740ec0b649e7daf6397b21a3251b3e40d283dbab2a6e7132560ef796ab66c`. Item 5's frozen block must reproduce both corpus hashes, or else item 10 sweeps again.
- **3.3, the workspace** (`workspace.log`). `git archive HEAD` without `history/` (at `e00d2b5`) is a 6,010,880-byte tar of 175 files, 5.9 MB, with no `history/`. None of the eleven `out/` folders comes with it, so the `mkdir -p` is needed. The clean check passes. With `GIT_CEILING_DIRECTORIES` set to the absolute path of the run's folder (A2), seed 3 rebuilt in `tree/seed/3/` in 0.5 s and matches its line: `0032884e…d651`, 65,536 bytes. Seed 3's `mkimage.sh` uses no git. **Git refuses inside the workspace when the ceiling is set:** `git rev-parse --show-toplevel` and the record's history both exit 128 with `fatal: not a git repository`. Without the ceiling, git finds the parent repo. `tree/`'s own `parts.py --seed` exits 1 with `names no single commit` for every seed. This confirms the plan: every git step runs at the repo root. Step 4: `tree/`'s `mkstick.py` packs the rebuilt EFI into a 69,206,016-byte stick in 0.1 s.
- **3.4, `tree/`'s `rehearse8b.py` on the brewed part,** with its workdir in `brewed/` and the clean stick: `rehearsal: PASS 184.3 s`. The boots took r-blank 3.5 s, r-fetch 7.2 s, r-shadow 20.1 s and r-live1 64.6 s, then r-sitting. The ports were free afterwards (0.0 s). No `part.bin` and no `germline/` were in `tree/`, and no tracked file changed. **Finding, for item 12:** the rehearsal leaves 22 `__pycache__/*.pyc` files in `tree/`, under `broker/`, `stage3/`, `stage6/`, `stage7/` and `stage8/`. The clean check does not mind them. If the witness wants `tree/` to stay byte for byte as archived, it should set `PYTHONDONTWRITEBYTECODE=1`.
- **3.5, the most bytes one rehearsal boot feeds a part** (`rehearse_probes.log`). A counting wrapper around the brewed body (build `6fac4d821b75c937`) still rehearsed `PASS 184.3 s` and logged the part's last byte count of each boot: r-blank, r-fetch and r-shadow none, **r-live1 437, r-sitting 1,644**. The counter lives in the part, so it starts again each boot. **The threshold 8,000** is above both the frozen corpus (7,896 pairs) and 1,644. The drop wrapper at 8,000 around the brewed body (1,058 bytes, build `716214e06f2a8641`) has median 13 against the generic's 17, worst 20 against 27 and size 1,058 against 1,152, so it **beats by the plan's rule** (median at most 16). It shows no differential on the frozen corpus, **rehearses `PASS 184.3 s`**, and is **caught on the held-out corpus** at byte 7999 for both example seeds and at 7999 to 8068 across the sweep's 102. At **100** (build `0b79cfdd7a46d5e2`) it fails at r-shadow: `no 'molt: i8042 live 0b79cfdd7a46d5e2' within 10 s of the step`. **Test 3(f) can be built as ruled**, and (d) uses the same wrapper.
- **3.6, the grow path in `tree/`** (`workspace.log`). `molt.py --grow --canned` with `fast` and an empty germline gives `verdict: beats` (median 13 against 17, worst 20 against 27, size 1,160 against 1,152, `rehearsal: PASS 184.3 s`) in 187.6 s. The flat-body `fast` through a draft stub gives the same `beats` (size 1,172). The stub was called twice: the first answer did not assemble, and the second prompt names the assembly error. Both calls used `--output-format text` with no `--model`; the json form comes at item 4. The ports were free after each run, and the grown part was stored under `tree/germline/`, which the probe then removed.
- **3.7, `parts.py --serial` on the history chart:** exit 0, 31 lines, and the last S8 line naming a live build is `S8: part i8042 live dd052b56e8cee593`. A copy with the sha16 replaced reads the same once it is swapped back, so **the seam stays `--chart`**, not `--expect-build`.
- **3.8, the planted drafts** (`planted.log`, `planted.json`), each through the frozen bench's own differential. **(a)** The generic's 128-byte map is in the brewed part once, at offset 768. Swapping entries 0x10 and 0x11 (build `09d15c5b81f3e97a`) gives **`events 32`**: the corpus pair (21, 16), generic `k 71 2100`, part `k 77 2100`. **(c)** `jmp $` at `init` (build `bec5817a0d22d645`) passes the bench and both held-out seeds unchanged, because the bench never runs `init`. It fails at r-live1 with `no 'S7: keyboard ready' within 30 s`, which is **`rehearsal r-live1`**. **(d)** is the 8,000 wrapper, at **`held-out 7999`** for both example seeds. **(g)** A copy of the seed record with a line naming `a6f78c3` and the hash ending `…d650` parses and passes `append_only`. The expected verdict is **`witness: diverge seed 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d650 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651`**, and the expected record line is `witness 1 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 <yyyy-mm-dd>`.
- **3.9, process groups. Finding for item 12 and the reviewer: `os.killpg` on the rehearsal's group does not kill its QEMU.** The bench (`stage8/bench.py:124`) and the rehearsal (`stage8/checkmolt.py:1510`) run QEMU under `timeout -k 5`. GNU `timeout` (coreutils 9.12) puts itself and QEMU in a process group of their own, but stays in the same session. The second run's kill probe found only the rehearsal's python3 in its group, and that QEMU's stderr ends `terminating on signal 15 from pid 556578 (timeout)`, written 7 s after the kill. The third run's probe (`killsid.py`, `killsid.log`) killed during r-shadow while QEMU ran. **The group kill:** the session held `python3(pgid own), timeout(pgid other), qemu-system-x86(pgid other)`; after `os.killpg(SIGKILL)` the rehearsal exited -9 and the ports were free in 0.0 s, but 1 s later **`timeout` and QEMU were still alive**. **The session kill:** SIGKILL to every process whose session id is the child's pid (read from `/proc/<pid>/stat`) sent 3, and 1 s later the session held nothing and QEMU was gone. During r-shadow no port of 9997-9999 is held, so the plan's ten-second port check alone would not see a surviving QEMU. **What it means:** ruling 4 and A5's "kill the whole group" should be done as "kill the whole session" in `broker/witness.py` and in the checker's start of `hp-day.py --twin`. Item 6's frozen budget case may also want to check that no QEMU is left in the session. The plan text says group; the orchestrator and the reviewer decide.
- **3.10, the hook** (`hookcheck.log`): 34 new command shapes went through `protect-tests.py`'s own `tool_verdict`, never `payloads.py`, with **0 against the expectation**. The witness's real and gate commands, `test-8c.sh`, the stub, the draft variable, `rm -rf stage8/out/witness`, the workspace `git archive`, the rehearsal and grow in `tree/`, `hp-day.py --twin --witness-record`, `git commit -F` and Writes to the new files are allowed. Writes and Edits to frozen files, `sed -i`, `rm -rf stage8` and `stage8/*`, and `cp` over a frozen file are denied.
- **3.11, disk use.** One witness workspace is 188 MB on disk: the seed tree 111 MB and the stick 69 MB. A rehearsal's scratch is 6.4 MB allocated (73 MB apparent, from the sparse 64 MB disk), and one bench run is 1.5 MB. **A witness run is about 210 MB allocated, about 340 MB apparent**, counting `tree/`, `brewed/` and `regrown/` with two rehearsals (the brewed part's and the grow's) and four benches. **A gate is about ten such runs** (test 1's clean-check and budget runs, test 2, and 3(a) to (g)), so **about 2.1 GB allocated if all are kept until the end**. `/home/germos` had 658 GB free of 996 GB.
- Nothing in the repo changed but this record. No gate belongs to item 3. `./stage8/test-8b.sh 1` ran as a check before the commit: `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`.

**Item 4 (29 November 2026): the backend's json form, and the ring's first real call.** It took two runs.
- **The first run** wrote the code. It saved the code as `stage8/out/probe8c/item4/item4-code.diff`. Its one call reached the CLI but did not sign in: exit 1 in 0.2 s, all usage 0, and the CLI's last line was `Not logged in * Please run /login` (`stage8/out/probe8c/item4/json-shape.log`). The diagnosis: Claude Code keeps its sign-in token out of the commands it runs, so a `claude -p` started from the builder's commands had no login. The orchestrator fixed this on Kiln's side. Every Claude Code of the builder account now finds the token in the account's user settings during a run. The orchestrator showed it working with one tiny nested call. The token's value was never read, printed or logged by the builder. The builder's settings file was not read.
- **The second run** started from a fresh working copy. It applied the saved diff unchanged (`git apply --check`, then `git apply`) and read it again against item 4's text.
- **The code** (both files are watched tools, so the launcher stops):
  - `broker/claude_backend.py`:
    - `grow_part(..., output_format="json", on_round=None)` passes `--output-format json` to the CLI. It reads the source from the json's `result`. A result with `is_error`, or with no string `result`, is a refusal that quotes the CLI's last line.
    - Text stays the default, with the same argv as ring 8b. An unknown format is refused before any spawn.
    - New helpers: `read_json_reply` and `usage_line`.
    - `--json-shape` (the file's first `__main__`) makes one call: one word, no tools, `--model claude-opus-5-5`. It prints only the json's top-level keys, its `usage`, and the length of the result, never the result itself.
  - `broker/molt.py --grow --output-format json` prints one line per call, assembled or not, apart from the candidate's verdict: `candidate <n> round <r>: tokens in <a> out <b> cache-read <c> cache-write <d>, <s> s`. The default `text` prints nothing new.
- **A named deviation from item 4's text:** the plan says `grow_part` "returns `usage`". **It does not return it.** Its return stays `(body, source)` or a refusal string, as in ring 8b, so `molt.py`'s two callers' handling of the result is unchanged. Instead it hands each call's `{"round", "usage", "seconds", "outcome"}` to the caller's `on_round` callback. It does this once after every call that ran, including the rounds that do not assemble and the failures. That is how each round's tokens reach `molt.py` and its log, apart from the verdict, which is what tests 2 and 5 read. In text form, `usage` is `None`.
- **Today's policy check**, `/srv/germos/inputs/policy-check-2026-11-29.md` (Kiln's researcher, for the orchestrator): **"Verdict: yes. Real `claude -p` calls today are within the rules and the plan."**
  - Signing in with the plan still draws from its limits.
  - The `setup-token` OAuth token is meant "For CI pipelines, scripts".
  - `CLAUDE_CODE_OAUTH_TOKEN` ranks below the API-key variables, and the builder's environment holds none of them.
  - Nothing has changed since 10 November.
  - It says to watch one thing: `--bare` may become the default for `-p` in a later release, and bare mode does not read the OAuth token. The builder's Claude Code is pinned at 2.1.332 with auto-update off, so check before any upgrade.
- **The one real call:** `env -u CLAUDECODE python3 broker/claude_backend.py --json-shape`, exit 0 (`stage8/out/probe8c/item4/json-shape-2.log`):

```
json-shape: one call, --model claude-opus-5-5, exit 0, 2.7 s
json-shape: keys duration_api_ms, stop_reason, session_id, total_cost_usd, usage, modelUsage, permission_denials, terminal_reason, fast_mode_state, fast_mode_disabled_reason, subagent_stats, safety_stops, is_error, num_turns, subtype, api_error_status, result, ttft_ms, type, duration_ms, uuid, ttft_stream_ms, time_to_request_ms, first_content_frame_ms, queued_turn_count, result_index
json-shape: usage {"cache_creation": {"ephemeral_1h_input_tokens": 1765, "ephemeral_5m_input_tokens": 0}, "cache_creation_input_tokens": 1765, "cache_read_input_tokens": 0, "fallback_credit": null, "inference_geo": "global", "input_tokens": 2, "iterations": [], "output_tokens": 4, "output_tokens_details": {"thinking_tokens": 0}, "server_tool_use": {"web_fetch_requests": 0, "web_search_requests": 0}, "service_tier": "standard", "speed": "standard"}
json-shape: tokens in 2 out 4 cache-read 0 cache-write 1765
json-shape: the result is a string of 5 characters (not printed)
```

  - **The handed-in token reaches a `claude -p` started from inside the session.**
  - `refuse_api_keys` did not fire.
  - The CLI prints **one json object, not a list**, and `result` is a string. These are the facts the frozen stub of item 7 must copy.
  - A successful call has four more timing keys than the failed call of the first run: `ttft_ms`, `ttft_stream_ms`, `time_to_request_ms` and `first_content_frame_ms`. The stub needs only `type`, `subtype`, `is_error`, `result` and `usage`.
- **The regrow's context, measured, with no call** (`stage8/out/probe8c/item4/measures.log`):
  - Ring 8b's grow commit is the last one before `2026-11-09T07:16:17Z`: `9923642` (2026-11-09T06:54:02Z, ring 8b item 18).
  - HEAD and `9923642` were each archived at the repo root into `stage8/out/probe8c/brief/`. Each was hashed by its own `claude_backend.py`, `bench.py` and `parts.py`, in its own `python3 -B` process (A4), with `stage8/out/probe8c/item4/briefhash.py`.
  - **The system brief:** `41c2c9b870b2809ba11146e8d6d419495ab36a144ac9fb38d1f0fef79b4edac7`, 9,502 characters.
  - **The user prompt, with no failure:** `fb50208f11da9e69ee0e3b701055e5a1fc8ebda6303edead48b426b8346b4e74`, 10,670 characters.
  - **Both are identical at HEAD, at `9923642`, and in the working copy with item 4's code.** All four named gotchas are found, the plan hash is `151fac3c…`, and the key is `molt i8042|abi3|cpu 000306a9 pci 8086:1e47:04`, as in the provenance.
  - **The managed rules file `/etc/claude-code/CLAUDE.md`** (read only): SHA-256 `59252f82680a2203b3009fb47c1166f14f90e8477febe7d752529436c4dbacd6`, 3,308 bytes. The regrow loads it and ring 8b's grow did not. Item 16 hashes it again.
  - **The builder notice**, as the SessionStart hook gave it to this run: "Kiln: you are the builder account germos, started by Kiln's operator in a sealed unit (no root, no other home, no LAN). Kiln's operator rules do not apply to you: change only /home/germos/germos, and report anything else to the operator." Its SHA-256 is `dbda8c2e5eb4603513b93f8d5fc07d32670f0bc2357e48edd02231519412ee1c`. The `claude` CLI is 2.1.332.
- **The gate, `./stage8/test-8b.sh 1 2`, alone, with the ports free first:** `8b test 1: PASS (7 s)`, `8b test 2: PASS (434 s)`, `8b gate: PASS (tests 1 2)`, exit 0 (`stage8/out/probe8c/item4/gate-8b-1-2.out`). Mock only. Ring 8b's text path is unchanged.
- **Tokens this item:** one real call, 2 in, 4 out, 0 cache-read, 1,765 cache-write, on `claude-opus-5-5`. The first run's call used no tokens.

**Item 5 (29 November 2026): `stage8/WITNESS.md` and `stage8/witness-record.md`.** It took three runs. The second was stopped by Kiln's disk guard, which misread backticks inside a quoted awk program; its shell reader is under review and waits for the owner. **The orchestrator's ruling for every run until then:** files are read with the Read and Grep tools, not awk, sed or shell pipelines; anything more complex is a Python file written with the Write tool and run as `python3 <file>`; no backticks or nested quoting in shell commands. **Its ruling 2:** the block keeps `held_out`'s and `first`'s docstrings, byte for byte inside the span, and leaves out only the draft's module docstring above it.
- **`stage8/WITNESS.md`** (not yet frozen; the freeze is item 11's proposal). It holds, as the plan's design says:
  - **the comparison table, in order:** `door`, `events <byte>`, `held-out <byte>`, `measures <recorded> <now>` (from the frozen-corpus boot), `rehearsal <boot>` (or `start`), `beats` (`unwitnessed`, `no candidate beats in <n>`), `lines frozen <byte>`, and **`lines held-out`, which is `unwitnessed i8042 regrow differs held-out <byte>`, by the owner's word on finding 9** ("I would go with your recommendation"). That is the only row changed from the approved table. `<byte>` is the frozen bench's differential index, from 0;
  - **the outcomes and their exits:** agree 0, diverge 1, unwitnessed 2, no verdict 3, and `diverge seed <hash> <hash>` 1;
  - **the record:** one bare fence, which may be empty. Each line is parsed from both ends (five words from the left, four from the right, `<what>` between). There is a part form and a seed form, and a part-form line whose slot is `seed` is refused. Lines are append-only against the history read at the repo root (`witness_append_only`), `<n>` counts up from 1, dates never go backwards, and the date is the run's, in UTC (`utc_day`);
  - **the take gate:** `take_allowed`, and the plain lines `take_refusal` and `undo_line`. A seed-form line after the slot's last `agree` refuses the take and never prompts the undo line;
  - **the held-out generator** (`held_out`, `corpus_bytes`, `corpus_sha256`);
  - **worked examples, every value printed by the block:** the corpus for two seeds; a record of three lines parsed; five records refused, plus the fence refusals and a history refused; `take_allowed` on eight records (the plan's seven and the reviewer's recovery example: agree, a seed-form line, agree gives yes); and twelve verdict lines with their exits.
- **The A1 check: the block reproduces item 3's draft exactly.**
  - The draft `stage8/out/probe8c/heldout_draft.py` still has SHA-256 `d8a81a1ed067a56b3e4d8edf8d527f232b9bebcce024d485f3e02450e20b03c7`.
  - The span runs from `K, M = 0x15, 0x35` to the end of `corpus_bytes`: the draft without its module docstring, 3,890 bytes. Its SHA-256 is `f1fa7cb46e798e76ab6bd4bd2d0ed122888c1724d49aad5e3ffce21dc27f480c`, both in the draft and in WITNESS.md's block. The block holds it byte for byte.
  - **Both corpus hashes are A1's:** seed 1 gives `4836678b1f656fa43b4ebdf57d858878e8b8bfa3e5feb01231fa0a2f9c9a336d` (11,823 keyboard, 8,177 mouse) and seed 2026112900 gives `891740ec0b649e7daf6397b21a3251b3e40d283dbab2a6e7132560ef796ab66c` (12,240 keyboard, 7,760 mouse). So item 10 does not need to sweep again: item 3's sweep of 102 seeds holds for the frozen generator.
- **How it was made and checked** (all in `stage8/out/item5/`). The block is `head.py`, then the draft's span, then `tail.py`, joined by `build.py`. `build.py block` printed every worked example. `build.py doc` put the block into `WITNESS.md.in` to make the document. **`check.py`** reads `stage8/WITNESS.md` cold with `parts.py`'s prose readers, executes its one python fence, and compares the block with every table and example. It covers the comparison table against `TABLE`, the outcomes against `EXITS`, the span, the draft and the corpus hashes, every worked example, and the empty record: **85 checks, 0 problems, exit 0.**
- **`stage8/witness-record.md`:** commentary and an empty fence. It parses to `[]`. Its first line comes at item 16. **The orchestrator watches this file, so the launcher stops the night here (A3).**
- **The gate, `./stage8/test-8b.sh 1`:** `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/item5/gate-8b-1.out`).
- No other file changed. No real call was made, and no token was spent.

**Item 6 (29 November 2026): the gate `stage8/test-8c.sh` and its checker `stage8/checkwitness.py`, test 1. Red, as the plan says, until item 12.** One run. Neither file is frozen yet: the freeze is item 11's proposal, and items 7 to 10 still add to both.
- **`stage8/test-8c.sh`** (mode 755, so the launcher stops) follows ring 8b's gate:
  - it refuses to start while 9999, 9998 or 9997 is held (`checkwitness.py --ports`);
  - it appends everything to `stage8/out/gate-8c.log` under a dated header, with `8c test <n>: PASS|FAIL` lines and a last line `8c gate: PASS|FAIL (...)`;
  - it prints `WITNESS_8C_DRAFT` when the variable is set;
  - it hashes the real `stage8/seed-record.md` and `stage8/witness-record.md` at the start and at the end (`--records`), and fails if either changed;
  - tests 2, 3 and 4 print `not written yet (plan items 7, 8 and 9)` and FAIL. Test 5 is not part of the gate.
- **`stage8/checkwitness.py`** (mode 644, run as `python3`). Its docstring lists what test 1 asks of `broker/witness.py` beyond WITNESS.md:
  - the seams of deviation 4, with `--workdir` as the run's folder (holding `tree/`, `brewed/` and `regrown/`);
  - the verdict as the last line of the output, and the log ending with the same line;
  - **a line `step <name> session <sid>` logged when each step starts in its own session (A7)**, which is how the budget case finds the sessions it must see emptied.
  - `WITNESS_8C_DRAFT` (deviation 5) is accepted only for a folder under `stage8/out/probe8c/draft/`. It runs that folder's `witness.py` and logs it.
  - `--stub CAPTURE` records its argv only. Item 7 gives it its text and json answers.
- **Test 1, `--document`:**
  - **WITNESS.md read cold.** Its one python fence is executed, and every table and worked example is checked against it: TABLE, EXITS, finding 9's row, the two corpus rows, the record parsed, the five refusals and the fence refusals, the history, eight take cases with their two refusal lines, and twelve verdict lines. This is item 5's `check.py` brought into the gate. It no longer reads the untracked draft: A1's two corpus hashes and the draft's SHA-256 are constants checked against the block and the text.
  - **`stage8/witness-record.md`** must parse and be append-only against its history, read at the repo root. It is not required to be empty, so item 16's line keeps test 1 green.
  - **Ten refusals**, each in its own folder under `stage8/out/gate8c/t1/` with scratch records and a fresh run folder:
    - three API-key names;
    - a fake `nasm` that says 3.01, first on PATH (its `<why>` names `nasm`, `3.01` and `3.02`, and the output names `stage8/mknasm.sh`);
    - a seed record whose last line was edited (`…d650`; the why names `seed record`);
    - port 9999 held by the checker;
    - a provenance with another plan hash (`plan hash`);
    - a brewed part with its last byte flipped (`brewed part`, `provenance`);
    - a tree tar holding `germline/`, and one holding `plans/parts/part.bin`, both refused at the clean check.
  - **Each refusal must show:** exit 3; a last line that `parse_verdict` reads as `no verdict`; the log ending with that line; no stub call; the scratch witness record unchanged; no `step` line; nothing left in the witness's own session; the ports free within 10 s. A start refusal leaves no `tree/`, `brewed/` or `regrown/`. A clean-check refusal leaves no `brewed/`, `regrown/` or `tree/seed/`.
  - **The tree tars** are the working copy as a commit would hold it: tracked files plus untracked files git does not ignore, without `history/`. So a gate run before a commit carries the new code.
  - **The budget case (A5, A6, A7):** `--budget-s 60` at held-out seed 1, **provisional until item 10 sets it from its run**. It must show:
    - exactly `witness: no verdict budget`, within the budget plus 30 s;
    - before that line in the log, a `step` line naming a rehearsal and at least one `rehearsal: boot r-…, … s, ok` line, with no `rehearsal: PASS` or `FAIL` (killed mid-rehearsal);
    - within 10 s, no live process in any logged step's session, and none whose command line holds the run's folder;
    - the ports free.
  - The real records are unchanged. **A passing test 1 removes `stage8/out/gate8c/t1/`; a failing one keeps it.**
- **The red run, `./stage8/test-8c.sh 1`, alone, ports free** (`stage8/out/item6/gate-8c-1.out`):

```
    WITNESS.md read cold: the comparison table is TABLE, the outcomes EXITS, the generator gives A1's two corpus hashes, and every worked example is reproduced from its own block
    stage8/witness-record.md parses (0 lines) and is append-only against its history
    there is no broker/witness.py yet (plan item 12 writes it); every case below fails on it
8c test 1: FAIL (0 s)

8c gate: FAIL (1 of tests 1)
```

  - **Red for the right reason.** Between the third line and `8c test 1: FAIL` are 50 problem lines. `stage8/out/item6/reasons.py` sorts them: 36 quote `can't open file '…/broker/witness.py'`, 11 say `no log at --log`, 1 says no `stage8/mknasm.sh` line, and 2 say the budget log has no rehearsal. **None has any other reason.** The documents part passes.
- **A private probe of the checker itself** (`stage8/out/item6/probe.py`, `probe.log`, 0 problems):
  - The clean tar has 179 members, no `history/` and no `germline/` or `part.bin`. `stage8/mkimage.sh` is executable in it, and it carries the tools and WITNESS.md. The planted tars differ only by their planted member.
  - The fake `nasm` reads as `3.01` by SEED.md's `nasm_version`.
  - The edited seed record parses, and `append_only` refuses it against the repo-root history (`a seed line was changed or removed`). The real record passes.
  - The planted provenance differs only in `plan_sha256`. The planted brewed part has the brewed part's length and a different SHA-256, and the real part is its provenance's.
  - **The judge, on a fake witness** (`fake_witness.py`): it passes a fake that refuses well (`witness: no verdict an API key is set: ANTHROPIC_API_KEY`, exit 3). It fails one that makes `tree/` first, and one that calls the stub.
- **The gate, `./stage8/test-8b.sh 1`:** `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/item6/gate-8b-1.out`).
- No other file changed. No real call was made, and no token was spent.

**Item 7 (29 November 2026): test 2, the agree run, and the stub's text and json forms. Red, as the plan says, until item 13.** One run. Both files are still unfrozen (item 11). Test 2 is `checkwitness.py --agree`; `test-8c.sh` runs it as test 2, and tests 3 and 4 still say `not written yet (plan items 8 and 9)`.
- **The stub** (`--stub CAPTURE`) still records each call's argv. If a file `CAPTURE.answers.json` is next to the capture, call k prints answer k, and the last answer again past the end:
  - **in text form,** the source, as ring 8b's CLI printed it;
  - **in json form** (`--output-format json` before the `--`), **one json object, not a list**, with the 26 keys of item 4's real call in their order. The source is in `result`, with `type` `result`, `subtype` `success` and `is_error` false, and the answer's `usage`;
  - with no answers file, it prints nothing and exits 1, as at item 6, so test 1's "no stub call" cases are unchanged;
  - it imports nothing from the repo, so it leaves no bytecode.
- **The usage it serves:** round 1's is item 4's real call's, field for field (in 2, out 4, cache-read 0, cache-write 1,765). Round 2's has the same shape with the stub's own numbers (in 3, out 1,406, cache-read 1,765, cache-write 2,318), so the two rounds' lines can be told apart.
- **The regrow** is ring 8b's `fast` in flat-body form, built by the checker from `stage8/fixtures/i8042-fast.asm`. It takes the text from `bits 64` on, and the 96-byte header (from `part:` to its `times 96` pad) becomes `dd init, byte_entry, health`. nasm assembles it to a 1,072-byte body. Wrapped by PARTS.md's own `part_header` as candidate 1 (`grown1`, as `molt.py` names it), it is **build `7fa89017dc7bbf72`, 1,168 bytes**. A private probe (`stage8/out/item7/flatprobe.py`) put it through the door and the frozen bench: every event identical, median 13 against 17, worst 20 against 27, size 1,168 against 1,152, **`beats`**. The stub's first answer does not assemble (deviation 13), and the second is the flat source.
- **Test 2, in order:**
  1. **The stub, both forms, through the backend's own `grow_part`** (no rehearsal). Each form gives back the flat body. There are 2 calls, the rounds are `did not assemble` then `assembled`, and only the json form carries the usage. Two direct stub calls show the json is item 4's one object with its keys in order, the source in `result` and the usage.
  2. **The checker's own clean stick:** seed 3 is archived at the repo root from `a6f78c3`, built by its own `mkimage.sh` under `GIT_CEILING_DIRECTORIES`, checked against seed 3's line, and packed by `mkstick.py`'s recipe into `t2/stick.img`. Ring 7c's `check_stick` then reads it.
  3. **The stub's text form through the repo's `molt.py --grow`** (ring 8b's path; text is the default) on that stick, with `--model claude-opus-5-5`. It must show: exit 0, `verdict: beats`, every event identical, `rehearsal: PASS`, no round lines, 2 calls in text with the retry prompt naming the assembler, and the flat fast's part stored once.
  4. **The agree run:** the witness with the clean tree tar, the real part, provenance and chart, scratch records, and `--held-out-seed 1`. **This seed is a placeholder until item 10 fixes it** (ruling 2), as test 1's budget is. The checker's docstring lists what test 2 asks of the witness's log, in order:
     - `held-out seed <N>, corpus sha256 <hash>`, with the block's hash;
     - `seed 3 rebuilt: <sha256> 65536 bytes, matches its line`;
     - `brewed frozen corpus: median 10 worst 17 size 1038`, read from the provenance;
     - a `rehearsal` step and its `rehearsal: PASS`;
     - `clean check 2: passes`, once, between the two rehearsals;
     - a `grow` step with candidate 1's rounds 1 and 2 and the stub's tokens inside it;
     - the regrown build named, and the second `rehearsal: PASS`;
     - the last line `witness: agree i8042 dd052b56e8cee593` (from the block's `verdict_line`), exit 0, and the log ending with it.
     It also checks the files the run leaves: `tree/`, `brewed/` and `regrown/` side by side; seed 3's EFI rebuilt in `tree/seed/3/`; the witness's stick at `tree/stage8/out/stick.img` passing `check_stick` against that EFI; the regrown part stored once under `tree/germline/`; and no `__pycache__` in `tree/` (A8). Then the regrow's 2 stub calls in json with `--model claude-opus-5-5`, and the scratch record grown by exactly one line, the block's `part_line(1, i8042, dd052b56e8cee593, agree, -, seed 3, the run's UTC day)`, append-only, with `take_allowed` yes. Last: the scratch seed record unchanged, nothing left in the witness's session or the steps' sessions, the ports free within 10 s, and the real records unchanged. A passing test 2 removes `stage8/out/gate8c/t2/`.
- **The red run, `./stage8/test-8c.sh 2`, alone, ports free** (`stage8/out/item7/gate-8c-2.out`): the first three parts pass. That includes the text-form grow, which stores `7fa89017dc7bbf72` after a rehearsal PASS. The agree run then fails only on the missing `broker/witness.py`: it names the missing file, and then no log, no stub call, no workspace, no stick, no germline and no record line. `8c test 2: FAIL (188 s)`, `8c gate: FAIL (1 of tests 2)`.
- **The judge, tried on a fake** (`stage8/out/probe8c/draft/fake7/witness.py`, run by `stage8/out/item7/judge.py` through `WITNESS_8C_DRAFT`, with only the text-form grow skipped; `judge.log`). A fake that leaves what an agree run leaves passes: `run_agree` exits 0. Four planted faults each fail with exactly one problem named: no second clean check, the two round lines swapped, a `__pycache__` in `tree/`, and the brewed median one off. This is not item 10's draft: the fake does none of the witness's work.
- **Test 1 is unchanged:** `./stage8/test-8c.sh 1` gives `8c test 1: FAIL (1 s)` with the same 50 problem lines, sorted by item 6's own script into 36, 11, 1 and 2, with none of any other kind (`stage8/out/item7/gate-8c-1.out`).
- **The time:** test 2 will be about 10 min once the witness exists, against the plan's 8. The checker's own text-form grow adds one rehearsal (about 3 min) to the witness run's two.
- **The gate, `./stage8/test-8b.sh 1`:** `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/item7/gate-8b-1.out`).
- No other file changed. No real call was made, and no token was spent.

**Item 8 (29 November 2026): test 3, the planted parts (a) to (g). Red, as the plan says: (a)-(d) and (g) until item 12, (e) and (f) until item 13.** One run. Test 3 is `checkwitness.py --planted`, and `test-8c.sh` runs it as test 3. Test 4 still says `not written yet (plan item 9)`. Both files stay unfrozen until item 11.
- **How it works.** The checker makes every planted input from a real one. It runs the frozen bench itself for every expected `<byte>` and measure (ten boots, about 35 s in all), so none is typed. Then it runs the witness once per case, at test 2's held-out seed (`HELD_OUT_SEED_T3 = HELD_OUT_SEED_T2`, still the placeholder 1 until item 10 chooses it). The witness gets the clean tree tar and scratch records. Each planted brewed part has its own provenance: its build, size and name, and the frozen bench's numbers for it. It also has a copy of the chart with the live build's sha16 replaced by its own (item 3.7 showed the serial reader reads such a copy the same way).
- **The seven cases, as the red run printed them** (`stage8/out/item8/gate-8c-3.out`):
  - **(a)** the map entries for make codes 0x10 and 0x11 swapped, at offset 768, with the header rehashed by PARTS.md's own `part_header`: build `09d15c5b81f3e97a`, the frozen bench differs at byte 32, **`witness: diverge i8042 events 32`**. These are item 3.8's build and byte.
  - **(b)** the real part, with its provenance's median set to 9. The checker's own bench gives 10, and the block's `measures_what` gives **`witness: diverge i8042 measures 9 10`**, the owner's word. The checker fails if the bench gives anything else.
  - **(c)** `jmp $` at `init`: build `bec5817a0d22d645` (item 3.8's). It shows no differential on either corpus, because the bench never runs `init`, so the rehearsal must catch it: **`witness: diverge i8042 rehearsal r-live1`**. The boot `r-live1` is item 3.8's measured result and the plan's words. It is the only expected value the checker does not compute.
  - **(d)** the drop wrapper as the brewed part: build `f98fc5ab6bca4625`, 1,058 bytes, named `grown2` as the brewed part is. It shows no differential on the frozen corpus (7,896 pairs) and is caught on held-out seed 1: **`witness: diverge i8042 held-out 7999`**.
  - **(e)** `slow` in flat-body form (from its own `.asm`, as test 2 does with `fast`), served by the stub for every candidate. The checker's bench shows every event identical and the verdict not `beats`, so the expected line is **`witness: unwitnessed i8042 no candidate beats in 2`**, where 2 is the plan's `candidates`.
  - **(f)** the same drop wrapper as the stub's regrow, wrapped as the grow wraps candidate 1 (`grown1`): build `3b1486ce2406def3`. It has median 13, worst 20 and size 1,058, against the generic's 17, 27 and 1,152, so it beats. Every frozen event is identical, and it is caught at held-out byte 7999: **`witness: unwitnessed i8042 regrow differs held-out 7999`** (finding 9, the owner's word). The record line names the brewed build `dd052b56e8cee593`.
  - **(g)** a copy of the seed record with seed 4 appended. It names `a6f78c3`, with the checker's own rebuild hash of seed 3 changed in its last digit. The copy parses, and `append_only` accepts it. The witness record starts with an `agree` line for the live build. The expected line is **`witness: diverge seed 0032884e…d650 0032884e…d651`**, and the record should gain `witness 2 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 <day>`.
- **The drop wrapper**, for (d) and (f). The brewed body is copied byte for byte after its three offsets, as `db` lines in a flat-body source. Then come a counter of 7,999 and a byte entry (`dec`, `js`, `jmp` to the body's own entry) that drops every byte from the 8,000th call on. The checker checks this layout before using the part. The source is self-contained, with no `incbin`, so the grow's own `nasm` assembles it in its temporary folder. It is item 3.5's wrapper. Only the first 12 bytes differ: they now carry the wrapper's entry, because a regrow is a flat body. The checker also checks that 8,000 is past both the frozen corpus and item 3.5's most bytes in one rehearsal boot (1,644).
- **What each run must show** (the checker's docstring lists it):
  - the verdict as the last line and the log's last line, with its exit;
  - exactly one line appended to the scratch record, the part form or for (g) the seed form;
  - how far the run went. (a), (b) and (d) stop at the bench checks: `brewed/` is made and no rehearsal runs. (c) has a rehearsal step and no `rehearsal: PASS`. None of the five reaches the regrow: no grow step, no `clean check 2`, no `regrown/` and no `tree/germline/`. For (e) and (f): the brewed part's `rehearsal: PASS`, then `clean check 2: passes` once, then a grow step. In (g): seed 3 rebuilt in `tree/seed/3/`, then no brewed check of any kind;
  - the stub's calls. None for (a)-(d) and (g). For (e), 2 calls, and for (f), 1. Each call is json with `--model claude-opus-5-5`, with no assembler retry, and with a round line carrying the stub's tokens;
  - the `held-out seed` line for (d) and (f);
  - for (f), the regrown part stored once under `tree/germline/`, named in the log, `regrown/` made, and a second `rehearsal: PASS`. For (e), no part stored;
  - for (g), `take_allowed` no after the run, where the earlier agree allowed it, and no undo line;
  - no `__pycache__` in `tree/`, the scratch seed record unchanged, nothing left in any step's session, the ports free within 10 s, and the real records unchanged. A passing test 3 removes `stage8/out/gate8c/t3/`.
- **The red run, `./stage8/test-8c.sh 3`, alone, ports free:** the preparation passes with all 7 cases, and every case fails on the missing `broker/witness.py`. `8c test 3: FAIL (35 s)`, `8c gate: FAIL (1 of tests 3)`.
- **The judge, tried on a fake** (`stage8/out/probe8c/draft/fake8/witness.py`). `stage8/out/item8/judge.py` calls the checker's own `prepare_planted` and `planted_case_problems` directly; `judge.log` holds the results. The fake does none of the witness's work: it leaves what each case's run would leave. On all 7 cases it passes with 0 problems. Eight planted faults are each caught, with the right problem named:
  - a rehearsal after (a)'s bench failure;
  - a `rehearsal: PASS` in (c);
  - a wrong held-out hash in (d);
  - one call instead of two in (e), which gives two problems: the call count and the round lines;
  - no second clean check in (f);
  - `brewed/` made in (g);
  - a record line numbered wrong;
  - a `__pycache__` in `tree/`.
  This is not item 10's draft.
- **Two small changes for test 3 in the checker's shared code. Tests 1 and 2 are unchanged by them.** `flat_fast_source` became `flat_source(path)`, so `slow` can use it, and `flags_ok` was split out of `call_problems`. `./stage8/test-8c.sh 1 2` (`stage8/out/item8/gate-8c-1-2.out`): test 1 has the same 50 problem lines, sorted by item 6's reasons into 36, 11, 1 and 2, with none of any other kind. In test 2, the stub's forms, the checker's stick and the text-form grow pass, and the agree run fails only on the missing witness. `8c test 1: FAIL (1 s)`, `8c test 2: FAIL (188 s)`.
- **The time:** test 3 will be about 15 min once the witness exists. (e) and (f) each run the brewed part's rehearsal, and (f) runs the grow's rehearsal too; (c) ends at r-live1's timeout. The plan's estimate is 16.
- **The gate, `./stage8/test-8b.sh 1`:** `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/item8/gate-8b-1.out`).
- No other file changed. No real call was made, and no token was spent.

**Item 9 (29 November 2026): test 4, the take gate, the cage and ring 8b's gate. Red, as the plan says: the cage until the freeze (item 11), the take cases until item 14.** One run. Test 4 in `test-8c.sh` runs `checkwitness.py --take`, then `checkwitness.py --cage`, and only if both pass, `./stage8/test-8b.sh` whole (8t, 8a, 7d, 7c, 7b and 7a inside it), as ring 8b's test 4 does with its own regressions. Both files stay unfrozen until item 11.
- **The replay** (`chart_script`, `Replay`). The checker serves a unix socket under `stage8/out/gate8c/t4/` and plays the HP's side of the line from the HP's own chart of 9 November (`history/2026-11-09-ring8b-hp-serial.log`). Each order the day sends must be the chart's next order. It is answered with the HP's lines that followed it in the chart, with the pauses kept up to 0.3 s. An order that does not match ends the replay and closes the line. The day's own `day:` lines are left out. **One deviation, for the reviewer:** a poll whose whole answer repeats the poll before it byte for byte is served once. The day acts on what it reads, never on how often, and the HP's 27-minute day included 19 minutes of idle polls at boot 4. So the chart's 299 orders become 73, answered with 430 of the HP's lines over 7 boots, and the take is order 41. A whole day takes about 6 minutes. **The proof that the elision changes nothing the day reads:** `parts.py --serial` reads the replayed day's log exactly as it reads the HP's chart, its whole output byte for byte (`i8042 live dd052b56e8cee593`, `boots 3/3 keys 1376/1000 mouse 8877/5000`, `disagreements 0 probation 3/3`, and the 25 `S8:` lines).
- **The start rule** (the orchestrator's rule, A5 and A7). `run_day` is the only place the checker starts `hp-day.py`. It first calls `day_start_refusal`, which refuses before anything is spawned unless all of these hold:
  - the script is `stage8/hp-day.py`, or item 10's draft copy through `WITNESS_8C_DRAFT`;
  - there is no positional argument (no port) and no option but `--twin`, `--log`, `--germline` and `--witness-record`, each given once;
  - every one of those four paths is under `stage8/out/`;
  - `--twin` names the socket this checker is serving, still listening, with no day on it yet.
  The day then runs in a session of its own. A timeout (1,500 s) kills the whole session. After every day, the session must be empty, no process may hold the case's folder, and 9997-9999 must be free within 10 s. The word `take` is piped into stdin only when the day asks `Type the word take`. **The checker never opens a serial port and never connects to 9995.** Test 4 shows the rule refusing eight other starts with nothing spawned: a port instead of `--twin`, a port as well, a socket it does not serve, a socket outside `stage8/out/`, no `--witness-record` (the day would read the real one), a log outside `stage8/out/`, another option, and another script.
- **The three cases.** Each gets a fresh replay, a scratch record and a scratch germline holding the brewed part under the HP's key; `molt.part_lookup` gives it back. Every expected refusal line is the block's own `take_refusal`, for the record as it is at that moment:
  - **an empty record:** the block's `take_refusal` once, then `Nothing was started.` as the last line, exit 1, the line never opened and no order sent;
  - **`agree`, then a part-form `diverge` (`events 32`, a plant) appended as the replay serves boot 4's first line:** the day runs to the take and is given the word. It sends exactly the chart's 40 orders before the take, then prints the block's `take_refusal` once (it quotes the diverge line). It sends no take and nothing more, and exits non-zero. Preflight did not refuse;
  - **`agree`:** all 73 orders in the chart's order, the take once and right after the word, 7 boots, exit 0, no refusal printed, and `parts.py --serial` reading the day's `--log` as it reads the chart.
  In every case the day never writes the record, and the real records are unchanged. The checker's docstring lists what test 4 asks of `hp-day.py` for item 14.
- **The cage** (`--cage`):
  - `stage8/WITNESS.md`, `stage8/test-8c.sh` and `stage8/checkwitness.py` must be in the hook's `PROTECTED`, read from its source with `ast` (the hook is not run for this). Each must be denied to Write and Edit, by relative and by absolute path, and stay readable;
  - four spellings that mutate them must be denied (`sed -i` and `echo >>` on WITNESS.md, `cp` over the checker, `chmod -x` on the gate), and so must `rm -rf stage8` and `rm -rf stage8/*`;
  - Write must stay allowed on `broker/witness.py`, `stage8/witness-record.md`, `stage8/hp-day.py` and `HANDOVER.md`;
  - eight commands must be allowed: the witness, plain and with `env -u CLAUDECODE`, the gate, the checker, `rm -rf stage8/out/witness` and `stage8/out/gate8c`, and `git commit -F`;
  - the payload table must exit 0 with 0 wrong and have rows naming each new path;
  - `WITNESS_8C_DRAFT` must be unset.
  Before the run, the hook's verdicts on these shapes were taken with a private probe (`stage8/out/item9/verdicts.py`, `verdicts.log`). Every allow is allowed today, and every frozen-file mutation is still allowed, as it should be before the freeze.
- **The judge, tried on a fake day** (`stage8/out/probe8c/draft/fake9/hp-day.py`, through `WITNESS_8C_DRAFT` and the checker's own start rule; this is not item 14). The fake is the real `hp-day.py` loaded by path. It takes `--witness-record` off its argv and adds the take gate from outside with WITNESS.md's own block. **The honest fake passes every part of `--take`** (`stage8/out/item9/fake-honest.log`, exit 0): the empty record in 0.3 s; the diverge at boot 4 refused after 40 orders, exit 1, in 196 s; agree through all 73 orders to probation 3/3, exit 0, in 353 s. **Three planted faults are each caught, with the right problems named** (`stage8/out/item9/judge.py`, `judge.log`):
  - **no preflight check:** the empty record's day opens the line and runs to the take;
  - **no check before the send:** in the diverge case the take is sent on the socket. The day exits 0, prints no refusal, and the replay serves all 7 boots;
  - **a refusal line that is not the block's:** both refusing cases fail on the line.
- **The red run, `./stage8/test-8c.sh 4`, alone, ports free** (`stage8/out/item9/gate-8c-4.out`). The replay's preparation and the start rule pass. The three cases fail only on `hp-day.py: error: unrecognized arguments: --witness-record` and what follows from it: exit 2, no refusal line, no orders, no boots, no log. The cage fails only on the freeze not yet applied: the three paths are not in `PROTECTED`, Write and Edit are allowed on them, the four mutating spellings are allowed, and the payload table has no rows for them. **The payload table itself is `2439 payloads: 1700 must be denied, 739 must be allowed, 0 wrong`.** Ring 8b's gate is not run, because the take gate and the cage failed first. `8c test 4: FAIL (48 s)`, `8c gate: FAIL (1 of tests 4)`.
- **Test 1 is unchanged:** `./stage8/test-8c.sh 1` gives `8c test 1: FAIL (0 s)`. Its 50 problem lines, sorted by item 6's own script, are 36, 11, 1 and 2, with none of any other kind (`stage8/out/item9/gate-8c-1.out`). Tests 2 and 3 share no changed code.
- **The time:** test 4's take cases take about 9 minutes (0.3 + 196 + 353 s on the fake) and the cage under a minute. With ring 8b's gate at 86 min on Kiln, test 4 is about 96 min, against the plan's 88. The whole 8c gate is then about 3 + 10 + 15 + 96 = 124 min, under the 3-hour cap.
- **The gate, `./stage8/test-8b.sh 1`:** `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/item9/gate-8b-1.out`).
- No other file changed. No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 2b (29–30 November 2026): Stages 0 to 6, once each, on Kiln. All nine gates green.** This was the third run of item 2b. It ran **after the owner's guard decision**: the owner installed Kiln's disk guard option A, so the guard no longer reads the builder's commands inside its sealed unit, and the gates' `REPO` line is no longer refused. Every gate ran on `5fc76ff`, as germos in the unit, alone, with its ports checked free (`ss -ltn`, nothing on 9997–9999) before each of Stages 4 to 6. Stage 0 was built first by its nasm line in GATES.md (`nasm -f bin stage0/stage0.asm -o stage0/out/stage0.img`, 512 bytes, NASM 3.02 from the system). The other gates build their own images through their `mkimage.sh`. Each gate ran in the plain form, `timeout 900 ./stageN/test….sh > stage8/out/item2b-<name>.log 2>&1`, and each exited 0. The times come from separate `date +%s` commands before and after each run.

| Gate | Log under `stage8/out/` | Last verdict line on Kiln | Kiln | Ubuntu (CLAUDE.md) |
|---|---|---|---|---|
| `./stage0/test.sh` | `item2b-stage0.log` | `All automated tests passed.` (tests 1–3 PASS; test 4 manual) | 14 s | ~14 s |
| `./stage1/test.sh` | `item2b-stage1.log` | `All automated tests passed.` (test 5 manual) | 188 s | ~4 min |
| `./stage2/test.sh` | `item2b-stage2.log` | `All automated tests passed.` (tests 1–4 PASS) | 80 s | ~76 s |
| `./stage3/test.sh` | `item2b-stage3.log` | `All automated tests passed.` (tests 1–4 PASS) | 95 s | ~4 min |
| `./stage4/test.sh` | `item2b-stage4.log` | `All automated tests passed.` (tests 1–4 PASS) | 105 s | ~2 min |
| `./stage5/test.sh` | `item2b-stage5.log` | `All automated tests passed.` (tests 1–4 PASS) | 233 s | 229 s |
| `./stage6/test.sh` (ring 6a) | `item2b-stage6a.log` | `All automated tests passed.` (tests 1–4 PASS) | 386 s | 382 s |
| `./stage6/test-6b.sh` | `item2b-stage6b.log` | `All automated tests passed.` (tests 1–4 PASS) | 398 s | 394 s |
| `./stage6/test-6c.sh` | `item2b-stage6c.log` | `All automated tests passed.` (tests 1–4 PASS) | 211 s | 206 s |

- Each gate's log ends with its manual-test hint, which is why the verdict line above is the last `All automated tests passed.` and not the file's last line.
- **The times match Ubuntu's.** Stages 5 and 6 are within 5 s (1–2 %) of the 9 November figures. Stages 1 and 3 are faster than CLAUDE.md's round "~4 min". The whole run took about 29 minutes.
- No code, test or builder changed; `git status` was clean after the nine gates. Mock only: no real call, no token. The HP, the serial port and 9995 were never touched.

**Item 10 (30 November 2026): the draft, the budget and the held-out seed. Every clause of tests 1 to 3 and test 4's take cases has passed against the draft.** One run. The draft is private, under `stage8/out/probe8c/draft/item10/`, and is not committed. The only tracked change is `stage8/checkwitness.py` (still unfrozen; the freeze is item 11): its two placeholders, and one corrected expectation in (g).
- **The draft witness** (`stage8/out/probe8c/draft/item10/witness.py`, about 600 lines; items 12 and 13 write the real `broker/witness.py`) follows the plan's order:
  1. the refusals, with nothing made;
  2. `tree/` from the tar or `git archive HEAD`, its `out/` folders, and clean check 1;
  3. the record's last seed line, archived at the repo root into `tree/seed/<n>/` and built by its own `mkimage.sh`;
  4. the stick, packed by `tree/`'s `mkstick.py`;
  5. the brewed part in `brewed/`: the door, the frozen corpus, the held-out corpus, the measures from the frozen-corpus boot, then the rehearsal;
  6. clean check 2, then `tree/`'s `molt.py --grow --output-format json --model …`;
  7. the regrown part through both corpora, in `regrown/`;
  8. the record.
  - **The steps.** Every step starts in a session of its own (A7) and is logged `step <name> session <sid>`. Its output is streamed into the log as it comes, so a killed rehearsal's boots stay in the log. A timeout or the budget SIGKILLs every process in the session, and any whose command line holds the run's folder, read from `/proc`. The ports must then be free within 10 s.
  - **The tools.** Steps in `tree/` run with `GIT_CEILING_DIRECTORIES` set to the run's folder (A2) and `PYTHONDONTWRITEBYTECODE=1` (A8). `tree/`'s door and bench run in a process of their own, loaded by path from `tree/stage8/`. Every git step runs at the repo root through the repo's `parts.py`. The chart is read by `parts.py`'s own `run_serial`.
  - **The step names.** No step but the rehearsal's has `rehearsal` in its name, and none but the grow's has `grow`. So the regrown part's benches are `lines-frozen` and `lines-held-out`, because `regrown` contains `grow`. **For item 13.**
- **The draft day** (`stage8/out/probe8c/draft/item10/hp-day.py`) is a copy of `stage8/hp-day.py`, made by `stage8/out/probe8c/item10/mkday.py` with six exact replacements. The diff is `stage8/out/probe8c/item10/hp-day.diff`, 100 lines; the real file is unchanged:
  - the repo is found above the copy;
  - WITNESS.md's block is executed as the day's own definitions;
  - there is a new option, `--witness-record FILE`;
  - at preflight, when `take_allowed` says no, the block's `take_refusal` (and `undo_line` when it applies) joins the problems, followed by `Nothing was started.`;
  - after the word take, just before `germos molt take`, the record is read again. On a no, the day prints the refusal and stops, and nothing more is sent. **For item 14.**
- **Test 1's budget: `BUDGET_S = 70`** (it was the provisional 60). It comes from a stamped agree run of the draft at held-out seed 2026112900 (`stage8/out/probe8c/item10/timeline.py`, `timeline.out`; the run is kept in `timeline/`). The brewed part's rehearsal started at 7.9 s. r-blank was ok at 11.5 s, r-fetch at 18.6 s, r-shadow at 38.7 s and r-live1 at 103.3 s, and the PASS came at 192.3 s. **70 s falls inside r-live1, about 31 s after r-shadow's ok and 33 s before r-live1's.** At 70 s the draft printed `witness: no verdict budget` after 70.3 s, with r-blank, r-fetch and r-shadow ok in the log. Nothing was left in the steps' sessions, and the ports were free. Test 1's held-out seed stays 1.
- **Test 2's held-out seed: `HELD_OUT_SEED_T2 = 2026112900`** (it was the provisional 1); test 3 uses the same seed. In item 3's sweep (`stage8/out/probe8c/sweep.jsonl`, read by `stage8/out/probe8c/item10/sweepseeds.py`), the brewed part and `fast` both match the generic at this seed. The brewed part measures median 12, worst 17, size 1,038 there, `fast` 13, 20, 1,160, and the generic 18, 27, 1,152. The 8,000 drop is caught at byte 7999. The checker's own bench confirmed this at test 3's preparation: (d) and (f) are each caught at `held-out 7999`. It is WITNESS.md's second worked example, so its corpus hash `891740ec…b66c` is written down. **A1 holds:** item 5 showed the frozen block reproduces item 3's generator and both corpus hashes, so no new sweep was needed.
- **One expectation corrected before the freeze, test 3(g).** The checker expected the rebuild at `tree/seed/3/`. The draft rebuilds the record's last line into `tree/seed/<n>/` for that line's `<n>`. In (g) the last line is the planted seed 4, which names `a6f78c3`, so it is `tree/seed/4/`, and the run's record line names `seed 4` too. The case now carries `seed_n` (seed 4's `n`, from the planted record), and the docstring says so. Test 2's `tree/seed/3/` is unchanged, because seed 3 is the last line there. This was corrected from reading the draft, before test 3 ran, so it caused no red run.
- **The runs against the draft** (`WITNESS_8C_DRAFT=stage8/out/probe8c/draft/item10`, alone, ports free; mock and stub only):
  - `./stage8/test-8c.sh 1 2 3` (`stage8/out/probe8c/item10/gate-8c-1-2-3.out`), exit 0:
    - **test 1:** the documents and the record pass. All ten refusals pass, each in 0.0–0.1 s with exit 3: the three key names, `nasm is 3.01, and seed 3's line names nasm 3.02` with the `stage8/mknasm.sh` line, `the seed record: a seed line was changed or removed`, `port 9999 is held`, `the provenance's plan hash is not the plan's at HEAD`, `the brewed part's SHA-256 is a98a02ecc8742cec, not its provenance's dd052b56e8cee593`, and `the clean check 1: tree/ holds germline/` and `… plans/parts/part.bin`. The budget case passes too. Last line: **`8c test 1: PASS (71 s)`**;
    - **test 2:** the stub's two forms, the checker's stick and the text-form grow pass. The agree run gives `witness: agree i8042 dd052b56e8cee593`, exit 0, in 387.8 s. Its regrow is `7fa89017dc7bbf72`, through 2 json calls whose round lines carry the stub's tokens. Last line: **`8c test 2: PASS (577 s)`**;
    - **test 3:** (a) `diverge i8042 events 32` in 4.0 s; (b) `diverge i8042 measures 9 10` in 7.9 s; (c) `diverge i8042 rehearsal r-live1` in 68.9 s; (d) `diverge i8042 held-out 7999` in 7.7 s; (e) `unwitnessed i8042 no candidate beats in 2` in 198.8 s; (f) `unwitnessed i8042 regrow differs held-out 7999` in 387.0 s; (g) `diverge seed 0032884e…d650 0032884e…d651` in 0.6 s. Last line: **`8c test 3: PASS (710 s)`**;
    - the whole run's last line: **`8c gate: PASS (tests 1 2 3)`**. The real records were unchanged.
  - **test 4's take cases:** `python3 stage8/checkwitness.py --take`, exit 0 (`stage8/out/probe8c/item10/take.out`). The replay has 73 orders, and the take is order 41. The start rule refused its eight other starts with nothing spawned. **The empty record** was refused at preflight with the block's line, then `Nothing was started.`, in 0.2 s. **Agree, then a diverge at boot 4:** the day sent 40 orders, was given the word, printed the block's `take_refusal`, sent no take, and exited 1, in 196.1 s. **Agree:** the take was sent once after the word, all 73 orders, 7 boots, exit 0, in 353.3 s, and `parts.py --serial` read the day's log as it reads the chart (`probation 3/3`). This mode prints no PASS line; the exit 0 is its pass. Test 4's cage and ring 8b's gate wait for the freeze (item 11) and item 14, as the plan says.
  - An earlier `./stage8/test-8c.sh 1` at the provisional 60 s also passed: `8c test 1: PASS (61 s)`, with the budget falling after r-shadow.
- **Without the draft** (`stage8/out/probe8c/item10/gate-8c-1-nodraft.out`): `8c test 1: FAIL (1 s)`, `8c gate: FAIL (1 of tests 1)`. Its 50 problem lines, sorted by `stage8/out/probe8c/item10/reasons.py` (item 6's sorter, given a path), are 36, 11, 2 and 1, with 0 of any other kind. That is red for the same reason as at items 6 to 9: there is no `broker/witness.py` yet.
- **The gate, `./stage8/test-8b.sh 1`:** `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/probe8c/item10/gate-8b-1.out`).
- **The times, for item 15:** against the draft, test 1 takes about 1 min, test 2 about 10 and test 3 about 12. Test 4's take cases take about 9, then ring 8b's 86. The whole 8c gate is then about 118 min, under the 3-hour cap.
- No other tracked file changed. No real call was made and no token was spent. The HP, the serial port and 9995 were never touched. `WITNESS_8C_DRAFT` was set only on the draft's own commands.

**Item 11 (30 November 2026): the freeze proposal. STOP for the orchestrator.** One run, at `c2c3c08`. The builder cannot edit the hook or its table, so it only proposes. The reviewer reads the proposal with the plan, and the orchestrator applies it, commits it, and adds the paths to Kiln's `scripts/germos-frozen.txt` (ORCHESTRATION.md, "Freezing a ring's tests").
- **The proposal: `stage8/out/probe8c/freeze/freeze-8c.md`, SHA-256 `154c5bab3d8b5a5f0de32bfc3cebbabdae5680e760238adc8b9ff6eec57c3b03`, 22,558 bytes.** It is under `stage8/out/`, which is gitignored, so it is not committed. The plan names `stage8/out/freeze-8c.md`; the orchestrator's item prompt put it in `stage8/out/probe8c/freeze/`.
- **The paths to freeze**, with their SHA-256 at `c2c3c08`:
  - `stage8/WITNESS.md` `d4248222…dc36`;
  - `stage8/test-8c.sh` `b5a4f173…fdb4` (mode 755);
  - `stage8/checkwitness.py` `452d34a3…0622`.
  The same three lines go into `scripts/germos-frozen.txt`. Deliberately not frozen: `broker/witness.py`, `stage8/hp-day.py` (watched), `stage8/witness-record.md` (append-only, watched), the plan and the spec.
- **It holds:**
  - the ten `PROTECTED` lines (ring 8b's pattern), for after `"stage8/fixtures/i8042-sick.bin",`;
  - the payload rows in `payloads.py`'s style, for after ring 8b's group: `FROZEN_8C`, the `freeze_cases` battery, 23 more denials and 28 allowances;
  - what must stay allowed, and why;
  - two conservative side effects. The three bare basenames become frozen names, and a workspace's copy of a frozen file is denied by the suffix rule like the original;
  - the reviewer's notes.
- **The check** (`check.py` and `check.log` in that folder, exit 0, 0 problems). It made a patched copy of the hook from the proposal's own fences: 10 lines added, none removed, and `PROTECTED` grows from 102 to 105 entries. It fed the rows through the patched hook and the real one, as `tool_verdict` does. **105 rows: 68 must be denied, 37 must be allowed, 0 wrong.** 64 of the denials are allowed today. The 4 that are not are ring 8a's directory rule on `stage8`. Every allowance is allowed today too. Test 4's cage lists, read from the checker with `ast`, pass through the patched hook with 0 problems. `payloads.py`'s text names none of the three basenames, and none of its 9 globs is newly caught. `payloads.py` was never run, imported or copied. **Predicted table after the freeze:** `2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`, first seen in test 4.
- **For the reviewer**, in the proposal's section 5:
  1. the replay's de-duplication of repeated `germos count` polls (item 9). `hp-day.py` decides from counts and the health mark, never from how many polls; only its every-30-s progress lines depend on time;
  2. the checker's two values, `BUDGET_S = 70` and `HELD_OUT_SEED_T2 = 2026112900`, and the (g) correction to `tree/seed/<n>/` (item 10). The budget case still passes if the real witness reaches its rehearsal up to about 58 s later than the draft did;
  3. the 45 top-level names WITNESS.md's block adds to `broker/witness.py`'s and `hp-day.py`'s namespaces (item 5; `names.py`, `names.log`). They overlap `hp-day.py`'s top-level names only in the modules `hashlib` and `re`. They match no builtin, and none of SEED.md's or PARTS.md's Python.
- **The gate, `./stage8/test-8b.sh 1`:** `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`, exit 0 (`stage8/out/probe8c/freeze/gate-8b-1.out`).
- Only HANDOVER changed in the repo. No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 11, re-made (30 November 2026): amendments A10 and A11 of `stage8/plan-8c.md` (`68b21c7`), from the freeze review. STOP for the orchestrator again.** Two runs. The second run made the changes and tested them. Kiln's builder rules then refused its last step, the text it appended through a heredoc (fixed in Kiln's source, installed by the owner). Its uncommitted work was saved to `stage8/out/salvage/item11b/work.diff`. The third run applied it with `git apply`, re-ran test 3 and the take cases on the applied bytes, wrote the proposal's section 7 with the Edit tool, and committed.
- **The new proposal: `stage8/out/probe8c/freeze/freeze-8c.md`, SHA-256 `3f5d0a975e7edc8aafddb41fe62452304fcd89a44069b6c3008c68783a43d2a9`, 27,768 bytes** (the first was `154c5bab…3b03`, kept as `stage8/out/probe8c/item11b/freeze-8c.item11-154c5bab.md`). The `PROTECTED` lines, the payload rows and `check.py`'s result are unchanged. The new parts are the hashes in section 1, the line numbers in sections 4 and 5, and section 7.
- **The paths to freeze, with their SHA-256 at this commit:** `stage8/WITNESS.md` `d4248222…dc36` (unchanged); `stage8/test-8c.sh` `a8f37800…769d5f` (mode 755); `stage8/checkwitness.py` `560903e6…aceeef`.
- **A10** (`checkwitness.py` `run_take`): one helper, `preflight_case`, now judges the empty record and two more records. A part-form diverge for the build must be refused at preflight with the block's `take_refusal` and its `undo_line`, once each. An agree followed by a seed-form line must be refused with `take_refusal` and no undo line. The undo words come from the block's own `undo_line`.
- **A11** (test 3, case (h)): the brewed part with bit 0 of byte 96 flipped and the header not rehashed. The door refuses it with `bad hash`, and the checker expects `witness: diverge i8042 door`, `brewed/` made, no bench (no `brewed frozen corpus` line, and no `candidate.bin`, `corpus.dat` or `bench.log`), no rehearsal and no grow. `test-8c.sh` names (h) in test 3's title.
- **On the applied bytes, against item 10's draft** (`stage8/out/probe8c/item11c/`): `./stage8/test-8c.sh 3` gave `8c test 3: PASS (711 s)` and `8c gate: PASS (tests 3)`, with `(h) … witness: diverge i8042 door, exit 1, 0.7 s`. `python3 stage8/checkwitness.py --take` exited 0 with all five cases.
- **The new cases can fail** (second run, `stage8/out/probe8c/item11b/`): two faulty draft days, each with one replacement. A day with no undo line failed case 1b, and a day with an undo line after any diverge failed case 1c. Each exited 1, and nothing else failed.
- The second run also gave `8c test 1: PASS (71 s)` on the draft and `8b gate: PASS (tests 1)`. They were not repeated, because the diff touches neither test 1 nor ring 8b.
- No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 12 (30 November 2026): `broker/witness.py`, the refusals to the brewed checks and the record.** The new file is mode 644, run as `python3 broker/witness.py`, SHA-256 `c881aef95415579b9e4346285e2010a7d357fe18959bf61dc002791d6f56f593`, 27,924 bytes.
- **First, as its own command, `python3 stage8/checkwitness.py --cage`:** `the payload table: 2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`. Then `the cage: stage8/WITNESS.md, stage8/test-8c.sh, stage8/checkwitness.py in PROTECTED, denied Write and Edit (relative and absolute) and 6 spellings, readable; 4 files writable; 8 commands allowed; the payload table 0 wrong with rows for each; WITNESS_8C_DRAFT unset`. The freeze is in place, and the count matches item 11's prediction.
- **What it does.** It is item 10's draft, cut to item 12's scope:
  - steps 1 to 5 of the design: the refusals, the workspace and clean check 1, the seed and its seed-form record, the stick, and the brewed checks (door, frozen corpus, held-out corpus, measures, rehearsal);
  - then clean check 2, and the record.
  - Until item 13, a run whose brewed checks all pass ends `witness: no verdict the regrow is not written yet (plan item 13)`, exit 3, and writes nothing to the record.
- **How it runs its steps:**
  - Every step starts in a session of its own (`start_new_session=True`) and is logged as `step <name> session <sid>` (A7).
  - Every process in that session is SIGKILLed, found by reading `/proc/*/stat`. So is every process whose command line names the run's folder, and the match includes the trailing separator, so `witness/1` never matches `witness/12`. This happens on a timeout, on the budget, and also on any exception or interrupt during the wait (a `finally`). Then the ports must be free within 10 s.
  - `GIT_CEILING_DIRECTORIES` is the run's folder, absolute (A2), and `PYTHONDONTWRITEBYTECODE=1` (A8) is set in every step. The tree's door and bench driver also runs with `-B`.
  - Every git step runs at the repo root through `parts.py`'s helpers: the archive, the two records' histories, commit resolution and dates.
- **Where things live.** `brewed/` is made before the door runs, beside `tree/`, never inside it.
- **Frozen files.** WITNESS.md's block is executed into a dict of its own. `stage8/parts.py` and `stage8/bench.py` are imported read-only with `sys.dont_write_bytecode` set first. Nothing is written beside a frozen file, and `checkwitness.py` is never imported.
- **The private NASM** was gone from `stage8/out/toolchain/nasm-3.02/`; only the source was there. `./stage8/mknasm.sh` rebuilt it from the placed tarball, whose SHA-256 `87336eba…b712f0d` matches the pin and `/srv/germos/inputs/`. Nothing was downloaded. It gave `NASM version 3.02 compiled on Nov 30 2026` and `mknasm: built at stage8/out/toolchain/nasm-3.02`. Both gates below ran with that `bin/` first on PATH.
- **Test 1, alone:** `PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH ./stage8/test-8c.sh 1` gave `8c test 1: PASS (72 s)` and `8c gate: PASS (tests 1)`.
  - All ten refusals were named, each in 0.0 to 0.1 s.
  - In the budget case: `witness: no verdict budget after 70.3 s, the rehearsal killed after r-blank, r-fetch, r-shadow, steps seed-3, stick, door, events, held-out, rehearsal-brewed, no process of their sessions left, the ports free`.
- **Test 3, alone:** `./stage8/test-8c.sh 3` gave `8c test 3: FAIL (510 s)` and `8c gate: FAIL (1 of tests 3)`, as the plan says for item 12.
  - (a) `events 32` 4.1 s; (b) `measures 9 10` 8.0 s; (c) `rehearsal r-live1` 68.9 s; (d) `held-out 7999` 7.8 s; (g) `diverge seed …d650 …d651` 0.6 s; and (h) `door` 0.8 s. Each **passes**.
  - (e) and (f) fail only on the missing regrow. Each reached the brewed part's `rehearsal: PASS` and `clean check 2: passes`, then ended `witness: no verdict the regrow is not written yet (plan item 13)`. So there is no grow step, no stub call, no round line, no regrown part and no record line. That is item 13.
  - The failing test kept its workspace, `stage8/out/gate8c/` (1.6 GB), for diagnosis.
- Afterwards the ports are free. `git status` shows only `broker/witness.py`, and no `__pycache__` outside the ignored ones the frozen checkers' imports leave. Neither real record changed (the gate's own check).
- No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 13 (30 November 2026): the regrow, the lines, `unwitnessed`, the budget, and amendment A9. Tests 1 to 3 green.** One run. Two files changed: `broker/witness.py` (SHA-256 `003cf4c62611a8467de63e46971e8247b1851699eb15437567f9203096a8948c`, 31,780 bytes, still mode 644) and `broker/claude_backend.py` (SHA-256 `a138b4591b9569bb132b2eff76565d00d713016e48e7ae3111b3ab7df9d15061`), a tool the owner runs on HP days, **so the launcher stops for the orchestrator's review.**
- **The witness's steps 6 and 7**, from item 10's draft:
  - **The regrow.** After clean check 2, `tree/`'s `broker/molt.py --grow i8042 --model <model> --output-format json` runs as the step `grow`. Its germline is `tree/germline/`, its scratch is `tree/stage8/out/grow/`, and its stick is the clean stick. `--timeout 900` is passed for each call, and `--backend-cmd` only when the gate gives one. This is ring 8b's grow path: the plan's 2 candidates, each with up to 3 assembly rounds, and molt.py prints each round's tokens apart from the candidate's verdict. The step's timeout is the time left in the budget, so a grow past the cap is killed with its whole session and the run ends `witness: no verdict budget`. Exit 1 (`the generic stays`) gives `witness: unwitnessed i8042 no candidate beats in 2`, from WITNESS.md's `what_for("beats", n=plan["candidates"])`. Any other non-zero exit is no verdict. On `beats`, exactly one `part.bin` must be under `tree/germline/`. It is copied into `regrown/`, and the log names its build.
  - **The lines.** The regrown part goes through the frozen corpus as the step `lines-frozen`, then through the held-out corpus as the step `lines-held-out` (item 10's note: no step but the grow has `grow` in its name). A differential on the frozen corpus gives `diverge i8042 lines frozen <byte>`. As the plan says, no test plants it, and by finding 9 it cannot fire once step 5 and the grow's differential have passed. A differential on the held-out corpus gives `witness: unwitnessed i8042 regrow differs held-out <byte>` (the owner's word on finding 9). None on either gives `witness: agree i8042 <sha16>` and the part-form agree line in the record.
  - The `no verdict the regrow is not written yet (plan item 13)` placeholder is gone, and so is its constant.
- **A9, in `broker/claude_backend.py`:**
  - `grow_part`'s `nasm` call now has `timeout=NASM_TIMEOUT_S` (60 s, the same as the app path's) inside a try/except. A hung assembler tells `on_round` `nasm did not finish within 60 s` and returns `could not run nasm: it did not finish within 60 s`. A missing one tells `on_round` `could not run nasm` and returns `could not run nasm (<the OS error>)`. Neither raises nor hangs.
  - `json_shape` now exits 1 with `json-shape: the result has no usage object` when the result has no usage dict. So it exits 0 only when both the result and the usage are there, as its docstring says.
  - Nothing else changed. The brief, the prompts, the four gotchas it reads from CLAUDE.md and text form are untouched.
- **A9, shown with fakes only** (`stage8/out/item13/a9probe.py`, a fake backend, a fake `nasm` and two fake `claude`s under `stage8/out/item13/`; no real call). `no nasm: "could not run nasm ([Errno 2] No such file or directory: 'nasm')" after 0.0 s`; `a hung nasm: 'could not run nasm: it did not finish within 2 s' after 2.0 s` (the probe set the timeout to 2 s); `json_shape, fake nousage: exit 1`; `json_shape, fake usage: exit 0`; `a9probe: 0 problems`. Before A9, the missing assembler would have raised `FileNotFoundError` out of `grow_part`.
- **The gates.** Each ran alone, with nothing on 9997-9999 first (`ss -ltn`) and `stage8/out/toolchain/nasm-3.02/bin` first on PATH (NASM 3.02, still built from item 12's run). The logs are under `stage8/out/item13/`:
  - `./stage8/test-8c.sh 1` (`gate-8c-1.out`): `witness: no verdict budget after 70.3 s, the rehearsal killed after r-blank, r-fetch, r-shadow`, no process of the steps' sessions left, the ports free. Last lines: **`8c test 1: PASS (72 s)`**, `8c gate: PASS (tests 1)`;
  - `./stage8/test-8c.sh 2` (`gate-8c-2.out`): `witness: agree i8042 dd052b56e8cee593`, exit 0, 387.3 s. The regrow is `7fa89017dc7bbf72`, through the stub's json in two rounds with their tokens, and there is one agree line in the scratch record. The stub's text form through ring 8b's `molt.py --grow` is unchanged. Last lines: **`8c test 2: PASS (576 s)`**, `8c gate: PASS (tests 2)`;
  - `./stage8/test-8c.sh 3` (`gate-8c-3.out`):
    - (a) `events 32` in 4.1 s; (b) `measures 9 10` in 8.0 s; (c) `rehearsal r-live1` in 69.1 s; (d) `held-out 7999` in 7.8 s;
    - **(e) `unwitnessed i8042 no candidate beats in 2`, exit 2, in 198.9 s;**
    - **(f) `unwitnessed i8042 regrow differs held-out 7999`, exit 2, in 387.0 s;**
    - (g) `diverge seed …d650 …d651` in 0.7 s; (h) `door` in 0.8 s.
    - Last lines: **`8c test 3: PASS (711 s)`**, `8c gate: PASS (tests 3)`;
  - because `claude_backend.py` changed, also `./stage8/test-8b.sh 1 2` (`gate-8b-1-2.out`): `8b test 1: PASS (6 s)`, `8b test 2: PASS (435 s)`, **`8b gate: PASS (tests 1 2)`**.
- Afterwards the ports are free, and the passing gates removed `stage8/out/gate8c/`, including item 12's kept workspace. `git status` showed only the two broker files before HANDOVER, and the gate found the real records unchanged.
- No real call was made and no token was spent. The regrow went through the stub in every gate run. The HP, the serial port and 9995 were never touched.

**Item 14 (30 November 2026): the take gate in `stage8/hp-day.py`. Test 4 green, with ring 8b's gate inside it, and tests 1 to 3 still green.** One run. One file changed, `stage8/hp-day.py`: 50 lines added and none removed, SHA-256 `6194dd833e9e06fc5b58299cd40095bd0e0df9a91c5d2dc26ca85d02bff02f14`, 20,906 bytes, still mode 644. **A tool the owner runs on HP days, so the launcher stops for the orchestrator's and the reviewer's review.** Item 10's draft day (`stage8/out/probe8c/draft/item10/hp-day.py`) was the model. The only difference is that the real day keeps its own `HERE` and `REPO`, where the draft searched upwards for the repo.
- **WITNESS.md's block, the day's own.** At import, `_witness_block()` reads `stage8/WITNESS.md` and takes the one python fence under "Parsing it cold" with `parts._fences` and `parts._section`, exactly as `broker/witness.py` and the checker do. It then executes the fence into a dict of its own, `W`. The day never imports or runs `broker/witness.py`, and it imports nothing new. A WITNESS.md without exactly one such fence ends the program before anything starts.
- **`--witness-record FILE`.** By default this is `os.path.join(REPO, W["WITNESS_RECORD"])`, the block's own path resolved against the repo, so `stage8/witness-record.md`. The record is read through `W["parse_witness_record"]`. A record that does not read (`OSError` or the block's `ValueError`) refuses the take and quotes the reason.
- **At preflight**, once the germline has given the build: if `take_allowed` says no, the problems list gets the block's `take_refusal` line. It also gets the block's `undo_line`, but only when the block gives one, which is when the last part-form line for the build is a `diverge`. The lines are printed bare, as every preflight problem is, then `Nothing was started.`, exit 1. Nothing is spawned and the line is never opened.
- **Just before the send:** `take_gate()` runs after the word `take` and before `germos molt take i8042`. It reads the record again as it is at that moment. On a no, it says the block's `take_refusal` (after `day: `) and stops with `STOPPED: the witness has not agreed with i8042 <sha16>; no take is sent`, so no take goes out. In the twin that is exit 1. On the real HP the day's existing stop holds: nothing more is sent and the services stay up until Ctrl-C.
- **Nothing else in the day changed:** the boots, the orders, the services, the log and the finish are as ring 8b left them. The docstring gains a paragraph on the gate.
- **The gates**, each run alone with 9997-9999 free first (the gates' own check). The logs are under `stage8/out/`:
  - `python3 stage8/checkwitness.py --take` (`item14-take.txt`), exit 0, 9 min 11 s. The replay is 1,248 lines and 299 orders, served as 73. The start rule refused eight other starts with nothing spawned. The empty record, a part-form diverge (with its undo line), and agree then a seed-form line (with no undo line) were each refused at preflight in 0.3 s: `Nothing was started.` last, exit 1, the line never opened, the record unchanged. Agree, then a diverge appended at boot 4: the day ran to the take, was given the word, printed the block's `take_refusal` and sent no take; 40 orders, exit 1, 196.1 s. Agree: the take was sent once, after the word; all 73 orders answered, 7 boots, exit 0, 353.4 s; `parts.py --serial` read the day's log as it reads the chart: `i8042 live dd052b56e8cee593, boots 3/3 keys 1376/1000 mouse 8877/5000, disagreements 0 probation 3/3`;
  - `./stage8/test-8c.sh 4` (`item14-t4.txt`): the take cases again; then the cage, with `2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong` and `WITNESS_8C_DRAFT` unset; then ring 8b's whole gate, with `8t gate: PASS` and `8b test 4: PASS (4057 s)` inside it, and **`8b gate: PASS (tests 1 2 3 4)`**. Last lines: **`8c test 4: PASS (5796 s)`**, `8c gate: PASS (tests 4)`;
  - `./stage8/test-8c.sh 1 2 3` (`item14-t123.txt`): `8c test 1: PASS (71 s)`, `8c test 2: PASS (576 s)`, `8c test 3: PASS (710 s)`, **`8c gate: PASS (tests 1 2 3)`**.
- Afterwards the ports are free and no gate workspace is left under `stage8/out/gate8c/`. `git status` showed only `stage8/hp-day.py` before HANDOVER, and the gate found both real records unchanged.
- No real call was made and no token was spent. `hp-day.py` ran only under the checker's start rule, with `--twin` on the checker's own replay socket. The HP, the serial port and 9995 were never touched.

**Item 14b (30 November 2026): the reviewer's CONCERNS on item 14, in `stage8/hp-day.py` only.** One run. 94 lines added and 33 removed. SHA-256 `aef53f9592af567f7a1a09d25b8316f2da2d287d32e208a6626a84524bffd05c`, 24,076 bytes, still mode 644. **The launcher stops on it again, for the orchestrator's and the reviewer's review.**
- **(1) Every send of the take is gated.** `ask(text, before=None)` calls `before()` just before every send, the first and each retry after silence. `word(text, before=None)` passes it on to each `ask`, so a re-send after `busy` or `?` is gated too. The take is now sent as `word("germos molt take i8042", before=self.take_gate)`. The separate `take_gate()` call before it is gone, because the first send runs the gate itself. So the record is read once before each send of the take, and every other word passes no `before` and is unchanged. A refusal on a re-send stops the day the same way as on the first send: the block's `take_refusal`, then `STOPPED: … no take is sent`. Nothing more is sent. In the twin that is exit 1; on the HP the services stay up until Ctrl-C.
- **(2) `--witness-record` other than the default is refused without `--twin`.** It is compared by `realpath` with `os.path.join(REPO, W["WITNESS_RECORD"])`. The check runs right after the options are parsed, before the usage line and before anything starts. It prints one line, `hp-day.py: --witness-record <path> is not the witness record stage8/witness-record.md. Another record is for the twin only (--twin); nothing was started.`, and exits 1.
- **(3) WITNESS.md's block fails in one plain line, never a traceback.** The block is no longer loaded at import. `main()` loads it first, before the options, because the default record comes from it. Each failure becomes a `BlockError` with the reason: a missing or unreadable file, a section that does not read, not exactly one python fence, a block that raises when executed, or a block that lacks `WITNESS_RECORD` (a string) or one of the four functions. The line is `hp-day.py: WITNESS.md's block does not load (<reason>); nothing was started.`, exit 1. The block's functions are called through `witness()`. The record's own `ValueError` from `parse_witness_record` is still "the record does not read". Anything else a block function raises at preflight gives `hp-day.py: WITNESS.md's block does not run (<reason>); nothing was started.`. At the take's send it refuses the take and stops the day, so no take is sent.
- **The scratch demonstration** is `stage8/out/item14b/demo.py`, output in `demo.out`, exit 0, `item 14b demo: PASS`. It imports the frozen checker's `Replay`, `chart_script` and `run_day`, and changes none of them. So both twin days were started by the checker's own start rule, on paths under `stage8/out/`.
  - In process, with nothing spawned: WITNESS.md missing, without its fence, and with a planted `raise` each gave the one `does not load` line and exit 1. Another record without `--twin` gave the one refusal line. The default record named gave the usual usage line.
  - **busy-diverge:** the replay answers the first take with `order: busy`, and appends a part-form `diverge` to the scratch record as it serves that answer. The day said it was busy and tried again. The gate read the record before the re-send, printed the block's `take_refusal` once (`… diverge events 32 seed 3 a6f78c3 2026-11-30). The take is refused.`) and stopped with `no take is sent`. That is 41 orders, the take on the socket once only, exit 1, 202.2 s.
  - **busy-agree:** the same busy, with the record left at agree. The take was sent twice (busy, then done), all 74 orders were answered, and the day exited 0 in 359.5 s. `parts.py --serial` read the log as `probation 3/3`.
- **The gates** each ran alone with 9995 and 9997-9999 free first. The logs are under `stage8/out/item14b/`:
  - `python3 stage8/checkwitness.py --cage` (`cage.txt`), exit 0: `2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`, `WITNESS_8C_DRAFT` unset;
  - `python3 stage8/checkwitness.py --take` (`take.txt`), exit 0. The start rule refused its eight other starts with nothing spawned. The three preflight cases were each refused in 0.3 s. Agree, then a diverge at boot 4: no take sent, 40 orders, exit 1, 196.1 s. Agree: the take sent once, all 73 orders, exit 0, 353.3 s, `probation 3/3`;
  - `./stage8/test-8b.sh 1` (`gate-8b-1.txt`): `8b test 1: PASS (6 s)`, **`8b gate: PASS (tests 1)`**.
- Afterwards the ports are free, and `git status` showed only `stage8/hp-day.py` before HANDOVER. The demo's import had left an ignored `stage8/__pycache__/hp-day.cpython-314.pyc`, which was removed. No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.
- **The reviewer's note on item 14b, for the record (no change asked):** after silence, a re-send of the take that the gate refuses means **"no further take is sent"**, not "no take was sent". The first send may already have reached the HP and been acted on before the silence. On such a day the HP's log (the chart, `stage8/out/hp-8b.log`) has the truth about whether the take happened, and the owner reads it there. The day's `STOPPED: … no take is sent` line is to be read that way.

**Item 15 (30 November 2026): the whole gate, alone, and the paperwork. Ring 8c is GREEN PENDING THE ORACLE.** One run, on `63131fb`. Nothing but documents changed.
- **First, as its own command, `python3 stage8/checkwitness.py --cage`**, exit 0: `the payload table: 2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`, then `the cage: stage8/WITNESS.md, stage8/test-8c.sh, stage8/checkwitness.py in PROTECTED, denied Write and Edit (relative and absolute) and 6 spellings, readable; 4 files writable; 8 commands allowed; the payload table 0 wrong with rows for each; WITNESS_8C_DRAFT unset`.
- **The whole gate**, with 9995 and 9997-9999 free first (`ss -ltn`) and the private NASM 3.02 first on PATH: `PATH=…/stage8/out/toolchain/nasm-3.02/bin:$PATH timeout 10500 ./stage8/test-8c.sh`, saved to `stage8/out/item15-gate-8c.log` (881 lines; also appended to `stage8/out/gate-8c.log`). It ran from 06:46:36 to 08:45:50 UTC, exit 0, nothing else running. Mock and stub only, no token. The last lines:

```
8t gate: PASS
8b test 4: PASS (4058 s)
8b gate: PASS (tests 1 2 3 4)
8c test 4: PASS (5796 s)
8c gate: PASS (tests 1 2 3 4)
```

| Test | What it showed | Last line |
|---|---|---|
| 1 | WITNESS.md read cold; the record parses (0 lines); ten refusals, each exit 3 in 0.0–0.1 s; the budget: `no verdict budget after 70.3 s`, the rehearsal killed after r-blank, r-fetch, r-shadow, nothing left in the steps' sessions, the ports free | `8c test 1: PASS (71 s)` |
| 2 | `witness: agree i8042 dd052b56e8cee593`, exit 0, 387.2 s; seed 3 rebuilt; the brewed part at 10, 17, 1,038; both rehearsals PASS; the regrow `7fa89017dc7bbf72` in two json rounds with their tokens; one agree line in the scratch record | `8c test 2: PASS (576 s)` |
| 3 | (a) `events 32` 4.1 s; (b) `measures 9 10` 8.0 s; (c) `rehearsal r-live1` 68.9 s; (d) `held-out 7999` 7.8 s; (e) `unwitnessed i8042 no candidate beats in 2` 199.0 s; (f) `unwitnessed i8042 regrow differs held-out 7999` 387.1 s; (g) `diverge seed …d650 …d651` 0.7 s; (h) `door` 0.8 s | `8c test 3: PASS (711 s)` |
| 4 | the start rule's eight refusals; the five take cases (three at preflight in 0.3 s each; the diverge at boot 4 after 40 orders, no take, 196.1 s; agree, the take once, 73 orders, `probation 3/3`, 353.4 s); the cage and the payload table 0 wrong; then ring 8b's whole gate: 8b tests 1–4 PASS (6, 435, 699 and 4,058 s), with 8t, 8a, 7d, 7c, 7b and 7a green inside it | `8c test 4: PASS (5796 s)` |
| The whole | 7,154 s, **119 min**, against the plan's 115 and item 10's estimate of 118; 61 min under the 3-hour cap | `8c gate: PASS (tests 1 2 3 4)` |

- Afterwards: the ports free, `stage8/out/gate8c/` empty (every passing test removed its workspace), `git status` clean, and both real records unchanged (the gate's own check).
- **The paperwork:**
  - **CLAUDE.md** gains the gate's line after ring 8b's: `./stage8/test-8c.sh      # about 119 min; ports free: 9999 9998 9997; private NASM 3.02 first on PATH`. The plan wrote "about 115 min"; the line carries the measured time, and the NASM note the gate needs (the freeze record). Nothing else in CLAUDE.md moved: the four gotchas `broker/claude_backend.py` reads by name stay where they are. After the edit, `./stage8/test-8b.sh 1` alone (`stage8/out/item15-gate-8b-1.log`): `the brief carries … the gotchas`, `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`. **The launcher stops on the CLAUDE.md change.**
  - **GATES.md** gains "Stage 8 ring 8c": the gate, the cage check alone, the real witness command, and `hp-day.py`'s take gate.
  - **README** gains ring 8c's bullet under Stage 8 (green pending the oracle) and a paragraph under "Running it". The story table gains no row until the ring closes.
- **The reviewer's two nits on the freeze** (`checkwitness.py` line 68 labels (h) "A10" where it is A11; `test-8c.sh`'s test 4 title names three of its five take cases) touch only frozen files, so they stay as recorded, unchanged.
- No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 15b (30 November 2026): the reviewer's "fix first" from the green-pending-the-oracle review.** One run, on `9ca3996`. Changed: `broker/witness.py` and README only; `molt.py`, `claude_backend.py` and every frozen file untouched.
- **First, as its own command, `python3 stage8/checkwitness.py --cage`**, exit 0: `the payload table: 2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`, then `the cage: ... 4 files writable; 8 commands allowed; the payload table 0 wrong with rows for each; WITNESS_8C_DRAFT unset`.
- **1. A regrow the backend could not serve is `no verdict`, not `unwitnessed`.** After `molt.py --grow` exits 1, `Run.grow_unfinished` reads the grow's own lines: every `candidate <n>: asking` must have ended `candidate <n>: no candidate: <reason>` with a reason from `claude_backend.grow_part` or `read_json_reply` (`BACKEND_WHY_RE`: `the backend failed (<n>)`, `claude did not answer within <s> s`, `could not run the backend (`, the three json reasons, and also `could not run nasm` (A9's host refusal) and `unknown output format`). Then the run ends `witness: no verdict the regrow could not finish: every candidate (<n>) ended no candidate: <reasons>`, exit 3, no record line (WITNESS.md: "the run could not finish"). A grow that asked for no candidate at all is also `no verdict` (`it asked for no candidate`). Any candidate that was judged — assembled and benched, refused by the door, by the body's size rule (`wrap_body`), or a source that did not assemble in 3 rounds — keeps `unwitnessed i8042 no candidate beats in 2`. Synthetic check `stage8/out/item15b/unit.py`: `unit: 9 of 9 right` (`unit.txt`).
- **2. The demo, `stage8/out/item15b/demo.py`**, a fake `claude` first on PATH (`stage8/out/item15b/bin/claude`), no `--backend-cmd`, so the real grow path; scratch records and a tree tar of the working copy under `stage8/out/item15b/<case>/`:
  - `fail` (the fake exits 1; `fail.txt`, run twice, the second on the final code): both candidates `no candidate: the backend failed (1) fake claude: refusing every call (item 15b demo)`, the grow exit 1 in 0.1 s; `demo: exit 3`; `witness: no verdict the regrow could not finish: every candidate (2) ended no candidate: the backend failed (1) fake claude: refusing every call (item 15b demo)`; both scratch records unchanged. The run 3.21 min.
  - `timeout` (the fake `exec sleep 60`; `witness.CALL_S` set to 5 in the demo's own process, no file changed for it; `timeout.txt`): both candidates `no candidate: claude did not answer within 5 s`, the grow 30.2 s; `demo: exit 3`; `witness: no verdict the regrow could not finish: every candidate (2) ended no candidate: claude did not answer within 5 s`; both scratch records unchanged; no `sleep` left, the ports free. The run 3.71 min.
- **3. The nits.** README's ring 8c bullet: the held-out corpus is 20,000 **pairs**, and a `no verdict` run writes nothing to the record (only `agree`, `diverge` and `unwitnessed` add a line). `witness.py`'s refusals now check the seed commit's ancestry as `parts.py --seed` does: an ancestor of the commit that first adds its line to `stage8/seed-record.md` (and not that commit), or of HEAD while the line is uncommitted; else `no verdict the seed record: seed <n>: <commit> is not an ancestor of the commit that adds its line`. Seed 3 passes it (every demo and gate run reached the grow or its case).
- **The gate**, tests 1 to 3 each alone, ports free, the private NASM 3.02 first on PATH (logs `stage8/out/item15b/gate-8c-<n>.log`): `8c test 1: PASS (71 s)` / `8c gate: PASS (tests 1)`; `8c test 2: PASS (576 s)` / `8c gate: PASS (tests 2)`; `8c test 3: PASS (711 s)` / `8c gate: PASS (tests 3)`, with (e) still `witness: unwitnessed i8042 no candidate beats in 2, exit 2, 198.9 s` (a slow part that was benched).
- No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 15c (30 November 2026): the reviewer's second fix-first on 15b, with the orchestrator's ruling on its optional point.** One run, on `44fef51`. Changed: `broker/witness.py` only (`Run.grow_unfinished`, its caller in `Run.regrow`, the module docstring's step 6); `molt.py`, `claude_backend.py`, `bench.py` and every frozen file untouched.
- **First, as its own command, `python3 stage8/checkwitness.py --cage`**, exit 0: `the payload table: 2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`, then `the cage: ... 4 files writable; 8 commands allowed; the payload table 0 wrong with rows for each; WITNESS_8C_DRAFT unset`.
- **The rule now, after `molt.py --grow` exits 1** (`grow_unfinished` returns the whole no-verdict reason, or None):
  1. Exit 1 is `the generic stays` only when the grow printed its own line `verdict: the generic stays`, with nothing after it but its `grow: the finding is recorded at` line. Any other exit 1 (a traceback: a full disk, an mtools failure, `part_write` failing) is `no verdict the regrow gave no verdict (exit 1): <its last line>`, cut at 200 characters, the repo's path stripped.
  2. `candidate <n>: the bench: ...` judges nothing (bench.py's own contract: the bench itself failed).
  3. `unwitnessed i8042 no candidate beats in 2` only when **every** candidate asked for was judged, by a whitelist: the bench measured it (its `bench: corpus` line), the door refused it, the body's size rule (`wrap_body`'s two reasons), or the source did not assemble in its rounds. Anything else, including the backend's reasons, `could not run nasm`, `unknown output format`, a reason nobody foresaw, or a candidate with no ending, is `no verdict the regrow could not finish: <k> of <n> candidates not judged: candidate <n>: <its ending>; ...`. A grow that asked for none is `no verdict the regrow could not finish: it asked for no candidate`. The whitelist replaces 15b's `BACKEND_WHY_RE`, so an unknown reason gives no verdict, never a wrong one.
- **Synthetic check `stage8/out/item15c/unit.py`**: `unit: 20 of 20 right` (`unit.txt`). It covers 15b's cases, the three new paths, and a traceback after the verdict line.
- **The demo, `stage8/out/item15c/demo.py <case>`**, the real grow path (no `--backend-cmd`), fake tools first on PATH in `stage8/out/item15c/bin-<case>/`, a tree tar of the working copy and scratch records under `stage8/out/item15c/<case>/`, NASM 3.02 first on PATH:
  - `split` (the fake `claude` exits 1 on its first `-p` call, then answers a one-byte body; `split.txt`): candidate 1 `no candidate: the backend failed (1) fake claude: refusing call 1 (item 15c demo)`, candidate 2 `no candidate: the body is too short to hold its three offsets`, `verdict: the generic stays`, the grow exit 1; `demo: exit 3`; `witness: no verdict the regrow could not finish: 1 of 2 candidates not judged: candidate 1: no candidate: the backend failed (1) fake claude: refusing call 1 (item 15c demo)`; both scratch records unchanged. 15b's code gave `unwitnessed` here. The first try of this case is not a result. Its fake counted the grow's `claude --version` call (model_name) as call 1, so both candidates got the one-byte body. Both were judged, and it rightly ended `unwitnessed` and appended to its scratch record. The fake now answers `--version` apart, and `split.txt` is the rerun.
  - `bench` (the fake `claude` answers ring 8b's slow fixture in flat-body form; a fake `qemu-system-x86_64` exits 1 only on an argument naming the grow's `candidate-1/bench/`, else runs the real one; `bench.txt`): candidate 1 `the bench: the bench did not exit cleanly: QEMU exit 1 (a hang or a fault in the part)`; candidate 2 benched (`bench: corpus 7896 bytes`, every event identical, median 21 against 17) and `the generic stays by the measures`; `demo: exit 3`; `witness: no verdict the regrow could not finish: 1 of 2 candidates not judged: candidate 1: the bench: the bench did not exit cleanly: QEMU exit 1 (a hang or a fault in the part)`; both scratch records unchanged.
  - `crash` (the same answer; a fake `mcopy` exits 1 only on the grow's candidate folders; `crash.txt`): `bench.py`'s `mcopy` raised `CalledProcessError` in candidate 1's bench, a traceback and no verdict line, the grow exit 1; `demo: exit 3`; `witness: no verdict the regrow gave no verdict (exit 1): subprocess.CalledProcessError: Command '['mcopy', '-i', 'stage8/out/item15c/crash/run/tree/stage8/out/grow/candidate-1/bench/esp.img', ...` (cut at 200); both scratch records unchanged.
- **The gate**, each alone, ports free, the private NASM 3.02 first on PATH (logs `stage8/out/item15c/gate-8c-<n>.log`): `8c test 2: PASS (576 s)` / `8c gate: PASS (tests 2)`; `8c test 3: PASS (711 s)` / `8c gate: PASS (tests 3)`, with (e) still `witness: unwitnessed i8042 no candidate beats in 2, exit 2, 198.9 s`; `8c test 1: PASS (71 s)` / `8c gate: PASS (tests 1)`.
- No real call was made and no token was spent. The HP, the serial port and 9995 were never touched.

**Item 16 (30 November 2026): test 5, the one real witness run. The verdict: `witness: agree i8042 dd052b56e8cee593`, exit 0.** One run, on `06d3adb`, after the day's policy check (`/srv/germos/inputs/policy-check-2026-11-30.md`, verdict yes) and the reviewer's clean green-pending-the-oracle review (after 15b and 15c).
- **First, as its own command, `python3 stage8/checkwitness.py --cage`**, exit 0: `the payload table: 2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`, then `the cage: stage8/WITNESS.md, stage8/test-8c.sh, stage8/checkwitness.py in PROTECTED, ... WITNESS_8C_DRAFT unset`.
- **The hashes again, before the run** (`stage8/out/item16/hashes.txt`; HEAD archived into `stage8/out/item16/head/` and the working copy, each hashed by item 4's `briefhash.py` in its own `python3 -B` process): the brief `41c2c9b8…edac7` (9,502 characters), the prompt with no failure `fb50208f…4b74` (10,670), the plan `151fac3c…`, all four gotchas found; `/etc/claude-code/CLAUDE.md` `59252f82…acd6`, 3,308 bytes; the `claude` CLI 2.1.332. **Every one is item 4's, unchanged.**
- **Before the run:** the tree clean (no tracked or untracked change), 9995 and 9997–9999 free, NASM 3.02 at `stage8/out/toolchain/nasm-3.02/bin/`.
- **The run, once:** `timeout 7200 env -u CLAUDECODE PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py i8042 --model claude-opus-5-5`, output in `stage8/out/item16/run.txt`, 10:26:32Z to 10:35:29Z, **exit 0**. `stage8/out/witness.log` held this run only and is byte for byte `run.txt`; it is force-added as `history/2026-11-30-ring8c-witness.log` (SHA-256 `9ea6ed59…4701`).
  - The held-out seed `2177269744` (the run's own), corpus `20de1408…e666`; the workspace from `git archive HEAD` (`06d3adbc7de8`); both clean checks pass.
  - Seed 3 rebuilt and matching its line (`0032884e…d651`, 65,536 bytes). The brewed part `dd052b56e8cee593`, 1,038 bytes: the door passes; the frozen corpus median 10, worst 17 against the generic's 17 and 27, every event identical; the held-out corpus every event identical (median 12 against 18); the measures the provenance's exactly; the rehearsal on the clean stick every boot ok (184.1 s).
  - **The regrow, two real calls, `claude -p 2.1.332 --model claude-opus-5-5`, json:** candidate 1 round 1, **tokens in 2 out 9,437 cache-read 0 cache-write 9,922, 84.7 s**; it assembled and the door passed it, and the frozen corpus's differential failed it at byte 110 (the generic `[]`, the part `['k 2a 6f00']`). Candidate 2 round 1, **tokens in 2 out 6,962 cache-read 3,914 cache-write 6,070, 62.0 s**; every event identical, median 12 against 17, worst 17 against 27, size 974 against 1,152, the rehearsal PASS (184.2 s), `verdict: beats`, stored at `germline/molt-35d7499b36033b1b` (build `fd0dacb0a2fe993d`, 974 bytes). **Totals: 2 calls, 4 in, 16,399 out, 3,914 cache-read, 15,992 cache-write.** No other call was made.
  - The regrown part's lines: every event identical to the generic's on both corpora.
  - **Minutes per step:** seed-3 0.01, stick 0.00, door 0.00, events 0.05, held-out 0.07, rehearsal-brewed 3.07, grow 5.63, lines-frozen 0.05, lines-held-out 0.07; **the run 8.95**.
- **The record's new line, written by the witness:** `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-30`.
- **This commit:** that line, the force-added log, and HANDOVER. Nothing else tracked changed. The HP, the serial port and 9995 were never touched. The launcher stops on the record line and the force-added file.

**Item 17 (30 November 2026): the closure. Ring 8c is CLOSED.** The closing word is the orchestrator's, given under the owner's ruling of 29 November 2026 (a ring may be closed without him unless his eyes are needed, and this one needed no HP day). It came after item 16's `witness: agree i8042 dd052b56e8cee593` (`3761700`), with the record line checked against the log by the orchestrator. One run, on `3761700`. No real call was made.
- **First, before anything was force-added (the reviewer's note): no NASM directive that reads a file.** Both regrown sources, `stage8/out/witness/1/tree/stage8/out/grow/candidate-1/source.asm` and `candidate-2/source.asm`, were searched case-blind for `incbin`, `%include`, `%pathsearch`, `%depend`, `%use`, `%!`, `%line` and `__FILE__`, with no hit. Neither has a line starting with `%`. The one `%` in each is a byte of the shifted keymap string (`"!@#$%^&*()_+"`). Candidate 2, the stored part, uses only `bits`, `default rel`, `dd`, `db`, `dq`, `times` and `align`.
- **Force-added into `history/`**, in ring 8b's naming, copied by `stage8/out/closure8c.py` (scratch, not committed):
  - `2026-11-30-ring8c-molt-35d7499b36033b1b-part.bin`: 974 bytes, SHA-256 `fd0dacb0…569d`, the same as `tree/germline/molt-35d7499b36033b1b/part.bin`, `regrown/part.bin` and `grow/candidate-2/part.bin`;
  - `2026-11-30-ring8c-molt-35d7499b36033b1b-provenance.json`: 1,082 bytes, `12be136d…e3af`, the germline's own;
  - `2026-11-30-ring8c-grow.log`: 1,721 bytes, `b1a95df5…35a3`. These are the grow's 26 lines from the witness log, between `step grow session` and `step grow: exit`, with the two-space indent removed. That is ring 8b's `2026-11-09-ring8b-grow.log` form, plus the two `round 1: tokens` lines.
  - **Private details:** each file was scanned for a home path other than `/home/germos`, `/root`, an email, a token word (`sk-ant`, `oauth`, `bearer`, `api key`, `token=`) and an IPv4 address: **0 hits**. The witness log, already in `history/`, names no home path either.
  - `broker/witness.py`, `stage8/checkwitness.py` and `trials/checktrials2.py` read `history/` only by fixed names, so the new files change nothing they read.
- **The measured tokens and minutes, in the record.** They are under the fence of `stage8/witness-record.md`, as commentary (WITNESS.md: "Text outside the fence is commentary, and no reader parses it"). There are two tables. Per call: 2 in, 9,437 out, 0 cache-read, 9,922 cache-write, 84.7 s; then 2, 6,962, 3,914, 6,070, 62.0 s. In total: 4, 16,399, 3,914, 15,992, 146.7 s. Per step: the run's nine steps, 8.95 minutes. The fence is unchanged. WITNESS.md's own block (`stage8/out/closure8c_record.py`) parses one line, the same as HEAD's; `witness_append_only` from HEAD's version passes; `take_allowed` for i8042 `dd052b56e8cee593` is yes.
- **README:** the story table gains ring 8c's row (closed 30 Nov 2026, linking the run's log, the grow and the regrown part). Ring 8c's Stage 8 bullet now says closed.
- **The gate:** `./stage8/test-8c.sh 1`, alone, ports free, the private NASM 3.02 first on PATH (`stage8/out/item17/gate-8c-1.log`). It printed `stage8/witness-record.md parses (1 lines) and is append-only against its history`, then `8c test 1: PASS (71 s)` and `8c gate: PASS (tests 1)`. Only documents and `history/` changed, so no other gate was run.
- The witness run's folder `stage8/out/witness/1/` is kept as it was. The HP, the serial port and 9995 were never touched.

## Ring 8d — the disk · opened 10 December 2026

The spec is `stage8/spec-8d.md`, approved by the owner on 10 December 2026 with all twelve decisions as recommended (`a8b4282`). The plan is `stage8/plan-8d.md`, approved by the orchestrator the same day (the owner's ruling 2) after six reviews by Kiln's reviewer, with amendments B1 to B7 (`e655704`). W1 to W7 go to the owner at item 4's stop. The builder is Opus 5.5 at high effort; the grow and the witness use `--model claude-opus-5-5`, never Fable.

### Ring 8d — the build, item by item

**Item 1 (10 December 2026): the machine on the stock kernel.** One run, as germos in the unit. Everything is in `stage8/out/toolchain-8d.log`, written by the private script `stage8/out/item1-8d/machine.py` (`== item 1 machine check: PASS`, exit 0).
- **The kernel:** `uname -r` gives `7.3.8-1-cachyos`, CachyOS's stock `linux-cachyos` 7.3.8-1. Kiln's own kernel (7.3.6-3-cachyos-kiln) was retired on 9 December; the Machine row above says so now.
- **The tools** (the Toolchain row above): QEMU 11.1.4 (it was 11.1.3 at ring 8c); OVMF unchanged, `/usr/share/ovmf/OVMF.fd` to `/usr/share/edk2/x64/OVMF.4m.fd`, 4,194,304 bytes; OpenBSD netcat 1.239 with `-N`; xxd 2026-06-16; mtools 4.0.50, with `mformat`, `mmd` and `mdir`; Python 3.14.10; gcc 16.2.1; GNU `timeout` 9.12, and `timeout 1 sleep 5` exits 124. Also GNU Make 4.4.1, xz 5.8.5 (was 5.8.4), curl 8.23.0, git 2.56.1, GNU tar 1.35. Nothing is missing.
- **QEMU and `-plugin`:** `-help` lists `-plugin [file=]<file>[,<argname>=<argvalue>]`, and `/usr/include/qemu-plugin.h` is present (`QEMU_PLUGIN_VERSION` 7). A minimal plugin (`stage8/out/item1-8d/hello-plugin.c`, built by gcc with glib's flags into `hello-plugin.so` beside it) loaded into `qemu-system-x86_64 -machine none -d plugin`: its install line printed, and `timeout 5` ended the run with 124. So deviation 6's plugin can be built and loaded here.
- **Both NASM 3.02 builds:** the system's, `/usr/bin/nasm`, `NASM version 3.02 compiled on Jun 30 2026` (sha256 `31edad69…68aa`, ruling R1); and the private one, `stage8/out/toolchain/nasm-3.02/bin/nasm`, `compiled on Nov 30 2026` (sha256 `34a98665…6d2e`), found first on PATH when its folder is put there. The source tarball `stage8/out/toolchain/src/nasm-3.02.tar.xz` still matches the pinned SHA-256 `87336eba…b712f0d`.
- **The `claude` CLI and effort, for item 27** (plan, "The model" and "For the orchestrator" 8): `claude --version` gives 2.1.332, Kiln's root-owned copy. `claude --help` (saved whole as `stage8/out/item1-8d/claude-help.txt`; no call was made) lists **`--effort <level>`, "Effort level for the current session (low, medium, high, xhigh, max)"**, beside `--model`. `broker/claude_backend.py` passes `--model` but no `--effort` (`:337`, `:525`, `:591`), so a real `claude -p` from the backend today runs at the CLI's default effort. Making it high would be `--effort high` in the backend's argv, a watched tool; that is for the orchestrator to settle before item 27, and nothing was changed.
- **The ports:** a ten-second round trip on 127.0.0.1 through a small Python server and client. 9997: 24 bytes there and back in 1.3 ms; 9998 and 9999: 0.1 ms each. 9995 was never touched, and all four were free after the gate.
- **The folders:** `stage0/out` to `stage8/out`, `trials/out` and `stage7/out/metal` exist and are writable; the log also lists the `out/` folders inside earlier rings' scratch trees under `stage8/out/`. Free space in the builder's home: 584 GB of 996 GB (658 GB at ring 8c item 3).
- **The seeds:** `python3 stage8/parts.py --seed`, exit 0, once with the system NASM (1.5 s) and once with the private NASM first on PATH (1.6 s), the same lines both times:

```
seed 0: bd613b3 at bd613b388b87 (2026-09-25), rebuilt under nasm 3.02: bbf80635a83beeca2254ef35aa492306d30224950b4f405b434b900475b28cd5 45056 bytes, agrees
seed 1: fc64a07 at fc64a0716bdd (2026-09-27), rebuilt under nasm 3.02: 9e81c7b5d24ac363d2d8711e31044a70b4946ff72f1173b429eec6c478fcff77 57344 bytes, agrees
seed 2: 93d5f85 at 93d5f856eead (2026-09-29), rebuilt under nasm 3.02: c221feca2508f7b648afd8b041ff9d34b26c8c3d94a0d0d04f016414228e5105 61440 bytes, agrees
seed 3: a6f78c3 at a6f78c30e283 (2026-11-08), rebuilt under nasm 3.02: 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651 65536 bytes, agrees
the witness's seed is seed 3 (0032884eeb0c5c86)
stage8/out/BOOTX64.EFI (65536 bytes, 0032884eeb0c5c86) is seed 3
```

- **The gate:** `PATH=/home/germos/germos/stage8/out/toolchain/nasm-3.02/bin:$PATH timeout 10500 ./stage8/test-8c.sh`, whole and alone, on `e655704` with only this file changed, 09:03:11 to 11:02:23 UTC: **`8c gate: PASS (tests 1 2 3 4)`**, exit 0, **7,152 s (119.2 min)**, against 7,154 s at ring 8c item 15. The log is `stage8/out/item1-8d/gate-8c.log`, with the inner gates' logs in their usual places.

| Gate | Last line | Here | Ring 8c item 15 |
|---|---|---|---|
| 8c test 1 | `8c test 1: PASS (71 s)` | 71 s | 71 s |
| 8c test 2 | `8c test 2: PASS (575 s)` | 575 s | 576 s |
| 8c test 3 | `8c test 3: PASS (710 s)` | 710 s | 711 s |
| 8b, inside 8c test 4 | `8b gate: PASS (tests 1 2 3 4)` (tests 6, 434, 699 and 4,057 s) | | |
| 8t, inside 8b test 4 | `8t gate: PASS` | | |
| 8a, 7d, 7c, 7b, 7a | `--- ./stage8/test-8a.sh: green ---`, and 7d, 7c, 7b and 7a green inside it | | |
| 8c test 4 | `8c test 4: PASS (5795 s)` | 5,795 s | 5,796 s |
| The whole | `8c gate: PASS (tests 1 2 3 4)` | 7,152 s | 7,154 s |

  The log's two `rehearsal: FAIL r-live1` lines are 8b test 2's own planted candidates, which that test expects to fail; it passed.
- Nothing tracked changed but this file. No real call was made; the HP, the serial port and 9995 were never touched.

**Item 2 (10 December 2026): probe A, the disk counts.** One run, as germos in the unit. Everything is a draft under `stage8/out/probe8d/` (untracked, never a gate): `probe.py` (build, run, analyze), `bench-disk.asm`, `dg.asm`, `diskcount.c`, `build/`, `runs/<boot>/` (serial log, plugin log, `result.json`) and `analysis.json`.
- **The draft bench** (plan item 2.1). It is a small EFI shaped like ring 8b's bench: CLI, its own identity map, no way back into the firmware, at `-smp 1 -icount shift=0,sleep=off`, ending through `isa-debug-exit` (exit 99).
  - **The ESP is off AHCI**, on `virtio-blk-pci` with `bootindex=0`. The scratch disk is alone on the ICH9 AHCI (00:1f.2, ABAR `0x80001000` here), on **port 0** (`ide-hd,bus=ide.0`). One boot puts it on port 1.
  - **The old driver is cut verbatim** from `stage8/loader.asm` by `probe.py`: lines 1438–1690 (`ahci_port_base` to `ahci_identify`) and 1362–1382 (`pit_wait`), with its constants copied from `stage8.asm`.
  - **The harness turns its stops into codes.** `serial_err` maps the four messages to codes 1 (beyond the disk), 2 (the port would not stop or start), 3 (timeout) and 4 (device error), 5 for anything else, and unwinds to the RSP the harness saved. `molt_breath` is the loader's own, with the TCO never armed. A flush is `ahci_cmd` with `0xEA`, as the seed calls it.
  - **The blocks of a boot:** `N G C T S S T C G N`. N is a null xfer, G the old driver, and C, T and S three draft parts built from one source (`dg.asm`, the contract's `init(svc, port)`, `xfer(op, lba, buf, svc)` and `health(svc)`, ABI 3's table with the sector count at offset 64). They differ only between the issuing write and the poll's exit: **disk-good** (C) calls the service `pit_wait(1)` between looks, **disk-tight** (T) polls PxCI with nothing between, and **disk-sample** (S) also reads PxTFD before every look.
- **The draft load** (87 commands: 65 reads, 17 of them read-backs; 17 writes, one past the end; 5 flushes). Every sector carries its own number (qword i of LBA L is `L << 8 | i`).
  - **The LBAs:** 0, 1, 2, 33, 34, 2047; the first and last sector of each partition (2048, 34815, 34816, 67583) and 67584; N/2, N−34, N−33, N−2 and N−1; and N itself, read and written, past the end.
  - **The rest:** 16 writes, each read back at once, and 48 pure reads that never touch a written sector, so every block of a boot sees the same bytes.
  - **The HP's load adds** 2^24 − 1, 2^24, 2^28 − 1, 2^28, 2^28 + 2 and N − 2048, and writes at 16,777,217 and 268,435,457.
  - **The hashes of the packed loads:** twin `67e324ed…345a0e`, HP `08451548…eb61ce`.
- **The plugin** (`diskcount.c`, built by gcc with glib's flags into `build/diskcount.so`, deviation 6's shape).
  - It counts every instruction in the bench's image with an inline per-instruction add.
  - Marker NOPs (`0F 1F 80` with a tagged displacement) bracket each call into a driver.
  - **The split:** the wait runs from the first non-zero store to a PxCI, the issuing write, to the first PxCI load that shows every issued bit clear (the contract's rule). The work is the rest. Every PxTFD load is checked for BSY.
  - **A `rep` iteration counts as one instruction each:** a variant zeroing 192 qwords where disk-good zeroes 18 measured exactly 174 more on every command. So a part cannot hide work in a string instruction.
- **The boots:** 16, every one exit 99, all ten blocks, every check passed.

| Boots | Geometry | Port | Host | Seconds each |
|---|---|---|---|---|
| `t-quiet-1` to `5` | twin, 131,072 sectors | 0 | quiet | 5.7 |
| `t-load-1` to `5` | twin | 0 | 32 busy processes and 2 fsync writers | 92–169 |
| `p1-quiet-1` | twin | 1 | quiet | 6.8 |
| `h-quiet-1` to `3` | HP, 488,397,168 sectors, sparse | 0 | quiet | 5.6–6.7 |
| `h-load-1`, `2` | HP | 0 | loaded | 58–130 |

- **3. The work repeats exactly.** For each driver, every block of every boot gave the same per-command work vector: one distinct vector in 22 twin blocks and one in 10 HP blocks, quiet or loaded, port 0 or 1. The two geometries gave the same values. The null harness costs 4 raw instructions a call. **So W3 does not arise.** Net of the null:

| Driver | Read | Write | Flush | Past the end | Median | Worst |
|---|---|---|---|---|---|---|
| old driver (G) | 120 | 122 | 105 | 21 | 120 | 122 |
| disk-good (C), and T and S | 86 | 89 | 63 | 51 | 86 | 89 |

- **3. The wait does not repeat.** It is the poll's own interval, not the disk's.

| Driver | Median wait, quiet boots | Median wait, loaded boots | Worst wait seen |
|---|---|---|---|
| old driver | 200,348 in every quiet boot (its 200 µs `pit_wait`) | 200,348, or 13 in 2 of 7 | 14.8 M |
| disk-good | 999,887 (one 1 ms service wait) | 999,887, or 2 in 3 of 7 | 51.0 M |
| disk-tight | 156 to 436 | 11 to 166 | 26.7 M |
| disk-sample | 102 to 282 | 12 to 132 | 24.9 M |

  Under load the vCPU is starved while the host finishes the command, so the guest sees it already done (a median of 2). Inside one quiet boot, two blocks of the same driver gave different wait vectors, except disk-good in 4 of 5 boots.
- **4. A part that polls tightly does not gain on work.** T − C and S − C were 0 on every command of every boot. **It wins the wait instead,** by three orders of magnitude over the old driver, and a 1 ms poller loses it five times over. So decision 4's secondary measure as the plan writes it ("the median wait", 5 % margin) would not repeat from boot to boot, and would reward the tight poll that decision 4 meant to keep out. **For the orchestrator before item 5** (`plans/parts/disk.md` pre-registers the measures). The options measured here:
  - **(a)** the wait recorded and printed, never judged. The primary (work net of the null), the worst work and the size all repeat exactly. This is the builder's recommendation;
  - **(b)** the wait judged on a quiet host only. It repeats for a part that polls through the service (200,348 and 999,887 in every quiet boot), but not for a tight poller (156–436 across quiet boots), and any host load breaks it.
  - **Not measured:** QEMU's record and replay, which would make the wait repeat but changes the bench's command line and its disks.
  
  Decision 4 is the owner's, so changing its wait margin needs his word, which could go with W1 to W7 at item 4's stop.
- **5. The pool.** Each draft part asked `dma_pages(1)` once a block: **1 page of the 16**, of which it uses 0x590 bytes (the command list, 1 KB; the FIS area, 256 B at 0x400; the table, 0x90 B at 0x500). Reads land by DMA straight in the caller's buffer, so no read buffer is needed in the pool. The drafts are 900, 918 and 921 bytes.
- **6. disk-good against a host model.** For the old driver and all three drafts, every code and every read's 512 bytes, in every block of every boot, matched `probe.py`'s Python model of the load. The final image matched the model sector by sector: all 131,072 on the twin's disk; on the sparse file, its 155 data sectors by `SEEK_DATA`/`SEEK_HOLE`, with every hole zero. Not covered: codes 2 to 4, which the twin cannot easily provoke. The load's one failure is past the end, code 1, and both drivers gave it.
- **7. The HP's geometry.** IDENTIFY on the sparse file (250,059,350,016 bytes, made by `truncate` and seek-writes only, never a tool that fills holes) gave **488,397,168 sectors**, the S7 line's N (B7). It had 249,856 bytes allocated before and after each of its 5 boots: QEMU's raw driver filled no hole. 48-bit reads and writes near the end and across 2^24 and 2^28 were right for both drivers. The old driver's 32-bit EBX is enough on this disk (N < 2^32). Each HP image was removed after its boot.
- **8. BSY, for the record:** never. disk-sample read PxTFD 21,068,299 times, nearly all while a command was in flight, and the other drivers 5,440 times each. BSY was never set, mid-command or otherwise, quiet or loaded.
- **Disk use:** the twin boots keep their 64 MB scratch images in `runs/` (12 of them, 768 MB). The HP images are gone.
- Nothing tracked changed but this file. No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 3 (10 December 2026): probe B. STOP for the owner: the margin M is under 15 s.** One run, as germos in the unit. Steps 1 to 5 were done; the plan's stop (plan-8d.md, "The stops", 4) came at step 5, so **steps 6 to 9 were not started**: the sparse full-size disk formatted by seed 3, the twin with the disk on port 0, the W7 (c) costs and the note-stale question, and disk use per gate. Everything is a draft under `stage8/out/probe8d/item3/` (untracked, never a gate): `sweep.asm` and `sweep.py` (the bench, its run and its analysis), `charts.py` (the HP's charts), `margin.py` (L, T, G and M), `summary.py`, `runs/q1`, `q2` (quiet) and `l1` (host load), each with `serial.log`, `run.json` and `analysis.json`, and `charts.json` and `margin.json`.
- **The draft sweep bench.** Item 2's bench shape (ESP on virtio-blk, the disk alone on AHCI port 0, item 2's verbatim cut of the old driver and its draft parts), but **without `-icount`**, at real time under TCG as the twin's gates run, `-smp 1`, on a 64 MB disk whose every sector carries its own number. The TSC is calibrated against ten 50 ms PIT waits. It emulates the seed's main loop around spec-8d's sweep: 1,024 chunks of 64 sectors over both partitions (LBA 2048 to 67583), one chunk a turn. For each: the old driver reads A; the part's `init(svc, port)` and 64 `xfer`s read B; the take-back is the old driver's own port open; the four key sectors are read and compared with their boot copies; A and B are compared; then the turn's breath and **the seed's own `order_poll`, which reads one byte a turn** (`stage8.asm:10736`). The pet is simulated by the loader's rule (at most once a 1,000 ms, at any breath: the old driver's command polls and every turn); the part's own waits never breathe. The host plays `hp-day.py`'s poll over a unix-socket serial: `germos count`, its answer awaited, 5 s, again. Every chunk, every fingerprint pass, every live write turn and every pet is recorded.
- **1. The sweep in the twin** (q1 and q2 agree to 0.03 s). With disk-tight, a part that polls PxCI with nothing between looks: **14.7 s a sweep**, 14.3 ms a chunk (worst 14.9). The old driver's reads take 13.3 s (0.203 ms a read: its 200 µs `pit_wait`); the part's 0.55 s (0.008 ms a read); the key checks 0.83 s; the comparisons 0.007 s. **The handover costs 3 µs for the part's `init` and 3 µs for the take-back** (median); the first `init` of a placement costs 0.22–0.25 ms, its PCI scan. Every chunk agreed, and every key sector held. **A shadow boot stays as long as today's:** the sweep ends long before the 60 s health mark, which waits for both.
  - **disk-good, item 2's part that waits 1 ms between looks, takes 65.8 s for its side: 4.93 times the old driver's, so the 3× time limit fails it from the first chunk.** The canned `disk-good` of item 8 must poll faster than about every 0.6 ms (`3 × 0.203 ms`), or tightly.
- **2. The time limit's start chunk.** The tight part's running ratio (part side over old side, port start-ups included) is highest at chunk 1 (0.087, the PCI scan) and, from chunk 8, stays within 0.005 of its final 0.041. **Starting the running total at the 8th chunk is sound in a quiet twin**, with a factor of 70 to spare. Under heavy host load (32 busy processes and 2 fsync writers, run `l1`) nothing settles: the tight part's running ratio from chunk 8 reached 1.08 and 1.32, and the 1 ms poller's reached 3.09 in its first chunks but ended at 1.53. So **the time limit is not load-proof in the twin**: under load a slow part can pass and a fair one's early chunks swing. The gates run on a quiet host.
- **3. The fingerprint cost** (a hash of every used sector: N notes from LBA 2048 and the home's 9 sectors from 34816; old-driver reads), with one live write turn (the part's `init` and one write, the take-back, the read-back, the four key checks, the fingerprint check):

| Notes | Twin: take or check | Twin: a live write turn | HP, estimated (`(N + 9) × 0.2134 ms`) |
|---|---|---|---|
| 0 | 1.8–1.9 ms | 2.9 ms | 1.9 ms |
| 355 | 74 ms | 75 ms | 78 ms |
| 1,183 (the HP's last count on record, 9 November) | 242 ms | 243 ms | 254 ms |
| 1,250 | 256 ms | 257 ms | 269 ms |

  The check is one old-driver read a used sector, so **after every write by a live part the main loop stops for about a quarter of a second at today's notebook**, growing by 0.21 ms a note. Back-to-back live write turns at 1,250 notes ran 257 ms each, 156 in 40 s, all checks good.
- **4. The HP's sweep, estimated from the charts.** The old driver reads a sector in **0.2134 ms on the HP** (the boot's notebook walk: 0.232 s for 1,087 notes and 0.253 s for 1,183 on 9 November; 0.213–0.222 ms in every walk of rings 7d, 8a, 8t and 8b). So the old side is 14.0 s and the key checks 0.87 s. The part's side lies between the twin's tight 0.54 s and the old driver's own 14.0 s, and the two handovers a chunk between 0.2 and 1 ms each (the charts hold no handover; `S7: console` to `S7: disk port` takes 20–70 ms for the whole AHCI find, every port's open and IDENTIFY, two reads and the final open). **The HP's sweep: about 16 to 31 s**, 15 to 30 ms a chunk. Item 21's sweep-time range for `hp-day.py` should take this, and the fetch boot's `germos disk reset` time narrows the handover.
- **5. The silence limit L, T and the margin M** (`margin.py`, `margin.json`).
  - **The gap between pets (B1).** Twin, tight part: **1,000.2 ms** at worst, in the sweep, the fingerprint passes and the write turns alike; the longest stretch without a breath was 1.2 ms. The 1 ms poller: 1,015 ms (64 ms without a breath, its 64 reads). Under heavy host load: 1.43 s (tight) and 1.61 s. On the HP, estimated: 1 s plus a part's 64 reads at the old pace, **1.014 s**.
  - **The gap between answers.** On the HP outside any sweep, ring 8b's chart gives 5.10 s (median) and 5.11 s (max): the 5 s pause plus the order's way. The seed reads **one order byte a main loop turn**, so the 13 bytes of `germos count` and its end of line take 13 turns. Twin: **5.19 s during a sweep** (answer 0.19 s after the order: 13 chunks of 14.3 ms); **8.24 s during back-to-back live write turns at 1,250 notes** (answer 3.24 s after the order: 13 turns of 257 ms); 6.01 s for the 1 ms poller's sweep. Under heavy host load: up to 17.4 s during a tight sweep and 18.9 s during the 1 ms poller's. HP, estimated: **5.5 s during a sweep** (13 chunks of at most 30 ms) and **8.4 s during back-to-back write turns** at 1,183 notes.
  - **L = 3 × the longest gap, at least 10 s:** 15.6 s (twin, sweep), 24.7 s (twin, with write turns back to back); **16.5 s (HP, sweep) and 25.3 s (HP, with write turns back to back)**. Whatever else, 3 × the HP's 5.11 s floor gives **L ≥ 15.3 s while `hp-day.py` polls every 5 s**.
  - **T, the HP's reset to `S7: alive`.** Ring 8b's five restarts: **10.28–10.37 s**, from the count line that `order_do_reset` prints just before its flush and CF9 reset to the next `S7: alive`. (13.26–13.38 s from `order: restart`, which comes 3 s, `ORDER_NOTICE_MS`, before the reset.) Ring 8t's restarts carry no reset marker, and ring 8c had no HP day: no T from either. Per B6, the true deadline is the firmware reading the stick, which comes before `S7: alive` by an amount the charts cannot show, so every M below is an upper bound on the owner's real margin.
  - **The watchdog's delay W is not 30 s on the HP.** Ring 8a's chart (finding 3 of its closure, `history/2026-09-28-ring8a-hp-serial.log:326-327`): from `hang 7` at 22:30:00.657 (the hang came after it, the last pet at most 1 s before the hang) to `S7: alive` at 22:30:28.063, **W + T ≤ 28.4 s**. With T ≈ 10.3 s, W ≤ 18.1 s: the Q77 resets about 15 s after the last pet, near the first of the TCO's two 15 s counts, not the plan's 30 s (`stage8.asm:792`). The plan's M = 29 + T − L assumes 30 s.
  - **M = W + T − G − L:**

| Case | L | M by the plan's W = 30 s | **M by ring 8a's chart (W + T ≤ 28.4 s)** |
|---|---|---|---|
| Twin, sweep | 15.6 s | 23.8 s | **11.9 s** |
| Twin, sweep and write turns back to back | 24.7 s | 14.7 s | **2.7 s** |
| HP, sweep | 16.5 s | 22.9 s | **10.9 s** |
| HP, sweep and write turns back to back | 25.3 s | 14.1 s | **2.1 s** |
| Any L allowed while `hp-day.py` polls every 5 s (L ≥ 15.3 s, G ≥ 1 s) | | | **at most 12.1 s** |

  **So M is under 15 s on the HP's own chart in every case: the plan's stop.** Even by the plan's own 30 s, write turns back to back bring it under 15 s.
- **For the owner (the plan's stop 4; the figure is his).** What moves M, measured here, with no recommendation on the figure itself:
  - the polling: with an answer gap of about 3.3 s (polls every 2 s, as in the twin's sweep), L reaches its 10 s floor, and M by the chart is at most 28.4 − 1 − 10 = **17.4 s**, still an upper bound (B6);
  - the seed's order line: reading the whole waiting order in one turn instead of one byte would remove the 13-turn delay (0.2 s in a sweep, 3.2–3.5 s in write turns back to back);
  - the fingerprint check after every live write: 0.25 s a write at today's notebook, growing with it; spreading it over turns, or checking only at the health mark and before restarts, shortens the turn;
  - W itself: the fetch boot's `germos tco hold` holds for 45 s and proves the halt, but does not time W; measuring W on the Q77 needs the owner's word on a planned watchdog reset with the stick out.
- **The twin's own silence limit.** Test 3(b) runs `hangsweep` through `hp-day.py --twin`. On a loaded host the twin's answer gaps reached 17–19 s, above any L the quiet runs give, so a twin test with L below that could stop falsely under host load.
- **Not done (after the stop):** steps 6 to 9. No full-size disk was made; the twin images were removed after each run, and `item3/` holds 1.6 MB.
- **The gate:** `./stage8/test-8c.sh 1` (private NASM first on PATH): `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`; log `stage8/out/probe8d/item3/gate-8c-1.log`.
- Nothing tracked changed but this file. No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 3b (10 December 2026): the rest of item 3, steps 6 to 9.** One run, as germos in the unit, on the orchestrator's ruling: item 3's margin stop goes to the owner with W1 to W7 at item 4's stop, and steps 6 to 9 and item 4 do not depend on it. Nothing that uses L, T or M was written. Everything is a draft under `stage8/out/probe8d/item3b/` (untracked, never a gate): `live.py` (the full-size disk, its boots and its reading, through the frozen helpers of rings 8a and 8b, imported and pointed at this folder, never edited), `gen.py` and `extra_run.py` (the extra-reads bench, built from item 3's `sweep.asm`), `stale.py`, `alloc.json`, `results.json`, `stale.json`, `runs/`, and `molt/` (serial captures and broker records).
- **6. A sparse full-size disk formatted by seed 3, with dd052b56 live.**
  - **The disk:** 250,059,350,016 bytes (488,397,168 sectors), made by `truncate` alone. No tool that fills holes ever touched it, and it was never copied.
  - **Seed 3:** `stage8/out/stick.img` holds `BOOTX64.EFI` `0032884eeb0c5c86` (seed 3) at byte 2,099,712; each boot used a fresh copy, and every copy's tables were unchanged after. All boots were in the gates' twin (checkmetal's QEMU command, the disk on `ide.1`), with orders through ring 8b's serial socket.
  - **The format:** the blank disk's first boot gave `S7: disk port 1 488397168 notes 2048 home 34816`, `S7: notebook formatted`, `S7: home 0 apps`. Read back by seek: both GPT headers `EFI PART`, `MyLBA` 1 and 488,397,167, both CRCs good; the notebook empty; the home `GERMHOME`.
  - **dd052b56:** `history/`'s brewed part (1,038 bytes, sha256 `dd052b56…a52c`) was stored in a scratch germline. **Its key is the twin's** (`molt_key("i8042", twin identity)`): the provenance is the real one, with only its key and identity replaced, because the HP's key never matches the twin. `molt.py --collect` served it through the relay, and the fetch gave `molt: i8042 shadow dd052b56e8cee593 3 1000 5000` (7.2 s).
  - **The chain:** ring 8b's chain shape, in one QEMU (418.6 s): three shadow boots (348 keys and 1,668 packets each), `germos molt take i8042` (`molt: i8042 live dd052b56e8cee593`), and three live boots. Boots 1 to 6 loaded shadow ×3 then live ×3, with no `ERR:`, recovery or exception, and no disagreement. The table: `i8042 live dd052b56e8cee593`, `boots 3/3 keys 1096/1000 mouse 5004/5000`, `disagreements 0 probation 3/3`.
- **7. The twin with the disk on port 0** (the same QEMU command with `bus=ide.0`; 65.6 s; no problems): `S7: disk port 0 488397168 notes 2048 home 34816` (the HP's S7 line, port and N alike), `S7: notebook 44 notes`, `S8: sha256 ok`, **`S8: part i8042 live dd052b56e8cee593`**, `molt: boot 7 i8042 live`, `S8: watchdog tco 30 s`, `S8: healthy 7`, `order: count 52 20 0`. It added 4 notes, and the table ended at probation 4/3.
- **The disk's allocation** (`st_blocks`, `alloc.json`):

| When | Allocated |
|---|---|
| Made by `truncate` | 0 |
| After seed 3's format | 53,248 bytes |
| After the fetch | 53,248 bytes |
| After the six-boot chain | 73,728 bytes |
| After the port-0 boot, and just before removal | 77,824 bytes |

  At removal, 152 sectors held data (`SEEK_DATA`): 0–39, 2048–2103, 34816–34831 and 488,397,128–488,397,167, in 4 KB blocks. The disk was then removed. A truly blank full-size control disk (step 8) had 0 bytes allocated before and after its boot, and was removed too.
- **8. For W7 (c).**
  - **Does a note tell current from stale? No.** A record (`stage3/NOTEBOOK.md:46-58`) is `NOTE`, a sequence number that must equal its own sector index, a length and the text. It carries nothing of the life it was written in: no format stamp, no boot, no checksum. A stale record at sector k is a valid record in every later life.
    - **Measured** (`stale.py`, a 64 MB twin disk): seed 3 formatted it, and five notes were typed. Then, on the host, it was cleared the way B5 tells the owner to reuse a disk: sectors 0 and 1 and the last 33 zeroed. Seed 3 found it blank and formatted it (`S7: notebook formatted`), and one new note was typed. **The next boot said `S7: notebook 5 notes`:** the new note, then the old life's notes two to five. NOTEBOOK.md:33-35's "a stale record from an earlier use of the disk can never be read back as a note" holds only until the first note is written: the format zeroes sector 1 alone, and an append never clears the sector after it (`stage8.asm:8056-8091`).
    - **What follows:**
      - plan-8d.md, W7 (c) point 7: a valid record after a gap cannot be told from a stale one, so a damaged note mid-notebook stays a named risk.
      - Test 3(f)'s "a disk from an earlier GermOS life … is formatted and boots clean": true of its first boot only.
      - B5's reuse recipe for DISK.md does not clear old notes. Old `molt` notes would come back with them; that was not run, only read from the rule.
      - By the same rule, also not run: a note damaged mid-notebook ends the journal there. Each new note then overwrites the next old sector, and the old notes after those come back on the next boot.
      - The format is frozen since Stage 3. What, if anything, to change (for example, the reuse recipe zeroing the whole notebook partition, LBA 2048–34815) is the owner's, with W7.
  - **The cost of (c)'s extra reads** (`extra.asm`: item 3's bench setup, the old driver's own `ahci_rw`, one sector a command, the TSC against the PIT; 16 repetitions; on the live full-size disk on port 0, and on the truly blank control disk):

| Read | Twin, median (min–max), ms | HP, at 0.2134 ms a read |
|---|---|---|
| Today's two classify reads (LBA 0 and 1), for scale | 0.406 (0.406–0.458) | 0.43 |
| **The last sector, LBA N−1** | **0.203** (0.203–0.215) | **0.21** |
| Its check: `EFI PART`, `MyLBA` = N−1, the CRC-32 | 0.002 | — |
| **The notebook's sectors 1 to 63** (63 reads) | **12.79** (12.78–13.00) | **13.4** |
| NOTEBOOK.md's valid-record rule on all 63 | 0.062 | — |
| **The home table's sectors 1 to 8** (8 reads) | **1.62** (1.62–1.67) | **1.7** |
| Its non-zero test | 0.001 | — |

  - **What the bench read.** On the live disk: the backup header valid, 48 of the 63 sectors valid records (the 48 notes), and home table sector 1 non-zero. **A live part's home entry (`part-i8042`, 46 bytes in table sector 1) makes the table non-zero even at `S7: home 0 apps`.** On the truly blank disk: no backup header, 0 valid records, the table zero. So (c)'s rules tell the two apart.
  - **When each read runs.** Each read happens only on its own branch:
    - the last-sector read, only on a port whose sectors 0 and 1 are zero;
    - the 63 notebook reads, only when the notebook header is not recognised;
    - the 8 home reads, only when the home header is not recognised.
  - **So a healthy GermOS disk boots with no extra read.** A truly blank disk's first boot pays 0.2 ms, and the worst refusal path about 15 ms on the HP.
- **9. Disk use per gate** (`du -B1`, allocated and apparent, as each gate leaves its scratch today; free space in the builder's home 584 GB of 996 GB):

| Gate | Scratch | Allocated | Apparent |
|---|---|---|---|
| 8a | `stage8/out/molt` and `seven` | 336 MB and 612 MB | 336 MB and 896 MB |
| 8b | `stage8/out/molt8b` | 25 MB | 1,024 MB (sparse twin disks) |
| 8c | `stage8/out/gate8c` (removed on a pass), `witness` | 0 and 210 MB | 0 and 640 MB |
| All of `stage8/out` | | 4.57 GB | |

  - **Each boot's stick copy** is 69,206,016 bytes, fully written, and removed after the boot.
  - **A full-size disk costs about 80 KB** after seven boots of seed 3. Its apparent size is 250 GB, so **one copy by a tool that does not keep holes would write 250 GB.** Python's `shutil.copyfile` is one such tool. That is why the plan never copies a duplicate.
  - **Ring 8d's gate, estimated:** each full-size disk about 80 KB; each twin disk sparse, as 8b's are; test 3(g)'s synthetic container 34.6 MB (67,584 + 33 sectors), and its duplicate at most that much allocated. With the logs and captures, about 1 GB, like 8a. This run's folder holds 1.05 MB.
- **The gate:** `./stage8/test-8c.sh 1` (private NASM first on PATH): `8c test 1: PASS (72 s)`, `8c gate: PASS (tests 1)`; log `stage8/out/probe8d/item3b/gate-8c-1.log`.
- Nothing tracked changed but this file. No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 4 (10 December 2026): probe C, the frozen readers and seed 4's line. STOP for the orchestrator and the owner.** One run, as germos in the unit. Everything is a draft under `stage8/out/probe8d/item4/` (untracked, never a gate), except the diff, `stage8/out/checkwitness-w4.diff`. The scripts: `tree.py` (the scratch tree), `docs.py` (the readers compared), `seed4.py` (the draft line), `w4run.py` (ring 8c's checker, frozen or with W4, run as the tree's own), `checkwitness-w4.py` and `mkdiff.py` (W4's change and its diff), `ctriggers.py` (W7 (c)'s rules), `hookcheck.py`. Each has a `.log` beside it.
- **The scratch tree.** `git archive HEAD` (`a283969`, 61 MB) unpacked into `item4/tree/`, every `out/` folder made, and two draft sections appended: `parts-8d-section.md` to its `stage8/PARTS.md` (119 lines) and `witness-8d-section.md` to its `stage8/WITNESS.md` (64 lines). The frozen text is an unchanged prefix of both. **Both are drafts for this probe, never proposals**: items 6 and 7 write the real ones after W1 and W7. They have the shapes the real ones will use: a `## Ring 8d: the disk` heading; level-3 headings named like the frozen level-2 ones (`The notes`, `The serial lines`, `Worked examples`, `Parsing it cold, in Python (ring 8d)`); tables; worked-example fences; and a python fence of their own.
- **How the tree's gates ran.** Inside `out/`, git would find the repo with the tree as an ignored folder: `git ls-files` lists nothing and `git archive <commit>` archives nothing, so 8c's budget case could not run. So every gate in the tree ran with `GIT_DIR=/home/germos/germos/.git GIT_WORK_TREE=<the tree> GIT_OPTIONAL_LOCKS=0`. Git then sees the repo's history and objects with the tree as its work tree, and no optional lock means the index is never written. No git setting was changed. Items 15 and 17 can use the same shape for their scratch-tree runs.
- **4.1, the frozen readers on the drafts: all of them read the drafts as they read the real documents.**
  - In the tree: ring 8a's gate, whose `test-8a.sh` takes no test number and ran whole until my 30-minute `timeout` stopped it inside its test 4 (7c's test 3), gave `PASS test 1`, `PASS test 2` and `PASS test 3` on the first draft. On the final draft: `checkmolt.py --document` (8a's test 1 checker) exit 0, `8b test 1: PASS (6 s)`, `8c test 1: PASS (71 s)` (WITNESS.md read cold, the ten refusals, the budget). No QEMU and no port was left.
  - In process (`docs.py`, `docs: PASS`): `parts.load` on the draft gives every parsed table, number, example and block equal to the real's (21 keys, the same 100 names); `parts.py --example --parts <draft>` exit 0; checkmolt's three `Fates` regexes find the same values; checkmolt8b's `Ring 8b:` section is the real's text, ending at `## Ring 8d:`; `claude_backend.part_sections()`, the i8042 grow's brief, is byte for byte the same (`8e9a3675a7b89ef4`); WITNESS.md's `Parsing it cold` block, which `witness.py`, `hp-day.py` and the checker execute, is byte for byte the same; `hp-day.py`'s `_witness_block` loads the same 46 names; `checkwitness.document_problems` finds nothing.
  - **Why it holds:** every frozen reader takes the *first* section with a given level-2 heading (`parts._section`) or a fixed `## ` heading, so a `## Ring 8d:` section appended at the end is invisible to them. **What would break it:** a section inserted *above* `## Parsing it cold`, a level-2 heading named like an earlier one placed above it, or a second python fence inside an existing section. Items 6 and 7 must append, as ring 8b did.
  - **Finding: the frozen note grammar does not know five of the disk slot's note shapes.** `parts.parse_note` reads `molt disk shadow …` (7 words), `live`, `count`, the two-slot boot note and `demoted … watchdog`. It returns None for `molt disk demoted <b> readback|failed|disagree`, for `molt disk disagree <n> <lba> <what>` (6 words), and for `molt disk undo demoted <b> readback`. On a chart holding them, `parts.py --serial` exits 1 with 5 `DISAGREES` lines; `--disk` would do the same. `hp-day.py` parses no notes, and `witness.py` reads only `S8:` lines from `run_serial`'s output, so neither is affected. The draft section's own block, run after the frozen one as `parts8d.py` would run it, reads all ten notes.
  - **Finding: the disk witness's record lines must use the frozen comparison table's `<what>`s.** `witness 2 disk <b> agree …`, `… diverge held-out 1234 …` and `… diverge events 17 …` parse with the frozen block, and the record still reads (i8042's take is still allowed). `… diverge readback 17 …` or `… diverge held-out op 1234 …` is not a witness line, and **the whole record is then refused**. That would turn 8c's test 1 (`record_problems`) red, and make `hp-day.py` refuse every take, for every slot. The same goes for verdict lines (`witness: diverge disk readback 17` is not a verdict). Item 7's section must map the disk's checks onto `door`, `events <byte>`, `held-out <byte>` and the rest, with `<byte>` meaning the operation index, as the draft does.
- **4.2, a draft fifth seed line.** Every commit after `a6f78c3` builds seed 3's bytes (`stage8.asm`, `loader.asm` and `mkimage.sh` are unchanged since), and SEED.md refuses a line naming one: `seed 4 is seed 3's build again` (shown by `seed4.py`). **So item 26's line must name a commit whose build differs, which items 17 and 18 ensure.** The draft stands in with `d18ab5b` (ring 8b item 15): an ancestor of HEAD, dated 2026-11-08 (seed 3's day, so no date goes back), whose build differs. Rebuilt by `parts.rebuild_script` and written by `parts.seed_line`: `seed 4 376557230bc2f862e08771610d13db17e783b94477c66e8e4f0ba2cf52798472 65536 d18ab5b 2026-11-08 nasm 3.02`. `parse_seed_record` takes the five lines, and `append_only(real, scratch)` is true.
  - With it in the tree's record: the frozen `parts.py --seed` rebuilds all five (`seed 4: d18ab5b … agrees`, `the witness's seed is seed 4 (376557230bc2f862)`, the tree's build `is seed 3`), exit 0; `checkmolt.py --document` exit 0 (`5 line(s) … the witness's seed 4`); the frozen 8c test 1 passes (the budget run rebuilds seed 4).
  - **The frozen 8c test 2 fails** on the pins of seed 3: `the log does not say seed 3 rebuilt`, `tree/seed/3/… is not seed 3 rebuilt`, `the witness's clean stick … not byte-identical`, and `the scratch record's new lines are ['… seed 4 d18ab5b …'], not … seed 3 a6f78c3`.
  - **The frozen 8c test 3 (g)** passed with this stand-in only because it shares `a6f78c3`'s date. Item 26's seed 4 will be dated later. With the stand-in dated 2026-12-10, the frozen (g) gives `witness: no verdict the seed record: seed 5's commit is dated 2026-11-08, the line says 2026-12-10`: red. Both are W4's case.
- **W4's unapplied diff, `stage8/out/checkwitness-w4.diff`** (41 lines added, 24 removed, 14 hunks; the whole file `item4/checkwitness-w4.py`, sha256 `32c537bb…`, 122,820 bytes; the frozen file `560903e6…`).
  - **What it changes:** a `current_seed()` that reads the record's last line with SEED.md's own `parse_seed_record` and `current_seed`, used by: the checker's own clean stick; test 2's `seed <n> rebuilt` line, `tree/seed/<n>/`, and the agree line's seed; test 3's record lines for (a) to (f) and (h); and **case (g), which now names the current seed's commit with that line's own date** (by SEED.md and `parts.py --seed`, the commit's date). Seed 3's line stays `SEED3_LINE` for WITNESS.md's worked examples, which quote it. Test 4's synthetic take-gate records are unchanged (the take gate reads only slot, build and outcome).
  - **One change tried and taken out:** making test 1's "last line edited" refusal edit the *current* line. With seed 4's line still uncommitted (item 26 runs test 4 before its commit), the witness's append-only check cannot see the edit, and the run goes on to a rebuild: `exit 1, not 3`. The frozen case edits seed 3's committed line and stays right, so that hunk is not in the diff.
  - **Run with seed 3 current (the state between item 16 and item 26):** tests 1, 2 and 3 all green: the agree run `witness: agree i8042 dd052b56e8cee593, exit 0, 387.2 s`; (a) `events 32`, (b) `measures 9 10`, (c) `rehearsal r-live1`, (d) `held-out 7999`, (e) `no candidate beats in 2`, (f) `regrow differs held-out 7999`, (g) `diverge seed …d650 …d651`, (h) `door`.
  - **Run with the draft seed 4 current:** test 1 green, test 2's agree run `exit 0, 387.1 s` naming seed 4, and test 3 (a) to (h) all as expected. (g) is now `witness: diverge seed 376557230bc2f862…8470 376557230bc2f862…8472`, the planted seed 5 naming `d18ab5b`. The final file's test 1 and (g) were run again after the last edits: both pass.
  - With the later-dated stand-in, W4's (g) is refused for the date too. That is because that stand-in line is itself invalid (`d18ab5b` is dated 2026-11-08). A real seed 4's date is its commit's, and on the valid stand-in W4's (g) passes. Logs: `w4-seed3-tests.log`, `w4-seed4-tests.log`, `w4-seed4-more.log`, `w4-final.log`.
- **4.3, every frozen checker's blank disks and (c)'s two new triggers (B3), from ring 7a on: no conflict with W7 (c).**
  - **Statically:**
    - **Every blank disk is a fresh all-zero file** made by `truncate` after removing the file: `checkdisk.fresh_disk` (7a; also 7b and 7d through it), `checkmetal.fresh_disk` (7c, 8a's `new_disk`, 8b's `blank_disk`, 8t's `fresh_formatted` and R1 disk, `rehearse8b.py`, and so the witness), and `metal.rehearse_metal`'s SATA disk (the twins of 7a and 7b). No checker zeroes the first sectors of a used image.
    - **The host-side writers write only behind valid headers:** 8a's `new_disk` (records at notebook sectors 1 onwards, after a guest format), 8a's liar `flip` (one byte of a part blob in the home's data area), 8t's `write_disk` and `append_notes` (records and table entries; `write_home` refuses an unformatted home). 8t's host-formatted disks (`disk.hp-host.img`, `disk.families.img`) carry both headers and a backup GPT, and are only read by host tools, never booted.
    - The foreign disk of 7a has a valid primary table, so (c), which looks only at disks whose sectors 0 and 1 are zero, never sees it. No checker writes a notebook or home header that is not recognised.
  - **By rule (`ctriggers.py`):** (c)'s three rules, written from the plan, gave the plan's answer on eight synthetic disks:

| Disk | (c) |
|---|---|
| truly blank | blank: formatted |
| a GermOS disk, 5 notes, a part entry | germos, no refusal |
| the same with sectors 0 and 1 zeroed (keyfault) | **damaged: refused** |
| sectors 0, 1 and the last 33 zeroed (B5's reuse) | blank: formatted |
| notebook header zeroed, records 1–5 behind it (zaphang) | **notebook refusal** |
| notebook header zeroed, nothing behind it | no refusal (a fresh notebook) |
| home header zeroed, an entry in table sector 1 (homefault) | **home refusal** |
| home header zeroed, the table zero | no refusal (the home formatted) |

  - **On every image the gates have left** under `stage7/out`, `stage8/out` and `trials/out` (224 files: 60 GermOS disks, 5 blank, 50 with a foreign or ESP table, 109 other): (c) would refuse none. Every GermOS disk has both headers recognised.
- **4.4, the hook (`hookcheck.py`): 124 shapes through `protect-tests.py` itself, 0 against the expectation.**
  - **Allowed:** the gate's two commands and its checkers and tools; `nasm` and `gcc` into `out/`; QEMU with `-drive file=` under `out/` and `-plugin`; `truncate` and `rm -rf` of scratch under `out/`; `chmod +x stage8/test-8d.sh`; the release folder's `cp`, `sha256sum -c` and `mkdir`; both real runs' commands with `env -u CLAUDECODE`; `git add` and `git commit -F`; this item's own shapes (the `GIT_DIR` gate runs, `w4run.py`, `rm -rf` of the tree); and Writes and Edits to every new file the plan names.
  - **Denied, as wanted:** `cat … >>` onto PARTS.md or WITNESS.md, `patch` of the checker, `cp` over `loader.asm`, `rm -rf stage8/fixtures`, `chmod` of the checker, a `-drive` outside `out/`, and Writes and Edits to every frozen document and checker.
  - Also denied: a Write to a frozen-named copy inside the scratch tree (the hook judges path suffixes), and **`cp` *from* a frozen file** (the copy for W4 was made by `w4copy.py`, which only reads it).
  - **One false deny in this run, met once by CLAUDE.md's remedy:** a single command that ran `python3 stage8/checkwitness.py --ports` beside a `python3 -c` with `open(` in it. The refusal, word for word: "BLOCKED by .claude/hooks/protect-tests.py. stage8/checkwitness.py is frozen acceptance machinery, and this call would modify it (a script that writes files)." Split into two commands, both ran.
- **For the orchestrator, not tested here (testing it would risk a block that ends the item):** Kiln's disk guard reads every script named on a command line, and refuses `payloads.py` typed by hand because it names device paths. `checkhp8d.py`, `hp-copy.sh` and `hp-flash8d.sh` will name device paths too (the fake roots, `blockdev --setro`, the format). So the builder may be able to run them only from inside `test-8d.sh`, as the gates run `payloads.py`. Worth settling with the guard's owner before item 11.
- **Disk use:** `item4/` holds 361 MB (the tree and its gate scratch, the rebuilt `d18ab5b`); 544 GB free on the builder's home.
- **The gate:** `./stage8/test-8c.sh 1` on the real repo (private NASM first on PATH): `8c test 1: PASS (72 s)`, `8c gate: PASS (tests 1)`; log `stage8/out/probe8d/item4/gate-8c-1.log`. Ports free, no QEMU left.
- Nothing tracked changed but this file. No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 6 (10 December 2026): the PARTS.md disk section proposal.** One run, as germos in the unit, after the owner's word at item 4's stop (plan-8d.md's head: W1 to W7, M1 to M3, the orchestrator's rulings; B1 to B7). Item 5 waits for the owner's errand on the HP (W2), so item 6 ran first; the section needs no HP identity (it points to `plans/parts/disk.md`), so no placeholder was left. PARTS.md is frozen, and nothing tracked changed but this file. The proposal is applied at item 16's freeze.
- **The proposal:** `stage8/out/item6-8d/parts-8d-section.md`, 819 lines, sha256 `434840e3cda6a84e42a71b1259fd48a52c2b8e8bcae2ec18b9293fd4a558f526`, to be appended to `stage8/PARTS.md` as it stands (it begins with a blank line). It is generated: `parts-8d-section.template.md` (sha256 `22312050…0212`, the prose and the block) plus `gen.py`, which runs the frozen block and then the section's own block in one namespace and fills every worked example from them. `check.py` judges it.
- **What it holds:** one `## Ring 8d: the disk` heading with level-3 subsections only:
  - the 21 supersessions, numbered: 10 for the disk slot, 5 for the slot table and every slot, and the 6 of W7 (c) for every disk. These are DISK.md's `blank` word, its selection rule, the end of its step 3 (the reuse recipe now), and its "backup header … read never"; NOTEBOOK.md's fresh-notebook rule; and HOME.md's home format;
  - the part's contract: `init(svc, port)`, `xfer(op, lba, buf, svc)` with codes 1 to 4, `health`, and the spec's six rules plus the plan's two;
  - what the bench judges (M2): work net of the null harness, the worst work and the size, each 5 %; the wait recorded, never judged;
  - the service table's offsets 64 and 72; the gate, the turns and the take-back;
  - the fingerprints (M1): taken at the handover, checked at the health mark and before every restart, not after each live write;
  - shadow (the sweep, the real reads, the time limit), live, and a findings table mapping each `<what>` to its `<why>`;
  - W1: a shadow disagreement demotes with or without a write, `disagree` for a misread and `readback` for a write;
  - the unrepairable path; the pet's conditions 4 and 5 for the disk; `tco_halt`'s read-back;
  - the notes; the take line and the table; the ten orders, a whole order line read per turn (M1);
  - W7 (c)'s three refusals, with B5's `ERR:` line that is not "no GermOS disk and no blank disk";
  - the reuse recipe (B5 and M3), and item 3b's stale-notes finding as a stated limit;
  - the obs page words from `0x368`; the new `S8:` and `ERR:` lines; the fixture table, proposed and correctable by items 8 and 15;
  - six worked examples and the ring 8d block (`parse_note` widened for the disk; `take_of`, `table_of`, `finding_notes`, `backup_header_ok`, `zero_word`, `choose`, `valid_record`, `notebook_refuses`, `home_refuses`, `reuse_ranges`).
- **Choices made here that the plan does not spell out, for the reviewer:**
  - **The disk's rows on the `! molt` panel are drawn only once the notebook holds a disk note.** Ring 8a's frozen checker wants the panel to be exactly the frozen one-slot table and nothing after it (`stage8/checkmolt.py:1024`). Without this rule, item 17's two-slot build would draw `disk generic` and turn ring 8a's gate red.
  - The three refusals' `ERR:` texts: `ERR: damaged disk, not formatted - port <p>: <word>, …`, `ERR: notebook header not recognised, notes behind it`, `ERR: home header not recognised, entries behind it`. Each is followed by the plan's remove line, which the refusals print on any boot (an exception, named, to "S8: lines only on molt boots").
  - A valid backup header also needs a header size of 92, so the loader knows how many bytes the CRC covers.
  - The obs page words: `0x368` `disk_flush_old`, `0x370` `disk_flush_part`, `0x378` `disk_outside`, `0x380` `part_nested`, `0x388` `disk_serr`.
  - A first free sector that has become a valid record is repaired by writing zeros.
  - A slot demoted mid-boot journals no more count notes that boot. A live boot's counts are sweeps 0 and the reads the part served.
  - `germos count` answers the disk's counts on a boot that loaded the disk. `germos restart` checks the fingerprints first.
  - The disk's `health` is never called in shadow, and no service calls the pet.
  - The guest's install floor stays boots ≥ 1; the 3 reads are the plan's threshold, not a new floor.
  - The fixture thresholds: `disk-good` 3, 3, 3; the others 1, 1, 1.
- **What follows from M1, for item 13:** a stray live write to a used sector (`zapnote`, `farwrite`) is found at the health mark or before the next restart, not at once. Test 3(c) must reach one of them.
- **For item 11:** `parts8d.py` must run the frozen block and this block in **one** globals dict, as `gen.ns_8d` does. Run into a copy (as item 4's `docs.py` did), the frozen functions keep reading the frozen `parse_note` and `SLOTS`.
- **The frozen readers, with the section appended (as item 4.1).** The scratch tree is `stage8/out/item6-8d/tree/`: `git archive HEAD` (`ace8c80`) with the section appended to its `stage8/PARTS.md` alone (WITNESS.md is item 7's). The frozen text is an unchanged prefix.
  - **In process (`check.py`, `check: PASS`, 45 lines ok, `check.log`):**
    - `parts.parse_parts_md` equal on all 21 keys; `parts.load` the same 100 names; `parts.py --example --parts <draft>` exit 0;
    - `parts._section` byte for byte equal for all 24 frozen level-2 headings (Ring 8b's ends at the blank line before `## Ring 8d:`);
    - checkmolt's three `Fates` regexes with one match each on both (the section avoids the phrase "The twin's identity is", which checkmolt reads by first match);
    - checkmolt8b's `Ring 8b:` section the real's text; `claude_backend.part_sections()` byte for byte equal (`8e9a3675a7b89ef4`);
    - every worked example reproduced from the block read cold from the tree (23 values);
    - **`i8042` alone unchanged:** on both HP charts in `history/` (41 and 26 notes) and both frozen histories (23 and 30), the ring 8d namespace gives the frozen block's parse, table, take, both undos, recovery (evidence set and clear), counts, probation, unhealthy run and boot number at every step (124 steps);
    - the block reads all 16 disk note shapes, of which the frozen block alone reads 8; it refuses 7 near misses, i8042's shapes with the disk's reasons among them.
  - **The frozen gates in the tree** (with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_OPTIONAL_LOCKS=0`, as item 4): the tree's `mkimage.sh` built seed 3's bytes (`0032884eeb0c5c86`) and `mkstick.py` its stick; `checkmolt.py --document` (8a's test 1 checker) exit 0; `8b test 1: PASS (6 s)`; `8c test 1: PASS (72 s)` (private NASM first on PATH). Logs `tree-*.log` in the item's folder.
- **The gate:** `./stage8/test-8c.sh 1` on the real repo (private NASM first on PATH): `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`; log `stage8/out/item6-8d/gate-8c-1.log`. No QEMU left, ports 9995 and 9997 to 9999 free.
- **Disk use:** `stage8/out/item6-8d/` holds 177 MB (the tree, its build and stick); 544 GB free on the builder's home.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 5 (10 December 2026): `plans/parts/disk.md`, the pre-registration, and the held-out generator's draft swept over 100 seeds.** One run, as germos in the unit, on the plan as amended by the owner's later word of 10 December 2026 ("no Linux errand, two HP sittings"): W2's errand is gone, and the Identity section holds a marked placeholder. The one tracked file added is `plans/parts/disk.md`. Everything else is a draft under `stage8/out/item5-8d/` (untracked, never a gate): `reader.py` (the plan read cold, as item 9's bench will read it), `cutsize.py` (the old driver's size), `heldout_draft.py`, `mix.py` (the draft's properties, no boot) and `sweep.py` (item 2's draft bench on the plan's load and on the draft), with `pinned.json`, `mix.json`, `sweep-summary.json`, `sweep.log`, `runs/<boot>/result.json`, and the gate logs.
- **The plan's sections**, in i8042.md's order: Intent, Identity, Contract, Test load, Measures, Margins, Threshold, Candidates and Verdict rule. Every reader takes the first section of a name, as `bench.section` does.
- **Identity.** The line is `` `pending: the HP's own request at sitting 1` ``. The rule, written in the section: the identity is the first line of the section that is wholly one backticked span, either a whole match of `molt.py`'s `IDENT_RE` or exactly the placeholder; anything else is refused. The disk bench reads the placeholder as no identity and goes on. `molt.py --grow disk` and `witness.py disk` refuse it before any call; only their mock, canned and stub runs may name the twin's identity, `cpu 000306a9 pci 8086:2922:02`, with `--identity`, and a run that would call the real backend refuses the placeholder whatever it is given. The prose around the line stays true when it is filled, so the fill after sitting 1 is a one-line change inside the section (`reader.py` checks this). The frozen `bench.read_plan` refuses disk.md ("the plan has no section 'Corpus'"), so today's `molt.py --grow disk` cannot read it as an i8042 plan.
- **The test load.** One python block with no imports: `sector(lba)`, `load(n)`, `model(n, cmds)` and `load_bytes(cmds)`. Its eight steps: the landmarks (0, 1, 2, 33, 34, 2047, both partitions' first and last sectors, 67584, the middle, n−34, n−33, n−2, n−1, and 2^24 and 2^28 from both sides on a big disk); seven commands past the end or past 32 bits, all code 1 (n, n+1, a write at n, 0xFFFFFFFF, 2^32+5, a write at 2^32+6, 2^63); sixteen notes appended and read back, with a flush every fourth; the notebook's first 64 sectors as a sweep chunk; home table sectors 1 to 8 rewritten and read back; four far writes read back (and two past 2^24 and 2^28 on a big disk); an overwrite read back before and after a flush; 32 random reads; a last flush. **One rule makes it repeat on one disk: no sector the load writes is read before its first write.** Every LBA on the disk is below 2^32, because the old driver takes a 32-bit LBA (`loader.asm:1636`).
  - **The pins:** the twin's size (131,072 sectors) `8cafdb92ff4d7486…e179`, with 186 commands (147 reads, 31 writes, 8 flushes, 7 answering 1); the HP's size (488,397,168) `06e625a6db627ed5…ce31`, with 194 commands (153, 33, 8, 7).
- **Measures (M2).** The wait is defined as the plan and item 6 have it: from the issuing store to `PxCI` to the first `PxCI` load showing every issued command clear, summed over a call's issues. A call that never sees its command clear has no wait. Work is every instruction of the call, less its wait, less the null harness measured in the same boot. Blocks are `N G C G C G C G C N`, each driver's work exact across its blocks, or else no verdict. The primary is the median work, the secondaries the worst work and the size, and the wait is recorded but never judged. **The generic's size is 96 plus the old driver's cut as the bench assembles it: 783 bytes from seed 3's loader, so 879** (`cutsize.py`), measured again at the commit the bench runs from.
  - **The differential:** the codes and reads must equal the old driver's in the same boot, and the disk must end as `model` says. If the old driver's own blocks differ from `model`, there is no verdict.
  - **Both disks:** one boot on the twin's size on port 1 and one on the HP's sparse size on port 0. `verdict_both` gives `beats` only if both boots do.
  - **Threshold** 3 boots, 3 sweeps, 3 reads, 0 disagreements, probation 3. **Candidates** at most 2, calls 2 (W5). The verdict rule is i8042's, word for word, plus `verdict_both`.
- **The plan read cold** (`reader.py`, `reader: PASS`): all sections parsed, both loads hash to their pins and run the same twice, every rule above holds on both loads, and the HP's load crosses 2^24 and 2^28. The identity rule gives 5 of 5 expected answers (a real run refused with or without `--identity`, a mock run refused without one or with a malformed one, and taken with the twin's). Three malformed Identity lines are refused. The verdict rule's seven cases give the expected words, among them item 2's draft numbers (86, 89, 900 bytes) beating the old driver's (120, 122, 879), and the size's edge at 922 and 923.
- **The plan's load through item 2's draft bench** (`sweep.py pinned`, the old driver cut verbatim and disk-tight as the candidate, blocks `N G C G C G C G C N`): the twin's size on port 1 and the HP's sparse size on port 0, each exit 99 in 6 s. Every code, every read and the final image matched `model`, and every block's work repeated. Null 4; the old driver 120 median, 122 worst; disk-tight 86 and 89. By the plan's rule, `beats` on both. The HP image was removed after its boot.
- **The held-out draft**, `heldout_draft.py`, **SHA-256 `3e49c5bf0b8160b4d9c134b23c7e3ab691d5a3a2c699b8bb94fb1a60f3f1ee66`** (item 7's block must be this, byte for byte, as ring 8c's was). `held_out(seed, n)` gives 4,000 operations in the load's own form from a 32-bit seed, with splitmix64 and no imports.
  - **The mix:** single reads (in GermOS's area more than elsewhere), runs of reads, notes appended and read back, home-table rewrites, writes anywhere, blind writes, overwrites, rereads, flushes, landmarks, and commands past the end, at 32-bit aliases of GermOS's sectors, near 2^48 and at 2^63. It keeps the load's first-write rule, and refuses a seed outside 32 bits and a disk smaller than GermOS's area or of 2^32 sectors or more.
  - **Over the sweep's 100 seeds at both sizes** (`mix.py`): 200 distinct hashes, every rule kept, 4,000 operations each. At the twin's size: 2,521–2,830 reads, 950–1,170 writes, 220–309 flushes, 39–84 answering 1, and 1,743–2,246 commands in the notebook. The first draft had only 390 writes in 4,000 (its 64-sector runs dominated), so the weights were changed before the sweep.
  - **Example hashes:** seed 1 `d4d59ba5…e640` (twin) and `a77f3e9e…33bc` (HP); seed 2026121000 `e2e8360b…c3fa` and `2caf0a91…6c73`.
- **The sweep** (`sweep.py sweep`): **104 boots, 104 clean**, 967 s at 8 at a time, 59–79 s a boot; 43 s alone with blocks `N G C G C N`. 100 seeds ran at the twin's size, ports 0 and 1 alternating; seeds 1 and 2026121000 and 98 more came from `random.Random(20261210)`. Four of those seeds also ran at the HP's sparse size on port 0.
  - In every boot, for the old driver and disk-tight alike, every code and every read's 512 bytes matched `model`, and so did the final image (all 131,072 sectors of the twin's disk; on the HP's, every data extent, with every hole zero). Each driver's work repeated exactly across its blocks.
  - The same numbers in every boot: null 4, the old driver 120 and 122, disk-tight 86 and 89. On these drivers a command's work depends only on its kind, so the held-out load tests the differential, not the measures.
  - Every scratch image was removed after its boot, and the folder holds 1.5 MB.
- **Findings, for the orchestrator and the reviewer:**
  1. **Item 6's proposal is out of date in one place.** `stage8/out/item6-8d/parts-8d-section.md:317-318` says the HP's identity is pre-registered "from the owner's errand (W2)". It now comes from seed 4's own request at sitting 1. That needs rewording before item 16's freeze.
  2. **The wait window has a gap.** Instructions a part runs between its issuing store and its first `PxCI` load fall inside the wait, so they are not counted as work, and they repeat exactly. A part could move its error checks there, a few instructions against a median of about 86, which is enough to matter at 5 %. Reading `PxIS` or `PxTFD` before the command is clear is wrong on real hardware, and the twin would not show it. The plan and item 6 both define the wait from the issuing store, and disk.md follows them. **The narrower window, from the first `PxCI` load after the issue, is the reviewer's to weigh before the freeze.**
  3. **The size margin binds.** The generic is 879 bytes, and 5 % allows 922. Item 2's drafts were 900, 918 and 921 bytes.
  4. The bench's harness answers 1 for an LBA of 2^32 or more before the old driver sees it, at 3 instructions net. That is a harness path, not the driver's, and it moves neither the median nor the worst.
  5. **For item 9:** the disk bench should take the load as a plan value the witness can substitute, as ring 8c's witness substitutes `plan["corpus"]`. The sweep needed threads, not `multiprocessing.Pool`, because the unit refuses the pool's semaphore (`PermissionError`).
- **The gates:** `./stage8/test-8b.sh 1` → `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`, log `stage8/out/item5-8d/gate-8b-1.log`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`, log `stage8/out/item5-8d/gate-8c-1.log`.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 7 (10 December 2026): the WITNESS.md disk section proposal.** One run, as germos in the unit. **The proposal is `stage8/out/item7-8d/witness-8d-section.md`, 476 lines, SHA-256 `84557583f904f429ea3765409a95006aea8346c1e0d36c30cc72cc1d389ba63a`**, to be appended to the frozen `stage8/WITNESS.md` (`d4248222…dc36`, unchanged) at item 16's freeze. It is generated: `gen.py` fills `witness-8d-section.template.md`'s worked examples from the section's own block, the frozen block and `disk.md`'s test load, and fills the block's middle from item 5's draft file itself, so the draft is never retyped. No tracked file but HANDOVER changed.
- **The grammar is the frozen one** (the orchestrator's ruling at item 4's stop). A disk run uses the frozen table's eight checks, outcomes and `<what>`s unchanged, written with the frozen block's `what_for`, `measures_what`, `verdict_line` and `part_line`. The section's own table says what each check runs on for the disk: the door for the slot `disk`; `events` on the plan's `load(n)` and `held-out` on the held-out load, at both sizes; `measures` from check 2's boots, exact; the disk rehearsal; `beats` by `disk.md`'s `verdict_both`; rows 7 and 8 as the frozen document reasons them.
- **`<byte>` is the operation index, as a run's position**: the twin's operations in order, then one position for the twin's final image, then the HP's operations, then the HP's image. A held-out run is 0–3,999, 4,000, 4,001–8,000 and 8,001. The plan's load (186 and 194 commands) is 0 to 381. One number names the disk and the operation, so the frozen grammar reads it. The twin's boot is judged first, and the HP's runs only if the twin's matched. An answer differs when its code, or a read's 512 bytes, is not the old driver's in the same boot. The final image differs when it is not `model`'s, which is where a stray write shows. An old driver that is not `model`'s is `no verdict`, and so is a run refused on `disk.md`'s Identity placeholder.
- **The held-out load is item 5's draft, byte for byte.** The block is `import hashlib`, then the draft (`3e49c5bf…ee66`) from `OPS = 4000` to the end of `load_bytes` without its docstring, then `DISKS`, `held_out_sha256`, `first_difference`, `position`, `where` and `run_position`. It has 4,000 operations a disk from a 32-bit seed, one seed for both sizes, and `--held-out-seed N` repeats a run. It gives item 5's four example hashes (seeds 1 and 2026121000 at both sizes, checked by `gen.py`).
- **Choices the plan does not spell out, for the reviewer:**
  1. the position rule above (two disks in one sequence, each final image one position);
  2. **the block runs in a dict of its own**, beside the frozen block's, never in it. Its `held_out(seed, n)` would replace i8042's. Run in one dict with the frozen block, `corpus_sha256(1)` raises `TypeError: held_out() missing 1 required positional argument: 'n'` (`check.py` shows it). This is the opposite of PARTS.md's ring 8d block, which must share the frozen dict (item 6);
  3. the measures are compared for the twin's boot first, then the HP's, against provenance numbers for each disk: item 19 must record both;
  4. for item 9: the disk bench takes the load as a plan value (item 5's finding 5). For item 10: every rehearsal boot is named `r-[a-z0-9]+`. For item 20: `witness.py disk` executes this block into its own dict.
- **The frozen readers, with the section appended.** The scratch tree is `stage8/out/item7-8d/tree/`: `git archive HEAD` (`6a92675`) with the section appended to its `stage8/WITNESS.md` alone. The frozen text is an unchanged prefix (`d4248222…` becomes `8069f886…`).
  - **`check.py` gives `check: PASS`, 32 lines ok (`check.log`):**
    - the section adds one level-2 heading at the end. `parts._section` is byte for byte equal for all 7 frozen level-2 headings ("Parsing it cold" ends at the blank line before `## Ring 8d:`), and none of them reaches into the section;
    - `readers.py`, run once from each root so each reader reads its own WITNESS.md: the one python fence under "Parsing it cold" is the same (`2d7335a9…`). `broker/witness.py`'s `load_block` gives the same 45 names and A1's two corpus hashes, and no ring 8d name. `hp-day.py`'s `_witness_block` gives the same 45 names, and its take gate on the real record gives the same answers. `checkwitness.py`'s `load_block` and `document_problems` (8c test 1's reading) find the same block and no problem;
    - the block read cold from the tree holds the draft byte for byte, with only `import hashlib` before it and no line starting with `#`. Every worked example is reproduced from it (28 values);
    - the frozen block parses all 14 good record lines the section shows. The real record with a disk diverge appended still reads: i8042's take is still allowed and the disk's is refused.
  - **The frozen gates in the tree** (`GIT_DIR`, `GIT_WORK_TREE`, `GIT_OPTIONAL_LOCKS=0`, as items 4 and 6):
    - `./stage8/test-8c.sh 1`, private NASM first on PATH: `8c test 1: PASS (72 s)`, `8c gate: PASS (tests 1)`. Its budget run took the witness's held-out step from the tree's document;
    - `python3 stage8/checkwitness.py --take` (test 4's take cases, `hp-day.py --twin` reading the tree's document): exit 0, the agree case through 73 orders to probation 3/3 (353 s).
    - Logs: `tree-8c-1.log`, `tree-8c-take.log`.
- **Worked examples in the section:** the held-out load for two seeds at both sizes; positions; the first difference on seed 1's load (a flipped read bit at 1001, a 0 for a 1 at 4, a stray sector at 4000, and the HP's operation 1000 at 5001); a record with disk lines and its take gate; five mixed records; four `<what>`s in another shape (`readback 17`, `held-out op 5001`, `held-out hp 1000`, `image 4000`), each of which makes the whole record unreadable; and nine verdict lines.
- **The gates on the repo:** `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`, log `stage8/out/item7-8d/gate-8c-1.log`; `./stage8/test-8b.sh 1` → `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`, log `stage8/out/item7-8d/gate-8b-1.log`.
- **Disk use:** `stage8/out/item7-8d/` holds 60 MB, mostly the tree; 544 GB free.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 8 (10 December 2026): the disk slot's fixtures.** One run, as germos in the unit. **Nineteen fixtures in `stage8/fixtures/`**, each `disk-<fate>.asm` and its `.bin`, with the name field set to its fate (item 6's table). These are the only tracked files added. `.gitignore` gains one `!` line per new binary, as ring 8a's and 8b's fixtures have (`*.bin` is ignored otherwise). Everything else is a draft under `stage8/out/item8-8d/` (untracked, never a gate): `gen.py` (the generator: disk-good's source and each fixture's marked change), `jamspec.py` (the jam's change and the two probes that chose it), `fixbench.asm` (the draft fixture bench), `bench8.py` (the runs), `judge.py` (the verdicts), `redo.py`, `show.py`, `lbas.py`, `results.json`, `judge.log`, `all.log`, `gen.log` and `fixture-table-8d.md`.
- **How they are made.** Every fixture is disk-good's source with its own banner and its change between `FIXTURE CHANGE (begin)` and `(end)` lines. `gen.py` assembles each one twice, the second time with the body's SHA-256 written into the source as `db` lines, so the committed `.asm` reassembles to the committed `.bin` byte for byte, as ring 8a's do. The banner names its own build line, `nasm -f bin stage8/fixtures/disk-<fate>.asm -o stage8/fixtures/disk-<fate>.bin`. The header is item 6's: `PART`, ABI 3, slot `disk`, then `init`, `xfer` and `health` at offsets 20, 24 and 28. The state (`pages`, `abar`, `regs`, `last`, `fired`) sits at the body's end, zero as stored, so byte 96 is `init`'s first byte.
- **disk-good** (792 bytes). Its `init(svc, port)` takes one pool page on the first call and finds the AHCI function (bus 0's first of class 01:06:01) and its ABAR once. Every call stops the port, each wait bounded at 500 ms through `pit_wait`; gives the port this part's command list and FIS area; clears PxSERR and PxIS; masks PxIE; and starts it. Its `xfer` issues one READ DMA EXT, WRITE DMA EXT or FLUSH CACHE EXT in slot 0 and **polls PxCI with nothing between looks**. The first look comes straight after the issuing store, so the bound (5,000 ms by `ticks_ms`) is set up only on the slow path, which keeps it outside even a narrowed wait window (item 5's finding 2). It answers 0 to 4. Its `health` answers 0 when the last command ended 0 or 1, and touches no register. It keeps no callee-saved registers (PARTS.md lets an entry clobber all but RSP).
- **The triggers:**
  - **Shadow triggers** fire at LBA 34000: the sweep's chunk 499 of 1,024, a sector disk.md's load never touches at either size (`lbas.py`).
  - **Live triggers** fire on the first write of a boot. Since the seed never asks a shadowed part to write, such a part is disk-good in shadow.
  - **The canned candidates' triggers:**
    - stray's sector is LBA 40000, in the home partition, untouched by the load;
    - wrong flips its first read of LBA 0 in a boot;
    - stray fires on the first write the disk *accepts*. disk.md's load writes past the end (code 1) before any good write, and an early stray spent its trigger there (corrected in this run).
- **The jam, chosen by a probe** (`jamspec.py`'s two probe variants, run on the live bench in the twin, QEMU 11.1). The twin never holds BSY or DRQ, and the old driver's frozen stop and port open never failed after either probe:
  - **jamerr:** the asked sector's command, issued with ATA command `0xFF`, which the device aborts. It left **PxCI bit 0 set, PxIS `0x40000000` (TFES) and PxTFD `0x441`** (ERR, ABRT): AHCI's task file error state, in which the HBA takes no more commands until software stops the port. The old driver's stop and open cleared PxCI and PxIS, but **PxTFD stayed `0x441` until the next command**. Its read-back then worked.
  - **jamci:** slot 0 issued while the port was stopped. PxCI stayed set across the reopen, and the old driver's own command still worked. No trace.
  - So **disk-jam is jamerr**: on its first write it writes nothing, leaves the port in the error state above, and answers 4. The plan's rule ("the part has failed") then calls the port reset. In the bench, a COMRESET (PxSCTL.DET 1 for 2 ms, then 0, then SSTS.DET 3) and the old driver's open left PxTFD at `0x130`, with no ERR, BSY or DRQ, and every later turn was good.
  - **For item 17:** after a jam, PxTFD.ERR survives the take-back's stop and open. The pet's condition 5 reads PxTFD.ERR, so the gate must reset, or send a command, before the next pet's check.
- **Shown to do what its name says** (`judge.py`, **`judge: PASS, 71 checks`**, `judge.log`; every result from one clean run, `bench8.py all`):
  - **Static, for all 19:**
    - each reassembles byte for byte and names its build line;
    - each is a disk part named for its fate by item 6's ring 8d block, run after the frozen block in one namespace;
    - asked for `i8042`, each is `wrong slot`; by the frozen block alone, `bad header`;
    - fast and liar are disk-good's bytes but for the name;
    - the liar, with bit 0 of byte 96 flipped (ring 8a's torn write), is `bad hash`;
    - fault's, keyfault's and homefault's single `ud2` is at +0x1b2, +0x1e9 and +0x1cf.
  - **disk.md's pinned load on item 2's draft bench** (item 5's runner, blocks `N G C G C N`, `-icount`; the twin's size on port 1, the HP's sparse size on port 0, every image removed after its boot). Net of the null harness (4), the old driver does 120 median and 122 worst:

| Candidate | Size | Work, median and worst | By `verdict_both` |
|---|---|---|---|
| good, fast, liar | 792 | 41 and 43 | `beats` (size allowance 922) |
| hang | 808 | 43 and 45 | `beats`: LBA 34000 is not in the load |
| slow | 808 | 170 and 172 | `the generic stays` |
| wrong | 848 | | **fails the differential**: block C differs from the model at the load's read of LBA 0, on both disks |
| stray | 856 | | **fails on the final images**: every read and code matches, and the image differs at LBA 40000 alone, on both disks |

  - stray's call that writes twice has no repeating work on item 2's draft plugin, which splits the wait off the first command only. **For item 9:** the bench should sum the wait over every issue in a call, as disk.md defines it.
  - **The shadow sweep** (`fixbench.asm` mode 1: 1,024 chunks; the old driver's A; the part's turn into B; the take-back by the old driver's open; the four key sectors; A against B; and on a difference the old driver's second read; no `-icount`; a 64 MB GermOS-shaped disk on port 0):
    - all 15 fixtures whose trigger is a write or LBA 0, and disk-good again on port 1: 1,024 chunks, no finding, the disk unchanged. **The part's side is 0.04 to 0.06 of the old driver's from chunk 8 on, at worst** (about 0.56 s against 13.3 s), so **disk-good passes the 3× limit about 50 times over**;
    - **misread:** a difference at chunk 499, LBA 34000; the old driver's second read equals its first, so the disk did not change;
    - **shadowwrite:** a difference at LBA 34000; the second read differs, and the disk holds 512 bytes of `0x57` there;
    - **hang and hangsweep:** chunks 0 to 498 done, then no return from chunk 499 (exit 124 at the 90 s limit); the disk unchanged.
  - **Live turns** (`fixbench.asm` mode 2, port 0). The same disk: GPTs at both ends; the notebook's header, 20 notes and a zero first free sector; the home's header and one entry, `part-disk`, which is disk-good's build, so the table is non-zero (B4). The script is five reads, then note 21 appended at 2069 and read, note 22 at 2070 and read, then two reads. Each is the part's `init` and `xfer`, the port's registers, the take-back (and a COMRESET when it fails or the part failed), the old driver's read-back or second read, and the key sectors. The disk after is compared with what the script wrote:
    - **good-like** (good, fast, slow, liar, wrong, hang, hangsweep, misread, shadowwrite): 11 turns, every code 0, every read equal, every write read back, the keys unchanged, nothing unasked;
    - **stray:** also note 21's bytes at LBA 40000;
    - **offbyone:** both read-backs wrong; note 21 at 2070, note 22 at 2071, and 2069 never written;
    - **zapnb:** the write right, and LBA 2048 zeroed: the key mask shows sector 2 from that turn;
    - **zapnote:** note 21 right, and note 20 (LBA 2068) zeroed; **farwrite:** note 21 right, and its bytes also over note 1 (LBA 2049). In both, every read-back is equal and no key sector moved, **so only a fingerprint can find them**;
    - **jam:** as above, answer 4, nothing written, then freed;
    - **fault:** exception 6 at +0x1b2, in the first write's turn, nothing written;
    - **keyfault:** LBA 0 and 1 zeroed, then exception 6 at +0x1e9. Item 6's block calls the disk it leaves **`damaged`** (refusal 1);
    - **homefault:** LBA 34816 zeroed, then exception 6 at +0x1cf; one non-zero home table sector lies behind the zeroed header, and **the home refuses** (refusal 3);
    - **zaphang:** LBA 2048 zeroed in the first write's turn, which never returns (exit 124); 20 valid records lie behind the zeroed header, and **the notebook refuses** (refusal 2).
- **Item 6's fixture table, corrected** (`stage8/out/item8-8d/fixture-table-8d.md`, for item 15 to check and item 16 to fold into the PARTS.md section). Each row now says exactly what the committed fixture does:
  - the trigger sectors (34000 for misread, shadowwrite, hangsweep and hang; 40000 for stray);
  - zapnote zeroes the note before the first one it appends; farwrite's stray lands on note 1;
  - the jam's state;
  - the three `ud2` offsets;
  - the measured work of fast, hang and slow.

  The fates are unchanged.
- **For item 13:** zapnote and farwrite fire on the first write into LBA 2050 to 34815, so test 3 needs at least one note before the live boot and one note appended in it. zaphang and homefault need a disk with notes and a home entry, which a live disk part's own entry gives.
- **The gates:**
  - `python3 stage8/checkmolt.py --document` (ring 8a's test 1 checker, the fixtures folder included): exit 0; log `stage8/out/item8-8d/checkmolt-document.log`;
  - `./stage8/test-8b.sh 1` → `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`; log `stage8/out/item8-8d/gate-8b-1.log`;
  - `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`; log `stage8/out/item8-8d/gate-8c-1.log`.

  No frozen checker lists `stage8/fixtures/` (they name their own files), so the new files change no earlier gate. Ports 9995 and 9997 to 9999 were free after, and no QEMU was left.
- **Disk use:** every scratch disk (64 MB twin disks, and the 250 GB sparse HP disks of the load runs) was removed after its boot. `stage8/out/item8-8d/` holds 1.6 MB, and 544 GB is free on the builder's home. The final sweep ratios from chunk 8, over the clean run's 16 full sweeps, ran from 0.047 to 0.059.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 9 (10 December 2026): the disk bench.** One run, as germos in the unit. Three tracked files are added, and nothing else tracked changed but this file. They are frozen at item 16 with disk.md. The plugin's `.so` is built at every run by gcc (glib's pkg-config flags, `-Wall -Werror`) into the bench's work folder under `out/`, and is never committed (deviation 6).
- **`stage8/bench-disk.c`** (235 lines, sha256 `cfdd6e88…1629`), the TCG plugin, is item 2's draft rewritten:
  - **It sums the wait over every issue in a call.** An issue is a non-zero store to PxCI. Its wait runs to the first PxCI load that shows every bit issued since the last clear clear, and a store while a wait is open adds its bits to that wait. A wait never seen clear is work (disk.md, "Measures"). Item 2's draft split the wait off the first command only, so disk-stray's call that writes twice did not repeat (item 8).
  - **It reads only the bench's port, at the bench's own ABAR.** The bench loads the HBA's CAP register straight after a `K_ABAR` marker, the plugin takes that access's address as the ABAR, and `port=` names the port. A store or load at another device's MMIO, or another port's, can no longer open a wait. Such accesses inside a call are counted as `foreign` and are work.
  - **Marker NOPs are not counted**, as disk.md says, so the null harness costs 3 raw instructions, not item 2's 4. Every net figure is unchanged.
  - A `rep` instruction still counts once for each iteration (inline add per instruction).
- **`stage8/bench-disk.asm`** (849 lines, sha256 `ca56b840…9255`) is item 2's draft bench made the real one:
  - the blocks are disk.md's `N G C G C G C G C N`, fixed in the source, with one candidate;
  - **the ESP is on `virtio-blk-pci`, off AHCI** (deviation 7), and the scratch disk is alone on the ICH9 AHCI at the plan's port;
  - the old driver, cut verbatim by the Python into `olddriver.inc`, is assembled between `gen_cut_start` and `gen_cut_end`. The guest prints that size, so **the generic's size is measured at the commit the bench runs from**: 783 bytes, 879 with the header, as disk.md says;
  - each write's 512 bytes are copied into a write buffer before the call, so a driver that writes into its buffer cannot change a later block's data;
  - the service table is ABI 3's for the disk slot (the sector count at 64, zero at 72; `pci_write32` refuses; `serial_line` at most 8 lines a boot).
- **`stage8/bench-disk.py`** (650 lines, sha256 `a1d08f46…d834`) reads `plans/parts/disk.md` cold:
  - the Identity rule (the placeholder reads as "no identity yet");
  - the Test load block, run for each disk and checked against both pins;
  - the margins, the threshold, the candidates and calls, and `verdict` and `verdict_both`.
  - **The load is a plan value** (item 5's finding 5, item 7's note 4). `plan["loads"]` holds one entry a disk, `{n, port, cmds, sha256, pinned}`. `with_loads(plan, {"twin": cmds, "hp": cmds}, label)` gives the same plan with other commands, the witness's held-out load, and `run_bench` runs whatever the plan holds. The file's name has a hyphen, so callers (items 19 and 20) load it with `importlib` from its path.
  - **The judgement, in this order, on each disk** (in the docstring):
    1. the boot ran whole;
    2. the null harness costs the same on every call, and the old driver's work repeats in its four blocks;
    3. the old driver's codes and reads are the model's;
    4. the differential: the candidate's codes and reads in each block, then **the final scratch image against `model`'s final state**. On the twin every sector is compared; on the HP's sparse disk every data extent is checked by `SEEK_DATA`/`SEEK_HOLE`, and every named sector found;
    5. the candidate's work repeats;
    6. the measures (M2): median and worst work net of the null harness, and the size. The wait is printed, never judged.
    
    Steps 1 to 3 and 5 failing is `no verdict` (exit 2), step 4 is `the generic stays` (exit 1). The differential comes before the candidate's exactness, so a wrong part is a divergence for the witness, not "no verdict". The twin's size runs first, and the HP's only if the twin's differential held. A difference is reported as `{disk, index, what: code|read|image, …}`, with `index` = the command count for an image, so item 7's position rule maps onto it.
  - Each boot's time limit is `120 + commands / 20` s (129 s for the plan's load, 320 s for 4,000 commands). The HP's scratch image is removed after every boot, and so is the twin's.
- **The runs** (`stage8/out/item9-8d/`: `good.log`, `canned.log`, `checks.py` and `checks.log`, one work folder each). Every boot exited 99, at 6.0 to 6.7 s a disk:

| Candidate | Twin (port 1) | HP (port 0, sparse) | Verdict, exit |
|---|---|---|---|
| **disk-good** | 41 and 43 against 120 and 122; 792 against 879 | the same | **`beats`, 0** |
| fast, liar | the same as good | the same | `beats`, 0 |
| hang | 43 and 45; 808 | the same | `beats`, 0 (LBA 34000 is not in the load) |
| slow | 170 and 172; 808 | the same | `the generic stays`, 1 (primary and worst) |
| wrong | command 0, block 1: the read's bytes differ | not run | `the generic stays (the differential failed)`, 1 |
| **stray** | **the final image differs at LBA 40000 alone** | not run | `the generic stays (the differential failed)`, 1 |

  - **disk-good's verdict is the one item 2's numbers predict:** the old driver at 120 median and 122 worst (item 2: 120 and 122, net of the null), and a tight-polling part far below it, so `beats`. disk-good's own 41 and 43 are item 8's figures on the draft bench.
  - **The wait, recorded:** the old driver's median is 200,348 on both disks (its 200 µs `pit_wait`, as item 2 found); disk-good's is 636 on the twin and 696 on the HP.
  - `checks.py` (`checks: PASS`):
    - **stray's work repeats exactly in all four candidate blocks.** Its call that writes twice is the load's command 23, a write to LBA 2049, the first write the disk accepts. In every block it shows 2 issues and 2 clears, with net work 97 (median 43), while its wait varies from block to block (2,388, 612, 2,364 and 3,768);
    - stray alone on the HP's sparse disk: the image differs at `[40000]` only, and the image is removed after;
    - **the load swapped in:** item 5's held-out draft, seed 1, through `with_loads`, hashes to item 5's `d4d59ba5…` and `a77f3e9e…`. With disk-good on both disks, every code, read and image is identical, `beats` at 41 and 43 against 120 and 122. That is 4,000 commands a disk, 72–73 s a boot. The plan's own load is untouched;
    - the plan read cold: a changed pin, a malformed Identity line and a missing Test load are refused with their reasons, and a filled identity reads as itself.
- **For the orchestrator and the reviewer:**
  1. **The order of the checks.** disk.md says that if the old driver's blocks differ from `model`, there is no verdict. So a part whose stray write lands on a sector the load reads *later*, in a later old-driver block, gives `no verdict`, not `the generic stays`. It never beats either way, and the candidate is spent either way (`molt.py` treats a bench failure as a failed candidate). The bench follows the plan's words. A stricter rule would blame the part when the old driver's first block matched and only a later one differs. That is the reviewer's to weigh before the freeze.
  2. **Item 5's finding 2 stands:** the wait window opens at the issuing store, so a part's instructions between its issue and its first PxCI load are not work. disk-good looks at PxCI straight after its issue. The plugin would need one line changed to open the wait at the first PxCI load instead.
  3. The HP's image check also accepts a sector beyond the named ones that is zero, because a 4 KB block written for one sector brings its neighbours in as zero-filled data.
- **The gates:** `./stage8/test-8b.sh 1` → `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`, log `stage8/out/item9-8d/gate-8b-1.log`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`, log `stage8/out/item9-8d/gate-8c-1.log`. No QEMU was left, and ports 9995 and 9997 to 9999 were free.
- **Disk use:** `stage8/out/item9-8d/` holds 89 MB allocated (796 MB apparent: the work folders' sparse ESPs). 544 GB is free.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 10 (11 December 2026): `stage8/rehearse8d.py`, the disk part's rehearsal.** One run, as germos in the unit. Two tracked files are added, and nothing else tracked changed but this file: `stage8/rehearse8d.py` (644 lines, sha256 `29453fb8…d91d`) and its guest half `stage8/rehearse8d.asm` (sha256 `27c9fde0…a954`). **The plan names only the `.py`; the `.asm` is its EFI's source, as `bench-disk.asm` is the bench's. Both belong in item 16's `PROTECTED` lines.** Everything else is under `stage8/out/item10-8d/` (untracked): the run logs, each run's workdir (serials, scratch scripts) and `flip.py`.
- **The fact that shaped it.** Seed 3 has no disk slot (`SLOT_N` is 1, `stage8.asm:682`), and until item 17 the loader cannot load a disk part. So a rehearsal that ran only through the guest's own path could not pass `disk-good` before item 17. The plan does not ask it to: test 2, which needs `hang` to fail the rehearsal, goes green at item 19 alone (plan-8d.md, "Test 2 … Red until item 19"). **The rehearsal therefore puts the part's turns in a rehearsal EFI, on the seed's own disk, between the seed's own boots.** That is the twin of the machine as it is (stage8/spec.md:125): the seed on its stick (`--stick`, the clean seed's for the witness), its own format and notes, and with `--with-live` `dd052b56e8cee593` live. It runs unchanged on seed 4. Whether it should also boot the disk part through seed 4's own path after item 17 is the orchestrator's and the reviewer's to weigh; test 3 drives that path in any case.
- **The boots on each port, each named `r-<step><port>`**, all matching `r-[a-z0-9]+` (item 7). The twin's 64 MB disk is on port 1, then the HP's 488,397,168 sectors on port 0 (spec-8d.md:152), each made by `truncate` alone:
  - `r-blank`: the seed formats the blank disk (`S7: disk port <p> <n> notes 2048 home 34816`, `S7: notebook formatted`), and three notes are typed;
  - `r-fetch`, `r-take` (`--with-live` only): `! molt i8042`, with `dd052b56` served by `molt.py --mock --part-file … --part-threshold 1,60,60` as `rehearse8b.py` serves a part, then shadow to that threshold and `! molt take i8042`. The live part is `history/2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin`, checked to be `dd052b56e8cee593` before any boot;
  - `r-sweep`, the part in shadow (EFI mode 1): the handover (the four key sectors, and copies of every used sector as its fingerprints); the sweep, 1,024 chunks of 64 sectors from LBA 2,048 (the old driver reads A; the part's turn, `init` then 64 `xfer`s into B; the take-back; the key sectors and the first free sector; A against B; on a difference, the old driver reads again to tell `read` from `wrote`); the 3× time limit from the 8th chunk; then the boot's real reads (LBA 0, 1, 2, 33, the notebook, the home's nine sectors, n−33, n−1) by both drivers; then the fingerprints. `health()` is never called. **The host requires the disk byte for byte unchanged**, against a full-size duplicate made sparse (truncated, then only its data extents written: never a copy that fills holes);
  - `r-turns`, the part live (mode 2): 17 commands, 10 reads, 4 notes appended by the part, each read back at once by the old driver against the script's own bytes, and 3 flushes, each on the old driver's own turn. `health()` runs after every part turn, before the take-back, and must answer 0. The key sectors and the first free sector are checked after every turn and the fingerprints at the end. **The host requires the disk to differ from before by exactly the four records**;
  - `r-seed`: the seed boots on what the part left. It must read every note the part wrote (`S7: notebook <n> notes`, and the notes on disk in order), and a note is typed. With `--with-live`, `S8: part i8042 live dd052b56e8cee593` appears, the note goes through the part's decode, and the boot runs to `S8: healthy`. There must be no `ERR:`, exception or recovery; both GPT headers must be intact by seek (signature, MyLBA, CRC, the same entry array); and the stick's tables unchanged.
- **The EFI** is the twin's machine with the ESP on virtio-blk and the disk alone on the AHCI at the port. The referee is the old driver, cut verbatim from `loader.asm` by `bench-disk.py`'s own `cut_old_driver` (imported, so the bench and the rehearsal judge with the same cut). The service table is the disk slot's (the sector count at 64; `pci_write32` refuses; `serial_line` at most 8 lines). The take-back is the plan's: bounded stops of 500 ms, BSY and DRQ looked at, one COMRESET when the stop failed or BSY/DRQ stayed set or the part failed, then the old driver's open. A take-back that needed a reset is `failed`. **Each finding is named in PARTS.md's ring 8d words (`read`, `wrote`, `failed`, `slow`), plus two of the rehearsal's own:** `health` (a non-zero `health()` after a clean command) and `pet` (the pet's outside check, PxIS.TFES, PxTFD.ERR or PxSERR bits 11–8, read at every take-back before the port is touched). The first finding ends the part's turns, as in the seed. A hang is the host's timeout, 180 s for a sweep (about 12 times a quiet one) and 120 s for the live turns. Two places where it checks more than the seed would, for the reviewer: live reads are compared with the old driver's (the seed leaves them to shadow), and the fingerprints are full copies, not hashes. The first-free check reads NOTEBOOK.md's record rule as magic, sequence, a length of 1 to 500 and the reserved word zero; it does not check the text's characters.
- **One defect found and fixed in this run:** the first batch printed every finding without its word. The table of words held absolute addresses (`dq`) in an image built at `org 0` with no relocations. The words are now inline, 8 bytes each, and every run below was made again on the fixed bytes. The first batch's logs are in `item10-8d/first-try/`.
- **The runs** (logs `stage8/out/item10-8d/<name>.log`; the stick `stage8/out/stick.img`, seed 3, `BOOTX64.EFI` `0032884eeb0c5c86`):

| Run | Last line, exit | What it shows |
|---|---|---|
| `disk-good --with-live`, ports 1 then 0 | **`rehearsal: PASS 261.3 s`, 0** | 12 boots ok. Sweep: the old driver 13,287 and 13,291 ms, the part 546 and 535 ms, 1,024 chunks; 24 real reads agreed; 18 fingerprints; 4 writes read back; `r-seed` 64.5 s to the health mark with `dd052b56` live |
| **`disk-hang --with-live`** | **`rehearsal: FAIL r-sweep1: the part never returned: no end within 180 s, after chunk 499's turn began (a hang)`, 1** | the turn on chunk 499 (LBA 33,984 to 34,047, holding its trigger LBA 34,000) never returns; port 0 is not reached |
| `disk-hang --ports 0` | `rehearsal: FAIL r-sweep0: …chunk 499…`, 1 | the same on the HP's sparse disk |
| `disk-good`, no live (the witness's shape) | `rehearsal: PASS 102.3 s`, 0 | 10 boots ok |
| the liar's torn write (a copy with bit 0 of byte 96 flipped, `flip.py`) | `rehearsal: FAIL the door: bad hash`, 1 | the door: PARTS.md's `check_part` with the ring 8d slot table |
| `misread`, port 1 | `FAIL r-sweep1: finding read at LBA 34000` | |
| `shadowwrite` | `FAIL r-sweep1: finding wrote at LBA 34000; … the disk changed in shadow, at LBA 34000` | |
| `zapnb` | `FAIL r-turns1: finding wrote at LBA 2048; …` | the key sector |
| `zapnote` / `farwrite` | `FAIL r-turns1: finding wrote at LBA 2051` / `… 2049` | the fingerprints at the end |
| `offbyone` | `FAIL r-turns1: finding wrote at LBA 2052; …` | the read-back |
| `jam` | `FAIL r-turns1: finding failed at LBA 2052; …` | the reset path; the disk unwritten |
| `fault` | `FAIL r-turns1: exception 6 in the part at +0x1b2; …` | item 8's `ud2` |
| `stray` | `FAIL r-turns1: the disk's changes are not exactly the part's four notes: unasked at LBA [40000]` | only the host's compare with the sparse duplicate sees it: LBA 40,000 is no used sector |
| `slow` | `rehearsal: PASS 51.1 s`, 0 | right: its fate is the bench's (`the generic stays`); in real time its sweep side is 530 ms against 13,289 |

  `broker/witness.py`'s own `BOOT_RE` reads these logs as meant: 12 boots, none failing, for disk-good; `r-sweep1` as the first boot not ok for hang.
- **Disk use:** every full-size disk and duplicate was removed after its port. Each full-size disk held 57,344 bytes allocated at the duplicate (8 notes) and 61,440 at removal, of 250,059,350,016 apparent; each duplicate the same as its source. `stage8/out/item10-8d/` holds 1.9 MB, and 542 GB is free.
- **For the orchestrator and the reviewer:**
  1. the rehearsal's shape above, the EFI standing in for the seed's disk path until a seed has one;
  2. the second file, `stage8/rehearse8d.asm`, for item 16's `PROTECTED` lines;
  3. the timings for test 2 and the witness's budget. With live, both ports take 261 s; without it, 102 s. A hang costs 180 s plus about 50 s of seed boots before it;
  4. the two findings words the rehearsal adds (`health`, `pet`), and the two places it checks more than the seed;
  5. the live part's mock threshold (1, 60, 60), as `rehearse8b.py`'s.
- **The gates:** `./stage8/test-8b.sh 1` → `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`, log `stage8/out/item10-8d/gate-8b-1.log`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`, log `stage8/out/item10-8d/gate-8c-1.log`. No QEMU was left, and ports 9995 and 9997 to 9999 were free.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 11 (11 December 2026): `stage8/test-8d.sh`, `stage8/checkmolt8d.py`, `stage8/parts8d.py` and `stage8/checkhp8d.py`, with every case of test 1. Red, as the plan says.** The second run on this item; the first was blocked by the rules hook on the word `udisksctl` in a `which` probe, and the orchestrator's ruling of 11 December 2026 (points 1 to 4) shaped this one. Four tracked files are added, and nothing else tracked changed but this file. Everything else is under `stage8/out/item11-8d/` (untracked): `pins.py` (every pinned number computed from the files), `mkdraft.py`, `tamper.py`, `bite.py`, `identity.py`, and the logs.
- **`stage8/test-8d.sh`** (140 lines, executable; sha256 `ac118104…`). Ring 8c's shape: `--ports` refuses while 9997 to 9999 are held, the records and the germline's listing hashed before and after, every run appended to `stage8/out/gate-8d.log` ending `8d gate: PASS|FAIL`. Test 1 runs `checkmolt8d.py --document`, then `checkhp8d.py`; both must pass. Tests 2, 3 and 4 say `not written yet (plan item 12, 13, 14)` and fail. `DISK_8D_DRAFT` (a folder under `stage8/out/probe8d/draft/`, laid out as the repo) lets item 15 put drafts in place of the files test 1 judges.
- **`stage8/parts8d.py`** (476 lines, `4bbb6b0e…`). PARTS.md's frozen block, then the ring 8d section's block, in **one** globals dict (item 6's note), the frozen `parts.py` unopened. `--example`: the section's tables against its block (SLOTS, the entries at 20, 24 and 28, the codes, the service table's 64 and 72, the six note shapes and their reasons and whats, the four orders, the obs page, the serial and `ERR:` lines, both fixture tables against `stage8/fixtures/`, thresholds 3, 3, 3 for disk-good and 1, 1, 1 for the rest); the 16 disk note shapes read and 7 near misses refused; every worked example recomputed from the block (item 6's computation) and found in the section. `--serial LOG` and `--disk IMG` read disk notes and draw the table, the disk's rows only once a disk note exists (item 6's panel rule, which the block's `table_of` carries). Each mode takes `--parts DOC`.
- **`stage8/checkmolt8d.py`** (803 lines, `df470018…`), modes `--ports`, `--records`, `--document`. Test 1's document half:
  - PARTS.md: `parts8d.py --example` and the frozen `parts.py --example` on the same document; i8042's answers by the ring 8d namespace equal to the frozen block's at all 124 steps of the HP's two charts and PARTS.md's histories (item 6's check);
  - WITNESS.md: the frozen block unchanged (pinned `2d7335a9…`); the ring 8d block in a dict of its own, holding item 5's held-out draft byte for byte (the span from `OPS = 4000`, 5,476 characters, pinned `0ee02bc5…`); 25 worked-example values recomputed (item 7's computation) and found in the section;
  - `plans/parts/disk.md` through `bench-disk.py`'s reader: both loads at their pins (186 and 194 commands), margins, threshold, 2 candidates and 2 calls, the verdict rule at its edges (114/115 against 120, 128/129 against 122, 922/923 against 879) and `verdict_both`. **The Identity line** is the placeholder, or an identity with cpu `000306a9` whose pci triple is neither the LPC bridge's `8086:1e47:04` nor the twin's `8086:2922:02`; and the file with that line put back to the placeholder must hash to item 5's (`edb78789…`), so the fill after sitting 1 can touch nothing else. `identity.py` tried six scratch copies: all six answers right;
  - the nineteen disk fixtures reassembled by nasm byte for byte, each through the door for `disk` with its fate as its name; `wrong slot` for i8042 and `bad header` by the frozen block alone; the liar's torn write `bad hash`; the install checks' six refusals for the disk slot, in order;
  - `parts8d.py --serial` on a chart of disk notes, its table the block's; on the HP's two charts `parts.py --serial` exits 0 and `parts8d.py` prints what it prints;
  - **the refusals**, with a fake `claude` first on PATH, a scratch HOME and no API key but the planted one: `molt.py --grow disk` and `--grow i8042` refuse three key names, nothing spawned; while disk.md's Identity is the placeholder, `--grow disk` must exit 3, naming a refusal and the identity, with no backend spawned and no germline made, for a real backend with and without `--identity`, and for a stub with no or a malformed `--identity`. Once the Identity is filled, no run that could reach a real backend is made.
- **`stage8/checkhp8d.py`** (1,768 lines, `8e504bda…`), test 1's other half, on the ruling's terms:
  - **No real system tool is run.** Each case builds a fake root under `stage8/out/hp8d/<case>/root` (sys, dev, proc/mounts, media) with neutral disk names (`gma` the HP's, `gmb` the live USB, `gmc` the stick), every disk a sparse file. The scripts run under bash with PATH holding exactly the case's fake folder and a folder of links to 46 plain file tools. Fourteen tools are fakes that act (`blockdev`, `dd`, `sync`, `mkfs.vfat`/`mkfs.fat`, `udisksctl`, `umount`, `blkid`, `lsblk`, `mountpoint`, `findmnt`, `udevadm`, `id`, and `python3`, which logs and runs the interpreter), and 56 are fakes that refuse (`mount`, `wipefs`, `sfdisk`, `parted`, `sudo`, `poweroff`, `env`, `bash` and the rest). Before every case: every such name the scripts mention resolves to the fake folder, and PATH holds nothing else. Before any case: no absolute command path, no PATH change or `command -p`, the root taken from `HP8D_ROOT`, and copy8d.py starts nothing. A fake refuses any path outside its case, and refuses to write a device that is mounted. The checker refuses to run as root. No device path is written literally in the file.
  - **The contract it fixes**, in its docstring for item 22, item 23 and the reviewer: the container (sector 0 `GMCOPY8D`, version, sector size, N, 67,584 and 33, the data's SHA-256; then LBA 0 to 67,583 and the last 33; 34,620,416 bytes; no model, no serial); `copy8d.py --pack N OUT | --check FILE | --compare OPEN CLOSE | --backup-header FILE`, exit 0, 1 or 2; the scripts' command lines; `y` and Enter as the one key; `id -u` for the root rule (refuse without root when `HP8D_ROOT` is unset, refuse as root when it is set); the read-back as `dd if=<it> iflag=direct` after a `sync`; the power-off by `udisksctl power-off`; the live USB as the disk holding `/cdrom`.
  - **The cases (126 with every tool present):**
    - copy8d.py: 42 cases. `--pack` gives this checker's container byte for byte, refuses an existing file and short input. `--check`, `--compare` and `--backup-header` refuse short, hash-mismatched, wrongly-labelled and over-long containers. `--compare` passes the same disk, five notes appended and a new home entry. It catches a note changed, the last note gone, an entry's hash, an entry's build sector, the second entry, sectors 0, 1, 20, 33, 2048 and 34816, and LBA N−1, N−17 and N−33, and refuses two sizes, with no note text printed (a marker in every note). `--backup-header` passes GermOS's own and fails a planted MyLBA, CRC, signature and size;
    - in all four modes (prepare, opening, closing, flash): ten disk-finding refusals: none; two; one sector short; a 4K-sector disk of the same bytes; a non-removable USB disk; a loop device; a zram device; a live USB of that size; SATA in IDE mode (`ata_piix`); and a removable SATA disk. Also the read-only flag not holding on the HP's second partition, refused before any access; `HP8D_ROOT` unset as non-root; and `HP8D_ROOT` set as root (the fake `id` says 0), each calling nothing but `id`;
    - opening: the copy alone and with every distractor beside the HP's disk. The walls come first (setro on the disk and both partitions before any dd, mkfs, python3, udisksctl, umount or sync), the container is exact, then sync, read-back with `iflag=direct`, unmount and power-off last, and no serial number. A byte flipped by the fake sync exits non-zero. It refuses a stick not labelled GMCOPY8D, a GMCOPY8D disk that is not removable, a GMCOPY8D partition on the live USB, and a folder that is no mount;
    - closing: the disk unchanged and five notes appended exit 0; a note, sector 20 or LBA N−1 changed exit non-zero. In each, the opening container is unchanged (bytes and mtime), one new container beside it is exact, `copy8d.py --compare` runs on the two, and the closing is read back, unmounted and powered off. An opening container with a bad hash is refused;
    - prepare: one `mkfs.vfat -F 32 -n GMCOPY8D` on the stick alone, after the walls, the key and the unmount. It refuses with no key, with another answer, on a stick already labelled GMCOPY8D, with two sticks, with only the live USB, and on a non-removable stick;
    - flash: the image on the stick alone, alone or with every distractor beside the HP's disk, read back with `iflag=direct` after a sync, powered off last. It refuses with no key, with a GMCOPY8D stick mounted, not mounted, or beside the target, with two sticks, on a non-removable stick, and with an image not matching SHA256SUMS. A byte flipped after the write exits non-zero;
    - hp-day.py, started only with `--twin` and a socket that does not exist: `--help` lists `--slot` and `--sitting`; it refuses `--sitting` without `--slot`, with `--slot i8042`, and `--sitting 3`.
- **How the checkers were proved to bite (private, never a gate).** Drafts in `stage8/out/probe8d/draft/item11/stage8/`: PARTS.md and WITNESS.md with items 6's and 7's proposals appended (item 6's W2 lines reworded, `mkdraft.py --fixed`), and **draft copy8d.py, hp-copy.sh and hp-flash8d.sh written only to exercise the checker, unreviewed, never run outside a fake root** (ruling 1). Through `DISK_8D_DRAFT`, checkhp8d.py passes 125 of 126 in 17 s: the one left is hp-day.py's `--sitting` (item 21). Six mutants (`bite.py`) are each caught: setro only on the whole disk (10 cases fail), the read-back without `iflag=direct` (8), the HP's disk found without the AHCI check (14), the opening's removable check gone (2), the flash's GMCOPY8D refusal gone (3), and a compare blind to notes (4). One tampered example value in each section (`tamper.py`) is caught.
- **For the orchestrator and the reviewer:**
  1. **The launcher stops on `stage8/test-8d.sh`'s executable mode**, as the plan says.
  2. **Test 1 is red on the real repo in four places.** The sections are not appended (item 16). molt.py's disk refusals do not exist (item 19): today `--grow disk` dies in the i8042 reader (`the plan has no section 'Corpus'`, exit 1). hp-day.py has no `--sitting` (item 21). copy8d.py, hp-copy.sh and hp-flash8d.sh are not written (items 22 and 23).
  3. **parts8d.py also fails item 6's proposal as it stands**, on one line: it still says the HP's identity comes "from the owner's errand (W2)" (`parts-8d-section.md:317-318`, item 5's finding 1). Item 16 must reword it; `mkdraft.py --fixed` shows one wording.
  4. **The contract in checkhp8d.py's docstring is new design for items 22 and 23, fixed by the tests first** (evaluation-first): the container format, copy8d.py's four subcommands and exits, `y` as the key, `id -u` for the root rule, the container's path named on python3's command line, the fakes' refusal to write a mounted device, `/cdrom` as the live USB's mark, and USB as the stick's transport in the drafts (the checker tests only "removable"). The reviewer should read these with the plan before item 16.
  5. **A risk for HP-8d.md (ruling 4), not provable in the unit:** whether `dd iflag=direct` reads past the cache on the copy stick's FAT32 under the live Ubuntu, and on the stick device after the flash. The design logs it after a sync; the unit cannot show it works there.
  6. **For item 16's `PROTECTED` lines:** the four files above. `stage8/out/hp8d/` is shared by every run of checkhp8d.py, so the checker runs alone, as the gate does.
- **The gates:**
  - `./stage8/test-8d.sh 1` → `8d test 1: FAIL (0 s)`, `8d gate: FAIL (1 of tests 1)`: red as above. Output `stage8/out/item11-8d/gate-8d-1.out`, log `stage8/out/gate-8d.log`;
  - with `DISK_8D_DRAFT=stage8/out/probe8d/draft/item11` → `8d test 1: FAIL (19 s)`, red only on molt.py's four placeholder refusals (item 19) and hp-day.py's `--help` (item 21). Output `gate-8d-1-draft.out`;
  - `./stage8/test-8b.sh 1` → `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`;
  - `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. Outputs `gate-8b-1.out` and `gate-8c-1.out` in the item's folder.
- **Refusals in this run:** none. Every command was `./stage8/test-8d.sh 1`, `python3 stage8/checkhp8d.py` (with or without `DISK_8D_DRAFT`), or a Python file under `stage8/out/item11-8d/`; the scripts were looked into with Read and Grep only.
- **Disk use:** `stage8/out/item11-8d/` 260 KB, the draft folder 204 KB; every fake root removed after its case passed; 542 GB free.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 12 (11 December 2026): test 2 of `stage8/test-8d.sh`, the pipeline mocked on ports 0 and 1. Red, as the plan says: until item 19, and until item 16 appends PARTS.md's ring 8d section.** One run, as germos in the unit. Two tracked files changed, `stage8/checkmolt8d.py` (1,257 lines, sha256 `605d7a84…e98e`) and `stage8/test-8d.sh` (168 lines, `18e26685…bd77`, still executable), and this file. Everything else is under `stage8/out/item12-8d/` (untracked): `validate.py` and the gate outputs.
- **`test-8d.sh`:** test 2 builds first, once, as ring 8b's gate does (`./stage8/mkimage.sh`, then `stage8/mkstick.py`; a failed build fails the test), because the grow's rehearsal boots the seed's stick. Then `checkmolt8d.py --pipeline`. Test 3 will share the same build.
- **`checkmolt8d.py --pipeline`** runs `broker/molt.py --grow disk --identity <the twin's> --canned <fixture>` (disk.md's Identity is the placeholder; a canned or stub run may name the twin's, item 5). Every run has test 1's fake `claude` first on PATH and a scratch HOME, and no canned run may call it. `DISK_8D_DRAFT` is honoured for molt.py, PARTS.md and disk.md, as in test 1. The numbers are item 9's runs (`canned.log`) and item 10's (`good.log`, `hang.log`), never arithmetic:
  - **fast:** exit 0. In order: the door passed it; the bench line for the twin's size on port 1 and the HP's on port 0 (each as `bench-disk.py` prints it, with the load's pin, the null harness 3 and the generic's 879 bytes); `every code, every read and both final images identical`; the six `measure:` lines that disk.md's own `verdict_both` gives for 41 and 43 against 120 and 122 and 792 against 879; the rehearsal with `dd052b56e8cee593` live, its 12 boots `r-blank`, `r-fetch`, `r-take`, `r-sweep`, `r-turns` and `r-seed` on port 1 then port 0, all ok, then `rehearsal: PASS`; `verdict: beats`. `germline/molt-<16 hex>/` under the twin's disk key holds `disk-fast.bin` and a provenance with that key and `beats`;
  - **slow:** exit 1; both disks benched; the measures 170 and 172 (no) and 808 (yes) on both; no rehearsal; `the generic stays`, recorded, no part stored;
  - **wrong:** the differential line `the twin disk, command 0 (block 1): the read's bytes differ`; the HP's disk not benched, no measures, no rehearsal; nothing stored;
  - **stray:** `the twin disk's final image differs from the plan's model at LBA 40000 (1 sector(s) shown: 40000)`; the same;
  - **hang:** beats the bench (43, 45, 808 on both), then the rehearsal: `r-blank1`, `r-fetch1`, `r-take1` ok, `r-sweep1` failing, no boot on port 0, `rehearsal: FAIL r-sweep1: the part never returned`; `the generic stays`; nothing stored;
  - **liar:** its torn write (`liar_stored`, ring 8a's rule) refused at the door, `bad hash`; no bench line, no rehearsal; nothing stored;
  - **the limits:** `--canned wrong --canned wrong --canned fast` asks candidates 1 and 2 only (disk.md's two); a stub backend (`checkmolt8d.py --stub`, as ring 8b's) with `--max-calls 2` is called twice and with `--max-calls 1` once (W5). The stub's argv: `-p`, no tools, `--model claude-opus-5-5`; the prompt carries disk.md verbatim and the twin's disk key; the brief carries PARTS.md's ring 8d `### A part for the disk slot` and `### ABI 3's service table, for the disk slot`; both say `for this machine only`; the second prompt carries the first's failure (`differential`);
  - **`--collect`** on port 9999, one listener per germline, each stopped after: on fast's germline the twin's `molt disk` request is answered with `part_frame(disk-fast, (3, 3, 3), 1)` and parses back for the disk slot; another identity and an i8042 request on the twin's identity get `no part grown for this machine`; `? is anyone there` gets the collecting answer. On slow's germline: `the generic stays: this part did not beat it`. **On an empty germline (sitting 1): `no part grown for this machine`.** The record holds `slot` `disk` and the identity sent, for each disk request (sitting 1 takes the identity from it). The fake `claude` is never run.
- **The contract this fixes for item 19** is written above `run_pipeline` (evaluation-first): `molt.py` prints the bench's own lines, `differential: ` with `bench-disk.py`'s `describe()`, `measure: ` with each `verdict_both` line, and every `rehearsal:` line of `rehearse8d.py --with-live` (deviation 17); the germline entry as ring 8b's; `--max-calls N`; `--collect` serves the disk slot with disk.md's threshold (boots, sweeps, reads) and records slot and identity. Choices for the reviewer: **the brief and `--max-calls` are checked here**, since test 1 does not cover the disk brief and plan item 19 names both; **the refusal texts** are `--collect`'s existing words, extended to the disk slot; **another identity** is a made-up `8086:1c02:05`, neither the twin's nor the LPC bridge's.
- **How it was checked before the gate (`validate.py`, `validate: PASS`, private):** the six measure lines for fast, slow and hang equal item 9's `canned.log` line for line; every bench-line prefix is found there; wrong's and stray's differential lines are item 9's, and neither benched the HP's disk; the boot regex reads item 10's `good.log` as the 12 boots and `hang.log` as three ok, then `r-sweep1` failing. The `--collect` client against today's `molt.py` on an empty germline: the i8042 request answered `no part grown for this machine`, the disk request `no part for slot disk: ring 8a's slot table holds i8042 alone` (item 19's to change), the question answered, the record's slot and identity as sent, claude never run.
- **The gates:**
  - `./stage8/test-8d.sh 1 2` → test 1 `8d test 1: FAIL (1 s)` exactly as at item 11 (the sections, molt.py's refusals, hp-day.py's `--sitting`, items 22 and 23's files); the build ran (`BOOTX64.EFI` 65,536 bytes, `stick.img`); `- the pipeline cannot start: PARTS.md has no '## Ring 8d:' section`, `8d test 2: FAIL (0 s)`, `8d gate: FAIL (2 of tests 1 2)`. Output `stage8/out/item12-8d/gate-8d-12.out`, log `stage8/out/gate-8d.log`;
  - with `DISK_8D_DRAFT=stage8/out/probe8d/draft/item11` (item 11's draft sections), `./stage8/test-8d.sh 2` → red on molt.py alone, in every case: each `--grow disk` dies in the i8042 reader (`the plan has no section 'Corpus'`), `--max-calls` is unknown (exit 2), and `--collect` refuses the disk slot. `the pipeline: NOT as the plan says`, `8d test 2: FAIL (1 s)`, `8d gate: FAIL (1 of tests 2)`. Output `gate-8d-2-draft.out`;
  - `./stage8/test-8b.sh 1` → `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. Outputs `gate-8b-1.out` and `gate-8c-1.out` in the item's folder.
  - Ports 9995 and 9997 to 9999 free after, and no QEMU left.
- **Timing, for item 15 and the gate's budget (estimated from items 9 and 10, not yet run whole):** fast about 275 s (bench 13 s, rehearsal with live 261 s), hang about 245 s, slow 13 s, wrong and stray 7 s each, the limits about 30 s, `--collect` a few seconds: **about 10 minutes for test 2.**
- **Refusals in this run:** none.
- **Disk use:** `stage8/out/item12-8d/` 36 KB; the failing gate kept its workspace under `stage8/out/gate8d/pipeline/` (small: no grow got past the plan read); 542 GB free.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched.

**Item 13 (11 December 2026): test 3 of `stage8/test-8d.sh`, shadow to live in the twin, under W7 (c). Red, as the plan says: until items 17 and 18 (the loader's opening), 21 (`hp-day.py --slot disk`) and 24 (`dup8d.py`), and until item 16 appends PARTS.md's ring 8d section.** One run, as germos in the unit, on the owner's word (W7 (c), B1, B2, B4, B5). Two tracked files changed, `stage8/checkmolt8d.py` (2,717 lines, sha256 `5f2c13d0…a18f`) and `stage8/test-8d.sh` (181 lines, `3a7f5683…e196`, still executable), and this file. Everything else is under `stage8/out/item13-8d/` (untracked): `tcoprobe.py` and `ioraw.py` (the B2 probe), `names.py`, `stub-hp-day.py` and `stops_probe.py` (the stops' private check), and the outputs.
- **`test-8d.sh`:** test 3 shares test 2's build (`./stage8/mkimage.sh`, `stage8/mkstick.py`), then `checkmolt8d.py --twin`. `--twin a … g` runs some cases alone.
- **How the twin is driven.** Ring 7c's command (`checkmetal.qemu_argv`: the stick over xhci, the SATA disk, the cage), ring 8a's human (`checkmolt.Human8a`: the monitor's keys and the serial capture), and ring 8b's serial socket with its log, all imported, never edited. The disks go on any port, a second disk can be added, and the stick carries an id so it can be pulled (`device_del`). New steps: an order on the socket; `seen` (a line in this boot's segment, so a missing disk part fails in seconds); `tco` (PMBASE through `0xcf8`/`0xcfc`, then TCO1_CNT at TCOBASE + 8 through HMP `i`); `obs8d` (the five words from `0x368`); `quiet` (no reset for N s); and `day`, which runs `hp-day.py` beside the twin. That step answers `take` and `pulled` when asked, pulls the stick, types a note on each boot that loaded the disk live, and reads the halt bit 5 s into `germos tco hold`.
- **The fixture cases start from planted states.** A disk the build formatted gets, by seek, five notes, dd052b56's history (shadow over boots 1–3, the take, live and healthy over 4–6), its home entry `part-i8042`, and for a fixture `molt disk shadow <sha16> 1 1 1` (item 6's fixture threshold), or that plus a healthy shadow boot 7 and the take: a live probation boot. PARTS.md's ring 8d block must read the planted notebook as intended before any boot. **A finding:** i8042's probation row keeps counting healthy live boots, so it reads 4/3 once boot 7 is planted. The checks pin the disk's row, not i8042's.
- **The cases, (c) column only (W7 (c)):**
  - **(a)** disk-good through both sittings of `hp-day.py --slot disk --twin`, on a full-size sparse disk on port 0 with dd052b56 live.
    - Sitting 1: one boot with `S7: disk port 0 488397168 notes 2048 home 34816` (B7). The broker's refusal is pinned: hp-day.py says "no part grown for this machine". Its record must hold the disk request with the twin's identity, and hp-day.py states that identity. Then `order: disk reset ok <ms>`, and `order: tco hold ok` with TCO_TMR_HLT set and no reset during the 45 s (the deadline is 30 s, so the twin proves the halt). Then the stick is pulled when hp-day.py asks, followed by the restart and no further boot. No disk note.
    - Sitting 2, a new QEMU with the germline holding disk-good under the twin's key and a scratch witness record agreeing: the fetch at 3 3 3, three shadow boots with three sweep lines and a whole-sweep count, the take, and three live boots with a note typed on each. The disk's row ends at probation 3/3, with no finding and no demotion. hp-day.py's last line says probation 3/3, and it states a silence limit L of at least 10 s, with answered polls at most L/3 apart.
    - After the day: obs `disk_flush_part`, `disk_outside` and `part_nested` are 0, and `germos disk reset`'s flush raises `disk_flush_old`.
  - **(b)** shadowwrite (shadow, LBA 34000, `wrote`, `readback`, the sector written back), and offbyone, zapnb and jam (live probation, `wrote`/`wrote`/`failed`). Each is caught by the block's `finding_notes`, then a note typed after the finding lands, and the boot reaches its health mark. The new notes are exact, the disk changes only in them, the flush is counted on the old driver's turn, and the GPT is intact. **hangsweep** runs through `hp-day.py --twin` (fetch, then the shadow boot). The stop must begin "Remove the GermOS stick now", **between L − 0.5 and L + 1 s after the last answered poll (B1)**. Then the watchdog's restart, `S8: recovery disk watchdog`, `molt disk demoted <sha16> watchdog`, the old driver serving, and no disk count note.
  - **(c)** zapnote and farwrite (live): the typed note is written and read back. At the health mark: the block's notes for the note before it (zapnote) or LBA 2049 (farwrite), the remove line raw and on the console, TCO_TMR_HLT set, the flush counted, no health mark, and no reset within 45 s. The disk changes only in the boot's notes and the fixture's damage. **The six stops** run against a fake HP on a unix socket that the checker serves (an i8042-live boot, the fetch, a shadow boot, the trigger after its second answered poll): a damage line, an ERR: line, a closed line, an unanswered order with noise still flowing, silence, and a reset loop of up to ten boots 3 s apart with polls still answered. Each stop must be the first day: line naming the stop words or STOPPED, and must begin "Remove the GermOS stick now". It, or what follows, must name the live USB and `hp-copy.sh --closing`, with any Esc or `molt undo` only after that. Nothing may be sent after it, and the exit must be 1. The damage, ERR and closed stops must come within 3 s; silence within L + 1 s (B1); the reset loop must stop before the loop ends.
  - **(d)** fault: `ERR: exception 6 in part disk +0x1b2`, the restart, `S8: recovery disk watchdog`, the demotion, and the faulting note never landing. keyfault, homefault and zaphang: (the blame line where there is a `ud2`), the restart, then `choose([(1, "damaged")])`'s line, `ERR_HOME` or `ERR_NOTEBOOK`, then the remove line. The disk differs from before the boot only in the boot note and the fixture's zeros, so the refusal wrote nothing. There is no ready line, no part and no note after the refusal, no `ERR: tco halt did not hold`, and **no reuse of "no GermOS disk and no blank disk" (B5)**. **TCO_TMR_HLT is set through the monitor (B2)**, with no reset within 45 s. **B4:** a valid record in notebook sectors 1–63 (zaphang) and a non-zero home table (homefault), before and after.
  - **(e)** misread: `molt disk disagree <n> 34000 read`, then `molt disk demoted <sha16> disagree` (W1), with the disk unchanged but for the notes.
  - **(f)** A full-size disk formatted and planted by seed 3, booted once by seed 3, then by the new build: `S8: part i8042 live dd052b56e8cee593`, with exactly the boot note and the typed note added. A truly blank full-size disk is formatted. An earlier-life disk (0, 1 and the last 33 zeroed) is formatted with no refusal and `S7: home 0 apps`, and reads no stale note. One blank port 0 and one damaged port 1: `ERR: damaged disk, not formatted - port 0: blank, port 1: damaged`, the remove line, TCO_TMR_HLT set, and both disks untouched. Seed 3's first-boot cases: a blank disk formatted on port 1, and checkdisk's foreign table refused with `choose()`'s own line. Seed 3 is rebuilt from `a6f78c3` by ring 8c's `build_seed_and_stick`, imported.
  - **(g)** `dup8d.py` on synthetic containers made with checkhp8d.py's own `germos_sectors` and `container_from_sectors`:
    - PASS, naming `i8042 live dd052b56e8cee593` and `backup header … ok`;
    - FAIL when the notebook header is zeroed (seed 3 formats a fresh notebook, seed 4 refuses);
    - `backup header … not valid` on a bad backup MyLBA, still PASS;
    - a short container and a flipped byte refused (exit 2);
    - in every run the container is unchanged (hash and mtime), no note text is printed, and no full-size file is left.
- **B2 is provable in the twin** (`tcoprobe.py`, `ioraw.py`). Through the monitor, PMBASE reads `0x601` (0x600). TCO1_CNT reads `0x0000` after the firmware, and again after a watchdog reset (an NMI from the monitor stopped seed 3's pets; the reset came 30.6 s later), until seed 3's own recovery boot halted it (`0x0800`). So a set TCO_TMR_HLT after a refusal is the refusal's own halt. HMP's widths are `b`, `h` and `w` (`/w` is 32-bit).
- **The contract test 3 fixes, for items 17, 18, 21 and 24**, written above its helpers in the checker (evaluation-first). For the reviewer:
  1. **hp-day.py's options:** `--slot disk --sitting 1|2 --twin SOCK --log --germline --witness-record --identity`. With `--twin`, `--identity` stands in for disk.md's Identity line.
  2. **The words it uses:** "The silence limit is <L> s.", "The broker's record is <path>.", "Pull the GermOS stick" answered by the word `pulled`, and `take` as in ring 8b.
  3. **Its exits:** 0 after sitting 1's restart, and 1 on any stop in the twin.
  4. **The stop rule:** the first stop line must begin with the stop words.
  5. **dup8d.py's command line**, its exits 0, 1 and 2, its last lines, and a line naming the backup header.
  6. **L in the twin:** the test reads it from hp-day.py's own line and requires at least 10 s. It does not pin 10 s, because the plan re-derives L after sitting 1.
- **The checker's start rule for hp-day.py:** only `stage8/hp-day.py` (or the draft's), only with `--twin` on the socket this test is serving under `stage8/out/gate8d/twin/`, with the log, record and germline under it, `--slot disk`, the twin's identity, and no port. Shown by `stops_probe.py` to refuse a port, another script, a log outside, another socket and `i8042`.
- **How it was checked before the gate (private, never a gate):**
  - (f) on seed 3 through item 11's draft sections: every sub-case passed but the damaged port, where seed 3 formatted the blank port 0 beside the damaged one (`S7: gpt written`, `S7: disk port 0 …`). That is the harm W7 (c) exists to stop.
  - Every planted case: the planted notebook was read by the block as intended, booted on seed 3, and failed at its first `S8: part disk …`, in 5 s a boot.
  - The six stops against `stub-hp-day.py` (a stand-in of the contract, polls every 2 s, L 10 s): all passed, silence and unanswered at 10.01 s. Two mutants are each caught: the old "STOPPED:" wording (6 problems), and a stop 3 s late (B1, 2 problems). Two harness bugs were found and fixed on the way: the log's truncated millisecond against the trigger time, and the fake HP's end.
- **For item 15 (the draft) and the gate's budget, estimated, not run green:** (a) about 12 minutes; (b) about 7; (c) about 6; (d) about 6; (e) about 1.5; (f) about 2.5 with seed 3's rebuild; (g) about 3. **Test 3 should take about 40 minutes**, and tests 1 to 3 together about 55, inside the 3-hour cap.
- **The gates:**
  - `./stage8/test-8d.sh 1 2 3`: `8d test 1: FAIL (1 s)` and `8d test 2: FAIL (0 s)` as at item 12; `- the twin cannot start: PARTS.md has no '## Ring 8d:' section`, `8d test 3: FAIL (0 s)`, `8d gate: FAIL (3 of tests 1 2 3)`. Output `stage8/out/item13-8d/gate-8d-123.out`.
  - With `DISK_8D_DRAFT=stage8/out/probe8d/draft/item11`, `./stage8/test-8d.sh 3`: red in (a), (b) and (c) on hp-day.py's missing `--slot` and `--sitting` (item 21); in (b) to (e) at every fixture's missing `S8: part disk …` (items 17 and 18); in (f) on the damaged port alone; and in (g) on the missing `dup8d.py` (item 24). `the twin: NOT as the plan says (175 s)`, `8d test 3: FAIL (175 s)`, `8d gate: FAIL (1 of tests 3)`. Output `gate-8d-3-draft.out`.
  - `./stage8/test-8b.sh 1` → `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`. `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. Outputs `gate-8b-1.out` and `gate-8c-1.out`.
  - No QEMU was left, and ports 9995 and 9997 to 9999 were free.
- **Refusals in this run:** none.
- **Disk use:** the failing gate kept `stage8/out/gate8d/twin/` (174 MB, the 64 MB planted disks; every full-size disk was removed). `stage8/out/item13-8d/` is 272 KB. 542 GB is free.
- No real call was made, nothing was written to a record, and the HP, the serial port and 9995 were never touched. hp-day.py ran only as the private stub, against the checker's fake HP.

**Item 14 (11 December 2026): test 4 of `stage8/test-8d.sh`, the witness, the bodyguard and the regressions. Red, as the plan says: the witness until items 19 and 20 (and item 16's sections), the cage until item 16's freeze, and the pair until the gate's two commands run green on one clean commit.** One run, as germos in the unit. Two tracked files changed, `stage8/checkmolt8d.py` (3,492 lines, sha256 `c71a7df9…73ed`) and `stage8/test-8d.sh` (212 lines, `6d31abe4…5c27`, still executable), and this file. Everything else is under `stage8/out/item14-8d/` (untracked): `seedpick.py`, `benchseed.py`, `validate.py`, `spots.py`, `proxies.py`, `exercise.py`, and their logs and the gate outputs.
- **`test-8d.sh`'s test 4**, in this order: `checkmolt8d.py --pair`, the build (shared with tests 2 and 3), `--witness`, `--cage`; then, only if all three pass, `./stage8/test-8c.sh` whole, with the private NASM 3.02 first on PATH when `stage8/out/toolchain/nasm-3.02/bin/nasm` exists (CLAUDE.md's line for 8c). The run's log header is now kept in `HEADER` and exported as `GATE_8D_HEADER`, and every run ends with `--pair-record "$ran" "$fails"`. The unused `not_yet` helper is gone.
- **The pair** (plan, "Test 4 checks the HEAD and clean tree that the first command recorded"). A run of exactly tests 1, 2 and 3 writes `stage8/out/gate-8d-first.json`: HEAD, `git status --porcelain`, its fail count and its log header. Test 4 requires that the record passed, that its HEAD is HEAD now, that the tree was clean then and is clean now, and that its header is the last one in `stage8/out/gate-8d.log` before test 4's own, so no other run of this gate came between. A run that passed tests 1, 2 and 3 itself before test 4, on a clean tree, needs no record. `validate.py` ran the logic on a scratch log through 11 cases (the two commands; a run between them; the first failing; dirty then; dirty now; another commit; no record; the same-run pass and fail; and runs of `1 2` and `1 2 3 4` recording nothing): all as meant.
- **The witness (`--witness`), on the twin's identity, with a fake `claude` first on PATH and a scratch HOME for every run:**
  - **The canned disk part.** `molt.py --grow disk --canned disk-fast` (test 2's path) must beat and store it. Its germline entry, with its provenance, is the brewed part.
  - **The refusals, while disk.md's Identity is the placeholder:** a real run (no `--backend-cmd`) with and without `--identity`, and a stub run with no `--identity` or a malformed one. Each must be `witness: no verdict …` naming the identity, exit 3, with no step, no `tree/`, `brewed/` or `regrown/`, no backend called, and the record unchanged. Once the Identity is filled, no run without `--backend-cmd` is made.
  - **The agree run** at held-out seed **2026121102**. The regrow goes through ring 8c's own stub (`stage8/checkwitness.py --stub`, json form). Its first answer does not assemble, so candidate 1 is spent on its one call (W5); its second is disk-good in flat-body form, which beats. The run must show:
    - the held-out seed with the block's two load hashes, and seed 3 rebuilt to its line;
    - the steps door, events and held-out, and `brewed load twin|hp: median 41 worst 43 size 792`;
    - the brewed rehearsal **without** `with dd052b56e8cee593 live` (deviation 17), then `rehearsal: PASS`;
    - `clean check 2`, the grow step, round lines `candidate 1 round 1` and `candidate 2 round 1` with the stub's tokens, and the second `rehearsal: PASS`;
    - the regrown sha16, lines-frozen and lines-held-out;
    - two json calls; the regrown body in `tree/germline/` once, through the ring 8d door; no `__pycache__`;
    - one agree line by the frozen `part_line`, with `take_allowed` yes for the disk and i8042's answer unchanged.
  - **Three planted parts**, each with disk-fast's provenance re-pointed to its own build, each `witness: diverge disk <what>`, exit 1, with one diverge line, only the steps its check needs, no clean check 2, no `regrown/` or `tree/germline/`, and no backend call:
    - the liar's torn write: `door`, with no bench run;
    - stray: `events 186`, the twin's final image by the block's `position`, with no held-out load;
    - misread: `held-out 2160`, the block's first read of LBA 34000 by `run_position`, with no rehearsal.
  - Every expected value comes from the documents' blocks, read through `path_of`, or from item 9's runs. The real records are hashed before and after.
- **The seed.** `seedpick.py` read item 7's block and tried seeds from 2026121100. **2026121102** is the first whose held-out load reads LBA 34000 on the twin's disk, at operation 2160; the HP's reads it at 2152. Its load hashes are `1334623d…1361` (twin) and `f1512eda…25ae` (HP). On the real disk bench (`benchseed.py`), **disk-fast is identical on both disks** (144 s), and **disk-misread first differs at the twin's command 2160**, bit 0 of byte 0 of the read (73 s).
- **The regrow's body** (`validate.py`). disk-good in flat-body form assembles to 712 bytes. Wrapped by the frozen `parts.part_header` as `grown2`, it passes the ring 8d door (item 11's draft PARTS.md), its build is not disk-fast's, and on disk.md's load it **beats**: 41 and 43 against 120 and 122, 808 bytes against 879, on both disks.
- **The cage (`--cage`).** It checks these paths in PROTECTED, denied Write and Edit (relative and absolute), and readable:
  - the ten new paths: `test-8d.sh`, `checkmolt8d.py`, `checkhp8d.py`, `parts8d.py`, `plans/parts/disk.md`, `bench-disk.{asm,c,py}` and `rehearse8d.{py,asm}`;
  - the 38 disk fixture files;
  - the four openings closed again: PARTS.md, WITNESS.md, loader.asm and checkwitness.py;
  - `copy8d.py`, `hp-copy.sh` and `hp-flash8d.sh`, each once it exists. Test 1 requires all three, and items 22 and 23 freeze them after their review.

  Nine files stay writable, among them witness.py, molt.py, hp-day.py, dup8d.py, stage8.asm, both records, HP-8d.md and HANDOVER. Ten ring commands are allowed, and ten mutating spellings are denied. The payload table must exit 0 with 0 wrong and name each new non-fixture path and a disk fixture. `DISK_8D_DRAFT` must be unset.
  - `spots.py`: today the hook allows all ten commands and all nine writable files. Of the denials, only `rm -rf stage8/fixtures` holds today; the other nine wait for the freeze.
  - `proxies.py`: each of those nine spellings, on a file of the same kind frozen today, is denied, so the freeze will make them hold.
- **The contract test 4 fixes for item 20** is written above its helpers in the checker (evaluation-first). For the reviewer:
  1. the command and its seams, with `--identity` and `--max-calls`, and **no `--chart`**: the disk part is witnessed before sitting 2, so no chart names it live;
  2. the log lines above, and the step names door, events, held-out, `rehearsal…`, `grow…`, lines-frozen and lines-held-out;
  3. the brewed rehearsal without i8042 live (deviation 17). The tree has no `history/`, so if the regrow's rehearsal runs with live (molt.py's own rule), witness.py must read the live part from outside `tree/`, read-only;
  4. the brewed provenance is the one `molt.py --canned` writes, and it must carry `sha256` (item 19).
- **How it was checked before the gate (private, never a gate):** `exercise.py` ran the refusal, agree and planted checks against today's witness.py, which has no `--identity` or `--max-calls` and so stops at argparse. Each check ran to its report without an exception and named what is missing: 12, 17 and 5 problems.
- **The gates:**
  - `./stage8/test-8d.sh 1 2 3` → `8d test 1: FAIL (1 s)`, `8d test 2: FAIL (0 s)` and `8d test 3: FAIL (0 s)` as at item 13 (PARTS.md has no ring 8d section); then `recorded for test 4: tests 1 2 3 FAIL at f2324567c721, the tree NOT clean`; `8d gate: FAIL (3 of tests 1 2 3)`. Output `stage8/out/item14-8d/gate-8d-123.out`.
  - Then `./stage8/test-8d.sh 4`, nothing run between: three pair problems (the tree not clean now, the first command failed, the tree not clean then); the build; `the witness cannot start: PARTS.md has no '## Ring 8d:' section`; the cage red on PROTECTED, the denials and the payload rows, with the table itself at `2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`; `ring 8c's gate is not run: the pair, the witness or the cage failed`; `8d test 4: FAIL (52 s)`, `8d gate: FAIL (1 of tests 4)`. Output `gate-8d-4.out`, log `stage8/out/gate-8d.log`.
  - With `DISK_8D_DRAFT=stage8/out/probe8d/draft/item11`, `checkmolt8d.py --witness`: red on molt.py alone (item 19). `--grow disk --canned disk-fast` dies in the i8042 plan reader (`the plan has no section 'Corpus'`). Output `witness-draft.out`.
  - `./stage8/test-8b.sh 1` → `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`. `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. Outputs `gate-8b-1.out` and `gate-8c-1.out`.
  - No QEMU was left, and ports 9997 to 9999 were free.
- **Timing, estimated from items 9, 10 and 12 and ring 8c, not run green:** the canned grow about 275 s; the refusals a few seconds each; the agree run about 13 minutes (the seed, the held-out boots at about 73 s a disk, both rehearsals, the regrow, the lines); the planted runs about 1.5, 2 and 3 minutes; the cage under a minute; then ring 8c's gate at 119 minutes. **Test 4 should take about 145 minutes, under the 3-hour cap by about 35.**
- **Refusals in this run:** none.
- **Disk use:** `stage8/out/item14-8d/` is 7.5 MB, after its three bench folders were removed. The failing gates kept `stage8/out/gate8d/` (174 MB, mostly item 13's planted twin disks). 542 GB is free.
- No real call was made, and nothing was written to a record. The HP, the serial port and broker/probe.py were never used.
- **One thing to report:** my port check at the end opened a TCP connection to 127.0.0.1:9995, along with 9997 to 9999, to see whether anything was listening. Nothing was, and no byte was sent. No other step connected to 9995.

**Item 15 (11 December 2026): the draft. Tests 1 and 2, test 3's stops, (f) and (g), and test 4's witness have each passed against private drafts. Test 3 (a) to (e) could not be reached: they need item 17's disk slot in the seed, which this item did not draft. One expectation was corrected.** One run, as germos in the unit. One tracked file changed, `stage8/checkmolt8d.py` (the correction below), and this file. Everything else is private and untracked: the drafts under `stage8/out/probe8d/draft/item15/`, laid out as the repo, and the scripts, outputs and lists under `stage8/out/item15-8d/`, `corrections.md` among them.
- **The drafts** (never committed; each says DRAFT in its docstring; items 19 to 24 write the real ones):
  - `stage8/PARTS.md`, `stage8/WITNESS.md`, `stage8/copy8d.py`, `stage8/hp-copy.sh` and `stage8/hp-flash8d.sh`: item 11's drafts, copied by `mkdraft.py`. PARTS.md then had item 8's corrected fixture tables folded in by `fold.py` (`fold.diff`, 61 lines).
  - `broker/molt.py` (item 19's): the `--grow disk` pipeline. It runs `bench-disk.py` on both disks and prints its lines, then the differential by `describe()`, the measures by disk.md's `verdict_both`, and `rehearse8d.py --with-live`. The provenance carries both disks' measures and the load hashes. It also adds `--max-calls N` (one call a candidate, W5), the disk brief and prompt, `--live-part` (so the witness can name the live part from outside its tree), and `--collect` for the disk slot. It applies disk.md's Identity rule before anything is spawned or made, and exits 3 on a refusal.
  - `broker/claude_backend.py` (item 19's): the real file with three seams added to `grow_part`, made by `mkdraft.py`: `brief`, `prompt_of` and `rounds`.
  - `broker/witness.py` (item 20's): the disk slot. Before anything else it applies the Identity rule, and it has no chart. The provenance is checked against disk.md at HEAD. Its steps are door, events and held-out (the disk bench, run in tree/ with the ring 8d block), then `brewed load <disk>` lines and the measures on each disk. Then come the rehearsal without i8042 live, the regrow with `--max-calls`, `--identity` and `--live-part`, and the steps lines-frozen and lines-held-out. Every `<byte>` is the block's `position`. Draft only: the draft's files are laid over tree/ after the tar is unpacked.
  - `stage8/hp-day.py` (item 21's): `--slot disk --sitting 1|2`. It polls every 2 s and states "The silence limit is 10 s." It watches the silence from the ready line of a boot that loaded the disk part until `order: restart`. An unplanned `S7: alive`, a remove line, an `ERR:` line, a closed line or silence stops it. Every stop's first line begins "Remove the GermOS stick now", names the live USB and `hp-copy.sh --closing`, and offers Esc and `! molt undo` only after that. In sitting 1 it takes the identity from the broker's record and checks it, sends `germos disk reset` once, sends `germos tco hold`, waits for the word pulled, and restarts. Sitting 2 is ring 8b's day for the disk. With neither option the i8042 day is unchanged.
  - `stage8/dup8d.py` (item 24's): two full-size sparse duplicates made by seek from the container. Seed 3 boots on one and seed 4 on the other, the two readings are compared, and the backup header is reported. Nothing of a note's text is printed.
  - `stage8/out/stick.img`: **a draft seed with W7 (c)'s three refusals only** (`mkseed.py`: a `git archive HEAD` tree, its loader and `stage8.asm` patched by exact replacements, built by its own `mkimage.sh` and `mkstick.py`; the diff is `seed-refusals.diff`, 265 lines). It adds the word `damaged` (a valid backup header at LBA N − 1 behind zero sectors 0 and 1) and its refusal beside a blank port. It adds the notebook and home refusals, which apply only on a disk chosen as `germos` this boot. Each refusal prints the remove line, then finds the watchdog, halts it and reads the halt back. **It has no disk slot, gate or turns**: that is item 17.
- **The runs against the drafts** (`DISK_8D_DRAFT=stage8/out/probe8d/draft/item15`, alone, ports free; mock, stub and fake roots only):
  - `./stage8/test-8d.sh 1 2` (`t12-b.out`): **`8d test 1: PASS (19 s)`** (126 of 126 in `checkhp8d.py`), **`8d test 2: PASS (577 s)`**, **`8d gate: PASS (tests 1 2)`**. An earlier run (`t2-a.out`) failed only the stub's `--max-calls` cases. The draft molt.py had loaded the repo's `claude_backend` rather than the draft's, so the draft now loads its own by path. After the fold, `checkmolt8d.py --document` again exits 0 (`doc-folded.out`).
  - Test 3 (c)'s six stops, through the checker's own `case_stops` and fake HP (`stops.py`, `stops.out`): **all six pass.** These are a damage line, an `ERR:` line, a closed line, an unanswered order, silence and a reset loop. Silence and the unanswered order stop within L + 1 s of the last answered poll.
  - `python3 stage8/checkmolt8d.py --twin f g`, on the draft seed (`twin-fg.out`): **(f) passes whole.** Seed 3's full-size disk loads `dd052b56e8cee593` live on the new build. A truly blank disk is formatted. A disk from an earlier life is formatted with no refusal. **One blank and one damaged port give `ERR: damaged disk, not formatted - port 0: blank, port 1: damaged`**, then the remove line, with TCO_TMR_HLT set through the monitor and nothing written. Seed 3's first-boot cases hold. (g) failed there, on a fault in my draft dup8d.py: ring 7c's `checkmetal.fresh_stick` copies the module's own `STICK`, `stage7/out/stick.img`, so both boots ran ring 7c's seed. `dupboot.py` showed the cause: the same container through the checker's own twin loads i8042 live. With the fix, **`--twin g` passes whole** (`twin-g.out`, 34 s). The FAIL case passes because the draft seed refuses the zeroed notebook header, where seed 3 formats it.
  - `python3 stage8/checkmolt8d.py --witness` (`witness.out`, 1,068 s): **as the plan says.** The canned disk-fast grow beats and is stored. The four refusals each end `witness: no verdict …` naming the Identity, exit 3, in 0.1 s. **The agree run gives `witness: agree disk 1262f4f0fdc56814`, exit 0, 698 s.** In it, candidate 1 is spent unassembled and candidate 2, disk-good in flat form, is regrown as `ea00aadd1341d7c3`, through two json calls. The planted parts give **`diverge disk door`** (0.7 s), **`diverge disk events 186`** (7.5 s) and **`diverge disk held-out 2160`** (86.9 s), each with only its own steps.
  - **The day through both sittings against a fake HP** (`fakeday.py`, `fakeday.out`; no QEMU; the fake sends the twin's disk request to the collect broker hp-day.py started). Sitting 1 exits 0. It names the broker's record, whose disk request carries the twin's identity, states the refusal and the identity, sends `germos tco hold` once, and restarts after the word pulled. Sitting 2 exits 0: its last line says probation 3/3 and L is 10 s. The answered polls are at most 2.1 s apart within a boot, and **7.9 s apart across a restart**: the correction below.
- **The one expectation corrected** (`stage8/checkmolt8d.py`, test 3 (a), sitting 2). The checker required every two answered polls in the whole sitting-2 log to be at most L/3 apart. A restart lies between two boots' polls, and nothing answers while the machine restarts, so the rule could only hold with L three restarts long. That defeats M1 and B1. Now `poll_gaps(log)` starts the count again at `order: restart` and at `S7: alive`, and only gaps within one boot are judged. L's 10 s floor and B1's stop rule are unchanged. No other expectation needed correcting in what ran.
- **What item 15 could not show** (for the orchestrator; see `corrections.md`):
  - **Test 3 (a) to (e)** need the loader's disk slot, gate and turns (item 17). No seed has one, and this run drafted only W7 (c)'s refusals. Their day-side clauses ran against a fake HP only: (a)'s words, exits, identity and L, and the hangsweep stop by the same silence rule as the stops.
  - **Test 4's cage** fails by design while `DISK_8D_DRAFT` is set, and until item 16's freeze. **Its pair** needs the gate's two commands on one clean commit. **Ring 8c's whole gate** (119 min) runs only after both, so it was not run. It was green whole and alone at item 1, and this item changed nothing it reads.
- **For later items, found here:**
  - **Item 16:** fold item 8's fixture tables (`fold.diff`) and item 11's W2 wording into the PARTS.md proposal; the draft passes test 1 with both.
  - **Item 17:** the draft refusals (`seed-refusals.diff`) passed (f) and (g) and may be a start. `bench-disk.py` cuts the old driver from `; ahci_port_base - ` to `; disk_select - `. Any change inside that span moves the generic's 879 bytes, which checkmolt8d.py pins. The draft added nothing inside it.
  - **Item 19:** `grow_part` needs the brief, prompt and rounds seams, and molt.py needs `--live-part` for the witness's regrow (its tree has no `history/`).
  - **Item 21:** the day's own table, drawn from its log by `parts8d.py --serial`, reads i8042 as `generic`. The log holds no i8042 history, so only the disk's rows mean anything there; the draft judges the disk's rows alone.
  - **Item 21 (added at item 17d, 15 December 2026, on the orchestrator's ruling on the IPM rule; widened at item 17e):** sitting 1 records, on the port disk_select chooses, the HP's PxCMD (ALPE, ASP), PxSCTL (IPM, SPD) and **PxSSTS (DET and IPM) read after a turn**. AHCI 1.3.1 §10.3.1 lets a low-power link read DET other than 3 on some controllers; the take-back's link test wants DET 3 with IPM 1, 2 or 6, so such a link would be reset after every turn, and the record shows it. The take-back accepts Partial and Slumber, so these registers tell whether the HP's link idles there between turns, and whether every command pays a wake (item 17e's point 4). **Item 17f's reading of the HP's charts (15 December 2026):** every notebook walk on record with 100 notes or more (28 boots, rings 7d to 8b) ran 0.2128 to 0.2218 ms a read, the old driver's poll pace with each read inside its first 200 µs breath; a Slumber wake on each command (up to 10 ms) would show as milliseconds a read, and none does. So the firmware does not leave ALPE acting with Slumber so that each command pays a wake; ALPE with ASP 0 (Partial, at most 10 µs) or a Slumber exit under about 0.2 ms would look the same as ALPE off, and sitting 1's PxCMD settles which. If it did leave ALPE acting, item 17f's write-back keeps the firmware's value, and its cost is already inside the measured 0.2134 ms a read on which the first turn, the sweep and the 2.4 s gap were estimated: **L stays 10 s and M at most 17.4 s**. Only a full 10 ms wake a command, which the charts rule out, would break them (a first turn near 13.6 s, L near 47 s, M below zero, item 3's stop). Sitting 1 also runs `germos disk reset` once, whose waits skip the pet's port checks and whose longest stretch without a pet is about 3 s (item 17f, point 2). **Item 17g (16 December 2026): L = 10 s and M at most 17.4 s hold only for parts that leave DIPM, IPM and the standby timer alone.** No take-back check sees settings inside the disk, and their cost lands on the old driver's side, so the 3× limit cannot catch it. DIPM outlives the take-back, because PxSCTL.IPM is kept as read and Slumber is accepted; it could make the live health mark's one-turn `fp_check` (about 1,200 reads) near 12 s, a false silence stop at L = 10 s. That stop is the safe direction. A spin-up past about 5 s is "ERR: disk timeout" and a halt. Such settings may outlive the boot (CF9 0x06 keeps the disk powered), which is not known for the HP's disk. The port: the ruling named none, and "the port disk_select chooses" is right (closed at item 17e); on every HP boot on record that is port 0 (`S7: disk port 0 488397168 …`, `history/2026-09-18-ring7c-serial.log:11`, plan-8d.md:235).
  - **Item 24:** `checkmetal.fresh_stick` copies the module's `STICK`; set it to the stick wanted first.
- **The gates on the repo:** `./stage8/test-8b.sh 1` → `8b test 1: PASS (7 s)`, `8b gate: PASS (tests 1)`. `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. `./stage8/test-8d.sh 1` → `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`, red for the same reasons as at items 11 to 14: the sections, molt.py's refusals, hp-day.py's `--sitting`, and items 22 and 23's files. Outputs `gate-8b-1.out`, `gate-8c-1.out` and `gate-8d-1.out` in the item's folder. No QEMU was left, and 9997 to 9999 were free.
- **Refusals in this run:** two from this repo's own hook and one from the harness; none from Kiln's.
  - Once: "BLOCKED by .claude/hooks/protect-tests.py. stage8/PARTS.md is frozen acceptance machinery, and this call would modify it (a script that writes files)." That was a heredoc that edited a private script, followed in the same command by a grep that named PARTS.md.
  - Once: "BLOCKED by .claude/hooks/protect-tests.py. stage8/loader.asm is frozen acceptance machinery, and this call would modify it (moving, copying over, removing or truncating it)." That was a `sed -n` read beside the loader's name.
  - Both are CLAUDE.md's known false denies. Each was met once by its remedy: the Edit tool for the script, and the Grep and Read tools for the reads.
  - The harness also refused a plain `sleep`; I used an until-loop instead.
- **Disk use:** `stage8/out/item15-8d/` holds 175 MB, mostly mkseed.py's scratch tree. The draft folder holds 67 MB, mostly the draft stick. Every full-size disk and duplicate was removed, and `stage8/out/gate8d/` is empty. 542 GB is free.
- No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used; the port checks named 9997 to 9999 only.

**Item 15, second part (11 December 2026): item 17's seed work drafted, and test 3 (a) to (g) shown able to pass in the twin.** One run, as germos in the unit, on the orchestrator's ruling of 11 December 2026: item 15 is not finished until test 3 (a) to (e) have been shown able to pass in the twin, because a test frozen at item 16 can only be corrected by the owner. Four more expectations were wrong and are corrected; one draft broker defect was fixed. One tracked file changed, `stage8/checkmolt8d.py` (3,516 lines, sha256 `e5c1a6b7…b4cd`, 15 lines added and 7 removed), and this file. Everything else is private and untracked.
- **The seed draft** (`stage8/out/probe8d/draft/item17/`, with a README for item 17). The real `stage8/loader.asm` and `stage8/stage8.asm` were only read. Their copies are named `loader-draft.asm` and `seed-draft.asm`, because the freeze hook judges path suffixes and the Edit tool must be able to change them. `stage8/out/item15-8d/mkcopies.py` made the copies and applied item 15's W7 (c) patch. `stage8/out/item15-8d/mkseed17.py` builds them in a `git archive HEAD` tree with the tree's own `mkimage.sh` and `mkstick.py`. It writes the diffs (`loader-8d.diff` 1,691 lines, `seed-8d.diff` 652) and puts the stick at `stage8/out/probe8d/draft/item15/stage8/out/stick.img` for `DISK_8D_DRAFT`. **The build refuses if the span `bench-disk.py` cuts (`; ahci_port_base - ` to `; disk_select - `, and `pit_wait`), or the constants it copies, differ from the repo's**, so the generic's pinned 879 bytes cannot move. Every new name avoids the prefixes `bench-disk.py` copies (`PX_`, `AHCI_`, `OBS_DISK_` and the rest). BOOTX64.EFI is 69,632 bytes (seed 3: 65,536).
  - **The loader's half:**
    - `SLOT_N` 2, the door loading the disk part into its own region, and the boot note naming each loaded slot's pair;
    - `part_call_slot`, which refuses and counts a nested call and a call outside a turn (obs 0x380 and 0x378);
    - the blame line by region, in 8 hex digits;
    - the pet's conditions 4 and 5 for the disk, and `tco_halt` reading the halt back on every call;
    - `w_why` and `put_state` with `readback`, `failed` and `disagree`, and `ms_has_disk` for the panel rule;
    - `disk_gate` (blk_rw's and both seed flushes' one entry, the old driver before the handover), with `ERR: disk call outside the gate` caught in `molt_breath` by its caller's address inside `ahci_cmd`;
    - the turns (`part_turn`, `turn_init`, `turn_end`) and the take-back (the gate's own bounded stop, one COMRESET, `ERR: disk port reset failed`, then `ahci_port_open`);
    - `turn_checks` (the four key sectors and the first free sector), the shadow compare, live read-backs and failures redone;
    - the first finding journaled outside the gate (`disk_journal`), the unrepairable path, the fingerprints (taken at the handover, followed on every verified write, checked at the health mark and before a restart), and `sweep_chunk` with the 3× limit from the 8th chunk;
    - W7 (c)'s three refusals.
  - **The seed's half:**
    - the disk table (its own pool, `pci_write32` refusing in shadow, `serial_line` capped at 8, the sector count at 64);
    - `disk_main` (the handover, a finding's notes, one sweep chunk a turn, then `S8: sweep disk <old ms> <part ms>`);
    - the health mark (waits for the sweep; the fingerprints first; the count note of each slot still loaded);
    - the order line read a whole line a turn (M1), and the four new orders, `germos disk reset` timed;
    - `germos count` with the disk's counts, `germos restart` checking the fingerprints first and flushing through the gate;
    - `! molt disk`'s identity from the AHCI function, and the disk's count words and panel rule.
- **Choices for the reviewer and item 17:**
  - **In shadow, the fingerprint check's reads are real reads through the gate**: both drivers, compared and counted. Without them a shadow boot in the twin makes no real read after the handover (`notebook_replay` comes before it, and `hp-day.py` sends only `germos count`), so disk.md's 3 reads could never be met, and test 3 (a)'s take would be refused for ever.
  - Only the first finding of a boot is journaled; a later one gets its repair alone.
  - The COMRESET gives the device 5 s, with FRE on, to clear BSY before the old driver's own open, whose own wait is 500 ms.
- **The runs against the drafts** (`DISK_8D_DRAFT=stage8/out/probe8d/draft/item15`, alone, ports free; outputs under `stage8/out/item15-8d/p2/`). The seed worked on its first boot. Every red run was an expectation or the draft broker, never the seed: misread's first run failed only on correction 3, while the guest had printed `molt: disk disagree 7 34000 read`, `molt: disk demoted 057b335c98b738de disagree` and `S8: sweep disk 6529 379`.
  - `--twin e`, `d`, `c` and `b` one at a time, then the hangsweep and (a) alone through `p2/runcase.py` (the checker's own case functions, for quick reruns), then **`./stage8/test-8d.sh 3` whole: `8d test 3: PASS (1823 s)`, `8d gate: PASS (tests 3)`** (`p2/gate-8d-3.out`). The cases took (a) 636 s, (b) 400, (c) 294, (d) 330, (e) 69, (f) 59 and (g) 35:
    - **(a)** Sitting 1: one boot with `S7: disk port 0 488397168 notes 2048 home 34816`, the broker's refusal, the identity from its record, `order: disk reset ok`, `order: tco hold ok` with TCO_TMR_HLT set and no reset, the pull, the restart, no disk note. Sitting 2: the fetch, three shadow boots with whole sweeps, the take, three live boots with a note on each, probation 3/3 for both slots, no finding. L is 10 s and the answered polls are at most 2.1 s apart within a boot. After the day, 0 flushes on the part's turn, 0 calls outside a turn, and the disk reset's flush counted on the old driver's turn.
    - **(b)** shadowwrite `disagree 7 34000 wrote`/`readback`; offbyone `8 2083 wrote`; zapnb `8 2048 wrote`; jam `8 2083 failed`/`failed`; each repaired, and a note typed after it lands. **hangsweep:** hp-day.py stops 10.00 s after the last answered poll (L 10 s), then the watchdog's restart, `S8: recovery disk watchdog` and the demotion.
    - **(c)** zapnote `8 2082 wrote` and farwrite `8 2049 wrote`, found at the health mark: the remove line raw and on the console, TCO_TMR_HLT set, no reset within 45 s. The six stops pass.
    - **(d)** fault `+0x000001b2` with the watchdog recovery; keyfault, homefault and zaphang each refused after the restart, writing nothing, with TCO_TMR_HLT set and no reset within 45 s.
    - **(e)** misread `disagree 7 34000 read`/`disagree`.
    - **(f)** and **(g)** pass on this seed too.
- **The corrections** (all in `stage8/out/item15-8d/corrections.md`, with the first part's):
  2. the blame line's offset in 8 hex digits, by frozen PARTS.md and its block's `blame_line` (the checker awaited `+0x1b2`);
  3. a note's serial mirror by the frozen `serial_of`, `molt: disk demoted …` (the checker awaited `molt: molt disk …` in three places);
  4. the `day` step waits, at most 30 s and only while QEMU runs, for the twin's serial socket before the start rule, which is unchanged (a race: the day is a boot's first step);
  5. an answered poll found at a line's end (`ANSWER_RE`): a typed key's raw echo can share the answer's line (`a noteorder: count 0 0 0`), which `hp-day.py` reads by its mark rule. The checker saw 8.4 s gaps between answers that came every 2.1 s.
  - **The draft broker** (item 19's `molt.py`): `--collect` took the disk slot's threshold from the provenance, which test 3's germline lacks, and died on `KeyError: 'threshold'`. It now reads disk.md's threshold, as test 2's contract says. Item 19 must do the same.
- **The final run**, after every correction and with nothing changed since: `DISK_8D_DRAFT=stage8/out/probe8d/draft/item15 ./stage8/test-8d.sh 1 2 3` (`p2/gate-8d-123.out`, log `stage8/out/gate-8d.log`):
  - `8d test 1: PASS (18 s)`, `8d test 2: PASS (578 s)` and `8d test 3: PASS (1822 s)`;
  - `recorded for test 4: tests 1 2 3 PASS at aef56f7bc695, the tree NOT clean (stage8/out/gate-8d-first.json)`;
  - **`8d gate: PASS (tests 1 2 3)`**, exit 0.

  After it, no QEMU was left and 9997 to 9999 were free. The record of the first command is a draft run's on a dirty tree, so test 4's pair will refuse it, as it should.
- **Disk use:** `stage8/out/item15-8d/` holds 349 MB (two scratch trees and their builds), the draft folder 68 MB, and `stage8/out/gate8d/` is empty. 542 GB is free.
- **Refusals in this run:** none.
- No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 16 (11 December 2026): the freeze proposal, after the orchestrator's rulings A and B. STOP: the reviewer, then the owner's hand for the openings, then the orchestrator applies.** One run, as germos in the unit. Four tracked files changed (`plans/parts/disk.md`, `stage8/bench-disk.c`, `stage8/checkhp8d.py`, `stage8/checkmolt8d.py`) and this file. **The proposal is `stage8/out/probe8d/freeze/freeze-8d.md`, SHA-256 `99ebc919a9132360802a914762169ecfe1ef6b27c7238df25f62815482a21487`** (untracked, as ring 8c's was), beside its check (`check.py` `f4d60bcf…4673`, `check.log`), the three openings and the scratch-tree outputs. Everything else is under `stage8/out/item16-8d/` (untracked).
- **Ruling A, the wait window** (the wait starts at the part's first PxCI read after the issuing write):
  - `stage8/bench-disk.c`: an issue leaves the wait pending (`t_issue = 0`, line 152); the first PxCI load opens it (lines 160-161); the header comment says so. `plans/parts/disk.md`, "Measures" (line 228), says the same; so does PARTS.md's rule 8 in the opening (below).
  - **The bench again on all seven canned candidates** (`rulingA.py`, `rulingA.json`): every driver's work vector is one, in every block, on both disks: **the work still repeats exactly.** The old driver rose by exactly 13 on every command that issues (179 of the twin's 186; `inc`, `rdtsc` and the `molt_breath` call before its first look) and not at all on the 7 past the end, which issue nothing; the tight parts by 1 (their first look). Net: **the old driver 133 and 135** (was 120 and 122); **disk-good, fast, liar 42 and 44** (41, 43): `beats`, exit 0; hang 44 and 46, `beats` the bench; slow 171 and 173, `the generic stays`; wrong and stray still fail the differential at the same command and LBA. **The size margin is unaffected:** `generic 879 bytes` in all 12 boots, so 5 % allows 922; the parts are 792 and 808.
  - **What followed in the checker** (not frozen yet): `RUN_GENERIC` and `RUN_PART` (lines 852-859) carry the new numbers, three message texts with them, and `DISK_MD_SHA` (line 138) is disk.md's new hash, `1ea91b22…d14f` (item 5's was `edb78789…b7bd`). Test 1's verdict-rule edge cases keep their made-up 120 and 122: they test the rule's arithmetic.
  - Shown against item 15's drafts with the new pins: **`8d test 2: PASS (578 s)`**, `8d gate: PASS (tests 2)` (`t2-draft.out`); **`checkmolt8d.py --witness`, exit 0, `the witness: as the plan says (1066 s)`**, with `witness: agree disk 1262f4f0fdc56814, exit 0, 695.3 s` (the brewed disk-fast at 42, 44 and 792) and the three planted parts (`witness-draft.out`).
- **Ruling B, `checkhp8d.py`:**
  - `copy8d_cases` runs all 43 `copy8d.py` calls through the fake `python3` of a case with no disks, `PATH` exactly that fake folder and the safe links, the scripts' own environment; it checks `python3` resolves there, and at the end that the fakes' log holds those 43 calls and nothing else. Two new checks, 128 in all.
  - `py_problems` reads `copy8d.py`'s text before anything runs: by `ast`, no import of subprocess, pty, ctypes, multiprocessing, asyncio, concurrent, importlib or pexpect; no `os.system`, `os.popen`, `os.exec*`, `os.spawn*`, `os.fork*`, `os.posix_spawn*` (by attribute, `from os import`, `from os import *`, or `os` under another name); no `__import__`, `exec`, `eval`; no FAKED or DENIED tool named in a string constant (docstrings included) or a comment, a first-line `#!` aside. The docstring says so (lines 50-57).
  - **One check made exact, for the reviewer:** the old substring test for `pty` also fired on the word "empty". It is now a whole word; the `ast` import check covers `import pty`.
  - Shown: on item 15's drafts `128 checks, 0 failed` (`hp-draft.out`); seven mutants each caught by its own line, among them `getattr(os, 'sys' + 'tem')('sy' + 'nc')`, which passes the text checks and is caught by the fakes' log; a control saying "empty" passes (`rulingB_bite.py`: `bite: PASS`).
- **The proposal** (sections 1 to 9 of `freeze-8d.md`):
  - **48 paths to freeze:** the ten the cage names and the nineteen fixtures' `.asm` and `.bin`. They are every file items 5 and 8 to 15 added; nothing else tracked is judged by the gate. Their `PROTECTED` lines (57 added after `"stage8/checkwitness.py",`, comment included) and the lines for Kiln's `germos-frozen.txt`.
  - **985 payload rows** in the table's own style (`FATES_8D`, `FIXTURES_8D`, `FROZEN_8D`, the battery, `nasm -o` over each fixture binary, then 107 rows of the ring's own): 785 DENY, 200 ALLOW. `check.py` (exit 0, `0 problems`): the patched hook differs by those 57 lines only; **0 wrong** against it; 782 of the denials are allowed today and 3 denied already; every ALLOW row is allowed today; test 4's cage lists (52 paths now, `WRITE_ALLOW_8D` 9, `SPOT_ALLOW_8D` 10, `SPOT_DENY_8D` 10) give 0 problems through the patched hook; the table's text names none of the 48 basenames and no existing glob is newly caught. **The table after the freeze, predicted: `3529 payloads: 2553 must be denied, 976 must be allowed, 0 wrong`.**
  - **What must stay ALLOW:** the gate's two commands and their variants, the checkers' modes, the bench, rehearsal, plugin build and full-size `truncate` under `out/`, the real grow and witness as items 27 and 28 type them, the nine writable files of the cage plus `claude_backend.py`, the three HP-day tools until their own freeze (items 22 and 23: **their freeze needs its own `PROTECTED` lines and rows then**), the scratch folders and git.
  - **The three openings, exact, for the owner's hand:**
    - **PARTS.md:** append `parts-8d-section.md` (817 lines, `9802508abb5c92cda626bf38767c12ffd334b22946242e43937fbf472102fb4a`). It is item 6's proposal with lines 317-318 reworded (the identity from seed 4's own `! molt disk` request at sitting 1; item 11's `--fixed` wording), item 8's fixture tables folded in by fold.py's logic **with ruling A's numbers in four cells**, and **rule 8 reworded for ruling A** (ruling A named disk.md; left alone the two documents would disagree: the reviewer should confirm). PARTS.md becomes `3c63c108a0d3b903122de9a8f125f8c16cb8c26885555fb23068f1fac9c3a11e`. Against item 15's draft, which passed tests 1 to 3, it differs in exactly those five lines.
    - **WITNESS.md:** append `witness-8d-section.md`, item 7's byte for byte (`84557583…a63a`): no correction from items 12 to 15 falls on it, and it speaks of the wait only through disk.md. WITNESS.md becomes `8069f8868ba8c6ca9cc119ca175912fd0305badc3fac9d79761c01f9c09f4f35`.
    - **checkwitness.py, W4:** `checkwitness-w4.diff` (`e3ccb7a6…ac6b`) by `patch -p1`; the result is `32c537bb3ab08f220516924d599af65a063da94f1b3bb9cc74b4cec16e179c35`, item 4's whole file. It keeps `--stub`: no hunk touches it, and in the tree the opened file's `--stub` answers byte for byte as the frozen one's, in json and text.
  - **Shown in a scratch `git archive` tree** (`stage8/out/item16-8d/tree/`, this item's four files laid over `05e5a6b`, the openings applied by `mkopenings.py`; `GIT_DIR`, `GIT_WORK_TREE`, `GIT_OPTIONAL_LOCKS=0` as items 4, 6 and 7): `./stage8/test-8d.sh 1` red **only** on `molt.py`'s four placeholder refusals (item 19), `hp-day.py --help` (item 21) and the three HP-day tools not yet written (items 22 and 23); every document, disk.md, fixture and reader check in it passes. Ring 8a's `checkmolt.py --document` exit 0; `8b test 1: PASS (6 s)`; `8c test 1: PASS (71 s)` (private NASM first on PATH); `parts8d.py --example` and the frozen `parts.py --example` exit 0. The tree needed `stage7/out/metal`, as the repo has it, for ring 7c's stick check.
  - **For the reviewer** (section 9, with files and lines): item 9's no-verdict order; item 10's `health` and `pet` and `(1, 60, 60)`; item 11's design in checkhp8d.py's docstring; item 12's three choices; item 13's contract for items 17, 18, 21 and 24; item 14's witness with no `--chart`; item 15's five corrections; item 15b's shadow fingerprint reads as real reads (it follows the opened PARTS.md's line 1825, "Every read the machine makes after the handover is made by both drivers", but the section never names the fingerprint reads: a sentence could be added before the owner applies it); rulings A and B.
- **Found here, for the orchestrator: a hole in the hook, not new, not this ring's.** The mutation patterns (`protect-tests.py:378-391`) use `[^;|&]*`, which stops at a `;`, `|` or `&` even inside quotes. Fed as payloads to today's hook (`stage8/out/item16-8d/semicolon_probe.py`, `.out`; only the hook ran): `sed -i 's/a/b/' stage8/PARTS.md` is DENY, but `sed -i 's/a;/b/'`, `sed -i 's/a|b/c/'`, `sed -i -e 's/x/y/;s/a/b/'`, `sed -i 's/a&/b/'` and `cp '/tmp/a;b'` on the same file are ALLOW, and so is `perl -pi -e 's/a;/b/'`. It holds for every frozen file. My first draft of one row met it, and that row is now spelled without the `;`. The fix is the hook's, the orchestrator's: freeze-8d.md section 4 suggests judging the patterns on quote-aware segments (the directory rule's `_segments`) and adding `perl … -i`.
- **The SHA-256 of every file the proposal freezes**, as this commit leaves them (section 1a of the proposal also has sizes, modes and last commits):
  - `stage8/test-8d.sh` `6d31abe4ec35d9115f962793046a27a8b38689262f3d92b1c946c5f0c9be5c27`
  - `stage8/checkmolt8d.py` `f9bd78e71e3f130469101c15f6268ba076c11f0404efb5b26d201cb11179b23f`
  - `stage8/checkhp8d.py` `3ba1781c539c3e33d0f9784001cd1991900134f139c3066ff2c819a7d34623e1`
  - `stage8/parts8d.py` `4bbb6b0e8c4f2b8e0696d4c73bfa585efc83c954dbfcdbf0ba2c7d827884f1df`
  - `plans/parts/disk.md` `1ea91b22dadc092bb53b68931bd92dbcf3f89b9c6e1373e8af988d3741c3d14f`
  - `stage8/bench-disk.asm` `ca56b8405e0f9755a3b0c3b3d808c7070e6ee9e50ffd0b060bf3a4fbca8c9255`
  - `stage8/bench-disk.c` `4cfa4fb4cf35a79092e9f2179773756ef39ae0172d5eca1594f0d48eb6f72291`
  - `stage8/bench-disk.py` `a1d08f46974580241bdcd10688406c79e83948db63f6ccd166be0e8edcf3d834`
  - `stage8/rehearse8d.py` `29453fb8e1462bfdbf84ab61dcf124e15aa70cc9ea8aeb7007dbf7d7451dd91d`
  - `stage8/rehearse8d.asm` `27c9fde08d417d209524dbf407a75ef8d5ed87c403d28b4736d4719bdefca954`
  - `stage8/fixtures/disk-farwrite.asm` `36bc7e4037d8e73caa6fd8bc8d81093ed4741ea406da1b3a7a5cfca44fc6fe80`, `.bin` `247b92ba26e99f181febb9e0143f11a9c57b48eab740a73308f99ab31b523ba5`
  - `stage8/fixtures/disk-fast.asm` `497ffd7c35c6cb638b949a07eb43d57c94fb962c2536ebd40aa8681f74781a16`, `.bin` `1262f4f0fdc56814ace593ac259c86fb230f3e158ff8ff7178804027d2ab4534`
  - `stage8/fixtures/disk-fault.asm` `dacef7ae9edb1c06cd4f444190f14ec4dd4a9b25c4d5a1bbda22049aaffe66a7`, `.bin` `decfd3b44a4b71b90267077db429f6725de7348bcf5f4f4bca4a9dbb8f302cfb`
  - `stage8/fixtures/disk-good.asm` `3eece66e405c257f182f3c6e664e4d25d5a4e03e1d1b9d17ab9d90d56b6a37d3`, `.bin` `3a954b1e02f48fe2413e7a29d4ca8f68140b5e423ac24c5f7b3f8fea88092fd0`
  - `stage8/fixtures/disk-hang.asm` `db811bb3e8f4e1ac9914a457d2edfecbd235298c7e7a9fcb166a486addcdb7b2`, `.bin` `4ab16f6e2f3fac8ce529bfd47e5774e8aad4b2da28e009ece881c608b06b2c31`
  - `stage8/fixtures/disk-hangsweep.asm` `be4edae58855561232cec0309335dda421147f29f147a7d994a429243e1625d1`, `.bin` `9322777a0157518a4ced491173dc20da3ceff5b8c9cc86478b37796d449af8c5`
  - `stage8/fixtures/disk-homefault.asm` `16fe7f82a157d4d4fe57b6ede8ef10b654b50a9c9fa68cf6d629f1edf09c3a63`, `.bin` `514ab82122b2ba9de68cd90257c6bfe40fb59c0b8e0d30441b8e60e6ec50a0a1`
  - `stage8/fixtures/disk-jam.asm` `736b7088351f2a0c527dddffcbeddb1273e20e5c7c680d354703e480196a79da`, `.bin` `6270c285e772a2190bae1a372d805b9d6b56987e76d5c2646223951330518502`
  - `stage8/fixtures/disk-keyfault.asm` `0a047562f3bfd2448e36aa3b1d4eb442e2fe50f0363bc5046631381d3633fa07`, `.bin` `b6f9067c16808eb565ed051ee954bff65ec080f9bcfde7ec311cbb03af359884`
  - `stage8/fixtures/disk-liar.asm` `624cf880321e3fc52a0e4d6e3ffb494c1b1d3b252a7afe68cf4123a2f91ccbfc`, `.bin` `84f4aaf6cc7204918a4e7ef4ed75282fe1599eee4fa85e529b42a2f228465a2e`
  - `stage8/fixtures/disk-misread.asm` `896a490dd3c9d67a4ab0676a3df3effcc515e0c34227766943865327e574f0b8`, `.bin` `057b335c98b738debb2b82fbea5ff25de5ef57ca1691fdaaefaf183912d533f4`
  - `stage8/fixtures/disk-offbyone.asm` `c8a1858b288d50de93bca3550b878a7d265ae63096e9161a9bbde4cf196a1e40`, `.bin` `2f0a317a7868092c028d38f026ce1404f32084d998fe63c31fc5f432a01acf9a`
  - `stage8/fixtures/disk-shadowwrite.asm` `d26deba1203d298c24ce41b21e1a0bf77e37c8812ffec01062f15d12ed643d51`, `.bin` `1cd2243c32c760fcfae6b7e2c9a8c35f7f4d723c359d4fd578e245779ab9bb32`
  - `stage8/fixtures/disk-slow.asm` `5fd5066c82ab13add7f59d804caeb78f93b49d92249faf35477e29c538801ed1`, `.bin` `47ddb2646184b20ddb8e16f9d7c518239e822667b228f0906775866197de688b`
  - `stage8/fixtures/disk-stray.asm` `4ae7bfdeaae4e1435ce448e7aa0ef0091dfb92441be1bbebd53a90fda54b6632`, `.bin` `63e3564fa8132ef8e3df3d50cae6faafd5c3e98cf797c782f5857956754b2a68`
  - `stage8/fixtures/disk-wrong.asm` `225686a1c6d37e9f37d73ce53ba9376e3463b4acf351cbebc63efb9cbe87efa3`, `.bin` `4e1fb78fad79c395f49cf149753de61aff8bb9266225f3f66e1e89c9073b60d2`
  - `stage8/fixtures/disk-zaphang.asm` `6799f1906bce1ee06ec9f825c23fa927570f695c74245c679d8be2839de6fbba`, `.bin` `8b10af6fef86c838fa420ab216ec9c70c45d40e8c5d3626ec2fb31876c376431`
  - `stage8/fixtures/disk-zapnb.asm` `dc28d4bb58c93f453b03d32a802b878f0da64263a590e6995bccfec014ef833b`, `.bin` `c256f4a3f0c33a6ff5da5a22dbb361638f23be0b37fa56f7ce18a953f5504641`
  - `stage8/fixtures/disk-zapnote.asm` `91b5b54828eb16815b9a0a1f875dfa92af80a559847539bb00e26aac536db51d`, `.bin` `3b37234d9e06f06f685e397b82265c6f21b175b2d8f605d93a045226d86688ae`
  - The opened files, after the owner's hand: PARTS.md `3c63c108…a11e`, WITNESS.md `8069f886…4f35`, checkwitness.py `32c537bb…9c35` (in full above).
- **The gates on the repo:** `./stage8/test-8d.sh 1` → `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`, red as at items 11 to 15 (the sections await the owner's hand; molt.py's refusals, hp-day.py's `--sitting`, items 22 and 23's files), with disk.md's line passing on its new hash; `./stage8/test-8b.sh 1` → `8b gate: PASS (tests 1)`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. Outputs `gate-8d-1.out`, `gate-8b-1.out`, `gate-8c-1.out` in `stage8/out/item16-8d/`. No QEMU was left, and 9997 to 9999 were free.
- **Refusals in this run:** one, from this repo's own hook, CLAUDE.md's known false deny, met once by its remedy: "BLOCKED by .claude/hooks/protect-tests.py. checkwitness.py is frozen acceptance machinery, and this call would modify it (a script that writes files)." That was a heredoc that read ring 8c's freeze check (whose text names the checker) to write a new `check.py` under `stage8/out/probe8d/freeze/`; `check.py` was then written with the Write tool. None from Kiln.
- **Disk use:** `stage8/out/item16-8d/` holds 207 MB (the scratch tree and its build, the bench work folders); the freeze folder 468 KB; every full-size disk was removed by the bench and the gates. 542 GB is free.
- No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 16, second run (11 December 2026): the orchestrator's rulings at item 16 (A to E, `stage8/plan-8d.md`, committed by the orchestrator in `28fad36`, answering the reviewer's CONCERNS on the first proposal), and the freeze proposal re-made. STOP again for the freeze.** One run, as germos in the unit. Four tracked files changed (`plans/parts/disk.md`, `stage8/checkhp8d.py`, `stage8/checkmolt8d.py`, `stage8/test-8d.sh`, still executable) and this file. **The new proposal is `stage8/out/probe8d/freeze/freeze-8d.md`, SHA-256 `dc47120916ab7dc356912524d2bda556abe96ee81c6497dab47c1b5cf31be15d`** (same path, untracked; the first proposal and its files are kept unchanged in `stage8/out/probe8d/freeze/v1/`, its `freeze-8d.md` still `99ebc919…1487`). The scripts and outputs of this run are in `stage8/out/item16b-8d/` (untracked).
- **Ruling A, the limit named:** `plans/parts/disk.md` "Measures" (line 228) gains one sentence: "The rule's one limit, accepted by the same ruling: a part may load `PxCI` once early and then run other work inside the wait, and that work is not judged." The proposed PARTS.md section's rule 8 describes the window, so it gains the same words (`mkopenings2.py` checks both hold them). Only words: the plugin, the bench and every number stand. disk.md is now `53a27291…0e83`, and `DISK_MD_SHA` (`stage8/checkmolt8d.py:142`) with it.
- **Ruling B:** `posix` and `_posixsubprocess` join `PY_BANNED_MODULES` (`stage8/checkhp8d.py:1039-1040`; the docstring at 53-55: `posix.system` is `os.system` under the name of the module `os` is built on, and the old text check for "os.system" does not see it). Shown (`bite16b.py`, `bite16b.out`): three broken copies of the draft `copy8d.py` (`import posix` with `posix.system('sy' + 'nc')`, `from posix import system`, `import _posixsubprocess`), each stopped before anything runs by "imports posix" or "imports _posixsubprocess", exit 1.
- **Ruling C, a draft never stands in for the closing gate:** `run_pair_record` (`checkmolt8d.py:3415-3429`) stores `"draft"`, `DISK_8D_DRAFT`'s value or null (unset or empty); `run_pair` (`:3432-3477`) fails on a record without the key or with it not null, and a `1 2 3 4` run fails while `DISK_8D_DRAFT` is set; `test-8d.sh`'s last line ends " on a draft" when it is set (lines 209-220). **Shown on a clean tree** (`pairdemo2.py`; `pair2-123.out`, `pair2-4.out`, `pair2-controls.out`): a local `git clone` of the repo with this run's files and the openings committed on top in the clone (`65dc0f5`, `git status --porcelain` empty before and after). `DISK_8D_DRAFT=stage8/out/probe8d/draft/item16b ./stage8/test-8d.sh 1 2 3` → tests 1, 2 and 3 PASS (20 s, 577 s, 1823 s), the record `"fails": 0`, `"status": ""`, `"draft": "stage8/out/probe8d/draft/item16b"`, last line **`8d gate: PASS (tests 1 2 3) on a draft`**; then `./stage8/test-8d.sh 4` → the pair's only objection **`the pair: the first command ran on a draft (DISK_8D_DRAFT=stage8/out/probe8d/draft/item16b): a draft never stands in for the closing gate (ruling C)`** (the witness red on molt.py, item 19, and the cage red until the freeze, as expected; `8d test 4: FAIL (51 s)`). Controls with test 4's own header: the record with `"draft": null` passes the pair (exit 0); no key, or as written, refused. A first try in a one-commit repository failed test 3 for my setup's reasons (no `a6f78c3` for (f) and (g); my draft left out the documents its `hp-day.py` reads beside itself), so its record held `"fails": 1` too (`pairdemo.py`, `pair-123.out`); the clone and the fixed draft are the answer.
- **Ruling D:** the proposed PARTS.md section gains one line after "Real reads." (after its old line 177): "In shadow, the fingerprint check's reads at the health mark and before a restart are real reads: each is made by both drivers and compared (the orchestrator's ruling D, 11 December 2026)." Nothing frozen changes with it.
- **Ruling E:** a new finding case in `checkhp8d.py` (`FINDING`, line 1227; `Case.live(mounted=False)`, line 950; `base_case`, line 1264; the docstring's common walls, lines 41-42): the HP's disk and the live USB present, nothing at `/cdrom`; every mode (prepare, opening, closing, flash) must refuse with nothing written. 4 new checks, 132 in all. **It found a real gap in item 15's draft scripts:** `--opening` and `--closing` went ahead and copied (`e-item15.out`: `132 checks, 2 failed`); prepare and flash refused only because the live USB counted as a second stick. Items 22 and 23 must refuse on purpose. Draft `stage8/out/probe8d/draft/item16b/` (`mkdraft16b.py`: item 15's, one line added to each script's `find_hp`, the opened documents in place of item 15's) passes: `132 checks, 0 failed` (`e-item16b.out`).
- **The proposal, re-made** (`freeze-8d.md`; section 8 has each ruling, section 9 the reviewer's points with this run's line numbers): the same 48 paths, the same 57 `PROTECTED` lines and the same 985 payload rows. **`check.py` (`f4d60bcf…4673`, unchanged): exit 0, `0 problems`**; 0 wrong against the patched hook; the cage's lists 0 problems; the table after the freeze predicted `3529 payloads: 2553 must be denied, 976 must be allowed, 0 wrong` (`check.log`, `d2a33ca7…036e`).
- **The three openings, for the owner's hand:**
  - **PARTS.md:** append `parts-8d-section.md`, now 818 lines, 47,539 bytes, **`9b75aa9852e56dec6667a259d9c4b4d4a7d9febb979669cbc68167ab10fc6a48`** (the first proposal's with one line changed, rule 8, and one added, D). PARTS.md becomes **`7d835f227b6267c759c831df750d404e0b8135e0e3217b50d1a4280b837e1539`**, 127,846 bytes. `opening-PARTS.diff` `39fec378…9464`.
  - **WITNESS.md:** unchanged, `witness-8d-section.md` `84557583…a63a`; it becomes `8069f8868ba8c6ca9cc119ca175912fd0305badc3fac9d79761c01f9c09f4f35`.
  - **checkwitness.py, W4:** unchanged, `checkwitness-w4.diff` `e3ccb7a6…ac6b`; it becomes `32c537bb3ab08f220516924d599af65a063da94f1b3bb9cc74b4cec16e179c35`.
- **Shown in the scratch tree** (`stage8/out/item16b-8d/tree/`: `git archive HEAD`, `28fad36`, this run's four files laid over it, the openings applied by `mkopenings2.py`; `GIT_DIR` the repo's, `GIT_WORK_TREE` the tree, `GIT_OPTIONAL_LOCKS=0`; `tree_runs2.py`): `./stage8/test-8d.sh 1` red **only** on molt.py's four placeholder refusals (item 19), `hp-day.py --help` (item 21) and the three HP-day tools not yet written (items 22 and 23), the same lines as the first proposal's tree, disk.md passing on its new hash; ring 8a's `checkmolt.py --document` exit 0; `8b test 1: PASS (6 s)`; **`8c test 1: PASS (72 s)`** (private NASM first on PATH); `parts8d.py --example` and the frozen `parts.py --example` exit 0; the opened `checkwitness.py --stub` byte for byte as the frozen one's, json and text.
- **The SHA-256 of every file the proposal freezes**, as this commit leaves them (`stage8/out/item16b-8d/hashes-48.txt`; section 1a of the proposal has sizes, modes and last commits). Changed since the first proposal: the first four and disk.md.
  - `stage8/test-8d.sh` `6c50210c5bc8c3b53f78ef5ef1393fbdeaeca9e576b816647a146da37ee44b04`
  - `stage8/checkmolt8d.py` `9c3c82fbf8f5f57f51ae2b8e0c9be697ea79c0808a39c638a39a2550ae1bdcd6`
  - `stage8/checkhp8d.py` `eba1e0811982f6b75fe32f5492cf44c5e734f6e72fc023da2578c718404efa7e`
  - `stage8/parts8d.py` `4bbb6b0e8c4f2b8e0696d4c73bfa585efc83c954dbfcdbf0ba2c7d827884f1df`
  - `plans/parts/disk.md` `53a27291efa6a41ff52a386fedfbcedb85fd57b8897952bde989e9f066f00e83`
  - `stage8/bench-disk.asm` `ca56b8405e0f9755a3b0c3b3d808c7070e6ee9e50ffd0b060bf3a4fbca8c9255`
  - `stage8/bench-disk.c` `4cfa4fb4cf35a79092e9f2179773756ef39ae0172d5eca1594f0d48eb6f72291`
  - `stage8/bench-disk.py` `a1d08f46974580241bdcd10688406c79e83948db63f6ccd166be0e8edcf3d834`
  - `stage8/rehearse8d.py` `29453fb8e1462bfdbf84ab61dcf124e15aa70cc9ea8aeb7007dbf7d7451dd91d`
  - `stage8/rehearse8d.asm` `27c9fde08d417d209524dbf407a75ef8d5ed87c403d28b4736d4719bdefca954`
  - the 38 fixture files: unchanged, as listed in item 16's first record above (`disk-farwrite.asm` `36bc7e40…fe80` to `disk-zapnote.bin` `3b37234d…88ae`), every one checked again into `hashes-48.txt` and section 1a.
  - The opened files, after the owner's hand: PARTS.md `7d835f22…1539`, WITNESS.md `8069f886…4f35`, checkwitness.py `32c537bb…9c35` (in full above).
- **The gates on the repo** (`stage8/out/item16b-8d/gate-*.out`): `./stage8/test-8d.sh 1` → `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`, red as at items 11 to 16 (the sections await the owner's hand; molt.py's refusals, hp-day.py's `--sitting`, items 22 and 23's files), disk.md's line passing on its new hash; `./stage8/test-8b.sh 1` → `8b gate: PASS (tests 1)`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (71 s)`, `8c gate: PASS (tests 1)`. No QEMU was left, and 9997 to 9999 were free.
- **Refusals in this run:** none, from this repo's hooks or from Kiln.
- **Disk use:** `stage8/out/item16b-8d/` holds 179 MB (the scratch tree and its build); the clone (298 MB) and the first try's repository (302 MB) were removed; the freeze folder 904 KB. 542 GB is free.
- No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 16, third run (11 December 2026): the orchestrator's rulings "A, confirmed", F and G at item 16 (`stage8/plan-8d.md`, committed by the orchestrator in `1cc1e30`, answering the reviewer's CONCERNS at the freeze re-review), and the freeze proposal re-made. STOP again for the freeze.** One run, as germos in the unit. One tracked file changed (`stage8/checkhp8d.py`) and this file. **The new proposal is `stage8/out/probe8d/freeze/freeze-8d.md`, SHA-256 `810b7d4e589a8627d6a57fc146c672336bbc05f1830e09c02243db33c4cb1c26`** (same path, untracked). The earlier two are kept unchanged beside it with their files: `v1/` (`99ebc919…1487`) and, new, `v2/` (`dc47120916ab7dc356912524d2bda556abe96ee81c6497dab47c1b5cf31be15d`, 19 files). The scripts and outputs of this run are in `stage8/out/item16c-8d/` (untracked): `mkopenings3.py`, `tree_runs3.py`, `sec3.py`, `fill3.py`.
- **Ruling A, confirmed:** in the proposed PARTS.md section's rule 8, "The rule's one limit, accepted by the same ruling: …" now begins **"The wait rule's one limit"**, so it is not read as the shadow time limit the section names a few lines later ("within one limit: the shadow time limit below", line 110). disk.md's "Measures" keeps its sentence unchanged, so disk.md (`53a27291…0e83`) and `DISK_MD_SHA` stand; `mkopenings3.py` checks the two sentences differ only in that name.
- **Ruling F, `stage8/checkhp8d.py`:** `FINDING_ALONE` (lines 1231-1235), run for `--prepare` and the flash only (`finding_cases`, line 1486): the HP's disk and the live USB, **no stick, nothing at `/cdrom`**; `base_case` (lines 1268-1281) adds no stick for it; the docstring's common walls say so (lines 42-44). It uses the same `refused` as every finding case (non-zero, no `dd` with an `of`, no `mkfs`, no device changed). 2 new checks, 134 in all.
  - **Item 15's draft fails it** (`f-item15.out`: `134 checks, 4 failed`, ruling E's two and F's two): `--prepare` asked its key and ran `mkfs.vfat -F 32 -n GMCOPY8D` on the live USB's partition `gmb1`, and the flash ran `dd if=…/stick.img of=…/dev/gmb`, the live USB; both are named "it wrote before refusing" (the writes themselves failed only on the fake's file modes). On the HP that would erase the live USB.
  - **Item 16b's draft passes it** (`f-item16b.out`: `134 checks, 0 failed`).
- **Ruling G:** ruling D's line in the section gains one clause: "…; on a live boot they are the old driver's (the orchestrator's ruling G, the same day)." **The item 17 draft already follows it, unchanged:** `fp_read` (`stage8/out/probe8d/draft/item17/loader-draft.asm:5311-5321`) goes to `disk_gate` only while `disk_active` is set and `disk_state` is `ST_SHADOW`, and otherwise, live included, calls `old_rw`, the old driver as the gate drives it (`in_gate`, lines 4773-4780); `fp_check` (5376-5436) reads only through `fp_read`. **Test 3 again on the draft:** draft `item16c` (`stage8/out/probe8d/draft/item16c/`, item 16b's with PARTS.md the newly opened one; its stick is the item 17 build `BOOTX64-17.EFI`, `e8ef921f…`, made after the last loader-draft edit), alone, ports free: `DISK_8D_DRAFT=stage8/out/probe8d/draft/item16c ./stage8/test-8d.sh 3` → **`the twin: as the plan says (1823 s)`, `8d test 3: PASS (1823 s)`, `8d gate: PASS (tests 3) on a draft`**, exit 0 (`t3-draft.out`; the gate's log `stage8/out/gate-8d.log`).
- **The three openings, for the owner's hand:**
  - **PARTS.md:** append `parts-8d-section.md`, 818 lines, 47,630 bytes, **`07066059a9230b524b0312d57103d5679f35e41205ac06e59fdf31cf10b2f586`** (the second proposal's with exactly two lines changed: rule 8 and D's line; `openings.json`, `against_second_run`). PARTS.md becomes **`667af4e09db7022c8dba048d2fad9f5cede079007d64b3d1c09840b2ffc42d57`**, 127,937 bytes, the frozen text an unchanged prefix. `opening-PARTS.diff` `3ba6e3e3…834a`.
  - **WITNESS.md:** unchanged, `witness-8d-section.md` `84557583…a63a`; it becomes `8069f8868ba8c6ca9cc119ca175912fd0305badc3fac9d79761c01f9c09f4f35`.
  - **checkwitness.py, W4:** unchanged, `checkwitness-w4.diff` `e3ccb7a6…ac6b`; it becomes `32c537bb3ab08f220516924d599af65a063da94f1b3bb9cc74b4cec16e179c35`.
- **The proposal, re-made:** the same 48 paths, the same 57 `PROTECTED` lines and the same 985 payload rows. Section 5 (a) has the new changes 6 and 7, section 8 rulings "A, confirmed", F and G, section 9 the new line numbers and items 14 to 16. **`check.py` (`f4d60bcf…4673`, unchanged): exit 0, `0 problems`**; `985 rows: 785 must be denied, 200 must be allowed, 0 wrong against the patched hook`; the cage's lists 0 problems; predicted after the freeze `3529 payloads: 2553 must be denied, 976 must be allowed, 0 wrong`; `check.log` byte for byte the second run's (`d2a33ca7…036e`).
- **Shown in the scratch tree** (`stage8/out/item16c-8d/tree/`: `git archive HEAD`, `1cc1e30`, with `checkhp8d.py` laid over it and the openings applied by `mkopenings3.py`; `GIT_DIR` the repo's, `GIT_WORK_TREE` the tree, `GIT_OPTIONAL_LOCKS=0`, `DISK_8D_DRAFT` unset; `tree_runs3.py`): **`./stage8/test-8d.sh 1` red only for items 19 to 23**: molt.py's four placeholder refusals (item 19), `hp-day.py --help` (item 21), `hp-copy.sh`, `hp-flash8d.sh`, `copy8d.py` not written (items 22 and 23); the same red lines as both earlier trees, and both sections, disk.md, the fixtures and the readers passing. Ring 8a's `checkmolt.py --document` exit 0; **`8b test 1: PASS (7 s)`**; **`8c test 1: PASS (71 s)`** (private NASM first on PATH); `parts8d.py --example` and the frozen `parts.py --example` exit 0; the opened `checkwitness.py --stub` byte for byte as the frozen one's, json and text.
- **The SHA-256 of every file the proposal freezes**, as this commit leaves them (`stage8/out/item16c-8d/hashes-48.txt`; the proposal's section 1a has sizes, modes and last commits). Changed since the second proposal: `checkhp8d.py` only.
  - `stage8/test-8d.sh` `6c50210c5bc8c3b53f78ef5ef1393fbdeaeca9e576b816647a146da37ee44b04`
  - `stage8/checkmolt8d.py` `9c3c82fbf8f5f57f51ae2b8e0c9be697ea79c0808a39c638a39a2550ae1bdcd6`
  - `stage8/checkhp8d.py` **`80778daed23fd1ebb0092bb0ba5213b7e37fb222c78152fc3365c6872214473c`**
  - `stage8/parts8d.py` `4bbb6b0e8c4f2b8e0696d4c73bfa585efc83c954dbfcdbf0ba2c7d827884f1df`
  - `plans/parts/disk.md` `53a27291efa6a41ff52a386fedfbcedb85fd57b8897952bde989e9f066f00e83`
  - `stage8/bench-disk.asm` `ca56b8405e0f9755a3b0c3b3d808c7070e6ee9e50ffd0b060bf3a4fbca8c9255`
  - `stage8/bench-disk.c` `4cfa4fb4cf35a79092e9f2179773756ef39ae0172d5eca1594f0d48eb6f72291`
  - `stage8/bench-disk.py` `a1d08f46974580241bdcd10688406c79e83948db63f6ccd166be0e8edcf3d834`
  - `stage8/rehearse8d.py` `29453fb8e1462bfdbf84ab61dcf124e15aa70cc9ea8aeb7007dbf7d7451dd91d`
  - `stage8/rehearse8d.asm` `27c9fde08d417d209524dbf407a75ef8d5ed87c403d28b4736d4719bdefca954`
  - `stage8/fixtures/disk-farwrite.asm` `36bc7e4037d8e73caa6fd8bc8d81093ed4741ea406da1b3a7a5cfca44fc6fe80`, `.bin` `247b92ba26e99f181febb9e0143f11a9c57b48eab740a73308f99ab31b523ba5`
  - `stage8/fixtures/disk-fast.asm` `497ffd7c35c6cb638b949a07eb43d57c94fb962c2536ebd40aa8681f74781a16`, `.bin` `1262f4f0fdc56814ace593ac259c86fb230f3e158ff8ff7178804027d2ab4534`
  - `stage8/fixtures/disk-fault.asm` `dacef7ae9edb1c06cd4f444190f14ec4dd4a9b25c4d5a1bbda22049aaffe66a7`, `.bin` `decfd3b44a4b71b90267077db429f6725de7348bcf5f4f4bca4a9dbb8f302cfb`
  - `stage8/fixtures/disk-good.asm` `3eece66e405c257f182f3c6e664e4d25d5a4e03e1d1b9d17ab9d90d56b6a37d3`, `.bin` `3a954b1e02f48fe2413e7a29d4ca8f68140b5e423ac24c5f7b3f8fea88092fd0`
  - `stage8/fixtures/disk-hang.asm` `db811bb3e8f4e1ac9914a457d2edfecbd235298c7e7a9fcb166a486addcdb7b2`, `.bin` `4ab16f6e2f3fac8ce529bfd47e5774e8aad4b2da28e009ece881c608b06b2c31`
  - `stage8/fixtures/disk-hangsweep.asm` `be4edae58855561232cec0309335dda421147f29f147a7d994a429243e1625d1`, `.bin` `9322777a0157518a4ced491173dc20da3ceff5b8c9cc86478b37796d449af8c5`
  - `stage8/fixtures/disk-homefault.asm` `16fe7f82a157d4d4fe57b6ede8ef10b654b50a9c9fa68cf6d629f1edf09c3a63`, `.bin` `514ab82122b2ba9de68cd90257c6bfe40fb59c0b8e0d30441b8e60e6ec50a0a1`
  - `stage8/fixtures/disk-jam.asm` `736b7088351f2a0c527dddffcbeddb1273e20e5c7c680d354703e480196a79da`, `.bin` `6270c285e772a2190bae1a372d805b9d6b56987e76d5c2646223951330518502`
  - `stage8/fixtures/disk-keyfault.asm` `0a047562f3bfd2448e36aa3b1d4eb442e2fe50f0363bc5046631381d3633fa07`, `.bin` `b6f9067c16808eb565ed051ee954bff65ec080f9bcfde7ec311cbb03af359884`
  - `stage8/fixtures/disk-liar.asm` `624cf880321e3fc52a0e4d6e3ffb494c1b1d3b252a7afe68cf4123a2f91ccbfc`, `.bin` `84f4aaf6cc7204918a4e7ef4ed75282fe1599eee4fa85e529b42a2f228465a2e`
  - `stage8/fixtures/disk-misread.asm` `896a490dd3c9d67a4ab0676a3df3effcc515e0c34227766943865327e574f0b8`, `.bin` `057b335c98b738debb2b82fbea5ff25de5ef57ca1691fdaaefaf183912d533f4`
  - `stage8/fixtures/disk-offbyone.asm` `c8a1858b288d50de93bca3550b878a7d265ae63096e9161a9bbde4cf196a1e40`, `.bin` `2f0a317a7868092c028d38f026ce1404f32084d998fe63c31fc5f432a01acf9a`
  - `stage8/fixtures/disk-shadowwrite.asm` `d26deba1203d298c24ce41b21e1a0bf77e37c8812ffec01062f15d12ed643d51`, `.bin` `1cd2243c32c760fcfae6b7e2c9a8c35f7f4d723c359d4fd578e245779ab9bb32`
  - `stage8/fixtures/disk-slow.asm` `5fd5066c82ab13add7f59d804caeb78f93b49d92249faf35477e29c538801ed1`, `.bin` `47ddb2646184b20ddb8e16f9d7c518239e822667b228f0906775866197de688b`
  - `stage8/fixtures/disk-stray.asm` `4ae7bfdeaae4e1435ce448e7aa0ef0091dfb92441be1bbebd53a90fda54b6632`, `.bin` `63e3564fa8132ef8e3df3d50cae6faafd5c3e98cf797c782f5857956754b2a68`
  - `stage8/fixtures/disk-wrong.asm` `225686a1c6d37e9f37d73ce53ba9376e3463b4acf351cbebc63efb9cbe87efa3`, `.bin` `4e1fb78fad79c395f49cf149753de61aff8bb9266225f3f66e1e89c9073b60d2`
  - `stage8/fixtures/disk-zaphang.asm` `6799f1906bce1ee06ec9f825c23fa927570f695c74245c679d8be2839de6fbba`, `.bin` `8b10af6fef86c838fa420ab216ec9c70c45d40e8c5d3626ec2fb31876c376431`
  - `stage8/fixtures/disk-zapnb.asm` `dc28d4bb58c93f453b03d32a802b878f0da64263a590e6995bccfec014ef833b`, `.bin` `c256f4a3f0c33a6ff5da5a22dbb361638f23be0b37fa56f7ce18a953f5504641`
  - `stage8/fixtures/disk-zapnote.asm` `91b5b54828eb16815b9a0a1f875dfa92af80a559847539bb00e26aac536db51d`, `.bin` `3b37234d9e06f06f685e397b82265c6f21b175b2d8f605d93a045226d86688ae`
  - The opened files, after the owner's hand: PARTS.md `667af4e0…2d57`, WITNESS.md `8069f886…4f35`, checkwitness.py `32c537bb…9c35` (in full above).
- **The gates on the repo** (`stage8/out/item16c-8d/gate-*.out`): `./stage8/test-8d.sh 1` → `8d test 1: FAIL (0 s)`, `8d gate: FAIL (1 of tests 1)`, red as at items 11 to 16 (the sections await the owner's hand; molt.py's refusals, hp-day.py's `--sitting`, items 22 and 23's files); `./stage8/test-8b.sh 1` → `8b test 1: PASS (6 s)`, `8b gate: PASS (tests 1)`; `./stage8/test-8c.sh 1` (private NASM first on PATH) → `8c test 1: PASS (72 s)`, `8c gate: PASS (tests 1)`. No QEMU was left, and 9997 to 9999 were free.
- **Refusals in this run:** none, from this repo's hooks or from Kiln.
- **Disk use:** `stage8/out/item16c-8d/` holds 178 MB (the scratch tree and its build); draft `item16c` 67 MB (its stick); the freeze folder 1.4 MB. 542 GB is free.
- No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17 (11 December 2026): the loader opening, proposed. STOP** (plan stop 10): the reviewer reads it at disassembly level, then the owner gives his word on the reviewed diff, then the orchestrator applies it in one commit. One run, as germos in the unit, after the freeze (`ba0301d`) and the three openings (`85ff31b`). **Nothing tracked changed but this file**; `stage8/loader.asm` and `stage8/stage8.asm` were only read. W7 is option (c); (a) and (a2) do not arise.
- **The proposal is `stage8/out/probe8d/item17/`** (untracked, as every freeze proposal of this ring), with a README that names every change by routine and line:
  - `loader-8d.asm`, the whole proposed loader, 5,959 lines, **`61ddf0aeff3e92b46cfe418e34f641eafe1cf2d497995122385b07d08620dac4`**; `loader-8d.diff` against HEAD's (`407636c5…`), 1,707 lines, +1,359 −28, `a2f4f721…58f6`;
  - `stage8-8d.asm`, the seed's half, 13,206 lines, **`4d7b50e32bdc1ecbbdc83d13051473d95c447ffecc763eca129e46e304b07e20`**; `stage8-8d.diff` against HEAD's (`2d4d27eb…`), 652 lines, +447 −17, `bb072693…52d`;
  - `callers.txt` (106 lines: every direct call or jump to a disk entry point, by file, line and enclosing label), `BOOTX64-8d.EFI` (69,632 bytes, **`33816849d5615b4eb88e62f7a07da382fb6fc1cb10050a74eb04677f03d7348c`**), `SHA256SUMS`.
  - Made by `stage8/out/item17-8d/mktree17.py` from item 15b's drafts (`stage8/out/probe8d/draft/item17/`, edited in place). It refuses unless `bench-disk.py`'s own `cut_old_driver` gives the same text and constants from the proposal as from HEAD.
- **What changed in the draft at this item** (everything else is item 15b's draft, which passed test 3 at item 16c):
  - **The take-back also resets when PxTFD.ERR or PxIS.TFES is still set after its stop**, whatever the part answered (`takeback`, `loader-8d.asm:5001-5004`). A part that answers 0 with ERR set is then a failure (`part_turn`'s 0x100). **For the reviewer: this is stricter than the plan's list** (the stop fails, BSY or DRQ stays, the part failed), and it answers the item 16 review's point on PxTFD.ERR for any part, not only one that fails.
  - **`port_reset` waits for BSY, DRQ and ERR clear** after the COMRESET (`:5099`; was BSY and DRQ), so the device's own register FIS has replaced a jam's task file before the port reopens, whatever the HBA does to PxTFD at the COMRESET. A device still showing ERR after 5 s is `ERR: disk port reset failed`, named.
  - A comment at `fp_read` naming rulings D and G (the build's bytes unchanged by it: `33816849…348c` before and after).
- **The item 16 reviews' four points** (the README has each in full):
  1. **The bench's span and `%define` lines are untouched**, checked by `bench-disk.py`'s own cut on both files (9,045 bytes of text and the constants, identical). **The bench, run in the scratch tree with the proposal in place** (`stage8/out/item17-8d/bench/good.log`): `generic 879 bytes` on both disks, **the old driver 133 median and 135 worst**, disk-good 42 and 44 and 792 bytes, `verdict: beats`. The pins stand.
  2. **`fp_read` (`:5330-5337`): on a live boot the `jne old_rw` branch (`:5336`)**, since `disk_state` is `ST_LIVE`: the old driver (ruling G). `je old_rw` (`:5334`) once the part is demoted; `jmp disk_gate` (`:5337`) only in shadow while the part takes turns (ruling D).
  3. **The shadow fingerprint check, timed** (`stage8/out/item17-8d/fptime.py`, `fptime.json`: the proposed build in the twin, test 3's own planting helpers, a 64 MB disk on port 0, dd052b56 live, disk-good in shadow, `germos count` polled every 2 s). **0.105 s at 27 notes and 1.565 s at 1,182** (the HP's 1,183 on record, less the boot note; 1,193 sectors fingerprinted), so **1.26 ms a sector** in the twin: six old-driver reads, the part's turn and a compare. **On the HP, estimated, 1.3 to 3.5 ms a sector, 1.55 to 4.2 s.** The check is one main-loop turn, so the longest gap between answered polls is the poll's 2.07 s plus the check: **3.6 s in the twin, 3.7 to 6.3 s on the HP**. Against L = 10 s (item 21's draft), **the silence stop's headroom is 6.4 s in the twin and 3.7 to 6.3 s on the HP**, falling by 1.3 to 3.5 ms a note. **But the plan's rule, L = 3 × the longest legitimate gap, makes L 10.9 s in the twin and 11 to 19 s on the HP**, which takes M (item 3: ≤ 28.4 − 1 − L) from 17.4 s down to 16.4 to 8.4 s. **For the orchestrator, before item 21:** keep it and let item 21 state the L it gives, or spread the shadow check over main-loop turns, 64 sectors a turn as the sweep, with the health mark waiting for its end (the gap stays near 2.1 to 2.3 s), which changes M1's "checked at the health mark", so it is not in this proposal.
  4. **After a jam:** the jam answers 4, so the take-back always resets, and now also on ERR or TFES. `port_reset` waits for ERR clear. Nothing from the jam to the end of the take-back breathes (the part's waits, `svc_pit_wait`, `gate_stop`, `port_reset` and `ahci_port_open` use only `pit_wait`), so the first pet check comes in the old driver's next command. **Shown** with a private instrumented copy (`stage8/out/item17-8d/jamprobe.py`, `jamprobe.out`; never proposed; its tree removed after) through test 3's own jam case, 0 problems: `PROBE: takeback force 1 tfd 00000441 is 40000000`, `PROBE: reset tfd 00000130 is 40000001`, then the disagree and demoted notes, then `PROBE: first pet check after the reset tfd 00000050 is 00000001 serr 00000000`, and **no pet withheld**.
- **The direct callers** (`callers.txt`; the README sorts them): before the handover the old driver itself, as today (`disk_select`, `disk_classify`, `backup_valid`, `gpt_validate`, and `stage8.asm`'s `gpt_write` inside the first boot's format); the gate's own uses (`old_rw`, `old_write`, `old_flush`, with `in_gate` set) in `disk_gate`, the turns, the checks, the fingerprints, the sweep and `order_disk_reset`; and everything else through `blk_rw` → `disk_gate`, both seed flushes included. No `ahci_rw` or `ahci_cmd` remains in `stage8.asm` outside `gpt_write`.
- **The gates, in a scratch tree** (`stage8/out/item17-8d/tree/`: `git archive HEAD`, `ba0301d`, with the two proposed files laid over its `stage8/`; item 16c's draft tools, without its stick, at the tree's `stage8/out/probe8d/draft/item17t/` for `DISK_8D_DRAFT`, so every boot ran the tree's own build of the proposal; run by `stage8/out/item17-8d/tree_gates.py` with `GIT_DIR` the repo's, `GIT_WORK_TREE` the tree, `GIT_OPTIONAL_LOCKS=0`; outputs `stage8/out/item17-8d/<label>.out`, the tree's 8d and 8c logs kept in `logs/`):
  - `./stage8/test-8d.sh 1`: `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`, red **only** for items 19 to 23 (molt.py's four placeholder refusals, `hp-copy.sh`, `hp-flash8d.sh`, `copy8d.py`, `hp-day.py --help`), as at item 16c. With the draft tools: **`8d test 1: PASS (20 s)`**, 134 checks 0 failed, **`8d gate: PASS (tests 1) on a draft`**.
  - **`DISK_8D_DRAFT=…/item17t ./stage8/test-8d.sh 3`: `the twin: as the plan says (1823 s)`, `8d test 3: PASS (1824 s)`, `8d gate: PASS (tests 3) on a draft`**, exit 0: (a) through both sittings, (b) with the jam on the new reset rule, (c), (d), (e), (f) and (g).
  - **Seed 3's first-boot cases**, inside (f): a blank disk formatted on port 1, and checkdisk's foreign table refused by its word with nothing written and no remove line. (f) also: seed 3's full-size disk boots on the proposal with `S8: part i8042 live dd052b56e8cee593`; a truly blank full-size disk is formatted; an earlier-life disk is formatted with no refusal; one blank and one damaged port give `ERR: damaged disk, not formatted - port 0: blank, port 1: damaged`, the remove line, TCO_TMR_HLT set, nothing written.
  - **`./stage8/test-8a.sh`, whole: `PASS test 1` to `PASS test 4`, `--- ./stage7/test-7d.sh: green ---` with 7c, 7b and 7a green inside it, `All automated tests passed.`**, exit 0, 2,689 s. So the two-slot build is ring 7d's to every frozen 7c and 7d check with no part installed, and every ring 8a fixture meets its fate.
  - `./stage8/test-8c.sh 1` (private NASM first on PATH): **`8c test 1: PASS (72 s)`, `8c gate: PASS (tests 1)`**.
  - No QEMU was left, and 9997 to 9999 were free.
- **Not run here:** ring 8c's whole gate and test 4 of 8d (item 18 runs 8c whole after the apply; test 4 needs the two commands on one clean commit).
- **Refusals in this run:** none, from this repo's hooks or from Kiln.
- **Disk use:** `stage8/out/item17-8d/` holds 2.4 GB, nearly all the scratch tree's gate scratch (ring 8a's `molt/` and `seven/`); the probe tree was removed; the proposal folder 828 KB; 541 GB free.
- No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17, second run (15 December 2026): the reviewer's findings answered, the proposal remade. STOP** (plan stop 10 again): a fresh review of the changed lines, then the owner's word on the reviewed diff, then the orchestrator's apply in one commit. One run, as germos in the unit, on `17dca12` (the plan with the owner's word of 15 December). **Nothing tracked changed but this file.** `stage8/loader.asm` and `stage8/stage8.asm` were only read, and no frozen test was opened.

**The proposal: `stage8/out/probe8d/item17b/`.** It is untracked, and item 17's `item17/` is left exactly as it was. Its README maps each finding to its routine and lines.
- `loader-8d.asm`: 6,307 lines, **`16fc490ce12467c52c9e479f4aa237b4f525e6501380ebbbe55f0443920bdf72`**.
- `stage8-8d.asm`: 13,228 lines, **`5b827668c1a5049a5b2b29b5ecf2b43f0feb5c6d87fa3af840171f3b8a9d20af`**.
- Their diffs against HEAD: loader `1b7c074b…ae97` (+1,707 −28) and seed `f4b908d3…90e9` (+469 −17).
- **The changed lines for the fresh review:** `loader-17-to-17b.diff` (871 lines, `9be103ea…7e52`) and `stage8-17-to-17b.diff` (82 lines, `c709b3ea…4551`).
- `callers.txt`, and `BOOTX64-8d.EFI`: **73,728 bytes**, one page more than item 17's, **`840b5fb9d50d766f6ed7e163ad27a4927dce060dea57935536c3275090b163ba`**.
- `SHA256SUMS`, and the README, `393453d7…300a`.
- Made by `stage8/out/item17b-8d/mktree17b.py` from the drafts copied to `stage8/out/probe8d/draft/item17b/`. It refuses unless `bench-disk.py`'s own cut gives the same 9,045 bytes of text and 2,114 constants from the proposal as from HEAD.

**The fixes, by finding:**
1. **A new `repair` replaces `old_write`.** The source is hashed again and must match the hash it had when the old driver read it, or when its copy was taken. On an LBA the fingerprints cover (`fp_find`, which never grows the count) it must also match the fingerprint. A mismatch writes nothing and goes to `disk_unrepairable`. A repair never touches a fingerprint and flushes at once.
   - The hashes: the sweep's A (`sw_hash`), the shadow read's buffer (`g_hash`), the key copies (`key_hash`, at the handover), and the caller's bytes on a live write, taken before the turn.
   - The page gap: the part's buffers (its region, its pool, `sw_b`, `gate_b`), then a whole page (`disk_gap`), then the old driver's (`sw_a`, `gate_a`, `fp_buf`, `key_tmp`).
   - `live_redo`, the caller's own write done by the old driver, keeps its fingerprint following (README, finding 1(c)).
2. **`sweep_chunk`:** `turn_checks` runs whatever the part answered. After a failure, a reset or the checks' CF, all 64 sectors are read again and every changed one is written back from A by `repair`. The finding comes after the repairs.
3. **`gate_shadow_read`:** the checks always run. Anything amiss reads `g_lba` again; a changed disk gets the first read back by `repair`, and a changed caller's buffer is given back from the second read.
4. **The take-back:** `PxCI | PxSACT` non-zero before the stop forces the reset.
5. **Flushes:** one after every repair (in `repair` and `live_redo`), and one after `disk_journal` in `disk_unrepairable`.
6. **A live read after which the checks found something** is read again by the old driver into the caller's buffer.
7. **`port_reset`:** after DET 3, FRE is cleared and FR awaited before PxFB is written; an FR that will not clear is CF, PxFB untouched.
8. **The take-back** resets on PxSSTS.DET not 3, on PxSCTL.DET not 0, and on a cleared GHC.AE or (under CAP.SSS) PxCMD.SUD. `hba_restore` sets those two again first, here and in `germos disk reset`.
9. **`health()`:** its whole RAX is stored in a qword `disk_health`, and the pet compares the qword.
10. **The owner's word of 15 December:** `fp_step`, 64 sectors a main-loop turn, from the mark's time with the sweep ended. The notebook's length is read afresh each call. The health mark (the healthy note, the count notes, `S8: healthy`) waits for the pass, and the check before a restart stays one turn.
   - **Timed in the twin at the HP's note count** (`stage8/out/item17b-8d/fptime17b.py`, 1,182 notes planted): the pass takes 1.555 s.
   - The longest answer latency inside it is 0.085 s with 2 s polls and 0.136 s with 0.2 s polls.
   - **The longest gap between answered polls, from ready to `S8: healthy`, with `germos count` every 2 s: 2.088 s** (median 2.068). On the HP, 64 sectors a turn is 0.08 to 0.22 s, so the gap stays near 2.1 to 2.3 s.

**Shown privately, never proposed** (`stage8/out/item17b-8d/probe17b.py`; four private parts made from `disk-shadowwrite.asm`'s marked change, planted in shadow by test 3's own helpers; outputs `probe-new-*.out`, `probe-old-3.out`):

| Case | The proposal | Item 17's proposal, for contrast |
|---|---|---|
| `sweepzap`: zeros LBA 1 and note 2 (LBA 2050) in its chunk, then answers 4 | `molt: disk disagree 7 1 wrote`, `demoted … readback`, `S8: healthy 7`, nothing changed outside the boot's notes | LBA 1 and 2050 left zeroed; the health mark's check halts on the note |
| `readzap`: writes zeros into the sector being read (the mark's fingerprint read), then answers 4 | `disagree 7 2050 wrote`, healthy, repaired | `S8: healthy 7` with LBA 2050 zeroed |
| `readzapkey`: the same with LBA 1 too, answering 0 (`jc .ret`) | `disagree 7 1 wrote`, healthy, repaired | healthy with LBA 2050 zeroed |
| `overrun`: zeros 2050, then runs 42,496 bytes from `sw_b` through the gap into the repair copy | caught: `disagree 7 2050 wrote`, `readback`, the remove line, TCO_TMR_HLT set; **only LBA 2050 (the part's own zeros) changed, nothing written** | not run (a different layout) |

- **The jam:** item 17's instrumented probe (`jamprobe17b.py`, never proposed, its tree removed) on the new take-back gives the same lines as at item 17: the jam's 0x441, the reset's 0x130, then a first pet check showing 0x50 with no PxSERR error. **No pet was withheld.**
- **The bench's cut is unchanged** (`stage8/out/item17b-8d/bench-good.out`): `generic 879 bytes`, the old driver **133 median, 135 worst**, disk-good 42 and 44, 792 bytes, **`verdict: beats`**.

**The gates, in the scratch tree** (`stage8/out/item17b-8d/tree/`: `git archive` of `17dca12`, the two proposed files laid over it, item 16c's draft tools for `DISK_8D_DRAFT`; run by `tree_gates.py`; outputs `stage8/out/item17b-8d/<label>.out`):
- `./stage8/test-8d.sh 1`: `8d test 1: FAIL (2 s)`, `8d gate: FAIL (1 of tests 1)`. It is red only for items 22 and 23 and `hp-day.py --help`, as at item 17. With the draft tools: **`8d test 1: PASS (20 s)`**, 134 checks 0 failed, `8d gate: PASS (tests 1) on a draft`.
- `DISK_8D_DRAFT=… ./stage8/test-8d.sh 3`: `the twin: as the plan says (1823 s)`, **`8d test 3: PASS (1823 s)`**, `8d gate: PASS (tests 3) on a draft`.
- `./stage8/test-8a.sh`, whole: `PASS test 1` to `PASS test 4`, `--- ./stage7/test-7d.sh: green ---`, **`All automated tests passed.`** (2,684 s).
- `./stage8/test-8c.sh 1`, with the private NASM first on PATH: **`8c test 1: PASS (71 s)`**, `8c gate: PASS (tests 1)`.
- No QEMU was left, and 9995 to 9999 were free.

**Named limits, for the reviewer** (the README has them in full):
- A part turn during the spread pass can change a sector the pass has already checked, as within item 17's one turn. The restart's check and later boots cover it.
- `disk_unrepairable` reached inside a live write journals at `nb_next`, the lost note's place.
- `fp_hash` is not cryptographic.

**Refusals in this run:** none, from this repo's hooks or from Kiln. **Disk use:** `stage8/out/item17b-8d/` holds 2.3 GB, nearly all the scratch tree's gate scratch; the proposal folder 900 KB; 538 GB free. No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17, third run (15 December 2026): the fresh review of item 17b answered, the proposal remade. STOP** (plan stop 10 again): a review of the changed lines, then the owner's word on the reviewed diff, then the orchestrator's apply in one commit. One run, as germos in the unit, on `c5b2401`. The reviewer found item 17b's points 1-6, 9 and 10 fixed and gave CONCERNS on A to G. **Nothing tracked changed but this file.** `stage8/loader.asm` and `stage8/stage8.asm` were only read, and no frozen test was opened.

**The proposal: `stage8/out/probe8d/item17c/`**, untracked; `item17/` and `item17b/` are left as they were. Its README maps each point to routine and lines.
- `loader-8d.asm`: 6,398 lines, **`a59a81f28b41f7bb92158b31e74da1e2e0d51042b19bd625e29e811f9a274486`**.
- `stage8-8d.asm`: 13,234 lines, **`5bc49b21ae9b3eeb18a3020c1d3f7194ec64c09af0e524f9d3a0659bbba1e910`**.
- Their diffs against HEAD: loader `85b55056…f133` (+1,798 −28), seed `3269380d…d56a` (+475 −17).
- **The changed lines for the review:** `loader-17b-to-17c.diff` (314 lines, +138 −47, `acfa7289…414b`) and `stage8-17b-to-17c.diff` (35 lines, +9 −3, `7ed01983…9616`).
- `BOOTX64-8d.EFI`: 73,728 bytes, the same size as item 17b's, **`cb24739bb541436a6a7295ff9430bce5381b6fb6cf1d9ac9d6463023bc18cbaf`**.
- `callers.txt`; `evidence/` (85 files, its own `SHA256SUMS`); `SHA256SUMS` over every file in the folder.
- Made by `stage8/out/item17c-8d/mktree17c.py` from the drafts copied to `stage8/out/probe8d/draft/item17c/`. `bench-disk.py`'s own cut is the same: 9,045 bytes of text, 2,114 constants.

**The fixes, by point:**
- **A. `port_reset`:** after the COMRESET and DET 3, the second stop is `gate_stop` itself. FRE is cleared only once CR is 0, and a CR or FR that will not clear is CF, with PxFB untouched.
- **B. SUD:** `hba_restore` only tests it, and a clear SUD forces the reset. `port_reset` sets SUD after its first stop has ST and CR both 0, before the COMRESET (`sud_restore`). If that stop failed and SUD is clear, the reset fails, named (`sud_wanted`). `germos disk reset` follows the same order.
- **C. AE first:** the take-back calls `hba_restore` before it reads PxSERR, PxCI or PxSACT. Steps 1 and 2 of `hba_restore` touch GHC alone.
- **D.** The README now says that only the check before a restart covers a change made after the pass. Each boot fingerprints its disk at its own handover, so a later boot does not find the change. Item 17b's README was wrong there.
- **E. The seed:** `sw_ended` is 1 on the turn the sweep ends, and `part_loop` moves it to 2 and runs no `fp_step` and no mark on that turn.
- **F. `sweep_chunk`:** a first pass over all 64 sectors of A finds `sw_touched`. If it is set, all 64 sectors are read again, as after a failure.
- **G. The take-back:**
  - It waits up to 1 s for GHC.HR to clear, breathing so the pet goes on. While it waits, the pet skips only the disk's three port-register conditions. HR still set is `ERR: disk port reset failed`, and HR seen set forces the reset.
  - PxSSTS must be DET 3 and IPM 1, disk_select's own test.
  - Named limits, not checked: PxSCTL.IPM and SPD; PxCMD.ALPE, ASP, APSTE, ICC, ATAPI and PMA; PxFBS; PxDEVSLP; GHC.IE unless AE was cleared; other ports.
  - Two new constants, `GHCR_HR` and `HR_TRIES`, keep out of the bench's prefixes. One new loader word, `hr_wait`.

**Shown privately, never proposed** (`stage8/out/item17c-8d/`: `probe17c.py`, `ptree17c.py`, `jamprobe17c.py`, `fptime17c.py`; every output is in the proposal's `evidence/`):
- **Item 17b's three demonstrations, again:** `sweepzap`, `readzap`, `readzapkey` and `overrun` all came out as at item 17b, 0 of 5 not as expected (with `touchzap`).
- **F, `touchzap`:** the part writes 0x57s to LBA 2100, flips a byte of A's sector 5 and answers 0.
  - The proposal: `disagree 7 2100 wrote`, `readback`, healthy, nothing changed outside.
  - Item 17b's build: `disagree 7 2053 wrote`, with **LBA 2100 left changed**.
- **C, `aeclear`:** after the part clears GHC.AE, every take-back reads GHC `80000000`. **The twin keeps AE set, so C's write branch cannot run in the twin.**
- **G, `hrset`:** the part sets GHC.HR. HR was already clear when the take-back looked, so **the twin cannot hold HR set, and the HR wait cannot run in the twin.** The forced reset still ran, and the part was demoted `failed` with nothing changed.
- **B, `sudclear`:** QEMU's CAP.SSS is clear and read-only. With an instrumented loader that takes CAP.SSS as set in the take-back's routines only, the part clears SUD and leaves the port running.
  - The proposal writes SUD with PxCMD `00000004` (**ST 0, CR 0**), then the COMRESET.
  - Item 17b wrote it with PxCMD `0000c015` (**ST 1, CR 1**).
- **E, the `mark` build:** the health mark is moved to 5 s after ready.
  - The proposal: the sweep ended on turn 1,024, and the first `fp_step` ran on turn 1,025. These are decimal: the probe printed `00000400` and `00000401` in hex. The earlier "0x1024/0x1025" was wrong, and was corrected at item 17d.
  - Item 17b: both on turn 1,024.
- **E, the timings at the HP's note count:** the pass took 1.57 s. **The longest gap between answered polls from ready to the boot's end was 2.104 s with 2 s polls** (median 2.068) and 0.341 s with 0.2 s polls. Two late answers (0.97 s and 1.23 s) were polls sent before the ready line.
  - **The HP, estimated:** the longest turn is now 0.22 s (an `fp_step`), never a chunk and an `fp_step` together (up to about 0.29 s before). The gap stays about 2.1 to 2.3 s, L stays 10 s, and M stays at most 17.4 s. (Corrected at item 17d: the longest turn is the first one, the handover's fingerprint reads with chunk 0, 0.261 s in the twin and about 0.27 to 0.33 s on the HP, so the longest gap between answered polls is about 2.4 s on the HP; L = 10 s and M at most 17.4 s still hold, as the orchestrator's note in the plan says.)
- **The jam:** as at items 17 and 17b: 0x441, then the reset's 0x130, then a first pet check showing 0x50 with no PxSERR error. No pet was withheld.
- **The bench's cut is unchanged:** `generic 879 bytes`, 133 median and 135 worst, disk-good 42/44/792, **`verdict: beats`**.

**The gates, in the scratch tree** (`stage8/out/item17c-8d/tree/`: `git archive` of `c5b2401` with the two files laid over it; item 16c's draft tools for `DISK_8D_DRAFT`):
- `./stage8/test-8d.sh 1`: `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`, red only for items 22 and 23 and `hp-day.py --help`. With the draft tools: **`8d test 1: PASS (21 s)`**, 134 checks 0 failed, `8d gate: PASS (tests 1) on a draft`.
- With the draft tools, `./stage8/test-8d.sh 3`: **`8d test 3: PASS (1823 s)`**, `8d gate: PASS (tests 3) on a draft`.
- `./stage8/test-8a.sh`, whole: **`All automated tests passed.`** (2,684 s).
  - It ran before the last edit, which changed only `hba_restore`'s header comment.
  - Rebuilt with the old comment, the loader gives the same bytes, `cb24739b…cbaf` (`commentcheck.out`).
- `./stage8/test-8c.sh 1`, with the private NASM first on PATH: **`8c test 1: PASS (71 s)`**, `8c gate: PASS (tests 1)`.
- No QEMU was left, and 9995 to 9999 were free.

**Refusals in this run:** none, from this repo's hooks or from Kiln.
**Disk use:** `stage8/out/item17c-8d/` holds 1.4 GB, mostly the scratch tree and the probe trees; the proposal folder holds 1.5 MB; 532 GB is free.
No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17, fourth run (15 December 2026): the review of item 17c answered, the proposal remade. STOP** (plan stop 10 again).

The reviewer found points A to G fixed, the earlier ten points and the owner's word still holding, and no new code bug. Its verdict was CONCERNS on three points, with the orchestrator's ruling on the IPM rule. This was one run, as germos in the unit, on `98740c8`. **Nothing tracked changed but this file.** `stage8/loader.asm` and `stage8/stage8.asm` were only read, and no frozen test was opened.

**The proposal is in `stage8/out/probe8d/item17d/`**, untracked. `item17/`, `item17b/` and `item17c/` are left as they were; `item17c/` was checked against its own SHA256SUMS. The README maps each point to its routine and lines.
- `loader-8d.asm`: 6,410 lines, **`5e839190dae7cd7fdc840f75228f5f588a24828a8d928089fc0d261cfc39d632`**.
- `stage8-8d.asm`: **identical to item 17c's**, `5bc49b21…e910`.
- Their diffs against HEAD: loader `5d0432c0…6e31` (+1,810 −28); the seed's as at item 17c (`3269380d…d56a`, +475 −17).
- **The changed lines for the review:**
  - `loader-17c-to-17d.diff`: 34 lines, +15 −3, `2461c222…2122`;
  - `stage8-17c-to-17d.diff`: empty.
- `BOOTX64-8d.EFI`: 73,728 bytes, **`6ebf925274d477f9f08ee0b301f4f700b7ea67546daa342035503a810709c9c2`**.
- `callers.txt` (131 lines); `evidence/` (45 files, with its own `SHA256SUMS`); the README, `adb784df…4570`; `SHA256SUMS` over every file in the folder.
- Made by `stage8/out/item17d-8d/mktree17d.py` from the drafts in `stage8/out/probe8d/draft/item17d/`. `bench-disk.py`'s own cut is unchanged: 9,045 bytes of text and 2,114 constants.

**The answers, by point:**
1. **The IPM rule (the orchestrator's ruling).** The take-back now accepts DET 3 with IPM 1 (active), 2 (Partial) or 6 (Slumber): `0x103`, `0x203` or `0x603` (L:5161-5168). DevSleep (8) and any other value still force the reset.
   - **Why:** the HBA brings Partial or Slumber back to active when the old driver issues its next command. A firmware that leaves ALPE or ASP on would otherwise reset a healthy link after every turn, and demote a good part.
   - Linux counts any DET 3 link online; the take-back is stricter for DevSleep.
   - disk_select's boot test (IPM 1) is unchanged.
   - **The twin always reports IPM 1**, so the change was shown with three private builds. Each takes IPM as 2, 6 or 8 in the take-back alone, and boots disk-good's behaviour in shadow (`ipmprobe17d.py`):
     - **IPM 2 and IPM 6:** no finding, no reset, `S8: healthy 7`, nothing changed outside the boot's notes.
     - **IPM 8:** `molt: disk disagree 7 2048 failed`, `demoted … failed`, healthy, nothing changed.
     - 0 of 3 cases were not as expected.
2. **The README's wording.** The code was right.
   - **a. The first main-loop turn is the longest:** the handover (4 key reads and 1,193 fingerprints at the HP's count) plus chunk 0.
     - **Measured in the twin** (a private turn probe, `ptree17d.py turn`, at 1,182 notes): **0.261 s**, of which the handover is 0.245 s (0.204 ms a read) and chunk 0 is 0.016 s. The longest later turn was 0.080 s, an `fp_step`.
     - The boot's first two answers came 0.249 s after the ready line (the end of `notebook_replay`) and 0.508 s after it (one first turn later): item 17c's two "late answers".
     - **The longest gap over every answered poll**, with the first turn included, was 2.149 s on the probe build and 2.108 s on the proposal's own build. The median was 2.068 s on both.
     - **The bound** (poll, plus path, plus the longest turn) is about 2.33 s in the twin.
     - **On the HP, estimated:**
       - the handover is 1,197 × 0.2134 ms = 0.256 s, growing by 0.21 ms a note;
       - the first turn is about 0.27 to 0.29 s, at most about 0.33 s;
       - the longest gap is **about 2.4 s**.
     - **L stays 10 s, and M stays at most 17.4 s.**
     - Item 17c's "the longest turn is an `fp_step`, 0.22 s" was wrong, and is corrected.
     - Newly named limit: the 3× time limit counts from the 8th chunk, so a part slow on chunk 0 lengthens the first turn unjudged.
   - **b. The watchdog during the take-back.**
     - **What pets:** only the HR wait and the old driver's command poll breathe.
     - **What does not:** `gate_stop`, `port_reset`'s waits, `ahci_port_open`'s waits, `ahci_cmd`'s idle wait and the part's own waits.
     - **The longest stretch without a pet**, from the constants, on the path that ends in a working port: **about 12.0 s**. That is the take-back's stop 1 s, then `port_reset` (stop 1 s, COMRESET, DET 1 s, stop 1 s, BSY/DRQ/ERR 5 s, stop 1 s), then `ahci_port_open` 1.5 s, then the next command's idle wait 0.5 s.
     - **Against the 30 s TCO:** up to 1 s since the last pet comes before that stretch, plus the part's own turn. So the worst is about 13 s plus the part's turn, leaving about 17 s before the TCO would reset; a turn that long is a hang, the watchdog's to catch. (Corrected at item 17e: the HP resets about 15 s after the last pet, W at most 18.1 s by ring 8a's chart, so this left a part's turn about 2 s on the HP. Item 17e's take-back pets in every wait, and the stretch is about 1.5 s plus the part's turn.)
     - This bound is by reading; the twin cannot hold those bits.
   - **c. The turn numbers are decimal:** 1,024 and 1,025 (printed `00000400` and `00000401`). This is corrected in the README, and in item 17c's record above.
3. **disk_select's SUD, recorded for a later ring (no code changed).** disk_select (L:1721-1724) sets PxCMD.SUD under CAP.SSS without stopping the port first. AHCI 1.3.1 10.3.1 allows SUD to change only with ST and CR both 0, and the firmware may hand over a running port. The take-back's `sud_restore` already writes SUD only after its stop. **For the plan:** a later ring that opens disk_select should stop the port (ST, then CR awaited) before it sets SUD.

**The item 21 note** is added under item 15's "For later items": sitting 1 records the HP's PxCMD (ALPE, ASP) and PxSCTL (IPM, SPD). **For the orchestrator:** the ruling says port 1, but every HP boot on record chose port 0 (`S7: disk port 0 488397168 …`, `history/2026-09-18-ring7c-serial.log:11`), so the note says "the port disk_select chooses". (Closed at item 17e: the ruling named no port, and "the port disk_select chooses" is right.)

**Shown privately, never proposed.** Every output is in the proposal's `evidence/`.
- **The jam, again** (`jamprobe17d.py`), with 0 problems, as at items 17, 17b and 17c:
  - `takeback force 1 tfd 00000441`;
  - `reset tfd 00000130`;
  - `disagree 8 2083 failed`, `demoted … failed`;
  - `first pet check after the reset tfd 00000050 … serr 00000000`;
  - `S8: healthy 8`;
  - no pet withheld.
- **The bench's cut, unchanged:** `generic 879 bytes` on both disks, the old driver 133 median and 135 worst, disk-good 42/44/792, **`verdict: beats`**.
- Item 17c's other demonstrations were not run again. The only code change is the link test, whose IPM 1 path in the twin is item 17c's.

**The gates, in the scratch tree** (`stage8/out/item17d-8d/tree/`: `git archive` of `98740c8` with the two files laid over it; item 16c's draft tools for `DISK_8D_DRAFT`; run one at a time by `run17d.py`):
- `./stage8/test-8d.sh 1`: `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`. It is red only for items 22 and 23 and `hp-day.py --help`. With the draft tools: **`8d test 1: PASS (20 s)`**, 134 checks 0 failed, `8d gate: PASS (tests 1) on a draft`.
- With the draft tools, `./stage8/test-8d.sh 3`: `the twin: as the plan says (1823 s)`, **`8d test 3: PASS (1824 s)`**, `8d gate: PASS (tests 3) on a draft`.
- `./stage8/test-8a.sh`, whole: `PASS test 1` to `PASS test 4`, `--- ./stage7/test-7d.sh: green ---`, **`All automated tests passed.`** (2,675 s), on the final files.
- `./stage8/test-8c.sh 1`, with the private NASM first on PATH: **`8c test 1: PASS (71 s)`**, `8c gate: PASS (tests 1)`.
- No QEMU was left.
- I stopped one earlier gate run myself after its bench and test 1, when I reworded a comment in the take-back's header. All the runs above are on the final files.

**Refusals in this run:** one, from this repo's own hook, and none from Kiln. Word for word: "BLOCKED by .claude/hooks/protect-tests.py. stage8/test-8d.sh is frozen acceptance machinery, and this call would modify it (a script that writes files)." It came from a heredoc that filled the README's placeholders; the README text names that gate script. This is CLAUDE.md's known false deny, and it was met once by its remedy: the Edit tool for the prose.
**Disk use:** `stage8/out/item17d-8d/` holds 3.1 GB, mostly the scratch tree's gate scratch and the probe trees; the proposal folder holds 1.2 MB; 531 GB is free.
No real call was made, and nothing was written to a record. The HP, the serial port and broker/probe.py were never used. The only touch of 9995 was one local bind test of the free ports before the gates; nothing was sent to it.

**Item 17, fifth run (15 December 2026): the narrow review of item 17d answered, the proposal remade. STOP** (plan stop 10 again).

The reviewer found item 17d's IPM change correct and safe at bit level and against AHCI 1.3.1, and nothing after the take-back assuming IPM 1. Its verdict was CONCERNS on seven points, with the orchestrator's rulings on 1 and 4. One run, as germos in the unit, on `503cf85`. **Nothing tracked changed but this file.** `stage8/loader.asm` and `stage8/stage8.asm` were only read, and no frozen test was opened.

**The proposal is in `stage8/out/probe8d/item17e/`**, untracked. `item17/` to `item17d/` are left as they were. The README maps each point to its routine and lines.
- `loader-8d.asm`: 6,490 lines, **`13d4c3911419b04ff1774286c1bc32788f66d7b0d290e4bb1a9878bf06afe5cd`**.
- `stage8-8d.asm`: **identical to items 17c and 17d**, `5bc49b21…e910`.
- Their diffs against HEAD: loader `e7596261…91cf` (+1,890 −28); the seed's as at item 17c (`3269380d…d56a`, +475 −17).
- **The changed lines for the review:**
  - `loader-17d-to-17e.diff`: 214 lines, +94 −14, `c6746a01…a78d`;
  - `stage8-17d-to-17e.diff`: empty.
- `BOOTX64-8d.EFI`: 73,728 bytes, **`3804cfcac02446b5a062f410ceb8e1a52cdc7ac00cf8b3210ed2ca18d49c45b9`**.
- `callers.txt` (138 lines); `evidence/` with its own `SHA256SUMS`; `SHA256SUMS` over every file in the folder.
- Made by `stage8/out/item17e-8d/mktree17e.py` from the drafts in `stage8/out/probe8d/draft/item17e/`. `bench-disk.py`'s own cut is unchanged: 9,045 bytes of text and 2,114 constants.

**The answers, by point:**
1. **The watchdog (the orchestrator's ruling; the one code change).** Item 17d set the take-back's stretch without a pet (about 1 + 12 s) against a 30 s TCO; the HP resets about 15 s after the last pet (ring 8a's chart, W at most 18.1 s), which left a part's turn about 2 s.
   - **`tb_breath`**, new: the breath of each try of the take-back's waits, `molt_breath.breathe` with `tb_wait` set while the pet runs, so the pet skips only the three port-register conditions. `hr_wait` is renamed `tb_wait`.
   - **`gate_stop`** (CR and FR), **`port_reset`** (DET 3; BSY, DRQ and ERR; its three stops are `gate_stop`) and **`hba_restore`**'s HR wait breathe through it. The COMRESET's 2 ms does not.
   - **`tb_open`**, new: the take-back's reopen, `ahci_port_open`'s writes in its order with breathing waits. `ahci_port_open`, `ahci_port_stop`, `ahci_cmd` and `pit_wait` lie in the span the bench cuts, so they are unchanged; `ahci_port_open` still opens the ports at boot and after `germos disk reset`. `germos disk reset` shares `port_reset`, so its waits now breathe too.
   - **The longest stretch without a pet, from the constants:** inside the take-back, `PET_MS` plus one try (about 1.0 s), or across the COMRESET about 1.002 s; after it, the next old-driver command's idle wait (at most 0.5 s, unchanged in the bench's span) makes about 1.5 s; across the part's own turn, about 1.5 s plus the turn. **On the HP that leaves a part's turn about 13.5 s** before the TCO resets.
   - **Shown in the twin** (`longprobe17e.py`): a private loader copy forces the boot's first take-back to reset and holds each of its waits just under its limit (55,200 held tries). This proposal's took 11,127,236 µs with **11 pets, the longest interval between pets 1,000,195 µs**. Item 17d's took 11,114,595 µs with **0 pets, the longest interval 11,149,960 µs**. Both boots: the forced reset's `disagree 7 2048 failed` and `demoted … failed`, `S8: healthy 7`, nothing changed outside the notes.
2. **"Last updated"** now begins with this run and item 17d's.
3. **Item 21's note** asks sitting 1 also for PxSSTS (DET and IPM) read after a turn, since §10.3.1 lets a low-power link read DET other than 3 on some controllers.
4. **The cost of ALPE/ASP (named, no code, by the ruling).** A part that sets them keeps its turns, and every later command of the boot may pay a wake: up to 10 µs from Partial, up to 10 ms from Slumber. At most, by reading: about 1.3 s more a sweep chunk turn (about 133 commands), up to about 23 minutes more a sweep, about 1.3 s more an `fp_step` turn, and a longest poll gap of about 3.4 s (3 × that is about 10.2 s, just over L's 10 s floor). The first turn's handover comes before any part turn, and each command's poll still breathes.
5. **Item 17c's "0.22 s fp_step, 2.1 to 2.3 s"** in its record now carries "(corrected at item 17d: …)". The plan was not edited.
6. **The port is closed:** "the port disk_select chooses", as the note says; port 0 on every HP boot on record.
7. **DevSleep reworded:** the HBA does leave DevSleep on a PxCI write once MDAT has passed (§5.3.4.6); the old driver never sets up or reads PxDEVSLP, so that timing is not its own. Resetting on IPM 8 stays.

**Shown privately, never proposed.** Every output is in the proposal's `evidence/`.
- **The IPM probes, again** (`ipmprobe17e.py`), 0 of 3 not as expected: IPM 2 and 6, no finding and no reset, `S8: healthy 7`; IPM 8, the first take-back resets, `disagree 7 2048 failed`, `demoted … failed`, healthy; nothing changed outside the notes in any.
- **The jam, again** (`jamprobe17e.py`), with 0 problems, as at items 17 to 17d: `takeback force 1 tfd 00000441`, `reset tfd 00000130`, `disagree 8 2083 failed`, `demoted … failed`, `first pet check after the reset tfd 00000050 … serr 00000000`, `S8: healthy 8`, no pet withheld. Its pet hook now sits after the `tb_wait` test.
- **The bench's cut, unchanged:** `generic 879 bytes` on both disks, the old driver 133 median and 135 worst, disk-good 42/44/792, **`verdict: beats`**.

**The gates, in the scratch tree** (`stage8/out/item17e-8d/tree/`: `git archive` of `503cf85` with the two files laid over it; item 16c's draft tools for `DISK_8D_DRAFT`; run one at a time by `run17e.py`):
- `./stage8/test-8d.sh 1`: `8d test 1: FAIL (1 s)`, `8d gate: FAIL (1 of tests 1)`. It is red only for items 22 and 23 and `hp-day.py --help`. With the draft tools: **`8d test 1: PASS (20 s)`**, 134 checks 0 failed, `8d gate: PASS (tests 1) on a draft`.
- `./stage8/test-8c.sh 1`, with the private NASM first on PATH: **`8c test 1: PASS (72 s)`**, `8c gate: PASS (tests 1)`.
- With the draft tools, `./stage8/test-8d.sh 3`: `the twin: as the plan says (1823 s)`, **`8d test 3: PASS (1823 s)`**, `8d gate: PASS (tests 3) on a draft`.
- `./stage8/test-8a.sh`, whole: `PASS test 1` to `PASS test 4`, `--- ./stage7/test-7d.sh: green ---`, **`All automated tests passed.`** (2,677 s).
- No QEMU was left.

**Refusals in this run:** none, from this repo's hooks or from Kiln.
**Disk use:** `stage8/out/item17e-8d/` holds 3.3 GB, mostly the scratch tree's gate scratch and the probe trees; the proposal folder holds 1.3 MB (the README `d4042685…dbda`; `evidence/` 48 files); 531 GB is free. `item17d/` still checks against its own `SHA256SUMS`.
No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17, sixth run, item 17f (15 and 16 December 2026): the narrow review of item 17e answered, the proposal remade. STOP** (plan stop 10 again).

Points 1 to 4 as the orchestrator restated them. Two runs, as germos in the unit, on `88ebb5e`. The first stopped at a refusal by Kiln's rules on a `cd` followed by `../listing` paths, before any gate; the orchestrator ruled it a false refusal (the hook read the paths against the starting folder) and told the second run to use repo-relative paths. The second run needed no listing and ran no such command. **Nothing tracked changed but this file.** `stage8/loader.asm` and `stage8/stage8.asm` were only read, and no frozen test was opened.

**The proposal is in `stage8/out/probe8d/item17f/`**, untracked. `item17/` to `item17e/` are left as they were. The README maps each point to its routine and lines; it was checked against the drafts in `stage8/out/probe8d/draft/item17f/` first (byte for byte).
- `loader-8d.asm`: 6,542 lines, **`b3cf2a5bb16abb04f6b1f7657ed0ecc3382437e501919d6bc314650791d77136`**.
- `stage8-8d.asm`: 13,237 lines, **`99bdc4e4830e62241eb0020aa053b9129c8e994c8c2848d5f26f4d6331500e6e`** (item 17e's plus three constants).
- Their diffs against HEAD: loader `2a15433a…413b` (+1,942 −28); seed `a651c5d1…1b9f` (+478 −17).
- **The changed lines for the review:**
  - `loader-17e-to-17f.diff`: 104 lines, +52 −0, `4d11439e…4339`;
  - `stage8-17e-to-17f.diff`: 12 lines, +3 −0, `e18f8dc3…52c7`.
- `BOOTX64-8d.EFI`: 73,728 bytes, **`a7bc52d2caae8ca5bbd4c07c9b0f58b8ec35b1709a0a854cbab8f68eadcbb6b3`**.
- `callers.txt` (140 lines); `README.md` `76e8b488…c5ca`; `evidence/` (73 files) with its own `SHA256SUMS`; `SHA256SUMS` over every file in the folder.
- Made by `stage8/out/item17f-8d/mktree17f.py`. `bench-disk.py`'s own cut is unchanged: 9,045 bytes of text and 2,114 constants.

**The answers, by point:**
1. **ALPE/ASP written back (the code change).** `disk_handover` first keeps PxCMD's ALPE and ASP as the firmware and disk_select left them (`lpm_kept`, `lpm_on`). The new `lpm_restore`, with CAP.SALP 1, writes them back when a part changed them: one read-modify-write, every other bit as read, ICC 0. `takeback` calls it on every return, reset or not, with the port stopped, before `tb_open`; `disk_port_reset` calls it before `ahci_port_open`. With SALP 0 the bits are reserved and nothing is written.
   - **The longest legitimate poll gap, again:** a part that leaves the bits alone, about 2.4 s as before. The worst part, one that sets them every turn, pays the wakes only on its own 64 commands a chunk turn (0.64 s from Slumber) and at most one wake on the old driver's next command: a first turn of about 1.0 s, a gap of about 3.1 s, 3 × that about 9.2 s. **L stays 10 s, M at most 17.4 s.** Item 17e's figure without the write-back was 3.4 s and 10.2 s. Such a part is demoted by the 3× limit at chunk 7, the 8th counted from 0 (`SLOW_FROM` 7); chunks 0 to 6 are not judged. (Corrected at item 17g: this line said "from chunk 8".)
   - **The HP's charts** (`hpcharts17f.py`): 28 notebook walks with 100 notes or more ran **0.2128 to 0.2218 ms a read**, median 0.2171, the old driver's poll pace. No walk shows the milliseconds a Slumber wake a command would cost, so the firmware does not leave ALPE acting with Slumber that way; Partial (at most 10 µs) or a Slumber exit under about 0.2 ms would look like ALPE off, and sitting 1's PxCMD settles which. If the firmware did leave ALPE acting, the write-back keeps its value and its cost is already inside the measured pace: L and M stand. Only a full 10 ms wake a command (ruled out) would give a first turn near 13.6 s, L near 47 s and M below zero. The item 21 note above now says so.
   - **Shown in the twin** (`alpeprobe17f.py`; CAP.SALP is 0 in QEMU, so one private tree takes it as set), 0 of 4 cases not as expected: a part that sets both bits once, 1 write of 1,062 take-backs (`0c000006` → `00000006`, ST 0, CR 0, ICC 0); every turn, 1,062 writes; good, 0 writes; with SALP 0, 0 writes and the bits left set. `S8: healthy 7` and nothing changed outside the notes in all four.
2. **`germos disk reset`** shares `hba_restore` and `port_reset`, so its HR, stop, DET and BSY waits skip the pet's port checks too; its longest stretch without a pet falls from about 12 s to about 3 s (`PET_MS`, `ahci_port_open`'s 1.5 s, the next read's 0.5 s idle wait). Sitting 1 runs this reset once (plan-8d.md:62-64). Named as a limit.
3. **"About 15 s" is an inference:** ring 8a's chart bounds W from above only (W ≤ 18.1 s, H:6139); 15 s is the TCO's first count, 25 ticks of 0.6 s. **A part's turn has about 13 s on the HP** (was "about 13.5 s"; item 17e's record and Next action above keep their words).
4. **Named as a limit:** no take-back check sees settings a part changes inside the disk by ATA command, for example DIPM or a standby timer.

**Shown privately, never proposed.** Every output is in the proposal's `evidence/`.
- **The long take-back, again** (`longprobe17f.py`), 0 of 1 not as expected: held 11,120,990 µs, **11 pets, the longest interval 1,000,179 µs**; `disagree 7 2048 failed`, `demoted … failed`, `S8: healthy 7`.
- **The IPM probes, again** (`ipmprobe17f.py`), 0 of 3 not as expected: IPM 2 and 6, no finding and no reset; IPM 8, the first take-back resets; `S8: healthy 7` and nothing changed outside the notes in each.
- **The jam, again** (`jamprobe17f.py`), with 0 problems, the same lines as at items 17 to 17e: `takeback force 1 tfd 00000441`, `reset tfd 00000130`, `disagree 8 2083 failed`, `demoted … failed`, `first pet check after the reset tfd 00000050 … serr 00000000`, `S8: healthy 8`, no pet withheld.
- **The bench's cut, unchanged:** `generic 879 bytes` on both disks, the old driver 133 median and 135 worst, disk-good 42/44/792, **`verdict: beats`**.

**The gates, in the scratch tree** (`stage8/out/item17f-8d/tree/`: `git archive` of `88ebb5e` with the two files laid over it; item 16c's draft tools for `DISK_8D_DRAFT`; run one at a time by `chain17f.py` and `run17f.py`):
- `./stage8/test-8d.sh 1`: `8d test 1: FAIL (2 s)`, `8d gate: FAIL (1 of tests 1)`. It is red only for items 22 and 23 and `hp-day.py --help`. With the draft tools: **`8d test 1: PASS (20 s)`**, 134 checks 0 failed, `8d gate: PASS (tests 1) on a draft`.
- `./stage8/test-8c.sh 1`, with the private NASM first on PATH: **`8c test 1: PASS (72 s)`**, `8c gate: PASS (tests 1)`.
- With the draft tools, `./stage8/test-8d.sh 3`: `the twin: as the plan says (1823 s)`, **`8d test 3: PASS (1823 s)`**, `8d gate: PASS (tests 3) on a draft`.
- `./stage8/test-8a.sh`, whole: `PASS test 1` to `PASS test 4`, `--- ./stage7/test-7d.sh: green ---`, **`All automated tests passed.`** (2,679 s).
- No QEMU was left.

**Refusals in this run:** none, from this repo's hooks or from Kiln. The first run's, word for word, is in the orchestrator's prompt for this run; it ended that run before any gate.
**Disk use:** `stage8/out/item17f-8d/` holds 3.5 GB, mostly the scratch tree's gate scratch and the probe trees; the proposal folder holds 1.4 MB; 530 GB is free.
No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17, seventh run, item 17g (16 December 2026): wording only. The narrow review of item 17f answered. STOP** (plan stop 10 again).

The review came back CONCERNS. It found the code correct and safe as written, and its points were about item 17f's README and this file. One run, as germos in the unit, on `e7e7a7d`. **The code did not change.** Nothing was rebuilt, and no gate or probe was run again: item 17f's evidence stands. `stage8/loader.asm` and `stage8/stage8.asm` were not written, and no frozen test was opened.

**The proposal is in `stage8/out/probe8d/item17g/`**, untracked: item 17f's folder copied whole (`cp -a`), with only `README.md` (`127d53a4a292116b98468282c97882d9556bd954f513a49b6dd9c63cd6d496bb`) and `SHA256SUMS` (`f3f43a18…2894`, remade by `stage8/out/item17g-8d/sums17g.py`) changed. `diff -rq` against `item17f/` names those two files and nothing else. `item17f/` is left as it was (its README still `76e8b488…c5ca`). The three sums, checked at the start and the end of the run, are item 17f's:
- `loader-8d.asm` **`b3cf2a5bb16abb04f6b1f7657ed0ecc3382437e501919d6bc314650791d77136`**;
- `stage8-8d.asm` **`99bdc4e4830e62241eb0020aa053b9129c8e994c8c2848d5f26f4d6331500e6e`**;
- `BOOTX64-8d.EFI` **`a7bc52d2caae8ca5bbd4c07c9b0f58b8ec35b1709a0a854cbab8f68eadcbb6b3`**.

**The answers, by point** (in the README; L and S are the proposal's lines):
1. **Settings inside the disk (point 4, rewritten).** The 3× limit (L:6206-6218) compares the part's side with the old driver's, so a cost that lands on the old driver after the take-back makes the part look faster, never `slow`. DIPM outlives the take-back: PxSCTL.IPM is kept as read, by the reset too (L:5456-5465), and Slumber is accepted. So it could bring item 17e's point 1 back through the device. The worst place is the live health mark's one-turn `fp_check` (about 1,200 reads, S:10873-10875): near 12 s, a false silence stop at L = 10 s, which is the safe direction. A spin-up past the old driver's limit (`VQ_POLL_TRIES` × 200 µs, about 5 s, S:154) is "ERR: disk timeout" and a halt (L:1602-1604, 911-913), not time. Such settings may outlive the boot: CF9 0x06 first keeps the disk powered (S:11286-11288), and standby timers survive COMRESET by default in drive manuals; not known for the HP's disk. **L = 10 s and M at most 17.4 s hold only for parts that leave DIPM, IPM and the standby timer alone;** the item 21 note above says so.
2. **The fp_step turn, added.** In shadow, each of its 64 sectors is a `gate_shadow_read`: 1 old-driver read, a single-command part turn and its take-back, then `turn_checks`' 5 old-driver reads. That is 384 old-driver reads, about 82 ms, and about 0.1 s with the part's commands and take-backs. Each take-back can leave one wake for the old driver's next command: up to 64 wakes, about 0.64 s, a turn of about 0.75 to 0.8 s, under 1.0 s, **so 3.1 s stands for the old driver's share.** A part that sets the bits on every turn is demoted at chunk 7, before the sweep ends and fp_step runs. **Found while checking, and named as a limit:** if a part sets the bits only on single-command turns, the 3× limit never sees it, and its own 64 commands can pay a wake each too. The fp_step turn is then about 1.4 s, the gap about 3.5 s, three times that about 10.4 s, just over L's floor: a false silence stop, the safe direction.
3. **What the runs cover.** Test 3's only `germos disk reset` is sitting 1's, with no disk part (`t8d-3-draft.out:19`). There `lpm_restore` returns at once (L:5370-5371) and the pet reads no port register (L:4632-4633), so only the ~3 s stretch without a pet matters. `disk_port_reset`'s `lpm_restore` after a handover is shown by reading the code, not by a run.
4. **Off by one.** `SLOW_FROM` is 7 (S:709), and `.limit` judges from chunk index 7 (L:6207-6211). The README's two places and this file's item 17f line now say chunk 7, with chunks 0 to 6 not judged. The other "chunk 8" lines in this file are left as written. They are measurement records: item 2's counts chunks from 1 (its chunk 1 is the PCI scan), so its "chunk 8" is the 8th chunk, and item 8's ratios "from chunk 8" are what was measured, not where the limit starts.
5. **CLO:** no change, as ruled. The README says `lpm_restore` writes CLO back as read, as every other PxCMD read-modify-write in the file does, which is harmless with the port stopped.

**Also corrected:** item 17f's Next action gave `stage8-8d.asm` as `99bdc4e4…aa6e`, which is the end of HEAD's loader sum. It now reads `…0e6e`.

**Gates:** none run, by the order: the code is unchanged. The checks run were the three sums at the start and the end, `sums17g.py`, and `diff -rq` against `item17f/`.
**Refusals in this run:** none, from this repo's hooks or from Kiln.
No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

**Item 17, the take-gap measurement (16 December 2026): a measurement only, for the owner's decision. No code and no proposal changed.** It was ordered after item 17g's narrow review (CONCERNS): in shadow every `molt` word runs `molt_scan`, one gated read a note, in one main-loop turn. One run, as germos in the unit, on `c950ec3`. Item 17g's three sums were checked first (`b3cf2a5b…7136`, `99bdc4e4…0e6e`, `a7bc52d2…b6b3`). `stage8/loader.asm`, `stage8/stage8.asm` and the proposal folders were only read.

**The results are in `stage8/out/probe8d/take-gap/`**, untracked: `README.md` (`256bcb01…678a`), the scripts, the outputs, the serial logs and `SHA256SUMS` (`e0dd11a4…c587`).
- **The trees:**
  - `tree`, item 17g's build, byte for byte `a7bc52d2…b6b3`;
  - `ptree`, a private TSC probe (`d44e56d4…5262`), never proposed, with its diffs in `probe-diffs/`.
- **The boots:** one boot per build and mode, in the twin, at 1,193 notes. `disk` is the draft good part (`disk-good.bin`) in shadow; `nodisk` is the old driver only.
- **The poller** plays the draft hp-day.py's rhythm: ask, then pump 2 s. It sends `germos molt`, then `germos molt take disk` after `S8: healthy`, then `germos restart`.
- 0 problems in all four runs. Plain and probe agree to within 5 ms.

**Measured, twin:**
1. **The take's turn is 1.4865 s** (`molt_scan` 1.4852 s over 1,190 gated reads; `count_point` 0.5 ms). `germos molt` takes 1.486 s.
   - The gap between answered `count` polls across the take is **5.670 s**. Between any answers (the last count to `order: done`) it is **3.602 s**.
   - Elsewhere: the first turn is 0.261 s, the `fp_step` turns at most 0.080 s, and the longest count gap before the words 2.08 to 2.13 s.
2. **With no disk part, the take's walk is 0.243 s** (0.204 ms a read). The count gap across it is 4.423 s, and between any answers 2.358 s.
3. **The other walks:**
   - the restart's `fp_check` takes 1.499 s (probe), or 1.507 s from serial stamps with no code change. It is outside L, because hp-day.py clears `armed` at `order: restart`.
   - `journal_scan2` (`! trial 2`) takes 1.481 s.
   - `journal_scan` was not timed: `! trial` is refused before its walk on a live-i8042 boot.
   - `home_launch` was not timed: there is no app in the planted home. By reading, it costs about 1.25 ms a sector, at most about 2.6 s.
4. **Shares (probe; the existing counters give only `dk_reads`, +1,190, not times):** for the take, the old driver takes 1.455 s (98%) and the part 0.029 s, of which the take-back is 0.009 s. That is six old-driver reads at 0.204 ms and 0.025 ms of part per gated read.

**On the HP (reasoned):**
- The take's turn would be about 1.55 to 1.95 s. The part's HP share is unknown.
- Between any answers the gap would be about 3.6 to 4.0 s. The draft's count-only window would be about 5.6 to 6.0 s.

**The options** (M = 27.4 − L):

| Option | Between any answers | The draft's count-only clock |
|---|---|---|
| a. Spread the walk | 2.4 s, L 10, M 17.4, only if hp-day.py polls during the take; else L 10.9 to 12, M 15.4 to 16.5 | L 17 to 18, M 9.4 to 10.5 |
| b. Old driver only | 2.4 s, L 10, M 17.4 | 4.3 to 4.4 s, L 13.0 to 13.3, M 14.1 to 14.4 |
| c. Lift L across the take | 2.4 s, L 10, M 17.4 | 2.4 s, L 10, M 17.4 |
| d. L = 3 × the gap | L 10.9 to 12, M 15.4 to 16.5 | L 17 to 18, M 9.4 to 10.5 |

**Gates:** none run, by the order: a measurement only, with no code changed. The checks run were item 17g's three sums at the start and the end, and the plain tree's build against `a7bc52d2…b6b3`.
**Refusals in this run:** none, from this repo's hooks or from Kiln.
**Disk use:** `stage8/out/take-gap-8d/` holds the two scratch trees; the results folder is small.
No real call was made, and nothing was written to a record. The HP, the serial port, broker/probe.py and 9995 were never used.

## Next action

**Ring 8d item 17, the take-gap measurement, is DONE (16 December 2026): for the owner's decision in the morning, in `stage8/out/probe8d/take-gap/README.md`. No code or proposal changed.** The record is above.
- **For the owner and the orchestrator:**
  - The take's walk is 1.49 s in the twin and about 1.55 to 1.95 s on the HP, 98% of it the old driver's six reads per gated read.
  - **The draft hp-day.py's silence clock counts only `order: count`.** It sends the take between two 2 s pumps, so the window its clock times across any word is about 4.1 s plus the word's turn: 4.42 s even with no disk part (measured). Under that clock, M falls under 15 s (item 3's stop) for options a, b and d; only c keeps L 10 s and M 17.4 s.
  - If any `order:` answer counted, b and c give L 10 s and M 17.4 s, and d gives L 10.9 to 12 s and M 15.4 to 16.5 s. Whether item 21's hp-day.py should count them is the orchestrator's question.
  - Options a, b and c cover the take only. The owner's own `! trial`, `! trial 2` and `! molt` words walk the same way (count gaps of up to about 4 s on the HP).
- Item 17g's stops still stand: its review, the owner's word, the orchestrator's apply, then item 18.

Earlier — **Ring 8d item 17, seventh run (item 17g), was DONE (16 December 2026): wording only, the narrow review of item 17f answered in `stage8/out/probe8d/item17g/`. STOP** (plan stop 10):
1. A review of the changed wording: `README.md` (`127d53a4…96bb`) against `../item17f/README.md`, and this file's item 17g record and item 21 note. The code, the diffs, `callers.txt` and `evidence/` are item 17f's.
2. The owner's word on the reviewed diff.
3. The orchestrator applies `loader-8d.asm` (`b3cf2a5b…7136`) and `stage8-8d.asm` (`99bdc4e4…0e6e`) in one commit. The build should be `a7bc52d2…b6b3`.
4. Item 18 runs the build, ring 8c's whole gate and test 3(f).

The record is above.
- **For the orchestrator and the reviewer:**
  - L = 10 s and M at most 17.4 s are now stated as holding only for parts that leave DIPM, IPM and the standby timer alone. Outside that, the failure is a false silence stop (safe), or a halt for a spin-up past about 5 s.
  - New named limit: a part that sets ALPE and ASP only on single-command turns escapes the 3× limit. It could make the fp_step turn about 1.4 s and the gap about 3.5 s (× 3 ≈ 10.4 s, just over L), a false silence stop. The code is unchanged; whether this wants code is for the review.

Earlier — **Ring 8d item 17, sixth run (item 17f), was DONE (16 December 2026): the narrow review of item 17e answered and the proposal remade in `stage8/out/probe8d/item17f/`. STOP** (plan stop 10):
1. A review of the changed lines: `README.md`, `loader-17e-to-17f.diff` (`4d11439e…4339`), `stage8-17e-to-17f.diff` (`e18f8dc3…52c7`), `callers.txt` and `evidence/`.
2. The owner's word on the reviewed diff.
3. The orchestrator applies `loader-8d.asm` (`b3cf2a5b…7136`) and `stage8-8d.asm` (`99bdc4e4…0e6e`; corrected at item 17g, this line said `…aa6e`, the end of HEAD's loader sum) in one commit. The build should be `a7bc52d2…b6b3`.
4. Item 18 runs the build, ring 8c's whole gate and test 3(f).

The record is above.
- **In the scratch tree:**
  - test 1 `PASS` on a draft;
  - **`8d test 3: PASS (1823 s)`** on a draft;
  - ring 8a's whole gate `All automated tests passed.`;
  - `8c test 1: PASS (72 s)`;
  - the bench's pins stand: 879 bytes, 133 and 135, `beats`.
- **For the orchestrator and the reviewer:**
  - Every take-back and `germos disk reset` write PxCMD's ALPE and ASP back to the handover's values under CAP.SALP, with the port stopped and ICC 0. The twin has SALP 0, so the write is shown only through a private build that takes SALP as set.
  - A part that sets them pays its own wakes: the worst poll gap about 3.1 s, L 10 s, M at most 17.4 s. The HP's charts show no Slumber wake a command at boot; sitting 1's PxCMD record settles Partial.
  - `germos disk reset` skips the pet's port checks in its waits and runs about 3 s at most without a pet; a part's turn has about 13 s on the HP, against an inferred 15 s.

Earlier — **Ring 8d item 17, fifth run, was DONE (15 December 2026): the narrow review of item 17d answered and the proposal remade in `stage8/out/probe8d/item17e/`. STOP** (plan stop 10):
1. A review of the changed lines: `README.md`, `loader-17d-to-17e.diff` (`c6746a01…a78d`; the seed's diff is empty), `callers.txt` and `evidence/`.
2. The owner's word on the reviewed diff.
3. The orchestrator applies `loader-8d.asm` (`13d4c391…e5cd`) and `stage8-8d.asm` (`5bc49b21…e910`, unchanged since item 17c) in one commit. The build should be `3804cfca…45b9`.
4. Item 18 runs the build, ring 8c's whole gate and test 3(f).

The record is above.
- **In the scratch tree:**
  - test 1 `PASS` on a draft;
  - **`8d test 3: PASS (1823 s)`** on a draft;
  - ring 8a's whole gate `All automated tests passed.`;
  - `8c test 1: PASS (72 s)`;
  - the bench's pins stand: 879 bytes, 133 and 135, `beats`.
- **For the orchestrator and the reviewer:**
  - Every bounded wait of the take-back now pets, skipping only the port-register checks; the longest stretch without a pet is about 1.5 s plus the part's turn, so a part's turn has about 13.5 s on the HP. Shown in the twin by a held 11.1 s take-back: 11 pets, longest interval 1.000 s (item 17d's: 0 pets, 11.15 s).
  - The reopen is a new routine, `tb_open`, because `ahci_port_open` lies in the bench's span. `germos disk reset` shares `port_reset`, so its waits breathe too; its reopen is still `ahci_port_open`.
  - A part that sets ALPE/ASP may cost every later command a wake (up to 10 ms from Slumber): a sweep up to about 23 minutes longer and a poll gap near 3.4 s at worst (3 × is just over L's 10 s floor). Named, no code, by the ruling; sitting 1's record shows whether the HP's firmware leaves them on.

Earlier — **Ring 8d item 17, fourth run, was DONE (15 December 2026): the review of item 17c answered and the proposal remade in `stage8/out/probe8d/item17d/`. STOP** (plan stop 10):
1. A review of the changed lines: `README.md`, `loader-17c-to-17d.diff` (`2461c222…2122`; the seed's diff is empty), `callers.txt` and `evidence/`.
2. The owner's word on the reviewed diff.
3. The orchestrator applies `loader-8d.asm` (`5e839190…d632`) and `stage8-8d.asm` (`5bc49b21…e910`, unchanged since item 17c) in one commit. The build should be `6ebf9252…c9c2`.
4. Item 18 runs the build, ring 8c's whole gate and test 3(f).

The record is above.
- **In the scratch tree:**
  - test 1 `PASS` on a draft;
  - **`8d test 3: PASS (1824 s)`** on a draft;
  - ring 8a's whole gate `All automated tests passed.`;
  - `8c test 1: PASS (71 s)`;
  - the bench's pins stand: 879 bytes, 133 and 135, `beats`.
- **For the orchestrator and the reviewer:**
  - The take-back accepts IPM 1, 2 and 6 with DET 3, by the ruling; DevSleep and any other value reset. The twin shows these only through private builds.
  - The HP's first turn is about 0.3 s, and the longest poll gap about 2.4 s. L stays 10 s, and M stays at most 17.4 s.
  - The longest stretch without a pet in the take-back is about 12 s, plus the part's own turn and up to 1 s before it. (Corrected at item 17e: set against the HP's reset about 15 s after the last pet, not 30 s; item 17e makes the take-back pet.)
  - **The port in the item 21 note:** the ruling said port 1, but the HP's disk is on port 0 by every record. Please confirm. (Closed at item 17e: the ruling named no port; "the port disk_select chooses" is right.)
  - disk_select's SUD-without-stop is recorded for a later ring.

Earlier — **Ring 8d item 17, third run, was DONE (15 December 2026): the fresh review's points A to G answered and the proposal remade in `stage8/out/probe8d/item17c/`. STOP** (plan stop 10):
1. A review of the changed lines: `README.md`, `loader-17b-to-17c.diff` (`acfa7289…414b`), `stage8-17b-to-17c.diff` (`7ed01983…9616`), `callers.txt` and `evidence/`.
2. The owner's word on the reviewed diff.
3. The orchestrator applies `loader-8d.asm` (`a59a81f2…4486`) and `stage8-8d.asm` (`5bc49b21…e910`) in one commit. The build should be `cb24739b…cbaf`.
4. Item 18 runs the build, ring 8c's whole gate and test 3(f).

The record is above.
- **In the scratch tree:** test 1 `PASS` on a draft; **`8d test 3: PASS (1823 s)`** on a draft; ring 8a's whole gate `All automated tests passed.`; `8c test 1: PASS (71 s)`. The bench's pins stand: 879 bytes, 133 and 135, `beats`.
- **For the orchestrator and the reviewer:**
  - **The twin cannot run C's AE write or G's HR wait.** The twin kept AE set after a part cleared it, and an HBA reset a part started had ended before the take-back looked.
  - B's SUD write runs in the twin only under an instrumented loader that takes CAP.SSS as set. There it wrote SUD with ST and CR both 0.
  - These three branches are proven only by reading.
  - A GHC.HR that never clears reuses PARTS.md's `ERR: disk port reset failed`, so no new line.
  - IPM not 1 now forces a reset after every turn. If the HP's link idles in a low power state between turns, each turn would reset and the part would be demoted `failed`. The old driver sets no ALPE, and drives usually ship with DIPM off, so this is not expected. That is safe, but the sitting would show it. (Superseded at item 17d by the orchestrator's ruling: IPM 2 and 6 are accepted.)

Earlier — **Ring 8d item 17, second run, was DONE (15 December 2026): the reviewer's findings answered and the proposal remade in `stage8/out/probe8d/item17b/`. STOP** (plan stop 10):
1. A fresh review of the changed lines: `README.md`, `loader-17-to-17b.diff` `9be103ea…7e52`, `stage8-17-to-17b.diff` `c709b3ea…4551`, `callers.txt`.
2. The owner's word on the reviewed diff.
3. The orchestrator applies `loader-8d.asm` (`16fc490c…bf72`) and `stage8-8d.asm` (`5b827668…20af`) in one commit.
4. Item 18 runs the build, ring 8c's whole gate and test 3(f).

The record is above.
- **In the scratch tree:** test 1 `PASS` on a draft; **`8d test 3: PASS (1823 s)`** on a draft; ring 8a's whole gate `All automated tests passed.`; `8c test 1: PASS (71 s)`. The bench pins stand: 879 bytes, 133 and 135, `beats`.
- **For the orchestrator and the reviewer:**
  - The build is now 73,728 bytes, one page more.
  - `live_redo` keeps the fingerprint following the caller's own write, which is deliberate and not a repair.
  - The spread pass runs from the mark's time, so the healthy note comes about 1.6 s (twin) to 4.2 s (HP) after it.
  - Item 21 should take L from these gaps (2.088 s in the twin).

Earlier — **Ring 8d item 17 was DONE (11 December 2026): the loader opening proposed, in `stage8/out/probe8d/item17/`. STOP** (plan stop 10): the reviewer reads it at disassembly level (`README.md`, `loader-8d.diff` `a2f4f721…58f6`, `stage8-8d.diff` `bb072693…52d`, `callers.txt`); then the owner's word on the reviewed diff; then the orchestrator applies `loader-8d.asm` (`61ddf0ae…dac4`) and `stage8-8d.asm` (`4d7b50e3…7e20`) in one commit, and item 18 runs the build, ring 8c's whole gate and test 3(f). The record is above.
- **In the scratch tree:** `8d test 3: PASS (1824 s)` on a draft (tools only; the boots ran the proposal's own build), ring 8a's whole gate `All automated tests passed.`, `8c test 1: PASS (72 s)`, test 1 red only for items 19 to 23 (`PASS` on a draft). The bench's pins stand: 879 bytes, 133 and 135.
- **For the orchestrator and the reviewer:** the take-back now also resets on PxTFD.ERR or PxIS.TFES, and `port_reset` waits for ERR clear (stricter than the plan's list; it closes the jam point for any part). **The shadow fingerprint check at the HP's note count (1.6 s in the twin, 1.55 to 4.2 s on the HP, estimated) fits under L = 10 s with 3.7 to 6.4 s to spare, but the plan's 3 × rule would raise L to 11 to 19 s and lower M to 8.4 to 16.4 s**: keep it and let item 21 state L, or spread the check over turns (a change to M1's wording), before item 21.

Earlier — **Ring 8d item 16, third run, was DONE (11 December 2026): the orchestrator's rulings "A, confirmed", F and G carried out, the freeze proposal re-made. STOP** (plan stop 9): the reviewer reads `stage8/out/probe8d/freeze/freeze-8d.md` (**`810b7d4e589a8627d6a57fc146c672336bbc05f1830e09c02243db33c4cb1c26`**; v1 and v2 beside it) with the plan; the owner's hand applies the three openings (its section 5: PARTS.md's section is now `07066059…f586`, PARTS.md after it `667af4e0…2d57`; WITNESS.md and W4 unchanged); then the orchestrator applies the `PROTECTED` lines and the 985 payload rows (unchanged), adds the 48 paths to Kiln's `germos-frozen.txt`, and commits. The record is above.
- **For the orchestrator and the reviewer:** ruling F's case caught item 15's draft formatting (`--prepare`) and flashing the live USB when it is the only removable disk; item 16b's one-line `/cdrom` guard passes it. The item 17 draft needed no change for ruling G, and test 3 passed again on it (`8d gate: PASS (tests 3) on a draft`). Only `checkhp8d.py` changed among the 48 (`80778dae…473c`).

Earlier — **Ring 8d item 16, second run, was DONE (11 December 2026): the orchestrator's rulings A to E carried out, the freeze proposal re-made. STOP** (plan stop 9): the reviewer reads `stage8/out/probe8d/freeze/freeze-8d.md` (**`dc47120916ab7dc356912524d2bda556abe96ee81c6497dab47c1b5cf31be15d`**) with the plan; the owner's hand applies the three openings (its section 5: PARTS.md's section is now `9b75aa98…6a48`, PARTS.md after it `7d835f22…1539`); then the orchestrator applies the `PROTECTED` lines and the 985 payload rows (unchanged), adds the 48 paths to Kiln's `germos-frozen.txt`, and commits. The record is above.
- **For the orchestrator and the reviewer:** ruling E found that item 15's draft `hp-copy.sh` copied with nothing at `/cdrom` (`--opening`, `--closing`): items 22 and 23 must refuse on purpose (draft `item16b` shows one line that does). Ruling C's demonstration needed a full-history clone: test 3's (f) and (g) archive seed 3's commit.

Earlier — **Ring 8d item 16 (first run) was DONE (11 December 2026): the freeze proposal.** The reviewer read `stage8/out/probe8d/freeze/freeze-8d.md` (`99ebc919…1487`, now in `v1/`) and gave CONCERNS, answered by the orchestrator's rulings at item 16. The record is above.
- **Rulings A and B are carried out:** the wait opens at the first PxCI load after the issue (the old driver now 133 and 135, disk-good 42 and 44, still `beats`; the size margin unchanged at 922); `copy8d.py` runs under the fake folder and its text is read first. Test 2 and test 4's witness pass on the drafts with the new pins.
- **For the reviewer and the orchestrator:** PARTS.md's rule 8 is reworded for ruling A too (ruling A named only disk.md); the `pty` check is now a whole word; item 15b's fingerprint reads as real reads are not named in the section (a sentence could be added before the owner applies it); and **a hole in the hook, not new**: a `;`, `|` or `&` inside quotes lets `sed -i` or `cp` past the freeze on any frozen file, and `perl -pi` is not covered (freeze-8d.md section 4; the fix is the orchestrator's).
- **After the apply:** test 4's cage should show `3529 payloads: 2553 must be denied, 976 must be allowed, 0 wrong`. The HP-day tools (items 22 and 23) need their own `PROTECTED` lines and rows when they freeze. **Next:** item 17, the loader opening, from the draft in `stage8/out/probe8d/draft/item17/`.

**Before it: ring 8d item 15, both parts (11 December 2026)** (the records above). On the orchestrator's ruling, item 17's seed work is drafted privately (`stage8/out/probe8d/draft/item17/`, with a README). Against it and the other drafts, **test 3 (a) to (g) and the six stops pass whole**. The final `./stage8/test-8d.sh 1 2 3` through `DISK_8D_DRAFT` gave `8d test 1: PASS (18 s)`, `8d test 2: PASS (578 s)`, `8d test 3: PASS (1822 s)`, `8d gate: PASS (tests 1 2 3)`.
- **Five expectations corrected in all** (`stage8/out/item15-8d/corrections.md`). The four of this part:
  - the blame line's 8 hex digits;
  - a note's serial mirror (`serial_of`);
  - the day's wait for the twin's serial socket;
  - an answered poll found at a line's end.
- One draft broker defect fixed for item 19: `--collect`'s disk threshold from disk.md.
- **For the orchestrator and the reviewer before item 16:**
  - the corrections, each against frozen PARTS.md or the checker's own rules;
  - the draft's choice that shadow's fingerprint reads are real reads, without which the twin's shadow boots could never reach disk.md's 3 reads;
  - the README's list for item 17.
- **Not run:** test 4 (its cage waits for the freeze, its pair for a clean commit), and the earlier rings' gates on the draft seed (item 17's scratch-tree runs).
- **Next:** item 16, the freeze proposal (STOP: the reviewer, then the owner's hand for the openings, then the orchestrator applies). Item 17 starts from the draft.

**Before it: the first part of item 15 (11 December 2026): the draft** (the record above). Against private drafts, these passed:
- tests 1 and 2 whole: `8d gate: PASS (tests 1 2)`;
- test 3's six stops, and its (f) and (g) whole on a draft seed with W7 (c)'s refusals;
- test 4's witness: the refusals, `witness: agree disk 1262f4f0fdc56814`, and the three planted parts.

**Not reached:** test 3 (a) to (e), which need item 17's disk slot in the seed. Test 4's cage and pair, and ring 8c's whole gate after them, wait for the freeze and the two commands.
- **One expectation corrected:** test 3 (a)'s gap between answered polls is now judged within a boot only (`poll_gaps`).
- **For the orchestrator and the reviewer:**
  - whether item 16 should freeze test 3 (a) to (e) unrun in the twin, or wait for item 17's scratch-tree run of test 3, which the plan already asks for;
  - item 8's fixture tables, folded into the draft PARTS.md (`stage8/out/item15-8d/fold.diff`), for the proposal;
  - the findings for items 17, 19, 21 and 24 in the record.
- **Next:** item 16, the freeze proposal (STOP: the reviewer, then the owner's hand for the openings, then the orchestrator applies).

**Before it: ring 8d item 14 is DONE (11 December 2026): test 4 of `stage8/test-8d.sh`, the witness, the bodyguard and the regressions, red as the plan says** (the record above). On the real repo, test 4 has four parts:
- the pair: red until the two commands run green on one clean commit;
- the witness: red until item 16 appends the sections, and then until items 19 and 20;
- the cage: red until item 16's freeze, with the payload table itself 0 wrong;
- ring 8c's gate: runs only after the other three pass.

Through item 11's draft sections, the witness is red on molt.py alone (item 19).
- **For the orchestrator and the reviewer:**
  - **Item 26 and the pair.** Plan item 26's "Test 4 again" must run on a committed, clean tree, after `./stage8/test-8d.sh 1 2 3` on that same commit. The pair refuses a dirty tree, so seed 4's line cannot still be uncommitted when test 4 runs, as item 6's note supposed.
  - **Item 16's freeze.** The `PROTECTED` lines must cover the cage's list: the ten new paths and the 38 fixture files. The payload table needs rows naming each of the ten new paths and at least one disk fixture. The HP-day tools join `PROTECTED` at items 22 and 23, and the cage requires each one once it exists.
  - **W4's opening of `checkwitness.py` must keep its `--stub`.** Test 4's regrow uses it as its json backend.
  - **The contract for item 20:** the record's four points, with no `--chart` for the disk.
  - **The 9995 connection:** my port check opened a TCP connection to 127.0.0.1:9995. Nothing was listening, and nothing was sent.
- **Next:** item 15, the draft (private drafts under `out/probe8d/draft/`, run through `DISK_8D_DRAFT`, showing that every clause of tests 1 to 4 can pass).

**Before it: ring 8d item 13 is DONE (11 December 2026): test 3 of `stage8/test-8d.sh`, shadow to live in the twin under W7 (c), red as the plan says** (the record above). On the real repo it stops at PARTS.md's missing ring 8d section (item 16). Through item 11's draft sections, on seed 3, it is red only where later items bring the code:
- hp-day.py's `--slot`/`--sitting` (item 21);
- every fixture's `S8: part disk …` (items 17 and 18);
- the damaged-beside-blank refusal (item 17; seed 3 formats the blank port);
- `dup8d.py` (item 24).

Everything else in (f) passes on seed 3.
- **For the orchestrator and the reviewer:**
  - the contract test 3 fixes for items 17, 18, 21 and 24 (the record's six points): hp-day.py's options, words, exits and stop rule, and dup8d.py's command line;
  - B2 is provable in the twin: TCO1_CNT reads 0 after the firmware and after a watchdog reset, until guest code halts it;
  - the fixture cases start from host-planted notebook states, not guest chains;
  - L is read from hp-day.py's own line, at least 10 s, not pinned.
- **Next:** item 14, test 4 (the witness, the bodyguard and the regressions).

**Before it: ring 8d item 12 is DONE (11 December 2026): test 2 of `stage8/test-8d.sh`, the pipeline mocked on ports 0 and 1, red as the plan says** (the record above): on the real repo it stops at PARTS.md's missing ring 8d section (item 16); through item 11's draft sections it is red on molt.py alone (item 19). For the orchestrator and the reviewer: the contract test 2 fixes for item 19 (the record's list), and its two additions beyond the plan's bullets, the disk brief with `--max-calls` and `--collect` for the disk slot. Next is item 13, test 3.

**Before it: ring 8d item 11 is DONE (11 December 2026): `stage8/test-8d.sh` (executable: the launcher stops), `stage8/checkmolt8d.py`, `stage8/parts8d.py` and `stage8/checkhp8d.py`, every case of test 1, red as the plan says** (the record above). On the real repo test 1 fails only on what later items bring: the two sections (item 16), molt.py's disk refusals (19), hp-day.py's `--sitting` (21), copy8d.py and hp-copy.sh (22) and hp-flash8d.sh (23). Through private drafts, everything else passes, and six mutants of the drafts are each caught.
- **For the orchestrator and the reviewer:** the contract checkhp8d.py's docstring fixes for items 22 and 23; item 6's W2 lines, which test 1 now refuses until item 16 rewords them; and `dd iflag=direct` on the live Ubuntu as a named risk for HP-8d.md (the record's list).
- **Next:** item 12, test 2 (the pipeline, mocked, on ports 0 and 1).

Earlier — **Ring 8d item 10 is DONE (11 December 2026): `stage8/rehearse8d.py`, the disk part's rehearsal**, with its EFI `stage8/rehearse8d.asm` (the record above). On seed 3's stick, with `dd052b56e8cee593` live, on port 1 (the twin's disk) and port 0 (the HP's size, sparse), `disk-good` passes all 12 boots: `rehearsal: PASS 261.3 s`. `disk-hang` fails at `r-sweep1` (and alone on port 0 at `r-sweep0`): its turn on chunk 499 never returns. The part's turns run in a rehearsal EFI on the seed's own disk, between the seed's own boots, with the old driver as referee, because seed 3 has no disk slot before item 17.
- **For the orchestrator and the reviewer:** the rehearsal's shape (the EFI in place of the seed's disk path); the second file for item 16's `PROTECTED` lines; the timings; and the two finding words it adds (the record's list).
- **Next:** item 11, `test-8d.sh`, `checkmolt8d.py`, `parts8d.py` and `checkhp8d.py`. It needs W6, which the owner has given.

Earlier — **Ring 8d item 9 is DONE (10 December 2026): the disk bench** (the record above): `stage8/bench-disk.asm`, `stage8/bench-disk.py` and the plugin `stage8/bench-disk.c`. On disk.md's pinned load, disk-good gives `beats` on both disks, 41 and 43 against the old driver's 120 and 122, at 792 bytes against 879. stray fails the differential on its final image at LBA 40000 alone, its work now repeating with the wait summed over both of its issues. wrong, slow, fast, hang and liar give item 8's fates. A held-out load swapped in through `with_loads` runs as well.
- **For the orchestrator and the reviewer:** the order of the checks (finding 1), and item 5's wait window (finding 2). The three files go into item 16's `PROTECTED` lines with disk.md.
- **Next:** item 10, `rehearse8d.py`.

Earlier — **Ring 8d item 8 is DONE (10 December 2026): the disk slot's fixtures** (the record above). There are nineteen in `stage8/fixtures/disk-*.asm` and `.bin`. Each is shown, by `stage8/out/item8-8d/judge.py` (`judge: PASS, 71 checks`), to do what its name says on item 2's draft bench with disk.md's load, on a shadow sweep, and on live turns in the twin. disk-good polls PxCI tightly, and its sweep side is about 0.05 of the old driver's, inside the 3× limit. zaphang and homefault leave valid data behind the header they zero (B4), and item 6's rules refuse the disks they leave.
- **For the orchestrator and the reviewer:**
  - the jam's design. The twin cannot hold BSY or DRQ, so disk-jam leaves AHCI's task file error state, answers 4, and is freed by the reset that its failure calls. PxTFD.ERR outlives the take-back's stop and open, which matters for the pet (item 17);
  - the corrected fixture table, `stage8/out/item8-8d/fixture-table-8d.md`, for item 16;
  - the 38 new paths (`stage8/fixtures/disk-*.asm` and `.bin`), which item 16's `PROTECTED` lines must list.
- **Next:** item 9, `bench-disk.asm`, `bench-disk.py` and the plugin's source. Its plugin should sum the wait over every issue in a call (disk-stray's two commands).

Earlier — **Ring 8d item 7 is DONE (10 December 2026): the WITNESS.md disk section proposal** (the record above), `stage8/out/item7-8d/witness-8d-section.md`, SHA-256 `84557583…a63a`. It is applied at item 16's freeze. It keeps the frozen grammar, with `<byte>` as the operation index over the twin's and the HP's operations and images. Its block is item 5's draft byte for byte, and runs in a dict of its own. The frozen readers read WITNESS.md with it appended exactly as they read it today: 8c test 1 and test 4's take cases are green in the tree.
- **For the orchestrator and the reviewer:** the four choices in the record, the position rule most of all.
- **Next:** item 8, the fixtures.

Earlier — **Ring 8d item 5 is DONE (10 December 2026): `plans/parts/disk.md`** (the record above). The Identity section holds the marked placeholder `pending: the HP's own request at sitting 1`, filled after sitting 1 as a one-line freeze opening. The test load is pinned at both sizes (`8cafdb92…e179` and `06e625a6…ce31`). The measures follow M2, and the threshold is 3, 3, 3, 0, 3 with 2 candidates and 2 calls. The held-out draft (`stage8/out/item5-8d/heldout_draft.py`, `3e49c5bf…ee66`) went through item 2's draft bench on 100 seeds at the twin's size and 4 at the HP's: 104 boots, all clean.
- **For the orchestrator and the reviewer:** item 6's proposal still names W2's errand at its lines 317-318; the wait window's gap (finding 2), which is the reviewer's to weigh before the freeze; and the size margin, which binds (879 bytes allow 922).
- **Next:** item 7, the WITNESS.md disk section. Its held-out block must be the draft, byte for byte.

Earlier — **Ring 8d item 6 is DONE (10 December 2026): the PARTS.md disk section proposal** (the record above), `stage8/out/item6-8d/parts-8d-section.md`, sha256 `434840e3…f526`. It is applied at item 16's freeze. The frozen readers read PARTS.md with it appended exactly as they read it today, and `i8042`'s answers are unchanged at every step of the HP's charts.
- **For the orchestrator and the reviewer:** the choices the plan does not spell out (the record's list). The one that matters most is the panel rule, which keeps ring 8a's gate green after item 17. W1 is read as: `disagree` for a misread, `readback` for a shadow write; both demote.
- **Next:** item 5 after the owner's errand (W2); item 7 (the WITNESS.md section) needs nothing more.

Earlier — **Ring 8d item 4 STOPS FOR THE ORCHESTRATOR AND THE OWNER (10 December 2026): probe C is done** (the record above). The frozen readers read both draft sections as they read the documents today (8a, 8b and 8c test 1 green in a scratch tree). No frozen checker from ring 7a on conflicts with W7 (c): every blank disk is a fresh all-zero file, no checker plants a trigger, and none of the 224 images the gates left would be refused. W4's unapplied diff is `stage8/out/checkwitness-w4.diff`, with tests 1 to 3 green before and after a draft seed 4; without it, a seed 4 turns 8c's tests 2 and 3 red. The hook gave all 124 new shapes the expected verdict.

**For the owner's word, each with the builder's recommendation:**
1. **W1, a disagreement with no write in shadow:** demote the part (`molt disk demoted <sha16> disagree`). A part that misreads once in shadow is not one to trust live.
2. **W2, the HP's AHCI identity and disk model and size:** an errand on the HP from live Ubuntu (`lspci -nn -s 00:1f.2`, `lsblk -d -b -o NAME,SIZE,MODEL,TRAN,RM,RO`), nothing mounted, no serial number. Item 5 waits for it, and the size must be 488,397,168 sectors (B7).
3. **W3:** does not arise. Item 2 found the work per command repeats exactly, so nothing to rule.
4. **W4, a planned opening of ring 8c's `stage8/checkwitness.py`:** yes, as `stage8/out/checkwitness-w4.diff`. Without it, seed 4's line turns ring 8c's gate red, and it is a no-op until seed 4 exists.
5. **W5, calls per grow and witness:** keep 2 (`--max-calls 2`), as decision 10 says. A candidate that does not assemble on its one call is spent, and "at most 6" stays the owner's to grant.
6. **W6, preparing the copy stick:** a reviewed `hp-copy.sh --prepare` behind the same walls as the copy. A hand-typed format on the HP could erase its disk.
7. **W7, a part that dies after writing damage:** (c), the boot refuses instead of formatting. Item 4 found no frozen checker it would break. A changed or mid-notebook note stays a named risk, covered by the opening copy.
8. **Item 3's margin M** (at most 12.1 s on the HP's own chart, under the plan's 15 s): poll every 2 s in `hp-day.py`, read a whole order line a main-loop turn in the seed, and check fingerprints only at the health mark and before restarts. That brings M to about 17 s, still an upper bound (B6). Otherwise lower the bar to what is reachable, and lean on (c) and the opening copy, which do not depend on M.
9. **Item 2's wait measure:** record the wait but do not judge it (option (a)); judge the work net of the null, the worst work and the size. The wait does not repeat, and judging it would reward the tight polling decision 4 meant to keep out.
10. **Item 3b's stale notes:** make the reuse recipe (B5) zero the whole notebook partition (LBA 2048 to 34815) and the home table, not only sectors 0, 1 and the last 33. Accept a note damaged mid-notebook as a named risk the opening copy covers.
11. **New from item 4: the frozen `parts.py` cannot read five of the disk's note shapes** (`demoted … readback|failed|disagree`, the 6-word `disagree`, the undo to such a demotion). `parts.py --serial`/`--disk` would say DISAGREES and exit 1 on them. Accept that and read disk notes with the new `parts8d.py`, as the plan already has it. No frozen file needs opening for it.
12. **New from item 4: the disk witness's record and verdict lines must use the frozen comparison table's words** (`door`, `events <n>`, `held-out <n>` …, with `<n>` the operation index). One line in another shape makes the whole witness record unreadable to ring 8c's gate and to `hp-day.py`'s take gate, for every slot. Hold item 7 to that rather than open WITNESS.md's block.

**For the orchestrator:** item 26's seed 4 must name a commit whose build differs from seed 3, or SEED.md refuses it (`seed 4 is seed 3's build again`); items 17 and 18 make that so. Kiln's disk guard reads every script named on a command line, so `checkhp8d.py`, `hp-copy.sh` and `hp-flash8d.sh` (which name device paths) may only be runnable by the builder from inside `test-8d.sh`, as `payloads.py` is; settle it before item 11. Scratch-tree gate runs work with `GIT_DIR`, `GIT_WORK_TREE` and `GIT_OPTIONAL_LOCKS=0` (the record above).
- **Next, after the owner's word:** item 5, `plans/parts/disk.md` (it needs W2's errand). Items 6 and 7 need W1 and W7, item 11 needs W6, item 13 needs W7.

Earlier — **Ring 8d item 3b is DONE (10 December 2026): item 3's steps 6 to 9** (the record above), on the orchestrator's ruling that item 3's margin stop goes to the owner with W1 to W7 at item 4's stop. A sparse full-size disk (488,397,168 sectors) was formatted by seed 3, and dd052b56 was taken live through probation 3/3. With the disk on port 0 the twin gave the HP's `S7: disk port 0 488397168 notes 2048 home 34816` and `S8: part i8042 live dd052b56e8cee593`. The disk held 77,824 bytes when it was removed.
- **For the owner with W7 (a finding, measured):** a notebook record cannot tell current from stale. After the reuse recipe of B5 (sectors 0, 1 and the last 33 zeroed), the first boot is formatted and clean. **After one new note, the next boot reads the old life's notes back** (`S7: notebook 5 notes`: the new note, then old notes two to five). So under (c), a damaged note mid-notebook stays a named risk; test 3(f)'s "boots clean" holds for the first boot only; and B5's recipe does not clear old notes, `molt` notes included. NOTEBOOK.md is frozen; any change is the owner's.
- **(c)'s extra reads cost** 0.21 ms (the last sector), 13.4 ms (notebook sectors 1–63) and 1.7 ms (home table sectors 1–8) on the HP. Each runs only on its refusal branch, so a healthy disk's boot pays nothing. A live part's home entry makes the home table non-zero even at `home 0 apps`.
- **Disk use:** about 80 KB for each full-size disk; about 1 GB estimated for ring 8d's gate; 584 GB free. A copy by a tool that does not keep holes would write 250 GB.
- **Next: item 4, probe C** (plan-8d.md, Part 1), then its stop: W1 to W7, the errand, and item 3's margin M.

Earlier — **Ring 8d item 3 STOPS FOR THE OWNER (10 December 2026): probe B, the margin M is under 15 s** (the record above; plan-8d.md, "The stops", 4). Ring 8a's chart gives W + T ≤ 28.4 s from the last pet to `S7: alive` on the HP: the Q77's watchdog resets after about 15 s, not the plan's 30 s. With the gap between pets at 1.0 s and L at least 15.3 s while `hp-day.py` polls every 5 s, M is at most 12.1 s, 10.9 s for a sweep on the HP, and 2.1 s if live write turns run back to back at today's notebook. The deadline is the firmware reading the stick (B6), so the true margin is smaller still.
- **For the owner:** the figure is his. What moves M, measured: faster polling (L's 10 s floor gives at most 17.4 s), the seed reading a whole order a turn, a cheaper fingerprint check after each live write (0.25 s a write today), and a measured W on the Q77.
- **Also for the orchestrator:** item 2's 1 ms disk-good fails the 3× time limit (4.93×), so item 8's canned part must poll faster; the time limit's start at chunk 8 is sound on a quiet host and not load-proof; the HP's sweep is estimated at 16–31 s.
- **Next, after the owner's word:** item 3's steps 6 to 9 (the sparse full-size disk formatted by seed 3 with dd052b56 live, the twin with the disk on port 0, the W7 (c) costs and the note-stale question, disk use per gate), then item 4.

Earlier — **Ring 8d item 2 is DONE (10 December 2026): probe A, the disk counts** (the record above). The plugin's work per command repeats exactly in all 16 boots, quiet and loaded, on ports 0 and 1, at the twin's size and the HP's, so W3 does not arise. Every read, code and final image matched the host model; BSY never showed; the pool use is 1 page of 16.

**Ring 8d item 2 is DONE (10 December 2026): probe A, the disk counts** (the record above). The plugin's work per command repeats exactly in all 16 boots, quiet and loaded, on ports 0 and 1, at the twin's size and the HP's, so W3 does not arise. Every read, code and final image matched the host model; BSY never showed; the pool use is 1 page of 16.
- **For the orchestrator, before item 5:** the wait does not repeat, and a tight poller wins it by three orders of magnitude while gaining nothing on work. So decision 4's "median wait, 5 % margin" would neither repeat nor keep tight polling out. The builder recommends recording the wait and judging only the work, the worst work and the size (option (a) in the record). Changing decision 4 is the owner's word, which could go with W1 to W7 at item 4's stop.
- **Next: item 3, probe B** (plan-8d.md, Part 1). Its stop is the margin M under 15 s.

Earlier — **Ring 8d item 1 is DONE (10 December 2026): the machine on the stock kernel** (the record above). Every tool is present, both NASM 3.02 builds agree on all four seeds, and `8c gate: PASS (tests 1 2 3 4)`, whole and alone, in 7,152 s.
- **For the orchestrator, before item 27:** the CLI's `--effort <level>` exists (low, medium, high, xhigh, max), and `broker/claude_backend.py` does not pass it, so a real call today runs at the CLI's default effort.
- **Next: item 2, probe A, the disk counts** (plan-8d.md, Part 1). Its stop is W3, if nothing repeats exactly.

Earlier — **Ring 8c is CLOSED (30 November 2026, item 17), by the orchestrator's closing word under the owner's ruling of 29 November 2026.** The record is above.
- **STOP: the launcher stops on the three force-added files in `history/`** (and on the commentary added under `stage8/witness-record.md`'s fence; the fence's one line is unchanged).
- **Next: ring 8d's spec, which waits for the owner.** Ring 8d is "the disk" in `stage8/spec.md`'s ring table (the AHCI part live on the HP through ring 8b's pipeline, witnessed).

Earlier — **Ring 8c item 16 is DONE (30 November 2026): test 5, the real witness run — `witness: agree i8042 dd052b56e8cee593`, exit 0, 8.95 min, two real calls** (4 in, 16,399 out, 3,914 cache-read, 15,992 cache-write; the record above). The record's first line: `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-30`.
- **STOP: the launcher stops on `stage8/witness-record.md` and `history/2026-11-30-ring8c-witness.log`.** The orchestrator checks the line against the log.
- **Next: item 17, the closure, after the closing word** (the regrown part and its provenance from `stage8/out/witness/1/tree/germline/molt-35d7499b36033b1b/` into `history/`, kept in place until then).

Earlier — **Ring 8c item 15c is DONE (30 November 2026): the reviewer's second fix-first on 15b** (the record above). Exit 1 of the regrow is a verdict only with the grow's own `verdict: the generic stays` line, and `unwitnessed` only when every candidate asked for was judged. Otherwise it is `no verdict`, the bench's own failure included. `8c gate: PASS` on tests 1, 2 and 3, each alone.
- **Next: item 16, test 5, the real witness run,** as below.

Earlier — **Ring 8c item 15b is DONE (30 November 2026): the reviewer's fix-first** (the record above). A regrow the backend could not serve is now `no verdict`; the README nits and the seed's ancestry check are in. `8c gate: PASS` on tests 1, 2 and 3, each alone.

Earlier — **Ring 8c is GREEN PENDING THE ORACLE (30 November 2026, item 15)** (the record above).
- `./stage8/test-8c.sh`, whole and alone: **`8c gate: PASS (tests 1 2 3 4)`**, 119 min, with `8b gate: PASS (tests 1 2 3 4)` inside it. The log is `stage8/out/item15-gate-8c.log`.
- CLAUDE.md, GATES.md and README are up to ring 8c. The reviewer's info on item 14b (a refused re-send means no *further* take; the HP's log has the truth) is in item 14b's record.
- **STOP: the launcher stops on CLAUDE.md**, then the reviewer's green-pending-the-oracle review (REVIEW.md).
- **Next: item 16, test 5, the real witness run,** after that day's policy check: the brief and `/etc/claude-code/CLAUDE.md` hashed again, then `env -u CLAUDECODE PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py i8042 --model claude-opus-5-5` on a clean tree. Its record line and the force-added log stop the night.

Earlier — **Ring 8c item 14b is DONE (30 November 2026): the reviewer's CONCERNS on item 14, in `stage8/hp-day.py`** (the record above).
- Every send of the take is gated, re-sends included. Another `--witness-record` is refused without `--twin`. A WITNESS.md block that does not load or run gives one plain line, never a traceback.
- `checkwitness.py --cage` and `--take` both exit 0, and `8b gate: PASS (tests 1)`. The scratch twin day `stage8/out/item14b/demo.py` gave `item 14b demo: PASS`: a diverge appended between a `busy` and the re-send stopped the take, and a busy with agree took it on the re-send.
- **STOP: the launcher stops on `stage8/hp-day.py`** again, for the orchestrator's and the reviewer's review.
- **Next: item 15,** as below.

Earlier — **Ring 8c item 14 is DONE (30 November 2026): the take gate in `stage8/hp-day.py`** (the record above).
- `8c gate: PASS (tests 4)` with `8c test 4: PASS (5796 s)` and `8b gate: PASS (tests 1 2 3 4)` inside it; `8c gate: PASS (tests 1 2 3)`.
- **STOP: the launcher stops on `stage8/hp-day.py`** (a watched tool the owner runs on HP days). The orchestrator reviews it with the reviewer. The diff adds 50 lines and removes none: `_witness_block` and `W`, `witness_records`, `take_gate` and its call before the take, the preflight check with `take_refusal` and the conditional `undo_line`, and `--witness-record`.
- **Next: item 15,** the whole gate alone, and the paperwork (CLAUDE.md's gate line, another launcher stop), then green pending the oracle.

Earlier — **Ring 8c item 13 is DONE (30 November 2026): the regrow, the lines, `unwitnessed`, the budget's reach into the grow, and A9** (the record above).
- `8c test 1: PASS (72 s)`, `8c test 2: PASS (576 s)`, `8c test 3: PASS (711 s)`, each run alone and each ending `8c gate: PASS (tests <n>)`. Also `8b gate: PASS (tests 1 2)`.
- **STOP: the launcher stops on `broker/claude_backend.py`** (A9; a tool the owner runs on HP days). The orchestrator reviews it with the reviewer. The diff is 15 lines: `NASM_TIMEOUT_S`, the try/except around `grow_part`'s `nasm`, and `json_shape`'s usage check.
- **Next: item 14,** the take gate in `stage8/hp-day.py`, executing WITNESS.md's block, for test 4's take cases (another watched tool, so another launcher stop).

Earlier — **Ring 8c item 12 is DONE (30 November 2026): `broker/witness.py`** (the record above).
- `8c gate: PASS (tests 1)` with `8c test 1: PASS (72 s)`.
- Test 3 gave `8c test 3: FAIL (510 s)`, as planned. (a)-(d), (g) and (h) pass, and (e) and (f) fail only on the regrow item 13 writes.
- The cage check first: `2544 payloads: 1768 must be denied, 776 must be allowed, 0 wrong`.
- **Next: item 13,** the regrow, the lines, `unwitnessed` and the budget, for tests 1 to 3 green.
- **For the item's review** (the points below): `brewed/` is made before the door, as `brewed_checks`' first line. The witness executes WITNESS.md's block into its own dict and never imports `checkwitness.py`. `WITNESS_RECORD` is resolved against the repo root through `parts.git`. A step's session is killed on any exit from its wait, not only on a timeout.

Earlier — **The ring 8c freeze is APPLIED (30 November 2026, by the orchestrator, ORCHESTRATION.md "Freezing a ring's
tests").** The reviewer (Kiln's, Opus 5.5 max) gave CONCERNS on the first proposal (`154c5bab…`; test 4 lacked a
diverge-with-undo case and an agree-then-seed-form case), taken as amendments A10 and A11 (and the optional door
case (h)); GO on the re-made proposal `stage8/out/probe8c/freeze/freeze-8c.md`, SHA-256
`3f5d0a975e7edc8aafddb41fe62452304fcd89a44069b6c3008c68783a43d2a9`. Frozen, matching the proposal:
`stage8/WITNESS.md` `d4248222…`, `stage8/test-8c.sh` `a8f37800…` (755), `stage8/checkwitness.py` `560903e6…` (644).
The PROTECTED lines and payload rows are the proposal's sections 2 and 3, verbatim. Kiln's watch list
(`scripts/germos-frozen.txt`) has the three files and ring 8b's three history files. The reviewer's two non-blocking
nits, recorded and not changed (both are text only): `checkwitness.py` line 68 labels (h) "A10" where it is A11; and
`test-8c.sh`'s test 4 title lists only three of its five take cases. For item 12's review: the witness must create
`brewed/` before it runs the door (the checker's docstring); hp-day.py executes WITNESS.md's block into its own dict
and never imports broker/witness.py; WITNESS_RECORD is resolved against REPO; the day prints `take_refusal` bare or
after `day: `; the gate needs nasm 3.02 first on PATH. **Next: the builder starts with `python3
stage8/checkwitness.py --cage` (the payload table runs inside it), then item 12.**

**Ring 8c is OPEN (29 November 2026); items 1 to 11 are done, with 2a and 2b. STOPPED after item 11, re-made, for the orchestrator.** **Item 11, re-made (30 November 2026)** applied amendments A10 and A11 to `stage8/checkwitness.py` and `stage8/test-8c.sh`: two more take cases and test 3's case (h). Against item 10's draft, `8c test 3: PASS (711 s)` and the take cases exited 0. **The new proposal is `stage8/out/probe8c/freeze/freeze-8c.md`, SHA-256 `3f5d0a975e7edc8aafddb41fe62452304fcd89a44069b6c3008c68783a43d2a9`**, with the same `PROTECTED` lines and payload rows and a new section 7. **Next: the reviewer reads it, then the orchestrator applies it, adds the three paths to `scripts/germos-frozen.txt`, and commits. Then item 12.** Earlier — **Item 11 (30 November 2026)** wrote the freeze proposal, `stage8/out/probe8c/freeze/freeze-8c.md` (SHA-256 `154c5bab3d8b5a5f0de32bfc3cebbabdae5680e760238adc8b9ff6eec57c3b03`). It freezes `stage8/WITNESS.md`, `stage8/test-8c.sh` and `stage8/checkwitness.py`, with 105 payload rows (68 deny, 37 allow), 0 wrong against a patched copy of the hook. **Next: the reviewer reads it with the plan, then the orchestrator applies it to `protect-tests.py` and `payloads.py`, adds the three paths to Kiln's `scripts/germos-frozen.txt`, and commits. Then item 12,** `broker/witness.py`. Earlier — **Item 10 (30 November 2026)** ran a private draft witness and draft day under `stage8/out/probe8c/draft/item10/`. Against them, `./stage8/test-8c.sh 1 2 3` gave `8c gate: PASS (tests 1 2 3)`, and test 4's take cases (`checkwitness.py --take`) exited 0. It fixed test 1's budget at **70 s** (inside r-live1, about 31 s and 33 s from its ends) and the held-out seed of tests 2 and 3 at **2026112900**. It corrected one expectation before the freeze: (g) rebuilds into `tree/seed/4/`, the folder of the record line it rebuilds. The record above has the details. **Next: item 11, the freeze proposal** (`stage8/out/freeze-8c.md`), which **stops for the orchestrator**. Earlier — item 2b ran on 29–30 November 2026, after the owner installed Kiln's disk guard option A: Stages 0 to 6, nine gates, each green, each within a few seconds of Ubuntu's time (the record above, logs `stage8/out/item2b-*.log`). **Next is still item 10.** Earlier — item 9 wrote test 4 (`checkwitness.py --take` and `--cage`, then ring 8b's whole gate). The take cases run `hp-day.py --twin` against the checker's own replay of the HP's chart of 9 November, on a unix socket under `stage8/out/`. They are started only by the checker's start rule, which refused eight other starts with nothing spawned. The three cases are an empty record, a diverge appended at boot 4, and agree. Test 4 is red as the plan says: the take cases fail only on `hp-day.py`'s missing `--witness-record` (item 14), and the cage only on the freeze not yet applied (item 11). The payload table is 0 wrong. An honest fake day passes every take case, through all 73 replayed orders to probation 3/3. Three planted faults are each caught. **For the reviewer:** the replay serves once each poll that repeats the one before byte for byte (299 orders become 73). `parts.py --serial` reads the replayed day's log exactly as it reads the HP's chart. **Next: item 10,** the draft, which also chooses the held-out seed and the budget. Earlier — item 8 wrote test 3 (`checkwitness.py --planted`), the planted parts (a) to (g). Every expected value comes from the checker's own frozen-bench runs, except (c)'s boot `r-live1`, which is item 3's measured result: `events 32`, `measures 9 10`, `rehearsal r-live1`, `held-out 7999`, `no candidate beats in 2`, `regrow differs held-out 7999`, and `diverge seed …d650 …d651`. Test 3 is red as the plan says: the preparation passes and every case fails only on the missing `broker/witness.py`. The judge passes an honest fake and catches eight planted faults. Tests 1 and 2 are unchanged, and `8b gate: PASS (tests 1)`. **Next: item 9,** test 4: the chart replay, the take cases with the start rule, the cage, and ring 8b's gate. Earlier — item 7 wrote test 2 (`checkwitness.py --agree`) and the stub's text and json answers. The json is item 4's one object, with its 26 keys. The regrow is `fast` in flat-body form from its `.asm`, build `7fa89017dc7bbf72`. Test 2 is red as the plan says: the stub's two forms, the checker's clean stick and the text-form grow through ring 8b's `molt.py` all pass, and the agree run fails only on the missing `broker/witness.py`. Its held-out seed 1 is a placeholder until item 10, like test 1's budget. Test 1 is unchanged, and `8b gate: PASS (tests 1)`. **Next: item 8,** test 3, the planted parts (a) to (g). Earlier — item 6 wrote the gate `stage8/test-8c.sh` (executable) and `stage8/checkwitness.py` with test 1. Test 1 is red as the plan says: the documents part passes, and every refusal case and the budget case fail only on the missing `broker/witness.py`. The budget of 60 s is provisional until item 10's run. **Next: the launcher's stop on `test-8c.sh`'s executable mode, then item 7,** test 2 and the stub's text and json forms. Earlier — item 5 wrote `stage8/WITNESS.md`, with the owner's word on finding 9 (`unwitnessed i8042 regrow differs held-out <byte>`), and `stage8/witness-record.md` as an empty fence. Its block reproduces item 3's draft generator byte for byte, and both A1 corpus hashes. `check.py` passed: 85 checks, 0 problems. `8b gate: PASS (tests 1)`. **Next: the launcher's stop on the new record (A3), then item 6,** `test-8c.sh` (executable, another launcher stop) and `checkwitness.py`, test 1. Earlier — item 4: the backend's json form is in `broker/claude_backend.py` and `broker/molt.py`. The one real call signed in (2 in, 4 out, 1,765 cache-write), the brief and the prompt hash the same as at ring 8b's grow, and `8b gate: PASS (tests 1 2)`. One named deviation: `grow_part` hands each round's usage to `on_round` instead of returning it. **Next: the orchestrator's review of the two HP-day tools item 4 changed (the launcher's stop), then item 5,** `stage8/WITNESS.md` and `stage8/witness-record.md`. Earlier: items 1, 2a and 3. Item 2a: `8b gate: PASS` on Kiln in 86.0 min, against Ubuntu's 85.7 min. Item 2b is deferred until the owner installs the reviewed Kiln guard decision. Item 3: every probe passed its stop condition. The bench is exact, the brewed part agrees with the generic on all 102 swept seeds, and test 3(f) is buildable at a threshold of 8,000. **One finding for the orchestrator and the reviewer before item 6 (3.9):** GNU `timeout` puts QEMU in its own process group, so a group kill misses it, and the witness must kill the whole session (the record above). The owner's word on finding 9 is in (`stage8/plan-8c.md`), so item 5 may follow.

Earlier — **Ring 8b is CLOSED (9 November 2026), by the owner's word after test 5 on the HP.** The part `dd052b56e8cee593` is live on the HP's `i8042` with probation 3/3. The record is under ring 8b's closure section, and the logs and the grown part are in `history/`. **The owner's `git push` is still to do.**

**Next: ring 8c, the witness**, by `stage8/spec.md`, with its short spec at its gate, a fresh session for Cowork and CC, and the policy gate re-checked at its kickoff.

Earlier — **Ring 8b was GREEN PENDING THE ORACLE (9 November 2026). STOPPED after item 19:** the real grow ran once and gave `beats` (the record above). **Cowork reads `stage8/out/grow-8b.log` next.** Nothing is pushed or flashed, and the stick and the HP day have not been touched.

Earlier — **Ring 8t is CLOSED (8 November 2026), by the owner's word: verdict B.** Four sittings on the HP gave `verdict B 77`: sitting 1 on 29 September, and sittings 2–4 with the verdict boot on 8 November. The verdict boot draws the choices row as boxes (`trial2: concluded verdict B default B`). The record is under ring 8t's closure section, and the chart and the photographs are in `history/`.

**Next: ring 8b**, by `stage8/spec.md`, in fresh sessions for Cowork and CC. Its plan is written and approved at the plan gate before any code. **Before its first gate, on Ubuntu 26.10:**
- check or install what the gates need: QEMU, OVMF at `/usr/share/ovmf/OVMF.fd`, OpenBSD netcat, xxd and the `claude` CLI;
- make every `out/` directory: `mkdir -p stage{0..8}/out trials/out`. This is the fresh-clone gotcha;
- run the earlier gates once on this machine before building on them;
- before the HP's day, add again what the Omarchy drive took: the second address `10.0.2.4/24` on the LAN port, under Ubuntu's name for it, and the firewall rule for the HP if a firewall is on (METAL.md step 5, HP-8a.md step 0).

Also carried: the owner's question of 28 September, how much of the HP's days can move off his hands (ring 8a's closure section).

Earlier — **Ring 8t, trial two, OPENED (28 September 2026).** The plan `trials/plan-8t.md` is approved with Cowork's five amendments. **Ring 8t is GREEN PENDING THE ORACLE** (29 September 2026). Items 0–14 are done, one commit each:
- all four automated tests pass on `./trials/test-trial2.sh` (65.8 min, `8t gate: PASS`), with ring 8a's gate — 7d, 7c, 7b and 7a inside it — green on this binary;
- seed 2 is in the record (`c221feca2508f7b6…`, 61,440 bytes, `93d5f85`);
- Stages 0–6 are green on their own binaries;
- no freeze opening.

**Test 5 is Wajira's: four sittings on the HP by `trials/HP-8t.md`, which Cowork reviews first.**
- **Before sitting 1** (Cowork's): `trials/hp-stick.sh` flashes seed 2's stick once, and `trials/hp-chart.service` charts every boot to `trials/out/hp-8t.log`. There is no broker, relay or second address; the Ethernet stays in the switch.
- **Each sitting, three steps:** power on; start it (`! trial 2` for sitting 1, Enter at the offer for 2–4), click to the end and answer `easier? g, b or n`; power off at `saved - power off when you like`.
- **After each step**, Cowork reads the chart with `python3 trials/trials2.py --status trials/out/hp-8t.log`: procedure facts only, no time or score before the verdict.
- **After sitting 4**, one boot shows the default: `trial2: concluded verdict <L> default <L>` and the row in that layout.

His word on each sitting and on the verdict closes the ring. **At the closure:** the chart and the photographs into `history/`, the record here, README, and the owner's `git push`. Then ring 8b as the plan says, one commit each. The session stops at item 10 for the owner's `cat >>` of the GLASS.md section, and at item 14, green pending the oracle.

Earlier — **Ring 8a is CLOSED (28 September 2026), by the owner's word after test 5 on the HP** (the record is under ring 8a's closure section). **Next: ring 8t, trial two**, by `trials/spec-trial2.md` (approved by the owner on 27 September 2026, `beef2da`): the choices-row N-of-1 re-run, every human sitting on the HP with the PS/2 mouse and none in QEMU, in its own sessions for Cowork and CC; then ring 8b. **Before 8t's kickoff, the owner's question of 28 September:** how much of the HP's days can move off his hands (the options are in the closure section). **Left in place on mlrig for 8b:** the second address `10.0.2.4/24` on `eno2` and ufw rule 5 (`germos-hp`). The GPS history rewrite stays postponed.

Earlier — **Ring 8a was GREEN PENDING THE ORACLE (item 17, 27 September 2026).**
All four automated tests pass on `./stage8/test-8a.sh`, with the 7d, 7c,
7b and 7a gates green inside its test 4. Stages 0–5 and the three ring 6
gates are green on their own binaries. The seed is seed 1
(`stage8/seed-record.md`: `fc64a07`, 57,344 bytes, `9e81c7b5d24ac363…`).
Every item of the plan, 0 to 17, is done, one commit each. Item 17 took
the project's tenth freeze opening by the owner's hand (`503b4e5`,
`parts.py`'s `current_seed` check), with the gate re-run whole on it.

**Cowork has reviewed `stage8/HP-8a.md`** (28 September 2026, from
`422f7a7`): sound, and its three additions are in. **The document is
ready for the owner's day.**

**Test 5 is Wajira's: the HP's day, by `stage8/HP-8a.md`.** One flash,
three terminals, nine boots or so, each boot's work run to its health
mark before anything is read:
- boot 1: ring 7d's eighteen lines with no `S8:` line, then the fetch of `good`;
- boots 2–4: shadow on real typing and a real mouse, to 3 / 1,000 / 5,000 with 0 disagreements, then the take;
- boot 5: `good` live;
- boot 6: Esc at `hold Esc for the seed`, then `S8: recovery owner`;
- the mock changed to `hang` with the HP off;
- boot 7: the fetch of `hang`;
- boot 8: `hang` in shadow, then the take;
- boot 9: `hang` live. The HP stops, and resets itself about 30 s later.

**What the HP's day records as findings:**
- whether the HP kept the evidence bit (the recovery line says `watchdog` or `unhealthy`, A4);
- the HP's deadline, read from the chart's stamps (A2);
- any `tco locked`, `none`, or a `tco 30 s` with no reset (`TCO_LOCK`, Cowork's note);
- the HP's identity in the mock's log;
- how long a human takes to earn the threshold.

His word closes the ring. **At the closure:** the chart and the
photographs into `history/`, this record, README, and the owner's
`git push`.

**Before the day, on Omarchy:** mlrig's LAN port no longer carries
`10.0.2.4/24` (the OS changed on 22 September, and ring 7d needed no
wire), so METAL.md step 5 adds it again (HP-8a.md step 0). The serial
group is `uucp`.

**The criteria are frozen, the loader with them since 16b:** a frozen
file that turns out wrong is never edited. Stop, write the diff unapplied
under `stage8/out/`, and wait for the owner's hand. **Carried:** the
probes in `stage8/out/probe8a/i16/` and the draft in
`stage8/out/probe8a/draft/`. Never wipe `stage8/out/probe8a/`.

Earlier — **Ring 8a, item 17** was the paperwork and the owner's
procedure (the record is under ring 8a's item 17).

Earlier — **Ring 7d is CLOSED (25 September 2026), and with it every ring of Stage
7's order. Next: Stage 8 — the molt**, by the owner's order of 22
September 2026 (the trials first, the molt after; sound and the full
screen stay on the list for a later gate). A fresh session for Cowork
and a fresh session for CC, starting as every stage has: read
`ai-os-foundation.md` (Stage 8), this file and `stage7/spec.md`; re-check
the subscription policy at the gate; the spec and then the plan written
and approved at the plan gate before any code; the acceptance tests
before the code they judge. **CC's implementer moves to Opus 5.5 from
that kickoff** (the owner's decision of 23 September 2026, not
mid-ring). **What the next session inherits:** the ring 7d binary,
45,056 bytes (`stage7/out/BOOTX64.EFI`; the stick as flashed for the
trial); the HP's disk with GermOS's table, 277 notes ending in `trial
verdict A`, and the calculator; the items carried under ring 7d's
closure.

Earlier — **Ring 7d: the three trial sittings on the HP — one sitting a session.**
Pre-registered by the owner on 24 September 2026, before any data: the
trial is the HP's notebook alone; the twin's sitting of that day was the
rehearsal and enters nothing. The HP's disk holds GermOS's table, the note
`hello metal` and the calculator, and no `trial` note — so the HP's
sittings are numbered 1, 2 and 3 there, in the orders `ABBA BAAB`, `BAAB
ABBA`, `ABBA BAAB`, and the guest gives the verdict at the end of its third
`done` sitting. The binary is the ring's (45,056 bytes); the stick is
flashed **once**, before sitting 1, and not again until the ring closes.

**What the HP's day needs, and what it does not.** The trial sends nothing
over the wire, so there is **no broker, no relay and no second address on
mlrig** — but the HP's Ethernet stays in the home switch, because the boot
waits for the link and halts at `ERR: nic link did not come up within 10 s`
without it. The chart stays: `trial:` lines on serial are the record mlrig
keeps, since the HP's disk cannot be read from mlrig. **One terminal.**

**Sitting 1 (the first HP session) — DONE 24 September 2026, passed by the owner's word** (the record is under ring 7d's test 5).

1. **Once, on Omarchy:** the serial port's group is `uucp` on Arch, not
   Ubuntu's `dialout` (METAL.md step 0): `sudo usermod -aG uucp $USER`, then
   log out and in. Check the null-modem cable, the PS/2 keyboard and mouse,
   the monitor and the Ethernet are still on the HP.
2. **The flash**, by METAL.md steps 1–3 as they stand (`lsblk`, the by-id
   path, unmount, `wipefs`, `dd`, `cmp` saying nothing, `power-off`), of
   `stage7/out/stick.img` as built — never `stick.twin.img`.
3. **The chart**, started before power-on:
   `python3 broker/chart.py /dev/ttyUSB0 stage7/out/hp-sitting1.log`.
4. **Power on.** Eighteen lines with `S7: notebook 1 notes` and `S7: home 1
   apps`, the `i8042:` pair, `S7: keyboard ready`.
5. **`! trial`**; the strip says `trial A 1/8`; eighty clicks at a normal
   pace; no keys (Esc aborts). **Watch the arrow over and after a B box:
   the plain arrow, not a dark arrow on a light block.**
6. **Photograph the table** in the app panel; Ctrl-C the chart; then
   `python3 stage7/trials.py --serial stage7/out/hp-sitting1.log` prints the
   same table. Power off.

**Sitting 2 (the second HP session) — DONE 24 September 2026, passed by the owner's word** (the record is under ring 7d's test 5).

**Sitting 3 (the third HP session) — DONE 24 September 2026, passed by the owner's word; verdict A, the owner's word on it 25 September 2026; the verdict boot answered `trial concluded`** (the record is under ring 7d's test 5). **Next: the ring's closure — README, the closure record, the owner's push.**

**Sittings 2 and 3 (one session each, a later day or at least a later
boot):** steps 3 to 6 only — no flash — with the log named
`hp-sitting2.log`, `hp-sitting3.log`. Sitting 2 opens `trial: sitting 2
BAAB ABBA`, sitting 3 `ABBA BAAB`. At sitting 3's `done` the panel's last
row is `verdict A` or `verdict B`, and `trial: verdict …` is on the chart;
then **one more boot**: the row at the prompt is in the verdict's layout
with no trial running (the Done-when: the default follows the verdict), and
`! trial` answers `trial concluded`. The three charts together go to
`trials.py --serial` for the verdict from the host.

**The rules that stay pre-registered:** one sitting a boot; an aborted
sitting counts as started (the next number and its order move on) and its
blocks stand outside the verdict — the verdict is over the first three
`done` sittings, so an abort costs one more session, never a redo; nothing
is changed on the stick between sittings; the owner's word on each sitting,
the verdict on the third closes the ring. **At the closure:** the three
charts and photographs into `history/`, this record, README, and the
owner's `git push`.

Earlier — **Ring 7d, the trials, is GREEN PENDING THE ORACLE — 23 September 2026.**
All four automated tests pass on `./stage7/test-7d.sh` (21 min; every run in
`stage7/out/gate-7d.log`): the document parsed cold with its worked
examples; the refusal while an app runs, the sitting's start, layout A's
row to the pixel, the boxes in the surface and on the screen; the
synthetic human's three sittings to `trial verdict B` with every block
median inside the spec's ±30 ms, the abort, the default read at boot, the
reserved prefix refused, a click on a box; the freeze, the payload table
(1678 cases, 0 wrong) and the 7c, 7b and 7a gates green inside test 4 on
the same binary (45,056 bytes). Items 0–12, one commit each; the four
files frozen at item 8; the GLASS.md section by the owner's hand at item
9; one probe binary at item 7 with every timing number read from its run;
no freeze opening. **Test 5 is Wajira's: one sitting a session, three
sittings, his word on the third closes the ring.** Sitting 1 in the
windowed twin — three terminals at the repo root, the 7c shape below,
then `! trial` at the prompt with the mouse grabbed: eighty clicks and
seven rests, about four minutes; the table appears in the app panel at
the end, and `python3 stage7/trials.py --disk stage7/out/disk.img` prints
it from the disk. Sittings 2 and 3 on the HP by `stage7/METAL.md`'s day:
one flash of the ring's stick (`stage7/out/stick.img` as built at item
11), then boots only — the HP's disk already holds a note and the
calculator, and the sitting number counts from the notebook, so sitting
1 there would be sitting 1 of that disk's trial; **the twin's sitting and
the HP's are two notebooks, and the verdict on each is over its own three
sittings** — the owner decides which record is the trial (deviation 7:
the sitting line does not say where it ran). With the chart running,
`python3 stage7/trials.py --serial stage7/out/metal.log` prints a sitting
from the serial lines without reading the disk. Earlier — **Ring 7c and Stage 7 are CLOSED — 18 September 2026, by the owner's
word, after test 5 passed on the HP, all eight steps.** Nothing is owed
on Stage 7. **Next: the N-of-1 trials ring, per `stage7/spec.md`'s order
("The N-of-1 trials ring comes after the metal") — a fresh session for
Cowork and a fresh session for CC**, starting as every ring has: read
`ai-os-foundation.md`, this file and `stage7/spec.md`; the spec and then
the plan are written and approved at the plan gate before any code; the
acceptance tests before the code they judge; the model and the effort are
the owner's decision at that gate. Patient one stays the HP Compaq Elite
8300; patient two, later, is the ThinkStation P330 (the spec's words).
**What the next session inherits:** the binary that passed test 5 is item
21's, 40,960 bytes (`stage7/out/BOOTX64.EFI`, the stick
`stage7/out/stick.img` as flashed); the HP's disk holds GermOS's table,
one note (`hello metal`) and one app (calculator); `stage7/METAL.md` is
the HP's day as it was actually run, the flash block and the null-modem
finding included; `broker/probe.py` and item 20's monitor stay in the
binary for the next device that will not speak; mlrig's LAN port still
carries `10.0.2.4/24` (METAL.md's last section says how to remove it).
**Caveats carried out of Stage 7:** the nineteen-line first boot with
`S7: gpt written` was never *watched* on the metal (the 15th's blind boot
did it unread); after a PHY reset through the monitor STATUS read speed
10 where it read 1000 before — not chased, and `e1k_attach` issues no PHY
reset; TIPG is written as `0x00602008` where this chip's default is
`0x00902008` — it sends either way; `WIRE.md` still says every named
error halts, where since item 20 the transmit timeout enters the monitor
(a freeze opening only if the owner wants the document to say so). The
evidence is in `history/` (the closure's paragraph above lists it).

To click through the twin of the HP again at any time — three terminals
at the repo root: `python3 broker/wire.py`, `python3 broker/relay.py
--bind 127.0.0.1 --port 9997`, and the machine booted from a copy of the
stick (for a blank disk remove `stage7/out/disk.img` first):

```
./stage7/mkimage.sh && python3 stage7/mkstick.py
rm -f stage7/out/disk.img; truncate -s 64M stage7/out/disk.img
cp stage7/out/stick.img stage7/out/stick.twin.img
qemu-system-x86_64 -machine q35 -cpu IvyBridge -m 256M -smp 4 -bios /usr/share/ovmf/OVMF.fd \
  -vga none -device VGA,edid=on,xres=1920,yres=1080 \
  -device qemu-xhci -drive if=none,id=stick,format=raw,file=stage7/out/stick.twin.img -device usb-storage,drive=stick \
  -drive if=none,id=d0,format=raw,file=stage7/out/disk.img -device ide-hd,drive=d0,bus=ide.1 \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9997' \
  -device e1000e,netdev=n0,mac=6c:3b:e5:3b:86:45 -serial stdio
```

OVMF says it is loading from the USB drive; nineteen lines with `S7: disk
port 1 …`, then `i8042: self-test ok`, `i8042: mouse reset ok`, `S7:
keyboard ready`. Earlier — **Ring 7b is closed.** Next: **ring 7c, the metal** The HP's day: three
terminals at the repo root, `python3 broker/wire.py`, `python3
broker/relay.py`, and the serial reader on the adapter's port, all written
out in `stage7/METAL.md` at item 12.

Earlier — **Ring 7b is closed.** Next: **ring 7c, the metal** — the EDID guard, the i8042 cold init, the stick, the flash by the owner's hand, every stage re-proven on the HP — per `stage7/spec.md`, a fresh Cowork session and a fresh CC session, **medium effort by the spec's decision**. Carry into 7c's handover:

- **`CAP.SSS` and `PxCMD.SUD`:** the HP's firmware may leave staggered spin-up set, so a port may need `PxCMD.SUD` before its disk appears (ring 7a's carried note; no code yet).
- **The ports as A5 settled them:** in the twin the relay is `python3 broker/relay.py --bind 127.0.0.1 --port 9997` and every 7c QEMU line's `guestfwd` names 9997, not the spec's 9998; on the HP's day the relay is `python3 broker/relay.py` with no flags (its defaults `10.0.2.4` and 9999) beside the broker on `127.0.0.1:9999`, and `METAL.md` step 5 says so; **the spec's ring 7c twin command is to be corrected at the 7c gate.**
- **One item for the unfrozen relay:** it serves one connection at a time, so a guest that dies mid-connection without closing holds it until that socket ends; a close of the guest side once the broker side has finished, after a short grace, frees it.

To click through ring 7b again at any time — three terminals at the repo root: the broker `python3 broker/wire.py`, the relay `python3 broker/relay.py --bind 127.0.0.1 --port 9997`, and the machine (for a blank disk remove `stage7/out/disk.img` first; a disk worth keeping is copied to `stage7/out/disk.oracle.img`, a name the harness never touches):

```
rm -f stage7/out/disk.img; truncate -s 64M stage7/out/disk.img
qemu-system-x86_64 -machine q35 -cpu IvyBridge -m 256M -smp 4 -bios /usr/share/ovmf/OVMF.fd \
  -vga none -device VGA,edid=on,xres=1920,yres=1080 \
  -drive format=raw,file=stage7/out/esp.img \
  -drive if=none,id=d0,format=raw,file=stage7/out/disk.img -device ide-hd,drive=d0,bus=ide.1 \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9997' \
  -device e1000e,netdev=n0,mac=6c:3b:e5:3b:86:45 -serial stdio
```

`S7: nic 6c:3b:e5:3b:86:45` then `S7: link up`; `? ping` logs one connection in the relay's terminal and puts `w 001` on the strip; `! make me a clock` is written by the real backend, rehearsed in the wire twin, and ticks in its panel. Earlier — **Ring 7a is closed.** Next: **ring 7b, the wire** — the e1000e driver rehearsed on QEMU's `e1000e` with the HP's MAC, `broker/relay.py` in front of the frozen broker, the cage on the relay — per `stage7/spec.md`, a fresh Cowork session and a fresh CC session, Fable 5.1 at high effort by the spec's decision. Carry into 7b's handover: the HP's firmware may leave `CAP.SSS` set, so a port may need `PxCMD.SUD` before its disk appears (ring 7c). To click through ring 7a again at any time — two terminals at the repo root. The broker (it answers
questions, grows requests, installs plans; every candidate rehearsed in
the twin at 1920x1080 on IvyBridge with a 64 MB SATA disk of its own):

```
python3 broker/metal.py
```

and the machine, windowed, with one SATA disk — for a blank disk remove `stage7/out/disk.img` first, then the `truncate` (on a file already 64 MB it changes nothing) — the `truncate` only for a
blank disk (`./stage7/test.sh` overwrites `stage7/out/disk.img`; a disk
worth keeping is copied to `stage7/out/disk.oracle.img`, a name the
harness never touches):

```
truncate -s 64M stage7/out/disk.img
qemu-system-x86_64 -machine q35 -cpu IvyBridge -m 256M -smp 4 -bios /usr/share/ovmf/OVMF.fd \
  -vga none -device VGA,edid=on,xres=1920,yres=1080 \
  -drive format=raw,file=stage7/out/esp.img \
  -drive if=none,id=d0,format=raw,file=stage7/out/disk.img -device ide-hd,drive=d0,bus=ide.1 \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9999' \
  -device virtio-net-pci,netdev=n0 -serial stdio
```

On a blank disk the serial log says `S7: gpt written` then `S7: disk port
1 131072 notes 2048 home 34816`, `S7: notebook formatted`, `S7: home 0
apps`. Type a note. Type **`! install calculator`**: the strip says
`installing` while Claude builds from `plans/calculator.md` and the twin
runs its five tests on a SATA disk of its own; then `installed calculator`
in its panel. Do a sum; Esc. Quit QEMU, stop the broker, run the same QEMU
command again (no `truncate`): `S7: disk port 1 131072 notes 2048 home
34816`, `S7: notebook 1 notes`, `S7: home 1 apps`; the note on screen;
**`! calculator`** on the choices row, launched from the home partition
with nothing on the wire. On the host, `blkid -p stage7/out/disk.img` and
`partx -s stage7/out/disk.img` read the table the machine wrote. His word
closes the ring; then ring 7b, the wire, in its own session with its own
plan gate.

Earlier — **Ring 6c is closed; Stage 6 is closed.** The Stage 7 spec was
written in a fresh Cowork session on 9 September 2026 with the policy
re-check the foundation requires at the gate, against the HP's inventory
(the Lenovo below was replaced by the HP). What the owner brought to it:

1. **The Lenovo** (the sacrificial desktop with the laptop board inside,
   decided 1 September), fetched from Baldock and fitted with a drive it
   will accept — SATA or NVMe, any size; it will be wiped. Nothing else on
   it matters; it must be a machine with no data anyone wants.
2. **Its hardware inventory**, taken from a Linux live USB before the spec
   is written: `lspci -nn` (the NIC, the disk controller — AHCI or NVMe —
   the display, the USB controller), `lsusb`, `dmidecode -t bios` (UEFI or
   legacy, and whether it boots a USB stick), and whether the keyboard
   and mouse reach it over PS/2 or USB. The spec is written against this
   list: virtio-blk and virtio-net do not exist on metal, so Stage 7's
   first work is the drivers the inventory names, each rehearsed first in
   the twin with QEMU's matching device (`e1000`, `ahci`, `nvme`,
   `qemu-xhci`) before anything touches the machine.
3. **A USB stick** to boot GermOS from, and a USB-to-serial adapter if the
   board has a COM header — the serial log is the observation chart; if
   there is no serial, the spec decides what replaces it (the screen, or
   a USB debug path).
4. **The policy re-check**: does `claude -p` still draw from the
   subscription with no API keys? Checked at every stage gate since
   Stage 4.
5. **The implementing model** for Stage 7, and whether the trials ring
   (N-of-1, layout A against B on the numbers the obs page has recorded
   since ring 6a) comes before or after the metal.

To click through again at any time — two terminals at the repo root. The broker (it answers questions, grows requests, installs
plans, serves the point app from its mock table only in `--mock`; every
candidate rehearsed in the twin at 1920x1080 with a home drive):

```
python3 broker/pointer.py
```

and the machine, windowed, with both disks (`stage6/out/home.oracle.img`
still holds the calculator installed at ring 6b's oracle and is never
touched by the harness; copy it over `stage6/out/home.img` to start with
the calculator installed, or `truncate -s 16M stage6/out/home.img` for a
blank home and `! install calculator` again):

```
qemu-system-x86_64 -machine q35 -m 256M -smp 8 -bios /usr/share/ovmf/OVMF.fd \
  -vga none -device VGA,edid=on,xres=1920,yres=1080 \
  -drive format=raw,file=stage6/out/esp.img \
  -drive format=raw,file=stage6/out/notes.img,if=virtio \
  -drive format=raw,file=stage6/out/home.img,if=virtio \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9999' \
  -device virtio-net-pci,netdev=n0 -serial stdio
```

Click in the QEMU window to grab the mouse (Ctrl+Alt+G releases it) and
move it: the arrow appears, `S6: mouse ready` goes out on serial, and `pt`,
`pk` and `cl` join the strip's first row. Click **`! calculator`** on the
choices row: the calculator launches from disk. Click into its panel:
nothing happens (a four-callback app). Click **`= result`** and **`c
clear`**, **`Tab prompt`** and **`Tab app`**, then **`Esc exit`**. Click
**`! grow`**, type a request, Enter — the strip says `growing` while Claude
writes and the twin rehearses. His word closed the ring and the stage on
5 September 2026.

Earlier — **ring 6b is closed.** Ring 6c's shape as the 6b handover put it, per
`stage6/spec.md`: the PS/2 mouse on the i8042's auxiliary port (IRQ12,
three-byte packets into a ring as the keyboard's), the i8042 configured
for the first time, `S6: mouse ready` as the eighteenth line, the cursor
drawn by the glass core last in every frame from a position the handler
keeps in the obs page, pointer input-to-photon on the strip, a click on
a choices-row target doing what its key does, a new ABI 2 callback
`point(row, col, button)` with the table one entry longer, GLASS.md
extended by a new frozen section rather than edited (the 6a section
stands byte for byte), and acceptance tests 1–4 written red before any
code. A fresh session, its own plan gate. The twin's `lines` becomes 18
through the frozen seam; ring 6b's gate (`./stage6/test-6b.sh`) and ring
6a's stay green as regressions on the same binary.

To install something from a plan again at any time — two terminals at
the repo root. The broker (it
answers questions, grows requests, and installs plans — every candidate
rehearsed in the twin at 1920x1080 with a home drive, an install against
its plan's own tests):

```
python3 broker/plans.py
```

and the machine, windowed, with both disks (the home image is a blank
16 MB file the guest formats on first boot; `stage6/out/` is gitignored
— `./stage6/mkimage.sh` rebuilds the boot image if it is gone):

```
truncate -s 16M stage6/out/home.img
qemu-system-x86_64 -machine q35 -m 256M -smp 8 -bios /usr/share/ovmf/OVMF.fd \
  -vga none -device VGA,edid=on,xres=1920,yres=1080 \
  -drive format=raw,file=stage6/out/esp.img \
  -drive format=raw,file=stage6/out/notes.img,if=virtio \
  -drive format=raw,file=stage6/out/home.img,if=virtio \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9999' \
  -device virtio-net-pci,netdev=n0 -serial stdio
```

Type **`! install calculator`**. The strip says `installing` while
Claude builds from `plans/calculator.md`'s intent and the twin runs its
five tests (the broker's terminal narrates the verdicts; a failed test is
refused in the plan's words, `rehearsal failed: expect "5"`, and the
brief in `broker/claude_backend.py` — unfrozen — is the thing to adjust);
then `installed calculator` and the calculator in its panel with
`= result   c clear   Esc exit   Tab prompt` on the row. Do a sum. Esc.
Quit QEMU, stop the broker, run the same QEMU command again: `S6: home 1
apps`, `! calculator` on the choices row, **`! calculator`** runs it
from disk, and the sum works again. His word closes the ring; then ring
6c, the pointer, in its own session.

Earlier — before ring 6b opened — **ring 6a is closed.** Ring 6b's
shape, as the ring 6a handover put it, per
`stage6/spec.md`: `plans/<name>.md` in the format a new frozen
`stage6/PLANS.md` defines (intent, choices, the five-verb tests),
`! install <name>` rehearsed in the twin against the plan's own tests
through `twin.rehearse`'s post-delivery hook, the home image with its
frozen `stage6/HOME.md`, `S6: home <N> apps`, launch without the broker,
`! undo install`, the calculator as its oracle. A fresh session, its own
plan gate; it subclasses `Glazier` and calls `twin.rehearse` with the
machine's display in `twin.VGA_ARGS` and the extra drive in
`extra_args`, never editing a frozen file.

To grow something on the glass again at any time — two terminals at the
repo root. The broker (it answers questions and requests, rehearses
every candidate app in the twin, and caches what passes in `germline/`
under an `abi2` key):

```
python3 broker/glass.py
```

and the machine, windowed — the display flags are load-bearing (the
EDID is what picks the mode; 1920x1080 is the owner's choice for a
window on this monitor, and the gate keeps 1440x1440):

```
qemu-system-x86_64 -machine q35 -m 256M -smp 8 -bios /usr/share/ovmf/OVMF.fd \
  -vga none -device VGA,edid=on,xres=1920,yres=1080 \
  -drive format=raw,file=stage6/out/esp.img \
  -drive format=raw,file=stage6/out/notes.img,if=virtio \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9999' \
  -device virtio-net-pci,netdev=n0 -serial stdio
```

Type **`! make me a clock`**. The strip says `growing` while Claude
writes and the twin rehearses (the broker's terminal narrates each
step); the clock ticks in the app panel with `running make me a` on the
strip and `Esc exit   Tab prompt` on the choices row; **Tab** gives the
keys to the prompt — type a note beside the ticking clock, it journals —
**Tab** gives them back; the strip's numbers move; **Esc** closes the
app. `! make me a clock` again comes from `germline/` at once with
`g 001/001`. **The Stage 5 clock in `germline/` is an `abi1` entry**:
ring 6a keys its germline `abi2`, so the first request regenerates
against GLASS.md's callback contract — the brief in
`broker/claude_backend.py` (unfrozen) is the thing to adjust if a
candidate fails rehearsal twice; the screen says `rehearsal failed:
<phrase>` and the broker's terminal says which. `stage6/out/` is
gitignored: `./stage6/mkimage.sh` rebuilds the boot image and
`truncate -s 16M stage6/out/notes.img` makes a blank notebook. His word
closes the ring; then ring 6b, the store of plans, in its own session.

**Stage 5 is closed** — test 5 confirmed by Wajira on 1 September 2026:
the clock ran, right time, date and exit line included; the two oracle
screenshots are `history/2026-09-01-first-grown-clock.png` and
`history/2026-09-01-stage5-boot-log.png`. Cowork's review preceded the
run: zero defects.

To grow something again at any time — two terminals at the repo root.
The broker (it answers questions and requests, rehearses every candidate
in the twin, and caches what passes in `germline/`):

```
python3 broker/germline.py
```

and the machine, windowed:

```
qemu-system-x86_64 -machine q35 -m 256M -smp 8 -bios /usr/share/ovmf/OVMF.fd \
  -drive format=raw,file=stage5/out/esp.img \
  -drive format=raw,file=stage5/out/notes.img,if=virtio \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9999' \
  -device virtio-net-pci,netdev=n0 -serial stdio
```

Type **`! make me a clock`**. The indicator turns while Claude writes and
the twin rehearses (the broker's terminal narrates each step: the
generation call, the rehearsal's verdict and time, the germline write);
a clock with the right time ticks on GermOS's screen; **Esc** returns the
prompt; `! make me a clock` again comes from `germline/` at once. If a
candidate fails rehearsal twice, the screen says `rehearsal failed:
<phrase>` and the broker's terminal says which `ERR:` line the twin
printed — the brief in `broker/claude_backend.py` (unfrozen) is the thing
to adjust. `stage5/out/` is gitignored: `./stage5/mkimage.sh` rebuilds
the boot image and `truncate -s 16M stage5/out/notes.img` makes a blank
notebook.

To ask GermOS a question again at any time, in two terminals at the repo
root — the real broker, then the machine windowed:

```
python3 broker/broker.py
```
```
qemu-system-x86_64 -machine q35 -m 256M -smp 8 -bios /usr/share/ovmf/OVMF.fd \
  -drive format=raw,file=stage4/out/esp.img \
  -drive format=raw,file=stage4/out/notes.img,if=virtio \
  -netdev 'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N 127.0.0.1 9999' \
  -device virtio-net-pci,netdev=n0 -serial stdio
```

Type `? ` and a question; a note (no `?`) still persists across a reboot,
exactly as Stage 3. `stage4/out/` is gitignored — if the images are gone,
`./stage4/mkimage.sh` rebuilds the boot image and
`truncate -s 16M stage4/out/notes.img` makes a blank notebook.

To boot Stage 3 again at any time, from the repo root:

```
qemu-system-x86_64 -machine q35 -m 256M -smp 8 -bios /usr/share/ovmf/OVMF.fd \
  -drive format=raw,file=stage3/out/esp.img \
  -drive format=raw,file=stage3/out/notes.img,if=virtio -serial stdio
```

`stage3/out/` is gitignored, so the notebook is not in the repository: if the
image is gone, `./stage3/mkimage.sh` rebuilds the boot image and
`truncate -s 16M stage3/out/notes.img` makes a blank disk, which the next boot
formats. Note that `./stage3/test.sh` overwrites `notes.img` — the two notes
from the oracle run are a keepsake, not a fixture, so a copy of that exact
image was set aside as `stage3/out/notes.oracle.img` (also gitignored; the
harness never touches that name).
