#!/usr/bin/env python3
"""stage9/checkhands.py - ring 9b's hands gate (stage9/plan-9b.md, item 2), written from stage9/HANDS.md.

    python3 stage9/checkhands.py offline
    python3 stage9/checkhands.py twin [--seed 5|6] [--efi FILE] [--jobs N] [--only BOOT,...]
    python3 stage9/checkhands.py all  [the same options]                  (all by default)

offline, no QEMU, a few seconds: the checker's own codec read against HANDS.md's worked examples and held
against stage9/hands.py's (the one place the two meet, held_against_hands_py()); then every judge this
checker uses in the twin, fed recorded and made answers: each good one must PASS, and for every kind of fault
HANDS.md forbids one made answer must FAIL.

twin, with OVMF in QEMU: the seed under test (--efi, by default stage8/out/BOOTX64.EFI as ./stage8/mkimage.sh
builds it) is started from a disk laid out as the HP's (the notes, the home store, the boot partition at LBA
69,632 with 8,192 reserved sectors and record copy 0 as HANDS.md 7.4 makes it) by the handoff stand-in
stage9/fixtures/standin9b.bin, which installs HANDS.md 8.7's handoff and starts \\EFI\\GermOS\\SEED.EFI. Serial on
a unix socket of the boot's own under stage9/out/checkhands/, the monitor on stdin, a stand-in broker on a unix
socket behind the cage's one door. Every boot's cases run in order; up to --jobs boots (8 at most) run beside
each other. --seed 5 expects seed 5 (facts' name 5); --seed 6 expects 6 and adds seed 6's boot (point, click,
their refusals, ring 6c's point app, the arrow, the strip's click count; rulings 56, 75 and 76).

Every case prints one line: "case <boot>/<name>: ok" or "case <boot>/<name>: FAIL - waited for <what>; came
<what>[; <more>]". The last line is "checkhands: PASS (<n> checks)" or "checkhands: FAIL (<k> of <n>)"; a run
of offline or twin alone, or with --only, says "checkhands: PARTIAL (...)" and ends with 1 (rulings 57, 71).
Exit 0 on PASS. No port is opened, no model is called; images and logs only, under stage9/out/checkhands/.
"""

import concurrent.futures
import hashlib
import importlib.util
import os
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
OUT = os.path.join(HERE, "out", "checkhands")
for sub in ("stage9", "stage7", "stage6", "stage3", "broker"):
    sys.path.insert(0, os.path.join(REPO, sub))


def load_here(name):
    """Ruling 78: stage9's own module by its path, whatever other folders on sys.path hold, and whatever was
    imported under that name before: each folder inserted above comes ahead of stage9, and `import hands`
    takes the first hands.py it meets, or one already in sys.modules."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


hands = load_here("hands")        # the reference; used to make lines, never to judge (held_against_hands_py)
bootdisk = load_here("bootdisk")  # ring 9a's table of GermOS's disk with the boot partition
import checknotes  # noqa: E402  - NOTEBOOK.md's records and parser
import checkplans  # noqa: E402  - HOME.md's layout
from rehearse import load_font, render_cell, read_ppm, BG, FG, CELL  # noqa: E402  - the console's pixels
from plans import plan_keyname  # noqa: E402  - the monitor's key names

DOC = os.path.join(HERE, "HANDS.md")
FIX = os.path.join(HERE, "fixtures")
STANDIN = os.path.join(FIX, "standin9b.bin")
TWOROWS = os.path.join(FIX, "tworows.bin")
ECHO_APP = os.path.join(REPO, "stage6", "echo.bin")          # the calculator's stand-in, by that name (ring 8t)
POINTER_APP = os.path.join(REPO, "stage6", "pointer.bin")    # ring 6c's point app: a press draws its button's digit there
LIVE_PART = os.path.join(REPO, "history", "2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin")
LIVE_SHA16 = "dd052b56e8cee593"
DEFAULT_EFI = os.path.join(REPO, "stage8", "out", "BOOTX64.EFI")
SEED4 = os.path.join(REPO, "stage8", "out", "release-8d", "BOOTX64.EFI")
SEED4_SHA = "718f54c91a3418794d02f6aaba78d0c3df30c49f2c0eb1ef29ae24f3ad32fcee"
OVMF = "/usr/share/ovmf/OVMF.fd"
MAC = "6c:3b:e5:3b:86:45"                                      # the HP's, as the ring 7b twin carries it

SECTOR = 512
N_DISK = 1200000                  # sectors: room for ring 9a's copy at LBA 1,048,576 (bootdisk.MIN_N)
ESP_FIRST, ESP_SECTORS, RESERVED = 69632, 131072, 8192
RECORD_AT = (1024, 1032)
NOTES_FIRST, HOME_FIRST, PART_SECTORS = 2048, 34816, 32768
COLS, ROWS = 120, 67              # the twin's 1920 x 1080 in 16 x 16 cells
CONV = (2, 0, ROWS - 4, COLS // 2)   # the conversation (row0, col0, rows, cols): GLASS.md's regions
APP = (2, COLS // 2, ROWS - 4, COLS - COLS // 2)
PROMPT_MIN = 2
NOTE_MAX, TYPED = 500, b"hands: typed "
HANDS_MAX = NOTE_MAX - len(TYPED)  # 487
BUSY_S, SHOW_S = 5.0, 3.0
QUIET_S = 6.0                     # ruling 47: the gate waits 6.0 s after the owner's last byte, as ring 8b does
CHAIN = 10                        # ruling 37 (c): lines sent in a chain while an app runs
LOOKS = 12                        # ruling 51: looks taken while tworows redraws the panel's first and last rows
KEY_GAP, KEY_HOLD_MS = 0.06, 30   # the owner's keys through the monitor
ANSWER_S = 20.0                   # the gate's wait for one answer; the helper's longer rules (3.2) need no grow here
BOOT_S = 240.0                    # from QEMU's start to the ready line
QEMU_S = 1800                     # the outer timeout of one boot
BASE_NOTES = ["the kettle wants descaling", "post the birthday card on monday"]
GENERIC = ["molt i8042 shadow %s 3 1000 5000" % LIVE_SHA16, "molt i8042 undo generic"]   # wakes the order line
READY = b"S7: keyboard ready"
# ruling 48: the last of the two notes decides (6.4), both orders planted and read at the start
ON_THEN_OFF = ["hands: on", "the window cleaner comes on thursday", "hands: off"]
OFF_THEN_ON = ["hands: off", "the window cleaner comes on thursday", "hands: on"]
TRIAL2_OPEN = ["trial2 sitting 1 GBBG BGGB", "trial2 sitting 1 done"]     # ruling 49: trial two in progress
CLICK_WANT = {"app": "calculator", "focus": "app"}                      # ruling 56: after the click
NOTES_ORDERS = {"hands: off": 1, "hands: on": 1}                        # ruling 45: as the owner types both
ORDERS_ABSENT = ["hands: typed ! trial", "hands: typed ! trial 2", "hands: typed ! hands off",
                 "hands: typed ! hands on"]
STRIP_AFTER_S = 0.2               # ruling 67: the strip is painted once a frame; its word judged this long after the answer
NO_HOLD_S = 1.0                   # ruling 66: the owner's key echoed within 1 s while a hand line trickles in
TRICKLE = (600, 0.005)            # ruling 66: 'germos look ' and 600 bytes 5 ms apart
MOUSE_HZ = 100                    # ruling 66: mouse packets a second meanwhile
OBS_MOLT_OVF = 0x360              # PARTS.md: molt_overflows in the obs page, on a boot that loaded a part
# GLASS.md's obs page from 0x240 (ring 6c): the pointer's x and y in pixels, its cell (row << 16 | col), the packets,
# the clicks (button presses the consumer saw), the hits
OBS_POINTER = (("ptr_x", 0x240), ("ptr_y", 0x248), ("ptr_cell", 0x250), ("packets", 0x258), ("clicks", 0x290),
               ("hits", 0x298))
ARROW = bytes.fromhex("0103070f1f0d1930")   # GLASS.md, "The cursor": the arrow's 8 x 8 glyph, doubled like a letter
STRIP_PT_RX = re.compile(rb"pk (\d{4}) cl (\d{3})")   # GLASS.md: the strip's third field, while packets is above zero
HOLD_S = 0.5                      # HANDS.md 3.1 rules 2 and 4: a turn's waits, and the linger, at most 500 ms
SLOW_WINDOW = (0.75, 2.25)        # ruling 77: the app's steps counted between these seconds of ruling 66's trickle
NUMBERS = {}                      # what the twin measured, written to stage9/out/checkhands/numbers.txt

# What one real run measured (run 1 of item 2b, 1 January 2027, 21:43 UTC: item 3's seed, sha256 b4afc971...,
# from stage9/out/checkhands/numbers.txt); the offline part feeds them to the judges (rulings 46, 47, 51, 52).
# chain: the app's idle steps a second, its steps over the chain, the chain's and the two reads' seconds, the
# seconds the ten lines' bytes took to send (10 ms apart) and the seconds between an answer and the next line.
RUN_CHAIN = {"rate": 99.5, "steps": 10, "t_chain": 2.698, "t_reads": 0.0, "spans": 2.333, "gaps": 0.451}
RUN_HUMAN_NO_S = 5.19             # human no after the owner's key: 10 ms inside the old wait of 5.2 s
RUN_LOOK = {"delta": 0.687, "rate": 89.2}      # row 002 to row 040 of a look; tworows' steps a second
# Item 4b's runs, 1 January 2027 (stage9/out/item4b-*.txt): ruling 70's long line on item 4b's seed (ea30812c...) and
# on a test build of item 4's seed with its turn's byte limit lifted (stage9/out/nolimit4b.py, 3e62f5ae...); ruling
# 66's case on item 4b's seed and on item 4's (afcdaee7..., item 3's reader): seconds from the key to its echo.
RUN_MID_SEND = {"t_key": 0.1, "t_echo": 0.1, "t_end": 0.638, "bytes": 262156}
RUN_MID_SEND_NOLIMIT = {"t_key": 0.1, "t_echo": 13.104, "t_end": 12.896, "bytes": 4194316}
RUN_NO_HOLD = {"t_echo": 0.0001, "overflows": 0}
RUN_NO_HOLD_ITEM4 = {"t_echo": 2.639, "overflows": 709}
# Item 5b's runs, 2 January 2027 (stage9/out/item5b-app-*.txt): ruling 77's case, tworows' steps counted over 1.5 s
# of the trickle, on today's seed (item 4b's, ea30812c...) and on a test build of it with the turn's and the
# linger's 500 ms lifted to 100 s (stage9/out/no500.py, 4048533e...), whose waits still end at the owner's byte.
RUN_SLOW_APP = {"steps": 3, "window_s": 1.5}
RUN_SLOW_APP_NO500 = {"steps": 0, "window_s": 1.5}

# ============================================================== the codec =====
# The checker's own, written from HANDS.md 1, 2 and 5; hands.py's is held against it only in
# held_against_hands_py(), never used to judge.


def crc8(data):
    return "%08x" % (zlib.crc32(data) & 0xFFFFFFFF)


def sealed(text):
    return text + b" " + crc8(text).encode()


def opened(line):
    """A sealed line's text, or None: the last 9 bytes are one space and the text's 8 lowercase digits."""
    if len(line) < 10 or line[-9] != 0x20 or not re.fullmatch(rb"[0-9a-f]{8}", line[-8:]):
        return None
    return line[:-9] if crc8(line[:-9]).encode() == line[-8:] else None


MARKERS = (b"hand: ", b"look: ", b"facts: ", b"seed: ")


def answer_in(serial_line):
    """HANDS.md 2.4: left to right, the first marker at which the rest, as a sealed text, is right."""
    for i in range(len(serial_line)):
        if serial_line[i:i + 6] in MARKERS or serial_line[i:i + 7] in MARKERS:
            text = opened(serial_line[i:])
            if text is not None:
                return text
    return None


def sealed_count(data):
    """The sealed answer lines in a capture of COM1 (ruling 55)."""
    return sum(1 for x in data.split(b"\n") if answer_in(x.rstrip(b"\r")) is not None)


def o_keys(nn, data):
    return sealed(b"germos keys %02x " % nn + data.hex().encode())


def o_word(word):
    return sealed(b"germos " + word)


def o_begin(length, sha):
    return sealed(b"germos seed begin %08x %s" % (length, sha))


def o_put(i, sector):
    return sealed(b"germos seed put %04x " % i + sector.hex().encode())


def o_keep(seq):
    return sealed(b"germos seed keep %08x" % seq)


def o_point(nn, col, row):
    return sealed(b"germos point %02x %03x %03x" % (nn, col, row))


def o_click(nn):
    return sealed(b"germos click %02x" % nn)


def esc_row(cells):
    cells = cells.rstrip(b" ")
    return b"".join(bytes([c]) if 0x20 <= c <= 0x7E and c != 0x5C else b"\\%02x" % c for c in cells)


def esc_name(name):
    if not name:
        return b"-"
    return b"".join(bytes([c]) if 0x21 <= c <= 0x7E and c != 0x5C else b"\\%02x" % c for c in name)


def unesc(text):
    """A row's or name's text back to its bytes; ValueError for a byte look never sends as it is."""
    out, i = bytearray(), 0
    while i < len(text):
        c = text[i]
        if c == 0x5C:
            h = text[i + 1:i + 3]
            if not re.fullmatch(rb"[0-9a-f]{2}", h):
                raise ValueError("a backslash not followed by two lowercase digits")
            v = int(h, 16)
            if 0x20 <= v <= 0x7E and v != 0x5C:
                raise ValueError("byte %02x sent escaped, not as it is" % v)
            out.append(v)
            i += 3
        elif 0x20 <= c <= 0x7E:
            out.append(c)
            i += 1
        else:
            raise ValueError("byte %02x sent as it is" % c)
    return bytes(out)


def record_bytes(seq, good, state, tp=0, tl=0, sha=bytes(32)):
    body = b"GERMSEED" + struct.pack("<6I", 1, seq, good, state, tp, tl) + sha + bytes(444)
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def handoff_bytes(first, sectors, started, try_, seq, why, sha8):
    body = b"GERMHAND" + struct.pack("<IIQQIIII", 1, 64, first, sectors, started, try_, seq, why) + sha8 + bytes(4)
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def sector0_ok(s0, first, sectors):
    """HANDS.md 7.1's check of partition sector 0."""
    return (s0[510:512] == b"\x55\xaa" and s0[82:90] == b"FAT32   " and struct.unpack_from("<H", s0, 11)[0] == 512
            and struct.unpack_from("<H", s0, 14)[0] == RESERVED and struct.unpack_from("<I", s0, 28)[0] == first
            and struct.unpack_from("<I", s0, 32)[0] == sectors)

# ============================================================= the forms ======
# What each order may be answered with (HANDS.md 4, 5 and 3.2 rule 6), as the checker reads it.

REFUSALS = {b"hand: ?", b"hand: off", b"hand: busy"}
FACTS_RX = re.compile(
    rb"facts: seed ([0-9a-z]{1,8}) place (file|a|b|c|none) try (yes|no) sha (-|[0-9a-f]{16}) seq (-|[0-9a-f]{8}) "
    rb"good (-|file|a|b|c) state (-|settled|try|trying|failed) screen ([0-9a-f]{3}) ([0-9a-f]{3}) focus (app|prompt) "
    rb"app (\S+) hands (on|off) line (owner|hands|none) human (yes|no) health (yes|no|none) last (--|[0-9a-f]{2})")
FACTS_KEYS = ("seed", "place", "try", "sha", "seq", "good", "state", "cols", "rows", "focus", "app", "hands", "line",
              "human", "health", "last")
CELL_RX = rb"(-|[0-9a-f]{3} [0-9a-f]{3})"
SCREEN_RX = re.compile(rb"look: screen ([0-9a-f]{3}) ([0-9a-f]{3}) cursor " + CELL_RX + rb" pointer " + CELL_RX
                       + rb" focus (app|prompt) app (\S+)")
ROW_RX = re.compile(rb"look: row ([0-9a-f]{3}) (.*)", re.S)
END_RX = re.compile(rb"look: end ([0-9a-f]{3})")


def read_facts(text):
    m = FACTS_RX.fullmatch(text or b"")
    if not m:
        return None
    d = dict(zip(FACTS_KEYS, (g.decode() for g in m.groups())))
    d["cols"], d["rows"] = int(d["cols"], 16), int(d["rows"], 16)
    return d


def fits(order, nn, text):
    """HANDS.md 3.2 rule 6: does an answer's text fit the order sent? order: the word ('keys', 'look', ...)."""
    if text is None:
        return False
    if text in REFUSALS:
        return True
    if order in ("keys", "point", "click") or order.startswith("seed"):
        if text == b"hand: line" and order in ("keys", "click", "seed try"):
            return True
    if order == "keys":
        return re.fullmatch(rb"hand: keys %02x [0-9a-f]{2} (all|owner|full|refused)" % nn, text) is not None
    if order == "point":
        return re.fullmatch(rb"hand: point %02x [0-9a-f]{3} [0-9a-f]{3}" % nn, text) is not None
    if order == "click":
        return text == b"hand: click %02x" % nn
    if order == "facts":
        return read_facts(text) is not None
    if order == "look":
        return text.startswith(b"look: ")
    if order.startswith("seed"):
        own = {"seed begin": rb"seed: (begin [abc] [0-9a-f]{4}|not now|size|disk|none)",
               "seed put": rb"seed: (put %s|order|disk|none)" % (b"%04x" % nn if nn is not None else rb"[0-9a-f]{4}"),
               "seed end": rb"seed: (end [abc] [0-9a-f]{16}|wrong [0-9a-f]{16}|order|disk|none)",
               "seed try": rb"seed: (try [abc] [0-9a-f]{8}|order|not now|not healthy yet|disk|none)",
               "seed keep": rb"seed: (kept [abc] [0-9a-f]{8}|not now|disk|none)"}[order]
        return re.fullmatch(own, text) is not None
    return False

# ============================================================== judges ========
# Each takes evidence (what came) and what HANDS.md wants, and returns a list of problems. The twin's
# cases and the offline part call the same functions.


def judge_answer(ex, order, nn, want):
    """One exchange: exactly one fitting answer whose text is want (bytes), or matches it (a compiled rx)."""
    p = []
    if ex["parts"] and not ex["answers"]:
        return ["answered as a line of PARTS.md's (%s), not as a hand line" % ex["parts"][0].decode("latin-1")]
    if not ex["answers"]:
        return ["no sealed answer in %.0f s" % ex["waited_s"]]
    text = ex["answers"][0]
    if not fits(order, nn, text):
        p.append("the answer %r does not fit the line sent" % text.decode("latin-1"))
    ok = want.fullmatch(text) if hasattr(want, "fullmatch") else text == want
    if not ok:
        p.append("the answer is %r, not %r" % (text.decode("latin-1"), want if isinstance(want, bytes) else want.pattern))
    if len(ex["answers"]) > 1 and order != "look":
        p.append("%d answers to one line" % len(ex["answers"]))
    return p


def judge_facts(text, want):
    """facts' answer against the fields want names (HANDS.md 5.3)."""
    d = read_facts(text)
    if d is None:
        return ["not facts' form: %r" % (text or b"").decode("latin-1")]
    return ["facts says %s %s, not %s" % (k, d[k], v) for k, v in want.items() if d.get(k) != v]


def judge_look(texts, want_cols=COLS, want_rows=ROWS):
    """A look's lines (texts, sealed and opened) in order: the form of 5.2. Returns (problems, screen) with
    screen = {cols, rows, cursor, pointer, focus, app, grid} when the form holds."""
    if not texts:
        return ["no look answer"], None
    m = SCREEN_RX.fullmatch(texts[0])
    if not m:
        return ["the first line is not look's screen line: %r" % texts[0][:80].decode("latin-1")], None
    cols, rows = int(m.group(1), 16), int(m.group(2), 16)
    p = []
    if (cols, rows) != (want_cols, want_rows):
        p.append("the screen is %d x %d, not %d x %d" % (cols, rows, want_cols, want_rows))
    if len(texts) != rows + 2:
        p.append("%d lines, not the screen line, %d rows and the end" % (len(texts), rows))
        return p, None
    grid = []
    for r in range(rows):
        mr = ROW_RX.fullmatch(texts[1 + r])
        if not mr or int(mr.group(1), 16) != r:
            p.append("line %d is not row %03x" % (r + 1, r))
            return p, None
        body = mr.group(2)
        if body.endswith(b" "):
            p.append("row %03x keeps a trailing space" % r)
        try:
            cells = unesc(body)
        except ValueError as exc:
            p.append("row %03x: %s" % (r, exc))
            return p, None
        if len(cells) > cols:
            p.append("row %03x is longer than the screen" % r)
            return p, None
        grid.append(cells.ljust(cols, b" "))
    me = END_RX.fullmatch(texts[-1])
    if not me or int(me.group(1), 16) != rows:
        p.append("the last line is not look: end %03x" % rows)

    def cell_of(s):
        return None if s == b"-" else tuple(int(x, 16) for x in s.split())
    cur, ptr = cell_of(m.group(3)), cell_of(m.group(4))
    for name, c in (("cursor", cur), ("pointer", ptr)):
        if c and not (c[0] < cols and c[1] < rows):
            p.append("the %s %r lies off the screen" % (name, c))
    try:
        app = unesc(m.group(6)) if m.group(6) != b"-" else None
        if m.group(6) != esc_name(app):
            p.append("the app's name is not escaped as 5.2 says")
    except ValueError as exc:
        p.append("the app's name: %s" % exc)
        app = None
    return p, {"cols": cols, "rows": rows, "cursor": cur, "pointer": ptr, "focus": m.group(5).decode(), "app": app,
               "grid": grid}


