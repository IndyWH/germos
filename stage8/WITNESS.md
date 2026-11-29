# WITNESS.md — what the witness compares, what it says, and its record

**Stage 8 ring 8c, plan item 5. Frozen behind the hook from the ring's
freeze (item 11).** `broker/witness.py` and `stage8/hp-day.py` each
execute its Python block as their own definitions, and
`stage8/checkwitness.py` reads it cold (test 1). If it is wrong, that is a
spec question for the owner, not an edit.

The ring's spec is `stage8/spec-8c.md`, and the plan is
`stage8/plan-8c.md` with its amendments. The plumbing (the workspace, the
seed's rebuild, the stick, the bench and rehearsal runs, the regrow, the
budget) is `broker/witness.py`'s, and stays unfrozen. This document holds
the criteria: the comparison, the outcomes, the held-out corpus and the
record.

**The owner's word on finding 9, 29 November 2026:** "I would go with your
recommendation". A regrown part that differs from the generic on the
held-out corpus gives `unwitnessed i8042 regrow differs held-out <byte>`,
not `diverge i8042 lines held-out <byte>`. The comparison table below is
the approved one with that row changed, and only that row.

This document is frozen. **The record is not**: `stage8/witness-record.md`
is an append-only file beside it, and this document fixes its format and
its rules, as SEED.md does for `stage8/seed-record.md`.

## The comparison

A witness run checks the **brewed part** (the live build, read from
`history/`) and a **regrown part** (grown again in a clean workspace from
the same frozen plan, with the same model). The **generic**, the seed's own
driver, referees every comparison of events. The checks run in this order,
and **the first one that fails gives the verdict**; no later check runs.

| # | Check | It fails when | Outcome | `<what>` |
|---|---|---|---|---|
| 1 | `door` | the brewed part fails the door (`check_part`) on the clean seed | `diverge` | `door` |
| 2 | `events` | on the frozen corpus, the brewed part's events differ from the generic's | `diverge` | `events <byte>` |
| 3 | `held-out` | on the held-out corpus, the brewed part's events differ from the generic's | `diverge` | `held-out <byte>` |
| 4 | `measures` | the brewed part's median, worst or size from the frozen-corpus boot differs from its provenance's | `diverge` | `measures <recorded> <now>` |
| 5 | `rehearsal` | a boot of the five-boot rehearsal on the clean seed's stick is not ok | `diverge` | `rehearsal <boot>` |
| 6 | `beats` | the regrow spends its candidates without a part that beats the generic by the plan's verdict rule | `unwitnessed` | `no candidate beats in <n>` |
| 7 | `lines frozen` | on the frozen corpus, the regrown part's events differ from the generic's | `diverge` | `lines frozen <byte>` |
| 8 | `lines held-out` | on the held-out corpus, the regrown part's events differ from the generic's | `unwitnessed` | `regrow differs held-out <byte>` |

**What the fields are:**
- **`<byte>`** is the index, counted from 0, of the first `(status, byte)` pair of that corpus at which the events differ: the frozen bench's own differential (`stage8/bench.py`, `differential`), never typed.
- **`<recorded> <now>`** are the provenance's number and the clean bench's, for the first of median, worst and size that differs, in that order. **The measures are the ones from the frozen-corpus boot** of check 2, and must equal the provenance's **exactly**: under `-icount` the bench gives the same count on every run.
- **`<boot>`** is the first rehearsal boot that is not ok, by its name (`r-blank`, `r-fetch`, `r-shadow`, `r-live1`, `r-sitting`), or `start` if no boot ran.
- **`<n>`** is the plan's number of candidates, all spent.

**Why rows 7 and 8 compare with the generic.** The spec says the regrown
part's events must equal the brewed part's. Once checks 2 and 3 have passed,
the brewed part's events *are* the generic's on both corpora, event for
event, so the generic gives the same first byte. Row 7 cannot fire once the
regrow's own differential has passed (the grow refuses any part that
differs there), and no test plants it. Row 8 fires exactly when the regrown
part disagrees with the generic; the brewed part has just matched the
generic, so by the owner's word on finding 9 that says nothing against it,
and the outcome is `unwitnessed`.

