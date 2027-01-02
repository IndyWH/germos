#!/usr/bin/env python3
"""stage9/hands.py - ring 9b's small reference for stage9/HANDS.md. Standard library only.

Making and reading every line of the hands (the orders mlrig sends, the answers GermOS gives),
the disk record, the place headers, the chooser's handoff, and a model of the chooser's rules.
Kiln's helper is written apart from this on purpose; the twin's checkers may import it.

    python3 stage9/hands.py              its self-test: HANDS.md's worked examples, read out of
                                         the document and computed again; exit 0 or 1
    python3 stage9/hands.py --examples   prints the examples block, computed (how HANDS.md's was made)
"""

import hashlib
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(HERE, "HANDS.md")

SECTOR = 512
NOTE_MAX = 500                       # stage8.asm NOTE_MAX: a note's bytes
TYPED = b"hands: typed "             # the prefix of a note whose line the hands typed
HANDS_LINE_MAX = NOTE_MAX - len(TYPED)   # 487: the bytes a hands' line may hold
OLD_MAX = 40                         # PARTS.md: an old order line's bytes
HAND_MAX = 1054                      # the longest hand line, seed put, without its end
KEYS_MAX = 24
LINGER_MS, GAP_MS, BUSY_MS, SHOW_MS = 100, 20, 5000, 3000
KEEP_BY_MS = 300000                  # a try not kept this long after the ready line restarts
CLIENT_SEND_MS, CLIENT_NUDGE_S, CLIENT_GIVE_UP_S, CLIENT_TRIES = 50, 3, 90, 3
CLIENT_QUESTION_S, CLIENT_GROW_S = 150, 600   # ruling 39: the give-up after a question, after a grow

RESERVED = 8192                      # the boot partition's reserved sectors (mformat -R 8192)
PART_FIRST_HP, PART_SECTORS = 69632, 131072
RECORD_AT = (1024, 1032)             # the record's two copies, partition sectors
PLACE_AT = {1: 2048, 2: 4096, 3: 6144}   # each place's header sector; the seed follows it
PLACE_SECTORS = 2048
CAPACITY = (PLACE_SECTORS - 1) * SECTOR  # 1,048,064 bytes
WRITABLE = (RECORD_AT[0], RECORD_AT[1]) + tuple(range(2048, RESERVED))

NAMES = {0: "file", 1: "a", 2: "b", 3: "c"}
PLACE_OF = {v: k for k, v in NAMES.items()}
STATES = {0: "settled", 1: "try", 2: "trying", 3: "failed"}
STATE_OF = {v: k for k, v in STATES.items()}
WHY = {1: "good", 2: "record", 3: "check", 4: "try", 5: "tryfail", 6: "note", 7: "load", 8: "trying", 9: "own"}
WHY_OF = {v: k for k, v in WHY.items()}

GUID_TEXT = "a0e320c5-7fa1-4be7-924e-eb16e80d738d"       # the handoff's configuration-table GUID
GUID_BYTES = bytes.fromhex("c520e3a0a17fe74b924eeb16e80d738d")   # as EFI_GUID lies in memory

KEY_OK = set(range(0x20, 0x7F)) | {0x0D, 0x08, 0x09, 0x1B}
HEX = "0123456789abcdef"

# ------------------------------------------------------------------ check sums --


def crc(data):
    """The CRC-32 (zlib's, the UEFI specification's) of data, as 8 lowercase hex digits."""
    return "%08x" % (zlib.crc32(data) & 0xFFFFFFFF)


def seal(text):
    """A line's text with its check sum: text, one space, crc(text)."""
    return text + b" " + crc(text).encode()


def unseal(line):
    """The text before the check sum, or None when the last 9 bytes are not a space and the right
    8 lowercase hex digits."""
    if len(line) < 10 or line[-9:-8] != b" ":
        return None
    tail = line[-8:].decode("latin-1")
    if any(c not in HEX for c in tail) or crc(line[:-9]) != tail:
        return None
    return line[:-9]

# ---------------------------------------------------------------------- orders --

SEED5_PREFIXES = (b"germos keys ", b"germos look ", b"germos facts ", b"germos seed ")
SEED6_PREFIXES = SEED5_PREFIXES + (b"germos point ", b"germos click ")

