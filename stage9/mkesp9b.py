#!/usr/bin/env python3
"""stage9/mkesp9b.py - ring 9b's first image of the boot partition (stage9/HANDS.md 7.1 and 7.4).

    python3 stage9/mkesp9b.py [OUT]        (OUT: stage9/out/esp-9b.img)

64 MiB of FAT32 with 8,192 reserved sectors (7.1), made by mtools as stage9/mkesp.py makes ring 9a's. The
same input gives the same image, byte for byte: the volume serial is fixed, and every time stamp is
SOURCE_DATE_EPOCH's. It holds:

  - the chooser at \\EFI\\BOOT\\BOOTX64.EFI and \\EFI\\Microsoft\\Boot\\bootmgfw.efi: the release build,
    assembled here from stage9/chooser.asm with no -D (checked: neither SHOW_FLUSH's line nor PLANT_FAULTS'
    table is in it);
  - the seed at \\EFI\\GermOS\\SEED.EFI. Until plan item 8 records seed 5, seed 4's recorded file
    (stage8/out/release-8d/BOOTX64.EFI, read only, its sha256 checked) stands in for it;
  - the record's copy 0 at partition sector 1,024: seq 1, good the file, state settled (7.2); copy 1 and the
    three places zero. The file system is checked to use no sector from 1,024 to 8,191.

Everything is read back from the image: both chooser paths and SEED.EFI through mtools, partition sector 0
against 7.1 as the chooser checks it, the record, and the zero sectors. Prints the image's sha256. Exit 0 on
success, 1 on failure. OUT is new or an image of this size, a file of its own: anything else (a shorter or
longer file, a link, a directory, a device) is refused before a byte is written (ruling 115).
"""

import hashlib
import os
import stat
import struct
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "esp-9b.img")
CHOOSER_SRC = os.path.join(HERE, "chooser.asm")
CHOOSER_OUT = os.path.join(HERE, "out", "chooser-release.efi")
SEED = os.path.join(REPO, "stage8", "out", "release-8d", "BOOTX64.EFI")      # the stand-in until item 8
SEED_SHA256 = "718f54c91a3418794d02f6aaba78d0c3df30c49f2c0eb1ef29ae24f3ad32fcee"   # seed 4
SECTOR = 512
SECTORS = 131072                 # 64 MiB, ring 9a's partition
HIDDEN = 69632                   # the partition's first LBA on the HP's disk (BPB hidden sectors)
RESERVED = 8192                  # 7.1: the first FAT at partition sector 8,192
RECORD_AT = (1024, 1032)         # 7.1: the record's copies; the places follow from 2,048
CAPACITY = 2047 * SECTOR         # a seed: 1 to 1,048,064 bytes
SERIAL = "474d3942"              # the volume serial, fixed: "GM9B"
LABEL = "GERMOS"
EPOCH = "1767225600"             # 1 January 2026, 00:00 UTC: every FAT time stamp
PATHS = ("::/EFI/BOOT/BOOTX64.EFI", "::/EFI/Microsoft/Boot/bootmgfw.efi")
SEED_PATH = "::/EFI/GermOS/SEED.EFI"
MARKS = (b"chooser: flush", b"GERMPLNT")       # the test builds' own bytes (stage9/test-seeds.md)


def env():
    return dict(os.environ, SOURCE_DATE_EPOCH=EPOCH, TZ="UTC", MTOOLS_SKIP_CHECK="1")