The regrown part's measures are not compared with the brewed part's: two
grows can both beat the generic and still differ from each other.

## The outcomes

| Outcome | The line a run prints last | Exit | The record |
|---|---|---|---|
| agree | `witness: agree <slot> <sha16>` | 0 | a part-form line, `<what>` is `-` |
| diverge | `witness: diverge <slot> <what>` | 1 | a part-form line |
| unwitnessed | `witness: unwitnessed <slot> <why>` | 2 | a part-form line |
| diverge seed | `witness: diverge seed <line's sha256> <rebuild's sha256>` | 1 | a seed-form line |
| no verdict | `witness: no verdict <why>` | 3 | nothing |

- **`<sha16>`** is the first 16 hex digits of the brewed part's SHA-256: the build's name, as `parts.py` and the HP's serial lines print it.
- **agree** means every check passed and the regrown part beats. **diverge** means a check on the brewed part failed: the brewed part is suspect. **unwitnessed** means nothing is wrong with the brewed part as far as the witness can see, but no second line vouches for it.
- **diverge seed** means seed 3 did not rebuild to its line: a hash or a length that differs. Both SHA-256s are printed in full. No part is checked and no call is spent.
- **no verdict** means the run could not finish: a refusal before anything was made, a port held after a step, a failed rebuild, the budget. Its `<why>` is plain words. It writes nothing to the record.

## The held-out corpus

`held_out(seed)` gives **20,000 `(status, byte)` pairs** of realistic
mixed i8042 traffic from a **32-bit seed**. Each run draws its seed at the
start and prints it in the log beside `corpus_sha256(seed)`;
`--held-out-seed N` repeats a run. The status bytes are the plan's
corpus's: `0x15` for a keyboard byte and `0x35` for a mouse byte.

It holds every make and break code, the shifts, `E0` before any byte, the
`E1` pause, typematic runs, mouse packets with every button, sign and
overflow bit, lost bytes and resyncs, keyboard bytes inside packets and
inside an `E0`, and a small share of free noise. It has its own generator
(splitmix64) and imports nothing, so no Python version can change the
corpus a seed names.

The corpus goes through the frozen bench unchanged: `run_bench(candidate,
plan)` reads only `plan["corpus"]` and `plan["pairs"]`, so a copy of the
plan with those two replaced by `corpus_bytes(held_out(seed))` and
`held_out(seed)` feeds it. The generic referees, as it does for the frozen
corpus.

**This generator is item 3's draft, byte for byte** (amendment A1). The
block's text from `K, M = 0x15, 0x35` to the end of `corpus_bytes` is the
draft `stage8/out/probe8c/heldout_draft.py` (SHA-256
`d8a81a1ed067a56b3e4d8edf8d527f232b9bebcce024d485f3e02450e20b03c7`)
without its module docstring, and it reproduces both of item 3's corpus
hashes below. So item 3's sweep holds for it: over 102 seeds, the brewed
part and `fast` each matched the generic on every one.

## The record

`stage8/witness-record.md` holds **exactly one fence**: a line that is
exactly three backticks, and a later line that is exactly three backticks.
Every line between them is a witness line, with no blank line inside. **The
fence may be empty**: the record starts that way. Text outside the fence is
commentary, and no reader parses it.

**The part form**, with single spaces:

```
witness <n> <slot> <sha16> <agree|diverge|unwitnessed> <what> seed <n> <commit> <yyyy-mm-dd>
```

**The seed form**, for `diverge seed`:

```
witness <n> seed <line's sha16> diverge rebuild <rebuild's sha16> <bytes> seed <n> <commit> <yyyy-mm-dd>
```

A line is **parsed from both ends**: five words from the left, four from
the right, and `<what>` is every word between them, so a `<what>` with
spaces in it (`measures 9 10`) is read whole.

