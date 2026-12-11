#!/usr/bin/env python3
"""stage8/rehearse8d.py - a disk part's rehearsal in the twin (stage8/plan-8d.md, item 10).

The spec's gates 1 and 3 (stage8/spec.md) for a part of the disk slot, in a
twin of the machine as it is: the seed on its stick, its own boots on its own
disk, and with --with-live the keyboard part dd052b56e8cee593 live (the
grow's rehearsal; the witness's runs without it, plan-8d.md deviation 17).
It runs on both ports (spec-8d.md:152): the twin's 64 MB disk on AHCI port 1,
then a disk of the HP's 488,397,168 sectors on port 0, a sparse file made by
truncate and seek-writes alone, never copied by a tool that fills holes.

On each port, every boot named r-<step><port>:
    r-blank    the seed formats the blank disk; three notes typed;
    r-fetch    (--with-live) "! molt i8042": dd052b56 served by molt.py's mock
               with a small threshold, as stage8/rehearse8b.py serves a part;
    r-take     (--with-live) shadow to that threshold, "! molt take i8042";
    r-sweep    the disk part in shadow (stage8/rehearse8d.asm, mode 1): the
               handover, the sweep of both partitions in turns, the time
               limit, the boot's real reads by both drivers, the
               fingerprints; the disk must be byte for byte unchanged;
    r-turns    the disk part live (mode 2): reads, four notes appended by the
               part and read back at once by the old driver, the old
               driver's flushes, health() after every turn, the
               fingerprints; the disk must differ from before by exactly
               those four records;
    r-seed     the seed boots on what the part left: it reads every note the
               part wrote, a note is typed (through dd052b56 with
               --with-live, to the health mark), and no ERR:, exception or
               recovery; the notebook, both partition tables and the
               stick's tables intact.
The old driver, cut verbatim from stage8/loader.asm by stage8/bench-disk.py's
cut_old_driver, is the referee in every part turn. Until a seed loads a disk
part itself (ring 8d item 17), the part's turns are the rehearsal EFI's, on
the seed's own disk, between the seed's own boots.

Everything is judged here, and the twin's boots by the frozen helpers of
rings 7c and 8a, imported at their seams. Mock only: this file spends no
token. Nothing outside the workdir is written.

    python3 stage8/rehearse8d.py PART.bin [--workdir DIR] [--stick STICK]
                                 [--with-live] [--live-part FILE] [--ports 1,0]

Prints one "rehearsal: boot <name>, <s> s, ok|<problems>" line for each boot
(broker/witness.py's BOOT_RE), and a last line "rehearsal: PASS <s> s" or
"rehearsal: FAIL <why>". Exit 0 on PASS, 1 on FAIL.
"""

import argparse
import hashlib
import importlib.util
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "broker"))
import checkmolt as cm  # noqa: E402  - ring 8a's frozen checker: the twin, the human
import parts  # noqa: E402
checkmetal = cm.checkmetal
checknotes = cm.checknotes

SLOT = "disk"
SLOTS_8D = ["i8042", "disk"]               # the ring 8d section's slot table, in order
ASM = os.path.join(HERE, "rehearse8d.asm")
BENCH_PY = os.path.join(HERE, "bench-disk.py")
MOLT_PY = os.path.join(REPO, "broker", "molt.py")
LIVE_SLOT = "i8042"
LIVE_PART = os.path.join(REPO, "history", "2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin")
LIVE_SHA16 = "dd052b56e8cee593"
LIVE_THRESHOLD = (1, 60, 60)                # the rehearsal's own: one boot, a little of each
SECTOR = 512
N_TWIN = checkmetal.metal.DISK_BYTES_7 // SECTOR      # 131,072
N_HP = 488397168                           # the HP's S7 line (B7)
DISKS = {1: ("twin", N_TWIN), 0: ("hp", N_HP)}         # spec-8d.md:152: the twin's on port 1, the HP's on port 0
NOTES_FIRST, HOME_FIRST, PART_SECTORS = 2048, 34816, 32768
HOME_SECTORS = 9                           # the home's header and its table
KEYS = (0, 1, NOTES_FIRST, HOME_FIRST)
SEED_NOTES = ["a note before the disk part", "the twin keeps what it is given", "three lines on a blank disk"]
PART_NOTES = 4
AFTER_NOTE = "a note typed after the disk part wrote"
SWEEP_T_S = 180                            # a sweep is about 15 s in a quiet twin (item 3); a hang meets this
TURNS_T_S = 120
SEED_T_S = 600
ESP_BYTES = 48 << 20
EXIT_DONE = 99                             # isa-debug-exit 0x31


