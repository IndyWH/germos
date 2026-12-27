#!/usr/bin/env python3
"""stage8/dup8d.py - ring 8d's duplicate check (stage8/plan-8d.md: test 3 (g), "Test 5, step 2",
deviation 12, item 24 and the HP day's step 2; its contract is stage8/checkmolt8d.py's, frozen).

On mlrig, as germos, on the HP day after the opening copy. The HP's GermOS area, as
hp-copy.sh --opening saved it, is made into a full-size sparse duplicate (never a copy of a whole
disk: a sparse file, then the container's sectors written by offset). Seed 3 boots on one
duplicate and the seed being flashed on a second, made fresh, each in ring 7c's twin with the
disk on AHCI port 0, and no door in the network cage: the guest reaches nothing at all.

    python3 stage8/dup8d.py --container C --seed3-stick S3 --stick S4 --workdir W
    python3 stage8/dup8d.py --make-seed3-stick DIR

The last line is "dup8d: PASS ..." (exit 0), "dup8d: FAIL ..." (exit 1) or "dup8d: refused ..."
(exit 2). PASS needs all of this, from each boot:
  - "S7: keyboard ready" exactly once, within BOOT_S seconds; no "ERR:" line, no "S8: Remove"
    line and no "S7: gpt written" line anywhere in its serial;
  - exactly one disk line, and it is DISK_LINE: "S7: disk port 0 488397168 notes 2048 home 34816";
  - exactly one "S7: notebook N notes" line, never "formatted", where N is the number of notes the
    container holds by NOTEBOOK.md's rule (copy8d.py's own valid_record, the rule the boot uses);
  - exactly one "S7: home A apps" line, where A is the number of the container's home entries
    that are valid by HOME.md's rule and are not parts (the boot's home_recount and
    is_part_entry); the home's header recognised, so the boot did not format it;
  - each "S8: part <slot> <state> <sha16>" line names a part the container's home holds: a valid
    "part-<slot>" entry whose current build hashes to that sha16;
  - after the boot, the container's sectors read back out of the duplicate into a new container,
    and copy8d.py --compare of the given container with it says SAME (exit 0); and no byte was
    written between the copied head (LBA 0 to 67,583) and the copied tail (the last 33 LBAs).
    One difference has a named rule: when the given backup GPT header is not valid by W7 (c)'s
    rule, the firmware restores the backup table from the primary (the UEFI specification, 5.3.2;
    OVMF does it with no GermOS started). Only then, a difference in the last 33 sectors alone,
    with the read-back's backup header valid and mirroring its primary, is reported and passes
    (the frozen case (g) asks PASS for a container whose backup header is not valid);
and the two readings the same: the lines in COMPARED, in order.

No note text is printed, logged or left behind: a serial log is read into memory and removed
with the boot's duplicate, its stick copy and its read-back container; only lines of the known
forms below are printed, and any other line by its kind and length alone. The workdir and
everything in it are owner-only, and everything in it is removed at the end, whatever happens:
a FAIL, a refusal, an error, SIGTERM, SIGHUP or Ctrl-C. A SIGKILL cannot be caught: the next
run refuses the workdir until its files are removed by hand.

--make-seed3-stick DIR builds seed 3's stick: `git archive a6f78c3` (the commit of seed 3's line in
stage8/seed-record.md) into DIR/seed, that tree's own stage8/mkimage.sh, its BOOTX64.EFI checked
against seed 3's line, then packed by stage8/mkstick.py's recipe into DIR/stick.img.
"""

import hashlib
import os
import re
import shutil
import signal
import stat
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_OUT_MARK = os.sep + os.path.join("stage8", "out") + os.sep
REPO = HERE[:HERE.index(_OUT_MARK)] if _OUT_MARK in HERE + os.sep else os.path.dirname(HERE)
STAGE8 = os.path.join(REPO, "stage8")
OUT_ROOT = os.path.join(STAGE8, "out")
sys.path.insert(0, STAGE8)
sys.path.insert(0, os.path.join(REPO, "stage7"))
sys.dont_write_bytecode = True

COPY8D = os.path.join(STAGE8, "copy8d.py")          # frozen at item 22d: always the repo's own
SEED_RECORD = os.path.join(STAGE8, "seed-record.md")
RELEASE_SUMS = os.path.join(STAGE8, "HP-8d-SHA256SUMS")   # item 26: the served SHA256SUMS
NASM_PRIVATE = os.path.join(OUT_ROOT, "toolchain", "nasm-3.02", "bin")

SECTOR = 512
N_HP = 488397168                    # the HP's disk (S7: disk port 0 488397168)
HEAD, TAIL = 67584, 33              # the container: LBA 0 to 67,583, and the last 33
NOTES, HOME = 2048, 34816           # the notebook's and the home's header sectors
JOURNAL = 32767                     # records at notebook sectors 1 to 32767
HOME_SECTORS, HOME_DATA = 32768, 9  # the home partition's size, its data's first sector
ENTRIES, ENTRY = 16, 256            # the home table: sectors 1 to 8
BLOB_MIN, BLOB_MAX = 16, 1048576
SEED3 = 3
SMP = 4
BOOT_S = 90.0                       # one boot to its ready line; item 24 measured about 5 s
SETTLE_S = 3.0                      # after the ready line, an ERR: line or the remove line
POLL_S = 0.25
ROOM = 4 << 30                      # free space kept beyond what one boot's files take
MiB = 1 << 20

DISK_LINE = "S7: disk port 0 %d notes %d home %d" % (N_HP, NOTES, HOME)
READY = "S7: keyboard ready"
REMOVE = "S8: Remove the GermOS stick now: do not restart GermOS; boot the live USB"
GPT_WRITTEN = "S7: gpt written"

