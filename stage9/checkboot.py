#!/usr/bin/env python3
"""stage9/checkboot.py - ring 9a item 1's checks (stage9/spec-9a.md, "The plan", item 1).

    python3 stage9/checkboot.py [offline | twin | all]        (all by default)

offline, under a minute, no QEMU: the image made twice the same; every refusal of stage9/bootdisk.py,
each leaving the disk unchanged; install, judged over the whole sparse disk by exact bytes made here,
from DISK.md's own Python (broker/metal.py) with entry 2 patched in by hand, never by the tool's
table code, and read by util-linux's partx; a stop planted after every single write and twice
inside the 4 KiB one, each finished by the same word; remove giving the first bytes back; the same
on a disk holding the area of 1 January's closing copy (its notes counted, never printed).

twin, with OVMF in QEMU: seed 4 formats a sparse disk of the HP's 488,397,168 sectors on AHCI port 0
and notes are typed; the tool installs; with no stick, GermOS starts from the disk by
EFI/BOOT/BOOTX64.EFI, then by germos restart, then twice more from cold; every note is still there;
with the first file taken away, OVMF does not start bootmgfw.efi by itself, and does by a boot
entry made as efibootmgr makes one; with a marked stick in too and USB first, the stick wins.

One "check: <name>: ok" or "check: <name>: FAIL - <why>" line each; the last line is
"checkboot: PASS" or "checkboot: FAIL (<n> of <m>)". Exit 0 on PASS. Everything is written under
stage9/out/checkboot/; image files only. Ports 9997 to 9999 must be free for the twin part.
"""

import contextlib
import errno
import hashlib
import io
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import uuid
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "checkboot")
for sub in ("stage9", "stage8", "stage7", "stage6", "stage3", "broker"):
    sys.path.insert(0, os.path.join(REPO, sub))
import bootdisk  # noqa: E402  - the tool under test
import mkesp  # noqa: E402
import metal  # noqa: E402  - DISK.md's Python, verbatim: the old table, made independently
import checknotes  # noqa: E402  - NOTEBOOK.md's records and parser
import checkplans  # noqa: E402  - HOME.md's parser
import rehearse8d  # noqa: E402  - sparse_duplicate, differing, extents
import copy8d  # noqa: E402  - the closing copy's container
import checkmetal  # noqa: E402  - the twin's CPU, display and cage
import twin  # noqa: E402  - Driver, keyname
from plans import plan_keyname  # noqa: E402
from rehearse import KEY_GAP  # noqa: E402

N_HP = 488397168
SECTOR = 512
HEAD = 67584
COPY_AT = 1048576
ESP_FIRST, ESP_SECTORS = 69632, 131072
# Entry 2 as the spec fixes it, typed here as stored on the disk: the EFI system partition's type
# (c12a7328-f81f-11d2-ba4b-00a0c93ec93b), the tool's fixed partition GUID, LBA 69,632 to 200,703.
ENTRY2 = (bytes.fromhex("28732ac11ff8d211ba4b00a0c93ec93b") + bytes.fromhex("529c1d4a3b7e604f9d8e5b2c0f9a6e17")
          + struct.pack("<QQQ", 69632, 200703, 0) + "GermOS boot".encode("utf-16-le").ljust(72, b"\0"))
BOOT_PART_GUID = "4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17"
SEED = mkesp.SEED
RELEASE_STICK = os.path.join(REPO, "stage8", "out", "release-8d", "stick.img")
CLOSING = "/srv/germos/inputs/hp-8d/closing-8d-20270101-122023.gmc"
OVMF = "/usr/share/ovmf/OVMF.fd"
READY = rb"S7: keyboard ready"
TYPED = ["a note typed before the boot partition", "the second line before it", "and a third, from the seed"]
PLANTED = ["molt i8042 shadow dd052b56e8cee593 3 1000 5000", "molt i8042 undo generic"]   # wakes the order line
AFTER = "a note typed on the first start from the disk"
MARK = (b"S7: link up", b"S7: STICK 9")       # the stick's copy of the seed says this instead
BOOT_LIMIT_S = 300
WORD_S = 3.0

results = []


def say(line):
    print(line, flush=True)


def result(name, problems):
    results.append(not problems)
    say("check: %s: %s" % (name, "ok" if not problems else "FAIL - " + "; ".join(str(p) for p in problems[:4])))
    return not problems


# ------------------------------------------------------- bytes made here ----

def tables_here(n):
    """{lba: 512 bytes} of the old and the new tables: the old from DISK.md's build_gpt, the new
    from it with entry 2 put in and the CRCs taken again, by hand."""
    old = metal.build_gpt(n)
    array = b"".join(old[2 + i] for i in range(32))
    array = array[:256] + ENTRY2 + array[384:]
    new = dict(old)
    for i in range(32):
        new[2 + i] = new[n - 33 + i] = array[i * SECTOR:(i + 1) * SECTOR]
    for lba in (1, n - 1):
        h = bytearray(old[lba])
        h[88:92] = struct.pack("<I", zlib.crc32(array) & 0xFFFFFFFF)
        h[16:20] = bytes(4)
        h[16:20] = struct.pack("<I", zlib.crc32(bytes(h[:92])) & 0xFFFFFFFF)
        new[lba] = bytes(h)
    return old, new


def home_header():
    h = bytearray(SECTOR)
    h[0:8] = b"GERMHOME"
    struct.pack_into("<II", h, 8, 1, 512)
    struct.pack_into("<QQQQ", h, 16, 1, 8, 9, 32768)
    return bytes(h)


def read(path, lba, count=1):
    with open(path, "rb") as fh:
        fh.seek(lba * SECTOR)
        return fh.read(count * SECTOR)


def write(path, sectors):
    with open(path, "r+b") as fh:
        for lba, data in sorted(sectors.items()):
            fh.seek(lba * SECTOR)
            fh.write(data)


def blank(path, n):
    if os.path.exists(path):
        os.remove(path)
    with open(path, "wb") as fh:
        fh.truncate(n * SECTOR)


def old_disk(path, n=N_HP):
    """GermOS's disk without the boot partition, as DISK.md and the two store documents make it,
    with three notes, and strangers' bytes where the image and the copy will go and beyond."""
    blank(path, n)
    old, _ = tables_here(n)
    sectors = dict(old)
    sectors[2048] = checknotes.expected_header(32768 * SECTOR)
    sectors[34816] = home_header()
    for k, t in enumerate(TYPED, 1):
        sectors[2048 + k] = checknotes.expected_record(k, t)
    for lba in (ESP_FIRST, ESP_FIRST + 5000, COPY_AT + 2048, COPY_AT + 70000, 300000):
        if lba < n - 34:
            sectors[lba] = b"someone else's old bytes ".ljust(SECTOR, b"~")
    write(path, sectors)
    return path


