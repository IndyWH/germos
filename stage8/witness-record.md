# witness-record.md — the witness's verdicts, one line a run

Append-only, by `stage8/WITNESS.md`'s rules: a line, once committed, is
never changed and never removed. Each line is one run of
`broker/witness.py` that gave a verdict, written by WITNESS.md's
`part_line` or `seed_form_line` from that run and never typed. A `no
verdict` run writes nothing, and no gate writes this file. Before every
take, `stage8/hp-day.py` reads it with WITNESS.md's `take_allowed`. Only the
lines inside the fence are read.

The record starts empty (ring 8c item 5, 29 November 2026). Its first line
comes from the ring's real witness run (item 16).

```
witness 1 i8042 dd052b56e8cee593 agree - seed 3 a6f78c3 2026-11-30
```