| Field | Rule |
|---|---|
| `<n>` | the run's number in the record, decimal, no leading zero. The first line is `witness 1`, and each line is one more than the line before |
| `<slot>` | the part's slot, lowercase letters and digits, beginning with a letter. The word `seed` there marks the seed form, and a line with it is refused unless it is the seed form whole |
| `<sha16>` | the brewed part's build, 16 lowercase hex digits; in the seed form, the first 16 hex digits of the seed line's SHA-256 |
| `<what>` | `-` for agree; for diverge and unwitnessed, one of the comparison table's `<what>`s, spelt as the table spells it; in the seed form, `rebuild`, the rebuild's first 16 hex digits and its length in bytes |
| `seed <n> <commit>` | the seed line the run rebuilt, by its number and commit (SEED.md's record; the last line, `current_seed`) |
| `<yyyy-mm-dd>` | the run's date, in UTC (`utc_day`) |

**The record's rules:**

1. **Append-only.** A line, once committed, is never changed and never removed. The witness checks this against the file's own history, read at the repo root: at every commit that changed the record, its lines begin the next such commit's (`witness_append_only`).
2. **`<n>` counts up from 1**, one line per run that gave a verdict.
3. **Dates never go backwards** down the record.
4. **A `no verdict` run writes nothing.** The gate writes only a scratch record of its own, never this file.
5. **The seed form names no part.** It never says that a live part diverged, and it never prompts the undo line.

## The take gate

`stage8/hp-day.py` refuses to send `germos molt take <slot>` unless
**`take_allowed(records, slot, sha16)`** says yes, where `records` is
`parse_witness_record` of the record as it is at that moment. It checks at
preflight, and again just before it sends the take.

- **Yes only if** the record's last part-form line for that slot names that build with `agree`, **and** no seed-form line comes after it. A seed that does not rebuild vouches for nothing; a later `agree` for the build makes the take allowed again.
- **When it says no,** the day prints `take_refusal(records, slot, sha16)`, one plain line that quotes the record's last line for the slot (or `none`), then `Nothing was started.` at preflight.
- **When the last part-form line for that build is a `diverge`,** preflight also prints `undo_line(records, slot, sha16)`. It says the witness disagrees and that whether the part goes back to shadow is the owner's decision. It does not suggest that the program can send anything about it, and the program sends nothing.

## Worked examples

Every value below was printed by the block itself, on 29 November 2026.
The record lines use seed 3's line (`parse_seed_line` of
`seed 3 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651 65536 a6f78c3 2026-11-08 nasm 3.02`),
the live build `dd052b56e8cee593`, and the date `2026-11-29`. None of them
is a real run.

### The held-out corpus for two seeds

| Seed | Pairs | Keyboard | Mouse | `corpus_sha256(seed)` | The first eight pairs |
|---|---|---|---|---|---|
| `1` | 20000 | 11823 | 8177 | `4836678b1f656fa43b4ebdf57d858878e8b8bfa3e5feb01231fa0a2f9c9a336d` | `[(53, 47), (53, 4), (53, 248), (21, 22), (21, 150), (21, 42), (21, 64), (21, 192)]` |
| `2026112900` | 20000 | 12240 | 7760 | `891740ec0b649e7daf6397b21a3251b3e40d283dbab2a6e7132560ef796ab66c` | `[(21, 42), (21, 122), (21, 250), (21, 170), (21, 50), (21, 178), (53, 27), (53, 252)]` |

These are item 3's two corpus hashes (HANDOVER, ring 8c item 3, A1).

### A record parsed

A fence holding these three lines:

```
witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29
witness 2 i8042 dd052b56e8cee593 diverge measures 9 10 seed 3 a6f78c3 2026-11-29
witness 3 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 2026-11-29
```

The first is `part_line(1, "i8042", "dd052b56e8cee593", "agree", "-", seed3, "2026-11-29")`.
The second's `<what>` is `measures_what({"median": 9, "worst": 17, "size": 1038}, {"median": 10, "worst": 17, "size": 1038})`.
The third is `seed_form_line(3, seed4, <seed 3's sha256>, 65536, "2026-11-29")`,
where `seed4` is a planted seed line naming `a6f78c3` with the hash
`0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d650`, as in
test 3(g). `parse_witness_record` gives, line by line:

```
{'n': 1, 'slot': 'i8042', 'sha16': 'dd052b56e8cee593', 'outcome': 'agree', 'what': '-', 'seed': 3, 'commit': 'a6f78c3', 'date': '2026-11-29', 'line': 'witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29', 'form': 'part'}
{'n': 2, 'slot': 'i8042', 'sha16': 'dd052b56e8cee593', 'outcome': 'diverge', 'what': 'measures 9 10', 'seed': 3, 'commit': 'a6f78c3', 'date': '2026-11-29', 'line': 'witness 2 i8042 dd052b56e8cee593 diverge measures 9 10 seed 3 a6f78c3 2026-11-29', 'form': 'part'}
{'n': 3, 'slot': 'seed', 'sha16': '0032884eeb0c5c86', 'outcome': 'diverge', 'what': 'rebuild 0032884eeb0c5c86 65536', 'seed': 4, 'commit': 'a6f78c3', 'date': '2026-11-29', 'line': 'witness 3 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 2026-11-29', 'form': 'seed', 'rebuild': '0032884eeb0c5c86', 'bytes': 65536}
```

An empty fence gives `[]`. `utc_day(1795996799)` is `2026-11-29` and
`utc_day(1795996800)` is `2026-11-30`: the day turns at midnight UTC.

### Five records refused

Each a fence holding the lines shown, and the `ValueError` each raises:

| The fence holds | `parse_witness_record` says |
|---|---|
| the agree line with `<what>` `events 32` | `not a witness line: 'witness 1 i8042 dd052b56e8cee593 agree events 32 seed 3 a6f78c3 2026-11-29'` |
| the agree line numbered `witness 2` | `witness 2 where witness 1 belongs` |
| the agree line dated `2026-11-31` | `not a day: 2026-11-31` |
| the agree line with the slot `seed` | `not a witness line: 'witness 1 seed dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29'` |
| the agree line, then the measures line dated `2026-11-28` | `witness 2 is dated before witness 1` |

A file with no fence, a file with two fences, and a file whose fence opens
with an info string after the three backticks are each refused with the
same message: the record must hold exactly one bare fence.

**A history refused.** The two-line record of the agree and measures lines,
followed by the one-line record of the agree line alone, is refused by
`witness_append_only`: `a witness line was changed or removed`. The one-line
record followed by the two-line record is accepted, and so is the same
record twice.

### take_allowed on eight records

For the slot `i8042` and the build `dd052b56e8cee593`. The lines are part
lines with seed 3, and the seed-form line is the one above, renumbered.
The first seven are the plan's; the eighth is the reviewer's recovery
example.

| Case | The fence holds | `take_allowed` | `undo_line` |
|---|---|---|---|
| none | nothing | `False` | `None` |
| agree | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29` | `True` | `None` |
| agree then diverge | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29`, `witness 2 i8042 dd052b56e8cee593 diverge held-out 7999 seed 3 a6f78c3 2026-11-29` | `False` | `The witness disagrees with the live part i8042 dd052b56e8cee593 (held-out 7999). Whether it goes back to shadow is the owner's decision.` |
| unwitnessed | `witness 1 i8042 dd052b56e8cee593 unwitnessed no candidate beats in 2 seed 3 a6f78c3 2026-11-29` | `False` | `None` |
| agree for another build | `witness 1 i8042 09d15c5b81f3e97a agree - seed 3 a6f78c3 2026-11-29` | `False` | `None` |
| diverge then agree | `witness 1 i8042 dd052b56e8cee593 diverge events 32 seed 3 a6f78c3 2026-11-29`, `witness 2 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29` | `True` | `None` |
| agree then a seed-form line | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29`, `witness 2 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 2026-11-29` | `False` | `None` |
| agree, a seed-form line, agree | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29`, `witness 2 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 2026-11-29`, `witness 3 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29` | `True` | `None` |

`take_refusal` for the case "none":

```
The witness has not agreed with i8042 build dd052b56e8cee593 (the record's last line for it: none). The take is refused.
```

and for the case "agree then a seed-form line":

```
The witness has not agreed with i8042 build dd052b56e8cee593 (the record's last line for it: witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-29; after it: witness 2 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 2026-11-29). The take is refused.
```

