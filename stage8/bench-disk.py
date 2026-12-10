#!/usr/bin/env python3
"""stage8/bench-disk.py - ring 8d's disk bench, the host's half (stage8/plan-8d.md, item 9).

Reads plans/parts/disk.md cold, cuts the old driver verbatim out of
stage8/loader.asm, builds stage8/bench-disk.asm around it, the candidate and
the plan's test load, builds the TCG plugin stage8/bench-disk.c into the work
folder, and boots the bench once on each of the plan's two scratch disks
under -icount at -smp 1. The ESP sits on virtio-blk, off AHCI; the scratch
disk is alone on the ICH9 AHCI. It does every piece of arithmetic: the
differential (every code, every read, the final scratch image), the work per
command net of the null harness, and the plan's verdict (the owner's word M2:
work, worst work and size are judged; the wait is recorded, never judged).

Frozen at ring 8d's freeze, beside the plan it reads: a bent bench is a bent
verdict. Standard library only, and gcc, glib's pkg-config flags, nasm,
mtools and QEMU.

    python3 stage8/bench-disk.py --candidate PART.bin [--plan plans/parts/disk.md]

Exit 0 when the verdict is "beats", 1 for "the generic stays" (a failed
differential or the measures), 2 when the bench itself failed and there is
no verdict.

The test load is a plan value. read_plan() gives plan["loads"], one entry a
disk, each {"n", "port", "cmds", "sha256", "pinned"}; with_loads(plan, ...)
gives the same plan with other commands on each disk (the witness's held-out
load), and run_bench() runs whatever plan["loads"] holds. The file's name has
a hyphen: a caller imports it with importlib, from this path.

The order of the judgement, on each disk:
  1. the boot ran whole (exit 99, every block, every command, the plugin's
     ABAR the bench's own, the disk's sector count the plan's);
  2. the null harness cost the same on every call, and the old driver's work
     repeated exactly in each of its four blocks: else no verdict;
  3. the old driver's codes and reads are the plan's model's: else no
     verdict;
  4. the candidate's codes and reads in each of its four blocks are the old
     driver's, and after the boot the scratch image is exactly the model's
     final state: else the differential failed, and the generic stays;
  5. the candidate's work repeated exactly in each of its blocks: else no
     verdict;
  6. the measures, by the plan's verdict rule.
The twin's size runs first; the HP's runs only if the twin's differential
held. The verdict is the plan's verdict_both over the two boots.
"""

import argparse
import hashlib
import json
import os
import re
import statistics
import struct
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
BENCH_ASM = os.path.join(HERE, "bench-disk.asm")
PLUGIN_C = os.path.join(HERE, "bench-disk.c")
LOADER = os.path.join(HERE, "loader.asm")
SEED_ASM = os.path.join(HERE, "stage8.asm")
PLAN = os.path.join(REPO, "plans", "parts", "disk.md")
OVMF = "/usr/share/ovmf/OVMF.fd"
ESP_BYTES = 48 << 20                 # FAT32 needs at least about 33 MB for OVMF to see it
SECTOR = 512
IMAGE_BASE = 0x400000
BLOCKS = "NGCGCGCGCN"                 # disk.md, "Measures"
PART_HEADER = 96
# disk.md, "Test load": the twin's size on AHCI port 1, the HP's on port 0.
DISKS = (("twin", 131072, 1), ("hp", 488397168, 0))
PLACEHOLDER = "pending: the HP's own request at sitting 1"
IDENT_RE = re.compile(r"cpu [0-9a-f]{8} pci [0-9a-f]{4}:[0-9a-f]{4}:[0-9a-f]{2}")


class NoVerdict(RuntimeError):
    """The bench itself failed: there is no verdict."""


# ------------------------------------------------------------- the plan ----

def section(text, name):
    m = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % re.escape(name), text, re.S | re.M)
    if not m:
        raise ValueError("the plan has no section %r" % name)
    return m.group(1)


def python_block(body, name):
    m = re.search(r"^```python\n(.*?)^```", body, re.S | re.M)
    if not m:
        raise ValueError("the plan's %s has no Python block" % name)
    return m.group(1)


def fields(body, name, want):
    out = {}
    for line in body.splitlines():
        m = re.fullmatch(r"- ([a-z ]+): (\d+)", line.strip())
        if m:
            out[m.group(1)] = int(m.group(2))
    missing = [w for w in want if w not in out]
    if missing:
        raise ValueError("the plan's %s lacks %s" % (name, ", ".join(missing)))
    return out


