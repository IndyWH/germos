#!/usr/bin/env python3
"""stage8/checkmolt8d.py - ring 8d's acceptance checks (stage8/plan-8d.md, with the owner's
word of 10 December 2026 and amendments B1 to B7 at its top).

Modes:
  --ports      refuses while anything holds 127.0.0.1:9999, 9998 or 9997 (the gate's first act)
  --records    the SHA-256 of the real records and of the germline's listing (before and after)
  --document   test 1's documents and refusals (stage8/checkhp8d.py is test 1's other half):
               - PARTS.md's ring 8d section read cold by stage8/parts8d.py --example: its tables
                 against its block, its note grammar, every worked example reproduced; the frozen
                 parts.py --example still exit 0 on the same document; i8042's answers by the ring
                 8d namespace equal to the frozen block's at every step of the HP's charts;
               - WITNESS.md's ring 8d section read cold: its block in a dict of its own, holding
                 item 5's held-out draft byte for byte; every worked example reproduced; the frozen
                 block unchanged;
               - plans/parts/disk.md parsed cold by stage8/bench-disk.py: the two loads hashed to
                 their pins, the margins, threshold, candidates and calls, the verdict rule worked
                 through; its Identity line the marked placeholder or the HP's identity (cpu
                 000306a9, not the LPC bridge's 8086:1e47:04, not the twin's 8086:2922:02), and
                 nothing else in the file changed;
               - every disk fixture reassembled byte for byte, each through the door by its slot,
                 the liar's torn write refused, the install checks' six refusals for the disk slot;
               - parts8d.py reads disk notes, and parts.py still reads i8042's;
               - the refusals: broker/molt.py refuses API keys for the disk slot and for i8042
                 with no backend spawned, and, while disk.md's Identity is the placeholder,
                 refuses `--grow disk` for a real backend, with or without --identity, and a
                 stub run without --identity, with no backend spawned.
  --pipeline   test 2, the pipeline mocked, on ports 0 and 1: broker/molt.py --grow disk on the
               twin's identity with the canned disk fixtures. fast beats on both disks (the twin's
               size on port 1, the HP's on port 0), is rehearsed with dd052b56e8cee593 live on ports
               1 and 0, and is stored; slow gets "the generic stays" by the measures; wrong fails the
               differential on a read; stray fails it on the final image; hang beats the bench and
               fails the rehearsal; the liar's torn write is refused at the door. Two candidates at
               most; --max-calls binds a stub backend, whose argv carries the disk brief; --collect
               serves the disk slot from the germline and refuses the rest. The contract it fixes for
               item 19 is above run_pipeline. Run after ./stage8/mkimage.sh and stage8/mkstick.py
               (the gate builds first): the rehearsal boots the seed's stick.
  --stub CAP   stands in for the word `claude` in test 2: records its argv, prints a small part.

Mock and fake only. Nothing here spends a token: every molt.py run has a fake `claude` first
on PATH, a scratch HOME, and no API key but the one a refusal case plants; a run that is not
refused calls only the fake, which records its argv and answers nothing.

DISK_8D_DRAFT (plan item 15) names a folder under stage8/out/probe8d/draft/ laid out as the
repo is. A file the gate reads that exists there (stage8/PARTS.md, stage8/WITNESS.md,
broker/molt.py, plans/parts/disk.md) is read from it instead; the log says so. Test 4's cage
(plan item 14) fails while it is set.

Frozen at ring 8d's freeze (plan item 16). The numbers are from the files and the runs of items
5 to 10, computed by stage8/out/item11-8d/pins.py, never typed from arithmetic.
"""

import hashlib
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
WORK = os.path.join(OUT, "gate8d")
DRAFT_ROOT = os.path.join(OUT, "probe8d", "draft")
FIX = os.path.join(HERE, "fixtures")
HISTORY = os.path.join(REPO, "history")
CHARTS = [os.path.join(HISTORY, "2026-09-28-ring8a-hp-serial.log"), os.path.join(HISTORY, "2026-11-09-ring8b-hp-serial.log")]
RECORDS = [os.path.join(HERE, "seed-record.md"), os.path.join(HERE, "witness-record.md")]
GERMLINE = os.path.join(REPO, "germline")
PORTS = (9999, 9998, 9997)

TWIN_IDENTITY = "cpu 000306a9 pci 8086:2922:02"
HP_CPU = "000306a9"
LPC_TRIPLE = "8086:1e47:04"
TWIN_TRIPLE = "8086:2922:02"
PLACEHOLDER = "pending: the HP's own request at sitting 1"
IDENT_RE = re.compile(r"cpu ([0-9a-f]{8}) pci ([0-9a-f]{4}:[0-9a-f]{4}:[0-9a-f]{2})")
MODEL = "claude-opus-5-5"

# plans/parts/disk.md as item 5 committed it, the placeholder in its Identity line (pins.py).
DISK_MD_SHA = "edb78789c98cd96e5e8d1c9d6734e179f5545c609d1ec27d36e354263750b7bd"
LOAD_PINS = {"twin": (131072, "8cafdb92ff4d7486f3e2cb26afd362278e54d963b5bc489086f53d6ba719e179", 186),
             "hp": (488397168, "06e625a6db627ed5ceff8949e4f503b10cbc15594e2ae94cb9f0edade2fece31", 194)}
# WITNESS.md's frozen block, and item 5's held-out draft as the ring 8d block holds it:
# the span from "OPS = 4000" to the end of load_bytes, the draft's docstring left out.
WITNESS_FROZEN_BLOCK_SHA = "2d7335a9a6b8d3a9af9602eeff219d2a74594ca5e3fdd2a5cd4709a2bd016248"
HELD_OUT_DRAFT_SHA = "3e49c5bf0b8160b4d9c134b23c7e3ab691d5a3a2c699b8bb94fb1a60f3f1ee66"
HELD_OUT_SPAN = (5476, "0ee02bc55765532141e21f30c4d84214e77bc4c1d2bbb60c83d9ccc806349f6e")
ITEM5_PREFIX = {(1, 0): ("d4d59ba5", "e640"), (1, 1): ("a77f3e9e", "33bc"),
                (2026121000, 0): ("e2e8360b", "c3fa"), (2026121000, 1): ("2caf0a91", "6c73")}
SEED3_LINE = ("seed 3 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651 "
              "65536 a6f78c3 2026-11-08 nasm 3.02")
DISK_FATES = ["farwrite", "fast", "fault", "good", "hang", "hangsweep", "homefault", "jam", "keyfault", "liar",
              "misread", "offbyone", "shadowwrite", "slow", "stray", "wrong", "zaphang", "zapnb", "zapnote"]
WHYS = ["not a part frame", "too large", "below the floor", "bad header", "bad hash", "wrong slot"]

sys.dont_write_bytecode = True
for _sub in ("stage8", "broker", "stage7"):
    if os.path.join(REPO, _sub) not in sys.path:
        sys.path.insert(0, os.path.join(REPO, _sub))


def say(line):
    print("    " + line, flush=True)


def report(problems, ok_line):
    if problems:
        for p in problems:
            print("    - " + p, flush=True)
        return False
    say(ok_line)
    return True