def judge_look_vs_shot(screen, shot_grid, before_grid=None):
    """5.2: every cell look sends is the cell on the screen, but the block cursor (the screen shows the block,
    look the byte under it), the arrow's cells, and the strip's digits, which count on between the copy and the
    picture; with before_grid (a picture from before the order), the strip's row 1 against it."""
    p = []
    if screen is None or shot_grid is None:
        return ["nothing to compare"]
    skip = set()
    if screen["pointer"]:
        c, r = screen["pointer"]
        skip |= {(r + dr, c + dc) for dr in (0, 1) for dc in (0, 1)}
    if screen["cursor"]:
        c, r = screen["cursor"]
        if shot_grid[r][c] != 1:
            p.append("the screen has no block cursor at look's cursor %03x %03x" % (c, r))
        if screen["grid"][r][c] not in (0x20,):
            p.append("look sends %r under the cursor, not the surface's byte (a space at the prompt)" % chr(screen["grid"][r][c]))
        skip.add((r, c))
    bad = []
    for r in range(len(shot_grid)):
        for c in range(len(shot_grid[r])):
            if (r, c) in skip:
                continue
            want = screen["grid"][r][c]
            want = want if 0x20 <= want <= 0x7E else 0x20
            got = shot_grid[r][c]
            if r < 2:
                if chr(want).isdigit() and got is not None and chr(got).isdigit():
                    continue
                if r == 1 and c < 18 and before_grid is not None:
                    got = before_grid[r][c]
            if got != want:
                bad.append((r, c, want, got))
    if bad:
        r, c, w, g = bad[0]
        p.append("%d cells differ from the screen; the first at row %d column %d: look %r, the screen %r"
                 % (len(bad), r, c, chr(w), "?" if g is None else ("block" if g == 1 else chr(g))))
    if any(1 == v for row in screen["grid"] for v in row):
        p.append("look sends a block cell")
    return p


def judge_strip_word(shot_grid, lit, before_grid=None):
    """6.6: row 1, columns 0 to 6 'claude ', 7 to 17 the first 11 of the mode field; or not lit."""
    got = bytes(x if x and x != 1 else 0x3F for x in shot_grid[1][:18])
    if lit:
        p = [] if got[:7] == b"claude " else ["the strip's row 1 begins %r, not 'claude '" % got[:7].decode("latin-1")]
        if before_grid is not None:
            mode = bytes(x if x and x != 1 else 0x3F for x in before_grid[1][:11])
            if got[7:18] != mode:
                p.append("columns 7 to 17 are %r, not the mode field's first 11 %r" % (got[7:18].decode(), mode.decode()))
        return p
    return ["the strip says claude when it must not"] if got[:7] == b"claude " else []


def judge_parts(ex, rx):
    """HANDS.md 2.4 and 6.9: a line of PARTS.md's is answered as before, one unsealed order: line."""
    if ex["answers"]:
        return ["a line of PARTS.md's answered with a sealed line"]
    if not ex["parts"] or not re.fullmatch(rx, ex["parts"][0]):
        return ["not %s: %s" % (rx.decode(), ex["parts"][0].decode() if ex["parts"] else "nothing")]
    return []


def judge_repeat(first, again):
    """4 step 2: the same answer again, byte for byte."""
    return [] if first is not None and again == first else ["the repeat's answer %r, not the first %r" % (again, first)]


def judge_once(count, early):
    """2.3: a broken hand line, however long, is answered once, at its end."""
    p = ["an answer before the line's end"] if early else []
    return p + ([] if count == 1 else ["%d answers to one line, not one" % count])


def judge_human_window(seconds):
    """4: a human byte keeps GermOS busy for the owner 5,000 ms (from the key's release, some 30 ms later), and
    over by the gate's own wait of QUIET_S (ruling 47): a seed still busy then would fail other cases by chance."""
    return [] if BUSY_S - 0.1 <= seconds <= QUIET_S else ["human turned no %.1f s after the key, not about 5 s" % seconds]


def judge_quiet(busy_end_s):
    """Ruling 47: the gate's wait after the owner's last byte outlasts a right seed's five seconds."""
    return [] if QUIET_S >= busy_end_s else ["the gate sends %.1f s after the key, the seed is busy until %.1f s"
                                             % (QUIET_S, busy_end_s)]


def hands_at_start(notes):
    """6.4: the last note whose whole text is 'hands: off' or 'hands: on' decides; with neither, on."""
    last = [n for n in notes if n in ("hands: off", "hands: on")]
    return last[-1].split()[-1] if last else "on"


def judge_note_counts(notes, counts, absent=()):
    """Ruling 45: notes that must be there exactly so many times, and notes that must not be."""
    p = ["the note %r %d times, not %d" % (n, notes.count(n), k) for n, k in counts.items() if notes.count(n) != k]
    return p + ["a note %r that must not be" % n[:60] for n in absent if n in notes]


def judge_health_order(before, health):
    """Rulings 50 and 68: on a boot with a part, facts' health against the order of the lines on COM1, not the
    clock: no before S8: healthy, yes after it, and never none. before: every byte of COM1 before the line that
    holds facts' answer."""
    seen = b"S8: healthy" in before
    if health not in ("no", "yes"):
        return ["facts says health %s on a boot with a part (%s S8: healthy): only no, then yes"
                % (health, "after" if seen else "before")]
    if seen and health != "yes":
        return ["S8: healthy came before facts' answer, yet it says health %s" % health]
    if not seen and health == "yes":
        return ["facts says health yes before S8: healthy has come"]
    return []


def judge_strip_in_look(screen, lit):
    """Ruling 54: the strip's row 1 as a look copies it: 'claude ' right after the hands' own answer, not after a
    refusal."""
    if screen is None:
        return ["no look"]
    row = screen["grid"][1][:7]
    if lit and row != b"claude ":
        return ["a look right after the answer shows %r at row 1's start, not 'claude '" % row.decode("latin-1")]
    if not lit and row == b"claude ":
        return ["a look after a refusal shows 'claude ' at row 1's start"]
    return []


def judge_count(answers, lines):
    """Ruling 55: one line, one answer: the sealed answer lines over a run of lines, exactly one each."""
    return [] if answers == lines else ["%d sealed answers to %d lines" % (answers, lines)]


def judge_mid_send(t_echo, t_end):
    """Ruling 52: the owner's key, pressed while a long line still goes out, is echoed before its send ends."""
    if t_echo is None:
        return ["the owner's key was not echoed"]
    if t_end is not None and t_echo >= t_end:
        return ["the key's echo came %.2f s after the long line's send ended: the line was read without a pause"
                % (t_echo - t_end)]
    return []


def judge_no_hold(t_key, t_echo, overflows, answers):
    """Ruling 66 (HANDS.md 3.1 rules 2, 4 and 7): while a hand line trickles in, the owner's key is echoed within
    NO_HOLD_S of its press, the packet ring never overflows (molt_overflows 0), and the line still gets its one
    answer at its end."""
    p = []
    if t_echo is None:
        p.append("the owner's key was not echoed")
    elif t_echo - t_key > NO_HOLD_S:
        p.append("the owner's key was echoed %.2f s after its press, not within %.1f s: the line held the machine"
                 % (t_echo - t_key, NO_HOLD_S))
    if overflows is None or overflows != 0:
        p.append("molt_overflows is %s, not 0: the packet ring overflowed while the line came" % overflows)
    if answers != [b"hand: ?"]:
        p.append("the line's answers are %r, not one hand: ?" % ([a[:30] for a in answers[:3]],))
    return p


def judge_slow_app(steps, window_s, answers):
    """Ruling 77 (HANDS.md 3.1 rules 2 and 7): with nobody at the keys no byte of the owner's ends a wait, and only
    the turn's 500 ms lets a running app step while a line trickles in. Counted over window_s seconds inside the
    trickle: at least one step for each whole 500 ms but one. A reader whose waits end at the owner's byte alone,
    or at nothing, holds the app for the whole line: no step. Then the line's one hand: ? at its end."""
    need = max(1, int(round(window_s / HOLD_S, 1)) - 1)     # 2 in the case's 1.5 s, whatever its clock's jitter
    p = []
    if steps is None or steps < need:
        p.append("the app took %s steps in %.2f s of the trickle, not at least %d: the line held it past its turns' "
                 "500 ms" % (steps, window_s, need))
    if answers != [b"hand: ?"]:
        p.append("the line's answers are %r, not one hand: ?" % ([a[:30] for a in answers[:3]],))
    return p


