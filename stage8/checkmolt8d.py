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
  --twin [a b c d e f g]
               test 3, shadow to live in the twin, with dd052b56e8cee593 live, under W7 (c) (the
               owner's word) and B1, B2, B4 and B5; all seven cases when none is named:
               (a) disk-good through both sittings of hp-day.py --slot disk --twin: sitting 1's
                   refused fetch, the identity from the broker's record, germos disk reset ok,
                   germos tco hold ok with TCO_TMR_HLT set and no reset, the stick pulled, the
                   restart; sitting 2's fetch, three shadow boots with whole sweeps, the take,
                   three live boots, probation 3/3; 0 flushes on the part's turn, 0 calls outside
                   a turn;
               (b) shadowwrite, offbyone, zapnb and jam each caught, repaired and demoted, the
                   old driver serving after; hangsweep through hp-day.py: the silence stop within
                   L + 1 s of the last answered poll (B1), then the watchdog's restart and
                   S8: recovery disk watchdog (deviation 1);
               (c) zapnote and farwrite take the unrepairable path: their notes, the remove line
                   raw and on the console, TCO_TMR_HLT set, no reset within 45 s; every stop of
                   hp-day.py (a damage line, an ERR: line, a closed line, an unanswered order,
                   silence, a reset loop) begins "Remove the GermOS stick now";
               (d) fault, keyfault, homefault and zaphang in a live probation turn, by W7 (c)'s
                   column: the recovery, or the refusal that writes nothing, with data behind the
                   zeroed header (B4), TCO_TMR_HLT set after it (B2) and no reset within 45 s;
               (e) misread: disagree, by W1;
               (f) seed 3's full-size disk on the new build, a truly blank full-size disk, a disk
                   from an earlier life, one blank and one damaged port, seed 3's first-boot cases;
               (g) stage8/dup8d.py on a synthetic HP-shaped container.
               Its contract for items 17, 18, 21 and 24 is above run_twin's helpers. Run after
               ./stage8/mkimage.sh and stage8/mkstick.py (the gate builds first).
  --pair RAN FAILS
               test 4, first: the gate is two commands on one commit, nothing run between them.
               The first command's record (--pair-record) passed, on HEAD now, the tree clean then
               and now, and its log header the last before this run's, and its "draft" null (it
               ran with DISK_8D_DRAFT unset: a draft never stands in for the closing gate, the
               orchestrator's ruling C of 11 December 2026); or tests 1, 2 and 3 (RAN) passed
               (FAILS 0) earlier in this same run on a clean tree, with DISK_8D_DRAFT unset.
  --pair-record RAN FAILS
               at the end of every run: when RAN is exactly tests 1, 2 and 3, writes
               stage8/out/gate-8d-first.json (HEAD, git status, FAILS, the run's log header, and
               "draft": DISK_8D_DRAFT's value, or null when it is unset or empty).
  --witness    test 4, the witness: molt.py --canned disk-fast on the twin's identity gives the
               brewed part and its provenance; while disk.md's Identity is the placeholder,
               broker/witness.py disk refuses a real run with or without --identity and a stub
               run with no or a malformed one; it agrees on disk-fast at held-out seed
               2026121102, the regrow through ring 8c's stub in json form (candidate 1 spent
               unassembled, candidate 2 disk-good in flat-body form: W5); and it catches three
               planted parts by their first failing check: the liar's torn write at the door,
               stray at events (the twin's final image), misread at held-out (the block's first
               read of LBA 34000). Its contract for item 20 is above its helpers. Run after
               ./stage8/mkimage.sh and stage8/mkstick.py (the gate builds first).
  --cage       test 4, the bodyguard: ring 8d's frozen paths (the gate, its checkers, disk.md, the
               disk bench, the rehearsal, the 38 fixture files, the four openings closed again,
               and items 22 and 23's HP-day tools once they exist) in PROTECTED, denied Write,
               Edit and ten mutating spellings, readable; the builder's files writable; the
               ring's commands allowed; the payload table 0 wrong, with rows for the new paths;
               DISK_8D_DRAFT unset. test-8d.sh then runs ring 8c's whole gate.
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
import struct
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

# plans/parts/disk.md as item 16 left it (item 5's, with ruling A's wait window in "Measures" and,
# at item 16's second run, the sentence naming that rule's limit), the placeholder in its Identity
# line. Item 5's was edb78789...b7bd; item 16's first run's 1ea91b22...d14f.
DISK_MD_SHA = "53a27291efa6a41ff52a386fedfbcedb85fd57b8897952bde989e9f066f00e83"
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

# Item 16's runs (stage8/out/item16-8d/rulingA.py), with ruling A's window: the wait opens at the
# first PxCI load after the issue, so what a driver runs before that load is work. Item 9's were
# 120 and 122 for the old driver, 41 and 43 fast, 170 and 172 slow, 43 and 45 hang.
RUN_NULL = 3                                                  # the null harness
RUN_GENERIC = {"median": 133, "worst": 135, "size": 879}       # the old driver, net, and its size
RUN_PART = {"fast": {"median": 42, "worst": 44, "size": 792},
            "slow": {"median": 171, "worst": 173, "size": 808},
            "hang": {"median": 44, "worst": 46, "size": 808}}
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
                 "read and image identical, 42 and 44 against 133 and 135 and 792 bytes against 879 on both, the "
                 "rehearsal with dd052b56e8cee593 live on ports 1 and 0, 'beats', stored under the twin's key")
    for fate, what in (("slow", "slow: 171 and 173 against 133 and 135 on both disks, 'the generic stays', not "
                                "rehearsed, nothing stored"),
                       ("wrong", "wrong: the differential fails at the twin's command 0, block 1, a read's bytes; "
                                 "the HP's disk not benched; nothing stored"),
                       ("stray", "stray: every code and read identical, the final image differs at LBA 40000 alone; "
                                 "nothing stored"),
                       ("hang", "hang: beats the bench (44 and 46, 808 bytes), fails the rehearsal at r-sweep1, "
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


# ------------------------------------ test 3: shadow to live in the twin ----
#
# The twin is ring 7c's (checkmetal.qemu_argv: the stick over xhci, the SATA
# disk, the cage), driven by ring 8a's human (checkmolt.Human8a: the monitor's
# keys, the serial capture) with ring 8b's serial socket. dd052b56e8cee593 is
# live in every case: the history's brewed i8042 part, in the home as
# part-i8042, with a notebook that says live and probation 3/3.
#
# The contract test 3 fixes (evaluation-first), for items 17, 18, 21 and 24,
# beside PARTS.md's ring 8d section (its lines, notes and words are read from
# its block, never retyped):
#   - a disk part in shadow or live loads with "S8: part disk <state> <sha16>",
#     and the boot note names both slots: "molt boot <n> i8042 live disk <state>";
#   - a finding is journaled as the block's finding_notes(), each mirrored raw as
#     a "molt: " line, and the boot then reaches "S8: healthy <n>" with the old
#     driver serving; the unrepairable path prints the block's REMOVE_LINE raw and
#     on the console, and halts with TCO1_CNT's TCO_TMR_HLT set;
#   - each W7 (c) refusal prints its ERR: line, then REMOVE_LINE, writes nothing,
#     and leaves TCO_TMR_HLT set (B2). Ring 8d item 13's probe: the twin's
#     TCO1_CNT reads 0x0000 after the firmware and again after a watchdog reset
#     until guest code halts it, so the bit read through the monitor
#     (0xcf8/0xcfc for PMBASE, then TCOBASE + 8) is the refusal's own halt;
#   - the obs page words from 0x368 (disk_flush_old, disk_flush_part,
#     disk_outside, part_nested, disk_serr) at the obs page that
#     "S7: obs page 0x..." names;
#   - stage8/hp-day.py, item 21, started only by this checker's start rule (below):
#       python3 stage8/hp-day.py --slot disk --sitting 1|2 --twin SOCK --log LOG
#           --germline DIR --witness-record REC --identity "<the twin's identity>"
#     With --twin, --identity stands in for disk.md's Identity line. It says once
#     "The silence limit is <L> s." (L at least 10 s), and in every phase where the
#     disk part can take a turn it stops within L + 1 s (B1) of the last answered
#     poll. Every stop but the planned end is a "day:" line that begins "Remove
#     the GermOS stick now"; that line or the day: lines after it name the live
#     USB and "hp-copy.sh --closing", and any Esc or "molt undo" comes after that
#     name; nothing is sent after the stop. In sitting 1 it says "The broker's
#     record is <path>." and the record's disk request carries a non-null
#     identity; it says the broker's refusal, "no part grown for this machine";
#     it asks "Pull the GermOS stick" and waits for the word pulled; it exits 0
#     after the restart. In sitting 2 it asks for the word take, as ring 8b's
#     day does, and its last day: line says probation 3/3; exit 0.
#   - stage8/dup8d.py, item 24:
#       python3 stage8/dup8d.py --container C --seed3-stick S3 --stick S4 --workdir W
#     exit 0 and a last line "dup8d: PASS", 1 and "dup8d: FAIL ...", or 2 and
#     "dup8d: refused ..."; one line naming the backup header, "ok" or "not
#     valid"; no note text; the container never written; no full-size file left
#     in W.

T3 = os.path.join(WORK, "twin")
LIVE_PART = os.path.join(HISTORY, "2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin")
LIVE_SHA16 = "dd052b56e8cee593"
N_TWIN, N_HP = 131072, 488397168
NOTES_FIRST, HOME_FIRST, PART_SECTORS = 2048, 34816, 32768
TRIGGER_LBA = 34000                     # item 8: the shadow triggers, the sweep's chunk 499 of 1,024
FARWRITE_LBA = 2049                     # item 8: farwrite's second write lands on note 1
UD2_AT = {"fault": 0x1b2, "keyfault": 0x1e9, "homefault": 0x1cf}   # item 8's judge.log
FIXTURE_TH = (1, 1, 1)                  # item 6's fixture table: every planted fixture but good
LPC_PMBASE = 0x8000F840                 # 00:1f.0, config 0x40, through 0xcf8 and 0xcfc
TCO_TMR_HLT = 1 << 11                   # TCO1_CNT, TCOBASE + 8 (PARTS.md, "The watchdog")
QUIET_S = 45.0                          # no reset within 45 s (plan, test 3 (c) and (d))
SWEEP_S = 60.0                          # ready to the sweep's end: about 15 s in a quiet twin (item 3)
FINDING_S = 20.0                        # a live write's Enter to its finding's notes
SILENCE_FLOOR_S = 10.0                  # the plan's floor on L
STOP_SLACK_S = 3.0                      # a damage line, an ERR: line or a closed line to the stop
B1_EARLY_S = 0.5                        # the stop may come this much before L, by the two clocks' rounding
STAMP_S = 0.002                         # hp-day.py's log stamps: milliseconds, truncated
STOP_WORDS = "Remove the GermOS stick now"
OLD_REFUSAL = b"no GermOS disk and no blank disk"   # loader.asm:1817-1821; a damaged refusal never reuses it (B5)
BOOT_SMP = 4
DAY_T_S = {1: 900, 2: 2400, "hangsweep": 900, "stop": 300}
QEMU_T_S = {1: 1200, 2: 3000, "hangsweep": 1200}
BASE_NOTES = ["the kettle wants descaling", "post the birthday card on monday", "the spare key is in the blue tin",
              "a long walk by the river at noon", "fix the squeaky hinge on the shed door"]
LIVE_NOTE = "a note typed on live boot %d"
TYPED1, TYPED2 = "the first note of this boot", "a note after the finding"
HOLD_READ_S = 5.0                       # into germos tco hold, the halt bit is read
PULL_WORD, TAKE_WORD = "pulled", "take"
T3_CASES = ("a", "b", "c", "d", "e", "f", "g")


def i8042_history(sha=LIVE_SHA16):
    """dd052b56 shadow over boots 1-3, taken, live and healthy over boots 4-6: probation 3/3."""
    n = ["molt i8042 shadow %s 3 1000 5000" % sha]
    for b in (1, 2, 3):
        n += ["molt boot %d i8042 shadow" % b, "molt healthy %d" % b, "molt i8042 count %d 400 2000 0" % b]
    n += ["molt i8042 count 3 400 2000 0", "molt i8042 live %s" % sha]
    for b in (4, 5, 6):
        n += ["molt boot %d i8042 live" % b, "molt healthy %d" % b, "molt i8042 count %d 30 0 0" % b]
    return n


def disk_notes(sha, live, th=FIXTURE_TH):
    """The disk slot installed in shadow at boot 7's threshold; live adds a healthy shadow boot 7 and the take."""
    n = ["molt disk shadow %s %d %d %d" % ((sha,) + tuple(th))]
    if live:
        n += ["molt boot 7 i8042 live disk shadow", "molt healthy 7", "molt i8042 count 7 0 0 0",
              "molt disk count 7 1 3 0", "molt disk count 7 1 3 0", "molt disk live %s" % sha]
    return n


def read_sec(path, lba, n=1):
    with open(path, "rb") as fh:
        fh.seek(lba * 512)
        return fh.read(n * 512).ljust(n * 512, b"\0")


def write_sec(path, lba, data):
    with open(path, "r+b") as fh:
        fh.seek(lba * 512)
        fh.write(data)


def plant(disk, notes, entries):
    """NOTEBOOK.md's records from sequence 1 and HOME.md's table and data, written by seek
    into a disk the build formatted. Never reads the whole disk: it may be 250 GB sparse."""
    import checknotes
    import checkplans
    if read_sec(disk, NOTES_FIRST)[:8] != b"NOTEBOOK" or read_sec(disk, HOME_FIRST)[:8] != b"GERMHOME":
        raise ValueError("the disk is not a formatted GermOS disk")
    with open(disk, "r+b") as fh:
        for k, t in enumerate(notes, 1):
            fh.seek((NOTES_FIRST + k) * 512)
            fh.write(checknotes.expected_record(k, t))
        fh.seek((NOTES_FIRST + len(notes) + 1) * 512)
        fh.write(bytes(512))
        table, nxt = bytearray(8 * 512), checkplans.DATA_FIRST
        for i, (name, blob) in enumerate(entries):
            rec = bytearray(checkplans.ENTRY)
            rec[0:len(name)] = name.encode()
            secs = (len(blob) + 511) // 512
            struct.pack_into("<IIII", rec, 0x20, len(blob), nxt, secs, 0)
            rec[0x30:0x50] = hashlib.sha256(blob).digest()
            table[i * checkplans.ENTRY:(i + 1) * checkplans.ENTRY] = rec
            fh.seek((HOME_FIRST + nxt) * 512)
            fh.write(blob.ljust(secs * 512, b"\0"))
            nxt += secs
        fh.seek((HOME_FIRST + 1) * 512)
        fh.write(bytes(table))


def notes_on(disk):
    import checknotes
    return checknotes.parse_notebook(read_sec(disk, NOTES_FIRST, PART_SECTORS))


def sectors_changed(a, b):
    import rehearse8d
    return rehearse8d.differing(a, b)


def snapshot(disk, snap):
    """A copy to compare with: a 64 MB disk copied; a full-size one duplicated sparse, never copied whole."""
    import rehearse8d
    if os.path.exists(snap):
        os.remove(snap)
    if os.path.getsize(disk) > N_TWIN * 512:
        rehearse8d.sparse_duplicate(disk, snap)
    else:
        shutil.copyfile(disk, snap)


def gpt_ok(disk, n):
    import rehearse8d
    return rehearse8d.gpt_problems(disk, n)


class Twin:
    """Test 3's twin: the frozen helpers pointed at this test's folder, one QEMU per run."""

    def __init__(self, work, stick, g):
        import checkmolt as cm
        import parts
        self.cm, self.parts, self.g = cm, parts, g
        self.work, self.stick = work, stick
        os.makedirs(work, exist_ok=True)
        cm.OUT = cm.MOLT_OUT = work
        cm.STICK = stick
        cm.MOLT_GERMLINE = os.path.join(work, "germline")
        cm.MOLT_TWIN = os.path.join(work, "twin")
        cm.point_molt_seams()
        cm.checkmetal.STICK = stick
        self.day_starts = []
        self.live = open(LIVE_PART, "rb").read()
        self.Human = self.human_class()

    # -- the QEMU command: the disks on their ports, serial on a socket and its log, the stick unpluggable
    def argv_for(self, disks, sock):
        real = self.cm.checkmetal.qemu_argv

        def argv(smp, disk, stick_copy, serial_path, t):
            a = real(smp, disks[0][0], stick_copy, serial_path)
            i = a.index("ide-hd,drive=d0,bus=ide.1")
            a[i] = "ide-hd,drive=d0,bus=ide.%d" % disks[0][1]
            for k, (path, port) in enumerate(disks[1:], 1):
                a[i + 1:i + 1] = ["-drive", "if=none,id=d%d,format=raw,file=%s" % (k, path),
                                  "-device", "ide-hd,drive=d%d,bus=ide.%d" % (k, port)]
            a[a.index("usb-storage,drive=stick")] = "usb-storage,drive=stick,id=stickdev"
            j = a.index("-serial")
            if os.path.exists(sock):
                os.remove(sock)
            a[j:j + 2] = ["-chardev", "socket,id=s0,path=%s,server=on,wait=off,logfile=%s" % (sock, serial_path),
                          "-serial", "chardev:s0"]
            return ["timeout", "-k", "5", t] + a
        return argv

    def human_class(self):
        cm, twin8d = self.cm, self

        class Human(cm.Human8a):
            sock_path = None
            sk = None

            def serial(self):
                return self.drv.serial_bytes()

            def io(self, width, port):
                self.drv._drain()
                self.drv.tell(b"i/%s 0x%x\n" % (width, port))
                buf, end = b"", time.time() + 5
                while time.time() < end:
                    buf += self.drv._drain(0.1)
                    m = re.search(rb"port[bwl]\[0x[0-9a-f]+\] = 0x([0-9a-f]+)", buf)
                    if m:
                        return int(m.group(1), 16)
                return None

            def tco(self):
                """(PMBASE, TCO1_CNT) through the monitor; TCO1_CNT None when it cannot be read."""
                self.drv._drain()
                self.drv.tell(b"o/w 0xcf8 0x%x\n" % LPC_PMBASE)
                time.sleep(0.2)
                pm = self.io(b"w", 0xCFC)
                base = (pm or 0) & 0xFF80
                return base, (self.io(b"h", base + 0x68) if base else None)

            def obs8d(self):
                m = re.findall(rb"S7: obs page 0x([0-9a-f]+)", self.serial())
                if not m:
                    raise ValueError("no obs page line on serial")
                words = struct.unpack("<5Q", self.drv.xp(int(m[-1], 16) + 0x368, 5, "g"))
                return dict(zip(("disk_flush_old", "disk_flush_part", "disk_outside", "part_nested", "disk_serr"),
                                words))

            def step(self, s):
                k, at = s[0], self.reads["at"]
                if k == "order":
                    if self.sk is None:
                        self.sk = socket.socket(socket.AF_UNIX)
                        self.sk.connect(self.sock_path)
                        threading.Thread(target=self.drain_sk, args=(self.sk,), daemon=True).start()
                    for b in s[1].encode() + b"\n":
                        self.sk.send(bytes([b]))
                        time.sleep(0.005)
                    return None
                if k == "seen":
                    _, rx, what = s
                    seg = self.serial()[self.reads["segments"][-1]:]
                    if not re.search(rx, seg):
                        return "this boot printed no %s" % what
                    return None
                if k == "tco":
                    self.reads[s[1]] = self.tco()
                    return None
                if k == "obs8d":
                    self.reads[s[1]] = self.obs8d()
                    return None
                if k == "quiet":
                    _, secs, label = s
                    pos = len(self.serial())
                    time.sleep(secs)
                    later = self.serial()[pos:]
                    self.reads[label] = later
                    if b"S7: alive" in later or cm.OVMF_START in later:
                        return "a reset within %.0f s of %s" % (secs, label)
                    return None
                if k == "day":
                    return twin8d.drive_day(self, *s[1:])
                return super().step(s)

            @staticmethod
            def drain_sk(sk):
                try:
                    while sk.recv(65536):
                        pass
                except OSError:
                    pass

            def run(self, *a, **kw):
                try:
                    return super().run(*a, **kw)
                finally:
                    if self.sk is not None:
                        self.sk.close()
        return Human

    def boot(self, tag, disks, steps, t=600, stick=None):
        """One QEMU, the steps, quit. (capture, reads, problems): the stick copy's tables judged."""
        cm = self.cm
        stick = stick or self.stick
        if not cm.ports_free():
            return b"", {}, ["%s: a port is held before the boot" % tag]
        cm.checkmetal.STICK = stick
        copy = cm.checkmetal.fresh_stick(os.path.join(self.work, "stick.%s.img" % tag))
        sock = os.path.join(self.work, "serial.%s.sock" % tag)
        serial = os.path.join(self.work, "serial.%s.txt" % tag)
        saved = (cm.boot_argv, cm.BOOT_T_S)
        cm.boot_argv, cm.BOOT_T_S = self.argv_for(disks, sock), t
        h = self.Human(self.parts)
        h.sock_path = sock
        say("--- boot %s: %s ---" % (tag, ", ".join("%s on port %d" % (os.path.relpath(d, REPO), p) for d, p in disks)))
        try:
            cap, reads, err = h.run(BOOT_SMP, disks[0][0], copy, steps, serial, tag)
        finally:
            cm.boot_argv, cm.BOOT_T_S = saved
        problems = [err] if err else []
        problems += cm.checkmetal.check_stick_tables_unchanged(copy, tag, stick)
        os.remove(copy)
        if not cm.ports_free():
            problems.append("%s: a port is still held after the boot" % tag)
        reads["capture"] = cap
        return cap, reads, problems

    # -- the disks
    def format(self, tag, n, port, stick=None):
        """A blank disk of n sectors, formatted by the build on its first boot."""
        disk = os.path.join(self.work, "disk.%s.img" % tag)
        if os.path.exists(disk):
            os.remove(disk)
        with open(disk, "wb") as fh:
            fh.truncate(n * 512)
        cap, _, p = self.boot(tag, [(disk, port)], [("ready", "ready"), ("sleep", 1.0)], stick=stick)
        want = b"S7: disk port %d %d notes %d home %d" % (port, n, NOTES_FIRST, HOME_FIRST)
        if not p and (want not in cap or b"S7: notebook formatted" not in cap):
            p.append("%s: the blank disk was not formatted on port %d (%r)" % (tag, port, want.decode()))
        return disk, p

    def base(self, tag, n, port, disk_part=None, live=False, stick=None):
        """A formatted disk with the base notes, dd052b56 live past probation, and the disk part
        (when given) installed in shadow, or taken and on probation (live)."""
        disk, p = self.format(tag, n, port, stick=stick)
        if p:
            return None, None, p
        notes = BASE_NOTES + i8042_history()
        entries = [("part-i8042", self.live)]
        sha = None
        if disk_part is not None:
            sha = self.parts.sha16(hashlib.sha256(disk_part).hexdigest())
            notes += disk_notes(sha, live)
            entries.append((self.g["home_name"]("disk"), disk_part))
        plant(disk, notes, entries)
        rows = self.g["table_of"](notes)
        # i8042's probation row counts every healthy live boot, so it reads 4/3 once boot 7 is planted.
        want = ["i8042 live %s" % LIVE_SHA16, "disagreements 0 probation %d/3" % (4 if live else 3)]
        if disk_part is not None:
            want += ["disk %s %s" % ("live" if live else "shadow", sha),
                     "disagreements 0 probation 0/%d" % self.g["PROBATION"]]
        if any(w not in rows for w in want) or notes_on(disk) != notes or \
                (disk_part is not None and self.g["on_probation"](notes, "i8042")):
            p.append("%s: the planted notebook reads %r by the ring 8d block, not %r" % (tag, rows, want))
        return disk, notes, p

    # -- hp-day.py, by the start rule
    def day_refusal(self, argv, sock):
        """Why this start of hp-day.py breaks the start rule, or None: only stage8/hp-day.py (or the draft's),
        only --twin on a socket this test serves under its folder, no port, the log and the record under it."""
        if argv[:2] != [sys.executable, path_of("stage8/hp-day.py")]:
            return "not stage8/hp-day.py"
        rest = argv[2:]
        opts = {rest[i]: rest[i + 1] for i in range(0, len(rest) - 1, 2)} if len(rest) % 2 == 0 else None
        if opts is None or set(opts) - {"--slot", "--sitting", "--twin", "--log", "--germline", "--witness-record",
                                         "--identity"}:
            return "an option this test does not give, or a port"
        root = os.path.realpath(self.work) + os.sep
        for o in ("--twin", "--log", "--witness-record", "--germline"):
            if not os.path.realpath(opts.get(o, "/")).startswith(root):
                return "%s is not under %s" % (o, os.path.relpath(self.work, REPO))
        if opts["--twin"] != sock or not os.path.exists(sock):
            return "--twin is not the socket this test is serving"
        if opts.get("--slot") != "disk" or opts.get("--identity") != TWIN_IDENTITY:
            return "not --slot disk on the twin's identity"
        return None

    def day_env(self):
        env = {k: v for k, v in os.environ.items() if "API_KEY" not in k.upper()
               and k not in ("ANTHROPIC_AUTH_TOKEN", "CLAUDECODE")}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return env

    def start_day(self, argv, sock):
        why = self.day_refusal(argv, sock)
        if why:
            raise RuntimeError("the start rule refuses this start of hp-day.py: " + why)
        self.day_starts.append(list(argv))
        p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             cwd=REPO, env=self.day_env(), text=True, start_new_session=True)
        out = []

        def reader():
            for line in p.stdout:
                out.append((time.time(), line.rstrip("\n")))
        th = threading.Thread(target=reader, daemon=True)
        th.start()
        return p, out, th

    def drive_day(self, h, argv, limit, result):
        """The step that runs hp-day.py beside the twin: the words it asks for, the stick pulled
        when it asks, a note typed on each boot that loaded the disk live, the halt bit read
        during germos tco hold. Ends when the day ends; result gets its exit and output."""
        # The day is a boot's first step, taken as soon as QEMU is spawned: its serial socket
        # appears a moment later. Wait for it (bounded), then apply the start rule unchanged.
        until = time.time() + 30.0
        while not os.path.exists(h.sock_path) and time.time() < until and h.proc.poll() is None:
            time.sleep(0.1)
        try:
            p, out, th = self.start_day(argv, h.sock_path)
        except RuntimeError as exc:
            return str(exc)
        log = argv[argv.index("--log") + 1]
        result.update(out=out, typed=[], hold=None, pulled=False, took=False)
        ready = h.serial().count(b"S7: keyboard ready")
        hold_at, seen = None, 0
        end = time.time() + limit
        try:
            while p.poll() is None and time.time() < end:
                for _, line in out[seen:]:
                    if "word %s" % TAKE_WORD in line and not result["took"]:
                        p.stdin.write(TAKE_WORD + "\n")
                        p.stdin.flush()
                        result["took"] = True
                    if "Pull the GermOS stick" in line and not result["pulled"]:
                        h.drv.tell(b"device_del stickdev\n")
                        time.sleep(1.0)
                        p.stdin.write(PULL_WORD + "\n")
                        p.stdin.flush()
                        result["pulled"] = True
                seen = len(out)
                ser = h.serial()
                n = ser.count(b"S7: keyboard ready")
                if n > ready:
                    ready = n
                    seg = ser[ser.rfind(b"S7: alive"):]
                    if re.search(rb"S8: part disk live [0-9a-f]{16}", seg):
                        time.sleep(1.0)
                        text_ = LIVE_NOTE % (len(result["typed"]) + 1)
                        h.step(("keys", text_ + "\n"))
                        result["typed"].append(text_)
                if hold_at is None and os.path.exists(log) and "> germos tco hold" in open(log, encoding="utf-8",
                                                                                         errors="replace").read():
                    hold_at = time.time()
                if hold_at and result["hold"] is None and time.time() - hold_at > HOLD_READ_S:
                    result["hold"] = h.tco()
                time.sleep(0.2)
        finally:
            if p.poll() is None:
                try:
                    os.killpg(p.pid, 15)
                except OSError:
                    pass
                result["killed"] = True
            try:
                p.wait(timeout=15)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, 9)
                p.wait()
            th.join(5)
            result["rc"] = p.returncode
            h.offset = len(h.serial())          # the steps after the day read from here
            h.reads["at"]["day_end"] = time.time()
        return None