def text(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def sha256(b):
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------- drafts -----

def draft_dir():
    """(folder or None, why or None): DISK_8D_DRAFT, which must lie under stage8/out/probe8d/draft/."""
    d = os.environ.get("DISK_8D_DRAFT")
    if not d:
        return None, None
    real, root = os.path.realpath(d), os.path.realpath(DRAFT_ROOT)
    if not real.startswith(root + os.sep) and real != root:
        return None, "DISK_8D_DRAFT is %r, not a folder under stage8/out/probe8d/draft/" % d
    return real, None


def path_of(rel):
    """The repo's file, or the draft's copy of it when DISK_8D_DRAFT names one."""
    d, _ = draft_dir()
    if d and os.path.exists(os.path.join(d, rel)):
        return os.path.join(d, rel)
    return os.path.join(REPO, rel)


# ------------------------------------------------------- ports, records ------

def run_ports():
    held = []
    for port in PORTS:
        s = socket.socket()
        s.settimeout(0.5)
        try:
            s.connect(("127.0.0.1", port))
            held.append(port)
        except OSError:
            pass
        finally:
            s.close()
    if held:
        print("refusing to run: something is listening on 127.0.0.1:%s; the gate runs alone"
              % ", ".join(str(p) for p in held))
        return 1
    d, why = draft_dir()
    if why:
        print("refusing to run: " + why)
        return 1
    return 0


def run_records():
    for p in RECORDS:
        with open(p, "rb") as fh:
            print("%s %s" % (sha256(fh.read()), os.path.relpath(p, REPO)))
    listing = []
    for root, dirs, files in os.walk(GERMLINE):
        dirs.sort()
        for f in sorted(files):
            q = os.path.join(root, f)
            listing.append("%s %d" % (os.path.relpath(q, GERMLINE), os.path.getsize(q)))
    print("%s germline/ (%d files)" % (sha256("\n".join(listing).encode()), len(listing)))
    return 0


# --------------------------------------------------- test 1: PARTS.md ------

def parts_doc_problems(parts_doc):
    import parts
    import parts8d
    problems = []
    r = subprocess.run([sys.executable, os.path.join(HERE, "parts8d.py"), "--example", "--parts", parts_doc],
                       capture_output=True, text=True, cwd=REPO, timeout=300)
    for line in r.stdout.splitlines():
        say("parts8d.py: " + line)
    if r.returncode != 0:
        problems.append("parts8d.py --example --parts %s exited %d %s" % (os.path.relpath(parts_doc, REPO), r.returncode,
                                                                          r.stderr[-400:]))
    r = subprocess.run([sys.executable, os.path.join(HERE, "parts.py"), "--example", "--parts", parts_doc],
                       capture_output=True, text=True, cwd=REPO, timeout=300)
    if r.returncode != 0:
        problems.append("the frozen parts.py --example on the same PARTS.md exited %d: %s"
                        % (r.returncode, (r.stdout + r.stderr)[-400:]))
    if problems:
        return problems
    # i8042 alone: every answer the ring 8d namespace gives equals the frozen block's.
    try:
        _, g, f = parts8d.load8d(parts_doc)
    except (ValueError, OSError) as exc:
        return ["PARTS.md's ring 8d section does not load: %s" % exc]
    real = text(parts_doc)
    histories = [(os.path.basename(c), parts.notes_of_serial(text(c))) for c in CHARTS]
    ex = parts._section(real, "Worked examples")
    hs = parts._section(ex, "A slot's history", 3)
    fences = [b for i, b in parts._fences(hs) if i == ""]
    histories.append(("PARTS.md's history of G", fences[0].split("\n")))
    histories.append(("PARTS.md's history of G then H", (fences[0] + "\n" + fences[1]).split("\n")))
    steps = 0
    for name, notes in histories:
        for k in range(len(notes) + 1):
            ns = notes[:k]
            steps += 1
            same = (all(g["parse_note"](t) == f["parse_note"](t) for t in ns)
                    and g["table_of"](ns) == f["table_of"](ns)
                    and g["take_of"](ns, "i8042") == f["take_of"](ns, "i8042")
                    and g["undo_of"](ns, None) == f["undo_of"](ns, None)
                    and g["undo_of"](ns, "a" * 16) == f["undo_of"](ns, "a" * 16)
                    and all(g["recovery_of"](ns, e) == f["recovery_of"](ns, e) for e in (False, True))
                    and g["counts_of"](ns, "i8042") == f["counts_of"](ns, "i8042")
                    and g["probation_of"](ns, "i8042") == f["probation_of"](ns, "i8042")
                    and g["unhealthy_run"](ns) == f["unhealthy_run"](ns)
                    and g["boot_number"](ns) == f["boot_number"](ns))
            if not same:
                problems.append("i8042 alone, %s, after %d notes: the ring 8d namespace answers differently from "
                                "the frozen block" % (name, k))
                break
    if g["SLOTS"] != ["i8042", "disk"] or f["SLOTS"] != ["i8042"]:
        problems.append("SLOTS is %r with the ring 8d block and %r without it" % (g["SLOTS"], f["SLOTS"]))
    if not problems:
        say("i8042 alone: parse, table, take, both undos, recovery, counts, probation, unhealthy run and boot number "
            "by the ring 8d namespace equal to the frozen block's at every one of %d steps (the HP's two charts and "
            "PARTS.md's histories)" % steps)
    return problems


# -------------------------------------------------- test 1: WITNESS.md -----

def witness_section(t):
    m = re.search(r"^## Ring 8d:.*?(?=^## |\Z)", t, re.S | re.M)
    if not m:
        raise ValueError("WITNESS.md has no '## Ring 8d:' section")
    return m.group(0)


def witness_block(section):
    import parts
    m = re.search(r"^### Parsing it cold, in Python \(ring 8d\)\n.*?(?=^#{1,3} |\Z)", section, re.S | re.M)
    if not m:
        raise ValueError("WITNESS.md's ring 8d section has no 'Parsing it cold, in Python (ring 8d)'")
    py = [b for i, b in parts._fences(m.group(0)) if i == "python"]
    if len(py) != 1:
        raise ValueError("WITNESS.md's ring 8d section wants one python fence, has %d" % len(py))
    return py[0]


def ticks(rows):
    rows = list(rows)
    if len(rows) == 1:
        return rows[0]
    return "`, `".join(rows[:-1]) + "` and `" + rows[-1]


def witness_values(d, w, p):
    """Every worked example of WITNESS.md's ring 8d section, from its block d, the frozen block w and
    disk.md's test load p (ring 8d item 7's computation). Returns (values, problems)."""
    v, probs = {}, []

    def want(ok, what):
        if not ok:
            probs.append(what)

    DISK, BUILD, I8042, LIVE, DAY, SEEDS = "disk", "0123456789abcdef", "i8042", "dd052b56e8cee593", "2026-12-10", (1, 2026121000)
    v["DRAFTSHA"] = HELD_OUT_DRAFT_SHA
    sizes = [n for _, n in d["DISKS"]]
    want(sizes == [131072, 488397168], "the block's DISKS are %r" % sizes)
    v["TWIN_N"], v["HP_N"] = "{:,}".format(sizes[0]), "{:,}".format(sizes[1])
    rows = []
    for seed in SEEDS:
        for k, (name, n) in enumerate(d["DISKS"]):
            ops = d["held_out"](seed, n)
            h = d["held_out_sha256"](seed, n)
            want(h == sha256(d["load_bytes"](ops)), "held_out_sha256(%d, %d) is not the load's hash" % (seed, n))
            pre, suf = ITEM5_PREFIX[(seed, k)]
            want(h.startswith(pre) and h.endswith(suf), "seed %d on %s hashes to %s, not item 5's" % (seed, name, h))
            past = sum(1 for op, lba, _ in ops if op != 2 and lba >= n)
            c = (len(ops), sum(1 for o in ops if o[0] == 0), sum(1 for o in ops if o[0] == 1),
                 sum(1 for o in ops if o[0] == 2), past)
            first = [(op, lba) for op, lba, _ in ops[:8]]
            rows.append("| `%d` | %s | %d | %d | %d | %d | %d | `%s` | `%r` |" % ((seed, name) + c + (h, first)))
    v["HOTABLE"] = "\n".join(rows)
    fixed = [len(p["load"](n)) for n in sizes]
    want(fixed == [186, 194], "the plan's loads have %r commands" % fixed)
    held = [d["OPS"]] * 2
    v["FIX0"], v["FIX1"] = str(fixed[0]), str(fixed[1])
    v["FIXEND"] = str(d["position"](fixed, 1, fixed[1]))
    prow = []
    for label, lengths in (("the plan's load", fixed), ("a held-out load", held)):
        for disk, i in ((0, 0), (0, lengths[0] - 1), (0, lengths[0]), (1, 0), (1, lengths[1] - 1), (1, lengths[1])):
            pos = d["position"](lengths, disk, i)
            want(d["where"](lengths, pos) == (disk, i), "where(position(%r)) is not its operation" % ((disk, i),))
            what = "its final image" if i == lengths[disk] else "operation %d" % i
            prow.append("| %s | `%r` | %s, %s | `%d` |" % (label, lengths, d["DISKS"][disk][0], what, pos))
    v["POSTABLE"] = "\n".join(prow)
    posbad = []
    for bad in ((held, 0, held[0] + 1), (held, 2, 0), (held, 0, -1)):
        try:
            d["position"](*bad)
            probs.append("position%r passed" % (bad,))
        except ValueError as exc:
            posbad.append("`position(%r, %d, %d)` raises `%s`" % (bad[0], bad[1], bad[2], exc))
    v["POSBAD"] = "; ".join(posbad)
    try:
        d["where"](held, sum(k + 1 for k in held))
        probs.append("where past the end passed")
    except ValueError as exc:
        v["WHEREBAD"] = str(exc)
    seed = SEEDS[0]
    twin_n, hp_n = sizes
    ops_t, ops_h = d["held_out"](seed, twin_n), d["held_out"](seed, hp_n)
    ct, rt, _ = p["model"](twin_n, ops_t)
    ch, rh, _ = p["model"](hp_n, ops_h)
    old_t, old_h = (ct, rt), (ch, rh)
    first_read = next(i for i, o in enumerate(ops_t) if i >= 1000 and o[0] == 0 and o[2] is None and o[1] < twin_n)
    first_past = next(i for i, o in enumerate(ops_t) if o[0] != 2 and o[1] >= twin_n)
    hp_read = next(i for i, o in enumerate(ops_h) if i >= 1000 and o[0] == 0 and o[1] < hp_n)

    def flipped(old, i):
        codes, reads = list(old[0]), list(old[1])
        b = bytearray(reads[i])
        b[17] ^= 1
        reads[i] = bytes(b)
        return codes, reads

    def coded(old, i, code):
        codes, reads = list(old[0]), list(old[1])
        codes[i] = code
        return codes, reads

    v["HREAD"] = str(hp_read)
    cases = [
        ("every answer and the image the same", [(ops_t, old_t, old_t, True), (ops_h, old_h, old_h, True)]),
        ("one bit of the read at operation %d flipped (the twin's size)" % first_read,
         [(ops_t, old_t, flipped(old_t, first_read), True)]),
        ("0 where the old driver answers 1, at operation %d (the twin's size)" % first_past,
         [(ops_t, old_t, coded(old_t, first_past, 0), True)]),
        ("every answer the same, one stray sector in the twin's image", [(ops_t, old_t, old_t, False)]),
        ("the twin's size the same; one bit of the read at operation %d flipped on the HP's size" % hp_read,
         [(ops_t, old_t, old_t, True), (ops_h, old_h, flipped(old_h, hp_read), True)]),
    ]
    drows = []
    for label, disks in cases:
        firsts = [d["first_difference"](o, a, b, same) for o, a, b, same in disks]
        pos = d["run_position"](held, firsts)
        if pos is None:
            cell, line = "`%r`" % (firsts,), "the check passes"
        else:
            cell = "`%r`" % (firsts,)
            line = "`%s`" % w["verdict_line"]("diverge", DISK, w["what_for"]("held-out", byte=pos))[0]
        drows.append("| %s | %s | `%r` | %s |" % (label, cell, pos, line))
    v["DIFFTABLE"] = "\n".join(drows)
    v["STRAYPOS"] = str(d["run_position"](held, [d["first_difference"](ops_t, old_t, old_t, False)]))
    v["HPPOS"] = str(d["position"](held, 1, hp_read))
    seed3 = {"n": 3, "sha256": SEED3_LINE.split()[2], "commit": "a6f78c3"}
    want([s for s in text(RECORDS[0]).split("\n") if s.startswith("seed 3 ")] == [SEED3_LINE],
         "the seed record's seed 3 line is not seed 3's")
    hpos = d["position"](held, 1, hp_read)
    fpos = d["position"](fixed, 0, 17)
    v["FPOS"] = str(fpos)
    wl = {"i8042 agree": w["part_line"](1, I8042, LIVE, "agree", "-", seed3, DAY),
          "disk agree": w["part_line"](2, DISK, BUILD, "agree", "-", seed3, DAY),
          "disk held-out": w["part_line"](3, DISK, BUILD, "diverge", w["what_for"]("held-out", byte=hpos), seed3, DAY)}
    v["REC3"] = "\n".join(wl.values())
    recs = w["parse_witness_record"]("```\n%s\n```\n" % v["REC3"])
    v["REC3PARSED"] = "\n".join(repr(r) for r in recs[1:])
    v["REC3TAKE"] = "%r and %r" % (w["take_allowed"](recs, I8042, LIVE), w["take_allowed"](recs, DISK, BUILD))
    want(w["take_allowed"](recs, I8042, LIVE) and not w["take_allowed"](recs, DISK, BUILD),
         "the take gate on a record with a disk diverge")
    v["REC3UNDO"] = w["undo_line"](recs, DISK, BUILD)
    v["REC3REFUSAL"] = w["take_refusal"](recs, DISK, BUILD)
    sf = w["seed_form_line"](3, {"n": 4, "sha256": seed3["sha256"][:-1] + "0", "commit": "a6f78c3"},
                             seed3["sha256"], 65536, DAY)
    unw = w["part_line"](2, DISK, BUILD, "unwitnessed", w["what_for"]("lines held-out", byte=hpos), seed3, DAY)
    take_cases = [("i8042 agree", [wl["i8042 agree"]]),
                  ("then disk agree", [wl["i8042 agree"], wl["disk agree"]]),
                  ("then disk diverge", [wl["i8042 agree"], wl["disk agree"], wl["disk held-out"]]),
                  ("then disk unwitnessed", [wl["i8042 agree"], unw]),
                  ("then a seed-form line", [wl["i8042 agree"], wl["disk agree"], sf])]
    trows = []
    for label, lines in take_cases:
        r = w["parse_witness_record"]("```\n%s```\n" % "".join(x + "\n" for x in lines))
        trows.append("| %s | %s | `%r` | `%r` | `%s` |" % (
            label, ", ".join("`%s`" % x for x in lines), w["take_allowed"](r, I8042, LIVE),
            w["take_allowed"](r, DISK, BUILD), w["undo_line"](r, DISK, BUILD)))
    v["TAKETABLE"] = "\n".join(trows)
    bad = [wl["disk agree"].replace("agree -", "diverge readback 17"),
           wl["disk agree"].replace("agree -", "diverge held-out op %d" % hpos),
           wl["disk agree"].replace("agree -", "diverge held-out hp %d" % hp_read),
           wl["disk agree"].replace("agree -", "diverge image %d" % d["OPS"])]
    brows = []
    for b in bad:
        one = None
        try:
            w["parse_witness_line"](b)
            probs.append("%r parsed by the frozen block" % b)
        except ValueError as exc:
            one = str(exc)
        try:
            w["parse_witness_record"]("```\n%s\n%s\n```\n" % (wl["i8042 agree"], b))
            probs.append("a record holding %r parsed" % b)
        except ValueError as exc:
            want(str(exc) == one, "a record holding %r is refused for another reason" % b)
        brows.append("| `%s` | `%s` |" % (" ".join(b.split(" ")[5:-4]), one))
    v["BADTABLE"] = "\n".join(brows)
    meas = w["measures_what"]({"median": 86, "worst": 89, "size": 900}, {"median": 86, "worst": 90, "size": 900})
    vcalls = [("agree", DISK, BUILD), ("diverge", DISK, w["what_for"]("door")),
              ("diverge", DISK, w["what_for"]("events", byte=fpos)),
              ("diverge", DISK, w["what_for"]("held-out", byte=hpos)), ("diverge", DISK, meas),
              ("diverge", DISK, w["what_for"]("rehearsal", boot="start")),
              ("unwitnessed", DISK, w["what_for"]("beats", n=2)),
              ("diverge", DISK, w["what_for"]("lines frozen", byte=fpos)),
              ("unwitnessed", DISK, w["what_for"]("lines held-out", byte=hpos))]
    vrows = []
    for outcome, slot, detail in vcalls:
        line, code = w["verdict_line"](outcome, slot, detail)
        want(w["parse_verdict"](line) == (outcome, slot, detail, code), "the verdict line %r does not parse back" % line)
        vrows.append('| `"%s", "%s", "%s"` | `%s` | %d |' % (outcome, slot, detail, line, code))
    v["VERDICTTABLE"] = "\n".join(vrows)
    for badv in ("witness: diverge disk readback 17", "witness: diverge disk held-out op %d" % hpos):
        try:
            w["parse_verdict"](badv)
            probs.append("%r parsed as a verdict" % badv)
        except ValueError:
            pass
    v["BADVERDICTS"] = ticks(["witness: diverge disk readback 17", "witness: diverge disk held-out op %d" % hpos])
    v["MEASWHAT"] = meas
    return v, probs


def disk_load_ns(plan_text):
    import parts
    py = [b for i, b in parts._fences(parts._section(plan_text, "Test load")) if i == "python"]
    if len(py) != 1:
        raise ValueError("disk.md's Test load holds %d python fences" % len(py))
    ns = {}
    exec(compile(py[0], "disk.md", "exec"), ns)
    return ns


def witness_doc_problems(witness_doc, plan_path):
    import parts
    t = text(witness_doc)
    try:
        frozen = [b for i, b in parts._fences(parts._section(t, "Parsing it cold")) if i == "python"]
        if len(frozen) != 1 or sha256(frozen[0].encode()) != WITNESS_FROZEN_BLOCK_SHA:
            return ["WITNESS.md's frozen 'Parsing it cold' block is not the frozen one (%d python fences)" % len(frozen)]
        section = witness_section(t)
        block = witness_block(section)
    except ValueError as exc:
        return [str(exc)]
    problems = []
    i = block.find("OPS = 4000\n")
    n, pin = HELD_OUT_SPAN
    if i < 0 or sha256(block[i:i + n].encode()) != pin:
        problems.append("the ring 8d block does not hold item 5's held-out draft byte for byte (from 'OPS = 4000')")
    if re.findall(r"^## ", section, re.M) != ["## "] or not section.startswith("## Ring 8d:"):
        problems.append("WITNESS.md's ring 8d section is not one level-2 section")
    w, d = {}, {}
    try:
        exec(compile(frozen[0], witness_doc, "exec"), w)
        exec(compile(block, witness_doc + ", ring 8d", "exec"), d)
        p = disk_load_ns(text(plan_path))
        v, probs = witness_values(d, w, p)
    except (ValueError, KeyError, TypeError, StopIteration, AttributeError, IndexError) as exc:
        return problems + ["WITNESS.md's ring 8d block does not run as its section says: %r" % exc]
    problems += probs
    ex = re.search(r"^### Worked examples\n.*?(?=^### |\Z)", section, re.S | re.M)
    ex = ex.group(0) if ex else ""
    for k, val in v.items():
        if val not in section:
            problems.append("WITNESS.md, ring 8d: %s, %r, is not in the section as the block gives it" % (k, val[:100]))
    if not ex:
        problems.append("WITNESS.md's ring 8d section has no 'Worked examples'")
    if not problems:
        say("WITNESS.md's ring 8d section read cold: one level-2 section; the frozen block unchanged; the ring 8d block "
            "in a dict of its own, holding item 5's held-out draft byte for byte; %d worked-example values reproduced "
            "(the held-out loads, the positions, the first difference, the records and the take gate, the refused "
            "shapes, the verdict lines)" % len(v))
    return problems


# --------------------------------------------------- test 1: disk.md -------

def bench_disk():
    spec = importlib.util.spec_from_file_location("bench_disk_8d", os.path.join(HERE, "bench-disk.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def identity_line(plan_text):
    """(index of the Identity section's first wholly-backticked line, its span)."""
    lines = plan_text.split("\n")
    start = next(i for i, l in enumerate(lines) if l == "## Identity")
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("## "):
            break
        m = re.fullmatch(r"`([^`]*)`", lines[i].strip())
        if m:
            return i, m.group(1)
    raise ValueError("disk.md's Identity holds no line that is one backticked span")


def plan_problems(plan_path):
    problems = []
    try:
        bd = bench_disk()
        plan = bd.read_plan(plan_path)
    except (ValueError, KeyError, OSError, StopIteration) as exc:
        return ["plans/parts/disk.md does not read cold: %s" % exc], None
    pt = plan["text"]
    for name, (n, pin, count) in LOAD_PINS.items():
        ld = plan["loads"].get(name, {})
        if ld.get("n") != n or ld.get("sha256") != pin or ld.get("pinned") != pin or len(ld.get("cmds", [])) != count:
            problems.append("the %s load is not n = %d, %d commands, hashing to %s" % (name, n, count, pin[:16]))
    if plan["margins"] != {"primary": 5, "worst": 5, "size": 5}:
        problems.append("the margins are %r" % plan["margins"])
    if plan["threshold"] != {"boots": 3, "sweeps": 3, "reads": 3, "disagreements": 0, "probation": 3}:
        problems.append("the threshold is %r" % plan["threshold"])
    if (plan["candidates"], plan["calls"]) != (2, 2):
        problems.append("candidates %r and calls %r, not 2 and 2 (W5)" % (plan["candidates"], plan["calls"]))
    m, v = plan["margins"], plan["verdict"]
    g = {"median": 120, "worst": 122, "size": 879}
    for part, want in (({"median": 86, "worst": 89, "size": 900}, "beats"),
                       ({"median": 114, "worst": 122, "size": 879}, "beats"),
                       ({"median": 115, "worst": 122, "size": 879}, "the generic stays"),
                       ({"median": 86, "worst": 128, "size": 879}, "beats"),
                       ({"median": 86, "worst": 129, "size": 879}, "the generic stays"),
                       ({"median": 86, "worst": 89, "size": 922}, "beats"),
                       ({"median": 86, "worst": 89, "size": 923}, "the generic stays")):
        got, lines = v(g, part, m)
        if got != want or len(lines) != 3:
            problems.append("the verdict rule on %r gave %r, want %r" % (part, got, want))
    both = plan["verdict_both"]([("twin", g, {"median": 86, "worst": 89, "size": 900}),
                                 ("hp", g, {"median": 115, "worst": 89, "size": 900})], m)
    if both[0] != "the generic stays" or len(both[1]) != 6:
        problems.append("verdict_both gives %r when the HP's boot does not beat" % (both[0],))
    try:
        i, span = identity_line(pt)
    except (ValueError, StopIteration) as exc:
        return problems + [str(exc)], plan
    lines = pt.split("\n")
    restored = "\n".join(lines[:i] + [lines[i].replace("`%s`" % span, "`%s`" % PLACEHOLDER)] + lines[i + 1:])
    if sha256(restored.encode()) != DISK_MD_SHA:
        problems.append("plans/parts/disk.md differs from item 5's in more than its Identity line")
    if span == PLACEHOLDER:
        if plan["identity"] is not None or not plan["placeholder"]:
            problems.append("the bench does not read the placeholder as no identity")
        state = "the marked placeholder, read as no identity yet"
    else:
        mm = IDENT_RE.fullmatch(span)
        if not mm or plan["identity"] != span:
            problems.append("the Identity line %r is not an identity the bench reads" % span)
        elif mm.group(1) != HP_CPU:
            problems.append("the identity's cpu is %s, not the HP's %s" % (mm.group(1), HP_CPU))
        elif mm.group(2) in (LPC_TRIPLE, TWIN_TRIPLE):
            problems.append("the identity's pci triple %s is the %s's, not an AHCI function of the HP"
                            % (mm.group(2), "LPC bridge" if mm.group(2) == LPC_TRIPLE else "twin"))
        state = "the HP's identity %s" % span
    if not problems:
        say("plans/parts/disk.md read cold: both loads hash to their pins (186 and 194 commands), margins 5, 5 and 5, "
            "threshold 3, 3, 3, 0 and 3, 2 candidates and 2 calls, the verdict rule worked through at its edges and "
            "verdict_both; its Identity line %s, and nothing else in it changed" % state)
    return problems, plan


# ------------------------------------------------ test 1: the fixtures -----

def fixture_problems(parts_doc):
    import parts8d
    problems = []
    try:
        _, g, f = parts8d.load8d(parts_doc)
    except (ValueError, OSError) as exc:
        return ["PARTS.md's ring 8d section does not load: %s" % exc]
    fates = sorted(x[len("disk-"):-len(".asm")] for x in os.listdir(FIX) if x.startswith("disk-") and x.endswith(".asm"))
    if fates != DISK_FATES:
        problems.append("stage8/fixtures/ holds the disk fates %r, not item 8's nineteen" % fates)
    d = os.path.join(WORK, "doc", "fixtures")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for fate in DISK_FATES:
        asm, bin_ = (os.path.join(FIX, "disk-%s.%s" % (fate, e)) for e in ("asm", "bin"))
        out = os.path.join(d, "disk-%s.bin" % fate)
        r = subprocess.run(["nasm", "-f", "bin", asm, "-o", out], capture_output=True, text=True)
        part = open(bin_, "rb").read()
        if r.returncode or open(out, "rb").read() != part:
            problems.append("disk-%s.bin is not what its .asm assembles to %s" % (fate, r.stderr[-200:]))
            continue
        try:
            fl = g["check_part"](part, "disk")
            if fl["name"] != fate:
                problems.append("disk-%s's name field is %r" % (fate, fl["name"]))
        except ValueError as exc:
            problems.append("disk-%s: the door refuses it for the disk slot: %s" % (fate, exc))
        for ns, slot, want in ((g, "i8042", "wrong slot"), (f, "disk", "bad header")):
            try:
                ns["check_part"](part, slot)
                problems.append("disk-%s passes the door asked for %s%s" % (fate, slot, "" if ns is g else " by the frozen block"))
            except ValueError as exc:
                if str(exc) != want:
                    problems.append("disk-%s asked for %s is %r, not %r" % (fate, slot, str(exc), want))
    shutil.rmtree(d, ignore_errors=True)
    liar = open(os.path.join(FIX, "disk-liar.bin"), "rb").read()
    try:
        g["check_part"](g["liar_stored"](liar), "disk")
        problems.append("the liar's torn write passes the door")
    except ValueError as exc:
        if str(exc) != "bad hash":
            problems.append("the liar's torn write is %r, not bad hash" % str(exc))
    good = open(os.path.join(FIX, "disk-good.bin"), "rb").read()
    gf = g["part_frame"](good, (3, 3, 3))
    big = g["part_frame"](b"\0" * (g["PART_MAX"] + 1), (1, 1, 1))
    bad_magic = bytearray(gf)
    bad_magic[36] ^= 0x20
    bad_body = bytearray(gf)
    bad_body[36 + g["PART_HEADER"]] ^= 0x01
    got = []
    for fb, slot in ((gf[:-1], "disk"), (big, "disk"), (g["part_frame"](good, (0, 3, 3)), "disk"),
                     (bytes(bad_magic), "disk"), (bytes(bad_body), "disk"), (gf, "i8042")):
        try:
            g["parse_frame"](fb, slot)
            got.append("accepted")
        except ValueError as exc:
            got.append(str(exc))
    if got != WHYS:
        problems.append("the install checks for the disk slot answer %r" % got)
    pf = g["parse_frame"](gf, "disk")
    if pf[0] != "part" or pf[2] != good or tuple(pf[3]) != (3, 3, 3):
        problems.append("disk-good's frame does not install in the disk slot with its threshold")
    if not problems:
        say("the nineteen disk fixtures reassembled byte for byte, each a disk part named for its fate; asked for i8042 "
            "each is 'wrong slot', and by the frozen block alone 'bad header'; the liar's torn write 'bad hash'; the "
            "install checks' six refusals for the disk slot, in order")
    return problems


# --------------------------------------------- test 1: the notes readers ----

def readers_problems(parts_doc):
    import parts8d
    problems = []
    _, g, _ = parts8d.load8d(parts_doc)
    d = os.path.join(WORK, "doc", "serial")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    notes = parts8d.HISTORY1 + ["molt i8042 count 7 21 4 0", "molt disk count 7 1 3 0",
                                "molt disk live " + "c" * 16, "molt boot 8 i8042 live disk live"]
    notes += g["finding_notes"](8, 2101, "wrote", "c" * 16) + ["molt healthy 8", "molt i8042 count 8 20 4 0"]
    chart = os.path.join(d, "chart.log")
    with open(chart, "w", encoding="utf-8") as fh:
        for i, n in enumerate(notes):
            fh.write("S8: sha256 ok\r\n" if i % 7 == 0 else "")
            fh.write(g["serial_of"](n) + "\r\n")
    r = subprocess.run([sys.executable, os.path.join(HERE, "parts8d.py"), "--serial", chart, "--parts", parts_doc],
                       capture_output=True, text=True, cwd=REPO, timeout=120)
    rows = g["table_of"](notes)
    if r.returncode != 0 or r.stdout.split("\n")[:len(rows)] != rows:
        problems.append("parts8d.py --serial on a chart of disk notes: exit %d, %r" % (r.returncode, r.stdout[:300]))
    for c in CHARTS:
        a = subprocess.run([sys.executable, os.path.join(HERE, "parts.py"), "--serial", c], capture_output=True,
                           text=True, cwd=REPO, timeout=120)
        b = subprocess.run([sys.executable, os.path.join(HERE, "parts8d.py"), "--serial", c, "--parts", parts_doc],
                           capture_output=True, text=True, cwd=REPO, timeout=120)
        if a.returncode != 0:
            problems.append("parts.py --serial %s exited %d" % (os.path.basename(c), a.returncode))
        if b.returncode != 0 or b.stdout != a.stdout:
            problems.append("parts8d.py --serial %s does not print what parts.py prints (exit %d)"
                            % (os.path.basename(c), b.returncode))
    shutil.rmtree(d, ignore_errors=True)
    if not problems:
        say("parts8d.py --serial reads a chart of disk notes (the new reasons and the six-word disagree among them), "
            "its table the block's; on the HP's two charts parts.py exits 0 and parts8d.py prints what it prints")
    return problems


# ---------------------------------------------- test 1: the refusals -------

FAKE_CLAUDE = """#!/usr/bin/env python3
import json, sys
with open(%r, "a", encoding="utf-8") as fh:
    fh.write(json.dumps(sys.argv) + "\\n")
sys.exit(1)
"""


def molt_problems(placeholder):
    molt = path_of("broker/molt.py")
    if molt != os.path.join(REPO, "broker", "molt.py"):
        say("the draft: %s (DISK_8D_DRAFT)" % os.path.relpath(molt, REPO))
    d = os.path.join(WORK, "doc", "molt")
    shutil.rmtree(d, ignore_errors=True)
    for sub in ("bin", "home"):
        os.makedirs(os.path.join(d, sub))
    calls = os.path.join(d, "claude-calls.jsonl")
    fake = os.path.join(d, "bin", "claude")
    with open(fake, "w", encoding="utf-8") as fh:
        fh.write(FAKE_CLAUDE % calls)
    os.chmod(fake, 0o755)
    clean = {k: v for k, v in os.environ.items() if "API_KEY" not in k.upper() and k != "ANTHROPIC_AUTH_TOKEN"
             and k != "CLAUDECODE"}
    clean.update(PATH=os.path.join(d, "bin") + os.pathsep + os.environ.get("PATH", ""), HOME=os.path.join(d, "home"))
    problems = []

    def grow(slot, extra, env, label):
        germ, wd = os.path.join(d, "germline." + label), os.path.join(d, "grow." + label)
        cmd = [sys.executable, molt, "--grow", slot, "--model", MODEL, "--germline", germ, "--workdir-grow", wd] + extra
        try:
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, cwd=REPO,
                               timeout=180)
            rc, out = p.returncode, p.stdout
        except subprocess.TimeoutExpired:
            rc, out = None, "(no answer in 180 s)"
        spawned = os.path.exists(calls)
        if spawned:
            os.remove(calls)
        return rc, out, spawned, os.path.exists(germ)

    stub = ["--backend-cmd", fake]
    for slot, names in (("disk", ("ANTHROPIC_API_KEY", "SOME_OTHER_API_KEY", "ANTHROPIC_AUTH_TOKEN")),
                        ("i8042", ("ANTHROPIC_API_KEY",))):
        for name in names:
            rc, out, spawned, _ = grow(slot, stub + ["--identity", TWIN_IDENTITY], dict(clean, **{name: "not-a-real-key"}),
                                       "key-%s-%s" % (slot, name.lower()))
            if rc != 3 or "refusing to run" not in out or name not in out or spawned:
                problems.append("--grow %s with %s set: exit %r, a backend %sspawned, %r"
                                % (slot, name, rc, "" if spawned else "not ", out[-200:]))
    if placeholder:
        cases = [("a real backend", []), ("a real backend, the twin's --identity", ["--identity", TWIN_IDENTITY]),
                 ("the stub, no --identity", stub),
                 ("the stub, a malformed --identity", stub + ["--identity", "cpu 306a9 pci 8086:2922:02"])]
        for k, (label, extra) in enumerate(cases):
            rc, out, spawned, made = grow("disk", extra, clean, "placeholder%d" % k)
            low = out.lower()
            if rc != 3 or "refus" not in low or "identity" not in low or spawned or made:
                problems.append("--grow disk with disk.md's placeholder, %s: exit %r, a backend %sspawned, the "
                                "germline %smade: %r" % (label, rc, "" if spawned else "not ", "" if made else "not ",
                                                         out[-300:]))
        what = ("with disk.md's placeholder, --grow disk refused for a real backend with or without --identity, and "
                "for a stub with no or a malformed --identity")
    else:
        what = "disk.md's Identity is filled, so no run that could reach a real backend is made here"
    shutil.rmtree(d, ignore_errors=True)
    if not problems:
        say("molt.py refuses the disk slot and i8042 under three key names, nothing spawned; %s; the fake claude "
            "was never called" % what)
    return problems


# ------------------------------------------------ test 2: the pipeline -----
#
# broker/molt.py --grow disk with the canned disk fixtures, on the twin's
# identity (disk.md's Identity is the placeholder until sitting 1; a canned or
# stub run may name the twin's with --identity, item 5). Every run has the fake
# claude first on PATH and a scratch HOME; a canned run must never call it.
#
# The contract this fixes for item 19, beside ring 8b's lines that molt.py
# already prints ("candidate <n>: asking", "candidate <n>: the door passed it,
# name <name>", "candidate <n>: the door refused it: <why>", "verdict: beats",
# "verdict: the generic stays"):
#   - each disk's bench line as stage8/bench-disk.py prints it, "bench: <disk>
#     disk, <n> sectors on port <p>, <c> commands, load sha256 <hex>; null
#     harness <k> instructions; generic <s> bytes; <t> s";
#   - "differential: " and bench-disk.py's describe() of the first difference,
#     or its "every code, every read and both final images identical";
#   - "measure: " and each line of disk.md's verdict_both, "<disk>: ...";
#   - every "rehearsal:" line of stage8/rehearse8d.py, run --with-live on both
#     ports (deviation 17), passed through;
#   - the germline entry germline/molt-<16 hex of the key's SHA-256>/, part.bin
#     and provenance.json ("key", "verdict"), or provenance.json alone;
#   - --max-calls N: at most N backend calls for the whole grow (W5);
#   - --collect answers "molt disk <identity>" from the germline with PARTS.md's
#     part frame, the threshold disk.md's (boots, sweeps, reads) and source 1,
#     and records the slot and the identity the guest sent (sitting 1 takes the
#     identity from that record).

RUN_NULL = 3                                                  # item 9's runs: the null harness
RUN_GENERIC = {"median": 120, "worst": 122, "size": 879}       # the old driver, net, and its size
RUN_PART = {"fast": {"median": 41, "worst": 43, "size": 792},
            "slow": {"median": 170, "worst": 172, "size": 808},
            "hang": {"median": 43, "worst": 45, "size": 808}}
SAME_DIFF = "differential: every code, every read and both final images identical"
RUN_DIFF = {"wrong": "differential: the twin disk, command 0 (block 1): the read's bytes differ",
            "stray": "differential: the twin disk's final image differs from the plan's model at LBA 40000 "
                     "(1 sector(s) shown: 40000)"}
BENCH_PORTS = (("twin", 1), ("hp", 0))                         # disk.md: the twin's size on port 1, the HP's on port 0
LIVE_STEPS = ("r-blank", "r-fetch", "r-take", "r-sweep", "r-turns", "r-seed")   # item 10, --with-live
HANG_FAIL = "rehearsal: FAIL r-sweep1: the part never returned"                  # item 10's hang run
THRESHOLD = (3, 3, 3)                                          # disk.md: boots, sweeps, reads
OTHER_IDENTITY = "cpu 000306a9 pci 8086:1c02:05"               # not the twin's, not the LPC bridge's
BOOT_RX = re.compile(r"^rehearsal: boot (r-[a-z0-9]+), [0-9.]+ s, (.*)$", re.M)
GROW_T_S = {"fast": 900, "hang": 900}                          # a rehearsal with live: 261 s (item 10)
GROW_T_DEFAULT_S = 300
COLLECT_PORT = 9999

STUB_SOURCE = """bits 64
default rel
        dd init, xfer, health
init:   ret
xfer:   xor eax, eax
        ret
health: xor eax, eax
        ret
"""


def run_stub(argv):
    """Stands in for `claude` in test 2's brief case: records its argv, prints a small flat part."""
    with open(argv[0], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(argv[1:]) + "\n")
    sys.stdout.write(STUB_SOURCE)
    return 0


def lines_of(out, prefix):
    return [l for l in out.splitlines() if l.startswith(prefix)]


def order_problems(label, out, words):
    at, p = -1, []
    for w in words:
        i = out.find(w, at + 1)
        if i < 0:
            p.append("%s: %r is missing, or out of order" % (label, w))
        else:
            at = i
    return p


def bench_line(disk, port):
    n, pin, count = LOAD_PINS[disk]
    return ("bench: %s disk, %d sectors on port %d, %d commands, load sha256 %s; null harness %d instructions; "
            "generic %d bytes; " % (disk, n, port, count, pin, RUN_NULL, RUN_GENERIC["size"]))


def germline_entry(germ, key):
    """(part bytes or None, provenance or None) of germline/molt-<16 hex>/, read as files."""
    d = os.path.join(germ, "molt-" + sha256(key.encode())[:16])
    prov = part = None
    try:
        with open(os.path.join(d, "provenance.json"), encoding="utf-8") as fh:
            prov = json.load(fh)
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(d, "part.bin"), "rb") as fh:
            part = fh.read()
    except OSError:
        pass
    return part, prov


class Pipeline:
    """Test 2's scratch folder, its fake claude and its molt.py runs."""

    def __init__(self, work, molt):
        self.work, self.molt = work, molt
        for sub in ("bin", "home"):
            os.makedirs(os.path.join(work, sub))
        self.calls = os.path.join(work, "claude-calls.jsonl")
        fake = os.path.join(work, "bin", "claude")
        with open(fake, "w", encoding="utf-8") as fh:
            fh.write(FAKE_CLAUDE % self.calls)
        os.chmod(fake, 0o755)
        self.env = {k: v for k, v in os.environ.items() if "API_KEY" not in k.upper()
                    and k not in ("ANTHROPIC_AUTH_TOKEN", "CLAUDECODE")}
        self.env.update(PATH=os.path.join(work, "bin") + os.pathsep + os.environ.get("PATH", ""),
                        HOME=os.path.join(work, "home"))

    def germ(self, label):
        return os.path.join(self.work, "germline." + label)

    def grow(self, label, extra, timeout):
        """(exit, output, the fake claude called) for molt.py --grow disk."""
        cmd = [sys.executable, self.molt, "--grow", "disk", "--identity", TWIN_IDENTITY, "--germline", self.germ(label),
               "--workdir-grow", os.path.join(self.work, "grow." + label)] + extra
        try:
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=self.env,
                               cwd=REPO, timeout=timeout)
            rc, out = p.returncode, p.stdout
        except subprocess.TimeoutExpired as exc:
            rc, out = None, (exc.stdout or b"").decode("utf-8", "replace") + "\n(no end in %d s)" % timeout
        print("\n".join("      | " + l for l in out.splitlines()), flush=True)
        called = os.path.exists(self.calls)
        if called:
            os.remove(self.calls)
        return rc, out, called

    def canned(self, fate, path=None):
        path = path or os.path.join(FIX, "disk-%s.bin" % fate)
        return self.grow(fate, ["--canned", path], GROW_T_S.get(fate, GROW_T_DEFAULT_S))


