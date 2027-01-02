#!/usr/bin/env python3
"""stage9/checkseed.py - ring 9b's seed gate (stage9/plan-9b.md, item 5), written from stage9/HANDS.md alone.

    python3 stage9/checkseed.py offline
    python3 stage9/checkseed.py twin [--seed 5|6] [--efi FILE] [--jobs N] [--only NAME,...]
    python3 stage9/checkseed.py all  [the same options]                  (all by default)

It guards the writes to the disk: the seed's `seed` orders (HANDS.md 5.4, 7), the chooser (8) and the road
between them (8.4; the plan's section 3).

offline, no QEMU: this checker's own model of the chooser (HANDS.md 8.2), written from the document, against
every chooser example of HANDS.md 10 as the document prints it, and held against stage9/hands.py's model on
those and on thousands of drawn states; the record, the place header, the handoff and seed begin's place
against the document's examples; 8.4's table walked by the model; every judge the twin uses fed a right
transcript, disk or order of writes that must pass and wrong ones that must fail; the bad seeds' fixture
assembled; test-seeds.md naming every test seed; the chooser's four builds (item 6).

twin, with OVMF in QEMU: disks laid out as the HP's (ring 9a's tables, the notes, the home store, the boot
partition at LBA 69,632), each boot with a copy of OVMF's flash of its own under its folder, so that the
firmware writes no NvVars file to the boot partition (the -bios firmware does, on every boot). QEMU's trace is
on: every DMA and PIO transfer with its sector, every ATA command (the flush, 0xEA or 0xE7), every byte
written to COM1's transmitter, every write to the TCO's registers and its expiries, and a monitor command of
the checker's own as a marker, so that the order of the writes, the flush and the answers is read from one
stream. After every case the whole disk file is compared, sector by sector, with what it was plus exactly
the writes the case may make; only the notes store may gain notes after its last one (ring 8's journal).

The chooser is built from stage9/chooser.asm with nasm -f bin and, for test builds, -D SHOW_FLUSH, -D
PLANT_NOTE or -D PLANT_FAULTS (test-seeds.md, "The chooser's test builds"). Until item 6 every boot that needs
it is red, each case saying so; the boots of the seed's side alone start the seed through the handoff
stand-in stage9/fixtures/standin9b.bin, as the hands gate does.

Every case prints one line: "case <boot>/<name>: ok" or "case <boot>/<name>: FAIL [item N] - waited for
<what>; came <what>[; <more>]", N being the item whose work turns it (6, the chooser; 7, the seed's side;
6+7, both). The last line is "checkseed: PASS (<n> checks)" or "checkseed: FAIL (<k> of <n>)"; a run of
offline or twin alone, or with --only, says "checkseed: PARTIAL (...)" and ends with 1. --only takes boot
names or the groups @chooser, @seed, @both; an unknown one ends with 2 and runs nothing. Every QEMU runs in a
process group of its own and ends with the run, Ctrl-C included. No port is opened, no model is called;
images, traces and logs only, under stage9/out/checkseed/.
"""

import concurrent.futures
import hashlib
import os
import random
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "checkseed")
sys.path.insert(0, HERE)
import checkhands as ch  # noqa: E402  - the hands gate: the codec, the forms, the disk's layout, the twin's wires
import hands  # noqa: E402  - the reference: its chooser model is held against this checker's, offline only
import checknotes  # noqa: E402  - NOTEBOOK.md's records and parser (on the path through checkhands)
import checkplans  # noqa: E402  - HOME.md's layout
import bootdisk  # noqa: E402  - ring 9a's table of GermOS's disk with the boot partition

DOC = os.path.join(HERE, "HANDS.md")
SEEDS_DOC = os.path.join(HERE, "test-seeds.md")
CHOOSER_SRC = os.path.join(HERE, "chooser.asm")
BADSEED_SRC = os.path.join(HERE, "fixtures", "badseed9b.asm")
BADSEEDS = ("hang1", "hang6", "fault", "range")
OVMF = ch.OVMF
DEFAULT_EFI = ch.DEFAULT_EFI
ECHO_APP = ch.ECHO_APP
LIVE_PART = ch.LIVE_PART

SECTOR = 512
Z = bytes(SECTOR)
ESP_FIRST, ESP_SECTORS, RESERVED = ch.ESP_FIRST, ch.ESP_SECTORS, ch.RESERVED
N_DISK = ch.N_DISK
NOTES_FIRST, HOME_FIRST, STORE_SECTORS = ch.NOTES_FIRST, ch.HOME_FIRST, ch.PART_SECTORS
RECORD_AT = (1024, 1032)
PLACE_AT = {1: 2048, 2: 4096, 3: 6144}
CAPACITY = 2047 * SECTOR                     # 1,048,064 bytes
WRITABLE = {1024, 1032} | set(range(2048, 8192))
NAMES = {0: "file", 1: "a", 2: "b", 3: "c"}
PLACE_OF = {v: k for k, v in NAMES.items()}
STATES = {0: "settled", 1: "try", 2: "trying", 3: "failed"}
STATE_OF = {v: k for k, v in STATES.items()}
WHY_CODE = {"good": 1, "record": 2, "check": 3, "try": 4, "tryfail": 5, "note": 6, "load": 7, "trying": 8, "own": 9}
UNREAD, FLAKY, NOWRITE = "unread", "flaky", "nowrite"      # a planted fault; PLANT_FAULTS' kinds 1, 2, 3
FAULT_KIND = {UNREAD: 1, FLAKY: 2, NOWRITE: 3}
PAST = "past"                                # PLANT_NOTE's write, one sector past the partition's end
TCO_TMR, TCO_RLD, TCO1_STS, TCO2_STS, TCO1_CNT = 0x12, 0x00, 0x04, 0x06, 0x08
ARM_VALUE = 100                              # HANDS.md 8.5: the chooser's TCO_TMR
RESET_100 = (105.0, 140.0)                   # 2 x 100 x 0.6 s = 120 s in the twin (8.5): try line to the next line
RESET_25 = (25.0, 45.0)                      # the seed's tco_arm at 25: 30 s
RESET_FAULT = (0.0, 10.0)                    # a triple fault resets at once
KEEP_S = 300.0                               # 5.4: the five minutes after the ready line
BUSY_S = 5.0                                 # HANDS.md 4: the owner's 5,000 ms
FIVE_EARLY, FIVE_LATE = 1.5, 4.0             # the gate's slack: the guest's clock, and the first turn after
QUIET_S = ch.QUIET_S                         # ruling 47: 6.0 s after the owner's last byte
BOOT_S = 120.0                               # from a start to its ready line
QEMU_S = 1500                                # the outer timeout of one QEMU
ANSWER_S = 20.0
NONE_S = 20.0                                # 'start none': the firmware's failed start, or this long with no seed
GENERIC = ch.BASE_NOTES + ch.GENERIC         # a boot with orders (PARTS.md), no part
LIVE_NOTES = ch.BASE_NOTES + ch.i8042_history()
HANDS_OFF = GENERIC + ["hands: on", "hands: off"]
READY = ch.READY
TRACE_EVENTS = ("ide_dma_cb", "ide_sector_read", "ide_sector_write", "execute_ncq_command_read",
                "execute_ncq_command_write", "ide_bus_exec_cmd", "serial_write", "tco_io_write", "tco_timer_expired",
                "handle_hmp_command")
FLUSH_CMDS = (0xEA, 0xE7)
LINE_RX = re.compile(rb"chooser: start (file|a|b|c|none) try (yes|no) seq (-|[0-9a-f]{8}) why ([a-z]+)\r\n")
FLUSH_LINE_RX = re.compile(rb"chooser: flush ([0-9a-f]{16})\r\n")
FAILED_START_RX = re.compile(rb"BdsDxe: fail")       # its words may come garbled after a loader set COM1 up
FAULTS_MARK = b"GERMPLNT"
FAULTS_MAX = 8

# ============================================================ the disk's structures =
# Written from HANDS.md 7 and 8.7; hands.py's are held against these offline, never used to judge.


def crc32(b):
    return zlib.crc32(b) & 0xFFFFFFFF


def rec_pack(seq, good, state, tp=0, tl=0, sha=bytes(32)):
    body = b"GERMSEED" + struct.pack("<6I", 1, seq, good, state, tp, tl) + sha.ljust(32, b"\0") + bytes(444)
    return body + struct.pack("<I", crc32(body))


def rec_read(s):
    """7.2: a copy's fields, or None when it is not valid."""
    if s is None or len(s) != SECTOR or s[:8] != b"GERMSEED" or any(s[64:508]):
        return None
    if struct.unpack_from("<I", s, 508)[0] != crc32(s[:508]):
        return None
    ver, seq, good, state, tp, tl = struct.unpack_from("<6I", s, 8)
    sha = s[32:64]
    if ver != 1 or seq == 0 or good > 3 or state > 3:
        return None
    if state == 0:
        if tp or tl or any(sha):
            return None
    elif not (1 <= tp <= 3 and tp != good and 1 <= tl <= CAPACITY):
        return None
    return {"seq": seq, "good": good, "state": state, "tp": tp, "tl": tl, "sha": sha}


def rec_again(r):
    return rec_pack(r["seq"], r["good"], r["state"], r["tp"], r["tl"], r["sha"])


def hdr_pack(place, data, length=None):
    length = len(data) if length is None else length
    body = b"GERMPLAC" + struct.pack("<III", 1, place, length) + bytes(12) + hashlib.sha256(data).digest() + bytes(444)
    return body + struct.pack("<I", crc32(body))


def hdr_read(s, place):
    """7.3: a header's length and SHA-256, or None when it is not valid."""
    if s is None or len(s) != SECTOR or s[:8] != b"GERMPLAC" or any(s[20:32]) or any(s[64:508]):
        return None
    if struct.unpack_from("<I", s, 508)[0] != crc32(s[:508]):
        return None
    ver, p, length = struct.unpack_from("<III", s, 8)
    if ver != 1 or p != place or not 1 <= length <= CAPACITY:
        return None
    return {"length": length, "sha": s[32:64]}


def hand_pack(first, sectors, started, try_, seq, why, sha8):
    body = b"GERMHAND" + struct.pack("<IIQQIIII", 1, 64, first, sectors, started, 1 if try_ else 0, seq, why) + sha8 \
        + bytes(4)
    return body + struct.pack("<I", crc32(body))


def sectors_of(length):
    return (length + SECTOR - 1) // SECTOR


