# Ring 9b — Hands and eyes, and a new seed over the cable · plan

A draft from the planning run of 1 January 2027, for the reviewer. Spec: `stage9/spec-9b.md`.

## 1. The spec's six questions, answered from the code

**Q1. Where the two places lie, and what the write gate says.** They go in the boot partition's *reserved sectors*, which no FAT driver reads or writes. The new image is made with `mformat -R 8192` (today's line is `stage9/mkesp.py:44`). Positions are counted from the partition's first sector, LBA 69,632 (`bootdisk.py:48`):
- the record, in two copies: 2,048 and 2,056;
- place A: 4,096 to 6,143;
- place B: 6,144 to 8,191.

Every start is a multiple of 8 sectors, so no two of them share a 4 KiB physical sector. This needs no table change, no change to `bootdisk.py` (`install` only asks for a 64 MiB FAT32 image, `bootdisk.py:319`) and no change to the loader's `gpt_validate`.

The write gate takes any absolute LBA:
- `disk_gate` (`loader.asm:4773`) has no range check;
- only `blk_rw` bounds a write to a partition (`loader.asm:2311-2321`);
- live, a write goes through the grown part and is read back by the old driver (`loader.asm:5015-5023`). The key sectors and the fingerprints cover only LBA 0, LBA 1 and the two stores, so a write at LBA 71,680 and above touches none of them.

The seed's writer therefore carries its own bound: partition sectors 2,048 to 8,191 only, refused otherwise. **No frozen file opens.**