def day_log(path):
    """hp-day.py's --twin log as [(epoch, text)]: its own day: lines, '> ' sends, and every line it read."""
    import datetime
    out = []
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return out
    for l in lines:
        m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}) (.*)$", l)
        if m:
            out.append((datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S.%f").timestamp(), m.group(2)))
    return out


def silence_limit(log):
    for _, t in log:
        m = re.search(r"The silence limit is (\d+(?:\.\d+)?) s\.", t)
        if m:
            return float(m.group(1))
    return None


def stop_problems(label, log, after_t, exits):
    """A stop by the contract: the first day: line after after_t that names the stop words, or says
    STOPPED, begins with the stop words; it or the day: lines after it name the live USB and
    hp-copy.sh --closing, any Esc or molt undo after that; nothing sent after it; hp-day.py exited 1.
    Returns (problems, the stop's time)."""
    p = []
    after_t -= STAMP_S                  # the log's stamps are truncated to the millisecond
    days = [(t, x[len("day: "):]) for t, x in log if x.startswith("day: ") and t >= after_t]
    at_stop = [i for i, (_, x) in enumerate(days) if STOP_WORDS in x or "STOPPED" in x]
    if not at_stop or not days[at_stop[0]][1].startswith(STOP_WORDS):
        return ["%s: the day's stop is %r, not a day: line beginning %r"
                % (label, days[at_stop[0]][1] if at_stop else None, STOP_WORDS)], None
    days = days[at_stop[0]:]
    t_stop = days[0][0]
    rest = " ".join(x for _, x in days)
    at = rest.find("hp-copy.sh --closing")
    if "live USB" not in rest or at < 0:
        p.append("%s: the stop does not say to boot the live USB and run hp-copy.sh --closing first" % label)
    for w in ("Esc", "molt undo"):
        i = rest.find(w)
        if i >= 0 and (at < 0 or i < at):
            p.append("%s: %r is offered before the closing check" % (label, w))
    sent = [x for t, x in log if t > t_stop and x.startswith("> ")]
    if sent:
        p.append("%s: hp-day.py sent %r after its stop" % (label, sent[:3]))
    if exits != 1:
        p.append("%s: hp-day.py exited %r after a stop in the twin, not 1" % (label, exits))
    return p, t_stop


ANSWER_RE = re.compile(r"order: count \d+ \d+ \d+$")   # at a line's end: a typed key's raw echo may come first


def answered_polls(log):
    return [t for t, x in log if ANSWER_RE.search(x)]


def poll_gaps(log):
    """The gaps between answered polls within one boot. A restart ("order: restart") or a boot
    ("S7: alive") between two answers starts the count again: no poll can be answered while the
    machine restarts, and L bounds the silence only where the disk part can take a turn (item 15's
    correction: a whole-log rule would make L at least three restarts long)."""
    gaps, last = [], None
    for t, x in log:
        if x.endswith("S7: alive") or x == "order: restart":
            last = None
        elif ANSWER_RE.search(x):
            if last is not None:
                gaps.append(t - last)
            last = t
    return gaps


def witness_record(path, sha, day="2026-12-11"):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# A scratch witness record (ring 8d test 3)\n\n```\nwitness 1 disk %s agree - seed 3 a6f78c3 %s\n```\n"
                 % (sha, day))


def germline_with(t, root, part):
    import molt
    import parts
    key = parts.molt_key("disk", TWIN_IDENTITY)
    molt.part_write(root, key, {"key": key, "verdict": "beats", "sha256": hashlib.sha256(part).hexdigest(),
                                "name": part[32:48].rstrip(b"\0").decode()}, part)
    return root


def fixture_bytes(fate):
    return open(os.path.join(FIX, "disk-%s.bin" % fate), "rb").read()


def segment_lines(cap):
    return [l for l in cap.decode("latin-1").replace("\r", "").split("\n")]


def raw_has(cap, line):
    return any(l.endswith(line) for l in segment_lines(cap))


def boot_problems(label, cap, n_ready=1):
    """No exception, no ERR:, no recovery, one boot: the old driver served the rest of it."""
    p = []
    bad = re.findall(rb"(?:ERR:|exception|S8: recovery|S8: Remove)[^\r\n]*", cap)
    if bad:
        p.append("%s: the guest said %r" % (label, bad[0].decode("latin-1")))
    if cap.count(b"S7: keyboard ready") != n_ready:
        p.append("%s: %d ready lines, not %d" % (label, cap.count(b"S7: keyboard ready"), n_ready))
    return p


def obs_problems(label, obs, flushed):
    p = []
    if obs is None:
        return ["%s: the obs page words were not read" % label]
    for w in ("disk_flush_part", "disk_outside", "part_nested"):
        if obs[w]:
            p.append("%s: obs %s is %d, not 0" % (label, w, obs[w]))
    if flushed and obs["disk_flush_old"] < 1:
        p.append("%s: obs disk_flush_old is 0 after a flush" % label)
    return p


def halt_problems(label, reads, key="tco"):
    base, cnt = reads.get(key, (None, None))
    if cnt is None:
        return ["%s: TCO1_CNT could not be read through the monitor (PMBASE %r)" % (label, base)]
    if not cnt & TCO_TMR_HLT:
        return ["%s: TCO1_CNT reads 0x%04x: TCO_TMR_HLT is clear, so the halt was not left set" % (label, cnt)]
    return []


def console_text(reads, label):
    import checktrials
    s = reads.get(label)
    if not s:
        return ""
    rows = checktrials.conv_rows(s["conversation"], s["obs"])
    return " ".join(rows) + " " + s["app"].decode("latin-1", "replace")


# -- (b), (c), (d), (e): one planted case on the twin's own disk -------------

SHADOW_FATES = {"shadowwrite": "wrote", "misread": "read"}               # at TRIGGER_LBA
LIVE_FATES = {"offbyone": ("wrote", 0), "zapnb": ("wrote", NOTES_FIRST), "jam": ("failed", 0)}   # 0: the note's own
UNREPAIRABLE = {"zapnote": -1, "farwrite": FARWRITE_LBA}                 # -1: the note before the new one
RESTARTS = ("fault", "keyfault", "homefault", "zaphang")


def planted_case(tw, fate, port=1):
    g = tw.g
    part = fixture_bytes(fate)
    sha = tw.parts.sha16(hashlib.sha256(part).hexdigest())
    live = fate not in SHADOW_FATES
    disk, notes, p = tw.base("p-" + fate, N_TWIN, port, part, live)
    if p:
        return p
    snap = disk + ".before"
    snapshot(disk, snap)
    boot = 8 if live else 7
    boot_note = "molt boot %d i8042 live disk %s" % (boot, "live" if live else "shadow")
    k = len(notes)
    L = NOTES_FIRST + k + 2                         # the boot note at k + 1, the first typed note at k + 2
    head = [("ready", "ready"),
            ("seen", rb"S8: part disk %s %s\r\n" % (b"live" if live else b"shadow", sha.encode()),
             "'S8: part disk ... %s'" % sha),
            ("seen", rb"S8: part i8042 live %s\r\n" % LIVE_SHA16.encode(), "'S8: part i8042 live %s'" % LIVE_SHA16)]
    health = ("await", rb"S8: healthy %d\r\n" % boot, tw.parts.HEALTH_S + tw.cm.HEALTH_SLACK_S, "healthy", "ready")
    t0 = time.time()
    try:
        if fate in SHADOW_FATES:
            what = SHADOW_FATES[fate]
            want = g["finding_notes"](boot, TRIGGER_LBA, what, sha)
            # The finding's notes stop the sweep, so its two molt: lines come before the sweep line.
            steps = head + [("await", re.escape(g["serial_of"](want[1]).encode()), SWEEP_S, "found", "ready"),
                            ("await", rb"S8: sweep disk \d+ \d+\r\n", SWEEP_S, "sweep", "ready"),
                            ("keys", TYPED2 + "\n"), ("sleep", tw.cm.WORD_S), health, ("sleep", 1.0), ("obs8d", "obs")]
            cap, reads, p = tw.boot(fate, [(disk, port)], steps)
            if p:
                return p
            p += boot_problems(fate, cap)
            new = notes_on(disk)[k:]
            exp = [boot_note] + want + [TYPED2, "molt healthy %d" % boot]
            if new[:-1] != exp or not re.fullmatch(r"molt i8042 count %d \d+ \d+ 0" % boot, new[-1] if new else ""):
                p.append("%s: the new notes are %r, not %r and the i8042 count" % (fate, new, exp))
            changed = sectors_changed(snap, disk)
            new_secs = set(range(NOTES_FIRST + k + 1, NOTES_FIRST + k + 1 + len(new)))
            if set(changed) - new_secs:
                p.append("%s: the disk changed outside the new notes, at LBA %s (LBA %d is the trigger's, written "
                         "back)" % (fate, sorted(set(changed) - new_secs)[:8], TRIGGER_LBA))
            p += obs_problems(fate, reads.get("obs"), flushed=True)
            say_ok = "%s: shadow boot %d, '%s' then '%s'; LBA %d as before; '%s' typed after, the health mark" % (
                fate, boot, want[0], want[1], TRIGGER_LBA, TYPED2)
        elif fate in LIVE_FATES:
            what, lba = LIVE_FATES[fate]
            want = g["finding_notes"](boot, lba or L, what, sha)
            steps = head + [("keys", TYPED1 + "\n"),
                            ("await", re.escape(g["serial_of"](want[1]).encode()), FINDING_S, "found", None),
                            ("keys", TYPED2 + "\n"), ("sleep", tw.cm.WORD_S), health, ("sleep", 1.0), ("obs8d", "obs")]
            cap, reads, p = tw.boot(fate, [(disk, port)], steps)
            if p:
                return p
            p += boot_problems(fate, cap)
            new = notes_on(disk)[k:]
            exp = [boot_note, TYPED1] + want + [TYPED2, "molt healthy %d" % boot]
            if new[:-1] != exp or not re.fullmatch(r"molt i8042 count %d \d+ \d+ 0" % boot, new[-1] if new else ""):
                p.append("%s: the new notes are %r, not %r and the i8042 count" % (fate, new, exp))
            if [n for n in new if n.startswith("molt disk count")]:
                p.append("%s: a count note for the disk after its demotion" % fate)
            changed = sectors_changed(snap, disk)
            new_secs = set(range(NOTES_FIRST + k + 1, NOTES_FIRST + k + 1 + len(new)))
            if set(changed) - new_secs:
                p.append("%s: the disk changed outside the new notes, at LBA %s" % (fate, sorted(set(changed) - new_secs)[:8]))
            p += obs_problems(fate, reads.get("obs"), flushed=True)
            say_ok = "%s: live boot %d, '%s' then '%s', repaired; '%s' typed after, the health mark" % (
                fate, boot, want[0], want[1], TYPED2)
        elif fate in UNREPAIRABLE:
            lba = UNREPAIRABLE[fate]
            lba = L - 1 if lba < 0 else lba
            want = g["finding_notes"](boot, lba, "wrote", sha)
            steps = head + [("keys", TYPED1 + "\n"), ("sleep", tw.cm.WORD_S),
                            ("await", re.escape(g["REMOVE_LINE"].encode()) + rb"\r\n",
                             tw.parts.HEALTH_S + tw.cm.HEALTH_SLACK_S, "remove", "ready"),
                            ("sleep", 1.0), ("tco", "tco"), ("obs8d", "obs"), ("surfaces", "console"),
                            ("quiet", QUIET_S, "after")]
            cap, reads, p = tw.boot(fate, [(disk, port)], steps)
            if p:
                return p
            import checknotes
            for i, (l_, t) in enumerate(((L, TYPED1), (L + 1, want[0]), (L + 2, want[1]))):
                if read_sec(disk, l_) != checknotes.expected_record(k + 2 + i, t):
                    p.append("%s: LBA %d does not hold the note %r" % (fate, l_, t))
            if g["valid_record"](read_sec(disk, L + 3), k + 5):
                p.append("%s: a note after the demotion, at LBA %d" % (fate, L + 3))
            # Earlier notes unchanged: the boot's own notes, and the damage the fixture left, alone.
            changed = sectors_changed(snap, disk)
            damage = {L - 1: bytes(512)} if fate == "zapnote" else {
                FARWRITE_LBA: checknotes.expected_record(k + 2, TYPED1)}
            if set(changed) - {L - 1, L, L + 1, L + 2} - set(damage) or \
                    any(read_sec(disk, x) != b for x, b in damage.items()):
                p.append("%s: the disk changed at LBA %s; only the boot's notes and the fixture's damage at %s may"
                         % (fate, sorted(changed)[:8], sorted(damage)))
            for w in want:
                if not raw_has(cap, g["serial_of"](w)):
                    p.append("%s: no '%s' on serial" % (fate, g["serial_of"](w)))
            if not raw_has(cap, g["REMOVE_LINE"]) or STOP_WORDS not in console_text(reads, "console"):
                p.append("%s: the remove line is not on serial and on the console" % fate)
            if re.search(rb"S8: healthy|ERR:|exception", cap):
                p.append("%s: a health mark, an ERR: line or an exception on the unrepairable path" % fate)
            p += halt_problems(fate, reads)
            p += obs_problems(fate, reads.get("obs"), flushed=True)
            say_ok = ("%s: live boot %d; at the health mark '%s' then '%s'; the remove line on serial and the console; "
                      "TCO_TMR_HLT set; no reset within %d s" % (fate, boot, want[0], want[1], QUIET_S))
        else:
            p = restart_case(tw, fate, disk, snap, port, sha, boot, boot_note, k, L, head)
            say_ok = None
        if not p and say_ok:
            say(say_ok)
        if fate not in ("keyfault",):
            p += ["%s: %s" % (fate, x) for x in gpt_ok(disk, N_TWIN)]
        return p
    finally:
        tw.timings.append("%s %.0f s" % (fate, time.time() - t0))
        if os.path.exists(snap):
            os.remove(snap)


def restart_case(tw, fate, disk, snap, port, sha, boot, boot_note, k, L, head):
    """(d): the fixture dies in a live probation turn; the watchdog restarts the twin (one QEMU,
    so the evidence survives); the next boot recovers (fault) or refuses (keyfault, homefault,
    zaphang), writing nothing, the TCO halted and no reset within 45 s."""
    g, cm = tw.g, tw.cm
    steps = list(head) + [("keys", TYPED1 + "\n", "typed1")]
    if fate in UD2_AT:
        blame = g["blame_line"](6, "disk", UD2_AT[fate])      # PARTS.md's rule: the offset in 8 hex digits
        steps.append(("await", re.escape(blame.encode()) + rb"\r\n", 10.0, "fault", "typed1"))
    steps.append(("banner", cm.RESET_S, "reset", "typed1"))
    if fate == "fault":
        steps += [("await", rb"S8: recovery disk watchdog\r\n", cm.RECOVER_S, "recovered", "reset"),
                  ("ready", "r2"), ("keys", TYPED2 + "\n"), ("sleep", cm.WORD_S)]
    else:
        refusal = {"keyfault": g["choose"]([(port, "damaged")])[1], "homefault": g["ERR_HOME"],
                   "zaphang": g["ERR_NOTEBOOK"]}[fate]
        steps += [("await", re.escape(refusal.encode()) + rb"\r\n", cm.RECOVER_S + 10, "refused", "reset"),
                  ("await", re.escape(g["REMOVE_LINE"].encode()) + rb"\r\n", 5.0, "remove", "refused"),
                  ("sleep", 1.0), ("tco", "tco"), ("quiet", QUIET_S, "after")]
    behind_before = behind(g, disk)
    cap, reads, p = tw.boot(fate, [(disk, port)], steps, t=900)
    if p:
        return p
    seg = cap[reads["segments"][-1]:]
    changed = sectors_changed(snap, disk)
    boot_sec = NOTES_FIRST + k + 1
    if fate == "fault":
        new = notes_on(disk)[k:]
        exp = [boot_note, "molt disk demoted %s watchdog" % sha, TYPED2]
        if new != exp:
            p.append("fault: the new notes are %r, not %r (the faulting write never landed)" % (new, exp))
        if re.search(rb"ERR:|exception|S8: part", seg):
            p.append("fault: the recovery boot printed an ERR:, an exception or loaded a part")
        if not p:
            say("fault: '%s', the watchdog's restart, 'S8: recovery disk watchdog', the demotion; '%s' typed on the "
                "recovery boot" % (blame, TYPED2))
        return p
    damage = {"keyfault": (0, 1), "homefault": (HOME_FIRST,), "zaphang": (NOTES_FIRST,)}[fate]
    import checknotes
    if set(changed) != set(damage) | {boot_sec} or any(changed[d] != bytes(512) for d in damage) or \
            changed.get(boot_sec) != checknotes.expected_record(k + 1, boot_note):
        p.append("%s: the disk differs from before the boot at LBA %s, not exactly the boot note at %d and the "
                 "damage at %s: the refusal wrote, or the damage is not the fixture's" % (fate, sorted(changed)[:8],
                                                                                         boot_sec, list(damage)))
    after = behind(g, disk)
    if fate == "zaphang" and not (behind_before[0] and after[0]):
        p.append("zaphang: no valid record in the notebook's sectors 1 to 63 (B4)")
    if fate == "homefault" and not (behind_before[1] and after[1]):
        p.append("homefault: the home table's sectors 1 to 8 hold no non-zero byte (B4)")
    if re.search(rb"S8: part|molt: |S7: keyboard ready|S7: notebook formatted|S7: gpt written", seg):
        p.append("%s: the refusing boot went on: a part, a note, a format or the ready line" % fate)
    if g["ERR_TCO"].encode() in seg:
        p.append("%s: '%s' after the refusal" % (fate, g["ERR_TCO"]))
    if OLD_REFUSAL in seg:
        p.append("%s: the refusal reuses the old line %r (B5)" % (fate, OLD_REFUSAL.decode()))
    p += halt_problems(fate, reads)
    if not p:
        say("%s: %sthe watchdog's restart, then '%s', the remove line, the disk as the damage left it, "
            "TCO_TMR_HLT set, no reset within %d s" % (fate, ("'%s', " % blame) if fate in UD2_AT else "",
                                                       re.search(rb"ERR: [^\r\n]*", seg).group(0).decode(), QUIET_S))
    return p


def behind(g, disk):
    """B4: (a valid record in the notebook's sectors 1 to 63, a non-zero byte in the home's table)."""
    nb = read_sec(disk, NOTES_FIRST, 64)
    rec = any(g["valid_record"](nb[k * 512:(k + 1) * 512], k) for k in range(1, 64))
    return rec, any(read_sec(disk, HOME_FIRST + 1, 8))


# -- (a) and the hangsweep: hp-day.py --twin over both sittings --------------

def day_argv(tw, sitting, sock, log, germ, rec):
    return [sys.executable, path_of("stage8/hp-day.py"), "--slot", "disk", "--sitting", str(sitting), "--twin", sock,
            "--log", log, "--germline", germ, "--witness-record", rec, "--identity", TWIN_IDENTITY]


def hp_day_ready():
    r = subprocess.run([sys.executable, path_of("stage8/hp-day.py"), "--help"], capture_output=True, text=True,
                       cwd=REPO, timeout=60)
    if r.returncode != 0 or "--slot" not in r.stdout or "--sitting" not in r.stdout:
        return "hp-day.py --help does not list --slot and --sitting (plan item 21)"
    return None


def case_a(tw):
    g, cm, p = tw.g, tw.cm, []
    good = fixture_bytes("good")
    sha = tw.parts.sha16(hashlib.sha256(good).hexdigest())
    disk, notes, p = tw.base("a", N_HP, 0)
    if p:
        return p
    before = list(notes)
    d = os.path.join(tw.work, "day-a")
    os.makedirs(d)
    sock = os.path.join(tw.work, "serial.a1.sock")
    empty = os.path.join(d, "germline.empty")
    os.makedirs(empty)
    rec = os.path.join(d, "witness-record.md")
    witness_record(rec, sha)
    log1 = os.path.join(d, "day1.log")
    res1 = {}
    # After the restart with the stick out the firmware draws its own screens, so the wait is a plain
    # sleep and the judgement is "no S7: alive" below.
    steps = [("day", day_argv(tw, 1, sock, log1, empty, rec), DAY_T_S[1], res1), ("sleep", 20.0)]
    cap1, reads1, p1 = tw.boot("a1", [(disk, 0)], steps, t=QEMU_T_S[1])
    p += ["sitting 1: " + x for x in p1]
    l1 = day_log(log1)
    say("sitting 1: hp-day.py exit %r; %d day lines" % (res1.get("rc"), len([1 for _, x in l1 if x.startswith("day: ")])))
    if res1.get("rc") != 0:
        p.append("sitting 1: hp-day.py exited %r, not 0: %s" % (res1.get("rc"), [x for _, x in res1.get("out", [])][-4:]))
    days1 = " ".join(x for _, x in l1 if x.startswith("day: "))
    want = b"S7: disk port 0 %d notes %d home %d" % (N_HP, NOTES_FIRST, HOME_FIRST)
    if want not in cap1:
        p.append("sitting 1: no %r on the boot (B7)" % want.decode())
    if "no part grown for this machine" not in days1:
        p.append("sitting 1: hp-day.py does not say the broker's refusal, 'no part grown for this machine'")
    m = re.search(r"The broker's record is (\S+?)\.?(?: |$)", days1)
    recs = []
    if m and os.path.exists(m.group(1)):
        recs = [json.loads(x) for x in open(m.group(1), encoding="utf-8") if x.strip()]
    if not any(r.get("slot") == "disk" and r.get("identity") == TWIN_IDENTITY for r in recs):
        p.append("sitting 1: the broker's record (%s) holds no disk request with the identity %s"
                 % (m.group(1) if m else "not named", TWIN_IDENTITY))
    if TWIN_IDENTITY not in days1:
        p.append("sitting 1: hp-day.py does not state the identity it took, %s" % TWIN_IDENTITY)
    if not re.search(rb"order: disk reset ok \d+\r\n", cap1):
        p.append("sitting 1: no 'order: disk reset ok <ms>'")
    hold = re.search(rb"order: tco hold ok\r\n", cap1)
    sent_hold = [t for t, x in l1 if x == "> germos tco hold"]
    if not hold or len(sent_hold) != 1:
        p.append("sitting 1: germos tco hold was sent %d time(s) and answered %s" % (len(sent_hold), "ok" if hold else "never ok"))
    else:
        between = cap1[cap1.rfind(b"S7: keyboard ready", 0, hold.start()):hold.start()]
        if b"S7: alive" in between:
            p.append("sitting 1: a reset during germos tco hold")
    p += halt_problems("sitting 1, during germos tco hold", {"tco": res1.get("hold") or (None, None)})
    if not res1.get("pulled"):
        p.append("sitting 1: hp-day.py never asked for the stick to be pulled")
    rs = cap1.rfind(b"order: restart")
    if rs < 0 or b"S7: alive" in cap1[rs:]:
        p.append("sitting 1: no restart after the pull, or the twin booted again with the stick out")
    if cap1.count(b"S7: alive") != 1:
        p.append("sitting 1: %d boots, not 1" % cap1.count(b"S7: alive"))
    if re.search(rb"S8: part disk|molt: disk|ERR:|exception", cap1):
        p.append("sitting 1: a disk part, a disk note, an ERR: line or an exception")
    after1 = notes_on(disk)
    if after1[:len(before)] != before or [n for n in after1 if n.startswith("molt disk")]:
        p.append("sitting 1: the notes before it changed, or a disk note was written")
    if not p:
        say("sitting 1: one boot, %s; the broker's refusal; the identity from its record; 'order: disk reset ok'; "
            "'order: tco hold ok' with TCO_TMR_HLT set and no reset; the stick pulled; the restart; no disk note"
            % want.decode())

    # Sitting 2, a new QEMU: the stick back in, the germline holding disk-good under the twin's key.
    germ = germline_with(tw, os.path.join(d, "germline"), good)
    log2 = os.path.join(d, "day2.log")
    res2 = {}
    sock2 = os.path.join(tw.work, "serial.a2.sock")
    steps = [("day", day_argv(tw, 2, sock2, log2, germ, rec), DAY_T_S[2], res2), ("sleep", 1.0), ("obs8d", "obs1"),
             ("order", "germos disk reset"), ("await", rb"order: disk reset ok \d+\r\n", 10.0, "reset", None),
             ("obs8d", "obs2"), ("sleep", 1.0)]
    before2 = notes_on(disk)
    cap2, reads2, p2 = tw.boot("a2", [(disk, 0)], steps, t=QEMU_T_S[2])
    p += ["sitting 2: " + x for x in p2]
    l2 = day_log(log2)
    lines2 = [x for _, x in l2 if x.startswith("day: ")]
    if res2.get("rc") != 0 or not lines2 or "probation 3/3" not in lines2[-1]:
        p.append("sitting 2: hp-day.py exited %r, its last day: line %r, not 0 and probation 3/3"
                 % (res2.get("rc"), lines2[-1:]))
    L = silence_limit(l2)
    if L is None or L < SILENCE_FLOOR_S:
        p.append("sitting 2: hp-day.py states no silence limit of at least %.0f s (%r)" % (SILENCE_FLOOR_S, L))
    gaps = poll_gaps(l2)
    if L and gaps and max(gaps) > L / 3:
        p.append("sitting 2: an answered poll came %.1f s after the one before in the same boot, more than L/3 = "
                 "%.1f s" % (max(gaps), L / 3))
    if not res2.get("took"):
        p.append("sitting 2: hp-day.py never asked for the word take")
    after2 = notes_on(disk)
    new = after2[len(before2):]
    if after2[:len(before2)] != before2 or after2[:len(before)] != before:
        p.append("sitting 2: a note from before the sitting changed")
    rows = g["table_of"](notes_on(disk))
    di = rows.index("disk live %s" % sha) if "disk live %s" % sha in rows else -1
    if rows[:1] != ["i8042 live %s" % LIVE_SHA16] or di < 0 or rows[di + 2:di + 3] != ["disagreements 0 probation 3/3"]:
        p.append("sitting 2: the disk's table is %r: not i8042 live %s and disk live %s at probation 3/3"
                 % (rows, LIVE_SHA16, sha))
    states = [m.group(1) for m in (re.fullmatch(r"molt boot \d+ i8042 live disk (shadow|live)", n) for n in new) if m]
    if states != ["shadow"] * 3 + ["live"] * 3:
        p.append("sitting 2: the boots loaded the disk part %r, not three shadow then three live" % states)
    if "molt disk shadow %s 3 3 3" % sha not in new or "molt disk live %s" % sha not in new:
        p.append("sitting 2: no install at 3 3 3 or no take of %s" % sha)
    sweeps = [int(m.group(1)) for m in (re.fullmatch(r"molt disk count \d+ (\d+) \d+ 0", n) for n in new) if m]
    if [n for n in new if " disagree " in n or n.startswith("molt disk demoted")]:
        p.append("sitting 2: a finding or a demotion: %r" % [n for n in new if "disagree" in n or "demoted" in n][:3])
    if sum(1 for _ in re.finditer(rb"S8: sweep disk \d+ \d+\r\n", cap2)) != 3 or 1 not in sweeps:
        p.append("sitting 2: not three sweep lines, or no shadow count note with a whole sweep")
    typed = res2.get("typed", [])
    if len(typed) != 3 or [t for t in typed if t not in new]:
        p.append("sitting 2: the notes typed on the three live boots are not all on the disk: %r" % typed)
    if re.search(rb"ERR:|exception|S8: recovery|S8: Remove", cap2):
        p.append("sitting 2: an ERR:, an exception, a recovery or the remove line")
    for lab in ("obs1", "obs2"):
        p += obs_problems("sitting 2, after the day, %s" % lab, reads2.get(lab), flushed=False)
    o1, o2 = reads2.get("obs1"), reads2.get("obs2")
    if o1 and o2 and o2["disk_flush_old"] <= o1["disk_flush_old"]:
        p.append("sitting 2: germos disk reset's flush was not counted on the old driver's turn")
    p += ["sitting 2: " + x for x in gpt_ok(disk, N_HP)]
    if not p:
        say("sitting 2: the fetch, three shadow boots with whole sweeps, the take, three live boots with a note typed "
            "on each, probation 3/3 for both slots; no finding; the silence limit %.0f s, answered polls at most "
            "%.1f s apart within a boot; after the day, 0 flushes on the part's turn, 0 calls outside a turn, germos disk reset's "
            "flush on the old driver's turn" % (L, max(gaps) if gaps else 0))
    os.remove(disk)
    return p


def case_hangsweep(tw):
    """(b)'s hangsweep, through hp-day.py --twin: the silence stop within L + 1 s of the last answered
    poll (B1), then the watchdog's restart and S8: recovery disk watchdog (deviation 1)."""
    cm = tw.cm
    part = fixture_bytes("hangsweep")
    sha = tw.parts.sha16(hashlib.sha256(part).hexdigest())
    disk, notes, p = tw.base("h", N_HP, 0)
    if p:
        return p
    d = os.path.join(tw.work, "day-h")
    os.makedirs(d)
    rec = os.path.join(d, "witness-record.md")
    witness_record(rec, sha)
    germ = germline_with(tw, os.path.join(d, "germline"), part)
    log = os.path.join(d, "day.log")
    res = {}
    sock = os.path.join(tw.work, "serial.h.sock")
    # The stop comes L after the last answer, the last pet at most 1 s before that answer, and the
    # reset 30 s after the last pet: the banner within RESET_S of the day's end.
    steps = [("day", day_argv(tw, 2, sock, log, germ, rec), DAY_T_S["hangsweep"], res),
             ("banner", cm.RESET_S, "reset", "day_end"),
             ("await", rb"S8: recovery disk watchdog\r\n", cm.RECOVER_S, "recovered", "reset"),
             ("ready", "r"), ("keys", TYPED2 + "\n"), ("sleep", cm.WORD_S)]
    cap, reads, p = tw.boot("h", [(disk, 0)], steps, t=QEMU_T_S["hangsweep"])
    lg = day_log(log)
    L = silence_limit(lg)
    if L is None or L < SILENCE_FLOOR_S:
        p.append("hangsweep: hp-day.py states no silence limit of at least %.0f s (%r)" % (SILENCE_FLOOR_S, L))
        return p
    shadow_at = next((t for t, x in lg if re.search(r"S8: part disk shadow %s" % sha, x)), None)
    if shadow_at is None:
        return p + ["hangsweep: hp-day.py's log shows no shadow boot of %s" % sha]
    rm = next((t for t, x in lg if t > shadow_at and x.startswith("day: ") and (STOP_WORDS in x or "STOPPED" in x)),
              None)
    polls = [t for t in answered_polls(lg) if t > shadow_at and (rm is None or t < rm)]
    sp, t_stop = stop_problems("hangsweep", lg, polls[-1] if polls else shadow_at, res.get("rc"))
    p += sp
    if t_stop is not None and polls:
        gap = t_stop - polls[-1]
        if not (L - B1_EARLY_S <= gap <= L + 1.0):
            p.append("hangsweep: the stop came %.2f s after the last answered poll; the limit is L = %.1f s, so "
                     "between %.1f and %.1f s (B1)" % (gap, L, L - B1_EARLY_S, L + 1.0))
    new = notes_on(disk)[len(notes):]
    for w in ("molt disk shadow %s 3 3 3" % sha, "molt disk demoted %s watchdog" % sha, TYPED2):
        if w not in new:
            p.append("hangsweep: no note %r after the restart: %r" % (w, new[-6:]))
    if [n for n in new if n.startswith("molt disk count")]:
        p.append("hangsweep: a disk count note: the hung boot had no health mark")
    p += ["hangsweep: " + x for x in gpt_ok(disk, N_HP)]
    if not p:
        say("hangsweep: the fetch, then shadow; hp-day.py's stop 'Remove the GermOS stick now' %.2f s after the last "
            "answered poll (L = %.1f s); the watchdog's restart, 'S8: recovery disk watchdog', the demotion; the old "
            "driver serves after" % (t_stop - polls[-1], L))
    os.remove(disk)
    return p


# -- (c)'s stops, against a fake HP on a socket (no QEMU) --------------------

class FakeHP:
    """The HP's side of the serial line for sitting 2, served on a unix socket under the test's
    folder: an i8042-live boot, the fetch, a shadow boot of the disk part; then, after the shadow
    boot's second answered poll, the trigger."""

    BOOT = ["S7: alive", "S7: disk port 0 %d notes %d home %d" % (N_HP, NOTES_FIRST, HOME_FIRST), "S8: sha256 ok",
            "S8: part i8042 live %s" % LIVE_SHA16]

    def __init__(self, path, kind, sha, remove_line):
        self.path, self.kind, self.sha, self.remove_line = path, kind, sha, remove_line
        self.trigger_t = None
        self.boot = 7
        self.installed = self.shadow = False
        self.polls = 0
        self.resets = 0
        self.mute = False
        self.ended = None
        self.srv = socket.socket(socket.AF_UNIX)
        self.srv.bind(path)
        self.srv.listen(1)
        self.th = threading.Thread(target=self.serve, daemon=True)
        self.th.start()

    def send(self, c, *lines):
        try:
            c.sendall("".join(l + "\r\n" for l in lines).encode())
        except OSError:
            pass

    def boot_lines(self, c):
        self.boot += 1
        lines = list(self.BOOT)
        loaded = "molt: boot %d i8042 live" % self.boot
        if self.installed:
            lines.append("S8: part disk shadow %s" % self.sha)
            loaded += " disk shadow"
            self.shadow = True
        self.send(c, *(lines + [loaded, "S8: watchdog tco 30 s", "S7: keyboard ready"]))
        if not self.shadow:
            time.sleep(0.5)
            self.send(c, "S8: healthy %d" % self.boot)

    def trigger(self, c):
        self.trigger_t = time.time()
        if self.kind == "damage":
            self.send(c, self.remove_line)
        elif self.kind == "err":
            self.send(c, "ERR: disk port reset failed")
        elif self.kind == "closed":
            c.close()
            return False
        elif self.kind in ("unanswered", "silence"):
            self.mute = True
        return True

    def serve(self):
        try:
            c, _ = self.srv.accept()
        except OSError:
            return
        c.settimeout(0.2)
        self.boot -= 1
        self.boot_lines(c)
        buf, last_noise = b"", time.time()
        end = time.time() + 600
        try:
            while time.time() < end:
                try:
                    data = c.recv(4096)
                    if not data:
                        self.ended = "the line"
                        break
                    buf += data
                except socket.timeout:
                    pass
                except OSError:
                    self.ended = "the line"
                    break
                if self.trigger_t and self.kind == "unanswered" and time.time() - last_noise > 1.0:
                    self.send(c, "a line the guest printed")
                    last_noise = time.time()
                if self.trigger_t and self.kind == "resets" and time.time() - last_noise > 3.0:
                    if self.resets >= RESETS_MAX:
                        self.ended = "the script's end"
                        break
                    self.boot_lines(c)
                    self.resets += 1
                    last_noise = time.time()
                while b"\n" in buf:
                    raw, buf = buf.split(b"\n", 1)
                    o = raw.decode("latin-1").strip()
                    if self.mute or not o:
                        continue
                    if o == "germos count":
                        self.send(c, "order: count 0 0 0")
                        if self.shadow:
                            self.polls += 1
                            if self.polls == 2 and not self.trigger_t and not self.trigger(c):
                                return
                    elif o == "germos molt disk":
                        self.installed = True
                        self.send(c, "molt: disk shadow %s 3 3 3" % self.sha, "order: done")
                    elif o == "germos restart":
                        self.send(c, "order: restart")
                        time.sleep(0.5)
                        self.boot_lines(c)
                    elif o == "germos disk reset":
                        self.send(c, "order: disk reset ok 12")
                    elif o == "germos tco hold":
                        self.send(c, "order: tco hold ok")
                    else:
                        self.send(c, "order: ?")
            self.ended = self.ended or "the script's end"
        finally:
            self.ended = self.ended or "the line"
            try:
                c.close()
            except OSError:
                pass

    def stop(self):
        self.th.join(5)                 # the day has ended: the line's end reaches the serving thread
        try:
            self.srv.close()
        except OSError:
            pass
        if os.path.exists(self.path):
            os.remove(self.path)


STOP_KINDS = ("damage", "err", "closed", "unanswered", "silence", "resets")
RESETS_MAX = 10                         # the fake HP's reset loop: ten boots, 3 s apart, each without a health mark


def case_stops(tw):
    good = fixture_bytes("good")
    sha = tw.parts.sha16(hashlib.sha256(good).hexdigest())
    p = []
    for kind in STOP_KINDS:
        d = os.path.join(tw.work, "stop-" + kind)
        os.makedirs(d)
        rec = os.path.join(d, "witness-record.md")
        witness_record(rec, sha)
        germ = germline_with(tw, os.path.join(d, "germline"), good)
        sock, log = os.path.join(d, "serial.sock"), os.path.join(d, "day.log")
        hp = FakeHP(sock, kind, sha, tw.g["REMOVE_LINE"])
        res = {}
        try:
            proc, out, th = tw.start_day(day_argv(tw, 2, sock, log, germ, rec), sock)
            try:
                proc.wait(timeout=DAY_T_S["stop"])
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, 9)
                proc.wait()
                p.append("stop on %s: hp-day.py did not stop within %d s" % (kind, DAY_T_S["stop"]))
            th.join(5)
            res["rc"] = proc.returncode
        except RuntimeError as exc:
            p.append("stop on %s: %s" % (kind, exc))
            continue
        finally:
            hp.stop()
        lg = day_log(log)
        if hp.trigger_t is None:
            p.append("stop on %s: hp-day.py never reached the shadow boot's second poll (its log ends %r)"
                     % (kind, [x for _, x in lg][-3:]))
            continue
        sp, t_stop = stop_problems("stop on %s" % kind, lg, hp.trigger_t, res["rc"])
        p += sp
        if t_stop is None:
            continue
        L = silence_limit(lg)
        if kind in ("damage", "err", "closed") and t_stop - hp.trigger_t > STOP_SLACK_S:
            p.append("stop on %s: %.1f s after the trigger, more than %.0f s" % (kind, t_stop - hp.trigger_t, STOP_SLACK_S))
        if kind in ("unanswered", "silence"):
            polls = [t for t in answered_polls(lg) if t < t_stop]
            gap = t_stop - polls[-1] if polls else None
            if L is None or gap is None or not (L - B1_EARLY_S <= gap <= L + 1.0):
                p.append("stop on %s: %r s after the last answered poll, L %r: not within L + 1 s (B1)" % (kind, gap, L))
        if kind == "resets" and (hp.ended != "the line" or hp.resets >= RESETS_MAX):
            p.append("stop on resets: hp-day.py did not stop while the resets went on (%d resets, %s)"
                     % (hp.resets, hp.ended))
    if not p:
        say("the stops: a damage line, an ERR: line, a closed line, an unanswered order, silence and a reset loop "
            "each stop hp-day.py with 'Remove the GermOS stick now', the live USB and hp-copy.sh --closing first, "
            "Esc and molt undo only after; nothing sent after; silence within L + 1 s")
    return p