def measure_lines(plan, fate):
    _, lines = plan["verdict_both"]([(d, RUN_GENERIC, RUN_PART[fate]) for d, _ in BENCH_PORTS], plan["margins"])
    return ["measure: " + l for l in lines]


def boots_of(out):
    return BOOT_RX.findall(out)


def fast_problems(pl, plan, key):
    rc, out, called = pl.canned("fast")
    p = []
    if rc != 0:
        p.append("fast: exit %r, not 0" % rc)
    words = ["candidate 1: the door passed it, name fast", bench_line("twin", 1), bench_line("hp", 0), SAME_DIFF]
    words += measure_lines(plan, "fast")
    words += ["rehearsal: the part fast, ", "with dd052b56e8cee593 live", "rehearsal: PASS ", "verdict: beats"]
    p += order_problems("fast", out, words)
    if lines_of(out, "measure: ") != measure_lines(plan, "fast"):
        p.append("fast: the measures are %r" % lines_of(out, "measure: "))
    want = [("%s%d" % (s, port), "ok") for port in (1, 0) for s in LIVE_STEPS]
    if boots_of(out) != want:
        p.append("fast: the rehearsal's boots are %r, not %r" % (boots_of(out), want))
    part, prov = germline_entry(pl.germ("fast"), key)
    fast = open(os.path.join(FIX, "disk-fast.bin"), "rb").read()
    if part != fast or not prov or prov.get("verdict") != "beats" or prov.get("key") != key:
        p.append("fast: the germline does not hold disk-fast.bin under the twin's key with the verdict beats")
    if called:
        p.append("fast: the fake claude was called")
    return p, fast


