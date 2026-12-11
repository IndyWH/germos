#!/usr/bin/env python3
"""Stage 8 ring 8d - the disk slot's host reader: stage8/PARTS.md's "Ring 8d:
the disk" section read cold, beside the frozen stage8/parts.py.

PARTS.md's frozen block ("Parsing it cold, in Python") is executed first, and
the ring 8d section's own block ("Parsing it cold, in Python (ring 8d)") after
it, in ONE globals dict, as the section says: the ring 8d block widens SLOTS
and parse_note, and the frozen functions (states, counts, probation, the
recovery) then read the disk's notes through those same globals. Executed in
two dicts, the frozen functions would keep reading the frozen SLOTS and
parse_note (ring 8d item 6). stage8/parts.py stays unchanged and still reads
every i8042 note; the disk's notes are read here (the orchestrator's ruling at
ring 8d item 4).

Modes (from the repo root):

  --example        the ring 8d section's tables checked against its block, and
                   every worked example reproduced from the block
  --serial LOG     a serial log or the HP's chart: its "molt:" lines read back
                   as notes by the ring 8d grammar, then the table `! molt`
                   draws; its S8: lines listed
  --disk IMG       a GermOS SATA disk image: its molt notes and the table, and
                   each slot's home entry with the door's verdict on it

Each mode takes `--parts DOC` to read another copy of PARTS.md (a scratch
tree's, or a draft's).

Exit 0 when everything agrees with the document; 1 when it does not parse, an
example is not reproduced, or a molt note breaks the ring 8d grammar.
"""

import hashlib
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for _sub in ("stage8", "broker"):
    if os.path.join(REPO, _sub) not in sys.path:
        sys.path.insert(0, os.path.join(REPO, _sub))
import parts  # noqa: E402  (the frozen reader: its prose helpers and disk readers)

PARTS_DOC = os.path.join(HERE, "PARTS.md")
FIXTURE_DIR = os.path.join(HERE, "fixtures")
SECTION_RE = re.compile(r"^## Ring 8d:.*?(?=^## |\Z)", re.S | re.M)
BLOCK_HEADING = "Parsing it cold, in Python (ring 8d)"
HP_N = 488397168
TWIN_DISK_IDENTITY = "cpu 000306a9 pci 8086:2922:02"
A, C = "a" * 16, "c" * 16

# The worked example's history (PARTS.md, ring 8d, "A disk slot's history").
HISTORY1 = """molt i8042 shadow AAAA 1 1 1
molt boot 1 i8042 shadow
molt healthy 1
molt i8042 count 1 40 10 0
molt i8042 count 1 40 10 0
molt i8042 live AAAA
molt boot 2 i8042 live
molt healthy 2
molt i8042 count 2 30 5 0
molt boot 3 i8042 live
molt healthy 3
molt i8042 count 3 30 5 0
molt boot 4 i8042 live
molt healthy 4
molt i8042 count 4 30 5 0
molt i8042 count 4 31 5 0
molt disk shadow CCCC 3 3 3
molt boot 5 i8042 live disk shadow
molt healthy 5
molt i8042 count 5 20 4 0
molt disk count 5 1 2 0
molt boot 6 i8042 live disk shadow
molt healthy 6
molt i8042 count 6 20 4 0
molt disk count 6 1 1 0
molt boot 7 i8042 live disk shadow
molt healthy 7
molt i8042 count 7 20 4 0
molt disk count 7 1 3 0""".replace("AAAA", A).replace("CCCC", C).split("\n")

# The worked example's choices (PARTS.md, ring 8d, "W7 (c): the boot's choice").
CHOICES = [
    [(0, "other"), (1, "germos")],
    [(0, "damaged"), (1, "germos")],
    [(0, "other"), (1, "blank")],
    [(0, "other"), (1, "damaged")],
    [(0, "blank"), (1, "damaged")],
    [(0, "other"), (1, "gpt")],
]

