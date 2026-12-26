#!/usr/bin/env python3
"""stage8/copy8d.py - ring 8d's copy logic (stage8/plan-8d.md, "The HP-day tools and their walls";
its contract is stage8/checkhp8d.py's docstring, frozen at item 16).

The container of the HP's GermOS area, its check, the closing comparison, and the check of the
HP's backup GPT header by W7 (c)'s rule. hp-copy.sh runs it on the HP's live Ubuntu session.

It reads bytes and writes one new regular file. It starts no other program and never opens a
device: a file it reads must be a regular file (never a link) of exactly a container's size
before it is opened, and standard input for --pack must be a pipe or a regular file.

  copy8d.py --pack N OUT          the 67,617 data sectors on standard input -> the new file OUT
                                  (0; 2 refused: OUT exists, short or long input, N not the HP's)
  copy8d.py --check FILE          0: a whole container whose data hashes to its header; 2: refused
  copy8d.py --compare OPEN CLOSE  0: every note and home entry of OPEN unchanged in CLOSE, and the
                                  tables unchanged; 1: a difference; 2: either container refused.
                                  It prints the counts, the LBA where OPEN's notes end, and a
                                  WARNING for any valid record past that end: no note by the
                                  contract's rule, so the exit is unchanged; those records are
                                  compared apart, and it prints how many there are and how many
                                  differ, by number, never by their text.
                                  OPEN given twice shows what one copy holds (hp-copy.sh --opening).
  copy8d.py --backup-header FILE  0: LBA N-1 holds a valid GPT header; 1: not; 2: refused

The container: sector 0 is b"GMCOPY8D", u32 version 1, u32 sector size 512, u64 N, u64 67,584,
u64 33, the SHA-256 of the data sectors, zeros; then LBA 0 to 67,583; then LBA N-33 to N-1.
N is the HP's disk alone, 488,397,168 sectors of 512 bytes (S7: disk port 0 488397168).

Nothing it prints holds a note's text, an app's name or a serial number: a difference is named by
its sector and its number, never by its bytes, and an unexpected error by its kind and line only.
"""

import hashlib
import os
import stat
import struct
import sys
import zlib

SECTOR = 512
HP_N = 488397168                     # the HP's disk, in sectors of 512 bytes
HEAD, TAIL = 67584, 33               # LBA 0 to 67,583, and LBA N-33 to N-1
DATA = (HEAD + TAIL) * SECTOR        # 67,617 data sectors: 34,619,904 bytes
WHOLE = SECTOR + DATA                # with the header sector: 34,620,416 bytes
MAGIC = b"GMCOPY8D"
VERSION = 1
NOTES, HOME = 2048, 34816            # the notebook's header sector, the home's header sector
JOURNAL = 32767                      # note records at LBA 2049 to 34815 (stage3/NOTEBOOK.md)
TEXT_MAX = 500                       # a record's text, 1 to 500 printable bytes
ENTRIES = 16                         # the home table: 16 entries of 256 bytes in sectors 1 to 8
HOME_DATA, HOME_SECTORS = 9, 32768   # the home's first data sector and its partition's size
BUILDS = (0x20, 0x50)                # an entry's current and previous build: size, first, sectors
KEYS = tuple(range(0, 34)) + (NOTES, HOME)
SHOWN = 40                           # differences listed by sector; the rest are counted


class Refused(Exception):
    """A container, an argument or an input this tool will not judge (exit 2). Its words are
    this file's own, with numbers and paths only."""


def refused(why):
    sys.stderr.write("copy8d.py: refused: %s\n" % why)
    sys.stderr.flush()
    return 2


def header(n, digest):
    return (MAGIC + struct.pack("<IIQQQ", VERSION, SECTOR, n, HEAD, TAIL) + digest).ljust(SECTOR, b"\0")


def the_hp(text):
    """N from its argument: digits only, and the HP's own."""
    if not text.isdigit() or int(text) != HP_N:
        raise Refused("N is %r; this tool copies the HP's disk alone, %d sectors" % (text, HP_N))
    return HP_N


