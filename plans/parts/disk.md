# A part for the disk slot, on the HP

The pre-registration of ring 8d (`stage8/plan-8d.md`, item 5). Written and
committed before any grow; frozen at the ring's freeze (item 16), before any
grow. Its git commit is its timestamp. A plan amended after a failed verdict
is a new pre-registration, a new commit, by the owner's word. The disk bench
(`stage8/bench-disk.py`, item 9) reads these headings cold, as
`stage8/bench.py` reads `plans/parts/i8042.md`.

One line of it is filled later, by plan: the Identity line, after the HP's
first sitting (the owner's word of 10 December 2026, "no Linux errand, two HP
sittings"). Filling it is a planned freeze opening of that one line.

## Intent

Fewer instructions on the machine's disk path, for this machine, with every
byte the same. The seed's old driver is written for every AHCI controller and
every SATA disk: it sends one sector a command, polls every 200 µs, and stops
the machine on any error. This part is grown for one machine, the HP's AHCI
port 0 and its disk, and may use what is true of them.

It is the first grown part that touches stored data. Being right comes before
being fast: the old driver referees every turn the part has, in shadow and
live, and every write the part makes is read back (`stage8/PARTS.md`,
"Ring 8d: the disk").

## Identity

`pending: the HP's own request at sitting 1`

The HP's own: its CPUID signature and the AHCI function `disk_select` used,
as seed 4 sends them in its `! molt disk` request at the HP's first seed-4
boot, taken from the broker's record of that request. The part is for this
machine only. It is keyed to this identity in the germline (`molt_key`), and
the guest reads its own identity at the request, so the part reaches no
other machine.

**The line above is a marked placeholder until sitting 1.** After it, the
line becomes the identity in the form `cpu <8 hex> pci <vendor>:<device>:<rev>`,
in backticks, and nothing else in this file changes. On the HP the cpu must
be 000306a9 (as i8042's), and the pci triple must not be the LPC bridge's,
8086:1e47:04.

**How readers take this section.** The identity is the first line of the
section that is wholly one backticked span. It is either an identity whose
text matches `cpu [0-9a-f]{8} pci [0-9a-f]{4}:[0-9a-f]{4}:[0-9a-f]{2}` whole,
or exactly the placeholder `pending: the HP's own request at sitting 1`.
Anything else is refused.
- The disk bench reads the placeholder as "no identity yet", and goes on: the
  bench keys nothing.
- `molt.py --grow disk` and `witness.py disk` refuse the placeholder before
  any call is made. Only their mock, canned and stub runs in the gate may name
  an identity instead, the twin's, with `--identity`. A run that would call
  the real backend refuses the placeholder whatever else it is given.
- The twin's identity for the disk slot is `cpu 000306a9 pci 8086:2922:02`
  (the ICH9 AHCI at 00:1f.2).

## Contract

The part is `stage8/PARTS.md`'s, ABI 3, slot `disk`, as that document's
section "Ring 8d: the disk" says: the 96-byte header with `disk` in its slot
field; the three entries `init(svc, port)`, `xfer(op, lba, buf, svc)` and
`health(svc)`; the calling convention; ABI 3's service table, with the
disk's sector count at offset 64 and zero at offset 72; and the eight rules.
Its behaviour is the old driver's exactly:

- `init` brings up the port it is given for the part's own commands: its own command list and FIS area, from its pool, allocated on the first `init` only. It is called at the start of every turn, over a thousand times a shadow boot, and must assume nothing about the port from an earlier turn: the old driver used the port in between. It never resets the controller or the link, and never touches another port;
- `xfer` op 0 reads one sector (READ DMA EXT) into `buf`; op 1 writes `buf` to one sector (WRITE DMA EXT); op 2 flushes the disk's cache (FLUSH CACHE EXT), `lba` and `buf` unused;
- the LBA is 48 bits on the wire. Any `lba` that is not below the sector count at offset 64, compared as an unsigned 64-bit number, answers 1 at once and sends nothing to the disk, for a read and for a write;
- the other failures answer 2 (the port would not stop or start), 3 (timeout) or 4 (device error: `PxIS.TFES` or `PxTFD.ERR`), as the old driver's `ERR:` lines name them;
- after a read that answers 0, `buf` holds the sector's 512 bytes; after a write that answers 0, the sector holds `buf`'s, and nothing else on the disk has changed;
- completion is observed through `PxCI`;
- `health` answers 0 when the last command finished without error, and touches no port register.

## Test load

The commands the bench runs through each driver, in order. The block below
is the load: `load(n)` is what the bench runs on a disk of `n` sectors, and
`model(n, cmds)` is what every driver must give. A command is `(op, lba,
data)`: op 0 reads `lba`, 1 writes the 512 bytes `data` to it, 2 flushes,
with `lba` 0 and `data` None.

**The scratch disks.** Every sector of a scratch disk carries its own number:
qword `i` of sector `L` is `L << 8 | i` (`sector`), so a read of the wrong
sector cannot pass on zeros. The bench runs the load on two disks:
- **the twin's size**, 131,072 sectors (64 MB), every sector written, on AHCI port 1, where the twin's disk sits;
- **the HP's size**, 488,397,168 sectors, on AHCI port 0, where the HP's disk sits. It is a sparse file made by `truncate`, with every sector the load names, and each one's two neighbours, written with its number; the rest is a hole, which no command reads. It is never copied, and it is removed after its boot.

Both disks have GermOS's layout: the notebook at 2048 to 34815 and the home at
34816 to 67583. On the HP's size the load also crosses 2^24 and 2^28 sectors,
so a part that drops the high bits of a 48-bit LBA reads the wrong sector.

**One rule makes the load repeat on one disk:** a sector the load ever writes
is never read before its first write. So every block of a boot, whichever
driver ran before it, sees the same bytes.

**Every LBA on the disk is below 2^32**, because the old driver takes a
32-bit LBA (`stage8/loader.asm`, `ahci_rw`), and both disks are smaller. The
bench's harness answers 1 for any LBA of 2^32 or more before the old driver
sees it. The load's commands at `2^32 + 5`, `2^32 + 6` and `2^63` must answer
1 from the part too: a part that cuts the LBA to 32 bits would read sector 5.

```python
NOTES, HOME, END = 2048, 34816, 67584


def sector(lba):
    """A scratch sector's bytes: qword i is (lba << 8) | i, little-endian."""
    return b"".join(((lba << 8 | i) & ((1 << 64) - 1)).to_bytes(8, "little") for i in range(64))


def load(n):
    """The test load for a disk of n sectors (GermOS's layout, n below 2**32)."""
    mask = (1 << 64) - 1
    state = [2026121005]
    cmds = []

    def rnd():                                   # splitmix64
        state[0] = (state[0] + 0x9E3779B97F4A7C15) & mask
        z = state[0]
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
        return z ^ (z >> 31)

    def rd(lba):
        cmds.append((0, lba, None))

    def wr(lba):
        cmds.append((1, lba, b"".join(rnd().to_bytes(8, "little") for _ in range(64))))

    def fl():
        cmds.append((2, 0, None))

    # 1. The landmarks: the protective record, the table and its end, the
    #    partitions' first and last sectors and the sector after the home, the
    #    middle, the backup table's first sector and the disk's last two; on a
    #    big disk, both sides of 2**24 and 2**28.
    marks = [0, 1, 2, 33, 34, NOTES - 1, NOTES, HOME - 1, HOME, END - 1, END, n // 2, n - 34, n - 33, n - 2, n - 1]
    big = [b for b in (1 << 24, 1 << 28) if b + 2 < n - 40]
    for b in big:
        marks += [b - 1, b]
    for lba in marks:
        rd(lba)
    # 2. Past the end, and past what 32 bits can name: code 1, nothing moves.
    for op, lba in ((0, n), (0, n + 1), (1, n), (0, 0xFFFFFFFF), (0, (1 << 32) + 5), (1, (1 << 32) + 6),
                    (0, 1 << 63)):
        (rd if op == 0 else wr)(lba)
    # 3. The journal: sixteen notes appended, each read back at once, a flush
    #    after every fourth.
    for i in range(16):
        wr(NOTES + 1 + i)
        rd(NOTES + 1 + i)
        if i % 4 == 3:
            fl()
    # 4. The notebook's first 64 sectors, as a sweep chunk reads them.
    for lba in range(NOTES, NOTES + 64):
        rd(lba)
    # 5. The home table, sectors 1 to 8, rewritten and read back, a flush.
    for lba in range(HOME + 1, HOME + 9):
        wr(lba)
        rd(lba)
    fl()
    # 6. Writes far apart, each read back: near the notebook's end, the
    #    home's end, the disk's end below the backup table, and past 2**24
    #    and 2**28 on a big disk.
    for lba in [HOME - 3, END - 3, n - 40, n - 36] + [b + 1 for b in big]:
        wr(lba)
        rd(lba)
    fl()
    # 7. A note overwritten and read back, then read again after a flush.
    wr(NOTES + 1)
    rd(NOTES + 1)
    fl()
    rd(NOTES + 1)
    # 8. Thirty-two reads at random sectors, written or not, and a last flush.
    for _ in range(32):
        rd(rnd() % n)
    fl()
    return cmds


def model(n, cmds):
    """What every driver must give: (codes, reads, final). codes[i] is the
    i-th command's answer; reads[i] the bytes a read answering 0 leaves in
    its buffer, else None; final maps each sector written to its last bytes.
    Every other sector of the disk ends as it began."""
    codes, reads, final = [], [], {}
    for op, lba, data in cmds:
        if op != 2 and lba >= n:
            codes.append(1)
            reads.append(None)
        elif op == 1:
            final[lba] = data
            codes.append(0)
            reads.append(None)
        elif op == 0:
            codes.append(0)
            reads.append(final.get(lba, sector(lba)))
        else:
            codes.append(0)
            reads.append(None)
    return codes, reads, final


def load_bytes(cmds):
    """The commands as bytes: each op as one byte, its lba as 8 bytes
    little-endian, then a write's 512 bytes."""
    return b"".join(bytes([op]) + lba.to_bytes(8, "little") + (data or b"") for op, lba, data in cmds)
```

The load is pinned. The SHA-256 of `load_bytes(load(n))`:

- the twin's size, `n` = 131072: `8cafdb92ff4d7486f3e2cb26afd362278e54d963b5bc489086f53d6ba719e179`
- the HP's size, `n` = 488397168: `06e625a6db627ed5ceff8949e4f503b10cbc15594e2ae94cb9f0edade2fece31`

| Disk | Commands | Reads | Writes | Flushes | Answering 1 |
|---|---|---|---|---|---|
| the twin's size | 186 | 147 | 31 | 8 | 7 |
| the HP's size | 194 | 153 | 33 | 8 | 7 |

## Measures

Under `-icount shift=0,sleep=off` at `-smp 1`, a TCG plugin counts every
instruction the bench's image runs; a `rep` instruction counts once for each
iteration. Marker instructions bracket each call into a driver, and are not
counted.

- **The wait** of a call opens at the first load of `PxCI` after the store to `PxCI` that issues a command, and runs to the first load of `PxCI` that shows every issued command clear (the contract's rule 8). What the driver runs between the issuing store and that first load is work, not wait (the orchestrator's ruling A, 11 December 2026). The rule's one limit, accepted by the same ruling: a part may load `PxCI` once early and then run other work inside the wait, and that work is not judged. A call that issues more than once has the sum of its waits. A call that never sees its command clear in `PxCI` has no wait: all its instructions are work.
- **The work** of a call is every instruction from the call into `xfer` to its return, less its wait, less the cost of the **null harness**: an `xfer` that answers 0 at once, called the same way and measured in the same boot.
- **The generic** is the old driver: `stage8/loader.asm` from `ahci_port_base` to the line before `disk_select`, and `pit_wait`, cut verbatim and assembled inside the bench's harness, which turns its `ERR:` stops into the codes 1 to 4 and answers 1 for an LBA of 2^32 or more. Its `init` is the old driver's port open, and its flush is `ahci_cmd` with FLUSH CACHE EXT, as the seed calls it.

Each driver gets four blocks of the whole load, alternated with the other's,
between two blocks of the null harness: `N G C G C G C G C N`. Each block
calls its driver's `init` once, on a fresh copy of the part in a zeroed
region with a zeroed pool. Every block must give the same work for every
command as every other block of the same driver, and the null harness the
same cost on every call; otherwise the bench has failed and there is no
verdict. The wait is not required to repeat: it does not (ring 8d, item 2).

- **Primary:** the median work per command over the whole load (`median_low`), net of the null harness.
- **Secondary, worst:** the largest work of any command in the load, net of the null harness.
- **Secondary, size:** the part's whole size, `96 + B`. The generic's size is 96 plus the bytes of the old driver's cut as the bench assembles it: 783 bytes from seed 3's loader, 879 in all. The bench measures it at the commit it runs from.
- **Recorded, never judged:** the median and the largest wait of each driver, printed with the verdict (the owner's word M2 of 10 December 2026, amending spec decision 4: the wait does not repeat, and judging it would reward tight polling).

**The differential.** In every block of the part, every command must answer
the code the old driver's blocks answer in the same boot, and every read the
same 512 bytes. After the boot, the disk must hold exactly `model`'s final
state: every written sector its last bytes, and every other sector its own
number (on the HP's size, every hole still zero). A difference fails the
differential, and the generic stays. If the old driver's own blocks differ
from `model`, the bench has failed and there is no verdict.

**Both disks.** The bench boots once on each disk. The part beats only if the
differential holds and the verdict rule says `beats` on both boots.

## Margins

- primary: 5
- worst: 5
- size: 5

Each is a percentage. The part's median must be at least the primary's
margin lower than the generic's. Its worst case and its size must each be no
more than their margin higher.

## Threshold

- boots: 3
- sweeps: 3
- reads: 3
- disagreements: 0
- probation: 3

Shadow on the machine itself, summed over three boots by `PARTS.md`'s rule:
three boots, three whole sweeps and at least three real reads made by both
drivers and found equal, with no disagreement; then three healthy live boots.
The shadow time limit (the part's turns over three times the old driver's,
from the eighth chunk) is a safety rule in `PARTS.md`, not a measure.

## Candidates

- at most: 2
- calls: 2

Two candidates, and two calls to the backend for the whole grow (the owner's
word W5). Each assembly round is one call, so a candidate that does not
assemble on its call is spent. Any failure of a gate or a measure spends one.
The second brief carries the first's failure.

## Verdict rule

```python
def verdict(generic, part, margins):
    """generic and part are {"median": n, "worst": n, "size": n} for one boot;
    margins is {"primary": p, "worst": w, "size": s}, percentages. Returns
    ("beats" or "the generic stays", [one line for each measure])."""
    lines, ok = [], True
    if part["median"] * 100 <= generic["median"] * (100 - margins["primary"]):
        lines.append("primary: median %d against %d, at least %d%% lower: yes"
                     % (part["median"], generic["median"], margins["primary"]))
    else:
        ok = False
        lines.append("primary: median %d against %d, at least %d%% lower: no"
                     % (part["median"], generic["median"], margins["primary"]))
    for name in ("worst", "size"):
        if part[name] * 100 <= generic[name] * (100 + margins[name]):
            lines.append("secondary %s: %d against %d, no more than %d%% higher: yes"
                         % (name, part[name], generic[name], margins[name]))
        else:
            ok = False
            lines.append("secondary %s: %d against %d, no more than %d%% higher: no"
                         % (name, part[name], generic[name], margins[name]))
    return ("beats" if ok else "the generic stays"), lines


def verdict_both(boots, margins):
    """boots is [(disk name, generic, part)], one for each disk. "beats" only
    when every boot's verdict is "beats"."""
    lines, ok = [], True
    for name, generic, part in boots:
        word, each = verdict(generic, part, margins)
        lines += ["%s: %s" % (name, line) for line in each]
        ok = ok and word == "beats"
    return ("beats" if ok else "the generic stays"), lines
```
