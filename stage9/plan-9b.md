# Ring 9b — Hands and eyes, and a new seed over the cable · plan

Spec: `stage9/spec-9b.md`. The orchestrator's rulings of 1 January 2027 (`stage9/rulings-9b.md`) approved the spec and the
first plan (01f1bf5) with eleven changes; this is that plan revised to them by the builder at item 1, for the reviewer, with
`stage9/HANDS.md` and `stage9/hands.py`. The rulings hold where anything here differs; what they took out is gone from here.

## Against the rulings

1. **Rulings 1 and 3 cannot both hold with two places** (`rulings-9b.md:15` and `:17`). From the second update on, the good
   seed is in a place, say `a`, and the tried seed runs from `b`. Ruling 3 wants one `seed begin` answered before the keep, and
   ruling 1 gives `seed begin` only a place that is neither good nor running: there is none. **Nearest:** three places, `a`, `b`
   and `c`, of 2,048 sectors each at partition sectors 2,048, 4,096 and 6,144, with the record's two copies at 1,024 and 1,032.
   The survey shows sectors 2 to 5 and 7 to 8,191 empty after `mformat -R 8192`, the first FAT at 8,192 (HANDS.md 7.1).
2. **Ruling 4's planted firmware write** (`rulings-9b.md:19`). OVMF's BlockIo cannot be told to fail one write, and QEMU's way
   (`blkdebug`) attaches a disk without a plain `file=` under `out/`, which the bodyguard refuses (`.claude/hooks/protect-tests.py:600-604`).
   **Nearest:** a test build of the chooser (`-D PLANT_NOTE`) whose `trying` write goes one sector past the partition's end, which the
   firmware's BlockIo genuinely refuses; the gate also proves that the shipped build is not that one (its sum, and no such write).
3. **Ruling 13's second half** (`rulings-9b.md:31`). The server cannot know that Claude asked the owner. **Nearest:** after the owner's
   stop the server refuses every acting tool until `hands_resume(owner_words)` carries the owner's words from the chat, which it logs.
4. **Ruling 15's one line** (`rulings-9b.md:34`). If a started seed returned from StartImage, the chooser must start another.
   **Nearest:** one line for each start, so one line on every boot that goes as planned (HANDS.md 8.2).
5. **Ruling 16's rehearsal** (`rulings-9b.md:35`) runs Kiln's `hp-lined` and `hp-mcp`, which the builder's unit cannot see
   (no other home, `ORCHESTRATION.md:45`). **Nearest:** the orchestrator copies both into `/srv/germos/inputs/` before item 12, as
   it does NASM's source (`ORCHESTRATION.md:157`), and the rehearsal takes their paths as arguments.
6. **Ruling 3's `S8: healthy`** is printed only by the health mark, on a boot that loaded a part (`stage8/stage8.asm:10863-10896`).
   A try on a boot that loads no part is never kept and goes back after five minutes. That holds on the HP, whose two slots are
   live; the twin's keep cases plant a live part.

## 1. The spec's questions, as the rulings leave them

**Q1. The places.** In the boot partition's reserved sectors, which no FAT structure uses (HANDS.md 7.1, 7.5). No frozen file opens:
`disk_gate` (`loader.asm:4773`) takes any absolute LBA and reads every live write back; the seed's writer carries its own bound,
partition sectors 1,024, 1,032 and 2,048 to 8,191 of the partition the handoff names, checked against that partition's boot sector.
`bootdisk.py install` only asks for a 64 MiB FAT32 image (`bootdisk.py:319`), so `mformat -R 8192` needs no change there.

