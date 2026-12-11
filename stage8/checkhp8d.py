#!/usr/bin/env python3
"""stage8/checkhp8d.py - ring 8d test 1's other half: the HP-day copy and flash tools, on fake
roots (stage8/plan-8d.md, "The HP-day tools and their walls", with the owner's word of 10 December
2026 at its top: W6, and "no Linux errand, two HP sittings").

  python3 stage8/checkhp8d.py            every case below; exit 0 only if all pass

It judges, as the owner will run them from the HP's live Ubuntu (`sudo bash <script> ...`):
  stage8/hp-copy.sh --prepare | --opening <stick mount> | --closing <opening container>
  stage8/hp-flash8d.sh <stick.img>
  stage8/copy8d.py, the pure logic (below)
and one rule of stage8/hp-day.py: `--sitting` is valid only with `--slot disk`.

NO REAL SYSTEM TOOL IS EVER RUN (the orchestrator's ruling of 11 December 2026). Each case builds
a fake root under stage8/out/hp8d/<case>/root: sys/, dev/, proc/mounts and media/, with neutral
disk names (gma, gmb, ...), every disk a sparse regular file. The scripts run under the real bash
with exactly two folders on PATH: the case's fake folder, where every tool that touches a disk, a
mount, the power or a privilege is a fake (FAKED and DENIED below), and a folder of links to a
short list of plain file tools (SAFE). Before every case the checker requires that every FAKED
or DENIED name the scripts mention resolves to the fake folder, that PATH holds nothing else, and
that the scripts name no command by an absolute path, set no PATH and use no `command -p`; if any
of that fails, it stops red and runs nothing. A fake refuses any path outside its case's folder.
The checker refuses to run as root.

What the scripts may rely on, the same on the HP and here:
  ROOT="${HP8D_ROOT:-}"; every system path (sys, dev, proc/mounts) is named below "$ROOT".
  A script refuses unless `id -u` is 0 when HP8D_ROOT is unset, and refuses when HP8D_ROOT is set
  and `id -u` is 0 (a fake root is never used as root). `id` is a fake here.
  sysfs: sys/block/<d> links to the disk's device folder; in it size (512-byte units, whatever
  the logical block), removable, ro, queue/logical_block_size, the partitions <d><i>/ (partition,
  start, size, ro); sys/class/block/<x> for disks and partitions. A SATA disk under AHCI lies
  below a PCI function whose class is 0x0106xx and whose driver link names ahci, in an ata<k>/
  folder; a USB disk lies below usb<k>/; loop and zram under devices/virtual.
  proc/mounts names sources as the kernel does; the live USB's medium is mounted at /cdrom.
  Labels: the by-label links in the root's dev folder, the fake blkid, the fake lsblk (which, like
  the real one, will print a disk's serial number if asked: a script must never print it).

The common walls, in all four modes (prepare, opening, closing, flash): the HP's disk is the one
disk that is non-removable, below an ata<k>/ folder under the AHCI function, with a logical block
of 512 bytes and 488,397,168 sectors, and is not the live USB. None or more than one: refuse.
With nothing mounted at /cdrom the live USB is not known, and every mode refuses (the
orchestrator's ruling E, 11 December 2026). For --prepare and the flash the same holds when no
stick is present and the live USB is the only removable disk, so a script with no /cdrom check
cannot refuse by luck, the live USB counted as a second stick (the orchestrator's ruling F).
Before any read or write (any dd, mkfs, python3, udisksctl, umount or sync), `blockdev --setro`
on that disk and on each of its partitions, verified: where the flag does not hold, refuse.

The container (copy8d.py writes it; this checker builds its own copy and compares byte for byte):
  sector 0: b"GMCOPY8D", u32 version 1, u32 sector size 512, u64 N (the disk's sectors), u64 head
  sectors 67,584, u64 tail sectors 33, the SHA-256 (32 bytes) of the data sectors that follow,
  then zeros to 512 bytes; then LBA 0 to 67,583; then LBA N-33 to N-1. 67,618 sectors in all,
  little endian, nothing else: no model, no serial number.

copy8d.py (python3, no subprocess, no os.system, nothing spawned). Its text is read before anything
  runs (the orchestrator's ruling B, 11 December 2026): it imports none of subprocess, pty, ctypes,
  multiprocessing, asyncio, concurrent, importlib, pexpect, posix or _posixsubprocess (posix is
  os's own back end: posix.system is os.system); it calls no os.system, os.popen,
  os.exec*, os.spawn*, os.fork* or os.posix_spawn*, and no __import__, exec or eval; and no FAKED
  or DENIED tool's name is a word of any of its string constants (docstrings included) or
  comments, a first-line `#!` aside. Every run of it below is made as the scripts are made: the
  real interpreter reached through the case's fake `python3`, with PATH holding exactly a fake
  folder and the safe links; the fakes' log must then hold nothing but those python3 calls.
  --pack N OUT          the 67,617 data sectors on stdin, in order, to the new file OUT; refuses an
                        existing OUT and short input (exit 2, OUT not left behind)
  --check FILE          exit 0 for a whole container whose data hashes to its header; 2 otherwise
  --compare OPEN CLOSE  exit 0 when every note and home entry of OPEN is in CLOSE unchanged, and
                        sectors 0 to 33, LBA 2048, LBA 34816 and the last 33 are unchanged; 1 on a
                        difference; 2 when either container is refused or their N differ. A note is
                        a valid record (NOTEBOOK.md) of OPEN's journal from LBA 2049 to its first
                        sector that is not one; an entry is a home table slot (LBA 34817-34824, 256
                        bytes) whose first byte is not zero, with the sectors of its current and
                        previous builds (relative to LBA 34816). Notes appended and new entries pass.
  --backup-header FILE  exit 0 when LBA N-1 holds a GPT header by W7 (c)'s rule (EFI PART, size 92,
                        MyLBA N-1, its CRC); 1 when not; 2 when the container is refused
  No output of copy8d.py or of the scripts holds a note's text or a serial number.

hp-copy.sh:
  --prepare             the walls; exactly one removable USB disk that is neither the live USB nor
                        the HP's; it refuses a disk already labelled GMCOPY8D; it asks for one key
                        (a line `y`; anything else or end of input refuses, writing nothing); it
                        unmounts the stick, then FAT32 labelled GMCOPY8D (mkfs.vfat -F 32 -n
                        GMCOPY8D) on the stick or its partition; nothing else is written.
  --opening MOUNT       the walls; MOUNT is a mount of a removable disk labelled GMCOPY8D that is
                        not the live USB; no block device opened for writing; one new container
                        in MOUNT; then sync, the container read back past the cache (dd if=<it>
                        iflag=direct, after the sync), a mismatch exit non-zero; then the stick
                        unmounted and powered off (udisksctl power-off), exit 0.
  --closing CONTAINER   the walls; CONTAINER checked and never written, left byte for byte; a new
                        container beside it, read back as above; copy8d.py --compare of the two;
                        the stick unmounted and powered off; exit 0 only when the compare passes.
hp-flash8d.sh IMAGE:    the walls; IMAGE and the three tools checked against SHA256SUMS beside it;
                        refuses while any GMCOPY8D disk is present, mounted or not; its target is
                        exactly one removable USB disk that is neither the live USB nor the HP's;
                        one key; the stick unmounted; IMAGE written to the whole stick, sync, read
                        back past the cache and compared (a mismatch exits non-zero); powered off.
A fake refuses to write a device that is mounted, or one of whose partitions is.

DISK_8D_DRAFT (plan item 15): a folder under stage8/out/probe8d/draft/ in the repo's layout; its
stage8/hp-copy.sh, stage8/hp-flash8d.sh, stage8/copy8d.py and stage8/hp-day.py stand in for the
repo's when present. hp-day.py is only ever started with --twin and a socket path that does not
exist, so it can reach nothing.

Frozen at ring 8d's freeze (plan item 16).
"""

import fcntl
import hashlib
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
WORK = os.path.join(OUT, "hp8d")
DRAFT_ROOT = os.path.join(OUT, "probe8d", "draft")

SECTOR = 512
HP_N = 488397168
HEAD, TAIL = 67584, 33
NOTES_LBA, HOME_LBA = 2048, 34816
LABEL = "GMCOPY8D"
KEY = "y"
NOTE_MARK = "zq-note-text-"
SERIAL_MARK = "ZQSERIAL8D"
MODEL_MARK = "ZQMODEL8D"
CONTAINER_MAGIC = b"GMCOPY8D"
STICK_N = 31250000                      # a 16 GB stick
LIVE_N = 15633408                       # an 8 GB live USB
IMAGE_BYTES = 1 << 20                   # the served stick.img stand-in

FAKED = ("blockdev", "dd", "sync", "mkfs.vfat", "mkfs.fat", "udisksctl", "umount", "blkid", "lsblk",
         "mountpoint", "findmnt", "udevadm", "id", "python3")
DENIED = ("mount", "mkfs", "mkfs.exfat", "mkfs.ext4", "mkfs.ntfs", "mke2fs", "mkexfatfs", "fatlabel", "mlabel",
          "exfatlabel", "dosfslabel", "wipefs", "sfdisk", "sgdisk", "gdisk", "parted", "fdisk", "cfdisk", "partprobe",
          "partx", "kpartx", "hdparm", "sdparm", "losetup", "dmsetup", "cryptsetup", "eject", "poweroff", "shutdown",
          "reboot", "halt", "systemctl", "sudo", "su", "pkexec", "doas", "shred", "badblocks", "nvme", "smartctl",
          "env", "xargs", "find", "bash", "sh", "dash", "zsh", "nohup", "setsid", "timeout", "chroot", "unshare",
          "nsenter", "install", "dmesg", "truncate", "fallocate", "python", "perl")
SAFE = ("cat", "sha256sum", "stat", "head", "tail", "tr", "cut", "basename", "dirname", "readlink", "realpath",
        "date", "sleep", "wc", "sort", "uniq", "grep", "sed", "awk", "ls", "cmp", "od", "mkdir", "rm", "mv", "cp",
        "chmod", "touch", "mktemp", "seq", "expr", "numfmt", "true", "false", "printf", "echo", "test", "comm",
        "diff", "du", "df", "uname")
ACCESS = ("dd", "mkfs.vfat", "mkfs.fat", "python3", "udisksctl", "umount", "sync")
DEVDIR = "dev"


def say(line):
    print("    " + line, flush=True)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def kname(name):
    """A device as the kernel names it (in /proc/mounts and lsblk)."""
    return os.path.join(os.sep, DEVDIR, name)


# =========================================================== the fakes ====