# Every disk note shape the section names, and near misses it must refuse.
DISK_NOTES = ["molt disk shadow 0123456789abcdef 3 3 3", "molt disk live 0123456789abcdef",
              "molt boot 9 i8042 live disk shadow", "molt disk count 9 1 12 0",
              "molt disk demoted 0123456789abcdef watchdog", "molt disk demoted 0123456789abcdef unhealthy",
              "molt disk demoted 0123456789abcdef readback", "molt disk demoted 0123456789abcdef failed",
              "molt disk demoted 0123456789abcdef disagree", "molt disk disagree 9 34816 read",
              "molt disk disagree 9 2101 wrote", "molt disk disagree 9 2048 failed", "molt disk disagree 9 4096 slow",
              "molt disk undo demoted 0123456789abcdef readback", "molt disk undo shadow 0123456789abcdef",
              "molt disk undo generic"]
NEAR_MISSES = ["molt disk disagree 9 34816 k71", "molt disk disagree 09 34816 read", "molt disk disagree 9 34816 read x",
               "molt i8042 demoted 0123456789abcdef readback", "molt i8042 disagree 9 34816 read",
               "molt disk demoted 0123456789abcdef bored", "molt disk disagree 9 3 k71 k77"]


# ------------------------------------------------------------ the reading --

def section_of(text):
    m = SECTION_RE.search(text)
    if not m:
        raise ValueError("PARTS.md has no '## Ring 8d:' section")
    return m.group(0)


def block_of(section):
    m = re.search(r"^### %s\n.*?(?=^#{1,3} |\Z)" % re.escape(BLOCK_HEADING), section, re.S | re.M)
    if not m:
        raise ValueError("the ring 8d section has no heading %r" % BLOCK_HEADING)
    py = [b for i, b in parts._fences(m.group(0)) if i == "python"]
    if len(py) != 1:
        raise ValueError("the ring 8d section wants one python fence, has %d" % len(py))
    return py[0]


def frozen_ns(text, path):
    """The frozen block alone, executed as parts.py executes it."""
    g = {}
    exec(compile(parts.parse_parts_md(text)["python"], path, "exec"), g)
    return g


def load8d(path=PARTS_DOC):
    """(the section's text, the ring 8d namespace g, the frozen namespace f)."""
    text = open(path, encoding="utf-8").read()
    section = section_of(text)
    block = block_of(section)
    g = {}
    exec(compile(parts.parse_parts_md(text)["python"], path, "exec"), g)
    exec(compile(block, path + ", ring 8d", "exec"), g)
    return section, g, frozen_ns(text, path)


def sub3(section, heading):
    return parts._section(section, heading, 3)


# --------------------------------------------------- the prose and the block --