ORDER_RX = {   # each order's text, before its check sum, matched whole
    "keys": rb"germos keys ([0-9a-f]{2}) ((?:[0-9a-f]{2}){1,24})",
    "look": rb"germos look",
    "facts": rb"germos facts",
    "seed begin": rb"germos seed begin ([0-9a-f]{8}) ([0-9a-f]{64})",
    "seed put": rb"germos seed put ([0-9a-f]{4}) ([0-9a-f]{1024})",
    "seed end": rb"germos seed end",
    "seed try": rb"germos seed try",
    "seed keep": rb"germos seed keep ([0-9a-f]{8})",
    "point": rb"germos point ([0-9a-f]{2}) ([0-9a-f]{3}) ([0-9a-f]{3})",
    "click": rb"germos click ([0-9a-f]{2})",
}
SEED6_ONLY = ("point", "click")
LINE_RX = {k: re.compile(v + rb" [0-9a-f]{8}") for k, v in ORDER_RX.items()}   # the whole line, for the helper


def keys(n, data):
    if not 0 <= n <= 255 or not 1 <= len(data) <= KEYS_MAX or any(b not in KEY_OK for b in data):
        raise ValueError("not a keys order")
    return seal(b"germos keys %02x %s" % (n, data.hex().encode()))


def look():
    return seal(b"germos look")


def facts():
    return seal(b"germos facts")


def seed_begin(length, sha):
    if not 1 <= length <= CAPACITY or not re.fullmatch("[0-9a-f]{64}", sha):
        raise ValueError("not a seed begin")
    return seal(b"germos seed begin %08x %s" % (length, sha.encode()))


def seed_put(i, sector):
    if not 0 <= i < PLACE_SECTORS - 1 or len(sector) != SECTOR:
        raise ValueError("not a seed put")
    return seal(b"germos seed put %04x %s" % (i, sector.hex().encode()))


def seed_end():
    return seal(b"germos seed end")


def seed_try():
    return seal(b"germos seed try")


def seed_keep(seq):
    return seal(b"germos seed keep %08x" % seq)


def point(n, col, row):
    return seal(b"germos point %02x %03x %03x" % (n, col, row))


def click(n):
    return seal(b"germos click %02x" % n)


def read_order(line, seed=5):
    """GermOS's reading of one line (its end not included): None for a line that is not a hand
    line (PARTS.md's rules hold for it), {"word": "?"} for a hand line that is not exact, else
    {"word": ..., fields}. cols and rows, when given, bound point's cell."""
    prefixes = SEED6_PREFIXES if seed >= 6 else SEED5_PREFIXES
    if not line.startswith(prefixes):
        return None
    text = unseal(line) if len(line) <= HAND_MAX else None
    if text is None:
        return {"word": "?"}
    for word, rx in ORDER_RX.items():
        if word in SEED6_ONLY and seed < 6:
            continue
        m = re.fullmatch(rx, text)
        if not m:
            continue
        g = [x.decode() for x in m.groups()]
        if word == "keys":
            data = bytes.fromhex(g[1])
            if any(b not in KEY_OK for b in data):
                return {"word": "?"}
            return {"word": word, "n": int(g[0], 16), "keys": data}
        if word == "seed begin":
            length = int(g[0], 16)
            return {"word": word, "length": length, "sha": g[1]}
        if word == "seed put":
            return {"word": word, "i": int(g[0], 16), "sector": bytes.fromhex(g[1])}
        if word == "seed keep":
            return {"word": word, "seq": int(g[0], 16)}
        if word == "point":
            return {"word": word, "n": int(g[0], 16), "col": int(g[1], 16), "row": int(g[2], 16)}
        if word == "click":
            return {"word": word, "n": int(g[0], 16)}
        return {"word": word}
    return {"word": "?"}

# --------------------------------------------------------------------- answers --

MARKERS = (b"hand: ", b"look: ", b"facts: ", b"seed: ")


def answer(text):
    """An answer line as it goes on the wire: the text, its check sum, CR LF."""
    return seal(text) + b"\r\n"


def find_answer(serial_line):
    """The answer in one serial line (CR LF taken off), which may begin with the echo of typed keys:
    from the first marker, left to right, at which the rest of the line has the right check sum.
    Returns the answer's text (check sum taken off), or None."""
    for i in range(len(serial_line)):
        if serial_line.startswith(MARKERS, i):
            text = unseal(serial_line[i:])
            if text is not None:
                return text
    return None


def keys_answer(n, taken, why):
    assert why in ("all", "owner", "full", "refused")
    return b"hand: keys %02x %02x %s" % (n, taken, why.encode())


def escape(cells):
    """A row's cells as look sends them: trailing spaces dropped; bytes 0x20 to 0x7E but the
    backslash as they are; every other byte, and the backslash, as a backslash and two lowercase
    hex digits."""
    cells = cells.rstrip(b" ")
    out = bytearray()
    for b in cells:
        if 0x20 <= b <= 0x7E and b != 0x5C:
            out.append(b)
        else:
            out += b"\\%02x" % b
    return bytes(out)


