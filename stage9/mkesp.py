#!/usr/bin/env python3
"""stage9/mkesp.py - ring 9a's boot partition image (stage9/spec-9a.md, "The third partition").

64 MiB of FAT32, made by mtools as stage8/mkstick.py makes the stick's, holding seed 4's own
BOOTX64.EFI, unchanged, twice: EFI/BOOT/BOOTX64.EFI and EFI/Microsoft/Boot/bootmgfw.efi. The same
input gives the same image, byte for byte: the volume serial is fixed, and every time stamp is
SOURCE_DATE_EPOCH's, which mtools honours.

    python3 stage9/mkesp.py [OUT]        (OUT: stage9/out/esp-9a.img)

It refuses any file but seed 4 (stage8/out/release-8d/BOOTX64.EFI, read only). Prints the image's
sha256. Exit 0 on success, 1 on failure.
"""

import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "esp-9a.img")
SEED = os.path.join(REPO, "stage8", "out", "release-8d", "BOOTX64.EFI")
SEED_SHA256 = "718f54c91a3418794d02f6aaba78d0c3df30c49f2c0eb1ef29ae24f3ad32fcee"   # seed 4
SECTORS = 131072                 # 64 MiB, the stick's partition's size
HIDDEN = 69632                   # the partition's first LBA on the HP's disk (BPB hidden sectors)
SERIAL = "474d3941"              # the volume serial, fixed: "GM9A"
LABEL = "GERMOS"
EPOCH = "1767225600"             # 1 January 2026, 00:00 UTC: every FAT time stamp
PATHS = ("::/EFI/BOOT/BOOTX64.EFI", "::/EFI/Microsoft/Boot/bootmgfw.efi")


def make(out, efi=SEED):
    """Writes the image to out; returns its sha256. RuntimeError(why) on any failure."""
    data = open(efi, "rb").read()
    if hashlib.sha256(data).hexdigest() != SEED_SHA256:
        raise RuntimeError("%s is not seed 4" % efi)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    with open(out, "wb") as fh:
        fh.truncate(SECTORS * 512)
    env = dict(os.environ, SOURCE_DATE_EPOCH=EPOCH, TZ="UTC", MTOOLS_SKIP_CHECK="1")
    for cmd in (["mformat", "-i", out, "-F", "-T", str(SECTORS), "-H", str(HIDDEN), "-N", SERIAL, "-v", LABEL, "::"],
                ["mmd", "-i", out, "::/EFI", "::/EFI/BOOT", "::/EFI/Microsoft", "::/EFI/Microsoft/Boot"],
                ["mcopy", "-i", out, efi, PATHS[0]],
                ["mcopy", "-i", out, efi, PATHS[1]]):
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        if r.returncode:
            os.remove(out)
            raise RuntimeError("%s failed: %s" % (cmd[0], r.stderr.strip()[-300:]))
    for p in PATHS:
        r = subprocess.run(["mtype", "-i", out, p], env=env, capture_output=True)
        if r.returncode or r.stdout != data:
            os.remove(out)
            raise RuntimeError("%s does not read back as the EFI file" % p)
    return hashlib.sha256(open(out, "rb").read()).hexdigest()


def main(argv):
    if len(argv) > 1:
        print("usage: mkesp.py [OUT]")
        return 1
    out = os.path.abspath(argv[0]) if argv else OUT
    try:
        sha = make(out)
    except (RuntimeError, OSError) as exc:
        print("mkesp: FAILED: %s" % exc)
        return 1
    print("mkesp: %s, %d bytes, FAT32, the EFI file at both paths; sha256 %s" % (out, SECTORS * 512, sha))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