def prose_problems(section, g):
    """The section's tables against its block's constants."""
    p = []

    def want(ok, what):
        if not ok:
            p.append(what)

    want(g.get("SLOTS") == ["i8042", "disk"], "the block's SLOTS is %r, not ['i8042', 'disk']" % g.get("SLOTS"))
    try:
        st = sub3(section, "The slot table")
        want('`SLOTS` is `["i8042", "disk"]`' in parts._norm(st), "'The slot table' does not say SLOTS is [\"i8042\", \"disk\"]")
        a = sub3(section, "A part for the disk slot")
        rows = parts._rows(a, 0)
        want([(int(r[0]), int(r[1])) for r in rows] == [(20, 4), (24, 4), (28, 4)]
             and [(parts._ticks(r[2]) + ["", ""])[1] for r in rows] == ["init", "xfer", "health"],
             "the disk part's header rows are not init, xfer and health at 20, 24 and 28")
        codes = {int(r[0]): r[1] for r in parts._rows(a, 1)}
        want(sorted(codes) == sorted(g["XFER_CODES"]) and all(codes[k].startswith(t) for k, t in g["XFER_CODES"].items()),
             "the code table is not XFER_CODES: %r" % codes)
        sv = sub3(section, "ABI 3's service table, for the disk slot")
        want([(int(r[0]), int(r[1])) for r in parts._rows(sv, 0)] == [(64, 8), (72, 8)],
             "the disk's service table does not change offsets 64 and 72 alone")
        nt = sub3(section, "The notes, for the disk slot")
        shapes = [parts._ticks(r[0])[0] for r in parts._rows(nt, 0)]
        want(shapes == ["molt disk shadow <sha16> <boots> <sweeps> <reads>", "molt disk live <sha16>",
                        "molt disk undo <state>", "molt disk demoted <sha16> <why>",
                        "molt disk count <n> <sweeps> <reads> <d>", "molt disk disagree <n> <lba> <what>"],
             "the notes table's shapes are %r" % shapes)
        whys = [t for t in parts._ticks(parts._rows(nt, 0)[3][1]) if not t.startswith("<")]
        want(tuple(whys) == g["DISK_WHYS"], "the demotion's reasons are %r, not DISK_WHYS" % whys)
        whats = [t for t in parts._ticks(parts._rows(nt, 0)[5][1]) if not t.startswith("<")]
        want(tuple(whats) == g["WHATS"], "the disagree note's whats are %r, not WHATS" % whats)
        od = sub3(section, "The orders")
        orders = [parts._ticks(r[0])[0] for r in parts._rows(od, 0)]
        want(orders == ["germos molt disk", "germos molt take disk", "germos disk reset", "germos tco hold"],
             "the four new orders are %r" % orders)
        ob = sub3(section, "The obs page, from `0x368`")
        obs = {parts._ticks(r[1])[0]: int(parts._ticks(r[0])[0], 16) for r in parts._rows(ob, 0)}
        want(obs == g["OBS_8D"], "the obs page table is not OBS_8D: %r" % obs)
        sl = sub3(section, "The serial lines, for the disk slot")
        s8 = [parts._ticks(r[0])[0] for r in parts._rows(sl, 0)]
        want(g["REMOVE_LINE"] in s8, "the serial lines lack REMOVE_LINE")
        errs = [parts._ticks(r[0])[0] for r in parts._rows(sl, 1)]
        for name in ("ERR_TCO", "ERR_NOTEBOOK", "ERR_HOME", "ERR_RESET", "ERR_OUTSIDE"):
            want(g[name] in errs, "the ERR: lines lack %s, %r" % (name, g[name]))
        fx = sub3(section, "The fixtures, for the disk slot")
        named = {}
        for r in parts._rows(fx, 0):
            nums = [int(x) for x in re.findall(r"\d+", r[2])]
            named[parts._ticks(r[0])[0]] = tuple(nums)
        cands = [parts._ticks(r[0])[0] for r in parts._rows(fx, 1)]
        fates = sorted(f[len("disk-"):-len(".asm")] for f in os.listdir(FIXTURE_DIR)
                       if f.startswith("disk-") and f.endswith(".asm"))
        listed = sorted([n[len("disk-"):] if n.startswith("disk-") else n for n in list(named) + cands])
        want(listed == fates, "the fixture tables list %r; stage8/fixtures/ holds %r" % (listed, fates))
        want(all(t == ((3, 3, 3) if n == "disk-good" else (1, 1, 1)) for n, t in named.items()),
             "the fixture thresholds are not 3, 3, 3 for disk-good and 1, 1, 1 for the rest: %r" % named)
    except (ValueError, KeyError, IndexError) as exc:
        p.append("the section's tables do not parse: %s" % exc)
    want("errand" not in parts._norm(section),
         "the section still names W2's errand: the owner's word of 10 December 2026 replaced it with seed 4's own request")
    return p


def grammar_problems(g, f):
    p = []
    if not all(g["parse_note"](t) for t in DISK_NOTES):
        p.append("the ring 8d block does not read every disk note shape: %r"
                 % [t for t in DISK_NOTES if not g["parse_note"](t)])
    frozen_none = [t for t in DISK_NOTES if f["parse_note"](t) is None]
    if len(frozen_none) != 8:
        p.append("the frozen block alone reads %d of the %d disk note shapes, not 8"
                 % (len(DISK_NOTES) - len(frozen_none), len(DISK_NOTES)))
    if any(g["parse_note"](t) is not None for t in NEAR_MISSES):
        p.append("the ring 8d block reads a near miss: %r" % [t for t in NEAR_MISSES if g["parse_note"](t)])
    c = g["parse_note"]("molt disk count 9 1 12 0")
    if not c or c.get("sweeps") != 1 or c.get("reads") != 12:
        p.append("a disk count note does not read as sweeps 1, reads 12")
    return p


