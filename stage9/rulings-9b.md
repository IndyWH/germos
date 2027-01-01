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