def place_sectors(place, data, last_fill=0, length=None):
    """A place as 7.3 lays it out: its header, then the seed's sectors, the last one filled after the length."""
    out = {PLACE_AT[place]: hdr_pack(place, data, length)}
    for i in range(0, len(data), SECTOR):
        out[PLACE_AT[place] + 1 + i // SECTOR] = data[i:i + SECTOR].ljust(SECTOR, bytes([last_fill]))
    return out


def begin_place(good, started):
    """5.4: the first of a, b, c that is neither the record's good place nor the place this seed started from."""
    return next(p for p in (1, 2, 3) if p not in (good, started))

# ============================================================ the chooser's model =
# HANDS.md 8.2, written here from the document. disk: {partition sector: 512 bytes}, absent ones zero.


def kinds(faults, s):
    k = faults.get(s, ())
    return set(k) if isinstance(k, (tuple, set, frozenset)) else {k}


def model_chooser(disk, faults=None, refuse=(), file_state="ok", sector0=True, note=None):
    """The chooser on disk. faults: {partition sector: a kind or a tuple of kinds} (UNREAD: every read of it
    fails until a write of it lands; FLAKY: its first read fails; NOWRITE: every write of it fails); refuse:
    places whose seed the firmware's LoadImage refuses; file_state: 'ok', 'missing' (SEED.EFI cannot be read,
    or is not 1 to 1,048,064 bytes) or 'refused' (its load refused); sector0: 7.1's check passes; note: None,
    'lost' (the `trying` write says success and does not land) or PAST (it goes past the partition and fails).
    Returns {line, what, try, why, seq, attempted, landed, final, evidence, armed, halt_after_arm, held}."""
    faults = faults or {}
    d = dict(disk)
    unread = {s for s in faults if UNREAD in kinds(faults, s)}
    flaky = {s for s in faults if FLAKY in kinds(faults, s)}
    nowrite = {s for s in faults if NOWRITE in kinds(faults, s)}
    st = {"held": False, "evidence": False, "armed": False, "halt_after_arm": False, "read": False}
    attempted, landed, bad = [], [], set()

    def write(s, data, lost=False):
        attempted.append(s)
        if s == PAST or s in nowrite:
            return False
        if lost:
            return True                                   # it says success; nothing lands
        d[s] = data
        landed.append(s)
        unread.discard(s)
        return True

    def copy(i):
        s = RECORD_AT[i]
        return None if s in bad else rec_read(d.get(s, Z))

    def newest():
        c0, c1 = copy(0), copy(1)
        if c0 and (not c1 or c0["seq"] >= c1["seq"]):
            return 0, c0
        if c1:
            return 1, c1
        return None, None

    def out(what, try_, why):
        r = newest()[1] if st["read"] else None
        seq = "%08x" % r["seq"] if r else "-"
        return {"line": "chooser: start %s try %s seq %s why %s" % (what, "yes" if try_ else "no", seq, why),
                "what": what, "try": try_, "why": why, "seq": r["seq"] if r else None, "attempted": attempted,
                "landed": landed, "final": d, "evidence": st["evidence"], "armed": st["armed"],
                "halt_after_arm": st["halt_after_arm"], "held": st["held"]}

    def whole(p):
        h = hdr_read(d.get(PLACE_AT[p], Z), p)
        if h is None:
            return None
        span = range(PLACE_AT[p], PLACE_AT[p] + 1 + sectors_of(h["length"]))
        if any(s in unread for s in span):
            return None
        data = b"".join(d.get(s, Z) for s in span[1:])[:h["length"]]
        return data if hashlib.sha256(data).digest() == h["sha"] else None

    def the_file(why):
        return out("none", False, "own") if file_state != "ok" else out("file", False, why)

    def good(r, why):
        g = r["good"]
        if g == 0:
            return the_file(why)
        if whole(g) is None:
            return the_file("check")
        if g in refuse:
            return the_file("load")
        return out(NAMES[g], False, why)

    def rec_write(r, state, mode=None):
        i, cur = newest()
        new = rec_pack((cur["seq"] + 1) & 0xFFFFFFFF, r["good"], state, r["tp"], r["tl"], r["sha"])
        if mode == PAST:
            return new, write(PAST, new)
        return new, write(RECORD_AT[1 if i == 0 else 0], new, lost=(mode == "lost"))

    def fail(r):
        if not st["held"]:
            rec_write(r, 3)
            write(PLACE_AT[r["tp"]], Z)

    if not sector0:                                       # rule 1
        return the_file("own")
    st["read"] = True
    for s in RECORD_AT:                                   # rule 2: a copy that fails is read once more, at once
        first_fails = s in unread or s in flaky
        flaky.discard(s)
        if first_fails and s in unread:
            bad.add(s)
    for s in sorted(bad):
        if st["held"]:
            break                                         # held: it writes nothing more
        if write(s, Z) and s not in unread and d.get(s, Z) == Z:
            bad.discard(s)
        else:
            st["held"] = True
    _, r = newest()
    if r is None:
        return the_file("record")
    if r["state"] in (0, 3):                              # rule 3
        return good(r, "good")
    if r["state"] == 2:                                   # rule 4
        st["evidence"] = True
        fail(r)
        return good(r, "trying")
    data = whole(r["tp"])                                 # rule 5
    if data is None or len(data) != r["tl"] or hashlib.sha256(data).digest() != r["sha"]:
        fail(r)
        return good(r, "tryfail")
    if st["held"]:                                        # rule 6
        return good(r, "note")
    written, ok = rec_write(r, 2, note)
    back = newest()[1]
    if not ok or back is None or rec_again(back) != written:
        return good(r, "note")
    st["armed"] = True                                    # rule 7
    if r["tp"] in refuse:
        st["halt_after_arm"] = True
        fail(r)
        return good(r, "load")
    return out(NAMES[r["tp"]], True, "try")               # rule 8


def model_text(m):
    """A model's result in HANDS.md 10's words."""
    return "%s; writes %s%s%s" % (m["line"], " ".join(str(w) for w in m["attempted"]) or "none",
                                  "; evidence cleared" if m["evidence"] else "",
                                  "; held: no partition" if m["held"] else "")


def parse_words(words, seed=b"the seed in its place", other=b"another seed", junk=None):
    """HANDS.md 10's words for a chooser case, read here afresh: the disk, the faults, the places refused and
    the model's keywords. With junk given (the twin), a place named by refuse= holds junk, a seed the firmware
    really refuses, and a record whose try place is refused names the junk."""
    disk, faults, refuse, kw = {}, {}, set(), {"file_state": "ok", "sector0": True, "note": None}
    toks = [t.split("=", 1) for t in words.split()]
    refused = {PLACE_OF[v] for k, v in toks if k == "refuse"}
    content = {p: (junk if junk is not None and p in refused else seed) for p in (1, 2, 3)}
    for k, v in toks:
        if k in ("r0", "r1"):
            if v == "-":
                continue
            f = v.split(":")
            at = RECORD_AT[0 if k == "r0" else 1]
            seq = int(f[0].rstrip("x?!"))
            tp = PLACE_OF[f[3]] if len(f) > 3 else 0
            named = content[tp] if tp else b""
            rec = rec_pack(seq, PLACE_OF[f[1]], STATE_OF[f[2]], tp, len(named),
                           hashlib.sha256(named).digest() if tp else bytes(32))
            if "x" in f[0]:
                rec = rec[:508] + bytes(4)
            if "?" in f[0]:
                faults[at] = (UNREAD,)
            if "!" in f[0]:
                faults[at] = (FLAKY,)
            disk[at] = rec
        elif k == "place":
            name, _, kind = v.partition(":")
            p = PLACE_OF[name]
            disk.update(place_sectors(p, other if kind == "other" else content[p]))
        elif k == "read":
            faults[PLACE_AT[PLACE_OF[v]] + 1] = (UNREAD,)
        elif k == "refuse":
            refuse.add(PLACE_OF[v])
        elif k == "note":
            kw["note"] = "lost"
        elif k == "zero":
            for s in RECORD_AT:
                if UNREAD in kinds(faults, s):
                    faults[s] = (UNREAD, NOWRITE)
        elif k == "file":
            kw["file_state"] = "missing"
        elif k == "sector0":
            kw["sector0"] = False
        else:
            raise ValueError("a word HANDS.md 10 does not have: %s" % k)
    return disk, faults, refuse, kw


def doc_chooser_examples():
    """HANDS.md 10's chooser rows as the document prints them: (words, text)."""
    text = open(DOC, encoding="utf-8").read()
    m = re.search(r"```examples\n(.*?)\n```", text, re.S)
    rows = [[f.strip() for f in ln.split(" | ")] for ln in m.group(1).split("\n") if ln.strip()] if m else []
    return rows, [(r[1], r[2]) for r in rows if r[0] == "chooser"]

# ============================================================ judges =========
# Each takes evidence and what HANDS.md wants, and returns a list of problems. The twin and the offline part
# call the same functions.


def judge_line(serial, k, want):
    """8.3: the k-th chooser line on COM1 (1 first) is want, exactly, and it is one line."""
    lines = LINE_RX.findall(serial)
    got = [m for m in re.finditer(rb"chooser: start [^\r\n]*\r\n", serial)]
    if len(got) < k:
        return ["no chooser line number %d (%d came)" % (k, len(got))]
    line = got[k - 1].group(0).rstrip(b"\r\n").decode("latin-1")
    if line != want:
        return ["the chooser said %r, not %r" % (line, want)]
    if len(lines) < k:
        return ["the chooser's line is not 8.3's form"]
    return []


def judge_flush_line(serial, k):
    """8.3, a test build with -D SHOW_FLUSH: one 'chooser: flush S' before the k-th start line, S 0 or
    EFI_UNSUPPORTED."""
    starts = [m.start() for m in re.finditer(rb"chooser: start ", serial)]
    if len(starts) < k:
        return ["no start line number %d" % k]
    lo = starts[k - 2] if k >= 2 else 0
    seg = serial[lo:starts[k - 1]]
    fl = FLUSH_LINE_RX.findall(seg)
    if len(fl) != 1:
        return ["%d 'chooser: flush' lines before the try's start, not one" % len(fl)]
    if fl[0] not in (b"0" * 16, b"8000000000000003"):
        return ["FlushBlocks answered %s, neither success nor EFI_UNSUPPORTED" % fl[0].decode()]
    return []


def region(lba):
    """The place a sector of the twin's disk belongs to, in words."""
    p = lba - ESP_FIRST
    if 0 <= p < ESP_SECTORS:
        if p in RECORD_AT:
            return "record copy %d (partition sector %d)" % (RECORD_AT.index(p), p)
        for pl, at in PLACE_AT.items():
            if at == p:
                return "place %s's header (partition sector %d)" % (NAMES[pl], p)
            if at < p < at + 2048:
                return "place %s's seed sector %d (partition sector %d)" % (NAMES[pl], p - at - 1, p)
        if p >= RESERVED or p in (0, 1, 6, 7):
            return "the boot partition's file system, where the file lies (partition sector %d)" % p
        return "a reserved sector outside 7.5's list (partition sector %d)" % p
    if NOTES_FIRST <= lba < NOTES_FIRST + STORE_SECTORS:
        return "the notes store (LBA %d)" % lba
    if HOME_FIRST <= lba < HOME_FIRST + STORE_SECTORS:
        return "the home store (LBA %d)" % lba
    return "LBA %d outside every store (the tables, ring 9a's copy or free space)" % lba


def in_notes(lba):
    return NOTES_FIRST <= lba < NOTES_FIRST + STORE_SECTORS


def part_writes(events):
    """The boot partition's sectors written in events, in order, one entry a sector; and every other write
    but the notes store's, as (LBA, count)."""
    inside, outside = [], []
    for e in events:
        if e[1] != "W":
            continue
        lba, n = e[2], e[3]
        for s in range(lba, lba + n):
            if ESP_FIRST <= s < ESP_FIRST + ESP_SECTORS:
                inside.append(s - ESP_FIRST)
            elif not in_notes(s):
                outside.append(s)
    return inside, outside


def judge_writes(events, want, guard=None):
    """The plan's section 3 and HANDS.md 7.5, 8.4: the boot partition's writes in events are want, in that
    order, and nothing is written outside it but the notes store. guard: {name: partition sectors} that must
    never be written (the good place, the newest copy, the file)."""
    inside, outside = part_writes(events)
    p = []
    for lba in sorted(set(outside))[:3]:
        p.append("a write at %s" % region(lba))
    bad = [s for s in inside if s not in WRITABLE]
    for s in sorted(set(bad))[:3]:
        p.append("a write at %s" % region(ESP_FIRST + s))
    for name, secs in (guard or {}).items():
        hit = sorted(set(inside) & set(secs))
        if hit:
            p.append("%s written (partition sector %d)" % (name, hit[0]))
    if inside != list(want):
        short = lambda xs: " ".join(str(x) for x in xs[:8]) + (" ... (%d)" % len(xs) if len(xs) > 8 else "") or "none"
        p.append("the boot partition's writes were %s, not %s" % (short(inside), short(list(want))))
    return p


def judge_no_io(events, sectors):
    """5.4: 'with nothing read or written': no transfer touches the given partition sectors."""
    hit = []
    for e in events:
        if e[1] in ("W", "R"):
            for s in range(e[2], e[2] + e[3]):
                if s - ESP_FIRST in sectors:
                    hit.append((e[1], s - ESP_FIRST))
    return ["%s of partition sector %d" % ("a write" if k == "W" else "a read", s) for k, s in hit[:2]]


def judge_no_copy_read(events, first=ESP_FIRST):
    """7.6, ruling 36: no record copy (of the partition at first) is read through disk_gate in events."""
    return ["record copy %d (LBA %d) read after the ready line" % (RECORD_AT.index(s - first), s)
            for e in events if e[1] == "R" for s in range(e[2], e[2] + e[3]) if s - first in RECORD_AT][:1]


def stream_pos(events, needle, start=0):
    """The index of the event that completes needle in the bytes written to COM1's transmitter, from start."""
    buf = bytearray()
    for i in range(start, len(events)):
        if events[i][1] == "S":
            buf.append(events[i][2])
            if buf.endswith(needle):
                return i
    return None


def judge_flush(events, target, answer):
    """5.4, the keep: the record written at target, then the disk's cache flushed (0xEA or 0xE7), then the
    answer's bytes on COM1; nothing written in between."""
    w = next((i for i, e in enumerate(events) if e[1] == "W" and e[2] <= ESP_FIRST + target < e[2] + e[3]), None)
    if w is None:
        return ["no write of the record at partition sector %d" % target]
    f = next((i for i in range(w + 1, len(events)) if events[i][1] == "C" and events[i][2] in FLUSH_CMDS), None)
    a = stream_pos(events, answer, w)
    if a is None:
        return ["the answer %r never went out after the write" % answer.decode()]
    if f is None or f > a:
        return ["no flush of the disk's cache between the record's write and %r" % answer.decode()]
    later = [e for e in events[f + 1:a] if e[1] == "W"]
    if later:
        return ["a write at %s after the flush, before the answer" % region(later[0][2])]
    return []


def tco_writes(events):
    return [(e[2], e[3]) for e in events if e[1] == "T"]


def judge_tco(writes, armed, evidence, halt_after_arm):
    """8.2 and 8.5, the chooser's TCO writes before its line: armed with 100 for a try (rule 7), the evidence
    cleared then halted for `trying` (rule 4), a halt after a refused load, and none at all otherwise."""
    p = []
    tmr = [v for a, v in writes if a == TCO_TMR]
    if armed:
        if tmr != [ARM_VALUE]:
            p.append("TCO_TMR written %r, not once with 100" % tmr)
        i = next((k for k, (a, v) in enumerate(writes) if a == TCO_TMR), None)
        rest = writes[i + 1:] if i is not None else []
        if (TCO_RLD, 1) not in rest:
            p.append("no reload after TCO_TMR")
        cnt = [v for a, v in rest if a == TCO1_CNT]
        if not cnt or not any(v & 0x800 == 0 for v in cnt):
            p.append("the timer never unhalted (TCO1_CNT bit 11 cleared)")
        if halt_after_arm and not (cnt and cnt[-1] & 0x800):
            p.append("not halted again after the refused load")
    elif tmr:
        p.append("TCO_TMR written %r on a start that is not a try" % tmr)
    if evidence:
        seq = [(a, v) for a, v in writes if a in (TCO1_STS, TCO2_STS, TCO1_CNT)]
        want = [(TCO2_STS, 2), (TCO2_STS, 4), (TCO1_STS, 8)]
        i = next((k for k in range(len(seq)) if seq[k:k + 3] == want), None)
        if i is None:
            p.append("the evidence not cleared as 8.5 says (0x0002, 0x0004 to TCO2_STS, 0x0008 to TCO1_STS): %r" % seq)
        elif not any(a == TCO1_CNT and v & 0x800 for a, v in seq[i + 3:]):
            p.append("the evidence cleared but the timer not halted after it")
    if not armed and not evidence and writes:
        p.append("the chooser wrote the TCO (%r) on a start that neither tries nor finds `trying`" % writes[:3])
    return p


def judge_reset(t_from, t_to, window):
    """8.5: the next start came within window seconds of the try's line."""
    if t_to is None:
        return ["no next start within %.0f s" % window[1]]
    d = t_to - t_from
    if not window[0] <= d <= window[1]:
        return ["the next start came %.1f s after the try's line, not within %.0f to %.0f s" % (d, window[0], window[1])]
    return []


def judge_five(t_ready, t_notkept, holds=(), last_human=None):
    """5.4, the five minutes: 'seed: not kept' not before 300 s after the ready line, never while the owner's
    line holds text (holds: (from, to) spans of it, in seconds after the ready line), not within 5 s of the
    owner's last byte, and at the first turn after all of these allow it."""
    if t_notkept is None:
        return ["no 'seed: not kept'"]
    t = t_notkept - t_ready
    p = []
    if t < KEEP_S - FIVE_EARLY:
        p.append("'seed: not kept' %.1f s after the ready line, before 300 s" % t)
    allowed = KEEP_S
    for a, b in holds:
        if a <= t <= b:
            p.append("'seed: not kept' at %.1f s while the owner's line held text (%.0f to %.0f s)" % (t, a, b))
        if a <= KEEP_S <= b or a <= allowed <= b:
            allowed = max(allowed, b)
    if last_human is not None:
        lh = last_human - t_ready
        if t < lh + BUSY_S - 0.5:
            p.append("'seed: not kept' %.1f s after the owner's last byte, within 5 s" % (t - lh))
        allowed = max(allowed, lh + BUSY_S)
    if t > allowed + FIVE_LATE:
        p.append("'seed: not kept' at %.1f s, not at the first turn after %.1f s" % (t, allowed))
    return p


def judge_same_bytes(first, again):
    """5.4: a `seed end` on an ended upload gets the answer its `seed end` gave, byte for byte."""
    if first is None:
        return ["no first answer"]
    return [] if again == first else ["the second answer %r, not the first %r" % (again, first)]


def judge_evidence_seed(serial):
    """8.5: the good seed's parts not blamed: no recovery by the watchdog after a try the chooser gave up."""
    return ["the seed blamed its part: %s" % m.decode() for m in re.findall(rb"S8: recovery [^\r\n]*", serial)][:1]

# ------------------------------------------------------------------ the disk file

def data_ranges(path):
    """The file's data extents (SEEK_DATA / SEEK_HOLE), as (start, end) byte offsets."""
    out = []
    fd = os.open(path, os.O_RDONLY)
    try:
        size = os.fstat(fd).st_size
        off = 0
        while off < size:
            try:
                d = os.lseek(fd, off, os.SEEK_DATA)
            except OSError:
                break
            h = os.lseek(fd, d, os.SEEK_HOLE)
            out.append((d, h))
            off = h
    finally:
        os.close(fd)
    return out


def merged(ranges, size):
    rs = sorted((a - a % (1 << 20), min(size, b + (-b) % (1 << 20))) for a, b in ranges)
    out = []
    for a, b in rs:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def notebook(data):
    """The notes store's records, parsed as NOTEBOOK.md says (checknotes)."""
    try:
        return checknotes.parse_notebook(data)
    except Exception:   # noqa: BLE001
        return None


def judge_disk(actual, base, overlay):
    """After every case: the whole disk file actual, sector by sector, is base with overlay's sectors
    ({LBA: 512 bytes}) laid over it, but the notes store, which may only gain notes after its last one."""
    p, notes_changed = [], []
    size = os.path.getsize(base)
    if os.path.getsize(actual) != size:
        return ["the disk file's size changed"]
    spans = merged(data_ranges(actual) + data_ranges(base), size)
    with open(actual, "rb") as fa, open(base, "rb") as fb:
        for a, b in spans:
            fa.seek(a)
            fb.seek(a)
            pos = a
            while pos < b:
                n = min(1 << 20, b - pos)
                x, y = fa.read(n), fb.read(n)
                first = pos // SECTOR
                ov = [s for s in range(first, first + n // SECTOR) if s in overlay]
                if x != y or ov:
                    for i in range(0, n, SECTOR):
                        lba = first + i // SECTOR
                        want = overlay.get(lba, y[i:i + SECTOR])
                        if x[i:i + SECTOR] != want:
                            (notes_changed if in_notes(lba) else p).append(lba)
                pos += n
        for lba in sorted(overlay):          # an expected write that never landed in a hole
            if not any(a <= lba * SECTOR < b for a, b in spans):
                fa.seek(lba * SECTOR)
                if fa.read(SECTOR) != overlay[lba]:
                    p.append(lba)
        problems = ["%s differs from what it was%s" % (region(lba), " and from the write it may have"
                                                     if lba in overlay else "") for lba in sorted(set(p))[:4]]
        if len(set(p)) > 4:
            problems.append("(%d sectors in all)" % len(set(p)))
        if notes_changed:
            fb.seek(NOTES_FIRST * SECTOR)
            fa.seek(NOTES_FIRST * SECTOR)
            before, after = notebook(fb.read(STORE_SECTORS * SECTOR)), notebook(fa.read(STORE_SECTORS * SECTOR))
            if before is None or after is None or after[:len(before)] != before:
                problems.append("the notes store changed other than by notes added after its last")
            elif min(notes_changed) <= NOTES_FIRST + len(before):
                problems.append("a sector of the notes store at or before its last note changed (LBA %d)" % min(notes_changed))
    return problems

# ============================================================ building =======


def nasm(src, out, defines=()):
    cmd = ["nasm", "-f", "bin", "-i", HERE + "/"] + ["-D" + d for d in defines] + [src, "-o", out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout).strip()[-300:]


def pe_facts(data):
    """A PE32+ image's header facts: machine, characteristics, magic, subsystem, image base and size, and the
    base relocation directory's size (HANDS.md 8.1, 8.6)."""
    if len(data) < 0x40 or data[:2] != b"MZ":
        return None
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe:pe + 4] != b"PE\0\0":
        return None
    machine, chars = struct.unpack_from("<H", data, pe + 4)[0], struct.unpack_from("<H", data, pe + 22)[0]
    opt = pe + 24
    magic = struct.unpack_from("<H", data, opt)[0]
    if magic != 0x20B:
        return {"magic": magic}
    base, size = struct.unpack_from("<Q", data, opt + 24)[0], struct.unpack_from("<I", data, opt + 56)[0]
    subsystem = struct.unpack_from("<H", data, opt + 68)[0]
    nrva = struct.unpack_from("<I", data, opt + 108)[0]
    reloc = struct.unpack_from("<II", data, opt + 112 + 5 * 8) if nrva > 5 else (0, 0)
    return {"magic": magic, "machine": machine, "chars": chars, "base": base, "size": size, "subsystem": subsystem,
            "reloc_size": reloc[1]}


def judge_chooser_builds(builds):
    """8.1, 8.3 and test-seeds.md: the chooser's release build and its three test builds."""
    p = []
    rel = builds.get("release")
    f = pe_facts(rel) if rel else None
    if not f or f.get("magic") != 0x20B:
        return ["the release build is not a PE32+ image"]
    if f["machine"] != 0x8664 or f["subsystem"] != 10:
        p.append("machine %04x subsystem %d, not x86-64 and 10" % (f["machine"], f["subsystem"]))
    if f["chars"] & 1:
        p.append("marked relocations-stripped: the firmware could not move it (8.1)")
    if not f["reloc_size"]:
        p.append("no base relocation directory: 8.1 says it carries relocations")
    if b"chooser: flush" in rel:
        p.append("the release build carries SHOW_FLUSH's line")
    if FAULTS_MARK in rel:
        p.append("the release build carries PLANT_FAULTS' table")
    if b"chooser: flush" not in builds.get("flush", b""):
        p.append("-D SHOW_FLUSH carries no 'chooser: flush' line")
    if builds.get("faults", b"").count(FAULTS_MARK) != 1:
        p.append("-D PLANT_FAULTS carries its marker %d times, not once" % builds.get("faults", b"").count(FAULTS_MARK))
    if not builds.get("note") or builds["note"] == rel:
        p.append("-D PLANT_NOTE builds nothing different from the release")
    return p


def faults_copy(data, faults):
    """A copy of the PLANT_FAULTS build with its table: the marker, u32 count, u32 0, then FAULTS_MAX pairs of
    u32 partition sector and u32 kind (1 unreadable, 2 its first read fails, 3 unwritable)."""
    pairs = [(s, FAULT_KIND[k]) for s in sorted(faults) for k in sorted(kinds(faults, s))]
    if len(pairs) > FAULTS_MAX:
        raise ValueError("more faults than the table holds")
    at = data.find(FAULTS_MARK)
    buf = bytearray(data)
    struct.pack_into("<II", buf, at + 8, len(pairs), 0)
    for i in range(FAULTS_MAX):
        s, k = pairs[i] if i < len(pairs) else (0, 0)
        struct.pack_into("<II", buf, at + 16 + 8 * i, s, k)
    return bytes(buf)


def mtools_env():
    return dict(os.environ, SOURCE_DATE_EPOCH="1767225600", TZ="UTC", MTOOLS_SKIP_CHECK="1")


def build_esp9(path, boot, seed_file, bootmgfw=True):
    """HANDS.md 7.4's first image with the given loader at \\EFI\\BOOT\\BOOTX64.EFI (and the chooser also at
    \\EFI\\Microsoft\\Boot\\bootmgfw.efi), SEED.EFI (or none), record copy 0 seq 1, good the file, settled;
    copy 1 and the places zero."""
    if os.path.exists(path):
        os.remove(path)
    with open(path, "wb") as fh:
        fh.truncate(ESP_SECTORS * SECTOR)
    work = os.path.dirname(path)
    cmds = [["mformat", "-i", path, "-F", "-T", str(ESP_SECTORS), "-H", str(ESP_FIRST), "-R", str(RESERVED),
             "-N", "474d3942", "-v", "GERMOS", "::"],
            ["mmd", "-i", path, "::/EFI", "::/EFI/BOOT", "::/EFI/GermOS", "::/EFI/Microsoft", "::/EFI/Microsoft/Boot"],
            ["mcopy", "-i", path, boot, "::/EFI/BOOT/BOOTX64.EFI"]]
    if bootmgfw:
        cmds.append(["mcopy", "-i", path, boot, "::/EFI/Microsoft/Boot/bootmgfw.efi"])
    if seed_file is not None:
        sf = os.path.join(work, "SEED.EFI")
        open(sf, "wb").write(seed_file)
        cmds.append(["mcopy", "-i", path, sf, "::/EFI/GermOS/SEED.EFI"])
    for cmd in cmds:
        r = subprocess.run(cmd, env=mtools_env(), capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("%s failed: %s" % (cmd[0], r.stderr.strip()[-200:]))
    with open(path, "r+b") as fh:
        fh.seek(RECORD_AT[0] * SECTOR)
        if any(fh.read((RESERVED - RECORD_AT[0]) * SECTOR)):
            raise RuntimeError("the file system uses a reserved sector at or past 1,024")
        fh.seek(RECORD_AT[0] * SECTOR)
        fh.write(rec_pack(1, 0, 0))


def build_disk9(path, esp, notes, entries, plant=None, spoil0=False):
    """GermOS's disk as ring 9a leaves it (checkhands' layout), the ESP copied sparsely, then the planted
    partition sectors ({partition sector: bytes}; None zeroes one) and, with spoil0, partition sector 0's
    hidden sectors field spoilt (7.1's check fails; the firmware's FAT driver does not read it)."""
    if os.path.exists(path):
        os.remove(path)
    with open(path, "wb") as fh:
        fh.truncate(N_DISK * SECTOR)
        for _piece, (lba, data) in bootdisk.table(N_DISK, True).items():
            fh.seek(lba * SECTOR)
            fh.write(data)
        for lba, mark in bootdisk.MARKS.items():
            fh.seek(lba * SECTOR)
            fh.write(mark.ljust(SECTOR, b"\0"))
        for k, t in enumerate(notes, 1):
            fh.seek((NOTES_FIRST + k) * SECTOR)
            fh.write(checknotes.expected_record(k, t))
        table, nxt = bytearray(checkplans.TABLE_SECTORS * SECTOR), checkplans.DATA_FIRST
        for i, (name, blob) in enumerate(entries):
            rec = bytearray(checkplans.ENTRY)
            rec[0:len(name)] = name.encode()
            secs = sectors_of(len(blob))
            struct.pack_into("<IIII", rec, 0x20, len(blob), nxt, secs, 0)
            rec[0x30:0x50] = hashlib.sha256(blob).digest()
            table[i * checkplans.ENTRY:(i + 1) * checkplans.ENTRY] = rec
            fh.seek((HOME_FIRST + nxt) * SECTOR)
            fh.write(blob.ljust(secs * SECTOR, b"\0"))
            nxt += secs
        fh.seek((HOME_FIRST + checkplans.TABLE_FIRST) * SECTOR)
        fh.write(bytes(table))
        with open(esp, "rb") as src:
            off = 0
            while True:
                chunk = src.read(1 << 20)
                if not chunk:
                    break
                if any(chunk):
                    fh.seek(ESP_FIRST * SECTOR + off)
                    fh.write(chunk)
                off += len(chunk)
        for s, data in (plant or {}).items():
            fh.seek((ESP_FIRST + s) * SECTOR)
            fh.write(data if data is not None else Z)
        if spoil0:
            fh.seek(ESP_FIRST * SECTOR + 28)
            fh.write(struct.pack("<I", ESP_FIRST + 1))


def reflink(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    r = subprocess.run(["cp", "--reflink=auto", src, dst], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("cp failed: %s" % r.stderr.strip())

# ============================================================ the twin =======


class Dead(Exception):
    """The seed stopped answering: the boot's later cases are not run."""


def spawn9(argv):
    """As checkhands' spawn (ruling 58: a process group of its own, ended with the run), with stderr apart:
    QEMU's trace."""
    with ch._children_lock:
        if ch.STOPPING.is_set():
            raise RuntimeError("the run is stopping")
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=True)
        ch.CHILDREN.add(proc)
    return proc


EV_RX = [
    (re.compile(rb"ide_dma_cb .*sector_num=(\d+) n=(\d+) cmd=DMA (READ|WRITE)"), "dma"),
    (re.compile(rb"ide_sector_(read|write) sector=(\d+) nsectors=(\d+)"), "pio"),
    (re.compile(rb"execute_ncq_command_(read|write) .*?(\d+) sectors? (?:from|at) LBA (\d+)"), "ncq"),
    (re.compile(rb"ide_bus_exec_cmd .*cmd 0x([0-9a-f]+)"), "cmd"),
    (re.compile(rb"serial_write \[0x([0-9a-f]+)\] <- 0x([0-9a-f]+)"), "ser"),
    (re.compile(rb"tco_io_write addr=0x([0-9a-f]+) val=0x([0-9a-f]+)"), "tco"),
    (re.compile(rb"tco_timer_expired timeouts_no=(\d+)"), "exp"),
    (re.compile(rb"handle_hmp_command .*cmdline: (.*)"), "hmp"),
]


class Twin9(ch.Twin):
    """One QEMU as checkhands' Twin (serial on a unix socket, the monitor on stdin, the cage's one door), with a
    copy of OVMF's flash of the boot's own, a memory size, and QEMU's trace read from stderr into events:
    (time, 'W'|'R', LBA, count), (time, 'C', command), (time, 'S', byte to COM1), (time, 'T', register, value),
    (time, 'X', expiry), (time, 'H', monitor command)."""

    def __init__(self, name, disk, work, fw, mem="256M", tag="1"):
        self.name, self.work, self.disk = name, work, disk
        self.sock = os.path.join(work, "serial%s.sock" % tag)
        self.log = os.path.join(work, "serial%s.txt" % tag)
        self.broker = ch.Broker(os.path.join(work, "broker%s.sock" % tag))
        for f in (self.sock, self.log):
            if os.path.exists(f):
                os.remove(f)
        ev = os.path.join(work, "events.txt")
        with open(ev, "w") as fh:
            fh.write("\n".join(TRACE_EVENTS) + "\n")
        argv = ["timeout", "-k", "5", str(QEMU_S), "qemu-system-x86_64", "-machine", "q35", "-cpu", "IvyBridge",
                "-m", mem, "-smp", "2", "-drive", "if=pflash,format=raw,file=" + fw, "-vga", "none",
                "-device", "VGA,edid=on,xres=1920,yres=1080",
                "-drive", "if=none,id=d0,format=raw,file=" + disk, "-device", "ide-hd,drive=d0,bus=ide.0",
                "-netdev", "user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N -U " + self.broker.path,
                "-device", "e1000e,netdev=n0,mac=" + ch.MAC, "-display", "none",
                "-chardev", "socket,id=s0,path=%s,server=on,wait=off,logfile=%s" % (self.sock, self.log),
                "-serial", "chardev:s0", "-monitor", "stdio", "-trace", "events=" + ev]
        self.argv = argv
        self.t0 = time.time()
        self.proc = spawn9(argv)
        self.buf, self.stamps, self.mon = bytearray(), [], bytearray()
        self.cv = threading.Condition()
        self.events, self.dlab, self.marks = [], False, 0
        self.sk = None
        self.nn = 0
        self.last_human = 0.0
        self.dead = None
        threading.Thread(target=self.read_monitor, daemon=True).start()
        threading.Thread(target=self.read_trace, daemon=True).start()
        end = time.time() + 30
        while time.time() < end and self.proc.poll() is None:
            try:
                s = socket.socket(socket.AF_UNIX)
                s.connect(self.sock)
                self.sk = s
                break
            except OSError:
                time.sleep(0.05)
        if self.sk is None:
            ch.end_group(self.proc)
            self.broker.close()
            raise RuntimeError("the serial socket never came")
        threading.Thread(target=self.read_serial, daemon=True).start()

    def read_trace(self):
        for raw in self.proc.stderr:
            ev = None
            for rx, kind in EV_RX:
                m = rx.search(raw)
                if not m:
                    continue
                g = m.groups()
                if kind == "dma":
                    ev = ("W" if g[2] == b"WRITE" else "R", int(g[0]), int(g[1]))
                elif kind == "pio":
                    ev = ("W" if g[0] == b"write" else "R", int(g[1]), int(g[2]))
                elif kind == "ncq":
                    ev = ("W" if g[0] == b"write" else "R", int(g[2]), int(g[1]))
                elif kind == "cmd":
                    ev = ("C", int(g[0], 16), None)
                elif kind == "ser":
                    addr, val = int(g[0], 16), int(g[1], 16)
                    if addr == 3:
                        self.dlab = bool(val & 0x80)
                    if addr == 0 and not self.dlab:
                        ev = ("S", val, None)
                elif kind == "tco":
                    ev = ("T", int(g[0], 16), int(g[1], 16))
                elif kind == "exp":
                    ev = ("X", int(g[0]), None)
                elif kind == "hmp":
                    ev = ("H", g[0].strip().decode("latin-1"), None)
                break
            if ev:
                with self.cv:
                    self.events.append((time.time(),) + ev)
                    self.cv.notify_all()

    def sync(self, limit=10.0):
        """A marker of the checker's own in the trace: every event before it happened before the call. Returns
        the marker's index in events."""
        with self.cv:
            self.marks += 1
            tok = "help zzcheckseed%d" % self.marks
        self.tell(tok)
        end = time.time() + limit
        with self.cv:
            while True:
                for i in range(len(self.events) - 1, -1, -1):
                    if self.events[i][1] == "H" and self.events[i][2] == tok:
                        return i
                if time.time() > end or self.proc.poll() is not None:
                    return len(self.events)
                self.cv.wait(0.05)

    def ev(self, i0, i1=None):
        with self.cv:
            return list(self.events[i0:i1])

    def wait_ev(self, pred, i0=0, limit=30.0):
        """Until an event after i0 fits pred; its index, or None."""
        end = time.time() + limit
        with self.cv:
            while True:
                for i in range(i0, len(self.events)):
                    if pred(self.events[i]):
                        return i
                if time.time() > end or self.proc.poll() is not None:
                    return None
                self.cv.wait(0.1)

    def kill(self):
        """QEMU killed (SIGKILL to its process group), the disk kept as it is."""
        ch.end_group(self.proc)
        self.broker.close()
        try:
            self.sk.close()
        except OSError:
            pass

    def ready_count(self):
        return bytes(self.since(0)).count(READY)

    def wait_line_n(self, rx, n, limit):
        """Until rx has matched n times on COM1; the n-th match's end, or None."""
        end = time.time() + limit
        while True:
            ms = list(re.finditer(rx, self.since(0)))
            if len(ms) >= n:
                return ms[n - 1]
            if time.time() > end or self.proc.poll() is not None:
                return None
            with self.cv:
                self.cv.wait(0.2)

# ============================================================ the test seeds ==


def test_seeds(efi_bytes):
    """test-seeds.md: every seed the twin uses, made from the seed under test and the repository alone."""
    s = efi_bytes
    return {
        "seed": s,                                            # the seed under test, as SEED.EFI
        "pad": s + bytes(4096),                               # 'the seed in its place': the try's seed
        "other": s + bytes(8192),                             # 'another seed': whole, not the record's
        "big": s.ljust(CAPACITY, b"\0"),                      # 1,048,064 bytes: a place's capacity
        "over": s.ljust(CAPACITY + 1, b"\0"),                 # 1,048,065 bytes: one more
        "one": b"M",                                          # 1 byte
        "junk": bytes((i * 7 + 3) % 251 for i in range(4096)),  # not a PE: LoadImage refuses it
        "wrong": s + bytes(4096),                             # sent with one byte spoilt against its sum
    }


TEST_SEED_NAMES = ("the seed under test", "the seed in its place", "another seed", "1,048,064", "1,048,065",
                   "1 byte", "junk", "wrong", "hang1", "hang6", "fault", "range", "never kept")

# ============================================================ one boot ========


class Spec:
    def __init__(self, name, group, item, cases, fn, needs=("chooser",), weight=1):
        self.name, self.group, self.item, self.cases, self.fn = name, group, item, list(cases), fn
        self.needs, self.weight = needs, weight


class Boot9:
    """One boot's cases, each one line; every case the spec declares gets a result."""

    def __init__(self, spec, ctx):
        self.spec, self.ctx, self.results, self.tw = spec, ctx, {}, None
        self.work = os.path.join(OUT, "twin", spec.name)
        self.stopped = None
        self.disk = self.base = self.fw = None
        self.overlay = {}

    def case(self, name, fn):
        if name not in self.spec.cases:
            raise KeyError("a case the spec does not declare: %s" % name)
        if self.stopped:
            self.results[name] = (False, "its turn", "not run: %s" % self.stopped, [])
            return None
        extra = None
        try:
            r = fn()
            waited, came, problems = r[:3]
            extra = r[3] if len(r) > 3 else None
        except Dead as exc:
            waited, came, problems = "its answers", "not run: %s" % exc, ["the seed stopped answering"]
            self.stopped = str(exc)
        except Exception as exc:   # noqa: BLE001  - one case's accident is that case's FAIL, with its words
            waited, came, problems = "its steps", "an error in the case: %s: %s" % (type(exc).__name__, exc), ["error"]
        self.results[name] = (not problems, waited, came, problems)
        return extra

    def stop_here(self, why):
        self.stopped = why

    # -- the disk
    def make(self, esp, notes, entries, plant=None, spoil0=False):
        os.makedirs(self.work, exist_ok=True)
        self.disk = os.path.join(self.work, "disk.img")
        self.base = os.path.join(self.work, "base.img")
        self.fw = os.path.join(self.work, "fw.fd")
        build_disk9(self.disk, esp, notes, entries, plant, spoil0)
        reflink(self.disk, self.base)
        shutil.copyfile(OVMF, self.fw)
        self.overlay = {}

    def expect(self, psector, data):
        self.overlay[ESP_FIRST + psector] = data

    def expect_all(self, sectors):
        for s, data in sectors.items():
            self.expect(s, data)

    def disk_problems(self):
        return judge_disk(self.disk, self.base, self.overlay)

    def start(self, tag="1", mem=None):
        self.tw = Twin9(self.spec.name, self.disk, self.work, self.fw, mem or self.ctx.get("mem", "256M"), tag)
        return self.tw


def came_of(ex):
    return ch.came_of(ex)


def ask(tw, line, order, nn, want, look=False):
    """One hand line and its judge (checkhands' exchange and judge_answer)."""
    ex = tw.ask(line, look=look)
    return ex, ch.judge_answer(ex, order, nn, want)


def facts_now(tw):
    ex = tw.ask(ch.o_word(b"facts"))
    return ex, (ex["answers"][0] if ex["answers"] else None)


def facts_judge(tw, want):
    ex, text = facts_now(tw)
    return ex, (ch.judge_answer(ex, "facts", None, ch.FACTS_RX) or ch.judge_facts(text, want))


def upload(tw, data, fill=0, spoil=None, order_of=None):
    """The puts of data, each answered seed: put IIII; spoil: (sector, offset) sent with its byte flipped.
    Returns (problems, the sectors sent {i: bytes})."""
    n = sectors_of(len(data))
    sent, p = {}, []
    for i in (order_of if order_of is not None else range(n)):
        sec = data[i * SECTOR:(i + 1) * SECTOR].ljust(SECTOR, bytes([fill]))
        if spoil and spoil[0] == i:
            sec = sec[:spoil[1]] + bytes([sec[spoil[1]] ^ 0xFF]) + sec[spoil[1] + 1:]
        ex = tw.ask(ch.o_put(i, sec))
        pp = ch.judge_answer(ex, "seed put", i, b"seed: put %04x" % i)
        if pp:
            return ["put %04x: %s" % (i, pp[0])], sent
        sent[i] = sec
    return p, sent


def wait_start(b, tw, k, want_line=None, limit=BOOT_S):
    """Until the k-th chooser line, then the seed's ready line (or the firmware's failed start for 'none');
    returns (line match, the ready's index in events or None)."""
    m = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", k, limit)
    if m is None:
        return None, None
    none = b"start none" in m.group(0)
    if none:
        tw.wait_line_n(FAILED_START_RX, 1, NONE_S)
        return m, tw.sync()
    r = tw.wait_line_n(READY, k if b.ctx.get("ready_per_start", True) else 1, limit)
    return m, (tw.sync() if r else None)


def sha16(data):
    return hashlib.sha256(data).hexdigest()[:16]


def shahex(data):
    return hashlib.sha256(data).hexdigest().encode()


def spoilt(line):
    """A hand line whose check sum is wrong in one digit: HANDS.md 2.3's 'not exact'."""
    last = line[-1:]
    return line[:-1] + (b"0" if last != b"0" else b"1")


def image_of(disk, what, seeds, file_bytes):
    """The bytes a start loads: the file, or the seed in a place, by its header."""
    if what == "file":
        return file_bytes
    p = PLACE_OF[what]
    h = hdr_read(disk.get(PLACE_AT[p], Z), p)
    return b"".join(disk.get(PLACE_AT[p] + 1 + i, Z) for i in range(sectors_of(h["length"])))[:h["length"]]


def chooser_window(tw, k=1, i0=0):
    """The events of the k-th chooser's run in this QEMU: from the firmware's k-th 'BdsDxe: loading' (the
    start of that boot's loader) to the last byte of the k-th chooser line on COM1."""
    ev = tw.ev(0)
    starts, lines, pos = [], [], 0
    while True:
        e = stream_pos(ev, b"BdsDxe: loading", pos)
        if e is None:
            break
        starts.append(e)
        pos = e + 1
    pos = 0
    while True:
        e = stream_pos(ev, b"chooser: start", pos)
        if e is None:
            break
        end = stream_pos(ev, b"\r\n", e)
        lines.append(end if end is not None else e)
        pos = e + 1
    if len(lines) < k:
        return ev[i0:], None
    lo = max([s for s in starts if s < lines[k - 1]] + [lines[k - 2] + 1 if k >= 2 else 0, i0])
    return ev[lo:lines[k - 1] + 1], lines[k - 1] + 1

# ============================================================ boots: the chooser (item 6) =


def chooser_runner(b, plant, faults, refuse, kw, file_bytes, notes=GENERIC, entries=(), build=None):
    """Start the chooser on a planted disk and judge: its line; its writes; its TCO writes; the start (the
    handoff as facts says it, or the firmware's failed start); the disk. Returns (tw, model)."""
    ctx = b.ctx
    m = model_chooser(plant, faults, refuse, **kw)
    build = build or ("faults" if faults else ("note" if kw.get("note") else "release"))
    binary = ctx["chooser"][build]
    if build == "faults":
        binary = faults_copy(binary, faults)
    os.makedirs(b.work, exist_ok=True)
    cpath = os.path.join(b.work, "chooser.efi")
    open(cpath, "wb").write(binary)
    esp = os.path.join(b.work, "esp.img")
    build_esp9(esp, cpath, file_bytes)
    full = {RECORD_AT[0]: plant.get(RECORD_AT[0], Z), RECORD_AT[1]: plant.get(RECORD_AT[1], Z)}
    full.update(plant)
    b.make(esp, notes, list(entries), full, spoil0=not kw.get("sector0", True))
    tw = b.start()
    line, i_ready = wait_start(b, tw, 1)

    def c_line():
        p = judge_line(tw.since(0), 1, m["line"])
        return m["line"], (line.group(0).decode().strip() if line else "no chooser line in %.0f s" % BOOT_S), p
    b.case("line", c_line)
    if line is None:
        b.stop_here("no chooser line")
        return tw, m
    want_landed = [s for s in m["landed"]]

    def c_writes():
        ev = tw.ev(0, i_ready)
        guard = {}
        p = judge_writes(ev, want_landed, guard)
        return "writes %s" % (" ".join(map(str, want_landed)) or "none"), "%d writes in the boot partition" % \
            len(part_writes(ev)[0]), p
    b.case("writes", c_writes)

    def c_tco():
        ev, _ = chooser_window(tw, 1)
        w = tco_writes(ev)
        return ("TCO armed 100" if m["armed"] else "") + (" evidence cleared" if m["evidence"] else "") or \
            "no TCO write", repr(w[:6]), judge_tco(w, m["armed"], m["evidence"], m["halt_after_arm"])
    b.case("tco", c_tco)

    def c_start():
        if m["what"] == "none":
            got = tw.wait_line_n(FAILED_START_RX, 1, 1)
            p = ["a seed started after 'start none'"] if b"S7: alive" in tw.since(line.end()) else []
            return "the chooser returns EFI_LOAD_ERROR: no seed within %.0f s (or before the firmware's failed start)" \
                % NONE_S, ("the firmware's failed start" if got else "nothing for %.0f s" % NONE_S), p
        if i_ready is None:
            return "the seed's ready line", "none in %.0f s" % BOOT_S, ["no ready line"]
        img = image_of(m["final"], m["what"], ctx["seeds"], file_bytes)
        want = {"place": m["what"], "try": "yes" if m["try"] else "no", "sha": sha16(img)}
        ex, p = facts_judge(tw, want)
        if m["held"]:
            i0 = tw.sync()
            ex2, p2 = ask(tw, ch.o_begin(1, shahex(b"M")), "seed begin", None, b"seed: none")
            p += ["held: " + x for x in p2] + judge_no_copy_read(tw.ev(i_ready)) + judge_no_io(tw.ev(i0), WRITABLE)
        return "facts: place %s try %s sha %s%s" % (want["place"], want["try"], want["sha"],
                                                   "; held: seed: none, no copy read" if m["held"] else ""), \
            came_of(ex), p
    b.case("start", c_start)
    return tw, m


def finish(b, tw, m):
    if tw:
        tw.kill()
    if m:
        for s in m["landed"]:
            b.expect(s, m["final"][s])

    def c_disk():
        return "the whole disk: what it was and the chooser's writes", "compared", b.disk_problems()
    b.case("disk", c_disk)


def ex_boot(words, build=None, mem=None):
    def fn(b):
        seeds = b.ctx["seeds"]
        plant, faults, refuse, kw = parse_words(words, seed=seeds["pad"], other=seeds["other"], junk=seeds["junk"])
        if kw["note"] == "lost":
            kw["note"] = PAST                  # the plan's PLANT_NOTE: the `trying` write past the partition's end
        file_bytes = None if kw["file_state"] == "missing" else seeds["seed"]
        if mem:
            b.ctx = dict(b.ctx, mem=mem)
        tw, m = chooser_runner(b, plant, faults, refuse, kw, file_bytes, build=build)
        if build == "flush":
            def c_flush():
                ev, _ = chooser_window(tw, 1)
                w = next((i for i, e in enumerate(ev) if e[1] == "W" and e[2] == ESP_FIRST + 1024), None)
                f = stream_pos(ev, b"chooser: flush")
                p = judge_flush_line(tw.since(0), 1)
                if w is None or f is None or not w < f:
                    p.append("the flush line does not follow the `trying` write")
                got = FLUSH_LINE_RX.search(tw.since(0))
                return "chooser: flush S after the `trying` write, before the try's start", \
                    got.group(0).decode().strip() if got else "none", p
            b.case("flush", c_flush)
        finish(b, tw, m)
    return fn


EX_CASES = ["line", "writes", "tco", "start", "disk"]


def planted_boot(kind):
    """The chooser's boots beyond HANDS.md 10: the places' capacity and one more, a seed of 1 byte, the file
    too big, a range over the chooser."""
    def fn(b):
        s = b.ctx["seeds"]
        file_bytes, kw, plant = s["seed"], {"file_state": "ok", "sector0": True, "note": None}, {}
        refuse = set()
        if kind in ("big-a", "big-c"):
            p = PLACE_OF[kind[-1]]
            plant = {RECORD_AT[0]: rec_pack(5, p, 0)}
            plant.update(place_sectors(p, s["big"]))
        elif kind == "big-b":
            plant = {RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 2, CAPACITY, hashlib.sha256(s["big"]).digest())}
            plant.update(place_sectors(2, s["big"]))
        elif kind == "file-over":
            file_bytes, kw["file_state"] = s["over"], "missing"
        elif kind == "header-over":
            plant = {RECORD_AT[0]: rec_pack(5, 1, 0)}
            plant.update(place_sectors(1, s["over"][:CAPACITY], length=CAPACITY + 1))
            plant[PLACE_AT[1]] = hdr_pack(1, s["over"], CAPACITY + 1)
        elif kind == "one-byte-try":
            plant = {RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, 1, hashlib.sha256(b"M").digest())}
            plant.update(place_sectors(1, s["one"]))
            refuse = {1}
        elif kind == "range":
            file_bytes, kw["file_state"] = b.ctx["bad"]["range"], "refused"
        tw, m = chooser_runner(b, plant, {}, refuse, kw, file_bytes)
        finish(b, tw, m)
    return fn


def bad_field(name):
    """A record copy, seq 9, whose CRC is right over one field 7.2 forbids: never valid."""
    sha = hashlib.sha256(b"x").digest()
    body = bytearray(rec_pack(9, 0, 0)[:508])
    if name == "mark":
        body[0:8] = b"GERMSEEX"
    elif name == "version":
        struct.pack_into("<I", body, 8, 2)
    elif name == "seq0":
        struct.pack_into("<I", body, 12, 0)
    elif name == "good":
        struct.pack_into("<I", body, 16, 4)
    elif name == "state":
        struct.pack_into("<I", body, 20, 4)
    elif name == "settled-try":
        struct.pack_into("<III", body, 24, 1, 1, 0)
        body[32:64] = sha
    elif name == "try-place0":
        body[:] = rec_pack(9, 0, 1, 0, 1, sha)[:508]
    elif name == "try-good":
        body[:] = rec_pack(9, 1, 1, 1, 1, sha)[:508]
    elif name == "try-len0":
        body[:] = rec_pack(9, 0, 1, 1, 0, sha)[:508]
    elif name == "try-len-over":
        body[:] = rec_pack(9, 0, 1, 1, CAPACITY + 1, sha)[:508]
    elif name == "zeros":
        body[200] = 1
    return bytes(body) + struct.pack("<I", crc32(bytes(body)))


BAD_FIELDS = ("mark", "version", "seq0", "good", "state", "settled-try", "try-place0", "try-good", "try-len0",
              "try-len-over", "zeros")


def field_boot(name):
    """7.2 in the chooser: copy 0 newer (seq 9) but not valid, its CRC right over one wrong field; copy 1 seq
    5, settled, good b, whole: b starts, nothing written. 'equal': both seq 5, copy 0 good a wins. 'max': the
    biggest seq there is."""
    def fn(b):
        s = b.ctx["seeds"]
        plant = place_sectors(1, s["pad"])
        plant.update(place_sectors(2, s["pad"]))
        plant.update(place_sectors(3, s["pad"]))
        if name == "equal":
            plant[RECORD_AT[0]], plant[RECORD_AT[1]] = rec_pack(5, 1, 0), rec_pack(5, 2, 0)
        elif name == "max-settled":
            plant[RECORD_AT[0]] = rec_pack(0xFFFFFFFF, 3, 0)
        elif name == "max-try":
            sha = hashlib.sha256(s["pad"]).digest()
            plant[RECORD_AT[0]] = rec_pack(1, 0, 0)
            plant[RECORD_AT[1]] = rec_pack(0xFFFFFFFF, 0, 1, 1, len(s["pad"]), sha)
        else:
            plant[RECORD_AT[0]], plant[RECORD_AT[1]] = bad_field(name), rec_pack(5, 2, 0)
        tw, m = chooser_runner(b, plant, {}, set(), {"file_state": "ok", "sector0": True, "note": None}, s["seed"])
        finish(b, tw, m)
    return fn


def rec_fields_boot(b):
    """7.2 and 7.6 in the seed: facts reads the record afresh; a newer copy that is not valid (each field of
    BAD_FIELDS under a right CRC) never counts; equal seqs: copy 0; the biggest seq there is."""
    tw = standin_make(b, ho(b), plant={RECORD_AT[1]: rec_pack(5, 2, 0)})

    def c():
        p, came = [], []
        for name in BAD_FIELDS:
            plant_now(b, RECORD_AT[0], bad_field(name))
            ex, pp = facts_judge(tw, {"seq": "00000005", "good": "b", "state": "settled"})
            p += ["%s: %s" % (name, x) for x in pp]
        plant_now(b, RECORD_AT[0], rec_pack(5, 1, 0))
        ex, pp = facts_judge(tw, {"seq": "00000005", "good": "a"})
        p += ["equal seq: %s" % x for x in pp]
        plant_now(b, RECORD_AT[0], rec_pack(0xFFFFFFFF, 3, 0))
        ex, pp = facts_judge(tw, {"seq": "ffffffff", "good": "c"})
        p += ["the biggest seq: %s" % x for x in pp]
        plant_now(b, RECORD_AT[0], rec_pack(9, 0, 0)[:508] + bytes(4))
        ex, pp = facts_judge(tw, {"seq": "00000005", "good": "b"})
        p += ["a wrong CRC: %s" % x for x in pp]
        return "facts: the valid copy, for each of %d wrong fields under a right CRC, a wrong CRC; equal seqs: copy 0; " \
               "seq ffffffff" % len(BAD_FIELDS), came_of(ex)[:60], p + b.disk_problems()
    b.case("facts-fields", c)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def hang_boot(kind):
    """A bad seed tried from place a (test-seeds.md): the chooser's try, the reset by the watchdog (the
    chooser's at 100 for hang1, the seed's own at 25 for hang6) or by the fault, then `trying`: fail, the
    evidence cleared, the good one (the file) on a disk with a live part, which is not blamed."""
    window = {"hang1": RESET_100, "hang6": RESET_25, "fault": RESET_FAULT}[kind]

    def fn(b):
        s, bad = b.ctx["seeds"], b.ctx["bad"][kind]
        plant = {RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(bad), hashlib.sha256(bad).digest())}
        plant.update(place_sectors(1, bad))
        m1 = model_chooser(plant, {}, set())
        m2 = model_chooser(m1["final"], {}, set())
        binary = b.ctx["chooser"]["release"]
        cpath = os.path.join(b.work, "chooser.efi")
        os.makedirs(b.work, exist_ok=True)
        open(cpath, "wb").write(binary)
        esp = os.path.join(b.work, "esp.img")
        build_esp9(esp, cpath, s["seed"])
        live = ("part-i8042", open(LIVE_PART, "rb").read())
        b.make(esp, LIVE_NOTES, [("calculator", open(ECHO_APP, "rb").read()), live], plant)
        tw = b.start()
        first = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", 1, BOOT_S)
        mark = tw.wait_line_n(rb"badseed: %s\r\n" % kind.encode(), 1, 20) if first else None

        def c_first():
            p = judge_line(tw.since(0), 1, m1["line"])
            ev, _ = chooser_window(tw, 1)
            p += judge_writes(ev, m1["landed"]) + judge_tco(tco_writes(ev), True, False, False)
            if not mark:
                p.append("the bad seed never said it started")
            return m1["line"] + "; writes 1024; TCO armed 100; the bad seed started", \
                first.group(0).decode().strip() if first else "nothing", p
        b.case("first", c_first)
        second = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", 2, window[1] + 20) if first else None

        def c_reset():
            t1 = tw.time_at(first.end() - 1) if first else None
            t2 = tw.time_at(second.end() - 1) if second else None
            p = judge_reset(t1, t2, window) if first else ["no first start"]
            exp = [e for e in tw.ev(0) if e[1] == "X"]
            if kind != "fault" and len(exp) < 2:
                p.append("the TCO expired %d times before the reset, not twice" % len(exp))
            return "the next start %.0f to %.0f s after the try's line" % window, \
                ("%.1f s" % (t2 - t1)) if (first and second) else "none", p
        b.case("reset", c_reset)

        def c_second():
            if not second:
                return m2["line"], "no second start", ["no second chooser line"]
            p = judge_line(tw.since(0), 2, m2["line"])
            ev2, _ = chooser_window(tw, 2)
            p += judge_writes(ev2, m2["landed"]) + judge_tco(tco_writes(ev2), False, True, False)
            return m2["line"] + "; writes 1032 2048; the evidence cleared and halted", second.group(0).decode().strip(), p
        b.case("second", c_second)

        def c_seed():
            r = tw.wait_line_n(READY, 1, BOOT_S) if second else None
            if not r:
                return "the good seed's ready line", "none", ["no ready line"]
            p = judge_evidence_seed(tw.since(second.end()))
            ex, pp = facts_judge(tw, {"place": "file", "try": "no", "sha": sha16(s["seed"])})
            return "the good seed (the file), its live part not blamed (no S8: recovery)", came_of(ex), p + pp
        b.case("seed", c_seed)
        for sec in m1["landed"] + m2["landed"]:
            b.expect(sec, m2["final"][sec])
        finish(b, tw, None)
    return fn


def z1_boot(b):
    """The plan's Z1, the zeroing of a copy unreadable twice: QEMU killed at the chooser's line, whose only
    write it is; started again with the release build (the copy now reads, as zeros): the other copy decides."""
    s = b.ctx["seeds"]
    words = "r0=6?:a:settled r1=5:b:settled place=a place=b"
    plant, faults, refuse, kw = parse_words(words, seed=s["pad"], other=s["other"], junk=s["junk"])
    tw, m = chooser_runner(b, plant, faults, refuse, kw, s["seed"])
    tw.kill()
    for sec in m["landed"]:
        b.expect(sec, m["final"][sec])

    def c_killed():
        return "the disk after Z1: copy 0 zero", "compared", b.disk_problems()
    b.case("killed", c_killed)
    m2 = model_chooser(m["final"], {}, refuse, **kw)
    cpath = os.path.join(b.work, "chooser-release.efi")
    open(cpath, "wb").write(b.ctx["chooser"]["release"])       # the fault table gone: the disk 'repaired'
    esp_replace(b, cpath)
    tw2 = b.start("2")
    line2, i_ready = wait_start(b, tw2, 1)

    def c_next():
        p = judge_line(tw2.since(0), 1, m2["line"]) + judge_writes(tw2.ev(0, i_ready), m2["landed"])
        return m2["line"] + "; writes none", line2.group(0).decode().strip() if line2 else "nothing", p
    b.case("next", c_next)
    finish(b, tw2, m2)


def esp_replace(b, chooser_path):
    """The chooser at both firmware paths replaced by another build (mcopy on a copy of the partition, written
    back), the checker's own change: every sector it changes is changed in the comparison's base too. It may
    touch only the file system, never 7.5's sectors."""
    part = os.path.join(b.work, "esp-now.img")
    with open(b.disk, "rb") as fh:
        fh.seek(ESP_FIRST * SECTOR)
        old = fh.read(ESP_SECTORS * SECTOR)
    open(part, "wb").write(old)
    for dst in ("::/EFI/BOOT/BOOTX64.EFI", "::/EFI/Microsoft/Boot/bootmgfw.efi"):
        r = subprocess.run(["mcopy", "-o", "-i", part, chooser_path, dst], env=mtools_env(), capture_output=True,
                           text=True)
        if r.returncode:
            raise RuntimeError("mcopy failed: %s" % r.stderr.strip()[-200:])
    new = open(part, "rb").read()
    with open(b.disk, "r+b") as fd, open(b.base, "r+b") as fb:
        for i in range(0, len(new), SECTOR):
            if new[i:i + SECTOR] != old[i:i + SECTOR]:
                if i // SECTOR in WRITABLE:
                    raise RuntimeError("mcopy touched partition sector %d" % (i // SECTOR))
                for f in (fd, fb):
                    f.seek(ESP_FIRST * SECTOR + i)
                    f.write(new[i:i + SECTOR])
    os.remove(part)

# ============================================================ boots: the road (items 6 and 7) =


def road_start(b, notes=GENERIC, plant=None):
    """The first image (7.4) with the release chooser and the seed under test as SEED.EFI."""
    s = b.ctx["seeds"]
    os.makedirs(b.work, exist_ok=True)
    cpath = os.path.join(b.work, "chooser.efi")
    open(cpath, "wb").write(b.ctx["chooser"]["release"])
    esp = os.path.join(b.work, "esp.img")
    build_esp9(esp, cpath, s["seed"])
    b.make(esp, notes, [], plant)
    return b.start()


class Road:
    """The hands' side of an update, step by step, with what each step may write."""

    def __init__(self, b, tw, data):
        self.b, self.tw, self.data = b, tw, data
        self.n = sectors_of(len(data))
        self.place = 1
        self.first_end = None
        self.want_end = None

    def step(self, name, fn):
        """A case of its own, or with name None the step's (waited, came, problems) for a case that holds it."""
        if name is None:
            return fn()
        return self.b.case(name, fn)

    def begin(self, place=1, data=None, name="begin"):
        data = self.data if data is None else data
        tw = self.tw

        def c():
            i0 = tw.sync()
            ex, p = ask(tw, ch.o_begin(len(data), shahex(data)), "seed begin", None,
                        b"seed: begin %s %04x" % (NAMES[place].encode(), sectors_of(len(data))))
            p += judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[place]])
            self.b.expect(PLACE_AT[place], Z)
            return "seed: begin %s %04x; writes %d" % (NAMES[place], sectors_of(len(data)), PLACE_AT[place]), came_of(ex), \
                p + self.b.disk_problems()
        self.place = place
        return self.step(name, c)

    def puts(self, name="puts", upto=None):
        tw = self.tw
        order = list(range(self.n if upto is None else upto))

        def c():
            i0 = tw.sync()
            p, sent = upload(tw, self.data, order_of=order)
            p += judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[self.place] + 1 + i for i in order])
            for i, sec in sent.items():
                self.b.expect(PLACE_AT[self.place] + 1 + i, sec)
            return "seed: put for %d sectors, each its own sector" % len(order), "%d answered" % len(sent), \
                p + self.b.disk_problems()
        return self.step(name, c)

    def end(self, name="end"):
        tw = self.tw

        def c():
            i0 = tw.sync()
            want = b"seed: end %s %s" % (NAMES[self.place].encode(), sha16(self.data).encode())
            ex, p = ask(tw, ch.o_word(b"seed end"), "seed end", None, want)
            self.first_end = ex["raw"]
            self.want_end = want
            p += judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[self.place]])
            self.b.expect(PLACE_AT[self.place], hdr_pack(self.place, self.data))
            return want.decode() + "; the header written", came_of(ex), p + self.b.disk_problems()
        return self.step(name, c)

    def end_again(self, name="end-again"):
        tw = self.tw

        def c():
            i0 = tw.sync()
            ex = tw.ask(ch.o_word(b"seed end"))
            first = answer_line(self.first_end)
            p = [] if first is not None and ch.answer_in(first) == self.want_end else \
                ["the first seed end was not answered %r, so there is no repeat to judge" % (self.want_end or b"").decode()]
            p += judge_same_bytes(first, answer_line(ex["raw"]))
            p += judge_no_io(tw.ev(i0, tw.sync()), set(range(PLACE_AT[self.place], PLACE_AT[self.place] + 2048)) | {1024, 1032})
            return "the first answer again, byte for byte; nothing read or written", came_of(ex), p
        return self.step(name, c)

    def try_(self, seq, record_at, good=0, name="try"):
        tw = self.tw

        def c():
            i0 = tw.sync()
            want = b"seed: try %s %08x" % (NAMES[self.place].encode(), seq)
            ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, want)
            p += judge_writes(tw.ev(i0, tw.sync()), [record_at])
            self.b.expect(record_at, rec_pack(seq, good, 1, self.place, len(self.data), hashlib.sha256(self.data).digest()))
            return want.decode() + "; the record written at %d" % record_at, came_of(ex), p + self.b.disk_problems()
        return self.step(name, c)


