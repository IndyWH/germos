#!/usr/bin/env python3
"""stage9/checkday.py - ring 9a item 2's proof: the day's tools (stage9/spec-9a.md, "The plan", item 2).

    python3 stage9/checkday.py [entry | replay | ubuntu | all]        (all by default)

entry   stage9/bootentry.py against a pretend efibootmgr that keeps its own list (stage9/pretend_efibootmgr.py):
        no USB entry, several, ours there already, an order the firmware changes back, a refusal to create, an entry
        the firmware drops, an order naming an entry that does not exist, not UEFI; the list after each judged
        exactly, and no entry ever deleted.
replay  stage9/boot-day.py on a terminal against a stand-in HP over a unix socket (stage9/standin9a.py): the good
        road, the same again (n at the question: the HP stays on), the --remove road, --remove on an installed disk
        with an old note changed and with a copy that is not whole (the old tables by exact bytes, every store sector
        as it was), the check after the install finding the disk in use once (Y at the question) and twice, a lost
        line in install and the second start after it, a STOPPED from bootdisk.py (and --remove on that disk), a
        wrong sum, a computer that is not the HP. The disk is a sparse file of the HP's size.
ubuntu  stage9/rehearse9a.py: the real Ubuntu 26.04.1 in QEMU on a disk made by seed 4, with the real efibootmgr
        (its own file, run beside the other two).

Also: the sums file stage9/HP-9a-SHA256SUMS against the repo's two tools and the image mkesp.py makes.
One "check: <name>: ok" or "check: <name>: FAIL - <why>" line each; the last line is "checkday: PASS (<n>
checks)" or "checkday: FAIL (<n> of <m>)". Exit 0 on PASS. Everything is written under stage9/out/checkday/;
image files only. Ports: 9998 (the replay's files) and 9997 to 9999 free; the ubuntu part serves on 8088 on
127.0.0.1 only, inside its own cage.
"""

import contextlib
import functools
import hashlib
import http.server
import io
import json
import os
import pty
import re
import select
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out", "checkday")
for sub in ("stage9", "stage8", "stage7", "stage6", "stage3", "broker"):
    sys.path.insert(0, os.path.join(REPO, sub))
import bootentry  # noqa: E402  - under test
import bootdisk  # noqa: E402
import mkesp  # noqa: E402
import checkboot  # noqa: E402  - old_disk, digest, tables_here
import rehearse8d  # noqa: E402  - sparse_duplicate

N_HP = 488397168
SECTOR = 512
HEAD = 67584
FILES_PORT = 9998
OURS = "HD(3,GPT,4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17,0x11000,0x20000)/File(\\EFI\\BOOT\\BOOTX64.EFI)"

results = []
lock = threading.Lock()


def say(line):
    with lock:
        print(line, flush=True)


def result(name, problems):
    with lock:
        results.append(not problems)
        print("check: %s: %s" % (name, "ok" if not problems else "FAIL - " + "; ".join(str(p) for p in problems[:4])),
              flush=True)
    return not problems


def last(lines):
    return lines[-1] if lines else "(no output)"


# ------------------------------------------------------------- entry ----

ENTRIES = {
    "0000": ["UiApp", "FvVol(7cb8bdc9-f8eb-4f34-aaea-3ee4af6516a1)/FvFile(462caa21-7614-4503-836e-8ab6f4662331)"],
    "0001": ["UEFI QEMU HARDDISK QM00001", "PciRoot(0x0)/Pci(0x1f,0x2)/Sata(0,65535,0)"],
    "0002": ["UEFI PXEv4 (MAC:525400123456)", "PciRoot(0x0)/Pci(0x2,0x0)/MAC(525400123456,1)/IPv4(0.0.0.0,0,DHCP,"
             "0.0.0.0,0.0.0.0,0.0.0.0)"],
    "0003": ["UEFI QEMU USB HARDDRIVE 1-0000:00:1d.0-1", "PciRoot(0x0)/Pci(0x1d,0x0)/USB(0,0)"],
    "0004": ["USB Hard Drive", "VenHw(99e275e7-75a0-4b37-a2e6-c5385e6c00cb)"],        # known by its name only
}


