# Ring 9b — the test seeds, and the chooser's test builds

How every seed `stage9/checkseed.py` gives the chooser or sends over the cable is made, and what each shows.
Written with the seed gate (plan item 5) from `stage9/HANDS.md`, and brought up to date after the gate's review
(item 5c, rulings 83 to 97) and its second reading (item 6b, rulings 102 to 109). **None is made from a file outside the repository**: each is the seed under test,
the fixture `stage9/fixtures/badseed9b.asm`, or bytes the checker writes itself. `checkseed.py`'s `test_seeds()`
and `assemble_badseeds()` make them, under `stage9/out/checkseed/`; nothing here is a committed binary.

## The seed under test

`stage8/out/BOOTX64.EFI` as `./stage8/mkimage.sh` builds it from `stage8/stage8.asm`, or the file named by
`--efi`. It is `\EFI\GermOS\SEED.EFI` on every image the gate makes (HANDS.md 7.4), and the stand-in starts it
on the boots of the seed's side alone.

## Made from the seed under test

| Name in the gate | How it is made | What it shows |
|---|---|---|
| **the seed in its place** (`pad`) | the seed under test, then 4,096 zero bytes | the try's seed: a whole place the record names, which runs; its own SHA-256, so `facts`' `sha` tells it from the file |
| **another seed** (`other`) | the seed under test, then 8,192 zero bytes | a whole place that is not the seed the record names (HANDS.md 8.2 rule 5: `tryfail`) |
| **bad bytes** (`place=p:bad`) | the seed in its place under a right header, its last byte (in its last sector) turned over (XOR 0xFF) | HANDS.md 10's `place=p:bad` (ruling 85): a header that is right over bytes that are not, so the place is not whole |
| **1,048,064** bytes (`big`) | the seed under test, zero bytes to 1,048,064 | a place's capacity (2,047 sectors after the header), planted in `a`, `b` and `c` and started from each; and sent over the cable into `a` (2,047 `put`s, the last at partition sector 4,095) and into `c` (the last at 8,191, ruling 83) |
| **1,048,065** bytes (`over`) | the seed under test, zero bytes to 1,048,065 | one more: `seed begin` answers `seed: size`; as `SEED.EFI` the chooser says `start none` (8.2, **the file**); a header that claims it is not valid (7.3), so the place is not whole: `check` |
| **wrong**: the bytes are not what the sum says | the seed in its place, sent with byte 100 of sector 3 turned over (XOR 0xFF) while `seed begin` carries the right sum | `seed end` answers `seed: wrong` with the sum it found; the header stays zero; sector 3 sent again, `seed end` answers `seed: end`. Also a byte turned over on the disk itself, between the last `put` and `seed end` (ruling 89): `seed: wrong` |

## Made by the checker

| Name in the gate | How it is made | What it shows |
|---|---|---|
| **1 byte** (`one`) | the single byte `M` (0x4D); its one `put` carries 511 bytes of 0x5A after it (or zeros) | `seed: begin a 0001`, one `put`, `seed: end` over the first byte alone, the rest of the sector written as it came (5.4); in a place as a try, the firmware refuses it: `failed`, the good one, why `load` |
| **junk** | 4,096 bytes, byte *i* = (7 *i* + 3) mod 251; no `MZ` | a whole place whose seed the firmware's LoadImage really refuses: HANDS.md 10's `refuse=` in the twin; and as `SEED.EFI`, the file refused: `start none`, and the firmware goes on (ruling 88) |

## From `stage9/fixtures/badseed9b.asm`

Each is assembled by `nasm -f bin -D KIND stage9/fixtures/badseed9b.asm -o stage9/out/checkseed/fixtures/badseed9b-kind.bin`
(`KIND` one of `HANG1`, `HANG6`, `FAULT`, `RANGE`, `RETURN`). The gate plants the first three in place `a` with a
record in state `try` naming it, on a disk whose notebook has a live part (ring 8d's `i8042` history and its
part), so that a chooser that left the watchdog's evidence would have the good seed blame that part
(`S8: recovery i8042 watchdog`); the gate counts "not blamed" only once the good seed has said it loaded that part
(`S8: part i8042 live dd052b56e8cee593`, ruling 96).