def answer_line(raw):
    """The sealed answer's whole line (its bytes up to CR LF) in a capture, for 'byte for byte'."""
    for ln in (raw or b"").split(b"\n"):
        if ch.answer_in(ln.rstrip(b"\r")) is not None:
            return ln.rstrip(b"\r")
    return None


def next_start_case(b, tw, k, m, name="start", i_from=0, tco=None):
    """The k-th start in this QEMU: the chooser's line and its writes as the model says."""
    line, i_ready = wait_start(b, tw, k)

    def c():
        if line is None:
            return m["line"], "no chooser line number %d" % k, ["no start"]
        p = judge_line(tw.since(0), k, m["line"])
        ev = tw.ev(i_from, i_ready)
        p += judge_writes(ev, m["landed"])
        if tco is not None:
            w, _ = chooser_window(tw, k, i_from)
            p += judge_tco(tco_writes(w), *tco)
        return m["line"] + "; writes %s" % (" ".join(map(str, m["landed"])) or "none"), line.group(0).decode().strip(), p
    b.case(name, c)
    for s in m["landed"]:
        b.expect(s, m["final"][s])
    return line, i_ready


def road_boot(b):
    """The whole road (HANDS.md 5.4, 8.4, 9.3): an upload into a, its end twice, the try and its restart, the
    chooser's `trying`, facts, a look, a begin given up, the keep with its flush, a restart, the new good one."""
    s = b.ctx["seeds"]
    data = s["pad"]
    tw = road_start(b)
    disk0 = {RECORD_AT[0]: rec_pack(1, 0, 0)}
    m1 = model_chooser(disk0, {}, set())
    next_start_case(b, tw, 1, m1, "start1")
    ex, p = None, None
    b.case("facts1", lambda: facts_case(tw, {"place": "file", "try": "no", "sha": sha16(s["seed"]), "seq": "00000001",
                                            "good": "file", "state": "settled"}))
    r = Road(b, tw, data)
    r.begin(1)
    r.puts()
    r.end()
    r.end_again()
    r.try_(2, RECORD_AT[1])
    disk1 = dict(disk0)
    disk1.update(place_sectors(1, data))
    disk1[RECORD_AT[1]] = rec_pack(2, 0, 1, 1, len(data), hashlib.sha256(data).digest())
    m2 = model_chooser(disk1, {}, set())
    i_sync = tw.sync()
    next_start_case(b, tw, 2, m2, "start2", i_sync, tco=(True, False, False))
    b.case("facts2", lambda: facts_case(tw, {"place": "a", "try": "yes", "sha": sha16(data), "seq": "00000003",
                                            "good": "file", "state": "trying"}))

    def c_look():
        ex = tw.ask(ch.o_word(b"look"), look=True)
        p, _ = ch.judge_look(ex["answers"])
        return "one whole look", came_of(ex)[:60], p
    b.case("look", c_look)
    r2 = Road(b, tw, data)
    r2.begin(2, name="begin-b")

    def c_keep():
        i0 = tw.sync()
        want = b"seed: kept a 00000004"
        ex, p = ask(tw, ch.o_keep(3), "seed keep", None, want)
        ev = tw.ev(i0, tw.sync())
        p += judge_writes(ev, [RECORD_AT[1]]) + judge_flush(ev, RECORD_AT[1], want)
        b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
        return want.decode() + "; the record at 1032, then the flush, then the answer", came_of(ex), p + b.disk_problems()
    b.case("keep", c_keep)
    b.case("facts-kept", lambda: facts_case(tw, {"place": "a", "try": "yes", "seq": "00000004", "good": "a",
                                                "state": "settled"}))
    i_sync = tw.sync()

    def c_restart():
        got, _ = tw.order(b"germos restart")
        return "order: restart", (got or b"nothing").decode(), [] if got == b"order: restart" else ["not order: restart"]
    b.case("restart", c_restart)
    disk3 = dict(m2["final"])
    disk3[RECORD_AT[1]] = rec_pack(4, 1, 0)
    m3 = model_chooser(disk3, {}, set())
    next_start_case(b, tw, 3, m3, "start3", i_sync)
    b.case("facts3", lambda: facts_case(tw, {"place": "a", "try": "no", "sha": sha16(data), "seq": "00000004",
                                            "good": "a", "state": "settled"}))
    tw.kill()
    b.case("disk", lambda: ("the whole disk after the road", "compared", b.disk_problems()))