def entry_part():
    work = os.path.join(OUT, "entry")
    if os.path.exists(work):
        shutil.rmtree(work)
    os.makedirs(work)
    wrapper = os.path.join(work, "efibootmgr")
    with open(wrapper, "w") as fh:
        fh.write("#!/bin/sh\nexec %s -B %s \"$@\"\n" % (sys.executable, os.path.join(HERE, "pretend_efibootmgr.py")))
    os.chmod(wrapper, 0o755)
    uefi = os.path.join(work, "root-uefi")
    os.makedirs(os.path.join(uefi, "sys", "firmware", "efi"))
    bios = os.path.join(work, "root-bios")
    os.makedirs(os.path.join(bios, "sys", "firmware"))
    mine = ["GermOS", OURS]
    other = ["GermOS", OURS.replace("4a1d9c52", "0badf00d")]

    def ent(*nums, **extra):
        e = {n: list(ENTRIES[n]) for n in nums}
        e.update(extra)
        return e
    # name, the list before, what the firmware does, exit, the order after, the entries added, words of the last line
    cases = [
        ("no USB entry: before the first network entry", ["0001", "0002", "0000"], ent("0000", "0001", "0002"), {},
         0, ["0001", "0003", "0002", "0000"], {"0003": mine}, ["PASSED"]),
        ("no USB and no network entry: at the end", ["0001", "0000"], ent("0000", "0001"), {},
         0, ["0001", "0000", "0002"], {"0002": mine}, ["PASSED"]),
        ("several USB entries, one known by its name only: right after the last", ["0003", "0001", "0004", "0002", "0000"],
         ent("0000", "0001", "0002", "0003", "0004"), {}, 0, ["0003", "0001", "0004", "0005", "0002", "0000"],
         {"0005": mine}, ["PASSED"]),
        ("ours there already, not in the order: used, not made twice", ["0003", "0001", "0002"],
         ent("0001", "0002", "0003", **{"0007": mine}), {}, 0, ["0003", "0007", "0001", "0002"], {}, ["PASSED"]),
        ("ours there already, in its place: nothing written", ["0003", "0007", "0001"],
         ent("0001", "0003", **{"0007": mine}), {}, 0, ["0003", "0007", "0001"], {}, ["PASSED"]),
        ("ours there already, in the wrong place: moved, every other number in its old sequence", ["0007", "0003", "0001"],
         ent("0001", "0003", **{"0007": mine}), {}, 0, ["0003", "0007", "0001"], {}, ["PASSED"]),
        ("an entry named GermOS for another partition is not ours: left as it is, ours made", ["0003", "0006", "0001"],
         ent("0001", "0003", **{"0006": other}), {}, 0, ["0003", "0000", "0006", "0001"], {"0000": mine}, ["PASSED"]),
        ("the firmware changes the order back: the old order written again, STOPPED, the install stands",
         ["0003", "0001", "0002"], ent("0001", "0002", "0003"), {"revert_order": True}, 1, ["0003", "0001", "0002"],
         {"0000": mine}, ["STOPPED", "did not keep the new order; the old order is back", "install still stands"]),
        ("a refusal to create: STOPPED, the install stands, the list unchanged", ["0003", "0001"], ent("0001", "0003"),
         {"refuse_create": True}, 1, ["0003", "0001"], {}, ["STOPPED", "did not keep a new entry", "install still stands"]),
        ("the firmware drops the new entry: STOPPED, the install stands", ["0003", "0001"], ent("0001", "0003"),
         {"drop_created": True}, 1, ["0003", "0001"], {}, ["STOPPED", "did not keep a new entry", "install still stands"]),
        ("the order names an entry that does not exist: efibootmgr writes nothing, 'the order is unchanged'",
         ["0003", "000A", "0001"], ent("0001", "0003"), {}, 1, ["0003", "000A", "0001"], {"0000": mine},
         ["STOPPED", "wrote nothing because the order names entries that do not exist: 000A", "the order is unchanged",
          "install still stands"]),
    ]
    for name, order, entries, acts, want_rc, want_order, added, words in cases:
        state = os.path.join(work, "efi.json")
        st = dict({"order": order, "entries": entries, "part_guid": "4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17"}, **acts)
        with open(state, "w") as fh:
            json.dump(st, fh)
        rc, out = run_entry(wrapper, uefi, state)
        with open(state) as fh:
            after = json.load(fh)
        want_entries = dict(entries, **added)
        p = [] if rc == want_rc and all(w in last(out) for w in words) else ["exit %d: %s" % (rc, last(out))]
        if after["order"] != want_order:
            p.append("order after %r, not %r" % (after["order"], want_order))
        if after["entries"] != want_entries:
            p.append("entries after %r" % sorted(after["entries"]))
        if "the firmware's list before:" not in out or "the firmware's list after:" not in out:
            p.append("the list before or after was not printed")
        creates = [c for c in after["calls"] if c[:1] == ["--create-only"]]
        if creates and creates[0] != ["--create-only", "--disk", "DISK", "--part", "3", "--label", "GermOS",
                                      "--loader", "\\EFI\\BOOT\\BOOTX64.EFI"]:
            p.append("the create call was %r" % creates[0])
        if any(e in entries and e not in after["entries"] for e in entries):
            p.append("an entry was deleted")
        orders = [c[1] for c in after["calls"] if c[:1] == ["--bootorder"]]
        if name.startswith("ours there already, in its place") and orders:
            p.append("an order was written: %r" % orders)
        if "changes the order back" in name and orders != [",".join(["0003", "0000", "0001", "0002"]), "0003,0001,0002"]:
            p.append("the orders written: %r" % orders)
        if "does not exist" in name and len(orders) != 1:
            p.append("the orders asked for: %r (one only: nothing was written, so nothing is put back)" % orders)
        result("bootentry.py: %s - %s" % (name, last(out)[:150]), p)
    state = os.path.join(work, "efi.json")
    with open(state, "w") as fh:
        json.dump({"order": ["0001"], "entries": ent("0001"), "part_guid": "4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17"}, fh)
    rc, out = run_entry(wrapper, bios, state)
    with open(state) as fh:
        after = json.load(fh)
    result("bootentry.py: a computer not started by UEFI: STOPPED, efibootmgr never run - " + last(out)[:120],
           [] if rc == 1 and "not started by UEFI" in last(out) and not after.get("calls") else [last(out)])
    rc, out = run_entry(wrapper, uefi, state, args=[])
    result("bootentry.py: usage without a disk is exit 2", [] if rc == 2 else [last(out)])


