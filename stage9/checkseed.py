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
on: every DMA and PIO transfer with its sector, every ATA command (the old driver's flush is 0xEA), every byte
written to COM1's transmitter, every write to the TCO's registers and its expiries, and a monitor command of
the checker's own as a marker, so that the order of the writes, the flush and the answers is read from one
stream. After every case the whole disk file is compared, sector by sector, with what it was plus exactly
the writes the case may make; only the notes store may gain notes after its last one (ring 8's journal).

The chooser is built from stage9/chooser.asm with nasm -f bin and, for test builds, -D SHOW_FLUSH, -D
PLANT_NOTE or -D PLANT_FAULTS (test-seeds.md, "The chooser's test builds"), and each build's preprocessed
source is held against the release's (ruling 90). Until item 6 every boot that needs it is red, each case
saying so; the boots of the seed's side alone start the seed through the handoff stand-in
stage9/fixtures/standin9b.bin, as the hands gate does.

After the gate's review (item 5c, rulings 80 to 97): every start's line (a StartImage that returns), the handoff
read from the guest's memory by pmemsave, the firmware going on after 'start none', the watchdog's reset read
from the trace, no write in the notes store while the chooser runs and nothing past the last note after it,
every sector the seed writes read back before its answer and every seed sector at seed end, the old driver's
flush (0xEA) before a keep's answer and before a try's reset, the five minutes by the guest's own clock (the obs
page's TSC), a line answered hand: ? sent again as the hands do and counted, the second update with the HP's
two live parts, and the high bits of a length and a put.

After the gate's second reading (item 6b, rulings 102 to 109): the five minutes waited for in the guest's seconds
too, at most 600 s of the host's, and a run too slow for them red in words of its own; the builds compared with
nasm's own label numbers taken out, the release's lines standing in a test build, all, in order; after sector 0
unreadable or wrong the handoff names no partition; a keep with the HP's two live parts.

After the chooser's review (item 6c, rulings 112 and 115): each of the chooser's builds carries one media file
path node, \\EFI\\GermOS\\SEED.EFI, and no place's path; stage9/mkesp9b.py refuses to write over a short file, a
directory or a link, and writes over a file of the image's size.

Item 6d, the last touches before the freeze: no build of the chooser carries a UTF-16 "PLACE-"; the quiet boots
wait to 1 s past the 320 s they are judged by; a wait for the guest's clock ends when QEMU has died, with one error;
"too slow to judge" says the seed may hang; after 'start none' the firmware need only say something of its own, a
line that begins BdsDxe: or a boot option started (ruling 120), its spelling not held.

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
BADSEEDS = ("hang1", "hang6", "fault", "range", "return")
OVMF = ch.OVMF
DEFAULT_EFI = ch.DEFAULT_EFI
ECHO_APP = ch.ECHO_APP
LIVE_PART = ch.LIVE_PART
DISK_PART = os.path.join(REPO, "stage8", "fixtures", "disk-good.bin")   # ruling 84: the disk part, as ring 8d's twin plants it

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
LOST, FLUSHFAIL = "lost", "flushfail"        # kinds 4 and 5 (ruling 86): a write that says success and does not land;
                                             # every FlushBlocks fails (its sector 0 means nothing)
FAULT_KIND = {UNREAD: 1, FLAKY: 2, NOWRITE: 3, LOST: 4, FLUSHFAIL: 5}
SPOIL = 0x10000                              # kind 0x10000 + N (ruling 96): byte N of the sector read turned over
S0_FIELDS = {"sig": 510, "fat32": 82, "bps": 11, "reserved": 14, "hidden": 28, "total": 32}   # 7.1, each wrong once
PAST = "past"                                # PLANT_NOTE's write, one sector past the partition's end
TCO_TMR, TCO_RLD, TCO1_STS, TCO2_STS, TCO1_CNT = 0x12, 0x00, 0x04, 0x06, 0x08
ARM_VALUE = 100                              # HANDS.md 8.5: the chooser's TCO_TMR
TCO_TICK_S = 0.6                             # the TCO's tick; the reset is the second expiry, 2 x TMR ticks after arming
RESET_TOL = 0.08                             # ruling 95: the arming's last write to the second expiry, within 8 %
FIRMWARE_S = 60.0                            # ruling 95: a reset (the expiry, or a triple fault) to the next chooser line
RESET_FAULT = (0.0, FIRMWARE_S)              # a triple fault resets at once: the try's line to the next one
KEEP_S = 300.0                               # 5.4: the five minutes after the ready line
HOST_LIMIT_S = 600.0                         # ruling 102: the five minutes waited for in the guest's seconds, at most
TOO_SLOW = "the run was too slow to judge, or the seed hangs"   # this long of the host's after the ready line; a run past it is red so
BUSY_S = 5.0                                 # HANDS.md 4: the owner's 5,000 ms
FIVE_EARLY, FIVE_LATE = 1.5, 4.0             # the gate's slack: the guest's clock, and the first turn after
QUIET_S = ch.QUIET_S                         # ruling 47: 6.0 s after the owner's last byte
BOOT_S = 120.0                               # from a start to its ready line
QEMU_S = 1500                                # the outer timeout of one QEMU
ANSWER_S = 20.0
GENERIC = ch.BASE_NOTES + ch.GENERIC         # a boot with orders (PARTS.md), no part
LIVE_NOTES = ch.BASE_NOTES + ch.i8042_history()
HANDS_OFF = GENERIC + ["hands: on", "hands: off"]
READY = ch.READY
TRACE_EVENTS = ("ide_dma_cb", "ide_sector_read", "ide_sector_write", "execute_ncq_command_read",
                "execute_ncq_command_write", "ide_bus_exec_cmd", "serial_write", "tco_io_write", "tco_timer_expired",
                "handle_hmp_command")
FLUSH_CMDS = (0xEA,)                         # ruling 96: the old driver's FLUSH CACHE EXT, as HANDS.md 5.4 names it
LINE_RX = re.compile(rb"chooser: start (file|a|b|c|none) try (yes|no) seq (-|[0-9a-f]{8}) why ([a-z]+)\r\n")
FLUSH_LINE_RX = re.compile(rb"chooser: flush ([0-9a-f]{16})\r\n")
# ruling 120: after 'start none', the firmware's own words, its spelling not held (a letter may come doubled)
FIRMWARE_OWN_RX = re.compile(rb"(?m)^(?:\x1b\[[0-9;=?]*[A-Za-z])*BdsDxe:|>>Start (?:PXE|HTTP)|Shell> ")
GOES_ON_S = 60.0                             # ruling 88: after 'start none', the firmware's next boot option within this
OBS_NOW, OBS_TSC_PER_MS, OBS_TSC_BOOT = 0x130, 0x08, 0x10   # GLASS.md: the obs page's clock, the seed's own (ruling 95)
OBS_DISK = {"disk_flush_old": 0x368, "disk_flush_part": 0x370, "disk_outside": 0x378, "part_nested": 0x380}   # PARTS.md 8d
LIVE_LINE_I8042 = b"S8: part i8042 live " + ch.LIVE_SHA16.encode()
BAD_LINE_RX = re.compile(rb"(?:ERR:|exception|S8: recovery|S8: Remove)[^\r\n]*")   # as checkmolt8d's boot_problems
RESENT = {"lines": 0}                        # ruling 95: hand lines answered hand: ? and sent again, as the hands do
MEM_SCAN = {"256M": 0x10000000, "8G": 0x80000000}   # 96: the RAM below 4 GiB that a pmemsave scans for the handoff


def live_disk_notes():
    """Ruling 84: the HP's two live parts as checkmolt8d's base() plants them in the twin: dd052b56 live past
    probation, and the disk part (stage8/fixtures/disk-good.bin) taken and live, with boot 7 healthy."""
    sha = hashlib.sha256(open(DISK_PART, "rb").read()).hexdigest()[:16]
    return (ch.BASE_NOTES + ch.i8042_history() +
            ["molt disk shadow %s 1 1 1" % sha, "molt boot 7 i8042 live disk shadow", "molt healthy 7",
             "molt i8042 count 7 0 0 0", "molt disk count 7 1 3 0", "molt disk count 7 1 3 0", "molt disk live %s" % sha]), sha


def live_entries():
    return [("part-i8042", open(LIVE_PART, "rb").read()), ("part-disk", open(DISK_PART, "rb").read())]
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


def model_chooser(disk, faults=None, refuse=(), file_state="ok", sector0=True, note=None, returns=(),
                  flush_fails=False):
    """The chooser on disk. faults: {partition sector: a kind or a tuple of kinds} (UNREAD: every read of it
    fails until a write of it lands; FLAKY: its first read fails; NOWRITE: every write of it fails; LOST: every
    write of it says success and does not land; FLUSHFAIL, on any sector: rule 6's flush fails; SPOIL + N on
    sector 0: 7.1's check fails); refuse: places whose seed the firmware's LoadImage refuses (a range over the
    chooser is one, 8.6); file_state: 'ok', 'missing' (SEED.EFI cannot be read, or is not 1 to 1,048,064 bytes)
    or 'refused' (its load refused); sector0: 7.1's check passes; note: None, 'lost' (the `trying` write says
    success and does not land) or PAST (it goes past the partition and fails); returns: places (0 the file)
    whose StartImage returns (8.2: unloaded, then as a refused load); flush_fails: rule 6's flush fails.
    Returns {line, lines, what, try, why, seq, attempted, landed, final, evidence, armed, halt_after_arm,
    held}: line and the rest are the last start's, lines every start's line in order; held: the handoff names
    no partition (a held chooser's, or after rule 1 failed: ruling 105)."""
    faults = faults or {}
    d = dict(disk)
    unread = {s for s in faults if UNREAD in kinds(faults, s)}
    flaky = {s for s in faults if FLAKY in kinds(faults, s)}
    nowrite = {s for s in faults if NOWRITE in kinds(faults, s)}
    lost_at = {s for s in faults if LOST in kinds(faults, s)}
    flush_fails = flush_fails or any(FLUSHFAIL in kinds(faults, s) for s in faults)
    if any(isinstance(k, int) and k >= SPOIL for k in kinds(faults, 0)) or 0 in unread:
        sector0 = False                                   # 7.1's check sees a spoilt or unreadable sector 0
    st = {"held": False, "evidence": False, "armed": False, "halt_after_arm": False, "read": False}
    attempted, landed, bad, lines = [], [], set(), []

    def write(s, data, lost=False):
        attempted.append(s)
        if s == PAST or s in nowrite:
            return False
        if lost or s in lost_at:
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
        line = "chooser: start %s try %s seq %s why %s" % (what, "yes" if try_ else "no", seq, why)
        lines.append(line)
        return {"line": line, "lines": lines, "what": what, "try": try_, "why": why, "seq": r["seq"] if r else None,
                "attempted": attempted, "landed": landed, "final": d, "evidence": st["evidence"], "armed": st["armed"],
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
        if file_state != "ok":
            return out("none", False, "own")
        m = out("file", False, why)
        if 0 in returns:                                  # 8.2: StartImage returned: the file's failure
            return out("none", False, "own")
        return m

    def good(r, why):
        g = r["good"]
        if g == 0:
            return the_file(why)
        if whole(g) is None:
            return the_file("check")
        if g in refuse:
            return the_file("load")
        m = out(NAMES[g], False, why)
        if g in returns:                                  # 8.2: a place's StartImage returned: good's refused load
            return the_file("load")
        return m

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
        st["held"] = True                                 # ruling 105: the handoff names no partition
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
    if ok and flush_fails:
        return good(r, "note")                            # the flush returned an error (ruling 86)
    back = newest()[1]
    if not ok or back is None or rec_again(back) != written:
        return good(r, "note")
    st["armed"] = True                                    # rule 7
    if r["tp"] in refuse:
        st["halt_after_arm"] = True
        fail(r)
        return good(r, "load")
    m = out(NAMES[r["tp"]], True, "try")                  # rule 8
    if r["tp"] in returns:                                # 8.2: the try's StartImage returned: rule 7's refused load
        st["halt_after_arm"] = True
        fail(r)
        return good(r, "load")
    return m


def model_text(m):
    """A model's result in HANDS.md 10's words."""
    return "%s; writes %s%s%s" % (m["line"], " ".join(str(w) for w in m["attempted"]) or "none",
                                  "; evidence cleared" if m["evidence"] else "",
                                  "; held: no partition" if m["held"] else "")


def parse_words(words, seed=b"the seed in its place", other=b"another seed", junk=None):
    """HANDS.md 10's words for a chooser case, read here afresh: the disk, the faults, the places refused and
    the model's keywords. With junk given (the twin), a place named by refuse= holds junk, a seed the firmware
    really refuses, and a record whose try place is refused names the junk."""
    disk, faults, refuse = {}, {}, set()
    kw = {"file_state": "ok", "sector0": True, "note": None, "flush_fails": False}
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
            data = other if kind == "other" else content[p]
            secs = place_sectors(p, data)
            if kind == "bad":      # ruling 85: the header right over the seed's last byte turned over, in its last sector
                last = PLACE_AT[p] + sectors_of(len(data))
                i = (len(data) - 1) % SECTOR
                secs[last] = secs[last][:i] + bytes([secs[last][i] ^ 0xFF]) + secs[last][i + 1:]
            disk.update(secs)
        elif k == "read":
            faults[PLACE_AT[PLACE_OF[v]] + 1] = (UNREAD,)
        elif k == "refuse":
            refuse.add(PLACE_OF[v])
        elif k == "note":
            kw["note"] = "lost"
        elif k == "flush":
            kw["flush_fails"] = True
        elif k == "zero":          # ruling 94: the first unreadable copy's zeroing fails; a second would land, and be seen
            for s in RECORD_AT:
                if UNREAD in kinds(faults, s):
                    faults[s] = (UNREAD, NOWRITE)
                    break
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
    """5.4, the keep: the record written at target, then the disk's cache flushed (the old driver's 0xEA), then the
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


def judge_hold(holds_g, nk_g):
    """Ruling 102: the owner's hold (from, to), in the guest's seconds after the ready line, covers the guest's
    300 s, unless 'seed: not kept' (at nk_g) came before the hold ended, or before it began: then the seed is
    judged as it is. Otherwise the run was too slow to judge."""
    if not holds_g or (nk_g is not None and nk_g <= holds_g[-1][1]):
        return []
    a, b = holds_g[0][0], holds_g[-1][1]
    if a <= KEEP_S <= b:
        return []
    return ["%s: the owner's hold was %.1f to %.1f s of the guest's after the ready line, not over its %.0f s"
            % (TOO_SLOW, a, b, KEEP_S)]


def judge_reached(reached_g, until, what):
    """Ruling 102: the wait reached until of the guest's seconds after the ready line within the host's limit."""
    if reached_g >= until:
        return []
    return ["%s: the guest's clock reached %.1f s after the ready line in %.0f s of the host's, not the %.0f s %s"
            % (TOO_SLOW, reached_g, HOST_LIMIT_S, until, what)]


def judge_same_bytes(first, again):
    """5.4: a `seed end` on an ended upload gets the answer its `seed end` gave, byte for byte."""
    if first is None:
        return ["no first answer"]
    return [] if again == first else ["the second answer %r, not the first %r" % (again, first)]


def judge_evidence_seed(serial):
    """8.5: the good seed's parts not blamed: no recovery by the watchdog after a try the chooser gave up. It
    counts only once the seed has said it loaded its live part (ruling 96): a seed that loaded nothing blames
    nothing."""
    p = ["the seed blamed its part: %s" % m.decode() for m in re.findall(rb"S8: recovery [^\r\n]*", serial)][:1]
    at = serial.find(LIVE_LINE_I8042)
    if at < 0:
        p.append("the good seed never said %r, so 'not blamed' cannot count" % LIVE_LINE_I8042.decode())
    return p


def judge_lines(serial, wants):
    """8.2, 'each start has its own line': the chooser lines on COM1 are wants, in order, and no more."""
    got = [m.group(0).rstrip(b"\r\n").decode("latin-1") for m in re.finditer(rb"chooser: start [^\r\n]*\r\n", serial)]
    if got != list(wants):
        return ["the chooser's lines were %r, not %r" % (got, list(wants))]
    return []


def judge_no_notes_write(events):
    """Ruling 93: while the chooser runs, nothing is written in the notes store."""
    return ["a write in the notes store (LBA %d) while the chooser ran" % e[2] for e in events
            if e[1] == "W" and any(in_notes(s) for s in range(e[2], e[2] + e[3]))][:1]


def answer_start(events, answer, start=0):
    """The index of the event that writes the first byte of answer on COM1 (after start), or None."""
    end = stream_pos(events, answer, start)
    if end is None:
        return None
    k, i = len(answer) - 1, end
    while k > 0 and i > start:
        i -= 1
        if events[i][1] == "S":
            k -= 1
    return i


def judge_readback(events, answer, must_read=(), start=0):
    """Ruling 89, HANDS.md 7.5: every partition sector written in events before answer's first byte on COM1 is
    read after its write and before that byte; and every sector of must_read is read before it (seed end's read
    of the place's seed sectors)."""
    a = answer_start(events, answer, start)
    if a is None:
        return ["the answer %r never came" % answer.decode("latin-1")]
    p, pending, read = [], {}, set()
    for i in range(start, a):
        e = events[i]
        if e[1] not in ("W", "R"):
            continue
        for s in range(e[2], e[2] + e[3]):
            ps = s - ESP_FIRST
            if not 0 <= ps < ESP_SECTORS:
                continue
            if e[1] == "W":
                pending[ps] = i
            else:
                pending.pop(ps, None)
                read.add(ps)
    for ps in sorted(pending)[:2]:
        p.append("partition sector %d written and not read back before %r" % (ps, answer.decode("latin-1")))
    missing = sorted(set(must_read) - read)
    if missing:
        p.append("%d sectors not read before %r, the first partition sector %d" % (len(missing), answer.decode("latin-1"),
                                                                                  missing[0]))
    return p


def tco_reset_times(events):
    """(the arming's last write before the first expiry, its TMR value, the second expiry), from the trace; None
    for each it has not."""
    exp = [i for i, e in enumerate(events) if e[1] == "X"]
    if not exp:
        return None, None, None
    before = [i for i in range(exp[0]) if events[i][1] == "T"]
    tmr = [events[i][3] for i in before if events[i][2] == TCO_TMR]
    arm = [i for i in before if (events[i][2] == TCO_RLD) or (events[i][2] == TCO1_CNT and not events[i][3] & 0x800)]
    t_arm = events[arm[-1]][0] if arm else None
    t2 = events[exp[1]][0] if len(exp) > 1 else None
    return t_arm, (tmr[-1] if tmr else None), t2


def judge_reset_trace(events, tmr_want, t_next):
    """Ruling 95, HANDS.md 8.5: the watchdog's reset read from QEMU's trace: armed with tmr_want, the second
    expiry 2 x tmr_want x 0.6 s after the arming's last write (within RESET_TOL), and the next chooser line
    (t_next) within FIRMWARE_S of that expiry."""
    t_arm, tmr, t2 = tco_reset_times(events)
    p = []
    if tmr != tmr_want:
        p.append("the TCO armed with %r before it expired, not %d" % (tmr, tmr_want))
    if t_arm is None or t2 is None:
        return p + ["no second expiry of the TCO after an arming in the trace"]
    want = 2 * tmr_want * TCO_TICK_S
    d = t2 - t_arm
    if abs(d - want) > want * RESET_TOL:
        p.append("the second expiry came %.1f s after the arming, not %.0f s (within %d %%)" % (d, want, RESET_TOL * 100))
    if t_next is None or not 0 <= t_next - t2 <= FIRMWARE_S:
        p.append("the next chooser line %s after the reset, not within %.0f s" %
                 ("never came" if t_next is None else "%.1f s" % (t_next - t2), FIRMWARE_S))
    return p


def judge_goes_on(serial_after):
    """Rulings 88 and 120, 8.2 'the file': after 'start none' the chooser returns EFI_LOAD_ERROR and the firmware
    goes on. The gate does not hold the firmware to its spelling: it is enough that the firmware says something of
    its own, a line that begins 'BdsDxe:' or a boot option started (PXE, HTTP, the shell); and no seed starts."""
    p = []
    if not FIRMWARE_OWN_RX.search(serial_after):
        p.append("the firmware said nothing of its own after 'start none': no line that begins BdsDxe:, no boot "
                 "option started")
    if b"S7: alive" in serial_after or READY in serial_after:
        p.append("a seed started after 'start none'")
    return p


def hand_blocks(data):
    """Every valid handoff (8.7) in a memory dump, as its 64 bytes."""
    out, at = [], data.find(b"GERMHAND")
    while at >= 0:
        blk = data[at:at + 64]
        if len(blk) == 64 and struct.unpack_from("<I", blk, 60)[0] == crc32(blk[:60]) and blk[8:16] == struct.pack("<II", 1, 64):
            out.append(bytes(blk))
        at = data.find(b"GERMHAND", at + 1)
    return out


def judge_handoff(blocks, want):
    """Ruling 96, HANDS.md 8.7: the handoff the last start installed, every field (the partition, started,
    try, the line's seq, why, the image's SHA-256) as the model wants it, is in memory below 4 GiB."""
    if want in blocks:
        return []
    def say(b):
        f = struct.unpack_from("<QQIIII", b, 16)
        return "started %d try %d seq %08x why %d first %d" % (f[2], f[3], f[4], f[5], f[0])
    return ["no handoff as the model wants it (%s) in memory; found %s" % (say(want), "; ".join(say(b) for b in blocks[:3])
                                                                          or "none")]


def judge_flush_before_reset(events, i_write, what="the try's record"):
    """Ruling 96, 5.4: germos restart's road flushes the disk's cache (0xEA) before the reset: a flush after
    the write at i_write and before the firmware's first line after it."""
    nxt = stream_pos(events, b"BdsDxe: ", i_write)
    if nxt is None:
        return ["no firmware line after %s: no reset came" % what]
    if not any(events[i][1] == "C" and events[i][2] in FLUSH_CMDS for i in range(i_write, nxt)):
        return ["no flush of the disk's cache (0xEA) between %s and the reset" % what]
    return []


def judge_live(serial, obs, disk_sha):
    """Ruling 84, as checkmolt8d's boot and obs problems: both live parts loaded (their lines), no ERR:,
    exception, recovery or removal; the old driver's and the parts' counters: no call into the disk part
    outside a turn, none nested, no flush by the part."""
    p = []
    for want in (LIVE_LINE_I8042, b"S8: part disk live " + disk_sha.encode()):
        if want not in serial:
            p.append("no %r: the live part was not loaded" % want.decode())
    bad = BAD_LINE_RX.findall(serial)
    if bad:
        p.append("the seed said %r" % bad[0].decode("latin-1"))
    if obs is None:
        p.append("the obs page's disk words were not read")
    else:
        for w in ("disk_flush_part", "disk_outside", "part_nested"):
            if obs.get(w):
                p.append("obs %s is %d, not 0" % (w, obs[w]))
    return p


def judge_quiet_past(serial_after_ready, t_ready, t_until, times):
    """Ruling 91: a boot with try no, or a try kept, lives past t_until after its ready line: no 'seed: not
    kept', no order: restart, no second start. times(offset) gives when a byte came."""
    p = []
    for rx, what in ((rb"seed: not kept", "seed: not kept"), (rb"order: restart", "order: restart"),
                     (rb"standin: alive|BdsDxe: loading", "a new start")):
        m = re.search(rx, serial_after_ready)
        if m:
            p.append("%s %.0f s after the ready line" % (what, times(m.start()) - t_ready))
    return p


MACRO_LABEL_RX = re.compile(r"\.\.@[0-9]+\.")    # ruling 103: nasm's own labels for %%name, ..@N.name


def pp_lines(text):
    """The source lines after nasm -E: %line directives left out, and the number taken out of nasm's own labels
    (..@N.), which counts the macro calls before and so moves when a test build adds one (ruling 103)."""
    return [MACRO_LABEL_RX.sub("..@N.", ln.rstrip()) for ln in text.splitlines()
            if ln.strip() and not ln.lstrip().startswith("%line")]


def first_missing(a, b):
    """Ruling 103: the index of the first line of a that does not stand in b in order (a not a subsequence of b),
    or None when every line of a stands in b, all of them, in order."""
    j = 0
    for i, ln in enumerate(a):
        while j < len(b) and b[j] != ln:
            j += 1
        if j == len(b):
            return i
        j += 1
    return None


def judge_preprocessed(rel, test, kind):
    """Rulings 90 and 103: the release build is the test build. rel and test are the sources after nasm -E, the
    numbers of nasm's own labels taken out; SHOW_FLUSH and PLANT_FAULTS ('adds') only add lines: the release's
    lines stand in the test build, all of them, in order; PLANT_NOTE ('one') changes one place: one run of
    lines, at most four of the release's."""
    import difflib
    a, b = pp_lines(rel), pp_lines(test)
    if kind == "adds":
        i = first_missing(a, b)
        if i is not None:
            return ["the release's line %d (%r) does not stand in the test build, in order" % (i + 1, a[i][:60])]
        return [] if len(b) > len(a) else ["the test build adds nothing"]
    ops = [o for o in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    if len(ops) != 1:
        return ["the test build differs from the release in %d places, not one" % len(ops)]
    if ops[0][2] - ops[0][1] > 4:
        return ["the test build's one change covers %d of the release's lines, more than four" % (ops[0][2] - ops[0][1])]
    return []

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
            else:                  # ruling 93: nothing hides past the last note
                past = [s for s in notes_changed if s > NOTES_FIRST + len(after)]
                if past:
                    problems.append("a sector of the notes store past its last note changed (LBA %d)" % past[0])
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


PLACE_UTF16 = "PLACE-".encode("utf-16-le")   # ruling 112: the PLACE-A to -C names are gone from every build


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
    for name in ("release", "flush", "note", "faults"):        # ruling 112: no place has a name of its own
        if PLACE_UTF16 in builds.get(name, b""):
            p.append("the %s build carries a UTF-16 'PLACE-'" % name)
    pp = builds.get("pp", {})                 # ruling 90: the release build is the test build
    if not all(k in pp for k in ("release", "flush", "note", "faults")):
        p.append("the builds' preprocessed sources (nasm -E) are missing")
    else:
        for name, kind in (("flush", "adds"), ("faults", "adds"), ("note", "one")):
            p += ["-D %s: %s" % ({"flush": "SHOW_FLUSH", "faults": "PLANT_FAULTS", "note": "PLANT_NOTE"}[name], x)
                  for x in judge_preprocessed(pp["release"], pp[name], kind)]
    return p


SEED_NODE_NAME = "\\EFI\\GermOS\\SEED.EFI"    # ruling 112: the one file every LoadImage names


def file_nodes(data):
    """Every media file path node (type 4, subtype 4) an image carries whose name begins \\EFI\\: (its
    length field, its name up to the NUL), by the UTF-16 string's bytes."""
    out, at, needle = [], 0, "\\EFI\\".encode("utf-16-le")
    while True:
        at = data.find(needle, at)
        if at < 0:
            return out
        end = at
        while end + 1 < len(data) and data[end:end + 2] != b"\0\0":
            end += 2
        name = data[at:end].decode("utf-16-le", "replace")
        head = data[at - 4:at] if at >= 4 else b""
        length = struct.unpack_from("<H", head, 2)[0] if len(head) == 4 and head[:2] == b"\x04\x04" else None
        out.append((length, name))
        at = end + 2


def judge_one_file_node(data):
    """Ruling 112 (HANDS.md 8.6): the chooser carries one media file path node, \\EFI\\GermOS\\SEED.EFI, a file
    that is there, so every LoadImage names it whatever the buffer holds; no place has a path of its own."""
    nodes = file_nodes(data)
    p = ["it names %s" % name for _, name in nodes if name != SEED_NODE_NAME]
    want = 4 + 2 * (len(SEED_NODE_NAME) + 1)
    seed = [n for n in nodes if n[1] == SEED_NODE_NAME]
    if len(seed) != 1:
        p.append("%d media file path nodes name %s, not one" % (len(seed), SEED_NODE_NAME))
    elif seed[0][0] != want:
        p.append("its node's length is %r, not %d" % (seed[0][0], want))
    return p


def judge_mkesp_refuses(work):
    """Ruling 115: stage9/mkesp9b.py writes over nothing that is not an image of its own size (131,072 sectors
    of 512 bytes, a file of its own, not a link): a short file, a directory and a link to a file are refused,
    exit 1, each left as it was; a file of the image's size is written over, exit 0."""
    tool, size = os.path.join(HERE, "mkesp9b.py"), 131072 * SECTOR
    d = os.path.join(work, "mkesp115")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    short, folder, link, right = (os.path.join(d, n) for n in ("short.img", "folder.img", "link.img", "right.img"))
    with open(short, "wb") as fh:
        fh.write(b"not an image")
    os.makedirs(folder)
    os.symlink(short, link)
    with open(right, "wb") as fh:
        fh.truncate(size)
    p = []

    def run(out):
        r = subprocess.run([sys.executable, "-I", tool, out], capture_output=True, text=True, timeout=120)
        return r.returncode, (r.stdout + r.stderr).strip()[-120:]
    for out, what in ((short, "a file of 12 bytes"), (folder, "a directory"), (link, "a link to a file")):
        code, said = run(out)
        if code != 1:
            p.append("%s: exit %d, not 1 (%s)" % (what, code, said))
    if open(short, "rb").read() != b"not an image":
        p.append("the file of 12 bytes was written over")
    if not os.path.isdir(folder) or os.listdir(folder):
        p.append("the directory was changed")
    if not os.path.islink(link) or os.readlink(link) != short:
        p.append("the link was changed")
    code, said = run(right)
    with open(right, "rb") as fh:
        s0 = fh.read(SECTOR)
    if code != 0 or os.path.getsize(right) != size or s0[82:90] != b"FAT32   ":
        p.append("a file of the image's size: exit %d, not written over (%s)" % (code, said))
    shutil.rmtree(d)
    return p


def faults_copy(data, faults):
    """A copy of the PLANT_FAULTS build with its table: the marker, u32 count, u32 0, then FAULTS_MAX pairs of
    u32 partition sector and u32 kind (1 unreadable, 2 its first read fails, 3 unwritable, 4 lost, 5 every
    flush fails, 0x10000 + N byte N turned over in a read: test-seeds.md)."""
    pairs = [(s, FAULT_KIND.get(k, k)) for s in sorted(faults) for k in sorted(kinds(faults, s), key=str)]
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
        self.resent = 0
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
        the marker's index in events. A marker that never comes is an error (ruling 96): the case that asked
        cannot know what happened before it."""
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
                    raise RuntimeError("the trace's marker %s never came in %.0f s" % (tok, limit))
                self.cv.wait(0.05)

    def guest_ms(self):
        """Ruling 95: (the host's time, the guest's own milliseconds since its calibration) from the obs page:
        now, the TSC at the last frame, against tsc_boot and tsc_per_ms (GLASS.md)."""
        page = self.obs_page()
        per = self.xp64(page + OBS_TSC_PER_MS)
        boot = self.xp64(page + OBS_TSC_BOOT)
        now = self.xp64(page + OBS_NOW)
        t = time.time()
        if not per:
            raise RuntimeError("the obs page's tsc_per_ms is 0")
        return t, (now - boot) / per

    def obs_disk(self):
        page = self.obs_page()
        return {k: self.xp64(page + off) for k, off in OBS_DISK.items()}

    def handoffs(self, mem):
        """Ruling 96: every valid handoff in the guest's memory below 4 GiB, from a pmemsave under the boot's
        folder (removed after it is read)."""
        path = os.path.join(self.work, "mem%d.bin" % self.marks)
        size = MEM_SCAN.get(mem, MEM_SCAN["256M"])
        self.tell('pmemsave 0 0x%x "%s"' % (size, path))      # quoted: HMP reads a bare /path as a division
        self.sync(120.0)
        try:
            out, tail = [], b""
            with open(path, "rb") as fh:
                while True:
                    chunk = fh.read(1 << 24)
                    if not chunk:
                        break
                    buf = tail + chunk
                    out += hand_blocks(buf)
                    tail = buf[-63:]
            return list(dict.fromkeys(out))
        finally:
            try:
                os.remove(path)
            except OSError:
                pass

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


TEST_SEED_NAMES = ("the seed under test", "the seed in its place", "another seed", "bad bytes", "1,048,064",
                   "1,048,065", "1 byte", "junk", "wrong", "hang1", "hang6", "fault", "range", "return", "never kept")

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


def send_line(tw, line, order, want=None, look=False):
    """One hand line as the hands send it (HANDS.md 3.2 rules 2 and 6, ruling 95): answered a lone sealed
    'hand: ?' when that is not what the case wants, the same line goes again at once, at most three sends in
    all, seed try and seed keep at most two; each send again is counted (tw.resent, RESENT) and printed with
    the boot's time."""
    ex = tw.ask(line, look=look)
    sends = 1
    limit = 2 if order in ("seed try", "seed keep") else 3
    while want != b"hand: ?" and sends < limit and ex["answers"][:1] == [b"hand: ?"] and len(ex["answers"]) == 1:
        tw.resent += 1
        with _lock:
            RESENT["lines"] += 1
        ex = tw.ask(line, look=look)
        sends += 1
    return ex


def ask(tw, line, order, nn, want, look=False):
    """One hand line and its judge (checkhands' exchange and judge_answer)."""
    ex = send_line(tw, line, order, want, look)
    return ex, ch.judge_answer(ex, order, nn, want)


def facts_now(tw):
    ex = send_line(tw, ch.o_word(b"facts"), "facts")
    return ex, (ex["answers"][0] if ex["answers"] else None)


def facts_judge(tw, want):
    ex, text = facts_now(tw)
    return ex, (ch.judge_answer(ex, "facts", None, ch.FACTS_RX) or ch.judge_facts(text, want))


def upload(tw, data, fill=0, spoil=None, order_of=None, readback=True):
    """The puts of data, each answered seed: put IIII and its sector read back before the answer (ruling 89);
    spoil: (sector, offset) sent with its byte flipped. Returns (problems, the sectors sent {i: bytes})."""
    n = sectors_of(len(data))
    sent, p = {}, []
    for i in (order_of if order_of is not None else range(n)):
        sec = data[i * SECTOR:(i + 1) * SECTOR].ljust(SECTOR, bytes([fill]))
        if spoil and spoil[0] == i:
            sec = sec[:spoil[1]] + bytes([sec[spoil[1]] ^ 0xFF]) + sec[spoil[1] + 1:]
        i0 = tw.sync() if readback else None
        want = b"seed: put %04x" % i
        ex = send_line(tw, ch.o_put(i, sec), "seed put", want)
        pp = ch.judge_answer(ex, "seed put", i, want)
        if not pp and readback:
            pp = judge_readback(tw.ev(i0, tw.sync()), want)
        if pp:
            return ["put %04x: %s" % (i, pp[0])], sent
        sent[i] = sec
    return p, sent


def wait_start(b, tw, k, want_line=None, limit=BOOT_S, n_ready=None):
    """Until the k-th chooser line, then the seed's n_ready-th ready line (k by default), or for 'none' the
    firmware going on (ruling 88); returns (line match, the ready's index in events or None)."""
    m = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", k, limit)
    if m is None:
        return None, None
    none = b"start none" in m.group(0)
    if none:
        end = time.time() + GOES_ON_S
        while time.time() < end and tw.proc.poll() is None:
            if judge_goes_on(tw.since(m.end())) == []:
                break
            with tw.cv:
                tw.cv.wait(0.5)
        return m, tw.sync()
    r = tw.wait_line_n(READY, n_ready or k, limit)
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


def chooser_window(tw, k=1, i0=0, first=None):
    """The events of the k-th chooser's run in this QEMU: from the firmware's k-th 'BdsDxe: loading' (the
    start of that boot's loader) to the last byte of the k-th chooser line on COM1. With first, from the
    loader's start before chooser line first to the end of line k (one run that printed several lines)."""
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
    f = first or k
    lo = max([s for s in starts if s < lines[f - 1]] + [lines[f - 2] + 1 if f >= 2 else 0, i0])
    return ev[lo:lines[k - 1] + 1], lines[k - 1] + 1

# ============================================================ boots: the chooser (item 6) =


def want_handoff(m, img):
    """The 64 bytes of 8.7 that the model's last start installs (img the bytes it loaded)."""
    held = m["held"]
    return hand_pack(0 if held else ESP_FIRST, 0 if held else ESP_SECTORS, PLACE_OF[m["what"]], m["try"], m["seq"] or 0,
                     WHY_CODE[m["why"]], hashlib.sha256(img).digest()[:8])


def build_of(faults, kw):
    if faults or kw.get("flush_fails"):
        return "faults"
    return "note" if kw.get("note") == PAST else "release"


def chooser_runner(b, plant, faults, refuse, kw, file_bytes, notes=GENERIC, entries=(), build=None, returns=()):
    """Start the chooser on a planted disk and judge: its lines, one for each start (8.2); its writes, and none
    in the notes store while it runs (ruling 93); its TCO writes; the start (the handoff as facts says it and,
    on the first start of a QEMU, every field of it in memory, ruling 96; or the firmware going on after
    'start none', ruling 88); the disk. Returns (tw, model)."""
    ctx = b.ctx
    if kw.get("flush_fails"):
        faults = dict(faults)
        faults.setdefault(0, (FLUSHFAIL,))            # PLANT_FAULTS' kind 5 (ruling 86)
    m = model_chooser(plant, faults, refuse, returns=returns, **kw)
    build = build or build_of(faults, kw)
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
    n = len(m["lines"])
    line, i_ready = wait_start(b, tw, n, n_ready=1)

    def c_line():
        p = judge_lines(tw.since(0), m["lines"])
        return " / ".join(m["lines"]), (line.group(0).decode().strip() if line else "no chooser line number %d in %.0f s"
                                        % (n, BOOT_S)), p
    b.case("line", c_line)
    if line is None:
        b.stop_here("no chooser line")
        return tw, m
    want_landed = [s for s in m["landed"]]

    def c_writes():
        ev = tw.ev(0, i_ready)
        p = judge_writes(ev, want_landed, {}) + judge_no_notes_write(chooser_window(tw, n, 0, 1)[0])
        return "writes %s, none in the notes store" % (" ".join(map(str, want_landed)) or "none"), \
            "%d writes in the boot partition" % len(part_writes(ev)[0]), p
    b.case("writes", c_writes)

    def c_tco():
        ev, _ = chooser_window(tw, n, 0, 1)
        w = tco_writes(ev)
        return ("TCO armed 100" if m["armed"] else "") + (" evidence cleared" if m["evidence"] else "") or \
            "no TCO write", repr(w[:6]), judge_tco(w, m["armed"], m["evidence"], m["halt_after_arm"])
    b.case("tco", c_tco)

    def c_start():
        if m["what"] == "none":
            p = judge_goes_on(tw.since(line.end()))
            got = FIRMWARE_OWN_RX.findall(tw.since(line.end()))
            return "the chooser returns EFI_LOAD_ERROR and the firmware goes on, no seed (%.0f s)" % GOES_ON_S, \
                ("the firmware went on" if not p else "%d lines of the firmware after it" % len(got)), p
        if i_ready is None:
            return "the seed's ready line", "none in %.0f s" % BOOT_S, ["no ready line"]
        img = image_of(m["final"], m["what"], ctx["seeds"], file_bytes)
        want = {"place": m["what"], "try": "yes" if m["try"] else "no", "sha": sha16(img)}
        ex, p = facts_judge(tw, want)
        p += judge_handoff(tw.handoffs(b.ctx.get("mem", "256M")), want_handoff(m, img))
        if m["held"]:
            i0 = tw.sync()
            ex2, p2 = ask(tw, ch.o_begin(1, shahex(b"M")), "seed begin", None, b"seed: none")
            p += ["held: " + x for x in p2] + judge_no_copy_read(tw.ev(i_ready)) + judge_no_io(tw.ev(i0), WRITABLE)
        return "facts: place %s try %s sha %s; the handoff in memory, seq %s why %s%s" % (
            want["place"], want["try"], want["sha"], "%08x" % (m["seq"] or 0), m["why"],
            "; held: seed: none, no copy read" if m["held"] else ""), came_of(ex), p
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


def ex_boot(words, build=None, mem=None, past=False):
    def fn(b):
        seeds = b.ctx["seeds"]
        plant, faults, refuse, kw = parse_words(words, seed=seeds["pad"], other=seeds["other"], junk=seeds["junk"])
        if kw["note"] == "lost" and past:
            kw["note"] = PAST                  # the plan's PLANT_NOTE: the `trying` write past the partition's end,
                                               # refused by the chooser's own bound before the firmware is asked (109)
        elif kw["note"] == "lost":             # ruling 86: on the real chooser, PLANT_FAULTS' kind 4 on that write's copy
            kw["note"] = None
            i, _ = newest_of(plant)
            faults = dict(faults)
            faults[RECORD_AT[1 if i == 0 else 0]] = (LOST,)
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
        faults, returns = {}, set()
        if kind in ("range-try", "return-try"):          # rulings 97 and 88: as the try, a refused load
            bad = b.ctx["bad"][kind.split("-")[0]]
            plant = {RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(bad), hashlib.sha256(bad).digest())}
            plant.update(place_sectors(1, bad))
        elif kind in ("range-good", "return-good"):      # as the good place: the file, why load
            bad = b.ctx["bad"][kind.split("-")[0]]
            plant = {RECORD_AT[0]: rec_pack(5, 1, 0)}
            plant.update(place_sectors(1, bad))
        if kind.startswith("range-"):
            refuse = {1}                                 # 8.6: a range over the chooser is a refused load
        elif kind.startswith("return-"):
            returns = {0} if kind == "return-file" else {1}
            if kind == "return-file":
                file_bytes = b.ctx["bad"]["return"]
        elif kind == "junk-file":                        # ruling 88: junk as SEED.EFI
            file_bytes, kw["file_state"] = s["junk"], "refused"
        elif kind.startswith("s0-"):                     # ruling 96: each field of 7.1 wrong once, sector 0 unreadable
            f = kind[3:]
            faults = {0: (UNREAD,)} if f == "unread" else {0: (SPOIL + S0_FIELDS[f],)}
        tw, m = chooser_runner(b, plant, faults, refuse, kw, file_bytes, returns=returns)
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
    chooser's at 100 for hang1, the seed's own at 25 for hang6, read from the trace, ruling 95) or by the
    fault, then `trying`: fail, the evidence cleared, the good one (the file) on a disk with a live part, which
    it loads and does not blame (ruling 96)."""
    window = {"hang1": ARM_VALUE, "hang6": 25, "fault": RESET_FAULT}[kind]
    wait2 = {"hang1": 2 * ARM_VALUE * TCO_TICK_S, "hang6": 2 * 25 * TCO_TICK_S, "fault": 0.0}[kind] * (1 + RESET_TOL)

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
        second = tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", 2, wait2 + FIRMWARE_S + 20) if first else None

        def c_reset():
            t1 = tw.time_at(first.end() - 1) if first else None
            t2 = tw.time_at(second.end() - 1) if second else None
            if not first:
                return "the try's start", "none", ["no first start"]
            if kind == "fault":
                p = judge_reset(t1, t2, window)
                return "the next start within %.0f s of the try's line (a triple fault, then the firmware)" % window[1], \
                    ("%.1f s" % (t2 - t1)) if second else "none", p
            ev = tw.ev(0, stream_pos(tw.ev(0), b"chooser: start", chooser_window(tw, 1)[1] or 0) or None)
            p = judge_reset_trace(ev, window, t2)
            t_arm, _, t_exp = tco_reset_times(ev)
            return "in the trace: armed with %d, the second expiry %.0f s later (within %d %%), the next start within " \
                "%.0f s" % (window, 2 * window * TCO_TICK_S, RESET_TOL * 100, FIRMWARE_S), \
                ("expiry %.1f s after the arming, the next line %.1f s after it" % (t_exp - t_arm, t2 - t_exp)
                 if (t_arm and t_exp and t2) else "no reset seen"), p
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
            tw.wait_line_n(re.escape(LIVE_LINE_I8042), 1, 20)
            p = judge_evidence_seed(tw.since(second.end()))
            ex, pp = facts_judge(tw, {"place": "file", "try": "no", "sha": sha16(s["seed"])})
            return "the good seed (the file) loads its live part and does not blame it (no S8: recovery)", came_of(ex), \
                p + pp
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


def road_start(b, notes=GENERIC, plant=None, entries=()):
    """The first image (7.4) with the release chooser and the seed under test as SEED.EFI."""
    s = b.ctx["seeds"]
    os.makedirs(b.work, exist_ok=True)
    cpath = os.path.join(b.work, "chooser.efi")
    open(cpath, "wb").write(b.ctx["chooser"]["release"])
    esp = os.path.join(b.work, "esp.img")
    build_esp9(esp, cpath, s["seed"])
    b.make(esp, notes, list(entries), plant)
    return b.start()


class GuestClock:
    """Ruling 95: the five minutes judged by the guest's own clock. Samples of (host time, the guest's ms) from
    the obs page; host times are mapped to the guest's seconds through the line the first and last samples
    make. With fewer than two samples it is not known, and the case says so."""

    def __init__(self, tw):
        self.tw, self.samples, self.errors = tw, [], []
        self.now, self.sleep = time.time, time.sleep      # the offline check puts a slow clock of its own here
        self.limited = False                              # ruling 102: a wait ended by the host's 600 s
        self.died = None                                  # item 6d: QEMU's end, said once; nothing is sampled after

    def gone(self):
        """Item 6d: True once QEMU has died; the first time, its one error is kept in died and errors."""
        if self.died:
            return True
        proc = getattr(self.tw, "proc", None)
        if proc is None or proc.poll() is None:
            return False
        self.died = "QEMU died (exit %s) while the guest's clock was waited for" % proc.poll()
        self.errors.append(self.died)
        return True

    def sample(self):
        if self.gone():
            return
        try:
            self.samples.append(self.tw.guest_ms())
        except Exception as exc:   # noqa: BLE001
            self.errors.append("%s: %s" % (type(exc).__name__, exc))

    def rate(self):
        """The guest's milliseconds per host second over the samples, /1000; 1.0 until two samples differ."""
        if len(self.samples) < 2 or self.samples[-1][0] <= self.samples[0][0]:
            return 1.0
        (h1, g1), (h2, g2) = self.samples[0], self.samples[-1]
        return max((g2 - g1) / (h2 - h1) / 1000.0, 0.01)

    def to_guest(self, t):
        (h1, g1), (h2, g2) = self.samples[0], self.samples[-1]
        rate = (g2 - g1) / (h2 - h1) if h2 > h1 else 1.0
        return (g1 + (t - h1) * rate) / 1000.0

    def guest_since(self, t_ready, t=None):
        """The guest's seconds from the host time t_ready to t (now); the host's when no sample came."""
        t = self.now() if t is None else t
        if not self.samples:
            return t - t_ready
        return self.to_guest(t) - self.to_guest(t_ready)

    def wait_guest(self, t_ready, g, waiter=None):
        """Ruling 102: wait until g of the guest's seconds have passed since the ready line (host time t_ready),
        but never past HOST_LIMIT_S of the host's after it. waiter(s), when given, waits up to s host seconds and
        may end the wait by giving something back (a line that came), which is returned; else None. A sample
        every 30 s at most, then every half second near g. A wait that the host's limit ended sets limited; one
        that QEMU's end ended sets died, once, and returns at once (item 6d: no spinning on a dead waiter)."""
        end = t_ready + HOST_LIMIT_S
        while True:
            if self.gone():
                return None
            now = self.now()
            left = g - self.guest_since(t_ready, now)
            if left <= 0:
                return None
            if now >= end:
                self.limited = True
                return None
            host_left = left / self.rate()
            step = min(host_left - 1.0, 30.0) if host_left > 2.0 else min(host_left, 0.5)
            step = max(0.05, min(step, end - now))
            got = waiter(step) if waiter else self.sleep(step)
            self.sample()
            if got:
                return got

    def known(self):
        return len(self.samples) >= 2 and self.samples[-1][0] - self.samples[0][0] > 30

    def judged(self, t_ready, t_nk, holds=(), last_human=None):
        """judge_five in the guest's seconds."""
        if not self.known():
            return ["the guest's clock could not be read from the obs page (%s)" % ("; ".join(self.errors[:1]) or
                                                                                    "too few samples")]
        g0 = self.to_guest(t_ready)
        rel = lambda t: self.to_guest(t) - g0
        return judge_five(0.0, rel(t_nk) if t_nk is not None else None,
                          [(rel(t_ready + a), rel(t_ready + b_)) for a, b_ in holds],
                          rel(last_human) if last_human is not None else None)


class _SlowGuest:
    """Ruling 102's offline clock: the host's time made up (sleep moves it on), the guest's running at rate of it."""

    def __init__(self, rate, t0=1000.0, die_at=None):
        self.t = self.t0 = t0
        self.rate = rate
        self.die_at = die_at                  # item 6d: the host's time QEMU dies at, or None
        self.proc = self

    def poll(self):
        return 9 if self.die_at is not None and self.t >= self.die_at else None

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s

    def guest_ms(self):
        if self.poll() is not None:
            raise RuntimeError("the monitor is closed")
        return self.t, (self.t - self.t0) * self.rate * 1000.0


def slow_clock(rate, die_at=None):
    """A GuestClock on _SlowGuest(rate), sampled at its ready line (host time t0)."""
    fk = _SlowGuest(rate, die_at=die_at)
    clock = GuestClock(fk)
    clock.now, clock.sleep = fk.now, fk.sleep
    clock.sample()
    return fk, clock


class Road:
    """The hands' side of an update, step by step, with what each step may write."""

    def __init__(self, b, tw, data):
        self.b, self.tw, self.data = b, tw, data
        self.n = sectors_of(len(data))
        self.place = 1
        self.first_end = None
        self.want_end = None
        self.i_reset = None             # after try_: the trace's index where the next start's firmware began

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
            want = b"seed: begin %s %04x" % (NAMES[place].encode(), sectors_of(len(data)))
            ex, p = ask(tw, ch.o_begin(len(data), shahex(data)), "seed begin", None, want)
            ev = tw.ev(i0, tw.sync())
            p += judge_writes(ev, [PLACE_AT[place]]) + (judge_readback(ev, want) if not p else [])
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
            ev = tw.ev(i0, tw.sync())
            seeds = range(PLACE_AT[self.place] + 1, PLACE_AT[self.place] + 1 + self.n)
            p += judge_writes(ev, [PLACE_AT[self.place]]) + (judge_readback(ev, want, seeds) if not p else [])
            self.b.expect(PLACE_AT[self.place], hdr_pack(self.place, self.data))
            return want.decode() + "; every seed sector read, the header written and read back", came_of(ex), \
                p + self.b.disk_problems()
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
            ev = tw.ev(i0, tw.sync())          # 7.6 reads the record afresh for every seed order: those reads may come
            p += judge_no_io(ev, set(range(PLACE_AT[self.place], PLACE_AT[self.place] + 2048)))
            p += judge_writes(ev, [])
            return "the first answer again, byte for byte; the place not read, nothing written", came_of(ex), p
        return self.step(name, c)

    def try_(self, seq, record_at, good=0, name="try", reset=True):
        """seed try: the record written and read back, the answer; with reset, then germos restart's road: the
        old driver's flush before the reset (ruling 96), and the next start's first firmware line."""
        tw = self.tw

        def c():
            i0 = tw.sync()
            want = b"seed: try %s %08x" % (NAMES[self.place].encode(), seq)
            ex, p = ask(tw, ch.o_word(b"seed try"), "seed try", None, want)
            ev = tw.ev(i0, tw.sync())
            p += judge_writes(ev, [record_at]) + (judge_readback(ev, want) if not p else [])
            self.b.expect(record_at, rec_pack(seq, good, 1, self.place, len(self.data), hashlib.sha256(self.data).digest()))
            p += self.b.disk_problems()                  # before the reset: the next start's writes are its own
            self.i_reset = i0
            if reset and not p:
                i_w = next((i0 + k for k, e in enumerate(ev) if e[1] == "W"), i0)
                if tw.wait_line_n(rb"BdsDxe: loading", tw.since(0).count(b"BdsDxe: loading") + 1, 30) is None:
                    p.append("no reset within 30 s of the try's answer")
                else:
                    tw.sync()
                    evs = tw.ev(0)
                    p += judge_flush_before_reset(evs, i_w)
                    self.i_reset = stream_pos(evs, b"BdsDxe: loading", i_w) or i0
            return want.decode() + "; the record written at %d and read back%s" % (
                record_at, "; the flush, then the reset" if reset else ""), came_of(ex), p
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
    i_sync = r.i_reset if r.i_reset is not None else tw.sync()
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
        p += judge_writes(ev, [RECORD_AT[1]]) + judge_flush(ev, RECORD_AT[1], want) + judge_readback(ev, want)
        b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
        return want.decode() + "; the record at 1032, read back, then the flush, then the answer", came_of(ex), \
            p + b.disk_problems()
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
                    steps.append(lambda: r.try_(2, RECORD_AT[1], name=None, reset=False))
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
    """5.4, the five minutes, with the chooser and the HP's two live parts (ruling 84): a try started, healthy
    and never kept restarts by itself at 300 s of its own clock (rulings 91, 95), the old driver's flush before
    the reset (96), and the chooser then finds `trying`: fail, the good one."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    notes, disk_sha = live_disk_notes()
    tw = road_start(b, notes, plant, live_entries())           # ruling 84: the HP's two live parts
    m1 = model_chooser(plant, {}, set())
    line, i_ready = next_start_case(b, tw, 1, m1, "start1", tco=(True, False, False))
    r = tw.wait_line_n(READY, 1, 5) if i_ready is not None else None
    t_ready = tw.time_at(r.end() - 1) if r else None
    clock = GuestClock(tw)
    if t_ready:
        clock.sample()

    def c_live():                                              # ruling 91: healthy, and still not kept
        if t_ready is None:
            return "the ready line", "none", ["no ready line"]
        tw.wait_line_n(rb"S8: healthy", 1, 120)
        ex, p = facts_judge(tw, {"place": "a", "try": "yes", "state": "trying", "health": "yes"})
        p = judge_live(tw.since(0), tw.obs_disk(), disk_sha) + p
        return "both live parts loaded, S8: healthy, facts: health yes, state trying", came_of(ex), p
    b.case("live", c_live)
    nk, reached = None, 0.0
    if t_ready:                                                # ruling 102: in the guest's seconds, at most 600 of the host's
        nk = clock.wait_guest(t_ready, KEEP_S + 40, lambda s: tw.wait_line_n(rb"seed: not kept [0-9a-f]{8}\r\n", 1, s))
        clock.sample()
        reached = clock.guest_since(t_ready)

    def c_five():
        if t_ready is None:
            return "the ready line", "none", ["no ready line"]
        t = tw.time_at(nk.end() - 1) if nk else None
        p = [clock.died] if clock.died else \
            (judge_reached(reached, KEEP_S + FIVE_LATE, "the five minutes need") if not nk else []) or \
            clock.judged(t_ready, t)
        if nk and ch.answer_in(nk.group(0).rstrip(b"\r\n")) != b"seed: not kept":
            p.append("'seed: not kept' not sealed")
        if nk:
            tw.wait_line_n(rb"chooser: start [^\r\n]*\r\n", 2, BOOT_S)
            tw.sync()
            p += judge_flush_before_reset(tw.ev(0), stream_pos(tw.ev(0), b"seed: not kept") or 0, "'seed: not kept'")
        return "seed: not kept at 300 s of the guest's clock, sealed, then the flush and the reset", \
            ("%.1f s of the guest's" % (clock.to_guest(t) - clock.to_guest(t_ready))) if (nk and clock.known()) else \
            ("none in %.1f s of the guest's" % reached if not nk else "its clock unknown"), p
    b.case("five", c_five)
    m2 = model_chooser(m1["final"], {}, set())
    i_s = (stream_pos(tw.ev(0), b"seed: not kept") if nk else None) or tw.sync()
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
            next_start_case(b, tw, 2, m2, "start2", r.i_reset if r.i_reset is not None else tw.sync())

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
        (ch.o_begin(CAPACITY + 1, one_sha), "seed begin", None, b"seed: size"),
        (ch.o_begin(0x80000001, one_sha), "seed begin", None, b"seed: size"),       # ruling 92: the high bits
        (ch.o_begin(0xFFFFFFFF, one_sha), "seed begin", None, b"seed: size")],
        "seed: size to 0, 1,048,065, 80000001 and ffffffff bytes"))
    r = Road(b, tw, data)
    r.begin(1)
    b.case("put-range", orders_case(b, tw, [
        (ch.o_put(n, bytes(SECTOR)), "seed put", n, b"seed: order"),
        (ch.o_put(2046, bytes(SECTOR)), "seed put", 2046, b"seed: order"),
        (ch.o_put(0x8000, bytes(SECTOR)), "seed put", 0x8000, b"seed: order"),          # ruling 92
        (ch.o_put(0xFFFF, bytes(SECTOR)), "seed put", 0xFFFF, b"seed: order")],
        "seed: order to a put at or past the upload's sector count, 8000 and ffff among them"))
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
        ev = tw.ev(i0, tw.sync())
        p += judge_writes(ev, [RECORD_AT[1]]) + (judge_readback(ev, want) if not p else [])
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
        else:
            tw.sync()
            i_w = next((i0 + k for k, e in enumerate(ev) if e[1] == "W"), i0)
            p += judge_flush_before_reset(tw.ev(0), i_w)
        return want.decode() + "; the record at 1032, read back; order: restart; the flush; the restart", came_of(ex), \
            p + b.disk_problems()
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
        p += judge_flush(ev, RECORD_AT[1], want) + judge_readback(ev, want)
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
    290 s to 320 s; 'keys', a mouse move every second from 293 s to 318 s; 'sitting', a sitting from 290 s to
    320 s (ruling 96). Judged by the guest's own clock (ruling 95), the flush before the reset. The times are
    the guest's seconds too, waited for up to 600 s of the host's; a hold that did not cover the guest's 300 s is
    red as "the run was too slow to judge" (ruling 102)."""
    def fn(b):
        s = b.ctx["seeds"]
        data = s["pad"]
        sha = hashlib.sha256(data).digest()
        plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
        plant.update(place_sectors(1, data))
        tw = standin_make(b, ho(b, 1, True, 3, "try", data), plant=plant)
        r = tw.wait_line_n(READY, 1, 5)
        t_ready = tw.time_at(r.end() - 1) if r else time.time()
        clock = GuestClock(tw)
        clock.sample()
        rx = rb"seed: not kept [0-9a-f]{8}\r\n"
        holds, cover = [], []
        start_at = {"line": 290, "keys": 293, "sitting": 290}[kind]

        def until(g):                            # ruling 102: the guest's seconds, at most 600 s of the host's
            return clock.wait_guest(t_ready, g, lambda s: tw.wait_line_n(rx, 1, s))
        early = until(start_at - 30)
        if kind == "line":
            early = early or until(290)
            if not early:
                pos = tw.mark()
                tw.typed("x", pos)
                t_from = time.time() - t_ready
                early = until(320)
                tw.key("backspace")
                holds = [(t_from, time.time() - t_ready)]
            cover = holds
        elif kind == "sitting":                  # ruling 96: a sitting holds the five minutes
            early = early or until(290)
            if not early:
                pos = tw.mark()
                tw.typed("! trial\n", pos)
                t_from = time.time() - t_ready
                early = until(320)
                tw.type("\x1b")
                holds = [(t_from, time.time() - t_ready)]
            cover = holds
        else:
            early = early or until(293)
            t, first = 293, None
            while not early and t <= 318 and not clock.died:
                tw.mouse(3, 0)
                first = time.time() - t_ready if first is None else first
                t += 1
                early = until(t)
            if first is not None:                # the moves hold it from the first to 5 s after the last
                cover = [(first, tw.last_human - t_ready + BUSY_S)]
        last = tw.last_human if tw.last_human else None
        nk = early or tw.wait_line_n(rx, 1, 40)
        clock.sample()

        def c_five():
            t = tw.time_at(nk.end() - 1) if nk else None
            hg = [(clock.guest_since(t_ready, t_ready + a), clock.guest_since(t_ready, t_ready + b_)) for a, b_ in cover]
            p = [clock.died] if clock.died else \
                judge_hold(hg, clock.guest_since(t_ready, t) if t is not None else None) or \
                clock.judged(t_ready, t, holds, last)
            if nk and clock.known():
                came = "%.1f s of the guest's after the ready line" % (clock.to_guest(t) - clock.to_guest(t_ready))
            else:
                came = "none" if not nk else "its clock unknown"
            return "seed: not kept held back by the owner's %s, then at the first turn after (the guest's clock)" % kind, \
                came, p
        b.case("five", c_five)

        def c_restart():
            p = [] if tw.wait_line_n(rb"order: restart\r\n", 1, 10) else ["no order: restart"]
            p += [] if tw.wait_line_n(rb"standin: alive", 2, 60) else ["no restart"]
            if not p:
                tw.sync()
                p += judge_flush_before_reset(tw.ev(0), stream_pos(tw.ev(0), b"seed: not kept") or 0, "'seed: not kept'")
            return "order: restart, the flush, then the restart", "-", p
        b.case("restart", c_restart)
        tw.kill()
        b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))
    return fn