def record_first():
    """7.2: seq 1, good the file (0), state settled (0), the try fields zero; its CRC-32 over bytes 0 to 507."""
    body = b"GERMSEED" + struct.pack("<6I", 1, 1, 0, 0, 0, 0) + bytes(32) + bytes(444)
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def build_chooser(out=CHOOSER_OUT):
    """The release build: nasm -f bin -i stage9/ stage9/chooser.asm, no defines. Returns its bytes."""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    r = subprocess.run(["nasm", "-f", "bin", "-i", HERE + "/", CHOOSER_SRC, "-o", out], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("nasm failed: %s" % (r.stderr or r.stdout).strip()[-300:])
    data = open(out, "rb").read()
    for mark in MARKS:
        if mark in data:
            raise RuntimeError("the chooser built carries %r: a test build" % mark.decode())
    if data[:2] != b"MZ":
        raise RuntimeError("the chooser built is not a PE image")
    return data


def check_sector0(s):
    """7.1, as the chooser's rule 1 checks partition sector 0. Returns the problems."""
    p = []
    if s[510:512] != b"\x55\xaa":
        p.append("no 0x55 0xAA")
    if s[82:90] != b"FAT32   ":
        p.append("not FAT32")
    if struct.unpack_from("<H", s, 11)[0] != SECTOR:
        p.append("bytes per sector not 512")
    if struct.unpack_from("<H", s, 14)[0] != RESERVED:
        p.append("reserved sectors not 8,192")
    if struct.unpack_from("<I", s, 28)[0] != HIDDEN:
        p.append("hidden sectors not 69,632")
    if struct.unpack_from("<I", s, 32)[0] != SECTORS:
        p.append("total sectors not 131,072")
    return p


def check_out(out):
    """Ruling 115: out is new, or an image of this one's size: a file of its own (not a link, a directory or a
    device) of 131,072 sectors of 512 bytes. RuntimeError(why) otherwise, before anything is written."""
    if not os.path.lexists(out):
        return
    st = os.lstat(out)
    if not stat.S_ISREG(st.st_mode) or st.st_size != SECTORS * SECTOR:
        raise RuntimeError("%s is not an image of %d bytes: nothing written over it" % (out, SECTORS * SECTOR))


def make(out, seed=SEED, chooser=None):
    """Writes the image to out; returns its sha256. RuntimeError(why) on any failure, the image removed. Writes
    over nothing that is not an image of its own size (check_out)."""
    check_out(out)
    seed_data = open(seed, "rb").read()
    if hashlib.sha256(seed_data).hexdigest() != SEED_SHA256:
        raise RuntimeError("%s is not seed 4, the stand-in until item 8" % seed)
    if not 1 <= len(seed_data) <= CAPACITY:
        raise RuntimeError("the seed is %d bytes, not 1 to 1,048,064" % len(seed_data))
    chooser_path = chooser or CHOOSER_OUT
    chooser_data = build_chooser(chooser_path) if chooser is None else open(chooser, "rb").read()
    for mark in MARKS:
        if mark in chooser_data:
            raise RuntimeError("%s carries %r: a test build" % (chooser_path, mark.decode()))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    with open(out, "wb") as fh:
        fh.truncate(SECTORS * SECTOR)
    try:
        for cmd in (["mformat", "-i", out, "-F", "-T", str(SECTORS), "-H", str(HIDDEN), "-R", str(RESERVED),
                     "-N", SERIAL, "-v", LABEL, "::"],
                    ["mmd", "-i", out, "::/EFI", "::/EFI/BOOT", "::/EFI/Microsoft", "::/EFI/Microsoft/Boot",
                     "::/EFI/GermOS"],
                    ["mcopy", "-i", out, chooser_path, PATHS[0]],
                    ["mcopy", "-i", out, chooser_path, PATHS[1]],
                    ["mcopy", "-i", out, seed, SEED_PATH]):
            r = subprocess.run(cmd, env=env(), capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError("%s failed: %s" % (cmd[0], r.stderr.strip()[-300:]))
        with open(out, "r+b") as fh:
            fh.seek(RECORD_AT[0] * SECTOR)
            if any(fh.read((RESERVED - RECORD_AT[0]) * SECTOR)):
                raise RuntimeError("the file system uses a reserved sector from 1,024 to 8,191")
            fh.seek(RECORD_AT[0] * SECTOR)
            fh.write(record_first())
        for path, want in ((PATHS[0], chooser_data), (PATHS[1], chooser_data), (SEED_PATH, seed_data)):
            r = subprocess.run(["mtype", "-i", out, path], env=env(), capture_output=True)
            if r.returncode or r.stdout != want:
                raise RuntimeError("%s does not read back as the file put there" % path)
        with open(out, "rb") as fh:
            s0 = fh.read(SECTOR)
            fh.seek(RECORD_AT[0] * SECTOR)
            rest = fh.read((RESERVED - RECORD_AT[0]) * SECTOR)
        p = check_sector0(s0)
        if p:
            raise RuntimeError("partition sector 0 fails 7.1: %s" % "; ".join(p))
        if rest[:SECTOR] != record_first():
            raise RuntimeError("the record's copy 0 does not read back")
        if any(rest[SECTOR:]):
            raise RuntimeError("a sector from 1,025 to 8,191 is not zero")
    except (RuntimeError, OSError):
        os.remove(out)
        raise
    return hashlib.sha256(open(out, "rb").read()).hexdigest()


def main(argv):
    if len(argv) > 1:
        print("usage: mkesp9b.py [OUT]")
        return 1
    out = os.path.abspath(argv[0]) if argv else OUT
    try:
        sha = make(out)
    except (RuntimeError, OSError) as exc:
        print("mkesp9b: FAILED: %s" % exc)
        return 1
    print("mkesp9b: %s, %d bytes, FAT32 with %d reserved sectors; the chooser (release, %s) at both paths, "
          "seed 4 as SEED.EFI until item 8, the record seq 1 good file settled; sha256 %s"
          % (out, SECTORS * SECTOR, RESERVED, hashlib.sha256(open(CHOOSER_OUT, "rb").read()).hexdigest()[:16], sha))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