def run_entry(wrapper, root, state, args=("DISK",)):
    buf = io.StringIO()
    old = (bootentry.EFIBOOTMGR, bootentry.ROOT, os.environ.get("PRETEND_EFI"))
    bootentry.EFIBOOTMGR, bootentry.ROOT = wrapper, root
    os.environ["PRETEND_EFI"] = state
    try:
        with contextlib.redirect_stdout(buf):
            rc = bootentry.main(list(args))
    finally:
        bootentry.EFIBOOTMGR, bootentry.ROOT = old[0], old[1]
    return rc, buf.getvalue().splitlines()


# ------------------------------------------------------------ replay ----

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(folder, port):
    h = functools.partial(Quiet, directory=folder)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def served_folder(folder, esp, change_esp=False):
    if os.path.exists(folder):
        shutil.rmtree(folder)
    os.makedirs(folder)
    shutil.copyfile(os.path.join(HERE, "bootdisk.py"), os.path.join(folder, "bootdisk.py"))
    shutil.copyfile(os.path.join(HERE, "bootentry.py"), os.path.join(folder, "bootentry.py"))
    shutil.copyfile(esp, os.path.join(folder, "esp.img"))
    sums = "".join("%s  %s\n" % (hashlib.sha256(open(os.path.join(folder, f), "rb").read()).hexdigest(), f)
                   for f in ("bootdisk.py", "bootentry.py", "esp.img"))
    for p in (os.path.join(folder, "SHA256SUMS"), folder + ".sums"):
        with open(p, "w") as fh:
            fh.write(sums)
    if change_esp:
        with open(os.path.join(folder, "esp.img"), "r+b") as fh:
            fh.seek(69632 * 0 + 5000 * 512)
            fh.write(b"a changed byte")
    return folder + ".sums"


def ctl(sock, word):
    c = socket.socket(socket.AF_UNIX)
    c.connect(sock + ".ctl")
    c.sendall(word.encode() + b"\n")
    c.settimeout(10)
    got = b""
    while not got.endswith(b"\n"):
        b = c.recv(4096)
        if not b:
            break
        got += b
    c.close()
    return json.loads(got or b"{}")