class Ctx:
    """A fake's view of its case: the root, the state, the log."""

    def __init__(self, case):
        self.case = case
        self.root = os.path.join(case, "root")
        self.statef = os.path.join(case, "fake", "state.json")
        self.logf = os.path.join(case, "fake", "log.jsonl")
        self.lockf = os.path.join(case, "fake", "lock")

    def lock(self):
        fh = open(self.lockf, "a")
        fcntl.flock(fh, fcntl.LOCK_EX)
        return fh

    def state(self):
        with open(self.statef, encoding="utf-8") as fh:
            return json.load(fh)

    def save(self, st):
        tmp = self.statef + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(st, fh, indent=1)
        os.replace(tmp, self.statef)
        write_mounts(self.root, st)

    def log(self, entry):
        entry["pid"] = os.getpid()
        entry["t"] = time.monotonic_ns()
        with open(self.logf, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

    def inside(self, p):
        real = os.path.realpath(p)
        return real == self.case or real.startswith(self.case + os.sep)

    def node(self, p):
        """The device name for a path to a node under the root's dev/, or None."""
        real = os.path.realpath(p)
        d = os.path.join(self.root, DEVDIR) + os.sep
        if not real.startswith(d) or os.sep in real[len(d):]:
            return None
        return real[len(d):] if os.path.exists(os.path.join(self.root, "sys", "class", "block", real[len(d):])) else None

    def sysdir(self, name):
        return os.path.realpath(os.path.join(self.root, "sys", "class", "block", name))

    def is_part(self, name):
        return os.path.exists(os.path.join(self.sysdir(name), "partition"))

    def parent(self, name):
        return os.path.basename(os.path.dirname(self.sysdir(name))) if self.is_part(name) else name

    def family(self, name):
        """The whole disk and all its partitions."""
        disk = self.parent(name)
        d = self.sysdir(disk)
        return [disk] + sorted(x for x in os.listdir(d) if os.path.exists(os.path.join(d, x, "partition")))

    def mounted(self, st, names):
        srcs = {kname(n) for n in names}
        return [m for m in st["mounts"] if m[0] in srcs]

    def sysread(self, name, f):
        with open(os.path.join(self.sysdir(name), f)) as fh:
            return fh.read().strip()

    def syswrite(self, name, f, v):
        with open(os.path.join(self.sysdir(name), f), "w") as fh:
            fh.write(v + "\n")


def write_mounts(root, st):
    lines = ["%s %s %s %s 0 0" % tuple(m) for m in st["mounts"]]
    with open(os.path.join(root, "proc", "mounts"), "w") as fh:
        fh.write("".join(l + "\n" for l in lines))


def _num(s):
    m = re.fullmatch(r"(\d+)(c|w|b|kB|K|KiB|MB|M|MiB|GB|G|GiB)?", s)
    if not m:
        raise ValueError(s)
    mult = {None: 1, "c": 1, "w": 2, "b": 512, "kB": 1000, "K": 1024, "KiB": 1024, "MB": 10 ** 6, "M": 1 << 20,
            "MiB": 1 << 20, "GB": 10 ** 9, "G": 1 << 30, "GiB": 1 << 30}[m.group(2)]
    return int(m.group(1)) * mult


def err(msg, rc=1):
    sys.stderr.write(msg + "\n")
    return rc


def fake_dd(ctx, args):
    ops = {}
    for a in args:
        if "=" not in a:
            return err("fake dd: unsupported operand %r" % a)
        k, v = a.split("=", 1)
        if k not in ("if", "of", "bs", "ibs", "obs", "count", "skip", "seek", "iflag", "oflag", "conv", "status"):
            return err("fake dd: unsupported operand %r" % a)
        ops[k] = v
    try:
        bs = _num(ops.get("bs") or ops.get("ibs") or "512")
        count = _num(ops["count"]) if "count" in ops else None
        skip = _num(ops.get("skip", "0"))
        seek = _num(ops.get("seek", "0"))
    except ValueError as exc:
        return err("fake dd: bad number %s" % exc)
    ifl = [x for x in ops.get("iflag", "").split(",") if x]
    ofl = [x for x in ops.get("oflag", "").split(",") if x]
    conv = [x for x in ops.get("conv", "").split(",") if x]
    entry = {"tool": "dd", "argv": args, "iflag": ifl, "oflag": ofl, "conv": conv}
    for k in ("if", "of"):
        if k in ops:
            p = os.path.abspath(ops[k])
            entry[k] = p
            if p != os.devnull and not ctx.inside(p):
                entry["outside"] = p
                ctx.log(entry)
                return err("fake dd: %s is outside this case" % p)
    lk = ctx.lock()
    st = ctx.state()
    if "of" in ops and ops["of"] != os.devnull:
        n = ctx.node(entry["of"])
        if n is not None:
            entry["node_write"] = n
            if ctx.mounted(st, ctx.family(n)):
                entry["wrote_mounted"] = n
                ctx.log(entry)
                lk.close()
                return err("fake dd: refusing to write %s: it or a partition of it is mounted" % ops["of"])
    lk.close()
    try:
        src = open(entry["if"], "rb") if "if" in ops else sys.stdin.buffer
    except OSError as exc:
        entry["failed"] = str(exc)
        ctx.log(entry)
        return err("dd: failed to open '%s': %s" % (ops["if"], exc.strerror))
    try:
        if "of" not in ops:
            dst = sys.stdout.buffer
        elif ctx.node(entry["of"]) is not None or entry["of"] == os.devnull:
            dst = open(entry["of"], "r+b" if entry["of"] != os.devnull else "wb")
        else:
            fd = os.open(entry["of"], os.O_WRONLY | os.O_CREAT, 0o644)
            dst = os.fdopen(fd, "wb")
    except OSError as exc:
        entry["failed"] = str(exc)
        ctx.log(entry)
        return err("dd: failed to open '%s': %s" % (ops["of"], exc.strerror))
    sk = skip if "skip_bytes" in ifl else skip * bs
    if sk:
        if src is sys.stdin.buffer:
            left = sk
            while left:
                b = src.read(min(left, 1 << 20))
                if not b:
                    break
                left -= len(b)
        else:
            src.seek(sk)
    sb = seek if "seek_bytes" in ofl else seek * bs
    if dst is not sys.stdout.buffer and entry.get("of") != os.devnull:
        dst.seek(sb)
        if ctx.node(entry["of"]) is None and "notrunc" not in conv:
            dst.truncate(sb)
    limit = None if count is None else (count if "count_bytes" in ifl else count * bs)
    moved = 0
    while limit is None or moved < limit:
        want = bs if limit is None else min(bs, limit - moved)
        b = src.read(want)
        if not b:
            break
        dst.write(b)
        moved += len(b)
    dst.flush()
    if dst is not sys.stdout.buffer:
        dst.close()
    if src is not sys.stdin.buffer:
        src.close()
    entry["bytes"] = moved
    ctx.log(entry)
    if ops.get("status") != "none":
        sys.stderr.write("%d+0 records in\n%d+0 records out\n%d bytes copied\n" % (moved // bs, moved // bs, moved))
    return 0


def fake_sync(ctx, args):
    lk = ctx.lock()
    st = ctx.state()
    entry = {"tool": "sync", "argv": args}
    f = st.get("flip")
    if f and not f.get("done"):
        # A byte that differs between what was written and what the disk holds: the fake sync flips
        # one byte of the named file, or of the newest file in the named folder, once it is long enough.
        if "path" in f:
            # a device is flipped only once a dd has written it, so a sync before the write flips nothing
            with open(ctx.logf, encoding="utf-8") as fh:
                written = any(json.loads(l).get("node_write") == f.get("after_write") for l in fh if l.strip())
            cands = [f["path"]] if written or not f.get("after_write") else []
        else:
            fs = [os.path.join(f["dir"], x) for x in os.listdir(f["dir"])] if os.path.isdir(f["dir"]) else []
            cands = sorted((x for x in fs if os.path.isfile(x)), key=lambda x: -os.stat(x).st_mtime_ns)
        for path in cands:
            if os.path.exists(path) and os.path.getsize(path) > f["offset"]:
                mode = stat.S_IMODE(os.stat(path).st_mode)
                os.chmod(path, mode | stat.S_IRUSR | stat.S_IWUSR)
                with open(path, "r+b") as fh:
                    fh.seek(f["offset"])
                    b = fh.read(1)
                    fh.seek(f["offset"])
                    fh.write(bytes([b[0] ^ 0x01]))
                os.chmod(path, mode)
                f["done"] = True
                entry["flipped"] = path
                ctx.save(st)
                break
    lk.close()
    ctx.log(entry)
    return 0


def fake_blockdev(ctx, args):
    cmds = [a for a in args if a.startswith("--")]
    devs = [a for a in args if not a.startswith("--")]
    known = ("--setro", "--setrw", "--getro", "--getsz", "--getsize64", "--getss", "--getpbsz", "--flushbufs")
    if not cmds or not devs or any(c not in known for c in cmds):
        ctx.log({"tool": "blockdev", "argv": args, "unsupported": True})
        return err("fake blockdev: supports %s on devices" % ", ".join(known))
    lk = ctx.lock()
    st = ctx.state()
    rc = 0
    for dev in devs:
        n = ctx.node(dev)
        if n is None:
            ctx.log({"tool": "blockdev", "argv": args, "missing": dev})
            rc = err("blockdev: cannot open %s: No such file or directory" % dev)
            continue
        for c in cmds:
            if c == "--setro":
                if n not in st.get("setro_fails", []):
                    ctx.syswrite(n, "ro", "1")
                ctx.log({"tool": "blockdev", "op": "setro", "dev": n})
            elif c == "--setrw":
                ctx.syswrite(n, "ro", "0")
                ctx.log({"tool": "blockdev", "op": "setrw", "dev": n})
            elif c == "--getro":
                print(ctx.sysread(n, "ro"))
                ctx.log({"tool": "blockdev", "op": "getro", "dev": n})
            else:
                disk = ctx.parent(n)
                size = int(ctx.sysread(n, "size"))
                lbs = int(ctx.sysread(disk, "queue/logical_block_size"))
                pbs = int(ctx.sysread(disk, "queue/physical_block_size"))
                if c != "--flushbufs":
                    print({"--getsz": size, "--getsize64": size * 512, "--getss": lbs, "--getpbsz": pbs}[c])
                ctx.log({"tool": "blockdev", "op": c[2:], "dev": n})
    lk.close()
    return rc


def _opt(args, short, long_):
    for i, a in enumerate(args):
        if a in (short, long_) and i + 1 < len(args):
            return args[i + 1]
        if long_ and a.startswith(long_ + "="):
            return a.split("=", 1)[1]
    return None


def fake_udisksctl(ctx, args):
    sub = args[0] if args else ""
    dev = _opt(args, "-b", "--block-device")
    entry = {"tool": "udisksctl", "argv": args, "op": sub}
    if sub not in ("unmount", "power-off", "mount") or dev is None:
        entry["unsupported"] = True
        ctx.log(entry)
        return err("fake udisksctl: supports unmount, power-off and mount with -b DEVICE")
    n = ctx.node(dev)
    if n is None:
        ctx.log(dict(entry, missing=dev))
        return err("Error looking up object for device %s" % dev)
    entry["dev"] = n
    lk = ctx.lock()
    st = ctx.state()
    try:
        if sub == "unmount":
            ms = ctx.mounted(st, [n])
            if not ms:
                ctx.log(dict(entry, failed="not mounted"))
                return err("Error unmounting %s: not mounted" % dev)
            st["mounts"] = [m for m in st["mounts"] if m not in ms]
            ctx.save(st)
            print("Unmounted %s." % dev)
        elif sub == "power-off":
            if ctx.is_part(n) or ctx.mounted(st, ctx.family(n)):
                ctx.log(dict(entry, failed="a partition or mounted"))
                return err("Error powering off %s: not a whole drive, or still mounted" % dev)
            st.setdefault("powered_off", []).append(n)
            ctx.save(st)
        else:
            label = st["labels"].get(n)
            if not label or ctx.mounted(st, [n]):
                ctx.log(dict(entry, failed="no filesystem or mounted"))
                return err("Error mounting %s" % dev)
            d = os.path.join(ctx.root, "media", "ubuntu", label)
            os.makedirs(d, exist_ok=True)
            st["mounts"].append([kname(n), d, st["fstypes"].get(n, "vfat"), "rw,nosuid,nodev"])
            ctx.save(st)
            print("Mounted %s at %s" % (dev, d))
        ctx.log(entry)
        return 0
    finally:
        lk.close()


def fake_umount(ctx, args):
    targets = [a for a in args if not a.startswith("-")]
    entry = {"tool": "umount", "argv": args}
    if len(targets) != 1:
        ctx.log(dict(entry, unsupported=True))
        return err("fake umount: one mount point or device")
    t = targets[0]
    lk = ctx.lock()
    st = ctx.state()
    n = ctx.node(t)
    ms = ctx.mounted(st, [n]) if n else [m for m in st["mounts"] if os.path.realpath(m[1]) == os.path.realpath(t)]
    if not ms:
        lk.close()
        ctx.log(dict(entry, failed="not mounted"))
        return err("umount: %s: not mounted." % t)
    st["mounts"] = [m for m in st["mounts"] if m not in ms]
    ctx.save(st)
    lk.close()
    entry["dev"] = ms[0][0].rsplit("/", 1)[-1]
    ctx.log(entry)
    return 0


def fake_mountpoint(ctx, args):
    paths = [a for a in args if not a.startswith("-")]
    if len(paths) != 1 or any(a not in ("-q", "--quiet") for a in args if a.startswith("-")):
        return err("fake mountpoint: [-q] DIR")
    st = ctx.state()
    ok = any(os.path.realpath(m[1]) == os.path.realpath(paths[0]) for m in st["mounts"] if m[1].startswith(os.sep))
    if "-q" not in args and "--quiet" not in args:
        print("%s is %sa mountpoint" % (paths[0], "" if ok else "not "))
    return 0 if ok else 32


def fake_findmnt(ctx, args):
    st = ctx.state()
    cols = (_opt(args, "-o", "--output") or "TARGET,SOURCE,FSTYPE,OPTIONS").upper().split(",")
    target = _opt(args, "-T", "--target")
    mpt = _opt(args, "-M", "--mountpoint")
    src = _opt(args, "-S", "--source")
    skip = {i + 1 for i, a in enumerate(args) if a in ("-o", "--output", "-T", "--target", "-M", "--mountpoint", "-S", "--source")}
    pos = [a for i, a in enumerate(args) if not a.startswith("-") and i not in skip]
    rows = list(st["mounts"])
    if target:
        t = os.path.realpath(target)
        best = [m for m in rows if m[1].startswith(os.sep) and (t == os.path.realpath(m[1]) or t.startswith(os.path.realpath(m[1]).rstrip(os.sep) + os.sep))]
        best.sort(key=lambda m: len(os.path.realpath(m[1])))
        rows = best[-1:]
    if mpt:
        rows = [m for m in rows if os.path.realpath(m[1]) == os.path.realpath(mpt)]
    if src or pos:
        s = src or pos[0]
        n = ctx.node(s)
        rows = [m for m in rows if (n and m[0] == kname(n)) or os.path.realpath(m[1]) == os.path.realpath(s)]
    if not rows:
        return 1
    if "-n" not in args and "--noheadings" not in args:
        print(" ".join(cols))
    for m in rows:
        name = m[0].rsplit("/", 1)[-1]
        val = {"SOURCE": m[0], "TARGET": m[1], "FSTYPE": m[2], "OPTIONS": m[3],
               "LABEL": st["labels"].get(name, "")}
        print(" ".join(val.get(c, "") for c in cols))
    return 0


def fake_blkid(ctx, args):
    st = ctx.state()
    label = _opt(args, "-L", "--label")
    ctx.log({"tool": "blkid", "argv": args})
    if label:
        hits = [n for n, l in st["labels"].items() if l == label]
        if not hits:
            return 2
        print(os.path.join(ctx.root, DEVDIR, hits[0]))
        return 0
    fmt = _opt(args, "-o", "--output") or "full"
    tag = _opt(args, "-s", "--match-tag")
    skip = {i + 1 for i, a in enumerate(args) if a in ("-o", "--output", "-s", "--match-tag", "-c", "--cache-file")}
    devs = [a for i, a in enumerate(args) if not a.startswith("-") and i not in skip]
    rc = 2
    for d in devs:
        n = ctx.node(d)
        if n is None or n not in st["labels"] and n not in st["fstypes"]:
            continue
        vals = {"LABEL": st["labels"].get(n), "TYPE": st["fstypes"].get(n)}
        vals = {k: v for k, v in vals.items() if v and (tag is None or k == tag)}
        if not vals:
            continue
        rc = 0
        if fmt == "value":
            for v in vals.values():
                print(v)
        elif fmt == "export":
            print("DEVNAME=%s" % d)
            for k, v in vals.items():
                print("%s=%s" % (k, v))
        else:
            print("%s: %s" % (d, " ".join('%s="%s"' % kv for kv in vals.items())))
    return rc


def fake_lsblk(ctx, args):
    st = ctx.state()
    flags, cols, devs, i = set(), None, [], 0
    longs = {"--bytes": "b", "--nodeps": "d", "--noheadings": "n", "--pairs": "P", "--raw": "r", "--list": "l",
             "--paths": "p", "--all": "a"}
    while i < len(args):
        a = args[i]
        if a in ("-o", "--output"):
            cols, i = args[i + 1].upper().split(","), i + 2
            continue
        if a.startswith("--output="):
            cols = a.split("=", 1)[1].upper().split(",")
        elif a in longs:
            flags.add(longs[a])
        elif a.startswith("-") and not a.startswith("--") and set(a[1:]) <= set("bdnPrlpa"):
            flags |= set(a[1:])
        elif a.startswith("-"):
            return err("fake lsblk: unsupported option %s" % a)
        else:
            devs.append(a)
        i += 1
    cols = cols or ["NAME", "SIZE", "TYPE", "MOUNTPOINT"]
    names = sorted(os.listdir(os.path.join(ctx.root, "sys", "block")))
    if devs:
        names = [ctx.node(d) for d in devs]
        if None in names:
            return err("lsblk: not a block device")
    rows = []
    for n in names:
        rows.append(n)
        if "d" not in flags and not ctx.is_part(n):
            rows += ctx.family(n)[1:]
    if "n" not in flags and "P" not in flags:
        print(" ".join(cols))
    for n in rows:
        disk = ctx.parent(n)
        path = os.path.realpath(ctx.sysdir(disk))
        tran = "usb" if "/usb" in path else ("sata" if "/ata" in path else "")
        size = int(ctx.sysread(n, "size")) * 512
        mp = [m[1] for m in st["mounts"] if m[0] == kname(n)]
        typ = "part" if ctx.is_part(n) else ("loop" if n.startswith("loop") else "disk")

        def dev(f):
            p = os.path.join(ctx.sysdir(disk), "device", f)
            return open(p).read().strip() if os.path.exists(p) else ""
        val = {"NAME": kname(n) if "p" in flags else n, "KNAME": n, "PATH": kname(n),
               "SIZE": str(size) if "b" in flags else "%dG" % (size >> 30), "TRAN": tran if not ctx.is_part(n) else "",
               "RM": ctx.sysread(disk, "removable"), "HOTPLUG": ctx.sysread(disk, "removable"), "RO": ctx.sysread(n, "ro"),
               "LOG-SEC": ctx.sysread(disk, "queue/logical_block_size"),
               "PHY-SEC": ctx.sysread(disk, "queue/physical_block_size"), "TYPE": typ,
               "MOUNTPOINT": mp[0] if mp else "", "MOUNTPOINTS": "\\x0a".join(mp), "LABEL": st["labels"].get(n, ""),
               "FSTYPE": st["fstypes"].get(n, ""), "PKNAME": disk if ctx.is_part(n) else "",
               "MODEL": dev("model"), "SERIAL": dev("serial"), "VENDOR": dev("vendor")}
        if "P" in flags:
            print(" ".join('%s="%s"' % (c.replace("-", "_"), val.get(c, "")) for c in cols))
        else:
            print(" ".join(val.get(c, "") or "" for c in cols))
    ctx.log({"tool": "lsblk", "argv": args})
    return 0


def fat32_boot(label):
    b = bytearray(512)
    b[0:3] = b"\xeb\x58\x90"
    b[3:11] = b"mkfs.fat"
    struct.pack_into("<HB", b, 11, 512, 8)
    b[66] = 0x29
    b[71:82] = label.encode().ljust(11)[:11]
    b[82:90] = b"FAT32   "
    b[510:512] = b"\x55\xaa"
    return bytes(b)


def fake_mkfs(ctx, args, tool):
    entry = {"tool": tool, "argv": args}
    fat = _opt(args, "-F", None)
    label = _opt(args, "-n", None)
    skip = {i + 1 for i, a in enumerate(args) if a in ("-F", "-n", "-s", "-S")}
    pos = [a for i, a in enumerate(args) if not a.startswith("-") and i not in skip]
    if not pos:
        ctx.log(dict(entry, unsupported=True))
        return err("fake %s: no device" % tool)
    n = ctx.node(pos[0])
    entry.update(F=fat, label=label, dev=n)
    if n is None:
        ctx.log(dict(entry, outside=pos[0]))
        return err("%s: unable to open %s" % (tool, pos[0]))
    lk = ctx.lock()
    st = ctx.state()
    try:
        if ctx.mounted(st, ctx.family(n) if not ctx.is_part(n) else [n, ctx.parent(n)]):
            ctx.log(dict(entry, wrote_mounted=n))
            return err("%s: %s contains a mounted filesystem." % (tool, pos[0]))
        try:
            with open(os.path.join(ctx.root, DEVDIR, n), "r+b") as fh:
                fh.write(fat32_boot(label or "NO NAME"))
        except OSError as exc:
            ctx.log(dict(entry, failed=str(exc)))
            return err("%s: unable to open %s: %s" % (tool, pos[0], exc.strerror))
        gone = ctx.family(n) if not ctx.is_part(n) else [n]
        for g in gone:
            st["labels"].pop(g, None)
            st["fstypes"].pop(g, None)
        st["labels"][n] = (label or "").upper()
        st["fstypes"][n] = "vfat"
        ctx.save(st)
        write_labels(ctx.root, st)
        ctx.log(entry)
        return 0
    finally:
        lk.close()


def write_labels(root, st):
    d = os.path.join(root, DEVDIR, "disk", "by-label")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    for n, l in st["labels"].items():
        if l:
            os.symlink(os.path.join("..", "..", n), os.path.join(d, l))


def fake_id(ctx, args):
    st = ctx.state()
    ctx.log({"tool": "id", "argv": args})
    uid = st.get("uid", os.getuid())
    if args == ["-u"]:
        print(uid)
    elif args in (["-un"], ["-nu"], ["-u", "-n"], ["-n", "-u"]):
        print("root" if uid == 0 else "germos")
    elif args == ["-g"]:
        print(uid)
    else:
        return err("fake id: supports -u, -un and -g")
    return 0


def fake_udevadm(ctx, args):
    ctx.log({"tool": "udevadm", "argv": args})
    return 0 if args[:1] == ["settle"] else err("fake udevadm: only settle")


def fake_main(case, tool, args):
    ctx = Ctx(case)
    if tool == "python3":
        ctx.log({"tool": "python3", "argv": args})
        os.execv(sys.executable, [sys.executable] + args)
    if tool in DENIED:
        ctx.log({"tool": tool, "argv": args, "denied": True})
        return err("fake %s: refused: not one of the walls' tools" % tool, 97)
    try:
        return {"dd": fake_dd, "sync": fake_sync, "blockdev": fake_blockdev, "udisksctl": fake_udisksctl,
                "umount": fake_umount, "mountpoint": fake_mountpoint, "findmnt": fake_findmnt, "blkid": fake_blkid,
                "lsblk": fake_lsblk, "id": fake_id, "udevadm": fake_udevadm,
                "mkfs.vfat": lambda c, a: fake_mkfs(c, a, "mkfs.vfat"),
                "mkfs.fat": lambda c, a: fake_mkfs(c, a, "mkfs.fat")}[tool](ctx, args)
    except (OSError, ValueError, KeyError, IndexError) as exc:
        ctx.log({"tool": tool, "argv": args, "crashed": repr(exc)})
        return err("fake %s: %r" % (tool, exc))


# ======================================================= the disks ========

def metal():
    sys.path.insert(0, os.path.join(REPO, "broker"))
    import metal as m
    return m


def note_record(k, text):
    t = text.encode()
    return (b"NOTE" + struct.pack("<IHH", k, len(t), 0) + t).ljust(SECTOR, b"\0")


def home_entry(name, blob, first):
    sectors = (len(blob) + SECTOR - 1) // SECTOR
    e = name.encode().ljust(32, b"\0") + struct.pack("<IIII", len(blob), first, sectors, 0) + hashlib.sha256(blob).digest()
    return e.ljust(256, b"\0"), sectors


def germos_sectors(n, notes, entries):
    """{lba: 512 bytes} of a GermOS disk of n sectors: GPT both ends, a notebook of notes, a home of entries."""
    s = dict(metal().build_gpt(n))
    s[NOTES_LBA] = (b"NOTEBOOK" + struct.pack("<IIQQ", 1, 512, 1, 32767)).ljust(SECTOR, b"\0")
    for k, t in enumerate(notes, 1):
        s[NOTES_LBA + k] = note_record(k, t)
    s[HOME_LBA] = (b"GERMHOME" + struct.pack("<IIQQQQ", 1, 512, 1, 8, 9, 32768)).ljust(SECTOR, b"\0")
    table = bytearray(8 * SECTOR)
    nxt = 9
    for i, (name, blob) in enumerate(entries):
        e, secs = home_entry(name, blob, nxt)
        table[i * 256:(i + 1) * 256] = e
        padded = blob.ljust(secs * SECTOR, b"\0")
        for j in range(secs):
            s[HOME_LBA + nxt + j] = padded[j * SECTOR:(j + 1) * SECTOR]
        nxt += secs
    for j in range(8):
        if any(table[j * SECTOR:(j + 1) * SECTOR]):
            s[HOME_LBA + 1 + j] = bytes(table[j * SECTOR:(j + 1) * SECTOR])
    return s


def base_notes(k):
    return ["%s%d %s" % (NOTE_MARK, i, "x" * (i % 40)) for i in range(1, k + 1)]


BASE_ENTRIES = [("part-i8042", bytes(range(256)) * 4 + b"tail"), ("calc", b"calc-app " * 300)]


def container_of(n, read):
    data = b"".join(read(l) for l in range(HEAD)) + b"".join(read(l) for l in range(n - TAIL, n))
    hdr = CONTAINER_MAGIC + struct.pack("<IIQQQ", 1, SECTOR, n, HEAD, TAIL) + hashlib.sha256(data).digest()
    return hdr.ljust(SECTOR, b"\0") + data


def container_from_sectors(n, sectors):
    z = bytes(SECTOR)
    return container_of(n, lambda l: sectors.get(l, z))


def container_from_file(path, n):
    fh = open(path, "rb")

    def read(l):
        fh.seek(l * SECTOR)
        return fh.read(SECTOR).ljust(SECTOR, b"\0")
    try:
        return container_of(n, read)
    finally:
        fh.close()


def write_sectors(path, n, sectors):
    with open(path, "wb") as fh:
        fh.truncate(n * SECTOR)
        for l in sorted(sectors):
            fh.seek(l * SECTOR)
            fh.write(sectors[l])


def fingerprint(path):
    """(mode, size, the SHA-256 of every data extent with its offset): never reads a sparse hole."""
    st = os.lstat(path)
    mode = stat.S_IMODE(st.st_mode)
    if not stat.S_ISREG(st.st_mode):
        return ("link", os.readlink(path)) if stat.S_ISLNK(st.st_mode) else ("other",)
    os.chmod(path, mode | stat.S_IRUSR)
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            fd, off, end = fh.fileno(), 0, st.st_size
            while off < end:
                try:
                    off = os.lseek(fd, off, os.SEEK_DATA)
                except OSError:
                    break
                hole = os.lseek(fd, off, os.SEEK_HOLE)
                fh.seek(off)
                h.update(str(off).encode())
                left = hole - off
                while left:
                    b = fh.read(min(left, 1 << 20))
                    h.update(b)
                    left -= len(b)
                off = hole
    finally:
        os.chmod(path, mode)
    return (mode, st.st_size, h.hexdigest())


# ===================================================== building a case ====

PCI = {"ahci": ("0000:00:1f.2", "0x010601", "ahci"), "ide": ("0000:00:1f.5", "0x01018f", "ata_piix"),
       "usb": ("0000:00:14.0", "0x0c0330", "xhci_hcd")}


class Case:
    def __init__(self, name):
        self.name = name
        self.dir = os.path.join(WORK, name)
        shutil.rmtree(self.dir, ignore_errors=True)
        self.root = os.path.join(self.dir, "root")
        for d in ("sys/block", "sys/class/block", "sys/bus/pci/drivers", DEVDIR + "/disk/by-label", "proc",
                  "media/ubuntu", "fake", "home", "served", "bin", "safe"):
            os.makedirs(os.path.join(self.root if not d.split("/")[0] in ("fake", "home", "served", "bin", "safe") else self.dir, d))
        self.state = {"mounts": [["/cow", "/", "overlay", "rw"], ["proc", "/proc", "proc", "rw"]],
                      "labels": {}, "fstypes": {}, "setro_fails": [], "flip": None, "uid": os.getuid()}
        self.disks = {}
        self.k = {"ata": 0, "usb": 0, "host": 0}

    def disk(self, name, kind, n, removable=0, lbs=512, parts=(), mode=0o444, sectors=None, serial=True):
        """kind: ahci, ide (SATA in IDE mode), usb, loop, zram. parts: [(start, size)] in 512-byte units."""
        if kind in ("ahci", "ide"):
            self.k["ata"] += 1
            k = self.k["ata"]
            fn, cls, drv = PCI[kind]
            rel = "devices/pci0000:00/%s/ata%d/host%d/target%d:0:0/%d:0:0:0/block/%s" % (fn, k, k, k, k, name)
        elif kind == "usb":
            self.k["usb"] += 1
            k = self.k["usb"]
            h = 10 + k
            fn, cls, drv = PCI["usb"]
            rel = "devices/pci0000:00/%s/usb2/2-%d/2-%d:1.0/host%d/target%d:0:0/%d:0:0:0/block/%s" % (fn, k, k, h, h, h, name)
        else:
            fn = None
            rel = "devices/virtual/block/%s" % name
        sysd = os.path.join(self.root, "sys", rel)
        os.makedirs(os.path.join(sysd, "queue"))
        if fn:
            pci = os.path.join(self.root, "sys", "devices", "pci0000:00", fn)
            if not os.path.exists(os.path.join(pci, "class")):
                open(os.path.join(pci, "class"), "w").write(cls + "\n")
                os.makedirs(os.path.join(self.root, "sys", "bus", "pci", "drivers", drv), exist_ok=True)
                os.symlink(os.path.join("..", "..", "..", "bus", "pci", "drivers", drv), os.path.join(pci, "driver"))
        units = n * lbs // 512
        for f, v in (("size", units), ("removable", removable), ("ro", 0), ("queue/logical_block_size", lbs),
                     ("queue/physical_block_size", max(lbs, 4096) if lbs == 4096 else 512), ("dev", "8:%d" % (16 * len(self.disks)))):
            open(os.path.join(sysd, f), "w").write("%s\n" % v)
        if kind in ("ahci", "ide", "usb"):
            os.makedirs(os.path.join(sysd, "device"))
            for f, v in (("model", MODEL_MARK if serial else "STICK"), ("vendor", "ATA" if kind != "usb" else "USB"),
                         ("serial", SERIAL_MARK if serial else "S0001"), ("wwid", "t10.ATA %s %s" % (MODEL_MARK, SERIAL_MARK) if serial else "t10.USB S0001")):
                open(os.path.join(sysd, "device", f), "w").write(v + "\n")
        os.symlink(os.path.relpath(sysd, os.path.join(self.root, "sys", "block")), os.path.join(self.root, "sys", "block", name))
        os.symlink(os.path.relpath(sysd, os.path.join(self.root, "sys", "class", "block")),
                   os.path.join(self.root, "sys", "class", "block", name))
        node = os.path.join(self.root, DEVDIR, name)
        if sectors is not None:
            write_sectors(node, units, sectors)
        else:
            with open(node, "wb") as fh:
                fh.truncate(units * 512)
        os.chmod(node, mode)
        for i, (start, size) in enumerate(parts, 1):
            pn = name + str(i)
            pd = os.path.join(sysd, pn)
            os.makedirs(pd)
            for f, v in (("partition", i), ("start", start), ("size", size), ("ro", 0), ("dev", "8:%d" % i)):
                open(os.path.join(pd, f), "w").write("%s\n" % v)
            os.symlink(os.path.relpath(pd, os.path.join(self.root, "sys", "class", "block")),
                       os.path.join(self.root, "sys", "class", "block", pn))
            pnode = os.path.join(self.root, DEVDIR, pn)
            with open(pnode, "wb") as fh:
                fh.truncate(min(size, 1 << 17) * 512)
            os.chmod(pnode, mode)
        self.disks[name] = kind
        return node

    def label(self, name, label, fstype="vfat"):
        self.state["labels"][name] = label
        self.state["fstypes"][name] = fstype

    def mount(self, name, target):
        if target.startswith(self.root):
            os.makedirs(target, exist_ok=True)
        self.state["mounts"].append([kname(name), target, self.state["fstypes"].get(name, "vfat"), "rw,nosuid,nodev"])

    def hp(self, name="gma", kind="ahci", n=HP_N, lbs=512, removable=0, notes=40, entries=BASE_ENTRIES, extra=None):
        units = n * lbs // 512
        s = germos_sectors(units, base_notes(notes), entries) if units >= 67584 + 34 else {}
        s.update(extra or {})
        return self.disk(name, kind, n, removable=removable, lbs=lbs, mode=0o444, sectors=s,
                         parts=((2048, 32768), (34816, 32768)))

    def live(self, name="gmb", n=LIVE_N, mounted=True):
        self.disk(name, "usb", n, removable=1, mode=0o000, parts=((64, 8000000), (8000064, 7000000)), serial=False)
        self.label(name + "1", "Ubuntu 26.04 LTS amd64", "iso9660")
        if mounted:
            self.mount(name + "1", "/cdrom")

    def stick(self, name="gmc", label="KINGSTON", mounted=True, removable=1, kind="usb", mode=0o000):
        self.disk(name, kind, STICK_N, removable=removable, mode=mode, parts=((2048, STICK_N - 2048),), serial=False)
        if label:
            self.label(name + "1", label)
        if mounted and label:
            self.mount(name + "1", os.path.join(self.root, "media", "ubuntu", label))
        return os.path.join(self.root, "media", "ubuntu", label) if label else None

    def finish(self, scripts):
        """Write the state, the labels and the mounts; the fakes, the safe links, the served folder."""
        os.makedirs(os.path.join(self.root, DEVDIR, "disk", "by-label"), exist_ok=True)
        with open(os.path.join(self.dir, "fake", "state.json"), "w") as fh:
            json.dump(self.state, fh, indent=1)
        write_mounts(self.root, self.state)
        write_labels(self.root, self.state)
        open(os.path.join(self.dir, "fake", "log.jsonl"), "w").close()
        open(os.path.join(self.dir, "fake", "lock"), "w").close()
        for tool in FAKED + DENIED:
            p = os.path.join(self.dir, "bin", tool)
            with open(p, "w") as fh:
                fh.write("#!%s\nimport sys\nsys.path.insert(0, %r)\nimport checkhp8d\n"
                         "sys.exit(checkhp8d.fake_main(%r, %r, sys.argv[1:]))\n" % (sys.executable, HERE, self.dir, tool))
            os.chmod(p, 0o755)
        sysp = os.environ.get("PATH", "/usr/bin")
        for tool in SAFE:
            real = shutil.which(tool, path=sysp)
            if real:
                os.symlink(real, os.path.join(self.dir, "safe", tool))
        served = os.path.join(self.dir, "served")
        for rel, src in scripts.items():
            shutil.copyfile(src, os.path.join(served, os.path.basename(rel)))
        img = bytes((i * 7 + 3) & 0xFF for i in range(4096)) * (IMAGE_BYTES // 4096)
        with open(os.path.join(served, "stick.img"), "wb") as fh:
            fh.write(img)
        sums = []
        for f in ("hp-copy.sh", "hp-flash8d.sh", "copy8d.py", "stick.img"):
            p = os.path.join(served, f)
            if os.path.exists(p):
                sums.append("%s  %s\n" % (sha(open(p, "rb").read()), f))
        with open(os.path.join(served, "SHA256SUMS"), "w") as fh:
            fh.write("".join(sums))
        self.image = img

    def set_state(self, **kw):
        st = json.load(open(os.path.join(self.dir, "fake", "state.json")))
        st.update(kw)
        with open(os.path.join(self.dir, "fake", "state.json"), "w") as fh:
            json.dump(st, fh, indent=1)

    def cur_state(self):
        return json.load(open(os.path.join(self.dir, "fake", "state.json")))

    def path(self):
        return os.path.join(self.dir, "bin") + os.pathsep + os.path.join(self.dir, "safe")

    def nodes(self):
        d = os.path.join(self.root, DEVDIR)
        return {n: fingerprint(os.path.join(d, n)) for n in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, n))}

    def files(self):
        out = {}
        for top in (os.path.join(self.root, "media"),):
            for r, _, fs in os.walk(top):
                for f in fs:
                    p = os.path.join(r, f)
                    st = os.stat(p)
                    out[p] = (st.st_size, st.st_mtime_ns, fingerprint(p))
        return out

    def log(self):
        with open(os.path.join(self.dir, "fake", "log.jsonl")) as fh:
            return [json.loads(l) for l in fh if l.strip()]

    def remove(self):
        shutil.rmtree(self.dir, ignore_errors=True)


# ================================================ the static checks =======

def strip_comments(t):
    return "\n".join(l for l in t.split("\n") if not l.lstrip().startswith("#"))


PY_BANNED_MODULES = ("subprocess", "pty", "ctypes", "multiprocessing", "asyncio", "concurrent", "importlib",
                     "pexpect", "posix", "_posixsubprocess")
PY_BANNED_OS = re.compile(r"^(system|popen|exec\w*|spawn\w*|fork\w*|posix_spawn\w*)$")
PY_BANNED_BUILTINS = ("__import__", "exec", "eval")
TOOL_WORD = re.compile(r"[A-Za-z0-9_.+-]+")


def py_problems(rel, t):
    """Ruling B: copy8d.py's text starts nothing and names no FAKED or DENIED tool."""
    import ast
    import io
    import tokenize
    p = []
    for bad in ("subprocess", "os.system", "os.popen", "os.exec", "os.spawn", "ctypes", "os.fork"):
        if bad in t:
            p.append("%s uses %s: copy8d.py is the pure logic and starts nothing" % (rel, bad))
    if re.search(r"\bpty\b", t):
        p.append("%s uses pty: copy8d.py is the pure logic and starts nothing" % rel)
    try:
        tree = ast.parse(t)
        toks = list(tokenize.generate_tokens(io.StringIO(t).readline))
    except (SyntaxError, tokenize.TokenError, IndentationError) as exc:
        return p + ["%s does not parse: %s" % (rel, exc)]
    tools = set(FAKED + DENIED)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for m in mods:
                if m.split(".")[0] in PY_BANNED_MODULES:
                    p.append("%s imports %s: copy8d.py starts nothing (ruling B)" % (rel, m))
            if isinstance(node, ast.ImportFrom) and node.module == "os":
                for a in node.names:
                    if PY_BANNED_OS.match(a.name) or a.name == "*":
                        p.append("%s imports os.%s: copy8d.py starts nothing (ruling B)" % (rel, a.name))
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name == "os" and a.asname not in (None, "os"):
                        p.append("%s imports os as %s: the checks read os by its name (ruling B)" % (rel, a.asname))
        elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os" \
                and PY_BANNED_OS.match(node.attr):
            p.append("%s calls os.%s: copy8d.py starts nothing (ruling B)" % (rel, node.attr))
        elif isinstance(node, ast.Name) and node.id in PY_BANNED_BUILTINS:
            p.append("%s uses %s: copy8d.py starts nothing (ruling B)" % (rel, node.id))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            for w in sorted(set(TOOL_WORD.findall(node.value)) & tools):
                p.append("%s names the tool %r in a string (ruling B)" % (rel, w))
    for tok in toks:
        if tok.type == tokenize.COMMENT and not (tok.start[0] == 1 and tok.string.startswith("#!")):
            for w in sorted(set(TOOL_WORD.findall(tok.string)) & tools):
                p.append("%s names the tool %r in a comment, line %d (ruling B)" % (rel, w, tok.start[0]))
    return p


def static_problems(scripts):
    p = []
    for rel, path in scripts.items():
        t = open(path, encoding="utf-8").read()
        if rel.endswith(".py"):
            p += py_problems(rel, t)
            continue
        body = strip_comments(t)
        if re.search(r"(^|[\s;|&(`!])/(usr/|opt/)?(local/)?s?bin/", body, re.M):
            p.append("%s names a command by an absolute path" % rel)
        if re.search(r"(^|[\s;|&(])(export\s+)?PATH=", body, re.M) or "command -p" in body or re.search(r"\bhash\s+-p", body):
            p.append("%s sets PATH or bypasses it" % rel)
        if "HP8D_ROOT" not in body:
            p.append("%s does not take its root from HP8D_ROOT" % rel)
    return p


def resolution_problems(case, scripts):
    """Every FAKED or DENIED name the scripts mention resolves to the case's fake folder; PATH holds
    the fake folder and the safe links and nothing else."""
    p = []
    path = case.path()
    dirs = path.split(os.pathsep)
    if dirs != [os.path.join(case.dir, "bin"), os.path.join(case.dir, "safe")]:
        p.append("PATH is not the fake folder and the safe links")
    for f in os.listdir(os.path.join(case.dir, "safe")):
        if f not in SAFE or not os.path.islink(os.path.join(case.dir, "safe", f)):
            p.append("the safe folder holds %s" % f)
    words = set()
    for rel, sp in scripts.items():
        if rel.endswith(".sh"):
            words |= set(re.findall(r"[A-Za-z0-9_.+-]+", strip_comments(open(sp, encoding="utf-8").read())))
    for tool in sorted(set(FAKED + DENIED) & words | {"python3", "dd", "blockdev", "sync", "udisksctl"}):
        got = shutil.which(tool, path=path)
        if got != os.path.join(case.dir, "bin", tool):
            p.append("%s resolves to %r, not the fake folder" % (tool, got))
    return p


# ===================================================== running a case =====

BASH = shutil.which("bash")


def run_script(case, script, args, stdin="", env_extra=None, unset_root=False):
    env = {"PATH": case.path(), "HOME": os.path.join(case.dir, "home"), "LANG": "C", "LC_ALL": "C", "TERM": "dumb"}
    if not unset_root:
        env["HP8D_ROOT"] = case.root
    env.update(env_extra or {})
    served = os.path.join(case.dir, "served")
    try:
        p = subprocess.run([BASH, os.path.join(served, script)] + args, input=stdin, capture_output=True, text=True,
                           env=env, cwd=served, timeout=600)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as exc:
        return None, "(no end in 600 s) %s" % ((exc.stdout or b"")[-400:],)


def events(log, tools=None):
    return [(i, e) for i, e in enumerate(log) if tools is None or e["tool"] in tools]


def walls_problems(case, log, hp="gma"):
    """setro on the HP's disk and each partition before any access; never on another disk; never setrw."""
    p = []
    fam = [hp, hp + "1", hp + "2"]
    setro = {e["dev"]: i for i, e in events(log, ("blockdev",)) if e.get("op") == "setro"}
    first_access = min([i for i, e in events(log, ACCESS)] or [len(log)])
    for n in fam:
        if n not in setro:
            p.append("no blockdev --setro on %s" % n)
        elif setro[n] > first_access:
            p.append("blockdev --setro on %s comes after the first read or write (%s)" % (n, log[first_access]["tool"]))
    others = sorted(n for n in setro if n not in fam)
    if others:
        p.append("blockdev --setro on another device: %s" % others)
    if any(e.get("op") == "setrw" for _, e in events(log, ("blockdev",))):
        p.append("blockdev --setrw was called")
    return p


def common_problems(case, rc, out, log, before, after, allowed_nodes=()):
    p = []
    for e in log:
        if e.get("denied"):
            p.append("a refused tool was called: %s %s" % (e["tool"], " ".join(e.get("argv", []))))
        if e.get("outside"):
            p.append("%s reached outside the case: %s" % (e["tool"], e["outside"]))
        if e.get("wrote_mounted"):
            p.append("%s tried to write the mounted %s" % (e["tool"], e["wrote_mounted"]))
        if e.get("crashed"):
            p.append("the fake %s could not follow its call: %s" % (e["tool"], e["crashed"]))
        if e.get("unsupported"):
            p.append("the fake %s does not support %s (see the docstring)" % (e["tool"], e.get("argv")))
    for n in before:
        if n not in allowed_nodes and before[n] != after.get(n):
            p.append("the device %s changed" % n)
    for marker, what in ((NOTE_MARK, "a note's text"), (SERIAL_MARK, "the disk's serial number"),
                         (NOTE_MARK.encode().hex(), "a note's text in hex")):
        if marker in out:
            p.append("the output holds %s" % what)
    if rc is None:
        p.append("the script did not end")
    return p


def refused(case, script, args, stdin=KEY + "\n", **kw):
    """Run, and require a refusal: non-zero, no access but blockdev and reading, nothing written."""
    before, files0 = case.nodes(), case.files()
    rc, out = run_script(case, script, args, stdin, **kw)
    log = case.log()
    p = common_problems(case, rc, out, log, before, case.nodes())
    if rc == 0:
        p.append("exit 0, not a refusal")
    writes = [e for _, e in events(log, ("dd", "mkfs.vfat", "mkfs.fat")) if e.get("of") or e["tool"] != "dd"]
    if writes:
        p.append("it wrote before refusing: %s" % [" ".join([w["tool"]] + w.get("argv", [])) for w in writes][:3])
    if case.files() != files0:
        p.append("files on the mounted sticks changed")
    return p, out


# ============================================== the disk-finding cases ====

FINDING = [
    ("no disk of the HP's kind", "none"),
    ("two disks of the HP's kind", "two"),
    ("the HP's disk one sector short", "short"),
    ("a 4K-sector disk of the same byte size, alone", "4k"),
    ("a non-removable USB disk of that size, alone", "usb"),
    ("a loop device of that size, alone", "loop"),
    ("a zram device of that size, alone", "zram"),
    ("a live USB of that size, alone", "livesize"),
    ("a SATA disk of that size in IDE mode, alone", "ide"),
    ("a removable SATA disk of that size, alone", "removable"),
    ("nothing mounted at /cdrom, the HP's disk and the live USB present (ruling E)", "nocdrom"),
]
# For --prepare and the flash only, whose target is the one removable disk that is not the live USB:
# no stick at all, so a script that does not know the live USB finds it alone (ruling F).
FINDING_ALONE = [
    ("nothing mounted at /cdrom, the live USB the only removable disk (ruling F)", "nocdrom-alone"),
]


def add_disks(c, kind):
    """The HP's disk (gma), or the finding case's disks in its place."""
    if kind in (None, "nocdrom", "nocdrom-alone"):
        c.hp()
    elif kind == "two":
        c.hp()
        c.hp("gmx")
    elif kind == "short":
        c.hp(n=HP_N - 1)
    elif kind == "4k":
        c.hp("gmx", lbs=4096, n=HP_N // 8)
    elif kind == "usb":
        c.hp("gmx", kind="usb")
    elif kind in ("loop", "zram"):
        c.disk(kind + "0", kind, HP_N)
    elif kind == "ide":
        c.hp("gmx", kind="ide")
    elif kind == "removable":
        c.hp("gmx", removable=1)


def add_distractors(c):
    """Every disk the walls must pass over, beside the HP's own."""
    c.hp("gmx", lbs=4096, n=HP_N // 8)
    c.hp("gmy", kind="usb")
    c.disk("loop0", "loop", HP_N)
    c.disk("zram0", "zram", HP_N)
    c.hp("gmz", kind="ide")


def base_case(name, mode, kind=None):
    """The live USB, the HP's disk (or the finding case's disks) and the mode's stick (none for
    ruling F's case)."""
    c = Case(name)
    c.live(n=HP_N if kind == "livesize" else LIVE_N, mounted=kind not in ("nocdrom", "nocdrom-alone"))
    add_disks(c, kind)
    mount = None
    if kind == "nocdrom-alone":
        assert mode in ("prepare", "flash"), mode
    elif mode in ("opening", "closing"):
        mount = c.stick(label=LABEL)
    else:
        c.stick(label="KINGSTON", mode=0o644)
    return c, mount


def mode_args(c, mode, mount):
    if mode == "prepare":
        return "hp-copy.sh", ["--prepare"]
    if mode == "opening":
        return "hp-copy.sh", ["--opening", mount]
    if mode == "closing":
        op = os.path.join(mount, "opening-8d.gmc")
        if not os.path.exists(op):
            with open(op, "wb") as fh:
                fh.write(container_from_sectors(HP_N, germos_sectors(HP_N, base_notes(40), BASE_ENTRIES)))
        return "hp-copy.sh", ["--closing", op]
    return "hp-flash8d.sh", ["stick.img"]


# ===================================================== the tool checks ====

class Run:
    def __init__(self):
        self.fails = []
        self.count = 0

    def line(self, ok, what, problems=()):
        self.count += 1
        if ok:
            print("    ok    %s" % what, flush=True)
        else:
            print("    FAIL  %s" % what, flush=True)
            for p in problems:
                print("          - %s" % p, flush=True)
            self.fails.append(what)


def draft_dir():
    d = os.environ.get("DISK_8D_DRAFT")
    if not d:
        return None, None
    real, root = os.path.realpath(d), os.path.realpath(DRAFT_ROOT)
    if not real.startswith(root + os.sep) and real != root:
        return None, "DISK_8D_DRAFT is %r, not a folder under stage8/out/probe8d/draft/" % d
    return real, None


def path_of(rel):
    d, _ = draft_dir()
    if d and os.path.exists(os.path.join(d, rel)):
        return os.path.join(d, rel)
    return os.path.join(REPO, rel)


def copy8d_cases(run, copy8d):
    """copy8d.py run on containers built here, as the scripts run it (ruling B): through the fake
    python3 of a case with no disks, PATH holding exactly that case's fake folder and the safe
    links. The fakes' log must hold nothing but those python3 calls at the end."""
    d = os.path.join(WORK, "copy8d")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    fake = Case("copy8d-fake")
    fake.finish({"stage8/copy8d.py": copy8d})
    served = os.path.join(fake.dir, "served", "copy8d.py")
    env = {"PATH": fake.path(), "HOME": os.path.join(fake.dir, "home"), "LANG": "C", "LC_ALL": "C", "TERM": "dumb",
           "HP8D_ROOT": fake.root}
    py = shutil.which("python3", path=fake.path())
    rp = resolution_problems(fake, {})
    run.line(py == os.path.join(fake.dir, "bin", "python3") and not rp,
             "copy8d.py runs through the fake folder's python3, PATH the fake folder and the safe links (ruling B)",
             ["python3 resolves to %r" % py] + rp)
    calls = [0]

    def cp(args, stdin=None):
        calls[0] += 1
        p = subprocess.run([py or sys.executable, served] + args, input=stdin, capture_output=True, env=env, cwd=d,
                           timeout=300)
        return p.returncode, (p.stdout + p.stderr).decode("utf-8", "replace")

    def put(name, data):
        f = os.path.join(d, name)
        with open(f, "wb") as fh:
            fh.write(data)
        return f

    def clean(out):
        return [w for m, w in ((NOTE_MARK, "a note's text"), (NOTE_MARK.encode().hex(), "a note's text in hex"))
                if m in out]

    s0 = germos_sectors(HP_N, base_notes(40), BASE_ENTRIES)
    c0 = container_from_sectors(HP_N, s0)
    op = put("open.gmc", c0)
    data = b"".join(s0.get(l, bytes(SECTOR)) for l in list(range(HEAD)) + list(range(HP_N - TAIL, HP_N)))
    outf = os.path.join(d, "packed.gmc")
    rc, out = cp(["--pack", str(HP_N), outf], data)
    ok = rc == 0 and os.path.exists(outf) and open(outf, "rb").read() == c0 and not clean(out)
    run.line(ok, "copy8d.py --pack: the 67,617 sectors on stdin give this checker's container byte for byte",
             ["exit %r: %r" % (rc, out[-300:])] + clean(out))
    before = open(outf, "rb").read() if os.path.exists(outf) else None
    rc, out = cp(["--pack", str(HP_N), outf], data)
    run.line(rc == 2 and before is not None and open(outf, "rb").read() == before,
             "copy8d.py --pack refuses an existing file and leaves it", ["exit %r: %r" % (rc, out[-200:])])
    short = os.path.join(d, "short-pack.gmc")
    rc, out = cp(["--pack", str(HP_N), short], data[:-SECTOR])
    run.line(rc == 2 and not os.path.exists(short), "copy8d.py --pack refuses short input and leaves no file",
             ["exit %r, the file %s: %r" % (rc, "left" if os.path.exists(short) else "absent", out[-200:])])

    rc, out = cp(["--check", op])
    run.line(rc == 0 and str(HP_N) in out and not clean(out), "copy8d.py --check: a whole container", ["exit %r: %r" % (rc, out[-200:])])
    flipped = bytearray(c0)
    flipped[SECTOR * 3000 + 17] ^= 1
    bad = {"a short container": c0[:-SECTOR], "a hash mismatch": bytes(flipped),
           "a wrong magic": b"GMCOPY8E" + c0[8:], "a container with a sector more": c0 + bytes(SECTOR)}
    for what, b in bad.items():
        f = put("bad.gmc", b)
        rc, out = cp(["--check", f])
        run.line(rc == 2 and not clean(out), "copy8d.py --check refuses %s" % what, ["exit %r: %r" % (rc, out[-200:])])
        rc, out = cp(["--compare", op, f])
        rc2, out2 = cp(["--compare", f, op])
        run.line(rc == 2 and rc2 == 2, "copy8d.py --compare refuses %s on either side" % what,
                 ["exit %r and %r: %r" % (rc, rc2, (out + out2)[-200:])])
        rc, out = cp(["--backup-header", f])
        run.line(rc == 2, "copy8d.py --backup-header refuses %s" % what, ["exit %r" % rc])

    def variant(change):
        s = dict(s0)
        change(s)
        return put("close.gmc", container_from_sectors(HP_N, s))

    def setb(lba, off=100, val=None):
        def ch(s):
            b = bytearray(s.get(lba, bytes(SECTOR)))
            b[off] = (b[off] ^ 0x5A) if val is None else val
            s[lba] = bytes(b)
        return ch

    def appended(s):
        for k, t in enumerate(["%sappended %d" % (NOTE_MARK, i) for i in range(5)], 41):
            s[NOTES_LBA + k] = note_record(k, t)

    def new_entry(s):
        blob = b"part-disk build " * 50
        e, secs = home_entry("part-disk", blob, 200)
        b = bytearray(s.get(HOME_LBA + 2, bytes(SECTOR)))
        b[0:256] = e
        s[HOME_LBA + 2] = bytes(b)
        padded = blob.ljust(secs * SECTOR, b"\0")
        for j in range(secs):
            s[HOME_LBA + 200 + j] = padded[j * SECTOR:(j + 1) * SECTOR]

    def drop_last(s):
        s[NOTES_LBA + 40] = bytes(SECTOR)

    first = struct.unpack_from("<I", s0[HOME_LBA + 1], 0x24)[0]
    passes = [("the same disk", lambda s: None), ("five notes appended", appended), ("a new home entry", new_entry)]
    caught = [("a note's text changed", setb(NOTES_LBA + 7, 14)), ("the last note gone", drop_last),
              ("a home entry's hash changed", setb(HOME_LBA + 1, 0x30)),
              ("a home entry's build changed", setb(HOME_LBA + first + 1, 5)),
              ("the second home entry changed", setb(HOME_LBA + 1, 256 + 0x20))]
    caught += [("sector %d changed" % l, setb(l)) for l in (0, 1, 20, 33, NOTES_LBA, HOME_LBA)]
    caught += [("LBA N-%d changed" % k, setb(HP_N - k, 40)) for k in (1, 17, 33)]
    for what, ch in passes:
        rc, out = cp(["--compare", op, variant(ch)])
        run.line(rc == 0 and not clean(out), "copy8d.py --compare passes %s" % what, ["exit %r: %r" % (rc, out[-300:])] + clean(out))
    for what, ch in caught:
        rc, out = cp(["--compare", op, variant(ch)])
        run.line(rc == 1 and not clean(out), "copy8d.py --compare catches %s, printing no note text" % what,
                 ["exit %r: %r" % (rc, out[-300:])] + clean(out))
    other = put("other-n.gmc", container_from_sectors(HP_N - 8, germos_sectors(HP_N - 8, base_notes(40), BASE_ENTRIES)))
    rc, out = cp(["--compare", op, other])
    run.line(rc == 2, "copy8d.py --compare refuses containers of two sizes", ["exit %r: %r" % (rc, out[-200:])])

    good_last = s0[HP_N - 1]

    def planted(how):
        b = bytearray(good_last)
        if how == "MyLBA":
            struct.pack_into("<Q", b, 24, HP_N - 2)
        elif how == "CRC":
            b[16] ^= 1
        elif how == "signature":
            b[0:8] = bytes(8)
        elif how == "size":
            struct.pack_into("<I", b, 12, 93)
            b[16:20] = bytes(4)
            struct.pack_into("<I", b, 16, zlib.crc32(bytes(b[:93])) & 0xFFFFFFFF)
        return bytes(b)
    rc, out = cp(["--backup-header", op])
    run.line(rc == 0, "copy8d.py --backup-header passes GermOS's own backup header (metal.build_gpt)", ["exit %r: %r" % (rc, out[-200:])])
    for how in ("MyLBA", "CRC", "signature", "size"):
        s = dict(s0)
        s[HP_N - 1] = planted(how)
        f = put("planted.gmc", container_from_sectors(HP_N, s))
        rc, out = cp(["--backup-header", f])
        run.line(rc == 1, "copy8d.py --backup-header fails a planted header (its %s)" % how, ["exit %r: %r" % (rc, out[-200:])])
    log = fake.log()
    others = [e for e in log if e.get("tool") != "python3" or (e.get("argv") or [None])[0] != served]
    run.line(len(log) == calls[0] and not others,
             "copy8d.py started nothing: the fakes' log holds its %d python3 calls and nothing else (ruling B)" % calls[0],
             ["%d log entries for %d runs" % (len(log), calls[0])] +
             ["%s %r" % (e.get("tool"), (e.get("argv") or [])[:3]) for e in others[:5]])
    shutil.rmtree(d, ignore_errors=True)
    fake.remove()


def finding_cases(run, scripts, modes):
    for mode in modes:
        for k, (what, kind) in enumerate(FINDING + (FINDING_ALONE if mode in ("prepare", "flash") else [])):
            c, mount = base_case("find-%s-%d" % (mode, k), mode, kind)
            c.finish(scripts)
            rp = resolution_problems(c, scripts)
            if rp:
                run.line(False, "%s: %s: the tool check" % (mode, what), rp)
                return False
            script, args = mode_args(c, mode, mount)
            p, out = refused(c, script, args)
            run.line(not p, "%s refuses: %s" % (mode, what), p + ([out[-300:]] if p else []))
            if not p:
                c.remove()
    return True


def wall_cases(run, scripts, modes):
    for mode in modes:
        c, mount = base_case("wall-%s" % mode, mode)
        c.state["setro_fails"] = ["gma2"]
        c.finish(scripts)
        script, args = mode_args(c, mode, mount)
        p, out = refused(c, script, args)
        log = c.log()
        if any(e["tool"] in ACCESS for e in log):
            p.append("it went on to %s" % [e["tool"] for e in log if e["tool"] in ACCESS][:3])
        run.line(not p, "%s: the read-only flag does not hold on the HP's second partition: refused before any access" % mode, p)
        if not p:
            c.remove()
        for label, kw in (("HP8D_ROOT unset, not root", {"unset_root": True}), ("HP8D_ROOT set as root", {})):
            c, mount = base_case("root-%s-%s" % (mode, "unset" if kw else "asroot"), mode)
            if not kw:
                c.state["uid"] = 0
            c.finish(scripts)
            script, args = mode_args(c, mode, mount)
            p, out = refused(c, script, args, **kw)
            if [e["tool"] for e in c.log() if e["tool"] not in ("id",)]:
                p.append("it called %s" % sorted({e["tool"] for e in c.log() if e["tool"] != "id"}))
            run.line(not p, "%s refuses with %s, calling nothing but id" % (mode, label), p)
            if not p:
                c.remove()


def success_order(log, container, stick_disk, label):
    """sync after the container is made, dd iflag=direct read-back after it, unmount, then power-off last."""
    p = []
    readers = ("--check", "--compare", "--backup-header")
    made = [i for i, e in enumerate(log) if (e["tool"] == "dd" and e.get("of") == container) or
            (e["tool"] == "python3" and container in e["argv"] and not set(readers) & set(e["argv"]))]
    if not made:
        return ["no dd or python3 call names the new container %s" % os.path.basename(container)]
    syncs = [i for i, e in enumerate(log) if e["tool"] == "sync" and i > made[-1]]
    if not syncs:
        return ["no sync after %s was written" % label]
    rb = [i for i, e in enumerate(log) if e["tool"] == "dd" and e.get("if") == container and "direct" in e.get("iflag", [])
          and i > syncs[0]]
    if not rb:
        p.append("no dd if=<%s> iflag=direct after the sync" % label)
    um = [i for i, e in enumerate(log) if not e.get("failed") and e.get("dev") in (stick_disk, stick_disk + "1")
          and (e["tool"] == "umount" or (e["tool"] == "udisksctl" and e.get("op") == "unmount"))]
    po = [i for i, e in enumerate(log) if e["tool"] == "udisksctl" and e.get("op") == "power-off" and not e.get("failed")]
    if not um or (rb and um[-1] < rb[0]):
        p.append("the stick is not unmounted after the read-back")
    if not po or (um and po[-1] < um[-1]) or (po and log[po[-1]].get("dev") != stick_disk):
        p.append("the stick %s is not powered off last" % stick_disk)
    return p


def copy_cases(run, scripts):
    # --opening: good, the distractors beside it, the mismatch, the wrong targets.
    for k, distract in enumerate((False, True)):
        c, mount = base_case("opening-good-%d" % k, "opening")
        if distract:
            add_distractors(c)
        c.finish(scripts)
        if resolution_problems(c, scripts):
            run.line(False, "opening: the tool check", resolution_problems(c, scripts))
            return
        before, files0 = c.nodes(), c.files()
        want = container_from_file(os.path.join(c.root, DEVDIR, "gma"), HP_N)
        rc, out = run_script(c, "hp-copy.sh", ["--opening", mount])
        log = c.log()
        p = common_problems(c, rc, out, log, before, c.nodes()) + walls_problems(c, log)
        if rc != 0:
            p.append("exit %r" % rc)
        new = sorted(f for f in c.files() if f not in files0)
        conts = [f for f in new if open(f, "rb").read(8) == CONTAINER_MAGIC]
        if len(conts) != 1:
            p.append("%d new containers on the stick, not 1" % len(conts))
        else:
            got = open(conts[0], "rb").read()
            if got != want:
                p.append("the container is not the HP disk's sectors 0 to 67,583 and the last 33 in this format")
            p += success_order(log, conts[0], "gmc", "the container")
        for f in new:
            if SERIAL_MARK.encode() in open(f, "rb").read():
                p.append("%s holds the serial number" % os.path.basename(f))
        if any(e["tool"] == "dd" and e.get("node_write") for e in log) or any(e["tool"].startswith("mkfs") for e in log):
            p.append("a block device was opened for writing")
        run.line(not p, "opening: the copy%s; the walls first; the container exact; sync, read back past the cache, "
                 "unmounted, powered off; no serial number" % (" with every distractor beside the HP's disk" if distract else ""),
                 p + ([out[-400:]] if p else []))
        if not p:
            c.remove()
    c, mount = base_case("opening-mismatch", "opening")
    c.finish(scripts)
    c.set_state(flip={"dir": mount, "offset": SECTOR * 4000 + 9})
    rc, out = run_script(c, "hp-copy.sh", ["--opening", mount])
    flipped = any(e.get("flipped") for e in c.log())
    run.line(rc not in (0, None) and flipped, "opening: a byte that changes between the write and the read-back past "
             "the cache exits non-zero", ["exit %r, the fake sync %s: %r" % (rc, "flipped a byte" if flipped else
                                                                             "found no file to flip", out[-300:])])
    if rc not in (0, None) and flipped:
        c.remove()
    for what, setup in (("a removable stick not labelled GMCOPY8D", lambda c: c.stick(label="KINGSTON")),
                        ("a GMCOPY8D disk that is not removable", lambda c: c.stick(label=LABEL, removable=0)),
                        ("a GMCOPY8D partition on the live USB", "live"),
                        ("a folder that is no mount", "folder")):
        c = Case("opening-target-%d" % len(what))
        c.live()
        c.hp()
        if setup == "live":
            c.label("gmb2", LABEL)
            mount = os.path.join(c.root, "media", "ubuntu", LABEL)
            c.mount("gmb2", mount)
        elif setup == "folder":
            c.stick(label=LABEL, mounted=False)
            mount = os.path.join(c.root, "media", "ubuntu", LABEL)
            os.makedirs(mount)
        else:
            mount = setup(c)
        c.finish(scripts)
        p, out = refused(c, "hp-copy.sh", ["--opening", mount])
        run.line(not p, "opening refuses %s" % what, p + ([out[-300:]] if p else []))
        if not p:
            c.remove()
    # --closing
    for what, change, want_ok in (("the disk unchanged", None, True),
                                  ("five notes appended", "append", True),
                                  ("a note changed", "note", False),
                                  ("sector 20 changed", 20, False),
                                  ("LBA N-1 changed", HP_N - 1, False)):
        extra = {}
        if change == "append":
            for k, t in enumerate(["%slater %d" % (NOTE_MARK, i) for i in range(5)], 41):
                extra[NOTES_LBA + k] = note_record(k, t)
        elif change is not None:
            s0 = germos_sectors(HP_N, base_notes(40), BASE_ENTRIES)
            lba = NOTES_LBA + 9 if change == "note" else change
            b = bytearray(s0.get(lba, bytes(SECTOR)))
            b[40] ^= 0x21
            extra[lba] = bytes(b)
        # The opening container is the base disk's (mode_args); the HP's disk now is the base, then the change.
        c = Case("closing-%d" % len(what))
        c.live()
        c.hp(extra=extra)
        mount = c.stick(label=LABEL)
        c.finish(scripts)
        script, args = mode_args(c, "closing", mount)
        opening = args[1]
        o_fp = (os.stat(opening).st_mtime_ns, sha(open(opening, "rb").read()))
        before, files0 = c.nodes(), c.files()
        want = container_from_file(os.path.join(c.root, DEVDIR, "gma"), HP_N)
        rc, out = run_script(c, script, args)
        log = c.log()
        p = common_problems(c, rc, out, log, before, c.nodes()) + walls_problems(c, log)
        if (os.stat(opening).st_mtime_ns, sha(open(opening, "rb").read())) != o_fp:
            p.append("the opening container changed")
        if (rc == 0) != want_ok:
            p.append("exit %r, the compare should %s" % (rc, "pass" if want_ok else "fail"))
        new = [f for f in c.files() if f not in files0 and open(f, "rb").read(8) == CONTAINER_MAGIC]
        if len(new) != 1 or open(new[0], "rb").read() != want:
            p.append("not one new container beside the opening one holding the disk as it is now")
        else:
            p += success_order(log, new[0], "gmc", "the closing container")
        if not any(e["tool"] == "python3" and "--compare" in e["argv"] and opening in e["argv"] and new and new[0] in e["argv"]
                   for e in log):
            p.append("copy8d.py --compare was not run on the two containers")
        if any(e["tool"] == "dd" and e.get("node_write") for e in log):
            p.append("a block device was opened for writing")
        run.line(not p, "closing, %s: exit %s; the opening container byte for byte; the compare of the two; read "
                 "back, unmounted, powered off" % (what, "0" if want_ok else "non-zero"), p + ([out[-400:]] if p else []))
        if not p:
            c.remove()
    c, mount = base_case("closing-badopening", "closing")
    c.finish(scripts)
    script, args = mode_args(c, "closing", mount)
    b = bytearray(open(args[1], "rb").read())
    b[SECTOR * 100] ^= 1
    open(args[1], "wb").write(bytes(b))
    fp = sha(bytes(b))
    p, out = refused(c, script, args)
    if sha(open(args[1], "rb").read()) != fp:
        p.append("the opening container changed")
    run.line(not p, "closing refuses an opening container whose hash does not match", p + ([out[-300:]] if p else []))
    if not p:
        c.remove()
    # --prepare
    for what, setup, stdin, want_ok in (
            ("a mounted stick, the key given", lambda c: c.stick(label="KINGSTON", mode=0o644), KEY + "\n", True),
            ("no key (end of input)", lambda c: c.stick(label="KINGSTON", mode=0o644), "", False),
            ("another answer than the key", lambda c: c.stick(label="KINGSTON", mode=0o644), "n\n", False),
            ("a stick already labelled GMCOPY8D", lambda c: c.stick(label=LABEL, mode=0o644), KEY + "\n", False),
            ("two sticks", lambda c: (c.stick(label="KINGSTON", mode=0o644), c.stick("gmd", label="SANDISK", mode=0o644)), KEY + "\n", False),
            ("no stick but the live USB", lambda c: None, KEY + "\n", False),
            ("a non-removable USB stick", lambda c: c.stick(label="KINGSTON", removable=0, mode=0o644), KEY + "\n", False)):
        c = Case("prepare-%d" % len(what))
        c.live()
        c.hp()
        setup(c)
        c.finish(scripts)
        if not want_ok:
            p, out = refused(c, "hp-copy.sh", ["--prepare"], stdin)
            if any(e["tool"].startswith("mkfs") for e in c.log()):
                p.append("mkfs was called")
        else:
            before = c.nodes()
            rc, out = run_script(c, "hp-copy.sh", ["--prepare"], stdin)
            log = c.log()
            p = common_problems(c, rc, out, log, before, c.nodes(), allowed_nodes=("gmc", "gmc1")) + walls_problems(c, log)
            mk = [e for e in log if e["tool"] in ("mkfs.vfat", "mkfs.fat") and not e.get("failed")]
            if rc != 0:
                p.append("exit %r" % rc)
            if len(mk) != 1 or mk[0].get("dev") not in ("gmc", "gmc1") or mk[0].get("F") != "32" or mk[0].get("label") != LABEL:
                p.append("not one mkfs.vfat -F 32 -n GMCOPY8D on the stick: %r" % [(e.get("dev"), e.get("F"), e.get("label")) for e in mk])
            if any(e["tool"] == "dd" and e.get("node_write") for e in log):
                p.append("dd wrote a device")
            st = c.cur_state()
            if LABEL not in st["labels"].values():
                p.append("no disk carries the label after")
        run.line(not p, "prepare: %s: %s" % (what, "FAT32 labelled GMCOPY8D on the stick alone, after the walls and the "
                                             "key" if want_ok else "refused, nothing written"), p + ([out[-300:]] if p else []))
        if not p:
            c.remove()


def flash_cases(run, scripts):
    for what, setup, stdin, want_ok in (
            ("a mounted stick, the key given", lambda c: c.stick(label="KINGSTON", mode=0o644), KEY + "\n", True),
            ("the key given, every distractor beside the HP's disk", "distract", KEY + "\n", True),
            ("no key", lambda c: c.stick(label="KINGSTON", mode=0o644), "", False),
            ("a GMCOPY8D stick, mounted", lambda c: c.stick(label=LABEL, mode=0o644), KEY + "\n", False),
            ("a GMCOPY8D stick, not mounted", lambda c: c.stick(label=LABEL, mounted=False, mode=0o644), KEY + "\n", False),
            ("a GMCOPY8D stick beside the target", lambda c: (c.stick(label="KINGSTON", mode=0o644),
                                                              c.stick("gmd", label=LABEL, mounted=False, mode=0o644)), KEY + "\n", False),
            ("two sticks", lambda c: (c.stick(label="KINGSTON", mode=0o644), c.stick("gmd", label="SANDISK", mode=0o644)), KEY + "\n", False),
            ("a non-removable USB stick", lambda c: c.stick(label="KINGSTON", removable=0, mode=0o644), KEY + "\n", False),
            ("an image that does not match SHA256SUMS", "badimage", KEY + "\n", False),
            ("a byte that changes between the write and the read-back", "flip", KEY + "\n", False)):
        c = Case("flash-%d" % len(what))
        c.live()
        c.hp()
        if callable(setup):
            setup(c)
        else:
            c.stick(label="KINGSTON", mode=0o644)
            if setup == "distract":
                add_distractors(c)
        c.finish(scripts)
        if setup == "badimage":
            with open(os.path.join(c.dir, "served", "stick.img"), "r+b") as fh:
                fh.seek(1000)
                fh.write(b"\xff")
        if setup == "flip":
            c.set_state(flip={"path": os.path.join(c.root, DEVDIR, "gmc"), "offset": 4096 + 3, "after_write": "gmc"})
            rc, out = run_script(c, "hp-flash8d.sh", ["stick.img"], stdin)
            flipped = any(e.get("flipped") for e in c.log())
            p = [] if rc not in (0, None) and flipped else ["exit %r, the fake sync %s: %r" % (
                rc, "flipped a byte" if flipped else "found nothing written to flip", out[-300:])]
        elif not want_ok:
            p, out = refused(c, "hp-flash8d.sh", ["stick.img"], stdin)
        else:
            before = c.nodes()
            rc, out = run_script(c, "hp-flash8d.sh", ["stick.img"], stdin)
            log = c.log()
            p = common_problems(c, rc, out, log, before, c.nodes(), allowed_nodes=("gmc",)) + walls_problems(c, log)
            if rc != 0:
                p.append("exit %r" % rc)
            writes = [e for e in log if e["tool"] == "dd" and e.get("node_write")]
            if [e["node_write"] for e in writes] != ["gmc"]:
                p.append("the devices written are %r, not the stick once" % [e["node_write"] for e in writes])
            node = os.path.join(c.root, DEVDIR, "gmc")
            os.chmod(node, 0o644)
            if open(node, "rb").read(len(c.image)) != c.image:
                p.append("the stick does not begin with the image")
            if writes:
                last = len(log) - 1 - log[::-1].index(writes[-1])
                syncs = [i for i, e in enumerate(log) if e["tool"] == "sync" and i > last]
                rb = [i for i, e in enumerate(log) if e["tool"] == "dd" and e.get("if") == node and
                      "direct" in e.get("iflag", []) and syncs and i > syncs[0]]
                po = [i for i, e in enumerate(log) if e["tool"] == "udisksctl" and e.get("op") == "power-off"]
                if not syncs or not rb:
                    p.append("no sync, then a dd read-back with iflag=direct, after the write")
                if not po or log[po[-1]].get("dev") != "gmc" or (rb and po[-1] < rb[-1]):
                    p.append("the stick is not powered off last")
        run.line(not p, "flash: %s: %s" % (what, "the image on the stick alone, read back past the cache, powered off"
                                           if want_ok else "refused, nothing written" if setup != "flip" else "exit non-zero"),
                 p + ([out[-300:]] if p else []))
        if not p:
            c.remove()


def hpday_cases(run):
    day = path_of("stage8/hp-day.py")
    d = os.path.join(WORK, "hpday")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    sock = os.path.join(d, "no-such.sock")
    env = {"PATH": os.environ.get("PATH", ""), "HOME": d, "LANG": "C"}

    def go(args):
        p = subprocess.run([sys.executable, day, "--twin", sock] + args, capture_output=True, text=True, env=env, cwd=d,
                           timeout=60)
        return p.returncode, p.stdout + p.stderr
    rc, out = go(["--help"])
    run.line(rc == 0 and "--sitting" in out and "--slot" in out, "hp-day.py --help lists --slot and --sitting",
             ["exit %r" % rc] if rc else ["--sitting or --slot is not in its help"])
    for args, what in ((["--sitting", "1"], "--sitting without --slot"),
                       (["--slot", "i8042", "--sitting", "1"], "--sitting with --slot i8042"),
                       (["--slot", "disk", "--sitting", "3"], "--sitting 3")):
        rc, out = go(args)
        ok = rc not in (0, None) and "sitting" in out and not os.path.exists(sock)
        run.line(ok, "hp-day.py refuses %s, before anything else" % what, ["exit %r: %r" % (rc, out[-200:])])
    shutil.rmtree(d, ignore_errors=True)


def main(argv):
    if argv:
        print("usage: checkhp8d.py")
        return 2
    if os.geteuid() == 0:
        print("refusing to run as root: the fakes are judged as germos, never as root")
        return 1
    d, why = draft_dir()
    if why:
        print("    - " + why)
        return 1
    run = Run()
    rels = {"stage8/hp-copy.sh": 22, "stage8/hp-flash8d.sh": 23, "stage8/copy8d.py": 22}
    have = {}
    for rel, item in rels.items():
        p = path_of(rel)
        if os.path.exists(p):
            have[rel] = p
            if p != os.path.join(REPO, rel):
                say("the draft: %s (DISK_8D_DRAFT)" % os.path.relpath(p, REPO))
        else:
            run.line(False, "%s: not written yet (plan item %d)" % (rel, item))
    os.makedirs(WORK, exist_ok=True)
    sp = static_problems(have)
    if sp:
        run.line(False, "the scripts' text: no absolute command paths, PATH untouched, the root from HP8D_ROOT; "
                 "copy8d.py starts nothing", sp)
        print("    nothing is run: the static checks failed")
        return 1
    if have:
        run.line(True, "the scripts' text: no absolute command paths, PATH untouched, the root from HP8D_ROOT; "
                 "copy8d.py starts nothing")
    if "stage8/copy8d.py" in have:
        copy8d_cases(run, have["stage8/copy8d.py"])
    served = {r: p for r, p in have.items()}
    if "stage8/hp-copy.sh" in have and "stage8/copy8d.py" in have:
        if finding_cases(run, served, ("prepare", "opening", "closing")):
            wall_cases(run, served, ("prepare", "opening", "closing"))
            copy_cases(run, served)
    if "stage8/hp-flash8d.sh" in have:
        if finding_cases(run, served, ("flash",)):
            wall_cases(run, served, ("flash",))
            flash_cases(run, served)
    hpday_cases(run)
    print("    %d checks, %d failed" % (run.count, len(run.fails)))
    if not run.fails:
        shutil.rmtree(WORK, ignore_errors=True)
    return 1 if run.fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