def unescape(text, cols):
    out = bytearray()
    i = 0
    while i < len(text):
        if text[i] == 0x5C:
            h = text[i + 1:i + 3].decode("latin-1")
            if len(h) != 2 or any(c not in HEX for c in h):
                raise ValueError("a bad escape")
            out.append(int(h, 16))
            i += 3
        else:
            out.append(text[i])
            i += 1
    if len(out) > cols:
        raise ValueError("a row longer than the screen")
    return bytes(out) + b" " * (cols - len(out))


def name_field(name):
    """An app's name in facts and look: '-' for none, else escaped as a row is, the space too."""
    if not name:
        return b"-"
    out = bytearray()
    for b in name:
        out += bytes([b]) if 0x21 <= b <= 0x7E and b != 0x5C else b"\\%02x" % b
    return bytes(out)


def cell(c):
    return b"-" if c is None else b"%03x %03x" % c


def look_lines(grid, cursor=None, pointer=None, focus="prompt", app=None):
    """The whole answer to germos look, as texts before their check sums: the screen line, one row
    line per row, the end line. grid: the rows' cells, top to bottom (bytes, all one length)."""
    rows, cols = len(grid), len(grid[0])
    out = [b"look: screen %03x %03x cursor %s pointer %s focus %s app %s"
           % (cols, rows, cell(cursor), cell(pointer), focus.encode(), name_field(app))]
    for r, cells in enumerate(grid):
        out.append(b"look: row %03x %s" % (r, escape(cells)))
    out.append(b"look: end %03x" % rows)
    return out


def read_look(texts):
    """The screen back from look's lines (check sums already taken off by find_answer)."""
    m = re.fullmatch(rb"look: screen ([0-9a-f]{3}) ([0-9a-f]{3}) cursor (-|[0-9a-f]{3} [0-9a-f]{3}) "
                     rb"pointer (-|[0-9a-f]{3} [0-9a-f]{3}) focus (prompt|app) app (\S+)", texts[0])
    if not m:
        raise ValueError("not a look's first line")
    cols, rows = int(m.group(1), 16), int(m.group(2), 16)
    grid = []
    for r in range(rows):
        p = b"look: row %03x " % r
        if not texts[1 + r].startswith(p):
            raise ValueError("row %d missing" % r)
        grid.append(unescape(texts[1 + r][len(p):], cols))
    if texts[1 + rows] != b"look: end %03x" % rows or len(texts) != rows + 2:
        raise ValueError("not look's end")
    return {"cols": cols, "rows": rows, "grid": grid, "focus": m.group(5).decode()}


def facts_text(name, place, try_, sha16, seq, good, state, cols, rows, focus, app, hands_on, line, human, health,
               last):
    """facts' answer. line: 'owner', 'hands' or 'none'; human: a human byte in the last 5,000 ms;
    health: 'yes', 'no' or 'none' (no part loaded)."""
    assert line in ("owner", "hands", "none") and health in ("yes", "no", "none")
    return (b"facts: seed %s place %s try %s sha %s seq %s good %s state %s screen %03x %03x focus %s app %s "
            b"hands %s line %s human %s health %s last %s"
            % (name.encode(), place.encode(), b"yes" if try_ else b"no", (sha16 or "-").encode(),
               (b"%08x" % seq) if seq is not None else b"-", (good or "-").encode(), (state or "-").encode(),
               cols, rows, focus.encode(), name_field(app), b"on" if hands_on else b"off", line.encode(),
               b"yes" if human else b"no", health.encode(), (b"%02x" % last) if last is not None else b"--"))

# ---------------------------------------------------------------------- the disk --


def pack_record(seq, good, state, try_place=0, try_len=0, try_sha=b""):
    body = b"GERMSEED" + struct.pack("<IIIIII", 1, seq, good, state, try_place, try_len)
    body += try_sha.ljust(32, b"\0")
    body = body.ljust(508, b"\0")
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def read_record(sector):
    """A record copy, or None when it is not valid (HANDS.md, "The record")."""
    if len(sector) != SECTOR or sector[:8] != b"GERMSEED" or any(sector[64:508]):
        return None
    if struct.unpack_from("<I", sector, 508)[0] != zlib.crc32(sector[:508]) & 0xFFFFFFFF:
        return None
    version, seq, good, state, tp, tl = struct.unpack_from("<IIIIII", sector, 8)
    sha = sector[32:64]
    if version != 1 or seq == 0 or good > 3 or state > 3 or tp > 3:
        return None
    if state == 0 and (tp or tl or any(sha)):
        return None
    if state in (1, 2, 3) and (tp == 0 or tp == good or not 1 <= tl <= CAPACITY):
        return None
    return {"seq": seq, "good": good, "state": state, "try_place": tp, "try_len": tl, "try_sha": sha}