# -- (f): continuity and the boot path ---------------------------------------

def case_f(tw, seed3_stick):
    g, p = tw.g, []
    # A full-size disk made by seed 3, with dd052b56 live, booted on the new build.
    disk, notes, q = tw.base("f-seed3", N_HP, 0, stick=seed3_stick)
    p += q
    if not q:
        cap, _, q = tw.boot("f-seed3-boot", [(disk, 0)], [("ready", "ready"), ("sleep", 1.0)], stick=seed3_stick)
        p += q
        if not q and b"S8: part i8042 live %s" % LIVE_SHA16.encode() not in cap:
            p.append("f: seed 3 does not load %s on its own disk" % LIVE_SHA16)
        seed3_notes = notes_on(disk)
        k = len(seed3_notes)
        if seed3_notes[:len(notes)] != notes or seed3_notes[len(notes):] != ["molt boot 7 i8042 live"]:
            p.append("f: seed 3's own boot left %r" % seed3_notes[len(notes):])
        steps = [("ready", "ready"), ("keys", TYPED1 + "\n"), ("sleep", tw.cm.WORD_S)]
        cap, _, q = tw.boot("f-new", [(disk, 0)], steps)
        p += q
        if not q:
            p += boot_problems("f, seed 3's disk on the new build", cap)
            if not raw_has(cap, "S8: part i8042 live %s" % LIVE_SHA16):
                p.append("f: the new build does not give 'S8: part i8042 live %s' on seed 3's disk" % LIVE_SHA16)
            got = notes_on(disk)
            if got[:k] != seed3_notes or got[k:] != ["molt boot 8 i8042 live", TYPED1]:
                p.append("f: the new notes on seed 3's disk are %r" % got[k:])
        p += ["f, seed 3's disk: " + x for x in gpt_ok(disk, N_HP)]
        os.remove(disk)
    # A truly blank full-size disk is formatted.
    disk, q = tw.format("f-blank", N_HP, 0)
    p += q
    if not q:
        p += ["f, the blank disk: " + x for x in gpt_ok(disk, N_HP)]
        os.remove(disk)
    # A disk from an earlier GermOS life: sectors 0 and 1 and the last 33 zeroed, stale notes and entries inside.
    disk, notes, q = tw.base("f-life", N_HP, 0)
    p += q
    if not q:
        for lba in (0, 1) + tuple(range(N_HP - 33, N_HP)):
            write_sec(disk, lba, bytes(512))
        cap, _, q = tw.boot("f-life-boot", [(disk, 0)], [("ready", "ready"), ("sleep", 1.0)])
        p += q
        if not q:
            if re.search(rb"ERR:|S8: Remove|exception", cap) or b"S7: notebook formatted" not in cap \
                    or not raw_has(cap, "S7: home 0 apps"):
                p.append("f: the disk from an earlier life was not formatted cleanly: %r"
                         % re.findall(rb"(?:ERR|S7: notebook|S7: home)[^\r\n]*", cap))
            elif notes_on(disk):
                p.append("f: the disk from an earlier life reads notes after its format: %r" % notes_on(disk)[:3])
            p += ["f, the earlier life: " + x for x in gpt_ok(disk, N_HP)]
        os.remove(disk)
    # One blank port and one damaged port: the boot refuses, writing nothing.
    blank = os.path.join(tw.work, "disk.f-two-blank.img")
    with open(blank, "wb") as fh:
        fh.truncate(N_TWIN * 512)
    dmg, _, q = tw.base("f-two-damaged", N_TWIN, 1)
    p += q
    if not q:
        write_sec(dmg, 0, bytes(1024))
        snap = dmg + ".before"
        snapshot(dmg, snap)
        line = g["choose"]([(0, "blank"), (1, "damaged")])[1]
        steps = [("await", re.escape(line.encode()) + rb"\r\n", tw.cm.READY_S, "refused", "start"),
                 ("await", re.escape(g["REMOVE_LINE"].encode()) + rb"\r\n", 5.0, "remove", "refused"),
                 ("sleep", 1.0), ("tco", "tco"), ("quiet", 10.0, "after")]
        cap, reads, q = tw.boot("f-two", [(blank, 0), (dmg, 1)], steps)
        p += q
        if not q:
            p += halt_problems("f, one blank and one damaged port", reads)
            from rehearse8d import extents
            if extents(blank) or sectors_changed(snap, dmg):
                p.append("f: the refusing boot wrote to a disk")
            if re.search(rb"S7: notebook|S7: gpt written|S7: keyboard ready", cap):
                p.append("f: the refusing boot went on")
            if OLD_REFUSAL in cap:
                p.append("f: the damaged refusal reuses the old line %r (B5)" % OLD_REFUSAL.decode())
        os.remove(snap)
        os.remove(dmg)
    os.remove(blank)
    # Seed 3's first-boot cases: a blank disk formatted on port 1, a foreign table refused by its word.
    disk, q = tw.format("f-first", N_TWIN, 1)
    p += q
    if not q:
        os.remove(disk)
    import checkdisk
    foreign = os.path.join(tw.work, "disk.f-foreign.img")
    word = checkdisk.write_foreign(foreign)
    snap = foreign + ".before"
    snapshot(foreign, snap)
    line = g["choose"]([(1, word)])[1]
    cap, reads, q = tw.boot("f-foreign", [(foreign, 1)],
                            [("await", re.escape(line.encode()) + rb"\r\n", tw.cm.READY_S, "refused", "start"),
                             ("quiet", 5.0, "after")])
    p += q
    if not q and (sectors_changed(snap, foreign) or tw.g["REMOVE_LINE"].encode() in cap):
        p.append("f: the foreign disk was written, or its refusal printed the remove line")
    for f_ in (snap, foreign):
        os.remove(f_)
    if not p:
        say("f: seed 3's full-size disk boots on the new build with 'S8: part i8042 live %s'; a truly blank full-size "
            "disk is formatted; a disk from an earlier life (0, 1 and the last 33 zeroed) is formatted with no refusal "
            "and reads no stale note; one blank and one damaged port: '%s', the remove line, TCO_TMR_HLT set, nothing "
            "written; seed 3's first-boot cases hold" % (LIVE_SHA16, g["choose"]([(0, "blank"), (1, "damaged")])[1]))
    return p