# ------------------------------------------------------ the worked examples --

def compute(g, f):
    """Every worked example's value, from the ring 8d namespace g and the frozen one f.
    Returns (values, problems); a value is the exact text the section must hold."""
    import metal
    v, p = {}, []

    def want(ok, what):
        if not ok:
            p.append(what)

    ident = g["TWIN_DISK_IDENTITY"]
    want(ident == TWIN_DISK_IDENTITY, "the block's twin identity is %r" % ident)
    body = g["request_body"]("disk", ident)
    frame = g["request_frame"]("disk", ident)
    want(len(body) == 39 and len(frame) == 44, "the disk request is %d bytes, its frame %d" % (len(body), len(frame)))
    want(g["molt_key"]("disk", ident) == "molt disk|abi3|cpu 000306a9 pci 8086:2922:02", "the twin's disk key")
    v["REQUEST"] = parts.xxd(frame)
    v["REQBODY"] = body.decode("ascii") if isinstance(body, bytes) else body
    v["KEY"] = g["molt_key"]("disk", ident)

    pbody = bytes([0xC3, 0x31, 0xC0, 0xC3, 0x31, 0xC0, 0xC3])
    part = g["part_header"]("disk", "example", pbody, 96, 97, 100) + pbody
    v["BODYSHA"] = hashlib.sha256(pbody).hexdigest()
    v["PART"] = parts.xxd(part)
    fields = g["check_part"](part, "disk")
    v["BUILD"] = fields["build"]
    v["SHA16"] = g["sha16"](fields["build"])
    for ns, slot, w in ((g, "i8042", "wrong slot"), (f, "disk", "bad header"), (f, None, "bad header")):
        try:
            ns["check_part"](part, slot)
            p.append("the example part passes check_part(%r)" % slot)
        except ValueError as exc:
            want(str(exc) == w, "the example part asked for %r is %r, not %r" % (slot, str(exc), w))

    h1 = HISTORY1
    v["HISTORY1"] = "\n".join(h1)
    before = h1[:h1.index("molt disk shadow %s 3 3 3" % C)]
    t0 = g["table_of"](before)
    want(t0 == f["table_of"](before), "the ring 8d table differs from ring 8a's before the disk's first note")
    v["T0"] = ticks(t0)
    upto6 = h1[:h1.index("molt boot 7 i8042 live disk shadow")]
    v["T1"] = ticks(g["table_of"](upto6)[3:])
    v["TAKE1"] = g["take_of"](upto6, "disk")
    v["TAKE2"] = g["take_of"](h1, "disk")
    want(v["TAKE2"] == "molt disk live %s" % C, "the take after boot 7 is %r" % v["TAKE2"])

    h2 = ["molt i8042 count 7 21 4 0", "molt disk count 7 1 3 0", v["TAKE2"], "molt boot 8 i8042 live disk live"]
    rec_notes = h1 + h2
    h2 += g["finding_notes"](8, 2101, "wrote", C) + ["molt healthy 8", "molt i8042 count 8 20 4 0"]
    v["HISTORY2"] = "\n".join(h2)
    notes = h1 + h2
    t2 = g["table_of"](notes)
    want(t2[0] == "i8042 live %s" % A, "the table's first row after boot 8 is %r" % t2[0])
    v["T2"] = ticks(t2[3:])
    undo, swap = g["undo_of"](notes, None)
    want(not swap, "the undo after boot 8 swaps")
    v["UNDO"] = undo
    v["T3"] = ticks(g["table_of"](notes + [undo])[3:])
    v["FROZENNONE"] = ticks([n for n in notes + [undo] if n.startswith("molt ") and f["parse_note"](n) is None])
    want(all(g["parse_note"](n) for n in notes + [undo]), "a note of the history is not read by the ring 8d block")

    want(g["on_probation"](rec_notes, "disk") and g["probation_of"](rec_notes, "disk") == 0,
         "the disk part is not on probation 0 of 3 at boot 8")
    want(not g["on_probation"](rec_notes, "i8042") and g["probation_of"](rec_notes, "i8042") >= 3,
         "i8042 is still on probation at boot 8")
    dec = g["recovery_of"](rec_notes, True)
    v["RECNOTES"] = ticks(g["recovery_notes"](dec))
    v["RECLINE"] = g["recovery_line"](dec)
    want(v["RECLINE"] == "S8: recovery disk watchdog", "the recovery line is %r" % v["RECLINE"])

    z = bytes(512)
    gpt = metal.build_gpt(HP_N)
    last = gpt[HP_N - 1]
    v["BACKUPCRC"] = "0x%08x" % struct.unpack_from("<I", last, 16)[0]
    v["ZW1"] = g["zero_word"](z, z, last, HP_N)
    v["ZW2"] = g["zero_word"](z, z, z, HP_N)
    other = metal.gpt_header(HP_N, HP_N - 2, 1, HP_N - 33, metal.crc32(metal.partition_entries()))
    v["ZW3"] = g["zero_word"](z, z, other, HP_N)
    want((v["ZW1"], v["ZW2"], v["ZW3"]) == ("damaged", "blank", "blank"),
         "zero_word gives %r" % ((v["ZW1"], v["ZW2"], v["ZW3"]),))
    want(g["zero_word"](gpt[0], gpt[1], last, HP_N) is None, "zero_word names a disk whose sectors 0 and 1 are not zero")

    rows = []
    for words in CHOICES:
        what = g["choose"](words)
        said = {"use": "uses port %d", "format": "formats port %d"}
        cell = (said[what[0]] % what[1]) if what[0] in said else "refuses: `%s`" % what[1]
        rows.append("| `%s` | %s |" % (g["port_clauses"](words), cell))
    v["CHOICES"] = "\n".join(rows)
    v["REUSE"] = ticks("%d to %d" % r for r in g["reuse_ranges"](HP_N))
    return v, p