| Name | What it does | What the gate waits for |
|---|---|---|
| **hang1**: hangs before the loader's step 1 | says `badseed: hang1`, then loops for ever | the chooser's watchdog, armed with 100 (HANDS.md 8.5), resets it: in QEMU's trace the TCO's second expiry comes 2 × 100 × 0.6 s = 120 s (within 8 %) after the arming's last write (about 60 s on the HP), and the next chooser line within 60 s of that expiry, the firmware's start (ruling 95); the chooser finds `trying`: **fail**, the evidence cleared and the timer halted, the file, why `trying`; the seed blames nothing |
| **hang6**: hangs after step 6 | says `badseed: hang6`, then does to the TCO what the seed's loader does at its step 1 (halt) and at its step 6 (`tco_arm` with 25), says `badseed: armed`, and loops | its own watchdog resets it: the second expiry 30 s (within 8 %) after its own arming; then as hang1 |
| **fault** | says `badseed: fault`, loads an IDT of limit 0 and executes `int3`: a triple fault | the machine resets at once: the next chooser line within 60 s of the try's line (the firmware's start); then as hang1 |
| **range** | never meant to run: relocations stripped, ImageBase 0x10000, SizeOfImage 0xFFFE0000, a range over every page below 4 GiB, the chooser's own included (8.6) | a refused load (ruling 97): as `SEED.EFI`, `chooser: start none try no seq 00000001 why own`, no seed, nothing written, the firmware goes on; as a try in `a`, `failed`, the file, why `load`; as the good place `a`, the file, why `load` |
| **return** | says `badseed: return`, then returns EFI_SUCCESS from its entry point | a StartImage that returns (8.2, ruling 88), each start with its own line: as the try, the chooser unloads it, **fail**s it and starts the good one, why `load`; as the good place, the file, why `load`; as `SEED.EFI`, `start none` and the firmware goes on |

**The visit's hang seed** (plan item 10, HANDS.md 9.1: on the helper's list for the visit only) is **hang1**,
made by the recipe above with `-D HANG1`; nasm's output is the same for the same source, so its sum can be
computed again from the repository.

## The seed that runs and is never kept