def loser_problems(pl, plan, key, fate):
    """slow, wrong, stray and hang: 'the generic stays', each for its own reason; nothing stored."""
    rc, out, called = pl.canned(fate)
    p = []
    if rc != 1:
        p.append("%s: exit %r, not 1" % (fate, rc))
    words = ["candidate 1: the door passed it, name %s" % fate, bench_line("twin", 1)]
    if fate in RUN_DIFF:
        words += [RUN_DIFF[fate]]
        if bench_line("hp", 0) in out:
            p.append("%s: the HP's disk was benched after the twin's differential failed" % fate)
        if lines_of(out, "measure: "):
            p.append("%s: measured after its differential failed" % fate)
    else:
        words += [bench_line("hp", 0), SAME_DIFF] + measure_lines(plan, fate)
        if lines_of(out, "measure: ") != measure_lines(plan, fate):
            p.append("%s: the measures are %r" % (fate, lines_of(out, "measure: ")))
    if fate == "hang":
        words += ["with dd052b56e8cee593 live", HANG_FAIL]
        want = [("%s1" % s, "ok") for s in LIVE_STEPS[:3]]
        b = boots_of(out)
        if b[:3] != want or len(b) != 4 or b[3][0] != "r-sweep1" or b[3][1] == "ok":
            p.append("hang: the rehearsal's boots are %r, not r-blank1, r-fetch1 and r-take1 ok, then r-sweep1 "
                     "failing and no boot on port 0" % (b,))
    elif lines_of(out, "rehearsal:"):
        p.append("%s: rehearsed, though it never beat the bench" % fate)
    words += ["verdict: the generic stays"]
    p += order_problems(fate, out, words)
    part, prov = germline_entry(pl.germ(fate), key)
    if part is not None or not prov or prov.get("verdict") != "the generic stays" or prov.get("key") != key:
        p.append("%s: the germline holds a part, or no 'the generic stays' under the twin's key" % fate)
    if called:
        p.append("%s: the fake claude was called" % fate)
    return p