def identity_of(text):
    """disk.md's rule: the first line of Identity that is wholly one backticked
    span is an identity or exactly the placeholder; anything else is refused.
    Returns (identity or None, placeholder?)."""
    for line in section(text, "Identity").splitlines():
        m = re.fullmatch(r"`([^`]*)`", line.strip())
        if m:
            if IDENT_RE.fullmatch(m.group(1)):
                return m.group(1), False
            if m.group(1) == PLACEHOLDER:
                return None, True
            raise ValueError("the plan's Identity line is neither an identity nor the placeholder: %r" % m.group(1))
    raise ValueError("the plan's Identity holds no identity line")


def check_cmds(cmds, where):
    for i, c in enumerate(cmds):
        if not (isinstance(c, tuple) and len(c) == 3):
            raise ValueError("%s: command %d is not (op, lba, data)" % (where, i))
        op, lba, data = c
        if op not in (0, 1, 2) or not isinstance(lba, int) or not 0 <= lba < 1 << 64:
            raise ValueError("%s: command %d has op %r, lba %r" % (where, i, op, lba))
        if (op == 1) != (data is not None) or (op == 1 and len(data) != SECTOR):
            raise ValueError("%s: command %d's data is not a write's 512 bytes" % (where, i))
        if op == 2 and lba != 0:
            raise ValueError("%s: command %d is a flush with an lba" % (where, i))
    if not cmds:
        raise ValueError("%s: no commands" % where)


def read_plan(path=PLAN):
    """The plan parsed cold: every value the bench uses, and the test load run
    on each disk and checked against its pinned SHA-256."""
    text = open(path, encoding="utf-8").read()
    identity, placeholder = identity_of(text)
    body = section(text, "Test load")
    scope = {}
    exec(compile(python_block(body, "Test load"), path + ":Test load", "exec"), scope)
    for name in ("sector", "load", "model", "load_bytes"):
        if not callable(scope.get(name)):
            raise ValueError("the plan's test load defines no %s" % name)
    pins = dict(re.findall(r"`n` = (\d+): `([0-9a-f]{64})`", body))
    loads = {}
    for name, n, port in DISKS:
        if str(n) not in pins:
            raise ValueError("the plan's Test load pins no SHA-256 for n = %d" % n)
        cmds = scope["load"](n)
        check_cmds(cmds, "the plan's load(%d)" % n)
        sha = hashlib.sha256(scope["load_bytes"](cmds)).hexdigest()
        if sha != pins[str(n)]:
            raise ValueError("the load for n = %d does not hash to its pinned SHA-256" % n)
        loads[name] = {"n": n, "port": port, "cmds": cmds, "sha256": sha, "pinned": pins[str(n)]}
    margins = fields(section(text, "Margins"), "Margins", ("primary", "worst", "size"))
    threshold = fields(section(text, "Threshold"), "Threshold",
                       ("boots", "sweeps", "reads", "disagreements", "probation"))
    cand = fields(section(text, "Candidates"), "Candidates", ("at most", "calls"))
    vscope = {}
    exec(compile(python_block(section(text, "Verdict rule"), "Verdict rule"), path + ":Verdict", "exec"), vscope)
    for name in ("verdict", "verdict_both"):
        if not callable(vscope.get(name)):
            raise ValueError("the plan's Verdict rule defines no %s" % name)
    return {"path": path, "text": text, "identity": identity, "placeholder": placeholder, "scope": scope,
            "loads": loads, "label": "the plan's test load", "margins": margins, "threshold": threshold,
            "candidates": cand["at most"], "calls": cand["calls"], "verdict": vscope["verdict"],
            "verdict_both": vscope["verdict_both"]}


def with_loads(plan, cmds_by_disk, label):
    """The same plan with other commands on each disk, e.g. the witness's
    held-out load: cmds_by_disk maps "twin" and "hp" to [(op, lba, data)]."""
    loads = {}
    for name, n, port in DISKS:
        cmds = list(cmds_by_disk[name])
        check_cmds(cmds, "%s on %s" % (label, name))
        loads[name] = {"n": n, "port": port, "cmds": cmds, "pinned": None,
                       "sha256": hashlib.sha256(plan["scope"]["load_bytes"](cmds)).hexdigest()}
    return dict(plan, loads=loads, label=label)


# ------------------------------------------------------------ the build ----