def ticks(rows):
    rows = list(rows)
    if len(rows) == 1:
        return rows[0]
    return "`, `".join(rows[:-1]) + "` and `" + rows[-1]


FENCED = ("REQUEST", "PART", "HISTORY1", "HISTORY2")


def example_problems(section, g, f):
    try:
        v, p = compute(g, f)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        return ["the worked examples cannot be computed from the block: %s" % exc]
    ex = sub3(section, "Worked examples")
    fences = [b for i, b in parts._fences(ex) if i == ""]
    for k in FENCED:
        if v[k] not in fences:
            p.append("worked examples: no fence holds %s as the block gives it" % k)
    for k, val in v.items():
        if k not in FENCED and val not in ex:
            p.append("worked examples: %s, %r, is not in the section as the block gives it" % (k, val[:120]))
    return p


def run_example(path=PARTS_DOC):
    try:
        section, g, f = load8d(path)
        problems = prose_problems(section, g) + grammar_problems(g, f) + example_problems(section, g, f)
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, OSError) as exc:
        problems = ["PARTS.md's ring 8d section does not read: %s" % exc]
    for p in problems:
        print("FAIL: " + p)
    if not problems:
        print("PARTS.md's ring 8d section read cold: its tables agree with its block (SLOTS, the entries, the codes, "
              "the service table, the notes, the orders, the obs page, the serial and ERR: lines, the fixtures); "
              "%d disk note shapes read and %d near misses refused; every worked example reproduced"
              % (len(DISK_NOTES), len(NEAR_MISSES)))
    return 1 if problems else 0


# ------------------------------------------------- the notes and the table --

def check_notes(g, notes):
    return ["not a molt note by PARTS.md's ring 8d block: %r" % t for t in notes
            if t.startswith(g["NOTE_PREFIX"]) and g["parse_note"](t) is None]