def liar_problems(pl, g, key):
    torn = os.path.join(pl.work, "disk-liar-stored.bin")
    with open(torn, "wb") as fh:
        fh.write(g["liar_stored"](open(os.path.join(FIX, "disk-liar.bin"), "rb").read()))
    rc, out, called = pl.canned("liar", torn)
    p = []
    if rc != 1:
        p.append("liar: exit %r, not 1" % rc)
    p += order_problems("liar", out, ["candidate 1: the door refused it: bad hash", "verdict: the generic stays"])
    if lines_of(out, "bench: ") or lines_of(out, "rehearsal:"):
        p.append("liar: benched or rehearsed after the door refused it")
    part, prov = germline_entry(pl.germ("liar"), key)
    if part is not None or not prov or prov.get("verdict") != "the generic stays":
        p.append("liar: the germline holds a part, or no 'the generic stays'")
    if called:
        p.append("liar: the fake claude was called")
    return p


def limit_problems(pl):
    """Two candidates at most (disk.md), and --max-calls binds the backend (W5)."""
    p = []
    wrong, fast = (os.path.join(FIX, "disk-%s.bin" % f) for f in ("wrong", "fast"))
    rc, out, called = pl.grow("twice", ["--canned", wrong, "--canned", wrong, "--canned", fast], GROW_T_DEFAULT_S)
    asked = re.findall(r"^candidate (\d+): asking", out, re.M)
    if rc != 1 or asked != ["1", "2"] or "candidate 3" in out or called:
        p.append("two canned wrongs then fast: exit %r, candidates asked %r: disk.md's two are not the limit" % (rc, asked))
    cap = os.path.join(pl.work, "stub.jsonl")
    stub = "%s %s --stub %s" % (sys.executable, os.path.abspath(__file__), cap)
    for n in (2, 1):
        if os.path.exists(cap):
            os.remove(cap)
        rc, out, called = pl.grow("stub%d" % n, ["--backend-cmd", stub, "--model", MODEL, "--max-calls", str(n)],
                                  GROW_T_DEFAULT_S)
        calls = [json.loads(l) for l in open(cap, encoding="utf-8")] if os.path.exists(cap) else []
        if rc != 1 or len(calls) != n or called:
            p.append("the stub with --max-calls %d: exit %r, %d backend call(s)%s" % (n, rc, len(calls),
                                                                                    ", the fake claude called" if called else ""))
            continue
        if n == 2:
            p += brief_problems(calls)
    return p