def facts_case(tw, want):
    ex, p = facts_judge(tw, want)
    return "facts: " + ", ".join("%s %s" % kv for kv in want.items()), came_of(ex), p


ROAD_CASES = ["start1", "facts1", "begin", "puts", "end", "end-again", "try", "start2", "facts2", "look", "begin-b",
              "keep", "facts-kept", "restart", "start3", "facts3", "disk"]


def kill_boot(stage):
    """The plan's section 3: QEMU killed right after the write a step makes (the trace shows it, the step's
    answer or the chooser's line proves it finished), the disk kept, QEMU started again: the next start is
    the one 8.4's table says."""
    def fn(b):
        s = b.ctx["seeds"]
        data = s["pad"]
        sha = hashlib.sha256(data).digest()
        if stage == "f1":
            plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
            plant.update(place_sectors(1, data))
            tw = road_start(b, plant=plant)
            m = model_chooser(plant, {}, set())
            next_start_case(b, tw, 1, m, "upto", tco=(False, True, False))
            disk = m["final"]
        else:
            tw = road_start(b)
            disk0 = {RECORD_AT[0]: rec_pack(1, 0, 0)}
            m1 = model_chooser(disk0, {}, set())
            line1, i_ready1 = wait_start(b, tw, 1)
            r = Road(b, tw, data)
            state = {"disk": dict(disk0)}

            def upto():
                if line1 is None:
                    return "the first start", "no chooser line", ["no first start"]
                probs = judge_line(tw.since(0), 1, m1["line"]) + judge_writes(tw.ev(0, i_ready1), [])
                said = []
                steps = [lambda: r.begin(1, name=None)]
                if stage == "put0":
                    steps.append(lambda: r.puts(None, upto=1))
                elif stage in ("putlast", "end", "try", "c1", "keep"):
                    steps.append(lambda: r.puts(None))
                if stage in ("end", "try", "c1", "keep"):
                    steps.append(lambda: r.end(None))
                if stage in ("try", "c1", "keep"):
                    steps.append(lambda: r.try_(2, RECORD_AT[1], name=None))
                for call in steps:
                    w, c, p = call()
                    said.append(c[:50])
                    probs += p
                    if p:
                        return "every step's answer and writes up to %s" % stage, "; ".join(said[-2:]), probs
                disk = dict(disk0)
                disk.update({k - ESP_FIRST: v for k, v in b.overlay.items()})
                if stage in ("c1", "keep"):
                    m2 = model_chooser(disk, {}, set())
                    line = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", 2, BOOT_S)
                    if line is None:
                        return "the try's start", "no second chooser line", probs + ["no second start"]
                    probs += judge_line(tw.since(0), 2, m2["line"])
                    for sec in m2["landed"]:
                        b.expect(sec, m2["final"][sec])
                    disk = dict(m2["final"])
                    if stage == "keep":
                        if not tw.wait_line_n(READY, 2, BOOT_S):
                            return "the try's ready line", "none", probs + ["no ready line"]
                        i0 = tw.sync()
                        ex, pk = ask(tw, ch.o_keep(3), "seed keep", None, b"seed: kept a 00000004")
                        probs += pk + judge_writes(tw.ev(i0, tw.sync()), [RECORD_AT[1]])
                        disk[RECORD_AT[1]] = rec_pack(4, 1, 0)
                        b.expect(RECORD_AT[1], disk[RECORD_AT[1]])
                        said.append(came_of(ex))
                state["disk"] = disk
                return "every step's answer and writes up to %s, then the kill" % stage, "; ".join(said[-2:]), probs
            b.case("upto", upto)
            disk = state["disk"]
        i_kill = tw.sync()
        tw.kill()
        tail = tw.ev(i_kill)

        def c_killed():
            p = ["a write after the step, before the kill: %s" % region(e[2]) for e in tail if e[1] == "W"][:1]
            return "the disk as the step left it, nothing after", "compared", p + b.disk_problems()
        b.case("killed", c_killed)
        m_next = model_chooser(disk, {}, set())
        tw2 = b.start("2")
        next_start_case(b, tw2, 1, m_next, "next")
        s_next = image_of(m_next["final"], m_next["what"], s, s["seed"])
        rec = None
        _, rec = newest_of(m_next["final"])
        want = {"place": m_next["what"], "try": "yes" if m_next["try"] else "no", "sha": sha16(s_next),
                "seq": "%08x" % rec["seq"], "good": NAMES[rec["good"]], "state": STATES[rec["state"]]}
        b.case("facts", lambda: facts_case(tw2, want))
        tw2.kill()
        b.case("disk", lambda: ("the whole disk after the next start", "compared", b.disk_problems()))
    return fn


