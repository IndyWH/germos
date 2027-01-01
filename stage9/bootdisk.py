#!/usr/bin/env python3
"""stage9/bootdisk.py - gives GermOS's disk a boot partition, or takes it away (stage9/spec-9a.md).

    python3 bootdisk.py check DISK                 reads only
    python3 bootdisk.py install DISK --esp IMAGE
    python3 bootdisk.py remove DISK

DISK is the whole disk (on the HP's live Ubuntu, its SATA disk) or, in the twin, a plain file. Both go
through the same code; what only a block device has is in device_facts() and Disk.

GermOS's table depends only on N, the disk's size in sectors (stage7/DISK.md), so the tool knows the
exact old bytes (the notes and home partitions) and the exact new bytes (the same, and entry 2: the
boot partition, LBA 69,632 to 200,703) of every piece: the MBR at LBA 0, the header at LBA 1, the
array at LBA 2-33, the backup array at N-33 to N-2, the backup header at N-1. Each piece is old, new
or wrong. The tool never guesses and never mends anything else.

check reads only. Half-way is a STOPPED that names install and remove as the ways on. With any
new piece it prints the boot partition's sha256; with the new tables it compares the notes store with
the copy (notes are only ever added: every written sector the copy holds must read the same today;
a count, never a note's text) and says only whether the home store has changed.

install goes on only if every piece is old or new, both stores carry their marks, and the disk is
not removable, not on USB, not in use and not set read-only. Each step is written, synced and read
back before the next:
  1. LBA 0-67,583 copied to LBA 1,048,576 (a whole copy from a stopped run is kept; an earlier copy
     that is not the same is written over, and the line says so);
  2. the image to LBA 69,632;  3. the backup array;  4. the backup header;
  5. LBA 0-7 in one 4 KiB write. Last, LBA 2,048-67,583 is compared with the copy.
remove puts steps 3, 4 and 5 back to the old bytes; the partition's sectors and the copy stay.
A piece already as wanted is left alone, so a stop after any write is finished by the same word.
One line a step; the last line is PASSED, or STOPPED and why. Exit 0, 1 when stopped, 2 for usage.
Python 3.12 or later, standard library only.
"""

import hashlib
import mmap
import os
import stat
import struct
import sys
import uuid
import zlib

SECTOR = 512
HEAD = 67584                              # LBA 0-67,583: the tables and both stores
NOTES, HOME = 2048, 34816                 # the stores' first sectors
COPY_AT = 1048576                         # where step 1 puts the copy of LBA 0-67,583
ESP_FIRST, ESP_SECTORS = 69632, 131072    # the boot partition: 34 MiB in, 64 MiB long
ESP_LAST = ESP_FIRST + ESP_SECTORS - 1    # 200,703
MIN_N = COPY_AT + HEAD + 34               # the copy must end inside the usable range
MAX_N = 1 << 32                           # the seed's limit (DISK.md)
PIECES = ("MBR", "primary header", "primary array", "backup array", "backup header")
DISK_GUID = "2b74a505-e246-469d-8d73-3bfdc52a8df0"
PARTS = (("50845557-ee34-4731-8b83-d1d6f14fd8c5", "6e5d297e-0ecb-48c5-92c8-4a93f4e98d44", NOTES, "GermOS notes"),
         ("456d4007-d803-41a0-a661-ca736ddcf96b", "82bc9169-ce31-4fd9-bf05-63c7521726eb", HOME, "GermOS home"))
BOOT = ("c12a7328-f81f-11d2-ba4b-00a0c93ec93b", "4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17", ESP_FIRST, "GermOS boot")
MARKS = {NOTES: b"NOTEBOOK" + struct.pack("<IIQQ", 1, SECTOR, 1, 32767),          # stage3/NOTEBOOK.md
         HOME: b"GERMHOME" + struct.pack("<IIQQQQ", 1, SECTOR, 1, 8, 9, 32768)}   # stage6/HOME.md
HEADER_FIELDS = ((0, 8, "signature"), (8, 8, "revision or size"), (24, 8, "MyLBA"), (32, 8, "AlternateLBA"),
                 (40, 16, "usable range"), (56, 16, "disk GUID"), (72, 8, "PartitionEntryLBA"),
                 (80, 8, "entry count or size"), (88, 4, "array CRC"), (16, 8, "header CRC"), (92, 420, "tail"))


