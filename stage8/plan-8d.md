# Stage 8, ring 8d — the disk · implementation plan

**Approved by the orchestrator, 10 December 2026 (the owner's ruling 2, ORCHESTRATION.md), after six reviews by
Kiln's reviewer (Opus 5.5): five CONCERNS carried into five revision runs with the orchestrator's rulings; the sixth
pass found all earlier points fixed and left the small points below, made amendments B1 to B7. The plan text that
follows is the builder's, unedited; where an amendment and the text differ, the amendment holds. W1 to W7 wait for
the owner at item 4's stop; nothing that depends on them starts before his word.**

### The owner's word, 10 December 2026

"All as recommended", on the list put to him at item 4's stop:
- **W1:** a disagreement in shadow, with or without a write, demotes the part (`disagree`).
- **W2:** the errand on the HP from live Ubuntu, read-only, nothing mounted, no serial numbers printed. Item 5 waits for it.
- **W3:** does not arise (item 2: the work repeats exactly).
- **W4:** the opening of `stage8/checkwitness.py` as `stage8/out/checkwitness-w4.diff`, applied at item 16's freeze.
- **W5:** 2 calls for the grow and 2 for the witness; a candidate that does not assemble on its call is spent.
- **W6:** the copy stick is prepared by a reviewed `hp-copy.sh --prepare`; never a typed format on the HP.
- **W7:** option (c): the watchdog restart stays as today, and the boot path refuses, writing nothing, on a damaged disk.
- **M1, item 3's margin:** raise it: hp-day.py polls every 2 s; the seed reads a whole order line per main-loop turn;
  fingerprints are checked at the health mark and before every restart, not after each live write (every live write
  is still read back at once, with the key sectors). The plan's 15 s bar is replaced by the margin this gives; item 13
  states it, and (c) and the opening copy cover the rest.
- **M2, item 2's wait measure (decision 4 amended):** the wait is recorded, not judged. The part is judged on its work
  per command (net of the null harness), its worst work and its size, each with a 5 % margin.
- **M3, item 3b's stale notes:** the disk-reuse recipe zeroes the whole notebook partition (LBA 2048-34815) and the
  home table, as well as sectors 0 and 1 and the last 33. A note damaged mid-notebook is a named risk, covered by the
  opening copy.
- **The orchestrator's rulings on item 4's two new points:** disk notes are read with the new `parts8d.py`, the frozen
  `parts.py` unopened; the disk witness's record and verdict lines reuse the frozen comparison table's words (`door`,
  `events <n>`, `held-out <n>`, `<n>` the operation index), held at item 7.

### The owner's word, 10 December 2026, later: no Linux errand, two HP sittings

The owner asked why GermOS could not find its own disk controller, as it found its own keyboard controller: a new
user should never need to boot another system to learn what their machine is. It can: a `! molt` request carries the
machine's identity (PARTS.md, "The request and the part frame"; ring 8b took i8042's from the HP's own request,
history/2026-09-28-ring8a-hp-mock.log:4), and every boot prints the disk's size. Only seed 3 cannot yet ask for a disk
part. The owner's ruling, on the orchestrator's recommendation, with the reviewer's CONCERNS on the draft carried in:

**W2 is replaced.** No errand on the HP from live Ubuntu. The disk's identity comes from seed 4's own `! molt disk`
request at the HP's first seed-4 boot (`molt disk cpu <8 hex> pci <vendor>:<device>:<rev>` of the AHCI function
disk_select used).
- **Item 5** writes `plans/parts/disk.md` with a marked placeholder in its Identity section. The disk plan reader
  accepts the placeholder for the gate; `molt.py --grow disk` and `witness.py disk` refuse it. The gate's mock runs
  pass the twin's identity with `--identity`.
- **After sitting 1**, the identity goes in as a planned freeze opening: a one-line diff made from the broker's
  record, which the reviewer checks touches only the Identity section, applied by the owner's hand. Before item 27,
  test 1's plan read runs again on the filled plan, and the reviewer reads HP-8d.md's sitting-2 part (the
  `germline/molt-<hex>/` copy depends on the key).