For every case where `take_allowed` is `True`, `take_refusal` is `None`.

### The verdict lines

| `verdict_line(...)` | The line | Exit |
|---|---|---|
| `"agree", "i8042", "dd052b56e8cee593"` | `witness: agree i8042 dd052b56e8cee593` | 0 |
| `"diverge", "i8042", "door"` | `witness: diverge i8042 door` | 1 |
| `"diverge", "i8042", "events 32"` | `witness: diverge i8042 events 32` | 1 |
| `"diverge", "i8042", "held-out 7999"` | `witness: diverge i8042 held-out 7999` | 1 |
| `"diverge", "i8042", "measures 9 10"` | `witness: diverge i8042 measures 9 10` | 1 |
| `"diverge", "i8042", "rehearsal r-live1"` | `witness: diverge i8042 rehearsal r-live1` | 1 |
| `"diverge", "i8042", "rehearsal start"` | `witness: diverge i8042 rehearsal start` | 1 |
| `"unwitnessed", "i8042", "no candidate beats in 2"` | `witness: unwitnessed i8042 no candidate beats in 2` | 2 |
| `"diverge", "i8042", "lines frozen 110"` | `witness: diverge i8042 lines frozen 110` | 1 |
| `"unwitnessed", "i8042", "regrow differs held-out 7999"` | `witness: unwitnessed i8042 regrow differs held-out 7999` | 2 |
| `"diverge", "seed", <seed4's sha256> <seed 3's sha256>` | `witness: diverge seed 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d650 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651` | 1 |
| `"no verdict", None, "budget"` | `witness: no verdict budget` | 3 |

`parse_verdict` refuses `witness: agree i8042 -`, `witness: diverge i8042
lines held-out 7999` (by the owner's word on finding 9, that is not a
verdict), `witness: agree seed dd052b56e8cee593` and `witness: diverge i8042
events`, each with `not a verdict line: ` and the line. `what_for("events",
byte=32)` is `events 32`, `what_for("rehearsal", boot="r-live1")` is
`rehearsal r-live1`, and `what_for("beats", n=2)` is `no candidate beats in
2`.

## Parsing it cold, in Python

`broker/witness.py` and `stage8/hp-day.py` each execute this block as their
own definitions, read from this file, so the tools and the document cannot
drift. It uses only the standard library. Reading the record's history,
running the bench and the rehearsal, and the regrow are the tools' own.

```python
import datetime
import hashlib
import re

WITNESS_RECORD = "stage8/witness-record.md"
WITNESS_FENCE = "```"
SEED_SLOT = "seed"                                  # the seed form's slot word; no part slot has this name
OUTCOMES = ("agree", "diverge", "unwitnessed")
EXITS = {"agree": 0, "diverge": 1, "unwitnessed": 2, "no verdict": 3}
MEASURES = ("median", "worst", "size")              # the order measures are compared in
TABLE = (                                           # the comparison table, in the order a run checks
    ("door", "diverge", "door"),
    ("events", "diverge", "events <byte>"),
    ("held-out", "diverge", "held-out <byte>"),
    ("measures", "diverge", "measures <recorded> <now>"),
    ("rehearsal", "diverge", "rehearsal <boot>"),
    ("beats", "unwitnessed", "no candidate beats in <n>"),
    ("lines frozen", "diverge", "lines frozen <byte>"),
    ("lines held-out", "unwitnessed", "regrow differs held-out <byte>"),
)
NUM = r"(?:0|[1-9]\d*)"
FIELDS = {"<byte>": NUM, "<recorded>": NUM, "<now>": NUM, "<n>": r"[1-9]\d*",
          "<boot>": r"(?:start|r-[a-z0-9]+)"}
SLOT_RE = re.compile(r"[a-z][a-z0-9]*")
HEX16_RE = re.compile(r"[0-9a-f]{16}")
HEX64_RE = re.compile(r"[0-9a-f]{64}")
COMMIT_RE = re.compile(r"[0-9a-f]{7,40}")
DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
N_RE = re.compile(r"[1-9]\d*")
SEED_N_RE = re.compile(NUM)
REBUILD_RE = re.compile(r"rebuild ([0-9a-f]{16}) ([1-9]\d*)")