def day_run(case, sock, sums, extra=(), limit=400, answer=b"y\n"):
    """boot-day.py on a terminal, the owner played: the login line when asked, the answer (y) at the shut-down."""
    pid, fd = pty.fork()
    if pid == 0:
        os.execv(sys.executable, [sys.executable, "-B", os.path.join(HERE, "boot-day.py"), "--twin", sock, "--sums", sums,
                                  "--from", "http://127.0.0.1:%d" % FILES_PORT] + list(extra))
    buf, done, t0, logged = "", set(), time.time(), 0
    while time.time() - t0 < limit:
        if select.select([fd], [], [], 0.3)[0]:
            try:
                b = os.read(fd, 65536)
            except OSError:
                b = b""
            if not b:
                break
            buf += b.decode("utf-8", "replace").replace("\r", "")
        if "Then type this line" in buf[logged:] and "The HP answered" not in buf[logged:]:
            time.sleep(1)
            ctl(sock, "login")
            logged = len(buf)
        if "Shut the HP down now?" in buf and "off" not in done:
            done.add("off")
            time.sleep(0.5)
            os.write(fd, answer)
    else:
        os.kill(pid, signal.SIGKILL)
        buf += "\n(NO END IN %d s)\n" % limit
    rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    os.close(fd)
    with open(os.path.join(case, "screens.txt"), "a") as fh:
        fh.write("=== boot-day.py %s: exit %d\n%s\n" % (" ".join(extra), rc, buf.replace("\a", "<BELL>")))
    return rc, buf


def in_order(text, parts):
    at = 0
    for p in parts:
        k = text.find(p, at)
        if k < 0:
            return "missing or out of order: %r" % p
        at = k + len(p)
    return None


class Case:
    def __init__(self, name, base, esp, product="HP Compaq Elite 8300 SFF", kill=None, change_esp=False, disk_from=None,
                 efi=None, busy=0):
        self.dir = os.path.join(OUT, "replay", name)
        if os.path.exists(self.dir):
            shutil.rmtree(self.dir)
        os.makedirs(self.dir)
        self.disk = os.path.join(self.dir, "disk.img")
        rehearse8d.sparse_duplicate(disk_from or base, self.disk)
        self.sums = served_folder(os.path.join(self.dir, "served"), esp, change_esp)
        self.sock = os.path.join(self.dir, "hp.sock")
        self.efi = os.path.join(self.dir, "efi.json")
        with open(self.efi, "w") as fh:
            json.dump(efi or {"order": ["0003", "0001", "0002"], "entries": {n: ENTRIES[n] for n in ("0001", "0002", "0003")},
                              "part_guid": "4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17"}, fh)
        cfg = {"sock": self.sock, "case": self.dir, "disk": self.disk, "product": product, "kill_install_after": kill, "busy_checks": busy}
        cfgp = os.path.join(self.dir, "standin.json")
        with open(cfgp, "w") as fh:
            json.dump(cfg, fh)
        self.proc = subprocess.Popen([sys.executable, "-B", os.path.join(HERE, "standin9a.py"), cfgp],
                                     stdout=subprocess.DEVNULL, stderr=open(os.path.join(self.dir, "standin.err"), "w"))
        end = time.time() + 20
        while not os.path.exists(self.sock + ".ctl") and time.time() < end:
            time.sleep(0.1)
        self.srv = serve(os.path.join(self.dir, "served"), FILES_PORT)

    def run(self, *extra, answer=b"y\n"):
        return day_run(self.dir, self.sock, self.sums, extra, answer=answer)

    def wait_off(self, limit=20):
        end = time.time() + limit
        while time.time() < end:
            if ctl(self.sock, "status").get("off"):
                return True
            time.sleep(0.5)
        return False

    def efi_after(self):
        with open(self.efi) as fh:
            return json.load(fh)

    def logs(self):
        text = ""
        d = os.path.join(self.dir, "day9a")
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith(".log"):
                text += open(os.path.join(d, f), encoding="utf-8").read()
        return text

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.proc.terminate()
        try:
            self.proc.wait(10)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def disk_state(path):
    d = bootdisk.Disk(path, False)
    with contextlib.redirect_stdout(io.StringIO()):
        state, _ = bootdisk.judge(d)
    os.close(d.fd)
    return state


GOOD = ["Part: GermOS's boot partition on the HP's disk.", "On the HP, press Ctrl+Alt+T", "The HP answered.",
        "Checking that this is the HP.", "This is the HP.", "Fetching the files from mlrig.", "The files on the HP are right.",
        "Checking the HP's disk.", "    the disk: GermOS's disk without the boot partition",
        "    PASSED: no boot partition; install and remove may go on", "Writing the boot partition.",
        "    step 1: LBA 0-67,583 copied to LBA 1,048,576, synced and read back",
        "    step 5: LBA 0-7 written in one 4 KiB write, synced and read back",
        "    PASSED: the boot partition is in both tables", "Checking the HP's disk again.",
        "    the notes store against the copy: the copy holds 4 written sectors", "    PASSED: the boot partition is there",
        "Adding GermOS to the HP's own boot list.", "    the firmware's list before:", "    the entry made: Boot0000, GermOS",
        "    PASSED: the GermOS entry Boot0000 is in the boot order",
        "PASSED: GermOS's boot partition is on the HP's disk, it is in the HP's boot list, and every note is still there.",
        "Shut the HP down now? Type y and press Enter.", "The HP shuts down in a few seconds. Two things are left:",
        "1. When the HP asks, take the UBUNTU stick out, and press Enter on the HP.",
        "2. When the HP is off, tell Claude. Press its power button only when Claude says so.",
        "Next: when the HP is off, tell Claude."]