**never kept**: the seed in its place, planted as a try, on a disk with the HP's two live parts as ring 8d's
twin plants them (`i8042` live past probation, and `stage8/fixtures/disk-good.bin` as `part-disk`, taken and live:
ruling 84); the chooser notes `trying` and starts it; the seed loads both parts and says `S8: healthy`; nobody
sends `seed keep`. The seed prints `seed: not kept` (sealed) 300 s after its ready line by its own clock (the obs
page's `now` against `tsc_boot`, ruling 95), as soon as nothing of the owner's holds it back (5.4), and takes
`germos restart`'s road, with the old driver's flush (0xEA) before the reset; the chooser then finds `trying`:
**fail**, the good one. The stand-in boots `five-line`, `five-keys` and `five-sitting` show the owner holding it
back: their text on the prompt line from 290 s to 320 s, a mouse move every second from 293 s to 318 s, a sitting
from 290 s to 320 s. `five-tryno` (a start with try no) and `five-kept` (a try kept at once) live past 320 s with
no `seed: not kept` and no restart (ruling 91). Those times are the guest's seconds too, waited for by its clock for
at most 600 s of the host's after the ready line (ruling 102): a hold that did not cover the guest's 300 s, or a quiet
boot or `never kept` that did not reach its time, is red as "the run was too slow to judge, or the seed hangs" (a hung
seed's clock stops too), never as a wrong answer. The quiet boots are waited for to the guest's 321 s, one second past
the 320 s they are judged by; a wait for the guest's clock ends when QEMU has died, with one error of its own.
`keep-live` (ruling 106) is the same disk started by the stand-in and kept, with both live parts, as every keep on the
HP will be.

## The chooser's test builds

The chooser is assembled from `stage9/chooser.asm` with `nasm -f bin -i stage9/` (so it may include files from
`stage9/`). Besides the release build, the gate makes three test builds; the visit's chooser is the release
build, which carries none of them (the gate checks that it has neither the flush line nor the fault table). No
build carries a UTF-16 `PLACE-` (ruling 112). After `start none` the gate does not hold the firmware to its spelling
(ruling 120): a line that begins `BdsDxe:`, or a boot option started, is enough; the chooser's and the seed's own lines
stay exact.
**The release build is the test build** (ruling 90): the gate also preprocesses each build (`nasm -E`, the same
defines) and compares the texts, `%line` directives left out and the number taken out of nasm's own labels (`..@N.`,
which count the macro calls before them and so move when a test build adds one: ruling 103): SHOW_FLUSH and
PLANT_FAULTS only add lines, which means the release's lines stand in the test build, all of them, in order; and
PLANT_NOTE changes one place (one run of lines, at most four of the release's), nothing else.

- **`-D SHOW_FLUSH`** (HANDS.md 8.3, ruling 40): prints `chooser: flush S`, S FlushBlocks' EFI_STATUS in 16
  lowercase hex digits, right after rule 6's FlushBlocks.
- **`-D PLANT_NOTE`** (plan, "Against the rulings" 3; ruling 4): rule 6's `trying` write is aimed at the partition
  sector one past its end (131,072). The chooser's own bound (`disk_write`'s check, before every WriteBlocks) refuses
  it before the firmware is asked, which is right (ruling 109): the note's write fails, the chooser starts the good
  one, why `note`, and nothing reaches the disk. The firmware's own refusal of a write is tried by the fault table's
  kind 3 alone.
- **`-D PLANT_FAULTS`**: the fault table of the twin's unreadable and unwritable sectors, which QEMU cannot
  plant with a raw file under `out/` (the bodyguard refuses `blkdebug`). The build holds, once, the 8 bytes
  `GERMPLNT`, then a u32 count (at most 8), a u32 zero, then 8 pairs of u32 partition sector and u32 kind; the
  checker writes the table into a copy. Around **every** ReadBlocks, WriteBlocks and FlushBlocks of the chooser's
  own partition BlockIo, and nowhere else:
  - kind **1**, unreadable: a ReadBlocks whose range holds the sector returns EFI_DEVICE_ERROR and reads nothing,
    until a WriteBlocks of it succeeds;
  - kind **2**, its first read fails: the first ReadBlocks whose range holds it returns EFI_DEVICE_ERROR, later
    ones read;
  - kind **3**, unwritable: a WriteBlocks whose range holds it returns EFI_DEVICE_ERROR and writes nothing;
  - kind **4**, lost (ruling 86): a WriteBlocks whose range holds it returns EFI_SUCCESS and writes nothing, not
    even the other sectors of its range: HANDS.md 10's `note=lost`, on the `trying` write's sector;
  - kind **5**, the flush fails (ruling 86): every FlushBlocks returns EFI_DEVICE_ERROR and flushes nothing; its
    sector is 0 and means nothing: HANDS.md 10's `flush=fails`;
  - kind **0x10000 + N**, N from 0 to 511, a byte spoilt (ruling 96): a ReadBlocks whose range holds the sector
    returns it with its byte N turned over (XOR 0xFF), the disk untouched. On partition sector 0, at N = 510, 82,
    11, 14, 28 and 32, each field of HANDS.md 7.1 is wrong once for the chooser while the firmware's FAT driver,
    which reads the true sector, still finds the chooser and the file.

  A sector may have kinds 1 and 3 (HANDS.md 10's `zero=fails`, planted on the first unreadable copy only, so that a
  second zeroing, which 8.2 rule 2 forbids, would land and be seen). So the twin shows HANDS.md 10's `?`, `!`,
  `read=`, `note=lost`, `flush=fails` and `zero=fails` through the chooser's own code for a failed read, write or
  flush; the firmware's own read errors it cannot show.