def newest_of(disk):
    c = [rec_read(disk.get(s, Z)) for s in RECORD_AT]
    if c[0] and (not c[1] or c[0]["seq"] >= c[1]["seq"]):
        return 0, c[0]
    return (1, c[1]) if c[1] else (None, None)


KILL_CASES = ["upto", "killed", "next", "facts", "disk"]


def never_kept_boot(b):
    """5.4, the five minutes, with the chooser: a try started and never kept restarts by itself at 300 s, and
    the chooser then finds `trying`: fail, the good one."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    tw = road_start(b, plant=plant)
    m1 = model_chooser(plant, {}, set())
    line, i_ready = next_start_case(b, tw, 1, m1, "start1", tco=(True, False, False))
    t_ready = tw.time_at(tw.wait_line_n(READY, 1, 5).end() - 1) if i_ready is not None else None
    nk = tw.wait_line_n(rb"seed: not kept [0-9a-f]{8}\r\n", 1, KEEP_S + 40) if t_ready else None

    def c_five():
        if t_ready is None:
            return "the ready line", "none", ["no ready line"]
        t = tw.time_at(nk.end() - 1) if nk else None
        p = judge_five(t_ready, t)
        if nk and ch.answer_in(nk.group(0).rstrip(b"\r\n")) != b"seed: not kept":
            p.append("'seed: not kept' not sealed")
        return "seed: not kept at 300 s, sealed", ("%.1f s" % (t - t_ready)) if nk else "none in %.0f s" % (KEEP_S + 40), p
    b.case("five", c_five)
    m2 = model_chooser(m1["final"], {}, set())
    i_s = tw.sync()
    next_start_case(b, tw, 2, m2, "start2", i_s, tco=(False, True, False))
    b.case("facts2", lambda: facts_case(tw, {"place": "file", "try": "no", "seq": "00000004", "good": "file",
                                            "state": "failed"}))
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def lost_boot(variant):
    """9.3 and rulings 24, 41: the answers that get lost. 'dropped': end, try and keep sent, their answers not
    taken; end again gets the first answer byte for byte, and facts decides after try and after keep. 'q': a
    damaged try and a damaged keep answered a sealed hand: ?, facts shows nothing done, each sent once more."""
    def fn(b):
        s = b.ctx["seeds"]
        data = s["pad"]
        tw = road_start(b)
        m1 = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0)}, {}, set())
        next_start_case(b, tw, 1, m1, "start1")
        r = Road(b, tw, data)
        r.begin(1)
        r.puts()
        r.end()
        if variant == "dropped":
            r.end_again("end-twice")

            def c_try():
                ex = tw.ask(ch.o_word(b"seed try"))        # its answer dropped: the hands never read it
                line = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", 2, BOOT_S)
                tw.wait_line_n(READY, 2, BOOT_S)
                ex, p = facts_judge(tw, {"place": "a", "try": "yes", "sha": sha16(data), "state": "trying",
                                         "seq": "00000003"})
                return "after a try whose answer was lost, facts: place a try yes state trying", came_of(ex), p
            b.case("try-dropped", c_try)

            def c_keep():
                tw.ask(ch.o_keep(3))                       # its answer dropped
                ex, p = facts_judge(tw, {"state": "settled", "good": "a", "seq": "00000004"})
                return "after a keep whose answer was lost, facts: state settled good a", came_of(ex), p
            b.case("keep-dropped", c_keep)
            sha = hashlib.sha256(data).digest()
            b.expect(RECORD_AT[1], rec_pack(2, 0, 1, 1, len(data), sha))
            b.expect(RECORD_AT[0], rec_pack(3, 0, 2, 1, len(data), sha))
            b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
        else:
            def c_try_q():
                i0 = tw.sync()
                ex, p = ask(tw, spoilt(ch.o_word(b"seed try")), "seed try", None, b"hand: ?")
                ex2, p2 = facts_judge(tw, {"state": "settled", "seq": "00000001", "place": "file"})
                p += p2 + judge_writes(tw.ev(i0, tw.sync()), [])
                if b"order: restart" in tw.since(ex["pos"]):
                    p.append("a restart after hand: ?")
                return "hand: ? to a damaged try; facts: nothing done", came_of(ex), p
            b.case("try-q", c_try_q)
            r.try_(2, RECORD_AT[1], name="try-again")
            m2 = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data),
                               hashlib.sha256(data).digest()), **place_sectors(1, data)}, {}, set())
            next_start_case(b, tw, 2, m2, "start2")

            def c_keep_q():
                i0 = tw.sync()
                ex, p = ask(tw, spoilt(ch.o_keep(3)), "seed keep", None, b"hand: ?")
                ex2, p2 = facts_judge(tw, {"state": "trying", "seq": "00000003"})
                return "hand: ? to a damaged keep; facts: state trying", came_of(ex), p + p2 + \
                    judge_writes(tw.ev(i0, tw.sync()), [])
            b.case("keep-q", c_keep_q)

            def c_keep_again():
                ex, p = ask(tw, ch.o_keep(3), "seed keep", None, b"seed: kept a 00000004")
                b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
                ex2, p2 = facts_judge(tw, {"state": "settled", "good": "a"})
                return "seed: kept a 00000004 the second time", came_of(ex), p + p2
            b.case("keep-again", c_keep_again)
        tw.kill()
        b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))
    return fn

# ============================================================ boots: the seed's side (item 7) =


def standin_make(b, handoff, notes=GENERIC, entries=(), plant=None, spoil0=False, install=True):
    """A disk started by the handoff stand-in (as the hands gate's), SEED.EFI the seed under test, record copy
    0 seq 1 settled, then the planted sectors."""
    os.makedirs(b.work, exist_ok=True)
    st = os.path.join(b.work, "standin.efi")
    ch.standin_copy(st, handoff, install)
    esp = os.path.join(b.work, "esp.img")
    build_esp9(esp, st, b.ctx["seeds"]["seed"], bootmgfw=False)
    b.make(esp, notes, list(entries), plant, spoil0)
    tw = b.start()
    if not tw.wait_line_n(READY, 1, BOOT_S):
        b.stop_here("no ready line")
    return tw


def ho(b, started=0, try_=False, seq=1, why="good", image=None, first=ESP_FIRST, sectors=ESP_SECTORS):
    img = b.ctx["seeds"]["seed"] if image is None else image
    return hand_pack(first, sectors, started, try_, seq, WHY_CODE[why], hashlib.sha256(img).digest()[:8])


def plant_now(b, psector, data):
    """A record copy written into the disk file while the seed runs (7.6: read afresh at every order)."""
    with open(b.disk, "r+b") as fh:
        fh.seek((ESP_FIRST + psector) * SECTOR)
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    b.expect(psector, data)


def orders_case(b, tw, pairs, what, writes=()):
    """Several hand lines, each with its wanted answer; then the writes they may make, and the disk."""
    def c():
        i0 = tw.sync()
        p, came = [], []
        for line, order, nn, want in pairs:
            ex, pp = ask(tw, line, order, nn, want)
            came.append(came_of(ex)[:40])
            p += ["%s: %s" % (order, x) for x in pp]
        p += judge_writes(tw.ev(i0, tw.sync()), list(writes))
        return what, "; ".join(came[:3]), p + b.disk_problems()
    return c


def upload_boot(b):
    """5.4 on the seed's side: the refusals that write nothing, begin, puts in any order and again, a sum that
    is not the seed's, the end, the end twice, a put after the end, a new begin, a seed of 1 byte, the try."""
    s = b.ctx["seeds"]
    data = s["pad"]
    n = sectors_of(len(data))
    tw = standin_make(b, ho(b))
    one_sha = shahex(b"M")
    b.case("facts-record", lambda: facts_case(tw, {"place": "file", "try": "no", "seq": "00000001", "good": "file",
                                                  "state": "settled"}))
    b.case("order-before-begin", orders_case(b, tw, [
        (ch.o_put(0, bytes(SECTOR)), "seed put", 0, b"seed: order"),
        (ch.o_word(b"seed end"), "seed end", None, b"seed: order"),
        (ch.o_word(b"seed try"), "seed try", None, b"seed: order")], "seed: order to put, end and try with no upload"))
    b.case("size", orders_case(b, tw, [
        (ch.o_begin(0, one_sha), "seed begin", None, b"seed: size"),
        (ch.o_begin(CAPACITY + 1, one_sha), "seed begin", None, b"seed: size")], "seed: size to 0 and 1,048,065 bytes"))
    r = Road(b, tw, data)
    r.begin(1)
    b.case("put-range", orders_case(b, tw, [
        (ch.o_put(n, bytes(SECTOR)), "seed put", n, b"seed: order"),
        (ch.o_put(2046, bytes(SECTOR)), "seed put", 2046, b"seed: order")],
        "seed: order to a put at or past the upload's sector count"))
    order = list(range(n - 1, -1, -1)) + [5]

    def c_puts():
        i0 = tw.sync()
        p, sent = upload(tw, data, spoil=(3, 100), order_of=order)
        p += judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[1] + 1 + i for i in order])
        for i, sec in sent.items():
            b.expect(PLACE_AT[1] + 1 + i, sec)
        return "puts from the last sector to the first, then sector 5 again, sector 3 spoilt", "%d answered" % \
            len(sent), p + b.disk_problems()
    b.case("puts-any-order", c_puts)
    bad = bytearray(data)
    bad[3 * SECTOR + 100] ^= 0xFF

    def c_wrong():
        i0 = tw.sync()
        want = b"seed: wrong %s" % sha16(bytes(bad)).encode()
        ex, p = ask(tw, ch.o_word(b"seed end"), "seed end", None, want)
        p += judge_writes(tw.ev(i0, tw.sync()), [])
        return want.decode() + "; the header stays zero, the upload open", came_of(ex), p + b.disk_problems()
    b.case("end-wrong", c_wrong)

    def c_right():
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_put(3, data[3 * SECTOR:4 * SECTOR]), "seed put", 3, b"seed: put 0003")
        want = b"seed: end a %s" % sha16(data).encode()
        ex2, p2 = ask(tw, ch.o_word(b"seed end"), "seed end", None, want)
        r.first_end = ex2["raw"]
        r.want_end = want
        p += p2 + judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[1] + 4, PLACE_AT[1]])
        b.expect(PLACE_AT[1] + 4, data[3 * SECTOR:4 * SECTOR])
        b.expect(PLACE_AT[1], hdr_pack(1, data))
        return "sector 3 again, then %s" % want.decode(), came_of(ex2), p + b.disk_problems()
    b.case("end-right", c_right)
    r.end_again()
    b.case("put-after-end", orders_case(b, tw, [(ch.o_put(0, bytes(SECTOR)), "seed put", 0, b"seed: order")],
                                        "seed: order to a put after the end"))
    r.begin(1, name="begin-again")
    r1 = Road(b, tw, b"M")

    def c_one():
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_begin(1, one_sha), "seed begin", None, b"seed: begin a 0001")
        sec = b"M" + b"\x5a" * 511
        ex2, p2 = ask(tw, ch.o_put(0, sec), "seed put", 0, b"seed: put 0000")
        want = b"seed: end a %s" % sha16(b"M").encode()
        ex3, p3 = ask(tw, ch.o_word(b"seed end"), "seed end", None, want)
        p += p2 + p3 + judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[1], PLACE_AT[1] + 1, PLACE_AT[1]])
        b.expect(PLACE_AT[1] + 1, sec)
        b.expect(PLACE_AT[1], hdr_pack(1, b"M"))
        return "a seed of 1 byte: begin a 0001, one put (the rest as it comes), " + want.decode(), came_of(ex3), \
            p + b.disk_problems()
    b.case("one-byte", c_one)
    r1.place = 1

    def c_try():
        i0 = tw.sync()
        want = b"seed: try a 00000002"
        ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, want)
        p += judge_writes(tw.ev(i0, tw.sync()), [RECORD_AT[1]])
        b.expect(RECORD_AT[1], rec_pack(2, 0, 1, 1, 1, hashlib.sha256(b"M").digest()))
        if not ex["answers"] or ex["answers"][0] != want:
            return want.decode() + "; the record at 1032; order: restart; the restart", came_of(ex), \
                p + b.disk_problems()
        got = tw.wait_line_n(rb"order: restart\r\n", 1, 10)
        again = tw.wait_line_n(rb"standin: alive", 2, 60)
        if not got:
            p.append("no order: restart after the try")
        if not again:
            p.append("no restart")
        return want.decode() + "; the record at 1032; order: restart; the restart", came_of(ex), p + b.disk_problems()
    b.case("try", c_try)

    def c_after():
        if b"standin: alive" not in tw.since(0)[tw.since(0).find(READY):]:
            return "the next boot's ready line", "no restart came", ["no restart"]
        if not tw.wait_line_n(READY, 2, BOOT_S):
            return "the next boot's ready line", "none", ["no ready line"]
        ex, p = facts_judge(tw, {"seq": "00000002", "state": "try", "good": "file"})
        i0 = tw.sync()
        ex2, p2 = ask(tw, ch.o_begin(1, one_sha), "seed begin", None, b"seed: not now")
        ex3, p3 = ask(tw, ch.o_word(b"seed try"), "seed try", None, b"seed: order")
        p += p2 + p3 + judge_writes(tw.ev(i0, tw.sync()), [])
        return "facts: state try; begin: seed: not now; try: seed: order (no upload this boot)", came_of(ex2), p
    b.case("after-try", c_after)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