def brief_problems(calls):
    p = []
    try:
        a = calls[0]
        brief = a[a.index("--system-prompt") + 1]
        prompt = a[a.index("--") + 1]
        second = calls[1][calls[1].index("--") + 1]
    except (ValueError, IndexError):
        return ["the stub's argv has no --system-prompt or no -- before the prompt: %r" % calls[0][:8]]
    if a[0] != "-p" or a[a.index("--tools") + 1] != "" or a[a.index("--model") + 1] != MODEL:
        p.append("the backend's flags are not -p, no tools, the model: %r" % a[:8])
    if text(path_of("plans/parts/disk.md")) not in prompt:
        p.append("the prompt does not carry plans/parts/disk.md verbatim")
    import parts
    if parts.molt_key("disk", TWIN_IDENTITY) not in prompt:
        p.append("the prompt does not carry the twin's disk key")
    if "for this machine only" not in prompt or "for this machine only" not in brief:
        p.append("the brief and the prompt do not say the part is for this machine only")
    for words in ("### A part for the disk slot", "### ABI 3's service table, for the disk slot"):
        if words not in brief:
            p.append("the brief lacks PARTS.md's ring 8d %r" % words)
    if "differential" not in second:
        p.append("the second candidate's prompt does not carry the first's failure")
    return p