class Container:
    def __init__(self, path, n, data):
        self.path, self.n, self.data = path, n, data

    def sector(self, lba):
        """The 512 bytes of one LBA held in the container; any other LBA is refused."""
        if 0 <= lba < HEAD:
            i = 1 + lba
        elif self.n - TAIL <= lba < self.n:
            i = 1 + HEAD + (lba - (self.n - TAIL))
        else:
            raise Refused("LBA %d is not held in %s" % (lba, self.path))
        return self.data[i * SECTOR:(i + 1) * SECTOR]


def read_container(path):
    """A whole container, read only after its kind and size are known; Refused otherwise."""
    try:
        st = os.lstat(path)
    except OSError as exc:
        raise Refused("%s cannot be read (%s)" % (path, exc.strerror))
    if not stat.S_ISREG(st.st_mode):
        raise Refused("%s is not a regular file" % path)
    if st.st_size != WHOLE:
        raise Refused("%s is %d bytes; a whole container is %d" % (path, st.st_size, WHOLE))
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NOCTTY)
    except OSError as exc:
        raise Refused("%s cannot be opened (%s)" % (path, exc.strerror))
    chunks, got = [], 0
    try:
        fs = os.fstat(fd)
        if not stat.S_ISREG(fs.st_mode) or (fs.st_dev, fs.st_ino) != (st.st_dev, st.st_ino):
            raise Refused("%s changed while it was opened" % path)
        while got <= WHOLE:                      # one byte past the end shows a file that grew
            b = os.read(fd, min(1 << 20, WHOLE + 1 - got))
            if not b:
                break
            chunks.append(b)
            got += len(b)
    finally:
        os.close(fd)
    data = b"".join(chunks)
    if len(data) != WHOLE:
        raise Refused("%s gave %d bytes; a whole container is %d" % (path, len(data), WHOLE))
    magic, ver, size, n, head, tail = struct.unpack_from("<8sIIQQQ", data, 0)
    if magic != MAGIC:
        raise Refused("%s has no container header" % path)
    if (ver, size, head, tail) != (VERSION, SECTOR, HEAD, TAIL):
        raise Refused("%s has another version or layout (%d, %d, %d, %d)" % (path, ver, size, head, tail))
    if n != HP_N:
        raise Refused("%s holds a disk of %d sectors, not the HP's %d" % (path, n, HP_N))
    if any(data[72:SECTOR]):
        raise Refused("%s has bytes in its header's padding" % path)
    if hashlib.sha256(data[SECTOR:]).digest() != data[40:72]:
        raise Refused("%s does not hash to its header" % path)
    return Container(path, n, data)


# ------------------------------------------------------------- --pack ------

def read_input():
    """Exactly DATA bytes from standard input, which must be a pipe or a regular file."""
    st = os.fstat(0)
    if not (stat.S_ISFIFO(st.st_mode) or stat.S_ISREG(st.st_mode)):
        raise Refused("standard input is not a pipe or a regular file")
    chunks, got = [], 0
    while got <= DATA:
        b = os.read(0, min(1 << 20, DATA + 1 - got))
        if not b:
            break
        chunks.append(b)
        got += len(b)
    if got < DATA:
        raise Refused("short input: %d of %d bytes" % (got, DATA))
    if got > DATA:
        raise Refused("more input than %d bytes" % DATA)
    return b"".join(chunks)


def write_all(fd, b):
    view = memoryview(b)
    while view:
        k = os.write(fd, view)
        if k <= 0:
            raise Refused("the file took no more bytes (is the stick full?)")
        view = view[k:]