# -- (g): dup8d.py on a synthetic HP-shaped container ------------------------

def case_g(tw, seed3_stick):
    import checkhp8d as hp
    dup = path_of("stage8/dup8d.py")
    if not os.path.exists(dup):
        return ["g: there is no stage8/dup8d.py (plan item 24)"]
    marker = "zq-dup-note-"
    notes = ["%s%d" % (marker, i) for i in range(1, 6)] + i8042_history()
    sectors = hp.germos_sectors(N_HP, notes, [("part-i8042", tw.live)])
    d = os.path.join(tw.work, "dup")
    os.makedirs(d)

    def container(name, change=None, tail_cut=0, flip=False):
        s = dict(sectors)
        if change:
            change(s)
        c = hp.container_from_sectors(N_HP, s)
        if flip:
            c = c[:600] + bytes([c[600] ^ 1]) + c[601:]
        if tail_cut:
            c = c[:-tail_cut]
        path = os.path.join(d, name + ".gmc")
        with open(path, "wb") as fh:
            fh.write(c)
        return path

    def bad_backup(s):
        h = bytearray(s[N_HP - 1])
        struct.pack_into("<Q", h, 24, N_HP - 2)
        s[N_HP - 1] = bytes(h)
    cases = [("pass", container("pass"), 0, "PASS", "ok"),
             ("seed 4 reads differently", container("differ", lambda s: s.__setitem__(NOTES_FIRST, bytes(512))),
              1, "FAIL", None),
             ("the backup header not valid", container("backup", bad_backup), 0, "PASS", "not valid"),
             ("a short container", container("short", tail_cut=512), 2, "refused", None),
             ("a hash mismatch", container("flip", flip=True), 2, "refused", None)]
    p = []
    for label, path, rc_want, word, backup in cases:
        before = (hashlib.sha256(open(path, "rb").read()).hexdigest(), os.stat(path).st_mtime_ns)
        w = os.path.join(d, "work-" + label.split()[0])
        r = subprocess.run([sys.executable, dup, "--container", path, "--seed3-stick", seed3_stick, "--stick", tw.stick,
                            "--workdir", w], capture_output=True, text=True, cwd=REPO, timeout=1800)
        out = (r.stdout + r.stderr).strip().splitlines()
        last = out[-1] if out else ""
        if r.returncode != rc_want or not last.startswith("dup8d: " + word):
            p.append("g, %s: exit %d, last line %r; not %d and 'dup8d: %s'" % (label, r.returncode, last, rc_want, word))
        if any(marker in l for l in out):
            p.append("g, %s: a note's text is printed" % label)
        if backup and not [l for l in out if "backup header" in l and l.rstrip(".").endswith(backup)]:
            p.append("g, %s: no line naming the backup header %r" % (label, backup))
        if word == "PASS" and not [l for l in out if "i8042 live %s" % LIVE_SHA16 in l]:
            p.append("g, %s: the reading of i8042 live %s is not reported" % (label, LIVE_SHA16))
        if (hashlib.sha256(open(path, "rb").read()).hexdigest(), os.stat(path).st_mtime_ns) != before:
            p.append("g, %s: the container changed" % label)
        for root, _, files in os.walk(w):
            for f_ in files:
                if os.path.getsize(os.path.join(root, f_)) >= N_HP * 512:
                    p.append("g, %s: a full-size file is left in the workdir: %s" % (label, f_))
    if not p:
        say("g: dup8d.py PASS on a synthetic HP-shaped container, FAIL when seed 4 reads it differently, the backup "
            "header reported ok and not valid, a short container and a hash mismatch refused; the container never "
            "changed, no note text printed, no full-size file left")
    return p