**Decision 11 is amended: two HP sittings.** Decision 8's "model and size" (spec-8d:201), decision 11 and test 5's
one sitting (spec-8d:176, :211), and the removal of deviation 11 are listed in the deviation table.
- **Sitting 1, in order:** the opening copy (live USB, `hp-copy.sh`; the copy stick prepared by `--prepare`, W6);
  the duplicate check on mlrig; the flash of seed 4; one boot with `hp-day.py --slot disk --sitting 1`:
  1. `germos molt disk`; the broker runs `--collect` on an empty germline, so it can serve nothing, and answers with
     a refusal; hp-day.py stops if a part installs.
  2. hp-day.py takes the identity from the broker's record and requires: it matches IDENT_RE; `cpu` is `000306a9`
     (as i8042's); the pci triple is not the LPC bridge's `8086:1e47:04` (seed 3 hard-codes LPC_BDF,
     stage8.asm:11596, so a copied line would pass silently); and `S7: disk port 0 488397168 notes 2048 home 34816`
     on that boot (B7's cross-check, on the GermOS side).
  3. Wait for `S8: healthy <n>`.
  4. `germos disk reset`, which flushes first, sent once and never re-sent; silence or an unexpected `S7: alive`
     is a stop with the "Remove the GermOS stick now" wording. Its time is recorded, and L and M (M1) are derived
     again from it before sitting 2. The reset is not repeated in sitting 2 (decision 7's single reset;
     spec-8d:179, :198).
  5. `germos tco hold`, to prove on the Q77 that the halt holds (B2, (c)).
  6. The owner pulls the GermOS stick (B6), then `germos restart`, which writes the count note, flushes and halts
     the TCO; the owner powers off at the firmware screen.
  A refused `! molt disk` writes no note and leaves the slot generic. No part touches the disk in sitting 1; seed 4's
  own notes are written after the opening copy, which the compare allows. HP-8d.md says what an early stop in
  sitting 1 means for the next boot (the unhealthy-run rules, PARTS.md:585-607).
- **Between sittings, on mlrig:** item 27 (the grow, keyed to the HP's identity) and item 28 (the witness). On the
  HP: no GermOS boot and no change to firmware settings (the SATA mode is part of the identity). If GermOS was booted
  between sittings, sitting 2 starts with a new opening copy and a new duplicate check. If the ring stops after
  sitting 1, the HP keeps seed 4 with the slot generic and i8042 live, which is safe to use; HP-8d.md says so. Any
  change to seed 4 after sitting 1 means a new seed line, a new opening copy and a new flash.
- **Sitting 2:** the fetch boot, the three shadow boots, the take, the three live boots, and the closing check, as
  test 5 lists them (the last live boot ends by deviation 28), with `hp-day.py --slot disk --sitting 2`, which reads the identity from disk.md.
- **hp-day.py:** `--sitting` is valid only with `--slot disk`; with neither, the i8042 day is unchanged (ring 8c's
  frozen checker starts it with exactly four options, checkwitness.py:1718). In sitting 1 its germline and witness
  preflight is skipped (hp-day.py:421-435). Test 3 drives both sittings through `--twin`, pins sitting 1's refusal
  text, and checks that the record holds a non-null identity. Item 29 becomes 29a and 29b.
- **The broker:** `molt.py` refuses any `disk` request before it looks at the germline (molt.py:216-217); item 19
  opens `--collect` to the disk slot.

**The copy and closing scripts find the HP's disk by size and kind**, in all four modes (the common walls): exactly
one disk that is non-removable, on the SATA transport under the AHCI function, with a 512-byte logical block and
488,397,168 sectors of 512 bytes, and not the live USB; otherwise they refuse. No model name is needed. checkhp8d.py
adds: a non-removable USB disk of that size; a 4K-sector disk of the same byte size; loop and zram devices; a live
USB of that size. A size mismatch now shows as a refusal on the day. The future restore script, which writes the
HP's disk, must also match the container's disk GUID.

**For the stage plan, not this ring:** the safety copy still needs a live USB because GermOS cannot yet copy its own
disk anywhere. A later ring should let GermOS back itself up, for example sending its notebook and home to the broker
over the wire, so that a new user never needs another system for that either.

**The orchestrator, on item 6's reading of W1:** confirmed. A misread in shadow gives `disagree`; a write found in
shadow keeps `readback`; both demote.

### The owner's word, 15 December 2026: M1's fingerprint check spread over turns

Asked after item 17's first review (reviewer CONCERNS; the builder raised it): "Yes". In shadow, the fingerprint check
at the health mark is spread over main-loop turns, 64 sectors a turn, so the longest gap between answered polls stays
near 2.1-2.3 s, L stays 10 s and M stays at most 17.4 s; one check over all fingerprinted sectors in one turn would
take 1.6-4.2 s on the HP. The check starts only after the sweep ends; the healthy note, the count notes and
`S8: healthy` wait for it to finish, as they wait for the sweep; it reads the notebook's length afresh each turn. The
check before a restart stays one turn, and item 21 does not apply L from `order: restart` to `S7: alive`. Every live
write is still read back at once (M1 unchanged there).

Orchestrator's note, 15 December 2026, after item 17d's review: the 2.1-2.3 s above left out the first main-loop
turn, which runs the handover's fingerprint reads with chunk 0 (0.261 s in the twin at the HP's note count). With it,
the longest gap is about 2.4 s on the HP (2.108-2.149 s in the twin). L = 10 s and M at most 17.4 s still hold.

### The owner's word, 16 December 2026: the take's walk without the part (option b)

Asked after item 17g's review and the take-gap measurement (stage8/out/probe8d/take-gap/, germos ff5309d): "Option b".
Every `molt` word's notebook walk (`molt_scan`) is read by the old driver alone; the disk part takes no turn in it, in
shadow and live. In the twin at 1,193 notes that walk takes 0.243 s, against 1.487 s with the part. The sweep, the
fingerprint check and every other gate path are unchanged. Item 21's `hp-day.py` resets its silence clock on any
`order:` answer, not only `order: count`; with both, the longest gap stays about 2.4 s, L 10 s, M at most 17.4 s,
away from the owner's `! trial` words, with `hp-day.py`'s `take_gate` under about 0.95 s, and for parts that leave
DIPM, IPM and the standby timer alone (item 17's README).
The other whole-notebook walks (the restart's `fp_check`, outside L; the owner's `! trial` words) stay as they are
and are named in item 17's README. (For `germos restart`, superseded by deviation 27.)

### The orchestrator's rulings at item 16, 11 December 2026

Given before and after the freeze proposal's review (reviewer CONCERNS, all answered here). They hold over the plan
text below; line 364's "from the issuing write" is superseded by A.
- **A. The wait window.** The wait opens at the part's first `PxCI` load after the issuing store, and runs to the
  first load that shows the command clear; what runs between the store and that first load is work. The reviewer
  noted the gap one load later: a part may load `PxCI` once early and run other work inside the wait, which is never
  judged (M2). Accepted, because no tighter rule keeps the old driver's work repeatable (it waits on the PIT between
  looks) and the exposure is small (one sector a call, DMA straight to `buf`). disk.md's "Measures" names this limit
  in one sentence, so the grower and the witness read the same rule.
- **B. copy8d.py under the fakes.** checkhp8d.py runs copy8d.py with only the fake folder on PATH and checks its
  text; the banned list also holds `posix` and `_posixsubprocess`. The item 22 review stays the real guard.
- **C. A draft never stands in for the closing gate.** The pair record stores `DISK_8D_DRAFT` (or none), and test 4's
  pair fails unless the first half ran with no draft. A draft run's last line says "on a draft".
- **D. Fingerprint reads in shadow are real reads** (item 15b's draft): each is made by both drivers and compared.
  PARTS.md's ring 8d section says so in one sentence before the owner applies it. At item 17, the shadow fingerprint
  check is timed at the HP's note count against L, since it now includes the part's turns. (For `germos restart`, superseded by deviation 27.)
- **E. The live USB.** checkhp8d.py gains a case with nothing mounted at `/cdrom`, where every mode refuses.
- **A, confirmed (re-review).** The limit's sentence stands in both disk.md's "Measures" and PARTS.md's rule 8, so
  the two documents agree; rule 8 calls it "the wait rule's one limit", apart from the shadow time limit.
- **F. Nothing at /cdrom, the live USB the only removable disk.** checkhp8d.py gains that case for `--prepare` and the
  flash, so a script with no /cdrom check cannot refuse by luck (two sticks). Item 15's draft must fail it and item
  16b's draft pass it.
- **G. Fingerprint reads on a live boot are the old driver's** (spec line 108; item 3 measured them so). PARTS.md's
  section says so in one clause beside ruling D's sentence. The item 17 draft follows it, and test 3 is run again on
  the draft.
- **Later, not in this ring's freeze:** the old hole in `.claude/hooks/protect-tests.py` (a `;`, `|` or `&` inside
  quotes, and `perl -pi`, `ruby -pi`, `awk -i inplace`) is its own reviewed change, with the owner running the whole
  table. `stage8/dup8d.py` joins the watched list only after item 24, never the frozen list: test 4's frozen cage
  requires a Write on it to stay allowed (checkmolt8d.py:2815, 3368; item 24, 27 December 2026). Item 21's review checks hp-day.py's stops
  on a wrong cpu, the LPC triple or a wrong S7 line, which test 3 does not drive. Items 21 and 25 check HP-8d.md's L
  against hp-day.py's stated L. Item 17 changes nothing in the span bench-disk.py cuts from loader.asm, nor the
  `%define` lines it takes from stage8.asm.

### Approval amendments

- **B1 (before item 3).** Test 3(b) requires hp-day.py's silence stop within L + 1 s of the last answered poll, so
  the margin M the plan states is the margin the owner gets. Item 3 also measures the longest gap between pets
  during a sweep and during a turn, and uses it in place of an assumed 1 s.
- **B2 (items 13 and 17).** Each refusal first finds the TCO (tco_find runs only inside molt_boot, after
  disk_select, notebook_init and home_init; until then tco_base is 0 and tco_halt does nothing), then halts it and
  reads TCO_TMR_HLT back. Test 3(d) reads TCO1_CNT's halt bit through the QEMU monitor after a refusal; if that is
  not possible, the plan names the refusal's halt as unprovable in the twin, as (a2)'s is (QEMU's ICH9 stops its
  own timer on the watchdog reset, so "no reset within 45 s" alone proves nothing). Data safety does not rest on
  it: a refusal writes nothing.
- **B3 (item 4).** Item 4.3 also checks every frozen checker for the two new triggers: a germos disk with an
  unrecognised notebook header and a valid record in sectors 1 to 63, and an unrecognised home header with a
  non-zero table.
- **B4 (item 13).** The (c) cells carry data behind the zeroed header: zaphang a valid record in sectors 1 to 63,
  homefault a non-zero byte in home table sectors 1 to 8. If the owner picks (c) with (a) or (a2), the table gets
  a column for that.
- **B5 (items 6 and 17).** The ERR line for a damaged refusal does not reuse "no GermOS disk and no blank disk"
  (loader.asm:1817-1821). Whatever replaces DISK.md:59-62 tells the owner how to reuse a disk on purpose: zero
  sectors 0 and 1 and the last 33.
- **B6 (items 3 and 25).** The deadline is the firmware reading the stick, not disk_select; T is still measured to
  `S7: alive`. HP-8d.md says that pulling the stick after `S7: alive` does not stop that boot, and powering the HP
  off does.
- **B7 (items 5 and 22).** W2's size must equal the S7 line's N (488,397,168 sectors of 512 bytes); a difference
  stops the item.

---

# Stage 8, ring 8d: the disk · implementation plan

**Written in six planning runs with read-only tools, 10 December 2026.** The later runs carried the reviewer's five passes and the orchestrator's rulings. The orchestrator commits this file as `stage8/plan-8d.md`, with its approval line (the owner's ruling 2). No item runs before then.

**The brief** is `stage8/spec-8d.md`. The owner approved it on 10 December 2026, with all twelve decisions as recommended and the reviewer's last notes in it. Every place this plan departs from it is named under "Every deviation from the spec".

**The model.** The builder is Opus 5.5 at high effort. The grow and the witness use `--model claude-opus-5-5`, never Fable. Item 1 records how "high effort" reaches a `claude -p` call; it is settled with the orchestrator before item 27.

**Seven points wait for the owner's word.** All seven go to the owner at item 4's stop. None of them blocks Part 1.

| # | The question | Recommendation | Must not start before the word |
|---|---|---|---|
| W1 | In shadow, does a disagreement with no write demote the part, or only end its turns for that boot? | **Demote it.** A misread gives `molt disk demoted <sha16> disagree`; a failure code or the time limit gives `failed` | Item 6 |
| W2 | The HP's AHCI identity, and its disk's model and size | **An errand on the HP.** From live Ubuntu, `lspci -nn -s 00:1f.2` and `lsblk -d -b -o NAME,SIZE,MODEL,TRAN,RM,RO`. Nothing mounted, no serial number printed | Item 5 |
| W3 | Only if item 2 finds that the twin's disk counts do not repeat: what the measures and the witness become (decisions 4 and 9) | Item 2 states the options it measured | Item 5 |
| W4 | Ring 8c's frozen checker pins seed 3, so seed 4's line turns ring 8c's gate red | **A planned freeze opening of `stage8/checkwitness.py`.** It reads the current seed, and case (g) names the current seed's commit and that commit's date | Item 26. Applied at item 16 |
| W5 | Decision 10 gives 2 calls for the grow and 2 for the witness. **The backend counts each assembly round as one call** (`broker/claude_backend.py:44`, `:521-525`) | **Keep 2.** `--max-calls 2`, and a candidate that does not assemble on its one call is spent. "At most 6" only on the owner's word | Item 27 |
| W6 | How the copy stick is formatted and labelled. A hand-typed format that names the wrong device erases the HP's disk, and nothing could restore it | **(Recommended)** a reviewed `hp-copy.sh --prepare` behind the same walls as the copy, with its cases in `checkhp8d.py`. **Or** the owner formats and names the volume in the file manager of a machine that is neither the HP nor mlrig. Never a typed `mkfs` or label command on the HP | Item 11 |
| W7 | A part writes damage, then faults, hangs, or jams past the reset. The after-turn checks never run, and the watchdog restarts GermOS onto the damaged disk | **(c) Recommended:** keep the watchdog restart exactly as today, and make the boot path refuse its three destructive steps instead of taking them. **Alternatives** (set out fairly below): **(a)** halt the TCO on a fault once the disk part has had a turn; **(a2)** halt the TCO during each disk turn in shadow and probation; **(b)** keep the restart and accept the harm by name | Items 6, 13 and 17 |

## Context

Ring 8c closed on 30 November with `witness: agree i8042 dd052b56e8cee593`. Ring 8d grows a `disk` part for the HP's AHCI port and takes it live through ring 8b's pipeline. It is the first grown part that touches stored data, so most of the ring is about safety:
- one gate for every disk access;
- turns on the port, with every turn and every write checked;
- damage repaired at once;
- a boot path that refuses, rather than formats, a GermOS disk that a dying part has damaged (W7);
- a copy of the HP's GermOS area before anything starts, compared at the end.

**Done when** (spec-8d):
1. a `disk` part, grown by the real backend and keyed to the HP, beats the old driver in the twin;
2. it passes its shadow threshold on the HP with zero disagreements;
3. `witness: agree disk <sha16>`;
4. it runs live and through probation, with every write read back and matched;
5. the closing check shows every note and home entry from before the ring unchanged;
6. the owner's word.

**What changed since the spec.** mlrig runs CachyOS's stock kernel 7.3.8-1. Kiln's own kernel was retired on 9 December, and HANDOVER's Machine row still names it. Item 1 checks the machine before anything is built.

### What the planning runs read (no command was run)

| Fact | Where |
|---|---|
| The old driver lives in the frozen loader. Its port stop, the port open's busy wait, every command failure and IDENTIFY all end in `serial_err`, which halts. `serial_err_line` prints without halting | `stage8/loader.asm:1450-1479`, `:1487-1523`, `:1532-1628`, `:1652-1689`, `:911-917` |
| `serial_err` leaves the TCO running, and an exception stops the pets. There is no timer interrupt | `loader.asm:911-913`, `:1316-1319`, `:4343-4344`, `:4380`, `:1289-1290` |
| The TCO is armed at the boot note, 30 s from the last pet. `tco_halt` runs on every boot and never reads its bit back. `tco_arm` resets the pet's baselines and prints, and a "locked" timer stays halted | `loader.asm:3659`, `:3580`, `:4226-4235`, `:4239-4296`; `stage8.asm:792` |
| ExitBootServices runs before `disk_select` and `notebook_init` | `loader.asm:352`, `:616`, `:644` |
| **The three destructive steps at boot:** (1) a disk whose sectors 0 and 1 are zero is `blank` and is formatted, and the backup header is never read; (2) a notebook header that is not recognised (wrong magic or version) starts a fresh notebook; (3) a home header that is not recognised formats the home and zeroes table sectors 1 to 8 | `stage7/DISK.md:45`, `:54-55`, `:73`; `loader.asm:2219-2232`; `loader.asm:2355-2359`, `:2381-2412`, `stage6/HOME.md:45-50` |
| `disk_select`'s choice: a `germos` port first, else the first `blank` port. `word_string` names each word in the `ERR:` line | `loader.asm:1792-1801`, `:1856-1871` |
| `gpt_write` zeroes only sector 0 of each partition | `stage8.asm:2589-2599`; `stage7/DISK.md:80-83` |
| The seed's writers reach the disk through `disk_rw`, `home_rw` and `blk_rw` | `loader.asm:2183-2210` |
| Direct callers of `ahci_rw`: `blk_rw`, the loader's boot path, and `gpt_write` | `loader.asm:2205`, `:1906`, `:1910`, `:2030`; `stage8.asm:2529`, `:2554`, `:2560`, `:2571`, `:2587`, `:2596`, `:2599` |
| Direct callers of `ahci_cmd`: `ahci_rw`, `ahci_identify`, and the seed's two flushes | `loader.asm:1644`, `:1662`; `stage8.asm:7336`, `:11000` |
| The pet calls a live part's `health()`, and is reached from inside the old driver's poll loop | `loader.asm:1595`, `:4308-4312`, `:4324-4363` |
| `part_call` has one region and one saved RSP. The blame line names `i8042` | `loader.asm:4077-4098`, `:4387-4392`, `:4560` |
| The loader ignores notes for slots beyond `SLOT_N`, knows the 7-word shapes and two reasons, and its door loads slot 0 only | `loader.asm:3026-3029`, `:3131-3133`, `:3252-3254`, `:2979-2993`, `:3852-3855` |
| `SLOT_N` is 1. There is one part region and one 16-page pool | `stage8.asm:682`, `:12744-12748` |
| The frozen block in PARTS.md has `SLOTS = ["i8042"]` and two reasons | `stage8/PARTS.md:1078`, `:1275`, `:1297` |
| `parts.py` executes only the fence of "Parsing it cold" | `stage8/parts.py:57-63`, `:176-179` |
| Ring 8c's checker copies the real seed record and pins seed 3. Case (g) keeps `a6f78c3` with the last line's date | `stage8/checkwitness.py:151-152`, `:561-563`, `:584-585`, `:1041`, `:1151`, `:1477-1490` |
| The bench, the plan and the rehearsal are for `i8042`, and frozen. The bench's ESP sits on AHCI port 0 | `stage8/bench.py:32`, `:123-127`; `stage8/rehearse8b.py:43` |
| `hp-day.py` reads only serial, polls every 5 s, and its waits have no time limit. It reads `stage8/out/BOOTX64.EFI`. `--collect` never opens `esp.img` | `stage8/hp-day.py:54`, `:145-162`, `:221-227`, `:248`, `:411-414`, `:467` |
| `part_lookup` needs `part.bin` and `provenance.json` under `germline/molt-<hex>/` | `broker/molt.py:138-160` |
| Ring 8c's gate rewrites `stage8/out/stick.img` and `esp.img` | `test-8c.sh:100` → `test-8b.sh:71-73` → `mkstick.py:129-139` |
| The HP's disk is `S7: disk port 0 488397168 notes 2048 home 34816` | `history/2026-09-18-ring7c-serial.log:11` |
| The twin's AHCI is `00:1f.2`, `8086:2922`. **The HP's is not on record** | `HANDOVER.md:1592`; `history/2026-09-17-ring7c-hp-lspci.log` |
| The twin's notebook walk costs about 0.4 ms a note | `HANDOVER.md:5015` |
| `/usr/include/qemu-plugin.h` is present | the file system |
| Seed 3 is 65,536 bytes. Only `.text` must fit one 2 MB page | `stage8/seed-record.md:18`; `loader.asm:1057-1063` |
| Builder-written code never runs as the owner | `ORCHESTRATION.md:55` |

## What the sealed unit and Kiln change

| The spec says | Here | What the plan does |
|---|---|---|
| Re-check the toolchain | No sudo, no installs | Item 1 records each tool, and a missing one stops the item |
| Test 5, step 2: a duplicate on mlrig | Builder code runs only as germos, and only the owner reads the copy stick | The owner copies the container into `/srv/germos/inputs/hp-8d/` with HP-8d.md's command. The orchestrator copies it into `stage8/out/hp8d-day/`, never `stage8/out/hp8d/` (a passing `checkhp8d.py` deletes that folder whole), and starts `dup8d.py` as germos. mlrig keeps both until the ring closes, never in git or `history/` |
| The copy, the closing check, the flash | Inside the unit, Kiln's guard does not read commands. A refusal would come from this repo's storage bodyguard, which denies any device path in a Bash command | The scripts are written with the Write tool, and the builder never runs them on a device. `stage8/checkhp8d.py` runs as germos against a fake `/sys` and `/dev` root under `stage8/out/`, with fake tools first on PATH. Its command names no device path, and it refuses to run as root |
| Any stick write | Kiln's guard makes every disk but Kiln's own read-only. **No stick can be written on mlrig** | **Every stick write is the owner's, on the HP's live Ubuntu**, through a reviewed script, after `sha256sum -c` passes there. The orchestrator never flashes, never writes a stick, never clears a read-only flag and never changes the guard |
| Files for the live session | One route only | The orchestrator serves one folder holding exactly `hp-copy.sh`, `hp-flash8d.sh`, `copy8d.py`, `stick.img` and `SHA256SUMS`. It is read-only, on mlrig's HP-day address `10.0.2.4`, for the fetch alone. The firewall opens for it and closes straight after. No sshd, no cloud. The exact commands are in HP-8d.md, and the reviewer reads them before item 29 |
| The copy stick on mlrig | Read-only under the guard | FAT32 or exFAT, labelled `GMCOPY8D` (W6). `hp-copy.sh` ends with sync, unmount and power-off |
| `hp-day.py`, run by the owner | The owner's copy has no builder `out/` or `germline/` | The orchestrator copies `BOOTX64.EFI` from item 26's release folder, and the whole `germline/molt-<hex>/` entry from the builder's `germline/`. It checks them against `stage8/HP-8d-mlrig.sha256` and seed 4's line. `esp.img` is not needed. The commands are in HP-8d.md |
| Test 4 carries ring 8c's gate | A 3-hour cap per command | Two commands on one commit, nothing run between them (ruled). Test 4 checks the HEAD and clean tree that the first command recorded |
| Real calls | As germos, after the day's policy check | Items 27 and 28 only, each with `env -u CLAUDECODE` |
| Full-size duplicates | Kiln's only disk | Each is built fresh as a sparse file by `copy8d.py`, never copied, and removed after use. Disk use is recorded |

## The design

### The loader's one opening (decision 1)

Item 17 writes it. The reviewer reads it, the owner gives the word on the reviewed diff, and the orchestrator applies it. It is written for any number of slots.

**Slots, calls and blame.**
- `SLOT_N` becomes 2. Each slot gets its own 64 KB region, its own 16-page pool and its own `part_state`.
- `part_call` takes the slot as an argument. A nested call is refused and counted in an obs page word.
- The blame line names the slot whose region holds the faulting RIP.

**The door, the notes and recovery.**
- The door loads a part by its slot.
- The disk's notes keep the 7-word shapes: `molt disk shadow <b> <boots> <sweeps> <reads>` and `molt disk count <n> <sweeps> <reads> <d>`.
- New demotion reasons: `readback`, `failed`, and `disagree` (W1).
- The recovery table is unchanged. The blamed part is the first slot in shadow or on probation.

**`health()` and the pet.**
- For the disk slot, `health()` is called only at the end of a turn, before the take-back. The pet uses that last answer.
- An obs page word counts calls into the disk part outside a turn, and test 3 requires it to be 0.
- The pet is withheld only on `PxIS.TFES`, `PxTFD.ERR`, or `PxSERR.ERR` bits 11, 10, 9 and 8.
- Recovered bits 1 and 0, and the DIAG bits 16 to 26, are recorded only. `PxSERR` is cleared after every reset.
- **`tco_halt` reads `TCO_TMR_HLT` back.** It runs on every boot, so a failed read-back is printed with `serial_err_line` as `ERR: tco halt did not hold`, and the boot goes on. On a machine whose halt never holds, the line may appear on every boot.

**The gate.**
- One entry, `disk_gate(op, lba, buf)`, used by `blk_rw` and by both seed flushes.
- Before the handover, the boot path's direct callers keep the old driver.
- After the handover, any direct call is a named `ERR:` line, but every `molt` word's notebook walk (deviation 26).
- The handover is at the main loop's first turn.

**Turns.**
- Each part turn begins with `init(svc, port)`.
- **The take-back** is the gate's own bounded stop and idle wait, 500 ms each. Both return a result instead of halting.
- **One port reset** is allowed per failure: a COMRESET, with the staggered spin-up path. It runs when:
  - the stop or the idle wait fails;
  - BSY or DRQ is still set after the stop;
  - the part has failed.
- A failed reset is a named `ERR:` line.
- The port is then reopened the old driver's way.
- Flushes run only on a turn the gate has taken back.

**After every part turn, in shadow and live**, the old driver checks the four key sectors against their boot copies, and checks that the notebook's first free sector is still not a valid record.

**Shadow.**
- **A real read:** the old driver reads into the caller's buffer and the part into buffer B, and the two are compared.
- **A sweep chunk:** 64 sectors. The old driver reads into A and the part into B; then the take-back, the key checks, and A compared with B.
- **A difference:** the old driver reads again.
  - If the disk changed, it writes back only the sectors that differ, from A or from the caller's buffer, and the reason is `readback`.
  - If the disk did not change, the reason is W1's.
  - The note is written, then the demotion.
- **The time limit** is a running total from the 8th chunk. More than 3 times the old driver's time gives `failed`.
- **The fingerprints** of every used sector are checked after each sweep and before every restart.

**Live.**
- After every write by the part, the old driver:
  - reads the sector back;
  - checks the key sectors, the notebook's first free sector, and every fingerprint;
  - updates the fingerprint after each verified write.
- The fingerprints are also checked before every restart.
- **Repairs:** the written sector; the key sectors, from their copies; the home table, from the seed's copy. Then the demotion note, a flush, and the old driver serves the rest of the boot.
- **A failure** (decision 7): the take-back, with a reset if one is needed. The old driver then redoes the command: a read into the caller's buffer, or a write from the caller's bytes followed by its own read-back. The reason is `failed`, and that boot does not count toward probation.

**Damage that cannot be repaired** (a changed note):
1. the old driver writes the demotion note;
2. it flushes;
3. it halts the watchdog and reads the halt back. A failed read-back prints `ERR: tco halt did not hold`;
4. one line goes to the console and raw to serial: `S8: Remove the GermOS stick now: do not restart GermOS; boot the live USB`;
5. the machine halts.

If the TCO halt did not hold, the watchdog restarts the machine onto the changed note. **No refusal below catches a changed note.** The restarted boot reads up to the changed note and appends after it, over later notes. The opening copy is the way back.

**The boot path's refusals: W7 (c), the recommendation.** These are three changes in the loader file this opening touches anyway. Each refusal writes nothing: it prints the plain line on the console and raw to serial, halts the TCO and reads it back (so no reset comes after the refusal), and halts.

1. **`disk_classify` and `disk_select`: a new word, `damaged`.**
   - When sectors 0 and 1 are zero, the loader reads the disk's last sector, LBA N−1 from IDENTIFY.
   - A valid backup GPT header there (`EFI PART`, `MyLBA` = N−1, a correct header CRC-32) makes the disk `damaged`, not `blank`.
   - **The selection order:** a `germos` port first. **If none is `germos` and any port is `damaged`, the boot refuses, even when a blank port exists.** Otherwise the first blank port is chosen and formatted, as today.
   - The `ERR:` line names each port's word, `word_string` gains `damaged`, and the plain line follows it.
   - A truly blank disk, zero at both ends, is still formatted.
2. **`notebook_init`: its fresh-notebook branch.**
   - When the header is not recognised (wrong magic or wrong version, `loader.asm:2228-2232`), the loader reads sectors 1 to 63.
   - Any valid record there means "do not start fresh": the boot refuses.
3. **`home_init`: its format branch.**
   - When the home header is not recognised and any byte of table sectors 1 to 8 is non-zero, the boot refuses.
   - Otherwise the home is formatted, as today.
4. **The notebook and home refusals apply only when `disk_select` recognised the disk as `germos` on this boot.** They never apply after `gpt_write`, which zeroes only sector 0 of each partition. So a disk from an earlier GermOS life, once its first sectors and its end are zeroed, is formatted and starts clean, whatever stale records lie behind.
5. **What this supersedes:**
   - DISK.md's `blank` sentence and its selection rule;
   - NOTEBOOK.md's fresh-notebook rule;
   - HOME.md's formatting of an unrecognised home (`stage6/HOME.md:45-50`);
   - for every disk. PARTS.md's disk section says so.
6. **A consequence for anyone preparing a disk by hand:** its last sector must now be zeroed too.
7. **Measured at item 3, and put to the owner and the reviewer before item 17:** whether a notebook record carries anything that tells a current note from a stale one. If it does, a valid record after a gap in the notebook could also refuse. If not, a damaged note in the middle of the notebook stays a named risk.

**The seed's half** (`stage8/stage8.asm`, unfrozen, in the same proposal):
- the sweep scheduler, a bounded number of chunks per main loop turn, ending with `S8: sweep disk <old ms> <part ms>` raw;
- the health mark, which waits for both 60 s and the sweep;
- the disk slot's service table, built and filled;
- `! molt disk`, with the identity of the AHCI function `disk_select` used;
- `germos disk reset`: a flush, the gate's reset, the four key sectors checked. It answers `order: disk reset ok <ms>` or `order: disk reset failed`;
- `germos tco hold`: the TCO halted and read back, then 45 s with the main loop running and no pet. It answers `order: tco hold ok` or `order: tco hold failed`. The boot then stays unguarded until the program restarts it, and the next boot arms afresh;
- `germos count` for the disk;
- both flushes, through the gate;
- the obs page words: flushes by whose turn, calls outside a turn, refused nested calls, and the recorded `PxSERR` bits.

### When a disk part dies mid-turn (W7)

A part can write damage and then fault, hang, or jam past the reset. No after-turn check runs then. The harm comes from the next boot's own steps: a format, a fresh notebook, or a formatted home. No code of ours can stop a pure hang, because there is no timer interrupt, but its harm can be limited.

**The four options are exclusive.** The owner may also ask for (c) together with (a) or (a2). In that case, every boot that restarts behaves as under (c).

- **(c) Recommended.** The watchdog restart stays exactly as today, so spec.md:68 and :93 hold on every boot.
  - **What the refusals catch:** zeroed first sectors on a disk with a valid backup header; a notebook header that is no longer recognised while records follow it; a home header that is no longer recognised while its table holds entries.
  - **What they do not catch:** a changed note, which is the unrepairable path's damage, a damaged note mid-notebook, or any other change. Those still meet a running boot.
  - For those, `hp-day.py`'s silence stop (below) asks for the stick before the restart, and the opening copy restores.
- **(a)** Once the disk part has had a turn in a boot, `exc_common` and `serial_err` halt the TCO first.
  - A live disk part has turns on every boot. So **any fault anywhere would then leave the HP halted for good, on every later boot**. That ends spec.md:68 and :93 for the machine's life, unless (a) is limited to shadow and probation.
  - Outside an HP day nobody reads serial: the owner sees a frozen screen and power-cycles with the stick in.
  - A pure hang still restarts, as today, onto unrefused damage.
- **(a2)** The TCO is halted for each disk turn in shadow and probation, and re-armed after the turn.
  - Its re-arm must not be a pet that overrides the pet's checks (spec.md:70-75). It must not reset the baselines or print, as `tco_arm` does, and it must not un-halt a timer left "locked". So it needs its own re-arm, which un-halts only a timer this boot armed.
  - It **cannot be proven in the twin**, because QEMU's ICH9 reloads on any `TCO1_CNT` write with the halt bit clear.
  - A fault or a pure hang inside such a turn sits halted, with no reset, until the owner acts. Outside a turn, or after probation, it restarts as today, onto unrefused damage.
- **(b)** Keep the restart, and accept the harm by name.

**Whatever the owner picks:**
- The halt on the unrepairable path is read back.
- **The halt is unproven on the HP's Q77.** The fetch boot proves it once with `germos tco hold`.
- In the disk slot, `hp-day.py` keeps a silence limit in every phase where the disk part can take a turn, the sweep wait included, and stops with "Remove the GermOS stick now".

**The silence limit and the owner's margin.**
- A hang is detected at most L seconds after the last answered poll (polls every 5 s, `hp-day.py:54`). The last pet was at most 1 s before that answer, and the reset comes 30 s after the last pet (`stage8.asm:792`). The restarted boot reaches `disk_select` after T, the HP's reset-to-`S7: alive` time: its power-on self-test and the firmware's boot, read from the 8a to 8c charts.
- So **the owner's margin** to read the line and pull the stick is **M = 29 + T − L** seconds.
- L is three times the longest legitimate gap between answers during a sweep or a turn (item 3), and at least 10 s.
- **Item 3 stops for the owner if M is under 15 s.** That is the time to read one line and pull a stick, and the owner may set another figure.
- HP-8d.md states L, T and M.

### The part's contract (decision 2): PARTS.md's new section

- **The header** is the existing 96 bytes. Offset 24 is `xfer(op, lba, buf, svc)`: op 0 reads, 1 writes, 2 flushes. It answers 0, or one of:
  - 1, beyond the disk;
  - 2, the port would not stop or start;
  - 3, timeout;
  - 4, device error.
- **The service table** is ABI 3's, with these changes:
  - offset 64 holds the sector count, and offset 72 is zero;
  - `pci_write32` refuses everything in shadow;
  - `serial_line` is capped at 8 lines a boot.
- **The rules** are the spec's six, plus two:
  - `health()` touches no port register;
  - completion is observed through PxCI. The wait runs from the issuing write to the first PxCI read that shows the command clear.
- **For the disk slot, it supersedes:** the shadow table; the rule that a shadowed part never acts on the controller; the 60 s health mark alone.
- **For every disk, it supersedes:** the DISK.md, NOTEBOOK.md and HOME.md sentences named under W7 (c).
- **It adds:** the new `S8:` lines, `germos disk reset`, `germos tco hold`, the obs page words, the word `damaged`, and `molt disk disagree <n> <lba> <read|wrote|failed|slow>`.

### The measures (decision 4): `plans/parts/disk.md`

**The test load** is a pinned Python block, run on two scratch disks: a twin-sized one, and a sparse one of 488,397,168 sectors with commands near its end (48-bit addressing).
- Every sector carries its own number.
- The load includes the first and last sector of each partition, one sector past the end, writes with read-backs, and flushes.

**The differential:**
- every read gives the same bytes;
- every failure gives the same code;
- **the final scratch images are identical.**

**The measures:**
- **primary:** the median work per command in instructions, the wait left out, **minus a null harness measured in the same boot**;
- **secondary:** the median wait, the worst work per command, and the size.

Every margin is 5 %. The method is item 2's, or else W3's.

**The threshold:** 3 boots, 3 sweeps, at least 3 real reads, 0 disagreements, then probation of 3 boots. At most 2 candidates.

### Bounding the HP's port handover until the HP day

1. The take-back's waits are capped, and only one reset is tried.
2. The running total catches a slow part within about 8 chunks.
3. Item 3 estimates the HP's sweep time from old charts.
4. `germos disk reset` prints its time, and the day stops unless it answers ok.
5. Each shadow boot prints its sweep totals, and `hp-day.py` stops if the first falls outside item 3's range.

### The HP-day tools and their walls

The tools are reviewed, frozen after review, and on the launcher's watched list.

**The common walls.** Every script:
- finds the HP's disk as **the one** disk matching W2's model and size, and **refuses when none or more than one matches**;
- before anything else, sets and verifies the kernel read-only flag (`blockdev --setro`) on that disk and on each of its partitions.

**`hp-copy.sh --prepare`** (W6):
- exactly one removable USB disk that is neither the live USB nor the HP's disk;
- it refuses any disk already labelled `GMCOPY8D`;
- one key, then FAT32 labelled `GMCOPY8D`.

**`hp-copy.sh --opening <stick mount>`:**
- the target is a removable `GMCOPY8D` disk, not the live USB;
- it opens no block device for writing. The container is a regular file;
- it copies sectors 0 to 67,583 and the last 33, hashing the bytes as they are read. No serial number is written;
- after sync, it reads the file back past the cache, compares, and exits non-zero on a mismatch;
- it ends with sync, unmount and power-off.

**`hp-copy.sh --closing <opening container>`:**
- it opens the opening container read-only and never writes it;
- it writes the closing copy as a new file;
- `copy8d.py --compare` checks every note and home entry from before the ring, plus sectors 0 to 33 and the last 33;
- it ends as `--opening` does.

**`hp-flash8d.sh stick.img`:**
- the read-only wall comes first;
- it refuses while any `GMCOPY8D` disk is present, mounted or not;
- its target is exactly one removable disk that is neither the live USB nor the HP's disk;
- it checks the image against `SHA256SUMS`, asks for one key, writes, compares, and powers the stick off.

**`copy8d.py`** is the pure logic: the container's format and fingerprint, duplicates, the comparison, and **the check of the HP's backup header by (c)'s rule** (`EFI PART`, `MyLBA` = N−1 with the HP's N, the CRC). **`copy8d.py --compare` and `dup8d.py` print no note text.**

## The acceptance tests

`stage8/test-8d.sh` (executable), `stage8/checkmolt8d.py` and `stage8/checkhp8d.py` are written first and frozen at item 16.
- Mock, stub and fake roots only: no token is spent.
- Every run is logged to `stage8/out/gate-8d.log`, ending `8d gate: PASS|FAIL`.
- The gate refuses to start while 9997, 9998 or 9999 is held.
- **Two commands on one commit, with nothing run between them:** `./stage8/test-8d.sh 1 2 3`, then `./stage8/test-8d.sh 4`.
- Duplicates are full-size sparse files, never copied and removed after use.
- No container, duplicate or note text goes into git or `history/`.

**Test 1: documents and refusals.** Red until items 19, 22 and 23.
- The two sections read cold, with their worked examples reproduced. The plan parsed cold, its test load hashed.
- A disk header checked by its slot. The earlier refusals hold.
- `parts8d.py` reads disk notes, and `parts.py` still reads i8042's.
- **`copy8d.py`:**
  - a changed note, home entry, key sector or backup-table sector is caught;
  - notes appended after the copy pass;
  - a short container is refused, and so is a hash mismatch;
  - the backup-header check passes on a good header and fails on a planted one;
  - no note text is printed.
- **`checkhp8d.py`, on fake roots:**
  - none, or more than one, matching disk is refused;
  - the read-only flag is set and verified on the disk and each partition before any read or write;
  - no block device is opened for writing, except the flash's one target and the prepared stick;
  - a non-removable target and the live USB are refused;
  - the opening copy reads back past the cache, exits non-zero on a mismatch, and ends with unmount and power-off;
  - `--closing` leaves the opening container byte for byte, and compares sectors 0 to 33 and the last 33;
  - the flash refuses while a `GMCOPY8D` disk is present, mounted or not;
  - `--prepare` refuses an existing `GMCOPY8D` disk and needs its key.

**Test 2: the pipeline, mocked, on ports 0 and 1.** Red until item 19.
- `fast` beats. `slow` gets `the generic stays`.
- `wrong` fails the differential. `stray` fails on the final images.
- `hang` fails the rehearsal. `liar` is refused at the door.
- The load also runs on the HP's geometry.

**Test 3: shadow to live in the twin, with `dd052b56e8cee593` live.** Red until items 17, 18, 21 and 24.

- **(a)** `disk-good`, driven by `hp-day.py --slot disk --twin`: the sweeps, `germos disk reset` ok, `germos tco hold` ok, the take, probation. Every write is read back, flushes happen only on the old driver's turn, and there are 0 calls outside a turn.
- **(b)** `shadowwrite`, `offbyone`, `zapnb` and `jam` are each caught, repaired and demoted. **`hangsweep`** (a pure hang mid-sweep, no write) runs through `hp-day.py --twin`. The silence stop "Remove the GermOS stick now" must come within L + 7 s of the last answered poll. Then:
  - under (c), (a) and (b): the watchdog restart and `S8: recovery disk watchdog` (deviation 1);
  - under (a2): halted, no reset within 45 s; then two cold restarts and `S8: recovery disk unhealthy`.
- **(c)** `zapnote` and `farwrite` take the unrepairable path: the line on the console and on serial, the halt read back, no reset within 45 s. In the disk slot, every `hp-day.py` stop except the planned end begins "Remove the GermOS stick now", then says to boot the live USB and run `hp-copy.sh --closing` first. This is checked on:
  - the damage line;
  - an `ERR:` line;
  - a closed serial line;
  - an unanswered order;
  - silence;
  - a reset loop.

  Esc and `! molt undo` are offered only after that check passes.
- **(d)** Each fixture runs in a live probation turn. "Compare" means the host's `copy8d.py --compare` against the disk as it stood before the fixture.

  | Fixture | (c) | (a) | (a2) | (b) |
  |---|---|---|---|---|
  | `fault` (`ud2`, no write) | `ERR: exception 6 in part disk +0x…`, the watchdog restart, `S8: recovery disk watchdog` | no reset within 45 s; two cold restarts, then `S8: recovery disk unhealthy` | as (a) | as (c) |
  | `keyfault` (zeros sectors 0 and 1, then `ud2`) | the restart, then the `damaged` refusal; no reset within 45 s after the refusal; the disk byte for byte as the damage left it | no reset within 45 s; the compare reports sectors 0 and 1 | as (a) | the restart formats the disk, and the compare reports it |
  | `homefault` (zeros LBA 34816, then `ud2`) | the restart, then the home refusal; no reset within 45 s after it; the disk unchanged after | no reset within 45 s; the compare reports LBA 34816 | as (a) | the restart formats the home, and the compare reports it |
  | `zaphang` (zeros the notebook's first sector, then spins) | the restart, then the notebook refusal; no reset within 45 s after it; the disk unchanged after | the restart starts a fresh notebook, and the compare reports it | halted, no reset within 45 s; the compare reports the zeroed sector | as (a) |

- **(e)** `misread`, by W1.
- **(f)** Continuity and the boot path:
  - a full-size sparse disk made by seed 3, booted on the new build, gives `S8: part i8042 live dd052b56e8cee593`;
  - **a truly blank full-size disk is still formatted**;
  - **a disk from an earlier GermOS life**, with sectors 0 and 1 and its last 33 sectors zeroed, but stale notes and home entries inside, is formatted and boots clean, with no refusal;
  - a twin with one blank and one `damaged` port refuses;
  - seed 3's first-boot cases still pass.
- **(g)** `dup8d.py` on a synthetic HP-shaped container:
  - PASS;
  - FAIL when seed 4 reads a note differently;
  - a short container and a hash mismatch are refused;
  - the container is left unchanged;
  - no note text is printed;
  - the backup-header check is reported.
- **At the end:** earlier notes unchanged, the partition table intact, the stick's tables unchanged.

**Test 4: the witness, the bodyguard and the regressions.** Red until item 20.
- The witness agrees on a canned disk part, and catches a planted one.
- The frozen paths are protected, and the payload table shows 0 wrong.
- Then `./stage8/test-8c.sh` runs whole.

**Test 5: the owner, on the HP.** Item 29.

## Every deviation from the spec

| # | Deviation | Reason |
|---|---|---|
| 1 | The twin's `hangsweep` gives `recovery disk watchdog` under (c), (a) and (b) | The twin keeps the watchdog's evidence |
| 2 | `readback`, `failed`, and W1's `disagree` | Decision 1, and W1 |
| 3 | The threshold fields are boots, sweeps and real reads, with a floor of 3 real reads (the calculator) | Keys and packets mean nothing for a disk |
| 4 | Service table offsets 64 and 72; the shadow table superseded for the disk slot | Bounds without IDENTIFY; the part acts in its turns |
| 5 | Completion is read from PxCI, and `health()` touches no register | Decision 4 |
| 6 | The TCG plugin: its C source frozen, its `.so` built in `out/` (accepted) | The wait seen from outside |
| 7 | The bench's ESP moves off AHCI | It sits on port 0 today |
| 8 | The gate is two commands (accepted) | The 3-hour cap |
| 9 | A fourth freeze opening, `checkwitness.py` (W4) | Seed 4's line |
| 10 | Test 3 drives `hp-day.py --twin` | The owner's tool is proven by a frozen test |
| 11 | The W2 errand before the grow | The identity is needed |
| 12 | `dup8d.py` runs as germos and boots seed 3 too | Builder code never runs as the owner; "the same as seed 3" |
| 13 | The unrepairable path ends in a halt, with the TCO's halt read back | Nothing more may write |
| 14 | `zapnote` takes the unrepairable path | A changed note cannot be repaired |
| 15 | The turn checks include the notebook's first free sector, and fingerprints are checked in shadow too | Spec lines 12 and 92 |
| 16 | The flash and the prepare run on the HP's live Ubuntu, through reviewed scripts | mlrig cannot write a stick |
| 17 | The grow's rehearsal runs with i8042 live; the witness's does not | Spec line 125 |
| 18 | Obs page words | Proof, and the HP's link noise |
| 19 | The pet is withheld only on the named errors | `stage8/spec.md:75` |
| 20 | The loader and its `stage8.asm` half go in one commit, after the owner's word | No broken build |
| 21 | `--max-calls 2` (W5) | Decision 10 |
| 22 | `hp-day.py`'s stops say: remove the stick, closing check first | The opening copy is the only way back |
| 23 | **The unrepairable line's wording.** Spec-8d:120 says "do not restart GermOS: remove the GermOS stick and boot the live USB". The plan prints `S8: Remove the GermOS stick now: do not restart GermOS; boot the live USB`, on the console and raw to serial | The stick comes first, before any restart |
| 24 | **W7 (c):** `damaged` (refused even beside a blank port), the notebook refusal, the home refusal, the latter two only on a disk recognised as `germos` that boot. This supersedes DISK.md's `blank` and selection sentences, NOTEBOOK.md's fresh-notebook rule, and HOME.md's home format, for every disk | A restart's harm comes from the boot's own destructive steps |
| 25 | `germos tco hold`, and the silence stop with its stated margin | To prove the halt on the Q77 once, and to warn before a watchdog restart |
| 26 | Every `molt` word's notebook walk (`molt_scan`) is read by the old driver alone, around `disk_gate`, in shadow and live; in shadow those reads are made once, not twice (stage8/spec.md:117; spec-8d.md:72 and 194, decision 3) | The owner's word of 16 December (option b): the walk in one turn through the gate widened the poll gap past L's sizing rule |
| 27 | At `germos restart` the disk part's turns end before the fingerprint check; that check's reads, the count notes and all later disk work are the old driver's (stage8/spec.md:117; spec-8d.md:93 and 103; ruling D) | The owner's word of 25 December: nothing looked for a stray write made during or after the check |
| 28 | Sitting 2's last live boot ends with the GermOS stick out and `germos restart`, not the power button | The owner's word of 25 December ("Yes, stick out, then one more restart"): a boot ended by the power button gets no last fingerprint check |

## Conventions for every item

- One item per run and one commit per item, via `git commit -F`. HANDOVER goes in the same commit.
- A frozen file is never edited. Write the diff unapplied under `stage8/out/`, and stop.
- Two honest attempts per obstacle. A gate that is red twice on one item is a stop.
- **Records:** item 26 adds seed 4's line, and item 28 adds the witness line. Item 27 writes the germline, `history/` and `stage8/HP-8d-mlrig.sha256`.
- QEMU only, with disks as files under `out/`. No `qemu-img`. Duplicates are never copied.
- A block that does not say how to comply ends the item, quoted word for word.

## Part 1: the machine and the probes

**Item 1: the machine on the stock kernel.**
- `uname -r` and every tool's version go into `stage8/out/toolchain-8d.log`: QEMU with `-plugin`, OVMF, netcat, xxd, both NASM 3.02 builds, mtools, Python, gcc, and `timeout`'s exit 124.
- The `claude` CLI's `--help`, read for its effort setting. No call is made.
- The ports, the `out/` folders, and `parts.py --seed` on all four seeds.
- `./stage8/test-8c.sh`, run whole and alone.
- **Any failure stops the run.**

**Item 2: probe A, the disk counts.**
1. A draft bench: the scratch disk on port 0, the ESP off AHCI, `-icount`, and a harness around the old driver.
2. Five runs, with and without a host load.
3. The plugin's work and wait: does the work repeat exactly?
4. A part that polls tightly must not gain from it.
5. How much of the pool is used.
6. `disk-good` against a host model.
7. The HP's geometry.
8. For the record only: whether the twin ever shows BSY mid-command.
- **Stop (W3)** if nothing repeats exactly.

**Item 3: probe B, the sweep, the handover, the fingerprints, the margin and the duplicate.**
1. The sweep in the twin with a draft part taking turns: each side's totals, the handover's cost, and how long a shadow boot takes.
2. The time limit's start chunk.
3. The fingerprint cost at 0, 355 and 1,250 notes, and at the HP's note count.
4. The HP's sweep time, estimated from the charts in `history/`.
5. **The silence limit and the margin:**
   - the longest legitimate gap between answers, during a sweep and during a turn, in the twin and estimated for the HP; this gives L;
   - T, the HP's reset-to-`S7: alive` time, from the 8a to 8c charts: ring 8a's watchdog resets, and the restarts of rings 8b and 8c;
   - M = 29 + T − L.
   - **Stop for the owner if M is under 15 s.**
6. A sparse full-size disk formatted by seed 3, with dd052b56 live.
7. The twin with the disk on port 0.
8. **For W7 (c):**
   - whether a note tells current from stale (the question under (c), point 7);
   - the cost of reading each blank-looking port's last sector, and of the notebook's and the home's extra reads.
9. Disk use per gate.

**Item 4: probe C, the frozen readers and seed 4's line.**
1. Draft sections, in a scratch `git archive` tree, against `parts.load`, `--example`, and test 1 of 8a, 8b and 8c.
2. A draft fifth seed line in a scratch record.
3. **Every frozen checker's blank disks, from ring 7a on.** Each must be a fresh all-zero file, never an image with only its first sectors zeroed. Otherwise (c) needs the owner's word on that checker.
4. The hook's verdict on every new command shape.
- The item writes the unapplied `checkwitness.py` diff, with (g).
- **STOP** for the orchestrator and the owner: **W1 to W7** and the errand.

## Part 2: the documents, the pre-registration and every test

- **Item 5:** `plans/parts/disk.md`, with W2's identity, and the held-out generator's draft swept over 100 seeds.
- **Item 6:** the PARTS.md disk section proposal, with W7's superseded sentences. **Needs W1 and W7.**
- **Item 7:** the WITNESS.md disk section proposal: 4,000 held-out operations, compared **by operation index**.
- **Item 8:** the fixtures:
  - `disk-good`;
  - `fast`, `slow`, `wrong`, `stray`, `hang`, `liar`;
  - `shadowwrite`, `offbyone`, `zapnb`, `zapnote`, `farwrite`, `jam`, `hangsweep`, `fault`, `keyfault`, `homefault`, `zaphang`, `misread`.
- **Item 9:** `bench-disk.asm`, `bench-disk.py`, and the plugin's source.
- **Item 10:** `rehearse8d.py`.
- **Item 11:** `test-8d.sh` (executable, so the launcher stops), `checkmolt8d.py`, `parts8d.py`, and `checkhp8d.py` with every case of test 1. Red. **Needs W6.**
- **Items 12 to 14:** tests 2, 3 and 4. Red. **Item 13 needs W7.**
- **Item 15: the draft.** Private drafts under `out/probe8d/draft/`, run through `DISK_8D_DRAFT`, show that every clause of tests 1 to 4 can pass. Expectations are corrected before the freeze.
- **Item 16: the freeze proposal.** **STOP:** the reviewer, then the owner's hand for the openings, then the orchestrator applies.

## Part 3: the loader opening

**Item 17: the loader change. Needs W7.**
- It writes the whole proposed `loader.asm`, the diff, the `stage8.asm` half, and the list of direct callers.
- It names every change:
  - the gate, the turns and the take-back;
  - `part_call`, the blame line, the pet, and `tco_halt`'s read-back;
  - for (c): `disk_classify` and `disk_select` (`damaged`, the backup-header read, the selection order), `word_string`, `notebook_init` (sectors 1 to 63), `home_init` (table sectors 1 to 8), the "recognised as `germos` this boot" condition, and the refusal line;
  - under (a) or (a2), those paths, and (a2)'s own re-arm.
- In a scratch tree it runs tests 1 and 3, ring 8a's whole gate, and seed 3's first-boot cases.
- **STOP:** the reviewer reads it at disassembly level.
- **STOP:** the owner's word on the reviewed diff.
- **STOP:** the orchestrator applies it in one commit.

**Item 18: after the apply.** The build, `./stage8/test-8c.sh` whole, and test 3(f). A loader defect stops the ring.

## Part 4: the host side

**Item 19:** `molt.py` (`--grow disk`, the mocks, `--max-calls`) and the disk brief. These are watched tools, so the launcher stops. Tests 1 and 2 green.

**Item 20:** `witness.py disk`, with `--max-calls`. Test 4's witness cases green.

**Item 21:** `hp-day.py --slot disk`. A watched tool, so the launcher stops. It:
- refuses to run as root;
- stops unless `germos disk reset` and `germos tco hold` answer ok;
- waits for the sweep line;
- **keeps the silence limit L in every phase where the disk part can take a turn, the sweep wait included**;
- stops on repeated resets;
- at every stop but the planned end, says **"Remove the GermOS stick now. Do not restart GermOS. Power the HP off, boot the live USB and run `hp-copy.sh --closing` first."** Esc and `! molt undo` are offered only after that check passes;
- never suggests a power cycle otherwise; its one power-button request stays after the guest's own `order: reset failed`, which follows a flush;
- reminds the owner of the notes and the calculator;
- keeps the witness gate.

Test 3 green.

**Item 22:** `copy8d.py`, with the backup-header check, and `hp-copy.sh` (`--prepare`, `--opening`, `--closing`). **STOP:** the reviewer, then the freeze and the watched list.

**Item 23:** `hp-flash8d.sh`. The same stops.

**Item 24:** `dup8d.py`, which also reports the backup-header check. Test 3(g) green.

**Item 25: the whole gate and the paperwork.**
- The two commands, nothing run between them.
- CLAUDE.md's line (a launcher stop), GATES.md, README.
- `stage8/HP-8d.md`, with the exact commands for:
  - mlrig's address, firewall and serial access;
  - the orchestrator's serve and its close;
  - the live session's `10.0.2.x/24` address, its one plain `wget` fetch line, and `sha256sum -c SHA256SUMS`;
  - the owner's copy of the container into `/srv/germos/inputs/hp-8d/`;
  - the orchestrator's copy-and-check commands.
- HP-8d.md also states L, T and M.
- **The reviewer reads all of it before item 29.**
- **STOP: green pending the oracle.**

**Item 26: seed 4's line and the release folder.**
1. The line comes from a rebuild, naming item 25's commit. W4 must be applied first.
2. `stick.img` is made once.
3. **Before test 4 runs:** `stick.img`, `BOOTX64.EFI`, `hp-copy.sh`, `hp-flash8d.sh` and `copy8d.py` are copied into `stage8/out/release-8d/`. The item first shows that no gate or tool names that folder.
4. `stage8/HP-8d-SHA256SUMS`, served as `SHA256SUMS`, lists exactly the four served files by base name. `stage8/HP-8d-mlrig.sha256` lists `BOOTX64.EFI`. HP-8d.md gets the hashes.
5. Test 4 again. The release folder must be byte for byte unchanged after it.
6. The launcher stops.

## Part 5: the real runs and the HP

**Item 27: the real grow**, after the day's policy check. It writes the germline, `history/` and the entry's two lines in `stage8/HP-8d-mlrig.sha256`. No record line.

```
env -u CLAUDECODE python3 broker/molt.py --grow disk --model claude-opus-5-5 --max-calls 2
```

- `beats`: the launcher stops.
- `the generic stays`: stop. The plan may be amended once.

**Item 28: the real witness**, after the day's policy check, with a 90-minute budget. Its line goes into the record, and the launcher stops.

```
env -u CLAUDECODE PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py disk --model claude-opus-5-5 --max-calls 2
```

**Item 29: the HP day.** One sitting of about 1.5 to 1.75 hours, with the owner present.

**Before the day:**
- the errand is done, **and** W6's route is ready: the prepare script, or the stick prepared on another machine;
- the reviewed mlrig commands are applied;
- the serve folder is filled from the release folder, and `sha256sum -c` passes there;
- `BOOTX64.EFI` and the germline entry are in the owner's copy, checked.

**The sitting:**
1. **The opening copy.**
   - The HP boots the live USB. The folder is served and fetched, and the firewall closes.
   - `sha256sum -c SHA256SUMS` passes, and `SHA256SUMS`'s own hash matches the one the orchestrator shows in chat. **STOP** on any difference.
   - With only the copy stick plugged in: `sudo bash hp-copy.sh --prepare` (if W6 chose it), then `sudo bash hp-copy.sh --opening <mount>`. **STOP** on a non-zero exit.
2. **The duplicate check on mlrig.**
   - The owner copies the container in with HP-8d.md's command, and the orchestrator runs `dup8d.py`. **STOP** unless it passes.
   - **If the HP's backup header fails (c)'s check, the owner is told before the flash that (c) gives no cover for sectors 0 and 1 on this disk**, and decides whether to go on.
3. **The flash.** The copy stick is unplugged. Then `sudo bash hp-flash8d.sh stick.img`. **STOP** on a mismatch.
4. **The fetch boot**, from the GermOS stick, with `hp-day.py --slot disk` running:
   - i8042 live;
   - `germos molt disk`;
   - `germos disk reset` ok;
   - `germos tco hold` ok: the Q77's halt proven once. A reset here stops the day;
   - then a restart.
5. **Three shadow boots**, each with its sweep line, a calculator launch and the health mark, under the silence limit.
6. **The take.**
7. **Three live boots**, with at least 20 notes typed and probation reaching 3/3. The last one ends with the GermOS stick out and `germos restart` (deviation 28).
8. **The closing check, in a fresh live session.**
   - The folder is served and fetched again, and both hash checks pass again.
   - Then `sudo bash hp-copy.sh --closing <opening container>`.
   - **Any difference:** the ring stops, GermOS is not booted on the HP again, and putting the copy back is the owner's decision, by a second reviewed script.

Then the owner's word. mlrig keeps the opening container until the ring closes.

**Item 30: the closure.**

## Real calls

| Item | Calls | What |
|---|---|---|
| 27 | 2, by `--max-calls 2` (up to 6 only with W5's word) | the grow, 900 s a call |
| 28 | 2, the same | the witness, 90 minutes |
| gates and probes | 0 | |

## The stops

1. This plan: the reviewer, then the orchestrator.
2. Item 1 failing.
3. Item 2 (W3).
4. Item 3: the margin M under 15 s.
5. Item 4: W1 to W7 and the errand; a frozen checker whose blank disk conflicts with (c).
6. Item 6: W1 and W7.
7. Item 11: the executable mode, and W6.
8. Item 13: W7.
9. Item 16: the freeze and the openings.
10. Item 17: W7, the reviewer, the owner's word, the apply.
11. Item 18 red.
12. Items 19 and 21: watched tools.
13. Items 22 and 23: the reviewer, the freeze, the watched list.
14. Item 25: CLAUDE.md, the reviewer on HP-8d.md, green pending the oracle.
15. Items 26 to 28: the launcher.
16. Item 29: every stop of the day.

## Verification

- The two gate commands, on one commit with nothing run between them, each end `8d gate: PASS`.
- `parts.py --seed` agrees on all five seeds.
- The grow ends `beats`, and the witness ends `witness: agree disk <sha16>`.
- On the HP: `germos tco hold` ok, probation 3/3, and the closing check unchanged.

## Risks

| Risk | Likelihood | What absorbs it |
|---|---|---|
| The part does not beat, and more so with 2 calls | High | One amendment; W5 |
| The counts do not repeat | Medium | Item 2 |
| The gates run too long | Medium | Item 3; the two commands |
| The fingerprint checks stall typing | Medium | Item 3 measures it, and the owner is told |
| The HP's handover is slow, or its link is noisy | Medium | The bounds above; recovered bits are only recorded |
| **A part writes damage, then faults, hangs or jams, and the restart meets it** | Low, serious | **(c):** the boot refuses zeroed first sectors on a disk with a valid backup header, an unrecognised notebook header with records behind it, and an unrecognised home header with table entries behind it. It writes nothing and lets no reset follow. A changed note, a note damaged mid-notebook, or other damage still meets a running boot: the silence stop asks for the stick within the margin M, and the opening copy restores. **(a):** no restart after a fault, but the HP halts for good on any later fault unless (a) is limited; a pure hang restarts onto unrefused damage. **(a2):** no restart during a turn, but it cannot be proven in the twin. **(b):** the harm is accepted |
| The HP's backup header does not pass (c)'s check | Unknown | Step 2 tells the owner before the flash |
| The TCO halt does not hold on the Q77 | Unknown | It is read back; `germos tco hold` proves it at the fetch boot; (c)'s refusals do not depend on it |
| The wrong stick is written | Low, serious | The scripts' walls; the read-only flag on the HP's disk and its partitions |
| A stray write | Low, serious | Read-backs, turn checks, the opening copy |
| Ring 8c's gate pins seed 3 | Certain | W4 |
| Correlated mistakes | Certain | The old driver referees |

## For the orchestrator

1. **W1 to W7 go to the owner at item 4's stop.** W6 must be settled before item 11, and W7 before items 6, 13 and 17. W7 (c):
   - keeps spec.md:68 and :93 whole;
   - adds three refusals to the boot path;
   - changes DISK.md's, NOTEBOOK.md's and HOME.md's first-boot rules for every disk, so a disk prepared by hand must have its last sector zeroed too.
2. **Item 3 may stop the ring on the margin M** (29 + T − L, against 15 s). The figure is the owner's to change.
3. **The HP's AHCI identity and disk model** are nowhere in the repo. Item 5 waits for the errand.
4. **The serve is the orchestrator's.** It is read-only, on `10.0.2.4`, and happens twice on the day. The live session needs a `10.0.2.x/24` address, and that command is in HP-8d.md for the reviewer.
5. **The owner's copy on mlrig** gets `BOOTX64.EFI` from the release folder and the whole `germline/molt-<hex>/` entry, both checked. `esp.img` is not needed.
6. **The orchestrator never flashes,** writes no stick, clears no read-only flag and changes no guard. It reads the guard and the scripts, and tells the owner.
7. **This ring has four freeze openings:** the two document sections, `loader.asm` (after the owner's word on the reviewed diff), and `checkwitness.py`.
8. **The effort setting** is recorded at item 1 and settled before item 27.
9. **The sitting** takes about 1.5 to 1.75 hours, an estimate. That includes two serve windows, about 15 minutes for the duplicate check, and the 45 s of `germos tco hold`.