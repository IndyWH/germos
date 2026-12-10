# Ring 8d — the disk · short spec

**Approved by the owner, 10 December 2026: all twelve decisions as recommended** ("All as recommended", in the Kiln session that morning). Draft 4, revised after the reviewer's third and fourth passes; reviewer GO the same day. Drafted by Claude (the Kiln operator) on Opus 5.5. Cowork no longer writes GermOS specs (your ruling of 29 November 2026); the reviewer reads every draft before you do. The sources are listed at the end.

## In short

Ring 8d grows a new disk driver for the HP and puts it to work. It is the first grown part that touches stored data. A wrong keyboard part mistypes a key; a wrong disk part can damage your notes. So most of this ring is about safety: how two drivers share one disk, how every write the part makes is checked and repaired, and how your notes are copied before anything starts.

In this spec, **the old driver** means the seed's own generic disk driver, the one GermOS uses today.

> **What could hurt the HP's notes:** a grown part writing the wrong sector, or a write cut short by a hang or a reset. A damaged first sector of the notebook makes the machine start a fresh, empty notebook, and a damaged note cuts off every note after it.
> **What protects them:** a copy of everything GermOS keeps on the HP's disk, made before the first shadow boot (decision 8); every write by the part read back at once and repaired by the old driver; the key sectors checked after every turn the part has; fingerprints of every used sector taken at boot; the seed never asks the part to write in shadow.
> **What does not protect them:** the charts in `history/`. They are incomplete: trial two's first sitting exists only on the HP's own disk. And the no-writes rule is a request to the part, not a lock: a part runs with full power and could ignore it.

## What this ring proves

**The machine keeps what it grows with code it grew.** Done when:

1. A `disk` part, grown by the real backend from its pre-registered plan and keyed to the HP, beats the old driver in the twin by the plan's rule.
2. It passes its shadow threshold on the HP with **zero disagreements**.
3. The witness agrees: `witness: agree disk <sha16>`.
4. It runs live after a reboot and through probation, with **every write it makes read back and matched**.
5. Every note and every home entry on the HP from before the ring is unchanged byte for byte, shown by the closing check (decision 12).
6. Your word.

## What this ring starts from

- **Seed 3** (65,536 bytes, NASM 3.02), with one live part: the keyboard and mouse part `dd052b56e8cee593`, live since 9 November and witnessed `agree` on 30 November.
- **Ring 8b's pipeline:** the grow, the bench in the twin, the rehearsal, shadow, the take, probation. At most 2 candidates a grow.
- **Ring 8c's witness**, and the take gate in `hp-day.py`.
- **The old driver**, inside the frozen loader. It sends one sector per command. On any error it prints a named `ERR:` line and stops the machine. It never returns a failure.
- **The disk layout:** the notebook partition (32,768 sectors) and the home partition (32,768 sectors). On the HP, the disk sits on port 0.
- **mlrig now runs CachyOS's stock kernel 7.3.8-1**, not the Kiln kernel HANDOVER names. The plan's first item re-checks the toolchain.
- **Seed 4 is needed whatever you decide:** the disk slot joins the slot table, so there is a new seed, a new stick, and one flash by your hand.

## The shape

### The loader is involved, whichever way (decision 1)

The loader was frozen for one slot. Four facts make that matter:

- its door loads only the keyboard's part, and any other slot's part is only judged;
- every disk read and write in the machine goes through the loader's own disk code;
- its note reader ignores notes for any slot beyond the first, and understands only the keyboard's note shapes;
- it accepts only two reasons for a demotion, `watchdog` and `unhealthy`.

Raising the slot count from 1 to 2 changes the loader's assembled bytes, even with its text untouched. This spec counts that as touching the loader. Decision 1 chooses how.

### The part's contract (decision 2)

The part keeps the existing 96-byte header with its three entries:

- **`init(svc, port)`** brings up the port the seed chose. The part never chooses a disk.
- **`xfer(op, lba, buf, svc)`** moves one 512-byte sector: 0 reads, 1 writes, 2 flushes. It answers 0 for success, or a non-zero code for a named failure.
- **`health(svc)`** answers 0 if the last command finished without error. The seed checks the port's error register as well.

The contract's rules:

- allocate its memory once, on the first `init` (the slot's 16 pages are never given back);
- never reset the whole controller;
- never touch another port's registers;
- never turn on interrupts;
- never reset the disk's link in `init` (it runs over a thousand times a boot in shadow);
- never write unless the seed asks it to (a request: it cannot be enforced).

The contract is a new section of PARTS.md, added at the freeze, which is a freeze opening by your hand. For the disk slot, this section replaces two rules of PARTS.md:
- that a shadowed part must never act on the controller (it acts during its turns);
- that the health mark is taken 60 seconds after the keyboard is ready (it now also waits for the sweep).

### The disk gate: one way in for every disk access

After the handover, every disk access goes through one seed entry point, **the disk gate**. That includes notes, the home table, flushes, and the flush before every restart.

The disk gate decides whose turn it is. The old driver's flush runs only on a turn the gate has taken back, with the port reopened the old driver's way. Without this rule, the controller could re-run the part's last command, from a buffer since reused, against an old sector.

The gate resets the port only after a part has failed, or when the port will not stop (decision 7). An ordinary take-back, such as after each read-back, is not a reset.

A gate test proves all of this.

### Shadow: taking turns (decision 3)

The old driver owns the port. In shadow, the part gets turns:

- **The sweep.** Before the health mark, the seed reads both partitions in chunks of 64 sectors. For each chunk:
  1. the old driver reads it into the seed's buffer A;
  2. the disk gate hands the port to the part, and the part reads the same chunk into buffer B;
  3. the gate takes the port back;
  4. the old driver checks the four key sectors (below);
  5. A and B are compared byte for byte.
- **A disagreement.** No other disk access happens while a chunk is being checked. The old driver re-reads the chunk. If the disk itself changed, the part wrote during its turn: the old driver writes back only the sectors that differ, from buffer A, because the seed holds the correct bytes. Only then is the disagreement note written, and the part is demoted.
- **The time limit.** The old driver's own sweep time, port start-ups included, is measured on the same boot. If the part's turns, port start-ups included, take more than three times that over the whole sweep, it counts as a part error.
- **After the sweep, and before each restart,** the fingerprints of every used sector are checked (below).
- **Real reads.** Every read the machine makes after the handover is also made twice, once by each driver, as the stage spec says.
- **Stop at the first problem.** The first disagreement or part error is written down, and the part gets no more turns that boot.
- **The health mark waits for the sweep.**

The checks cost about 4,000 extra reads per sweep, against the sweep's own 131,072.

Under decision 1's recommendation, a part that hangs mid-sweep makes an unhealthy boot. After two unhealthy boots, the existing recovery rules demote it at the start of the third. Under the alternative, they never see it.

### The live part's writes (decisions 6 and 7)

Live, the part does the machine's disk work.

**What is checked, after every write by the part:**
- the disk gate takes the port back, and the old driver reads the written sector back;
- the old driver checks the four key sectors against copies taken at boot: the disk's first two sectors, and the first sector of each partition;
- at boot, the seed takes a fingerprint of every used sector: the notes written so far and the home table. At each read-back the old driver checks them, so a stray write to an unknown place is found within the boot. That costs one read per used sector: several hundred today, more as the notebook grows. The plan measures it before it is frozen.

**What is repaired:**
- a written sector that does not match is rewritten at once by the old driver;
- a changed key sector is restored from its boot copy;
- a damaged home table is restored from the seed's own copy, which it keeps in memory;
- the part is demoted at once. The demotion note is written by the old driver, then the disk is flushed, and the old driver serves for the rest of the boot.

**If damage cannot be repaired** (a changed note, for example), the seed:
1. writes the demotion note with the old driver;
2. flushes the disk;
3. stops the watchdog;
4. shows one plain line: **do not restart GermOS: remove the GermOS stick and boot the live USB**.

The HP-day program stops sending orders until the disk has been compared with the opening copy (decision 8).

**Why repair, and why at once.** Damage left in place does its harm at the next boot, and the HP-day program sends restarts by itself:
- a damaged first sector of the notebook makes the machine start a fresh, empty notebook;
- a damaged first sector of the home partition empties the home table;
- zeros in the disk's first two sectors make the disk look blank, and a blank disk is formatted;
- a stray write in the middle of the notebook ends the notebook there, and later notes are written over the ones after it.

The seed only flushes at a few moments today: when a sitting is saved, and before a restart. So every repair and every demotion note is flushed at once.

**Why four key sectors are enough.**
- The disk's first two sectors are the protective boot record and the partition table's header.
- Damage to the rest of the table (sectors 2 to 33) makes the disk unrecognisable, and an unrecognisable disk stops the machine rather than being written.
- The two partition headers guard the notebook and the home table.
- Parts and apps are covered by their own hashes: a damaged one is refused, never run.
- The notes and the home table are covered by the fingerprints.

### What only the HP-day program and you can catch

Some failures happen after the health mark: a part, live or in shadow, that hangs on a real read or write; a reset in the middle of a write; or a port reset that itself fails, which stops the machine with a named line. The recovery rules only look at boots without a health mark. The HP does not keep the watchdog's evidence across a reset. So such a part could cause a loop: reset, healthy mark, hang, reset.

The HP-day program watches the chart, sees repeated resets, stops sending orders and says so plainly. You break the loop with Esc held at power-on, then `! molt undo`.

### The measures (decision 4)

Pre-registered in `plans/parts/disk.md` before the grow. The part must beat the old driver by at least 5 % on the main measure, with no other measure worse by more than 5 %.

- **The test load:** a fixed script of reads, writes, read-backs and flushes on a scratch disk image, never on real notes. Every sector of the scratch image carries its own number, so a read of the wrong sector cannot pass on zeros. It includes the first and last sector of each partition, and a sector past the end.
- **The bench's old driver** runs inside a harness that turns its `ERR:` stops into returned codes, so both drivers can be compared on failures too. The real old driver still stops the machine on an error.
- **The differential:** both drivers run the test load. Every read must return the same bytes, every failure the same code, and the final scratch images must be identical.
- **Both ports:** the twin's disk is on port 1 and the HP's on port 0, so the rehearsal runs on both.

**First, a probe.** The plan's first items check whether the twin counts disk commands repeatably. The twin's disk work may finish on other host threads. If the count does not repeat, the measures and the witness (decision 9) come back to you before anything is frozen.

## The acceptance tests, in outline

Written first, frozen, mock only: no token is spent.

1. **Documents and refusals.** The new PARTS.md and WITNESS.md sections read cold, with their worked examples reproduced. The plan is parsed cold. A disk part's header is checked by its slot. The existing refusals still hold.
2. **The pipeline, mocked.** Canned disk parts: `fast` beats; `slow` gets `the generic stays`; `wrong` (one byte of one read flipped) fails the differential; `hang` fails the rehearsal; `liar` is refused at the door. Run on port 0 and port 1.
3. **Shadow to live, in the twin**, with the live keyboard part:
   - a canned good disk part goes through its sweeps, the take, and probation, with every write read back;
   - every flush and restart is shown to run only on the old driver's turn;
   - planted parts, each caught, repaired and demoted, with the old driver serving after:
     - one that writes during its shadow turns;
     - one that writes each sector one place too far;
     - one that writes over the notebook's first sector;
     - one that writes over an old note;
     - one that jams the port (the take-back's port reset frees it);
     - one that hangs mid-sweep (demoted by the unhealthy rule);
   - at the end, every note written before the run is unchanged, the partition table is intact, and the stick's tables are unchanged.
4. **The witness, the bodyguard and the regressions.** The witness agrees on a canned disk part and catches a planted one. The new frozen paths are protected. Ring 8c's whole gate runs inside this test.
5. **You, on the HP.** Below.

**What test 5 asks of your hands.** On mlrig: the real grow, then the witness, about 1 to 2 hours, unattended. On the HP, in one sitting:
1. the opening copy of the HP's disk (decision 8);
2. on mlrig: seed 4 booted in the twin on a duplicate of the opening copy, to check it reads the HP's existing notes the same as seed 3 (`i8042 live dd052b56e8cee593`); then the flash of seed 4's stick;
3. the fetch boot, with one deliberate port reset, sent once by the HP-day program after a flush, because the HP's controller spins its disk up in stages and the twin's does not;
4. 3 shadow boots;
5. the word `take`;
6. 3 live boots, typing at least 20 notes across them (a rule of the day's procedure: the loader cannot count notes);
7. the closing check (decision 12).

The program sends the restarts, as in ring 8b. About an hour and a half at the HP, an estimate. Your word closes the ring.

## Decisions (all settled 10 December 2026, as recommended)

1. **The loader.**
   - **Recommend: one loader opening now, by your hand, written for any number of slots.** A door that loads a part by slot number, a region per slot, and count fields per slot. Every disk call goes through the disk gate, and the new demotion reasons (`readback`, `failed`) are accepted. The wire's and the kernel's own rules are left to their rings, which get their own specs. Its cost: it changes the floor every recovery depends on, so the reviewer reads every change and every gate runs again.
   - **Option: open it once for all four slots,** with the wire's and the kernel's rules written now. Fewer openings later, but it designs two rings before their specs exist.
   - **Alternative: the loader stays frozen, and the seed works around it.** The real cost: with the slot count kept at 1, the loader ignores every disk note. So the recovery rules never see the disk part. After two unhealthy boots, they would demote the live keyboard part instead ("recovery all"). The seed would need its own door check, its own state and its own recovery: a second floor, unfrozen.
2. **The contract.** Recommend the existing header, with one sector per call and the rules above, in a new PARTS.md section. Alternative: the same header with a sector count, so one call can move many sectors. That gives a grown part more room to beat the old driver, but needs bigger shadow buffers and a harder comparison.
3. **How shadow takes turns.** Recommend **sweeps before the health mark, plus every real read made twice**. That keeps the stage spec's disk sentence true and adds full coverage. Alternative: **every real read made twice, and nothing more**, exactly as the stage spec says. Simpler, but after the handover the machine reads very little, so some boots would compare almost nothing. (A sweep alone would change the stage spec, and would need your word as an amendment.)
4. **What counts as faster.** Recommend the main measure is **the part's own work per sector, with the wait for the disk left out**. The wait is a separate measure that must not be worse by more than 5 %. Alternative: the whole call, wait included, which is what you would feel. But the old driver checks the disk every 200 microseconds, so a part could "win" mostly by checking more often.
5. **Shadow and probation, in numbers.** Recommend 3 shadow boots, each with a full sweep and zero disagreements, then 3 healthy probation boots. Alternative: 5 shadow boots. Safer, but a longer day at the HP. Your instincts outrank mine on every number.
6. **When writes are read back.** Recommend **at once, by the old driver, after every write by the part**, with repair, the key sectors and the fingerprints. A boot writes a few dozen notes, so the cost is small, and any damage is caught at one sector. Alternative: read-backs only at the health mark and at each `! molt` word. Fewer handovers, but notes typed after the first minute would not be checked that boot, and a restart could come first.
7. **When a live part fails.** Recommend: the disk gate takes the port back **with a port reset**, added as part of decision 1's opening; the old driver redoes the command; the part is demoted at once (`failed`); and that boot does not count toward probation. The reset is tried once on the HP at the fetch boot, before any part depends on it. Alternative: no port reset. Today the port open only waits for the port to go idle, then stops the machine. So a part that jams the port leaves no `failed` note, and the machine loops on resets until you break it with Esc.
8. **The opening copy of the HP's disk.**
   - **Recommend: a reviewed script, run by your hand from a live Ubuntu USB on the HP**, before the first shadow boot.
   - It finds the HP's disk by its model and size, and opens it read-only.
   - It refuses any target that is not a removable stick, and refuses the live USB it booted from.
   - It copies everything GermOS keeps: the first 67,584 sectors (about 33 MB) and the last 33 (the backup partition table).
   - It checks the copy's fingerprint.
   - The copy stays out of the public repo unless you say otherwise.
   - **Putting it back** means writing the opening copy over GermOS's area of the HP's disk. That happens only on your decision, by a second reviewed script.
   - A copy typed by hand is not offered: one swapped word in a copy command erases the disk.
   - **Alternative:** seed 4's first boot prints every note and a fingerprint of each partition to the chart. That needs no extra stick, but it gives a text record, not a copy that can be put back.
9. **The witness.** Recommend a new WITNESS.md section with a held-out test load of 4,000 random reads and writes, so "agree" is a real test. It depends on the probe: the witness needs the part's counts to repeat exactly. Alternative: the fixed test load only. Cheaper, but then the two grows can barely differ, as ring 8c found for the keyboard.
10. **The budget.** Recommend the grow at 2 calls of 900 seconds; the witness at 2 calls and 90 minutes; no token cap, as you ruled at ring 8c; Opus 5.5 at high effort, never Fable. Alternative: keep the witness at ring 8c's 60 minutes.
11. **The HP day.** Recommend one sitting, with the grow and the witness done on mlrig first, so the take is allowed when you reach it. Alternative: two sittings, the copy and shadow one day and the take another. Shorter days, but two flashes of attention.
12. **The closing check.** Recommend **a closing copy, made by the same script after the last live boot, and compared with the opening copy**: every note and home entry from before the ring must be byte for byte the same. Alternative: the last boot prints a fingerprint of each note and home entry from before the ring, compared with the opening copy on mlrig. No second copy, but a weaker check of the rest of the disk.

## Risks, with likelihood

- **High: the grown part does not beat.** One sector per call leaves little to win. `the generic stays` is a finding; the plan can be amended once (decision 2's alternative).
- **Medium: the twin does not count disk commands repeatably.** The probe comes first; the plan comes back to you.
- **Medium: the HP's controller differs from the twin's.** Its handover timing and staggered spin-up may differ. The sweeps run the part's `init` on the HP over a thousand times before it is ever live, and the port reset is tried at the fetch boot.
- **Low, and serious: a stray write.** It could empty the notebook or the home table, or make the disk look blank. Protection: the seed never asks the part to write in shadow; every turn and every write is checked; damage is repaired at once and flushed; and the opening copy of decision 8.
- **Low: a hang after the health mark loops.** Only the HP-day program and you can catch it (above).
- **Certain: correlated mistakes.** The same model writes both lines. The old driver stays the referee.
- **Time:** test 4 carries ring 8c's whole gate (about two hours), so this ring's gate runs well over two hours.

## What this ring does not do

No new partition or format change. No writes by the part in shadow (requested). No `wire` or `kernel` part. No change to SHA-256. The loader changes only as decision 1 says. The automated gate spends no token. The flash and the copies of the HP's disk are your hand.

## Open questions, for the plan's first items

- Does QEMU 11's disk controller finish commands at a repeatable count under the twin's instruction counting? (decisions 4 and 9)
- How can the bench leave out the wait of a part it cannot see inside? The old driver's wait is known; a grown part's is not. (decision 4)
- How long does a port handover take on the HP's controller? mlrig cannot settle this: it needs the HP, or the timestamps in old charts.
- What do the fingerprint checks cost per write as the notebook grows? (decision 6)
- Is the part's own 16-page memory pool enough for its working memory and its read buffer? The shadow comparison buffers are the seed's, not the part's. (About 34 KB looks enough, an estimate.)
- The toolchain on mlrig's stock kernel: the plan re-checks it before item 1's probes.
- For the plan (the reviewer's last notes): the sweep's time limit is checked as a running total once a few chunks are done, not only at the end; the twin's duplicate of the opening copy is laid out at the HP's full disk size, as a sparse file, or its backup table points past the end and the disk reads as torn; whether a disagreement with no write also demotes the part, or only ends its turns for that boot.
- On mlrig, only you plug in and read the copy stick (Kiln's disk rule). You copy the file onto mlrig by hand, and Claude works only from that file.

## Sources and references

`stage8/spec.md` (shadow defined, line 25; the loader's own read path, lines 38 and 47; the watchdog's disk check, line 75; the beat rule, line 107; the keyboard's exact shadow, line 113; the disk's shadow, line 117; rehearsal in a twin of the machine as it is, line 125; each later ring its own short spec, line 146; the rings table, line 153; ring 8t's insertion as an amendment, line 158; the 8d outline, line 220; the wire and the kernel left to their rings, lines 221–222; the kernel ring's size, line 273; the disk risk, line 275) · `stage8/PARTS.md` (the header, lines 58–118; the pool, line 141; the honest limit and the shadow table, lines 157–169; the note shapes and demotion reasons, line 343; count points, line 410; the pet's call sites, lines 562–568; the health mark, lines 585–586; the recovery table, lines 597–609, with the unhealthy run at 598–599 and "recovery all" at 600) · `stage8/loader.asm` (the port open's busy wait, lines 1512–1520; the poll and pet, lines 1594–1632; staggered spin-up, lines 1712–1714; the disk path, lines 2183–2205; the fresh notebook, lines 2219–2232; the demotion reasons, lines 2979–2993 and 3209–3211; notes for slots beyond the table ignored, lines 3026–3029; the seven-word note shapes, lines 3131–3133 and 3252–3254; the door, lines 3825–3855) · `stage8/stage8.asm` (`SLOT_N`, line 682; the home table written through, lines 2934–2945; when the seed flushes today, lines 7324–7335 and 10989–11000; the note write, line 9519; the home table in memory, line 12575; the part region, line 12746) · `stage3/NOTEBOOK.md` (the fresh notebook, lines 31–35; the journal's end, lines 58–61) · `stage6/HOME.md` (the home table emptied, lines 45–50) · `stage7/DISK.md` (the selection rule and the blank disk formatted, lines 52–56; a torn disk never written, line 59; the partitions, lines 166–176; errors, line 220) · `trials/hp-stick.sh` (the model for the copy script; its one-USB rule, lines 29–33, cannot be reused as is) · `stage8/spec-8c.md` (the witness's real work starts here, line 93) · `stage8/WITNESS.md` · `stage8/plan-8b.md` (the fetch boot, lines 153–156) · `stage8/HP-8b.md` (the day's boots, lines 66–80) · `stage8/seed-record.md` (seed 3, line 18) · `HANDOVER.md` (the HP's port 0, live Ubuntu on the HP and its missing watchdog evidence, line 6; trial two's lost chart, lines 5272–5280).