def report_table(g, notes):
    ms = g["notes_molt"](notes)
    for row in g["table_of"](notes):
        print(row)
    print()
    print("molt notes %d; next boot %d; unhealthy run %d; if the evidence were set: %s"
          % (len(ms), g["boot_number"](notes), g["unhealthy_run"](notes),
             g["recovery_line"](g["recovery_of"](notes, True)) or "no recovery"))
    return check_notes(g, notes)


def notes_of_serial(g, text):
    out = []
    for raw in text.replace("\r", "").split("\n"):
        m = re.search(r"%s .*$" % re.escape(g["SERIAL_PREFIX"]), raw)
        if m:
            out.append(g["note_of_serial"](m.group(0)))
    return out


def run_serial(log, path=PARTS_DOC):
    _, g, _ = load8d(path)
    with open(log, "rb") as fh:
        text = fh.read().decode("utf-8", "replace")
    notes = notes_of_serial(g, text)
    problems = report_table(g, notes)
    s8 = [m.group(0) for m in re.finditer(r"S8: [^\r\n]*", text)]
    print("S8: lines %d" % len(s8))
    for line in s8:
        print("  " + line)
    for p in problems:
        print("DISAGREES: " + p)
    return 1 if problems else 0


def door_of(g, notes, slot, entry, blob):
    st = g["state_of"](notes, slot)
    if st[0] not in ("shadow", "live"):
        return None
    if entry is None or entry["current"]["sha256"][:16] != st[1] or hashlib.sha256(blob).hexdigest() != entry["current"]["sha256"]:
        return "S8: part %s bad hash" % slot
    try:
        g["check_part"](blob, slot)
    except ValueError:
        return "S8: part %s bad header" % slot
    return "S8: part %s %s %s" % (slot, st[0], st[1])


def run_disk(img, path=PARTS_DOC):
    _, g, _ = load8d(path)
    with open(img, "rb") as fh:
        data = fh.read()
    notes = parts.notes_of_disk(data)
    problems = report_table(g, notes)
    part, home = parts.home_of_disk(data)
    metal, _, cp = parts._disk_modules()
    table = metal.parse_gpt(data)
    print("table: %d sectors, notes at %d, home at %d" % (table["sectors"], table["notes"][0], table["home"][0]))
    print("notes %d; home: %d app(s), %d part(s)"
          % (len(notes), sum(1 for e in home["entries"] if e and not g["is_part_name"](e["name"])),
             sum(1 for e in home["entries"] if e and g["is_part_name"](e["name"]))))
    for slot in g["SLOTS"]:
        entry = next((e for e in home["entries"] if e and e["name"] == g["home_name"](slot)), None)
        if entry is None:
            print("%s: no home entry" % g["home_name"](slot))
        else:
            prev = entry["previous"]["sha256"][:16] if entry["previous"] else "none"
            print("%s: current %s %d bytes, previous %s" % (g["home_name"](slot), entry["current"]["sha256"][:16],
                                                        entry["current"]["size"], prev))
        blob = cp.blob_of(part, entry["current"]) if entry else b""
        door = door_of(g, notes, slot, entry, blob)
        print("door: %s" % (door or "%s loads nothing" % slot))
    for p in problems:
        print("DISAGREES: " + p)
    return 1 if problems else 0


USAGE = "usage: parts8d.py --example [--parts DOC] | --serial LOG [--parts DOC] | --disk IMG [--parts DOC]"


def main(argv):
    doc = PARTS_DOC
    if len(argv) >= 2 and argv[-2] == "--parts":
        doc, argv = argv[-1], argv[:-2]
    try:
        if argv == ["--example"]:
            return run_example(doc)
        if len(argv) == 2 and argv[0] == "--serial":
            return run_serial(argv[1], doc)
        if len(argv) == 2 and argv[0] == "--disk":
            return run_disk(argv[1], doc)
    except (ValueError, OSError) as exc:
        print("FAIL: %s" % exc)
        return 1
    print(USAGE)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