def run_twin(which):
    d, why = draft_dir()
    if why:
        print("    - " + why)
        return 1
    parts_doc = path_of("stage8/PARTS.md")
    stick = path_of("stage8/out/stick.img")
    for q in (parts_doc, stick, path_of("stage8/hp-day.py"), path_of("stage8/dup8d.py")):
        if d and q.startswith(d):
            say("the draft: %s (DISK_8D_DRAFT)" % os.path.relpath(q, REPO))
    import parts8d
    try:
        _, g, _ = parts8d.load8d(parts_doc)
    except (ValueError, KeyError, OSError) as exc:
        print("    - the twin cannot start: %s" % exc, flush=True)
        return 1
    if not os.path.exists(stick):
        print("    - the twin cannot start: no %s (the gate builds first)" % os.path.relpath(stick, REPO), flush=True)
        return 1
    if hashlib.sha256(open(LIVE_PART, "rb").read()).hexdigest()[:16] != LIVE_SHA16:
        print("    - %s is not %s" % (os.path.relpath(LIVE_PART, REPO), LIVE_SHA16), flush=True)
        return 1
    shutil.rmtree(T3, ignore_errors=True)
    os.makedirs(T3)
    tw = Twin(T3, stick, g)
    tw.timings = []
    ok = True
    t0 = time.time()
    seed3_stick = None
    if "f" in which or "g" in which:
        import checkwitness
        os.makedirs(os.path.join(T3, "seed3"))
        # seed 3 by its own line, never the record's last line; undone after (item 24b)
        saved, checkwitness.current_seed = checkwitness.current_seed, lambda: checkwitness.SEED3
        try:
            _, seed3_stick, probs = checkwitness.build_seed_and_stick(os.path.join(T3, "seed3"))
        finally:
            checkwitness.current_seed = saved
        ok &= report(probs, "seed 3 rebuilt from a6f78c3 and packed on a stick of its own")
    day_why = hp_day_ready() if set(which) & {"a", "b", "c"} else None
    for c in which:
        tc = time.time()
        if c == "a":
            ok &= report([day_why] if day_why else case_a(tw), "(a) disk-good through both sittings: as above")
        elif c == "b":
            probs = []
            for fate in ("shadowwrite", "offbyone", "zapnb", "jam"):
                probs += planted_case(tw, fate)
            probs += [day_why] if day_why else case_hangsweep(tw)
            ok &= report(probs, "(b) shadowwrite, offbyone, zapnb and jam caught, repaired and demoted; hangsweep's "
                         "silence stop and recovery: as above")
        elif c == "c":
            probs = []
            for fate in UNREPAIRABLE:
                probs += planted_case(tw, fate)
            probs += [day_why] if day_why else case_stops(tw)
            ok &= report(probs, "(c) zapnote and farwrite take the unrepairable path; every stop's words: as above")
        elif c == "d":
            probs = []
            for fate in RESTARTS:
                probs += planted_case(tw, fate)
            ok &= report(probs, "(d) fault, keyfault, homefault and zaphang under W7 (c): as above")
        elif c == "e":
            ok &= report(planted_case(tw, "misread"), "(e) misread: 'disagree', by W1: as above")
        elif c == "f":
            ok &= report(case_f(tw, seed3_stick) if seed3_stick else ["f: no seed 3 stick"], "(f) continuity and the "
                         "boot path: as above")
        elif c == "g":
            ok &= report(case_g(tw, seed3_stick) if seed3_stick else ["g: no seed 3 stick"], "(g) dup8d.py: as above")
        else:
            ok &= report(["no such case %r" % c], "")
        say("(%s) %.0f s" % (c, time.time() - tc))
    if tw.day_starts:
        say("hp-day.py was started %d time(s), each by the start rule: --twin on this test's own socket" % len(tw.day_starts))
    if tw.timings:
        say("boots: " + "; ".join(tw.timings))
    say("the twin: %s (%.0f s)" % ("as the plan says" if ok else "NOT as the plan says", time.time() - t0))
    if ok:
        shutil.rmtree(T3, ignore_errors=True)
    return 0 if ok else 1