QUIET_UNTIL = 320.0                          # ruling 91: the boots that must not restart live this long
QUIET_WAIT = QUIET_UNTIL + 1.0               # item 6d: waited for to 1 s past the time they are judged by


def quiet_boot(kind):
    """Ruling 91, the five minutes the other way: 'tryno', a start with try no (from a, settled); 'kept', a try
    kept at once: each lives past 320 s of the guest's clock with no 'seed: not kept' and no restart."""
    def fn(b):
        s = b.ctx["seeds"]
        data = s["pad"]
        sha = hashlib.sha256(data).digest()
        if kind == "tryno":
            plant = {RECORD_AT[1]: rec_pack(5, 1, 0)}
            plant.update(place_sectors(1, data))
            tw = standin_make(b, ho(b, 1, False, 5, "good", data), plant=plant)
        else:
            plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
            plant.update(place_sectors(1, data))
            tw = standin_make(b, ho(b, 1, True, 3, "try", data), plant=plant)
        r = tw.wait_line_n(READY, 1, 5)
        t_ready = tw.time_at(r.end() - 1) if r else time.time()
        pos_ready = r.end() if r else 0
        clock = GuestClock(tw)
        clock.sample()
        if kind == "kept":
            def c_keep():
                want = b"seed: kept a 00000004"
                ex, p = ask(tw, ch.o_keep(3), "seed keep", None, want)
                b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
                return want.decode() + " at once", came_of(ex), p
            b.case("keep", c_keep)
        clock.wait_guest(t_ready, QUIET_WAIT)           # ruling 102: the guest's 321 s, at most 600 s of the host's
        clock.sample()
        reached = clock.guest_since(t_ready)

        def c_quiet():
            p = judge_quiet_past(tw.since(pos_ready), t_ready, QUIET_UNTIL, tw.time_at)
            if clock.died:
                p.append(clock.died)
            elif not clock.known():
                p.append("the guest's clock could not be read from the obs page")
            elif not p:
                p = judge_reached(reached, QUIET_UNTIL, "a quiet boot must live")
            facts_ex, pf = facts_judge(tw, {"try": "yes" if kind == "kept" else "no"})
            return "no seed: not kept, no restart, %.0f s of the guest's clock after the ready line (%s)" % (
                QUIET_UNTIL, "try no" if kind == "tryno" else "kept"), \
                ("%.0f s of the guest's" % (clock.to_guest(time.time()) - clock.to_guest(t_ready))) if clock.known() \
                else "-", p + pf
        b.case("quiet", c_quiet)
        tw.kill()
        b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))
    return fn