**Q2. What watches.** The chooser arms the TCO at 100 (about 60 s on the HP, 120 s in the twin) before a try. The seed's loader halts
it at step 1 (`loader.asm:3813-3815`) and arms its own at step 6 only on a boot that loads a part (`3868-3889`): about 3 s between them
are unwatched, accepted by ruling 18. A seed that runs but is not kept restarts itself at five minutes (HANDS.md 5.4). Before starting
the good seed after a try that was never kept, the chooser clears `SECOND_TO_STS` and `BOOT_STS`, which the loader reads at step 2
(`loader.asm:3829`), so the good seed does not demote its parts for the try's reset (the twin keeps the bit; the HP does not).

**Q3. The seed under a chooser.** Unchanged, if nothing of the chooser lies in its fixed range, 0x400000 to 0x686000 for seed 4
(ImageBase `stage8.asm:878`, SizeOfImage from the survey): the chooser is relocatable and checks its pages against the range it reads
from each image's header (HANDS.md 8.6). The handoff is a configuration-table entry the seed reads once, at the ready line (8.7).

**Q4. Bytes lost.** One line in flight, the 100 ms linger after each hand answer, 20 ms between a hand line's bytes, a check sum on
every line both ways, and a client that sends again after `hand: ?` (HANDS.md 3). The twin cannot lose a byte; the gate damages lines.

**Q5. Earlier gates.** Only the stage 8 chain builds `stage8/stage8.asm`: `./stage8/test-8d.sh 1 2 3` (45.6 min), then
`./stage8/test-8d.sh 4` (137.5 min) on the same clean commit, alone (ports 9999 to 9997, and PARTS.md's `slow` limit wants a quiet
host). Ring 9b's checkers use no port (serial over a unix socket in `stage9/out/`) and run beside each other and beside `checkboot.py`,
never beside ring 8d's.

**Q6. The visit.** One: ring 9a's road with the day's tool taught to replace (ruling 10), then everything else over the cable (section 7).

## 2. The survey (item 1; `stage9/out/survey9b.py`, its output `stage9/out/survey9b.txt`)

- **No frozen file sends or matches** `germos keys|look|facts|seed|point|click`, nor a word after `germos ` beginning `ke`, `lo`,
  `fa`, `se`, `po` or `cl`. The unknown words frozen checkers test `order: ?` with are `germos banana` and bare `germos`
  (`checkmolt8b.py:646`): neither is a hand line. The old orders' first letters (`c r m d t`) meet no hand prefix.
- **No frozen file types a line beginning `hands: `**; the word appears only in prose.
- **The strip's row 1** is read by `stage6/checkglass.py:898-902` (stage 6's own binary, not the seed) and by
  `trials/checktrials2.py:858-874`, whose `STRIP_ROW1` and `MODE_FIELD` would fail on `claude ` in the mode field; trial two's
  gate sends no hand line, and HANDS.md 6.6 never shows the word in a sitting.
- **Nothing frozen says seed 4 is the last line.** The witness rebuilds the record's last line (`checkwitness.py:174-179`,
  `checkmolt8d.py:3251`, `SEED.md:243-244`); checkers pin seed 3's line only. So seed 5's line, appended, makes ring 8c's and 8d's
  test 4 rebuild seed 5 from its commit, as seed 4 was. Not frozen but pinned to seed 4: `stage9/mkesp.py:24` (ring 9a's image,
  left as it is) and `stage8/HP-8d-mlrig.sha256:1`.
- **Slow senders:** `checkmolt8b.py:555-557` and `checkmolt8d.py:1517-1519` send an order one byte every 5 ms, as do `checkboot.py`
  and `rehearse9a.py`; `hp-helper.py:306-321` sends 64-byte pieces 5 ms apart. HANDS.md 3.1 keeps a half line across turns with no
  time limit, so none of them changes.
- **The twin's screen:** `checkmetal.DISPLAY`, 1920 × 1080, is 120 × 67 cells as on the HP (used by `checkboot.py`, `rehearse9a.py`);
  `broker/twin.py`'s 1440 × 1440 is 90 × 90. Ring 9b's checkers use `checkmetal.DISPLAY`.
