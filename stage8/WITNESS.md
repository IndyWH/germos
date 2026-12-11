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

## Ring 8d: the disk

**Stage 8 ring 8d, plan item 7 (`stage8/plan-8d.md`). A proposal: it is
appended to this document at the ring's freeze (item 16), after the last
line above, and no line above it changes.** It says what the witness
compares for the `disk` slot, the held-out load it uses, and how a disk
run's verdict and record line are written. For `i8042`, everything above
holds as it stands.

**The verdict lines and the record keep the frozen grammar** (the
orchestrator's ruling at item 4's stop, 10 December 2026). The frozen block
reads one record for every slot, and `stage8/hp-day.py` reads it before
every take. One line in a shape the block does not know makes the whole
record unreadable: ring 8c's gate turns red, and every take, for every
slot, is refused (the worked example "Lines in another shape"). So a disk
run uses the comparison table's own checks, outcomes and `<what>`s, spelt
as the table spells them, and writes them with the frozen block's
`what_for`, `measures_what`, `verdict_line` and `part_line`. What the disk
changes is what each check runs on, and what the number in `events <byte>`,
`held-out <byte>`, `lines frozen <byte>` and `regrow differs held-out
<byte>` counts: for the disk it is an **operation index**, not a byte.

### The comparison, for the disk slot

The **brewed part** is the live disk build, read from `history/`. The
**regrown part** is grown again in a clean workspace from the same frozen
plan, `plans/parts/disk.md`, with the same model and the same identity. The
**old driver**, the seed's own, cut as `disk.md`'s Measures say, referees
every comparison of answers, in the same boot. The checks run in the frozen
table's order, and the first one that fails gives the verdict; no later
check runs.