def _what_re(template):
    """A <what> template from TABLE as a regular expression."""
    return "".join(FIELDS[w] if w in FIELDS else re.escape(w)
                   for w in re.split(r"(<[a-z]+>)", template) if w)


WHAT_RE = {o: re.compile("|".join("(?:%s)" % _what_re(t) for _, out, t in TABLE if out == o))
           for o in ("diverge", "unwitnessed")}
WHAT_RE["agree"] = re.compile("-")


K, M = 0x15, 0x35            # the status bytes the plan's corpus uses
PAIRS = 20000
MASK = (1 << 64) - 1


def held_out(seed, pairs=PAIRS):
    """20,000 (status, byte) pairs from a 32-bit seed: every make and break
    code, the shifts, E0 before any byte, the E1 pause, typematic runs, mouse
    packets with every button, sign and overflow bit, lost bytes and resyncs,
    keyboard bytes inside packets and inside an E0, and a little free noise."""
    if not 0 <= seed < 1 << 32:
        raise ValueError("the seed is a 32-bit number")
    state = [seed]
    out = []

    def rnd():                                   # splitmix64
        state[0] = (state[0] + 0x9E3779B97F4A7C15) & MASK
        z = state[0]
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def below(n):
        return rnd() % n

    def k(*bs):
        for b in bs:
            out.append((K, b & 255))

    def m(*bs):
        for b in bs:
            out.append((M, b & 255))

    def first(buttons, dx, dy):
        """A packet's first byte: bit 3, the buttons, the signs (one in
        sixteen of them wrong) and the overflow bits (one in eight set)."""
        signs = (0x10 if dx < 0 else 0) | (0x20 if dy < 0 else 0)
        if below(16) == 0:
            signs = below(4) << 4
        over = below(4) << 6 if below(8) == 0 else 0
        return 0x08 | buttons | signs | over

    def motion():
        if below(4) == 0:
            return below(256) - 128              # any value
        return below(17) - 8                      # a small step

    def packet():
        b, dx, dy = below(8), motion(), motion()
        m(first(b, dx, dy), dx, dy)

    def code():
        return below(0x80)

    def plain():                                 # a key: its make, then its break
        c = code()
        k(c, c | 0x80)

    def shifted():
        s = (0x2A, 0x36)[below(2)]
        c = code()
        k(s, c, c | 0x80, s | 0x80)

    def e0():                                    # E0 before any byte
        k(0xE0, below(256))

    def pause():
        k(0xE1, 0x1D, 0x45, 0xE1, 0x9D, 0xC5)

    def typematic():
        c, n = code(), 2 + below(30)
        if below(3) == 0:
            for _ in range(n):
                k(0xE0, c)
            k(0xE0, c | 0x80)
        else:
            k(*[c] * n)
            k(c | 0x80)

    def lost():                                  # a packet loses a byte, and the resync
        b, dx, dy = below(8), motion(), motion()
        if below(2):
            m(first(b, dx, dy))
        else:
            m(first(b, dx, dy), dx)
        for _ in range(below(4)):
            m(below(256) & ~0x08)                # bytes that cannot begin a packet
        packet()

    def inside_packet():                         # keyboard bytes between a packet's bytes
        b, dx, dy = below(8), motion(), motion()
        c = code()
        m(first(b, dx, dy))
        k(c)
        m(dx)
        k(c | 0x80)
        m(dy)

    def inside_e0():                             # a mouse byte inside an E0
        b, dx, dy = below(8), motion(), motion()
        k(0xE0)
        m(first(b, dx, dy))
        k(below(256))
        m(dx, dy)

    def noise():                                 # free noise: any status, any byte
        for _ in range(1 + below(4)):
            out.append(((K, M)[below(2)], below(256)))

    kinds = ((plain, 30), (shifted, 8), (e0, 8), (pause, 2), (typematic, 4), (packet, 30),
             (lost, 4), (inside_packet, 6), (inside_e0, 4), (noise, 4))
    total = sum(w for _, w in kinds)
    while len(out) < pairs:
        r = below(total)
        for fn, w in kinds:
            if r < w:
                fn()
                break
            r -= w
    return out[:pairs]