def second_boot(b):
    """Ruling 83's `second`, with the HP's two live parts (ruling 84): started by the stand-in from a after a
    keep (1024 `trying` seq 3, good the file, try a; 1032 `settled` seq 4, good a): the upload goes to b, its
    end, then the try's record to 1024, seq 5, good a, try b, read back; the flush, the restart. The live parts
    loaded, nothing called outside a turn, no error."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(4, 1, 0)}
    plant.update(place_sectors(1, data))
    notes, disk_sha = live_disk_notes()
    tw = standin_make(b, ho(b, 1, False, 4, "good", data), notes, live_entries(), plant)
    b.case("facts", lambda: facts_case(tw, {"place": "a", "try": "no", "seq": "00000004", "good": "a",
                                           "state": "settled"}))

    def c_live():
        tw.wait_line_n(rb"S8: healthy", 1, 120)
        ex, p = facts_judge(tw, {"health": "yes"})
        return "both live parts loaded, S8: healthy, facts: health yes", came_of(ex), \
            judge_live(tw.since(0), tw.obs_disk(), disk_sha) + p
    b.case("live", c_live)
    r = Road(b, tw, data)
    r.begin(2, name="begin-b")
    r.puts(name="puts-b")
    r.end(name="end-b")
    r.try_(5, RECORD_AT[0], good=1, name="try-b")

    def c_after():
        ok = tw.wait_line_n(rb"standin: alive", 2, 60)
        p = [] if ok else ["no restart"]
        p += judge_live(tw.since(0), None, disk_sha)[:-1] if ok else []
        return "the restart; the live parts' words still clean", "-", p
    b.case("after", c_after)
    tw.kill()
    b.case("disk", lambda: ("the whole disk (the notes store may gain the boots' notes)", "compared", b.disk_problems()))


def second_keep_boot(b):
    """Ruling 83's `second-keep`: 1024 `try` seq 5, 1032 `trying` seq 6, good a, try b, started by the stand-in
    from b with try yes: seed: kept b 00000007, the record to 1024, read back and flushed before the answer."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(5, 1, 1, 2, len(data), sha), RECORD_AT[1]: rec_pack(6, 1, 2, 2, len(data), sha)}
    plant.update(place_sectors(1, data))
    plant.update(place_sectors(2, data))
    tw = standin_make(b, ho(b, 2, True, 6, "try", data), plant=plant)
    b.case("facts", lambda: facts_case(tw, {"place": "b", "try": "yes", "seq": "00000006", "good": "a",
                                           "state": "trying"}))

    def c_keep():
        i0 = tw.sync()
        want = b"seed: kept b 00000007"
        ex, p = ask(tw, ch.o_keep(6), "seed keep", None, want)
        ev = tw.ev(i0, tw.sync())
        p += judge_writes(ev, [RECORD_AT[0]], {"the good place": range(2048, 4096), "the try's place": range(4096, 6144),
                                              "the newest copy": [RECORD_AT[1]]})
        p += judge_flush(ev, RECORD_AT[0], want) + judge_readback(ev, want)
        b.expect(RECORD_AT[0], rec_pack(7, 2, 0))
        return want.decode() + "; the record at 1024, read back, flushed, then the answer", came_of(ex), \
            p + b.disk_problems()
    b.case("keep", c_keep)
    b.case("facts-kept", lambda: facts_case(tw, {"seq": "00000007", "good": "b", "state": "settled"}))
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def keep_live_boot(b):
    """Ruling 106: a `seed keep` with the HP's two live parts, as every keep on the HP will be (ruling 84). Started
    by the stand-in from a with try yes (1024 `trying` seq 3, good the file, try a; 1032 `try` seq 2): the parts
    loaded and S8: healthy, then seed: kept a 00000004, the record at 1032, read back and flushed before the
    answer; the live parts' words still clean after it."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, len(data), sha), RECORD_AT[1]: rec_pack(2, 0, 1, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    notes, disk_sha = live_disk_notes()
    tw = standin_make(b, ho(b, 1, True, 3, "try", data), notes, live_entries(), plant)
    b.case("facts", lambda: facts_case(tw, {"place": "a", "try": "yes", "seq": "00000003", "good": "file",
                                           "state": "trying"}))

    def c_live():
        tw.wait_line_n(rb"S8: healthy", 1, 120)
        ex, p = facts_judge(tw, {"health": "yes"})
        return "both live parts loaded, S8: healthy, facts: health yes", came_of(ex), \
            judge_live(tw.since(0), tw.obs_disk(), disk_sha) + p
    b.case("live", c_live)

    def c_keep():
        i0 = tw.sync()
        want = b"seed: kept a 00000004"
        ex, p = ask(tw, ch.o_keep(3), "seed keep", None, want)
        ev = tw.ev(i0, tw.sync())
        p += judge_writes(ev, [RECORD_AT[1]], {"the good place": range(2048, 4096), "the newest copy": [RECORD_AT[0]]})
        p += judge_flush(ev, RECORD_AT[1], want) + judge_readback(ev, want)
        b.expect(RECORD_AT[1], rec_pack(4, 1, 0))
        return want.decode() + "; the record at 1032, read back, flushed, then the answer", came_of(ex), \
            p + b.disk_problems()
    b.case("keep", c_keep)

    def c_kept():
        ex, p = facts_judge(tw, {"seq": "00000004", "good": "a", "state": "settled", "health": "yes"})
        return "facts: seq 00000004, good a, settled, health yes; the live parts' words still clean", came_of(ex), \
            judge_live(tw.since(0), tw.obs_disk(), disk_sha) + p
    b.case("facts-kept", c_kept)
    tw.kill()
    b.case("disk", lambda: ("the whole disk (the notes store may gain the boot's notes)", "compared", b.disk_problems()))


def big_c_boot(b):
    """Ruling 83: the big upload into c, its last sector partition sector 8,191: started from b, good a."""
    s = b.ctx["seeds"]
    plant = {RECORD_AT[1]: rec_pack(2, 1, 0)}
    plant.update(place_sectors(1, s["pad"]))
    plant.update(place_sectors(2, s["pad"]))
    tw = standin_make(b, ho(b, 2, False, 2, "good", s["pad"]), plant=plant)
    r = Road(b, tw, s["big"])
    r.begin(3, name="begin-big-c")
    r.puts(name="puts-big-c")
    r.end(name="end-big-c")
    tw.kill()
    b.case("disk", lambda: ("the whole disk, place c's last sector 8,191 written", "compared",
                            b.disk_problems() + ([] if ESP_FIRST + 8191 in b.overlay else ["8,191 never expected"])))


def max_seq_boot(b):
    """Rulings 80 and 89: at seq ffffffff the next record's seq is 0, not valid, so it does not read back: keep
    and try answer seed: disk, nothing is kept and nothing restarts. The copy written (if the seed writes before
    it reads back) holds exactly the record with seq 0."""
    s = b.ctx["seeds"]
    data = s["pad"]
    sha = hashlib.sha256(data).digest()
    plant = {RECORD_AT[0]: rec_pack(0xFFFFFFFF, 0, 2, 1, len(data), sha)}
    plant.update(place_sectors(1, data))
    tw = standin_make(b, ho(b, 1, True, 0xFFFFFFFF, "try", data), plant=plant)

    def disk_answer(line, order, wrec, what):
        i0 = tw.sync()
        ex, p = ask(tw, line, order, None, b"seed: disk")
        ev = tw.ev(i0, tw.sync())
        inside, _ = part_writes(ev)
        if inside not in ([], [RECORD_AT[1]]):
            p.append("the boot partition's writes were %r, not none or the other copy" % inside)
        if inside:
            b.expect(RECORD_AT[1], wrec)
        p += b.disk_problems()
        return p, ex

    def c_keep():
        p, ex = disk_answer(ch.o_keep(0xFFFFFFFF), "seed keep", rec_pack(0, 1, 0), "keep")
        ex2, p2 = facts_judge(tw, {"seq": "ffffffff", "state": "trying", "good": "file"})
        return "seed: disk to keep ffffffff; nothing kept (facts: seq ffffffff, trying)", came_of(ex), p + p2
    b.case("keep-max", c_keep)

    def c_try():
        plant_now(b, RECORD_AT[0], rec_pack(0xFFFFFFFF, 0, 3, 1, len(data), sha))
        plant_now(b, RECORD_AT[1], Z) if ESP_FIRST + RECORD_AT[1] in b.overlay else None
        p = []
        for step in (lambda: ask(tw, ch.o_begin(1, shahex(b"M")), "seed begin", None, b"seed: begin b 0001"),
                     lambda: ask(tw, ch.o_put(0, b"M" + bytes(511)), "seed put", 0, b"seed: put 0000"),
                     lambda: ask(tw, ch.o_word(b"seed end"), "seed end", None, b"seed: end b %s" % sha16(b"M").encode())):
            ex, pp = step()
            p += pp
        b.expect(PLACE_AT[2] + 1, b"M" + bytes(511))
        b.expect(PLACE_AT[2], hdr_pack(2, b"M"))
        pos = tw.mark()
        pp, ex = disk_answer(ch.o_word(b"seed try"), "seed try", rec_pack(0, 0, 1, 2, 1, hashlib.sha256(b"M").digest()), "try")
        p += pp
        time.sleep(8.0)
        later = tw.since(pos)
        if b"order: restart" in later or b"standin: alive" in later:
            p.append("a restart after seed: disk")
        return "seed: disk to try at seq ffffffff (newest failed); no order: restart, no restart in 8 s", came_of(ex), p
    b.case("try-max", c_try)
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


def readback_boot(b):
    """Ruling 89: a byte changed on the disk after its put and before seed end: seed: wrong with the sum of what
    is on the disk; every seed sector read before the answer; the sector put again, then seed: end."""
    s = b.ctx["seeds"]
    data = s["pad"]
    tw = standin_make(b, ho(b))
    r = Road(b, tw, data)
    r.begin(1)
    r.puts()
    bad = bytearray(data)
    bad[5 * SECTOR + 17] ^= 0xFF

    def c_wrong():
        sec = bytes(bad[5 * SECTOR:6 * SECTOR])
        plant_now(b, PLACE_AT[1] + 6, sec)
        i0 = tw.sync()
        want = b"seed: wrong %s" % sha16(bytes(bad)).encode()
        ex, p = ask(tw, ch.o_word(b"seed end"), "seed end", None, want)
        ev = tw.ev(i0, tw.sync())
        p += judge_writes(ev, []) + (judge_readback(ev, want, range(PLACE_AT[1] + 1, PLACE_AT[1] + 1 + r.n)) if not p else [])
        return want.decode() + " (a byte changed on the disk), every sector read, nothing written", came_of(ex), \
            p + b.disk_problems()
    b.case("end-wrong-disk", c_wrong)

    def c_again():
        i0 = tw.sync()
        ex, p = ask(tw, ch.o_put(5, data[5 * SECTOR:6 * SECTOR]), "seed put", 5, b"seed: put 0005")
        b.expect(PLACE_AT[1] + 6, data[5 * SECTOR:6 * SECTOR])
        return "sector 5 put again", came_of(ex), p + judge_readback(tw.ev(i0, tw.sync()), b"seed: put 0005")
    b.case("put-again", c_again)
    r.end(name="end-right")
    tw.kill()
    b.case("disk", lambda: ("the whole disk", "compared", b.disk_problems()))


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
        p += pp + judge_writes(ev, [RECORD_AT[1]]) + judge_flush(ev, RECORD_AT[1], want) + judge_readback(ev, want)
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
        Spec("note-past", "chooser", "6", EX_CASES, ex_boot("r0=1:file:settled r1=2:file:try:a place=a note=lost",
                                                            past=True)),
    ]
    for kind in ("range-try", "range-good", "return-try", "return-good", "return-file", "junk-file"):   # rulings 97, 88
        out.append(Spec(kind, "chooser", "6", EX_CASES, planted_boot(kind)))
    for f in tuple(S0_FIELDS) + ("unread",):                                                           # ruling 96
        out.append(Spec("s0-" + f, "chooser", "6", EX_CASES, planted_boot("s0-" + f)))
    for name in BAD_FIELDS + ("equal", "max-settled", "max-try"):
        out.append(Spec("rec-" + name, "chooser", "6", EX_CASES, field_boot(name)))
    out += [
        Spec("hang1", "chooser", "6", ["first", "reset", "second", "seed", "disk"], hang_boot("hang1"), weight=9),
        Spec("hang6", "chooser", "6", ["first", "reset", "second", "seed", "disk"], hang_boot("hang6"), weight=4),
        Spec("fault", "chooser", "6", ["first", "reset", "second", "seed", "disk"], hang_boot("fault")),
        Spec("kill-z1", "chooser", "6", EX_CASES[:4] + ["killed", "next", "disk"], z1_boot),
        Spec("kill-f1", "chooser", "6+7", KILL_CASES, kill_boot("f1")),     # its facts read the record: item 7's too
        Spec("road", "both", "6+7", ROAD_CASES, road_boot, weight=3),
    ]
    for st in ("w1", "put0", "putlast", "end", "try", "c1", "keep"):
        out.append(Spec("kill-" + st, "both", "6+7", KILL_CASES, kill_boot(st), weight=2))
    out += [
        Spec("never-kept", "both", "6+7", ["start1", "live", "five", "start2", "facts2", "disk"], never_kept_boot,
             weight=30),
        Spec("lost", "both", "6+7", ["start1", "begin", "puts", "end", "end-twice", "try-dropped", "keep-dropped", "disk"],
             lost_boot("dropped"), weight=2),
        Spec("lost-q", "both", "6+7", ["start1", "begin", "puts", "end", "try-q", "try-again", "start2", "keep-q",
                                       "keep-again", "disk"], lost_boot("q"), weight=2),
        Spec("upload", "seed", "7", UPLOAD_CASES, upload_boot, ("standin",), weight=2),
        Spec("big-upload", "seed", "7", ["begin-big", "puts-big", "end-big", "disk"], big_upload_boot, ("standin",), 20),
        Spec("keep", "seed", "7", ["facts-trying", "keep-wrong-seq", "keep", "keep-again", "facts-kept", "begin-after",
                                   "disk"], keep_boot, ("standin",)),
        Spec("keep-refusals", "seed", "7", ["keep-other-place", "keep-not-trying", "keep-right", "disk"],
             keep_refusals_boot, ("standin",)),
        Spec("keep-no-try", "seed", "7", ["keep-no-try", "disk"], keep_no_try_boot, ("standin",)),
        Spec("try-refusals", "seed", "7", ["try-order", "try-not-healthy", "try-line", "try-not-now", "try-healthy",
                                           "try-pending", "disk"], try_refusals_boot, ("standin",), weight=8),
        Spec("five-line", "seed", "7", ["five", "restart", "disk"], five_boot("line"), ("standin",), weight=30),
        Spec("five-keys", "seed", "7", ["five", "restart", "disk"], five_boot("keys"), ("standin",), weight=30),
        Spec("five-sitting", "seed", "7", ["five", "restart", "disk"], five_boot("sitting"), ("standin",), weight=30),
        Spec("five-tryno", "seed", "7", ["quiet", "disk"], quiet_boot("tryno"), ("standin",), weight=30),
        Spec("five-kept", "seed", "7", ["keep", "quiet", "disk"], quiet_boot("kept"), ("standin",), weight=30),
        Spec("second", "seed", "7", ["facts", "live", "begin-b", "puts-b", "end-b", "try-b", "after", "disk"],
             second_boot, ("standin",), weight=6),
        Spec("second-keep", "seed", "7", ["facts", "keep", "facts-kept", "disk"], second_keep_boot, ("standin",)),
        Spec("keep-live", "seed", "7", ["facts", "live", "keep", "facts-kept", "disk"], keep_live_boot, ("standin",)),   # 106
        Spec("big-upload-c", "seed", "7", ["begin-big-c", "puts-big-c", "end-big-c", "disk"], big_c_boot, ("standin",),
             weight=20),
        Spec("max-seq", "seed", "7", ["keep-max", "try-max", "disk"], max_seq_boot, ("standin",)),
        Spec("readback", "seed", "7", ["begin", "puts", "end-wrong-disk", "put-again", "end-right", "disk"],
             readback_boot, ("standin",), weight=2),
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
            "sector0_ok": kw.get("sector0", True), "flush_fails": bool(kw.get("flush_fails"))}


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


def both_unreadable_first_fails(faults):
    """A drawn state where HANDS.md 8.2 rule 2's 'writes nothing more' decides: both copies unreadable and the
    first zeroing fails. Item 5b brought hands.py in line (ruling 81), so the sweep no longer leaves these out
    (ruling 94); it only counts them."""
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
    f("judge_flush: FLUSH CACHE (0xE7), not the old driver's 0xEA (ruling 96)",
      judge_flush([W(1032), (0.0, "C", 0xE7, None)] + S(kept), 1032, b"seed: kept a 00000004"))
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
    g("judge_reset: a triple fault, the next line 12 s later", judge_reset(10.0, 22.0, RESET_FAULT))
    f("judge_reset: a triple fault, the next line 70 s later", judge_reset(10.0, 80.0, RESET_FAULT))
    f("judge_reset: none", judge_reset(10.0, None, RESET_FAULT))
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
    g("judge_evidence_seed: the live part loaded, no recovery",
      judge_evidence_seed(b"S8: part i8042 live dd052b56e8cee593\r\nS7: keyboard ready\r\n"))
    f("judge_evidence_seed: S8: recovery i8042 watchdog",
      judge_evidence_seed(b"S8: part i8042 live dd052b56e8cee593\r\nS8: recovery i8042 watchdog\r\n"))
    f("judge_evidence_seed: no recovery, but the live part never loaded (ruling 96)",
      judge_evidence_seed(b"S8: sha256 ok\r\nS7: keyboard ready\r\n"))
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


class _StubTwin:
    """For the offline part: canned answers to hand lines (send_line's resends) and a trace whose marker never
    comes (sync's error)."""

    def __init__(self, answers):
        self.answers, self.sent, self.resent = list(answers), [], 0
        self.cv, self.marks, self.events = threading.Condition(), 0, []
        self.proc = type("P", (), {"poll": staticmethod(lambda: None)})()

    def ask(self, line, look=False):
        self.sent.append(line)
        a = self.answers.pop(0) if self.answers else None
        return ch.made_exchange([ch.sealed(a)] if a else [])

    def tell(self, line):
        pass


def offline_rulings(g, f, work):
    """Rulings 80 to 97 (item 5c): for each, the wrong chooser or seed it is about, as a transcript, a trace or
    a disk, fails here; and the right one passes."""
    W = lambda ps, n=1: (0.0, "W", ESP_FIRST + ps, n)
    R = lambda ps, n=1: (0.0, "R", ESP_FIRST + ps, n)
    C = lambda c: (0.0, "C", c, None)
    S = lambda bs: [(0.0, "S", c, None) for c in bs]
    mk = lambda text: ch.made_exchange([ch.sealed(text)])
    sha = hashlib.sha256(b"the seed in its place").digest()
    # 83: the second update
    plant = {RECORD_AT[0]: rec_pack(3, 0, 2, 1, 21, sha), RECORD_AT[1]: rec_pack(4, 1, 0)}
    i, r = newest_of(plant)
    got = (NAMES[begin_place(r["good"], 1)], RECORD_AT[1 if i == 0 else 0], r["seq"] + 1)
    g("ruling 83: second's upload goes to b, its try record to 1024 with seq 5", [] if got == ("b", 1024, 5) else
      ["%r" % (got,)])
    f("ruling 83: a seed that writes second's try record over the newest copy (1032)", judge_writes([W(1032)], [1024],
                                                                                                  {"the newest copy": [1032]}))
    f("ruling 83: a seed that uploads second's seed into c", ch.judge_answer(mk(b"seed: begin c 00a0"), "seed begin", None,
                                                                           b"seed: begin b 00a0"))
    plant = {RECORD_AT[0]: rec_pack(5, 1, 1, 2, 21, sha), RECORD_AT[1]: rec_pack(6, 1, 2, 2, 21, sha)}
    i, r = newest_of(plant)
    g("ruling 83: second-keep's record goes to 1024 with seq 7", [] if (RECORD_AT[1 if i == 0 else 0], r["seq"] + 1) ==
      (1024, 7) else ["%r" % ((i, r["seq"]),)])
    f("ruling 83: a seed that keeps the second try with seq 6", ch.judge_answer(mk(b"seed: kept b 00000006"), "seed keep",
                                                                              None, b"seed: kept b 00000007"))
    g("ruling 83: the big upload into c ends at partition sector 8,191", [] if max(place_sectors(3, bytes(CAPACITY))) == 8191
      else ["%d" % max(place_sectors(3, bytes(CAPACITY)))])
    f("ruling 83: a seed that writes c's last sector one past it", judge_writes([W(8192)], [8191]))
    # 84: the HP's live parts
    _, dsha = live_disk_notes()
    live = LIVE_LINE_I8042 + b"\r\nS8: part disk live " + dsha.encode() + b"\r\nS8: healthy 8\r\n"
    zero = {k: 0 for k in OBS_DISK}
    g("ruling 84: both live parts loaded, the disk words clean", judge_live(live, zero, dsha))
    f("ruling 84: the disk part not loaded", judge_live(live.replace(b"part disk live", b"part disk bad hash"), zero, dsha))
    f("ruling 84: a seed that goes round disk_gate: a call into the part outside a turn",
      judge_live(live, dict(zero, disk_outside=1), dsha))
    f("ruling 84: a seed that stops with an ERR: line", judge_live(live + b"ERR: disk gate\r\n", zero, dsha))
    # 85: a place whose header is right and whose bytes are not
    d, fl, rf, kw = parse_words("r0=5:a:settled place=a:bad")
    m = model_chooser(d, fl, rf, **kw)
    g("ruling 85: place=a:bad is not whole: the file, why check", [] if m["line"] ==
      "chooser: start file try no seq 00000005 why check" else [m["line"]])
    f("ruling 85: a chooser that checks the header and not the bytes",
      judge_lines(b"chooser: start a try no seq 00000005 why good\r\n", m["lines"]))
    # 86: a write that says success and does not land; a flush that fails
    d, fl, rf, kw = parse_words("r0=1:file:settled r1=2:file:try:a place=a")
    m = model_chooser(d, {RECORD_AT[0]: (LOST,)}, rf, **kw)
    g("ruling 86: kind 4 on the `trying` copy: note, seq 2, nothing lands", [] if (m["line"], m["landed"]) ==
      ("chooser: start file try no seq 00000002 why note", []) else [model_text(m)])
    m2 = model_chooser(d, {0: (FLUSHFAIL,)}, rf, **kw)
    g("ruling 86: kind 5, the flush fails: note, seq 3, the note landed", [] if (m2["line"], m2["landed"]) ==
      ("chooser: start file try no seq 00000003 why note", [1024]) else [model_text(m2)])
    f("ruling 86: a chooser that starts the try though its flush failed",
      judge_lines(b"chooser: start a try yes seq 00000003 why try\r\n", m2["lines"]))
    f("ruling 86: a chooser that trusts a write that did not land",
      judge_lines(b"chooser: start a try yes seq 00000003 why try\r\n", m["lines"]))
    blob = faults_copy(FAULTS_MARK + bytes(8 + 8 * FAULTS_MAX), {RECORD_AT[0]: (LOST,), 0: (FLUSHFAIL, SPOIL + 510)})
    pairs = [struct.unpack_from("<II", blob, 16 + 8 * k) for k in range(3)]
    g("ruling 86, 96: the fault table carries kinds 4, 5 and 0x10000 + N", [] if struct.unpack_from("<I", blob, 8)[0] == 3
      and sorted(pairs) == sorted([(1024, 4), (0, 5), (0, SPOIL + 510)]) else ["%r" % pairs])
    # 87: the nine rows
    words = [w for w, _ in doc_chooser_examples()[1]]
    nine = ["r0=9:c:settled r1=10x:a:settled place=c", "r0=3:file:trying:a r1=4x:a:settled place=a",
            "r0=3:file:trying:a r1=4:file:failed:a place=a", "r0=5:a:settled place=a file=missing",
            "r0=5:a:try:b r1=4:a:settled place=a place=b", "r0=5:a:try:b r1=4:a:settled place=a",
            "r0=5:a:try:b r1=4:a:settled place=a place=b refuse=b", "r0=5:a:settled place=a:bad",
            "r0=1:file:settled r1=2:file:try:a place=a:bad"]
    g("ruling 87: the review's nine rows are HANDS.md 10's, each a boot", ["missing: %s" % w for w in nine if w not in words]
      + (["the old row r1=9x is still there"] if "r0=9:c:settled r1=9x:a:settled place=c" in words else []))
    # 88: start none goes back to the firmware; StartImage that returns
    on = (b"BdsDxe: failed to start Boot0002 \"UEFI QEMU HARDDISK QM00001 \" from PciRoot(0x0): Load Error\r\n\r\n"
          b">>Start PXE over IPv4.\r\n")
    g("ruling 88: after 'start none' the firmware goes on to PXE", judge_goes_on(on))
    f("ruling 88: a seed after 'start none'", judge_goes_on(on + b"S7: alive\r\n"))
    # 120: the firmware not held to its spelling. Item 6c's red range/start, rebuilt from its report (its serial text
    # was not kept): the failed start's line came with a letter doubled, the firmware's other lines after it
    tail = b" Boot0002 \"UEFI QEMU HARDDISK QM00001 \" from PciRoot(0x0)/Pci(0x1F,0x2)/Sata(0x0,0xFFFF,0x0): Load Error\r\n"
    g("ruling 120: item 6c's range/start, 'BdsDxe: failed to sttart' (a letter doubled), then PXE",
      judge_goes_on(b"BdsDxe: failed to sttart" + tail + b"\r\n>>Start PXE over IPv4.\r\n"))
    g("ruling 120: the doubled letter in 'BdsDxe' itself, then PXE (a boot option started)",
      judge_goes_on(b"BddsDxe: failed to start" + tail + b"\r\n>>Start PXE over IPv4.\r\n"))
    g("ruling 120: the failed start's line alone, the firmware's own", judge_goes_on(b"BdsDxe: failed to start" + tail))
    f("ruling 120: silence after 'start none' (a chooser that hangs)", judge_goes_on(b""))
    f("ruling 120: after 'start none' only the chooser's own words again",
      judge_goes_on(b"chooser: start none try no seq - why own\r\n"))
    sha_r = hashlib.sha256(b"R").digest()
    m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, 1, sha_r), **place_sectors(1, b"R")},
                      {}, set(), returns={1})
    g("ruling 88: a try whose StartImage returns: its line, then failed, the file why load", [] if m["lines"] == [
        "chooser: start a try yes seq 00000003 why try", "chooser: start file try no seq 00000004 why load"] and
      m["landed"] == [1024, 1032, 2048] and m["halt_after_arm"] else [" / ".join(m["lines"])])
    f("ruling 88: a chooser that stops when the try's StartImage returns",
      judge_lines(b"chooser: start a try yes seq 00000003 why try\r\n", m["lines"]))
    m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0)}, {}, set(), returns={0})
    g("ruling 88: the file's StartImage returns: start none", [] if m["lines"][-1] ==
      "chooser: start none try no seq 00000001 why own" else [m["line"]])
    # 89: the seed's read-back
    put = b"seed: put 0001"
    g("ruling 89: a put written, read back, then answered", judge_readback([W(2050), R(2050)] + S(put + b" x\r\n"), put))
    f("ruling 89: a put answered without reading its sector back", judge_readback([W(2050)] + S(put + b" x\r\n"), put))
    f("ruling 89: read back after the answer", judge_readback([W(2050)] + S(put + b" x\r\n") + [R(2050)], put))
    end = b"seed: end a 0123456789abcdef"
    g("ruling 89: seed end reads every seed sector", judge_readback([R(2049, 3), W(2048), R(2048)] + S(end), end,
                                                                    range(2049, 2052)))
    f("ruling 89: seed end that skips a sector", judge_readback([R(2049, 2), W(2048), R(2048)] + S(end), end,
                                                                range(2049, 2052)))
    g("ruling 80, 89: the record after seq ffffffff has seq 0 and is not valid", [] if rec_read(rec_pack(0, 0, 1, 2, 1, sha))
      is None else ["valid"])
    f("ruling 89: a seed that answers a try at seq ffffffff", ch.judge_answer(mk(b"seed: try b 00000000"), "seed try", None,
                                                                            b"seed: disk"))
    f("ruling 89: a seed that keeps at seq ffffffff", ch.judge_answer(mk(b"seed: kept a 00000000"), "seed keep", None,
                                                                    b"seed: disk"))
    # 90: the release build is the test build
    rel = "%line 1+1 chooser.asm\nmov eax, 1\ncall x\nret\n"
    g("ruling 90: SHOW_FLUSH adds a line", judge_preprocessed(rel, rel.replace("call x\n", "call x\ncall flushline\n"),
                                                              "adds"))
    f("ruling 90: a test build that also changes a release line", judge_preprocessed(
        rel, rel.replace("mov eax, 1", "mov eax, 2").replace("ret\n", "call y\nret\n"), "adds"))
    g("ruling 90: PLANT_NOTE changes one place", judge_preprocessed(rel, rel.replace("mov eax, 1", "mov eax, 131072"),
                                                                    "one"))
    f("ruling 90: PLANT_NOTE that changes two places", judge_preprocessed(
        rel, rel.replace("mov eax, 1", "mov eax, 2").replace("ret", "hlt"), "one"))
    g("ruling 90: %line directives are not the source's lines", judge_preprocessed(rel, rel.replace(
        "%line 1+1", "%line 7+1").replace("call x\n", "call x\nnop\n"), "adds"))
    # 103: nasm's own labels, and "only adds lines" as a subsequence (as nasm -E prints two NAME8 calls, and three)
    mrel = ("%line 6+1 chooser.asm\n mov eax, 1\n%line 3+1 chooser.asm\n..@0.s: db 'good'\n times 8 - ($ - ..@0.s) db 0\n"
            "%line 3+1 chooser.asm\n..@1.s: db 'own'\n times 8 - ($ - ..@1.s) db 0\n%line 14+1 chooser.asm\n ret\n")
    madd = ("%line 6+1 chooser.asm\n mov eax, 1\n%line 3+1 chooser.asm\n..@0.s: db 'extra'\n times 8 - ($ - ..@0.s) db 0\n"
            "%line 3+1 chooser.asm\n..@1.s: db 'good'\n times 8 - ($ - ..@1.s) db 0\n%line 3+1 chooser.asm\n..@2.s: db 'own'\n"
            " times 8 - ($ - ..@2.s) db 0\n%line 14+1 chooser.asm\n ret\n")
    g("ruling 103: a test build that adds a macro call before others (nasm's ..@N. move on)",
      judge_preprocessed(mrel, madd, "adds"))
    f("ruling 103: a test build that adds a macro call and drops a release line", judge_preprocessed(
        mrel, madd.replace(" ret\n", ""), "adds"))
    f("ruling 103: a test build that moves a release line", judge_preprocessed(
        mrel, madd.replace(" mov eax, 1\n", "").replace(" ret\n", " ret\n mov eax, 1\n"), "adds"))
    f("ruling 103: a test build that drops one of two equal release lines", judge_preprocessed(
        rel + "ret\n", rel + "call flushline\n", "adds"))
    two = pp_lines(rel + "ret\n")
    g("ruling 103: ... whose two release lines are equal", [] if two[-1] == two[-2] else ["%r and %r" % (two[-2], two[-1])])
    g("ruling 103: PLANT_NOTE's one place, after a macro call added before it", judge_preprocessed(
        mrel, madd.replace("mov eax, 1", "mov eax, 131072").replace("..@0.s: db 'extra'\n times 8 - ($ - ..@0.s) db 0\n"
                                                                     "%line 3+1 chooser.asm\n", ""), "one"))
    # 91: the five minutes, the other way
    t = lambda off: 330.0 if off > 10 else 0.0
    g("ruling 91: try no, nothing at 320 s", judge_quiet_past(b"S7: keyboard ready\r\nfacts: x\r\n", 0.0, 320.0, t))
    f("ruling 91: a seed that restarts a try-no boot at 300 s", judge_quiet_past(
        b"S7: keyboard ready\r\nseed: not kept 12345678\r\norder: restart\r\n", 0.0, 320.0, t))
    f("ruling 91: a kept seed that restarts anyway", judge_quiet_past(b"S7: keyboard ready\r\nxxxxxxxxx\r\nstandin: alive\r\n",
                                                                     0.0, 320.0, t))
    # 92: the high bits
    one = shahex(b"M")
    g("ruling 92: begin 80000001 and ffffffff, put 8000 and ffff are exact lines", [] if all(
        hands.LINE_RX[k].fullmatch(l) for k, l in (("seed begin", ch.o_begin(0x80000001, one)), ("seed begin",
        ch.o_begin(0xFFFFFFFF, one)), ("seed put", ch.o_put(0x8000, Z)), ("seed put", ch.o_put(0xFFFF, Z)))) else ["not exact"])
    f("ruling 92: a seed that drops the length's high bit", ch.judge_answer(mk(b"seed: begin a 0001"), "seed begin", None,
                                                                          b"seed: size"))
    f("ruling 92: a seed that takes put 8000 as put 0000", ch.judge_answer(mk(b"seed: put 0000"), "seed put", 0x8000,
                                                                         b"seed: order"))
    # 93: nothing hides in the notes store
    g("ruling 93: no write in the notes store while the chooser runs", judge_no_notes_write([W(1024), R(2048)]))
    f("ruling 93: a chooser that writes in the notes store", judge_no_notes_write([(0.0, "W", NOTES_FIRST + 40, 1)]))
    # 94: zero=fails on the first unreadable copy only
    d, fl, rf, kw = parse_words("r0=1?:file:settled r1=2?:file:settled zero=fails")
    g("ruling 94: zero=fails plants the failing write on the first unreadable copy only", [] if
      (NOWRITE in kinds(fl, 1024), NOWRITE in kinds(fl, 1032)) == (True, False) else ["%r" % fl])
    m = model_chooser(d, fl, rf, **kw)
    f("ruling 94: a chooser that zeroes the second copy after the first zeroing failed",
      judge_writes([W(1032)], m["landed"]))
    # 95: time
    clock = GuestClock(None)
    clock.samples = [(1000.0, 0.0), (1400.0, 392000.0)]           # the guest's clock 2 % slow
    g("ruling 95: not kept at 306 s of the host, 299.9 s of the guest's own clock", clock.judged(1000.0, 1306.0))
    f("ruling 95: not kept at 300 s of the host, 294 s of the guest's", clock.judged(1000.0, 1300.0))
    arm = [(10.0, "T", TCO_TMR, 100), (10.0, "T", TCO_RLD, 1), (10.0, "T", TCO1_CNT, 0)]
    g("ruling 95: armed 100, the second expiry 120 s later, the next line 20 s after",
      judge_reset_trace(arm + [(70.0, "X", 1, None), (130.0, "X", 2, None)], 100, 150.0))
    f("ruling 95: the second expiry 60 s after the arming", judge_reset_trace(arm + [(40.0, "X", 1, None),
                                                                                    (70.0, "X", 2, None)], 100, 90.0))
    f("ruling 95: the next line 70 s after the reset", judge_reset_trace(arm + [(70.0, "X", 1, None),
                                                                               (130.0, "X", 2, None)], 100, 200.0))
    f("ruling 95: armed with 25 where 100 is wanted", judge_reset_trace([(10.0, "T", TCO_TMR, 25), (10.0, "T", TCO_RLD, 1),
                                                                         (25.0, "X", 1, None), (40.0, "X", 2, None)], 100, 50.0))
    saved = RESENT["lines"]                     # the stubs' sends again are not the twin's: the count printed is the twin's
    st = _StubTwin([b"hand: ?", b"seed: put 0003"])
    ex = send_line(st, ch.o_put(3, Z), "seed put", b"seed: put 0003")
    g("ruling 95: a line answered hand: ? is sent again, counted", ch.judge_answer(ex, "seed put", 3, b"seed: put 0003")
      + ([] if st.resent == 1 and len(st.sent) == 2 else ["sent %d times, %d counted" % (len(st.sent), st.resent)]))
    st = _StubTwin([b"hand: ?", b"hand: ?", b"seed: try a 00000002"])
    ex = send_line(st, ch.o_word(b"seed try"), "seed try", b"seed: try a 00000002")
    f("ruling 95: seed try is sent again only once", ch.judge_answer(ex, "seed try", None, b"seed: try a 00000002"))
    RESENT["lines"] = saved
    # 102: the five minutes waited for in the guest's seconds, at most 600 s of the host's
    slow = lambda p: [] if p and all(x.startswith(TOO_SLOW) for x in p) else ["not in its own words: %r" % p]
    fk, clock = slow_clock(0.6)                     # a guest clock at 0.6 of the host's
    clock.wait_guest(fk.t0, QUIET_WAIT)
    g("ruling 102: a guest at 0.6: the quiet boot waits %.0f s of the host's for its 321 s, and is judged at 320" %
      (fk.t - fk.t0), judge_reached(clock.guest_since(fk.t0), QUIET_UNTIL, "a quiet boot must live") +
      ([] if fk.t - fk.t0 < HOST_LIMIT_S and not clock.limited else ["the wait hit the host's limit"]))
    g("item 6d: the quiet boots wait to 1 s past the 320 s they are judged by",
      [] if QUIET_WAIT == QUIET_UNTIL + 1.0 and clock.guest_since(fk.t0) >= QUIET_UNTIL + 1.0 else
      ["waited to %.2f s of the guest's" % clock.guest_since(fk.t0)])
    fk, clock = slow_clock(1.0, die_at=1100.0)      # item 6d: QEMU dies 100 s after the ready line
    calls = [0]

    def dead_waiter(s):                             # as tw.wait_line_n: at once, once QEMU has died
        calls[0] += 1
        if calls[0] > 5000:
            raise RuntimeError("the wait spun %d times" % calls[0])
        if fk.poll() is None:
            fk.t = min(fk.t + s, fk.die_at)
        return None
    try:
        got, p = clock.wait_guest(fk.t0, QUIET_WAIT, dead_waiter), []
    except RuntimeError as exc:
        got, p = None, [str(exc)]
    p += [] if got is None and clock.died and len(clock.errors) == 1 else ["%d errors: %s" % (len(clock.errors),
                                                                             "; ".join(clock.errors[:2])[:120])]
    p += [] if fk.t - fk.t0 <= 100.0 and calls[0] < 20 else ["ended %.0f s after the ready line, %d waits" % (
        fk.t - fk.t0, calls[0])]
    clock.sample()
    p += [] if len(clock.errors) == 1 else ["a sample after QEMU's end added an error"]
    g("item 6d: the wait for the guest's clock ends when QEMU has died, one error, no spinning", p)
    f("ruling 102: the old wait, 320 s of the host's, on that guest (192 s of its own)",
      judge_reached(0.6 * QUIET_UNTIL, QUIET_UNTIL, "a quiet boot must live"))
    g("ruling 102: ... and it says so in words of its own", slow(judge_reached(0.6 * QUIET_UNTIL, QUIET_UNTIL, "x")))
    fk, clock = slow_clock(0.5)
    clock.wait_guest(fk.t0, QUIET_WAIT)
    r = judge_reached(clock.guest_since(fk.t0), QUIET_UNTIL, "a quiet boot must live")
    f("ruling 102: a guest at 0.5: 600 s of the host's bring 300 of the guest's, not 320", r)
    g("ruling 102: ... the run was too slow to judge, the wait ended by the host's 600 s",
      slow(r) + ([] if clock.limited and abs(fk.t - fk.t0 - HOST_LIMIT_S) < 1.0 else ["waited %.0f s" % (fk.t - fk.t0)]))
    g("ruling 102: ... and a never-kept boot's silence there is too slow, not the seed's",
      slow(judge_reached(clock.guest_since(fk.t0), KEEP_S + FIVE_LATE, "the five minutes need")))
    fk, clock = slow_clock(0.6)                     # five-line on the slow guest: the hold from its 290 s to its 320 s
    clock.wait_guest(fk.t0, 290)
    a = fk.t - fk.t0
    clock.wait_guest(fk.t0, 320)
    hold = [(a, fk.t - fk.t0)]
    hg = [(clock.guest_since(fk.t0, fk.t0 + x), clock.guest_since(fk.t0, fk.t0 + y)) for x, y in hold]
    at = lambda gs: fk.t0 + gs / 0.6                # the host's time of the guest's second gs
    g("ruling 102: five-line at 0.6: the hold %.1f to %.1f s of the guest's covers its 300 s; not kept at 321" % hg[0],
      judge_hold(hg, 321.0) + clock.judged(fk.t0, at(321.0), hold))
    f("ruling 102: five-line at 0.6: a seed that says not kept at the guest's 305 s, inside the hold",
      judge_hold(hg, 305.0) or clock.judged(fk.t0, at(305.0), hold))
    f("ruling 102: five-line at 0.6: a seed that says not kept at the host's 300 s (the guest's 180)",
      judge_hold(hg, 180.0) or clock.judged(fk.t0, at(180.0), hold))
    old = [(290.0 * 0.6, 320.0 * 0.6)]              # the old hold, 290 to 320 s of the host's: 174 to 192 of the guest's
    f("ruling 102: the old hold on that guest, a right seed not kept at 321", judge_hold(old, 321.0))
    g("ruling 102: ... and it says so in words of its own", slow(judge_hold(old, 321.0)))
    fk, clock = slow_clock(0.45)                    # too slow: the host's 600 s end before the guest's 290
    clock.wait_guest(fk.t0, 290)
    a = fk.t - fk.t0
    hg = [(clock.guest_since(fk.t0, fk.t0 + a),) * 2]
    g("ruling 102: a guest at 0.45: the hold cannot begin before the host's limit, too slow to judge",
      slow(judge_hold(hg, None)) + ([] if clock.limited else ["the limit was not reached"]))
    # 96
    st = _StubTwin([])
    try:
        Twin9.sync(st, 0.3)
        g("ruling 96: sync() that runs out is an error", ["it returned"])
    except RuntimeError:
        g("ruling 96: sync() that runs out is an error", [])
    want = hand_pack(ESP_FIRST, ESP_SECTORS, 1, True, 3, 4, sha[:8])
    g("ruling 96: the handoff in memory, every field", judge_handoff([b"x" * 64, want], want))
    f("ruling 96: a handoff with another seq", judge_handoff([hand_pack(ESP_FIRST, ESP_SECTORS, 1, True, 2, 4, sha[:8])], want))
    f("ruling 96: a handoff with another why", judge_handoff([hand_pack(ESP_FIRST, ESP_SECTORS, 1, True, 3, 1, sha[:8])], want))
    g("ruling 96: hand_blocks finds a valid handoff and skips a spoilt one", [] if hand_blocks(
        b"\0" * 100 + want + b"GERMHAND" + bytes(56) + want[:60] + b"\0\0\0\0") == [want] else ["found otherwise"])
    bds = S(b"BdsDxe: loading")
    g("ruling 96: the try's record, the flush, then the reset", judge_flush_before_reset([W(1024), C(0xEA)] + bds, 0))
    f("ruling 96: no flush before the try's reset", judge_flush_before_reset([W(1024)] + bds, 0))
    f("ruling 96: the flush only after the reset", judge_flush_before_reset([W(1024)] + bds + [C(0xEA)], 0))
    g("ruling 96: a sitting from 290 to 320 s, not kept at 325.5 s", judge_five(0.0, 325.5, [(290.0, 320.0)], 320.0))
    f("ruling 96: not kept during a sitting", judge_five(0.0, 301.0, [(290.0, 320.0)], 290.5))
    for name, off in S0_FIELDS.items():
        m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0)}, {0: (SPOIL + off,)}, set())
        g("ruling 96: 7.1's %s wrong: the file, why own, seq -" % name, [] if m["line"] ==
          "chooser: start file try no seq - why own" and not m["attempted"] else [m["line"]])
    f("ruling 96: a chooser that does not check 7.1's field", judge_lines(
        b"chooser: start file try no seq 00000001 why good\r\n", ["chooser: start file try no seq - why own"]))
    m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0)}, {0: (UNREAD,)}, set())
    g("ruling 96: sector 0 unreadable: the file, why own", [] if m["line"] == "chooser: start file try no seq - why own"
      else [m["line"]])
    # 105: sector 0 unreadable or wrong: the handoff names no partition, as a held chooser's
    for faults0, what in (({0: (UNREAD,)}, "unreadable"), ({0: (SPOIL + S0_FIELDS["hidden"],)}, "wrong")):
        m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0)}, faults0, set())
        img = b"the file"
        want = want_handoff(m, img)
        g("ruling 105: sector 0 %s: the file, why own, the handoff's first LBA and length 0" % what,
          judge_handoff([want], hand_pack(0, 0, 0, False, 0, WHY_CODE["own"], hashlib.sha256(img).digest()[:8])) +
          ([] if m["held"] and model_text(m).endswith("; held: no partition") else [model_text(m)]))
        f("ruling 105: the old chooser's handoff after sector 0 %s, naming the partition" % what, judge_handoff(
            [hand_pack(ESP_FIRST, ESP_SECTORS, 0, False, 0, WHY_CODE["own"], hashlib.sha256(img).digest()[:8])], want))
    # 97: a try whose range covers the chooser
    m = model_chooser({RECORD_AT[0]: rec_pack(1, 0, 0), RECORD_AT[1]: rec_pack(2, 0, 1, 1, 1, sha_r), **place_sectors(1, b"R")},
                      {}, {1})
    g("ruling 97: a try over the chooser: failed, the file, why load", [] if model_text(m) ==
      "chooser: start file try no seq 00000004 why load; writes 1024 1032 2048" else [model_text(m)])
    f("ruling 97: the old reading, own, start none, for a try over the chooser",
      judge_lines(b"chooser: start none try no seq 00000003 why own\r\n", m["lines"]))
    m = model_chooser({RECORD_AT[0]: rec_pack(5, 1, 0), **place_sectors(1, b"R")}, {}, {1})
    g("ruling 97: a good place over the chooser: the file, why load", [] if m["line"] ==
      "chooser: start file try no seq 00000005 why load" else [m["line"]])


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
    f("judge_disk: a sector past the last note changed (ruling 93)", with_change({NOTES_FIRST + 40: b"Z" * SECTOR}, {}))
    f("judge_disk: a note added, and a sector past it changed (ruling 93)", with_change(
        {NOTES_FIRST + 4: checknotes.expected_record(4, "four"), NOTES_FIRST + 9: b"Z" * SECTOR}, {}))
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
    g("HANDS.md has 35 chooser examples (ruling 87's nine, ruling 86's flush)", [] if len(examples) == 35 else
      ["%d" % len(examples)])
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
    differ, held2, n = [], 0, 4000
    for _ in range(n):
        disk, faults, refuse, kw = draw_state(rng)
        held2 += both_unreadable_first_fails(faults)
        mine = model_text(model_chooser(disk, faults, refuse, **kw))
        theirs = hands_text(disk, faults, refuse, kw)
        if mine != theirs:
            differ.append((mine, theirs))
    g("hands.py's model agrees on all %d drawn states, none left out (ruling 94; %d of them both copies unreadable, "
      "the first zeroing failing)" % (n, held2), ["%d differ; first: mine %r, hands.py %r" %
                                                  (len(differ), differ[0][0], differ[0][1])] if differ else [])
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
    g("the biggest seq: the `trying` note wraps to seq 0, not valid, does not read back: rule 6 starts the good one, "
      "why note (HANDS.md 7.2, ruling 80)", [] if m["line"] == "chooser: start file try no seq ffffffff why note"
      and m["attempted"] == [1024] else [model_text(m)])
    offline_judges(g, f, work)
    offline_rulings(g, f, work)
    g("test-seeds.md names every test seed", test_seeds_doc())
    bad = assemble_badseeds(os.path.join(OUT, "fixtures"))
    g("the bad seeds assemble (stage9/fixtures/badseed9b.asm)", bad.get("problems", []))
    if "range" in bad:
        rf = pe_facts(bad["range"])
        g("the range seed's header covers 0x10000 to 0xFFFF0000, relocations stripped",
          [] if rf and rf["chars"] & 1 and rf["base"] == 0x10000 and rf["size"] == 0xFFFE0000 else ["%r" % rf])
    for k in ("hang1", "hang6", "fault", "return"):
        if k in bad:
            pf = pe_facts(bad[k])
            g("the %s seed is a PE32+ EFI application the firmware may move" % k,
              [] if pf and pf.get("subsystem") == 10 and not pf["chars"] & 1 else ["%r" % pf])
    builds = build_choosers(os.path.join(OUT, "chooser"))
    g("the chooser's four builds (release, SHOW_FLUSH, PLANT_NOTE, PLANT_FAULTS)",
      builds.get("problems") or judge_chooser_builds(builds), "6")
    # 112: every LoadImage names \EFI\GermOS\SEED.EFI; 115: mkesp9b.py writes over nothing but an image of its size
    for name in ("release", "flush", "note", "faults"):
        g("ruling 112: the chooser's %s build names no file but %s" % (name, SEED_NODE_NAME),
          judge_one_file_node(builds[name]) if name in builds else ["not built"], "6")
    place_node = b"\x04\x04" + struct.pack("<H", 4 + 2 * 24) + "\\EFI\\GermOS\\PLACE-A.EFI".encode("utf-16-le") + b"\0\0"
    seed_node = b"\x04\x04" + struct.pack("<H", 4 + 2 * 21) + SEED_NODE_NAME.encode("utf-16-le") + b"\0\0"
    f("ruling 112: a chooser that names a place's own path", judge_one_file_node(b"\0" * 64 + seed_node + place_node))
    f("ruling 112: a chooser that names no file", judge_one_file_node(b"\0" * 64))
    for name in ("release", "flush", "note", "faults"):     # item 6d: a bare UTF-16 PLACE- in any build, no \EFI\ before it
        if name not in builds:
            g("item 6d: a %s build with a bare UTF-16 'PLACE-B.EFI'" % name, ["not built"], "6")
            continue
        bad = dict(builds)
        bad[name] = builds[name] + "PLACE-B.EFI".encode("utf-16-le") + b"\0\0"
        f("item 6d: a %s build with a bare UTF-16 'PLACE-B.EFI' (no file path node, so ruling 112's node check passes "
          "it)" % name, [x for x in judge_chooser_builds(bad) if "PLACE-" in x] if not judge_one_file_node(bad[name])
          else [])
    g("ruling 115: mkesp9b.py refuses a short file, a directory and a link, and writes over a file of the image's "
      "size", judge_mkesp_refuses(work), "6")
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
    got, p = {"pp": {}}, []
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
        r = subprocess.run(["nasm", "-E", "-i", HERE + "/"] + ["-D" + d for d in defs] + [CHOOSER_SRC],
                           capture_output=True, text=True)
        if r.returncode == 0:
            got["pp"][name] = r.stdout
        else:
            p.append("%s: nasm -E: %s" % (name, r.stderr.strip()[-200:]))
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
            again = sum(getattr(t, "resent", 0) for t in getattr(b, "twins", []))
            NUMBERS["boot %s sent again after hand: ?" % s.name] = again
            say("--- boot %s: %.0f s%s" % (s.name, secs, ", %d lines sent again after hand: ?" % again if again else ""))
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
    say("the twin part: %d boots run, %d not run (no chooser), %.0f s, at most %d beside each other; %d hand lines "
        "answered hand: ? and sent again (ruling 95)" % (len(runnable), len(skipped), time.time() - t0, jobs,
                                                        RESENT["lines"]))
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