class Stop(Exception):
    """The reason the tool stops; printed after STOPPED:."""


def say(line):
    print(line, flush=True)


# ------------------------------------------------------------------ the table --

def crc(data):
    return zlib.crc32(data) & 0xFFFFFFFF


def entry(type_guid, part_guid, first, name):
    last = first + (ESP_SECTORS if first == ESP_FIRST else 32768) - 1
    return (uuid.UUID(type_guid).bytes_le + uuid.UUID(part_guid).bytes_le + struct.pack("<QQQ", first, last, 0)
            + name.encode("utf-16-le").ljust(72, b"\0"))


def table(n, boot):
    """{piece: (lba, bytes)} of GermOS's table on a disk of n sectors, with or without entry 2."""
    array = b"".join(entry(*p) for p in PARTS + ((BOOT,) if boot else ())).ljust(128 * 128, b"\0")
    mbr = (bytes(446) + struct.pack("<B3sB3sII", 0, b"\0\2\0", 0xEE, b"\xff\xff\xff", 1, min(n - 1, 0xFFFFFFFF))
           + bytes(48) + b"\x55\xaa")

    def header(my, alt, at):
        h = b"EFI PART" + struct.pack("<IIIIQQQQ", 0x10000, 92, 0, 0, my, alt, 34, n - 34)
        h += uuid.UUID(DISK_GUID).bytes_le + struct.pack("<QIII", at, 128, 128, crc(array))
        return (h[:16] + struct.pack("<I", crc(h)) + h[20:]).ljust(SECTOR, b"\0")
    return {"MBR": (0, mbr), "primary header": (1, header(1, n - 1, 2)), "primary array": (2, array),
            "backup array": (n - 33, array), "backup header": (n - 1, header(n - 1, 1, n - 33))}


def why_wrong(piece, got, old, new):
    """The first part of a wrong piece that is neither GermOS's old nor new bytes."""
    if not any(got):
        return "all zero"
    if piece == "MBR":
        fields = [(0, SECTOR, "protective MBR")]
    elif "header" in piece:
        fields = HEADER_FIELDS
    else:
        fields = [(i * 128, 128, "entry %d" % i) for i in range(128)]
    for off, size, what in fields:
        part = got[off:off + size]
        if part != old[off:off + size] and part != new[off:off + size]:
            return "its %s is not GermOS's" % what
    return "a mix of the old and the new bytes"