def ask(port, raw, t=30.0):
    """One connection: send raw, read to the close."""
    s = socket.create_connection(("127.0.0.1", port), timeout=t)
    try:
        s.sendall(raw)
        got = b""
        while True:
            b = s.recv(65536)
            if not b:
                return got
            got += b
    finally:
        s.close()


def collect(pl, germ, label, sends):
    """molt.py --collect on germ: each raw request sent in turn; (answers, record lines, output)."""
    record = os.path.join(pl.work, "collect.%s.jsonl" % label)
    cmd = [sys.executable, pl.molt, "--collect", "--port", str(COLLECT_PORT), "--record", record, "--germline", germ,
           "--image", os.path.join(OUT, "esp.img"), "--workdir", os.path.join(pl.work, "twin." + label),
           "--rehearsal-port", "9998"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=pl.env, cwd=REPO)
    out = []

    def drain():
        for line in p.stdout:
            out.append(line.decode("utf-8", "replace"))
    th = threading.Thread(target=drain, daemon=True)
    th.start()
    answers = []
    try:
        t_end = time.time() + 30
        while not any("listening on" in l for l in out):
            if time.time() > t_end or p.poll() is not None:
                raise RuntimeError("molt.py --collect did not listen: %r" % "".join(out)[-300:])
            time.sleep(0.1)
        for raw in sends:
            answers.append(ask(COLLECT_PORT, raw))
        t_end = time.time() + 10
        lines = []
        while time.time() < t_end:
            lines = [json.loads(l) for l in open(record, encoding="utf-8") if l.strip()] if os.path.exists(record) else []
            if len(lines) >= len(sends):
                break
            time.sleep(0.2)
    finally:
        p.terminate()
        try:
            p.wait(10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        th.join(5)
    return answers, lines, "".join(out)


def collect_problems(pl, g, fast):
    import broker
    p = []
    twin = g["request_frame"]("disk", TWIN_IDENTITY)
    other = g["request_frame"]("disk", OTHER_IDENTITY)
    i8042 = g["request_frame"]("i8042", TWIN_IDENTITY)
    question = broker.frame(b"is anyone there")
    runs = [("fast", pl.germ("fast"), [twin, other, i8042, question]),
            ("slow", pl.germ("slow"), [twin]),
            ("empty", os.path.join(pl.work, "germline.empty"), [twin])]
    os.makedirs(runs[2][1])
    got = {}
    for label, germ, sends in runs:
        try:
            got[label] = collect(pl, germ, label, sends)
        except (RuntimeError, OSError, ValueError) as exc:
            return ["--collect on the %s germline: %s" % (label, exc)]
    answers, lines, _ = got["fast"]
    if answers[0] != g["part_frame"](fast, THRESHOLD, 1):
        p.append("--collect: the twin's disk request is not answered with part_frame(disk-fast, (3, 3, 3), source 1)")
    else:
        kind, _, part, threshold, source = g["parse_frame"](answers[0], "disk")
        if (kind, part, tuple(threshold), source) != ("part", fast, THRESHOLD, 1):
            p.append("--collect: the answer does not parse back for the disk slot")

    def refusal(ans, words, what):
        try:
            r = g["parse_frame"](ans, "disk")
        except ValueError as exc:
            p.append("--collect, %s: not a frame (%s)" % (what, exc))
            return
        if r[0] != "refusal" or words not in r[1]:
            p.append("--collect, %s: %r, not a refusal saying %r" % (what, r[:2], words))
    refusal(answers[1], "no part grown for this machine", "another identity")
    refusal(answers[2], "no part grown for this machine", "i8042 asked on the disk entry's identity")
    if b"collecting" not in answers[3]:
        p.append("--collect: the question's answer is %r" % answers[3][:120])
    refusal(got["slow"][0][0], "the generic stays: this part did not beat it", "the slow germline")
    refusal(got["empty"][0][0], "no part grown for this machine", "an empty germline (sitting 1)")
    for label, ident, rec in (("fast", TWIN_IDENTITY, lines[0] if lines else {}),
                              ("fast", OTHER_IDENTITY, lines[1] if len(lines) > 1 else {}),
                              ("empty", TWIN_IDENTITY, (got["empty"][1] or [{}])[0])):
        if rec.get("slot") != "disk" or rec.get("identity") != ident:
            p.append("--collect on the %s germline: the record's slot and identity are %r and %r, not disk and %r"
                     % (label, rec.get("slot"), rec.get("identity"), ident))
    if os.path.exists(pl.calls):
        p.append("--collect ran the claude command")
    return p


def run_pipeline():
    d, why = draft_dir()
    if why:
        print("    - " + why)
        return 1
    molt, parts_doc = path_of("broker/molt.py"), path_of("stage8/PARTS.md")
    for q in (molt, parts_doc, path_of("plans/parts/disk.md")):
        if d and q.startswith(d):
            say("the draft: %s (DISK_8D_DRAFT)" % os.path.relpath(q, REPO))
    import parts8d
    import parts
    try:
        _, g, _ = parts8d.load8d(parts_doc)
        plan = bench_disk().read_plan(path_of("plans/parts/disk.md"))
    except (ValueError, KeyError, OSError, StopIteration) as exc:
        print("    - the pipeline cannot start: %s" % exc, flush=True)
        return 1
    work = os.path.join(WORK, "pipeline")
    shutil.rmtree(work, ignore_errors=True)
    pl = Pipeline(work, molt)
    key = parts.molt_key("disk", TWIN_IDENTITY)
    ok = True
    probs, fast = fast_problems(pl, plan, key)
    ok &= report(probs, "fast: the door, the bench on the twin's size on port 1 and the HP's on port 0, every code, "
                 "read and image identical, 41 and 43 against 120 and 122 and 792 bytes against 879 on both, the "
                 "rehearsal with dd052b56e8cee593 live on ports 1 and 0, 'beats', stored under the twin's key")
    for fate, what in (("slow", "slow: 170 and 172 against 120 and 122 on both disks, 'the generic stays', not "
                                "rehearsed, nothing stored"),
                       ("wrong", "wrong: the differential fails at the twin's command 0, block 1, a read's bytes; "
                                 "the HP's disk not benched; nothing stored"),
                       ("stray", "stray: every code and read identical, the final image differs at LBA 40000 alone; "
                                 "nothing stored"),
                       ("hang", "hang: beats the bench (43 and 45, 808 bytes), fails the rehearsal at r-sweep1, "
                                "chunk 499; nothing stored")):
        ok &= report(loser_problems(pl, plan, key, fate), what)
    ok &= report(liar_problems(pl, g, key), "liar: its torn write refused at the door, 'bad hash', never benched")
    ok &= report(limit_problems(pl), "two candidates at most; --max-calls 2 and 1 bind the stub backend; the brief "
                 "carries disk.md verbatim, the twin's key, PARTS.md's ring 8d contract and 'for this machine only'; "
                 "the second candidate told the first's failure")
    ok &= report(collect_problems(pl, g, fast), "--collect: the twin's disk request answered from the germline with "
                 "the part frame, (3, 3, 3), source 1; another identity, i8042, the slow entry and an empty germline "
                 "refused; the slot and identity recorded; the question answered; claude never run")
    say("the pipeline: %s" % ("as the plan says" if ok else "NOT as the plan says"))
    if ok:
        shutil.rmtree(work, ignore_errors=True)
    return 0 if ok else 1


# --------------------------------------------------------- test 1 ----------

def run_document():
    d, why = draft_dir()
    if why:
        print("    - " + why)
        return 1
    parts_doc = path_of("stage8/PARTS.md")
    witness_doc = path_of("stage8/WITNESS.md")
    plan_path = path_of("plans/parts/disk.md")
    for p in (parts_doc, witness_doc, plan_path):
        if p.startswith(DRAFT_ROOT) or (d and p.startswith(d)):
            say("the draft: %s (DISK_8D_DRAFT)" % os.path.relpath(p, REPO))
    os.makedirs(os.path.join(WORK, "doc"), exist_ok=True)
    ok = True
    ok &= report(parts_doc_problems(parts_doc), "PARTS.md's ring 8d section: parts8d.py --example exit 0; the frozen "
                 "parts.py --example exit 0 on the same document")
    ok &= report(witness_doc_problems(witness_doc, plan_path), "WITNESS.md's ring 8d section: as above")
    probs, plan = plan_problems(plan_path)
    ok &= report(probs, "plans/parts/disk.md: as above")
    ok &= report(fixture_problems(parts_doc), "the fixtures: as above")
    try:
        ok &= report(readers_problems(parts_doc), "the readers: as above")
    except (ValueError, OSError) as exc:
        ok &= report(["the readers cannot run: %s" % exc], "")
    placeholder = bool(plan and plan.get("placeholder"))
    ok &= report(molt_problems(placeholder), "the refusals: as above")
    if ok:
        shutil.rmtree(os.path.join(WORK, "doc"), ignore_errors=True)
    return 0 if ok else 1


def main(argv):
    if argv == ["--ports"]:
        return run_ports()
    if argv == ["--records"]:
        return run_records()
    if argv == ["--document"]:
        return run_document()
    if argv == ["--pipeline"]:
        return run_pipeline()
    if argv[:1] == ["--stub"] and len(argv) > 1:
        return run_stub(argv[1:])
    print("usage: checkmolt8d.py --ports | --records | --document | --pipeline")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