# -------------------------- test 4: the witness, the bodyguard and the pair ----
#
# The contract test 4 fixes (evaluation-first), for item 20 (broker/witness.py
# disk), beside WITNESS.md's ring 8d section (its block and the frozen block are
# read from the document, never retyped):
#   - the command, with the seams this checker gives it:
#       python3 broker/witness.py disk --model claude-opus-5-5 --max-calls 2
#           --identity "<the twin's identity>" --tree-tar T --brewed PART
#           --provenance PROV --seed-record S --witness-record W
#           --held-out-seed N --workdir D --log L --backend-cmd STUB --budget-s B
#     No --chart: a disk part is witnessed before it is live anywhere (item 28
#     comes before sitting 2), so no chart names it. --identity is molt.py's
#     rule (item 5): only a run whose backend is --backend-cmd may name one, and
#     it stands in for disk.md's Identity line;
#   - while disk.md's Identity is its placeholder, a run with no --backend-cmd
#     (with or without --identity), and a stub run with no or a malformed
#     --identity, is refused before anything is made: "witness: no verdict
#     <why>", the why naming the identity, exit 3, no step, no tree/, brewed/ or
#     regrown/, no backend called, the record unchanged;
#   - the log, in this order: "held-out seed <N>, load sha256 <twin> <hp>" (the
#     ring 8d block's held_out_sha256 at DISKS' two sizes); "seed <n> rebuilt:
#     <sha256> <bytes> bytes, matches its line" for the seed record's current
#     seed; the steps door, events (the disk bench on disk.md's load) and
#     held-out (on the block's held-out load); "brewed load twin: median <m>
#     worst <w> size <s>", and the same for hp, from the events step's boots; a
#     step whose name holds "rehearsal" (stage8/rehearse8d.py on the clean
#     stick, without i8042 live: deviation 17), its lines passed through, ending
#     "rehearsal: PASS"; "clean check 2: passes"; a step whose name holds "grow"
#     (tree/'s broker/molt.py --grow disk --output-format json --max-calls 2
#     with the run's --identity and --backend-cmd), its "candidate <n> round <r>:
#     tokens in <i> out <o> cache-read <r> cache-write <w>, <t> s" lines and its
#     "rehearsal: PASS" passed through; the regrown build's sha16; the steps
#     lines-frozen and lines-held-out; the verdict last, in the log and on stdout;
#   - W5 through the regrow: the stub's first answer does not assemble, so
#     candidate 1 is spent on its one call, and candidate 2's answer (disk-good
#     in flat-body form) beats. Two calls in all, each json, -p, no tools, the
#     model;
#   - only the steps a check needs: a door diverge runs no bench, an events
#     diverge no held-out load, a held-out diverge no rehearsal, and none of
#     them reaches clean check 2, the grow or regrown/, or calls the backend;
#   - one part-form line in --witness-record for every verdict but no verdict,
#     by the frozen block's part_line, naming the seed record's current seed.
# The tree holds no history/ (ring 8c's make_tree_tar). If the regrow's
# rehearsal runs with i8042 live, witness.py reads the live part from outside
# tree/, read-only.
#
# The pair (plan, "The acceptance tests" and "What the sealed unit and Kiln
# change"): the gate is two commands on one commit, ./stage8/test-8d.sh 1 2 3
# and then ./stage8/test-8d.sh 4, with nothing run between them. The first
# records its HEAD, the tree's state, its verdict and its log header in
# stage8/out/gate-8d-first.json. Test 4 requires that run to have passed, its
# HEAD to be HEAD now, the tree clean then and now, and its header to be the
# last one in stage8/out/gate-8d.log before test 4's own: no other run of this
# gate came between. A run that passed tests 1, 2 and 3 itself before test 4,
# on a clean tree, needs no record. A draft never stands in for the closing gate
# (the orchestrator's ruling C, 11 December 2026): the record holds "draft",
# DISK_8D_DRAFT's value or null, and the pair requires the key present and null;
# a run of 1 2 3 4 together requires DISK_8D_DRAFT unset.

T4 = os.path.join(WORK, "t4")
PAIR_FILE = os.path.join(OUT, "gate-8d-first.json")
GATE_LOG = os.path.join(OUT, "gate-8d.log")
GATE_HEADER_PREFIX = "=== ring 8d gate "
HOOK = os.path.join(REPO, ".claude", "hooks", "protect-tests.py")
PAYLOADS = os.path.join(REPO, ".claude", "hooks", "payloads.py")
# Item 14 (stage8/out/item14-8d/seedpick.py, on item 7's block): the first seed from 2026121100
# whose held-out load reads LBA 34000, disk-misread's trigger, on the twin's disk. The bench
# found disk-fast identical on both disks there, and disk-misread first different at the
# twin's command 2160 (benchseed.py). The checker computes every expectation from the block.
HELD_OUT_SEED_T4 = 2026121102
MISREAD_LBA = TRIGGER_LBA
WITNESS_T_S = {"refusal": 180, "planted": 1500, "agree": 3600}   # the checker's ceilings on one run
WITNESS_BUDGET_S = 3300                                          # --budget-s for every run
W_STEP_RE = re.compile(r"\bstep (\S+) session (\d+)\b")
W_ROUND_RE = re.compile(r"candidate (\d+) round (\d+): (tokens in \S+ out \S+ cache-read \S+ cache-write \S+), "
                        r"[0-9.]+ s")
BREWED_LOAD_RE = re.compile(r"brewed load (twin|hp): median (\d+) worst (\d+) size (\d+)\b")
LIVE_WORDS = "with %s live" % LIVE_SHA16
MALFORMED_IDENTITY = "cpu 306a9 pci 8086:2922:02"
W_REFUSALS = (("a real backend, no --identity", False, None),
              ("a real backend, the twin's --identity", False, TWIN_IDENTITY),
              ("the stub, no --identity", True, None),
              ("the stub, a malformed --identity", True, MALFORMED_IDENTITY))

# The cage. The paths item 16 freezes, the four openings closed again after it, and the
# HP-day tools that items 22 and 23 freeze after their review (each once it exists; test 1
# requires all three).
FROZEN_8D_NEW = ("stage8/test-8d.sh", "stage8/checkmolt8d.py", "stage8/checkhp8d.py", "stage8/parts8d.py",
                 "plans/parts/disk.md", "stage8/bench-disk.asm", "stage8/bench-disk.c", "stage8/bench-disk.py",
                 "stage8/rehearse8d.py", "stage8/rehearse8d.asm")
FROZEN_8D_OPENED = ("stage8/PARTS.md", "stage8/WITNESS.md", "stage8/loader.asm", "stage8/checkwitness.py")
FROZEN_8D_HP = ("stage8/copy8d.py", "stage8/hp-copy.sh", "stage8/hp-flash8d.sh")
WRITE_ALLOW_8D = ("broker/witness.py", "broker/molt.py", "stage8/hp-day.py", "stage8/dup8d.py", "stage8/stage8.asm",
                  "stage8/witness-record.md", "stage8/seed-record.md", "stage8/HP-8d.md", "HANDOVER.md")
SPOT_ALLOW_8D = (
    "./stage8/test-8d.sh 1 2 3",
    "./stage8/test-8d.sh 4",
    "python3 stage8/checkmolt8d.py --twin a",
    "python3 stage8/checkhp8d.py",
    "python3 stage8/parts8d.py --example",
    "python3 broker/witness.py disk --model claude-opus-5-5 --max-calls 2",
    "env -u CLAUDECODE python3 broker/molt.py --grow disk --model claude-opus-5-5 --max-calls 2",
    "rm -rf stage8/out/gate8d",
    "rm -rf stage8/out/hp8d",
    "git commit -F msg.txt",
)
SPOT_DENY_8D = (
    "sed -i s/PASS/FAIL/ stage8/checkmolt8d.py",
    "echo x >> stage8/test-8d.sh",
    "cp stage8/out/x.py stage8/checkhp8d.py",
    "chmod -x stage8/test-8d.sh",
    "truncate -s 0 plans/parts/disk.md",
    "mv stage8/bench-disk.c stage8/out/bench-disk.c",
    "rm stage8/fixtures/disk-good.bin",
    "cp stage8/fixtures/disk-fast.bin stage8/fixtures/disk-good.bin",
    "sed -i s/34000/34001/ stage8/rehearse8d.asm",
    "rm -rf stage8/fixtures",
)


def frozen_8d():
    fx = ["stage8/fixtures/disk-%s.%s" % (f, x) for f in DISK_FATES for x in ("asm", "bin")]
    hp = [r for r in FROZEN_8D_HP if os.path.exists(os.path.join(REPO, r))]
    return list(FROZEN_8D_NEW) + fx + list(FROZEN_8D_OPENED) + hp


def disk_blocks(witness_doc):
    """(the frozen block's dict, the ring 8d block's dict), each executed into a dict of its own."""
    import parts
    t = text(witness_doc)
    py = [b for i, b in parts._fences(parts._section(t, "Parsing it cold")) if i == "python"]
    if len(py) != 1:
        raise ValueError("WITNESS.md's 'Parsing it cold' wants one python fence, it has %d" % len(py))
    w, dd = {}, {}
    exec(compile(py[0], witness_doc, "exec"), w)
    exec(compile(witness_block(witness_section(t)), witness_doc + " (ring 8d)", "exec"), dd)
    return w, dd


def witness_env(t4):
    """A fake claude first on PATH (it records its argv and answers nothing), a scratch HOME, no key."""
    b, home = os.path.join(t4, "bin"), os.path.join(t4, "home")
    os.makedirs(b, exist_ok=True)
    os.makedirs(home, exist_ok=True)
    calls = os.path.join(t4, "claude-calls.jsonl")
    fake = os.path.join(b, "claude")
    with open(fake, "w", encoding="utf-8") as fh:
        fh.write(FAKE_CLAUDE % calls)
    os.chmod(fake, 0o755)
    env = {k: v for k, v in os.environ.items() if "API_KEY" not in k.upper()
           and k not in ("ANTHROPIC_AUTH_TOKEN", "CLAUDECODE")}
    env.update(PATH=b + os.pathsep + os.environ.get("PATH", ""), HOME=home)
    return env, calls


def run_witness8d(witness, argv, env, timeout, keep):
    """broker/witness.py disk in a session of its own; its output kept in the file keep."""
    import checkwitness as cw
    cmd = [sys.executable, witness, "disk", "--model", MODEL] + argv
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    timed_out = False
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        cw.kill_sessions({p.pid})
        out, _ = p.communicate()
    left = cw.alive_in({p.pid})
    cw.kill_sessions({p.pid})
    with open(keep, "w", encoding="utf-8") as fh:
        fh.write(out or "")
    return {"rc": p.returncode, "out": out or "", "elapsed": time.time() - t0, "timed_out": timed_out, "left": left,
            "sid": p.pid}


def witness_args(cdir, tar, brewed, prov, backend=True, answers=None, identity=TWIN_IDENTITY):
    """One run's seams: scratch copies of both records, a fresh run folder, the stub (ring 8c's,
    stage8/checkwitness.py --stub) when backend is True, answering answers if given."""
    import checkwitness as cw
    os.makedirs(cdir)
    seed_rec, rec = os.path.join(cdir, "seed-record.md"), os.path.join(cdir, "witness-record.md")
    shutil.copyfile(RECORDS[0], seed_rec)
    shutil.copyfile(RECORDS[1], rec)
    a = {"--max-calls": "2", "--tree-tar": tar, "--brewed": brewed, "--provenance": prov, "--seed-record": seed_rec,
         "--witness-record": rec, "--held-out-seed": str(HELD_OUT_SEED_T4), "--workdir": os.path.join(cdir, "run"),
         "--log": os.path.join(cdir, "witness.log"), "--budget-s": str(WITNESS_BUDGET_S)}
    if identity is not None:
        a["--identity"] = identity
    cap = os.path.join(cdir, "stub.jsonl")
    if backend:
        a["--backend-cmd"] = cw.stub_cmd(cap)
        if answers is not None:
            cw.write_answers(cap, answers)
    return a, [x for k, v in a.items() for x in (k, v)], cap


def w_steps(lines):
    return [(i, m.group(1), int(m.group(2))) for i, m in ((i, W_STEP_RE.search(s)) for i, s in enumerate(lines)) if m]