def pack(n_text, out):
    n = the_hp(n_text)
    if os.path.lexists(out):
        raise Refused("%s exists: an older copy is never overwritten" % out)
    parent = os.path.dirname(os.path.abspath(out))
    try:
        pst = os.lstat(parent)
    except OSError as exc:
        raise Refused("the folder %s cannot be read (%s)" % (parent, exc.strerror))
    if not stat.S_ISDIR(pst.st_mode):
        raise Refused("%s is not a folder" % parent)
    data = read_input()                          # all of it first: a refusal leaves nothing behind
    digest = hashlib.sha256(data).digest()
    head = header(n, digest)
    whole = hashlib.sha256(head)
    whole.update(data)
    tmp = out + ".part"
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_NOCTTY, 0o644)
    except FileExistsError:
        raise Refused("%s is in the way (a part-written file): it is not removed by this tool" % tmp)
    except OSError as exc:
        raise Refused("%s cannot be made (%s)" % (tmp, exc.strerror))
    done = False
    try:
        try:
            # The header goes in last: a file cut short at any point has no magic, so it never
            # looks whole, and under its .part name it never looks like a copy either.
            write_all(fd, bytes(SECTOR))
            write_all(fd, data)
            os.fsync(fd)
            os.lseek(fd, 0, os.SEEK_SET)
            write_all(fd, head)
            os.fsync(fd)
        finally:
            os.close(fd)
        if os.path.lexists(out):
            raise Refused("%s appeared while the copy was written: it is left as it is" % out)
        os.rename(tmp, out)
        done = True
    finally:
        if not done:
            try:
                os.remove(tmp)
            except OSError:
                pass
    try:
        dfd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass                                     # hp-copy.sh writes everything out next, and reads back
    print("data-sha256 %s" % digest.hex())
    print("file-sha256 %s" % whole.hexdigest())
    return 0


# ------------------------------------------------------ --check, --compare ----

def check(path):
    c = read_container(path)
    print("container %s: whole, its data hashes to its header; the HP's disk of %d sectors; data SHA-256 %s"
          % (os.path.basename(path), c.n, c.data[40:72].hex()))
    return 0


def valid_record(s, k):
    """stage3/NOTEBOOK.md's valid record at sector index k; the length is checked before use."""
    if s[0:4] != b"NOTE":
        return False
    seq, length, reserved = struct.unpack_from("<IHH", s, 4)
    if seq != k or reserved != 0 or not 1 <= length <= TEXT_MAX:
        return False
    text = s[12:12 + length]
    return all(0x20 <= c <= 0x7E for c in text) and not any(s[12 + length:])


def builds_of(e, i):
    """(first, sectors) of an entry's builds, each checked to lie inside the home first."""
    out = []
    for off in BUILDS:
        size, first, sectors = struct.unpack_from("<III", e, off)
        if sectors == 0:
            continue                             # no build here: nothing more to compare
        if first < HOME_DATA or first + sectors > HOME_SECTORS:
            raise Refused("home entry %d names a build at sector %d, %d sectors long, outside the home's "
                          "sectors %d to %d: the compare cannot judge it" % (i, first, sectors, HOME_DATA,
                                                                              HOME_SECTORS - 1))
        out.append((first, sectors))
    return out