def digest(path):
    """The file's size, its data extents and their bytes, hashed: equal means unchanged."""
    h = hashlib.sha256(b"%d" % os.path.getsize(path))
    with open(path, "rb") as fh:
        for d, e in rehearse8d.extents(path):
            fh.seek(d)
            h.update(b"%d %d" % (d, e))
            h.update(fh.read(e - d))
    return h.hexdigest()


def notes_on(path):
    return checknotes.parse_notebook(read(path, 2048, 32768))


# ------------------------------------------------------ running the tool ----

def tool(*args, root="/"):
    """bootdisk.main in this process: (exit, lines)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = bootdisk.main(list(args), root)
    return rc, buf.getvalue().splitlines()


def tool_cli(*args):
    r = subprocess.run([sys.executable, os.path.join(HERE, "bootdisk.py")] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout.splitlines()


@contextlib.contextmanager
def planted(after, part=None):
    """The tool's own write function fails after its after-th write: that write finished, or only
    its first `part` bytes written."""
    real = bootdisk.Disk.write
    calls = [0]

    def write_then_fail(self, lba, data):
        calls[0] += 1
        if calls[0] < after:
            return real(self, lba, data)
        if part is None:
            real(self, lba, data)
        else:
            os.pwrite(self.fd, data[:part], lba * SECTOR)
            os.fsync(self.fd)
        raise OSError(errno.EIO, "planted stop after write %d" % after)
    bootdisk.Disk.write = write_then_fail
    try:
        yield
    finally:
        bootdisk.Disk.write = real


@contextlib.contextmanager
def counted(box):
    real = bootdisk.Disk.write

    def write_counted(self, lba, data):
        box.append(lba)
        return real(self, lba, data)
    bootdisk.Disk.write = write_counted
    try:
        yield
    finally:
        bootdisk.Disk.write = real


def expected(base, n, image, upto):
    """{lba: bytes} that must differ from base after install's steps up to `upto` (1 copy,
    2 image, 3 backup array, 4 backup header, 5 LBA 0-7, or "hdr" for LBA 0 and 1 of step 5)."""
    old, new = tables_here(n)
    want = {}
    steps = ["copy", "image", "barr", "bhdr", "hdr", "arr"]
    cut = {1: 1, 2: 2, 3: 3, 4: 4, "hdr": 5, 5: 6}[upto]
    head = read(base, 0, HEAD)
    for step in steps[:cut]:
        if step == "copy":
            for i in range(HEAD):
                want[COPY_AT + i] = head[i * SECTOR:(i + 1) * SECTOR]
        elif step == "image":
            for i in range(ESP_SECTORS):
                want[ESP_FIRST + i] = image[i * SECTOR:(i + 1) * SECTOR]
        else:
            lba = {"barr": n - 33, "bhdr": n - 1, "hdr": 1, "arr": 2}[step]
            want[lba] = new[lba]
    return {lba: d for lba, d in want.items() if read(base, lba) != d}


def same_as(base, path, want):
    """Problems unless path differs from base in exactly the sectors of want, with want's bytes."""
    got = rehearse8d.differing(base, path)
    if got == want:
        return []
    extra = sorted(set(got) - set(want))
    wrong = sorted(k for k in want if got.get(k, read(base, k)) != want[k])
    return ["unexpected changes at LBA %s, wrong or missing at LBA %s" % (extra[:5] or "none", wrong[:5] or "none")]


def last(lines):
    return lines[-1] if lines else "(no output)"


def state_of(lines):
    words = {"the disk: GermOS's disk without the boot partition": "old",
             "the disk: GermOS's disk with the boot partition": "new"}
    for line in lines:
        if line in words:
            return words[line]
        if line.startswith("the disk: half-way"):
            return "half-way"
    return None


# ------------------------------------------------------------ offline ----