- **`mformat -R 8192`:** exit 0; 512 bytes a sector, 1 sector a cluster, 2 FATs of 946 sectors, **120,988 clusters: FAT32** by the
  cluster count (from 65,525); hidden 69,632; the first data sector 10,084. Non-zero reserved sectors: 0, 1 and 6 only. The file at
  `::/EFI/BOOT/BOOTX64.EFI`, `::/EFI/Microsoft/Boot/bootmgfw.efi` and `::/EFI/GermOS/SEED.EFI` reads back the same each time.
- **Seed 4's header:** relocations stripped, ImageBase 0x400000, SizeOfImage 0x286000, 73,728 bytes (144 sectors).

## 3. The record's states, and every write of an update

States: `settled` (start the good one), `try` (start the try place once), `trying` (the chooser started it; not kept), `failed`
(settled; the last try failed). Good is the file, `a`, `b` or `c`. Each write goes to the copy that is not the newest, then is read back.

| Write | By | A stop after it: the next start |
|---|---|---|
| W1: the new place's header zeroed | `seed begin` | the good one |
| W2 to W145: the seed's sectors, one a `put` | the seed | the good one |
| W146: the place's header, after its read-back matched | `seed end` | the good one; the new place whole, not tried |
| W147: the record, `try` | `seed try` | half written: the old copy, the good one; whole: the chooser sees `try` |
| C1: the record, `trying`, flushed, read back | the chooser | half written: `try` again, C1 again; whole: the TCO armed, the try started; stopped later: F1 |
| F1: the record, `failed`, then the try's header zeroed | the chooser, on `trying`, on a try not whole, on a refused load | half written: F1 again; whole: the good one |
| K1: the record, `settled`, the new good | `seed keep` | half written: `trying` is newest, F1, the old good one; whole: the new one from now on |

A note that does not read back at C1 starts the good one with no more writes. No write touches the good place, the file, the
record's newest copy, or anything outside the seed's bound. Kinds of bad seed: **hangs before the loader's step 1**: the chooser's
TCO resets, F1, the good one; **hangs after step 6**: the seed's own TCO, the same; **hangs between them, or faults there**: the power
button (ruling 18); **runs but is not kept** (no network, no `S8: healthy`, anything): it restarts itself at five minutes, F1.

## 4. What changes

**`stage8/stage8.asm`** (not frozen):
- `order_poll` (11058): a 1,056-byte line; hand lines, exactness, the check sum, the 20 ms wait, the linger, look's lock, one hand
  line a turn; PARTS.md's lines unchanged, 40 bytes kept for them; the dispatch before `order_unknown` (11144).
- `handle_key` (1051): the hands' flag; no human stamp for their keys; the line's owner; the rub-out; the 487 bytes; at
  `.journal` the `hands: typed ` prefix; `line_is_molt` (12397)'s neighbour for a human `hands: `.
- The refusals at the words: `molt_take` (11897), `trial_start`, `trial2_start` (6896), Enter on an empty line in trial two (1144-1150),
  and `bang_line` (3103) with `! hands off` and `! hands on`; the notebook's replay of the hands' state.
- The human stamp from the i8042's rings at every poll; the strip's word in `strip_format` (9225).
- New: `hand_keys`, `hand_look` (one row a turn from a copy), `hand_facts`, the handoff read at the ready line (the configuration-table
  walk of `find_rsdp`, 9464), `seed_begin`, `seed_put`, `seed_end`, `seed_try`, `seed_keep`, the five minutes, a line CRC on
  `crc32_update` (`loader.asm:2263`), SHA-256 on the loader's, a hex reader. Seed 6 adds `hand_point`, `hand_click`.

