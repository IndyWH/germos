# Ring 9b — the orchestrator's rulings on the plan, 1 January 2027

The reviewer on `spec-9b.md` and `plan-9b.md` (01f1bf5): CONCERNS, eleven points to settle, none needing a frozen file. Where this page and those two differ, this page holds.

## The ring gets smaller

Once a seed can come by the cable, nothing after it needs a visit. So seed 5 carries only: `keys`, `look`, `facts`, the `seed` orders, the chooser, the owner's `! hands off`.
**The mouse (`point`, `click`) is seed 6, and it comes to the HP over the cable: it is this ring's proof that the road works.** Left out for good or for later: `look since`, `down` and `up`, seed 4
in a place, the nonce (the record's `seq` serves), `seed: again`, the 60 s confirmation point.

## The rulings

1. **In doubt, the fixed file.** `\EFI\GermOS\SEED.EFI` is seed 5, written by the visit and never rewritten. The first image has both places empty and the record says: good = the file. The chooser starts the
   file whenever the record is not readable, the good place fails its check, or anything of its own goes wrong; never "the other place". A failed try's header is zeroed.
   `seed begin` takes a place that is neither good nor running; if the good one failed its check, the running one is left alone.
2. **A try has no fallback load.** If the firmware refuses the load from memory on a try, the chooser writes `failed` and starts the good one with `try no`.
3. **No seed confirms itself.** mlrig says `germos seed keep <seq>`, after it has seen `S8: healthy`, `facts`, one whole `look`, and one `seed begin` answered (and given up again), so that the road
   itself is proven. A tried seed not kept 5 minutes after `ready` restarts by the restart road, and the chooser then falls back. So a seed that runs but cannot be kept needs no hand either.
4. **The try is noted, or there is no try.** The chooser's `trying` record must read back; if not, it starts the good one. The gate plants a firmware write that fails.
5. **No record, no orders.** Without a valid `GERMSEED` record, or with no handoff from the chooser, every `seed` order is refused and not one byte is written.
6. **Lines are never mixed.** A human key on a line that holds hands' text first rubs that text out. `keys` is refused (`hand: line`) while the line holds the owner's text, however old. Claude never rubs out a
   line of the owner's. A `molt` order's rubbing out stays as it is.
7. **A note fits.** A line with hands' keys takes at most as many bytes as leave room for the prefix; tested at the limit and one over.
8. **`seed try` is one order**: it writes the record and restarts, with the refusals of `germos restart` (so never before the health mark, never in a sitting).
9. **HANDS.md is exact:** every new order ends in its check sum, without exception; each has its own stated length; the 40-byte rule stays for the old ones. A broken hand line is swallowed
   to its end and answered once.
10. **The day's tool learns to replace.** `boot-day.py` compares the partition's sha256 as `check` prints it with the sums file: another image means `remove`, then `install`. It is also the rescue road. Cases: from ring
    9a's image to 9b's; the same paste twice; a partition that has since taken a seed over the cable.
11. **What may be sent:** the helper holds a list of sums that only root writes, put there by the owner's install, and checks it at `seed begin`. How a new sum gets on it is asked of the owner when the
    helper is installed. The seed made to hang is on it for the visit only.
12. **Refusals sit where the word acts** (`molt_take`, the starts of both trials, `! hands`), by a flag that says hands typed this, not by comparing text.
13. **After the owner's key,** GermOS is busy for 5 s, as written; and the MCP server then refuses to type until Claude has asked the owner in the chat. That second half is a rule of the server.
14. `look` is busy in a sitting too, and shows on the strip.
15. The chooser says one line on COM1: what it starts, and why. It is at both firmware paths. It gives LoadImage a real device path and unloads before it loads again. One twin run has 8 GB.
16. The rehearsal of the visit runs the real `hp-lined` and the MCP server against the twin, not only `hands.py`.
17. Notes typed by Claude begin `hands: typed `; a human's line cannot begin `hands: `. The owner is told in plain words at the visit, with what `look` shows.
18. The about 3 s of a start that no watchdog covers, and one press of the power button for a hang there, are accepted and told.

The spec's "done when" stays, with the calculator used by keys alone; point 3 of it becomes: seed 6, with the mouse, comes over the cable and stays; then a seed made to hang comes, and the HP comes back by itself.

**Spec and plan approved with these rulings by the orchestrator, 1 January 2027** (the owner's ruling 2 of 29 November 2026, and their yes of today to this ring).

# The second set: the reviewer on HANDS.md (54361b6), 1 January 2027

CONCERNS, twelve points, all taken. The builder's three places (`a`, `b`, `c`), its planted write past the partition's end and its other answers to the first set are approved. Numbers go on from 18.

19. **One routine empties the line**, over all its rows, in one go; for a human key on the hands' line and for PARTS.md's orders. Seed 4 hangs today on `germos molt undo` with an unfinished line past its first row
    (the loop at `.rub`, and `.backspace` never leaves a row): until seed 5, mlrig does not send `undo`. A line of 57, 58 and 487 bytes is in the gate, by a key and by an order.
20. **`facts` says more:** whose line it is (`owner`, `hands`, `none`), whether a human byte came in the last 5 s, and health (`yes`, `no`, or `none` when no part is loaded). Before `restart` and `undo` the helper
    asks `facts`, and sends neither with hands off, a recent human byte or the owner's line; `hand: off` counts as the owner's stop. Where `facts` is not known (seed 4) the two go as today.
    `seed try` is refused `hand: line` on the owner's line.
21. **A copy that cannot be read is not valid**, and a place that cannot be read is not whole. The chooser writes zeros over such a copy, and reads it back, before it starts anything; if that fails too, it goes on by the other
    copy, writes no record, and makes no try.
22. **At most 1,056 bytes of COM1 are read in a turn**; the rest of an overlong line is dropped in later turns, and the owner's keys are served between them.
23. **The keep is patient.** `hand: busy` on any of its steps is sent again until 280 s after the ready line; the new boot is waited for 5 minutes; `facts` decides which seed runs, never the chooser's line alone. Healthy is
    `facts`' `yes`, or `none` at least 60 s after the ready line: a boot without a part can be kept.
24. **Said twice, done once.** A repeated `seed end` after a good one gets the same answer. After `try` and `keep` without a clean answer, `facts` decides. An answer counts only when its word and its `NN` fit the line sent.
25. **Flushed, then said.** The disk's cache is flushed before `seed: kept`, and before the chooser starts a try it has noted, if the firmware offers it. If the seed has no flush today, it is the seed's own driver's, never a
    part's; say in the plan what it costs.
26. **`molt take` by the hands is refused at the top of `molt_word`'s road**, before the app is closed or a count is journaled.
27. **Hands off means the cable too.** While hands are off, the console's copy to COM1 is silent: no echo of a typed key, no note, no answer of Claude's. Only the machine's own lines (`S7:`, `S8:`, `ERR:`, `order:`, `hand:`, ...) go
    out. At boot the two notes are read before anything of the notebook is shown.
28. **HANDS.md is GermOS's side and the line.** The helper's socket words, its list, its files and the server's tools go to a page of Kiln's, written with them and not frozen here; HANDS.md keeps what the
    helper must do so that GermOS and the owner are safe. `open_app` is refused unless `facts` shows the prompt in focus and a line of nobody's.
29. **hands.py can say every state:** a whole place holding another seed than the record names, a good place refused at the load, a missing file, a wrong sector 0, a copy or a place that cannot be read. An example for each, so that
    a chooser that skips any one check fails.
30. **The gate also plants:** a seed of 1,048,064 bytes in each place; every sector outside 7.5's list compared after each case; a mouse move, and a key during a long Enter, stopping an order on a generic, a shadow and a live
    boot; damaged answers to `end`, `try` and `keep`; the flush, seen in QEMU's trace.
31. **The firmware's list** (ring 9a's day): the HP lists a legacy USB entry after its two network entries, so GermOS landed behind the network. `bootentry.py` puts it after the last USB entry that stands before the
    first network entry; with no USB entry there, before the first network entry only if a USB entry is first of all, otherwise it stops and says so. Item 11.

Accepted and told to the owner: a kept seed that only later hangs at its start is started each time, and a stick is the way back.

# After item 1b (6e9823c), 1 January 2027

32. **Seed 4 and `undo`:** the builder's reading is right; `restart` as before, `undo` never sent.
33. **The firmware's list:** the builder's three cases stand, in place of ruling 31's. On the HP the first one applies, not the stop: as the day printed it, the order before was `0002,000A,0001,0008,0009,0006,0007`, with 0002
    `DTO UEFI USB Hard Drive`, 000A the Ubuntu stick, 0001 `DTO UEFI USB Floppy/CD`, 0008 and 0009 `IP4` and `IP6 Intel(R) 82579LM Gigabit Network Connection`, 0006 `DTO Legacy USB Floppy/CD`, 0007 `Hard Drive`. GermOS
    belongs right after 0001. Item 11 has this list as a case, and the same list without 000A, and the same with GermOS already after 0006, where ring 9a's day put it: it is moved.
34. **The owner's keys timed in the interrupt handlers** is approved: a key pressed during a long Enter must count.

# The last read of HANDS.md (6e9823c), 1 January 2027

All taken; they go into HANDS.md, hands.py and the plan at the start of item 2, before the gate is written.

35. **The five minutes wait for the owner.** At 300 s GermOS also waits while the line is the owner's, or a human byte came less than 5,000 ms ago. The next start still goes back.
36. **A held chooser hands over no partition:** the handoff's first LBA and length are 0. The handoff stays valid, 7.6 then finds no usable record, and no copy is ever read through `disk_gate`, which halts on a failed read.
37. **Three tests where the twin is kinder than the HP:** (a) 487 bytes emptied with the prompt on the last row, after the screen has scrolled; (b) a `look` while an app redraws two rows together: both old or both new, never one of each;
    (c) with an app running, a line in pieces 10 ms apart, and a line 50 ms after an answer: read whole, and the app's steps all but stop meanwhile, which a build without the 20 ms or the 100 ms cannot show.
38. **The linger's line is counted apart** from the turn's 1,056 bytes, with its own 1,056.
39. **How long a client waits** follows the code: a question up to 150 s, a grow up to 600 s. "Did not answer" is said only after that, when the last thing seen was a question or a grow; otherwise at 90 s.
40. **The chooser's flush** cannot be seen in the twin's trace if its firmware answers without sending one. The gate proves the call itself: a test build of the chooser that writes one line on COM1 with FlushBlocks' answer.
41. **A sealed `hand: ?` to `try` or `keep`** means nothing was done: the line may be sent once more.
42. **Read twice before zeroing:** a record copy that cannot be read is read once again before it is called so.

# After item 2 (dd29309), 1 January 2027

43. The builder's three wordings are in HANDS.md (6.3, 6.4, 6.6), as the gate already tests them.
44. Until the freeze is applied, HANDS.md, hands.py, checkhands.py, test-9b.sh and the two fixtures are treated as frozen: the builder does not change them, and the orchestrator compares them after every item.
    The gate's own review and item 3 run side by side; what the review finds goes into the gate in an item of its own, before the freeze.

# After the gate's review (CONCERNS, 13 to fix and 4 cheap ones), 1 January 2027

The gate must pass a right seed and fail a wrong one. All 17 points are adopted. `checkhands.py` and its fixtures are open for this one item, then treated as frozen again (ruling 44).

45. **Boot `orders`, its own notes:** `hands: off` and `hands: on` each exactly once, as the owner types both. No case may want them absent.
46. **The chain with an app running:** HANDS.md 3.1 rule 2 now says what item 3 built: the 20 ms hold from a hand line's first byte, as long as it may still become one. So the chain's first line holds the app too, and the limit stays as it is. The offline check shows a seed without the 20 ms, and one without the 100 ms, failing with the numbers of a run.
47. **The owner's five seconds:** wait 6.0 s, as ring 8b does.
48. **The last of the two notes decides** (6.4): a start whose notebook holds `hands: on` and, later, `hands: off` is off, and one with `hands: off` and later `hands: on` is on. Both orders are tried, at the start, before anything is typed.
49. **Whose Enter:** the hands type `! hands off` without Enter, the owner presses Enter: `hands on`, `line none`, no such note. And the hands' Enter on an empty line while trial two is in progress: `01 refused`.
50. **Health is not said early:** a `facts` answered before `S8: healthy` has come says `no`. Judge by the order of the lines on COM1, not by the clock.
51. **A look is one moment:** the app redraws two rows far apart, the panel's first and last, and at least twelve looks are taken. Show that a look read row by row at send time would be caught (offline, from the times of one real look).
52. **1,056 bytes a turn:** a long line sent without a pause by a thread of its own, long enough that the send is still going when the owner's key comes; the key's echo must come before the send ends. Then one `hand: ?`.
53. **Keys after an Enter, and keys to an app:** `? q` Enter `ab` left alone: `06 all`. `! calculator` Enter `7`: all taken, and the 7 in the panel.
54. **The strip's word after `keys`:** a look right after the answer shows `claude ` at row 1's start. And dark after a refusal.
55. **One line, one answer, everywhere:** the sealed lines of the chain are counted, exactly one for each line.
56. **A click acts once** (seed 6): after it the app has the focus; a second press would have moved it.
57. **No half PASS:** an unknown name after `--only` ends with 2 and runs nothing. A run with `--only` says PARTIAL and ends with 1, whatever it found.
58. **Nothing left behind:** every QEMU ends with its process group, in every way a run can end, Ctrl-C included; queued boots are dropped then.
59. **An error in one boot** is that boot's failure; the others' results are still printed.
60. **A picture half written** is waited for, until the 20 s are up.
61. **Also tried:** CR alone and CR LF as a line's end; a backslash in a look; 0x08 in the silence while hands are off.

# After item 3 (e806be1), 1 January 2027

62. Item 3 is taken in: read whole by the orchestrator, ring 8's gate PASS (tests 1 2 3), the gate's red cases all item 4's, item 7's or ruling 45's.
63. Until item 4 a typed note that is exactly `hands: off` would turn the hands off at the next start. Harmless, and gone with item 4, which comes before any seed 5 reaches the HP.

# After item 2b (1cb1ab5), 1 January 2027

64. The builder's three departures stand: 51 by a counter and a step of at least 11 ms (two letters 62 steps apart would always agree), 52 with a send buffer of 4 KiB, 47 with the window judged to 6.0 s as well.
65. The gate's second reading and item 4 run side by side. What the reading finds goes into the gate in one more small item, before the freeze.

# After the gate's second reading (CONCERNS, four to fix), 1 January 2027

66. **No line holds the machine.** A turn was bounded in bytes, not in time: one byte every 19 ms would keep the owner's keys waiting for 20 s, stop the watchdog's feeding (the HP resets at about 15 s) and overflow the packet ring. Now every wait for a next byte, in a turn and in the linger, ends at once when a byte of the owner's waits to be served, and the waits for one line, in one turn, end 500 ms after the turn's first byte; the linger's line has its own 500 ms. The line stays unfinished and goes on at a later turn. HANDS.md 3.1 rules 2, 4 and 7 say so; the reader in `stage8.asm` does so.
    The gate gets the case on a live boot: `germos look ` and 600 bytes 5 ms apart, half a second in a key and the mouse at 100 packets a second. The echo within 1 s, `molt_overflows` 0. Item 3's reader must fail it.
67. **The strip is painted once a frame:** the looks that judge its word, lit or dark, come 0.2 s after the answer.
68. **`health none` on a boot with a part is wrong**, before the mark as after it: only `no`, then `yes`.
69. **The chain's limit** is three steps a line and the two reads' time: a right seed takes 10, the wrong ones 55 and 242.
70. **The long line** goes out 64 KiB at a time with the socket's own buffer, the key 0.1 s after the first bytes. The case must tell a turn of 1,056 bytes from one without a limit, and say in its text what it cannot tell.
71. Ctrl-C inside a print does not hang the checker. `offline` or `twin` alone says PARTIAL and ends with 1. Many looks back to back with the mouse moving are tried once and the ring's overflow count looked at; if it is not 0, say so in the report and change nothing.

# After item 4 (65f2091), 1 January 2027

72. Item 4 is taken in: read whole by the orchestrator, ring 8's gate PASS (tests 1 2 3), the gate red only for the record's five cases.
    **`word_light` goes out again:** it holds every answer for two frames, up to 50 ms, only because the gate looked too soon. With ruling 67 the gate waits, and the word is set after the answer's last line, as item 3 had it.

# After item 4b (67d1894), 2 January 2027

73. Item 4b is taken in: read by the orchestrator, ring 8's gate PASS (tests 1 2 3), the gate red only for the record's five cases, twice the same. The linger's 500 ms counted from its start stands.
    The wait of a question or a grow behind an Enter of the hands is the owner's own wait since ring 8, with the watchdog fed; it stays.
74. The freeze is applied after item 5's run, with the reviewer's word on the proposal; until then ruling 44 holds.

# After the last check before the freeze (CONCERNS, two to settle), 2 January 2027

75. **Seed 6's refusals are in the gate before it is frozen:** `point` and `click`, each with hands off, in a sitting, and within 5 s of a human byte; `click` with hands off and no pointer yet is `hand: off`. They run with `--seed 6` only; each has its wrong answer offline.
76. **Seed 6, also now:** a click in an app's panel is the app's press (`stage6/pointer.bin`), the strip's click count goes up with no packet counted, and the arrow is drawn where `point` put it.
77. **The 500 ms with nobody at the keys:** the same slow bytes with an app running and no human byte; the app's steps go on between the turns.
78. `checkhands.py` finds `hands.py` in `stage9/` first, whatever other folders hold.
79. HANDS.md 3.1 rule 7: a turn and its linger together hold the machine for 1 s at most.

# After item 5 (2f7d3d7), 2 January 2027

80. **Reads back** means everywhere: the copy read is valid (7.2) and the same. So at the biggest seq, 0xFFFFFFFF, the next record (seq 0) is not valid: the chooser makes no try and says `note`, and the seed's `try` and `keep` answer `seed: disk` and nothing starts or is kept. Nobody will live to see it; it only has to fail safely. HANDS.md 7.2 says so.
81. **HANDS.md 8.2 rule 2 holds over hands.py:** after the first failed zeroing the chooser writes nothing more. hands.py is brought in line, with an example in section 10 that shows it (both copies unreadable, the first zeroing failed).
82. The builder's other readings of HANDS.md stand: the range check in either order, a relocation directory that is not empty, `note=lost` offline only. `-D PLANT_FAULTS`, as test-seeds.md describes it, is part of item 6.

# After the seed gate's review (CONCERNS, 13 points) and item 5b (776281c), 2 January 2027

All 13 are adopted. HANDS.md, hands.py, checkseed.py, test-seeds.md and badseed9b.asm are open for item 5c. Both gates are then frozen in one go.

83. **The second update.** Three boots started by the stand-in from a place: `second` (1024 `trying` seq 3, good the file, try a; 1032 `settled` seq 4, good a; started from a: the upload goes to b, the `try` record to 1024, seq 5, good a), `second-keep` (1024 `try` seq 5, 1032 `trying` seq 6, good a, try b, started from b: `seed: kept b 00000007`, to 1024), and the big upload into c, its last sector 8,191.
84. **With the HP's live parts**, both of them, as `checkmolt8d.py` plants them: in `second` and in `never-kept`. The HP runs so; a seed that goes round `disk_gate` stops there.
85. **A place whose header is right and whose bytes are not:** `place=p:bad`, one byte of its last sector changed.
86. **A write that says success and does not land, and a flush that fails,** are tried on the real chooser: two more kinds in the fault table of test-seeds.md. Ruling 82's last words on `note=lost` no longer hold.
    What the chooser does when the flush fails: as when the note does not read back, no try (`why note`); EFI_UNSUPPORTED is no failure. HANDS.md says so.
87. **The nine rows** of the review's point 5 go into HANDS.md 10 and hands.py, each confirmed by hands.py's model first; each is a boot. A row the model does not confirm is looked at, not bent.
88. **`start none` goes back to the firmware:** the gate wants to see the firmware go on. And StartImage that returns is tried as the try, as the good place and as the file; `junk` as SEED.EFI.
89. **The seed's read-back is seen:** a read of each sector written, after its write and before its answer, and every sector at `seed end`; a byte changed on the disk before `seed end` gives `seed: wrong`; at seq ffffffff `try` and `keep` say `seed: disk` and nothing restarts.
90. **The release build is the test build:** the preprocessed sources are compared; SHOW_FLUSH and PLANT_FAULTS only add lines, PLANT_NOTE changes one place.
91. **The five minutes, the other way:** a boot with try no, and one that was kept, live past 320 s. `never-kept` has its live parts, is healthy, and is still not kept.
92. **The high bits:** lengths 80000001 and ffffffff are `seed: size`, puts 8000 and ffff are `seed: order`.
93. **Nothing hides in the notes store:** a changed sector past the last note is a fault, and no write goes there while the chooser runs.
94. The count of examples, `known_difference` and `zero=fails` follow ruling 81: the zeroing fails for the first unreadable copy only, and a second zeroing would be seen.
95. **Time:** the five minutes are judged by the guest's own clock; a watchdog's reset from the trace, with 60 s for the firmware's start; a line answered `hand: ?` is sent again as the hands do, counted and printed.
96. **Cheap ones, now:** the flush command is 0xEA; `sync()` that runs out is an error; the hang boots show the live part's line before "not blamed" counts; the handoff's seq and why are judged; the flush before a try's reset; the five minutes held by a sitting; each field of 7.1 wrong once, and sector 0 unreadable.
97. **A try whose range covers the chooser** (8.6) is a refused load: `failed`, the good one started, `why load`. HANDS.md 8.6 says so; a good place with such a range falls to the file, and the file to `start none`.
98. The review's words on buffers (even addresses to `disk_gate`), on the TCO's halt first and on buffers outside the seed's range go to items 6 and 7, and to their reviews.
99. Item 5b is taken in. Seed 6 draws the arrow after `point` though no packet has come: item 9 changes the glass core's condition.

# After item 5c (143d669), 2 January 2027

100. Item 5c is taken in, its six departures with it. At seq ffffffff either is right: no write, or the record of seq 0 written to the other copy and refused by its read-back.
101. The seed gate's second reading and item 6 run side by side. Both gates are to be treated as frozen (ruling 44); what the reading finds goes in by an item of its own, then the one freeze for both.

# After the seed gate's second reading (CONCERNS, three small ones, then the freeze), 2 January 2027

102. **The five minutes are waited for in the guest's seconds** too, with a limit of 600 s of the host's. A hold that did not cover the guest's 300 s, or a quiet boot that did not reach its 320 s, is red in words of its own: "the run was too slow to judge".
103. **The builds are compared** with the number taken out of nasm's own labels (`..@N.`), and "only adds lines" means: the release's lines stand in the test build, all of them, in order.
104. HANDS.md 5.4: a repeated `seed end` is answered with nothing of the place read and nothing written. The record is read, as for every `seed` order (7.6).
105. **Sector 0 unreadable or wrong: the handoff names no partition** (first LBA and length 0), as from a held chooser. The seed then reads none of it, where a read that fails would stop the machine. HANDS.md 8.2, 8.7 and section 10's row say so, and hands.py, the gate and the chooser follow.
106. The wording left over: 0xE7 in checkseed.py's comments, the count of binaries and the folder in badseed9b.asm's head. And one boot more: a `seed keep` with both live parts, as every keep on the HP will be.
107. For item 6's review: every `%ifdef` block, the range check on the chooser's own buffers, the locked watchdog, UnloadImage after a failed load, seq and why in the page installed. For item 7's: that each read-back is compared, not only read.

# After item 6 (c2b55a6), 2 January 2027

108. Item 6 is taken in. **A handoff that cannot be installed:** a place is a refused load; the file is started all the same, with none, and the seed then says place none. HANDS.md 8.7 says so in one sentence.
109. PLANT_NOTE's write is refused by the chooser's own bound, before the firmware is asked. That is right; test-seeds.md says so. The firmware's refusal is then tried by the fault table's kind 3 alone.
110. `checkboot.py`'s "seed 4 at both paths" is 9a's image and stays as it is. Item 11's day tool checks the 9b image by what `mkesp9b.py` reads back.
111. A hang before the note is written is the firmware's own five-minute watchdog's, and would come again at every start: then a stick. The owner is told so before the visit, and the visit keeps the stick at hand.

# After the chooser's review (CONCERNS, ten points), 2 January 2027

112. **Every LoadImage names `\EFI\GermOS\SEED.EFI`**, a file that is there, whatever the buffer holds: firmware of the HP's age may look the image up by its path and refuse one that names no file. HANDS.md 8.6 says so; the PLACE-A to -C names go. Nothing else tells the seed its place but the handoff.
113. Ruling 105 covers every failure of rule 1: a wrong sector 0, a missing or unfit BlockIo, a failed read. `have_part` is 0 after each.
114. In the same build: the line's last byte is out of the transmitter (line status 0x40, at most THRE_POLLS reads) before `say_line` returns; `pci_read` runs with the interrupts off and gives them back as they were; rule 6's read-back reads a copy twice before it calls it unreadable, as 7.2 says; the watchdog's halt is read back once and written once more if it did not take.
115. `mkesp9b.py` writes over nothing that is not an image of its own size.
116. **A keep writes one copy**, as it stands. The review's state (the newest copy unreadable twice, its zeroing good) costs the kept version and starts the one before it or the file: safe, and rare on an SSD.
117. Before the visit's first start from the new disk image: 9a's image at hand, and the first line must say `why good`. What only the HP can show: the end of a file read as 0 bytes, BlockIo's last block against the path's length, LoadImage from a buffer, the register at RCBA + 0x3410.
118. Item 6b (971583d) is taken in.
119. Item 6c (4dcbe2b) is taken in. Ruling 114's four have no case of their own: the twin cannot show them, and they are short enough to read. They are read twice, by the orchestrator and the reviewer.
120. **The gate does not hold the firmware to its spelling.** `range/start` was red once because OVMF's own line came with a letter doubled. After `start none` it is enough that the firmware says something of its own: a line that begins `BdsDxe:`, or a boot option started. The chooser's and the seed's own lines stay exact.

# After the second reading of the chooser (GO) and of item 6b's gate (GO), 2 January 2027

121. Kiln's helper keeps a seed only when `facts` gives the name the sent file carries (`facts: seed NAME`, once, with its NUL): place, try and sum come from the chooser, the name from the seed that runs. So every seed's file holds that text in plain, with one name (HANDS.md 5.3; item 9 changes it to 6).
122. At the visit 9a's image is checked by its sum before the day: it is the way back.
123. Item 6d (b459a7f) is taken in, and **both gates are frozen**: eleven paths, applied from the two proposals with every sum checked, after the reviewer's GO. A path that must be opened again is opened by the owner's hand.

# After item 7 (bfe046c), 2 January 2027

124. Item 7 is taken in, pending its storage review. Its two readings stand: `seed_write` refuses the running place too, and `seed: not kept` waits for a look that is going out.
125. **`road/facts3` is the gate's fault:** its ready line has no line end, and a look's row that shows that line counts as one. The gate is opened by the owner's hand with a diff the builder proposes and the reviewer reads (item 7b). Until then seed 5 is not recorded. Item 11 goes on meanwhile.
