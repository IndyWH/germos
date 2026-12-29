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
witness 2 disk 6a5086fda07f5c10 agree - seed 4 bc1578f 2026-12-29
```

## What witness 1 cost (commentary, not parsed)

The first real numbers for later rings, measured on 30 November 2026 (ring
8c item 17), from `history/2026-11-30-ring8c-witness.log`: build 06d3adb,
held-out seed 2177269744, `claude -p 2.1.332 --model claude-opus-5-5`,
json output. Two real calls, one assembly round each; the budget allowed six.

| Call | In | Out | Cache read | Cache write | Seconds | Outcome |
|---|---|---|---|---|---|---|
| candidate 1, round 1 | 2 | 9,437 | 0 | 9,922 | 84.7 | the door passed it; the differential failed at corpus byte 110 |
| candidate 2, round 1 | 2 | 6,962 | 3,914 | 6,070 | 62.0 | beats (median 12 against 17, 974 bytes); rehearsed; stored |
| **the run** | **4** | **16,399** | **3,914** | **15,992** | **146.7** | |

| Step | Minutes |
|---|---|
| seed 3 rebuilt | 0.01 |
| the stick | 0.00 |
| the door | 0.00 |
| the frozen corpus (brewed) | 0.05 |
| the held-out corpus (brewed) | 0.07 |
| the rehearsal (brewed) | 3.07 |
| the regrow (two calls, two benches, one rehearsal) | 5.63 |
| the frozen corpus (regrown) | 0.05 |
| the held-out corpus (regrown) | 0.07 |
| **the run** | **8.95**, under the 60-minute budget |

The regrown part (build fd0dacb0a2fe993d, 974 bytes, not the live part) and
its provenance are in `history/` as
`2026-11-30-ring8c-molt-35d7499b36033b1b-part.bin` and `-provenance.json`,
and the grow's own lines as `2026-11-30-ring8c-grow.log`.