def newest(c0, c1):
    """(copy index, record) of the newest valid copy, or (None, None). Equal seq: copy 0."""
    r0, r1 = read_record(c0), read_record(c1)
    if r0 and (not r1 or r0["seq"] >= r1["seq"]):
        return 0, r0
    if r1:
        return 1, r1
    return None, None


def write_record_to(c0, c1):
    """The copy a new record goes to: the one that is not the newest (copy 0 when neither is valid)."""
    i, _ = newest(c0, c1)
    return 1 if i == 0 else 0


def pack_header(place, data):
    body = b"GERMPLAC" + struct.pack("<III", 1, place, len(data)) + b"\0" * 12 + hashlib.sha256(data).digest()
    body = body.ljust(508, b"\0")
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def read_header(sector, place):
    if len(sector) != SECTOR or sector[:8] != b"GERMPLAC" or any(sector[20:32]) or any(sector[64:508]):
        return None
    if struct.unpack_from("<I", sector, 508)[0] != zlib.crc32(sector[:508]) & 0xFFFFFFFF:
        return None
    version, p, length = struct.unpack_from("<III", sector, 8)
    if version != 1 or p != place or not 1 <= length <= CAPACITY:
        return None
    return {"place": p, "length": length, "sha": sector[32:64]}


def place_check(disk, place):
    """The seed in a place, or None when the place fails its check. disk: {partition sector: bytes}."""
    h = read_header(disk.get(PLACE_AT[place], bytes(SECTOR)), place)
    if h is None:
        return None
    n = (h["length"] + SECTOR - 1) // SECTOR
    data = b"".join(disk.get(PLACE_AT[place] + 1 + i, bytes(SECTOR)) for i in range(n))[:h["length"]]
    return data if hashlib.sha256(data).digest() == h["sha"] else None


def pack_handoff(first, sectors, started, try_, seq, why, sha8):
    body = b"GERMHAND" + struct.pack("<IIQQIIII", 1, 64, first, sectors, started, 1 if try_ else 0, seq, why)
    body += sha8 + b"\0" * 4
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def read_handoff(b):
    if len(b) < 64 or b[:8] != b"GERMHAND" or any(b[56:60]):
        return None
    if struct.unpack_from("<I", b, 60)[0] != zlib.crc32(b[:60]) & 0xFFFFFFFF:
        return None
    version, size, first, sectors, started, try_, seq, why = struct.unpack_from("<IIQQIIII", b, 8)
    if version != 1 or size != 64 or started > 3 or try_ > 1 or (try_ and started == 0) or why not in WHY:
        return None
    return {"first": first, "sectors": sectors, "started": started, "try": bool(try_), "seq": seq,
            "why": WHY[why], "sha16": b[48:56].hex()}


def begin_place(good, started):
    """seed begin's place: the lowest of a, b, c that is neither the record's good nor the one running."""
    return min(p for p in (1, 2, 3) if p not in (good, started))


def bpb_ok(sector0, first, sectors):
    """The seed's and the chooser's check of partition sector 0 before any record is used."""
    return (len(sector0) == SECTOR and sector0[510:512] == b"\x55\xaa" and sector0[82:90] == b"FAT32   "
            and struct.unpack_from("<H", sector0, 11)[0] == SECTOR and struct.unpack_from("<H", sector0, 14)[0] == RESERVED
            and struct.unpack_from("<I", sector0, 28)[0] == first and struct.unpack_from("<I", sector0, 32)[0] == sectors)

# ----------------------------------------------------------------- the chooser --