# The reading: the lines printed and judged, each of a fixed form that holds no note text.
FORMS = (
    ("disk", re.compile(r"S7: disk port \d{1,2} \d{1,12} notes \d{1,12} home \d{1,12}")),
    ("notebook", re.compile(r"S7: notebook (?:\d{1,6} notes|formatted)")),
    ("home", re.compile(r"S7: home \d{1,3} apps")),
    ("part", re.compile(r"S8: part [a-z0-9]{1,16} [a-z]{1,12} [0-9a-f]{16}")),
    ("boot note", re.compile(r"molt: boot \d{1,9}(?: [a-z0-9]{1,16} [a-z]{1,12}){1,4}")),
    ("ready", re.compile(re.escape(READY))),
    ("remove", re.compile(re.escape(REMOVE))),
    ("gpt", re.compile(re.escape(GPT_WRITTEN))),
)
COMPARED = ("disk", "notebook", "home", "part", "boot note")
# Lines of the boot that are known and left out of the comparison: the machine, the screen and
# the build's own addresses, never the disk (README, "The reading").
LEFT_OUT = re.compile(r"S7: (?:alive|edid (?:\d+x\d+|none)|gop \d+x\d+ fb 0x[0-9a-f]+|boot services exited"
                      r"|gdt and paging ours|idt ready|cores (?:found|woken) \d+|console \d+x\d+"
                      r"|nic [0-9a-f:]{17}|link up|component region 0x[0-9a-f]+ \d+ bytes|obs page 0x[0-9a-f]+"
                      r"|glass core \d+|mouse ready)"
                      r"|S8: (?:sha256 ok|watchdog tco \d+ s|healthy \d+)|i8042: (?:self-test ok|mouse reset ok)")
KINDS = ("S7: ", "S8: ", "ERR: ", "molt: ", "i8042: ", "BdsDxe: ")
# ERR: lines with words after the fixed text; every other ERR: form is one of the loader's and the
# seed's own err_ strings, read from their sources (known_errs).
ERR_SUFFIXED = (re.compile(r"ERR: (?:damaged disk, not formatted|no GermOS disk and no blank disk) - "
                           r"port \d+: [a-z]+(?:, port \d+: [a-z]+)*"),
                re.compile(r"ERR: exception \d{1,3} at 0x[0-9a-f]{1,16}"),
                re.compile(r"ERR: exception \d{1,3} in part [a-z0-9]{1,16} \+0x[0-9a-f]{1,16}"),
                re.compile(r"ERR: ahci port \d{1,2} did not come up after spin-up"),
                re.compile(r"ERR: memory map needs \d+ bytes, MAP_BUF_SIZE is \d+ - raise it"))


class Refused(Exception):
    """An input or a place this tool will not judge (exit 2). Words of this file, paths, numbers."""


class Interrupted(Exception):
    """A signal: everything made is removed, and nothing is judged (exit 1)."""


class State:
    procs = []                      # QEMU's sessions, killed at the end
    workdir = None                  # emptied at the end, removed when this run made it
    made_workdir = False


def on_signal(signum, _frame):
    raise Interrupted(signal.Signals(signum).name)


def say(line):
    print("dup8d: " + line, flush=True)


# ------------------------------------------------------------- small tools --

def sha256_file(path):
    h = hashlib.sha256()
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NOCTTY)
    try:
        while True:
            b = os.read(fd, 4 * MiB)
            if not b:
                break
            h.update(b)
    finally:
        os.close(fd)
    return h.hexdigest()


def plain_file(path, what):
    """lstat: it exists, it is a regular file, it is no link. Refused otherwise."""
    try:
        st = os.lstat(path)
    except OSError as exc:
        raise Refused("%s %s is missing (%s)" % (what, path, exc.strerror))
    if stat.S_ISLNK(st.st_mode):
        raise Refused("%s %s is a link; give the file itself" % (what, path))
    if not stat.S_ISREG(st.st_mode):
        raise Refused("%s %s is not a regular file" % (what, path))
    return st


def new_file(path, mode=0o600):
    """A new owner-only file, never one that exists, never through a link."""
    return os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_NOCTTY, mode)


def write_all(fd, b, at=None):
    view = memoryview(b)
    while view:
        k = os.write(fd, view) if at is None else os.pwrite(fd, view, at)
        if k <= 0:
            raise OSError(28, "no space left")
        view = view[k:]
        if at is not None:
            at += k


def under(path, folder):
    return os.path.realpath(path).startswith(os.path.realpath(folder) + os.sep)


