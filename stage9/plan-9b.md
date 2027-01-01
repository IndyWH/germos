# Ring 9b — Hands and eyes, and a new seed over the cable · plan

Spec: `stage9/spec-9b.md`. The orchestrator's rulings, both sets (`stage9/rulings-9b.md`), hold where anything here differs.
With `stage9/HANDS.md`, the criterion, and `stage9/hands.py`, its reference.

## Against the rulings

1. **Rulings 19 and 20 differ on seed 4's `undo`** (`rulings-9b.md:47-48` and `:50`). Ruling 20 lets `restart` and `undo` go
   as before where `facts` is unknown; ruling 19 says mlrig sends no `undo` until seed 5. Ruling 19 is right: `order_molt`'s
   `.rub` (`stage8/stage8.asm:11419-11424`) calls `handle_key` with Backspace until `line_len` is 0, and `.backspace`
   (`:1180-1182`) does nothing once `cur_col <= prompt_min`. On the 60-column conversation, a line of 58 bytes or more never
   empties, and the seed hangs. **Nearest:** on seed 4, `restart` goes as before and `undo` is not sent (HANDS.md 9.1).
2. **Ruling 31 cannot be followed as written** (`rulings-9b.md:69-70`). "With no USB entry there, before the first network
   entry only if a USB entry is first of all": if no USB entry stands before the first network entry, no USB entry can be
   first of all either, so the clause never applies. **Nearest:** USB entries before the first network entry: after the last of
   them. No network entry: after the last USB entry, else at the end (ring 9a's rule). Network entries with no USB entry
   before them: stop, order unchanged, and say so. **Ruling 33:** these three cases stand in place of ruling 31's. On the HP the
   first applies: its order was `0002,000A,0001,0008,0009,0006,0007` (0002 and 0001 DTO UEFI USB, 000A the Ubuntu stick, 0008
   and 0009 the network, 0006 DTO Legacy USB, 0007 the hard drive), so GermOS goes right after 0001 (item 11).
3. **First set, approved with the second:** three places `a`, `b`, `c` (rulings 1 and 3 leave no place for the keep's `seed
   begin` with two); the planted failing write is a test build (`-D PLANT_NOTE`) writing one sector past the partition, since
   the bodyguard refuses `blkdebug` (`.claude/hooks/protect-tests.py:600-604`); ruling 13's second half is the server's refusal
   until the owner's own words come back; ruling 15's one line is one line for each start; ruling 16's `hp-lined` and `hp-mcp`
   are copied by the orchestrator into `/srv/germos/inputs/` before item 12 (the unit sees no other home, `ORCHESTRATION.md:45`).

## 1. The spec's questions, as the rulings leave them

**Q1. The places.** In the boot partition's reserved sectors, which no FAT structure uses (HANDS.md 7.1, 7.5). No frozen file
opens: `disk_gate` (`loader.asm:4773`) takes any absolute LBA and reads every live write back; the seed's writer keeps its own
bound, partition sectors 1,024, 1,032 and 2,048 to 8,191, checked against that partition's boot sector.

**Q2. What watches, and what is flushed.** The chooser arms the TCO at 100 (about 60 s on the HP, 120 s in the twin) before a try;
the seed's loader halts it at step 1 (`loader.asm:3813-3815`) and arms its own at step 6 only when a part loads (`3868-3889`):
about 3 s unwatched (ruling 18). A try not kept restarts itself at five minutes, later while the line is the owner's or a
human byte came in the last 5,000 ms (ruling 35). Before the good seed after a try never kept, the
chooser clears `SECOND_TO_STS` and `BOOT_STS` (`loader.asm:3829`). The flush: section 3.

**Q3. The seed under a chooser.** Unchanged, if nothing of the chooser lies in its fixed range, 0x400000 to 0x686000 for seed 4:
the chooser is relocatable and checks its pages against each image's header (HANDS.md 8.6). The handoff is a configuration-table
entry the seed reads once, at the ready line (8.7).

**Q4. Bytes lost.** One line in flight, the linger, 20 ms between a hand line's bytes, at most 1,056 bytes read a turn and the
linger's line counted apart with its own 1,056 (ruling 38), no app step while a hand line is read, a check sum on every line
both ways, a resend after `hand: ?`, answers that count only when they fit, and a client that waits 150 s after a question and
600 s after a grow before it says GermOS did not answer (ruling 39) (HANDS.md 3).

**Q5. Earlier gates.** Only the stage 8 chain builds `stage8/stage8.asm`: `./stage8/test-8d.sh 1 2 3`, then `4` on the same clean
commit, alone. Ring 9b's checkers use no port (serial over a unix socket in `stage9/out/`) and run beside each other and
`checkboot.py`, never beside ring 8d's.

**Q6. The visit.** One: ring 9a's road with the day's tool taught to replace (ruling 10), then everything else over the cable.

## 2. The survey (`stage9/out/survey9b.py`, `stage9/out/survey9b.txt`; the second set's lines from the source)

- **No frozen file sends or matches** `germos keys|look|facts|seed|point|click`, types a line beginning `hands: `, or types
  `! hands`. Frozen checkers test `order: ?` with `germos banana` and bare `germos` (`checkmolt8b.py:646`), neither a hand line.
- **The strip's row 1** is read by `trials/checktrials2.py:858-874`; trial two's gate sends no hand line, and the word never shows
  in a sitting. **Nothing frozen pins seed 4 as the last line** of the record (`checkwitness.py:174-179`, `checkmolt8d.py:3251`).
- **The twin's screen** is `checkmetal.DISPLAY`, 1920 × 1080: 120 × 67 cells, the conversation `scr_cols / 2` = 60 columns
  (`stage8.asm:8172-8174`); the smallest mode, 8 × 8 cells, gives a 4 × 4 conversation (`:8166-8178`).
- **`mformat -R 8192`:** FAT32 by its 120,988 clusters; non-zero reserved sectors 0, 1 and 6 only. **Seed 4:** relocations
  stripped, ImageBase 0x400000, SizeOfImage 0x286000, 73,728 bytes.
- **The echo (ruling 27).** After the ready line the only console text that reaches COM1 is `handle_key`'s echo: a printable
  (`stage8.asm:1120`), Enter's CR LF (`:1129-1131`), Backspace (`:1189`). `draw_answer` (`:6012`) and `notebook_replay` (`:8057`)
  are console-only. Every other post-ready line is the machine's. The tee is `serial_putc` in the frozen `loader.asm:781-807`.
  Frozen checkers that read the echo: `stage8/checkmolt.py:1007` (exactly the typed echo) and `trials/checktrials2.py:216-249`
  (notes rebuilt, one character per 0x08) and `:1021-1022`.
- **The notes at boot.** The walk that counts them is the loader's (`loader.asm:2378-2398`, frozen), so the hands' notes need a
  walk of their own in `seed_main`, before `notebook_replay` (`stage8.asm:969`).
- **`molt_word`** (ruling 26) closes the app (`:11674`) and journals the count (`:11675-11677`) before it parses `take` (`:11688`);
  the trial starts refuse before any side effect (`:6133`, `:6896`).
- **`order_poll`** reads until the receiver is empty (`:11077-11097`): no cap a turn today (ruling 22).
- **A human byte during a long Enter** (ruling 30): `finish_line` throws away the rings' bytes (`:6061-6066`), so the stamp is
  taken in the handlers, `i8042_service` (`:1601`) and `part_service` (`:10106`, shadow and live), not from the rings.

## 3. The record's states, every write of an update, and the flush

States: `settled`, `try`, `trying`, `failed`. Good is the file, `a`, `b` or `c`. Each record write goes to the copy that is not the
newest, then is read back.

| Write | By | A stop after it: the next start |
|---|---|---|
| W1: the new place's header zeroed | `seed begin` | the good one |
| W2 to W145: the seed's sectors, one a `put` | the seed | the good one |
| W146: the place's header, after its read-back matched | `seed end` | the good one; the new place whole, not tried |
| W147: the record, `try` | `seed try` | half written: the good one; whole: the chooser sees `try` (the restart flushes) |
| Z1: a copy unreadable twice zeroed, read back | the chooser | the copy not valid either way; Z1 again; if it fails, held |
| C1: the record, `trying`, flushed, read back | the chooser | half written: C1 again; whole: the try started; stopped later: F1 |
| F1: the record, `failed`, then the try's header zeroed | the chooser | half written: F1 again; whole: the good one |
| K1: the record, `settled`, read back, **flushed**, then `seed: kept` | `seed keep` | half written: `trying`, F1, the old good one; whole: the new one |

Held (Z1 failed): the chooser goes by the other copy and writes nothing more; no try; its handoff's first LBA and length are 0,
so the seed finds no usable record and reads no copy through `disk_gate` (ruling 36). No write touches the good place, the file,
the newest copy, or anything outside the seed's bound. Bad seeds: **hangs before the loader's step 1**: the chooser's TCO, F1;
**after step 6**: the seed's own TCO, the same; **between them, or faults there**: the power button (ruling 18); **runs but is
not kept**: it restarts itself at five minutes, F1.

**The flush (ruling 25): there is one today.** `disk_gate` with `GATE_FLUSH` runs `old_flush` (`loader.asm:4773-4787`,
`4874-4902`): FLUSH CACHE EXT (0xEA) by the seed's own old driver, never in a part's turn, as `germos restart`
(`stage8.asm:11380-11384`) and the trials' save (`:7370`) use it. **Cost at the keep:** no new driver code, about five
instructions; one ATA command, whose time is the drive's; on a boot that loaded the disk slot one more count of
`OBS_8D_FLUSH_OLD`. `seed try` and the five minutes need none of their own: `order_do_reset` always flushes (`:11374-11384`). **The
chooser:** one BlockIo FlushBlocks between C1's write and its read-back (EFI_UNSUPPORTED counts as no flush offered). The gate
sees K1's in QEMU's trace, an ATA flush command on the AHCI disk before `seed: kept` (the event's name confirmed at item 5).
C1's cannot be seen there if the twin's firmware answers without sending one (ruling 40): a test build of the chooser
(`-D SHOW_FLUSH`) prints `chooser: flush S` with FlushBlocks' answer, and the gate reads that line before the try's start.

## 4. What changes

**`stage8/stage8.asm`** (not frozen):
- `order_poll` (11058): a 1,056-byte line; at most 1,056 bytes a turn, the overlong rest dropped over later turns; hand lines,
  exactness, the check sum, the 20 ms wait, the linger, look's lock, one hand line a turn; PARTS.md's lines unchanged.
- The human stamp in `i8042_service` (1601) and `part_service` (10106), from the ready line on.
- `handle_key` (1051): the hands' flag; the line's owner; the 487 bytes; `hands: typed ` at `.journal`; a human `hands: ` refused;
  the three echo calls (1120, 1129-1131, 1189) to `console_putc` alone while hands are off.
- `line_empty`, new (HANDS.md 6.7): for a human key on the hands' line, and in `order_molt` in place of `.rub` (11419).
- The refusals at the words: the top of `molt_word` (11671), `trial_start` (6133), `trial2_start` (6896), Enter on an empty line
  in trial two (1144-1150), `bang_line` (3103) with `! hands off` and `! hands on`; a walk for the hands' notes before 969.
- The strip's word in `strip_format` (9225). New: `hand_keys`, `hand_look`, `hand_facts` (with `line`, `human`, `health`), the
  handoff read at the ready line, `seed_begin`, `seed_put`, `seed_end` (said twice, done once), `seed_try` (`hand: line`),
  `seed_keep` (with the flush), the five minutes, a line CRC on `crc32_update` (`loader.asm:2263`), SHA-256 on the loader's.
  Seed 6 adds `hand_point`, `hand_click`.

**New files:** `stage9/chooser.asm`; `stage9/mkesp9b.py`; `stage9/checkhands.py`, `stage9/checkseed.py`, `stage9/test-9b.sh`;
`stage9/test-seeds.md`; `stage9/HP-9b.md`, `stage9/day/boot9b`, `stage9/rehearse9b.py`. **Changed:** `stage9/boot-day.py`
(ruling 10), `stage9/bootentry.py` (ruling 31). **Frozen files opened: none.**

## 5. Items, in build order, one run each

1. **HANDS.md, hands.py, the survey, this plan.** Checks: `python3 stage9/hands.py` PASS; FAIL on a copy with one digit changed;
   `stage9/out/mutants9b.py`: every copy whose chooser skips one check (ruling 29's states, and ruling 21's zeroing) FAILs.
2. **The hands gate, red.** `checkhands.py` and `test-9b.sh` part `hands`; the twin on `checkmetal.DISPLAY`, serial over a unix
   socket, drained; a planted molt note; `stage6/echo.bin` at home; a handoff stand-in. Cases: every order and refusal of HANDS.md
   4 to 6 in their precedence; lines damaged in their check sum, at 1,054 and 1,055 bytes, one of 5,000 bytes read over turns with
   a key served between (ruling 22), one whose end is lost, then a lone LF; the repeat; `facts`' `line`, `human`, `health` on a
   generic, a shadow and a live boot; hands off over a restart, with COM1 silent of every echo and the notes read before the
   notebook is shown (ruling 27); look against a screendump cell by cell; the strip's word; notes at 487 and 488 bytes; lines of
   57, 58 and 487 bytes emptied by a human key and by `germos molt`, each compared with a screendump and with the 0x08 count on
   COM1 (ruling 19); `! molt take` by the hands with an app running: refused, app still open, no count note (ruling 26); a mouse
   move, and a key during a long Enter (a question to a stand-in broker on a unix socket that holds its answer), stopping a
   `keys` order on a generic, a shadow and a live boot (ruling 30); no handoff, and a held chooser's handoff with no partition
   (ruling 36). Ruling 37's three: 487 bytes emptied with the prompt on the last row after the screen has scrolled; looks while
   an app redraws two rows together, both old or both new; with an app running, a line in pieces 10 ms apart and a line 50 ms
   after an answer, read whole while the app's steps all but stop. Seed 6's cases written now, run with `--seed 6`.
   Red on seed 4. The proposed `PROTECTED` lines and payload rows in `stage9/out/`. **Stop for the freeze.**
3. **Hands, part 1:** the reader with the 1,056 cap, the linger, look's lock, `facts` without the record, `look`, the human stamp
   in the handlers, `! hands`, the notes' walk, the echo's silence, the strip's word. Gates: those cases; `./stage8/test-8d.sh 1 2 3`.
4. **Hands, part 2:** `keys`, the line's owner, `line_empty` (the human key and `order_molt`), the refusals at the words, the
   notes' prefix, the 487, the repeat. Gates: checkhands green but seed 6's; `./stage8/test-8d.sh 1 2 3`, alone.
5. **The seed gate, red.** `checkseed.py`, `test-9b.sh` part `seed`, `test-seeds.md`. Offline: every chooser case against
   hands.py's model. In the twin: every record state planted, with a copy and a place that cannot be read, a copy whose first
   read alone fails (ruling 42), a failing zeroing and the held handoff it gives (ruling 36), a
   wrong sector 0, a missing file, a good place refused at the load; a seed of 1,048,064 bytes in each place; every sector outside
   HANDS.md 7.5's list compared after each case; QEMU killed after each write of section 3; seeds that hang before step 1, after
   step 6, fault, or are never kept; the five minutes held back by the owner's line and keys (ruling 35); `seed end` twice; the
   answers to `end`, `try` and `keep` dropped, then `facts`, and a sealed `hand: ?` to `try` and `keep` sent once more (ruling
   41); K1's flush in QEMU's trace and C1's by the `-D SHOW_FLUSH` build's line (ruling 40); the evidence cleared; the seed's
   range kept free; the planted note build; one run with `-m 8G`.
   Proposed freeze lines in `stage9/out/`. **Stop for the freeze.**
6. **The chooser and the image:** `chooser.asm` (the reads that fail, Z1 and held, FlushBlocks), `mkesp9b.py` (seed 4 as a
   stand-in file until item 8). Gates: checkseed's chooser part; `checkboot.py` on the new image, beside it.
7. **The seed's side:** the `seed` orders, the keep with its flush, the five minutes, the record in `facts`, the bound. Gates:
   checkseed whole; checkhands; `./stage8/test-8d.sh 1 2 3`, alone.
8. **Seed 5 recorded:** `./stage8/test-8d.sh 1 2 3` then `4` on one clean commit, alone; `test-9b.sh` whole; the record's line in a
   later commit (SEED.md); `esp-9b.img` with seed 5, its sum; CLAUDE.md's gate lines. **Green pending the oracle: a review.**
9. **Seed 6, the mouse:** `point`, `click`. Gates: checkhands with `--seed 6`; `test-9b.sh`; `./stage8/test-8d.sh 1 2 3`, alone.
10. **Seed 6 recorded, and the seed made to hang:** the chain as item 8, alone; seed 6's line; the hang seed built by
    `test-seeds.md`'s recipe and its sum for the helper's list. Review.
11. **The day's tool and paper:** `boot-day.py` replaces (ruling 10: 9a's image to 9b's, the same paste twice, a partition that
    took a seed over the cable); `bootentry.py`'s order by the three cases of section "Against the rulings" 2 (ruling 33), with
    the HP's list as the day printed it as a case (GermOS right after 0001), the same list without 000A, and the same with
    GermOS already after 0006, where ring 9a's day put it: moved; `HP-9b.md` in plain words (ruling 17; ruling 18: the 3 s and
    the power button); `day/boot9b`.
    Gate: `checkday.py` (the replay, the pretend efibootmgr and the Ubuntu twin), port-free.
12. **The rehearsal of the visit** (ruling 16): `rehearse9b.py` runs the orchestrator's copies of `hp-lined` and `hp-mcp` against
    the twin on `esp-9b.img`, with a relay in between that can damage an answer: facts; the echo app opened only on a prompt line
    of nobody's, typed into, read and closed; `restart` and `undo` withheld on the owner's line, a human byte, hands off; the
    owner's key; seed 6 given and kept with `hand: busy` met on a step and its answers to `end`, `try` and `keep` damaged in
    turn; the hang seed given and the way back. Gate: `rehearse9b: PASS`.
13. **The visit, then the closure** (the orchestrator and the owner; section 7).

## 6. Gates

| Item | Gates | Beside |
|---|---|---|
| 1 | `python3 stage9/hands.py`; `stage9/out/mutants9b.py` | anything |
| 2, 5 | the new checker red on the seed as it is, green on its own offline part | each other, checkboot |
| 3, 4, 7, 9 | the ring's checkers; `./stage8/test-8d.sh 1 2 3` | the 8d chain alone |
| 6 | checkseed's chooser part; `checkboot.py` | each other |
| 8, 10 | `./stage8/test-8d.sh 1 2 3`, then `4`, one clean commit; `test-9b.sh` | alone |
| 11 | `checkday.py` | checkseed, checkhands |
| 12 | `rehearse9b.py` | nothing |

## 7. The visit

Only the HP shows: that its firmware starts the chooser at a path and loads a seed from a buffer; that seed 5 runs as its child;
that the Q77's TCO, armed by the chooser, resets a hung try, and when; lost bytes on the real 16550 through Kiln's helper; BlockIo's
writes and flush holding; the real times of a look and a seed; that the owner's key stops Claude.

0. Before it, on mlrig: the owner installs Kiln's updated `hp` helper with its seed list (seed 6, and the hang seed for this day)
   and its page, and is told in plain words that `look` shows Claude the screen, their notes included, that Claude's notes are kept
   as `hands: typed`, and that `! hands off` also silences the cable's copy of the screen.
1. The Ubuntu stick in, the power button, the desktop. 2. The same one line as before in the black window.
3. The orchestrator pastes `bash ~/Projects/germos/stage9/day/boot9b`: check, remove, install `esp-9b.img`, check (PASSED, its sum),
   the boot entry read back (or the stop of section "Against the rulings" 2, said). 4. The stick out; the power button once.
5. The orchestrator: `facts` says place `file`, seq 1. Claude opens the calculator, types a sum, reads the answer, closes it.
6. When Claude says "press a key now", the owner presses one letter; Claude's typing stops there.
7. `give_seed` with seed 6: the HP restarts by itself into place `a`, and it is kept. Claude clicks with seed 6's mouse.
8. `give_seed` with the hang seed: the HP restarts into `b`, hangs, and about 60 s later comes back on `a` by itself
   (`chooser: … why trying`). The power button only if Claude asks.
9. The owner's word.

Steps 1 to 4 and 6 are the least the owner's hands must do.

## 8. Risks, worst first

1. **A chooser fault that stops the HP starting from its disk.** Guards: a stick comes first, and `bootdisk.py` puts back
   `esp-9a.img` or `esp-9b.img`; the file whenever in doubt; every record state and read failure planted; a reviewer at the
   disassembly.
2. **A write landing on notes, home or the tables.** Guards: the seed's fixed bound checked against the partition's boot sector;
   every write through `disk_gate` and read back; every sector outside the bound compared after each case.
3. **A failed try demoting the live parts.** Guards: the chooser clears the evidence; a try not kept leaves by the restart road.
4. **Hands acting against the owner.** Guards: the owner's 5 s stamped in the handlers, hands off kept over a restart and silent on
   the cable, the strip's word, the refusals at the words, the helper's `facts` before `restart` and `undo`, the server's stop.
5. **Claude reading private notes.** Guards: told beforehand; hands off refuses look and silences the echo; nothing read goes
   into a repository.
6. **Lost bytes on the real cable.** Guards: check sums both ways, the repeat, one line in flight, the linger, answers that fit.
7. **Ring 8 drifting.** Guard: every new path runs only after a hand line, but the emptying, the hands' notes and the echo's
   silence with hands off (HANDS.md 6.9); the 8d chain on seeds 5 and 6.