**New files:** `stage9/chooser.asm` and its build line; `stage9/mkesp9b.py` (ring 9a's `mkesp.py` stays); `stage9/checkhands.py`,
`stage9/checkseed.py`, `stage9/test-9b.sh`; `stage9/test-seeds.md` (the seed made to hang: its recipe and sum); `stage9/HP-9b.md`,
`stage9/day/boot9b`, `stage9/rehearse9b.py`. **Changed:** `stage9/boot-day.py` (ruling 10). **Frozen files opened: none.**

## 5. Items, in build order, one run each

1. **HANDS.md, hands.py, the survey, this plan.** Checks: `python3 stage9/hands.py` PASS, and FAIL on a copy with one digit changed;
   the survey's output. No QEMU.
2. **The hands gate, red.** `checkhands.py` and `test-9b.sh` part `hands`; the twin: `checkmetal.DISPLAY`, serial over a unix socket,
   drained (GOTCHAS.md); a planted molt note; a home image with `stage6/echo.bin`; a handoff stand-in (a chooser stub or the chooser's
   test image) for `place`. The cases: every order and refusal of HANDS.md 4 to 6 with their precedence; a line damaged in its check
   sum, one at 1,054 and 1,055 bytes, one whose end is lost and then a lone LF; the repeat; the owner's key mid-order (the monitor's
   `sendkey`); hands off over a restart; look against a screendump cell by cell; the strip's word; the notes at 487 and 488 bytes; the
   rub-out; the refusals at the words; no handoff. Seed 6's cases written now, run with `--seed 6`. Red on seed 4 (it knows no hand line).
   The proposed `PROTECTED` lines and payload rows in `stage9/out/`: HANDS.md, hands.py, checkhands.py, test-9b.sh. **Stop for the freeze.**
3. **Hands, part 1:** the reader, the linger, look's lock, `facts` without the record, `look`, the human stamp, `! hands`, the replay,
   the strip's word. Gates: those checkhands cases; `./stage8/test-8d.sh 1 2 3`, alone.
4. **Hands, part 2:** `keys`, the line's owner, the rub-out, the refusals at the words, the notes' prefix, the 487, the repeat. Gates:
   checkhands green but seed 6's; `./stage8/test-8d.sh 1 2 3`, alone.
5. **The seed gate, red.** `checkseed.py`, `test-9b.sh` part `seed`, `test-seeds.md`. Offline: every record state and chooser case
   against hands.py's model. In the twin: every record state planted and the chooser's line for each; QEMU killed after each write of
   section 3, the next start as its table says; a seed that hangs before step 1, one after step 6, one that faults, one never kept (the
   five minutes); the evidence cleared; the seed's range kept free; the planted note build; one run with `-m 8G`. Proposed freeze lines
   in `stage9/out/`: checkseed.py, test-seeds.md. **Stop for the freeze.**
6. **The chooser and the image:** `chooser.asm`, `mkesp9b.py` (seed 4 as a stand-in file until item 8). Gates: checkseed's chooser part;
   `checkboot.py` on the new image, beside it.
7. **The seed's side:** the `seed` orders, the keep, the five minutes, the record in `facts`, the bound. Gates: checkseed whole;
   checkhands; `./stage8/test-8d.sh 1 2 3`, alone.
8. **Seed 5 recorded:** `./stage8/test-8d.sh 1 2 3` then `4` on one clean commit, alone; `test-9b.sh` whole; the record's line in a
   later commit (SEED.md); `esp-9b.img` with seed 5, its sum; CLAUDE.md's gate lines. **Green pending the oracle: a review.**
9. **Seed 6, the mouse:** `point`, `click`. Gates: checkhands with `--seed 6`; `test-9b.sh`; `./stage8/test-8d.sh 1 2 3`, alone.
10. **Seed 6 recorded, and the seed made to hang:** the chain as item 8, alone; seed 6's line; the hang seed built by
    `test-seeds.md`'s recipe and its sum for the helper's list. Review.
11. **The day's tool and paper:** `boot-day.py` replaces (ruling 10: 9a's image to 9b's, the same paste twice, a partition that took a
    seed over the cable); `HP-9b.md` with the plain words (ruling 17: look reads the owner's notes, Claude's notes say `hands: typed`;
    ruling 18: the 3 s and the power button); `day/boot9b`. Gate: `checkday.py` (the replay and the Ubuntu twin), port-free.