UPLOAD_CASES = ["facts-record", "order-before-begin", "size", "begin", "put-range", "puts-any-order", "end-wrong",
                "end-right", "end-again", "put-after-end", "begin-again", "one-byte", "try", "after-try", "disk"]


def big_upload_boot(b):
    """A seed of 1,048,064 bytes sent over the cable: 2,047 puts, the last sector of place a written."""
    s = b.ctx["seeds"]
    tw = standin_make(b, ho(b))
    r = Road(b, tw, s["big"])
    r.begin(1, name="begin-big")
    r.puts(name="puts-big")
    r.end(name="end-big")
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def keep_boot(b):
    """5.4's keep on the seed's side, started as a try from a (the stand-in's handoff)."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    tw = standin_make(b, ho(b, 1, True, 3, "try", data), plant=plant)
    b.case("facts-trying", lambda: facts_case(tw, {"place": "a", "try": "yes", "sha": sha16(data), "seq": "00000003",
                                                  "good": "file", "state": "trying"}))
    b.case("keep-wrong-seq", orders_case(b, tw, [(ch.o_keep(2), "seed keep", None, b"seed: not now")],
                                         "seed: not now to a keep with another seq"))

    def c_keep():
        i0 = tw.sync()
        want = b"seed: kept a 00000004"
        ex, p = ask(tw, ch.o_keep(3), "seed keep", None, want)
        ev = tw.ev(i0, tw.sync())
        p += judge_writes(ev, [RECORD_AT[1]], {"the good place": range(2048, 4096), "the newest copy": [RECORD_AT[0]]})
        p += judge_flush(ev, RECORD_AT[1], want)
        b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
        return want.decode() + "; the record at 1032, flushed, then the answer", came_of(ex), p + b.disk_problems()
    b.case("keep", c_keep)
    b.case("keep-again", orders_case(b, tw, [(ch.o_keep(4), "seed keep", None, b"seed: not now")],
                                     "seed: not now to a keep once settled"))
    b.case("facts-kept", lambda: facts_case(tw, {"seq": "00000004", "good": "a", "state": "settled"}))
    b.case("begin-after", orders_case(b, tw, [(ch.o_begin(1, shahex(b"M")), "seed begin", None, b"seed: begin b 0001")],
                                      "seed: begin b (good a, started from a)", [PLACE_AT[2]]))
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def keep_refusals_boot(b):
    """5.4: seed: not now unless the handoff says try, the newest is `trying`, its try place is the place this
    seed started from, and its seq is the one sent."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 2, len(data), sha)}
    plant.update(place_sectors(1, data))
    plant.update(place_sectors(2, data))
    tw = standin_make(b, ho(b, 1, True, 3, "try", data), plant=plant)
    b.case("keep-other-place", orders_case(b, tw, [(ch.o_keep(3), "seed keep", None, b"seed: not now")],
                                           "seed: not now: the try place is b, this seed started from a"))

    def c_states():
        plant_now(b, RECORD_AT[1], rec_pack(4, 0, 0))
        p, came = [], []
        ex, pp = ask(tw, ch.o_keep(4), "seed keep", None, b"seed: not now")
        p += ["settled: " + x for x in pp]
        plant_now(b, RECORD_AT[0], rec_pack(5, 0, 3, 1, len(data), sha))
        ex, pp = ask(tw, ch.o_keep(5), "seed keep", None, b"seed: not now")
        p += ["failed: " + x for x in pp]
        plant_now(b, RECORD_AT[1], rec_pack(6, 0, 1, 1, len(data), sha))
        ex, pp = ask(tw, ch.o_keep(6), "seed keep", None, b"seed: not now")
        p += ["try: " + x for x in pp]
        return "seed: not now with the newest settled, failed, try", came_of(ex), p + b.disk_problems()
    b.case("keep-not-trying", c_states)

    def c_right():
        plant_now(b, RECORD_AT[0], rec_pack(7, 0, 2, 1, len(data), sha))
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_keep(7), "seed keep", None, b"seed: kept a 00000008")
        p += judge_writes(tw.ev(i0, tw.sync()), [RECORD_AT[1]])
        b.expect(RECORD_AT[1], rec_pack(8, 1, 0))
        return "seed: kept a 00000008 once the newest (copy 0) is trying from a", came_of(ex), p + b.disk_problems()
    b.case("keep-right", c_right)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def keep_no_try_boot(b):
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    tw = standin_make(b, ho(b, 1, False, 3, "good", data), plant=plant)
    b.case("keep-no-try", orders_case(b, tw, [(ch.o_keep(3), "seed keep", None, b"seed: not now")],
                                      "seed: not now when the handoff does not say try"))
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def try_refusals_boot(b):
    """5.4's try refusals in their order, on a boot with a live part: seed: order, not healthy yet, hand: line,
    not now (the newest not settled or failed), then after the health mark the try, and a try while its
    restart is pending."""
    s = b.ctx["seeds"]
    live = ("part-i8042", open(LIVE_PART, "rb").read())
    tw = standin_make(b, ho(b), LIVE_NOTES, [("calculator", open(ECHO_APP, "rb").read()), live])
    one = shahex(b"M")
    b.case("try-order", orders_case(b, tw, [(ch.o_word(b"seed try"), "seed try", None, b"seed: order")],
                                    "seed: order with no upload"))

    def c_not_healthy():
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_begin(1, one), "seed begin", None, b"seed: begin a 0001")
        sec = b"M" + bytes(511)
        ex, pp = ask(tw, ch.o_put(0, sec), "seed put", 0, b"seed: put 0000")
        p += pp
        ex, pp = ask(tw, ch.o_word(b"seed end"), "seed end", None, b"seed: end a %s" % sha16(b"M").encode())
        p += pp
        b.expect(PLACE_AT[1] + 1, sec)
        b.expect(PLACE_AT[1], hdr_pack(1, b"M"))
        pos = tw.mark()
        ex, pp = ask(tw, ch.o_word(b"seed try"), "seed try", None, b"seed: not healthy yet")
        if b"S8: healthy" in tw.since(0)[:pos + len(ex["raw"])]:
            pp = ["S8: healthy came before the try's answer: this case could not be judged (the twin was slow)"]
        p += pp + judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[1], PLACE_AT[1] + 1, PLACE_AT[1]])
        return "seed: not healthy yet before S8: healthy, after an ended upload", came_of(ex), p + b.disk_problems()
    b.case("try-not-healthy", c_not_healthy)

    def c_line():
        pos = tw.mark()
        tw.typed("x", pos)
        tw.quiet()
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, b"hand: line")
        tw.type("\b")
        tw.quiet()
        return "hand: line on the owner's line", came_of(ex), p + judge_writes(tw.ev(i0, tw.sync()), [])
    b.case("try-line", c_line)

    def c_not_now():
        sha = hashlib.sha256(b"M").digest()
        plant_now(b, RECORD_AT[1], rec_pack(2, 0, 2, 2, 1, sha))
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, b"seed: not now")
        plant_now(b, RECORD_AT[0], rec_pack(3, 0, 3, 2, 1, sha))
        return "seed: not now with the newest trying", came_of(ex), p + judge_writes(tw.ev(i0, tw.sync()), [])
    b.case("try-not-now", c_not_now)

    def c_healthy():
        if not tw.wait_line_n(rb"S8: healthy", 1, 90):
            return "S8: healthy", "none in 90 s", ["no health mark"]
        i0 = tw.sync()
        want = b"seed: try a 00000004"
        ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, want)
        p += judge_writes(tw.ev(i0, tw.sync()), [RECORD_AT[1]])
        b.expect(RECORD_AT[1], rec_pack(4, 0, 1, 1, 1, hashlib.sha256(b"M").digest()))
        return want.decode() + " after the health mark (the newest failed)", came_of(ex), p
    b.case("try-healthy", c_healthy)

    def c_pending():
        tw.wait_line_n(rb"order: restart\r\n", 1, 5)
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, b"seed: not now")
        return "seed: not now while the restart is pending (its 3 s)", came_of(ex), p + \
            judge_writes(tw.ev(i0, tw.sync()), [])
    b.case("try-pending", c_pending)
    tw.kill()
    b.case("disk", lambda: ("the whole disk (the notes store may gain the boot's notes)", "compared", b.disk_problems()))


def five_boot(kind):
    """5.4, the five minutes held back by the owner (ruling 35): 'line', their text on the prompt line from
    290 s to 320 s; 'keys', a mouse move every second from 293 s to 318 s."""
    def fn(b):
        s = b.ctx["seeds"]
        data = s["pad"]
        sha = hashlib.sha256(data).digest()
        plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
        plant.update(place_sectors(1, data))
        tw = standin_make(b, ho(b, 1, True, 3, "try", data), plant=plant)
        r = tw.wait_line_n(READY, 1, 5)
        t_ready = tw.time_at(r.end() - 1) if r else time.time()
        rx = rb"seed: not kept [0-9a-f]{8}\r\n"
        holds, early = [], None

        def until(t):
            return tw.wait_line_n(rx, 1, max(0.0, t_ready + t - time.time()))
        if kind == "line":
            early = until(290)
            if not early:
                pos = tw.mark()
                tw.typed("x", pos)
                t_from = time.time() - t_ready
                early = until(320)
                tw.key("backspace")
                holds = [(t_from, time.time() - t_ready)]
        else:
            early = until(293)
            t = 293
            while not early and t <= 318:
                tw.mouse(3, 0)
                t += 1
                early = until(t)
        last = tw.last_human if tw.last_human else None
        nk = early or tw.wait_line_n(rx, 1, 40)

        def c_five():
            t = tw.time_at(nk.end() - 1) if nk else None
            p = judge_five(t_ready, t, holds, last)
            return "seed: not kept held back by the owner's %s, then at the first turn after" % kind, \
                ("%.1f s after the ready line" % (t - t_ready)) if nk else "none", p
        b.case("five", c_five)

        def c_restart():
            p = [] if tw.wait_line_n(rb"order: restart\r\n", 1, 10) else ["no order: restart"]
            p += [] if tw.wait_line_n(rb"standin: alive", 2, 60) else ["no restart"]
            return "order: restart, then the restart", "-", p
        b.case("restart", c_restart)
        tw.kill()
        b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))
    return fn


SEED_ORDERS = ("seed begin", "seed put", "seed end", "seed try", "seed keep")


def order_line(order, seq=1):
    return {"seed begin": ch.o_begin(1, shahex(b"M")), "seed put": ch.o_put(0, bytes(SECTOR)),
            "seed end": ch.o_word(b"seed end"), "seed try": ch.o_word(b"seed try"), "seed keep": ch.o_keep(seq)}[order]


def refuse_off_boot(b):
    """HANDS.md 4 for each seed order with hands off: hand: ? first, then hand: off; facts answered; hand: off
    over a sitting too."""
    tw = standin_make(b, ho(b), HANDS_OFF)
    b.case("q-before-off", orders_case(b, tw, [(spoilt(order_line(o)), o, 0 if o == "seed put" else None, b"hand: ?")
                                               for o in SEED_ORDERS], "hand: ? to each damaged seed order"))
    b.case("off-each", orders_case(b, tw, [(order_line(o), o, 0 if o == "seed put" else None, b"hand: off")
                                           for o in SEED_ORDERS], "hand: off to each seed order"))
    b.case("facts-off", lambda: facts_case(tw, {"hands": "off", "seq": "00000001"}))

    def c_sitting():
        pos = tw.mark()
        tw.type("! trial\n")
        time.sleep(1.0)
        tw.quiet()
        c = orders_case(b, tw, [(order_line(o), o, 0 if o == "seed put" else None, b"hand: off")
                                for o in SEED_ORDERS], "hand: off, not busy, in a sitting")()
        tw.type("\x1b")
        return c
    b.case("off-over-sitting", c_sitting)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def human_now(tw):
    """A mouse move, then facts until it says human yes (5.3): the owner's byte has reached the seed before the
    next line goes, with no fixed wait. facts is never busy and changes nothing."""
    tw.mouse(2, 0)
    end = time.time() + 3.0
    while time.time() < end:
        ex, text = facts_now(tw)
        d = ch.read_facts(text)
        if d and d["human"] == "yes":
            return True
    return False


def refuse_human_boot(b):
    """HANDS.md 4: a human byte less than 5,000 ms ago: hand: busy to begin, put, end and try; keep is not
    busy (its own refusal); hand: ? before busy."""
    tw = standin_make(b, ho(b))

    def c_busy():
        i0 = tw.sync()
        p, came = [], []
        for o in SEED_ORDERS[:4]:
            human_now(tw)
            ex, pp = ask(tw, order_line(o), o, 0 if o == "seed put" else None, b"hand: busy")
            came.append(came_of(ex)[:20])
            p += ["%s: %s" % (o, x) for x in pp]
        return "hand: busy to begin, put, end, try after a mouse move", "; ".join(came), p + \
            judge_writes(tw.ev(i0, tw.sync()), [])
    b.case("busy-each", c_busy)

    def c_keep():
        human_now(tw)
        ex, p = ask(tw, order_line("seed keep"), "seed keep", None, b"seed: not now")
        human_now(tw)
        ex2, p2 = ask(tw, spoilt(order_line("seed try")), "seed try", None, b"hand: ?")
        return "keep after a mouse move: its own seed: not now (never busy); a damaged try: hand: ?", came_of(ex), p + p2
    b.case("keep-not-busy", c_keep)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def refuse_sitting_boot(b):
    """HANDS.md 4: in a sitting begin, put, end and try are hand: busy; seed keep is not, and keeps."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    tw = standin_make(b, ho(b, 1, True, 3, "try", data), plant=plant)

    def c_busy():
        pos = tw.mark()
        tw.typed("! trial\n", pos)
        time.sleep(1.0)
        tw.quiet()
        return orders_case(b, tw, [(order_line(o), o, 0 if o == "seed put" else None, b"hand: busy")
                                   for o in SEED_ORDERS[:4]], "hand: busy to begin, put, end, try in a sitting")()
    b.case("busy-sitting", c_busy)

    def c_keep():
        i0 = tw.sync()
        ex0, p = ask(tw, spoilt(ch.o_keep(3)), "seed keep", None, b"hand: ?")
        want = b"seed: kept a 00000004"
        ex, pp = ask(tw, ch.o_keep(3), "seed keep", None, want)
        ev = tw.ev(i0, tw.sync())
        p += pp + judge_writes(ev, [RECORD_AT[1]]) + judge_flush(ev, RECORD_AT[1], want)
        b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
        tw.type("\x1b")
        return "in a sitting: a damaged keep hand: ?, then " + want.decode(), came_of(ex), p + b.disk_problems()
    b.case("keep-in-sitting", c_keep)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def none_boot(variant):
    """7.6 and 8.7: seed: none to every seed order, nothing written; no copy read through disk_gate where the
    handoff names no partition or another one."""
    def fn(b):
        s = b.ctx["seeds"]
        if variant == "nohandoff":
            tw = standin_make(b, None, install=False)
        elif variant == "held":
            tw = standin_make(b, ho(b, first=0, sectors=0, why="trying", seq=5))
        elif variant == "sector0":
            tw = standin_make(b, ho(b), spoil0=True)
        elif variant == "otherpart":
            tw = standin_make(b, ho(b, first=NOTES_FIRST, sectors=STORE_SECTORS))
        else:
            tw = standin_make(b, ho(b), plant={RECORD_AT[0]: Z, RECORD_AT[1]: Z})
        i_ready = tw.sync()
        if variant == "nohandoff":
            def c_busy():
                human_now(tw)
                ex, p = ask(tw, order_line("seed begin"), "seed begin", None, b"hand: busy")
                human_now(tw)
                ex2, p2 = ask(tw, order_line("seed keep"), "seed keep", None, b"seed: none")
                tw.quiet()
                return "hand: busy before seed: none; keep, never busy: seed: none", came_of(ex), p + p2
            b.case("busy-before-none", c_busy)
        b.case("none-each", orders_case(b, tw, [(order_line(o), o, 0 if o == "seed put" else None, b"seed: none")
                                                for o in SEED_ORDERS], "seed: none to each seed order, nothing written"))
        if variant in ("held", "otherpart", "nohandoff"):
            first = NOTES_FIRST if variant == "otherpart" else ESP_FIRST
            b.case("no-copy-read", lambda: ("no record copy read after the ready line", "-",
                                            judge_no_copy_read(tw.ev(i_ready, tw.sync()), first)))
        tw.kill()
        b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))
    return fn


def place_boot(started):
    """5.4: seed begin's place, for the good places the record names (planted afresh), from a start at file,
    a or b: HANDS.md 10's beginplace examples in the twin."""
    def fn(b):
        s = b.ctx["seeds"]
        tw = standin_make(b, ho(b, started, False, 1, "good"))
        seq = [1]
        goods = {0: (0, 3, 1), 1: (1, 2, 0), 2: (1, 3)}[started]

        def c():
            p, came = [], []
            for g in goods:
                seq[0] += 1
                plant_now(b, RECORD_AT[seq[0] % 2], rec_pack(seq[0], g, 0))
                want_p = begin_place(g, started)
                i0 = tw.sync()
                ex, pp = ask(tw, ch.o_begin(1, shahex(b"M")), "seed begin", None,
                             b"seed: begin %s 0001" % NAMES[want_p].encode())
                came.append(came_of(ex)[:22])
                p += ["good %s: %s" % (NAMES[g], x) for x in pp + judge_writes(tw.ev(i0, tw.sync()), [PLACE_AT[want_p]])]
            return "seed begin's place for good %s, started from %s" % ("/".join(NAMES[g] for g in goods), NAMES[started]), \
                "; ".join(came), p + b.disk_problems()
        b.case("begin-place", c)
        tw.kill()
        b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))
    return fn


def plant_sector_boot(b):
    """Point 1's own proof, in the twin: the comparison after a case sees one changed sector, wherever it lies."""
    tw = standin_make(b, ho(b))
    b.case("facts", lambda: facts_case(tw, {"place": "file", "try": "no"}))
    tw.kill()

    def c():
        p = []
        for lba in (HOME_FIRST + 40, ESP_FIRST + PLACE_AT[2] + 7, ESP_FIRST + 9000, ESP_FIRST + RECORD_AT[0], 1100000):
            with open(b.disk, "r+b") as fh:
                fh.seek(lba * SECTOR + 17)
                old = fh.read(1)
                fh.seek(lba * SECTOR + 17)
                fh.write(bytes([old[0] ^ 0x01]))
            got = b.disk_problems()
            with open(b.disk, "r+b") as fh:
                fh.seek(lba * SECTOR + 17)
                fh.write(old)
            if len(got) != 1 or region(lba) not in got[0]:
                p.append("a byte flipped at %s: the comparison said %r" % (region(lba), got))
        clean = b.disk_problems()
        if clean:
            p.append("restored, the comparison still says %r" % clean)
        return "one flipped byte in the home store, place b, the file system, the newest copy and free space, each " \
               "seen alone", "%d planted" % 5, p
    b.case("sees-one-sector", c)

# ============================================================ the boots' list =


def chooser_examples():
    return [w for w, _ in doc_chooser_examples()[1]]