def offline():
    work = os.path.join(OUT, "offline")
    os.makedirs(work, exist_ok=True)
    t0 = time.time()

    # The image, twice.
    a, b = os.path.join(work, "esp-a.img"), os.path.join(OUT, "esp-9a.img")
    sa, sb = mkesp.make(a), mkesp.make(b)
    p = [] if sa == sb and open(a, "rb").read() == open(b, "rb").read() else ["two makings differ"]
    seed = open(SEED, "rb").read()
    for path in mkesp.PATHS:
        r = subprocess.run(["mtype", "-i", b, path], capture_output=True)
        if r.stdout != seed:
            p.append("%s is not seed 4" % path)
    if hashlib.sha256(seed).hexdigest() != mkesp.SEED_SHA256:
        p.append("the seed file is not seed 4")
    os.remove(a)
    result("the image, made twice, byte for byte the same, seed 4 at both paths, sha256 %s" % sb, p)
    image = open(b, "rb").read()

    # The tool's tables against DISK.md's and the hand-made new one, on two sizes.
    p = []
    for n in (N_HP, bootdisk.MIN_N, 3 * 10 ** 9):
        old, new = tables_here(n)
        for boot, want in ((False, old), (True, new)):
            for lba, data in bootdisk.table(n, boot).values():
                if b"".join(want[lba + i] for i in range(len(data) // SECTOR)) != data:
                    p.append("n %d boot %s: LBA %d" % (n, boot, lba))
    result("the tool's old and new tables equal DISK.md's and the hand-made new one, on three sizes", p)

    # Install on an old disk, judged over the whole disk.
    base = old_disk(os.path.join(work, "base.img"))
    disk = os.path.join(work, "disk.img")
    rehearse8d.sparse_duplicate(base, disk)
    rc, out = tool("check", disk)
    result("check on an old disk: reads only, says old, PASSED", [] if rc == 0 and state_of(out) == "old"
           and last(out).startswith("PASSED") and digest(disk) == digest(base) else [last(out)])
    rc, out = tool("install", disk, "--esp", b)
    full = expected(base, N_HP, image, 5)
    p = same_as(base, disk, full) if rc == 0 and last(out).startswith("PASSED") else [last(out)]
    copy_line = [x for x in out if x.startswith("the copy: sha256 ")]
    if hashlib.sha256(read(base, 0, HEAD)).hexdigest() not in (copy_line or [""])[0]:
        p.append("the copy's sha256 line is not LBA 0-67,583's")
    result("install on an old disk: PASSED; only LBA 1, 2, N-33, N-1, the image and the copy changed, "
           "to the bytes made here", p)
    installed = os.path.join(work, "installed.img")
    rehearse8d.sparse_duplicate(disk, installed)
    say("  install's lines: " + " | ".join(x for x in out if x.startswith(("step", "the copy", "LBA 2,048"))))

    p = []
    try:
        head = read(disk, 0, 34)
        _, usable = metal.parse_header(head[SECTOR:2 * SECTOR], N_HP)
        ents = metal.parse_entries(head[2 * SECTOR:], usable)
        found = [(e["index"], e["first"], e["last"], e["name"]) for e in ents]
        if found != [(0, 2048, 34815, "GermOS notes"), (1, 34816, 67583, "GermOS home"), (2, 69632, 200703, "GermOS boot")]:
            p.append("DISK.md's parser reads %r" % found)
    except ValueError as exc:
        p.append("DISK.md's parser refuses it: %s" % exc)
    r = subprocess.run(["partx", "--show", "--bytes", "--noheadings", "--output", "NR,START,END,TYPE,UUID,NAME", disk],
                       capture_output=True, text=True)
    rows = [x.split(None, 5) for x in r.stdout.splitlines()]
    want_rows = [["1", "2048", "34815", "50845557-ee34-4731-8b83-d1d6f14fd8c5", "6e5d297e-0ecb-48c5-92c8-4a93f4e98d44", "GermOS notes"],
                 ["2", "34816", "67583", "456d4007-d803-41a0-a661-ca736ddcf96b", "82bc9169-ce31-4fd9-bf05-63c7521726eb", "GermOS home"],
                 ["3", "69632", "200703", "c12a7328-f81f-11d2-ba4b-00a0c93ec93b", BOOT_PART_GUID, "GermOS boot"]]
    if r.returncode or rows != want_rows:
        p.append("partx says %r %s" % (rows, r.stderr.strip()[:200]))
    result("the new table read by DISK.md's parser (the seed's rule) and by util-linux's partx: three partitions", p)

    d = bootdisk.Disk.__new__(bootdisk.Disk)          # the device's read path, on the plain file
    d.device, d.n, d.rfd = True, N_HP, os.open(disk, os.O_RDONLY | os.O_DIRECT)
    try:
        p = [] if d.read(0, HEAD) == read(disk, 0, HEAD) and d.read(N_HP - 33, 33) == read(disk, N_HP - 33, 33) else ["differs"]
    except (OSError, bootdisk.Stop) as exc:
        p = [str(exc)]
    os.close(d.rfd)
    result("the block device's read path (O_DIRECT into an aligned buffer) reads the same bytes", p)

    rc, out = tool("check", disk)
    box = []
    with counted(box):
        rc2, out2 = tool("install", disk, "--esp", b)
    result("check says new; install again writes nothing and PASSES", [] if rc == 0 and state_of(out) == "new" and rc2 == 0
           and not box and same_as(base, disk, full) == [] else [last(out), last(out2), "writes %r" % box])

    rc, out = tool("remove", disk)
    back = expected(base, N_HP, image, 2)
    p = same_as(base, disk, back) if rc == 0 and last(out).startswith("PASSED") else [last(out)]
    result("remove: PASSED; LBA 0-67,583 and the last 33 are the first bytes again; the image and the copy stay", p)
    rc, out = tool("remove", disk)
    result("remove again: old already, PASSED, nothing written", [] if rc == 0 and same_as(base, disk, back) == []
           else [last(out)])

    # Stops after every single write of install, and inside the 4 KiB one; then the same word.
    cases = [(1, None, 1, "old"), (2, None, 2, "old"), (3, None, 3, "half-way"), (4, None, 4, "half-way"),
             (5, None, 5, "new"), (5, 1024, "hdr", "half-way"), (5, 2048, 5, "new")]
    for after, part, upto, word in cases:
        rehearse8d.sparse_duplicate(base, disk)
        with planted(after, part):
            rc, out = tool("install", disk, "--esp", b)
        p = [] if rc == 1 and "planted stop" in last(out) else ["the planted stop gave %r" % last(out)]
        p += same_as(base, disk, expected(base, N_HP, image, upto))
        rc, out = tool("check", disk)
        if state_of(out) != word:
            p.append("check then says %r, not %s" % (state_of(out), word))
        rc, out = tool("install", disk, "--esp", b)
        p += same_as(base, disk, full) if rc == 0 and last(out).startswith("PASSED") else ["again: %r" % last(out)]
        result("install stopped after write %d%s: %s by exact bytes, check says %s; install again PASSED, the same bytes as "
               "an unbroken install" % (after, "" if part is None else " after %d of its 4096 bytes" % part,
                                        "as far as that write", word), p)

    # Stops inside remove, from the installed disk; and a stopped install finished back by remove.
    for after, part in ((1, None), (2, None), (3, None), (3, 1024)):
        rehearse8d.sparse_duplicate(installed, disk)
        with planted(after, part):
            rc, out = tool("remove", disk)
        p = [] if rc == 1 and "planted stop" in last(out) else ["the planted stop gave %r" % last(out)]
        rc, out = tool("remove", disk)
        p += same_as(base, disk, back) if rc == 0 and last(out).startswith("PASSED") else ["again: %r" % last(out)]
        result("remove stopped after write %d%s; remove again PASSED, the first bytes back" %
               (after, "" if part is None else " after %d of its 4096 bytes" % part), p)
    for after, part in ((3, None), (5, 1024)):
        rehearse8d.sparse_duplicate(base, disk)
        with planted(after, part):
            tool("install", disk, "--esp", b)
        rc, out = tool("remove", disk)
        result("install stopped after write %d%s, then remove: PASSED, the first bytes back" %
               (after, "" if part is None else " after %d bytes" % part),
               same_as(base, disk, back) if rc == 0 else [last(out)])

    # Half-way, and GermOS wrote a note since the copy: install refuses, remove finishes.
    rehearse8d.sparse_duplicate(base, disk)
    with planted(3):
        tool("install", disk, "--esp", b)
    write(disk, {2048 + 4: checknotes.expected_record(4, "a note written while half-way")})
    before = digest(disk)
    rc, out = tool("install", disk, "--esp", b)
    p = [] if rc == 1 and "no whole copy" in last(out) and digest(disk) == before else [last(out)]
    rc, out = tool("remove", disk)
    p += [] if rc == 0 and notes_on(disk) == TYPED + ["a note written while half-way"] else [last(out)]
    result("half-way with a note written since the copy: install STOPPED, nothing written; remove PASSED, the note kept", p)

    refusals(work, base, b, image)
    review(work, base, b, image)
    closing(work, b, image)
    dt = time.time() - t0
    result("the offline part in %.1f s, under a minute" % dt, [] if dt < 60 else ["%.1f s" % dt])


def refusals(work, base, esp, image):
    disk = os.path.join(work, "refuse.img")
    n = N_HP
    old, new = tables_here(n)

    def case(name, change, args=("install", None, "--esp", esp), want="STOPPED", words=()):
        rehearse8d.sparse_duplicate(base, disk)
        change(disk)
        before = digest(disk)
        a = [disk if x is None else x for x in args]
        rc, out = tool(*a)
        p = [] if rc == 1 and last(out).startswith(want) and all(w in last(out) for w in words) else [last(out)]
        if digest(disk) != before:
            p.append("the disk changed")
        result("refused: %s - %s" % (name, last(out)[len("STOPPED: "):][:110]), p)

    def alt_lba(d):
        h = bytearray(old[1])
        struct.pack_into("<Q", h, 32, n - 2)
        h[16:20] = bytes(4)
        h[16:20] = struct.pack("<I", zlib.crc32(bytes(h[:92])) & 0xFFFFFFFF)
        write(d, {1: bytes(h)})

    def foreign_third(d):
        array = bytearray(b"".join(old[2 + i] for i in range(32)))
        array[256:384] = (bytes.fromhex("af3dc60f838472478e793d69d8477de4") + bytes(range(16))
                          + struct.pack("<QQQ", 69632, 300000, 0) + "data".encode("utf-16-le").ljust(72, b"\0"))
        for lba in (1, n - 1):
            h = bytearray(old[lba])
            h[88:92] = struct.pack("<I", zlib.crc32(bytes(array)) & 0xFFFFFFFF)
            h[16:20] = bytes(4)
            h[16:20] = struct.pack("<I", zlib.crc32(bytes(h[:92])) & 0xFFFFFFFF)
            write(d, {lba: bytes(h)})
        write(d, {2: bytes(array[:SECTOR]), n - 33: bytes(array[:SECTOR])})

    def someone_else(d):
        blank(d, n)
        t = metal.build_gpt(n)
        t[1] = t[1][:56] + uuid.uuid4().bytes_le + t[1][72:]     # another disk GUID; its CRC now wrong too
        write(d, t)

    case("a blank disk", lambda d: blank(d, n), words=("all zero",))
    case("a table that is not ours", someone_else, words=("primary header",))
    case("a foreign third entry", foreign_third, words=("primary array: its entry 2",))
    case("a wrong AlternateLBA", alt_lba, words=("primary header: its AlternateLBA",))
    case("the notes store without its mark", lambda d: write(d, {2048: bytes(SECTOR)}), words=("notes store",))
    case("the home store without its mark", lambda d: write(d, {34816: bytes(SECTOR)}), words=("home store",))
    case("remove on a table that is not ours", someone_else, args=("remove", None))
    small = os.path.join(work, "small.img")
    old_disk(small, bootdisk.MIN_N - 1)
    before = digest(small)
    rc, out = tool("install", small, "--esp", esp)
    result("refused: a disk too small for the copy - " + last(out)[9:][:90],
           [] if rc == 1 and "this tool needs" in last(out) and digest(small) == before else [last(out)])
    os.remove(small)
    for name, bad in (("an image of the wrong size", image[:-SECTOR]), ("an image that is not FAT32", bytes(len(image)))):
        path = os.path.join(work, "bad.img")
        with open(path, "wb") as fh:
            fh.write(bad)
        case(name, lambda d: None, args=("install", None, "--esp", path), words=("image",))
        os.remove(path)

    def other_image(d):
        rehearse8d.sparse_duplicate(os.path.join(work, "installed.img"), d)
        write(d, {ESP_FIRST + 100: b"changed".ljust(SECTOR, b"!")})
    case("the tables name the boot partition but it holds another image", other_image,
         words=("does not hold this image", "run remove, then install again"))
    rehearse8d.sparse_duplicate(os.path.join(work, "installed.img"), disk)
    write(disk, {ESP_FIRST + 100: b"changed".ljust(SECTOR, b"!")})
    rc1, out1 = tool("remove", disk)
    rc2, out2 = tool("install", disk, "--esp", esp)
    result("the way out it names: remove, then install: both PASSED, the image whole again",
           [] if rc1 == 0 and rc2 == 0 and read(disk, ESP_FIRST, ESP_SECTORS) == image else [last(out1), last(out2)])
    rc, out = tool("check", work)
    result("refused: a folder is neither a disk nor a file", [] if rc == 1 else [last(out)])
    rc, out = tool("install", disk)
    result("usage: a word without its image is exit 2", [] if rc == 2 else [last(out)])
    rc, out = tool_cli("check", os.path.join(work, "installed.img"))
    result("the command line itself: check on the installed disk, PASSED", [] if rc == 0 and last(out).startswith("PASSED")
           else [last(out)])
    os.remove(disk)
    device_checks(work)


@contextlib.contextmanager
def patched(name, fn):
    real = getattr(bootdisk.Disk, name)
    setattr(bootdisk.Disk, name, fn(real))
    try:
        yield
    finally:
        setattr(bootdisk.Disk, name, real)


def review(work, base, esp, image):
    """Item 2's checks, from the reviewer's findings on item 1 (e to j; a is in device_checks)."""
    disk = os.path.join(work, "review.img")
    installed = os.path.join(work, "installed.img")
    esp_sha = hashlib.sha256(image).hexdigest()

    # e. check on a half-way disk: STOPPED, naming install and remove; the partition's sha256 with new pieces.
    rehearse8d.sparse_duplicate(base, disk)
    with planted(3):
        tool("install", disk, "--esp", esp)
    before = digest(disk)
    rc, out = tool("check", disk)
    sha_lines = [x for x in out if x.startswith("the boot partition: sha256 ")]
    p = [] if rc == 1 and last(out).startswith("STOPPED: the disk is half-way") and "install" in last(out) \
        and "remove" in last(out) and sha_lines == ["the boot partition: sha256 " + esp_sha] and digest(disk) == before \
        else [last(out), "%r" % sha_lines]
    result("check on a half-way disk: STOPPED (exit 1), naming install and remove, the partition's sha256; nothing written", p)
    rc, out = tool("check", installed)
    rc0, out0 = tool("check", base)
    p = [] if rc == 0 and "the boot partition: sha256 " + esp_sha in out else [last(out)]
    p += [] if rc0 == 0 and not any(x.startswith("the boot partition:") for x in out0) else ["an old disk got a sha256 line"]
    result("check with new tables prints the boot partition's sha256 (the image's); an old disk prints none", p)

    # j. check with new tables: the notes store against the copy, counts only; the home store whether changed.
    def against(lines):
        return [x for x in lines if x.startswith(("the notes store against", "the home store against"))]
    p = [] if against(out) == ["the notes store against the copy: the copy holds 4 written sectors (the header and "
                               "the notes); every one reads the same today; 0 more written since",
                               "the home store against the copy: the same"] else against(out)
    result("check on the installed disk: the copy's 4 written notes-store sectors read the same, the home store the same", p)
    secret = "a secret note text that must never be printed"
    rehearse8d.sparse_duplicate(installed, disk)
    write(disk, {2048 + 4: checknotes.expected_record(4, secret), 34816 + 1: b"a home entry since".ljust(SECTOR, b"h")})
    rc, out = tool("check", disk)
    p = [] if rc == 0 and against(out) == [
        "the notes store against the copy: the copy holds 4 written sectors (the header and the notes); every one reads "
        "the same today; 1 more written since", "the home store against the copy: changed since the copy"] else against(out) + [last(out)]
    p += ["a note's text was printed"] if any(secret in x for x in out) else []
    result("a note and a home entry written since the copy: check PASSED, '1 more written since', the home store "
           "'changed since the copy', no text printed", p)
    write(disk, {2048 + 2: checknotes.expected_record(2, secret)})
    before = digest(disk)
    rc, out = tool("check", disk)
    p = [] if rc == 1 and "1 of the notes store's sectors in the copy read otherwise today" in last(out) \
        and digest(disk) == before else [last(out)]
    p += ["a note's text was printed"] if any(secret in x for x in out) else []
    result("a note the copy holds reads otherwise today: check STOPPED, the count only, nothing written", p)

    # h. step 1 over an earlier copy that is not the same: said in its line.
    rehearse8d.sparse_duplicate(installed, disk)
    tool("remove", disk)
    write(disk, {2048 + 4: checknotes.expected_record(4, "a note written after the first install")})
    earlier = hashlib.sha256(read(disk, COPY_AT, HEAD)).hexdigest()
    rc, out = tool("install", disk, "--esp", esp)
    step1 = [x for x in out if x.startswith("step 1:")]
    p = [] if rc == 0 and len(step1) == 1 and "over an earlier copy that was not the same (1 sectors differed; its sha256 " \
        "was %s)" % earlier in step1[0] and read(disk, COPY_AT, HEAD) == read(base, 0, 34) + read(disk, 34, HEAD - 34) \
        else step1 + [last(out)]
    result("install after remove and a new note: step 1 says it writes over an earlier copy that was not the same, "
           "with its sha256; PASSED", p)

    # g. The guards made to fail: a write that reads back wrong; notes that change during install, and during remove.
    def wrong_readback(real_write):
        def w(self, lba, data):
            real_read = self.read
            self.read = lambda l, c: bytes(c * SECTOR) if l == lba else real_read(l, c)
            try:
                return real_write(self, lba, data)
            finally:
                del self.read
        return w
    rehearse8d.sparse_duplicate(base, disk)
    with patched("write", wrong_readback):
        rc, out = tool("install", disk, "--esp", esp)
    result("a write that reads back wrong: install STOPPED at once - " + last(out)[9:],
           [] if rc == 1 and "does not read back as written" in last(out) and
           not any(x.startswith("step 2") for x in out) else [last(out)])

    def note_changes_at(step_lba):
        def make(real_write):
            def w(self, lba, data):
                if lba == step_lba:     # something else writes a note sector just before this step's write
                    os.pwrite(self.fd, b"a stray write".ljust(SECTOR, b"?"), (2048 + 30) * SECTOR)
                return real_write(self, lba, data)
            return w
        return make
    rehearse8d.sparse_duplicate(base, disk)
    with patched("write", note_changes_at(0)):
        rc, out = tool("install", disk, "--esp", esp)
    result("a note sector changed during install: STOPPED by the last compare - " + last(out)[9:],
           [] if rc == 1 and "differ from the copy" in last(out) else [last(out)])
    rehearse8d.sparse_duplicate(installed, disk)
    with patched("write", note_changes_at(N_HP - 33)):
        rc, out = tool("remove", disk)
    result("a note sector changed during remove: STOPPED by its compare - " + last(out)[9:],
           [] if rc == 1 and "changed while the tables were put back" in last(out) else [last(out)])
    os.remove(disk)


def device_checks(work):
    """device_facts on a pretend /sys and /proc: the HP's disk as it should be, and each refusal."""
    def tree(name, removable="0", usb=False, lbs="512", holder=None, mounted=None, swap=None, whole=True, ro="0"):
        root = os.path.join(work, "root-" + name)
        if os.path.exists(root):
            shutil.rmtree(os.path.join(work, "root-" + name))
        bus = "pci0000:00/0000:00:14.0/usb2/2-1/2-1:1.0/host6/target6:0:0/6:0:0:0" if usb else \
            "pci0000:00/0000:00:1f.2/ata1/host0/target0:0:0/0:0:0:0"
        sda = os.path.join(root, "sys", "devices", bus, "block", "sda")
        for d in ("holders", "queue", os.path.join("sda1", "holders"), os.path.join("sda2", "holders")):
            os.makedirs(os.path.join(sda, d))
        files = {"removable": removable, "size": str(N_HP), "queue/logical_block_size": lbs, "ro": ro,
                 "sda1/partition": "1", "sda1/dev": "8:1", "sda2/partition": "2", "sda2/dev": "8:2"}
        for f, v in files.items():
            with open(os.path.join(sda, f), "w") as fh:
                fh.write(v + "\n")
        if holder:
            os.makedirs(os.path.join(sda, holder[0], "holders", holder[1]))
        os.makedirs(os.path.join(root, "sys", "dev", "block"))
        for mm, target in (("8:0", sda), ("8:1", os.path.join(sda, "sda1"))):
            os.symlink(os.path.relpath(target, os.path.join(root, "sys", "dev", "block")),
                       os.path.join(root, "sys", "dev", "block", mm))
        os.makedirs(os.path.join(root, "proc", "self"))
        with open(os.path.join(root, "proc", "self", "mountinfo"), "w") as fh:
            fh.write("22 1 0:21 / / rw,relatime - overlay overlay rw\n")
            if mounted:
                fh.write("40 22 %s / /media/ubuntu/x rw - vfat /dev/sda1 rw\n" % mounted)
        with open(os.path.join(root, "proc", "swaps"), "w") as fh:
            fh.write("Filename\tType\tSize\tUsed\tPriority\n")
            if swap:
                fh.write("/dev/%s partition 1000 0 -2\n" % swap)
        return root, (8, 0) if whole else (8, 1)

    cases = [("the HP's disk, nothing in the way", {}, None), ("removable", {"removable": "1"}, "is removable"),
             ("on USB", {"usb": True}, "is on USB"), ("4096-byte sectors", {"lbs": "4096"}, "sectors of 512"),
             ("a partition held", {"holder": ("sda2", "dm-0")}, "sda2 is in use: held by dm-0"),
             ("the disk held", {"holder": ("", "md127")}, "sda is in use: held by md127"),
             ("a partition mounted", {"mounted": "8:1"}, "sda1 is in use: mounted at /media/ubuntu/x"),
             ("the disk mounted", {"mounted": "8:0"}, "sda is in use: mounted"),
             ("a partition as swap", {"swap": "sda2"}, "sda2 is in use: swap"),
             ("a partition, not the whole disk", {"whole": False}, "a partition, not a whole disk")]
    for i, (name, kw, want) in enumerate(cases):
        root, (ma, mi) = tree("case%d" % i, **kw)
        n, reasons = bootdisk.device_facts(ma, mi, root)
        if want is None:
            p = [] if reasons == [] and n == N_HP else ["%r %d" % (reasons, n)]
        else:
            p = [] if any(want in r for r in reasons) else ["%r" % reasons]
        result("a block device on a pretend /sys and /proc: %s - %s" % (name, "; ".join(reasons) or "no reason to refuse"), p)
        shutil.rmtree(root)
    root, (ma, mi) = tree("ro", ro="1")
    _, reading = bootdisk.device_facts(ma, mi, root)
    _, writing = bootdisk.device_facts(ma, mi, root, writing=True)
    with open(os.path.join(root, "sys", "dev", "block", "8:0", "ro")) as fh:
        still = fh.read().strip()
    p = [] if reading == [] and len(writing) == 1 and "set read-only until a restart" in writing[0] and \
        "start the live Ubuntu again, then the same word" in writing[0] and still == "1" else ["%r %r" % (reading, writing)]
    result("a disk set read-only (ro 1): refused when opening to write, not for check; the flag left as it was - %s"
           % "; ".join(writing), p)
    shutil.rmtree(root)


def closing(work, esp, image):
    """A disk holding the area of 1 January's closing copy; nothing of a note is printed."""
    try:
        c = copy8d.read_container(CLOSING)
    except (copy8d.Refused, OSError) as exc:
        result("the closing copy can be read", [str(exc)])
        return
    disk, base = os.path.join(work, "closing.img"), os.path.join(work, "closing-base.img")
    blank(base, N_HP)
    with open(base, "r+b") as fh:
        fh.write(c.data[SECTOR:SECTOR + HEAD * SECTOR])
        fh.seek((N_HP - 33) * SECTOR)
        fh.write(c.data[SECTOR + HEAD * SECTOR:])
    notes = len(notes_on(base))
    try:
        entries = sum(1 for e in checkplans.parse_home(read(base, 34816, 32768))["entries"] if e)
    except ValueError:
        entries = -1
    rehearse8d.sparse_duplicate(base, disk)
    rc, out = tool("check", disk)
    p = [] if rc == 0 and state_of(out) == "old" else [last(out)]
    rc, out = tool("install", disk, "--esp", esp)
    p += same_as(base, disk, expected(base, N_HP, image, 5)) if rc == 0 else [last(out)]
    rc, out = tool("remove", disk)
    p += same_as(base, disk, expected(base, N_HP, image, 2)) if rc == 0 else [last(out)]
    p += [] if len(notes_on(disk)) == notes else ["the note count changed"]
    result("the closing copy's area (%d notes, %s home entries): check old; install PASSED by exact bytes; remove PASSED, "
           "the first bytes back" % (notes, entries if entries >= 0 else "?"), p)
    for f in (disk, base):
        os.remove(f)


# --------------------------------------------------------------- the twin ----

def ports_free():
    busy = []
    for port in (9997, 9998, 9999):
        s = socket.socket()
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            busy.append(port)
        finally:
            s.close()
    return busy


class Twin:
    """One QEMU: OVMF from a copy of its own under out/ (its boot entries kept there), the disk on
    AHCI port 0, optionally a stick over xhci; serial on a socket and its log; the monitor on stdin."""

    def __init__(self, name, fw, disk, stick=None, stick_first=False):
        self.name = name
        self.log = os.path.join(OUT, "twin", "serial.%s.txt" % name)
        self.sock = os.path.join(OUT, "twin", "s.%s" % name)
        for f in (self.log, self.sock):
            if os.path.exists(f):
                os.remove(f)
        a = ["timeout", "-k", "5", str(BOOT_LIMIT_S * 3), "qemu-system-x86_64", "-machine", "q35"] + checkmetal.CPU + [
            "-m", "256M", "-smp", "4", "-drive", "if=pflash,format=raw,file=" + fw] + checkmetal.DISPLAY + [
            "-drive", "if=none,id=d0,format=raw,file=" + disk,
            "-device", "ide-hd,drive=d0,bus=ide.0" + (",bootindex=1" if stick_first else "")]
        if stick:
            a += ["-device", "qemu-xhci", "-drive", "if=none,id=stick,format=raw,file=" + stick,
                  "-device", "usb-storage,drive=stick" + (",bootindex=0" if stick_first else "")]
        a += ["-netdev", checkmetal.CAGE_NETDEV, "-device", checkmetal.CAGE_DEVICE, "-display", "none",
              "-chardev", "socket,id=s0,path=%s,server=on,wait=off,logfile=%s" % (self.sock, self.log),
              "-serial", "chardev:s0", "-monitor", "stdio"]
        self.proc = subprocess.Popen(a, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.drv = twin.Driver(self.proc, self.log, OUT)
        self.sk = None

    def serial(self):
        return self.drv.serial_bytes()

    def wait(self, pattern, count=1, limit=BOOT_LIMIT_S):
        end = time.time() + limit
        while time.time() < end and self.proc.poll() is None:
            if len(re.findall(pattern, self.serial())) >= count:
                return True
            time.sleep(0.25)
        return len(re.findall(pattern, self.serial())) >= count

    def type(self, text):
        for ch in text:
            name = twin.keyname(ch) if ch in "\n" else plan_keyname(ch)
            self.drv.tell(b"sendkey " + name.encode() + b"\n")
            time.sleep(KEY_GAP)

    def order(self, text):
        if self.sk is None:
            self.sk = socket.socket(socket.AF_UNIX)
            self.sk.connect(self.sock)
            threading.Thread(target=self.drain, daemon=True).start()
        for ch in text.encode() + b"\n":
            self.sk.send(bytes([ch]))
            time.sleep(0.005)

    def drain(self):
        try:
            while self.sk.recv(65536):
                pass
        except OSError:
            pass

    def stop(self):
        self.drv.tell(b"quit\n")
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        if self.sk is not None:
            self.sk.close()
        return self.serial()


def lines(cap, prefix):
    return [x for x in cap.decode("latin-1").replace("\r", "\n").split("\n") if x.startswith(prefix)]


def starts(cap, failed=False):
    """OVMF's own lines naming what it starts ('BdsDxe: starting ...'), or with failed, could not load."""
    return [x.strip() for x in re.findall(r"BdsDxe: %s [^\r\n]*" % ("failed to load" if failed else "starting"),
                                          cap.decode("latin-1"))]


def firmware(name):
    path = os.path.join(OUT, "twin", "ovmf.%s.fd" % name)
    shutil.copyfile(OVMF, path)
    return path


GLOBAL_VARS = uuid.UUID("8be4df61-93ca-11d2-aa0d-00e098032b8c").bytes_le


def variables(fv):
    """OVMF's variable store in the first 0x84000 bytes of its image (EDK2's authenticated variable
    format): ({name: (offset, data)} of the live global variables, the first free offset, the end)."""
    hl = struct.unpack_from("<H", fv, 48)[0]
    end = hl + struct.unpack_from("<I", fv, hl + 16)[0]
    off, live = hl + 28, {}
    while struct.unpack_from("<H", fv, off)[0] == 0x55AA:
        ns, ds = struct.unpack_from("<II", fv, off + 36)
        name = fv[off + 60:off + 60 + ns].decode("utf-16-le").rstrip("\0")
        if fv[off + 2] == 0x3F and fv[off + 44:off + 60] == GLOBAL_VARS:
            live[name] = (off, bytes(fv[off + 60 + ns:off + 60 + ns + ds]))
        off = (off + 60 + ns + ds + 3) & ~3
    return live, off, end


def boot_order(fw):
    """BootOrder as '<number> <description>' strings, read from the firmware's copy."""
    with open(fw, "rb") as fh:
        live, _, _ = variables(fh.read(0x84000))
    out = []
    for x in struct.unpack("<%dH" % (len(live["BootOrder"][1]) // 2), live["BootOrder"][1]):
        opt = live.get("Boot%04X" % x, (0, b""))[1]
        desc = opt[6:].decode("utf-16-le", "replace").split("\0", 1)[0] if opt else "?"
        out.append("%04X %s" % (x, desc.strip()))
    return out


def efi_var_store_add(fw, number, option, order_first):
    """The twin's stand-in for efibootmgr --create-only and the new order: Boot<number> appended
    to OVMF's variable store in its copy, and BootOrder written again with it put first (no USB
    entry is in this list), every number that was there kept."""
    with open(fw, "r+b") as fh:
        fv = bytearray(fh.read(0x84000))
        live, off, end = variables(fv)
        order_at, data = live.get("BootOrder", (None, b""))
        order = list(struct.unpack("<%dH" % (len(data) // 2), data))
        gv = GLOBAL_VARS
        new_order = ([number] + [x for x in order if x != number]) if order_first else order + [number]

        def var(name, data):
            nm = (name + "\0").encode("utf-16-le")
            v = struct.pack("<HBBIQ16sIII16s", 0x55AA, 0x3F, 0, 7, 0, bytes(16), 0, len(nm), len(data), gv) + nm + data
            return v + b"\xff" * (-len(v) % 4)
        add = var("Boot%04X" % number, option) + var("BootOrder", struct.pack("<%dH" % len(new_order), *new_order))
        if off + len(add) > end or any(b != 0xFF for b in fv[off:off + len(add)]):
            raise RuntimeError("no room in the variable store")
        fv[off:off + len(add)] = add
        if order_at is not None:
            fv[order_at + 2] = 0x3C                           # the old BootOrder: deleted
        fh.seek(0)
        fh.write(fv)
    return order, new_order


def load_option(desc, path):
    """An EFI_LOAD_OPTION as efibootmgr -c -d DISK -p 3 makes it: HD(3,GPT,...)/File(path)."""
    hd = struct.pack("<BBHIQQ16sBB", 4, 1, 42, 3, ESP_FIRST, ESP_SECTORS, uuid.UUID(BOOT_PART_GUID).bytes_le, 2, 2)
    fp = (path + "\0").encode("utf-16-le")
    dp = hd + struct.pack("<BBH", 4, 4, 4 + len(fp)) + fp + b"\x7f\xff\x04\x00"
    return struct.pack("<IH", 1, len(dp)) + (desc + "\0").encode("utf-16-le") + dp


def twin_part():
    work = os.path.join(OUT, "twin")
    os.makedirs(work, exist_ok=True)
    busy = ports_free()
    if not result("ports 9997 to 9999 free before the twin", ["held: %r" % busy] if busy else []):
        return
    esp = os.path.join(OUT, "esp-9a.img")
    if not os.path.exists(esp):
        mkesp.make(esp)
    image = open(esp, "rb").read()
    disk = os.path.join(work, "disk-hp.img")
    stick = os.path.join(work, "stick.img")
    shutil.copyfile(RELEASE_STICK, stick)

    # 1. Seed 4 from its stick formats the blank disk of the HP's size on port 0; three notes.
    blank(disk, N_HP)
    t = Twin("format", firmware("format"), disk, stick=stick)
    ok = t.wait(READY)
    if ok:
        time.sleep(2)
        for s in TYPED:
            t.type(s + "\n")
            time.sleep(WORD_S)
    cap = t.stop()
    p = [] if ok else ["no ready line"]
    for want in (b"S7: gpt written", b"S7: disk port 0 488397168 notes 2048 home 34816", b"S7: notebook formatted"):
        if want not in cap:
            p.append("no %r" % want.decode())
    if notes_on(disk) != TYPED:
        p.append("the notes on the disk are not the three typed (%d found)" % len(notes_on(disk)))
    old, new = tables_here(N_HP)
    if any(read(disk, lba) != data for lba, data in old.items()):
        p.append("the seed's table is not DISK.md's, byte for byte")
    if not result("seed 4 from its stick formatted a blank disk of 488,397,168 sectors on AHCI port 0, its table DISK.md's "
                  "byte for byte; three notes typed", p):
        return
    write(disk, {2048 + 4: checknotes.expected_record(4, PLANTED[0]), 2048 + 5: checknotes.expected_record(5, PLANTED[1])})
    before_notes = notes_on(disk)

    # 2. The tool, as on the HP: check, then install, by its command line.
    base = os.path.join(work, "disk-before.img")
    rehearse8d.sparse_duplicate(disk, base)
    rc, out = tool_cli("check", disk)
    p = [] if rc == 0 and "without the boot partition" in " ".join(out) else [last(out)]
    rc, out = tool_cli("install", disk, "--esp", esp)
    p += same_as(base, disk, expected(base, N_HP, image, 5)) if rc == 0 else [last(out)]
    result("on the seed's own disk: check says old; install PASSED, judged by exact bytes (%s)" % last(out)[:60], p)
    say("  install's lines: " + " | ".join(out))
    os.remove(base)

    # 3. No stick: four starts from the disk, one of them by germos restart.
    fw = firmware("disk")
    t = Twin("disk-1", fw, disk)
    ok1 = t.wait(READY)
    if ok1:
        time.sleep(2)
        t.type(AFTER + "\n")
        time.sleep(WORD_S + 3)
        t.order("germos restart")
        ok2 = t.wait(rb"order: restart", 1, 20) and t.wait(READY, 2)
    else:
        ok2 = False
    cap = t.stop()
    st = starts(cap)
    p = [] if ok1 and ok2 else ["ready %s, restart %s" % (ok1, ok2)]
    if cap.count(b"S7: disk port 0 488397168 notes 2048 home 34816") != 2:
        p.append("not two disk lines")
    if len(st) != 2 or not all("Sata(0x0,0xFFFF,0x0)" in x for x in st):
        p.append("OVMF's start lines: %r" % st)
    if b"order: restart" not in cap:
        p.append("no order: restart")
    nb = lines(cap, "S7: notebook ")
    if nb != ["S7: notebook %d notes" % len(before_notes), "S7: notebook %d notes" % (len(before_notes) + 1)]:
        p.append("notebook lines %r" % nb)
    result("no stick: GermOS started from the disk, then again by germos restart", p)
    for x in st + lines(cap, "S7: disk port") + nb:
        say("  " + x)
    for k in (3, 4):
        t = Twin("disk-%d" % k, fw, disk)
        ok = t.wait(READY)
        cap = t.stop()
        st = starts(cap)
        nb = lines(cap, "S7: notebook ")
        p = [] if ok else ["no ready line"]
        if len(st) != 1 or "Sata(0x0,0xFFFF,0x0)" not in st[0]:
            p.append("OVMF's start lines: %r" % st)
        if nb != ["S7: notebook %d notes" % (len(before_notes) + 1)]:
            p.append("notebook lines %r" % nb)
        result("no stick: start %d, from cold, from the disk" % k, p)
        for x in st + nb:
            say("  " + x)
    p = [] if notes_on(disk) == before_notes + [AFTER] else ["the notes are not those from before and the one typed"]
    rc, out = tool_cli("check", disk)
    p += [] if rc == 0 and "with the boot partition" in " ".join(out) else [last(out)]
    p += [] if read(disk, ESP_FIRST, ESP_SECTORS) == image else ["the boot partition changed"]
    p += [] if all(read(disk, lba) == data for lba, data in new.items()) else ["a table sector is not the new bytes"]
    result("after four starts: every note from before the install there, byte for byte, and the one typed after; "
           "both tables new; the boot partition unchanged", p)

    # 4. The first file taken away: OVMF alone does not start bootmgfw.efi; a boot entry does.
    mg = os.path.join(work, "disk-mgfw.img")
    rehearse8d.sparse_duplicate(disk, mg)
    r = subprocess.run(["mdel", "-i", "%s@@%d" % (mg, ESP_FIRST * SECTOR), "::/EFI/BOOT/BOOTX64.EFI"], capture_output=True)
    fwm = firmware("mgfw")
    t = Twin("mgfw-none", fwm, mg)
    t.wait(rb"No bootable option or device was found", 1, 120)
    cap = t.stop()
    p = [] if r.returncode == 0 else ["mdel failed"]
    p += [] if READY not in cap and b"S7:" not in cap and not starts(cap) else ["something started"]
    p += [] if any("Sata(0x0,0xFFFF,0x0): Not Found" in x for x in starts(cap, True)) else ["no failed disk line"]
    result("EFI/BOOT/BOOTX64.EFI taken away, no entry: OVMF does not start bootmgfw.efi by itself", p)
    for x in starts(cap, True) + lines(cap, "BdsDxe: No bootable"):
        say("  " + x)
    was, now = efi_var_store_add(fwm, 0x0009, load_option("GermOS", "\\EFI\\Microsoft\\Boot\\bootmgfw.efi"), True)
    t = Twin("mgfw-entry", fwm, mg)
    ok = t.wait(READY)
    cap = t.stop()
    st = starts(cap)
    p = [] if ok else ["no ready line"]
    if not st or "GermOS" not in st[0] or "bootmgfw.efi" not in st[0] or "HD(3,GPT," not in st[0]:
        p.append("OVMF's start lines: %r" % st)
    result("a boot entry GermOS for partition 3's \\EFI\\Microsoft\\Boot\\bootmgfw.efi, put first (order %s, was %s): "
           "GermOS started by it" % (",".join("%04X" % x for x in now), ",".join("%04X" % x for x in was)), p)
    for x in st + lines(cap, "S7: disk port") + lines(cap, "S7: notebook"):
        say("  " + x)
    os.remove(mg)

    # 5. A marked stick in too, USB first: the stick wins.
    seed = open(SEED, "rb").read()
    if seed.count(MARK[0]) != 1:
        result("the mark's string is in the seed once", ["found %d times" % seed.count(MARK[0])])
        return
    marked = os.path.join(work, "BOOTX64.marked.efi")
    with open(marked, "wb") as fh:
        fh.write(seed.replace(MARK[0], MARK[1]))
    ms = os.path.join(work, "stick-marked.img")
    shutil.copyfile(RELEASE_STICK, ms)
    r = subprocess.run(["mcopy", "-o", "-i", "%s@@%d" % (ms, 2048 * SECTOR), marked, "::/EFI/BOOT/BOOTX64.EFI"],
                       capture_output=True)
    for name, fwx in (("usb-first", firmware("usb")), ("usb-first-entry", fwm)):
        t = Twin(name, fwx, disk, stick=ms, stick_first=True)
        ok = t.wait(READY)
        cap = t.stop()
        st = starts(cap)
        p = [] if ok and r.returncode == 0 else ["ready %s, mcopy %d" % (ok, r.returncode)]
        if MARK[1] not in cap or MARK[0] in cap:
            p.append("the stick's marked seed did not start")
        if not st or "USB(" not in st[0]:
            p.append("OVMF's start lines: %r" % st)
        order = boot_order(fwx)
        if "entry" in name and (len(order) < 2 or "USB" not in order[0] or order[1] != "0009 GermOS"):
            p.append("OVMF's order after the start: %r" % order)
        result("the marked stick and the disk, USB first%s: the stick won" %
               (" and the GermOS entry in the list, right after USB" if "entry" in name else ""), p)
        for x in st + lines(cap, "S7: STICK") + lines(cap, "S7: disk port") + ["OVMF's BootOrder after: " + "; ".join(order)]:
            say("  " + x)
    p = [] if read(disk, ESP_FIRST, ESP_SECTORS) == image else ["the disk's boot partition changed"]
    result("the disk's own copy of the seed is unmarked and unchanged", p)


def main(argv):
    what = argv[0] if argv else "all"
    if what not in ("offline", "twin", "all"):
        say(__doc__)
        return 2
    os.makedirs(OUT, exist_ok=True)
    if what in ("offline", "all"):
        offline()
    if what in ("twin", "all"):
        twin_part()
    bad = results.count(False)
    say("checkboot: PASS (%d checks)" % len(results) if not bad and results else
        "checkboot: FAIL (%d of %d)" % (bad, len(results)))
    return 0 if not bad and results else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