def cut_old_driver(loader=LOADER, seed_asm=SEED_ASM):
    """The old driver, verbatim: loader.asm from ahci_port_base's comment to
    the line before disk_select's, and pit_wait; its constants from
    stage8.asm. Returns (olddriver.inc, consts.inc, the lines cut)."""
    lines = open(loader, encoding="utf-8").read().split("\n")
    start = next(i for i, s in enumerate(lines) if s.startswith("; ahci_port_base - "))
    end = next(i for i in range(start, len(lines)) if lines[i].startswith("; disk_select - "))
    pw = lines.index("pit_wait:")
    pw_end = next(i for i in range(pw, len(lines)) if lines[i] == "        ret")
    body = lines[start:end] + [""] + lines[pw:pw_end + 1]
    span = (start + 1, end, pw + 1, pw_end + 1)
    text = "; cut verbatim from stage8/loader.asm by stage8/bench-disk.py: lines %d-%d and %d-%d\n" % span
    text += "\n".join(body) + "\n"
    want = re.compile(r"%define (AHCI_CLASS|HBA_|GHC_|PX_|PXCMD_|PXIS_|TFD_|SIG_|FIS_|ATA_|CT_PRDT|AHCI_|CAP_SSS|"
                      r"VQ_POLL_TRIES|VBLK_T_|OBS_DISK_|PIT_200US)")
    consts = [s.rstrip("\n") for s in open(seed_asm, encoding="utf-8") if want.match(s)]
    return text, "; copied from stage8/stage8.asm by stage8/bench-disk.py\n" + "\n".join(consts) + "\n", span


def build_plugin(workdir):
    so = os.path.join(workdir, "bench-disk.so")
    cflags = subprocess.run(["pkg-config", "--cflags", "glib-2.0"], capture_output=True, text=True,
                            check=True).stdout.split()
    r = subprocess.run(["gcc", "-shared", "-fPIC", "-O2", "-Wall", "-Werror"] + cflags + [PLUGIN_C, "-o", so],
                       capture_output=True, text=True)
    if r.returncode:
        raise NoVerdict("gcc failed on the plugin: " + r.stderr.strip()[-600:])
    return so


def pack_load(cmds, path):
    datas = [d for op, _, d in cmds if op == 1]
    head = 16 + 16 * len(cmds)
    data_off = (head + 4095) // 4096 * 4096
    out = bytearray(struct.pack("<III4x", len(cmds), len(datas), data_off))
    k = 0
    for op, lba, data in cmds:
        idx = 0
        if op == 1:
            idx, k = k, k + 1
        out += struct.pack("<IIQ", op, idx, lba)
    out += bytes(data_off - len(out))
    for d in datas:
        out += d
    with open(path, "wb") as fh:
        fh.write(bytes(out))


def build(workdir, candidate, cmds, port):
    """The bench's EFI on its ESP image, and the old driver's cut size."""
    drv, consts, span = cut_old_driver()
    for name, data in (("olddriver.inc", drv), ("consts.inc", consts)):
        with open(os.path.join(workdir, name), "w", encoding="utf-8") as fh:
            fh.write(data)
    cand = os.path.join(workdir, "candidate.bin")
    with open(cand, "wb") as fh:
        fh.write(candidate)
    load = os.path.join(workdir, "load.dat")
    pack_load(cmds, load)
    efi = os.path.join(workdir, "BOOTX64.EFI")
    r = subprocess.run(["nasm", "-f", "bin", "-I", workdir + "/", "-DPORT=%d" % port, '-DCANDIDATE="%s"' % cand,
                        '-DLOAD="%s"' % load, BENCH_ASM, "-o", efi], capture_output=True, text=True)
    if r.returncode:
        raise NoVerdict("nasm failed on the bench: " + r.stderr.strip()[-600:])
    data = open(efi, "rb").read()
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    image_size = struct.unpack_from("<I", data, pe + 24 + 56)[0]
    esp = os.path.join(workdir, "esp.img")
    with open(esp, "wb") as fh:
        fh.truncate(ESP_BYTES)
    for cmd in (["mformat", "-i", esp, "-F", "-v", "ESP", "::"],
                ["mmd", "-i", esp, "::/EFI", "::/EFI/BOOT"],
                ["mcopy", "-i", esp, efi, "::/EFI/BOOT/BOOTX64.EFI"]):
        subprocess.run(cmd, check=True, capture_output=True)
    return esp, image_size, span