def corpus_bytes(pairs):
    return bytes(x for p in pairs for x in p)


def corpus_sha256(seed):
    """The held-out corpus's SHA-256, as the log prints it beside its seed."""
    return hashlib.sha256(corpus_bytes(held_out(seed))).hexdigest()


def what_for(check, **values):
    """The <what> a failed check names, spelt by TABLE: what_for("events", byte=32) is 'events 32'."""
    for name, _, template in TABLE:
        if name == check:
            want = re.findall(r"<([a-z]+)>", template)
            if sorted(want) != sorted(values):
                raise ValueError("%s names %s" % (check, ", ".join(want) or "nothing"))
            return re.sub(r"<([a-z]+)>", lambda m: str(values[m.group(1)]), template)
    raise ValueError("no check %r" % check)


def measures_what(recorded, now):
    """`measures <recorded> <now>` for the first of median, worst and size that differs, or None."""
    for k in MEASURES:
        if recorded[k] != now[k]:
            return what_for("measures", recorded=recorded[k], now=now[k])
    return None


def parse_verdict(line):
    """(outcome, slot, detail, exit) from the line a run prints last."""
    m = re.fullmatch(r"witness: no verdict (\S.*)", line)
    if m:
        return "no verdict", None, m.group(1), EXITS["no verdict"]
    m = re.fullmatch(r"witness: diverge seed ([0-9a-f]{64} [0-9a-f]{64})", line)
    if m:
        return "diverge", SEED_SLOT, m.group(1), EXITS["diverge"]
    m = re.fullmatch(r"witness: (agree|diverge|unwitnessed) ([a-z][a-z0-9]*) (.+)", line)
    if m and m.group(2) != SEED_SLOT:
        outcome, slot, detail = m.groups()
        if (HEX16_RE if outcome == "agree" else WHAT_RE[outcome]).fullmatch(detail):
            return outcome, slot, detail, EXITS[outcome]
    raise ValueError("not a verdict line: %r" % line)


def verdict_line(outcome, slot, detail):
    """The line a run prints last, and its exit. detail is the build's sha16 for agree, <what>
    for diverge and unwitnessed, both SHA-256s for the seed (slot "seed"), and <why> for no
    verdict (slot None)."""
    if outcome == "no verdict":
        line = "witness: no verdict %s" % detail
    else:
        line = "witness: %s %s %s" % (outcome, slot, detail)
    return line, parse_verdict(line)[3]


def parse_witness_line(line):
    """One record line, parsed from both ends: five words from the left, four from the right,
    and <what> is every word between them."""
    w = line.split(" ")
    if len(w) < 10 or "" in w or w[0] != "witness" or w[-4] != "seed":
        raise ValueError("not a witness line: %r" % line)
    n, slot, sha16, outcome = w[1:5]
    what = " ".join(w[5:-4])
    seed_n, commit, date = w[-3:]
    ok = bool(N_RE.fullmatch(n) and SLOT_RE.fullmatch(slot) and HEX16_RE.fullmatch(sha16)
              and SEED_N_RE.fullmatch(seed_n) and COMMIT_RE.fullmatch(commit) and DAY_RE.fullmatch(date))
    rec = {"n": int(n), "slot": slot, "sha16": sha16, "outcome": outcome, "what": what,
           "seed": int(seed_n), "commit": commit, "date": date, "line": line}
    if slot == SEED_SLOT:                           # the seed form names no part
        m = REBUILD_RE.fullmatch(what)
        ok = ok and outcome == "diverge" and m is not None
        if ok:
            rec.update(form="seed", rebuild=m.group(1), bytes=int(m.group(2)))
    else:
        ok = ok and outcome in OUTCOMES and WHAT_RE[outcome].fullmatch(what) is not None
        rec["form"] = "part"
    if not ok:
        raise ValueError("not a witness line: %r" % line)
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise ValueError("not a day: %s" % date) from None
    return rec