| # | Check | For the disk, it fails when | Outcome | `<what>` |
|---|---|---|---|---|
| 1 | `door` | the brewed part fails the door for the slot `disk` (PARTS.md's ring 8d `check_part`) on the clean seed | `diverge` | `door` |
| 2 | `events` | on the plan's test load (`load(n)`, at both sizes), the brewed part's answers or final image differ | `diverge` | `events <byte>` |
| 3 | `held-out` | on the held-out load, at both sizes, the brewed part's answers or final image differ | `diverge` | `held-out <byte>` |
| 4 | `measures` | the brewed part's median work, worst work or size from check 2's boots differs from its provenance's | `diverge` | `measures <recorded> <now>` |
| 5 | `rehearsal` | a boot of the disk rehearsal on the clean seed's stick is not ok | `diverge` | `rehearsal <boot>` |
| 6 | `beats` | the regrow spends its candidates without a part that beats the old driver by `disk.md`'s verdict rule on both disks | `unwitnessed` | `no candidate beats in <n>` |
| 7 | `lines frozen` | on the plan's test load, the regrown part's answers or final image differ | `diverge` | `lines frozen <byte>` |
| 8 | `lines held-out` | on the held-out load, the regrown part's answers or final image differ | `unwitnessed` | `regrow differs held-out <byte>` |

**What "differ" means.** The disk bench (item 9) boots each disk once and
runs the load through each driver, as `disk.md` says. On one disk:
- the part's answer to operation `i` differs when its code is not the old driver's for that operation in the same boot, or when the operation is a read that answered 0 and its 512 bytes are not the old driver's;
- the disk's **final image** differs when the disk after the boot is not `disk.md`'s `model` of the load. A write to a sector it was not asked for shows here and nowhere else.

If the old driver's own answers or the image it leaves are not `model`'s,
the bench has failed, and the run is `no verdict`, as `disk.md`'s Measures
say for the grow.

**What the fields are, for the disk slot:**
- **`<byte>`** is the run's **position**, counted from 0 (`position` in the block). A run boots the twin's size first, then the HP's size (`DISKS`). Its positions are the twin's operations in order, then one position for the twin's final image, then the HP's operations, then one for the HP's final image. A held-out run's positions are 0 to 3,999 for the twin's operations, 4,000 for its image, 4,001 to 8,000 for the HP's operations, and 8,001 for the HP's image. The plan's load has 186 commands at the twin's size and 194 at the HP's, so its positions run from 0 to 381. `<byte>` is the first position at which anything differs (`first_difference`, then `run_position`). The twin's boot is judged first, and the HP's boot runs only if the twin's matched. So one number names the disk and the operation, and the frozen grammar reads it.
- **`<recorded> <now>`** are the provenance's number and the clean bench's, for the first of median, worst and size that differs, in that order, the twin's boot first, then the HP's. Work is per command, net of the null harness, as `disk.md` defines it, and under `-icount` it repeats exactly (ring 8d, item 2), so the two must be **equal**. The wait is recorded, never compared (the owner's word M2, 10 December 2026).
- **`<boot>`** is the first boot of the disk rehearsal (`stage8/rehearse8d.py`, item 10) that is not ok, by its name, or `start` if no boot ran. Every boot's name must match the frozen `r-[a-z0-9]+`. The witness's rehearsal runs without `i8042` live, the grow's with it (`stage8/plan-8d.md`, deviation 17).
- **`<n>`** is `disk.md`'s number of candidates, all spent: 2.

**Why rows 7 and 8 compare with the old driver** is the frozen document's
reason, unchanged. Once checks 2 and 3 have passed, the brewed part's
answers and final images are the old driver's on both loads, so the old
driver gives the same first position. Row 7 cannot fire once the regrow's
own differential has passed. Row 8 is `unwitnessed`, by the owner's word on
finding 9.

**The outcomes** are the frozen table's, with their exits and record forms.
`<sha16>` is the disk build's. `diverge seed` and `no verdict` are as above.
For the disk, `no verdict` also covers a run refused because `disk.md`'s
Identity is still its placeholder (`witness.py disk` refuses it before any
call), and a bench whose old driver does not give `model`'s answers.

### The held-out load

`held_out(seed, n)` gives **4,000 operations** for a disk of `n` sectors
from a **32-bit seed**, in the test load's own form `(op, lba, data)`: op 0
reads `lba`, 1 writes the 512 bytes `data` to it, and 2 flushes, with `lba`
0 and `data` None. Each run draws its seed at the start and prints it in the
log beside `held_out_sha256(seed, n)` for both sizes; `--held-out-seed N`
repeats a run. One seed gives both disks' loads.

It holds single reads anywhere, and most of them in GermOS's own area; runs
of reads as a sweep chunk reads them; notes appended and read back at once;
home table sectors 1 to 8 rewritten and read back; writes anywhere, writes
with no read-back, overwrites, and rereads of written sectors; flushes; the
disk's landmarks, and both sides of 2^24 and 2^28 on a big disk; and
commands past the end, at 32-bit aliases of GermOS's sectors, near 2^48 and
at 2^63, which answer 1. It keeps the test load's one rule: **no sector is
read before its first write, if it is ever written**, so every block of a
boot sees the same bytes. It has its own generator (splitmix64) and imports
nothing, so no Python version can change the operations a seed names.

The load goes through the disk bench in place of the plan's. The bench
takes the load as a plan value (ring 8d, item 5, finding 5), so the witness
gives it `held_out(seed, n)` for each disk where the grow gives `load(n)`.
`model` is the plan's, unchanged, and the old driver referees. No measure
is taken from a held-out boot.

**This generator is item 5's draft, byte for byte.** The block's text from
`OPS = 4000` to the end of `load_bytes` is the draft
`stage8/out/item5-8d/heldout_draft.py` (SHA-256
`3e49c5bf0b8160b4d9c134b23c7e3ab691d5a3a2c699b8bb94fb1a60f3f1ee66`)
without its module docstring, and it gives item 5's four example hashes
below. So item 5's sweep holds for it: in 104 boots, 100 seeds at the twin's
size and 4 at the HP's, the old driver and a draft part each gave `model`'s
code and bytes at every operation, and `model`'s final image.

**The block runs in a dict of its own.** It names `held_out`, `MASK` and
`load_bytes`, and this `held_out` is not the frozen block's: it takes the
disk's size and gives operations, not pairs. Run in the frozen block's dict,
it would replace `i8042`'s corpus. So `witness.py disk` executes it into a
dict of its own, beside the frozen block's. The frozen readers never see
it: they take the one python fence under the level-2 heading `Parsing it
cold`, and this block's heading is level 3.

### The record and the take gate, for the disk

**Unchanged.** A disk run writes one part-form line, with the slot `disk`,
the brewed build's sha16, its `<what>` from the table above, and the seed
line it rebuilt: seed 4's, once item 26 adds it. `take_allowed(records,
"disk", <sha16>)` is the take gate for the disk, as it is for `i8042`, and
`hp-day.py --slot disk` (item 21) calls it at preflight and before each
send of the take. It reads only the slot's own last part-form line, so an
`i8042` line never allows or refuses a disk take, and a disk line never an
`i8042` one. A seed-form line after either refuses both, as above.

### Worked examples

Every value below was printed by this section's block and the frozen block,
on 10 December 2026, by `stage8/out/item7-8d/gen.py`. The record lines use
seed 3's line, as above, standing in for seed 4; a made-up disk build,
`0123456789abcdef`; the live `i8042` build `dd052b56e8cee593`; and the date
`2026-12-10`. None of them is a real run.

#### The held-out load for two seeds

| Seed | Disk | Operations | Reads | Writes | Flushes | Answering 1 | `held_out_sha256(seed, n)` | The first eight `(op, lba)` |
|---|---|---|---|---|---|---|---|---|
| `1` | the twin's size | 4000 | 2595 | 1129 | 276 | 43 | `d4d59ba5a2f82d8a809a384f798fd079828c654c35c03a3d87b1158f7cd1e640` | `[(0, 51467), (1, 50341), (0, 2047), (1, 36675), (0, 4295025941), (1, 5314), (0, 5314), (0, 20109)]` |
| `1` | the HP's size | 4000 | 2596 | 1127 | 277 | 44 | `a77f3e9eb1c7886ee302cffda5e6432f4f4e51181d91d65a5e6a79da647933bc` | `[(0, 463756475), (1, 50341), (0, 2047), (1, 36675), (0, 4295025941), (1, 5314), (0, 5314), (0, 20109)]` |
| `2026121000` | the twin's size | 4000 | 2694 | 1050 | 256 | 47 | `e2e8360b81b641a006a1fbc25daa5a35206f7fff34ce40ba7418402e5c42c3fa` | `[(1, 7193), (0, 7193), (0, 62989), (0, 57741), (0, 31129), (0, 32457), (0, 28007), (0, 56000)]` |
| `2026121000` | the HP's size | 4000 | 2715 | 1035 | 250 | 45 | `2caf0a91f9aef75a9a533f272b005b301de9714cb3733e207d3a6e69b74a6c73` | `[(1, 7193), (0, 7193), (0, 62989), (0, 57741), (0, 31129), (0, 32457), (0, 28007), (0, 56000)]` |

The twin's size is 131,072 sectors and the HP's 488,397,168. The seeds are
item 5's two examples, and the four hashes are item 5's.

#### Positions

| Load | Lengths | Disk and operation | `position` |
|---|---|---|---|
| the plan's load | `[186, 194]` | the twin's size, operation 0 | `0` |
| the plan's load | `[186, 194]` | the twin's size, operation 185 | `185` |
| the plan's load | `[186, 194]` | the twin's size, its final image | `186` |
| the plan's load | `[186, 194]` | the HP's size, operation 0 | `187` |
| the plan's load | `[186, 194]` | the HP's size, operation 193 | `380` |
| the plan's load | `[186, 194]` | the HP's size, its final image | `381` |
| a held-out load | `[4000, 4000]` | the twin's size, operation 0 | `0` |
| a held-out load | `[4000, 4000]` | the twin's size, operation 3999 | `3999` |
| a held-out load | `[4000, 4000]` | the twin's size, its final image | `4000` |
| a held-out load | `[4000, 4000]` | the HP's size, operation 0 | `4001` |
| a held-out load | `[4000, 4000]` | the HP's size, operation 3999 | `8000` |
| a held-out load | `[4000, 4000]` | the HP's size, its final image | `8001` |

`position` refuses an operation that is not on its disk: `position([4000, 4000], 0, 4001)` raises `no operation 4001 on disk 0`; `position([4000, 4000], 2, 0)` raises `no operation 0 on disk 2`; `position([4000, 4000], 0, -1)` raises `no operation -1 on disk 0`.
`where`, its inverse, refuses a position past the last image: `no position 8002`.

#### The first difference

Seed 1's held-out load, at both sizes. The old driver's answers are
`model`'s; each row changes the part's from them.

| The part | `first_difference` for each disk booted | `run_position` | Check 3's verdict line |
|---|---|---|---|
| every answer and the image the same | `[None, None]` | `None` | the check passes |
| one bit of the read at operation 1001 flipped (the twin's size) | `[1001]` | `1001` | `witness: diverge disk held-out 1001` |
| 0 where the old driver answers 1, at operation 4 (the twin's size) | `[4]` | `4` | `witness: diverge disk held-out 4` |
| every answer the same, one stray sector in the twin's image | `[4000]` | `4000` | `witness: diverge disk held-out 4000` |
| the twin's size the same; one bit of the read at operation 1000 flipped on the HP's size | `[None, 1000]` | `5001` | `witness: diverge disk held-out 5001` |

A stray sector in the twin's image is position 4000, and operation
1000 on the HP's size is position 5001.

#### A record with disk lines

A fence holding these three lines:

```
witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-12-10
witness 2 disk 0123456789abcdef agree - seed 3 a6f78c3 2026-12-10
witness 3 disk 0123456789abcdef diverge held-out 5001 seed 3 a6f78c3 2026-12-10
```

`parse_witness_record` gives, for the two disk lines:

```
{'n': 2, 'slot': 'disk', 'sha16': '0123456789abcdef', 'outcome': 'agree', 'what': '-', 'seed': 3, 'commit': 'a6f78c3', 'date': '2026-12-10', 'line': 'witness 2 disk 0123456789abcdef agree - seed 3 a6f78c3 2026-12-10', 'form': 'part'}
{'n': 3, 'slot': 'disk', 'sha16': '0123456789abcdef', 'outcome': 'diverge', 'what': 'held-out 5001', 'seed': 3, 'commit': 'a6f78c3', 'date': '2026-12-10', 'line': 'witness 3 disk 0123456789abcdef diverge held-out 5001 seed 3 a6f78c3 2026-12-10', 'form': 'part'}
```

`take_allowed` for `i8042` `dd052b56e8cee593` and for `disk`
`0123456789abcdef` is True and False. `undo_line` for the disk build is:

```
The witness disagrees with the live part disk 0123456789abcdef (held-out 5001). Whether it goes back to shadow is the owner's decision.
```

and `take_refusal` for it is:

```
The witness has not agreed with disk build 0123456789abcdef (the record's last line for it: witness 3 disk 0123456789abcdef diverge held-out 5001 seed 3 a6f78c3 2026-12-10). The take is refused.
```

#### The take gate on five records

Witness 1 is the `i8042` agree line above. A seed-form line is the frozen
document's, renumbered.

| Case | The fence holds | `take_allowed`, `i8042` | `take_allowed`, `disk` | `undo_line`, `disk` |
|---|---|---|---|---|
| i8042 agree | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-12-10` | `True` | `False` | `None` |
| then disk agree | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-12-10`, `witness 2 disk 0123456789abcdef agree - seed 3 a6f78c3 2026-12-10` | `True` | `True` | `None` |
| then disk diverge | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-12-10`, `witness 2 disk 0123456789abcdef agree - seed 3 a6f78c3 2026-12-10`, `witness 3 disk 0123456789abcdef diverge held-out 5001 seed 3 a6f78c3 2026-12-10` | `True` | `False` | `The witness disagrees with the live part disk 0123456789abcdef (held-out 5001). Whether it goes back to shadow is the owner's decision.` |
| then disk unwitnessed | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-12-10`, `witness 2 disk 0123456789abcdef unwitnessed regrow differs held-out 5001 seed 3 a6f78c3 2026-12-10` | `True` | `False` | `None` |
| then a seed-form line | `witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-12-10`, `witness 2 disk 0123456789abcdef agree - seed 3 a6f78c3 2026-12-10`, `witness 3 seed 0032884eeb0c5c86 diverge rebuild 0032884eeb0c5c86 65536 seed 4 a6f78c3 2026-12-10` | `False` | `False` | `None` |

#### Lines in another shape

Each of these `<what>`s, in the disk agree line's place, gives the
`ValueError` shown from `parse_witness_line`. After witness 1, the `i8042`
agree line, each also makes `parse_witness_record` raise the same error, so
the whole record is unreadable, and `i8042`'s take would be refused too.

| `<what>` | `parse_witness_line` says |
|---|---|
| `readback 17` | `not a witness line: 'witness 2 disk 0123456789abcdef diverge readback 17 seed 3 a6f78c3 2026-12-10'` |
| `held-out op 5001` | `not a witness line: 'witness 2 disk 0123456789abcdef diverge held-out op 5001 seed 3 a6f78c3 2026-12-10'` |
| `held-out hp 1000` | `not a witness line: 'witness 2 disk 0123456789abcdef diverge held-out hp 1000 seed 3 a6f78c3 2026-12-10'` |
| `image 4000` | `not a witness line: 'witness 2 disk 0123456789abcdef diverge image 4000 seed 3 a6f78c3 2026-12-10'` |

#### The verdict lines

| `verdict_line(...)` | The line | Exit |
|---|---|---|
| `"agree", "disk", "0123456789abcdef"` | `witness: agree disk 0123456789abcdef` | 0 |
| `"diverge", "disk", "door"` | `witness: diverge disk door` | 1 |
| `"diverge", "disk", "events 17"` | `witness: diverge disk events 17` | 1 |
| `"diverge", "disk", "held-out 5001"` | `witness: diverge disk held-out 5001` | 1 |
| `"diverge", "disk", "measures 89 90"` | `witness: diverge disk measures 89 90` | 1 |
| `"diverge", "disk", "rehearsal start"` | `witness: diverge disk rehearsal start` | 1 |
| `"unwitnessed", "disk", "no candidate beats in 2"` | `witness: unwitnessed disk no candidate beats in 2` | 2 |
| `"diverge", "disk", "lines frozen 17"` | `witness: diverge disk lines frozen 17` | 1 |
| `"unwitnessed", "disk", "regrow differs held-out 5001"` | `witness: unwitnessed disk regrow differs held-out 5001` | 2 |

The measures line's `<what>` is `measures_what` of the twin's boot,
`{"median": 86, "worst": 89, "size": 900}` recorded and
`{"median": 86, "worst": 90, "size": 900}` now: `measures 89 90`.
`parse_verdict` refuses `witness: diverge disk readback 17` and `witness: diverge disk held-out op 5001`, each with `not a verdict line: `
and the line.

### Parsing it cold, in Python (ring 8d)

`broker/witness.py disk` executes this block into a dict of its own, beside
the frozen block's, read from this file. It uses only the standard library.
Running the bench, the rehearsal and the regrow are the tool's own.

```python
import hashlib

OPS = 4000
MASK = (1 << 64) - 1
NOTES, HOME, END = 2048, 34816, 67584        # the notebook's first sector, the home's, the first after it


def held_out(seed, n, ops=OPS):
    """4,000 operations [(op, lba, data)] for a disk of n sectors, from a
    32-bit seed: op 0 reads lba, 1 writes the 512 bytes data to it, 2 flushes
    (lba 0, data None). Single reads anywhere, and most in GermOS's own area;
    runs of reads as a sweep reads them; notes appended and read back at once;
    the home table rewritten; writes anywhere, overwrites, reads of written
    sectors, flushes; the disk's landmarks; and commands past the end, at
    32-bit aliases and at the top of the LBA range, which fail with code 1.
    No sector is read before the first write to it if it is ever written, so
    the operations give the same answers however often they run on one disk."""
    if not 0 <= seed < 1 << 32:
        raise ValueError("the seed is a 32-bit number")
    if not END + 64 <= n < 1 << 32:
        raise ValueError("the disk must hold GermOS's area and be below 2**32 sectors")
    state = [seed]
    out = []
    fresh = set()                                # read while unwritten: never written after
    written = []                                 # in the order first written
    is_written = set()

    def rnd():                                   # splitmix64
        state[0] = (state[0] + 0x9E3779B97F4A7C15) & MASK
        z = state[0]
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def below(k):
        return rnd() % k

    def data():
        return b"".join(rnd().to_bytes(8, "little") for _ in range(64))

    def rd(lba):
        if lba < n and lba not in is_written:
            fresh.add(lba)
        out.append((0, lba, None))

    def wr(lba):
        """A write, unless lba was read before any write to it."""
        if lba in fresh:
            return False
        out.append((1, lba, data()))
        if lba < n and lba not in is_written:
            is_written.add(lba)
            written.append(lba)
        return True

    def fl():
        out.append((2, 0, None))

    marks = [0, 1, 2, 33, 34, NOTES - 1, NOTES, HOME - 1, HOME, END - 1, END, n // 2, n - 34, n - 33, n - 2, n - 1]
    for b in (1 << 24, 1 << 28):
        if b + 1 < n - 33:
            marks += [b - 1, b, b + 1]

    def place():
        r = below(10)
        if r < 3:
            return below(n)                      # anywhere
        if r < 6:
            return below(END)                    # GermOS's area: the tables, the notebook, the home
        if r < 8:
            return NOTES + below(HOME - NOTES)   # the notebook
        if r < 9:
            return HOME + below(END - HOME)      # the home
        return marks[below(len(marks))]

    def beyond():
        r = below(6)
        if r == 0:
            return n
        if r == 1:
            return n + 1 + below(1024)
        if r == 2:
            return 0xFFFFFFFF
        if r == 3:
            return (1 << 32) + below(END)        # a GermOS sector, if cut to 32 bits
        if r == 4:
            return (1 << 48) - 1 - below(16)
        return (1 << 63) + below(1 << 20)        # negative, if read signed

    journal = [NOTES + 1 + below(4096)]

    def single():
        rd(place())

    def run():                                   # consecutive reads, as a sweep chunk reads them
        length = 64 if below(4) == 0 else 2 + below(15)
        start = place()
        for lba in range(start, min(n, start + length)):
            rd(lba)

    def append():                                # a note: written, read back at once
        lba = journal[0]
        while lba in fresh and lba < HOME - 1:
            lba += 1
        if lba >= HOME - 1:
            return
        journal[0] = lba + 1
        wr(lba)
        rd(lba)
        if below(4) == 0:
            fl()

    def home_table():                            # table sectors 1 to 8, rewritten and read back
        first = HOME + 1 + below(8)
        for lba in range(first, min(HOME + 9, first + 1 + below(3))):
            if wr(lba):
                rd(lba)
        fl()

    def write_any():                             # anywhere, read back at once
        lba = place()
        if wr(lba):
            rd(lba)

    def write_blind():                           # a write with no read-back
        wr(place())

    def overwrite():
        if written:
            lba = written[below(len(written))]
            wr(lba)
            rd(lba)

    def reread():
        if written:
            rd(written[below(len(written))])

    def edge():
        rd(marks[below(len(marks))])

    def past_end():
        if below(2):
            rd(beyond())
        else:
            wr(beyond())

    kinds = ((single, 30), (run, 1), (append, 14), (home_table, 4), (write_any, 8), (write_blind, 3),
             (overwrite, 6), (reread, 5), (fl, 2), (edge, 3), (past_end, 2))
    total = sum(w for _, w in kinds)
    while len(out) < ops:
        r = below(total)
        for fn, w in kinds:
            if r < w:
                fn()
                break
            r -= w
    return out[:ops]


def load_bytes(cmds):
    """The operations as bytes: each op as one byte, its lba as 8 bytes
    little-endian, then a write's 512 bytes."""
    return b"".join(bytes([op]) + lba.to_bytes(8, "little") + (data or b"") for op, lba, data in cmds)


DISKS = (("the twin's size", 131072), ("the HP's size", 488397168))   # the order a run boots them in


def held_out_sha256(seed, n):
    """The held-out load's SHA-256 for a disk of n sectors, as the log prints it beside its seed."""
    return hashlib.sha256(load_bytes(held_out(seed, n))).hexdigest()


def first_difference(ops, old, part, image_same):
    """The index, from 0, of one disk's first operation at which the part's answer differs from
    the old driver's in the same boot. old and part are (codes, reads): reads[i] is a read's 512
    bytes when it answered 0, else None. len(ops) when every answer is the same but the final
    image is not model's (image_same False); None when nothing differs."""
    for i in range(len(ops)):
        if old[0][i] != part[0][i] or old[1][i] != part[1][i]:
            return i
    return None if image_same else len(ops)


def position(lengths, disk, i):
    """A run's position, from 0: the disk numbered disk in DISKS' order, at its operation i, or
    at its final image when i is lengths[disk]. Each disk's positions follow the last one's image."""
    if not 0 <= disk < len(lengths) or not 0 <= i <= lengths[disk]:
        raise ValueError("no operation %r on disk %r" % (i, disk))
    return sum(k + 1 for k in lengths[:disk]) + i


def where(lengths, p):
    """position's inverse: (disk, i), with i == lengths[disk] for that disk's final image."""
    q = p
    for disk, k in enumerate(lengths):
        if 0 <= q <= k:
            return disk, q
        q -= k + 1
    raise ValueError("no position %r" % p)


def run_position(lengths, firsts):
    """The run's <byte>: firsts holds first_difference for each disk booted, in DISKS' order;
    the first that is not None gives the position. None when every disk booted matched."""
    for disk, i in enumerate(firsts):
        if i is not None:
            return position(lengths, disk, i)
    return None
```
