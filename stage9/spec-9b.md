# Ring 9b — Hands and eyes: Claude can use GermOS, and give it a new seed · spec

Written by the orchestrator, 1 January 2027, on the owner's idea and word of that day: keyboard and mouse servers that Claude can tap into, and an MCP
server at the level of the operating system, as the foundation for every app on the owner's list. It follows ring 9a. DRAFT: the builder's plan and the
reviewer come before any code.

## What it proves

**Claude uses the HP with nobody in front of it, and the owner can always see it and stop it.** Done when, on the HP:
1. Claude opens the calculator, types a sum, reads the answer from the screen, and closes it, all through the MCP server;
2. a key the owner presses in the middle stops Claude's hands at once, and the screen shows who was typing;
3. Claude gives GermOS a new seed over the cable; the HP restarts into it by itself; then a seed made to hang is given, and the HP comes back on the
   good one (with the watchdog, or one press of the power button where the watchdog cannot help: the plan says which);
4. the owner's word.

## What is there already

- `handle_key` (`stage8/stage8.asm`): one road for a typed key, a click's keys and a cable order's keys, with a flag for keys that are not a human's.
- The order line (`stage8/PARTS.md`): lines on COM1 that begin `germos `, at most 40 bytes, `order: busy` for 5 s after a real key.
- The screen is cells of text composed from surfaces in RAM, about 120 by 67 on the HP's monitor.
- On mlrig, Kiln's sealed `hp` helper holds the cable and passes on three orders (Kiln `docs/HP.md`).

## Decisions (the orchestrator's, the owner told)

1. **The cable, not the network.** It is private, it needs no opening in a firewall, and it is fast enough: a full screen of text in under a second, a seed of
   74 KB in under a minute. The network stays GermOS's own way out to the broker.
2. **MCP lives on mlrig; GermOS speaks a few short fixed orders.** No JSON and no MCP word in the seed. The server is a thin translator.
3. **Hands join after the driver, never before it.** Keys enter at `handle_key`, moves and clicks where a decoded packet enters. So no scancode, no packet and no
   count of a part ever comes from Claude: shadow, probation, the `count` order and the trials see only real hardware, by construction.
4. **The owner wins.** A real key or mouse move makes every hand order `busy` for 5 s, and an order half done stops there. `! hands off` refuses them, **and `look` too**, until
   `! hands on`; both are typed by a human only, kept over a restart, and noted. During a sitting, hands are always busy.
5. **It shows.** While Claude's hands were used in the last 3 s the strip says `claude`. A line Claude enters is kept in the notebook as Claude's, told apart
   from the owner's for good. With no hand order on a boot, the machine is ring 8d's to the line and to the pixel.
6. **A hand order is harmless anywhere else.** Keys travel as hex, so a line that reaches some other system on the HP by mistake (a login, a shell) is an unknown
   word `germos` with digits after it. Nothing in a hand order can be a shell's own sign.
7. **What hands may not do,** refused in GermOS itself: `molt take`, `! hands`, and a new seed by typing. A grow or an install asks Claude over the network
   and costs the owner's tokens: that stays on the owner's word, kept as a rule by the orchestrator, and the broker is not running unless it was started.
8. **Eyes read, and say so.** `look` sends the text of the cells, row by row, only the rows that changed when asked so, each with a check sum; where the pointer and the
   focus are; whether an app runs. It changes nothing. With hands off it answers only `hand: off`. The owner's notes on the screen are then seen by Claude: the owner is told this in plain words before the
   ring is installed, and nothing read this way goes into a repository.
9. **A new seed never writes over the good one.** On the disk: a small chooser as the firmware's file, made once and then left alone, and two places for a seed.
   A new seed goes to the place not in use, in pieces, each checked, the whole checked by its sha256 after it is read back; only then one sector says `try`.
   The chooser notes the try **before** it starts the new one. The new seed confirms itself only when it is healthy; with no confirmation the next start takes
   the old one. Every write in this can stop at any point and leave a machine that starts.
10. **Only a seed of the record.** The helper on mlrig sends only a file whose sha256 is a line of `stage8/seed-record.md`, or one the twin's tests made, in the twin.
    GermOS checks the sum, not the origin: the cable is the trust, as the stick was.

## The orders, a first shape (the plan fixes them in `stage9/HANDS.md`)

| The line | What it does |
|---|---|
| `germos keys <hex>` | up to 24 keys, then `hand: keys <n>` with the number taken |
| `germos point <col> <row>`, `… click`, `… down`, `… up` | the pointer to a cell, a click there; down and up are for the paint app to come |
| `germos look`, `germos look since <n>` | the screen, or the rows changed since look *n* |
| `germos facts` | seed, screen size, focus, app, hands on or off, which place the seed started from |
| `germos seed begin|put|end|try …` | the new seed, in pieces |

Every answer is one line or a counted run of lines, so a reader knows when it has all of it. An order longer than the line's limit, or not exact, is `order: ?`.

## The MCP server and the helper (Kiln's repo, written by the orchestrator)

- The sealed helper learns these orders, each matched whole against a strict pattern, and stays the only holder of the cable. The owner installs it again.
- `hp-mcp`: a small server over standard input and output, standard library only, that talks to the helper's socket. Tools: `look`, `type`, `press`, `click`,
  `open_app`, `close_app`, `facts`, `restart`, `give_seed`. What `look` returns is marked as data from another computer, never as instructions.
- Every order and answer goes into the helper's log, as today.
- Later, not in this ring: an app names its own actions in its plan, and they appear as tools of their own.

## Questions for the plan

1. Where the two places for a seed lie, and what the write gate of ring 8d and the live disk part say to a write there. If a frozen file must open, say which
   lines: that is the owner's hand, and a reason to look for another way first.
2. What the chooser can count on between its start and the new seed's health mark: the firmware's own watchdog, the chipset's, and where neither covers.
3. Whether the seed runs unchanged when a chooser starts it in place of the firmware.
4. Received bytes lost: the port holds 16, and a frame or a disk write takes longer than that. How many bytes may be sent before an answer is waited for.
5. Which gates of earlier rings must run again on seed 5, in what order, and which can run side by side.
6. The one visit by the owner that puts chooser and seed 5 on the disk with ring 9a's tool, and how little it can be.