def say(line):
    print(line, flush=True)


def load_bench():
    spec = importlib.util.spec_from_file_location("bench_disk", BENCH_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def door(part):
    """The part's header by stage8/PARTS.md's rule, with the ring 8d section's
    slot table, for the disk slot. Returns its fields; ValueError(why)."""
    g = parts.check_part.__globals__
    saved = g["SLOTS"]
    g["SLOTS"] = SLOTS_8D
    try:
        return parts.check_part(part, SLOT)
    finally:
        g["SLOTS"] = saved


# --------------------------------------------------------------- the disk --

def make_disk(path, n):
    """A blank disk of n sectors: truncate alone, never written by the host."""
    if os.path.exists(path):
        os.remove(path)
    with open(path, "wb") as fh:
        fh.truncate(n * SECTOR)


def extents(path):
    """The file's data extents as [(start, end)] in bytes (SEEK_DATA/SEEK_HOLE)."""
    out = []
    fd = os.open(path, os.O_RDONLY)
    try:
        size = os.fstat(fd).st_size
        pos = 0
        while pos < size:
            try:
                d = os.lseek(fd, pos, os.SEEK_DATA)
            except OSError:
                break
            h = os.lseek(fd, d, os.SEEK_HOLE)
            out.append((d, h))
            pos = h
    finally:
        os.close(fd)
    return out


def sparse_duplicate(src, dst):
    """A full-size duplicate as a sparse file: truncated to the source's
    size, then only its data extents written. Never a copy that fills holes."""
    if os.path.exists(dst):
        os.remove(dst)
    size = os.stat(src).st_size
    fi = os.open(src, os.O_RDONLY)
    fo = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        os.ftruncate(fo, size)
        for d, h in extents(src):
            pos = d
            while pos < h:
                chunk = os.pread(fi, min(1 << 20, h - pos), pos)
                os.pwrite(fo, chunk, pos)
                pos += len(chunk)
    finally:
        os.close(fi)
        os.close(fo)
    return allocated(dst)


def allocated(path):
    return os.stat(path).st_blocks * 512


def differing(a, b):
    """{lba: b's 512 bytes} for every sector where two same-sized sparse files differ."""
    if os.stat(a).st_size != os.stat(b).st_size:
        raise ValueError("the two files differ in size")
    spans = sorted(extents(a) + extents(b))
    out = {}
    fa, fb = os.open(a, os.O_RDONLY), os.open(b, os.O_RDONLY)
    try:
        done = 0
        for d, h in spans:
            d = max(d, done)
            if d >= h:
                continue
            pos = d // SECTOR * SECTOR
            while pos < h:
                n = min(1 << 20, h - pos)
                x, y = os.pread(fa, n, pos), os.pread(fb, n, pos)
                if x != y:
                    for k in range(0, len(y), SECTOR):
                        if x[k:k + SECTOR] != y[k:k + SECTOR]:
                            out[(pos + k) // SECTOR] = y[k:k + SECTOR]
                pos += n
            done = max(done, h)
    finally:
        os.close(fa)
        os.close(fb)
    return out


def read_sectors(path, first, n):
    with open(path, "rb") as fh:
        fh.seek(first * SECTOR)
        return fh.read(n * SECTOR)


def notes_of(path):
    return checknotes.parse_notebook(read_sectors(path, NOTES_FIRST, PART_SECTORS))


def gpt_problems(path, n):
    """Both GPT headers by DISK.md's rule, read by seek: the signature, MyLBA,
    the header's CRC, and the same entry array CRC."""
    problems, crcs = [], []
    for name, lba, alt in (("primary", 1, n - 1), ("backup", n - 1, 1)):
        h = read_sectors(path, lba, 1)
        size, crc = struct.unpack_from("<II", h, 12)
        my, other = struct.unpack_from("<QQ", h, 24)
        z = bytearray(h[:size]) if 92 <= size <= SECTOR else bytearray(92)
        z[16:20] = bytes(4)
        if h[:8] != b"EFI PART" or my != lba or other != alt or zlib.crc32(bytes(z)) != crc:
            problems.append("the %s GPT header at LBA %d is not intact" % (name, lba))
        crcs.append(struct.unpack_from("<I", h, 88)[0])
    if not problems and crcs[0] != crcs[1]:
        problems.append("the two GPT headers name different entry arrays")
    return problems


# ---------------------------------------------------------- the seed's boots

def point_seams(workdir, stick):
    cm.OUT = workdir
    cm.MOLT_OUT = workdir
    cm.STICK = stick
    cm.MOLT_GERMLINE = os.path.join(workdir, "germline")
    cm.MOLT_TWIN = os.path.join(workdir, "twin")
    cm.point_molt_seams()


TWIN_ARGV = cm.boot_argv                   # the frozen helper's command, before any port is set


def on_port(port):
    """The twin's command with its one SATA disk on AHCI port `port`."""
    def argv(smp, disk, stick_copy, serial_path, t):
        a = TWIN_ARGV(smp, disk, stick_copy, serial_path, t)
        i = a.index("ide-hd,drive=d0,bus=ide.1")
        a[i] = "ide-hd,drive=d0,bus=ide.%d" % port
        return a
    return argv


def serve_argv(part_path, record):
    """The live part in a frame through broker/molt.py's mock path, as rehearse8b.py serves."""
    return [sys.executable, MOLT_PY, "--mock", "--part-file", part_path,
            "--part-threshold", ",".join(str(x) for x in LIVE_THRESHOLD), "--port", str(checkmetal.BROKER_PORT),
            "--record", record, "--germline", cm.MOLT_GERMLINE, "--image", cm.ESP, "--workdir", cm.MOLT_TWIN,
            "--rehearsal-port", str(checkmetal.REHEARSAL_PORT), "--plans", cm.PLANS_DIR]


# ---------------------------------------------------------- the part's turns

def pack_script(cmds, free_idx, fps):
    """rehearse8d.asm's script: the header, the commands, the fingerprint
    sectors, then the writes' data. cmds is [(op, lba, data or None)]."""
    datas = [d for op, _, d in cmds if op == 1]
    fp_off = 64 + 16 * len(cmds)
    data_off = (fp_off + 8 * len(fps) + 4095) // 4096 * 4096
    out = bytearray(struct.pack("<IIIIII", len(cmds), len(datas), data_off, free_idx, len(fps), fp_off))
    out += bytes(64 - len(out))
    k = 0
    for op, lba, data in cmds:
        idx = 0
        if op == 1:
            idx, k = k, k + 1
        out += struct.pack("<IIQ", op, idx, lba)
    for lba in fps:
        out += struct.pack("<Q", lba)
    out += bytes(data_off - len(out))
    for d in datas:
        out += d
    return bytes(out)


def build_efi(workdir, tag, mode, port, part_path, script):
    bench = load_bench()
    drv, consts, span = bench.cut_old_driver()
    for name, data in (("olddriver.inc", drv), ("consts.inc", consts)):
        with open(os.path.join(workdir, name), "w", encoding="utf-8") as fh:
            fh.write(data)
    spath = os.path.join(workdir, "script.%s.dat" % tag)
    with open(spath, "wb") as fh:
        fh.write(script)
    efi = os.path.join(workdir, "rehearse.%s.efi" % tag)
    r = subprocess.run(["nasm", "-f", "bin", "-I", workdir + "/", "-DPORT=%d" % port, "-DMODE=%d" % mode,
                        '-DPART="%s"' % part_path, '-DSCRIPT="%s"' % spath, ASM, "-o", efi],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("nasm failed on the rehearsal EFI: " + r.stderr.strip()[-600:])
    esp = os.path.join(workdir, "esp.%s.img" % tag)
    with open(esp, "wb") as fh:
        fh.truncate(ESP_BYTES)
    for c in (["mformat", "-i", esp, "-F", "-v", "ESP", "::"], ["mmd", "-i", esp, "::/EFI", "::/EFI/BOOT"],
              ["mcopy", "-i", esp, efi, "::/EFI/BOOT/BOOTX64.EFI"]):
        subprocess.run(c, check=True, capture_output=True)
    os.remove(efi)
    return esp, span


def efi_argv(esp, disk, port, serial, limit):
    return ["timeout", "-k", "5", str(limit), "qemu-system-x86_64", "-machine", "q35"] + list(checkmetal.CPU) + [
        "-m", "256M", "-smp", "1", "-bios", checkmetal.OVMF,
        "-drive", "if=none,id=esp,format=raw,file=" + esp, "-device", "virtio-blk-pci,drive=esp,bootindex=0",
        "-drive", "if=none,id=d0,format=raw,file=" + disk, "-device", "ide-hd,drive=d0,bus=ide.%d" % port,
        "-device", "isa-debug-exit,iobase=0xf4,iosize=1", "-display", "none", "-vga", "none", "-net", "none",
        "-serial", "file:" + serial]


def parse_efi(text):
    out = {"chunks": [], "ops": [], "findings": [], "parts": []}
    for line in text.split("\n"):
        f = line.split()
        if not f:
            continue
        if f[0] == "port" and len(f) == 4:
            out["port"], out["sectors"] = int(f[1], 16), int(f[3], 16)
        elif f[0] == "handover" and len(f) == 4:
            out["handover"] = tuple(int(x, 16) for x in f[1:])
        elif f[0] == "c" and len(f) == 2:
            out["chunks"].append(int(f[1], 16))
        elif f[0] == "sweep:" and len(f) == 4:
            out["sweep"] = tuple(int(x, 16) for x in f[1:])
        elif f[0] == "reads" and len(f) == 2:
            out["reads"] = int(f[1], 16)
        elif f[0] == "fingerprints" and len(f) == 2:
            out["fingerprints"] = int(f[1], 16)
        elif f[0] == "o" and len(f) == 6:
            out["ops"].append(tuple(int(x, 16) for x in f[1:]))
        elif f[0] == "finding" and len(f) == 3:
            out["findings"].append((f[1], int(f[2], 16)))
        elif f[0] == "x" and len(f) == 3:
            out["exception"] = (int(f[1], 16), int(f[2], 16))
        elif line.startswith("rehearse: done "):
            out["done"] = int(f[2], 16)
        elif line.startswith("rehearse: fail "):
            out["fail"] = line
        elif line.startswith("part: "):
            out["parts"].append(line)
    return out


# ------------------------------------------------------------ the rehearsal

class Rehearsal:
    def __init__(self, part_path, workdir, stick, with_live, live_part, say_):
        self.part_path = os.path.abspath(part_path)
        self.part = open(part_path, "rb").read()
        self.sha16 = parts.sha16(hashlib.sha256(self.part).hexdigest())
        self.workdir = workdir
        self.stick = stick
        self.with_live = with_live
        self.live_part = live_part
        self.say = say_
        self.problems = []

    def verdict(self, tag, t, problems):
        self.problems += ["%s: %s" % (tag, p) for p in problems]
        self.say("rehearsal: boot %s, %.1f s, %s" % (tag, time.time() - t, "ok" if not problems else "; ".join(problems)))
        return not problems

    # -- the seed's own boots (live.py's shape: no whole-image read, the disk may be 250 GB)
    def seed_boot(self, port, disk, tag, steps, serve=False):
        problems = []
        if not cm.ports_free():
            return None, ["a port is held before the boot"]
        mock = relay = None
        record = os.path.join(self.workdir, "broker.%s.jsonl" % tag)
        if serve:
            cm.molt_argv = lambda fate, rec, hold_s=None: serve_argv(self.live_part, rec)
            relay, err = checkmetal.start_relay(os.path.join(self.workdir, "relay.%s.jsonl" % tag))
            if err is None:
                mock, err = cm.start_molt("file", record)
            if err:
                cm.checkglass.stop_mock(mock)
                cm.checkglass.stop_mock(relay)
                return None, [err]
        copy = checkmetal.fresh_stick(os.path.join(self.workdir, "stick.%s.img" % tag))
        cm.boot_argv = on_port(port)
        saved_t = cm.BOOT_T_S
        cm.BOOT_T_S = SEED_T_S
        try:
            human = cm.Human8a(parts)
            capture, reads, err = human.run(cm.FATES_SMP, disk, copy, steps,
                                            os.path.join(self.workdir, "serial.%s.txt" % tag), tag)
        finally:
            cm.BOOT_T_S = saved_t
            cm.boot_argv = TWIN_ARGV
            cm.checkglass.stop_mock(mock)
            cm.checkglass.stop_mock(relay)
        if err:
            problems.append(err[len(tag) + 2:] if err.startswith(tag + ": ") else err)
        problems += [p.replace(tag + ": ", "", 1) for p in checkmetal.check_stick_tables_unchanged(copy, tag, self.stick)]
        os.remove(copy)
        if not cm.ports_free():
            problems.append("a port is still held after the boot")
        bad = re.findall(rb"(?:ERR|exception)[^\r\n]*|S8: recovery[^\r\n]*", capture)
        if bad:
            problems.append("the guest said %r" % bad[0].decode("latin-1"))
        return capture, problems

    def blank(self, port, disk, n, tag):
        t = time.time()
        make_disk(disk, n)
        steps = [("ready", "ready")] + [("keys", s + "\n") for s in SEED_NOTES] + [("sleep", cm.WORD_S)]
        cap, problems = self.seed_boot(port, disk, tag, steps)
        if cap is not None and not problems:
            want = rb"S7: disk port %d %d notes %d home %d\r\n" % (port, n, NOTES_FIRST, HOME_FIRST)
            if not re.search(want, cap):
                problems.append("no %r line" % want.decode().strip())
            if b"S7: notebook formatted" not in cap:
                problems.append("the seed did not format the blank disk")
            elif notes_of(disk) != SEED_NOTES:
                problems.append("the notes typed are not on the disk: %r" % notes_of(disk))
        return self.verdict(tag, t, problems)

    def fetch(self, port, disk, tag):
        t = time.time()
        steps = [("ready", "ready"), ("keys", "! molt %s\n" % LIVE_SLOT),
                 ("await", rb"molt: %s shadow %s " % (LIVE_SLOT.encode(), LIVE_SHA16.encode()), cm.ANSWER_S,
                  "installed", None), ("sleep", cm.WORD_S)]
        _, problems = self.seed_boot(port, disk, tag, steps, serve=True)
        return self.verdict(tag, t, problems)

    def take(self, port, disk, tag):
        t = time.time()
        _, K, M = LIVE_THRESHOLD
        notes, _ = cm.typed_notes(K, 0, parts)
        steps = [("ready", "ready")] + [("keys", s + "\n") for s in notes] + [
            ("wiggle", M + (M % 2)), ("sleep", 1.0), ("keys", "! molt take %s\n" % LIVE_SLOT),
            ("await", rb"molt: %s live %s" % (LIVE_SLOT.encode(), LIVE_SHA16.encode()), cm.ANSWER_S, "taken", None),
            ("sleep", cm.WORD_S)]
        _, problems = self.seed_boot(port, disk, tag, steps)
        return self.verdict(tag, t, problems)

    # -- the part's turns
    def efi_boot(self, port, disk, n, tag, mode, cmds, free_idx, fps, limit):
        esp, span = build_efi(self.workdir, tag, mode, port, self.part_path, pack_script(cmds, free_idx, fps))
        serial = os.path.join(self.workdir, "serial.%s.txt" % tag)
        if os.path.exists(serial):
            os.remove(serial)
        p = subprocess.run(efi_argv(esp, disk, port, serial, limit), capture_output=True)
        os.remove(esp)
        text = open(serial, "rb").read().decode("latin-1").replace("\r", "") if os.path.exists(serial) else ""
        at = text.rfind("rehearse: region ")
        info = parse_efi(text[at:] if at >= 0 else "")
        problems = []
        if p.returncode != EXIT_DONE:
            if "exception" in info:
                vec, off = info["exception"]
                problems.append("exception %d %s" % (vec, "in the part at +0x%x" % off if off < 0x10000
                                                     else "outside the part"))
            elif "fail" in info:
                problems.append("the old driver could not serve the rehearsal (%s)" % info["fail"])
            elif p.returncode == 124:
                last = ("after chunk %d's turn began" % info["chunks"][-1]) if info["chunks"] else (
                    "after %d live commands" % len(info["ops"]) if mode == 2 else "before the sweep")
                problems.append("the part never returned: no end within %d s, %s (a hang)" % (limit, last))
            else:
                problems.append("QEMU exited %d" % p.returncode)
            return info, problems
        if (info.get("port"), info.get("sectors")) != (port, n):
            problems.append("the EFI saw port %r and %r sectors, not %d and %d" % (info.get("port"), info.get("sectors"),
                                                                                  port, n))
        for what, lba in info["findings"]:
            problems.append("finding %s at LBA %d" % (what, lba))
        if info.get("done") != len(info["findings"]):
            problems.append("the EFI's end line does not match its findings")
        if info.get("handover") != (len(KEYS), len(fps), free_idx):
            problems.append("the handover was %r, not %r" % (info.get("handover"), (len(KEYS), len(fps), free_idx)))
        if len(info["parts"]) > 8:
            problems.append("the part wrote %d serial lines, more than 8" % len(info["parts"]))
        return info, problems

    def sweep(self, port, disk, n, tag, snap):
        t = time.time()
        before = notes_of(disk)
        count = len(before)
        fps = list(range(NOTES_FIRST, NOTES_FIRST + 1 + count)) + list(range(HOME_FIRST, HOME_FIRST + HOME_SECTORS))
        reads = [0, 1, 2, 33] + fps + [n - 33, n - 1]
        cmds = [(0, lba, None) for lba in reads]
        alloc = sparse_duplicate(disk, snap)
        self.say("rehearsal: %s: the disk as it stands, %d notes, duplicated sparse (%d bytes allocated of %d)"
                 % (tag, count, alloc, os.stat(snap).st_size))
        info, problems = self.efi_boot(port, disk, n, tag, 1, cmds, count + 1, fps, SWEEP_T_S)
        if not problems:
            chunks, old_ms, part_ms = info.get("sweep", (None, 0, 0))
            if chunks != 1024:
                problems.append("the sweep compared %r chunks, not 1024" % chunks)
            if info.get("reads") != len(cmds):
                problems.append("%r of the %d real reads agreed" % (info.get("reads"), len(cmds)))
            if info.get("fingerprints") != len(fps):
                problems.append("%r fingerprints checked, not %d" % (info.get("fingerprints"), len(fps)))
            self.say("rehearsal: %s: sweep %d chunks, the old driver %d ms, the part %d ms; %d real reads; "
                     "%d fingerprints" % (tag, chunks or 0, old_ms, part_ms, info.get("reads", 0), len(fps)))
        changed = differing(snap, disk)
        if changed:
            problems.append("the disk changed in shadow, at LBA %s" % " ".join(str(x) for x in sorted(changed)[:8]))
        return self.verdict(tag, t, problems), count

    def turns(self, port, disk, n, tag, snap, count):
        t = time.time()
        fps = list(range(NOTES_FIRST, NOTES_FIRST + 1 + count)) + list(range(HOME_FIRST, HOME_FIRST + HOME_SECTORS))
        texts = ["the disk part wrote this, note %d of %d, port %d" % (k + 1, PART_NOTES, port) for k in range(PART_NOTES)]
        records = {NOTES_FIRST + count + 1 + k: checknotes.expected_record(count + 1 + k, s) for k, s in enumerate(texts)}
        cmds = [(0, NOTES_FIRST, None), (0, NOTES_FIRST + count, None), (0, HOME_FIRST, None), (0, HOME_FIRST + 1, None)]
        for k, (lba, rec) in enumerate(sorted(records.items())):
            cmds += [(1, lba, rec), (0, lba, None)]
            if k % 2 == 1:
                cmds.append((2, 0, None))
        cmds += [(0, HOME_FIRST + 1, None), (0, NOTES_FIRST, None), (2, 0, None)]
        info, problems = self.efi_boot(port, disk, n, tag, 2, cmds, count + 1, fps, TURNS_T_S)
        if not problems:
            if len(info["ops"]) != len(cmds):
                problems.append("%d of %d live commands ran" % (len(info["ops"]), len(cmds)))
            bad = [o for o in info["ops"] if o[1] != 2 and (o[3] != 0 or o[4] != 0)]
            if bad:
                problems.append("command %d answered %d, health %d" % (bad[0][0], bad[0][3], bad[0][4]))
            if info.get("fingerprints") != len(fps) + PART_NOTES:
                problems.append("%r fingerprints checked, not %d" % (info.get("fingerprints"), len(fps) + PART_NOTES))
            self.say("rehearsal: %s: %d live commands: %d reads, %d writes read back, %d flushes on the old driver's "
                     "turn; health 0 after every turn" % (tag, len(cmds), sum(1 for c in cmds if c[0] == 0),
                                                          len(records), sum(1 for c in cmds if c[0] == 2)))
        changed = differing(snap, disk)
        if set(changed) != set(records) or any(changed[k] != records[k] for k in records if k in changed):
            extra = sorted(set(changed) - set(records))
            missing = sorted(k for k in records if changed.get(k) != records[k])
            problems.append("the disk's changes are not exactly the part's four notes: unasked at LBA %s, wrong or "
                            "missing at LBA %s" % (extra[:8] or "none", missing[:8] or "none"))
        os.remove(snap)
        return self.verdict(tag, t, problems), count + PART_NOTES, texts

    def seed_again(self, port, disk, n, tag, before, part_texts):
        t = time.time()
        steps = [("ready", "ready"), ("keys", AFTER_NOTE + "\n"), ("sleep", cm.WORD_S)]
        if self.with_live:
            steps.append(("await", rb"S8: healthy \d+\r\n", parts.HEALTH_S + cm.HEALTH_SLACK_S, "healthy", "ready"))
        cap, problems = self.seed_boot(port, disk, tag, steps)
        if cap is not None and not problems:
            m = re.search(rb"S7: notebook (\d+) notes", cap)
            if not m or int(m.group(1)) != len(before) + PART_NOTES:
                problems.append("the seed read %s notes, not %d" % (m.group(1).decode() if m else "no", len(before) + PART_NOTES))
            if self.with_live and not re.search(rb"S8: part %s live %s\r\n" % (LIVE_SLOT.encode(), LIVE_SHA16.encode()), cap):
                problems.append("the seed did not load %s live" % LIVE_SHA16)
            got = notes_of(disk)
            if got[:len(before)] != before:
                problems.append("a note from before the part changed")
            elif got[len(before):len(before) + PART_NOTES] != part_texts:
                problems.append("the notes the part wrote do not read back: %r" % got[len(before):len(before) + PART_NOTES])
            elif AFTER_NOTE not in got[len(before) + PART_NOTES:]:
                problems.append("the note typed after the part is not on the disk")
            problems += gpt_problems(disk, n)
        return self.verdict(tag, t, problems)

    def run_port(self, port):
        name, n = DISKS[port]
        disk = os.path.join(self.workdir, "disk.%s.img" % name)
        snap = os.path.join(self.workdir, "disk.%s.before.img" % name)
        self.say("rehearsal: port %d, the %s's disk, %d sectors, sparse" % (port, name, n))
        try:
            if not self.blank(port, disk, n, "r-blank%d" % port):
                return False
            if self.with_live:
                if not self.fetch(port, disk, "r-fetch%d" % port) or not self.take(port, disk, "r-take%d" % port):
                    return False
            ok, count = self.sweep(port, disk, n, "r-sweep%d" % port, snap)
            if not ok:
                return False
            before = notes_of(disk)
            ok, _, texts = self.turns(port, disk, n, "r-turns%d" % port, snap, count)
            if not ok:
                return False
            return self.seed_again(port, disk, n, "r-seed%d" % port, before, texts)
        finally:
            for f in (snap, disk):
                if os.path.exists(f):
                    if f == disk:
                        self.say("rehearsal: port %d: the disk held %d bytes allocated of %d; removed"
                                 % (port, allocated(f), os.stat(f).st_size))
                    os.remove(f)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("part")
    ap.add_argument("--workdir", default=os.path.join(HERE, "out", "rehearse8d"))
    ap.add_argument("--stick", default=os.path.join(HERE, "out", "stick.img"))
    ap.add_argument("--with-live", action="store_true", help="dd052b56e8cee593 live first (the grow's rehearsal)")
    ap.add_argument("--live-part", default=LIVE_PART)
    ap.add_argument("--ports", default="1,0", help="the AHCI ports, in order (default: 1, the twin's, then 0, the HP's)")
    args = ap.parse_args(argv)
    ports = [int(p) for p in args.ports.split(",")]
    if not ports or any(p not in DISKS for p in ports):
        print("rehearsal: FAIL --ports names a port other than 0 and 1", flush=True)
        return 1
    workdir = os.path.abspath(args.workdir)
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir)
    stick = os.path.abspath(args.stick)
    point_seams(workdir, stick)
    t0 = time.time()
    r = Rehearsal(args.part, workdir, stick, args.with_live, os.path.abspath(args.live_part), say)
    try:
        f = door(r.part)
    except ValueError as exc:
        print("rehearsal: FAIL the door: %s" % exc, flush=True)
        return 1
    say("rehearsal: the part %s, %s, %d bytes; the stick %s%s" % (
        f["name"], r.sha16, len(r.part), os.path.relpath(stick, REPO),
        "; with %s live" % LIVE_SHA16 if args.with_live else ""))
    if args.with_live:
        live = open(r.live_part, "rb").read()
        try:
            parts.check_part(live, LIVE_SLOT)
        except ValueError as exc:
            print("rehearsal: FAIL the live part: %s" % exc, flush=True)
            return 1
        if parts.sha16(hashlib.sha256(live).hexdigest()) != LIVE_SHA16:
            print("rehearsal: FAIL the live part is not %s" % LIVE_SHA16, flush=True)
            return 1
    if not cm.ports_free():
        print("rehearsal: FAIL a port the twin needs is held (9997, 9998 or 9999)", flush=True)
        return 1
    ok = all(r.run_port(p) for p in ports)
    if ok and not r.problems:
        print("rehearsal: PASS %.1f s" % (time.time() - t0), flush=True)
        return 0
    print("rehearsal: FAIL %s" % "; ".join(r.problems or ["the rehearsal stopped"]), flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