**Q2. What watches between the chooser's start and the new seed's health mark.**
- **The firmware's UEFI watchdog** covers only until `ExitBootServices` (`loader.asm:352`), which comes early. It is a bonus, not a guard. The HP's behaviour is unknown.
- **The chipset's TCO watchdog.** The loader halts it at step 1 and arms it at step 6. Both happen only on boots whose notebook holds a molt note (`loader.asm:3802`, `3813-3815`), and the arming only when a part loads (`3868`, `3889`).
- So on a try, the chooser arms the TCO itself before it starts the new seed (`TCO_TMR` = 100: 120 s in the twin, about 60 s on the HP, whose Q77 resets after half the datasheet's time, PARTS.md:1926).
- **Where neither covers:**
  (a) between the loader's step 1 and step 6: the known answer, recovery, the 3 s Esc window and the door, all frozen code shared with seed 4;
  (b) a boot where no part loads;
  (c) a seed that keeps petting the watchdog but cannot confirm itself. For (c), one press of the power button.
- On the HP both slots are live, so in practice (c) is the only manual case.
- **A failed try must not demote the live parts.** The HP does not keep `SECOND_TO_STS` across a reset (`HANDOVER.md:5485`). The twin does, and an old seed that finds that bit set, with only live parts, demotes every one of them (PARTS.md:597-600). So when the chooser finds a try that never confirmed, it clears `SECOND_TO_STS`, then `BOOT_STS`, before it starts the old seed.

**Q3. Does the seed run unchanged under a chooser?** Yes, if three conditions hold.
- The seed calls only LocateProtocol, FreePool, GetMemoryMap, AllocatePages and ExitBootServices with its own handle (`loader.asm:101,196,975,991,352`), plus the configuration table (`stage8.asm:9467`).
- **Condition 1: nothing else may sit at the seed's address.** It is a fixed-address image: ImageBase 0x400000 with relocations stripped (`stage8.asm:73,857-878`), so the firmware cannot move it. The chooser must not be linked there. It is position-independent with an empty relocation block, so the firmware may place it anywhere. It takes its own buffers with AllocateMaxAddress below 4 GB, never at 0x400000.
- **Condition 2: load from memory, with a fallback.** The seed is loaded with LoadImage from a buffer; if that is refused, from the file path `\EFI\GermOS\SEED.EFI`. Only the HP can show which of the two its firmware takes.
- **Condition 3: the handoff goes through the configuration table.** The chooser passes place, try and a nonce through a configuration-table entry under its own GUID, in memory below 4 GB that is not of the ordinary free kind. The seed takes nothing from the memory map but its trampoline page (the component and part regions are in its own BSS), so that memory survives.

**Q4. How many bytes may be sent before waiting for an answer.**
- The UART has a 16-byte FIFO (`loader.asm:766-768`), no interrupts and no flow control. The glass core's frames do not hold up the boot processor; the main loop's own turns do: disk writes, app steps, the shadow sweep, broker waits of up to 60 s.
- **The rule: one line in flight.**
  - A whole line of 16 bytes or fewer, its line end included, is always safe.
  - A longer line is sent only straight after an answer. After every hand answer the seed keeps reading the UART for 100 ms (the *linger*). Once a hand line's first byte is in, the rest is read in the same turn, with at most 20 ms between bytes.
  - Every hand line ends in a CRC-32 of itself, so a lost byte is answered `order: ?` and never becomes another valid order.
- QEMU's UART stops taking bytes when its FIFO is full and never drops one, so **the twin cannot show an overrun**. The gate sends damaged lines on purpose instead, and only the HP shows the real rate of losses.

**Q5. Which gates run again on seed 5.** Only the stage 8 chain builds `stage8/stage8.asm`:
- `./stage8/test-8d.sh 1 2 3`, 45.6 min;
- then `./stage8/test-8d.sh 4`, 137.5 min (`seed-record.md:13`), on the same clean commit with nothing run between. Inside it run 8c, then 8b, then 8t, then 8a; 8a's test 4 runs ring 7d's gate on stage 7's binary.

Stages 0 to 6 build their own binaries and are not touched. Ports 9999, 9998 and 9997 are shared, and PARTS.md:1844-1848 says the `slow` limit holds only on a quiet host. **So ring 8d's gates run alone.** Ring 9b's checkers use no port (serial over a unix socket in `stage9/out/`) and may run beside each other and beside `checkboot.py`, never beside 8d.

**Q6. The one visit.** Ring 9a's own road, unchanged: `bootdisk.py remove`, which spec-9a decision 1 requires at the start of every later day anyway, then `install --esp esp-9b.img`. `install` refuses an image other than the one already there (`bootdisk.py:342-344`); `remove` first clears that. The firmware's GermOS entry names the partition's GUID, which stays the same, so the entry is only read back. Steps in section 8.

## 2. What in the spec is wrong, too big, or dearer than it looks

1. **"A seed of 74 KB in under a minute" fails at 40 bytes a line.** The limit (`stage8.asm:11053`) leaves 12 bytes of payload a line: about 6,000 round trips, several minutes. A `seed put` line instead carries one sector, 1,024 hex digits, at most 1,060 bytes. Its own limit applies only to lines beginning `germos seed put `.
2. **Claude's notes cannot be marked in the record.** NOTEBOOK.md requires the reserved field to be zero (`stage3/NOTEBOOK.md:51,55-58`). Seed 4 would end the journal at such a note and write later notes over it. The mark has to be text: a line with any key from the hands is journaled as `hands: typed <text>`. **A human line beginning `hands: ` is then refused**, as `molt ` is today. That is the one change seen on every boot, and it needs the owner's word.
3. **Moves and clicks "where a decoded packet enters" would count.** An entry in the mouse ring counts in `pk` (`stage8.asm:1736`), which the spec wants real hardware only. Instead, `point` sets the pointer's position words exactly as `mouse_byte` does (`1689-1725`), and `click` builds the one popped entry, `mse_cur`, and calls `click_dispatch` (`1202`). No ring or part queue sees either. The arrow is drawn only after a real packet (`cursor_draw`, `9009`); a hand's `point` must count too.
4. **Busy after a mouse move is not there yet.** Today only `handle_key` stamps the last human key (`1052-1057`). The order poll will compare the heads of the keyboard, raw and mouse rings at every turn; any movement is a human. Hands never write those rings.
5. **The refusals need two more.** Besides `molt take` and `! hands`: `! trial`, and Enter on an empty line while trial two is in progress (`1144-1150`). Otherwise hands could start a sitting, and "the trials see only real hardware" would be false.
6. **`down` and `up` are deferred.** Nothing uses a held button yet. They come with the paint app.
7. **Decision 10 and done-when 3 conflict.** A seed made to hang is not in `seed-record.md`. Proposal: `stage9/test-seeds.md`, frozen, lists the ring's test seeds by recipe and SHA-256, and the helper accepts them on the HP day only.
8. **There is no going back to seed 4 by a try.** Seed 4 cannot confirm itself. It sits in place B of the first image as a fallback that is started only when A fails its check. The way back to seed 4 is the stick (ring 9a's tool with `esp-9a.img`).
9. **The first start of seed 5 is not protected.** It is installed as the good seed; the visit and the stick are its guard.
10. **Hands exist only on boots whose notebook holds a molt note** (`orders_on`, `stage8.asm:971-972`). The HP's does. The twin's tests plant one.
11. **`facts` needs the chooser's handoff** (Q3). With no chooser, for example from a stick, it says `place stick`.
12. **The strip word needs a place.** Row 1 holds 87 columns of text (`stage8.asm:548`). `claude` replaces the start of row 1's mode field (`9225`) for 3 s after a hand order. Item 4 checks it on both screens.

## 3. `stage9/HANDS.md` in outline

**Every line.**
- `germos ` first. Hand lines end ` <crc8>`, the CRC-32 (zlib's) of the text before it, in lowercase hex.
- `keys`, `point` and `click` carry `<n>`, two hex digits. The same `<n>` again repeats the last answer without acting again.
- Readers search for the marker (GOTCHAS.md:298-302), because the echo of typed keys can leave a line open on the serial.

**Refusals common to all hand orders.**
- `hand: off`: hands are off. This also refuses `look` and every `seed` order.
- `hand: busy`: a human key or mouse move in the last 5 s, or a sitting running.
- `order: ?`: not exact, or a bad CRC.

**`look` is never busy.**

| The line | The answer | Limits |
|---|---|---|
| `germos keys <n> <hex> <crc>` | `hand: keys <n> <taken>`; `... <taken> owner` when a human stopped it | 1 to 24 keys: 0x20-0x7E, 0D, 08, 09, 1B; line ≤ 80 |
| `germos point <n> <col> <row> <crc>` | `hand: point <n> <col> <row>` | a cell on the screen |
| `germos click <n> <crc>` | `hand: click <n>` | button 1 pressed at the pointer |
| `germos look` / `germos look since <m>` | `look: <m> <cols> <rows> <k> pointer <c> <r> focus <prompt\|app> app <name\|->`, then *k* lines `<row> <crc8> <text>`, then `look: end <m>` | one row a main-loop turn; `since` works only for the last look's number, else the whole screen |
| `germos facts` | `facts: place <a\|b\|stick> try <yes\|no> record <seq> a <sha16\|-> b <sha16\|-> cols <c> rows <r> focus <..> app <..> hands <on\|off>` | answered even with hands off |
| `germos seed begin <len> <sha256>` | `seed: begin <a\|b>` | refused while a try is pending or unconfirmed; the place is the one not good |
| `germos seed put <i> <hex1024> <crc>` | `seed: put <i>` or `seed: again <i>` | sector *i*; line ≤ 1,060 |
| `germos seed end` | `seed: end <sha16>` or `seed: wrong <sha16>` | the place read back and hashed |
| `germos seed try` | `seed: try <a\|b>` | the place not good must hold a whole seed |

- **Eyes.** `look` reads the four surfaces as `cell_repaint` does (`stage8.asm:9040`). Bytes 0x20 to 0x7E are sent as they are; anything else as `?`.
- **In GermOS** (typed by a human; hands are refused): `! hands off` and `! hands on` journal `hands: off` and `hands: on`; the replay at boot restores the last one.

**Time at 115,200 baud** (11,520 bytes a second):
- **A full look**, 120 × 67: 67 × 136 + about 110 bytes ≈ 9.2 KB, **0.80 s**.
- **A `keys` order:** 74 bytes, 6.4 ms.
- **A whole seed**, 73,728 bytes, 144 put lines:
  - the put lines, 144 × 1,057 bytes ≈ 152 KB: 13.2 s;
  - the answers: 0.3 s;
  - 144 turnarounds at about 25 ms: 3.6 s;
  - the disk: about 1 s;
  - **in all about 19 s.**
- **Then the restart to the confirmation:** about 1.5 to 2 min (the 60 s health mark).

## 4. The disk, and every stop

**The sectors.**
- **The record**, in two copies (absolute LBA 71,680 and 71,688). Fields:
  - the mark `GERMSEED`, version, `seq`;
  - the good place;
  - the state: settled, try, trying or failed;
  - the try place, the nonce, the try's length and SHA-256;
  - a CRC-32 at byte 508.
- **The newest valid copy wins.** Every write goes to the *other* copy, so a torn write leaves the one before it.
- **Each place** (absolute 73,728 and 75,776) begins with a header sector (`GERMPLAC`, length, SHA-256, CRC). The seed follows, up to 1,048,064 bytes.
- **The first image:** A holds seed 5 and is good; B holds seed 4; the record is settled with A good.

**An update, write by write, and what the next start does after a stop there.**

| Write | By | A stop after it: the next start |
|---|---|---|
| W1: B's header zeroed | `seed begin` | settled A: A |
| W2 to W145: B's sectors, one per `put` | the seed | A |
| W146: B's header, after the read-back matched | `seed end` | A (B whole but not tried) |
| W147: the record, state try for B | `seed try` | torn: the old copy, A; whole: the chooser sees try |
| C1: the record, state trying, new nonce, read back, flushed | the chooser | torn: try again, C1 repeated; whole: TCO armed, B started |
| S1: the record, settled, B good | B confirming | torn: trying is found, so failed, A; whole: B from now on |
| F1: the record, state failed, A good | the chooser finding trying | torn: trying again, F1 repeated, A |

If B fails its check at C1, the chooser writes F1 and starts A.

**B confirms only when all of these hold:**
- the configuration table says try, with the record's nonce;
- the health mark has passed, or 60 s since `ready` on a boot with no part;
- at least one order line has been answered this boot, which proves the cable, the update's own road.

On a boot with no part, B also halts the chooser's TCO (`tco_find`, `tco_halt`).

**Four kinds of bad seed:**
- **Hangs early** (before the loader's step 1): the chooser's TCO resets, the next start finds trying, and the HP is back on A. Nothing was journaled.
- **Hangs late** (after step 6): the seed's own TCO resets, the same road. It leaves one `molt boot` with no `molt healthy`, an unhealthy run of 1, so the old seed retries its parts (PARTS.md:598).
- **Faults:** `exc_common` stops the pets, and it goes as whichever of the two it falls in. Between step 1 and step 6, or on a boot with no part: the power button.
- **Never gets a network:** it confirms. The cable, not the network, judges a seed. `germos seed try` takes the HP back to the other place.

## 5. What changes

**`stage8/stage8.asm`** (not frozen, `protect-tests.py:240-241`):
- **`order_poll` (11058):** a 1,152-byte line buffer; the 40-byte rule kept for every line that is not a hand order; the wait only on hand lines; the linger; the ring-head check for humans; the dispatch to new `hand_*` and `seed_*` routines before `order_unknown` (11144).
- **`handle_key` (1051):**
  - no human stamp while the hands type;
  - at Enter, a line holding any hand key is checked against the refusals and, if refused, rubbed out;
  - at `.journal`, the `hands: typed ` prefix;
  - `line_is_reserved` also refuses a human line beginning `hands: `.
- **`bang_line`:** `! hands off` and `! hands on`. **The replay at boot:** the hands state.
- **The pointer:** new `hand_point` and `hand_click`; `cursor_draw` (9008) also draws after a hand's `point`. **The strip:** `strip_format`'s mode field (9225).
- **The health mark (10863)** and a 60 s point on boots with no part: `seed_confirm`. **The configuration table walk (9467):** the chooser's GUID.
- **New routines:** `hand_look` (one row a turn), `hand_facts`, `seed_begin`, `seed_put`, `seed_end`, `seed_try`, a line CRC (built on `crc32_update`, `loader.asm:2263`) and a hex reader.
- **Rules:** every write goes through `disk_gate`, with partition sectors 2,048 to 8,191 as the only range; SHA-256 by the loader's routines.

**New files:**
- `stage9/chooser.asm`;
- `stage9/mkesp9b.py` (ring 9a's `mkesp.py` stays unchanged);
- `stage9/seedplace.py` (a Python model of the record and the places, shared by the checks and the day);
- `stage9/hands.py` (a reference client);
- `stage9/HANDS.md`, `stage9/test-seeds.md`;
- `stage9/test-9b.sh`, `stage9/checkhands.py`, `stage9/checkseed.py`;
- `stage9/HP-9b.md`, `stage9/day/boot9b`.

**Frozen files: none opened.** Three things make that possible:
- PARTS.md's "anything else is `order: ?`" is narrowed by HANDS.md only for the new words;
- item 1 proves by grep that no frozen checker sends them;
- no line of `loader.asm` changes.

## 6. Items, in build order (one run each)

Hands come first, so the update cannot hold them up.

1. **HANDS.md and the survey.** The document, and greps of every frozen checker for:
   - lines beginning `germos keys|look|point|click|facts|seed`;
   - human lines beginning `hands: `;
   - strip row 1;
   - "seed 4 is the last line";
   - slow senders on the order line.

   Also: the twin's screen size; `mformat -R 8192` giving FAT32 with 1-sector clusters (in `out/`). No QEMU. Side by side: nothing needed.
2. **The hands gate, red.** `test-9b.sh` part 1, `checkhands.py`, `hands.py`. The twin: serial over a unix socket, drained (GOTCHAS.md:234-237); a planted molt note; a home image carrying `stage6/echo.bin` and `stage6/pointer.bin`, written on the host by HOME.md's format. The cases: every order, refusal, CRC damage, duplicate `<n>`, the owner's key in the middle, hands off over a restart, look compared with a screendump read cell by cell, the strip word, the notes' prefix. The proposed `PROTECTED` lines go in `out/`. **Stop for the freeze.**
3. **Hands, part 1:** the line reader, the linger, `facts`, `look`, the human check, `! hands`, the strip word. Gates: checkhands, its part green; `./stage8/test-8d.sh 1 2 3`, alone.
4. **Hands, part 2:** `keys`, `point`, `click`, the refusals, the notes' prefix. Gates: checkhands all green; `test-8d.sh 1 2 3`, alone.
5. **The seed gate, red.** `checkseed.py`, `seedplace.py`, `test-seeds.md`:
   - every torn and planted record state, offline and by the chooser in the twin;
   - QEMU killed after each answer from W1 to W147;
   - the early hang, the late hang, the fault and the no-network seed;
   - the evidence cleared;
   - the 0x400000 rule.

   **Stop for the freeze.**
6. **The chooser and the image:** `chooser.asm` and `mkesp9b.py`. Gates: checkseed's chooser part; `checkboot.py` with the new image, side by side.
7. **The seed's side:** the `seed` orders, the confirmation, the handoff. Gates: checkseed all; checkhands; `test-8d.sh 1 2 3`, alone.
8. **The day:** `HP-9b.md`, with the plain words about look reading the owner's notes first; `day/boot9b`; rehearsed against the replay and the Ubuntu twin (checkday). Port-free, beside checkseed.
9. **Seed 5 recorded:** the whole chain, `test-8d.sh 1 2 3` then `4` on one clean commit, alone; `test-9b.sh` whole; the record's line in a later commit (SEED.md); `esp-9b.img`'s sum; CLAUDE.md's gate line. **Green pending the oracle: a review.**
10. **The HP visit, then the closure.**

**One ring or two?** One. Hands alone would cost a visit now and another for the update. The update's pieces, the chooser above all, have to be right the first time anyway. If the update half stalls after item 7, item 9 can make a hands-only image (seed 5 as `BOOTX64.EFI`) by the owner's choice, for one visit.

## 7. Earlier gates on seed 5

See Q5: `./stage8/test-8d.sh 1 2 3` (45.6 min), then `./stage8/test-8d.sh 4` (137.5 min), alone, at items 3, 4 and 7 (part 1 only) and whole at item 9. Ring 9b's port-free checkers run beside each other and beside `checkboot.py`, never beside ring 8d.

## 8. What only the HP can show, and the visit

**Only the HP shows:**
- that its firmware starts the chooser, and which load works: from memory or from the file;
- that seed 5 runs as the chooser's child;
- that the Q77's TCO, armed by the chooser, resets an early hang, and in how long;
- overruns on a real 16550 with Kiln's helper's delay, and whether 100 ms of linger is enough;
- that the record's writes through the firmware's BlockIo hold;
- the real time of a look and of a seed;
- that the owner's key stops Claude.

**The visit:**
0. Before it, on mlrig: the owner installs Kiln's updated `hp` helper. He is told in plain words that `look` shows Claude his notes.
1. The Ubuntu stick in, the power button, the desktop.
2. The same one line as before in the black window.
3. The orchestrator pastes `bash ~/Projects/germos/stage9/day/boot9b`: check, remove, install, check (PASSED, the image's sum), the boot entry read back.
4. The Ubuntu stick out; the power button once.
5. The orchestrator: `facts` says place a; Claude opens the calculator and types a sum.
6. When Claude says "press a key now", the owner presses one letter.
7. The orchestrator: seed 5 again into B; the restart by itself; B confirmed. Then the early-hang test seed; back on B by itself. The power button only if Claude asks.
8. The owner's word.

Steps 1 to 4 and 6 are the least the owner must do by hand.

## 9. Risks, worst first

1. **A chooser fault that stops the HP starting from its disk.** Guards: USB starts first, so the stick plus `bootdisk.py` puts back `esp-9a.img` or `esp-9b.img`; the chooser starts A whenever in doubt and hands back to the firmware on any error; every record state planted in the twin; a reviewer at the level of the disassembly.
2. **A write landing on notes, home or the tables.** Guards: a fixed range checked in the seed's writer; every write through `disk_gate` with its read-back; the key-sector checks; fingerprints at restart; the gate plants out-of-range orders.
3. **A failed try demoting the live parts.** Guards: the chooser clears the evidence; seed 5 journals no new note shape; after a failed try the helper waits for `S8: healthy` before any restart.
4. **Hands acting against the owner.** Guards: the owner wins, 5 s busy, hands off kept over a restart, the strip word, the refusals.
5. **Claude reading private notes.** Guards: told beforehand; hands off refuses look; nothing goes into a repository.
6. **Lost bytes on the real cable.** Guards: CRC, `<n>`, one line in flight, the linger.
7. **A confirmed seed that fails on a later boot.** Guards: `germos seed try` back to the other place; the stick.
8. **Ring 8 behaviour drifting.** Guard: every new path runs only after a hand order; the 8d chain re-runs on seed 5.
9. **The spec's amendments** (2.2, 2.5, 2.7): each needs the owner's word before item 2.