# ------------------------------------------------------------ the disks ----

def numbered(lba):
    """disk.md's sector(lba), packed fast; checked against the plan's own."""
    return struct.pack("<64Q", *((((lba << 8) | i) & ((1 << 64) - 1)) for i in range(64)))


def touched(cmds, n):
    """Every sector a command names, and each one's two neighbours, on the disk."""
    s = set()
    for op, lba, _ in cmds:
        if op != 2:
            for x in (lba - 1, lba, lba + 1):
                if 0 <= x < n:
                    s.add(x)
    return s


def make_disk(path, n, cmds, sparse):
    """The scratch disk: every sector its own number, or, sparse, every sector
    the load names and its neighbours, the rest a hole. Made by truncate and
    seek-writes only; never copied."""
    if os.path.exists(path):
        os.remove(path)
    with open(path, "wb") as fh:
        if sparse:
            fh.truncate(n * SECTOR)
            for lba in sorted(touched(cmds, n)):
                fh.seek(lba * SECTOR)
                fh.write(numbered(lba))
        else:
            for base in range(0, n, 2048):
                fh.write(b"".join(numbered(x) for x in range(base, min(n, base + 2048))))
    st = os.stat(path)
    return {"bytes": st.st_size, "allocated": st.st_blocks * 512}


def check_disk(path, n, cmds, final, sparse):
    """The image after the boot against the model's final state. Returns
    (the differing LBAs, at most 16, in order; the sectors checked)."""
    st = os.stat(path)
    if st.st_size != n * SECTOR:
        raise NoVerdict("the scratch disk's size changed: %d bytes" % st.st_size)
    bad, checked = [], 0
    if not sparse:
        with open(path, "rb") as fh:
            for lba in range(n):
                got = fh.read(SECTOR)
                checked += 1
                if got != final.get(lba, numbered(lba)):
                    bad.append(lba)
                    if len(bad) >= 16:
                        break
        return bad, checked
    want = touched(cmds, n)
    seen = set()
    fd = os.open(path, os.O_RDONLY)
    try:
        pos = 0
        while pos < st.st_size:
            try:
                d = os.lseek(fd, pos, os.SEEK_DATA)
            except OSError:
                break
            h = os.lseek(fd, d, os.SEEK_HOLE)
            for lba in range(d // SECTOR, (h + SECTOR - 1) // SECTOR):
                got = os.pread(fd, SECTOR, lba * SECTOR)
                checked += 1
                if lba in want:
                    seen.add(lba)
                    expect = final.get(lba, numbered(lba))
                else:
                    expect = final.get(lba, bytes(SECTOR))
                if got != expect:
                    bad.append(lba)
            pos = h
    finally:
        os.close(fd)
    # A hole reads as zeros: a sector the model wants that never got data.
    for lba in sorted(want - seen):
        if final.get(lba, numbered(lba)) != bytes(SECTOR):
            bad.append(lba)
    for lba in sorted(set(final) - seen - want):
        if final[lba] != bytes(SECTOR):
            bad.append(lba)
    return sorted(set(bad))[:16], checked


# ------------------------------------------------------------- the boot ----

def qemu_argv(esp, img, port, serial, plugin, plog, hi, limit):
    return ["timeout", "-k", "5", str(limit), "qemu-system-x86_64", "-machine", "q35", "-cpu", "IvyBridge",
            "-m", "256M", "-smp", "1", "-icount", "shift=0,sleep=off", "-bios", OVMF,
            "-drive", "if=none,id=esp,format=raw,file=" + esp, "-device", "virtio-blk-pci,drive=esp,bootindex=0",
            "-drive", "if=none,id=d0,format=raw,file=" + img, "-device", "ide-hd,drive=d0,bus=ide.%d" % port,
            "-device", "isa-debug-exit,iobase=0xf4,iosize=1", "-display", "none", "-vga", "none", "-net", "none",
            "-serial", "file:" + serial,
            "-plugin", "%s,out=%s,lo=%x,hi=%x,port=%d" % (plugin, plog, IMAGE_BASE, hi, port)]


def time_limit(cmds):
    """Seconds for one boot: generous for the load's size, never endless."""
    return 120 + len(cmds) // 20


def parse_serial(path):
    data = open(path, "rb").read().decode("latin-1").replace("\r", "")
    at = data.rfind("bench: disk base ")
    if at < 0:
        raise NoVerdict("the bench printed no banner")
    lines = data[at:].split("\n")
    info = {"base": int(lines[0].split()[-1], 16), "blocks": [], "done": False, "part_lines": []}
    cur = None
    for line in lines[1:]:
        f = line.split()
        if not f:
            continue
        if f[0] == "ahci" and len(f) == 3:
            info["bdf"], info["abar"] = int(f[1], 16), int(f[2], 16)
        elif f[0] in ("port", "sectors", "generic", "load") and len(f) == 2:
            info[f[0]] = int(f[1], 16)
        elif f[0] == "B" and len(f) == 3:
            cur = {"tag": f[2], "codes": [], "reads": []}
            info["blocks"].append(cur)
        elif f[0] == "r" and cur is not None and len(f) in (2, 3):
            cur["codes"].append(int(f[1], 16))
            cur["reads"].append(bytes.fromhex(f[2]) if len(f) == 3 else None)
        elif f[0] == "pool" and cur is not None and len(f) == 2:
            cur["pool"] = int(f[1], 16)
        elif line == "bench: done":
            info["done"] = True
            break
        elif line.startswith("bench: fail"):
            info["fail"] = line
        elif line.startswith("part: "):
            info["part_lines"].append(line)
    return info


def parse_plugin(path):
    out = {"blocks": [], "abar": None, "done": False}
    cur = None
    for line in open(path, encoding="ascii"):
        f = line.split()
        if not f:
            continue
        if f[0] == "abar":
            out["abar"] = int(f[1], 16)
        elif f[0] == "B":
            cur = {"tag": f[1], "cmds": []}
            out["blocks"].append(cur)
        elif f[0] == "c" and cur is not None:
            v = [int(x) for x in f[1:]]
            cur["cmds"].append(dict(zip(("work", "wait", "issues", "clears", "ci_loads", "tfd_loads", "bsy",
                                         "foreign", "flags"), v)))
        elif f[0] == "done":
            out["done"] = True
    return out


def first_difference(codes, reads, want_codes, want_reads):
    """The first command whose code, or a good read's bytes, differs."""
    for i, (c, w) in enumerate(zip(codes, want_codes)):
        if c != w:
            return {"index": i, "what": "code", "want": w, "got": c}
        if w == 0 and want_reads[i] is not None and reads[i] != want_reads[i]:
            return {"index": i, "what": "read", "want": want_reads[i].hex(), "got": None if reads[i] is None
                    else reads[i].hex()}
    return None


def run_disk(candidate, plan, name, workdir):
    """One boot on one disk. Returns the measured dict; raises NoVerdict when
    the bench itself failed."""
    entry = plan["loads"][name]
    n, port, cmds = entry["n"], entry["port"], entry["cmds"]
    scope = plan["scope"]
    for lba in (0, 1, 2048, n - 1, 0xFFFFFFFF):
        if numbered(lba) != scope["sector"](lba):
            raise NoVerdict("the plan's sector() is not the bench's numbering at LBA %d" % lba)
    want_codes, want_reads, final = scope["model"](n, cmds)
    os.makedirs(workdir, exist_ok=True)
    t0 = time.time()
    esp, image_size, span = build(workdir, candidate, cmds, port)
    plugin = build_plugin(workdir)
    sparse = name == "hp"
    img = os.path.join(workdir, "scratch-%s.img" % name)
    made = make_disk(img, n, cmds, sparse)
    serial, plog = os.path.join(workdir, "serial-%s.log" % name), os.path.join(workdir, "plugin-%s.log" % name)
    for f in (serial, plog):
        if os.path.exists(f):
            os.remove(f)
    hi = IMAGE_BASE + ((image_size + 0xFFF) & ~0xFFF)
    limit = time_limit(cmds)
    try:
        p = subprocess.run(qemu_argv(esp, img, port, serial, plugin, plog, hi, limit), capture_output=True)
        if p.returncode != 99:              # isa-debug-exit: (0x31 << 1) | 1
            raise NoVerdict("the bench did not exit cleanly on the %s disk: QEMU exit %d (a hang or a fault in "
                            "a driver, or the %d s limit)" % (name, p.returncode, limit))
        ser = parse_serial(serial)
        plg = parse_plugin(plog)
        bad, checked = check_disk(img, n, cmds, final, sparse)
        after = os.stat(img).st_blocks * 512
    finally:
        os.remove(img)
    wall = time.time() - t0
    if not ser["done"] or not plg["done"]:
        raise NoVerdict("the %s boot did not finish" % name)
    if not IMAGE_BASE <= ser["base"] < hi:
        raise NoVerdict("the bench ran at %#x, outside the counted range" % ser["base"])
    if plg["abar"] is None or plg["abar"] != ser.get("abar"):
        raise NoVerdict("the plugin's ABAR %r is not the bench's %r" % (plg["abar"], ser.get("abar")))
    if ser.get("port") != port or ser.get("sectors") != n or ser.get("load") != len(cmds):
        raise NoVerdict("the %s boot saw port %r, %r sectors and %r commands, not %d, %d and %d"
                        % (name, ser.get("port"), ser.get("sectors"), ser.get("load"), port, n, len(cmds)))
    tags = "".join(b["tag"] for b in ser["blocks"])
    if tags != BLOCKS or "".join(b["tag"] for b in plg["blocks"]) != BLOCKS:
        raise NoVerdict("the %s boot's blocks were %s, not %s" % (name, tags, BLOCKS))
    for sb, pb in zip(ser["blocks"], plg["blocks"]):
        if len(sb["codes"]) != len(cmds) or len(pb["cmds"]) != len(cmds):
            raise NoVerdict("block %s on the %s disk is not whole" % (sb["tag"], name))
        sb["cmds"] = pb["cmds"]
    by = {t: [b for b in ser["blocks"] if b["tag"] == t] for t in "NGC"}
    # 2. The null harness and the old driver repeat exactly.
    null = {c["work"] + c["wait"] for b in by["N"] for c in b["cmds"]}
    if len(null) != 1:
        raise NoVerdict("the null harness's cost varied on the %s disk: %s" % (name, sorted(null)[:4]))
    base = null.pop()
    work = {t: [[c["work"] for c in b["cmds"]] for b in by[t]] for t in "GC"}
    if any(w != work["G"][0] for w in work["G"]):
        raise NoVerdict("the old driver's blocks gave different work on the %s disk: the bench is not exact" % name)
    # 3. The old driver is the plan's model.
    for k, b in enumerate(by["G"]):
        d = first_difference(b["codes"], b["reads"], want_codes, want_reads)
        if d:
            raise NoVerdict("the old driver's block %d on the %s disk differs from the plan's model at command %d "
                            "(%s)" % (k + 1, name, d["index"], d["what"]))
    # 4. The differential: codes, reads, then the final image.
    diff = None
    for k, b in enumerate(by["C"]):
        d = first_difference(b["codes"], b["reads"], want_codes, want_reads)
        if d and (diff is None or d["index"] < diff["index"]):
            diff = dict(d, block=k + 1)
    if diff is None and bad:
        diff = {"index": len(cmds), "what": "image", "lba": bad[0], "lbas": bad}
    if diff is not None:
        diff = dict(diff, disk=name, n=n, commands=len(cmds))
    m = {"disk": name, "n": n, "port": port, "commands": len(cmds), "load_sha256": entry["sha256"],
         "null": base, "wall": round(wall, 1), "limit": limit, "differential": diff,
         "generic_bytes": ser["generic"], "generic_size": PART_HEADER + ser["generic"],
         "part_size": len(candidate), "cut": span, "image": {"made": made, "allocated_after": after,
                                                               "sectors_checked": checked},
         "pool": {t: sorted({b.get("pool") for b in by[t]}) for t in "GC"},
         "part_lines": ser["part_lines"], "foreign_io": sum(c["foreign"] for b in by["C"] for c in b["cmds"])}
    gw = [w - base for w in work["G"][0]]
    gwait = [c["wait"] for b in by["G"] for c in b["cmds"]]
    m["generic_work"] = gw
    m["generic_wait"] = {"median": statistics.median_low(gwait), "worst": max(gwait)}
    m["bsy"] = sum(c["bsy"] for t in "GC" for b in by[t] for c in b["cmds"])
    if diff is not None:
        return m
    # 5. The candidate repeats exactly.
    if any(w != work["C"][0] for w in work["C"]):
        i = next(i for i in range(len(cmds)) if len({w[i] for w in work["C"]}) > 1)
        raise NoVerdict("the candidate's blocks gave different work on the %s disk, first at command %d: "
                        "the bench is not exact" % (name, i))
    cwait = [c["wait"] for b in by["C"] for c in b["cmds"]]
    m["part_work"] = [w - base for w in work["C"][0]]
    m["part_wait"] = {"median": statistics.median_low(cwait), "worst": max(cwait)}
    m["part_issues"] = sorted({c["issues"] for c in by["C"][0]["cmds"]})
    return m


def run_bench(candidate, plan, workdir=None):
    """Both disks, the twin's size first. Returns {"disks": [measured, ...]};
    raises NoVerdict when the bench itself failed."""
    own = workdir is None
    tmp = tempfile.TemporaryDirectory(dir=os.path.join(HERE, "out")) if own else None
    workdir = tmp.name if own else workdir
    try:
        out = []
        for name, _, _ in DISKS:
            m = run_disk(candidate, plan, name, os.path.join(workdir, name))
            out.append(m)
            if m["differential"] is not None:
                break
        sizes = {m["generic_size"] for m in out}
        if len(sizes) != 1:
            raise NoVerdict("the generic's size differed between boots: %s" % sorted(sizes))
        return {"disks": out, "label": plan["label"]}
    finally:
        if own:
            tmp.cleanup()


# ----------------------------------------------------------- the verdict ---

def differential(m):
    """The first difference, on the first disk that has one, or None."""
    for d in m["disks"]:
        if d["differential"] is not None:
            return d["differential"]
    return None


def measures(work, size):
    return {"median": statistics.median_low(work), "worst": max(work), "size": size}


def judge(m, plan):
    """The plan's verdict over both boots (verdict_both), with every number."""
    boots = []
    for d in m["disks"]:
        boots.append((d["disk"], measures(d["generic_work"], d["generic_size"]),
                      measures(d["part_work"], d["part_size"])))
    word, lines = plan["verdict_both"](boots, plan["margins"])
    return {"boots": [{"disk": b[0], "generic": b[1], "part": b[2]} for b in boots], "verdict": word, "lines": lines}


def describe(diff):
    if diff["what"] == "image":
        return ("the %s disk's final image differs from the plan's model at LBA %d (%d sector(s) shown: %s)"
                % (diff["disk"], diff["lba"], len(diff["lbas"]), " ".join(str(x) for x in diff["lbas"])))
    if diff["what"] == "code":
        return ("the %s disk, command %d (block %d): the old driver answered %d, the part %d"
                % (diff["disk"], diff["index"], diff["block"], diff["want"], diff["got"]))
    return "the %s disk, command %d (block %d): the read's bytes differ" % (diff["disk"], diff["index"], diff["block"])


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plan", default=PLAN)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--workdir", default=None, help="keep the builds and logs here (under an out/ folder)")
    ap.add_argument("--json", default=None, help="write the numbers to this file")
    args = ap.parse_args(argv)
    try:
        plan = read_plan(args.plan)
    except (ValueError, KeyError, OSError) as exc:
        print("bench: the plan: %s" % exc)
        return 2
    candidate = open(args.candidate, "rb").read()
    print("bench: plan %s, identity %s" % (os.path.relpath(plan["path"], REPO),
                                           plan["identity"] or "none yet (the placeholder)"))
    try:
        m = run_bench(candidate, plan, args.workdir)
    except NoVerdict as exc:
        print("bench: no verdict: %s" % exc)
        return 2
    out = {"label": m["label"], "disks": []}
    for d in m["disks"]:
        print("bench: %s disk, %d sectors on port %d, %d commands, load sha256 %s; null harness %d instructions; "
              "generic %d bytes; %.1f s" % (d["disk"], d["n"], d["port"], d["commands"], d["load_sha256"], d["null"],
                                            d["generic_size"], d["wall"]))
        rec = {k: v for k, v in d.items() if k not in ("generic_work", "part_work")}
        out["disks"].append(rec)
        if d["differential"] is None:
            print("wait (recorded, not judged): %s disk: generic median %d worst %d; part median %d worst %d"
                  % (d["disk"], d["generic_wait"]["median"], d["generic_wait"]["worst"],
                     d["part_wait"]["median"], d["part_wait"]["worst"]))
    diff = differential(m)
    out["differential"] = diff
    if diff:
        print("differential: %s" % describe(diff))
        print("verdict: the generic stays (the differential failed)")
        out["verdict"] = "the generic stays"
        code = 1
    else:
        print("differential: every code, every read and both final images identical")
        res = judge(m, plan)
        for line in res["lines"]:
            print(line)
        print("verdict: %s" % res["verdict"])
        out.update(res)
        code = 0 if res["verdict"] == "beats" else 1
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