12. **The rehearsal of the visit** (ruling 16): `rehearse9b.py` runs the orchestrator's copies of `hp-lined` and `hp-mcp` against the
    twin on `esp-9b.img`: facts, the echo app opened, typed into, read and closed, the owner's key, seed 6 given and kept, the hang
    seed given and the way back. Gate: `rehearse9b: PASS`.
13. **The visit, then the closure** (the orchestrator and the owner; section 7).

## 6. Gates

| Item | Gates | Beside |
|---|---|---|
| 1 | `python3 stage9/hands.py` | anything |
| 2, 5 | the new checker red on the seed as it is, green on its own offline part | each other, checkboot |
| 3, 4, 7, 9 | the ring's checkers; `./stage8/test-8d.sh 1 2 3` | the 8d chain alone |
| 6 | checkseed's chooser part; `checkboot.py` | each other |
| 8, 10 | `./stage8/test-8d.sh 1 2 3`, then `4`, one clean commit; `test-9b.sh` | alone |
| 11 | `checkday.py` | checkseed, checkhands |
| 12 | `rehearse9b.py` | nothing |

## 7. The visit

Only the HP shows: that its firmware starts the chooser at a path and loads a seed from a buffer; that seed 5 runs as its child; that
the Q77's TCO, armed by the chooser, resets a hung try, and when; lost bytes on the real 16550 through Kiln's helper; BlockIo's writes
holding; the real times of a look and a seed; that the owner's key stops Claude.

0. Before it, on mlrig: the owner installs Kiln's updated `hp` helper with its seed list (seed 6, and the hang seed for this day), and
   is told in plain words that `look` shows Claude the screen, his notes included, and that Claude's notes are kept as `hands: typed`.
1. The Ubuntu stick in, the power button, the desktop. 2. The same one line as before in the black window.
3. The orchestrator pastes `bash ~/Projects/germos/stage9/day/boot9b`: check, remove, install `esp-9b.img`, check (PASSED, its sum),
   the boot entry read back. 4. The stick out; the power button once.
5. The orchestrator: `facts` says place `file`, seq 1. Claude opens the calculator, types a sum, reads the answer, closes it.
6. When Claude says "press a key now", the owner presses one letter; Claude's typing stops there.
7. `give_seed` with seed 6: the HP restarts by itself into place `a`, and it is kept. Claude clicks with seed 6's mouse.
8. `give_seed` with the hang seed: the HP restarts into `b`, hangs, and about 60 s later comes back on `a` by itself
   (`chooser: … why trying`). The power button only if Claude asks.
9. The owner's word.

Steps 1 to 4 and 6 are the least the owner's hands must do.

## 8. Risks, worst first

1. **A chooser fault that stops the HP starting from its disk.** Guards: USB starts first, and the stick with `bootdisk.py` puts back
   `esp-9a.img` or `esp-9b.img`; the file whenever in doubt; every record state planted in the twin; a reviewer at the disassembly.
2. **A write landing on notes, home or the tables.** Guards: the seed's fixed bound checked against the partition's boot sector; every
   write through `disk_gate` and read back; the gate plants out-of-range writes.
3. **A failed try demoting the live parts.** Guards: the chooser clears the evidence; a try that runs but is not kept leaves by the
   restart road, which halts the TCO.
4. **Hands acting against the owner.** Guards: the owner's 5 s, hands off kept over a restart, the strip's word, the refusals at the
   words, the server's stop.
5. **Claude reading private notes.** Guards: told beforehand; hands off refuses look; nothing read goes into a repository.
6. **Lost bytes on the real cable.** Guards: check sums both ways, the repeat, one line in flight, the linger.
7. **Ring 8 drifting.** Guard: every new path runs only after a hand line; the 8d chain on seeds 5 and 6.