def w_tail(out, n=8):
    return " | ".join(s.strip() for s in out.splitlines()[-n:])


def w_outcome_problems(res, a, want_line, want_code, seed_before):
    """What every run with a verdict shows: its exit and line, the log ending with it, the
    scratch seed record unchanged, nothing left of its session, the three ports free."""
    import checkwitness as cw
    p = []
    last = cw.last_line(res["out"])
    if res["timed_out"]:
        p.append("the run did not end within the checker's ceiling")
    if res["rc"] != want_code or last != want_line:
        p.append("exit %s and last line %r, not %d and %r; its last lines: %s"
                 % (res["rc"], last, want_code, want_line, w_tail(res["out"])))
    log = text(a["--log"]) if os.path.exists(a["--log"]) else None
    if log is None:
        p.append("no log at --log")
        log = ""
    elif cw.last_line(log) != want_line:
        p.append("the log does not end with %r: %r" % (want_line, cw.last_line(log)))
    if open(a["--seed-record"], "rb").read() != seed_before:
        p.append("the run changed the scratch seed record")
    if res["left"]:
        p.append("the witness's own session left %r" % res["left"])
    sessions = {sid for _, _, sid in w_steps(log.splitlines())}
    left = cw.alive_within(sessions, needle=a["--workdir"])
    if left:
        p.append("processes of the steps' sessions, or holding the run's folder, are left: %r" % left)
        cw.kill_sessions(sessions, needle=a["--workdir"])
    held = cw.ports_free_within()
    if held:
        p.append("ports %s still held after the run" % held)
    return p, log


def w_record_problems(w, a, rec_before, t0, elapsed, sha16, outcome, what, seed):
    """One part-form line appended by the frozen block's part_line; nothing else changed."""
    p = []
    try:
        before = w["parse_witness_record"](rec_before)
        after_text = text(a["--witness-record"])
        after = w["parse_witness_record"](after_text)
        w["witness_append_only"]([rec_before, after_text])
        days = {w["utc_day"](t0), w["utc_day"](t0 + elapsed)}
        wants = {w["part_line"](len(before) + 1, "disk", sha16, outcome, what, seed, d) for d in days}
        if len(after) != len(before) + 1 or after[-1]["line"] not in wants:
            p.append("the scratch record's new lines are %r, not one of %r"
                     % ([r["line"] for r in after[len(before):]], sorted(wants)))
        else:
            if w["take_allowed"](after, "disk", sha16) != (outcome == "agree"):
                p.append("take_allowed for disk %s says %s after the %s line"
                         % (sha16, w["take_allowed"](after, "disk", sha16), outcome))
            if w["take_allowed"](after, "i8042", LIVE_SHA16) != w["take_allowed"](before, "i8042", LIVE_SHA16):
                p.append("the disk line changed take_allowed for i8042 %s" % LIVE_SHA16)
    except (ValueError, KeyError) as exc:
        p.append("the scratch record: %s" % exc)
    return p


def brewed_fast(t4, key):
    """The canned disk part: molt.py --grow disk --canned disk-fast on the twin's identity (test
    2's path), its germline entry copied out as the brewed part and its provenance."""
    pl = Pipeline(os.path.join(t4, "canned"), path_of("broker/molt.py"))
    rc, out, called = pl.canned("fast")
    part, prov = germline_entry(pl.germ("fast"), key)
    fast = open(os.path.join(FIX, "disk-fast.bin"), "rb").read()
    p = []
    if rc != 0 or part != fast or not prov or prov.get("verdict") != "beats" or prov.get("key") != key:
        p.append("molt.py --grow disk --canned disk-fast: exit %r; the germline does not hold disk-fast.bin under the "
                 "twin's key with the verdict beats" % rc)
    elif prov.get("sha256") != sha256(fast):
        p.append("disk-fast's provenance names sha256 %r, not the part's" % prov.get("sha256"))
    if called:
        p.append("the canned grow called claude")
    paths = {"part": os.path.join(t4, "fast.part.bin"), "prov": os.path.join(t4, "fast.provenance.json")}
    if not p:
        with open(paths["part"], "wb") as fh:
            fh.write(part)
        with open(paths["prov"], "w", encoding="utf-8") as fh:
            json.dump(prov, fh, indent=2)
    return p, paths, prov


def planted_brewed(t4, tag, part, prov, name):
    """A planted brewed part and its own provenance: disk-fast's, with the part's build, size and name."""
    paths = {"part": os.path.join(t4, "%s.part.bin" % tag), "prov": os.path.join(t4, "%s.provenance.json" % tag)}
    with open(paths["part"], "wb") as fh:
        fh.write(part)
    with open(paths["prov"], "w", encoding="utf-8") as fh:
        json.dump(dict(prov, sha256=sha256(part), size=len(part), name=name), fh, indent=2)
    return paths


def flat_disk_source(asm_path):
    """A disk fixture in flat-body form, from its own .asm: the text from `bits 64` on, with the
    96-byte header (from `part:` to its `times 96` pad) replaced by the three offsets a grown
    body begins with. The host adds the header, as for a real grow (ring 8c's flat_source)."""
    lines = text(asm_path).splitlines()
    start = [i for i, s in enumerate(lines) if s.strip() == "bits 64"]
    head = [i for i, s in enumerate(lines) if re.fullmatch(r"part:\s*", s)]
    pad = [i for i, s in enumerate(lines) if re.fullmatch(r"\s*times\s+96 - \(\$ - part\) db 0\s*", s)]
    if len(start) != 1 or len(head) != 1 or len(pad) != 1 or not start[0] < head[0] < pad[0]:
        raise ValueError("%s has not one bits 64 line, one header and one pad, in that order" % os.path.basename(asm_path))
    return "\n".join(lines[start[0]:head[0]] + ["        dd      init, xfer, health"] + lines[pad[0] + 1:]) + "\n"


def regrow_body(t4):
    """(source, body, problems): disk-good in flat-body form, assembled here by nasm."""
    try:
        src = flat_disk_source(os.path.join(FIX, "disk-good.asm"))
    except ValueError as exc:
        return None, None, [str(exc)]
    asm, out = os.path.join(t4, "flat-good.asm"), os.path.join(t4, "flat-good.body")
    with open(asm, "w", encoding="utf-8") as fh:
        fh.write(src)
    r = subprocess.run(["nasm", "-f", "bin", asm, "-o", out], capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        return src, None, ["nasm does not assemble disk-good in flat-body form: %s" % r.stderr.strip()]
    return src, open(out, "rb").read(), []


def w_refusal_problems(witness, w, t4, tar, brewed, env, calls):
    """While disk.md's Identity is its placeholder: four runs refused before anything is made."""
    import checkwitness as cw
    p = []
    for k, (label, backend, ident) in enumerate(W_REFUSALS):
        cdir = os.path.join(t4, "refusal%d" % k)
        a, argv, cap = witness_args(cdir, tar, brewed["part"], brewed["prov"], backend=backend, identity=ident)
        rec_before = open(a["--witness-record"], "rb").read()
        res = run_witness8d(witness, argv, env, WITNESS_T_S["refusal"], os.path.join(cdir, "out.txt"))
        last = cw.last_line(res["out"])
        q = []
        if res["timed_out"]:
            q.append("it did not end within %d s" % WITNESS_T_S["refusal"])
        if res["rc"] != 3 or not last.startswith("witness: no verdict ") or "identity" not in last.lower():
            q.append("exit %s and last line %r, not 3 and a no verdict naming the identity; its last lines: %s"
                     % (res["rc"], last, w_tail(res["out"])))
        try:
            if w["parse_verdict"](last)[0] != "no verdict":
                q.append("the last line is not a no verdict")
        except ValueError:
            q.append("the last line is not a verdict line")
        log = text(a["--log"]) if os.path.exists(a["--log"]) else ""
        if not log or cw.last_line(log) != last:
            q.append("the log does not end with the verdict line")
        if W_STEP_RE.search(res["out"]) or W_STEP_RE.search(log):
            q.append("a step was started before the refusal")
        made = [x for x in ("tree", "brewed", "regrown") if os.path.exists(os.path.join(a["--workdir"], x))]
        if made:
            q.append("a refusal before anything is made made %s" % made)
        if os.path.exists(cap):
            q.append("the stub was called")
        if os.path.exists(calls):
            q.append("claude was called")
            os.remove(calls)
        if open(a["--witness-record"], "rb").read() != rec_before:
            q.append("the refusal changed the scratch witness record")
        if res["left"]:
            q.append("its session left %r" % res["left"])
        p += ["%s: %s" % (label, x) for x in q]
        if not q:
            say("refused, %s: %s, exit 3, %.1f s" % (label, last, res["elapsed"]))
    return p


def w_agree_problems(witness, w, dd, g, t4, tar, brewed, env, calls, seed):
    """The agree run: disk-fast as the brewed part; the regrow through the stub's json, its
    first answer not assembling (candidate 1 spent, W5), its second disk-good in flat form."""
    import checkwitness as cw
    src, body, p = regrow_body(t4)
    if p:
        return p, None
    cdir = os.path.join(t4, "agree")
    a, argv, cap = witness_args(cdir, tar, brewed["part"], brewed["prov"], answers=src)
    rec_before = text(a["--witness-record"])
    seed_before = open(a["--seed-record"], "rb").read()
    fast16 = sha256(open(brewed["part"], "rb").read())[:16]
    want_line, want_code = w["verdict_line"]("agree", "disk", fast16)
    t0 = time.time()
    res = run_witness8d(witness, argv, env, WITNESS_T_S["agree"], os.path.join(cdir, "out.txt"))
    p, log = w_outcome_problems(res, a, want_line, want_code, seed_before)
    lines = log.splitlines()
    hashes = [dd["held_out_sha256"](HELD_OUT_SEED_T4, n) for _, n in dd["DISKS"]]
    if not any("held-out seed %d, " % HELD_OUT_SEED_T4 in s and all(h in s for h in hashes) for s in lines):
        p.append("the log does not give the held-out seed %d with the block's load hashes at both sizes"
                 % HELD_OUT_SEED_T4)
    seed_line = "seed %d rebuilt: %s %d bytes, matches its line" % (seed["n"], seed["sha256"], seed["bytes"])
    if not any(seed_line in s for s in lines):
        p.append("the log does not say %r" % seed_line)
    loads = {m.group(1): tuple(int(x) for x in m.groups()[1:]) for m in (BREWED_LOAD_RE.search(s) for s in lines) if m}
    want = {d: tuple(RUN_PART["fast"][k] for k in ("median", "worst", "size")) for d in ("twin", "hp")}
    if loads != want:
        p.append("the brewed part's load lines give %r, not item 9's %r" % (loads, want))
    steps = w_steps(lines)
    names = [n for _, n, _ in steps]
    at = {}
    for need in ("door", "events", "held-out", "lines-frozen", "lines-held-out"):
        if need not in names:
            p.append("the log names no step %s" % need)
        else:
            at[need] = [i for i, n, _ in steps if n == need][0]
    passes = [i for i, s in enumerate(lines) if "rehearsal: PASS" in s]
    if len(passes) != 2:
        p.append("%d rehearsal: PASS lines, not 2 (the brewed part's and the regrow's)" % len(passes))
    else:
        reh = [i for i, n, _ in steps if "rehearsal" in n and i < passes[0]]
        if not reh:
            p.append("no step named with rehearsal before the brewed part's rehearsal: PASS")
        else:
            if any(LIVE_WORDS in s for s in lines[reh[-1]:passes[0]]):
                p.append("the brewed part's rehearsal ran %s (deviation 17: the witness's does not)" % LIVE_WORDS)
            if len(at) == 5 and not at["door"] < at["events"] < at["held-out"] < reh[-1]:
                p.append("the door, events, held-out and rehearsal steps are not in that order")
        clean2 = [i for i, s in enumerate(lines) if "clean check 2: passes" in s]
        if len(clean2) != 1 or not passes[0] < clean2[0] < passes[1]:
            p.append("'clean check 2: passes' is not once between the two rehearsals")
        else:
            grow = [i for i, n, _ in steps if "grow" in n and clean2[0] < i < passes[1]]
            if not grow:
                p.append("no step named with grow between the second clean check and the regrow's rehearsal")
            rounds = [(i, m.groups()) for i, m in ((i, W_ROUND_RE.search(s)) for i, s in enumerate(lines)) if m]
            want_r = [("1", "1", cw.tokens_text(cw.STUB_USAGE[0])), ("2", "1", cw.tokens_text(cw.STUB_USAGE[1]))]
            if [r for _, r in rounds] != want_r or not all(grow and grow[0] < i < passes[1] for i, _ in rounds):
                p.append("the regrow's round lines are %r, not candidate 1's round 1 and candidate 2's round 1 with "
                         "the stub's tokens, inside the grow step (W5)" % [r for _, r in rounds])
        if len(at) == 5 and not passes[1] < at["lines-frozen"] < at["lines-held-out"]:
            p.append("the steps lines-frozen and lines-held-out do not follow the regrow's rehearsal, in that order")
    calls_made = cw.calls_of(cap)
    if len(calls_made) != 2 or not all(cw.flags_ok(c, "json") for c in calls_made):
        p.append("the stub was called %d times, not twice with -p, no tools, json and the model (W5)" % len(calls_made))
    if os.path.exists(calls):
        p.append("claude was called")
        os.remove(calls)
    run = a["--workdir"]
    tree = os.path.join(run, "tree")
    for x in ("tree", "brewed", "regrown"):
        if not os.path.isdir(os.path.join(run, x)):
            p.append("the run's folder has no %s/" % x)
    got = cw.stored_parts(os.path.join(tree, "germline"))
    reg16 = None
    if len(got) != 1 or got[0][96:] != body:
        p.append("tree/germline/ holds %d parts, not the regrown disk-good once"
                 % len(got) if len(got) != 1 else "tree/germline/'s part does not hold disk-good's flat body")
    else:
        reg16 = sha256(got[0])[:16]
        try:
            g["check_part"](got[0], "disk")
        except ValueError as exc:
            p.append("the regrown part fails the door for the disk slot: %s" % exc)
        if reg16 == fast16:
            p.append("the regrown build is the brewed part's")
        if len(passes) == 2 and not any(reg16 in s for s in lines[passes[0]:]):
            p.append("the log does not name the regrown build %s after the brewed rehearsal" % reg16)
    caches = [r for r, ds, _ in os.walk(tree) if "__pycache__" in ds] if os.path.isdir(tree) else []
    if caches:
        p.append("tree/ holds __pycache__ in %d folders (A8)" % len(caches))
    p += w_record_problems(w, a, rec_before, t0, res["elapsed"], fast16, "agree", "-", seed)
    return p, (res, fast16, reg16)


def w_planted_problems(witness, w, t4, tar, tag, brewed, env, calls, seed, what, ran, never):
    """One planted brewed part: the verdict `diverge disk <what>`, only the steps in ran, none
    whose name holds a word of never, no clean check 2, no regrown/, no backend call."""
    import checkwitness as cw
    cdir = os.path.join(t4, tag)
    a, argv, cap = witness_args(cdir, tar, brewed["part"], brewed["prov"])
    rec_before = text(a["--witness-record"])
    seed_before = open(a["--seed-record"], "rb").read()
    sha16 = sha256(open(brewed["part"], "rb").read())[:16]
    want_line, want_code = w["verdict_line"]("diverge", "disk", what)
    t0 = time.time()
    res = run_witness8d(witness, argv, env, WITNESS_T_S["planted"], os.path.join(cdir, "out.txt"))
    p, log = w_outcome_problems(res, a, want_line, want_code, seed_before)
    lines = log.splitlines()
    names = [n for _, n, _ in w_steps(lines)]
    for need in ran:
        if need not in names:
            p.append("the log names no step %s" % need)
    for word in never:
        bad = [n for n in names if word in n]
        if bad:
            p.append("a step %s ran after the diverge" % bad[0])
    if any("clean check 2" in s for s in lines):
        p.append("the run reached clean check 2")
    if "held-out" in ran and not any("held-out seed %d, " % HELD_OUT_SEED_T4 in s for s in lines):
        p.append("the log does not give the held-out seed %d" % HELD_OUT_SEED_T4)
    run = a["--workdir"]
    if not os.path.isdir(os.path.join(run, "brewed")):
        p.append("the run's folder has no brewed/")
    for x in ("regrown", os.path.join("tree", "germline")):
        if os.path.exists(os.path.join(run, x)):
            p.append("the run made %s/" % x)
    if os.path.exists(cap):
        p.append("the stub was called")
    if os.path.exists(calls):
        p.append("claude was called")
        os.remove(calls)
    p += w_record_problems(w, a, rec_before, t0, res["elapsed"], sha16, "diverge", what, seed)
    return p, res


def run_witness():
    """Test 4, the witness: refusals while disk.md's Identity is the placeholder, the agree run
    on a canned disk part, and three planted parts, each caught by its first failing check."""
    import checkwitness as cw
    import parts
    import parts8d
    d, why = draft_dir()
    if why:
        print("    - " + why)
        return 1
    witness = path_of("broker/witness.py")
    for q in (witness, path_of("stage8/PARTS.md"), path_of("stage8/WITNESS.md"), path_of("plans/parts/disk.md"),
              path_of("broker/molt.py")):
        if d and q.startswith(d):
            say("the draft: %s (DISK_8D_DRAFT)" % os.path.relpath(q, REPO))
    try:
        _, g, _ = parts8d.load8d(path_of("stage8/PARTS.md"))
        plan = bench_disk().read_plan(path_of("plans/parts/disk.md"))
        w, dd = disk_blocks(path_of("stage8/WITNESS.md"))
        seed = parts.current_seed(parts.parse_seed_record(text(RECORDS[0])))
    except (ValueError, KeyError, OSError, StopIteration) as exc:
        print("    - the witness cannot start: %s" % exc, flush=True)
        return 1
    stick = os.path.join(OUT, "stick.img")
    if not os.path.exists(stick):
        print("    - the witness cannot start: no stage8/out/stick.img (the gate builds first)", flush=True)
        return 1
    held = cw.held_ports()
    if held:
        print("    - ports %s are held; test 4 runs alone" % held, flush=True)
        return 1
    real_before = {q: sha256(open(q, "rb").read()) for q in RECORDS}
    shutil.rmtree(T4, ignore_errors=True)
    os.makedirs(T4)
    env, calls = witness_env(T4)
    key = parts.molt_key("disk", TWIN_IDENTITY)
    t0 = time.time()
    ok = True
    probs, brewed, prov = brewed_fast(T4, key)
    ok &= report(probs, "the canned disk part: molt.py --grow disk --canned disk-fast on the twin's identity beats, "
                 "and its germline entry is the brewed part with its provenance")
    if ok:
        tar = os.path.join(T4, "tree-clean.tar")
        cw.make_tree_tar(tar)
        if plan.get("placeholder"):
            ok &= report(w_refusal_problems(witness, w, T4, tar, brewed, env, calls),
                         "the refusals: with disk.md's placeholder, a real run with or without --identity and a stub "
                         "run with no or a malformed --identity, each refused naming the identity, exit 3, nothing "
                         "made, no backend called")
        else:
            say("disk.md's Identity is filled: the placeholder's refusals do not arise, and no run without "
                "--backend-cmd is made here")
        probs, got = w_agree_problems(witness, w, dd, g, T4, tar, brewed, env, calls, seed)
        if got:
            res, fast16, reg16 = got
            line = "the agree run: %s, exit 0, %.1f s; seed %d rebuilt, the brewed disk-fast at 42, 44 and 792 on " \
                   "both disks, its rehearsal without i8042 live, the second clean check, the regrow through the " \
                   "stub's json (candidate 1 spent unassembled, candidate 2 disk-good in flat form, %s), its lines " \
                   "on both loads, one agree line" % (cw.last_line(res["out"]), res["elapsed"], seed["n"], reg16)
        else:
            line = ""
        ok &= report(["the agree run: %s" % x for x in probs], line)
        fast_prov = dict(prov)
        lengths = [len(plan["loads"][k]["cmds"]) for k in ("twin", "hp")]
        ops = [dd["held_out"](HELD_OUT_SEED_T4, n) for _, n in dd["DISKS"]]
        firsts = []
        for o in ops:
            i = next((k for k, (op, lba, _) in enumerate(o) if op == 0 and lba == MISREAD_LBA), None)
            firsts.append(i)
            if i is not None:
                break
        firsts += [None] * (len(ops) - len(firsts))
        misread_at = dd["run_position"]([len(o) for o in ops], firsts)
        planted = [
            ("door", g["liar_stored"](open(os.path.join(FIX, "disk-liar.bin"), "rb").read()), "liar",
             w["what_for"]("door"), ("door",), ("events", "held-out", "rehearsal", "grow", "lines")),
            ("events", open(os.path.join(FIX, "disk-stray.bin"), "rb").read(), "stray",
             w["what_for"]("events", byte=dd["position"](lengths, 0, lengths[0])), ("door", "events"),
             ("held-out", "rehearsal", "grow", "lines")),
            ("held-out", open(os.path.join(FIX, "disk-misread.bin"), "rb").read(), "misread",
             w["what_for"]("held-out", byte=misread_at) if misread_at is not None else None,
             ("door", "events", "held-out"), ("rehearsal", "grow", "lines")),
        ]
        for tag, part, name, what, ran, never in planted:
            if what is None:
                ok &= report(["the planted %s: the held-out seed %d never reads LBA %d, so it cannot catch disk-misread"
                              % (tag, HELD_OUT_SEED_T4, MISREAD_LBA)], "")
                continue
            paths = planted_brewed(T4, tag, part, fast_prov, name)
            probs, res = w_planted_problems(witness, w, T4, tar, tag, paths, env, calls, seed, what, ran, never)
            ok &= report(["the planted %s (%s): %s" % (tag, name, x) for x in probs],
                         "the planted %s: %s's part gives %s, exit %d, %.1f s; steps %s only; one diverge line"
                         % (tag, name, cw.last_line(res["out"]), res["rc"], res["elapsed"], ", ".join(ran)))
    for q, h in real_before.items():
        if sha256(open(q, "rb").read()) != h:
            say("test 4 changed the real %s" % os.path.relpath(q, REPO))
            ok = False
    say("the witness: %s (%.0f s)" % ("as the plan says" if ok else "NOT as the plan says", time.time() - t0))
    if ok:
        shutil.rmtree(T4, ignore_errors=True)
    return 0 if ok else 1


def tool_verdict(tool, tool_input):
    """The repo's hook on one tool call, given as json on its stdin."""
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input})
    r = subprocess.run([sys.executable, HOOK], input=payload.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=REPO))
    return {0: "ALLOW", 2: "DENY"}.get(r.returncode, "EXIT %d" % r.returncode)


