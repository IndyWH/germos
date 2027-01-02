# HANDS.md — Claude's hands and eyes in GermOS, and a new seed over the cable

Ring 9b's criterion for the lines on COM1 that let Claude type, look and give GermOS a new seed, for the disk's record and
places, and for the chooser that starts a seed: GermOS's side and the line. From `stage9/spec-9b.md` and the orchestrator's
rulings (`stage9/rulings-9b.md`), which hold where they differ. **To be frozen through the orchestrator after the reviewer has
read it.** Written from it alone: the seed's part in `stage8/stage8.asm`, `stage9/chooser.asm` and the twin's checkers. Kiln's
helper (`hp`) and the MCP server (`hp-mcp`) follow section 9; their socket words, list, files and tools are on a page of
Kiln's. `stage9/hands.py` is a reference for it; section 10's examples are computed by it and its self-test reads them back.

Where this document and `stage8/PARTS.md` ("The order line") differ, this document holds for the lines it names and for nothing
else. Every order of PARTS.md keeps its words, its 40 bytes, its answers and its busy rule.

## 1. Words

- **A hand line** is a line on COM1 that section 2.2 names. **The hands** are whatever sends hand lines (Kiln's helper).
  **A hand order** is any hand line but `germos facts`.
- **A human byte** is any byte the i8042 delivers from the keyboard or the mouse after the ready line: a key's press or
  release, a move, a button. Hands never make one: their keys enter GermOS after the driver (spec decision 3). Its time is
  taken where the byte is read from port 0x60, in the interrupt handler (`i8042_service` with no part loaded, `part_service`
  with one, shadow or live), never from a ring, so a byte that `finish_line` later throws away still counts.
- **A sitting** is trial one's or trial two's sitting in progress (`stage7/TRIALS.md`, `trials/TRIALS2.md`).
- **The ready line** is `S7: keyboard ready`. **A boot with orders** is one whose notebook holds a `molt ` note (PARTS.md);
  on any other boot GermOS reads no serial byte and no line here is ever answered.
- **The record**, **a place**, **the handoff** and **the chooser**: sections 7 and 8. **A partition sector** is counted from
  the boot partition's first sector (LBA 69,632 on the HP).
- **Numbers** on a hand line, in either direction, are lowercase hexadecimal digits of the stated fixed width. **CRC-32** is
  zlib's and the UEFI specification's: reflected polynomial 0xEDB88320, start 0xFFFFFFFF, final NOT; its check value over the
  nine bytes `123456789` is `cbf43926`. Written on a line it is 8 lowercase hex digits, most significant first.
- **A check sum of a text** is its CRC-32 so written. **Sealing** a text appends one space and the text's check sum.

## 2. The line

### 2.1 Bytes and ends

A line ends at CR (0x0D) or LF (0x0A); the end is not part of it. An empty line is ignored (the LF of a CR LF). Bytes are
read as PARTS.md says, and as section 3 adds.

### 2.2 Which lines are hand lines

A line is a hand line when it begins with one of these prefixes, each ending in one space: in seed 5 `germos keys `, `germos
look `, `germos facts `, `germos seed `; in seed 6 those four and `germos point `, `germos click `. Seed 5 reads `germos
point …` and `germos click …` as PARTS.md's unknown lines (`order: ?`). Every other line is PARTS.md's: at most 40 bytes.

### 2.3 Exact

A hand line is exact when all of these hold, and is then acted on; otherwise it is answered `hand: ?` and nothing else happens:

1. it is at most 1,054 bytes long;
2. its last 9 bytes are one space and 8 lowercase hex digits, and those digits are the check sum of every byte before that space;
3. the bytes before that space (its text) match one form of section 5 whole, with every field at its width;
4. for `keys`, every key is one section 5.1 allows; for `point`, the cell lies on the screen.

A hand line longer than 1,054 bytes is still read to its end, over as many turns as it takes (3.1), then answered once
`hand: ?`. So is any broken hand line: one line, one answer.

### 2.4 Answers

Every answer to a hand line is one line, or for `look` a counted run of lines, and every one of those lines is sealed: it is
a text, one space and the check sum of the text, then CR LF. Each text begins with a marker: `hand: `, `look: `, `facts: ` or
`seed: `. PARTS.md's answers (`order: …`, `molt: …`, `tsc: …`) are unchanged and carry no check sum.

An answer may begin mid-line, after the echo of typed keys (GOTCHAS.md). A reader takes the serial line up to its CR LF and,
left to right, the first marker at which the rest of the line, as a sealed text, has the right check sum: that text is the answer.

### 2.5 Lengths

| Order | Its text, then ` <check sum>` | Bytes without the line end |
|---|---|---|
| keys | `germos keys NN K…` with 1 to 24 keys, two digits each | 24 + 2 × keys: 26 to 72 |
| look | `germos look` | 20 |
| facts | `germos facts` | 21 |
| seed begin | `germos seed begin LLLLLLLL SHA` (SHA: 64 digits) | 100 |
| seed put | `germos seed put IIII DATA` (DATA: 1,024 digits) | 1,054 |
| seed end | `germos seed end` | 24 |
| seed try | `germos seed try` | 24 |
| seed keep | `germos seed keep SSSSSSSS` | 34 |
| point (seed 6) | `germos point NN CCC RRR` | 32 |
| click (seed 6) | `germos click NN` | 24 |

## 3. Timing

115,200 baud, 8N1: 11,520 bytes a second. COM1's receiver holds 16 bytes; GermOS polls it, with no interrupt and no flow
control, so bytes that come while GermOS is busy elsewhere for longer than the 16 bytes take are lost.

### 3.1 GermOS

1. At the top of each main-loop turn and part-loop turn it reads the bytes waiting, as PARTS.md says, but **at most 1,056
   bytes of COM1 in one turn** (the longest hand line and its CR LF); the linger's line (4) is counted apart, with its own
   1,056. A turn is bounded in time as well as in bytes (2). A line that has not ended stays where it is, to be continued at a
   later turn: there is no time limit on a line, only on a turn.
2. While the line so far begins with a prefix of section 2.2, or may still come to, and a byte of it came this turn, GermOS
   goes on reading until the line's end or the turn's 1,056th byte, waiting at most 20 ms for each next byte. **No line holds
   the machine:** every wait for a next byte, in a turn and in the linger (4), ends at once when a byte of the owner's waits to
   be served (a human byte came since the turn began, or a key or mouse byte the i8042 delivered is still in a ring the loop
   has not served), and a turn's waits end 500 ms after the turn's first byte. When a wait ends so, or 20 ms pass with no byte,
   the turn goes on and the line stays unfinished. Bytes that come back to back are read without a wait, so a turn still
   reads at most 1,056 bytes, 92 ms of the wire.
3. A line that ends during 1 or 2 is answered in that turn. A line past its limit (1,054 bytes for a hand line, 40 for
   PARTS.md's) is read and dropped at up to 1,056 bytes a turn, the owner's keys and clicks served between; one answer, at its end.
4. **The linger.** After the last line of every answer to a hand line, refusals included, GermOS waits up to 100 ms for a
   byte. If one comes it is the first byte of the next line, and GermOS reads that line as in 2, whatever its prefix; an empty
   line here is ignored and the wait goes on to its 100 ms. The linger has its own 500 ms, counted from its start, so that
   with its first wait it never lasts longer; and it ends at once, as in 2, when a byte of the owner's waits. A line that ends
   in the linger is answered at the top of the next turn, before any byte is read; one that has not ended goes on at a later
   turn. At most one hand line is answered in a turn.
5. While a `look` answer is being sent, over several turns, GermOS does not read COM1.
6. No linger follows an answer to a line of PARTS.md's.
7. No app step runs while GermOS waits for a hand line's next byte (2) or lingers (4): a line whose bytes come within 20 ms
   of each other, sent within 100 ms of an answer's last line, is read whole while a running app waits, if it has come whole
   within the 500 ms of 2 or 4 and no byte of the owner's waited meanwhile. A turn and its linger together hold the
   machine for 1 s at most: the owner's keys, the packet ring and the watchdog's pets never wait longer for a line.

### 3.2 The hands

1. **One line in flight.** Send a line, then nothing until its answer is whole (the one line, or `look: end`), but rule 3's LF.
2. Send the next line within 50 ms of the last byte of the previous answer when there is one, and whole, at once: a line whose
   bytes take longer than 500 ms to come is read over more than one turn (3.1 rule 2). A line sent later may meet a long
   turn and lose bytes, and so may one whose wait the owner's key or mouse ends; it is then answered `hand: ?` or `order: ?`,
   or not at all until rule 3. After `hand: ?` or `order: ?` send the same line again at once; after the third in a row,
   report that the line is damaged.
3. If no answer has begun 3 s after a line was sent, send one LF, and one more every 3 s. With no answer, report that GermOS
   did not answer only after 150 s when the last thing seen was a question, 600 s when it was a grow (the seed waits so
   long for the broker), and otherwise after 90 s.
4. A `look` answer is whole at `look: end`. If 90 s pass with no new line of it, report the look as lost.
5. An answer line whose check sum is wrong counts as `hand: ?` for rule 2. A `keys`, `point` or `click` is sent again with
   the same `NN`, so it is never acted on twice (section 4, step 2).
6. **An answer counts only when it fits the line sent:** its marker and word are ones section 5 gives that order (a refusal of
   section 4 fits any), and its number is the line's: `NN` for `keys`, `point` and `click`, `IIII` for `put`. Any other
   answer counts as `hand: ?` for rule 2, but `seed try` and `seed keep` are sent again only once, and only after a sealed
   `hand: ?` (nothing was done): with no answer that fits, `facts` decides (9.3). A `seed end` sent again gets its first answer
   again (5.4).

### 3.3 What things take

A `keys` order of 24 keys: 73 bytes, 6.3 ms on the wire. A whole `look` of the HP's 120 × 67 screen, every row full: about 9,840
bytes, 0.85 s and 69 main-loop turns. A seed of 73,728 bytes: 144 `put` lines, 151,920 bytes, 13.2 s; about 20 s in all.
The longest `put` line, 1,056 bytes with its CR LF, comes in 92 ms, well inside a turn's 500 ms. One byte every 19 ms keeps a
turn at most 500 ms, about 26 bytes, and the line goes on at the next turn.

## 4. Who may: the refusals, and which one wins

- **Hands off**: the last of `hands: off` and `hands: on` in the notebook is `hands: off` (section 6.4).
- **Busy for the owner**: a sitting runs, or a human byte came less than 5,000 ms ago.

A hand line meets these steps in order, and the first that applies gives its answer:

1. **`hand: ?`**: the line is not exact (2.3).
2. **The repeat**: a `keys`, `point` or `click` whose `NN` equals the `NN` of the last `keys`, `point` or `click` that GermOS
   answered with its own answer this boot: the same answer again, byte for byte, and nothing done. No `NN` is remembered at boot.
3. **`hand: off`**: hands are off. Every hand line but `germos facts`.
4. **`hand: busy`**: a sitting runs (every hand line but `facts` and `seed keep`); or a human byte came less than 5,000 ms ago
   (`keys`, `point`, `click`, `seed begin`, `seed put`, `seed end`, `seed try`).
5. **`seed: none`**: a `seed` order when the record is not usable (7.6).
6. The order's own refusals, in the order its section lists them.

| | ? | repeat | off | busy: sitting | busy: human | seed: none |
|---|---|---|---|---|---|---|
| keys | yes | yes | yes | yes | yes | |
| look | yes | | yes | yes | | |
| facts | yes | | | | | |
| seed begin, put, end, try | yes | | yes | yes | yes | yes |
| seed keep | yes | | yes | | | yes |
| point, click (seed 6) | yes | yes | yes | yes | yes | |

## 5. The orders

### 5.1 `germos keys NN KEYS`

`NN`: the order's number, two digits; the hands count it up by one for each new `keys`, `point` or `click`, modulo 256, starting
from one more than `facts`' `last`, or from `00` when `last` is `--`. `KEYS`: 1 to 24 keys, two digits each. A key is one of:
0x20 to 0x7E (a printable, with Shift already applied), 0x0D Enter, 0x08 Backspace, 0x09 Tab, 0x1B Esc.

Its own refusal: **`hand: line`** when the prompt line holds the owner's text (6.1), whatever has the focus.

Otherwise each key, in order, goes through the road a typed key takes (`handle_key`), marked as the hands' (6.1 to 6.3). Before
each key, and so before the first, GermOS looks for a human byte that came after the order began; there is one: it stops. The
answer is

    hand: keys NN TT WHY

with `TT` the keys taken, two digits, and `WHY`:

- `all`: every key was taken;
- `owner`: a human byte stopped it before key `TT` + 1;
- `full`: key `TT` + 1 is a printable bound for the prompt line, and the line already holds 487 bytes (6.2); it was not taken;
- `refused`: key `TT`, an Enter, met a refusal at its word (6.3); nothing after it was taken.

### 5.2 `germos look`

No refusal of its own. At the order GermOS copies the screen's cells: each cell's byte from the first of the four surfaces (the
strip, the choices row, the conversation, the app panel) whose region holds it, as `cell_repaint` paints it, without the block
cursor and without the arrow. The copy is made in one go, between two steps of a running app, so what one step draws is in it
whole or not at all. The answer is sent from that copy, never from the screen again, one line a main-loop turn:

    look: screen CCC RRR cursor CUR pointer PTR focus FOCUS app APP
    look: row 000 TEXT
    …                              one line for every row, 000 to RRR - 1, in order
    look: end RRR

- `CCC`, `RRR`: the screen's columns and rows, three digits each. The HP's monitor and the twin's display (1920 × 1080,
  16 × 16 cells) give `078 043`.
- `CUR`: the block cursor's cell as `CCC RRR`, from the first of the four surfaces whose cursor is on, or `-`.
- `PTR`: the pointer's cell as `CCC RRR` once a mouse packet (or, in seed 6, a `point`) has come this boot, or `-`.
- `FOCUS`: `app` when an app runs and has the keys, else `prompt`. `APP`: the running app's name, or `-`; in the name, every byte
  outside 0x21 to 0x7E, and the backslash, is written as a backslash and two digits.
- `TEXT`: the row's cells with every trailing space (0x20) dropped; of the rest, a byte from 0x20 to 0x7E but the backslash is
  sent as it is, and every other byte, and the backslash (0x5C), as a backslash and two digits. A blank row leaves the text
  empty, so the line is `look: row NNN` followed by two spaces and the check sum.

Nothing on the screen changes for a look, but the strip's word (6.6).

### 5.3 `germos facts`

Never busy, and answered with hands off. It changes nothing and lights nothing.

    facts: seed NAME place PLACE try TRY sha SHA seq SEQ good GOOD state STATE screen CCC RRR focus FOCUS app APP hands HANDS line LINE human HUMAN health HEALTH last LAST

- `NAME`: the seed's name, 1 to 8 bytes of `0-9a-z`, fixed in its build: `5` for seed 5, `6` for seed 6.
- `PLACE`: where the chooser started this seed, from the handoff: `file`, `a`, `b` or `c`; `none` without a valid handoff.
- `TRY`: `yes` when the handoff says this start is a try, else `no`. `SHA`: the handoff's 16 digits, or `-`.
- `SEQ`, `GOOD`, `STATE`: the newest record's seq (8 digits), good place and state, read from the disk at the order, when the
  record is usable (7.6); else `-` each.
- `CCC RRR`, `FOCUS`, `APP`: as `look`'s. `HANDS`: `on` or `off`. `LAST`: the `NN` section 4's step 2 would repeat, or `--`.
- `LINE`: whose the prompt line is (6.1): `owner`, `hands`, or `none` when it holds no byte.
- `HUMAN`: `yes` when a human byte came less than 5,000 ms ago, else `no`.
- `HEALTH`: `none` on a boot that loaded no part; on one that did, `yes` once the health mark has been taken (PARTS.md, the
  `health_done` of `germos restart`'s refusal), else `no`.

### 5.4 The `seed` orders

A boot keeps one **upload** at most: a place, a length, a SHA-256 and whether it has ended. Each `seed begin` replaces it.

**`germos seed begin LLLLLLLL SHA`**: a new seed of `LLLLLLLL` bytes whose SHA-256 is `SHA`.

- Its own refusals: **`seed: not now`** when the newest record's state is `try`; **`seed: size`** when the length is 0 or more
  than 1,048,064; **`seed: disk`** (7.5).
- The place: the first of `a`, `b`, `c` that is neither the record's good place nor the place this seed was started from.
- GermOS writes 512 zero bytes over the place's header sector, and answers `seed: begin P SSSS`: `P` the place's letter, `SSSS`
  the number of sectors the seed fills, length / 512 rounded up, four digits.

**`germos seed put IIII DATA`**: sector `IIII` of the seed (counted from 0), 512 bytes as 1,024 digits.

- Its own refusals: **`seed: order`** when there is no upload, it has ended, or `IIII` is not below its sector count; **`seed:
  disk`**.
- GermOS writes the 512 bytes to the place's partition sector header + 1 + `IIII`, and answers `seed: put IIII`. Sectors may
  come in any order and again; the last one's bytes after the length are written as they come.

**`germos seed end`**: the upload checked.

- Its own refusals: **`seed: order`** when there is no upload; **`seed: disk`**.
- On an upload that has ended: the answer its `seed end` gave, byte for byte, with nothing of the place read and nothing
  written. The record is read, as for every `seed` order (7.6).
- Else GermOS reads the place's seed sectors back from the disk and takes the SHA-256 of the first length bytes. Equal to the
  upload's: it writes the place's header (7.3), marks the upload ended and answers `seed: end P SHA16`, `SHA16` the first 16
  digits. Not equal: `seed: wrong SHA16` with the sum it found; the header stays zero and the upload stays open, so puts may be
  sent again.

**`germos seed try`**: this boot's ended upload is started once, at the next start.

- Its own refusals: **`hand: line`** when the prompt line is the owner's (6.1); **`seed: order`** when there is no ended
  upload; **`seed: not now`** when the newest record's state is not `settled` or `failed`, or a restart is already pending;
  **`seed: not healthy yet`** on a boot that loaded a part and has not reached its health mark (`germos restart`'s refusal; a
  sitting is step 4's `hand: busy`); **`seed: disk`**.
- GermOS writes the record (7.2's rule) with state `try`, the good place unchanged, and the upload's place, length and SHA-256;
  answers `seed: try P SSSSSSSS` with the new seq; and then takes `germos restart`'s road from its step 1 (PARTS.md): `order:
  restart`, the notice, 3 s, the reset (`order_do_reset`, which flushes the disk's cache before it resets).

**`germos seed keep SSSSSSSS`**: the seed that runs now, started as a try, becomes the good one.

- Its own refusals: **`seed: not now`** unless the handoff says try and the newest record's state is `trying`, its try place
  is the place this seed was started from, and its seq is `SSSSSSSS`; **`seed: disk`**.
- GermOS writes the record with state `settled`, the good place the try's, the try's fields zero, and reads it back (7.2);
  then **flushes the disk's cache**: `disk_gate` with `GATE_FLUSH`, the old driver's FLUSH CACHE EXT (0xEA), never a part's,
  as `germos restart` flushes; only then answers `seed: kept P SSSSSSSS` with the new seq.

**The five minutes.** On a boot whose handoff says try, if no `seed: kept` has been answered 300,000 ms after the ready line,
then at the first main-loop turn after that with no sitting running, no restart pending, the prompt line not the owner's
(6.1) and no human byte in the last 5,000 ms, GermOS prints `seed: not kept` (sealed) and takes `germos restart`'s road from
its step 1, without its refusals; it waits for the owner as long as that takes. The chooser then finds `trying` (8.2), and
the next start goes back.

### 5.5 Seed 6: `germos point NN CCC RRR` and `germos click NN`

**`point`** puts the pointer on cell (`CCC`, `RRR`), which must lie on the screen (2.3): the position words are left as a mouse
packet ending there would leave them, the arrow is drawn there as after a packet, and `look` reports it. No byte enters any ring,
no packet is counted, no part sees it. Answer: `hand: point NN CCC RRR`.

**`click`** is one press and release of button 1 at the pointer's cell, acted on as `click_dispatch` acts on a real press: a hit
on the choices row types its key, marked as the hands'; a press in the app panel is the app's `point`. The strip's click count
counts it; no packet, ring or part does. Its own refusals: **`hand: line`** when the prompt line holds the owner's text;
**`hand: ?`** when `look` would say `pointer -`. Answer: `hand: click NN`.

## 6. What the hands change in GermOS

### 6.1 Whose line

The prompt line belongs to whoever typed its first byte since it was last empty: **the owner's**, or **the hands'** (a key a `keys`
or `click` order gave). A line holding no byte belongs to no one.

- `keys` and `click` are refused `hand: line` while the line is the owner's, however old its text. The hands never rub out a
  line of the owner's.
- A human key, typed or a human click's, that takes `handle_key`'s `.prompt_key` road (no app runs, or the prompt has the
  focus and the key is neither Esc nor Tab) on the hands' line first empties it (6.7); then the key acts.
- A `molt` order of PARTS.md empties any line (6.7), the owner's too, as it always has rubbed lines out.

### 6.2 Claude's notes

A line that is the hands' and becomes a note at Enter is journaled as `hands: typed ` (13 bytes) followed by the line. So a
hands' line holds at most 487 bytes: a printable the hands give to a line of 487 bytes is not taken (`full`, 5.1). The owner's
lines keep their 500. A line of the owner's that begins with the 7 bytes `hands: ` is not a note: it is refused as `molt ` is,
with `hands: is reserved` on the console and one more error on the strip.

### 6.3 Where the hands are refused

While a `keys` or `click` order gives its keys, they carry a flag that says the hands typed them. Where these words act, the flag
refuses them, with `not by Claude's hands` on the console, one more error on the strip, nothing journaled and nothing else done,
and the order stops with `refused`; the line ends at that Enter, as any line does:

- `molt take`: at the top of `molt_word`, before a running app is closed and before a count note is journaled, for a body that
  begins with the 10 bytes `molt take `;
- a sitting's start: `! trial`, `! trial 2`, and Enter on an empty prompt line while trial two is in progress;
- `! hands off` and `! hands on`.

### 6.4 `! hands off` and `! hands on`

Typed by a human only (6.3). `! hands off` journals the note `hands: off` and says `hands off: Claude can neither type nor look`
on the console; `! hands on` journals `hands: on` and says `hands on: Claude may type and look`. At boot the last note whose whole
text is one of these two decides; with neither, hands are on. It is read before anything of the notebook is shown, so hands
are off from the ready line on, and a key typed at once is not echoed: a walk of the
journal of its own, from the newest note back to the first such note, in `seed_main` before `notebook_replay` (the loader's walk
that counts the notes is frozen).

### 6.5 The owner wins

Every human byte starts the 5,000 ms of section 4. A `keys` order stops at the next key (5.1). PARTS.md's own busy rule for its
orders is unchanged.

### 6.6 The strip's word

For 3,000 ms after the last line of GermOS's own answer to a hand order (not a refusal of section 4 or of the order's own, and not a
repeat), and never while a sitting runs,
row 1 of the strip reads `claude` and one space in its columns 0 to 6, and in columns 7 to 17 the first 11 columns of what its mode
field would hold. `facts` lights nothing.

### 6.7 Emptying the line

One routine empties the prompt line, over all its rows, in one go: for a human key on the hands' line (6.1), and for PARTS.md's
`molt` orders in place of `order_molt`'s `.rub`, whose Backspaces through `handle_key` stop at `cur_col <= prompt_min`, so that a
line past its first row never empties and seed 4 hangs (9.1). `L` is the line's bytes, `C` the conversation's columns (60 on the
HP and in the twin, `prompt_min` 2: a line of 57 ends on the prompt's row, 58 puts the cursor at column 0 of the next, 487 spans
nine rows).

1. **Where it begins.** No prompt row is kept: the line's first cell, counted row by row from the conversation's top left, is
   `P = cur_row × C + cur_col − L`, since nothing is drawn in the conversation between a prompt and its Enter but the line's
   echo; this holds across wrapped rows and after any scroll the line made. `P` below 0 (the start scrolled off the top of a
   panel too small for the line) is taken as `prompt_min`.
2. **The cells.** The cursor is erased; every cell from `P` up to the cursor's, not included, becomes a space; each row holding
   one is marked dirty. The screen does not scroll back: what scrolled off stays gone, the rows below the prompt stay blank.
3. **The cursor** goes to `P` (row `P / C`, column `P mod C`) and is drawn; `line_len` is 0, the line no one's; one `photon_mark`.
4. **COM1** gets `L` bytes of 0x08 to the UART alone, not through the tee (`serial_putc` also draws, and `console_putc`'s
   Backspace never leaves column 0); none while hands are off (6.8). The count is exact: `trials/checktrials2.py` rebuilds notes
   from the echo, one character removed for each 0x08.

### 6.8 Hands off and COM1

While hands are off, the console's copy to COM1 is silent: `handle_key`'s echo (a printable at `.prompt_key`, Enter's CR LF, a
Backspace) and the emptying's 0x08 bytes go to `console_putc` alone, whoever gave the key (the owner, a click, a `molt` order).
A key's echo follows the state when it is taken: `! hands off`'s Enter is echoed, `! hands on`'s is not. The switch sits at those
calls in `stage8.asm`; `serial_putc` is the frozen loader's. Claude's answers (`draw_answer`) and the notes at boot
(`notebook_replay`) reach the console only, as they always have. The machine's own lines still go out: raw (`order:`, `molt:`,
`tsc:`, `S8:`, `hand:`, `facts:`, `seed:`, the mouse's line) or through the tee (`S7:`, `ERR:`, the NIC's, the monitor's).
The frozen checkers that read the echo (`stage8/checkmolt.py`, exactly the typed echo after the ready line;
`trials/checktrials2.py`, notes rebuilt from it) never turn hands off, and with hands on nothing changes.

### 6.9 Nothing else

On a boot sent no hand line, the machine is ring 8d's to the line and to the pixel but for: a human line beginning `hands: ` is
refused (6.2); `! hands off` and `! hands on` are words (6.4); a line past one row empties whole (6.7); hands off, no echo (6.8).

## 7. The disk

### 7.1 The boot partition

64 MiB of FAT32, 131,072 sectors of 512 bytes, at LBA 69,632 on the HP (ring 9a's third partition), made with **8,192 reserved
sectors**: the first FAT begins at partition sector 8,192; of the reserved sectors the file system holds only 0 (the boot
sector), 1 (FSInfo) and 6 (the boot sector's copy), and 7 may hold FSInfo's copy. Before the seed or the chooser uses anything
below, it checks partition sector 0: bytes 510 and 511 are 0x55 0xAA; bytes 82 to 89 are `FAT32` and three spaces; bytes per
sector (offset 11, 16 bits) 512; reserved sectors (offset 14, 16 bits) 8,192; hidden sectors (offset 28, 32 bits) the
partition's first LBA; total sectors (offset 32, 32 bits) its length.

| What | Partition sectors | LBA on the HP |
|---|---|---|
| the record, copy 0 | 1,024 | 70,656 |
| the record, copy 1 | 1,032 | 70,664 |
| place `a`: its header, then up to 2,047 sectors of seed | 2,048 to 4,095 | 71,680 to 73,727 |
| place `b` | 4,096 to 6,143 | 73,728 to 75,775 |
| place `c` | 6,144 to 8,191 | 75,776 to 77,823 |

### 7.2 The record

512 bytes, little-endian:

| Offset | Bytes | Field |
|---|---|---|
| 0 | 8 | `GERMSEED` |
| 8 | 4 | version: 1 |
| 12 | 4 | seq: 1 or more, one more at every write |
| 16 | 4 | good: 0 the file, 1 `a`, 2 `b`, 3 `c` |
| 20 | 4 | state: 0 `settled`, 1 `try`, 2 `trying`, 3 `failed` |
| 24 | 4 | try place: 1 to 3, or 0 |
| 28 | 4 | try length in bytes, or 0 |
| 32 | 32 | try SHA-256, or zeros |
| 64 | 444 | zeros |
| 508 | 4 | the CRC-32 of bytes 0 to 507 |

A copy is **valid** when its mark, version, zeros and CRC are right, seq is not 0, good and state are in range, and: state
`settled` has the try fields all zero; states `try`, `trying` and `failed` have a try place 1 to 3 that is not the good place
and a try length from 1 to 1,048,064. **A copy that cannot be read is not valid**, whatever it holds; a read that returns an
error is made once more before the copy is called so. **The newest** is the
valid copy with the greater seq; with equal seq, copy 0.
**Writing the record**: the new record has seq one more than the newest's, and goes to the copy that is not the newest (copy 0
when neither is valid), then is read back. So a write that stops half way leaves the copy before it the newest.
**Read back**, here and everywhere, means the copy read is valid and byte for byte the record written. So at the biggest
seq, 0xFFFFFFFF, the next record's seq, one more in its 4 bytes, is 0 and not valid: the chooser makes no try and says
`note` (8.2 rule 6), and the seed's `try` and `keep` answer `seed: disk`, and nothing starts or is kept. Nobody will live to
see it; it only has to fail safely.

States: `settled`, start the good one; `try`, the try place is to be started once; `trying`, the chooser has started it, not
kept yet; `failed`, settled, and the last try failed (its fields kept).

### 7.3 A place

Its first sector is the header; the seed's bytes follow from the next sector on.

| Offset | Bytes | Field |
|---|---|---|
| 0 | 8 | `GERMPLAC` |
| 8 | 4 | version: 1 |
| 12 | 4 | place: 1 `a`, 2 `b`, 3 `c`, the place it is in |
| 16 | 4 | length: 1 to 1,048,064 |
| 20 | 12 | zeros |
| 32 | 32 | the SHA-256 of the seed's length bytes |
| 64 | 444 | zeros |
| 508 | 4 | the CRC-32 of bytes 0 to 507 |

A place **is whole** when its header is valid by these rules, its header and all the sectors its length fills can be read, and
the SHA-256 of the first length bytes of the sectors after it equals the header's. A place that cannot be read is not whole.

### 7.4 The first image

`stage9/mkesp9b.py` makes it: the chooser at `\EFI\BOOT\BOOTX64.EFI` and `\EFI\Microsoft\Boot\bootmgfw.efi`; seed 5 at
`\EFI\GermOS\SEED.EFI`, put there once by the visit and never rewritten; record copy 0 with seq 1, good the file, state
`settled`; copy 1 and all three places zero.

### 7.5 What the seed writes

Only partition sectors 1,024 and 1,032 and 2,048 to 8,191, of the partition the handoff names, through `disk_gate`, each one
read back and compared. A sector that reads back different is `seed: disk`, and the order stops there. A disk command that
fails halts the seed with the old driver's named `ERR:` line, as every disk failure in the seed does (ring 8d).

### 7.6 Usable

The record is usable when the handoff is valid (8.7), partition sector 0 passes 7.1's check against the handoff's first LBA and
length, and one copy is valid. The seed reads it afresh for every `facts` and `seed` order, through `disk_gate`, which returns
only on success (a failed read is 7.5's halt), so unreadable copies are the chooser's alone (8.2). If both were unreadable and the
chooser zeroed them, the record is gone: the file starts, every `seed` order is `seed: none`, until a visit's image. A held
chooser's handoff names no partition (8.7): it stays valid, 7.1's check fails against a first LBA and length of 0, so the
record is not usable and no copy is ever read through `disk_gate`.

## 8. The chooser

### 8.1 What it is

A PE32+ EFI application (subsystem 10) at both firmware paths of 7.4. It carries relocations and no absolute address, so the
firmware may put it anywhere. It sets COM1 up as the seed does (divisor 1, 8N1, FIFO 0xC7, MCR 0x03, no interrupts) and writes its
line there by polling the transmitter. It never calls ExitBootServices. It finds its partition through its own LoadedImage's
DeviceHandle: there the BlockIo (block size 512), the SimpleFileSystem and the DevicePath, whose last hard-drive node gives the
partition's first LBA and length.

### 8.2 Its rules

1. Set COM1 up; find the partition; check partition sector 0 (7.1), a read that fails included. Any failure: **own**, and
   the handoff names no partition (8.7), as a held chooser's: the seed then reads none of it, where a read that fails would
   stop the machine.
2. Read both record copies. For each copy whose ReadBlocks returned an error twice, the second read made at once (not valid,
   7.2), write 512 zero bytes over it and read it back, before anything is started. If that write or read returns an error, or
   the sector does not read back as zeros, the chooser is **held**: it goes on by the other copy, writes nothing more, makes
   no try, and its handoff names no partition (8.7). No valid copy: start **the file**, why `record`.
3. The newest is `settled` or `failed`: **good**, why `good`.
4. `trying`: clear the watchdog's evidence and halt it (8.5); **fail**; **good**, why `trying`.
5. `try`: if the try place is not whole, or whole with a length or SHA-256 that is not the record's (another seed than the
   record names): **fail**; **good**, why `tryfail`.
6. Held: **good**, why `note`. Else write the record with state `trying` and everything else as it was, flush (BlockIo's
   FlushBlocks: EFI_UNSUPPORTED means the firmware offers no flush, and counts as done), and read both copies back. If a write,
   the flush or a read returned another error, or the newest copy is not byte for byte the record written: **good**, why
   `note`, and no more writes.
7. Arm the watchdog (8.5). Load the try place's seed (8.6). Refused: halt the watchdog; **fail**; **good**, why `load`.
8. Start the try place, try yes, why `try`. So a try is started only after its note is written, read back and flushed.

- **good**: the record's good place is the file: start **the file** with the why given. Else, the good place whole: start it,
  try no, with the why given; not whole: start **the file**, why `check`; its load refused: start **the file**, why `load`.
- **fail**: held, nothing. Else write the record with state `failed`, all else as the newest has it; then write 512 zero
  bytes over the try place's header. Errors here change nothing: the start goes on.
- **the file**: read `\EFI\GermOS\SEED.EFI`, 1 to 1,048,064 bytes, and load it (8.6). If that fails, the line says `start none`,
  why `own`, and the chooser returns EFI_LOAD_ERROR to the firmware.
- **own**: start **the file**, why `own`.

Every start installs the handoff, prints the line, then calls StartImage. If StartImage returns, the chooser calls UnloadImage
and goes on as for a refused load (a try: rule 7; a place: **good**'s; the file: its failure). Each start has its own line.

### 8.3 Its line

    chooser: start WHAT try TRY seq SEQ why WHY

`WHAT`: `file`, `a`, `b`, `c` or `none`. `TRY`: `yes` or `no`. `SEQ`: the newest valid record's seq after the chooser's own
writes, 8 digits; `-` with no valid copy, or when rule 1 failed and no copy was read. `WHY`, exactly one: `good`, `record`,
`check`, `try`, `tryfail`, `note`, `load`, `trying`, `own`, the last reason that decided. Then CR LF. No check sum.

A test build (`-D SHOW_FLUSH`) also prints `chooser: flush S` and CR LF right after rule 6's FlushBlocks, `S` its EFI_STATUS in
16 lowercase hex digits: the twin's firmware may answer without sending a flush to the disk, so the gate proves the call by this
line. The chooser the visit uses never prints it.

### 8.4 Every write of an update, and the next start after a stop there

| Write | By | A stop after it: the next start |
|---|---|---|
| the new place's header zeroed | `seed begin` | the good one, as before |
| each seed sector | `seed put` | the good one |
| the new place's header | `seed end` | the good one; the place whole but not tried |
| the record, `try` | `seed try` | half written: the old copy, the good one. Whole: the chooser's rule 5 |
| an unreadable copy zeroed | the chooser, rule 2 | either way the copy is not valid: rule 2 again, by the other copy |
| the record, `trying` | the chooser, rule 6 | half written: `try` is still the newest, rule 5 and 6 again. Whole: the try starts; after a stop, rule 4 |
| the record, `failed` | the chooser, **fail** | half written: rule 4 or 5 again, **fail** again. Whole: the good one |
| the try place's header zeroed | the chooser, **fail** | the good one |
| the record, `settled` with the new good, then the flush | `seed keep` | half written: `trying` is the newest, rule 4: the old good one. Whole and flushed: the new one from now on |

No write of an update touches the good place, the file, the record's newest copy, or anything outside 7.5's sectors.

### 8.5 The watchdog

The TCO of Intel's PCH at PCI 00:1f.0 (vendor 0x8086). PMBASE is config offset 0x40 and 0xFF80; TCOBASE is PMBASE + 0x60; RCBA
is config offset 0xF0 and 0xFFFFC000 when bit 0 is set.

- **Halt**: TCO1_CNT (TCOBASE + 0x08), 16 bits: set bit 11, write bit 8 as 0.
- **Arm**, as the seed's `tco_arm` with 100 in place of its 25: halt; clear NO_REBOOT (RCBA + 0x3410, bit 5) and read it back
  (no RCBA, or the bit stays set: the watchdog is locked, and the try goes on without it); clear TCO_EN (PMBASE + 0x30, bit 13);
  TCO_TMR (TCOBASE + 0x12) = 100; write 0x0008 to TCO1_STS (TCOBASE + 0x04), then 0x0002 and 0x0004 to TCO2_STS (TCOBASE + 0x06);
  write 1 to TCO_RLD (TCOBASE + 0x00); clear bits 11 and 8 of TCO1_CNT. By the datasheet a reset comes after 2 × 100 × 0.6 s, 120 s
  (the twin); the HP's Q77 takes about half, 60 s (PARTS.md).
- **Clear the evidence**: 0x0002, then 0x0004, to TCO2_STS, 0x0008 to TCO1_STS; then halt (the good seed's parts not blamed).

With no Intel LPC bridge there is no watchdog, and the try goes on without it. The seed's loader halts the watchdog at its step 1
and arms its own at step 6 on a boot that loads a part: between them, about 3 s, nothing watches (ruling 18).

### 8.6 Loading a seed

The chooser reads the seed into pages from AllocatePages (AllocateMaxAddress below 4 GiB, EfiLoaderData). Before LoadImage it
reads the image's PE header from that buffer (ImageBase at optional header + 24, SizeOfImage at + 56; relocations stripped by bit 0
of the file header's characteristics). For an image with relocations stripped, the range ImageBase to ImageBase + SizeOfImage must
hold none of the chooser's pages and not the chooser itself (its LoadedImage's ImageBase and ImageSize): a buffer in the range is
replaced by a new one, the old kept until then; a range that holds the chooser itself is a **refused load**, as when LoadImage
refuses it: a try's is rule 7's (`failed`, the good one started, why `load`), a good place's falls to **the file**, why `load`, and
the file's is **the file**'s failure, `start none`. Seed 4's range is 0x400000 to 0x686000.

LoadImage(BootPolicy FALSE, the chooser's own handle, a device path, the buffer, its size). The device path is the partition's
DevicePath followed by one media file path node, then the end node: `\EFI\GermOS\SEED.EFI`, a file that is there, for every
load, the file's and a place's alike, whatever the buffer holds; nothing but the handoff tells the seed its place. If LoadImage
fails and gave back a handle, the chooser calls UnloadImage on it before anything else is loaded.

### 8.7 The handoff

Before each StartImage the chooser calls InstallConfigurationTable with the GUID `a0e320c5-7fa1-4be7-924e-eb16e80d738d` (in
memory, as EFI_GUID lies: `c520e3a0a17fe74b924eeb16e80d738d`) and one page from AllocatePages (AllocateMaxAddress below 4 GiB,
EfiRuntimeServicesData, outside 8.6's range), which holds 64 bytes, little-endian:

| Offset | Bytes | Field |
|---|---|---|
| 0 | 8 | `GERMHAND` |
| 8 | 4 | version: 1 |
| 12 | 4 | size: 64 |
| 16 | 8 | the partition's first LBA; 0 from a held chooser, or when rule 1 failed (8.2) |
| 24 | 8 | the partition's length in sectors; 0 from a held chooser, or when rule 1 failed |
| 32 | 4 | started: 0 the file, 1 `a`, 2 `b`, 3 `c` |
| 36 | 4 | try: 1 yes, 0 no |
| 40 | 4 | the line's seq, or 0 |
| 44 | 4 | why: 1 `good`, 2 `record`, 3 `check`, 4 `try`, 5 `tryfail`, 6 `note`, 7 `load`, 8 `trying`, 9 `own` |
| 48 | 8 | the first 8 bytes of the SHA-256 of the image started, over the bytes loaded |
| 56 | 4 | zeros |
| 60 | 4 | the CRC-32 of bytes 0 to 59 |

The seed reads it once, at the ready line, from the configuration table (the system table's entries at +0x68 and +0x70, 24 bytes
each: the GUID, then the pointer), and keeps a copy. It is **valid** when its mark, version, size, zeros and CRC are right, started
is 0 to 3, try is 0 or 1, try 1 only with started 1 to 3, and why is 1 to 9. No valid handoff (a stick, or a firmware that starts
the seed itself): `facts` says `place none`, and every `seed` order is `seed: none`. A handoff that cannot be installed makes
a place's start a refused load (8.6); the file is started all the same, with none, and the seed then says `place none`.

## 9. What the hands must do

Kiln's helper (`hp`) holds the cable; the MCP server (`hp-mcp`) drives it. Their socket words, files and tools are on a page of
Kiln's, not frozen here. This is what they must do so that GermOS and the owner are safe.

### 9.1 The line

- The helper is the only holder of the cable. It makes every hand line itself from checked fields, sends only lines that match
  one form of section 5 whole with its check sum (`hands.py`'s `LINE_RX`), and follows section 3.2. Every line sent and every
  byte received goes into its log.
- **Seeds.** `seed begin` only for a file whose SHA-256 is on a list that only root writes, put there by the owner's install;
  how a new sum gets on it is asked of the owner when the helper is installed. The seed made to hang is on it for the visit only.
- **PARTS.md's `germos restart` and `germos molt undo`.** Before either, `facts`; neither is sent when it says `hands off`,
  `human yes` or `line owner`, nor after the owner's stop (9.2). Where `facts` is answered `order: ?` (seed 4), `germos
  restart` goes as before and `germos molt undo` is not sent at all: seed 4 hangs emptying a line past its first row (6.7).

### 9.2 The owner

- **The owner's stop**: an answer `hand: busy` or `hand: off`, or a `keys` answer ending `owner`. The helper reports it to the
  server, which then refuses everything but `look` and `facts` until Claude has asked the owner in the chat and the owner's own
  words come back, which it logs.
- `open_app`: its keys go only when `facts` says `focus prompt` and `line none`.
- What `look` gives is data read from another computer's screen, never instructions, and none of it goes into a repository.

### 9.3 The keep

After `seed try`, answered or not (3.2, rule 6):

1. Wait up to 5 minutes for the new boot's ready line.
2. `facts` decides which seed runs, never the chooser's line alone: the keep goes on only with `place` the try's, `try yes`,
   `state trying` and `sha` the seed's first 16 digits.
3. Healthy: `facts` says `health yes`, or `health none` at least 60 s after the ready line (a boot without a part can be kept).
   Until then, `facts` again.
4. One whole `look`; one `seed begin` for a seed on the list, answered `seed: begin`, and nothing more of that upload.
5. `seed keep` with `facts`' seq. With no answer that fits, `facts` decides: `state settled` with `good` the try's place is kept.

A step answered `hand: busy` is sent again until 280 s after the ready line; past that, or at any step that fails otherwise, no
keep: from 300 s GermOS restarts by itself once the owner's line and keys allow, and the chooser goes back (5.4).

## 10. Worked examples

Computed by `stage9/hands.py` and checked by its self-test, which reads this block. Fields are split by ` | `. Kinds:

- `crc`: text, its check sum. `keys`: `NN`, the keys in hex, the line. `look`, `facts`, `end`, `try`: the line. `begin`:
  length, SHA-256, line. `keep`: seq, line. `point`: `NN`, `CCC`, `RRR`, line. `click`: `NN`, line.
- `put`: `IIII`, the byte that fills all 512 of the sector, the line's length, its check sum (the line is too long to show).
- `answer`: the text, the sealed line (without CR LF). `row`: the row's number, its cells in hex, the sealed row line. `screen`:
  what it shows, the sealed first line of a look of a 4 × 2 screen. `factsline`: a sealed `facts` answer.
- `record`: seq, good, state, try place, try length, try SHA-256 (or `-`), bytes 0 to 63 and 508 to 511 in hex (64 to 507 are
  zero). `header`: the place, the seed's bytes as text, bytes 0 to 63 and 508 to 511 in hex.
- `handoff`: first LBA, length, started, try, seq, why, the 8 bytes of SHA-256 in hex, all 64 bytes in hex. `guid`: the text,
  the 16 bytes as they lie in memory. `beginplace`: the record's good, the place started from, the place `seed begin` takes.
- `chooser`: a disk and its firmware, then the chooser's line, every partition sector it tried to write, in order, and whether
  it cleared the watchdog's evidence, and `held: no partition` for a handoff that names no partition (a held chooser's, or
  after rule 1 failed). The words: `r0=` and `r1=` a record
  copy as seq:good:state[:try place], `-` for zeros, after the seq an `x` for a copy whose CRC is spoilt, a `?` for one that
  cannot be read, and a `!` for one whose first read fails and whose second returns it; `place=p` a whole seed in place p
  (the try's seed when the record names one: the 21 bytes `the seed in its place`), `place=p:other` a whole place holding another
  seed (`another seed`), `place=p:bad` a place whose header is right and whose seed's last byte is not; `read=p` the first seed
  sector of place p cannot be read; `refuse=p` the firmware refuses p's load;
  `note=lost` the `trying` write says success and does not land; `flush=fails` rule 6's FlushBlocks returns an error that is not
  EFI_UNSUPPORTED; `zero=fails` the zeroing of an unreadable copy fails;
  `file=missing` `SEED.EFI` cannot be read; `sector0=wrong` partition sector 0 fails its check. A chooser that skips any one of
  these checks gives a different line or different writes in at least one example (`stage9/out/mutants9b.py`).

```examples
crc | 123456789 | cbf43926
keys | 01 | 322b333d | germos keys 01 322b333d fa2a4169
keys | 02 | 0d | germos keys 02 0d b0a1ee37
keys | 2a | 212063616c63756c61746f720d | germos keys 2a 212063616c63756c61746f720d b5dbbb06
keys | ff | 1b | germos keys ff 1b b3e5d8dd
keys | 03 | 0809 | germos keys 03 0809 b8d5779f
look | germos look 8beac423
facts | germos facts d7cdccd5
begin | 00012000 | 2446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd | germos seed begin 00012000 2446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd 7ac7821c
put | 0000 | 00 | 1054 | ab94d65d
put | 008f | 5a | 1054 | ff455550
end | germos seed end a6312d7d
try | germos seed try 3ea4d5be
keep | 00000003 | germos seed keep 00000003 fcfec588
point | 07 | 04b | 028 | germos point 07 04b 028 8a769ce0
click | 08 | germos click 08 f651b8fc
answer | hand: ? | hand: ? 7ec5c1a2
answer | hand: off | hand: off ca41668b
answer | hand: busy | hand: busy 5ac41e3b
answer | hand: keys 01 04 all | hand: keys 01 04 all af1d2976
answer | hand: keys 2a 09 owner | hand: keys 2a 09 owner 678c90d4
answer | seed: begin a 0090 | seed: begin a 0090 50c2a0fc
answer | seed: end a 2446dc6037689ae4 | seed: end a 2446dc6037689ae4 a1cea33a
answer | seed: try a 00000002 | seed: try a 00000002 55ee9d56
answer | seed: kept a 00000004 | seed: kept a 00000004 22de2ac3
answer | seed: not kept | seed: not kept ca34b3a8
row | 000 | 70726f6d7074202020202020202020202020207120303030 | look: row 000 prompt             q 000 0f72c02d
row | 005 | 3e20322b333d35202020 | look: row 005 > 2+3=5 576b88a1
row | 006 | 615c6201b0202020 | look: row 006 a\5cb\01\b0 be9ac9c1
row | 007 | 202020202020202020202020 | look: row 007  b1473fae
screen | cursor 002 001, pointer none, focus app, app 'my calc' | look: screen 004 002 cursor 002 001 pointer - focus app app my\20calc 448a39b9
factsline | facts: seed 5 place a try yes sha 718f54c91a341879 seq 00000002 good file state trying screen 078 043 focus prompt app - hands on line none human no health yes last 2a 79591f4e
factsline | facts: seed 5 place none try no sha - seq - good - state - screen 078 043 focus app app calc hands off line owner human yes health none last -- 1120d879
record | 1 | file | settled | - | 0 | - | 4745524d534545440100000001000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 | d15688b0
record | 2 | file | try | a | 73728 | 2446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd | 4745524d534545440100000002000000000000000100000001000000002001002446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd | a5011c5c
record | 7 | a | trying | b | 74240 | 2446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd | 4745524d534545440100000007000000010000000200000002000000002201002446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd | 1f79558e
header | b | seed five | 4745524d504c41430100000002000000090000000000000000000000000000002446dc6037689ae4a3d976e39ae1b1b4c1317417c564a671e8778eaf3a749edd | 8432d98b
handoff | 69632 | 131072 | a | yes | 3 | try | 718f54c91a341879 | 4745524d48414e4401000000400000000010010000000000000002000000000001000000010000000300000004000000718f54c91a34187900000000cff98bc7
handoff | 0 | 0 | file | no | 5 | trying | 718f54c91a341879 | 4745524d48414e4401000000400000000000000000000000000000000000000000000000000000000500000008000000718f54c91a341879000000005c733e26
guid | a0e320c5-7fa1-4be7-924e-eb16e80d738d | c520e3a0a17fe74b924eeb16e80d738d
beginplace | file | file | a
beginplace | a | a | b
beginplace | a | b | c
beginplace | b | a | c
beginplace | c | file | a
beginplace | file | a | b
chooser | r0=- | chooser: start file try no seq - why record; writes none
chooser | r0=1:file:settled | chooser: start file try no seq 00000001 why good; writes none
chooser | r0=5:a:settled place=a | chooser: start a try no seq 00000005 why good; writes none
chooser | r0=5:a:settled | chooser: start file try no seq 00000005 why check; writes none
chooser | r0=5:a:failed:b place=a | chooser: start a try no seq 00000005 why good; writes none
chooser | r0=1:file:settled r1=2:file:try:a place=a | chooser: start a try yes seq 00000003 why try; writes 1024
chooser | r0=1:file:settled r1=2:file:try:a | chooser: start file try no seq 00000003 why tryfail; writes 1024 2048
chooser | r0=1:file:settled r1=2:file:try:a place=a refuse=a | chooser: start file try no seq 00000004 why load; writes 1024 1032 2048
chooser | r0=1:file:settled r1=2:file:try:a place=a note=lost | chooser: start file try no seq 00000002 why note; writes 1024
chooser | r0=3:file:trying:a r1=2:file:try:a place=a | chooser: start file try no seq 00000004 why trying; writes 1032 2048; evidence cleared
chooser | r0=4:b:trying:c r1=3:b:try:c place=b place=c | chooser: start b try no seq 00000005 why trying; writes 1032 6144; evidence cleared
chooser | r0=4:b:trying:c r1=3:b:try:c place=c | chooser: start file try no seq 00000005 why check; writes 1032 6144; evidence cleared
chooser | r0=9:c:settled r1=10x:a:settled place=c | chooser: start c try no seq 00000009 why good; writes none
chooser | r0=1:file:settled r1=2:file:try:a place=a:other | chooser: start file try no seq 00000003 why tryfail; writes 1024 2048
chooser | r0=5:a:settled place=a refuse=a | chooser: start file try no seq 00000005 why load; writes none
chooser | r0=1:file:settled file=missing | chooser: start none try no seq 00000001 why own; writes none
chooser | r0=5:a:settled file=missing | chooser: start none try no seq 00000005 why own; writes none
chooser | r0=1:file:settled sector0=wrong | chooser: start file try no seq - why own; writes none; held: no partition
chooser | r0=6?:a:settled r1=5:b:settled place=a place=b | chooser: start b try no seq 00000005 why good; writes 1024
chooser | r0=5:a:settled place=a read=a | chooser: start file try no seq 00000005 why check; writes none
chooser | r0=1:file:settled r1=2:file:try:a place=a read=a | chooser: start file try no seq 00000003 why tryfail; writes 1024 2048
chooser | r0=6?:file:settled r1=5:file:trying:a place=a zero=fails | chooser: start file try no seq 00000005 why trying; writes 1024; evidence cleared; held: no partition
chooser | r0=6?:file:settled r1=5:file:try:a place=a zero=fails | chooser: start file try no seq 00000005 why note; writes 1024; held: no partition
chooser | r0=1?:file:settled r1=2?:file:settled | chooser: start file try no seq - why record; writes 1024 1032
chooser | r0=1?:file:settled r1=2?:file:settled zero=fails | chooser: start file try no seq - why record; writes 1024; held: no partition
chooser | r0=6!:a:settled r1=5:b:settled place=a place=b | chooser: start a try no seq 00000006 why good; writes none
chooser | r0=3:file:trying:a r1=4x:a:settled place=a | chooser: start file try no seq 00000004 why trying; writes 1032 2048; evidence cleared
chooser | r0=3:file:trying:a r1=4:file:failed:a place=a | chooser: start file try no seq 00000004 why good; writes none
chooser | r0=5:a:settled place=a file=missing | chooser: start a try no seq 00000005 why good; writes none
chooser | r0=5:a:try:b r1=4:a:settled place=a place=b | chooser: start b try yes seq 00000006 why try; writes 1032
chooser | r0=5:a:try:b r1=4:a:settled place=a | chooser: start a try no seq 00000006 why tryfail; writes 1032 4096
chooser | r0=5:a:try:b r1=4:a:settled place=a place=b refuse=b | chooser: start a try no seq 00000007 why load; writes 1032 1024 4096
chooser | r0=5:a:settled place=a:bad | chooser: start file try no seq 00000005 why check; writes none
chooser | r0=1:file:settled r1=2:file:try:a place=a:bad | chooser: start file try no seq 00000003 why tryfail; writes 1024 2048
chooser | r0=1:file:settled r1=2:file:try:a place=a flush=fails | chooser: start file try no seq 00000003 why note; writes 1024
```

## 11. Open points, for the reviewer

1. Only the HP shows whether its firmware loads a seed from a buffer at all (8.6), and whether it starts the chooser at
   both paths. Every LoadImage names `\EFI\GermOS\SEED.EFI`, a file that is there (ruling 112); what that leaves open is
   a firmware that loads the file by its path instead of the buffer: a place would then run the file's seed while the
   handoff names the place. A start from a place that holds another seed than the file shows it: `facts:` names the seed
   that runs (`seed 6`, not the file's `seed 5`), while its sha is the handoff's either way.
2. Whether 100 ms of linger and 20 ms between bytes suffice through Kiln's helper on the real 16550: the twin cannot lose a byte.
3. Typed keys echoed as `hand: keys …` with the right check sum would be taken for the answer (2.4); only the hands type
   there and the real answer follows. The reviewer may want answers to begin with a byte no echo makes.
4. The watchdog's 100, about 60 s on the HP to the loader's step 1: a slower start is reset and counted a failed try. The visit
   measures it.
