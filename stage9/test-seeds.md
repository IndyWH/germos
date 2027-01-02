# Ring 9b — the test seeds, and the chooser's test builds

How every seed `stage9/checkseed.py` gives the chooser or sends over the cable is made, and what each shows.
Written with the seed gate (plan item 5) from `stage9/HANDS.md`. **None is made from a file outside the
repository**: each is the seed under test, the fixture `stage9/fixtures/badseed9b.asm`, or bytes the checker
writes itself. `checkseed.py`'s `test_seeds()` and `assemble_badseeds()` make them, under
`stage9/out/checkseed/`; nothing here is a committed binary.

## The seed under test

`stage8/out/BOOTX64.EFI` as `./stage8/mkimage.sh` builds it from `stage8/stage8.asm`, or the file named by
`--efi`. It is `\EFI\GermOS\SEED.EFI` on every image the gate makes (HANDS.md 7.4), and the stand-in starts it
on the boots of the seed's side alone.

## Made from the seed under test

| Name in the gate | How it is made | What it shows |
|---|---|---|
| **the seed in its place** (`pad`) | the seed under test, then 4,096 zero bytes | the try's seed: a whole place the record names, which runs; its own SHA-256, so `facts`' `sha` tells it from the file |
| **another seed** (`other`) | the seed under test, then 8,192 zero bytes | a whole place that is not the seed the record names (HANDS.md 8.2 rule 5: `tryfail`) |
| **1,048,064** bytes (`big`) | the seed under test, zero bytes to 1,048,064 | a place's capacity (2,047 sectors after the header), planted in `a`, `b` and `c` and started from each; and sent over the cable into `a` (2,047 `put`s, the last at partition sector 4,095) |
| **1,048,065** bytes (`over`) | the seed under test, zero bytes to 1,048,065 | one more: `seed begin` answers `seed: size`; as `SEED.EFI` the chooser says `start none` (8.2, **the file**); a header that claims it is not valid (7.3), so the place is not whole: `check` |
| **wrong**: the bytes are not what the sum says | the seed in its place, sent with byte 100 of sector 3 turned over (XOR 0xFF) while `seed begin` carries the right sum | `seed end` answers `seed: wrong` with the sum it found; the header stays zero; sector 3 sent again, `seed end` answers `seed: end` |

## Made by the checker

| Name in the gate | How it is made | What it shows |
|---|---|---|
| **1 byte** (`one`) | the single byte `M` (0x4D); its one `put` carries 511 bytes of 0x5A after it (or zeros) | `seed: begin a 0001`, one `put`, `seed: end` over the first byte alone, the rest of the sector written as it came (5.4); in a place as a try, the firmware refuses it: `failed`, the good one, why `load` |
| **junk** | 4,096 bytes, byte *i* = (7 *i* + 3) mod 251; no `MZ` | a whole place whose seed the firmware's LoadImage really refuses: HANDS.md 10's `refuse=` in the twin |

## From `stage9/fixtures/badseed9b.asm`

Each is assembled by `nasm -f bin -D KIND stage9/fixtures/badseed9b.asm -o stage9/out/checkseed/fixtures/badseed9b-kind.bin`
(`KIND` one of `HANG1`, `HANG6`, `FAULT`, `RANGE`). The gate plants each in place `a` with a record in state
`try` naming it, on a disk whose notebook has a live part (ring 8d's `i8042` history and its part), so that a
chooser that left the watchdog's evidence would have the good seed blame that part (`S8: recovery i8042 watchdog`).

| Name | What it does | What the gate waits for |
|---|---|---|
| **hang1**: hangs before the loader's step 1 | says `badseed: hang1`, then loops for ever | the chooser's watchdog, armed with 100 (HANDS.md 8.5), resets it 105 to 140 s after the try's line (120 s in the twin; about 60 s on the HP); the chooser finds `trying`: **fail**, the evidence cleared and the timer halted, the file, why `trying`; the seed blames nothing |
| **hang6**: hangs after step 6 | says `badseed: hang6`, then does to the TCO what the seed's loader does at its step 1 (halt) and at its step 6 (`tco_arm` with 25), says `badseed: armed`, and loops | its own watchdog resets it 25 to 45 s after the try's line (30 s); then as hang1 |
| **fault** | says `badseed: fault`, loads an IDT of limit 0 and executes `int3`: a triple fault | the machine resets within 10 s; then as hang1 |
| **range** | never meant to run: relocations stripped, ImageBase 0x10000, SizeOfImage 0xFFFE0000, a range over every page below 4 GiB, the chooser's own included (8.6) | as `SEED.EFI`: `chooser: start none try no seq 00000001 why own`, no seed, nothing written |

**The visit's hang seed** (plan item 10, HANDS.md 9.1: on the helper's list for the visit only) is **hang1**,
made by the recipe above with `-D HANG1`; nasm's output is the same for the same source, so its sum can be
computed again from the repository.

## The seed that runs and is never kept

**never kept**: the seed in its place, planted as a try; the chooser notes `trying` and starts it; nobody sends
`seed keep`. The seed prints `seed: not kept` (sealed) 300 s after its ready line, as soon as nothing of the
owner's holds it back (5.4), and takes `germos restart`'s road; the chooser then finds `trying`: **fail**, the
good one. The stand-in boots `five-line` and `five-keys` show the owner holding it back: their text on the
prompt line from 290 s to 320 s, and a mouse move every second from 293 s to 318 s.

## The chooser's test builds

The chooser is assembled from `stage9/chooser.asm` with `nasm -f bin -i stage9/` (so it may include files from
`stage9/`). Besides the release build, the gate makes three test builds; the visit's chooser is the release
build, which carries none of them (the gate checks that it has neither the flush line nor the fault table).

- **`-D SHOW_FLUSH`** (HANDS.md 8.3, ruling 40): prints `chooser: flush S`, S FlushBlocks' EFI_STATUS in 16
  lowercase hex digits, right after rule 6's FlushBlocks.
- **`-D PLANT_NOTE`** (plan, "Against the rulings" 3; ruling 4): rule 6's `trying` write goes to the partition
  sector one past its end (131,072), which the partition's BlockIo refuses: the note is not written, the chooser
  starts the good one, why `note`, and nothing reaches the disk. HANDS.md 10's `note=lost` in the twin.
- **`-D PLANT_FAULTS`**: the fault table of the twin's unreadable and unwritable sectors, which QEMU cannot
  plant with a raw file under `out/` (the bodyguard refuses `blkdebug`). The build holds, once, the 8 bytes
  `GERMPLNT`, then a u32 count (at most 8), a u32 zero, then 8 pairs of u32 partition sector and u32 kind; the
  checker writes the table into a copy. Around **every** ReadBlocks and WriteBlocks of the chooser's own
  partition BlockIo, and nowhere else: kind **1**, unreadable: a ReadBlocks whose range holds the sector returns
  EFI_DEVICE_ERROR and reads nothing, until a WriteBlocks of it succeeds; kind **2**, its first read fails: the
  first ReadBlocks whose range holds it returns EFI_DEVICE_ERROR, later ones read; kind **3**, unwritable: a
  WriteBlocks whose range holds it returns EFI_DEVICE_ERROR and writes nothing. A sector may have kinds 1 and 3
  (HANDS.md 10's `zero=fails`). So the twin shows HANDS.md 10's `?`, `!`, `read=` and `zero=fails` through the
  chooser's own code for a failed read or write; the firmware's own read errors it cannot show.