def chooser(disk, unread=(), badwrite=(), refuse=(), note_lost=False, file_ok=True, sector0_ok=True, flaky=(),
            flush_fails=False):
    """A model of the chooser's rules (HANDS.md 8.2) over disk = {partition sector: bytes} (absent
    sectors are zero), which it changes as the chooser would. The firmware's faults: unread, sectors
    whose reads fail; flaky, record copies whose first read fails and whose second returns them;
    badwrite, sectors whose writes fail; refuse, places (1 to 3) whose LoadImage is refused (a place
    whose handoff cannot be installed is one, ruling 108: the file starts all the same, with none);
    note_lost, the `trying` write says success and does not land; flush_fails, rule 6's FlushBlocks
    returns an error (not EFI_UNSUPPORTED); file_ok False, SEED.EFI cannot be
    read; sector0_ok False, partition sector 0 fails 7.1's check. Each check of a fault is one line
    marked '# check: NAME' (stage9/out/mutants9b.py skips each in turn). Returns (the line, every
    write attempted in order, whether the watchdog's evidence was cleared, whether its handoff names
    no partition: a held chooser's, ruling 36, or one whose rule 1 failed, ruling 105)."""
    z = bytes(SECTOR)
    unread, flaky, writes = set(unread), set(flaky), []
    st = {"held": False, "evidence": False, "read": False, "bad": set()}

    def write(s, data):
        writes.append(s)
        if s in badwrite:
            return False
        disk[s] = data
        unread.discard(s)
        return True

    def record():
        """(copy index, the newest valid record), a copy that could not be read counting as zeros."""
        c = [z if s in st["bad"] else disk.get(s, z) for s in RECORD_AT]
        return newest(c[0], c[1])

    def line(what, try_, why):
        r = record()[1] if st["read"] else None
        return "chooser: start %s try %s seq %s why %s" % (what, "yes" if try_ else "no",
                                                            "%08x" % r["seq"] if r else "-", why)

    def rec_write(r, state):
        i, cur = record()
        new = pack_record(cur["seq"] + 1, r["good"], state, r["try_place"], r["try_len"], r["try_sha"])
        target = RECORD_AT[1 if i == 0 else 0]
        if note_lost and state == 2:
            writes.append(target)
        else:
            write(target, new)
        return new

    def whole(p):
        """The seed in place p when the place is whole (7.3), else None."""
        h = read_header(disk.get(PLACE_AT[p], z), p)
        if h is None:
            return None
        span = range(PLACE_AT[p], PLACE_AT[p] + 1 + (h["length"] + SECTOR - 1) // SECTOR)
        if any(s in unread for s in span):  # check: placeread
            return None
        data = b"".join(disk.get(s, z) for s in span[1:])[:h["length"]]
        if hashlib.sha256(data).digest() != h["sha"]:  # check: placesha
            return None
        return data

    def start_file(why):
        if not file_ok:  # check: file
            return line("none", False, "own")
        return line("file", False, why)

    def start_good(r, why):
        g = r["good"]
        if g == 0:
            return start_file(why)
        if whole(g) is None:
            return start_file("check")
        if g in refuse:  # check: goodload
            return start_file("load")
        return line(NAMES[g], False, why)

    def fail(r):
        if not st["held"]:
            rec_write(r, 3)
            write(PLACE_AT[r["try_place"]], z)

    def done(ln):
        return ln, writes, st["evidence"], st["held"]

    if not sector0_ok:  # check: sector0
        st["held"] = True                              # rule 1 failed: the handoff names no partition (ruling 105)
        return done(start_file("own"))
    st["read"] = True
    for s in RECORD_AT:
        failed = s in unread or s in flaky             # the first read
        if failed and s not in unread:  # check: reread
            failed = False                             # the second, made at once, returned it (ruling 42)
        if failed:  # check: copyread
            st["bad"].add(s)
    for s in sorted(st["bad"]):
        if st["held"]:
            break                                      # rule 2: after a failed zeroing, nothing more (ruling 81)
        ok = write(s, z) and s not in unread
        if not ok:  # check: zero
            st["held"] = True
        if ok:
            st["bad"].discard(s)
    _, r = record()
    if r is None:
        return done(start_file("record"))
    if r["state"] in (0, 3):
        return done(start_good(r, "good"))
    t = r["try_place"]
    if r["state"] == 2:
        st["evidence"] = True
        fail(r)
        return done(start_good(r, "trying"))
    data = whole(t)
    if data is None:
        fail(r)
        return done(start_good(r, "tryfail"))
    if len(data) != r["try_len"] or hashlib.sha256(data).digest() != r["try_sha"]:  # check: other
        fail(r)
        return done(start_good(r, "tryfail"))
    if st["held"]:
        return done(start_good(r, "note"))
    written = rec_write(r, 2)
    if flush_fails:  # check: flush
        return done(start_good(r, "note"))           # rule 6: the flush returned an error (ruling 86)
    back = record()[1]
    if back is None or pack_record(back["seq"], back["good"], back["state"], back["try_place"], back["try_len"],
                                   back["try_sha"]) != written:
        return done(start_good(r, "note"))
    if t in refuse:
        fail(r)
        return done(start_good(r, "load"))
    return done(line(NAMES[t], True, "try"))

# ------------------------------------------------------------------ the examples --


def examples():
    """The worked examples, computed. Each a line of fields split by ' | '."""
    sha5 = hashlib.sha256(b"seed five").hexdigest()
    rows = []
    rows.append(("crc", "123456789", crc(b"123456789")))
    for n, k in ((1, b"2+3="), (2, b"\r"), (0x2a, b"! calculator\r"), (0xff, b"\x1b"), (3, b"\x08\t")):
        rows.append(("keys", "%02x" % n, k.hex(), keys(n, k).decode()))
    rows.append(("look", look().decode()))
    rows.append(("facts", facts().decode()))
    rows.append(("begin", "%08x" % 73728, sha5, seed_begin(73728, sha5).decode()))
    for i, fill in ((0, 0x00), (0x8f, 0x5a)):
        ln = seed_put(i, bytes([fill]) * SECTOR)
        rows.append(("put", "%04x" % i, "%02x" % fill, str(len(ln)), ln[-8:].decode()))
    rows.append(("end", seed_end().decode()))
    rows.append(("try", seed_try().decode()))
    rows.append(("keep", "%08x" % 3, seed_keep(3).decode()))
    rows.append(("point", "07", "%03x" % 75, "%03x" % 40, point(7, 75, 40).decode()))
    rows.append(("click", "08", click(8).decode()))
    for t in (b"hand: ?", b"hand: off", b"hand: busy", keys_answer(1, 4, "all"), keys_answer(0x2a, 9, "owner"),
              b"seed: begin a 0090", b"seed: end a " + sha5[:16].encode(), b"seed: try a 00000002",
              b"seed: kept a 00000004", b"seed: not kept"):
        rows.append(("answer", t.decode(), seal(t).decode()))
    for r, cells in ((0, b"prompt             q 000"), (5, b"> 2+3=5   "), (6, b"a\\b\x01\xb0   "),
                     (7, b" " * 12)):
        t = b"look: row %03x %s" % (r, escape(cells))
        rows.append(("row", "%03x" % r, cells.hex(), seal(t).decode()))
    t = look_lines([b" " * 4] * 2, cursor=(2, 1), pointer=None, focus="app", app=b"my calc")[0]
    rows.append(("screen", "cursor 002 001, pointer none, focus app, app 'my calc'", seal(t).decode()))
    t = facts_text("5", "a", True, "718f54c91a341879", 2, "file", "trying", 120, 67, "prompt", None, True, "none",
                   False, "yes", 0x2a)
    rows.append(("factsline", seal(t).decode()))
    t = facts_text("5", "none", False, None, None, None, None, 120, 67, "app", b"calc", False, "owner", True, "none",
                   None)
    rows.append(("factsline", seal(t).decode()))
    rec = pack_record(1, 0, 0)
    rows.append(("record", "1", "file", "settled", "-", "0", "-", rec[:64].hex(), rec[508:].hex()))
    sha5b = bytes.fromhex(sha5)
    rec = pack_record(2, 0, 1, 1, 73728, sha5b)
    rows.append(("record", "2", "file", "try", "a", str(73728), sha5, rec[:64].hex(), rec[508:].hex()))
    rec = pack_record(7, 1, 2, 2, 74240, sha5b)
    rows.append(("record", "7", "a", "trying", "b", str(74240), sha5, rec[:64].hex(), rec[508:].hex()))
    h = pack_header(2, b"seed five")
    rows.append(("header", "b", "seed five", h[:64].hex(), h[508:].hex()))
    ho = pack_handoff(69632, 131072, 1, True, 3, WHY_OF["try"], bytes.fromhex("718f54c91a341879"))
    rows.append(("handoff", "69632", "131072", "a", "yes", "3", "try", "718f54c91a341879", ho.hex()))
    ho = pack_handoff(0, 0, 0, False, 5, WHY_OF["trying"], bytes.fromhex("718f54c91a341879"))   # a held chooser's
    rows.append(("handoff", "0", "0", "file", "no", "5", "trying", "718f54c91a341879", ho.hex()))
    rows.append(("guid", GUID_TEXT, GUID_BYTES.hex()))
    for g, s in ((0, 0), (1, 1), (1, 2), (2, 1), (3, 0), (0, 1)):
        rows.append(("beginplace", NAMES[g], NAMES[s], NAMES[begin_place(g, s)]))
    for sc in CHOOSER_CASES:
        rows.append(("chooser", sc, run_case(sc)))
    return rows


CHOOSER_CASES = (
    "r0=-",
    "r0=1:file:settled",
    "r0=5:a:settled place=a",
    "r0=5:a:settled",
    "r0=5:a:failed:b place=a",
    "r0=1:file:settled r1=2:file:try:a place=a",
    "r0=1:file:settled r1=2:file:try:a",
    "r0=1:file:settled r1=2:file:try:a place=a refuse=a",
    "r0=1:file:settled r1=2:file:try:a place=a note=lost",
    "r0=3:file:trying:a r1=2:file:try:a place=a",
    "r0=4:b:trying:c r1=3:b:try:c place=b place=c",
    "r0=4:b:trying:c r1=3:b:try:c place=c",
    "r0=9:c:settled r1=10x:a:settled place=c",
    "r0=1:file:settled r1=2:file:try:a place=a:other",
    "r0=5:a:settled place=a refuse=a",
    "r0=1:file:settled file=missing",
    "r0=5:a:settled file=missing",
    "r0=1:file:settled sector0=wrong",
    "r0=6?:a:settled r1=5:b:settled place=a place=b",
    "r0=5:a:settled place=a read=a",
    "r0=1:file:settled r1=2:file:try:a place=a read=a",
    "r0=6?:file:settled r1=5:file:trying:a place=a zero=fails",
    "r0=6?:file:settled r1=5:file:try:a place=a zero=fails",
    "r0=1?:file:settled r1=2?:file:settled",
    "r0=1?:file:settled r1=2?:file:settled zero=fails",
    "r0=6!:a:settled r1=5:b:settled place=a place=b",
    "r0=3:file:trying:a r1=4x:a:settled place=a",             # ruling 87, the review's point 5
    "r0=3:file:trying:a r1=4:file:failed:a place=a",
    "r0=5:a:settled place=a file=missing",
    "r0=5:a:try:b r1=4:a:settled place=a place=b",
    "r0=5:a:try:b r1=4:a:settled place=a",
    "r0=5:a:try:b r1=4:a:settled place=a place=b refuse=b",
    "r0=5:a:settled place=a:bad",
    "r0=1:file:settled r1=2:file:try:a place=a:bad",
    "r0=1:file:settled r1=2:file:try:a place=a flush=fails",  # ruling 86
)


def run_case(sc):
    """A chooser case from its words (HANDS.md 10, kind `chooser`). Returns the line, then 'writes'
    and every write attempted, then whether the watchdog's evidence was cleared."""
    disk, seed, other = {}, b"the seed in its place", b"another seed"
    kw = {"unread": set(), "badwrite": set(), "refuse": set(), "flaky": set()}
    sha = hashlib.sha256(seed).digest()
    for tok in sc.split():
        k, v = tok.split("=")
        if k in ("r0", "r1"):
            if v == "-":
                continue
            f = v.split(":")
            at = RECORD_AT[0 if k == "r0" else 1]
            seq = int(f[0].rstrip("x?!"))
            tp = PLACE_OF[f[3]] if len(f) > 3 else 0
            rec = pack_record(seq, PLACE_OF[f[1]], STATE_OF[f[2]], tp, len(seed) if tp else 0, sha if tp else b"")
            if "x" in f[0]:
                rec = rec[:508] + bytes(4)
            if "?" in f[0]:
                kw["unread"].add(at)
            if "!" in f[0]:
                kw["flaky"].add(at)
            disk[at] = rec
        elif k == "place":
            name, _, kind = v.partition(":")
            p, data = PLACE_OF[name], other if kind == "other" else seed
            disk[PLACE_AT[p]] = pack_header(p, data)
            if kind == "bad":      # ruling 85: the header right, one byte of the last sector (the seed's last) not
                data = data[:-1] + bytes([data[-1] ^ 0xFF])
            disk[PLACE_AT[p] + 1] = data.ljust(SECTOR, b"\0")
        elif k == "read":
            kw["unread"].add(PLACE_AT[PLACE_OF[v]] + 1)
        elif k == "refuse":
            kw["refuse"].add(PLACE_OF[v])
        elif k == "note":
            kw["note_lost"] = True
        elif k == "flush":
            kw["flush_fails"] = True
        elif k == "zero":
            kw["badwrite"] |= kw["unread"] & set(RECORD_AT)
        elif k == "file":
            kw["file_ok"] = False
        elif k == "sector0":
            kw["sector0_ok"] = False
    ln, writes, ev, held = chooser(disk, **kw)
    return "%s; writes %s%s%s" % (ln, " ".join(str(w) for w in writes) or "none", "; evidence cleared" if ev else "",
                                  "; held: no partition" if held else "")

# ------------------------------------------------------------------ the self-test --


def doc_examples(path=None):
    text = open(path or DOC, encoding="utf-8").read()
    m = re.search(r"```examples\n(.*?)\n```", text, re.S)
    if not m:
        raise ValueError("HANDS.md has no examples block")
    return [tuple(f.strip() for f in ln.split(" | ")) for ln in m.group(1).split("\n") if ln.strip()]


def selftest():
    problems = []
    try:
        got = doc_examples()
    except (OSError, ValueError) as exc:
        print("hands.py: FAIL: %s" % exc)
        return 1
    want = [tuple(str(x) for x in r) for r in examples()]
    if len(got) != len(want):
        problems.append("the document has %d examples, the code %d" % (len(got), len(want)))
    for g, w in zip(got, want):
        if g != w:
            problems.append("example %r: the document says %r" % (w, g))
    # Round trips and readings, beyond the document's lines.
    for g in got:
        if g[0] == "keys":
            o = read_order(g[3].encode())
            if o != {"word": "keys", "n": int(g[1], 16), "keys": bytes.fromhex(g[2])}:
                problems.append("read_order does not read %r back" % g[3])
        if g[0] == "answer" and find_answer(b"the echo 2+3=" + g[2].encode()) != g[1].encode():
            problems.append("find_answer misses %r after an echo" % g[2])
    bad = keys(1, b"a")[:-1] + b"0"
    if read_order(bad) != {"word": "?"} or read_order(bad.replace(b"keys", b"kezs")) is not None:
        problems.append("a broken keys line is not '?', or a non-hand line is one")
    if read_order(b"germos look " + b"0" * 2000) != {"word": "?"}:
        problems.append("an over-long hand line is not '?'")
    if read_order(point(1, 2, 3)) is not None or read_order(point(1, 2, 3), seed=6)["word"] != "point":
        problems.append("point is not seed 6's alone")
    lens = {"keys1": len(keys(0, b"a")), "keys24": len(keys(0, b"a" * 24)), "look": len(look()), "facts": len(facts()),
            "begin": len(seed_begin(1, "0" * 64)), "put": len(seed_put(0, bytes(SECTOR))), "end": len(seed_end()),
            "try": len(seed_try()), "keep": len(seed_keep(0)), "point": len(point(0, 0, 0)), "click": len(click(0))}
    if lens != LENGTHS:
        problems.append("the lengths are %r, not %r" % (lens, LENGTHS))
    if max(lens.values()) != HAND_MAX:
        problems.append("the longest line is not HAND_MAX")
    grid = [b"hello world " + bytes([0x5C, 0x01, 0xff]) + b"  ", b" " * 17, b"> 2+3=5" + b" " * 10]
    texts = [unseal(seal(t)) for t in look_lines(grid, cursor=(1, 2), pointer=(3, 0), app=b"calc")]
    if read_look(texts)["grid"] != grid:
        problems.append("look does not read back")
    rec = pack_record(4, 1, 1, 2, 100, bytes(32))
    if read_record(rec) is None or read_record(rec[:508] + b"\0\0\0\0") is not None:
        problems.append("the record's check")
    if newest(pack_record(3, 0, 0), pack_record(4, 0, 0))[0] != 1 or write_record_to(pack_record(3, 0, 0), bytes(SECTOR)) != 1:
        problems.append("newest or write_record_to")
    hd = read_handoff(pack_handoff(69632, 131072, 2, False, 9, 1, bytes(8)))
    if not hd or hd["started"] != 2 or read_handoff(pack_handoff(1, 2, 0, True, 1, 1, bytes(8))) is not None:
        problems.append("the handoff's check")
    held = read_handoff(pack_handoff(0, 0, 0, False, 5, 8, bytes(8)))
    if not held or (held["first"], held["sectors"]) != (0, 0) or bpb_ok(bytes(SECTOR), 0, 0):
        problems.append("a held chooser's handoff is not valid, or names a partition 7.1's check passes")
    if sorted(set(WRITABLE)) != [1024, 1032] + list(range(2048, 8192)):
        problems.append("the writable sectors")
    for p in problems:
        print("  - " + p)
    print("hands.py: %s (%d examples read from HANDS.md)" % ("FAIL" if problems else "PASS", len(got)))
    return 1 if problems else 0


LENGTHS = {"keys1": 26, "keys24": 72, "look": 20, "facts": 21, "begin": 100, "put": 1054, "end": 24, "try": 24,
           "keep": 34, "point": 32, "click": 24}


def main(argv):
    if argv == ["--examples"]:
        print("```examples")
        for r in examples():
            print(" | ".join(str(x) for x in r))
        print("```")
        return 0
    if argv:
        print(__doc__)
        return 1
    return selftest()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