def installed_disk(base, esp, path):
    """base with the boot partition installed by bootdisk.py itself: the tables new, the image, the copy."""
    rehearse8d.sparse_duplicate(base, path)
    d = bootdisk.Disk(path, True)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            bootdisk.install(d, esp)
    finally:
        os.close(d.fd)
    return path


def old_tables_exact(disk):
    """Every sector of the old tables, as DISK.md's own code makes them (checkboot.tables_here), read back."""
    old, _ = checkboot.tables_here(N_HP)
    return [lba for lba, data in sorted(old.items()) if checkboot.read(disk, lba) != data]


def replay_part():
    work = os.path.join(OUT, "replay")
    os.makedirs(work, exist_ok=True)
    esp = os.path.join(OUT, "esp-9a.img")
    mkesp.make(esp)
    base = checkboot.old_disk(os.path.join(work, "base.img"))
    want_order = ["0003", "0000", "0001", "0002"]

    # The good road, then the same again (a second visit), then --remove.
    c = Case("good", base, esp)
    try:
        rc, scr = c.run()
        p = [] if rc == 0 else ["exit %d: %s" % (rc, scr.strip().split("\n")[-1])]
        p += [x for x in [in_order(scr, GOOD)] if x]
        p += [] if disk_state(c.disk) == "new" else ["the disk is not new"]
        p += [] if checkboot.read(c.disk, 2048, HEAD - 2048) == checkboot.read(base, 2048, HEAD - 2048) else ["the stores changed"]
        p += [] if checkboot.read(c.disk, 69632, 131072) == open(esp, "rb").read() else ["the partition is not the image"]
        e = c.efi_after()
        p += [] if e["order"] == want_order and e["entries"].get("0000", [""])[0] == "GermOS" else ["the list: %r" % e["order"]]
        logs = c.logs()
        for x in ("step 2: the image written at LBA 69,632, synced and read back", "the firmware's list after:",
                  "LBA 2,048-67,583 compared with the copy: not one byte differs"):
            if x not in logs:
                p.append("the log lacks %r" % x)
        p += [] if c.wait_off() else ["the stand-in HP did not go off after the shut-down"]
        result("boot-day.py, the good road: login, walls, files by their sums, check, install, check, the entry (right "
               "after USB: %s), sync, PASSED, the shut-down and the last two things; every tool line shown and in the log"
               % ",".join(e["order"]), p)
        rc, scr = c.run(answer=b"n\n")      # the HP started again with the Ubuntu stick: the next day; it stays on
        p = [] if rc == 0 else ["exit %d" % rc]
        p += [x for x in [in_order(scr, ["On the HP, press Ctrl+Alt+T", "This is the HP.", "The files on the HP are still right.",
                                         "    PASSED: the boot partition is there", "The boot partition is on the disk already.",
                                         "    an entry of ours is there already: Boot0000; it is used",
                                         "    the boot order is already right", "PASSED: GermOS's boot partition",
                                         "Shut the HP down now?", "The helper has logged out of the HP.", "The HP stays on.",
                                         "Next: tell Claude the HP is still on."])] if x]
        p += [] if "Writing the boot partition" not in scr and c.efi_after()["order"] == want_order else ["it wrote again"]
        p += [] if "when the HP is off" not in scr and "power button" not in scr else ["a word of the shut-down was said"]
        p += [] if not ctl(c.sock, "status").get("off") else ["the stand-in HP went off"]
        result("boot-day.py again on the same HP, n at the question: the disk new, nothing written, the entry used, "
               "PASSED, logged out, the HP on, and the last line says so", p)
        calls = len(c.efi_after().get("calls", []))
        rc, scr = c.run("--remove")
        p = [] if rc == 0 else ["exit %d" % rc]
        p += [x for x in [in_order(scr, ["Part: taking GermOS's boot partition away.", "This is the HP.",
                                         "Taking the boot partition out of the disk's tables.",
                                         "    PASSED: both tables are back to GermOS's old bytes", "Checking the HP's disk again.",
                                         "    PASSED: no boot partition", "PASSED: the boot partition is out of the disk's tables",
                                         "The helper has logged out of the HP.", "Next: leave the HP on, as it is, and tell Claude."])]
              if x]
        p += [] if disk_state(c.disk) == "old" else ["the disk is not old"]
        p += [] if len(c.efi_after().get("calls", [])) == calls else ["the firmware's list was touched"]
        p += [] if "Shut the HP down" not in scr else ["it asked to shut down"]
        result("boot-day.py --remove: check, remove, check; the firmware's list left alone; logged out, the HP left on", p)
    finally:
        c.close()

    # --remove in the emergency it is for: check stops after its line says the tables are ours with the boot partition.
    for name, change, words, aside in (
            ("rm-notes", {2049: b"an old note changed ".ljust(SECTOR, b"!")},
             "    STOPPED: 1 of the notes store's sectors in the copy read otherwise today",
             "The notes on the HP's disk differ from the copy the install made; that is for Claude to look at."),
            ("rm-copy", {bootdisk.COPY_AT + 2048: bytes(SECTOR)},
             "    STOPPED: the tables are new, but LBA 1,048,576 holds no whole copy",
             "The copy the install made is not whole on the HP's disk; that is for Claude to look at.")):
        src = installed_disk(base, esp, os.path.join(work, name + ".img"))
        checkboot.write(src, change)
        c = Case(name, base, esp, disk_from=src)
        os.remove(src)
        try:
            stores = checkboot.read(c.disk, 2048, HEAD - 2048)
            kept = checkboot.read(c.disk, bootdisk.COPY_AT, HEAD) + checkboot.read(c.disk, 69632, 131072)
            rc, scr = c.run("--remove")
            p = [] if rc == 0 else ["exit %d: %s" % (rc, scr.strip().split("\n")[-1])]
            p += [x for x in [in_order(scr, ["Part: taking GermOS's boot partition away.", "Checking the HP's disk.",
                                             "    the disk: GermOS's disk with the boot partition", words, aside,
                                             "Taking the boot partition out of the disk's tables.",
                                             "    PASSED: both tables are back to GermOS's old bytes",
                                             "Checking the HP's disk again.",
                                             "    the disk: GermOS's disk without the boot partition",
                                             "    PASSED: no boot partition",
                                             "PASSED: the boot partition is out of the disk's tables",
                                             "The helper has logged out of the HP.",
                                             "Next: leave the HP on, as it is, and tell Claude."])] if x]
            p += [] if scr.count("that is for Claude to look at") == 1 else ["the plain line said %d times" %
                                                                            scr.count("that is for Claude to look at")]
            bad = old_tables_exact(c.disk)
            p += [] if not bad else ["%d table sectors are not the old bytes, first LBA %d" % (len(bad), bad[0])]
            p += [] if checkboot.read(c.disk, 2048, HEAD - 2048) == stores else ["a store sector changed"]
            p += [] if checkboot.read(c.disk, bootdisk.COPY_AT, HEAD) + checkboot.read(c.disk, 69632, 131072) == kept \
                else ["the copy or the partition's sectors changed"]
            p += [] if not c.efi_after().get("calls") else ["the firmware's list was touched"]
            result("boot-day.py --remove on an installed disk with %s: check stops after saying the tables are ours, "
                   "remove runs, one plain line for Claude; the old tables by exact bytes, every store sector as it was"
                   % ("one old note sector changed" if name == "rm-notes" else "a copy that is not whole"), p)
        finally:
            c.close()

    # The check after the install meets a disk in use: once, then 10 s later once more (Y at the question);
    # twice, and it stops with check's words.
    for name, busy in (("busy1", 1), ("busy2", 2)):
        c = Case(name, base, esp, busy=busy)
        try:
            rc, scr = c.run(answer=b"Y\n")
            count = open(os.path.join(c.dir, "busy-count")).read() if os.path.exists(os.path.join(c.dir, "busy-count")) else ""
            waited = "Something on the HP is looking at its disk for a moment. Checking once more in 10 seconds."
            p = [] if scr.count(waited) == 1 and scr.count("Checking the HP's disk again.") == 1 else \
                ["waited %d times, checked again %d times" % (scr.count(waited), scr.count("Checking the HP's disk again."))]
            if busy == 1:
                p += [] if rc == 0 else ["exit %d: %s" % (rc, scr.strip().split("\n")[-1])]
                p += [x for x in [in_order(scr, ["    PASSED: the boot partition is in both tables",
                                                 "Checking the HP's disk again.", "    STOPPED: sda is in use", waited,
                                                 "    PASSED: the boot partition is there",
                                                 "PASSED: GermOS's boot partition", "Shut the HP down now?",
                                                 "The HP shuts down in a few seconds.",
                                                 "Next: when the HP is off, tell Claude."])] if x]
                p += [] if c.wait_off() else ["the stand-in HP did not go off after Y"]
                p += [] if count == "1" else ["in use %r times" % count]
            else:
                p += [] if rc == 1 else ["exit %d" % rc]
                p += [x for x in [in_order(scr, ["Checking the HP's disk again.", "    STOPPED: sda is in use", waited,
                                                 "    STOPPED: sda is in use",
                                                 "The helper stopped: the check of the HP's disk stopped (its words are above).",
                                                 "Leave the HP as it is. Tell Claude."])] if x]
                p += [] if count == "2" and "Adding GermOS" not in scr else ["in use %r times, or it went on" % count]
            result("boot-day.py, the check after the install finds the disk in use %s" % (
                "once: 10 s later once more, PASSED, and Y shuts the HP down" if busy == 1 else
                "twice: no third check, it stops with check's words, the entry not made"), p)
        finally:
            c.close()

    # A lost line in install (the tool killed after its third write, as a hung-up shell), and the second start.
    c = Case("lost", base, esp, kill=3)
    try:
        rc1, scr1 = c.run()
        mid = disk_state(c.disk)
        rc2, scr2 = c.run()
        p = [] if rc1 == 1 and "The helper stopped: the line to the HP was cut." in scr1 and mid == "half-way" else \
            ["first run exit %d, the disk %s" % (rc1, mid)]
        p += [] if rc2 == 0 else ["second run exit %d: %s" % (rc2, scr2.strip().split("\n")[-1])]
        p += [x for x in [in_order(scr2, ["This helper ran before. Asking the HP what still runs.",
                                          "The last run ended before the HP's answer came.", "This is the HP.",
                                          "The files on the HP are still right.", "    the disk: half-way",
                                          "    STOPPED: the disk is half-way between the two: install finishes it",
                                          "Writing the boot partition.", "step 1: the tables are half-way or new, and the copy "
                                          "from before is whole; kept", "    PASSED: the boot partition is in both tables",
                                          "    PASSED: the boot partition is there", "PASSED: GermOS's boot partition"])] if x]
        p += [] if "On the HP, press Ctrl+Alt+T" not in scr2 else ["the second start asked for the login line"]
        p += [] if disk_state(c.disk) == "new" and checkboot.read(c.disk, 2048, HEAD - 2048) == checkboot.read(base, 2048, HEAD - 2048) \
            else ["the disk at the end"]
        result("boot-day.py, a lost line in install (killed after write 3: half-way), then the second start: it looks "
               "first, check says half-way by its words, install again by its own rule, PASSED", p)
    finally:
        c.close()

    # A STOPPED from bootdisk.py: a disk whose notes store has lost its mark.
    bad = os.path.join(work, "nomark.img")
    rehearse8d.sparse_duplicate(base, bad)
    checkboot.write(bad, {2048: bytes(SECTOR)})
    c = Case("stopped", base, esp, disk_from=bad)
    try:
        before = checkboot.digest(c.disk)
        rc, scr = c.run()
        p = [] if rc == 1 else ["exit %d" % rc]
        p += [x for x in [in_order(scr, ["Checking the HP's disk.", "    STOPPED: not GermOS's disk as this tool knows it",
                                         "The helper stopped: the check of the HP's disk stopped (its words are above).",
                                         "Leave the HP as it is. Tell Claude."])] if x]
        p += [] if checkboot.digest(c.disk) == before and "Writing" not in scr else ["the disk changed"]
        p += [] if not c.efi_after().get("calls") else ["the firmware's list was touched"]
        result("boot-day.py, a STOPPED from bootdisk.py's check: the helper stops with its words, nothing written", p)
        rc, scr = c.run("--remove")
        p = [] if rc == 1 else ["exit %d" % rc]
        p += [x for x in [in_order(scr, ["Checking the HP's disk.", "    STOPPED: not GermOS's disk as this tool knows it",
                                         "The helper stopped: the check of the HP's disk stopped (its words are above).",
                                         "Leave the HP as it is. Tell Claude."])] if x]
        p += [] if checkboot.digest(c.disk) == before and "Taking the boot partition" not in scr else ["the disk changed"]
        p += [] if "for Claude to look at" not in scr else ["the plain line was said"]
        result("boot-day.py --remove on a disk that is not ours as bootdisk.py knows it: still a stop, nothing written", p)
    finally:
        c.close()
    os.remove(bad)

    # A wrong sum: the image served is not the one in the sums.
    c = Case("wrongsum", base, esp, change_esp=True)
    try:
        before = checkboot.digest(c.disk)
        rc, scr = c.run()
        p = [] if rc == 1 and "a file on the HP does not match mlrig's copy, so nothing is run there" in scr else ["exit %d" % rc]
        p += [] if "Checking the HP's disk" not in scr and checkboot.digest(c.disk) == before else ["something ran"]
        result("boot-day.py, a wrong sum: the HP's own sha256sum -c refuses the image, nothing is run", p)
    finally:
        c.close()

    # A computer that is not the HP.
    c = Case("nothp", base, esp, product="OptiPlex 7010")
    try:
        before = checkboot.digest(c.disk)
        rc, scr = c.run()
        p = [] if rc == 1 and "this computer calls itself 'OptiPlex 7010', not HP Compaq Elite 8300" in scr and \
            "Nothing was done on this computer. Tell Claude." in scr else ["exit %d" % rc]
        p += [] if "Fetching" not in scr and checkboot.digest(c.disk) == before else ["something was done"]
        result("boot-day.py on a computer that is not the HP: the walls stop it before anything is fetched", p)
    finally:
        c.close()
    for f in os.listdir(os.path.join(OUT, "replay")):
        p = os.path.join(OUT, "replay", f, "disk.img")
        if os.path.exists(p):
            os.remove(p)
    os.remove(base)