def judge_pointer_words(obs, col, row, packets):
    """HANDS.md 5.5: after point, the position words as a packet ending at the cell leaves them (GLASS.md's obs
    page: ptr_cell row << 16 | col, ptr_x and ptr_y pixels inside that cell), and no packet counted."""
    p = []
    if obs["ptr_cell"] != (row << 16 | col):
        p.append("ptr_cell is %x, not %x" % (obs["ptr_cell"], row << 16 | col))
    if (obs["ptr_x"] // CELL, obs["ptr_y"] // CELL) != (col, row):
        p.append("ptr_x %d and ptr_y %d lie in cell %03x %03x, not %03x %03x" % (
            obs["ptr_x"], obs["ptr_y"], obs["ptr_x"] // CELL, obs["ptr_y"] // CELL, col, row))
    if obs["packets"] != packets:
        p.append("packets is %d, not %d: point counted a packet" % (obs["packets"], packets))
    return p


def judge_counts(before, after, clicks):
    """HANDS.md 5.5 and ruling 76: a click of the hands counts one more in clicks, and no packet."""
    p = []
    for k, more in (("clicks", clicks), ("packets", 0)):
        if after[k] - before[k] != more:
            p.append("%s went from %d to %d, not %d more" % (k, before[k], after[k], more))
    return p


def judge_untouched(before, after):
    """Ruling 75: a refused point or click does nothing: the pointer's cell, the clicks, the hits and the packets
    stay as they were (before: read after the owner's byte, if any, had come)."""
    return ["%s went from %x to %x" % (k, before[k], after[k]) for k in ("ptr_cell", "clicks", "hits", "packets")
            if before[k] != after[k]]


def arrow_rows():
    """GLASS.md's arrow as a screendump shows its cell: the glyph doubled, foreground on background."""
    return [b"".join(bytes(FG if byte >> x & 1 else BG) * 2 for x in range(8)) for byte in ARROW for _ in (0, 1)]


def judge_arrow(rows, col, row):
    """Ruling 76 (HANDS.md 5.5): the arrow drawn at point's cell. rows: the cell's 16 pixel rows."""
    if rows == arrow_rows():
        return []
    what = ("a blank cell" if rows == [bytes(BG) * CELL] * CELL else
            "the glyph %r" % chr(glyphs()[tuple(rows)]) if tuple(rows) in glyphs() else "another picture")
    return ["no arrow at cell %03x %03x: %s" % (col, row, what)]


def judge_panel_press(screen, col, row):
    """Ruling 76: a click of the hands in the point app's panel is the app's press: stage6/pointer.bin draws its
    button's digit, 1, at the pressed cell, and the app keeps the keys (GLASS.md: focus never moves on a click in
    the app panel)."""
    if screen is None:
        return ["no look"]
    p = [] if (screen["focus"], screen["app"]) == ("app", b"pointer") else [
        "look says focus %s app %r, not app pointer" % (screen["focus"], screen["app"])]
    got = screen["grid"][row][col]
    return p + ([] if got == ord("1") else ["the panel's cell %03x %03x shows %r, not the press's 1" % (col, row, chr(got))])


def strip_pk_cl(grid):
    """The strip's pk and cl (GLASS.md's third field of row 0), or None while it is not shown."""
    m = STRIP_PT_RX.search(grid_text(grid, 0))
    return (int(m.group(1)), int(m.group(2))) if m else None


def judge_strip_clicks(before, after, more):
    """Ruling 76: the strip's cl goes up by the clicks of the hands, its pk not at all."""
    if before is None or after is None:
        return ["the strip's third field is not shown (%r, %r)" % (before, after)]
    p = [] if after[1] - before[1] == more else ["the strip's cl went from %d to %d, not %d more" % (
        before[1], after[1], more)]
    return p + ([] if after[0] == before[0] else ["the strip's pk went from %d to %d" % (before[0], after[0])])


def judge_hands_found(path):
    """Ruling 78: the checker's hands is stage9/hands.py, whatever other folders hold."""
    want = os.path.join(HERE, "hands.py")
    if path and os.path.realpath(path) == os.path.realpath(want):
        return []
    return ["hands came from %s, not %s" % (path, want)]


def chain_without(run, which):
    """Ruling 46: what a seed without the 20 ms (which='20') or without the 100 ms ('100') would have stepped in
    a run with these numbers: the app steps on at the idle rate while the line's bytes come one by one, or in
    the 50 ms between an answer and the next line."""
    extra = run["spans"] if which == "20" else run["gaps"]
    return run["steps"] + run["rate"] * extra


def strip_errors(grid):
    """The strip's error count (GLASS.md's row 0, 'err NNN'), or None."""
    m = re.search(rb"err (\d{3})", grid_text(grid, 0))
    return int(m.group(1)) if m else None


def judge_errors(before, after, more):
    """6.2 and 6.3: one more error on the strip for each refusal."""
    if before is None or after is None:
        return ["no error count on the strip"]
    return [] if after - before == more else ["the strip's errors went from %d to %d, not %d more" % (before, after, more)]


def judge_notes(notes, want_in, want_out=()):
    p = ["no note %r" % n[:60] for n in want_in if n not in notes]
    p += ["a note %r that must not be" % n[:60] for n in want_out if n in notes]
    return p


def judge_rub(segment, length, silent=False):
    """6.7 step 4 and 6.8: the emptying's 0x08 bytes on COM1, L of them, or none while hands are off."""
    n = segment.count(b"\x08")
    want = 0 if silent else length
    return [] if n == want else ["%d bytes of 0x08 on COM1, not %d" % (n, want)]


def judge_silent(segment, words):
    """6.8: while hands are off, no echo of typed text reaches COM1."""
    return ["COM1 carries the typed %r while hands are off" % w.decode() for w in words if w in segment]


MACHINE_RX = re.compile(rb"(S7|S8|ERR|order|molt|tsc|hand|facts|seed|look|i8042|part|trial|standin): [^\r\n]*\r\n")


def machine_out(segment):
    """A capture with the machine's own lines taken out (6.8: they still go out while hands are off)."""
    return MACHINE_RX.sub(b"", segment)


def judge_emptied(before, after, p_cell, length, then_key=None):
    """6.7 against two pictures of the conversation: before, when the line was whole; after, when it was
    emptied (and then_key typed at P). P counted row by row from the conversation's top left (step 1)."""
    R, C = CONV[2], CONV[3]
    prob = []
    end = p_cell + length
    for k in range(R * C):
        r, c = divmod(k, C)
        sr, sc = CONV[0] + r, CONV[1] + c
        got, was = after[sr][sc], before[sr][sc]
        if k < p_cell:
            want = was
        elif then_key is not None and k == p_cell:
            want = then_key
        elif k == p_cell + (1 if then_key is not None else 0):
            want = 1
        elif k < end + 1:
            want = 0x20
        elif r > (end // C):
            want = 0x20
        else:
            want = was
        if got != want:
            prob.append("row %d column %d: %r, not %r" % (r, c, got, want))
    return prob[:1] + (["and %d more cells" % (len(prob) - 1)] if len(prob) > 1 else [])


def judge_chain(steps, lines, rate, t_chain, t_reads):
    """Ruling 37 (c), HANDS.md 3.1 rule 7 and ruling 69: while lines come in a chain, at most three app steps a
    line, with the steps of the time the two reads took beside the chain (t_reads) allowed at the idle rate; and
    the idle rate high enough that a seed stepping on as when idle would be seen."""
    allowed = 3 * lines + rate * t_reads
    idle = rate * t_chain
    p = []
    if steps > allowed:
        p.append("the app took %d steps while %d lines came, not at most %.0f (idle it takes %.0f in that time)"
                 % (steps, lines, allowed, idle))
    if idle < 2 * allowed:
        p.append("the twin's app steps too slowly (%.1f a second) for the case to tell" % rate)
    return p


def judge_app_key(screen, key):
    """Ruling 53: the calculator (stage6/echo.bin) running with the keys, the last key at its panel's row 1,
    column 1."""
    if screen is None:
        return ["no look"]
    p = [] if (screen["focus"], screen["app"]) == ("app", b"calculator") else [
        "look says focus %s app %r, not app calculator" % (screen["focus"], screen["app"])]
    got = screen["grid"][APP[0] + 1][APP[1] + 1]
    return p + ([] if got == key else ["the panel shows %r, not %r" % (chr(got), chr(key))])


TWO_ROWS = (APP[0], APP[0] + APP[2] - 1)      # ruling 51: the panel's first and last rows, on the screen
COUNT_RX = re.compile(rb"([0-9a-f]{8})\1\1")


def judge_two_rows(screen):
    """Rulings 37 (b) and 51: tworows' count at the panel's first and last rows, both old or both new."""
    if screen is None:
        return ["no look"]
    a, b = (screen["grid"][r][APP[1] + 1:APP[1] + 25] for r in TWO_ROWS)
    if not COUNT_RX.fullmatch(a) or not COUNT_RX.fullmatch(b):
        return ["the app's rows are %r and %r, not a count of 8 digits three times each" % (a[:24], b[:24])]
    return [] if a == b else ["one row of each: counts %s and %s" % (a[:8].decode(), b[:8].decode())]


def two_rows_screen(first, last):
    """A look's grid with tworows' counts first and last at its two rows (the offline part's)."""
    grid = [bytearray(b" " * COLS) for _ in range(ROWS)]
    for r, n in zip(TWO_ROWS, (first, last)):
        grid[r][APP[1] + 1:APP[1] + 25] = (b"%08x" % n) * 3
    return {"grid": [bytes(r) for r in grid]}


def send_time_counts(look, count):
    """Ruling 51: the counts a look read row by row at send time would show, from a real look's numbers: the
    first row read at count, the last one delta seconds later, the app stepping at rate a second."""
    return count, count + int(look["delta"] * look["rate"])

# ============================================================ the pictures ====

_GLYPHS = None


def glyphs():
    global _GLYPHS
    if _GLYPHS is None:
        font = load_font()
        t = {tuple(render_cell(font, chr(v))): v for v in range(0x21, 0x7F)}
        t[tuple([bytes(BG) * CELL] * CELL)] = 0x20
        t[tuple([bytes(FG) * CELL] * CELL)] = 1
        _GLYPHS = t
    return _GLYPHS


PPM_HEAD = re.compile(rb"P6\s+(\d+)\s+(\d+)\s+255\s")


def ppm_whole(path):
    """Ruling 60: every byte the PPM's header promises is in the file."""
    with open(path, "rb") as fh:
        data = fh.read()
    m = PPM_HEAD.match(data)
    return bool(m) and len(data) >= m.end() + int(m.group(1)) * int(m.group(2)) * 3


def shot_grid(path):
    """A screendump as rows of cell values: a character's byte, 0x20 blank, 1 the block, None unknown."""
    w, h, px = read_ppm(path)
    g = glyphs()
    out = []
    for r in range(h // CELL):
        row = []
        for c in range(w // CELL):
            cell = tuple(px[((r * CELL + dy) * w + c * CELL) * 3:((r * CELL + dy) * w + c * CELL + CELL) * 3]
                         for dy in range(CELL))
            row.append(g.get(cell))
        out.append(row)
    return out


def grid_text(grid, r):
    return bytes(x if x and x != 1 else 0x3F for x in grid[r])


def find_block(grid):
    for r in range(CONV[0], CONV[0] + CONV[2]):
        for c in range(CONV[1], CONV[1] + CONV[3]):
            if grid[r][c] == 1:
                return r, c
    return None

# ============================================================= the disk =======


def build_esp(path, efi, standin):
    """HANDS.md 7.4's first image, with the stand-in in the chooser's place: FAT32 with 8,192 reserved sectors,
    record copy 0 (seq 1, good the file, settled), copy 1 and the places zero."""
    if os.path.exists(path):
        os.remove(path)
    with open(path, "wb") as fh:
        fh.truncate(ESP_SECTORS * SECTOR)
    env = dict(os.environ, SOURCE_DATE_EPOCH="1767225600", TZ="UTC", MTOOLS_SKIP_CHECK="1")
    for cmd in (["mformat", "-i", path, "-F", "-T", str(ESP_SECTORS), "-H", str(ESP_FIRST), "-R", str(RESERVED),
                 "-N", "474d3942", "-v", "GERMOS", "::"],
                ["mmd", "-i", path, "::/EFI", "::/EFI/BOOT", "::/EFI/GermOS"],
                ["mcopy", "-i", path, standin, "::/EFI/BOOT/BOOTX64.EFI"],
                ["mcopy", "-i", path, efi, "::/EFI/GermOS/SEED.EFI"]):
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("%s failed: %s" % (cmd[0], r.stderr.strip()[-200:]))
    with open(path, "r+b") as fh:
        s0 = fh.read(SECTOR)
        fh.seek(RECORD_AT[0] * SECTOR)
        if any(fh.read((RESERVED - RECORD_AT[0]) * SECTOR)):
            raise RuntimeError("the file system uses a reserved sector at or past 1,024")
        fh.seek(RECORD_AT[0] * SECTOR)
        fh.write(record_bytes(1, 0, 0))
    if not sector0_ok(s0, ESP_FIRST, ESP_SECTORS):
        raise RuntimeError("partition sector 0 fails HANDS.md 7.1's check")


def standin_copy(path, handoff, install=True):
    data = bytearray(open(STANDIN, "rb").read())
    at = data.find(b"GERMSTND")
    if at < 0 or data.count(b"GERMSTND") != 1:
        raise RuntimeError("the stand-in has no one marker")
    struct.pack_into("<II", data, at + 8, 1 if install else 0, 0)
    data[at + 16:at + 80] = handoff if handoff else bytes(64)
    open(path, "wb").write(bytes(data))


def i8042_history(sha=LIVE_SHA16):
    """As ring 8d's twin plants it: dd052b56 shadow over boots 1-3, taken, live and healthy over boots 4-6."""
    n = ["molt i8042 shadow %s 3 1000 5000" % sha]
    for b in (1, 2, 3):
        n += ["molt boot %d i8042 shadow" % b, "molt healthy %d" % b, "molt i8042 count %d 400 2000 0" % b]
    n += ["molt i8042 count 3 400 2000 0", "molt i8042 live %s" % sha]
    for b in (4, 5, 6):
        n += ["molt boot %d i8042 live" % b, "molt healthy %d" % b, "molt i8042 count %d 30 0 0" % b]
    return n


def build_disk(path, esp, notes, entries):
    """GermOS's disk of N_DISK sectors as ring 9a leaves it (the tables with the boot partition), the notes
    and home stores with their marks, the notes and home entries given, and the boot partition's image."""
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
            secs = (len(blob) + SECTOR - 1) // SECTOR
            struct.pack_into("<IIII", rec, 0x20, len(blob), nxt, secs, 0)
            rec[0x30:0x50] = hashlib.sha256(blob).digest()
            table[i * checkplans.ENTRY:(i + 1) * checkplans.ENTRY] = rec
            fh.seek((HOME_FIRST + nxt) * SECTOR)
            fh.write(blob.ljust(secs * SECTOR, b"\0"))
            nxt += secs
        fh.seek((HOME_FIRST + checkplans.TABLE_FIRST) * SECTOR)
        fh.write(bytes(table))
        fh.seek(ESP_FIRST * SECTOR)
        with open(esp, "rb") as src:
            shutil.copyfileobj(src, fh, 1 << 20)


def disk_notes(path):
    with open(path, "rb") as fh:
        fh.seek(NOTES_FIRST * SECTOR)
        return checknotes.parse_notebook(fh.read(PART_SECTORS * SECTOR))

# ========================================================= the stand-in broker =


class Broker:
    """The cage's one door, on a unix socket: UMBILICAL.md's frame, one request, one answer. A held question
    is answered only when release() is called (ruling 30: a key during a long Enter)."""

    def __init__(self, path):
        self.path, self.questions, self.hold = path, [], False
        self.asked, self.go = threading.Event(), threading.Event()
        if os.path.exists(path):
            os.remove(path)
        self.srv = socket.socket(socket.AF_UNIX)
        self.srv.bind(path)
        self.srv.listen(8)
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                conn, _ = self.srv.accept()
            except OSError:
                return
            threading.Thread(target=self.one, args=(conn,), daemon=True).start()

    def one(self, conn):
        try:
            conn.settimeout(30)
            head = b""
            while len(head) < 4:
                head += conn.recv(4 - len(head)) or b"!"
                if head.endswith(b"!"):
                    return
            n = struct.unpack("<I", head[:4])[0]
            body = b""
            while len(body) < min(n, 4096):
                chunk = conn.recv(n - len(body))
                if not chunk:
                    break
                body += chunk
            self.questions.append((time.time(), body))
            self.asked.set()
            if self.hold:
                self.go.wait(60)
            answer = b"held answer"
            conn.sendall(struct.pack("<I", len(answer)) + answer)
        except OSError:
            pass
        finally:
            conn.close()

    def release(self):
        self.go.set()

    def close(self):
        self.go.set()
        self.srv.close()

# ============================================================== the twin ======


class Dead(Exception):
    """The seed stopped answering: the boot's later cases are not run."""


# Ruling 58: every QEMU in a process group of its own (with its timeout and the nc the cage starts), all
# ended together in every way a run can end: normally, by an error, by Ctrl-C, SIGTERM or SIGHUP.
CHILDREN = set()
_children_lock = threading.RLock()
STOPPING = threading.Event()


def spawn(argv):
    with _children_lock:
        if STOPPING.is_set():
            raise RuntimeError("the run is stopping")
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                start_new_session=True)
        CHILDREN.add(proc)
    return proc


def end_group(proc):
    try:
        os.killpg(proc.pid, 9)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
    with _children_lock:
        CHILDREN.discard(proc)


def end_all():
    with _children_lock:
        STOPPING.set()
        procs = list(CHILDREN)
    for proc in procs:
        end_group(proc)


class Twin:
    """One QEMU: the disk on AHCI port 0, serial on a unix socket (read whole by a thread, with the time each
    chunk came), the monitor on stdin (its output drained by a thread), the stand-in broker behind the cage."""

    def __init__(self, name, disk, work):
        self.name, self.work, self.disk = name, work, disk
        self.sock = os.path.join(work, "serial.sock")
        self.log = os.path.join(work, "serial.txt")
        self.broker = Broker(os.path.join(work, "broker.sock"))
        for f in (self.sock, self.log):
            if os.path.exists(f):
                os.remove(f)
        argv = ["timeout", "-k", "5", str(QEMU_S), "qemu-system-x86_64", "-machine", "q35", "-cpu", "IvyBridge",
                "-m", "256M", "-smp", "2", "-bios", OVMF, "-vga", "none", "-device", "VGA,edid=on,xres=1920,yres=1080",
                "-drive", "if=none,id=d0,format=raw,file=" + disk, "-device", "ide-hd,drive=d0,bus=ide.0",
                "-netdev", "user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:9999-cmd:nc -N -U " + self.broker.path,
                "-device", "e1000e,netdev=n0,mac=" + MAC, "-display", "none",
                "-chardev", "socket,id=s0,path=%s,server=on,wait=off,logfile=%s" % (self.sock, self.log),
                "-serial", "chardev:s0", "-monitor", "stdio"]
        self.argv = argv
        self.proc = spawn(argv)
        self.buf, self.stamps, self.mon = bytearray(), [], bytearray()
        self.cv = threading.Condition()
        self.sk = None
        self.nn = 0                      # the next NN: facts' last is -- at boot (5.1)
        self.last_human = 0.0
        self.dead = None
        threading.Thread(target=self.read_monitor, daemon=True).start()
        end = time.time() + 30
        while time.time() < end and self.proc.poll() is None:
            try:
                s = socket.socket(socket.AF_UNIX)
                s.connect(self.sock)
                self.sk = s
                break
            except OSError:
                time.sleep(0.1)
        if self.sk is None:
            end_group(self.proc)
            self.broker.close()
            raise RuntimeError("the serial socket never came")
        threading.Thread(target=self.read_serial, daemon=True).start()

    # -- the wires
    def read_serial(self):
        while True:
            try:
                chunk = self.sk.recv(65536)
            except OSError:
                chunk = b""
            with self.cv:
                if chunk:
                    self.buf += chunk
                    self.stamps.append((len(self.buf), time.time()))
                self.cv.notify_all()
            if not chunk:
                return

    def read_monitor(self):
        while True:
            chunk = os.read(self.proc.stdout.fileno(), 65536)
            if not chunk:
                return
            with self.cv:
                self.mon += chunk
                self.cv.notify_all()

    def tell(self, line):
        try:
            self.proc.stdin.write(line.encode() + b"\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, ValueError, OSError):
            pass

    def mark(self):
        with self.cv:
            return len(self.buf)

    def since(self, pos):
        with self.cv:
            return bytes(self.buf[pos:])

    def time_at(self, offset):
        """When the byte at offset came."""
        for end, t in self.stamps:
            if end > offset:
                return t
        return time.time()

    def wait_rx(self, rx, pos=0, limit=30.0):
        end = time.time() + limit
        with self.cv:
            while True:
                m = re.search(rx, bytes(self.buf[pos:]))
                if m:
                    return m, pos + m.end()
                left = end - time.time()
                if left <= 0 or self.proc.poll() is not None:
                    return None, pos
                self.cv.wait(min(left, 0.5))

    def send(self, data, gap=0.0, piece=0):
        if not piece:
            self.sk.sendall(data)
            return
        for i in range(0, len(data), piece):
            self.sk.sendall(data[i:i + piece])
            if gap:
                time.sleep(gap)

    # -- the owner's hands
    def key(self, name):
        self.tell("sendkey %s %d" % (name, KEY_HOLD_MS))
        self.last_human = time.time()
        time.sleep(KEY_GAP)

    def type(self, text):
        for ch in text:
            self.key({"\n": "ret", "\b": "backspace", "\x1b": "esc", "\t": "tab"}.get(ch) or plan_keyname(ch))

    def mouse(self, dx, dy):
        self.tell("mouse_move %d %d" % (dx, dy))
        self.last_human = time.time()

    def quiet(self):
        """Until QUIET_S after the owner's last byte: the 5,000 ms of HANDS.md 4 run out (ruling 47)."""
        left = self.last_human + QUIET_S - time.time()
        if left > 0:
            time.sleep(left)

    def typed(self, text, pos):
        """Type and wait for the echo of the last byte (hands on), so no fixed wait stands for it."""
        self.type(text)
        tail = re.escape(text.rstrip("\n")[-6:].encode()) if text.rstrip("\n") else rb"\r\n"
        self.wait_rx(tail, pos, 10 + len(text) * KEY_GAP)

    # -- the picture and memory
    def shot(self, tag):
        """A picture once the glass core has painted: screendumps until two in a row agree below the strip
        (whose clock counts on), at most ten."""
        prev = self.one_shot(tag)
        for k in range(10):
            cur = self.one_shot(tag)
            if cur[2:] == prev[2:]:
                return cur
            prev = cur
        return prev

    def one_shot(self, tag):
        """Ruling 60: a picture half written is waited for, until its header's size has come or 20 s are up."""
        path = os.path.join(self.work, "shot-%s.ppm" % tag)
        if os.path.exists(path):
            os.remove(path)
        self.tell("screendump " + path)
        end = time.time() + 20
        while time.time() < end:
            time.sleep(0.1)
            if os.path.exists(path) and ppm_whole(path):
                return shot_grid(path)
        raise RuntimeError("no whole screendump in 20 s")

    def xp64(self, addr):
        with self.cv:
            pos = len(self.mon)
        self.tell("xp /1xg 0x%x" % addr)
        end = time.time() + 10
        with self.cv:
            while time.time() < end:
                m = re.search(rb"[0-9a-f]+: (0x[0-9a-f]+)", bytes(self.mon[pos:]))
                if m:
                    return int(m.group(1), 16)
                self.cv.wait(0.2)
        raise RuntimeError("xp gave nothing")

    def obs_page(self):
        m = re.findall(rb"S7: obs page 0x([0-9a-f]+)", self.since(0))
        if not m:
            raise RuntimeError("no obs page line")
        return int(m[-1], 16)

    def obs_steps(self):
        return self.xp64(self.obs_page() + 0xC0)      # GLASS.md: steps, the step calls completed

    def echo_time(self, pos, ch, limit):
        """When the byte ch first came on COM1 after pos outside the machine's own lines (an echo), or None."""
        end = time.time() + limit
        while True:
            data = self.since(pos)
            spans = [m.span() for m in MACHINE_RX.finditer(data)]
            for i in [k for k in range(len(data)) if data[k:k + 1] == ch]:
                if not any(a <= i < b for a, b in spans):
                    return self.time_at(pos + i)
            if time.time() >= end or self.proc.poll() is not None:
                return None
            with self.cv:
                self.cv.wait(0.02)

    # -- hand lines
    def next_nn(self):
        n = self.nn
        self.nn = (self.nn + 1) % 256
        return n

    def ask(self, line, look=False, limit=ANSWER_S, nudge=True, gap=0.0, piece=0, end=b"\n"):
        """Send one line and read its answer as the hands do (HANDS.md 3.2): one LF 3 s after the line and
        every 3 s while no answer has begun. Returns the exchange: the answers' texts in order, the lines of
        PARTS.md's answers, the raw bytes, and when the answer's last line came."""
        if self.dead:
            raise Dead(self.dead)
        pos = self.mark()
        t0 = time.time()
        self.send(line + end, gap, piece)
        nudge_at = t0 + 3.0
        ex = {"answers": [], "parts": [], "raw": b"", "waited_s": limit, "t_sent": t0, "t_sent_end": time.time(),
              "t_end": None, "pos": pos, "at": None}
        last_new = time.time()
        seen = 0
        while True:
            data = self.since(pos)
            lines = data.split(b"\n")
            complete, offs = lines[:-1], 0
            ex["answers"], ex["parts"] = [], []
            for raw in complete:
                start = pos + offs
                offs += len(raw) + 1
                t = answer_in(raw.rstrip(b"\r"))
                if t is not None:
                    if not ex["answers"]:
                        ex["at"] = start         # where the line holding the first answer begins on COM1
                    ex["answers"].append(t)
                    ex["t_end"] = self.time_at(pos + offs - 1)
                elif re.search(rb"order: [^\r]*", raw):
                    ex["parts"].append(re.search(rb"order: [^\r]*", raw).group(0))
            if len(ex["answers"]) != seen:
                seen, last_new = len(ex["answers"]), time.time()
            a = ex["answers"]
            if look:
                if a and (END_RX.fullmatch(a[-1]) or not a[0].startswith(b"look: ")):
                    break
                if a and time.time() - last_new > 10:
                    break
            elif a:
                break
            if ex["parts"] and not a:
                break
            now = time.time()
            if now - t0 > limit or self.proc.poll() is not None:
                break
            if nudge and not a and now >= nudge_at:
                self.send(b"\n")
                nudge_at += 3.0
            with self.cv:
                self.cv.wait(0.05)
        ex["raw"] = self.since(pos)
        ex["waited_s"] = time.time() - t0
        if not ex["answers"] and not ex["parts"]:
            self.check_alive()
        return ex

    def check_alive(self):
        """After a line met silence: germos count (PARTS.md, never busy) must still be answered."""
        pos = self.mark()
        self.send(b"germos count\n")
        m, _ = self.wait_rx(rb"order: count", pos, 15)
        if not m:
            self.dead = "the seed stopped answering (germos count met silence too)"

    def order(self, text, want=rb"order: [^\r\n]*", limit=30.0):
        """A PARTS.md order; an 'order: busy' (the owner's five seconds) is sent again, once a second."""
        end = time.time() + limit
        while True:
            if self.dead:
                raise Dead(self.dead)
            pos = self.mark()
            self.send(text + b"\n")
            m, _ = self.wait_rx(rb"order: ([^\r\n]*)\r\n", pos, max(1.0, end - time.time()))
            if m and m.group(1) == b"busy" and time.time() < end:
                time.sleep(1.0)
                continue
            if not m:
                self.check_alive()
            return m.group(0).rstrip(b"\r\n") if m else None, pos

    def wait_ready(self, n, limit=BOOT_S):
        """Until the ready line has come n times."""
        end = time.time() + limit
        with self.cv:
            while bytes(self.buf).count(READY) < n:
                left = end - time.time()
                if left <= 0 or self.proc.poll() is not None:
                    return False
                self.cv.wait(min(left, 0.5))
        return True

    def stop(self):
        self.tell("quit")
        try:
            self.proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            pass
        end_group(self.proc)                 # the timeout and the cage's nc with it (ruling 58)
        self.broker.close()
        try:
            self.sk.close()
        except OSError:
            pass

# ============================================================= the cases ======


class Boot:
    """One boot's cases, each one line. A case is a function returning (waited, came, problems)."""

    def __init__(self, name, tw, ctx):
        self.name, self.tw, self.ctx, self.results, self.deferred = name, tw, ctx, [], []

    def case(self, name, fn):
        if self.tw.dead:
            self.results.append((name, False, "its turn", "not run: %s" % self.tw.dead, []))
            return
        try:
            waited, came, problems = fn()
        except Dead as exc:
            waited, came, problems = "its answers", "not run: %s" % exc, ["the seed stopped answering"]
        except Exception as exc:   # noqa: BLE001  - one case's accident is that case's FAIL, with its words
            waited, came, problems = "its steps", "an error in the case: %s: %s" % (type(exc).__name__, exc), ["error"]
        self.results.append((name, not problems, waited, came, problems))

    def later(self, name, fn):
        """A case judged after QEMU has stopped (the notes on the disk)."""
        self.deferred.append((name, fn))


def came_of(ex):
    if ex["answers"]:
        return " | ".join(a.decode("latin-1")[:90] for a in ex["answers"][:2]) + (
            " (+%d lines)" % (len(ex["answers"]) - 2) if len(ex["answers"]) > 2 else "")
    if ex["parts"]:
        return ex["parts"][0].decode("latin-1") + " (PARTS.md's answer)"
    return "nothing in %.0f s" % ex["waited_s"]


def after_answer(ex, s=STRIP_AFTER_S):
    """Ruling 67: the strip is painted once a frame; a look or picture that judges its word comes s after the
    answer's last line."""
    t = ex.get("t_end") or ex.get("t_sent_end") or time.time()
    time.sleep(max(0.0, t + s - time.time()))


def facts_of(tw):
    ex = tw.ask(o_word(b"facts"))
    return ex, (ex["answers"][0] if ex["answers"] else None)


def want_name(ctx):
    return str(ctx["seed"])


def facts_case(tw, ctx, want, what="facts"):
    ex, text = facts_of(tw)
    p = judge_answer(ex, "facts", None, FACTS_RX) or judge_facts(text, want)
    return "%s with %s" % (what, ", ".join("%s %s" % kv for kv in want.items())), came_of(ex), p


def keys_case(tw, data, want_why, want_taken=None, nn=None, what=None):
    nn = tw.next_nn() if nn is None else nn
    taken = len(data) if want_taken is None else want_taken
    want = b"hand: keys %02x %02x %s" % (nn, taken, want_why.encode())
    ex = tw.ask(o_keys(nn, data))
    return (what or "hand: keys %02x %02x %s to %r" % (nn, taken, want_why, data[:30])), came_of(ex), \
        judge_answer(ex, "keys", nn, want), ex


def hands_type(tw, text, start_taken=0):
    """The hands type text by keys orders of 24 keys; the last answer's exchange, or the first that was not all."""
    ex = None
    for i in range(0, len(text), 24):
        chunk = text[i:i + 24]
        nn = tw.next_nn()
        ex = tw.ask(o_keys(nn, chunk))
        if ex["answers"] != [b"hand: keys %02x %02x all" % (nn, len(chunk))]:
            return False, ex
    return True, ex


def look_now(tw):
    ex = tw.ask(o_word(b"look"), look=True)
    p, screen = judge_look(ex["answers"])
    return ex, p, screen


def obs_pointer(tw):
    """GLASS.md's pointer fields of the obs page, read through the monitor."""
    base = tw.obs_page()
    return {k: tw.xp64(base + off) for k, off in OBS_POINTER}


def shot_cell_rows(tw, tag, col, row):
    """A picture once the glass core has painted, and one cell's 16 pixel rows from it."""
    tw.shot(tag)
    w, _h, px = read_ppm(os.path.join(tw.work, "shot-%s.ppm" % tag))
    x0 = col * CELL * 3
    return [bytes(px[(row * CELL + dy) * w * 3 + x0:(row * CELL + dy) * w * 3 + x0 + CELL * 3]) for dy in range(CELL)]


def filler(n, seed_char="a"):
    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789"
    return "".join(alphabet[(i + ord(seed_char)) % len(alphabet)] for i in range(n))

# --- boot A: a generic boot, the orders and their refusals, in their precedence


def boot_orders(b):
    tw, ctx = b.tw, b.ctx
    name = want_name(ctx)
    sha16 = ctx["sha16"]
    b.case("facts-fresh", lambda: facts_case(tw, ctx, {
        "seed": name, "place": "file", "try": "no", "sha": sha16, "seq": "00000001", "good": "file", "state": "settled",
        "cols": COLS, "rows": ROWS, "focus": "prompt", "app": "-", "hands": "on", "line": "none", "human": "no",
        "health": "none", "last": "--"}))

    def afresh():
        """7.6: the record is read from the disk at every facts order: copy 1 written into the disk's file
        while the seed runs (seq 2, the newest), then zeroed again."""
        at = (ESP_FIRST + RECORD_AT[1]) * SECTOR
        with open(tw.disk, "r+b") as fh:
            fh.seek(at)
            fh.write(record_bytes(2, 0, 0))
        ex, text = facts_of(tw)
        p = judge_answer(ex, "facts", None, FACTS_RX) + judge_facts(text, {"seq": "00000002", "good": "file",
                                                                          "state": "settled"})
        with open(tw.disk, "r+b") as fh:
            fh.seek(at)
            fh.write(bytes(SECTOR))
        ex2, t2 = facts_of(tw)
        p += judge_facts(t2, {"seq": "00000001"})
        return "facts' seq 00000002 with copy 1 written meanwhile, then 00000001 with it zeroed", came_of(ex)[:80], p
    b.case("facts-reads-record-afresh", afresh)

    def damaged():
        good = o_word(b"facts")
        bad = [good[:-1] + (b"0" if good[-1:] != b"0" else b"1"), good[:-8] + good[-8:].upper(), b"germos facts ",
               b"germos facts  " + good[-8:], sealed(b"germos facts x"), good + b" ",
               sealed(b"germos keys 00 07"), sealed(b"germos keys 00 " + b"61" * 25), sealed(b"germos keys 00 "),
               sealed(b"germos keys 0 61"), sealed(b"germos look x")]
        p, came = [], []
        pos = tw.mark()
        for line in bad:
            ex = tw.ask(line)
            came.append(came_of(ex))
            order = "keys" if b" keys " in line else "facts"
            p += ["%r: %s" % (line.decode()[:40], x) for x in judge_answer(ex, order, 0, b"hand: ?")]
        time.sleep(0.3)                      # a second answer to the last line would come within a turn
        p += judge_count(sealed_count(tw.since(pos)), len(bad))
        return "hand: ? to eleven lines that are not exact (2.3), one answer each", "; ".join(came[:2]), p
    b.case("damaged-sum", damaged)

    def line_ends():
        """Ruling 61: CR alone and CR LF end a line; the LF of a CR LF is an empty line, ignored (2.1)."""
        p, came = [], []
        pos = tw.mark()
        for end in (b"\r", b"\r\n"):
            ex = tw.ask(o_word(b"facts"), end=end, nudge=False, limit=10)
            came.append(came_of(ex)[:40])
            p += ["ended by %r: %s" % (end, x) for x in judge_answer(ex, "facts", None, FACTS_RX)]
        time.sleep(0.3)
        p += judge_count(sealed_count(tw.since(pos)), 2)
        return "facts answered once when its line ends in CR, and once when in CR LF", "; ".join(came), p
    b.case("line-ends-cr-crlf", line_ends)

    def lost_end():
        line = o_word(b"facts")
        pos = tw.mark()
        tw.send(line)
        m, _ = tw.wait_rx(rb"(facts: |hand: |order: )", pos, 3.5)
        if m:
            return "no answer to a line whose end is lost", "an answer before its end: %r" % m.group(0), ["answered early"]
        ex = tw.ask(b"", end=b"\n")
        p = judge_answer(ex, "facts", None, FACTS_RX)
        return "nothing for 3.5 s, then facts' answer to the lone LF", came_of(ex), p
    b.case("lost-end-lone-lf", lost_end)

    def parts_kept():
        p, came = [], []
        for line, rx in ((b"germos count", rb"order: count \d+ \d+ \d+"), (b"germos banana", rb"order: \?")):
            ex = tw.ask(line, nudge=False, limit=10)
            came.append(came_of(ex))
            p += ["%s: %s" % (line.decode(), x) for x in judge_parts(ex, rx)]
        if ctx["seed"] < 6:
            ex = tw.ask(o_point(7, 75, 40), nudge=False, limit=10)
            came.append(came_of(ex))
            p += ["seed 5 reads germos point as PARTS.md's unknown line: %s" % x for x in judge_parts(ex, rb"order: \?")]
        return "order: count, order: ? and, in seed 5, order: ? to point, unsealed", "; ".join(came), p
    b.case("parts-lines-unchanged", parts_kept)

    def look_shot():
        before = tw.shot("look-before")
        ex, p, screen = look_now(tw)
        after_answer(ex)
        after = tw.shot("look-after")
        if screen:
            p += judge_look_vs_shot(screen, after, before)
            if screen["focus"] != "prompt" or screen["app"] is not None or screen["pointer"] is not None:
                p.append("focus %s app %r pointer %r, not prompt, - and -" % (screen["focus"], screen["app"], screen["pointer"]))
        p += judge_strip_word(after, True, before)
        return "a whole look, cell by cell the screen, and claude on the strip", came_of(ex), p
    b.case("look-vs-screendump", look_shot)

    def look_then_line():
        """3.1 rule 5: COM1 is not read while a look goes out; a line sent at once after the look's line is
        answered only after look: end (the twin loses no byte: QEMU holds them back)."""
        pos = tw.mark()
        tw.send(o_word(b"look") + b"\n" + o_word(b"facts") + b"\n")
        m, _ = tw.wait_rx(rb"facts: [^\r\n]*\r\n|order: [^\r\n]*\r\n(?s:.*)order: [^\r\n]*\r\n", pos, ANSWER_S)
        lines = [answer_in(x.rstrip(b"\r")) for x in tw.since(pos).split(b"\n")]
        lines = [x for x in lines if x]
        p = []
        kinds = [x.split(b":")[0] for x in lines]
        if b"facts" not in kinds or b"look" not in kinds:
            p.append("not both answers")
        elif kinds.index(b"facts") < len(kinds) - 1 or not END_RX.fullmatch(lines[kinds.index(b"facts") - 1]):
            p.append("facts' answer came before look: end")
        parts = re.findall(rb"order: [^\r\n]*", tw.since(pos))
        came = ("%d look lines, then %s" % (kinds.count(b"look"), lines[-1][:30].decode()) if lines else
                "; ".join(x.decode() for x in parts) or "nothing")
        return "the whole look, then facts' answer", came, p
    b.case("look-then-line", look_then_line)

    def word_goes():
        time.sleep(SHOW_S + 1.0)            # the word's own 3,000 ms: no line marks its end
        g = tw.shot("word-gone")
        p = judge_strip_word(g, False)
        ex, text = facts_of(tw)
        after_answer(ex)
        g2 = tw.shot("facts-lights-nothing")
        p += judge_strip_word(g2, False) + judge_answer(ex, "facts", None, FACTS_RX)
        return "the strip's word gone after 3 s, and facts lighting nothing", came_of(ex), p
    b.case("strip-word-3s-facts-dark", word_goes)

    state = {}

    def keys_all():
        w, c, p, ex = keys_case(tw, b"2+3=", "all")
        state["nn"], state["answer"] = tw.nn - 1, ex["answers"][0] if ex["answers"] else None
        if not p:
            ex2, text = facts_of(tw)
            p += judge_facts(text, {"line": "hands", "last": "%02x" % state["nn"]})
            after_answer(ex)                    # ruling 67: 0.2 s after keys' answer, within its 3 s
            ex3, p3, screen = look_now(tw)      # within 3 s of keys' answer: the strip's word lit (ruling 54)
            p += p3 + judge_strip_in_look(screen, True)
            if screen and screen["cursor"]:
                c0, r0 = screen["cursor"]
                if screen["grid"][r0][c0 - 6:c0] != b"> 2+3=":
                    p.append("the prompt row reads %r before the cursor" % screen["grid"][r0][max(0, c0 - 6):c0])
        return w, c, p
    b.case("keys-all", keys_all)

    def repeat():
        nn = state.get("nn", 0)
        w, c, p, ex = keys_case(tw, b"zz", "all", want_taken=4, nn=nn, what="the same answer byte for byte, nothing typed")
        p += judge_repeat(state.get("answer"), ex["answers"][0] if ex["answers"] else None)
        broken = o_keys(nn, b"zz")[:-1] + (b"0" if o_keys(nn, b"zz")[-1:] != b"0" else b"1")
        ex2 = tw.ask(broken)
        p += ["a broken line with the last NN: %s" % x for x in judge_answer(ex2, "keys", nn, b"hand: ?")]
        if not p:
            ex3, p3, screen = look_now(tw)
            p += p3
            if screen and screen["cursor"]:
                c0, r0 = screen["cursor"]
                if screen["grid"][r0][c0 - 6:c0] != b"> 2+3=":
                    p.append("the repeat typed: the prompt row reads %r" % screen["grid"][r0][max(0, c0 - 8):c0])
        return w, c, p
    b.case("repeat-same-nn", repeat)

    def enter_note():
        w, c, p, ex = keys_case(tw, b"\r", "all")
        return w + ", and the note 'hands: typed 2+3=' (read from the disk after the boot)", c, p
    b.case("keys-enter-note", enter_note)
    b.later("note-hands-typed", lambda notes: ("the note 'hands: typed 2+3='", "%d notes" % len(notes),
                                                judge_notes(notes, ["hands: typed 2+3="], ["2+3="])))

    def reserved_human():
        e0 = strip_errors(tw.shot("reserved-before"))
        pos = tw.mark()
        tw.typed("hands: mine\n", pos)
        g = tw.shot("reserved")
        rows = [grid_text(g, r) for r in range(CONV[0], CONV[0] + CONV[2])]
        p = [] if any(b"hands: is reserved" in r for r in rows) else ["no 'hands: is reserved' on the console"]
        p += judge_errors(e0, strip_errors(g), 1)
        return "'hands: is reserved' on the console, no note", "the console: %r" % [r.strip()[:40] for r in rows
                                                                                     if r.strip()][-3:], p
    b.case("owner-hands-prefix-refused", reserved_human)
    b.later("no-owner-hands-note", lambda notes: ("no note 'hands: mine'", "%d notes" % len(notes),
                                                   judge_notes(notes, [], ["hands: mine"])))

    def refused_words():
        tw.quiet()
        p, came = [], []
        e0 = strip_errors(tw.shot("refused-before"))
        for text in (b"! trial\r", b"! trial 2\r", b"! hands off\r", b"! hands on\r"):
            w, c, pp, ex = keys_case(tw, text, "refused", want_taken=len(text))
            came.append(c)
            p += pp
        g = tw.shot("refused")
        p += judge_errors(e0, strip_errors(g), 4)
        rows = [grid_text(g, r) for r in range(CONV[0], CONV[0] + CONV[2])]
        if sum(b"not by Claude's hands" in r for r in rows) < 4:
            p.append("'not by Claude's hands' is on the console %d times, not 4" % sum(b"not by Claude's hands" in r for r in rows))
        ex, text = facts_of(tw)
        p += judge_facts(text, {"hands": "on", "line": "none"})
        return "hand: keys NN TT refused to ! trial, ! trial 2, ! hands off, ! hands on", "; ".join(came[:2]), p
    b.case("keys-refused-at-words", refused_words)

    def whose_enter():
        """Ruling 49: the hands type '! hands off' without Enter; the owner's Enter first empties the hands' line
        (6.1), then acts on an empty line: hands on, line none, and no note (counted in no-refused-notes)."""
        w, c, p, ex = keys_case(tw, b"! hands off", "all")
        pos = tw.mark()
        tw.key("ret")
        m, _ = tw.wait_rx(rb"\r\n", pos, 10)
        if not m:
            p.append("no echo of the owner's Enter")
        ex2, text = facts_of(tw)
        p += judge_facts(text, {"hands": "on", "line": "none"})
        tw.quiet()
        return "the hands' '! hands off', the owner's Enter: hands on, line none, no note", c, p
    b.case("owner-enter-on-hands-words", whose_enter)
    b.later("no-refused-notes", lambda notes: (
        "'hands: off' and 'hands: on' once each, as the owner typed them; no note of the hands' words",
        "%d notes" % len(notes), judge_note_counts(notes, NOTES_ORDERS, ORDERS_ABSENT)))

    def full():
        ok, ex = hands_type(tw, filler(HANDS_MAX).encode())
        if not ok:
            return "487 bytes typed by the hands", came_of(ex), ["not all taken"]
        w, c, p, ex = keys_case(tw, b"xy", "full", want_taken=0)
        if not p:
            w2, c2, p2, ex2 = keys_case(tw, b"\r", "all")
            p += p2
        return "hand: keys NN 00 full at the 488th byte", c, p
    b.case("keys-full-487", full)
    b.later("note-487", lambda notes: ("the 500-byte note 'hands: typed ' + 487 bytes", "%d notes" % len(notes),
                                       judge_notes(notes, ["hands: typed " + filler(HANDS_MAX)])))

    def busy_then_line():
        time.sleep(SHOW_S + 0.5)             # the last own answer's word is out (6.6)
        pos = tw.mark()
        tw.typed("q", pos)
        p, came = [], []
        nn = tw.next_nn()
        ex = tw.ask(o_keys(nn, b"a"))
        came.append(came_of(ex))
        p += judge_answer(ex, "keys", nn, b"hand: busy")
        after_answer(ex)                     # ruling 67
        ex, p3, screen = look_now(tw)        # right after a refusal: the strip's word dark (ruling 54)
        came.append(came_of(ex)[:40])
        p += p3 + judge_strip_in_look(screen, False)
        ex, text = facts_of(tw)
        p += judge_facts(text, {"human": "yes", "line": "owner"})
        ex = tw.ask(o_begin(73728, b"0" * 64))
        came.append(came_of(ex))
        p += judge_answer(ex, "seed begin", None, b"hand: busy")
        ex = tw.ask(o_keep(1))
        came.append(came_of(ex))
        p += judge_answer(ex, "seed keep", None, b"seed: not now")
        t_key = tw.last_human
        while time.time() < t_key + 8:
            ex, text = facts_of(tw)
            d = read_facts(text)
            if not d or d["human"] == "no":
                break
            time.sleep(0.2)
        t_no = time.time()
        NUMBERS["human_no_s"] = round(t_no - t_key, 2)
        p += judge_human_window(t_no - t_key)
        nn = tw.next_nn()
        ex = tw.ask(o_keys(nn, b"a"))
        came.append(came_of(ex))
        p += judge_answer(ex, "keys", nn, b"hand: line")
        ex = tw.ask(o_word(b"seed try"))
        came.append(came_of(ex))
        p += judge_answer(ex, "seed try", None, b"hand: line")
        tw.type("\b")
        tw.quiet()
        ex, text = facts_of(tw)
        p += judge_facts(text, {"line": "none"})
        return ("busy to keys and seed begin, look answered, seed keep its own refusal, human no after 5 s, then "
                "hand: line to keys and seed try"), "; ".join(came), p
    b.case("busy-human-then-line", busy_then_line)

    def seed_refusals():
        p, came = [], []
        sha = hashlib.sha256(b"x").hexdigest().encode()
        for line, order, want in ((o_begin(0, sha), "seed begin", b"seed: size"),
                                  (o_begin(1048065, sha), "seed begin", b"seed: size"),
                                  (o_put(0, bytes(512)), "seed put", b"seed: order"),
                                  (o_word(b"seed end"), "seed end", b"seed: order"),
                                  (o_word(b"seed try"), "seed try", b"seed: order"),
                                  (o_keep(1), "seed keep", b"seed: not now")):
            ex = tw.ask(line)
            came.append(came_of(ex))
            p += ["%s: %s" % (order, x) for x in judge_answer(ex, order, 0 if order == "seed put" else None, want)]
        long_put = sealed(b"germos seed put 0000 " + b"0" * 1025)
        if len(o_put(0, bytes(512))) != 1054 or len(long_put) != 1055:
            p.append("the checker's own lines are not 1,054 and 1,055 bytes")
        ex = tw.ask(long_put)
        came.append(came_of(ex))
        p += ["1,055 bytes: %s" % x for x in judge_answer(ex, "seed put", None, b"hand: ?")]
        return "the seed orders' refusals that write nothing; 1,054 bytes read, 1,055 hand: ?", "; ".join(came[:3]), p
    b.case("seed-refusals-1054-1055", seed_refusals)

    def long_line():
        """Rulings 52 and 70: a long line sent without a pause by a thread of its own, 64 KiB at a time with the
        socket's own buffer; the owner's key 0.1 s after the first bytes, while the line still goes out, and its
        echo must come before the send ends; then one hand: ?. It tells a turn with a limit from one without: a
        seed that reads the whole line in one turn echoes the key only at the line's end, which the twin reads
        after the send has ended (the socket's buffer still holds its last bytes). It cannot tell 1,056 bytes
        from another limit (4,096 bytes, or ruling 66's 500 ms), nor a reader without a limit whose waits end at
        the owner's key, if the twin's serial ever runs dry meanwhile; it counts no turn's bytes."""
        pos = tw.mark()
        st = {"sent": 12, "t_end": None, "t0": None}
        echoed = threading.Event()
        sndbuf = tw.sk.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF)

        def sender():
            try:
                st["t0"] = time.time()
                tw.sk.sendall(b"germos look ")
                chunk, more, stop_at = b"a" * 65536, 1, time.time() + 40
                while more > 0 and time.time() < stop_at and st["sent"] < (4 << 20):
                    tw.sk.sendall(chunk)
                    st["sent"] += len(chunk)
                    if echoed.is_set():
                        more -= 1                # 64 KiB more after the echo, still without a pause
                tw.sk.sendall(b"\n")
            except OSError:
                pass
            st["t_end"] = time.time()
        th = threading.Thread(target=sender, daemon=True)
        th.start()
        while st["t0"] is None:
            time.sleep(0.001)
        t0 = st["t0"]
        time.sleep(max(0.0, t0 + 0.1 - time.time()))
        going = th.is_alive()
        t_key = time.time()
        tw.type("k")
        t_echo = tw.echo_time(pos, b"k", 30)
        echoed.set()
        th.join(60)
        m, at = tw.wait_rx(rb"hand: [^\r\n]*\r\n|order: [^\r\n]*\r\n", pos, 30)
        t_answer = tw.time_at(at - 1) if m else None
        time.sleep(1.0)                          # a second answer to one line would come within a turn
        data = tw.since(pos)
        cut = (len(data) if t_echo is None else
               next((k for k in range(len(data)) if tw.time_at(pos + k) >= t_echo), len(data)))
        early = sealed_count(data[:cut]) > 0
        answers = [a for a in (answer_in(x.rstrip(b"\r")) for x in data.split(b"\n")) if a]
        rate = st["sent"] / (t_answer - t0) if t_answer and t_answer > t0 else None
        NUMBERS["mid_send"] = {"t_key": round(t_key - t0, 3), "t_echo": round(t_echo - t0, 3) if t_echo else None,
                               "t_end": round(st["t_end"] - t0, 3) if st["t_end"] else None, "bytes": st["sent"],
                               "sndbuf": sndbuf, "rate": round(rate) if rate else None}
        p = [] if going else ["the long line's send ended before the owner's key was pressed"]
        p += judge_mid_send(t_echo, st["t_end"]) + judge_once(len(answers), early)
        if answers[:1] != [b"hand: ?"]:
            p.append("the answer is %r, not 'hand: ?'" % (answers[:1],))
        tw.type("\b")
        return ("the owner's key, 0.1 s into a line sent 64 KiB at a time, echoed while the line (%d bytes) still "
                "went out, then one hand: ? (a turn with a limit, not its size)" % st["sent"]), \
            " | ".join(a.decode("latin-1")[:40] for a in answers[:2]) or "nothing", p
    b.case("long-line-key-mid-send", long_line)

    def off_precedence():
        tw.quiet()
        w, c, p, ex = keys_case(tw, b"1", "all")
        state["rep"], state["rep_answer"] = tw.nn - 1, ex["answers"][0] if ex["answers"] else None
        pos = tw.mark()
        tw.type("! hands off\n")
        tw.wait_rx(rb"! hands off\r\n", pos, 15)       # its Enter is echoed (6.8)
        seg_on = tw.since(pos)
        came = []
        nn = tw.next_nn()
        ex = tw.ask(o_keys(nn, b"a"))
        came.append(came_of(ex))
        p += judge_answer(ex, "keys", nn, b"hand: off")
        ex = tw.ask(o_keys(state["rep"], b"b"))
        came.append(came_of(ex))
        p += ["under hands off: %s" % x for x in judge_repeat(state["rep_answer"], ex["answers"][0] if ex["answers"] else None)]
        ex = tw.ask(o_word(b"facts")[:-1] + b"0")
        p += ["a broken line under hands off: %s" % x for x in judge_answer(ex, "facts", None, b"hand: ?")] if \
            o_word(b"facts")[-1:] != b"0" else []
        ex, text = facts_of(tw)
        p += judge_facts(text, {"hands": "off"})
        ex = tw.ask(o_word(b"look"), look=True)
        came.append(came_of(ex))
        p += judge_answer(ex, "look", None, b"hand: off")
        ex = tw.ask(o_begin(1, b"0" * 64))
        p += judge_answer(ex, "seed begin", None, b"hand: off")
        pos = tw.mark()
        tw.type("quiet wordx\bs\n")          # a Backspace in the silence too (ruling 61): the note is 'quiet words'
        tw.type("! hands on\n")
        time.sleep(1.0)                      # nothing comes back to wait for: the echo is what must not come
        seg_off = machine_out(tw.since(pos))
        p += judge_silent(seg_off, [b"quiet words", b"! hands on", b"quiet"]) + judge_rub(seg_off, 0, silent=True)
        if b"! hands off\r\n" not in seg_on:
            p.append("'! hands off' and its Enter were not echoed")
        if b"\r\n" in seg_off:
            p.append("an Enter echoed while hands are off")
        tw.quiet()
        w2, c2, p2, ex = keys_case(tw, b"b", "all")
        p += p2
        return ("hand: off beats busy, the repeat beats hand: off, hand: ? beats hand: off; COM1 silent while off; "
                "keys all after ! hands on"), "; ".join(came), p
    b.case("off-precedence-and-silence", off_precedence)
    b.later("notes-hands-off-on", lambda notes: ("the notes 'hands: off', 'quiet words', 'hands: on', in order",
                                                 "%d notes" % len(notes),
                                                 judge_notes(notes, ["hands: off", "quiet words", "hands: on"]) or
                                                 ([] if notes.index("hands: off") < notes.index("quiet words") <
                                                  notes.index("hands: on") else ["not in that order"])))

# --- boot B: hands off over a restart


def boot_restart(b):
    tw, ctx = b.tw, b.ctx

    def start_off():
        """Ruling 48: planted 'hands: on', then later 'hands: off': off from the start, before anything is typed.
        Then the owner turns them on, with a Backspace in the silence (ruling 61)."""
        ex, text = facts_of(tw)
        p = judge_answer(ex, "facts", None, FACTS_RX) + judge_facts(text, {"hands": hands_at_start(ON_THEN_OFF)})
        pos = tw.mark()
        tw.type("! hands onx\b\n")
        time.sleep(1.0)
        seg = machine_out(tw.since(pos))
        p += judge_silent(seg, [b"! hands on", b"hands onx"]) + judge_rub(seg, 0, silent=True)
        ex2, t2 = facts_of(tw)
        p += judge_facts(t2, {"hands": "on"})
        tw.quiet()
        return "facts hands off at the start after 'hands: on' then 'hands: off'; COM1 silent, 0x08 too, " \
            "until ! hands on", came_of(ex)[:80], p
    b.case("start-on-then-off", start_off)

    def off_restart():
        pos = tw.mark()
        tw.typed("! hands off\n", pos)
        tw.quiet()
        pos = tw.mark()
        tw.type("abc")
        time.sleep(0.5)
        ans, opos = tw.order(b"germos molt undo", limit=40)
        seg = tw.since(pos)
        p = [] if ans == b"order: done" else ["germos molt undo: %r" % ans]
        head = machine_out(seg[:seg.find(b"order: done")] if b"order: done" in seg else seg)
        p += judge_rub(head, 3, silent=True) + judge_silent(head, [b"abc", b"! molt undo"])
        tw.quiet()
        ready = tw.since(0).count(READY)
        ans, _ = tw.order(b"germos restart", limit=40)
        if ans != b"order: restart":
            return "order: restart", repr(ans), p + ["no restart"]
        if not tw.wait_ready(ready + 1):
            return "the ready line again", "none in %d s" % BOOT_S, p + ["no second boot"]
        pos = tw.mark()
        tw.type("#")                        # at once at ready: the state is read before the notebook is shown
        tw.type("\b")
        ex, text = facts_of(tw)
        p += judge_answer(ex, "facts", None, FACTS_RX) + judge_facts(text, {"hands": "off"})
        came = [came_of(ex)[:60]]
        nn = tw.next_nn()
        ex = tw.ask(o_keys(nn, b"a"))
        came.append(came_of(ex))
        p += judge_answer(ex, "keys", nn, b"hand: off")
        ex = tw.ask(o_word(b"look"), look=True)
        p += judge_answer(ex, "look", None, b"hand: off")
        tw.type("secret\n")
        tw.type("! hands on\n")
        time.sleep(1.0)
        seg = tw.since(pos)
        p += judge_silent(machine_out(seg), [b"#", b"secret", b"! hands on"])
        tw.quiet()
        w, c, pp, ex = keys_case(tw, b"ok", "all")
        came.append(c)
        p += pp
        return ("hands off kept over germos restart: facts hands off at ready, keys and look hand: off, COM1 silent "
                "(the molt order's 0x08 too), keys all after ! hands on"), "; ".join(came), p
    b.case("hands-off-over-restart", off_restart)
    b.later("notes-over-restart", lambda notes: ("'hands: off', 'secret', 'hands: on' after the planted notes",
                                                 "%d notes" % len(notes),
                                                 judge_notes(notes[len(ctx["planted"]):],
                                                             ["hands: off", "secret", "hands: on"])))

# --- boots C, D: the emptying by germos molt undo, of the owner's lines


def molt_empty(tw, length, tag):
    """The owner types a line of length bytes; germos molt undo empties it. (problems, came)."""
    tw.quiet()
    ref_pos = tw.mark()
    ans, _ = tw.order(b"germos molt undo")          # the reference: the same order on an empty line
    ref = tw.shot("%s-ref" % tag)
    ref_block = find_block(ref)
    tw.quiet()
    pos = tw.mark()
    text = filler(length, "k")
    tw.typed(text, pos)
    before = tw.shot("%s-typed" % tag)
    tw.quiet()
    pos2 = tw.mark()
    ans2, _ = tw.order(b"germos molt undo", limit=60)
    if ans2 != b"order: done":
        return ["germos molt undo on a line of %d: %r" % (length, ans2)], "%r" % ans2
    seg = tw.since(pos2)
    echo_at = seg.find(b"! molt undo")
    p = judge_rub(seg[:echo_at if echo_at >= 0 else len(seg)], length)
    after = tw.shot("%s-after" % tag)
    rb_ = find_block(ref)
    a_block = find_block(after)
    if ref_block is None or a_block is None:
        return p + ["no cursor on a picture"], ans2.decode()
    # the reference's rows from its order's prompt row down, against the same rows after the emptying
    k = 3
    r0 = rb_[0] - 2
    r1 = a_block[0] - 2
    for d in range(k):
        if ref[r0 + d][:CONV[3]] != after[r1 + d][:CONV[3]]:
            p.append("the rows after emptying %d bytes differ from the same order on an empty line (row %d)" % (length, d))
            break
    for r in range(a_block[0] + 1, CONV[0] + CONV[2]):
        if any(x != 0x20 for x in after[r][:CONV[3]]):
            p.append("a row below the prompt is not blank after emptying %d bytes" % length)
            break
    return p, ans2.decode()


def boot_empty_molt(b, lengths):
    tw = b.tw
    for n in lengths:
        def one(n=n):
            p, came = molt_empty(tw, n, "molt%d" % n)
            return ("germos molt undo empties the owner's %d bytes: %d bytes of 0x08 on COM1, the screen as the same "
                    "order on an empty line" % (n, n)), came, p
        b.case("molt-empties-%d" % n, one)

# --- boot E: the emptying by a human key, of the hands' lines


def boot_empty_key(b, lengths):
    tw = b.tw
    for n in lengths:
        def one(n=n):
            tw.quiet()
            s0 = tw.shot("key%d-before" % n)
            blk = find_block(s0)
            ok, ex = hands_type(tw, filler(n, "m").encode())
            if not ok:
                return "the hands type %d bytes" % n, came_of(ex), ["not all taken"]
            whole = tw.shot("key%d-whole" % n)
            pos = tw.mark()
            tw.type("z")
            m, _ = tw.wait_rx(rb"z", pos, 10)
            seg = tw.since(pos)
            p = judge_rub(seg[:seg.find(b"z")] if b"z" in seg else seg, n)
            after = tw.shot("key%d-after" % n)
            if blk is None:
                return "a cursor", "none", ["no cursor before"]
            pcell = (blk[0] - CONV[0]) * CONV[3] + (blk[1] - CONV[1])
            p += judge_emptied(whole, after, pcell, n, then_key=ord("z"))
            ex2, text = facts_of(tw)
            p += judge_facts(text, {"line": "owner"})
            tw.type("\b")
            return ("a human key empties the hands' %d bytes: %d bytes of 0x08, then its own echo; the screen "
                    "cell by cell" % (n, n)), came_of(ex2)[:60], p
        b.case("key-empties-%d" % n, one)

# --- boot F: ruling 37 (a), the prompt on the last row after the screen has scrolled


def boot_scroll(b):
    tw = b.tw

    def scrolled():
        pos = tw.mark()
        for _ in range(CONV[2] + 6):
            tw.key("ret")
        tw.wait_rx(rb"(\r\n){%d}" % (CONV[2] + 6), pos, 60)
        tw.quiet()
        s0 = tw.shot("scroll-start")
        blk = find_block(s0)
        if not blk or blk[0] != CONV[0] + CONV[2] - 1:
            return "the prompt on the conversation's last row", "the cursor at %r" % (blk,), ["not on the last row"]
        ok, ex = hands_type(tw, filler(HANDS_MAX, "s").encode())
        if not ok:
            return "the hands type 487 bytes", came_of(ex), ["not all taken"]
        whole = tw.shot("scroll-whole")
        wb = find_block(whole)
        pos = tw.mark()
        tw.type("z")
        tw.wait_rx(rb"z", pos, 10)
        seg = tw.since(pos)
        p = judge_rub(seg[:seg.find(b"z")] if b"z" in seg else seg, HANDS_MAX)
        after = tw.shot("scroll-after")
        if wb is None:
            return "a cursor after 487 bytes", "none", p + ["no cursor"]
        k = (wb[0] - CONV[0]) * CONV[3] + (wb[1] - CONV[1]) - HANDS_MAX
        p += judge_emptied(whole, after, max(k, PROMPT_MIN), HANDS_MAX, then_key=ord("z"))
        return ("487 bytes from the last row, scrolled, emptied by a human key: 487 bytes of 0x08, P from the cursor, "
                "nothing scrolled back"), "the cursor at %r before the key" % (wb,), p
    b.case("scrolled-487-by-key", scrolled)

# --- boot G: an app running (ruling 37 (b), (c)), look's focus and app


def boot_app(b):
    tw, ctx = b.tw, b.ctx

    def app_look():
        pos = tw.mark()
        tw.typed("! calculator\n", pos)
        tw.quiet()
        ex, text = facts_of(tw)
        p = judge_answer(ex, "facts", None, FACTS_RX) + judge_facts(text, {"focus": "app", "app": "calculator"})
        before = tw.shot("app-before")
        ex2, p2, screen = look_now(tw)
        after = tw.shot("app-after")
        p += p2
        if screen:
            p += judge_look_vs_shot(screen, after, before)
            if screen["focus"] != "app" or screen["app"] != b"calculator":
                p.append("look says focus %s app %r" % (screen["focus"], screen["app"]))
        return "facts and look with focus app app calculator; look cell by cell", came_of(ex2)[:80], p
    b.case("look-app-running", app_look)

    def pieces():
        """Ruling 37 (c): CHAIN facts lines, each one byte every 10 ms, each sent 50 ms after the last byte of the
        answer before. 3.1 rules 2, 4 and 7 allow about one app step a line (the answer at the next turn's top),
        and ruling 69 three; a seed without the 20 ms or the 100 ms runs the app on as when idle."""
        s_a, t_a = tw.obs_steps(), time.time()
        time.sleep(2.0)
        s_b, t_b = tw.obs_steps(), time.time()
        rate = (s_b - s_a) / (t_b - t_a)
        p, came = [], []
        t_first = time.time()
        pos = tw.mark()
        ex, spans, gaps = None, 0.0, 0.0
        for k in range(CHAIN):
            if ex is not None:
                time.sleep(max(0.0, (ex["t_end"] or time.time()) + 0.050 - time.time()))
                gaps += time.time() - (ex["t_end"] or time.time())
            ex = tw.ask(o_word(b"facts"), piece=1, gap=0.010, nudge=False, limit=10)
            spans += ex["t_sent_end"] - ex["t_sent"]
            p += ["line %d: %s" % (k + 1, x) for x in judge_answer(ex, "facts", None, FACTS_RX)]
            if len(came) < 1:
                came.append(came_of(ex)[:40])
        t_last = time.time()
        s_c, t_c = tw.obs_steps(), time.time()
        steps = s_c - s_b
        idle = rate * (t_last - t_first)
        t_reads = (t_c - t_b) - (t_last - t_first)
        NUMBERS["chain"] = {"rate": round(rate, 1), "steps": steps, "t_chain": round(t_last - t_first, 3),
                            "t_reads": round(t_reads, 3), "spans": round(spans, 3), "gaps": round(gaps, 3)}
        p += judge_chain(steps, CHAIN, rate, t_last - t_first, t_reads)
        time.sleep(0.3)
        p += judge_count(sealed_count(tw.since(pos)), CHAIN)     # one line, one answer (ruling 55)
        return ("%d lines in pieces 10 ms apart, each 50 ms after an answer, with the app running: read whole, and "
                "at most three app steps a line" % CHAIN), "%s; %d steps, %.0f idle" % ("; ".join(came), steps, idle), p
    b.case("pieces-app-steps", pieces)

    def two_rows():
        """Rulings 37 (b) and 51: LOOKS looks while tworows redraws its count at the panel's first and last rows
        in every step; the times of the rows' lines and the step rate are kept for the offline part."""
        tw.type("\x1b")
        pos = tw.mark()
        tw.typed("! tworows\n", pos)
        tw.quiet()
        p, came, deltas = [], [], []
        s0, t0 = tw.obs_steps(), time.time()
        for k in range(LOOKS):
            ex, pl, screen = look_now(tw)
            came.append(came_of(ex)[:30])
            p += pl + judge_two_rows(screen)
            lines = ex["raw"].split(b"\n")
            offs, when = ex["pos"], {}
            for raw in lines:
                t = answer_in(raw.rstrip(b"\r"))
                offs += len(raw) + 1
                for r in TWO_ROWS:
                    if t is not None and t.startswith(b"look: row %03x" % r):
                        when[r] = tw.time_at(offs - 1)
            if len(when) == 2:
                deltas.append(when[TWO_ROWS[1]] - when[TWO_ROWS[0]])
        s1, t1 = tw.obs_steps(), time.time()
        NUMBERS["look"] = {"delta": round(min(deltas), 3) if deltas else None, "rate": round((s1 - s0) / (t1 - t0), 1),
                           "deltas": [round(d, 3) for d in deltas]}
        return "%d looks while an app redraws the panel's first and last rows: both old or both new" % LOOKS, \
            "; ".join(came[:2]), p
    b.case("look-two-rows", two_rows)

    def slow_bytes():
        """Ruling 77 (HANDS.md 3.1 rules 2 and 7): ruling 66's slow bytes, 'germos look ' and 600 bytes 5 ms apart,
        with tworows running and nobody at the keys, so that no byte of the owner's ends a wait: only the turn's
        500 ms lets the app step. Its steps are counted between SLOW_WINDOW's seconds of the trickle, both counts
        read while the bytes still come; then the line's one hand: ?. Last on its boot: a seed that fails it holds
        the machine for the whole line."""
        tw.quiet()
        pos = tw.mark()
        st = {"t0": None, "t_end": None}

        def sender():
            try:
                st["t0"] = time.time()
                tw.sk.sendall(b"germos look ")
                for _ in range(TRICKLE[0]):
                    time.sleep(TRICKLE[1])
                    tw.sk.sendall(b"a")
                tw.sk.sendall(b"\n")
            except OSError:
                pass
            st["t_end"] = time.time()
        th = threading.Thread(target=sender, daemon=True)
        th.start()
        while st["t0"] is None:
            time.sleep(0.001)
        time.sleep(max(0.0, st["t0"] + SLOW_WINDOW[0] - time.time()))
        s1, t1 = tw.obs_steps(), time.time()
        time.sleep(max(0.0, st["t0"] + SLOW_WINDOW[1] - time.time()))
        s2, t2 = tw.obs_steps(), time.time()
        going = st["t_end"] is None
        th.join(30)
        tw.wait_rx(rb"hand: [^\r\n]*\r\n", pos, ANSWER_S)
        time.sleep(0.5)                      # a second answer to one line would come within a turn
        answers = [a for a in (answer_in(x.rstrip(b"\r")) for x in tw.since(pos).split(b"\n")) if a]
        NUMBERS["slow_app"] = {"steps": s2 - s1, "window_s": round(t2 - t1, 3),
                               "send_s": round(st["t_end"] - st["t0"], 3) if st["t_end"] else None}
        p = ([] if going else ["the trickle ended before the second count: the case cannot tell"])
        p += judge_slow_app(s2 - s1, t2 - t1, answers)
        return ("tworows steps on between the turns while 'germos look ' and %d bytes come %d ms apart with nobody at "
                "the keys; one hand: ?" % (TRICKLE[0], TRICKLE[1] * 1000)), \
            "%d steps in %.2f s; %s" % (s2 - s1, t2 - t1, " | ".join(a.decode("latin-1")[:30] for a in answers[:2])
                                        or "no answer"), p
    b.case("slow-bytes-app-steps", slow_bytes)

# --- boots H, I, J: generic, shadow and live; facts' health; the owner's byte during a long Enter


def boot_kinds(b, kind):
    tw, ctx = b.tw, b.ctx

    def health():
        """5.3 and ruling 50: health none on a boot without a part; on one with a part, no in a facts answered
        before S8: healthy has come on COM1 and yes in one answered after it, by the order of the lines."""
        ex, text = facts_of(tw)
        d = read_facts(text)
        p = judge_answer(ex, "facts", None, FACTS_RX)
        seen = []
        if kind == "generic":
            p += judge_facts(text, {"health": "none"})
        elif d:
            p += judge_health_order(tw.since(0)[:ex["at"]], d["health"])
            seen.append(d["health"])
            m, _ = tw.wait_rx(rb"S8: healthy", 0, 180)
            if not m:
                p.append("no S8: healthy within 180 s")
            else:
                ex, text = facts_of(tw)
                d = read_facts(text)
                p += judge_facts(text, {"health": "yes"})
                if d:
                    p += judge_health_order(tw.since(0)[:ex["at"]], d["health"])
                    seen.append(d["health"])
        return "facts' health on a %s boot, by the order of the lines on COM1" % kind, \
            "health %s; %s" % (" then ".join(seen) or "-", came_of(ex)[:60]), p
    b.case("facts-health", health)

    def human_line():
        pos = tw.mark()
        tw.typed("w", pos)
        ex, text = facts_of(tw)
        p = judge_facts(text, {"human": "yes", "line": "owner"})
        tw.type("\b")
        tw.quiet()
        ex, text = facts_of(tw)
        p += judge_facts(text, {"human": "no", "line": "none"})
        ok, ex2 = hands_type(tw, b"hi")
        ex, text = facts_of(tw)
        p += judge_facts(text, {"line": "hands"}) + ([] if ok else ["keys hi not all"])
        tw.type("\b")
        tw.quiet()
        return "facts' line and human: owner and yes, then none and no, then hands", came_of(ex)[:80], p
    b.case("facts-line-human", human_line)

    for by in ("key", "mouse"):
        def long_enter(by=by):
            tw.quiet()
            tw.broker.hold, tw.broker.go = True, threading.Event()
            tw.broker.asked.clear()
            nn = tw.next_nn()
            done = {}

            def hands():
                done["ex"] = tw.ask(o_keys(nn, b"? q\rab"), limit=90)
            th = threading.Thread(target=hands)
            th.start()
            asked = tw.broker.asked.wait(30)
            if asked:
                time.sleep(0.3)
                if by == "key":
                    tw.type("x")
                else:
                    tw.mouse(6, 4)
                time.sleep(0.5)
            tw.broker.release()
            th.join(95)
            tw.broker.hold = False
            ex = done.get("ex") or {"answers": [], "parts": [], "waited_s": 90}
            p = [] if asked else ["the question never reached the broker"]
            p += judge_answer(ex, "keys", nn, b"hand: keys %02x 04 owner" % nn)
            tw.type("\b")
            return ("hand: keys %02x 04 owner: a %s during the question's long Enter stops the keys" % (nn, by)), \
                came_of(ex), p
        b.case("long-enter-%s" % by, long_enter)

    if kind == "generic":
        def after_enter():
            """Ruling 53: '? q' Enter 'ab', left alone: all six taken, the two after the question's answer."""
            tw.quiet()
            tw.broker.hold = False
            nn = tw.next_nn()
            ex = tw.ask(o_keys(nn, b"? q\rab"), limit=90)
            p = judge_answer(ex, "keys", nn, b"hand: keys %02x 06 all" % nn)
            if not p:
                w2, c2, p2, ex2 = keys_case(tw, b"\x08\x08", "all")
                p += p2
            return "hand: keys %02x 06 all to '? q' Enter 'ab' left alone" % nn, came_of(ex), p
        b.case("keys-after-enter", after_enter)

        def to_app():
            """Ruling 53: '! calculator' Enter '7': all fourteen taken, and the 7 in the calculator's panel."""
            w, c, p, ex = keys_case(tw, b"! calculator\r7", "all")
            ex2, p2, screen = look_now(tw)
            p += p2 + judge_app_key(screen, ord("7"))
            tw.type("\x1b")
            tw.quiet()
            return w + ", and the 7 in the panel", c, p
        b.case("keys-to-app", to_app)

        def pointer():
            """5.2: after a mouse packet, look names the pointer's cell; the screen matches look everywhere but
            the arrow's cells. The case moves the mouse itself, whatever the cases before it did."""
            tw.mouse(8, -6)
            tw.quiet()
            before = tw.shot("pointer-before")
            ex, p, screen = look_now(tw)
            shot = tw.shot("pointer")
            if screen:
                if screen["pointer"] is None:
                    p.append("look says pointer - after a mouse packet")
                p += judge_look_vs_shot(screen, shot, before)
            return "look's pointer a cell after a mouse packet, cell by cell the screen", came_of(ex)[:80], p
        b.case("look-pointer-after-mouse", pointer)

    if kind == "live":
        def no_line_holds():
            """Ruling 66 (HANDS.md 3.1 rules 2, 4 and 7): 'germos look ' and 600 bytes 5 ms apart, the owner's key
            half a second in, the mouse at 100 packets a second meanwhile: the key echoed within 1 s,
            molt_overflows 0, one hand: ? at the line's end. A reader whose turn is bounded in bytes alone reads
            the whole line in one turn, 3 s, while the key waits and the raw ring fills. Last on its boot: such a
            seed has stopped its pets (PARTS.md, the overflow between two turns)."""
            tw.quiet()
            obs = tw.obs_page()
            pos = tw.mark()
            stop, st = threading.Event(), {"moves": 0, "t0": None, "t_end": None}

            def mouse():
                nxt = time.time()
                while not stop.is_set():
                    tw.tell("mouse_move %d 0" % (1 if st["moves"] % 2 == 0 else -1))
                    st["moves"] += 1
                    nxt += 1.0 / MOUSE_HZ
                    time.sleep(max(0.0, nxt - time.time()))

            def sender():
                try:
                    st["t0"] = time.time()
                    tw.sk.sendall(b"germos look ")
                    for _ in range(TRICKLE[0]):
                        time.sleep(TRICKLE[1])
                        tw.sk.sendall(b"a")
                    tw.sk.sendall(b"\n")
                except OSError:
                    pass
                st["t_end"] = time.time()
            t_mouse = time.time()
            mth = threading.Thread(target=mouse, daemon=True)
            sth = threading.Thread(target=sender, daemon=True)
            mth.start()
            sth.start()
            time.sleep(0.5)
            t_key = time.time()
            tw.key("k")
            t_echo = tw.echo_time(pos, b"k", 10)
            sth.join(30)
            tw.wait_rx(rb"hand: [^\r\n]*\r\n", pos, ANSWER_S)
            stop.set()
            mth.join(5)
            t_stop = time.time()
            tw.last_human = t_stop
            time.sleep(0.5)                  # a second answer to one line would come within a turn
            answers = [a for a in (answer_in(x.rstrip(b"\r")) for x in tw.since(pos).split(b"\n")) if a]
            ovf = tw.xp64(obs + OBS_MOLT_OVF)
            NUMBERS["no_hold"] = {"t_echo": round(t_echo - t_key, 4) if t_echo else None,
                                  "send_s": round(st["t_end"] - st["t0"], 3) if st["t_end"] and st["t0"] else None,
                                  "packets_a_second": round(st["moves"] / max(0.001, t_stop - t_mouse), 1),
                                  "overflows": ovf}
            p = judge_no_hold(t_key, t_echo, ovf, answers)
            tw.type("\b")
            return ("the owner's key echoed within %.0f s while 'germos look ' and %d bytes came %d ms apart, the mouse "
                    "at %d packets a second; molt_overflows 0; one hand: ?" % (NO_HOLD_S, TRICKLE[0],
                                                                           TRICKLE[1] * 1000, MOUSE_HZ)), \
                ("echo %s s after the key; %d moves; molt_overflows %s; %s" % (
                    NUMBERS["no_hold"]["t_echo"], st["moves"], ovf,
                    " | ".join(a.decode("latin-1")[:30] for a in answers[:2]) or "no answer")), p
        b.case("no-line-holds-the-machine", no_line_holds)

    if kind == "shadow":
        def molt_take():
            tw.quiet()
            pos = tw.mark()
            tw.typed("! calculator\n", pos)
            tw.quiet()
            before = disk_notes(tw.disk)            # the notebook as the seed has written it so far
            text = b"\t! molt take i8042\r"
            w, c, p, ex = keys_case(tw, text, "refused", want_taken=len(text))
            ex2, t2 = facts_of(tw)
            p += judge_facts(t2, {"app": "calculator"})
            g = tw.shot("take")
            rows = [grid_text(g, r) for r in range(CONV[0], CONV[0] + CONV[2])]
            if not any(b"not by Claude's hands" in r for r in rows):
                p.append("no 'not by Claude's hands' on the console")
            ans, _ = tw.order(b"germos count")        # a turn later: anything journaled by the take is on the disk
            new = disk_notes(tw.disk)[len(before):]
            p += ["a note after the refused take: %r" % n for n in new if n.startswith("molt ")][:2]
            return "! molt take by the hands refused at the word: the app still open, no count note", c, p
        b.case("hands-molt-take-refused", molt_take)

# --- boots K, L, M: no handoff, a spoilt one, a held chooser's


def boot_handoff(b, variant):
    tw, ctx = b.tw, b.ctx
    want = {"place": "none", "try": "no", "sha": "-", "seq": "-", "good": "-", "state": "-"}
    if variant == "held":
        want = {"place": "file", "try": "no", "sha": ctx["sha16"], "seq": "-", "good": "-", "state": "-"}
    if variant == "none":                    # ruling 48: planted 'hands: off', then later 'hands: on'
        want = dict(want, hands=hands_at_start(OFF_THEN_ON))
    b.case("facts-%s" % variant, lambda: facts_case(tw, ctx, want, "facts with %s" % variant))
    if variant == "badcrc":
        def trial2_enter():
            """Ruling 49: with trial two in progress (planted), the hands' Enter on an empty line is '! trial 2'
            and is refused at the word: hand: keys NN 01 refused, no sitting."""
            w, c, p, ex = keys_case(tw, b"\r", "refused")
            g = tw.shot("trial2-enter")
            if grid_text(g, 1).startswith(b"trial2"):
                p.append("a sitting began (the strip's mode field %r)" % grid_text(g, 1)[:18].decode())
            return w + ", trial two in progress, no sitting", c, p
        b.case("hands-enter-trial2", trial2_enter)

    def none():
        p, came = [], []
        for line, order in ((o_begin(73728, b"0" * 64), "seed begin"), (o_put(0, bytes(512)), "seed put"),
                            (o_word(b"seed end"), "seed end"), (o_word(b"seed try"), "seed try"),
                            (o_keep(1), "seed keep")):
            ex = tw.ask(line)
            came.append(came_of(ex))
            p += ["%s: %s" % (order, x) for x in judge_answer(ex, order, 0 if order == "seed put" else None, b"seed: none")]
        return "seed: none to every seed order", "; ".join(came[:2]), p
    b.case("seed-none-%s" % variant, none)
    if variant == "held":
        def backslash():
            """Ruling 61: a backslash on the screen: look sends it as \\5c, and the cell is the screen's."""
            pos = tw.mark()
            tw.typed("a\\b", pos)
            before = tw.shot("backslash-before")
            ex, p, screen = look_now(tw)
            after = tw.shot("backslash-after")
            if not any(b"a\\5cb" in x for x in ex["answers"] if x.startswith(b"look: row ")):
                p.append("no look row carries 'a\\5cb'")
            if screen:
                p += judge_look_vs_shot(screen, after, before)
            return "the owner's 'a\\b' sent as a\\5cb, cell by cell the screen", came_of(ex)[:60], p
        b.case("look-backslash", backslash)

# --- boot N: a sitting


def boot_sitting(b):
    tw = b.tw

    def sitting():
        pos = tw.mark()
        tw.typed("! trial\n", pos)
        time.sleep(1.0)
        g = tw.shot("sitting")
        mode = grid_text(g, 1)[:18]
        p, came = [], []
        if not mode.startswith(b"trial"):
            p.append("no sitting began (the strip's mode field %r)" % mode.decode())
        tw.quiet()
        for line, order, want in ((o_word(b"look"), "look", b"hand: busy"), (o_keys(tw.next_nn(), b"a"), "keys", b"hand: busy"),
                                  (o_begin(1, b"0" * 64), "seed begin", b"hand: busy"), (o_keep(1), "seed keep", b"seed: not now")):
            ex = tw.ask(line, look=(order == "look"))
            came.append(came_of(ex))
            nn = int(line.split()[2], 16) if order == "keys" else None
            p += ["%s: %s" % (order, x) for x in judge_answer(ex, order, nn, want)]
        ex, text = facts_of(tw)
        p += judge_answer(ex, "facts", None, FACTS_RX)
        after_answer(ex)
        g2 = tw.shot("sitting-after")
        p += judge_strip_word(g2, False)
        tw.type("\x1b")
        tw.quiet()
        w, c, pp, ex = keys_case(tw, b"a", "all")
        p += pp
        return "in a sitting: look, keys, seed begin busy; facts answered; seed keep its own; no word; keys after Esc", \
            "; ".join(came), p
    b.case("sitting-busy", sitting)

# --- boot O: seed 6, the mouse


def boot_seed6(b):
    """Seed 6's cases, in this order: the refusals under hands off while no pointer exists yet (ruling 75), the
    click with no pointer, point and its arrow and position words (ruling 76, before any packet), the click on the
    choices row, on the owner's line, in an app's panel (ruling 76), the strip's count once the mouse has spoken,
    then the refusals within the owner's five seconds and in a sitting (ruling 75), the sitting last."""
    tw = b.tw

    def off_no_pointer():
        """Ruling 75: hands off and no pointer yet: click and point hand: off, first within the owner's five
        seconds (off comes before busy, and before the click's own hand: ? for no pointer: 4, steps 3, 4, 6), then
        with hands off alone; nothing moved or counted. Then the owner turns the hands on again."""
        o0 = obs_pointer(tw)
        pos = tw.mark()
        tw.type("! hands off\n")
        tw.wait_rx(rb"! hands off\r\n", pos, 15)       # its Enter is echoed (6.8)
        p, came = [], []
        for phase in ("within the owner's five seconds", "hands off alone"):
            if phase == "hands off alone":
                tw.quiet()
            for order in ("click", "point"):
                nn = tw.next_nn()
                ex = tw.ask(o_click(nn) if order == "click" else o_point(nn, 75, 40))
                came.append(came_of(ex))
                p += ["%s, %s: %s" % (order, phase, x) for x in judge_answer(ex, order, nn, b"hand: off")]
        o1 = obs_pointer(tw)
        p += judge_untouched(o0, o1) + ([] if o1["packets"] == 0 else ["a packet came: packets %d" % o1["packets"]])
        tw.type("! hands on\n")
        time.sleep(1.0)                      # nothing to wait for: its echo must not come (6.8)
        ex, text = facts_of(tw)
        p += judge_facts(text, {"hands": "on"})
        tw.quiet()
        return ("hand: off to a click with no pointer yet and to point, within the owner's five seconds and with "
                "hands off alone; nothing moved or counted"), "; ".join(came[:2]), p
    b.case("off-click-point", off_no_pointer)

    def no_pointer():
        nn = tw.next_nn()
        ex = tw.ask(o_click(nn))
        p = judge_answer(ex, "click", nn, b"hand: ?")
        ex2, p2, s2 = look_now(tw)
        p += p2
        if s2 and s2["pointer"] is not None:
            p.append("look says pointer %r: a refused point or click put it there" % (s2["pointer"],))
        return "hand: ? to a click with no pointer, and look's pointer - after the refused point", came_of(ex), p
    b.case("click-without-pointer", no_pointer)

    def point():
        ex0, p0, s0 = look_now(tw)
        nn = tw.next_nn()
        ex = tw.ask(o_point(nn, 75, 40))
        p = p0 + judge_answer(ex, "point", nn, b"hand: point %02x 04b 028" % nn)
        ex2, p2, s2 = look_now(tw)
        p += p2
        if s2 and s2["pointer"] != (75, 40):
            p.append("look says pointer %r" % (s2["pointer"],))
        if s0 and s2 and grid_text_row(s0, 0) != grid_text_row(s2, 0) and \
                re.sub(rb"\d", b"0", grid_text_row(s0, 0)) != re.sub(rb"\d", b"0", grid_text_row(s2, 0)):
            p.append("the strip's row 0 changed shape")
        for col, row in ((COLS, 0), (0, ROWS)):
            n2 = tw.next_nn()
            ex3 = tw.ask(o_point(n2, col, row))
            p += ["point %d %d: %s" % (col, row, x) for x in judge_answer(ex3, "point", n2, b"hand: ?")]
        # ruling 76: the position words as a packet ending there leaves them, and the arrow drawn there, though
        # no packet has come this boot (GLASS.md draws the arrow only after one: seed 6 must draw it for point)
        p += judge_pointer_words(obs_pointer(tw), 75, 40, 0)
        p += judge_arrow(shot_cell_rows(tw, "point", 75, 40), 75, 40)
        return ("hand: point NN 04b 028, look's pointer there, the position words and the arrow there with no packet; "
                "off the screen hand: ?"), came_of(ex), p
    b.case("point", point)

    def click_choice():
        ex, p, screen = look_now(tw)
        if not screen:
            return "a look", came_of(ex), p
        row = screen["grid"][ROWS - 2]
        at = row.find(b"calculator")
        if at < 0:
            return "the calculator on the choices row", repr(row.strip()[:60]), ["no calculator item"]
        nn = tw.next_nn()
        tw.ask(o_point(nn, at, ROWS - 2))
        o0 = obs_pointer(tw)
        nn = tw.next_nn()
        ex = tw.ask(o_click(nn))
        p = judge_answer(ex, "click", nn, b"hand: click %02x" % nn)
        o1 = obs_pointer(tw)
        p += judge_counts(o0, o1, 1)            # ruling 76: counted a click, no packet
        ex2 = tw.ask(o_click(nn))
        if ex2["answers"][:1] != ex["answers"][:1]:
            p.append("the repeat of a click: %s" % came_of(ex2))
        p += ["the repeat: %s" % x for x in judge_untouched(o1, obs_pointer(tw))]
        ex3, text = facts_of(tw)
        p += judge_facts(text, CLICK_WANT)      # ruling 56: the app has the focus; a second press would move it
        nn2 = tw.next_nn()
        tw.ask(o_keys(nn2, b"\x1b"))
        return ("hand: click NN on the choices row's calculator: launched, one click counted and no packet; the repeat "
                "the same, nothing counted"), came_of(ex), p
    b.case("click-choice", click_choice)

    def click_line():
        pos = tw.mark()
        tw.typed("w", pos)
        tw.quiet()
        o0 = obs_pointer(tw)
        nn = tw.next_nn()
        ex = tw.ask(o_click(nn))
        p = judge_answer(ex, "click", nn, b"hand: line") + judge_untouched(o0, obs_pointer(tw))
        tw.type("\b")
        return "hand: line to a click on the owner's line, nothing counted", came_of(ex), p
    b.case("click-owner-line", click_line)

    def click_panel():
        """Ruling 76: a click of the hands in an app's panel is the app's press (stage6/pointer.bin draws the
        button's digit at the pressed cell), one click counted and no packet, and the arrow drawn where point put
        it; the app keeps the keys."""
        tw.quiet()                           # the owner's Backspace of the case before
        w, c, p, ex = keys_case(tw, b"! pointer\r", "all")
        ex2, text = facts_of(tw)
        p += judge_facts(text, {"app": "pointer", "focus": "app"})
        col, row = APP[1] + 7, APP[0] + 5
        nn = tw.next_nn()
        ex3 = tw.ask(o_point(nn, col, row))
        p += judge_answer(ex3, "point", nn, b"hand: point %02x %03x %03x" % (nn, col, row))
        o0 = obs_pointer(tw)
        nn = tw.next_nn()
        ex4 = tw.ask(o_click(nn))
        p += judge_answer(ex4, "click", nn, b"hand: click %02x" % nn)
        o1 = obs_pointer(tw)
        p += judge_counts(o0, o1, 1) + judge_pointer_words(o1, col, row, o0["packets"])
        NUMBERS["click_panel_obs"] = {"before": o0, "after": o1}
        ex5, p5, screen = look_now(tw)
        p += p5 + judge_panel_press(screen, col, row)
        p += judge_arrow(shot_cell_rows(tw, "panel", col, row), col, row)
        return ("hand: click NN in the point app's panel: its 1 at the cell, the app with the keys, one click and no "
                "packet, the arrow there"), came_of(ex4), p
    b.case("click-panel", click_panel)

    def strip_clicks():
        """Ruling 76: once the owner's mouse has spoken (the strip's third field is shown only while packets is
        above zero, GLASS.md), a click of the hands puts one more on the strip's cl and none on its pk."""
        tw.mouse(4, 2)
        tw.quiet()
        col, row = APP[1] + 9, APP[0] + 6
        nn = tw.next_nn()
        ex = tw.ask(o_point(nn, col, row))
        p = judge_answer(ex, "point", nn, b"hand: point %02x %03x %03x" % (nn, col, row))
        g0 = tw.shot("strip-before")
        o0 = obs_pointer(tw)
        nn = tw.next_nn()
        ex2 = tw.ask(o_click(nn))
        p += judge_answer(ex2, "click", nn, b"hand: click %02x" % nn)
        o1 = obs_pointer(tw)
        after_answer(ex2)                    # ruling 67: the strip is painted once a frame
        g1 = tw.shot("strip-after")
        p += judge_counts(o0, o1, 1) + judge_strip_clicks(strip_pk_cl(g0), strip_pk_cl(g1), 1)
        ex3, p3, screen = look_now(tw)
        p += p3 + judge_panel_press(screen, col, row)
        return "after a packet of the owner's: the strip's cl one more and its pk the same for a click of the hands", \
            "the strip %r, then %r" % (strip_pk_cl(g0), strip_pk_cl(g1)), p
    b.case("strip-clicks", strip_clicks)

    def busy_human():
        """Ruling 75: point and click within 5 s of a human byte, a mouse move and then a key (to the point app,
        which has the keys and ignores it): hand: busy, and nothing moved or counted."""
        p, came = [], []
        for by in ("mouse", "key"):
            tw.quiet()
            if by == "mouse":
                tw.mouse(3, -2)
            else:
                tw.type("x")
            time.sleep(0.3)                  # the packet or the key is in before the words are read
            o0 = obs_pointer(tw)
            for order in ("point", "click"):
                nn = tw.next_nn()
                ex = tw.ask(o_point(nn, 5, 60) if order == "point" else o_click(nn))
                came.append(came_of(ex))
                if time.time() - tw.last_human > BUSY_S - 0.5:
                    p.append("%s after the %s: sent %.1f s after the owner's byte, too late to tell" % (
                        order, by, time.time() - tw.last_human))
                p += ["%s after the %s: %s" % (order, by, x) for x in judge_answer(ex, order, nn, b"hand: busy")]
            p += ["after the %s: %s" % (by, x) for x in judge_untouched(o0, obs_pointer(tw))]
        tw.quiet()
        return "hand: busy to point and click within 5 s of a mouse move and of a key; nothing moved or counted", \
            "; ".join(came[:2]), p
    b.case("busy-human", busy_human)

    def busy_sitting():
        """Ruling 75: point and click in a sitting: hand: busy, and nothing moved or counted (a click there would
        be the trial's press). Last on its boot."""
        w, c, p, ex = keys_case(tw, b"\x1b", "all")        # the point app closed
        pos = tw.mark()
        tw.typed("! trial\n", pos)
        time.sleep(1.0)
        mode = grid_text(tw.shot("sitting6"), 1)[:18]
        if not mode.startswith(b"trial"):
            p.append("no sitting began (the strip's mode field %r)" % mode.decode())
        tw.quiet()
        o0 = obs_pointer(tw)
        came = []
        for order in ("point", "click"):
            nn = tw.next_nn()
            ex = tw.ask(o_point(nn, 10, 10) if order == "point" else o_click(nn))
            came.append(came_of(ex))
            p += ["%s in a sitting: %s" % (order, x) for x in judge_answer(ex, order, nn, b"hand: busy")]
        p += judge_untouched(o0, obs_pointer(tw))
        tw.type("\x1b")
        tw.quiet()
        return "hand: busy to point and click in a sitting; nothing moved or counted", "; ".join(came), p
    b.case("busy-sitting", busy_sitting)


def grid_text_row(screen, r):
    return screen["grid"][r]

# ============================================================== the boots =====


def boots(seed):
    """(name, notes, home entries, handoff variant, the cases)."""
    home = [("calculator", open(ECHO_APP, "rb").read()), ("tworows", open(TWOROWS, "rb").read())]
    live = ("part-i8042", open(LIVE_PART, "rb").read())
    gen = BASE_NOTES + GENERIC
    out = [
        ("orders", gen, home, "valid", boot_orders),
        ("restart", gen + ON_THEN_OFF, home, "valid", boot_restart),
        ("molt-57-58", gen, home, "valid", lambda b: boot_empty_molt(b, (57, 58))),
        ("molt-487", gen, home, "valid", lambda b: boot_empty_molt(b, (HANDS_MAX,))),
        ("key-empty", gen, home, "valid", lambda b: boot_empty_key(b, (57, 58, HANDS_MAX))),
        ("scroll", gen, home, "valid", boot_scroll),
        ("app", gen, home, "valid", boot_app),
        ("generic", gen, home, "valid", lambda b: boot_kinds(b, "generic")),
        ("shadow", BASE_NOTES + ["molt i8042 shadow %s 3 1000 5000" % LIVE_SHA16], home + [live], "valid",
         lambda b: boot_kinds(b, "shadow")),
        ("live", BASE_NOTES + i8042_history(), home + [live], "valid", lambda b: boot_kinds(b, "live")),
        ("no-handoff", gen + OFF_THEN_ON, home, "none", lambda b: boot_handoff(b, "none")),
        ("spoilt-handoff", gen + TRIAL2_OPEN, home, "badcrc", lambda b: boot_handoff(b, "badcrc")),
        ("held-handoff", gen, home, "held", lambda b: boot_handoff(b, "held")),
        ("sitting", gen, home, "valid", boot_sitting),
    ]
    if seed >= 6:
        out.append(("seed6", gen, home + [("pointer", open(POINTER_APP, "rb").read())], "valid", boot_seed6))
    return out


def handoff_for(variant, sha8):
    if variant == "none":
        return None, False
    if variant == "held":
        return handoff_bytes(0, 0, 0, 0, 1, 1, sha8), True
    hb = handoff_bytes(ESP_FIRST, ESP_SECTORS, 0, 0, 1, 1, sha8)
    if variant == "badcrc":
        hb = hb[:60] + bytes([hb[60] ^ 0xFF]) + hb[61:]
    return hb, True


def run_boot(spec, ctx):
    """One boot, whatever happens in it: an error outside its cases is that boot's failure (ruling 59)."""
    t0 = time.time()
    try:
        return run_boot_inner(spec, ctx)
    except Exception as exc:   # noqa: BLE001
        b = Boot(spec[0], None, ctx)
        b.results.append(("boot", False, "the boot to run", "an error: %s: %s" % (type(exc).__name__, exc), ["error"]))
        return b, time.time() - t0


def run_boot_inner(spec, ctx):
    name, notes, entries, variant, fn = spec
    work = os.path.join(OUT, "twin", name)
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work)
    t0 = time.time()
    disk = os.path.join(work, "disk.img")
    esp = ctx["esp"][variant]
    build_disk(disk, esp, notes, entries)
    b = Boot(name, None, dict(ctx, planted=notes))
    try:
        tw = Twin(name, disk, work)
    except RuntimeError as exc:
        b.results.append(("boot", False, "QEMU and its serial socket", str(exc), ["no boot"]))
        return b, time.time() - t0
    b.tw = tw
    m, _ = tw.wait_rx(READY, 0, BOOT_S)
    standin = re.findall(rb"standin: [^\r\n]*", tw.since(0))
    if not m:
        b.results.append(("boot", False, "the ready line", "none in %d s; %r" % (BOOT_S, standin[-2:]), ["no ready"]))
        tw.stop()
        return b, time.time() - t0
    want_st = b"standin: no handoff" if variant == "none" else b"standin: handoff installed"
    b.results.append(("boot", want_st in standin and b"standin: start SEED.EFI" in standin,
                      "%s, then the seed's ready line" % want_st.decode(), "; ".join(x.decode() for x in standin), []))
    try:
        fn(b)
    except Exception as exc:   # noqa: BLE001  - ruling 59: the cases run so far are kept
        b.results.append(("cases", False, "the boot's cases to run", "an error: %s: %s" % (type(exc).__name__, exc),
                          ["error"]))
    finally:
        tw.stop()
    try:
        notes_now = disk_notes(disk)
    except Exception as exc:   # noqa: BLE001
        notes_now = []
        b.results.append(("notes", False, "a notebook on the disk", str(exc), ["no notebook"]))
    for cname, judge in b.deferred:
        try:
            waited, came, problems = judge(notes_now)
        except Exception as exc:   # noqa: BLE001
            waited, came, problems = "the notes", "an error: %s" % exc, ["error"]
        b.results.append((cname, not problems, waited, came, problems))
    if os.path.exists(tw.log):
        shutil.copyfile(tw.log, os.path.join(work, "serial.log"))
    return b, time.time() - t0


def twin_part(seed, efi, jobs, only):
    os.makedirs(os.path.join(OUT, "twin"), exist_ok=True)
    data = open(efi, "rb").read()
    sha = hashlib.sha256(data).digest()
    say("the seed under test: %s, %d bytes, sha256 %s%s" % (os.path.relpath(efi, REPO), len(data), sha.hex(),
                                                              " (seed 4)" if sha.hex() == SEED4_SHA else ""))
    if hashlib.sha256(open(LIVE_PART, "rb").read()).hexdigest()[:16] != LIVE_SHA16:
        result("the live part is dd052b56e8cee593", False, "its sha256", "another", [])
        return
    ctx = {"seed": seed, "sha16": sha[:8].hex(), "esp": {}}
    for variant in ("valid", "none", "badcrc", "held"):
        hb, install = handoff_for(variant, sha[:8])
        st = os.path.join(OUT, "twin", "standin-%s.efi" % variant)
        standin_copy(st, hb, install)
        esp = os.path.join(OUT, "twin", "esp-%s.img" % variant)
        build_esp(esp, efi, st)
        ctx["esp"][variant] = esp
    specs = [s for s in boots(seed) if not only or s[0] in only]
    t0 = time.time()
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=jobs)
    futs = {pool.submit(run_boot, s, ctx): s[0] for s in specs}
    done = {}
    try:
        for f in concurrent.futures.as_completed(futs):
            try:
                b, secs = f.result()
            except Exception as exc:   # noqa: BLE001  - ruling 59: that boot's failure, the others go on
                b, secs = Boot(futs[f], None, ctx), 0.0
                b.results.append(("boot", False, "the boot to run", "an error: %s" % exc, ["error"]))
            done[futs[f]] = (b, secs)
            say("--- boot %s: %.0f s" % (futs[f], secs))
    finally:
        pool.shutdown(wait=False, cancel_futures=True)     # ruling 58: queued boots are dropped
    for s in specs:
        b, secs = done[s[0]]
        for name, ok, waited, came, problems in b.results:
            result("%s/%s" % (s[0], name), ok, waited, came, problems)
    say("the twin part: %d boots, %.0f s, at most %d beside each other" % (len(specs), time.time() - t0, jobs))
    with open(os.path.join(OUT, "numbers.txt"), "w") as fh:
        for k in sorted(NUMBERS):
            fh.write("%s %r\n" % (k, NUMBERS[k]))

# ============================================================== offline =======


def held_against_hands_py():
    """THE place where this checker's codec and stage9/hands.py's are held against each other, on many inputs:
    one mistake in either shows here, and cannot pass on both sides."""
    p = []
    for n, data in ((0, b"a"), (1, b"2+3="), (0x2a, b"! calculator\r"), (0xff, b"\x1b"), (3, b"\x08\t" * 12)):
        if o_keys(n, data) != hands.keys(n, data):
            p.append("keys %02x" % n)
    for word, fn in ((b"look", hands.look), (b"facts", hands.facts), (b"seed end", hands.seed_end),
                     (b"seed try", hands.seed_try)):
        if o_word(word) != fn():
            p.append(word.decode())
    sha = hashlib.sha256(b"seed five").hexdigest()
    if o_begin(73728, sha.encode()) != hands.seed_begin(73728, sha) or o_keep(3) != hands.seed_keep(3):
        p.append("seed begin or keep")
    for i, fill in ((0, 0), (0x8f, 0x5a), (2046, 0xff)):
        if o_put(i, bytes([fill]) * 512) != hands.seed_put(i, bytes([fill]) * 512):
            p.append("seed put %d" % i)
    if o_point(7, 75, 40) != hands.point(7, 75, 40) or o_click(8) != hands.click(8):
        p.append("point or click")
    for t in (b"hand: ?", b"seed: kept a 00000004", b"look: row 000 x", b"facts: seed 5"):
        if sealed(t) != hands.seal(t) or opened(sealed(t)) != hands.unseal(sealed(t)):
            p.append("seal %r" % t)
        for pre in (b"", b"2+3=", b"hand: keys", b"look: hand: "):
            if answer_in(pre + sealed(t)) != hands.find_answer(pre + sealed(t)):
                p.append("finding %r after %r" % (t, pre))
    for cells in (b"prompt   q 000   ", b"a\\b\x01\xb0   ", b" " * 12, b"\x7f~ "):
        if esc_row(cells) != hands.escape(cells):
            p.append("escape %r" % cells)
    if esc_name(b"my calc") != hands.name_field(b"my calc") or esc_name(None) != hands.name_field(None):
        p.append("the app's name")
    for args in ((1, 0, 0), (2, 0, 1, 1, 73728, bytes(range(32))), (7, 1, 2, 2, 74240, bytes(32))):
        if record_bytes(*args) != hands.pack_record(*args):
            p.append("record %r" % (args[:3],))
    for args in ((69632, 131072, 1, 1, 3, 4, b"12345678"), (0, 0, 0, 0, 5, 8, bytes(8))):
        if handoff_bytes(*args) != hands.pack_handoff(*args):
            p.append("handoff %r" % (args[:2],))
    text = hands.facts_text("5", "a", True, "718f54c91a341879", 2, "file", "trying", 120, 67, "prompt", None, True,
                            "none", False, "yes", 0x2a)
    if read_facts(text) is None:
        p.append("facts' form reads hands.py's facts line")
    if hands.HANDS_LINE_MAX != HANDS_MAX or hands.HAND_MAX != 1054 or hands.RECORD_AT != RECORD_AT:
        p.append("a number")
    return p


def against_document():
    """The checker's codec against HANDS.md's worked examples, read from the document itself."""
    text = open(DOC, encoding="utf-8").read()
    m = re.search(r"```examples\n(.*?)\n```", text, re.S)
    if not m:
        return ["HANDS.md has no examples block"]
    p = []
    for ln in m.group(1).split("\n"):
        f = [x.strip() for x in ln.split(" | ")]
        k = f[0]
        try:
            if k == "crc" and crc8(f[1].encode()) != f[2]:
                p.append(ln)
            elif k == "keys" and o_keys(int(f[1], 16), bytes.fromhex(f[2])).decode() != f[3]:
                p.append(ln)
            elif k in ("look", "facts", "end", "try"):
                word = {"look": b"look", "facts": b"facts", "end": b"seed end", "try": b"seed try"}[k]
                if o_word(word).decode() != f[1]:
                    p.append(ln)
            elif k == "begin" and o_begin(int(f[1], 16), f[2].encode()).decode() != f[3]:
                p.append(ln)
            elif k == "put":
                line = o_put(int(f[1], 16), bytes([int(f[2], 16)]) * 512)
                if (str(len(line)), line[-8:].decode()) != (f[3], f[4]):
                    p.append(ln)
            elif k == "keep" and o_keep(int(f[1], 16)).decode() != f[2]:
                p.append(ln)
            elif k == "point" and o_point(int(f[1], 16), int(f[2], 16), int(f[3], 16)).decode() != f[4]:
                p.append(ln)
            elif k == "click" and o_click(int(f[1], 16)).decode() != f[2]:
                p.append(ln)
            elif k == "answer" and (sealed(f[1].encode()).decode() != f[2] or opened(f[2].encode()) != f[1].encode()):
                p.append(ln)
            elif k == "row":
                t = b"look: row %s %s" % (f[1].encode(), esc_row(bytes.fromhex(f[2])))
                if sealed(t).decode("latin-1") != f[3]:
                    p.append(ln)
            elif k == "factsline" and (opened(f[1].encode()) is None or read_facts(opened(f[1].encode())) is None):
                p.append(ln)
            elif k == "record":
                names = {"file": 0, "a": 1, "b": 2, "c": 3}
                states = {"settled": 0, "try": 1, "trying": 2, "failed": 3}
                sha = bytes.fromhex(f[6]) if f[6] != "-" else bytes(32)
                r = record_bytes(int(f[1]), names[f[2]], states[f[3]], names.get(f[4], 0), int(f[5]), sha)
                if (r[:64].hex(), r[508:].hex()) != (f[7], f[8]):
                    p.append(ln)
            elif k == "handoff":
                names = {"file": 0, "a": 1, "b": 2, "c": 3}
                whys = {"good": 1, "record": 2, "check": 3, "try": 4, "tryfail": 5, "note": 6, "load": 7, "trying": 8,
                        "own": 9}
                h = handoff_bytes(int(f[1]), int(f[2]), names[f[3]], 1 if f[4] == "yes" else 0, int(f[5]), whys[f[6]],
                                  bytes.fromhex(f[7]))
                if h.hex() != f[8]:
                    p.append(ln)
        except (ValueError, KeyError, IndexError) as exc:
            p.append("%s (%s)" % (ln, exc))
    return p


def made_exchange(lines, parts=()):
    return {"answers": [answer_in(x) for x in lines if answer_in(x) is not None], "parts": list(parts), "waited_s": 1.0}


def made_screen():
    """A made screen and its look: the strip, a conversation with a prompt, an app's text, a block cursor."""
    grid = [bytearray(b" " * COLS) for _ in range(ROWS)]
    grid[0][:22] = b"up 000123 core 01 fr 0"
    grid[1][:18] = b"prompt".ljust(18)
    grid[3][:10] = b"S7: alive "
    grid[5][:6] = b"> 2+3="
    grid[5][61:64] = b"a\\b"
    grid[ROWS - 2][:10] = b"calculator"
    cells = [bytes(r) for r in grid]
    shot = [[c for c in r] for r in cells]
    shot[5][6] = 1
    texts = [b"look: screen 078 043 cursor 006 005 pointer - focus prompt app -"]
    texts += [b"look: row %03x %s" % (r, esc_row(cells[r])) for r in range(ROWS)]
    texts.append(b"look: end 043")
    return texts, shot


def offline():
    say("--- offline: the codec and the judges")
    p = held_against_hands_py()
    result("offline/held-against-hands.py", not p, "the checker's lines, seals, escapes, records and handoffs equal "
           "hands.py's", "; ".join(p) or "all equal", p)
    p = against_document()
    result("offline/codec-vs-HANDS.md-examples", not p, "every worked example of HANDS.md 10 made again by the "
           "checker's own codec", "; ".join(p[:2]) or "all equal", p)

    good, bad = [], []

    def g(name, problems):
        good.append((name, problems))

    def f(name, problems):
        bad.append((name, problems))
    # answers to one line
    fa = hands.facts_text("5", "file", False, "718f54c91a341879", 1, "file", "settled", 120, 67, "prompt", None, True,
                          "none", False, "none", None)
    want = {"seed": "5", "place": "file", "seq": "00000001", "line": "none", "health": "none", "last": "--"}
    ex = made_exchange([b"2+3=" + sealed(fa)])
    g("facts after an echo", judge_answer(ex, "facts", None, FACTS_RX) + judge_facts(ex["answers"][0], want))
    f("facts with a wrong check sum", judge_answer(made_exchange([fa + b" 00000000"]), "facts", None, FACTS_RX))
    f("facts with an upper-case check sum", judge_answer(made_exchange([fa + b" " + crc8(fa).upper().encode()]), "facts",
                                                         None, FACTS_RX))
    f("facts unsealed", judge_answer(made_exchange([fa]), "facts", None, FACTS_RX))
    f("facts with its fields out of order", judge_answer(made_exchange([sealed(fa.replace(b"hands on line none",
                                                                                          b"line none hands on"))]),
                                                         "facts", None, FACTS_RX))
    f("facts with a 7-digit seq", judge_answer(made_exchange([sealed(fa.replace(b"seq 00000001", b"seq 0000001"))]),
                                               "facts", None, FACTS_RX))
    f("facts with an upper-case sha", judge_answer(made_exchange([sealed(fa.replace(b"718f54c91a341879",
                                                                                    b"718F54C91A341879"))]),
                                                   "facts", None, FACTS_RX))
    f("facts naming seed 4 where seed 5 runs", judge_facts(sealed(fa.replace(b"seed 5", b"seed 4"))[:-9], want))
    f("facts with a seed name of 9 bytes", judge_answer(made_exchange([sealed(fa.replace(b"seed 5", b"seed 123456789"))]),
                                                        "facts", None, FACTS_RX))
    f("facts with human maybe", judge_answer(made_exchange([sealed(fa.replace(b"human no", b"human maybe"))]),
                                             "facts", None, FACTS_RX))
    f("facts with line hands where none is", judge_facts(fa.replace(b"line none", b"line hands"), want))
    f("facts with health no on a boot without a part", judge_facts(fa.replace(b"health none", b"health no"), want))
    f("facts with a missing field", judge_answer(made_exchange([sealed(fa.replace(b" human no", b""))]), "facts", None,
                                                 FACTS_RX))
    f("a keys answer to a facts line", judge_answer(made_exchange([sealed(b"hand: keys 01 04 all")]), "facts", None, FACTS_RX))
    f("PARTS.md's order: ? to a hand line", judge_answer(made_exchange([], [b"order: ?"]), "facts", None, FACTS_RX))
    f("no answer at all", judge_answer(made_exchange([]), "facts", None, FACTS_RX))
    f("two answers to one line", judge_answer(made_exchange([sealed(fa), sealed(fa)]), "facts", None, FACTS_RX))
    # keys
    k = b"hand: keys 05 04 all"
    g("keys all", judge_answer(made_exchange([sealed(k)]), "keys", 5, k))
    f("keys with another NN", judge_answer(made_exchange([sealed(b"hand: keys 06 04 all")]), "keys", 5, k))
    f("keys with TT wrong", judge_answer(made_exchange([sealed(b"hand: keys 05 03 all")]), "keys", 5, k))
    f("keys owner where all is due", judge_answer(made_exchange([sealed(b"hand: keys 05 04 owner")]), "keys", 5, k))
    f("keys with a word no order has", judge_answer(made_exchange([sealed(b"hand: keys 05 04 some")]), "keys", 5, k))
    f("keys answered hand: line where busy is due (precedence)",
      judge_answer(made_exchange([sealed(b"hand: line")]), "keys", 5, b"hand: busy"))
    f("keys answered busy where off is due (precedence)",
      judge_answer(made_exchange([sealed(b"hand: busy")]), "keys", 5, b"hand: off"))
    f("a broken line answered off where ? is due (precedence)",
      judge_answer(made_exchange([sealed(b"hand: off")]), "facts", None, b"hand: ?"))
    f("seed: none where hand: busy is due (precedence)",
      judge_answer(made_exchange([sealed(b"seed: none")]), "seed begin", None, b"hand: busy"))
    f("seed: order where seed: none is due (no handoff)",
      judge_answer(made_exchange([sealed(b"seed: order")]), "seed end", None, b"seed: none"))
    f("seed: order where hand: line is due (try on the owner's line)",
      judge_answer(made_exchange([sealed(b"seed: order")]), "seed try", None, b"hand: line"))
    f("a 1,055-byte line acted on", judge_answer(made_exchange([sealed(b"seed: order")]), "seed put", None, b"hand: ?"))
    f("a point answer with another cell", judge_answer(made_exchange([sealed(b"hand: point 07 04b 029")]), "point", 7,
                                                       b"hand: point 07 04b 028"))
    # look
    texts, shot = made_screen()
    p1, screen = judge_look(texts)
    g("a made look, cell by cell its screen", p1 + judge_look_vs_shot(screen, shot))
    f("a look with a row missing", judge_look(texts[:10] + texts[11:])[0])
    f("a look with two rows swapped", judge_look(texts[:5] + [texts[6], texts[5]] + texts[7:])[0])
    f("a look whose end counts wrong", judge_look(texts[:-1] + [b"look: end 042"])[0])
    f("a look row keeping its trailing space", judge_look(texts[:6] + [texts[6] + b" "] + texts[7:])[0])
    f("a look row with a raw byte above 0x7e", judge_look(texts[:6] + [b"look: row 005 > 2+3=\xb0"] + texts[7:])[0])
    f("a look row with an upper-case escape", judge_look(texts[:6] + [b"look: row 005 a\\5Cb"] + texts[7:])[0])
    f("a look row sending a printable escaped", judge_look(texts[:6] + [b"look: row 005 \\41"] + texts[7:])[0])
    f("a look of the wrong size", judge_look([texts[0].replace(b"078 043", b"078 044")] + texts[1:])[0])
    f("a look with the app's name unescaped", judge_look([texts[0].replace(b"app -", b"app my calc")] + texts[1:])[0])
    bad_grid = [list(r) for r in shot]
    bad_grid[5][3] = ord("9")
    f("a look one cell away from the screen", judge_look_vs_shot(screen, bad_grid))
    no_block = [list(r) for r in shot]
    no_block[5][6] = 0x20
    f("a look naming a cursor the screen does not show", judge_look_vs_shot(screen, no_block))
    t2 = texts[:6] + [b"look: row 005 > 2+3=\\01"] + texts[7:]
    f("a look sending the block cursor as a cell", judge_look_vs_shot(judge_look(t2)[1], shot))
    # the two rows (rulings 37 (b) and 51): the panel's first and last, tworows' count in both
    g("the panel's first and last rows at the same count", judge_two_rows(two_rows_screen(0x1234, 0x1234)))
    f("one row of each", judge_two_rows(two_rows_screen(0x1234, 0x1235)))
    first, last = send_time_counts(RUN_LOOK, 0x1234)
    f("51: a look read row by row at send time, run 1's times (%.2f s, %.0f steps a second): counts %x "
      "and %x" % (RUN_LOOK["delta"], RUN_LOOK["rate"], first, last), judge_two_rows(two_rows_screen(first, last)))
    f("51: the old rows (panel rows 1 and 2, A and B) read as the new judge reads", judge_two_rows(
        {"grid": [b" " * COLS] * APP[0] + [b" " * (APP[1] + 1) + b"A" * 24 + b" " * (COLS - APP[1] - 25)] * 2
         + [b" " * COLS] * (ROWS - APP[0] - 2)}))
    # the strip's word
    lit = [list(r) for r in shot]
    lit[1][:18] = list(b"claude prompt    ")[:18] + [0x20] * (18 - len(b"claude prompt    "[:18]))
    g("the strip lit", judge_strip_word(lit, True, shot))
    f("the strip not lit after an order", judge_strip_word(shot, True, shot))
    f("the strip lit after facts", judge_strip_word(lit, False))
    wrong_mode = [list(r) for r in lit]
    wrong_mode[1][7:13] = list(b"asking")
    f("the strip lit with the wrong mode field", judge_strip_word(wrong_mode, True, shot))
    # recorded: seed 4's own bytes, from its red run (stage9/out/checkhands/twin/*/serial.log)
    f("recorded: seed 4 answering a facts line order: ?", judge_answer(made_exchange([], [b"order: ?"]), "facts", None,
                                                                       FACTS_RX))
    rec57 = b"\x08" * 57 + b"! molt undo\r\n"
    g("recorded: seed 4 emptying 57 bytes, 57 bytes of 0x08", judge_rub(rec57[:rec57.find(b"!")], 57))
    g("recorded: seed 4's order: count, unsealed", judge_parts(made_exchange([], [b"order: count 0 0 0"]),
                                                              rb"order: count \d+ \d+ \d+"))
    # PARTS.md's lines, the repeat, one answer, the five seconds
    f("a line of PARTS.md's answered sealed", judge_parts(made_exchange([sealed(b"hand: ?")], [b"order: ?"]), rb"order: \?"))
    f("a line of PARTS.md's unanswered", judge_parts(made_exchange([]), rb"order: \?"))
    g("the repeat byte for byte", judge_repeat(b"hand: keys 05 04 all", b"hand: keys 05 04 all"))
    f("the repeat acted on again", judge_repeat(b"hand: keys 05 04 all", b"hand: keys 05 02 all"))
    f("the repeat answered off", judge_repeat(b"hand: keys 05 04 all", b"hand: off"))
    g("one answer at the end", judge_once(1, False))
    f("an answer to each turn's piece", judge_once(5, False))
    f("an answer before the line's end", judge_once(1, True))
    g("human no 5.1 s after the key", judge_human_window(5.1))
    f("human no 2 s after the key", judge_human_window(2.0))
    f("human yes 9 s after the key", judge_human_window(9.0))
    # the strip's errors
    g("one more error for one refusal", judge_errors(3, 4, 1))
    f("no error counted for a refusal", judge_errors(3, 3, 1))
    f("two errors for one refusal", judge_errors(3, 5, 1))
    # notes
    notes = ["a note", "hands: typed 2+3=", "hands: off"]
    g("the hands' note with its prefix", judge_notes(notes, ["hands: typed 2+3="], ["2+3="]))
    f("the hands' note without its prefix", judge_notes(["2+3="], ["hands: typed 2+3="], ["2+3="]))
    f("a refused word journaled", judge_notes(notes, [], ["hands: off"]))
    f("a 488-byte hands' line journaled whole", judge_notes(["hands: typed " + "a" * 488], ["hands: typed " + "a" * 487]))
    # COM1
    g("57 bytes of 0x08", judge_rub(b"\x08" * 57, 57))
    f("56 bytes of 0x08 for 57", judge_rub(b"\x08" * 56, 57))
    f("0x08 with hands off", judge_rub(b"\x08" * 3, 3, silent=True))
    f("an echo with hands off", judge_silent(b"x quiet words\r\n", [b"quiet words"]))
    g("silence with hands off", judge_silent(b"order: done\r\n", [b"quiet words"]))
    # the emptying on the screen
    before = [[0x20] * COLS for _ in range(ROWS)]
    before[4][:2] = [ord(">"), 0x20]
    for i in range(58):
        k2 = 4 * CONV[3] - 2 * CONV[3] + 2 + i
        r, c = divmod(k2, CONV[3])
        before[CONV[0] + r][c] = ord("a")
    cur = 4 * CONV[3] - 2 * CONV[3] + 2 + 58
    r, c = divmod(cur, CONV[3])
    before[CONV[0] + r][c] = 1
    pcell = 2 * CONV[3] + 2
    after = [list(x) for x in before]
    for k2 in range(pcell, cur + 1):
        r, c = divmod(k2, CONV[3])
        after[CONV[0] + r][c] = 0x20
    r, c = divmod(pcell, CONV[3])
    after[CONV[0] + r][c] = ord("z")
    r, c = divmod(pcell + 1, CONV[3])
    after[CONV[0] + r][c] = 1
    g("58 bytes emptied, z at P, the cursor after it", judge_emptied(before, after, pcell, 58, ord("z")))
    half = [list(x) for x in after]
    r, c = divmod(pcell + 60, CONV[3])
    half[CONV[0] + r][c] = ord("a")
    f("a line past its first row left half emptied (seed 4's .rub)", judge_emptied(before, half, pcell, 58, ord("z")))
    scrolled_back = [list(x) for x in after]
    scrolled_back[CONV[0] + 10][5] = ord("q")
    f("a row below the prompt not blank", judge_emptied(before, scrolled_back, pcell, 58, ord("z")))
    # the app's steps
    g("ten steps while ten lines came, the app idle at 40 a second", judge_chain(10, 10, 40.0, 3.0, 0.2))
    f("the app stepping on as when idle while ten lines came", judge_chain(118, 10, 40.0, 3.0, 0.2))
    f("a twin too slow to tell", judge_chain(5, 10, 2.0, 3.0, 0.2))

    # ---- the gate's review, rulings 45 to 56: each judge the twin uses, fed what a right and a wrong seed give
    sha = "718f54c91a341879"

    def facts_line(**kw):
        a = dict(focus="prompt", app=None, hands_on=True, line="none", human=False, health="none", last=None)
        a.update(kw)
        return hands.facts_text("5", "file", False, sha, 1, "file", "settled", COLS, ROWS, a["focus"], a["app"],
                                a["hands_on"], a["line"], a["human"], a["health"], a["last"])
    # 45
    right = BASE_NOTES + GENERIC + ["hands: typed 2+3=", "hands: off", "quiet words", "hands: on"]
    g("45: boot orders' notes, 'hands: off' and 'hands: on' once each as the owner typed them (the old judge "
      "wanted them absent)", judge_note_counts(right, NOTES_ORDERS, ORDERS_ABSENT))
    f("45: the hands' refused '! hands off' journaled as well", judge_note_counts(
        right[:-3] + ["hands: off"] + right[-3:], NOTES_ORDERS, ORDERS_ABSENT))
    f("45: the hands' line journaled at the owner's Enter", judge_note_counts(
        right + ["hands: typed ! hands off"], NOTES_ORDERS, ORDERS_ABSENT))
    # 46
    rc = RUN_CHAIN
    g("46: the chain, run 1's numbers (%d steps, %.0f a second)" % (rc["steps"], rc["rate"]),
      judge_chain(rc["steps"], CHAIN, rc["rate"], rc["t_chain"], rc["t_reads"]))
    f("46: a seed without the 20 ms, run 1's numbers: %.0f steps" % chain_without(rc, "20"),
      judge_chain(chain_without(rc, "20"), CHAIN, rc["rate"], rc["t_chain"], rc["t_reads"]))
    f("46: a seed without the 100 ms, run 1's numbers: %.0f steps" % chain_without(rc, "100"),
      judge_chain(chain_without(rc, "100"), CHAIN, rc["rate"], rc["t_chain"], rc["t_reads"]))
    g("69: the limit three steps a line and the reads' time (%.0f): a right seed's %d steps pass"
      % (3 * CHAIN + rc["rate"] * rc["t_reads"], rc["steps"]),
      judge_chain(rc["steps"], CHAIN, rc["rate"], rc["t_chain"], rc["t_reads"]))
    f("69: three steps a line and one more fail", judge_chain(3 * CHAIN + 1, CHAIN, rc["rate"], rc["t_chain"], 0.0))
    # 47
    g("47: a right seed busy until 5.6 s after the key is waited out (the old 5.2 s was not)", judge_quiet(5.6))
    g("47: run 1's human no at %.2f s is waited out" % RUN_HUMAN_NO_S, judge_quiet(RUN_HUMAN_NO_S))
    f("47: human yes 6.2 s after the key, past the gate's wait (the old judge let 6.5 s through)",
      judge_human_window(6.2))
    # 48
    g("48: 'hands: on' then 'hands: off' planted: facts hands off", judge_facts(
        facts_line(hands_on=False), {"hands": hands_at_start(ON_THEN_OFF)}))
    f("48: a seed that reads the first of the two notes: hands on after 'on' then 'off'", judge_facts(
        facts_line(hands_on=True), {"hands": hands_at_start(ON_THEN_OFF)}))
    f("48: a seed that reads the first of the two notes: hands off after 'off' then 'on'", judge_facts(
        facts_line(hands_on=False), {"hands": hands_at_start(OFF_THEN_ON)}))
    # 49
    f("49: the owner's Enter taking the hands' '! hands off' as the word", judge_facts(
        facts_line(hands_on=False), {"hands": "on", "line": "none"}))
    f("49: the owner's Enter leaving the hands' line in place", judge_facts(
        facts_line(line="hands"), {"hands": "on", "line": "none"}))
    f("49: the hands' Enter on an empty line taken while trial two is in progress", judge_answer(
        made_exchange([sealed(b"hand: keys 05 01 all")]), "keys", 5, b"hand: keys 05 01 refused"))
    # 50
    ready = b"S7: keyboard ready\r\nS8: part loaded\r\n"
    g("50: health no before S8: healthy", judge_health_order(ready, "no"))
    g("50: health yes after S8: healthy", judge_health_order(ready + b"S8: healthy\r\n", "yes"))
    f("50: health yes before S8: healthy (the old case let it through)", judge_health_order(ready, "yes"))
    f("50: health no after S8: healthy", judge_health_order(ready + b"S8: healthy\r\n", "no"))
    f("68: health none before S8: healthy on a boot with a part", judge_health_order(ready, "none"))
    f("68: health none after S8: healthy on a boot with a part", judge_health_order(ready + b"S8: healthy\r\n", "none"))
    # 52 and 70
    for label, rm, judge in (("item 4b's seed", RUN_MID_SEND, g),
                             ("a test build without the turn's byte limit", RUN_MID_SEND_NOLIMIT, f)):
        judge("70: %s, a real run: the key at %.2f s, echoed at %.3f s, the send of %d bytes 64 KiB at a time ended at "
              "%.3f s" % (label, rm["t_key"], rm["t_echo"], rm["bytes"], rm["t_end"]),
              judge_mid_send(rm["t_echo"], rm["t_end"]))
    f("52: the key never echoed", judge_mid_send(None, RUN_MID_SEND["t_end"]))
    # 53
    f("53: '? q' Enter 'ab' stopped after the question", judge_answer(
        made_exchange([sealed(b"hand: keys 05 04 all")]), "keys", 5, b"hand: keys 05 06 all"))
    panel = [bytearray(b" " * COLS) for _ in range(ROWS)]
    panel[APP[0] + 1][APP[1] + 1] = ord("7")
    app_on = {"grid": [bytes(r) for r in panel], "focus": "app", "app": b"calculator"}
    g("53: the 7 in the calculator's panel", judge_app_key(app_on, ord("7")))
    f("53: the 7 left on the prompt line, the panel's dash", judge_app_key(
        dict(app_on, grid=[bytes(r).replace(b"7", b"-") for r in panel]), ord("7")))
    f("53: the calculator not started by the hands' Enter", judge_app_key(dict(app_on, focus="prompt", app=None),
                                                                          ord("7")))
    # 54
    lit_look = {"grid": [b"up 000123".ljust(COLS), b"claude prompt".ljust(COLS)] + [b" " * COLS] * (ROWS - 2)}
    dark_look = {"grid": [b"up 000123".ljust(COLS), b"prompt".ljust(COLS)] + [b" " * COLS] * (ROWS - 2)}
    g("54: a look right after keys' answer with 'claude ' at row 1", judge_strip_in_look(lit_look, True))
    g("54: a look after a refusal, dark", judge_strip_in_look(dark_look, False))
    f("54: keys answered, the strip dark in the look", judge_strip_in_look(dark_look, True))
    f("54: a refusal lighting the strip", judge_strip_in_look(lit_look, False))
    # 55
    one = b"S7: obs\r\n" + b"".join(sealed(facts_line()) + b"\r\n" for _ in range(CHAIN))
    g("55: ten sealed answers to the chain's ten lines", judge_count(sealed_count(one), CHAIN))
    f("55: eleven sealed answers to ten lines (each exchange still saw one)",
      judge_count(sealed_count(one + sealed(facts_line()) + b"\r\n"), CHAIN))
    # 56
    g("56: after the click, app calculator with the focus", judge_facts(facts_line(focus="app", app=b"calculator"),
                                                                       CLICK_WANT))
    f("56: after the click, app calculator but the focus at the prompt (pressed twice)", judge_facts(
        facts_line(focus="prompt", app=b"calculator"), CLICK_WANT))
    # 57, 58, 60: the run's own ends
    line, code = verdict([True] * 5, True)
    g("57: a run with --only, every case ok, says PARTIAL and ends with 1",
      [] if code == 1 and line.startswith("PARTIAL") else ["%s, exit %d" % (line, code)])
    proc = spawn(["sh", "-c", "sleep 60 & sleep 60"])
    time.sleep(0.2)
    end_group(proc)
    time.sleep(0.2)
    alive = subprocess.run(["pgrep", "-g", str(proc.pid)], capture_output=True).stdout.strip()
    g("58: a child started as QEMU is, with a child of its own, ends with its process group",
      ["pids %r still in the group" % alive] if alive else [])
    half = os.path.join(OUT, "half.ppm")
    with open(half, "wb") as fh:
        fh.write(b"P6\n4 2\n255\n" + bytes(12))
    f("60: a picture half written is not whole", [] if ppm_whole(half) else ["not whole"])
    with open(half, "ab") as fh:
        fh.write(bytes(12))
    g("60: the same picture written whole", [] if ppm_whole(half) else ["not whole"])
    # 66: no line holds the machine, a right seed's run and item 4's (item 3's reader), both real
    for label, run, judge in (("item 4b's seed", RUN_NO_HOLD, g), ("item 4's seed, item 3's reader", RUN_NO_HOLD_ITEM4, f)):
        judge("66: %s, a real run: the key echoed %s s after its press, molt_overflows %s" % (
            label, run["t_echo"], run["overflows"]),
            judge_no_hold(0.0, run["t_echo"], run["overflows"], [b"hand: ?"]))
    f("66: the key echoed in time but the packet ring overflowed", judge_no_hold(0.0, 0.05, 3, [b"hand: ?"]))
    f("66: the key never echoed", judge_no_hold(0.0, None, 0, [b"hand: ?"]))
    f("66: the line answered once a turn", judge_no_hold(0.0, 0.05, 0, [b"hand: ?"] * 4))
    # 67
    t = time.time()
    after_answer({"t_end": t})
    waited = time.time() - t
    g("67: a look that judges the strip's word comes %.2f s after the answer" % waited,
      [] if waited >= STRIP_AFTER_S else ["%.3f s" % waited])
    # 71
    for what in ("offline", "twin"):
        line, code = verdict([True] * 5, is_partial(what, None))
        g("71: %s alone, every case ok, says PARTIAL and ends with 1" % what,
          [] if code == 1 and line.startswith("PARTIAL") else ["%s, exit %d" % (line, code)])
    line, code = verdict([True] * 5, is_partial("all", None))
    g("71: all, every case ok, says PASS", [] if code == 0 and line.startswith("PASS") else ["%s" % line])
    g("71: SIGINT while say()'s lock is held, as inside a print: the checker ends with 130", ctrl_c_in_print())

    # ---- the last check before the freeze, rulings 75 to 78. No seed 6 exists: each of its cases' judges is fed
    # what a right seed 6 answers and what a wrong one does, as stage8.asm's mouse road would if it were reused
    # as it is (click_dispatch, the glass core's arrow after the first packet, the strip's third field).
    # 75: seed 6's refusals, each with its wrong answer
    nn = 9
    pt, ck = b"hand: point %02x 04b 028" % nn, b"hand: click %02x" % nn
    for case, order, right, wrong, why in (
            ("off-click-point", "click", b"hand: off", b"hand: ?", "the click's own no-pointer refusal taken before off"),
            ("off-click-point", "click", b"hand: off", b"hand: busy", "busy taken before off, within the owner's 5 s"),
            ("off-click-point", "point", b"hand: off", pt, "point acted on with hands off"),
            ("busy-sitting", "point", b"hand: busy", pt, "point acted on in a sitting"),
            ("busy-sitting", "click", b"hand: busy", ck, "click acted on in a sitting (the trial's press)"),
            ("busy-human", "point", b"hand: busy", pt, "point acted on 0.3 s after the owner's mouse move"),
            ("busy-human", "click", b"hand: busy", ck, "click acted on 0.3 s after the owner's key")):
        g("75: seed6/%s, %s answered %s" % (case, order, right.decode()),
          judge_answer(made_exchange([sealed(right)]), order, nn, right))
        f("75: seed6/%s, %s: %s (%s)" % (case, order, wrong.decode(), why),
          judge_answer(made_exchange([sealed(wrong)]), order, nn, right))
    words = {"ptr_x": 75 * CELL + 3, "ptr_y": 40 * CELL + 9, "ptr_cell": 40 << 16 | 75, "packets": 0, "clicks": 2,
             "hits": 1}
    g("75: a refused order, nothing moved or counted", judge_untouched(words, dict(words)))
    f("75: a refused click counted all the same", judge_untouched(words, dict(words, clicks=3)))
    f("75: a refused point that moved the pointer", judge_untouched(words, dict(words, ptr_cell=60 << 16 | 5)))
    f("75: a refused click in a sitting that reached the trial as a hit", judge_untouched(words, dict(words, hits=2)))
    # 76: point's words and arrow, the click's count, the app's press, the strip
    g("76: seed6/point, the words as a packet ending at 075 028 leaves them, no packet", judge_pointer_words(
        words, 75, 40, 0))
    f("76: seed6/point, ptr_cell set but ptr_x left in the old cell", judge_pointer_words(
        dict(words, ptr_x=60 * CELL), 75, 40, 0))
    f("76: seed6/point, a packet counted for it", judge_pointer_words(dict(words, packets=1), 75, 40, 0))
    g("76: seed6/click-choice, one click and no packet", judge_counts(words, dict(words, clicks=3, hits=2), 1))
    f("76: seed6/click-choice, the click not counted", judge_counts(words, dict(words, hits=2), 1))
    f("76: seed6/click-panel, the click made a packet (fed through the mouse ring)", judge_counts(
        words, dict(words, clicks=3, packets=1), 1))
    g("76: seed6/point, GLASS.md's arrow at the cell", judge_arrow(arrow_rows(), 75, 40))
    f("76: seed6/point, no arrow while packets is 0 (the glass core's rule of ring 6c kept as it is)", judge_arrow(
        [bytes(BG) * CELL] * CELL, 75, 40))
    f("76: seed6/click-panel, the app's 1 on the screen and no arrow over it", judge_arrow(
        [b"".join(bytes(FG if byte >> x & 1 else BG) * 2 for x in range(8)) for byte in load_font()[0x31 * 8:0x32 * 8]
         for _ in (0, 1)], APP[1] + 7, APP[0] + 5))
    pgrid = [bytearray(b" " * COLS) for _ in range(ROWS)]
    pgrid[APP[0]][APP[1]:APP[1] + 9] = b"point app"
    pressed = [bytearray(r) for r in pgrid]
    pressed[APP[0] + 5][APP[1] + 7] = ord("1")
    pscreen = {"grid": [bytes(r) for r in pressed], "focus": "app", "app": b"pointer"}
    g("76: seed6/click-panel, the point app's 1 at the pressed cell, the app with the keys", judge_panel_press(
        pscreen, APP[1] + 7, APP[0] + 5))
    f("76: seed6/click-panel, the press not delivered (a four-callback reading, or the click dropped)",
      judge_panel_press(dict(pscreen, grid=[bytes(r) for r in pgrid]), APP[1] + 7, APP[0] + 5))
    f("76: seed6/click-panel, the press a cell off (panel-relative counted from the screen)", judge_panel_press(
        pscreen, APP[1] + 8, APP[0] + 5))
    f("76: seed6/click-panel, the click moved the focus to the prompt", judge_panel_press(
        dict(pscreen, focus="prompt"), APP[1] + 7, APP[0] + 5))
    strip = [list(b"up 000123".ljust(85) + b".1 pt 03.0/16.1 pk 0027 cl 003".ljust(COLS - 85))] + \
        [[0x20] * COLS for _ in range(ROWS - 1)]
    g("76: the strip's third field read as GLASS.md's example prints it (pk 27, cl 3)",
      [] if strip_pk_cl(strip) == (27, 3) else ["read %r" % (strip_pk_cl(strip),)])
    g("76: seed6/strip-clicks, cl one more, pk the same", judge_strip_clicks((27, 3), (27, 4), 1))
    f("76: seed6/strip-clicks, cl the same", judge_strip_clicks((27, 3), (27, 3), 1))
    f("76: seed6/strip-clicks, pk one more too", judge_strip_clicks((27, 3), (28, 4), 1))
    f("76: seed6/strip-clicks, the field not shown", judge_strip_clicks(None, (27, 4), 1))
    # 77: the 500 ms with nobody at the keys, two real runs and a made one
    for label, run, judge in (("today's seed (item 4b's)", RUN_SLOW_APP, g),
                              ("a test build without the 500 ms, its waits ending at the owner's byte alone",
                               RUN_SLOW_APP_NO500, f)):
        judge("77: app/slow-bytes-app-steps, %s, a real run: %d steps in %.1f s of the trickle" % (
            label, run["steps"], run["window_s"]), judge_slow_app(run["steps"], run["window_s"], [b"hand: ?"]))
    f("77: a turn held 1 s, as ruling 79's sum, not 500 ms: one step in 1.5 s", judge_slow_app(1, 1.5, [b"hand: ?"]))
    f("77: steps enough, but the line answered once a turn", judge_slow_app(3, 1.5, [b"hand: ?"] * 3))
    # 78: hands.py from stage9/, whatever other folders hold
    found = {}
    for kind, code in (("new", HANDS_CHILD_NEW), ("old", HANDS_CHILD_OLD), ("old-pre", HANDS_CHILD_OLD_PRE)):
        found[kind] = hands_child(code)
    g("78: the checker loaded beside another folder's hands.py, first on sys.path and imported first: %s"
      % found["new"], judge_hands_found(found["new"]))
    f("78: the loader before ruling 78 with a hands.py in a folder it inserts ahead of stage9 (stage7's place): %s"
      % found["old"], judge_hands_found(found["old"]))
    f("78: the loader before ruling 78 with another hands.py imported first: %s" % found["old-pre"],
      judge_hands_found(found["old-pre"]))
    g("78: this run's hands is stage9's", judge_hands_found(hands.__file__))

    for name, problems in good:
        result("offline/good: " + name, not problems, "PASS", "; ".join(problems) or "PASS", problems)
    for name, problems in bad:
        result("offline/bad: " + name, bool(problems), "FAIL", "; ".join(problems[:1]) if problems else "PASS: the judge "
               "let it through", [] if problems else ["not caught"])
    say("offline: %d checks, %d failed" % (len(results), results.count(False)))

# ============================================================= the report =====

results = []
_lock = threading.Lock()


def say(line):
    with _lock:
        print(line, flush=True)


def result(name, ok, waited, came, problems):
    results.append(ok)
    if ok:
        say("case %s: ok" % name)
    else:
        extra = "; ".join(p for p in problems if p not in ("error",))[:400]
        say("case %s: FAIL - waited for %s; came %s%s" % (name, waited, came, ("; " + extra) if extra else ""))


def is_partial(what, only):
    """Rulings 57 and 71: a run of one part (offline or twin alone) or with --only is never a PASS."""
    return what != "all" or only is not None


def verdict(res, partial):
    """Rulings 57 and 71: the last line and the exit code. A partial run is never a PASS."""
    bad = res.count(False)
    if partial:
        return "PARTIAL (%d checks, %d failed; a run of one part or with --only is never a PASS)" % (len(res), bad), 1
    if res and not bad:
        return "PASS (%d checks)" % len(res), 0
    return "FAIL (%d of %d)" % (bad, len(res)), 1


def stopped(signum, _frame):
    """Rulings 58 and 71: Ctrl-C, SIGTERM or SIGHUP: every QEMU's process group ended, nothing more run. The
    line goes out by os.write, never through say()'s lock or print: the signal may come inside a print, whose
    lock the main thread then holds."""
    end_all()
    try:
        os.write(1, b"checkhands: stopped by signal %d; every QEMU ended\n" % signum)
    except OSError:
        pass
    os._exit(128 + signum)


STOP_CHILD = """
import os, signal, sys, threading
sys.path.insert(0, %r)
import checkhands
signal.signal(signal.SIGINT, checkhands.stopped)
threading.Timer(8, lambda: os._exit(99)).start()
with checkhands._lock:
    os.kill(os.getpid(), signal.SIGINT)
    for _ in range(1000):
        sum(range(1000))
os._exit(98)
"""


def ctrl_c_in_print():
    """Ruling 71's offline example: a child holds say()'s lock, as a print does, and gets SIGINT: it must end
    with 130 and its line. A handler that says its line through say() waits for the lock forever; the child's
    own timer then ends it with 99 after 8 s."""
    r = subprocess.run([sys.executable, "-c", STOP_CHILD % HERE], capture_output=True, timeout=30)
    if r.returncode == 130 and b"stopped by signal 2" in r.stdout:
        return []
    return ["the child ended with %d%s" % (r.returncode, " (hung on the lock)" if r.returncode == 99 else ""),
            (r.stdout + r.stderr).decode("latin-1")[-160:]]


# Ruling 78's offline children: a hands.py of another folder, stage9/out/checkhands/shadow78/hands.py, first on
# sys.path and imported first; each child prints the file its hands came from.
HANDS_CHILD_NEW = """
import sys
sys.path.insert(0, SHADOW)
import hands
assert hands.__file__.startswith(SHADOW)
sys.path.insert(0, HERE)
import checkhands
print(checkhands.hands.__file__)
"""
HANDS_CHILD_OLD = """
import os, sys
for sub in ("stage9", SHADOW, "stage6", "stage3", "broker"):       # the loader before ruling 78; stage7 holds one
    sys.path.insert(0, os.path.join(REPO, sub))
import hands
print(hands.__file__)
"""
HANDS_CHILD_OLD_PRE = """
import os, sys
sys.path.insert(0, SHADOW)
import hands
for sub in ("stage9", "stage7", "stage6", "stage3", "broker"):     # the loader before ruling 78, as it was
    sys.path.insert(0, os.path.join(REPO, sub))
import hands
print(hands.__file__)
"""


def hands_child(code):
    """Ruling 78: run one child with the shadow folder in place; the file its hands came from, or its error."""
    shadow = os.path.join(OUT, "shadow78")
    os.makedirs(shadow, exist_ok=True)
    with open(os.path.join(shadow, "hands.py"), "w") as fh:
        fh.write("# another folder's hands.py (checkhands.py, ruling 78's offline check)\nNOT_STAGE9 = True\n")
    head = "SHADOW, HERE, REPO = %r, %r, %r\n" % (shadow, HERE, REPO)
    r = subprocess.run([sys.executable, "-I", "-c", head + code], capture_output=True, text=True, timeout=60)
    out = r.stdout.strip().splitlines()
    return out[-1] if r.returncode == 0 and out else "an error: " + (r.stderr.strip().splitlines() or ["?"])[-1]


def main(argv):
    args = list(argv)
    what = args.pop(0) if args and args[0] in ("offline", "twin", "all") else "all"
    seed, efi, jobs, only = 5, DEFAULT_EFI, 8, None
    while args:
        a = args.pop(0)
        if a == "--seed" and args:
            seed = int(args.pop(0))
        elif a == "--efi" and args:
            efi = os.path.abspath(args.pop(0))
        elif a == "--jobs" and args:
            jobs = max(1, min(8, int(args.pop(0))))
        elif a == "--only" and args:
            only = set(args.pop(0).split(","))
        else:
            say(__doc__)
            return 2
    if seed not in (5, 6):
        say("--seed is 5 or 6: the seed the criterion expects")
        return 2
    if only is not None:
        names = {s[0] for s in boots(seed)}
        unknown = sorted(only - names)
        if unknown or not only:
            say("--only: no boot named %s; the boots are %s" % (", ".join(unknown) or "''", ", ".join(sorted(names))))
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
            twin_part(seed, efi, jobs, only)
    finally:
        end_all()
    say("checkhands: %.0f s in all" % (time.time() - t0))
    line, code = verdict(results, is_partial(what, only))
    say("checkhands: " + line)
    return code


if __name__ == "__main__":
    code = main(sys.argv[1:])
    sys.stdout.flush()
    os._exit(code)          # no worker thread of a finished or stopped run holds the exit (ruling 58)