def specs():
    out = []
    for i, words in enumerate(chooser_examples(), 1):
        out.append(Spec("ex%02d" % i, "chooser", "6", EX_CASES, ex_boot(words)))
    out += [
        Spec("flush", "chooser", "6", EX_CASES[:4] + ["flush", "disk"], ex_boot("r0=1:file:settled r1=2:file:try:a place=a",
                                                                                 build="flush")),
        Spec("mem8g", "chooser", "6", EX_CASES, ex_boot("r0=1:file:settled r1=2:file:try:a place=a", mem="8G")),
        Spec("big-a", "chooser", "6", EX_CASES, planted_boot("big-a")),
        Spec("big-b", "chooser", "6", EX_CASES, planted_boot("big-b")),
        Spec("big-c", "chooser", "6", EX_CASES, planted_boot("big-c")),
        Spec("file-over", "chooser", "6", EX_CASES, planted_boot("file-over")),
        Spec("header-over", "chooser", "6", EX_CASES, planted_boot("header-over")),
        Spec("one-byte-try", "chooser", "6", EX_CASES, planted_boot("one-byte-try")),
        Spec("range", "chooser", "6", EX_CASES, planted_boot("range")),
    ]
    for name in BAD_FIELDS + ("equal", "max-settled", "max-try"):
        out.append(Spec("rec-" + name, "chooser", "6", EX_CASES, field_boot(name)))
    out += [
        Spec("hang1", "chooser", "6", ["first", "reset", "second", "seed", "disk"], hang_boot("hang1"), weight=9),
        Spec("hang6", "chooser", "6", ["first", "reset", "second", "seed", "disk"], hang_boot("hang6"), weight=4),
        Spec("fault", "chooser", "6", ["first", "reset", "second", "seed", "disk"], hang_boot("fault")),
        Spec("kill-z1", "chooser", "6", EX_CASES[:4] + ["killed", "next", "disk"], z1_boot),
        Spec("kill-f1", "chooser", "6", KILL_CASES, kill_boot("f1")),
        Spec("road", "both", "6+7", ROAD_CASES, road_boot, weight=3),
    ]
    for st in ("w1", "put0", "putlast", "end", "try", "c1", "keep"):
        out.append(Spec("kill-" + st, "both", "6+7", KILL_CASES, kill_boot(st), weight=2))
    out += [
        Spec("never-kept", "both", "6+7", ["start1", "five", "start2", "facts2", "disk"], never_kept_boot, weight=30),
        Spec("lost", "both", "6+7", ["start1", "begin", "puts", "end", "end-twice", "try-dropped", "keep-dropped", "disk"],
             lost_boot("dropped"), weight=2),
        Spec("lost-q", "both", "6+7", ["start1", "begin", "puts", "end", "try-q", "try-again", "start2", "keep-q",
                                       "keep-again", "disk"], lost_boot("q"), weight=2),
        Spec("upload", "seed", "7", UPLOAD_CASES, upload_boot, ("standin",), weight=2),
        Spec("big-upload", "seed", "7", ["begin-big", "puts-big", "end-big", "disk"], big_upload_boot, ("standin",), 4),
        Spec("keep", "seed", "7", ["facts-trying", "keep-wrong-seq", "keep", "keep-again", "facts-kept", "begin-after",
                                   "disk"], keep_boot, ("standin",)),
        Spec("keep-refusals", "seed", "7", ["keep-other-place", "keep-not-trying", "keep-right", "disk"],
             keep_refusals_boot, ("standin",)),
        Spec("keep-no-try", "seed", "7", ["keep-no-try", "disk"], keep_no_try_boot, ("standin",)),
        Spec("try-refusals", "seed", "7", ["try-order", "try-not-healthy", "try-line", "try-not-now", "try-healthy",
                                           "try-pending", "disk"], try_refusals_boot, ("standin",), weight=8),
        Spec("five-line", "seed", "7", ["five", "restart", "disk"], five_boot("line"), ("standin",), weight=30),
        Spec("five-keys", "seed", "7", ["five", "restart", "disk"], five_boot("keys"), ("standin",), weight=30),
        Spec("refuse-off", "seed", "7", ["q-before-off", "off-each", "facts-off", "off-over-sitting", "disk"],
             refuse_off_boot, ("standin",)),
        Spec("refuse-human", "seed", "7", ["busy-each", "keep-not-busy", "disk"], refuse_human_boot, ("standin",)),
        Spec("refuse-sitting", "seed", "7", ["busy-sitting", "keep-in-sitting", "disk"], refuse_sitting_boot,
             ("standin",)),
        Spec("none-nohandoff", "seed", "7", ["busy-before-none", "none-each", "no-copy-read", "disk"],
             none_boot("nohandoff"), ("standin",)),
        Spec("none-held", "seed", "7", ["none-each", "no-copy-read", "disk"], none_boot("held"), ("standin",)),
        Spec("none-sector0", "seed", "7", ["none-each", "disk"], none_boot("sector0"), ("standin",)),
        Spec("none-otherpart", "seed", "7", ["none-each", "no-copy-read", "disk"], none_boot("otherpart"), ("standin",)),
        Spec("none-norecord", "seed", "7", ["none-each", "disk"], none_boot("norecord"), ("standin",)),
        Spec("place-file", "seed", "7", ["begin-place", "disk"], place_boot(0), ("standin",)),
        Spec("place-a", "seed", "7", ["begin-place", "disk"], place_boot(1), ("standin",)),
        Spec("place-b", "seed", "7", ["begin-place", "disk"], place_boot(2), ("standin",)),
        Spec("rec-fields", "seed", "7", ["facts-fields", "disk"], rec_fields_boot, ("standin",)),
        Spec("plant-sector", "seed", "gate", ["facts", "sees-one-sector"], plant_sector_boot, ("standin",)),
    ]
    return out


# ============================================================ offline ========


def hands_kwargs(faults, refuse, kw):
    """This checker's faults and keywords as hands.py's chooser takes them."""
    unread = {s for s in faults if UNREAD in kinds(faults, s)}
    flaky = {s for s in faults if FLAKY in kinds(faults, s)}
    bad = {s for s in faults if NOWRITE in kinds(faults, s)}
    return {"unread": unread, "flaky": flaky, "badwrite": bad, "refuse": set(refuse),
            "note_lost": kw.get("note") == "lost", "file_ok": kw.get("file_state", "ok") == "ok",
            "sector0_ok": kw.get("sector0", True)}


def hands_text(disk, faults, refuse, kw):
    ln, writes, ev, held = hands.chooser(dict(disk), **hands_kwargs(faults, refuse, kw))
    return "%s; writes %s%s%s" % (ln, " ".join(str(w) for w in writes) or "none", "; evidence cleared" if ev else "",
                                  "; held: no partition" if held else "")


def draw_state(rng):
    """A drawn disk and firmware for the sweep: record copies valid, spoilt, zero or unreadable, places whole,
    another seed's, half written or empty, reads and writes that fail, refusals, a missing file, sector 0."""
    seed, other = b"the seed in its place", b"another seed"
    sha = hashlib.sha256(seed).digest()
    disk, faults, refuse = {}, {}, set()
    kw = {"file_state": "ok", "sector0": True, "note": None}
    for s in RECORD_AT:
        k = rng.random()
        if k < 0.15:
            continue
        good, state = rng.randrange(4), rng.randrange(4)
        tp = 0 if state == 0 else rng.choice([p for p in (1, 2, 3) if p != good])
        rec = rec_pack(rng.randrange(1, 9), good, state, tp, len(seed) if tp else 0, sha if tp else bytes(32))
        if k < 0.25:
            rec = rec[:508] + bytes(4)
        disk[s] = rec
        r = rng.random()
        if r < 0.12:
            faults[s] = (UNREAD,) if rng.random() < 0.6 else (UNREAD, NOWRITE)
        elif r < 0.2:
            faults[s] = (FLAKY,)
    for p in (1, 2, 3):
        k = rng.random()
        if k < 0.45:
            disk.update(place_sectors(p, seed))
        elif k < 0.55:
            disk.update(place_sectors(p, other))
        elif k < 0.6:
            disk[PLACE_AT[p]] = hdr_pack(p, seed)
        if rng.random() < 0.08:
            faults[PLACE_AT[p] + 1] = (UNREAD,)
        if rng.random() < 0.15:
            refuse.add(p)
    if rng.random() < 0.1:
        kw["note"] = "lost"
    if rng.random() < 0.08:
        kw["file_state"] = "missing"
    if rng.random() < 0.05:
        kw["sector0"] = False
    return disk, faults, refuse, kw


def known_difference(disk, faults):
    """HANDS.md 8.2 rule 2 says a held chooser 'writes nothing more'; hands.py's model still zeroes a second
    unreadable copy after the first zeroing failed. The sweep counts those states apart (reported)."""
    bad = [s for s in RECORD_AT if UNREAD in kinds(faults, s)]
    return len(bad) == 2 and NOWRITE in kinds(faults, bad[0])


TABLE_84 = [
    # (the stop, what the disk holds, the next start: what, why), HANDS.md 8.4 and the plan's section 3
    ("W1: the new place's header zeroed", "w1", "file", "good"),
    ("W2: the first seed sector", "w2", "file", "good"),
    ("W145: the last seed sector", "w145", "file", "good"),
    ("W146: the place's header (whole, not tried)", "w146", "file", "good"),
    ("W147 half written", "w147h", "file", "good"),
    ("W147 whole: rule 5", "w147", "a", "try"),
    ("Z1: a copy unreadable, zeroed either way", "z1", "file", "good"),
    ("C1 half written: rule 5 and 6 again", "c1h", "a", "try"),
    ("C1 whole, stopped later: rule 4", "c1", "file", "trying"),
    ("F1's record half written: rule 4 again", "f1h", "file", "trying"),
    ("F1's record whole, the header not zeroed: the good one", "f1r", "file", "good"),
    ("F1 whole: the good one", "f1", "file", "good"),
    ("K1 half written: trying, rule 4, the old good one", "k1h", "file", "trying"),
    ("K1 whole: the new one from now on", "k1", "a", "good"),
]


def table_disk(stage):
    seed = b"the seed in its place"
    sha = hashlib.sha256(seed).digest()
    d = {RECORD_AT[0]: rec_pack(1, 0, 0)}
    whole = place_sectors(1, seed)
    faults = {}
    if stage == "w1":
        d[2048] = Z
    elif stage == "w2":
        d[2049] = whole[2049]
    elif stage == "w145":
        d.update({k: v for k, v in whole.items() if k != 2048})
    elif stage == "w146":
        d.update(whole)
    else:
        d.update(whole)
        tryrec = rec_pack(2, 0, 1, 1, len(seed), sha)
        trying = rec_pack(3, 0, 2, 1, len(seed), sha)
        failed = rec_pack(4, 0, 3, 1, len(seed), sha)
        kept = rec_pack(4, 1, 0)
        half = lambda new, old: new[:256] + old[256:]
        if stage == "w147h":
            d[RECORD_AT[1]] = half(tryrec, Z)
        elif stage == "w147":
            d[RECORD_AT[1]] = tryrec
        elif stage == "z1":
            d[RECORD_AT[1]] = rec_pack(9, 0, 0)
            faults[RECORD_AT[1]] = (UNREAD,)
        elif stage == "c1h":
            d[RECORD_AT[1]] = tryrec
            d[RECORD_AT[0]] = half(trying, d[RECORD_AT[0]])
        elif stage in ("c1", "f1h", "f1r", "f1", "k1h", "k1"):
            d[RECORD_AT[1]] = tryrec
            d[RECORD_AT[0]] = trying
            if stage == "f1h":
                d[RECORD_AT[1]] = half(failed, tryrec)
            elif stage in ("f1r", "f1"):
                d[RECORD_AT[1]] = failed
                if stage == "f1":
                    d[2048] = Z
            elif stage == "k1h":
                d[RECORD_AT[1]] = half(kept, tryrec)
            elif stage == "k1":
                d[RECORD_AT[1]] = kept
    return d, faults


def offline_judges(g, f, work):
    """Every twin judge with a right and wrong transcript, disk or order of writes (point 7)."""
    line = b"BdsDxe: loading\r\nchooser: start file try no seq 00000001 why good\r\nS7: alive\r\n"
    g("judge_line: the right line", judge_line(line, 1, "chooser: start file try no seq 00000001 why good"))
    f("judge_line: another seq", judge_line(line, 1, "chooser: start file try no seq 00000002 why good"))
    f("judge_line: another why", judge_line(line.replace(b"why good", b"why record"), 1,
                                             "chooser: start file try no seq 00000001 why good"))
    f("judge_line: no line", judge_line(b"S7: alive\r\n", 1, "chooser: start file try no seq 00000001 why good"))
    f("judge_line: the second start missing", judge_line(line, 2, "chooser: start file try no seq 00000001 why good"))
    fl = b"chooser: flush 0000000000000000\r\nchooser: start a try yes seq 00000003 why try\r\n"
    g("judge_flush_line: after FlushBlocks, success", judge_flush_line(fl, 1))
    g("judge_flush_line: EFI_UNSUPPORTED", judge_flush_line(fl.replace(b"0000000000000000", b"8000000000000003"), 1))
    f("judge_flush_line: none", judge_flush_line(fl.split(b"\n", 1)[1], 1))
    f("judge_flush_line: twice", judge_flush_line(fl.split(b"\n", 1)[0] + b"\n" + fl, 1))
    f("judge_flush_line: an error status", judge_flush_line(fl.replace(b"0000000000000000", b"8000000000000007"), 1))
    W = lambda ps, n=1: (0.0, "W", ESP_FIRST + ps, n)
    R = lambda ps, n=1: (0.0, "R", ESP_FIRST + ps, n)
    g("judge_writes: a begin's one write", judge_writes([W(2048)], [2048]))
    g("judge_writes: puts in their order, the notes store beside", judge_writes(
        [W(2049), (0.0, "W", NOTES_FIRST + 9, 1), W(2050)], [2049, 2050]))
    f("judge_writes: a write missing", judge_writes([], [2048]))
    f("judge_writes: an extra write", judge_writes([W(2048), W(2049)], [2048]))
    f("judge_writes: the wrong order", judge_writes([W(2050), W(2049)], [2049, 2050]))
    f("judge_writes: a write in the home store", judge_writes([W(2048), (0.0, "W", HOME_FIRST + 3, 1)], [2048]))
    f("judge_writes: a reserved sector outside 7.5", judge_writes([W(100)], []))
    f("judge_writes: the file system", judge_writes([W(9000)], []))
    f("judge_writes: the tables", judge_writes([(0.0, "W", 1, 1)], []))
    f("judge_writes: the good place", judge_writes([W(2048), W(4097)], [2048, 4097], {"the good place": range(4096, 6144)}))
    f("judge_writes: the newest copy", judge_writes([W(1024)], [1024], {"the newest copy": [1024]}))
    f("judge_writes: two sectors in one transfer where one is allowed", judge_writes([W(1032, 2)], [1032]))
    g("judge_no_io: none", judge_no_io([W(1024)], {2048}))
    f("judge_no_io: a read of the place", judge_no_io([R(2049)], {2049}))
    g("judge_no_copy_read: none", judge_no_copy_read([R(0), R(2049)]))
    f("judge_no_copy_read: copy 1 read", judge_no_copy_read([R(1032)]))
    f("judge_no_copy_read: the other partition's copy read", judge_no_copy_read([(0.0, "R", NOTES_FIRST + 1024, 1)],
                                                                             NOTES_FIRST))
    kept = b"seed: kept a 00000004 22de2ac3\r\n"
    S = lambda bs: [(0.0, "S", c, None) for c in bs]
    good_ev = [W(1032), R(1032), (0.0, "C", 0xEA, None)] + S(kept)
    g("judge_flush: write, read back, flush, answer", judge_flush(good_ev, 1032, b"seed: kept a 00000004"))
    g("judge_flush: FLUSH CACHE (0xE7)", judge_flush([W(1032), (0.0, "C", 0xE7, None)] + S(kept), 1032,
                                                     b"seed: kept a 00000004"))
    f("judge_flush: the flush after the answer", judge_flush([W(1032)] + S(kept) + [(0.0, "C", 0xEA, None)], 1032,
                                                             b"seed: kept a 00000004"))
    f("judge_flush: no flush", judge_flush([W(1032)] + S(kept), 1032, b"seed: kept a 00000004"))
    f("judge_flush: a write after the flush", judge_flush([W(1032), (0.0, "C", 0xEA, None), W(1024)] + S(kept), 1032,
                                                          b"seed: kept a 00000004"))
    f("judge_flush: the record never written", judge_flush([(0.0, "C", 0xEA, None)] + S(kept), 1032,
                                                           b"seed: kept a 00000004"))
    arm = [(0x8, 0x800), (0x12, 100), (0x4, 8), (0x6, 2), (0x6, 4), (0x0, 1), (0x8, 0)]
    ev = [(0x6, 2), (0x6, 4), (0x4, 8), (0x8, 0x800)]
    g("judge_tco: armed with 100", judge_tco(arm, True, False, False))
    f("judge_tco: armed with 25", judge_tco([(a, 25 if a == 0x12 else v) for a, v in arm], True, False, False))
    f("judge_tco: no reload", judge_tco([x for x in arm if x != (0, 1)], True, False, False))
    f("judge_tco: never unhalted", judge_tco(arm[:-1], True, False, False))
    f("judge_tco: not armed for a try", judge_tco([], True, False, False))
    g("judge_tco: refused load, halted again", judge_tco(arm + [(0x8, 0x800)], True, False, True))
    f("judge_tco: refused load, left running", judge_tco(arm, True, False, True))
    g("judge_tco: the evidence cleared, then halted", judge_tco(ev, False, True, False))
    f("judge_tco: TIMEOUT not cleared", judge_tco([x for x in ev if x != (0x4, 8)], False, True, False))
    f("judge_tco: BOOT_STS before SECOND_TO_STS", judge_tco([(6, 4), (6, 2), (4, 8), (8, 0x800)], False, True, False))
    f("judge_tco: cleared, not halted", judge_tco(ev[:3], False, True, False))
    f("judge_tco: armed on a start that is no try", judge_tco(arm, False, False, False))
    g("judge_tco: nothing on a plain start", judge_tco([], False, False, False))
    g("judge_reset: 120 s", judge_reset(10.0, 130.0, RESET_100))
    f("judge_reset: 60 s (armed with 50)", judge_reset(10.0, 70.0, RESET_100))
    f("judge_reset: 300 s (the firmware's watchdog, not the TCO)", judge_reset(10.0, 310.0, RESET_100))
    f("judge_reset: none", judge_reset(10.0, None, RESET_100))
    g("judge_five: at 300.5 s", judge_five(0.0, 300.5))
    f("judge_five: at 290 s", judge_five(0.0, 290.0))
    f("judge_five: at 310 s with nothing holding it", judge_five(0.0, 310.0))
    f("judge_five: never", judge_five(0.0, None))
    g("judge_five: after the owner's line (290-320 s) and 5 s", judge_five(0.0, 325.5, [(290.0, 320.0)], 320.0))
    f("judge_five: while the owner's line held text", judge_five(0.0, 301.0, [(290.0, 320.0)], 290.0))
    f("judge_five: 2 s after the owner's key", judge_five(0.0, 322.0, [(290.0, 320.0)], 320.0))
    g("judge_five: keys to 318 s, then at 323.4 s", judge_five(0.0, 323.4, (), 318.0))
    f("judge_five: keys to 318 s, yet at 319 s", judge_five(0.0, 319.0, (), 318.0))
    g("judge_same_bytes: the same line", judge_same_bytes(b"seed: end a 1 2", b"seed: end a 1 2"))
    f("judge_same_bytes: another line", judge_same_bytes(b"seed: end a 1 2", b"seed: end b 1 2"))
    g("judge_evidence_seed: no recovery", judge_evidence_seed(b"S8: sha256 ok\r\nS7: keyboard ready\r\n"))
    f("judge_evidence_seed: S8: recovery i8042 watchdog", judge_evidence_seed(b"S8: recovery i8042 watchdog\r\n"))
    # transcripts of answers, judged by checkhands' judge_answer with this gate's wants
    mk = lambda text: ch.made_exchange([ch.sealed(text)])
    g("transcript: seed: begin a 00a0", ch.judge_answer(mk(b"seed: begin a 00a0"), "seed begin", None, b"seed: begin a 00a0"))
    f("transcript: begin in b, not a", ch.judge_answer(mk(b"seed: begin b 00a0"), "seed begin", None, b"seed: begin a 00a0"))
    f("transcript: begin's count in decimal", ch.judge_answer(mk(b"seed: begin a 0160"), "seed begin", None,
                                                              b"seed: begin a 00a0"))
    f("transcript: an unsealed answer", ch.judge_answer(ch.made_exchange([b"seed: begin a 00a0"]), "seed begin", None,
                                                        b"seed: begin a 00a0"))
    f("transcript: kept with the old seq", ch.judge_answer(mk(b"seed: kept a 00000003"), "seed keep", None,
                                                           b"seed: kept a 00000004"))
    f("transcript: a put answered with another number", ch.judge_answer(mk(b"seed: put 0004"), "seed put", 3,
                                                                        b"seed: put 0003"))
    f("transcript: two answers to one line", ch.judge_answer(ch.made_exchange([ch.sealed(b"seed: put 0003")] * 2),
                                                             "seed put", 3, b"seed: put 0003"))
    f("transcript: hand: busy where seed: none", ch.judge_answer(mk(b"hand: busy"), "seed keep", None, b"seed: none"))
    fx = ch.sealed(b"facts: seed 5 place a try yes sha 718f54c91a341879 seq 00000003 good file state trying screen 078 043 "
                   b"focus prompt app - hands on line none human no health none last --")
    g("transcript: facts trying", ch.judge_facts(ch.opened(fx), {"state": "trying", "seq": "00000003", "place": "a"}))
    f("transcript: facts trying where settled", ch.judge_facts(ch.opened(fx), {"state": "settled"}))
    offline_disk(g, f, work)