def judge(disk):
    """One line per piece and per store; returns ("old" | "new" | "half-way", {piece: word}), or
    raises Stop when any of them is wrong: not ours."""
    old, new = table(disk.n, False), table(disk.n, True)
    words, wrong = {}, []
    for piece in PIECES:
        lba, want_old = old[piece]
        got = disk.read(lba, len(want_old) // SECTOR)
        if got == want_old:
            words[piece] = "as both" if want_old == new[piece][1] else "old"
        elif got == new[piece][1]:
            words[piece] = "new"
        else:
            words[piece] = "WRONG: " + why_wrong(piece, got, want_old, new[piece][1])
            wrong.append("the %s: %s" % (piece, words[piece][7:]))
        say("LBA %d, the %s: %s" % (lba, piece, words[piece]))
    for lba, mark in MARKS.items():
        ok = disk.read(lba, 1) == mark.ljust(SECTOR, b"\0")
        say("LBA %d, the %s store's header: %s" % (lba, "notes" if lba == NOTES else "home", "its mark" if ok else "WRONG"))
        if not ok:
            wrong.append("the %s store's header: not its mark" % ("notes" if lba == NOTES else "home"))
    if wrong:
        raise Stop("not GermOS's disk as this tool knows it: %s" % "; ".join(wrong))
    seen = set(words.values()) - {"as both"}
    state = "half-way" if len(seen) > 1 else seen.pop()
    say("the disk: %s" % {"old": "GermOS's disk without the boot partition", "new": "GermOS's disk with the boot partition",
                          "half-way": "half-way between the two: the same word again finishes it"}[state])
    return state, words


# -------------------------------------------------------------------- the disk --

def device_facts(major, minor, root="/", writing=False):
    """What only a block device has, from ROOT/sys and ROOT/proc (a test gives a pretend ROOT).
    Returns (sectors, [reasons to refuse]) for the whole disk major:minor. When writing, a disk
    set read-only (hp-copy.sh leaves it so until a restart) is refused; nobody clears the flag."""
    base = os.path.join(root, "sys", "dev", "block", "%d:%d" % (major, minor))
    if not os.path.isdir(base):
        return 0, ["the kernel knows no block device %d:%d" % (major, minor)]

    def read(*path):
        with open(os.path.join(base, *path)) as fh:
            return fh.read().strip()
    reasons = []
    name = os.path.basename(os.path.realpath(base))
    if os.path.exists(os.path.join(base, "partition")):
        return 0, ["%s is a partition, not a whole disk" % name]
    if read("removable") != "0":
        reasons.append("%s is removable" % name)
    if "/usb" in os.path.realpath(base):
        reasons.append("%s is on USB" % name)
    if read("queue", "logical_block_size") != str(SECTOR):
        reasons.append("%s does not have sectors of 512 bytes" % name)
    if writing and read("ro") != "0":
        reasons.append("%s is set read-only until a restart (the copy tool leaves it so), and nothing was written: "
                       "start the live Ubuntu again, then the same word" % name)
    parts = [p for p in sorted(os.listdir(base)) if os.path.exists(os.path.join(base, p, "partition"))]
    devs = {"%d:%d" % (major, minor): name}
    for p in parts:
        devs[read(p, "dev")] = p
    for sub in [""] + parts:
        held = sorted(os.listdir(os.path.join(base, sub, "holders")))
        if held:
            reasons.append("%s is in use: held by %s" % (sub or name, ", ".join(held)))
    with open(os.path.join(root, "proc", "self", "mountinfo")) as fh:
        for line in fh:
            f = line.split()
            if len(f) > 4 and f[2] in devs:
                reasons.append("%s is in use: mounted at %s" % (devs[f[2]], f[4]))
    with open(os.path.join(root, "proc", "swaps")) as fh:
        for line in list(fh)[1:]:
            if line.split() and os.path.basename(line.split()[0]) in devs.values():
                reasons.append("%s is in use: swap" % os.path.basename(line.split()[0]))
    return int(read("size")), reasons


class Disk:
    """One open disk: its size, read() and the one write() every step goes through. On a block
    device it is opened for this tool alone (O_EXCL) and every read bypasses the cache (O_DIRECT)."""

    def __init__(self, path, writing, root="/"):
        st = os.stat(path)
        self.device = stat.S_ISBLK(st.st_mode)
        if self.device:
            self.n, reasons = device_facts(os.major(st.st_rdev), os.minor(st.st_rdev), root, writing)
            kind = "a block device %d:%d" % (os.major(st.st_rdev), os.minor(st.st_rdev))
        elif stat.S_ISREG(st.st_mode):
            self.n, reasons = st.st_size // SECTOR, [] if st.st_size % SECTOR == 0 else ["not whole sectors"]
            kind = "a plain file"
        else:
            raise Stop("%s is neither a block device nor a plain file" % path)
        if not MIN_N <= self.n < MAX_N:
            reasons.append("%d sectors: this tool needs %d to %d" % (self.n, MIN_N, MAX_N - 1))
        say("the disk: %s, %s, %d sectors of 512 bytes" % (path, kind, self.n))
        if reasons:
            raise Stop("; ".join(reasons))
        flags = (os.O_RDWR if writing else os.O_RDONLY) | os.O_CLOEXEC | os.O_NOCTTY
        try:
            self.fd = os.open(path, flags | (os.O_EXCL if self.device else 0))
        except OSError as exc:
            raise Stop("%s cannot be opened for this tool alone: %s" % (path, exc.strerror))
        if (os.fstat(self.fd).st_rdev, os.fstat(self.fd).st_ino) != (st.st_rdev, st.st_ino):
            raise Stop("%s changed while it was opened" % path)
        self.rfd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECT) if self.device else self.fd
        if self.device:
            say("the disk: not removable, not on USB, not held, not mounted, not swap; opened for this tool alone")

    def read(self, lba, count):
        size = count * SECTOR
        buf = mmap.mmap(-1, size) if self.device else bytearray(size)   # page-aligned for O_DIRECT
        got = 0
        while got < size:
            k = os.preadv(self.rfd, [memoryview(buf)[got:]], lba * SECTOR + got)
            if k <= 0:
                raise Stop("LBA %d: the disk gave %d of %d bytes" % (lba, got, size))
            got += k
        return bytes(buf)

    def write(self, lba, data):
        """All of data at lba, synced, then read back; Stop if a byte differs."""
        view, off = memoryview(data), lba * SECTOR
        while view:
            k = os.pwrite(self.fd, view, off)
            if k <= 0:
                raise Stop("LBA %d: the disk took no more bytes" % (off // SECTOR))
            view, off = view[k:], off + k
        os.fsync(self.fd)
        if self.read(lba, len(data) // SECTOR) != data:
            raise Stop("LBA %d does not read back as written" % lba)


# -------------------------------------------------------------------- the words --

def tables_to(disk, goal, words):
    """Steps 3, 4 and 5 toward goal, "new" or "old", each only if the piece is not so already."""
    want = table(disk.n, goal == "new")
    for step, piece in ((3, "backup array"), (4, "backup header")):
        lba, data = want[piece]
        if words[piece] == goal:
            say("step %d: the %s is already %s; left alone" % (step, piece, goal))
        else:
            disk.write(lba, data)
            say("step %d: the %s written at LBA %d, synced and read back" % (step, piece, lba))
    if words["primary header"] == goal and words["primary array"] == goal:
        say("step 5: LBA 0-7 are already %s; left alone" % goal)
    else:
        disk.write(0, want["MBR"][1] + want["primary header"][1] + want["primary array"][1][:6 * SECTOR])
        say("step 5: LBA 0-7 written in one 4 KiB write, synced and read back")
    state, _ = judge(disk)
    if state != goal:
        raise Stop("the tables read back %s, not %s" % (state, goal))


def old_tables(n):
    old = table(n, False)
    return old["MBR"][1] + old["primary header"][1] + old["primary array"][1]


def a_copy(n, copy):
    """Whether LBA 1,048,576 holds what step 1 writes: the old tables and both stores' marks."""
    return (copy[:34 * SECTOR] == old_tables(n) and all(copy[lba * SECTOR:(lba + 1) * SECTOR] == mark.ljust(SECTOR, b"\0")
                                                        for lba, mark in MARKS.items()))


def against_copy(disk):
    """check with new tables: the notes store against the copy. Notes are only ever added, so every
    written sector the copy holds must read the same today; the home store may change. Counts only."""
    copy = disk.read(COPY_AT, HEAD)
    if not a_copy(disk.n, copy):
        raise Stop("the tables are new, but LBA 1,048,576 holds no whole copy of this disk as it was before them")
    then, now = memoryview(copy)[NOTES * SECTOR:HOME * SECTOR], memoryview(disk.read(NOTES, HOME - NOTES))
    held = differ = more = 0
    for off in range(0, len(then), SECTOR):
        a, b = then[off:off + SECTOR], now[off:off + SECTOR]
        if any(a):
            held += 1
            differ += a != b
        elif any(b):
            more += 1
    say("the notes store against the copy: the copy holds %d written sectors (the header and the notes); %s; "
        "%d more written since" % (held, "every one reads the same today" if not differ else
                                   "%d of them read otherwise today" % differ, more))
    home_same = copy[HOME * SECTOR:] == disk.read(HOME, HEAD - HOME)
    say("the home store against the copy: %s" % ("the same" if home_same else "changed since the copy"))
    if differ:
        raise Stop("%d of the notes store's sectors in the copy read otherwise today, and notes are only ever added: "
                   "change nothing more on this disk" % differ)


def check(disk):
    state, _ = judge(disk)
    if state != "old":
        say("the boot partition: sha256 %s" % hashlib.sha256(disk.read(ESP_FIRST, ESP_SECTORS)).hexdigest())
    if state == "half-way":
        raise Stop("the disk is half-way between the two: install finishes it, or remove takes it back")
    if state == "new":
        against_copy(disk)
    return "%s; install and remove may go on" % {"old": "no boot partition", "new": "the boot partition is there"}[state]


def install(disk, image_path):
    state, words = judge(disk)
    with open(image_path, "rb") as fh:
        image = fh.read(ESP_SECTORS * SECTOR + 1)
    if len(image) != ESP_SECTORS * SECTOR or image[82:90] != b"FAT32   " or image[510:512] != b"\x55\xaa":
        raise Stop("%s is not a 64 MiB FAT32 image" % image_path)
    say("the image: %s, 64 MiB, FAT32, sha256 %s" % (image_path, hashlib.sha256(image).hexdigest()))
    head, copy = disk.read(0, HEAD), disk.read(COPY_AT, HEAD)
    if state == "old" and copy == head:
        say("step 1: LBA 1,048,576 already holds a whole copy of LBA 0-67,583; left alone")
    elif state == "old" and a_copy(disk.n, copy):
        differ = sum(copy[i:i + SECTOR] != head[i:i + SECTOR] for i in range(0, len(head), SECTOR))
        earlier = hashlib.sha256(copy).hexdigest()
        disk.write(COPY_AT, head)
        say("step 1: LBA 0-67,583 copied to LBA 1,048,576 over an earlier copy that was not the same (%d sectors "
            "differed; its sha256 was %s), synced and read back" % (differ, earlier))
    elif state == "old":
        disk.write(COPY_AT, head)
        say("step 1: LBA 0-67,583 copied to LBA 1,048,576, synced and read back")
    elif copy == old_tables(disk.n) + head[34 * SECTOR:]:
        say("step 1: the tables are half-way or new, and the copy from before is whole; kept")
    else:
        raise Stop("the tables are %s, but LBA 1,048,576 holds no whole copy of this disk as it was before them "
                   "(run remove, then install again)" % state)
    say("the copy: sha256 %s" % hashlib.sha256(copy if state != "old" else head).hexdigest())
    if disk.read(ESP_FIRST, ESP_SECTORS) == image:
        say("step 2: LBA 69,632-200,703 already hold the image; left alone")
    elif state != "old":
        raise Stop("the tables name the boot partition, but it does not hold this image; nothing is written there: "
                   "run remove, then install again")
    else:
        disk.write(ESP_FIRST, image)
        say("step 2: the image written at LBA 69,632, synced and read back")
    tables_to(disk, "new", words)
    if disk.read(NOTES, HEAD - NOTES) != disk.read(COPY_AT + NOTES, HEAD - NOTES):
        raise Stop("LBA 2,048-67,583 differ from the copy at LBA 1,048,576")
    say("LBA 2,048-67,583 compared with the copy: not one byte differs")
    return "the boot partition is in both tables, LBA 69,632-200,703, and holds the image"


def remove(disk):
    state, words = judge(disk)
    stores = disk.read(NOTES, HEAD - NOTES)
    tables_to(disk, "old", words)
    if disk.read(NOTES, HEAD - NOTES) != stores:
        raise Stop("LBA 2,048-67,583 changed while the tables were put back")
    say("LBA 2,048-67,583 compared with before: not one byte differs")
    return "both tables are back to GermOS's old bytes; the boot partition's sectors and the copy stay"


def main(argv, root="/"):
    if len(argv) == 2 and argv[0] in ("check", "remove"):
        word, path, image = argv[0], argv[1], None
    elif len(argv) == 4 and argv[0] == "install" and argv[2] == "--esp":
        word, path, image = argv[0], argv[1], argv[3]
    else:
        say("usage: bootdisk.py check DISK | install DISK --esp IMAGE | remove DISK")
        return 2
    try:
        disk = Disk(path, word != "check", root)
        done = {"check": check, "install": lambda d: install(d, image), "remove": remove}[word](disk)
    except Stop as why:
        say("STOPPED: %s" % why)
        return 1
    except OSError as exc:
        say("STOPPED: %s (%s); nothing more was written" % (exc.strerror, exc.filename or path))
        return 1
    except KeyboardInterrupt:
        say("STOPPED: interrupted; the same word again finishes it")
        return 1
    say("PASSED: %s" % done)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