# -------------------------------------------------------------- sums ----

def sums_part():
    path = os.path.join(HERE, "HP-9a-SHA256SUMS")
    esp = os.path.join(OUT, "esp-sums.img")
    sha = mkesp.make(esp)
    os.remove(esp)
    want = {"bootdisk.py": hashlib.sha256(open(os.path.join(HERE, "bootdisk.py"), "rb").read()).hexdigest(),
            "bootentry.py": hashlib.sha256(open(os.path.join(HERE, "bootentry.py"), "rb").read()).hexdigest(),
            "esp.img": sha}
    try:
        got = dict(reversed(line.split("  ", 1)) for line in open(path).read().splitlines())
    except (OSError, ValueError) as exc:
        got = {"error": str(exc)}
    result("stage9/HP-9a-SHA256SUMS holds the repo's two tools and the image mkesp.py makes (esp.img %s)" % sha,
           [] if got == want else ["it holds %r" % got])


def ports_listened():
    """Ports 9997 to 9999 that something listens on (a connection of a run before, waiting out its
    TIME_WAIT, does not count: SO_REUSEADDR lets the bind through then, and only then)."""
    busy = []
    for port in (9997, 9998, 9999):
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            busy.append(port)
        finally:
            s.close()
    return busy


def main(argv):
    what = argv[0] if argv else "all"
    if what not in ("entry", "replay", "ubuntu", "all"):
        say(__doc__)
        return 2
    os.makedirs(OUT, exist_ok=True)
    busy = ports_listened()
    if what in ("replay", "all") and busy:
        result("ports 9997 to 9999 free", ["held: %r" % busy])
        return 1
    u = None
    if what in ("ubuntu", "all"):
        u = subprocess.Popen([sys.executable, os.path.join(HERE, "rehearse9a.py")], stdout=subprocess.PIPE, text=True)
    if what in ("entry", "all"):
        entry_part()
        sums_part()
    if what in ("replay", "all"):
        replay_part()
    if u:
        for line in u.stdout:
            line = line.rstrip("\n")
            if line.startswith("check: "):
                result(line[7:].rsplit(": ", 1)[0] if line.endswith(": ok") else line[7:].split(": FAIL - ")[0],
                       [] if line.endswith(": ok") else [line.split(": FAIL - ", 1)[-1]])
            else:
                say(line)
        u.wait()
        if u.returncode not in (0, 1):
            result("rehearse9a.py ended", ["exit %d" % u.returncode])
    bad = results.count(False)
    say("checkday: PASS (%d checks)" % len(results) if not bad and results else
        "checkday: FAIL (%d of %d)" % (bad, len(results)))
    return 0 if not bad and results else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