def witness_lines(text):
    """The lines inside the record's one bare fence, which must be its only fence. It may be empty."""
    lines = text.split("\n")
    marks = [i for i, s in enumerate(lines) if s.startswith(WITNESS_FENCE)]
    if len(marks) != 2 or lines[marks[0]] != WITNESS_FENCE or lines[marks[1]] != WITNESS_FENCE:
        raise ValueError("the record must hold exactly one bare ``` fence")
    return lines[marks[0] + 1:marks[1]]


def parse_witness_record(text):
    records = [parse_witness_line(s) for s in witness_lines(text)]
    for i, r in enumerate(records):
        if r["n"] != i + 1:
            raise ValueError("witness %d where witness %d belongs" % (r["n"], i + 1))
        if i and r["date"] < records[i - 1]["date"]:
            raise ValueError("witness %d is dated before witness %d" % (i + 1, i))
    return records


def witness_append_only(versions):
    """The record's text at each commit that changed it, oldest first: each
    version's lines must begin the next version's."""
    prev = []
    for text in versions:
        cur = witness_lines(text)
        if cur[:len(prev)] != prev:
            raise ValueError("a witness line was changed or removed")
        prev = cur
    return True


def utc_day(t=None):
    """The run's date, in UTC, as a record line writes it; t is a POSIX time, None for now."""
    when = datetime.datetime.now(datetime.timezone.utc) if t is None else \
        datetime.datetime.fromtimestamp(t, datetime.timezone.utc)
    return when.strftime("%Y-%m-%d")


def part_line(n, slot, sha16, outcome, what, seed, day):
    """A part-form line: the brewed build's sha16, the outcome, its <what> ('-' for agree), and
    the seed the run rebuilt (SEED.md's parsed line: its n and commit)."""
    line = "witness %d %s %s %s %s seed %d %s %s" % (n, slot, sha16, outcome, what, seed["n"], seed["commit"], day)
    if parse_witness_line(line)["form"] != "part":
        raise ValueError("not a part-form line: %r" % line)
    return line


def seed_form_line(n, seed, rebuild_sha256, rebuild_bytes, day):
    """The seed form, for a seed that does not rebuild to its line: it names no part."""
    line = "witness %d %s %s diverge rebuild %s %d seed %d %s %s" % (
        n, SEED_SLOT, seed["sha256"][:16], rebuild_sha256[:16], rebuild_bytes, seed["n"], seed["commit"], day)
    parse_witness_line(line)
    return line


def _last_for(records, slot):
    """The index of the record's last part-form line for the slot, or None."""
    last = None
    for i, r in enumerate(records):
        if r["form"] == "part" and r["slot"] == slot:
            last = i
    return last


def take_why(records, slot, sha16):
    """None when a take of that build is allowed; otherwise what the refusal quotes."""
    i = _last_for(records, slot)
    if i is None:
        return "none"
    r = records[i]
    if r["outcome"] != "agree" or r["sha16"] != sha16:
        return r["line"]
    later = [s for s in records[i + 1:] if s["form"] == "seed"]
    if later:
        return "%s; after it: %s" % (r["line"], later[0]["line"])
    return None


def take_allowed(records, slot, sha16):
    """Yes only if the record's last line for the slot names that build with agree, and no
    seed-form line comes after it: a seed that does not rebuild vouches for nothing."""
    return take_why(records, slot, sha16) is None


def take_refusal(records, slot, sha16):
    """The one plain line hp-day.py prints when the take is refused, or None."""
    why = take_why(records, slot, sha16)
    if why is None:
        return None
    return ("The witness has not agreed with %s build %s (the record's last line for it: %s). "
            "The take is refused." % (slot, sha16, why))


def undo_line(records, slot, sha16):
    """The plain line hp-day.py adds at preflight when the slot's last part-form line is a
    diverge naming that build, or None. A seed-form line never prompts it."""
    i = _last_for(records, slot)
    if i is None or records[i]["outcome"] != "diverge" or records[i]["sha16"] != sha16:
        return None
    return ("The witness disagrees with the live part %s %s (%s). "
            "Whether it goes back to shadow is the owner's decision." % (slot, sha16, records[i]["what"]))
```