def compare(op, cl):
    a = read_container(op)
    b = read_container(cl)
    if a.n != b.n:
        raise Refused("the two containers hold disks of %d and %d sectors" % (a.n, b.n))
    n = a.n
    diffs = []
    for lba in KEYS + tuple(range(n - TAIL, n)):
        if a.sector(lba) != b.sector(lba):
            diffs.append("sector %d differs" % lba)
    notes, end = 0, None
    for k in range(1, JOURNAL + 1):
        s = a.sector(NOTES + k)
        if not valid_record(s, k):
            end = k                              # the journal ends here (NOTEBOOK.md)
            break
        notes = k
        if b.sector(NOTES + k) != s:
            diffs.append("note %d (LBA %d) differs" % (k, NOTES + k))
    # A valid record past that end is no note by the contract's rule, so it changes no exit. It is
    # still compared, apart from the notes, and reported by its number: GermOS writes its next note
    # at the end, so such records are what a later note would overwrite.
    stray = [] if end is None else [k for k in range(end + 1, JOURNAL + 1) if valid_record(a.sector(NOTES + k), k)]
    stray_diff = [k for k in stray if b.sector(NOTES + k) != a.sector(NOTES + k)]
    entries = 0
    for i in range(ENTRIES):
        lba, off = HOME + 1 + i // 2, (i % 2) * 256
        e = a.sector(lba)[off:off + 256]
        if e[0] == 0:
            continue
        entries += 1
        builds = builds_of(e, i)
        if b.sector(lba)[off:off + 256] != e:
            diffs.append("home entry %d (LBA %d) differs" % (i, lba))
        for first, sectors in builds:
            for j in range(sectors):
                at = HOME + first + j
                if a.sector(at) != b.sector(at):
                    diffs.append("home entry %d: a build's sector at LBA %d differs" % (i, at))
    print("compared: sectors 0 to 33, %d, %d and the last %d; %d notes from before; %d home entries from before"
          % (NOTES, HOME, TAIL, notes, entries))
    if end is None:
        print("notes end: the opening copy's notes fill its whole journal, to LBA %d" % (NOTES + JOURNAL))
    else:
        print("notes end: the opening copy's notes end at LBA %d, the first sector after note %d that is not a valid "
              "record" % (NOTES + end, notes))
    if stray:
        print("WARNING: the opening copy holds %d valid note record%s after LBA %d, past the end of its notes (the first "
              "at LBA %d, numbered %d): by the rule of this compare they are no notes, so they do not change its verdict"
              % (len(stray), "" if len(stray) == 1 else "s", NOTES + end, NOTES + stray[0], stray[0]))
        shown = ", ".join("%d" % k for k in stray_diff[:SHOWN]) + (", ..." if len(stray_diff) > SHOWN else "")
        print("past the end: %d valid record%s, compared apart from the notes: %d of them differ%s"
              % (len(stray), "" if len(stray) == 1 else "s", len(stray_diff),
                 " (numbered %s)" % shown if stray_diff else ""))
    for d in diffs[:SHOWN]:
        print("  " + d)
    if len(diffs) > SHOWN:
        print("  and %d more differences" % (len(diffs) - SHOWN))
    print("compare: %s" % ("SAME" if not diffs else "DIFFERENT, %d difference%s" % (len(diffs), "" if len(diffs) == 1 else "s")))
    return 1 if diffs else 0


def backup_header(path):
    c = read_container(path)
    n = c.n
    h = c.sector(n - 1)
    size, crc = struct.unpack_from("<II", h, 12)
    my, = struct.unpack_from("<Q", h, 24)
    why = []
    if h[0:8] != b"EFI PART":
        why.append("no EFI PART signature")
    if size != 92:
        why.append("header size %d, not 92" % size)
    if my != n - 1:
        why.append("MyLBA %d, not %d" % (my, n - 1))
    if not why:                                  # the size is known to be 92 before the CRC is taken
        b = bytearray(h[0:92])
        b[16:20] = bytes(4)
        if zlib.crc32(bytes(b)) & 0xFFFFFFFF != crc:
            why.append("its CRC does not match")
    print("backup header at LBA %d: %s" % (n - 1, "ok" if not why else "not valid (%s)" % "; ".join(why)))
    return 0 if not why else 1


# ------------------------------------------------------------- main --------

USAGE = ("usage: copy8d.py --pack N OUT | --check FILE | --compare OPEN CLOSE | --backup-header FILE")


def run(a):
    if len(a) == 3 and a[0] == "--pack":
        return pack(a[1], a[2])
    if len(a) == 2 and a[0] == "--check":
        return check(a[1])
    if len(a) == 3 and a[0] == "--compare":
        return compare(a[1], a[2])
    if len(a) == 2 and a[0] == "--backup-header":
        return backup_header(a[1])
    sys.stderr.write(USAGE + "\n")
    return 2


def main(a):
    try:
        return run(a)
    except Refused as r:
        return refused(str(r))
    except KeyboardInterrupt:
        return refused("interrupted; no copy was left under its own name")
    except OSError as exc:
        return refused("%s (%s)" % (exc.strerror or type(exc).__name__, exc.filename or "no file"))
    except Exception as exc:                     # its text is never printed: it might hold bytes read
        tb = exc.__traceback__
        while tb is not None and tb.tb_next is not None:
            tb = tb.tb_next
        return refused("an internal error (%s at line %s); nothing was judged"
                       % (type(exc).__name__, tb.tb_lineno if tb is not None else "?"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