def copy8d_run(args, timeout=600):
    r = subprocess.run([sys.executable, COPY8D] + list(args), capture_output=True, text=True, timeout=timeout,
                       stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout, r.stderr


def copy8d_said(out, err):
    """copy8d.py's last line, its own words: numbers, sectors and paths only."""
    lines = [l.strip() for l in (out + "\n" + err).splitlines() if l.strip()]
    last = lines[-1] if lines else "nothing"
    return last.replace("copy8d.py: refused: ", "")


# ------------------------------------------------------- the container ------

def load_copy8d():
    import copy8d
    return copy8d


def entry_valid(e):
    """HOME.md's rule for one non-empty 256-byte entry, as the boot's home_entry_valid takes it."""
    if not (0x61 <= e[0] <= 0x7A):
        return False
    i = 1
    while i < 32 and e[i]:
        c = e[i]
        if not (c == 0x2D or 0x30 <= c <= 0x39 or 0x61 <= c <= 0x7A):
            return False
        i += 1
    if any(e[i:32]):
        return False
    for off, required in ((0x20, True), (0x50, False)):
        size, first, sectors, zero = struct.unpack_from("<IIII", e, off)
        if size == 0:
            if required or any(e[off + 4:off + 48]):
                return False
            continue
        if not BLOB_MIN <= size <= BLOB_MAX or sectors != (size + SECTOR - 1) // SECTOR or zero:
            return False
        if first < HOME_DATA or first + sectors > HOME_SECTORS:
            return False
    seen_empty = False
    for k in range(4):                                  # choices_valid: four 13-byte slots, packed
        slot = e[0x80 + 13 * k:0x80 + 13 * (k + 1)]
        if slot[0] == 0:
            if any(slot):
                return False
            seen_empty = True
            continue
        if seen_empty or not 0x20 <= slot[0] <= 0x7E:
            return False
        label = slot[1:]
        n = 0
        while n < 12 and label[n]:
            if not 0x20 <= label[n] <= 0x7E:
                return False
            n += 1
        if n == 0 or any(label[n:]):
            return False
    return not any(e[0xB4:ENTRY])


def analyse(c, copy8d):
    """What the boots must report, by the rules both sides use; numbers only, never text."""
    sec = c.sector
    a = {"notebook_ok": sec(NOTES)[0:8] == b"NOTEBOOK" and struct.unpack_from("<I", sec(NOTES), 8)[0] == 1}
    notes, end = 0, None
    for k in range(1, JOURNAL + 1):
        if not copy8d.valid_record(sec(NOTES + k), k):
            end = k
            break
        notes = k
    a["notes"], a["end"] = notes, end
    a["stray"] = [] if end is None else [k for k in range(end + 1, JOURNAL + 1)
                                         if copy8d.valid_record(sec(NOTES + k), k)]
    h = sec(HOME)
    a["home_ok"] = h[0:8] == b"GERMHOME" and struct.unpack_from("<I", h, 8)[0] == 1
    entries, apps, parts, invalid = 0, 0, {}, []
    for i in range(ENTRIES):
        e = sec(HOME + 1 + i // 2)[(i % 2) * ENTRY:(i % 2 + 1) * ENTRY]
        if e[0] == 0:
            continue
        entries += 1
        if not entry_valid(e):
            invalid.append(i)
            continue
        if e[0:5] == b"part-":
            size, first, sectors = struct.unpack_from("<III", e, 0x20)
            blob = b"".join(sec(HOME + first + j) for j in range(sectors))[:size]
            slot = e[5:32].split(b"\0", 1)[0].decode("ascii")
            parts[slot] = hashlib.sha256(blob).hexdigest()
        else:
            apps += 1
    a.update(entries=entries, apps=apps, parts=parts, invalid=invalid)
    return a


def count_notes(c, copy8d):
    n = 0
    for k in range(1, JOURNAL + 1):
        if not copy8d.valid_record(c.sector(NOTES + k), k):
            break
        n = k
    return n


# ---------------------------------------------------------- the sticks ------

def efi_on(stick):
    import mkstick
    r = subprocess.run(["mtype", "-i", "%s@@%d" % (stick, mkstick.ESP_OFFSET), "::/EFI/BOOT/BOOTX64.EFI"],
                       capture_output=True, timeout=120, stdin=subprocess.DEVNULL)
    if r.returncode or not r.stdout:
        raise Refused("no EFI/BOOT/BOOTX64.EFI can be read from the stick %s's ESP" % stick)
    return r.stdout


def seed_lines():
    import parts
    try:
        return parts.parse_seed_record(open(SEED_RECORD, encoding="utf-8").read())
    except (OSError, ValueError) as exc:
        raise Refused("stage8/seed-record.md cannot be read: %s" % exc)


def seed3_of(seeds):
    s = [x for x in seeds if x["n"] == SEED3]
    if not s:
        raise Refused("stage8/seed-record.md has no seed 3 line")
    return s[0]


# ------------------------------------------------------------- one boot -----

def known_errs():
    """The loader's and the seed's own err_ strings, as an ERR: line prints them whole."""
    out = set()
    for src in ("loader.asm", "stage8.asm"):
        try:
            text = open(os.path.join(STAGE8, src), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for m in re.finditer(r"^err_\w+:\s+db\s+'([^']{1,120})'", text, re.M):
            out.add("ERR: " + m.group(1))
    return out


def kind_of(line):
    for k in KINDS:
        if k in line:
            return k.strip()
    return "other"


def parse_serial(raw, errs):
    """The serial as reading lines (kind, text), ERR: lines (printable or not), and the rest
    by kind and length. raw never leaves this function but as those."""
    text = raw.decode("latin-1")
    lines = [l.strip("\r") for l in text.split("\n")]
    reading, err_lines, unknown = [], [], []
    for l in lines:
        if not l.strip():
            continue
        m = re.search(r"(S7: |S8: |ERR: |molt: |i8042: )", l)
        body = l[m.start():].rstrip() if m else l.strip()
        if m and body.startswith("ERR: "):
            if body in errs or any(p.fullmatch(body) for p in ERR_SUFFIXED):
                err_lines.append(body)
            else:
                err_lines.append("an ERR: line of %d bytes, not of a known form (its words are not printed)" % len(body))
            continue
        hit = None
        if m:
            for kind, rx in FORMS:
                if rx.fullmatch(body):
                    hit = kind
                    break
        if hit:
            reading.append((hit, body))
        elif m and LEFT_OUT.fullmatch(body):
            continue
        elif "BdsDxe: " in l:
            continue                                    # the firmware's boot-order lines
        else:
            unknown.append((kind_of(l), len(l)))
    # A line is any text up to a newline; an ERR: or a remove line not at a line's start is still
    # seen here, wherever it is, so neither can hide in another line.
    return {"reading": reading, "errs": err_lines, "unknown": unknown,
            "err_anywhere": "ERR:" in text, "remove_anywhere": "S8: Remove" in text,
            "ready_n": sum(1 for k, _ in reading if k == "ready")}


def qemu_argv(disk, stick_copy, serial):
    """Ring 7c's twin (stage7/checkmetal.py), with three changes: the disk on AHCI port 0, as the
    HP's is; no monitor; and the cage with no door: restrict=on and no guestfwd, so the guest
    reaches nothing, not the relay, not the broker."""
    import checkmetal
    a = checkmetal.qemu_argv(SMP, disk, stick_copy, serial)
    a[a.index("ide-hd,drive=d0,bus=ide.1")] = "ide-hd,drive=d0,bus=ide.0"
    a[a.index("-monitor") + 1] = "none"
    a[a.index(checkmetal.CAGE_NETDEV)] = "user,id=n0,restrict=on"
    return a


def stop_session(p):
    if p.poll() is None:
        for sig, wait in ((signal.SIGTERM, 10), (signal.SIGKILL, 10)):
            try:
                os.killpg(p.pid, sig)
            except (ProcessLookupError, PermissionError):
                pass
            try:
                p.wait(wait)
                break
            except subprocess.TimeoutExpired:
                continue
    try:
        os.killpg(p.pid, signal.SIGKILL)               # anything left in its session
    except (ProcessLookupError, PermissionError):
        pass


def make_duplicate(path, c):
    """A full-size sparse duplicate: a new file of N sectors, then the container's non-zero sectors
    written at their own offsets. Refused where the file system does not keep it sparse."""
    fd = new_file(path)
    try:
        os.ftruncate(fd, c.n * SECTOR)
        for i in range(HEAD + TAIL):
            s = c.data[(1 + i) * SECTOR:(2 + i) * SECTOR]
            if any(s):
                lba = i if i < HEAD else c.n - TAIL + (i - HEAD)
                write_all(fd, s, lba * SECTOR)
        os.fsync(fd)
        used = os.fstat(fd).st_blocks * 512
    finally:
        os.close(fd)
    if used > 2 * (HEAD + TAIL) * SECTOR + 64 * MiB:
        raise Refused("the workdir's file system does not keep the duplicate sparse (%d bytes used)" % used)


def read_back(dup, n, out, copy8d):
    """The container's sectors read out of the duplicate into the new container out."""
    fd = os.open(dup, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        head = os.pread(fd, HEAD * SECTOR, 0)
        tail = os.pread(fd, TAIL * SECTOR, (n - TAIL) * SECTOR)
    finally:
        os.close(fd)
    data = head + tail
    if len(data) != (HEAD + TAIL) * SECTOR:
        raise OSError(5, "the duplicate read back short")
    fd = new_file(out)
    try:
        write_all(fd, copy8d.header(n, hashlib.sha256(data).digest()) + data)
        os.fsync(fd)
    finally:
        os.close(fd)


def written_outside(dup, n):
    """Bytes the boot wrote between the copied head and the copied tail: by the file's data
    extents, every one read. The last MiB below the tail is judged by its bytes alone, since the
    file system's block holding the tail's first sector may begin there."""
    lo, hi = HEAD * SECTOR, (n - TAIL) * SECTOR
    soft = hi // MiB * MiB
    fd = os.open(dup, os.O_RDONLY | os.O_NOFOLLOW)
    found = []
    try:
        off = lo
        while off < hi:
            try:
                d = os.lseek(fd, off, os.SEEK_DATA)
            except OSError:
                break
            if d >= hi:
                break
            h = min(os.lseek(fd, d, os.SEEK_HOLE), hi)
            at = d
            while at < h:
                b = os.pread(fd, min(4 * MiB, h - at), at)
                if not b:
                    break
                if any(b) or at < soft:
                    found.append(at // SECTOR)
                    break
                at += len(b)
            if found:
                break
            off = h
    finally:
        os.close(fd)
    return found


def restored_from_primary(bc, back):
    """The read-back's backup table is valid by W7 (c)'s rule and mirrors its primary: the header's
    own fields as the UEFI specification lays out a backup, the entries array the same bytes."""
    rc, _, _ = copy8d_run(["--backup-header", back])
    if rc != 0:
        return False
    n = bc.n
    p, b = bc.sector(1), bc.sector(n - 1)
    pf = struct.unpack_from("<QQQQ16sQIII", p, 24)      # my, alt, first, last, guid, entries, count, size, crc
    bf = struct.unpack_from("<QQQQ16sQIII", b, 24)
    if p[0:8] != b"EFI PART" or pf[0] != 1 or pf[1] != n - 1 or pf[5] != 2:
        return False
    if (bf[0], bf[1], bf[5]) != (n - 1, 1, n - TAIL) or (bf[2], bf[3], bf[4], bf[6], bf[7], bf[8]) != (
            pf[2], pf[3], pf[4], pf[6], pf[7], pf[8]):
        return False
    return all(bc.sector(n - TAIL + j) == bc.sector(2 + j) for j in range(TAIL - 1))


def boot(tag, label, stick, want_sha, c, wd, copy8d, errs, given, backup_bad):
    """One seed on a fresh duplicate: (reading dict, problems, notes). Every file it makes is
    removed before it returns."""
    dup = os.path.join(wd, "dup.%s.img" % tag)
    copy = os.path.join(wd, "stick.%s.img" % tag)
    serial = os.path.join(wd, "serial.%s.txt" % tag)
    qerr = os.path.join(wd, "qemu.%s.err" % tag)
    back = os.path.join(wd, "readback.%s.gmc" % tag)
    probs, info = [], []
    r = None
    try:
        make_duplicate(dup, c)
        fd = new_file(copy)
        h = hashlib.sha256()
        try:
            sfd = os.open(stick, os.O_RDONLY | os.O_NOFOLLOW | os.O_NOCTTY)
            try:
                while True:
                    b = os.read(sfd, 4 * MiB)
                    if not b:
                        break
                    h.update(b)
                    write_all(fd, b)
            finally:
                os.close(sfd)
        finally:
            os.close(fd)
        if h.hexdigest() != want_sha:
            raise Refused("the stick %s changed after its sum was taken" % stick)
        os.close(new_file(serial))
        efd = new_file(qerr)
        t0 = time.time()
        try:
            p = subprocess.Popen(["timeout", "-k", "5", str(int(BOOT_S + 30))] + qemu_argv(dup, copy, serial),
                                 stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=efd,
                                 start_new_session=True)
        finally:
            os.close(efd)
        State.procs.append(p)
        ready_at = stop_at = None
        timed_out = False
        raw = b""
        try:
            while True:
                time.sleep(POLL_S)
                now = time.time()
                with open(serial, "rb") as fh:
                    raw = fh.read()
                if ready_at is None and (READY + "\r\n").encode() in raw:
                    ready_at = now - t0
                    stop_at = stop_at or now + SETTLE_S
                if stop_at is None and (re.search(rb"ERR: [^\n]*\n", raw) or b"S8: Remove" in raw):
                    stop_at = now + SETTLE_S
                if stop_at is not None and now >= stop_at:
                    break
                if p.poll() is not None:
                    break
                if now - t0 >= BOOT_S:
                    timed_out = True
                    break
        finally:
            stop_session(p)
        with open(serial, "rb") as fh:
            raw = fh.read()
        ended = p.returncode if (ready_at is None and not timed_out and stop_at is None) else None
        r = parse_serial(raw, errs)
        raw = None
        r.update(ready_at=ready_at, timed_out=timed_out, secs=time.time() - t0)
        os.remove(serial)
        os.remove(copy)
        if timed_out and ready_at is None:
            probs.append("%s did not reach '%s' within %d s: a boot that runs out of time is a failure"
                         % (label, READY, BOOT_S))
        elif ended is not None:
            last = open(qerr, encoding="utf-8", errors="replace").read().strip().splitlines()
            probs.append("%s: QEMU ended (exit %s) before '%s'%s" % (label, ended, READY,
                         (": " + last[-1][:200]) if last else ""))
        os.remove(qerr)
        # What the boot left on the duplicate: the copied area read back, then compared.
        read_back(dup, c.n, back, copy8d)
        out = written_outside(dup, c.n)
        if out:
            probs.append("%s wrote outside the copied area, first at about LBA %d" % (label, out[0]))
        os.remove(dup)
        rc, so, se = copy8d_run(["--compare", given, back])
        bc = copy8d.read_container(back)
        after = count_notes(bc, copy8d)
        lines = [l for l in so.splitlines() if l.strip()]
        listed = [l.strip() for l in lines if l.startswith("  ")]
        tail_only = bool(listed) and all(re.fullmatch(r"sector (\d+) differs", l)
                                         and int(l.split()[1]) >= c.n - TAIL for l in listed)
        restored = rc == 1 and backup_bad and tail_only and restored_from_primary(bc, back)
        os.remove(back)
        if rc == 0:
            info.append("%s left the copied area as it was: copy8d.py --compare of the given container with the one "
                        "read back says SAME" % label)
        elif restored:
            r["restored"] = [int(l.split()[1]) for l in listed]
            info.append("%s's boot left every note, home entry and sector 0 to 33 as they were; the firmware rewrote the "
                        "backup table (%s), restoring it from the primary, as the UEFI specification (5.3.2) asks when "
                        "the primary is valid and the backup is not, and as OVMF does with no GermOS started"
                        % (label, ", ".join("LBA %d" % x for x in r["restored"])))
        elif rc == 1:
            probs.append("%s CHANGED what was there: copy8d.py --compare says %s" % (label, lines[-1] if lines else "?"))
            info += ["%s, copy8d.py --compare: %s" % (label, l.strip()) for l in lines
                     if l.startswith("  ") or l.startswith("compared") or l.startswith("compare:")]
        else:
            probs.append("%s: copy8d.py --compare refused the read-back container: %s" % (label, copy8d_said(so, se)))
        r["after"] = after
    except Interrupted:
        raise
    finally:
        for p in State.procs:
            stop_session(p)
    return r, probs, info


# -------------------------------------------------------------- judging -----

def judge(label, r, a):
    """The boot's own rules, then its counts against the copy's. Each problem names the rule."""
    p = []
    rd = r["reading"]
    if r["ready_n"] != 1 and not r["timed_out"]:
        p.append("%s printed '%s' %d times, not once" % (label, READY, r["ready_n"]))
    if r["errs"] or r["err_anywhere"]:
        p.append("%s printed an ERR: line" % label)
    if r["remove_anywhere"]:
        p.append("%s printed the remove line" % label)
    if any(k == "gpt" for k, _ in rd):
        p.append("%s printed '%s': it formatted the disk" % (label, GPT_WRITTEN))
    disk = [t for k, t in rd if k == "disk"]
    if disk != [DISK_LINE]:
        p.append("%s's disk lines are %s, not the one line '%s'" % (label, disk or "none", DISK_LINE))
    nb = [t for k, t in rd if k == "notebook"]
    if "S7: notebook formatted" in nb:
        p.append("%s formatted the notebook" % label)
    counts = [int(t.split()[2]) for t in nb if t.endswith(" notes")]
    if len(nb) != 1 or len(counts) != 1:
        p.append("%s printed %d notebook lines (%d counts), not one count" % (label, len(nb), len(counts)))
    elif counts[0] != a["notes"]:
        p.append("%s counts %d notes; the copy holds %d by NOTEBOOK.md's rule" % (label, counts[0], a["notes"]))
    hm = [int(t.split()[2]) for k, t in rd if k == "home"]
    if len(hm) != 1:
        p.append("%s printed %d home lines, not one" % (label, len(hm)))
    elif hm[0] != a["apps"]:
        p.append("%s counts %d apps; the copy holds %d by HOME.md's rule (valid entries that are not parts)"
                 % (label, hm[0], a["apps"]))
    for k, t in rd:
        if k == "part":
            slot, sha16 = t.split()[2], t.split()[4]
            if not a["parts"].get(slot, "").startswith(sha16):
                p.append("%s loaded a part the copy's home does not hold: '%s'" % (label, t))
    return p


def verdict_counts(a):
    return "%d notes, %d app%s" % (a["notes"], a["apps"], "" if a["apps"] == 1 else "s")


# ----------------------------------------------------------------- run ------

def run(o):
    if os.geteuid() == 0:
        raise Refused("to run as root: dup8d.py runs as germos (deviation 12)")
    container, s3, s4, wd = (os.path.abspath(o[k]) for k in ("--container", "--seed3-stick", "--stick", "--workdir"))
    copy8d = load_copy8d()

    # The container: a plain file, checked by copy8d.py --check before anything else reads it.
    cst = plain_file(container, "the container")
    rc, so, se = copy8d_run(["--check", container])
    if rc != 0:
        raise Refused("the container: copy8d.py --check says: %s" % copy8d_said(so, se))
    m = re.search(r"data SHA-256 ([0-9a-f]{64})", so)
    try:
        c = copy8d.read_container(container)            # read-only, O_NOFOLLOW, its size and hash checked
    except copy8d.Refused as exc:
        raise Refused("the container: %s" % exc)
    if not m or c.data[40:72].hex() != m.group(1) or hashlib.sha256(c.data[SECTOR:]).hexdigest() != m.group(1):
        raise Refused("the container read here is not the one copy8d.py --check passed")
    st = os.lstat(container)
    if (st.st_dev, st.st_ino, st.st_size) != (cst.st_dev, cst.st_ino, cst.st_size):
        raise Refused("the container changed while it was read")
    say("the container %s: whole, data SHA-256 %s; the HP's disk of %d sectors" % (container, m.group(1), c.n))

    # The workdir: under stage8/out/, new or empty, owner-only, never holding the container.
    if not under(wd, OUT_ROOT):
        raise Refused("the workdir %s is not under %s: the twin's disks live only under the repo's out/" % (wd, OUT_ROOT))
    if under(container, wd) or os.path.realpath(container) == os.path.realpath(wd):
        raise Refused("the workdir %s holds the container" % wd)
    for s in (s3, s4):
        if under(s, wd):
            raise Refused("the workdir %s holds the stick %s" % (wd, s))
    if os.path.lexists(wd):
        wst = os.lstat(wd)
        if not stat.S_ISDIR(wst.st_mode):
            raise Refused("the workdir %s is not a folder" % wd)
        if wst.st_uid != os.geteuid():
            raise Refused("the workdir %s is not this account's" % wd)
        if os.listdir(wd):
            raise Refused("the workdir %s already holds files: remove them first (a killed run leaves them)" % wd)
        os.chmod(wd, 0o700)
        State.workdir = wd
    else:
        if not os.path.isdir(os.path.dirname(wd)):
            raise Refused("the workdir's parent %s is not a folder" % os.path.dirname(wd))
        os.mkdir(wd, 0o700)
        State.workdir, State.made_workdir = wd, True

    # The backup header, by W7 (c)'s rule.
    rc, so, se = copy8d_run(["--backup-header", container])
    if rc not in (0, 1):
        raise Refused("the container: copy8d.py --backup-header says: %s" % copy8d_said(so, se))
    say("the HP's backup header at LBA %d, by W7 (c)'s rule (EFI PART, size 92, MyLBA N-1, its CRC): %s"
        % (c.n - 1, "ok" if rc == 0 else "not valid"))
    backup_bad = rc == 1
    if rc == 1:
        why = re.search(r"not valid \((.*)\)", so)
        say("on this disk (c) gives no cover for sectors 0 and 1 (%s): tell the owner before the flash; the owner "
            "decides whether to go on" % (why.group(1) if why else "copy8d.py names no reason"))

    # The sticks: two plain files, two sums, seed 3's bytes in the first.
    st3, st4 = plain_file(s3, "the --seed3-stick"), plain_file(s4, "the --stick")
    if (st3.st_dev, st3.st_ino) == (st4.st_dev, st4.st_ino):
        raise Refused("the two sticks are the same file")
    h3, h4 = sha256_file(s3), sha256_file(s4)
    if h3 == h4:
        raise Refused("the two sticks have the same sum %s" % h3)
    seeds = seed_lines()
    seed3 = seed3_of(seeds)
    e3, e4 = efi_on(s3), efi_on(s4)
    e3h, e4h = hashlib.sha256(e3).hexdigest(), hashlib.sha256(e4).hexdigest()
    if (e3h, len(e3)) != (seed3["sha256"], seed3["bytes"]):
        raise Refused("the --seed3-stick %s does not hold seed 3's bytes: its BOOTX64.EFI is %s, %d bytes; seed 3's "
                      "line in stage8/seed-record.md is %s, %d bytes" % (s3, e3h, len(e3), seed3["sha256"], seed3["bytes"]))
    if e4h == e3h:
        raise Refused("the --stick %s holds seed 3 too: nothing new would be judged" % s4)
    say("--seed3-stick %s: sha256 %s; its BOOTX64.EFI %s, %d bytes: seed 3's line in stage8/seed-record.md "
        "(%s, %s)" % (s3, h3, e3h, len(e3), seed3["commit"], seed3["date"]))
    named = [x["n"] for x in seeds if (x["sha256"], x["bytes"]) == (e4h, len(e4))]
    say("--stick %s: sha256 %s; its BOOTX64.EFI %s, %d bytes: %s" % (
        s4, h4, e4h, len(e4), ("seed %d's line in stage8/seed-record.md" % named[0]) if named
        else "named by no line of stage8/seed-record.md"))
    if os.path.exists(RELEASE_SUMS):
        want = [l.split()[0] for l in open(RELEASE_SUMS, encoding="utf-8").read().splitlines()
                if len(l.split()) == 2 and l.split()[1].lstrip("*") == "stick.img"]
        say("the --stick against stage8/HP-8d-SHA256SUMS's stick.img line: %s" % (
            "the same" if want == [h4] else "NOT the same (%s): this is not the stick being flashed" % (want or "no line")))
    else:
        say("stage8/HP-8d-SHA256SUMS does not exist yet: compare the --stick's sha256 above with the stick.img line "
            "of the release folder's SHA256SUMS")
    s3n, s4n = "seed 3", ("seed %d" % named[0]) if named else "the --stick's seed"

    # What the boots must say, from the copy alone.
    a = analyse(c, copy8d)
    say("the copy holds %d notes by NOTEBOOK.md's rule, %s; %d home entries: %d app%s, %d part%s%s" % (
        a["notes"], ("ending at LBA %d" % (NOTES + a["end"])) if a["end"] else "filling the whole journal (a boot "
        "drops its own notes then)", a["entries"], a["apps"], "" if a["apps"] == 1 else "s", len(a["parts"]),
        "" if len(a["parts"]) == 1 else "s",
        ("; %d not valid by HOME.md's rule (entries %s), which the boot skips" % (len(a["invalid"]), a["invalid"]))
        if a["invalid"] else ""))
    if a["stray"]:
        say("%d valid record%s past the end of the notes (the first at LBA %d): no notes by the rule both sides use, so "
            "no boot counts them%s" % (len(a["stray"]), "" if len(a["stray"]) == 1 else "s", NOTES + a["stray"][0],
                                       "; the boot's own note at LBA %d puts the next record behind it" % (NOTES + a["end"])
                                       if a["stray"][0] == a["end"] + 1 else ""))
    base = []
    if not a["notebook_ok"]:
        base.append("the copy's notebook header is not one the boot recognises")
    if not a["home_ok"]:
        base.append("the copy's home header is not one the boot recognises")

    # Room for one boot's files at a time, and more.
    need = 2 * (HEAD + TAIL + 1) * SECTOR + max(st3.st_size, st4.st_size) + ROOM
    fs = os.statvfs(wd)
    free = fs.f_bavail * fs.f_frsize
    if free < need:
        raise Refused("%d bytes free under %s; one boot needs %d (its duplicate's data and read-back container, a "
                      "stick copy, and %d of room). Each duplicate is %d bytes long but sparse" % (
                          free, wd, need, ROOM, c.n * SECTOR))

    errs = known_errs()
    readings, probs, restored = {}, list(base), False
    for tag, label, stick, want in (("seed3", s3n, s3, h3), ("seed4", s4n, s4, h4)):
        r, p, info = boot(tag, label, stick, want, c, wd, copy8d, errs, container, backup_bad)
        restored = restored or bool(r.get("restored"))
        rd = [t for k, t in r["reading"] if k in COMPARED]
        readings[tag] = rd
        say("%s %s in %.1f s; it reads: %s" % (
            label, ("reached '%s'" % READY) if r["ready_at"] is not None else "did NOT reach the ready line",
            r["ready_at"] if r["ready_at"] is not None else r["secs"], "; ".join(rd) or "nothing"))
        for e in r["errs"]:
            say("%s: %s" % (label, e))
        if r["unknown"]:
            say("%s printed %d other line%s, by kind and length: %s" % (
                label, len(r["unknown"]), "" if len(r["unknown"]) == 1 else "s",
                ", ".join("%s %d bytes" % u for u in r["unknown"][:12])))
        for line in info:
            say(line)
        if r.get("after") is not None and r["after"] > a["notes"]:
            k = r["after"] - a["notes"]
            say("%s wrote %d note%s of its own after its count line, at LBA %d%s" % (
                label, k, " (its boot note)" if k == 1 else "s", NOTES + a["notes"] + 1,
                "" if k == 1 else " to %d" % (NOTES + r["after"])))
        probs += p + judge(label, r, a)
    if readings["seed3"] != readings["seed4"]:
        d3 = [x for x in readings["seed3"] if x not in readings["seed4"]]
        d4 = [x for x in readings["seed4"] if x not in readings["seed3"]]
        probs.append("the two readings differ: %s has %s, %s has %s" % (s3n, d3 or "nothing more", s4n,
                                                                      d4 or "nothing more"))
    if restored:
        say("on the HP, its firmware may restore the backup table the same way when the GermOS stick boots; "
            "hp-copy.sh --closing compares the last 33 sectors, and would then find them changed: tell the owner "
            "before the flash")
    if probs:
        for x in probs:
            say("problem: " + x)
        return 1, "FAIL %s%s" % (probs[0], (" (and %d more above)" % (len(probs) - 1)) if len(probs) > 1 else "")
    parts = "; ".join("%s %s" % (t.split()[2], " ".join(t.split()[3:])) for t in readings["seed4"] if t.startswith("S8: part"))
    return 0, ("PASS %s and %s read the HP's GermOS area the same way and as the copy holds it (%s%s), and neither "
               "changed it%s" % (s3n, s4n, verdict_counts(a), ("; " + parts) if parts else "",
                                 " (the firmware restored the backup table, as above)" if restored else ""))


# ---------------------------------------------------- the seed 3 stick ------

def make_seed3_stick(d):
    if os.geteuid() == 0:
        raise Refused("to run as root: dup8d.py runs as germos")
    d = os.path.abspath(d)
    if not under(d, OUT_ROOT):
        raise Refused("%s is not under %s" % (d, OUT_ROOT))
    if os.path.lexists(d):
        raise Refused("%s exists: the seed 3 stick is made in a new folder" % d)
    seed3 = seed3_of(seed_lines())
    os.mkdir(d, 0o700)
    tree = os.path.join(d, "seed")
    os.mkdir(tree, 0o700)
    r = subprocess.run(["git", "archive", "--format=tar", seed3["commit"]], cwd=REPO, capture_output=True, timeout=300)
    if r.returncode:
        raise Refused("git archive %s failed at the repo root" % seed3["commit"])
    subprocess.run(["tar", "-x", "-C", tree], input=r.stdout, check=True, timeout=300)
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=d, PYTHONDONTWRITEBYTECODE="1")
    if os.path.isfile(os.path.join(NASM_PRIVATE, "nasm")):
        env["PATH"] = NASM_PRIVATE + os.pathsep + env.get("PATH", "")
    b = subprocess.run([os.path.join(tree, "stage8", "mkimage.sh")], cwd=tree, env=env, capture_output=True, text=True,
                       timeout=900, stdin=subprocess.DEVNULL)
    efi = os.path.join(tree, "stage8", "out", "BOOTX64.EFI")
    if b.returncode or not os.path.isfile(efi):
        raise Refused("seed 3's tree does not build here: exit %d: %s" % (b.returncode, (b.stdout + b.stderr)[-300:]))
    data = open(efi, "rb").read()
    if (hashlib.sha256(data).hexdigest(), len(data)) != (seed3["sha256"], seed3["bytes"]):
        raise Refused("seed 3 rebuilt here is %s, %d bytes, not its line's %s, %d bytes" % (
            hashlib.sha256(data).hexdigest(), len(data), seed3["sha256"], seed3["bytes"]))
    import mkstick
    stick = os.path.join(d, "stick.img")
    saved = (mkstick.EFI, mkstick.STICK, mkstick.OUT)
    mkstick.EFI, mkstick.STICK, mkstick.OUT = efi, stick, d
    try:
        rc = mkstick.main()
    finally:
        mkstick.EFI, mkstick.STICK, mkstick.OUT = saved
    if rc or not os.path.isfile(stick) or efi_on(stick) != data:
        raise Refused("mkstick.py's recipe did not make a stick holding seed 3's BOOTX64.EFI")
    say("seed 3's stick: %s, sha256 %s; its BOOTX64.EFI %s, %d bytes, seed 3's line (%s)" % (
        stick, sha256_file(stick), seed3["sha256"], seed3["bytes"], seed3["commit"]))
    return 0, "seed 3's stick is made: %s" % stick


# ---------------------------------------------------------------- main ------

USAGE = ("usage: dup8d.py --container C --seed3-stick S3 --stick S4 --workdir W | --make-seed3-stick DIR")


def options(argv):
    if len(argv) == 2 and argv[0] == "--make-seed3-stick":
        return {"--make-seed3-stick": argv[1]}
    keys = ("--container", "--seed3-stick", "--stick", "--workdir")
    o = {}
    i = 0
    while i < len(argv):
        k = argv[i]
        if k not in keys or k in o or i + 1 >= len(argv) or not argv[i + 1]:
            raise Refused("the arguments: %s" % USAGE)
        o[k] = argv[i + 1]
        i += 2
    if set(o) != set(keys):
        raise Refused("the arguments: %s" % USAGE)
    return o


def cleanup():
    """Every QEMU session killed, and the workdir emptied (and removed when this run made it).
    The signals wait until it is done. (left, ok)."""
    old = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM, signal.SIGINT, signal.SIGHUP})
    try:
        for p in State.procs:
            stop_session(p)
        wd = State.workdir
        if not wd or not os.path.isdir(wd) or os.path.islink(wd):
            return 0
        for e in os.scandir(wd):
            try:
                if e.is_dir(follow_symlinks=False):
                    shutil.rmtree(e.path)
                else:
                    os.remove(e.path)
            except OSError:
                pass
        left = len(os.listdir(wd))
        if State.made_workdir and not left:
            os.rmdir(wd)
        return left
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, old)


def main(argv):
    os.umask(0o077)
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, on_signal)
    rc, verdict = 2, "refused: nothing was judged"
    try:
        try:
            o = options(argv)
            if "--make-seed3-stick" in o:
                rc, verdict = make_seed3_stick(o["--make-seed3-stick"])
            else:
                rc, verdict = run(o)
        except Refused as r:
            rc, verdict = 2, "refused %s" % r
        except Interrupted as i:
            rc, verdict = 1, "FAIL interrupted by %s: nothing was judged" % i
        except subprocess.TimeoutExpired as exc:
            rc, verdict = 1, "FAIL a step ran out of time (%s)" % os.path.basename(str(exc.cmd[1] if len(exc.cmd) > 1 else exc.cmd[0]))
        except OSError as exc:
            rc, verdict = 1, "FAIL %s (%s): nothing more was judged" % (exc.strerror or type(exc).__name__,
                                                                      exc.filename or "no file")
        except Exception as exc:                        # its text is never printed: it might hold bytes read
            tb = exc.__traceback__
            while tb is not None and tb.tb_next is not None:
                tb = tb.tb_next
            rc, verdict = 1, "FAIL an internal error (%s at line %s): nothing more was judged" % (
                type(exc).__name__, tb.tb_lineno if tb is not None else "?")
    except Interrupted as i:                            # a signal while the verdict was being taken
        rc, verdict = 1, "FAIL interrupted by %s: nothing was judged" % i
    left = cleanup()
    if State.workdir and "--make-seed3-stick" not in argv:
        if left:
            rc, verdict = 1, "FAIL %d file(s) could not be removed from the workdir %s: remove them by hand" % (
                left, State.workdir)
        else:
            say("the workdir %s is %s: every duplicate, serial log, read-back container and stick copy is removed" % (
                State.workdir, "removed" if State.made_workdir else "empty again"))
    print("dup8d: %s" % verdict, flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