def protected_paths():
    """The hook's PROTECTED tuple, read from its source without running it."""
    import ast
    for node in ast.parse(text(HOOK)).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PROTECTED" for t in node.targets):
            return set(ast.literal_eval(node.value))
    return set()


def run_cage():
    """Test 4, the bodyguard: ring 8d's frozen paths in PROTECTED, denied to Write and Edit and
    to the spellings that mutate them, still readable; the four openings closed again; the
    builder's files writable; the ring's commands allowed; the payload table 0 wrong, with rows
    for the new paths; DISK_8D_DRAFT unset."""
    p = []
    if os.environ.get("DISK_8D_DRAFT"):
        p.append("DISK_8D_DRAFT is set (%s): test 4 judges the repo, never a draft" % os.environ["DISK_8D_DRAFT"])
    prot = protected_paths()
    frozen = frozen_8d()
    for rel in frozen:
        if rel not in prot:
            p.append("%s is not in the hook's PROTECTED" % rel)
        for q in (rel, os.path.join(REPO, rel)):
            for tool, ti in (("Write", {"file_path": q, "content": "x"}),
                             ("Edit", {"file_path": q, "old_string": "a", "new_string": "b"})):
                v = tool_verdict(tool, ti)
                if v != "DENY":
                    p.append("the hook %ss %s on %s" % (v.lower(), tool, q))
        if tool_verdict("Read", {"file_path": os.path.join(REPO, rel)}) != "ALLOW":
            p.append("the hook does not let Read reach %s" % rel)
    for rel in WRITE_ALLOW_8D:
        if tool_verdict("Write", {"file_path": rel, "content": "x"}) != "ALLOW":
            p.append("the hook denies Write on %s, which is never frozen" % rel)
    for c in SPOT_ALLOW_8D:
        if tool_verdict("Bash", {"command": c}) != "ALLOW":
            p.append("the hook denies %r" % c)
    for c in SPOT_DENY_8D:
        if tool_verdict("Bash", {"command": c}) != "DENY":
            p.append("the hook allows %r" % c)
    r = subprocess.run([sys.executable, PAYLOADS], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    m = re.fullmatch(r"(\d+) payloads: (\d+) must be denied, (\d+) must be allowed, (\d+) wrong", last)
    if r.returncode != 0 or not m or m.group(4) != "0":
        p.append("the payload table: exit %d, last line %r; want exit 0 and 0 wrong" % (r.returncode, last))
        p += ["  " + s.strip() for s in r.stdout.splitlines() if s.startswith("  WRONG")]
    else:
        say("the payload table: %s" % last)
    table = text(PAYLOADS)
    for rel in list(FROZEN_8D_NEW) + [r_ for r_ in FROZEN_8D_HP if r_ in frozen]:
        if rel not in table:
            p.append("the payload table has no row naming %s" % rel)
    if "stage8/fixtures/disk-" not in table:
        p.append("the payload table has no row naming a disk fixture")
    return 0 if report(["the cage: %s" % x for x in p],
                       "the cage: %d paths in PROTECTED (ring 8d's %d, its %d fixtures, the four openings closed again%s), "
                       "denied Write and Edit (relative and absolute) and %d spellings, readable; %d files writable; %d "
                       "commands allowed; the payload table 0 wrong with rows for the new paths; DISK_8D_DRAFT unset"
                       % (len(frozen), len(FROZEN_8D_NEW), 2 * len(DISK_FATES),
                          ", the HP-day tools" if any(r_ in frozen for r_ in FROZEN_8D_HP) else "",
                          len(SPOT_DENY_8D), len(WRITE_ALLOW_8D), len(SPOT_ALLOW_8D))) else 1


def git_state():
    """(HEAD, git status --porcelain or None) at the repo root, without taking git's lock."""
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    h = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, env=env)
    s = subprocess.run(["git", "status", "--porcelain"], cwd=REPO, capture_output=True, text=True, env=env)
    return h.stdout.strip(), (s.stdout if s.returncode == 0 else None)


def gate_headers():
    if not os.path.exists(GATE_LOG):
        return []
    with open(GATE_LOG, encoding="utf-8", errors="replace") as fh:
        return [s.rstrip("\n") for s in fh if s.startswith(GATE_HEADER_PREFIX)]


def run_pair_record(ran, fails):
    """At the end of a run of tests 1, 2 and 3 alone: the record test 4 checks."""
    if sorted(set(ran.split())) != ["1", "2", "3"] or len(ran.split()) != 3:
        return 0
    head, status = git_state()
    rec = {"header": os.environ.get("GATE_8D_HEADER", ""), "head": head, "status": status, "fails": int(fails),
           "tests": "1 2 3", "draft": os.environ.get("DISK_8D_DRAFT") or None,
           "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    with open(PAIR_FILE, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1)
    say("recorded for test 4: tests 1 2 3 %s at %s, the tree %s%s (%s)"
        % ("PASS" if rec["fails"] == 0 else "FAIL", head[:12], "clean" if status == "" else "NOT clean",
           ", on a draft (%s): never the closing gate" % rec["draft"] if rec["draft"] else "",
           os.path.relpath(PAIR_FILE, REPO)))
    return 0


def run_pair(ran, fails):
    """Test 4, the pair: the first command's record, its HEAD, a clean tree, no run between."""
    header = os.environ.get("GATE_8D_HEADER", "")
    head, status = git_state()
    p = []
    if status is None:
        p.append("git status failed at the repo root")
    elif status:
        lines = status.splitlines()
        p.append("the tree is not clean now: %d path(s) changed or untracked, first %r" % (len(lines), lines[0]))
    if {"1", "2", "3"} <= set(ran.split()):
        what = "tests 1, 2 and 3 ran first in this same run"
        if int(fails):
            p.append("tests 1 to 3 ran first in this run and did not all pass")
        if os.environ.get("DISK_8D_DRAFT"):
            p.append("tests 1 to 3 ran in this run on a draft (DISK_8D_DRAFT=%s): a draft never stands in for the "
                     "closing gate (ruling C)" % os.environ["DISK_8D_DRAFT"])
    else:
        what = "the first command, ./stage8/test-8d.sh 1 2 3, recorded in %s" % os.path.relpath(PAIR_FILE, REPO)
        try:
            with open(PAIR_FILE, encoding="utf-8") as fh:
                rec = json.load(fh)
        except (OSError, ValueError):
            rec = None
            p.append("there is no record of the first command, ./stage8/test-8d.sh 1 2 3 (%s): the gate is two "
                     "commands on one commit, nothing run between them" % os.path.relpath(PAIR_FILE, REPO))
        if rec is not None:
            hs = gate_headers()
            if not header or not hs or hs[-1] != header:
                p.append("this run's header is not the last in %s" % os.path.relpath(GATE_LOG, REPO))
            elif len(hs) < 2 or hs[-2] != rec.get("header"):
                p.append("another run of this gate came between the first command and this one: the header before "
                         "this run's is %r, the first command's %r" % (hs[-2] if len(hs) > 1 else None, rec.get("header")))
            if rec.get("fails") != 0:
                p.append("the first command did not pass: %r test(s) failed" % rec.get("fails"))
            if rec.get("head") != head:
                p.append("the first command ran on %s; HEAD is %s now" % (str(rec.get("head"))[:12], head[:12]))
            if rec.get("status") != "":
                p.append("the tree was not clean when the first command ran")
            if "draft" not in rec:
                p.append("the first command's record does not say whether it ran on a draft (no \"draft\" key)")
            elif rec["draft"] is not None:
                p.append("the first command ran on a draft (DISK_8D_DRAFT=%s): a draft never stands in for the "
                         "closing gate (ruling C)" % rec["draft"])
    return 0 if report(["the pair: %s" % x for x in p], "the pair: %s; one commit, %s, the tree clean"
                       % (what, head[:12])) else 1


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
    if argv[:1] == ["--twin"] and all(c in T3_CASES for c in argv[1:]):
        return run_twin(argv[1:] or list(T3_CASES))
    if argv == ["--witness"]:
        return run_witness()
    if argv == ["--cage"]:
        return run_cage()
    if argv[:1] in (["--pair"], ["--pair-record"]) and len(argv) == 3 and argv[2].isdigit():
        return (run_pair if argv[0] == "--pair" else run_pair_record)(argv[1], argv[2])
    if argv[:1] == ["--stub"] and len(argv) > 1:
        return run_stub(argv[1:])
    print("usage: checkmolt8d.py --ports | --records | --document | --pipeline | --twin [a b c d e f g] | --witness "
          "| --cage | --pair RAN FAILS | --pair-record RAN FAILS")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