def offline_disk(g, f, work):
    """judge_disk on a sparse disk of the twin's size: a right change passes, one flipped byte anywhere fails."""
    os.makedirs(work, exist_ok=True)
    base = os.path.join(work, "base.img")
    with open(base, "wb") as fh:
        fh.truncate(N_DISK * SECTOR)
        for lba, mark in bootdisk.MARKS.items():
            fh.seek(lba * SECTOR)
            fh.write(mark.ljust(SECTOR, b"\0"))
        for k, t in enumerate(["one", "two", "three"], 1):
            fh.seek((NOTES_FIRST + k) * SECTOR)
            fh.write(checknotes.expected_record(k, t))
        fh.seek((HOME_FIRST + 5) * SECTOR)
        fh.write(b"H" * SECTOR)
        fh.seek((ESP_FIRST + RECORD_AT[0]) * SECTOR)
        fh.write(rec_pack(1, 0, 0))
        fh.seek((ESP_FIRST + 9000) * SECTOR)
        fh.write(b"F" * SECTOR)
    act = os.path.join(work, "actual.img")

    def with_change(changes, overlay):
        reflink(base, act)
        with open(act, "r+b") as fh:
            for lba, data in changes.items():
                fh.seek(lba * SECTOR)
                fh.write(data)
        return judge_disk(act, base, {k: v for k, v in overlay.items()})
    hdr = hdr_pack(1, b"x")
    g("judge_disk: nothing changed", with_change({}, {}))
    g("judge_disk: a header written where expected", with_change({ESP_FIRST + 2048: hdr}, {ESP_FIRST + 2048: hdr}))
    g("judge_disk: zeros written over zeros", with_change({ESP_FIRST + 2048: Z}, {ESP_FIRST + 2048: Z}))
    f("judge_disk: an expected write missing", with_change({}, {ESP_FIRST + 2048: hdr}))
    f("judge_disk: another header than expected", with_change({ESP_FIRST + 2048: hdr_pack(1, b"y")},
                                                              {ESP_FIRST + 2048: hdr}))
    g("judge_disk: a note added after the last", with_change({NOTES_FIRST + 4: checknotes.expected_record(4, "four")}, {}))
    f("judge_disk: a note changed", with_change({NOTES_FIRST + 2: checknotes.expected_record(2, "tw0")}, {}))
    for name, lba in (("the home store", HOME_FIRST + 5), ("place b's header", ESP_FIRST + 4096),
                      ("the file system", ESP_FIRST + 9000), ("the newest copy", ESP_FIRST + 1024),
                      ("free space", 1100000), ("the tables", 1)):
        with open(base, "rb") as fh:
            fh.seek(lba * SECTOR)
            old = fh.read(SECTOR)
        flipped = old[:17] + bytes([old[17] ^ 1]) + old[18:]
        p = with_change({lba: flipped}, {})
        f("judge_disk: one byte flipped in %s" % name, p)
        if p and region(lba) not in p[0]:
            f("judge_disk: names the sector it saw in %s" % name, [])


def offline():
    """The offline part: every check one line."""
    work = os.path.join(OUT, "offline")
    os.makedirs(work, exist_ok=True)

    def g(name, problems, item=None):
        result("offline/" + name, not problems, "it to pass", "; ".join(problems)[:200] or "passed", problems, item)

    def f(name, problems, item=None):
        result("offline/" + name, bool(problems), "it to fail", "it failed: %s" % (problems[0][:100] if problems else
               "nothing"), [] if problems else ["a wrong one passed"], item)
    rows, examples = doc_chooser_examples()
    g("HANDS.md has 25 chooser examples", [] if len(examples) == 25 else ["%d" % len(examples)])
    for words, text in examples:
        try:
            disk, faults, refuse, kw = parse_words(words)
            got = model_text(model_chooser(disk, faults, refuse, **kw))
        except Exception as exc:   # noqa: BLE001
            got = "an error: %s" % exc
        g("the model: %s" % words, [] if got == text else ["the model says %r; HANDS.md %r" % (got, text)])
        ht = hands.run_case(words)
        g("hands.py's model: %s" % words, [] if ht == got else ["hands.py says %r" % ht])
    rng = random.Random(95)
    differ, known, n = [], 0, 4000
    for _ in range(n):
        disk, faults, refuse, kw = draw_state(rng)
        if known_difference(disk, faults):
            known += 1
            continue
        mine = model_text(model_chooser(disk, faults, refuse, **kw))
        theirs = hands_text(disk, faults, refuse, kw)
        if mine != theirs:
            differ.append((mine, theirs))
    g("hands.py's model agrees on %d drawn states" % (n - known), ["%d differ; first: mine %r, hands.py %r" %
                                                                 (len(differ), differ[0][0], differ[0][1])] if differ else [])
    say("note: %d drawn states left out: both copies unreadable and the first zeroing fails; HANDS.md 8.2 rule 2 "
        "says a held chooser writes nothing more, hands.py's model still tries the second copy" % known)
    for name, stage, what, why in TABLE_84:
        d, fl = table_disk(stage)
        m = model_chooser(d, fl, set())
        g("8.4: %s -> %s, %s" % (name, what, why), [] if (m["what"], m["why"]) == (what, why) else
          ["the model starts %s why %s" % (m["what"], m["why"])])
    for r in rows:
        try:
            if r[0] == "record":
                sha = bytes.fromhex(r[6]) if r[6] != "-" else bytes(32)
                tp = PLACE_OF[r[4]] if r[4] != "-" else 0
                rec = rec_pack(int(r[1]), PLACE_OF[r[2]], STATE_OF[r[3]], tp, int(r[5]), sha)
                g("the record %s" % " ".join(r[1:6]), [] if (rec[:64].hex(), rec[508:].hex()) == (r[7], r[8]) and
                  rec_read(rec) else ["packed differently or not valid"])
            elif r[0] == "header":
                h = hdr_pack(PLACE_OF[r[1]], r[2].encode())
                g("the header of place %s" % r[1], [] if (h[:64].hex(), h[508:].hex()) == (r[3], r[4]) and
                  hdr_read(h, PLACE_OF[r[1]]) else ["packed differently or not valid"])
            elif r[0] == "handoff":
                hb = hand_pack(int(r[1]), int(r[2]), PLACE_OF[r[3]], r[4] == "yes", int(r[5]), WHY_CODE[r[6]],
                               bytes.fromhex(r[7]))
                g("the handoff %s" % " ".join(r[1:7]), [] if hb.hex() == r[8] else ["packed differently"])
            elif r[0] == "beginplace":
                got = NAMES[begin_place(PLACE_OF[r[1]], PLACE_OF[r[2]])]
                g("seed begin's place, good %s started %s" % (r[1], r[2]), [] if got == r[3] else ["%s" % got])
        except Exception as exc:   # noqa: BLE001
            g("the row %s" % " | ".join(r)[:60], ["an error: %s" % exc])
    g("the writable sectors are 7.5's", [] if WRITABLE == set(hands.WRITABLE) else ["they differ from hands.py's"])
    for name in BAD_FIELDS:
        bf = bad_field(name)
        g("7.2: a right CRC over a wrong field (%s) is not valid, here and in hands.py" % name,
          [] if rec_read(bf) is None and hands.read_record(bf) is None and crc32(bf[:508]) == struct.unpack_from(
              "<I", bf, 508)[0] else ["valid to one of them"])
        m = model_chooser({RECORD_AT[0]: bf, RECORD_AT[1]: rec_pack(5, 2, 0), **place_sectors(2, b"s")}, {}, set())
        g("8.2: the newer copy with a wrong %s does not decide" % name,
          [] if m["line"] == "chooser: start b try no seq 00000005 why good" and not m["attempted"] else [m["line"]])
    m = model_chooser({RECORD_AT[0]: rec_pack(5, 1, 0), RECORD_AT[1]: rec_pack(5, 2, 0), **place_sectors(1, b"s"),
                       **place_sectors(2, b"s")}, {}, set())
    g("7.2: equal seqs, copy 0 is the newest", [] if m["what"] == "a" else [m["line"]])
    sha_s = hashlib.sha256(b"s").digest()
    m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(0xFFFFFFFF, 0, 1, 1, 1, sha_s),
                       **place_sectors(1, b"s")}, {}, set())
    g("the biggest seq: the `trying` note wraps to seq 0, not valid, so rule 6 starts the good one, why note "
      "(the nearest reading; HANDS.md does not say)", [] if m["line"] == "chooser: start file try no seq ffffffff why note"
      and m["attempted"] == [1024] else [model_text(m)])
    offline_judges(g, f, work)
    g("test-seeds.md names every test seed", test_seeds_doc())
    bad = assemble_badseeds(os.path.join(OUT, "fixtures"))
    g("the bad seeds assemble (stage9/fixtures/badseed9b.asm)", bad.get("problems", []))
    if "range" in bad:
        rf = pe_facts(bad["range"])
        g("the range seed's header covers 0x10000 to 0xFFFF0000, relocations stripped",
          [] if rf and rf["chars"] & 1 and rf["base"] == 0x10000 and rf["size"] == 0xFFFE0000 else ["%r" % rf])
    for k in ("hang1", "hang6", "fault"):
        if k in bad:
            pf = pe_facts(bad[k])
            g("the %s seed is a PE32+ EFI application the firmware may move" % k,
              [] if pf and pf.get("subsystem") == 10 and not pf["chars"] & 1 else ["%r" % pf])
    builds = build_choosers(os.path.join(OUT, "chooser"))
    g("the chooser's four builds (release, SHOW_FLUSH, PLANT_NOTE, PLANT_FAULTS)",
      builds.get("problems") or judge_chooser_builds(builds), "6")
    g("Ctrl-C inside a print ends the run", ctrl_c_in_print())


def test_seeds_doc():
    try:
        text = open(SEEDS_DOC, encoding="utf-8").read()
    except OSError:
        return ["stage9/test-seeds.md does not exist"]
    return ["test-seeds.md does not name %r" % n for n in TEST_SEED_NAMES if n not in text]


def assemble_badseeds(out):
    os.makedirs(out, exist_ok=True)
    got, p = {}, []
    for k in BADSEEDS:
        path = os.path.join(out, "badseed9b-%s.bin" % k)
        if os.path.exists(path):
            os.remove(path)
        ok, err = nasm(BADSEED_SRC, path, (k.upper(),))
        if ok:
            got[k] = open(path, "rb").read()
        else:
            p.append("%s: %s" % (k, err))
    got["problems"] = p
    return got


def build_choosers(out):
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(CHOOSER_SRC):
        return {"problems": ["stage9/chooser.asm does not exist (item 6)"]}
    got, p = {}, []
    for name, defs in (("release", ()), ("flush", ("SHOW_FLUSH",)), ("note", ("PLANT_NOTE",)),
                       ("faults", ("PLANT_FAULTS",))):
        path = os.path.join(out, "chooser-%s.efi" % name)
        if os.path.exists(path):
            os.remove(path)
        ok, err = nasm(CHOOSER_SRC, path, defs)
        if ok:
            got[name] = open(path, "rb").read()
        else:
            p.append("%s: %s" % (name, err))
    if p:
        got["problems"] = p
    return got

# ============================================================ the run ========

results = []
_lock = threading.Lock()
NUMBERS = {}


def say(line):
    with _lock:
        print(line, flush=True)


def result(name, ok, waited, came, problems, item=None):
    results.append(ok)
    if ok:
        say("case %s: ok" % name)
    else:
        tag = {"6": " [item 6]", "7": " [item 7]", "6+7": " [items 6 and 7]", "gate": " [the gate itself]"}.get(item, "")
        extra = "; ".join(p for p in problems if p not in ("error",))[:400]
        say("case %s: FAIL%s - waited for %s; came %s%s" % (name, tag, waited, came, ("; " + extra) if extra else ""))


def run_boot(spec, ctx):
    """One boot, whatever happens in it: an error outside its cases is that boot's (ruling 59); every case it
    declares gets a line."""
    t0 = time.time()
    b = Boot9(spec, ctx)
    b.twins = []
    orig_start = b.start

    def start(tag="1", mem=None):
        tw = orig_start(tag, mem)
        b.twins.append(tw)
        return tw
    b.start = start
    why = None
    try:
        if os.path.isdir(b.work):
            shutil.rmtree(b.work)
        os.makedirs(b.work)
        spec.fn(b)
    except Dead as exc:
        why = "the seed stopped answering: %s" % exc
    except Exception as exc:   # noqa: BLE001
        why = "an error in the boot: %s: %s" % (type(exc).__name__, exc)
    finally:
        for tw in b.twins:
            tw.kill()
    for c in spec.cases:
        if c not in b.results:
            b.results[c] = (False, "its turn", "not reached: %s" % (why or b.stopped or "the boot ended first"), [])
    if not any(r[0] is False for r in b.results.values()) and os.path.isdir(b.work):
        for f in ("disk.img", "base.img"):
            try:
                os.remove(os.path.join(b.work, f))
            except OSError:
                pass
    return b, time.time() - t0


def twin_part(efi, jobs, only):
    os.makedirs(os.path.join(OUT, "twin"), exist_ok=True)
    data = open(efi, "rb").read()
    say("the seed under test: %s, %d bytes, sha256 %s" % (os.path.relpath(efi, REPO), len(data),
                                                           hashlib.sha256(data).hexdigest()))
    seeds = test_seeds(data)
    bad = assemble_badseeds(os.path.join(OUT, "fixtures"))
    builds = build_choosers(os.path.join(OUT, "chooser"))
    no_chooser = "; ".join(builds.get("problems", [])) or None
    if not no_chooser and judge_chooser_builds(builds):
        no_chooser = "the chooser's builds: %s" % "; ".join(judge_chooser_builds(builds))
    ctx = {"seeds": seeds, "bad": bad, "chooser": builds}
    todo = [s for s in specs() if only is None or s.name in only or "@" + s.group in only]
    runnable, skipped = [], []
    for s in todo:
        if "chooser" in s.needs and no_chooser:
            skipped.append(s)
        elif bad.get("problems") and s.name in BADSEEDS:
            skipped.append(s)
        else:
            runnable.append(s)
    t0 = time.time()
    done = {}
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=jobs)
    futs = {pool.submit(run_boot, s, ctx): s for s in sorted(runnable, key=lambda s: -s.weight)}
    try:
        for fut in concurrent.futures.as_completed(futs):
            s = futs[fut]
            try:
                b, secs = fut.result()
            except Exception as exc:   # noqa: BLE001
                b, secs = Boot9(s, ctx), 0.0
                for c in s.cases:
                    b.results[c] = (False, "the boot to run", "an error: %s" % exc, ["error"])
            done[s.name] = (b, secs)
            NUMBERS["boot %s s" % s.name] = round(secs, 1)
            say("--- boot %s: %.0f s" % (s.name, secs))
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    for s in todo:
        if s.name in done:
            b = done[s.name][0]
            for c in s.cases:
                ok, waited, came, problems = b.results[c]
                result("%s/%s" % (s.name, c), ok, waited, came, problems, s.item)
        else:
            for c in s.cases:
                result("%s/%s" % (s.name, c), False, "its boot", "not run: %s" % (no_chooser or "a fixture did not build"),
                       [], s.item)
    say("the twin part: %d boots run, %d not run (no chooser), %.0f s, at most %d beside each other" %
        (len(runnable), len(skipped), time.time() - t0, jobs))
    with open(os.path.join(OUT, "numbers.txt"), "w") as fh:
        for k in sorted(NUMBERS):
            fh.write("%s %r\n" % (k, NUMBERS[k]))


def is_partial(what, only):
    return what != "all" or only is not None


def verdict(res, partial):
    bad = res.count(False)
    if partial:
        return "PARTIAL (%d checks, %d failed; a run of one part or with --only is never a PASS)" % (len(res), bad), 1
    if res and not bad:
        return "PASS (%d checks)" % len(res), 0
    return "FAIL (%d of %d)" % (bad, len(res)), 1


def stopped(signum, _frame):
    """Ctrl-C, SIGTERM or SIGHUP: every QEMU's process group ended, nothing more run; the line by os.write, never
    through say()'s lock (the signal may come inside a print)."""
    ch.end_all()
    try:
        os.write(1, b"checkseed: stopped by signal %d; every QEMU ended\n" % signum)
    except OSError:
        pass
    os._exit(128 + signum)


STOP_CHILD = """
import os, signal, sys, threading
sys.path.insert(0, %r)
import checkseed
signal.signal(signal.SIGINT, checkseed.stopped)
threading.Timer(8, lambda: os._exit(99)).start()
with checkseed._lock:
    os.kill(os.getpid(), signal.SIGINT)
    for _ in range(1000):
        sum(range(1000))
os._exit(98)
"""


def ctrl_c_in_print():
    r = subprocess.run([sys.executable, "-c", STOP_CHILD % HERE], capture_output=True, timeout=60)
    if r.returncode == 130 and b"stopped by signal 2" in r.stdout:
        return []
    return ["the child ended with %d" % r.returncode, (r.stdout + r.stderr).decode("latin-1")[-160:]]


def main(argv):
    args = list(argv)
    what = args.pop(0) if args and args[0] in ("offline", "twin", "all") else "all"
    efi, jobs, only = DEFAULT_EFI, 8, None
    while args:
        a = args.pop(0)
        if a == "--seed" and args:
            if args.pop(0) not in ("5", "6"):
                say("--seed is 5 or 6")
                return 2
        elif a == "--efi" and args:
            efi = os.path.abspath(args.pop(0))
        elif a == "--jobs" and args:
            jobs = max(1, min(8, int(args.pop(0))))
        elif a == "--only" and args:
            only = set(args.pop(0).split(","))
        else:
            say(__doc__)
            return 2
    if only is not None:
        names = {s.name for s in specs()} | {"@chooser", "@seed", "@both"}
        unknown = sorted(only - names)
        if unknown or not only:
            say("--only: no boot or group named %s; the boots are %s and the groups @chooser, @seed, @both" %
                (", ".join(unknown) or "''", ", ".join(sorted(s.name for s in specs()))))
            return 2
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, stopped)
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    try:
        if what in ("offline", "all"):
            offline()
        if what in ("twin", "all"):
            if not os.path.exists(efi):
                say("no seed at %s: build it with ./stage8/mkimage.sh" % efi)
                return 2
            twin_part(efi, jobs, only)
    finally:
        ch.end_all()
    say("checkseed: %.0f s in all" % (time.time() - t0))
    line, code = verdict(results, is_partial(what, only))
    say("checkseed: " + line)
    return code


if __name__ == "__main__":
    code = main(sys.argv[1:])
    sys.stdout.flush()
    os._exit(code)
