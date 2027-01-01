#!/usr/bin/env python3
"""stage9/rehearse9a.py - ring 9a's day rehearsed on the real Ubuntu 26.04.1 in QEMU (checkday.py's ubuntu part).

    python3 stage9/rehearse9a.py

The trial machine is stage9/ubuntu9a.py: the live image the earlier rehearsals used (stage8/out/vmtrial25a/, read
only; nothing is downloaded), TCG, OVMF with its own variables file, the HP's disk as a sparse file of 488,397,168
sectors on AHCI port 0. Every disk is a plain file under stage9/out/checkday/ubuntu/.

  1. Seed 4 from its stick formats the blank disk (item 1's twin, stage9/checkboot.py) and three notes are typed.
  2. The live Ubuntu; the owner's part played: the second console, the login, the agetty line. Then the whole road by
     stage9/boot-day.py over the serial socket, unchanged, with its real tools: check, install, check, bootentry.py
     with the real efibootmgr, sync, PASSED, y, the shut-down (and the Enter casper asks for).
  3. No stick: OVMF starts GermOS from the disk by its own list; GermOS's own lines; a note typed.
  4. The live Ubuntu again, typed on directly (this rehearsal's own commands, never boot-day's): check (the note
     counted, nothing of it printed); remove; check; install killed after its third write; check (half-way: STOPPED,
     naming install and remove); install again; check; the disk set read-only (as hp-copy.sh leaves it): remove
     STOPPED, the flag still set; the firmware's list; the shut-down.
  5. No stick again: GermOS from the disk, every note there.
After each part the disk file is judged on mlrig by exact bytes. One "check: ..." line each; exit 0 when all pass.
The files are served on 127.0.0.1:8088, reached by the guest only as 10.0.2.4:8088 through slirp.
"""

import functools
import hashlib
import http.server
import os
import pty
import re
import secrets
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
WORK = os.path.join(HERE, "out", "checkday", "ubuntu")
for sub in ("stage9", "stage8", "stage7", "stage6", "stage3", "broker"):
    sys.path.insert(0, os.path.join(REPO, sub))
import ubuntu9a  # noqa: E402
import checkboot  # noqa: E402
import bootdisk  # noqa: E402
import mkesp  # noqa: E402
import checknotes  # noqa: E402
import checkmetal  # noqa: E402

PORT = 8088
N_HP = ubuntu9a.N_HP
SECTOR = 512
HEAD = 67584
LOGIN = "sudo systemd-run agetty -a ubuntu ttyS0"
TYPED = checkboot.TYPED
AFTER = "a note typed on the first start from the disk"
GERMOS_DISPLAY = tuple(checkmetal.DISPLAY)
KILLAFTER = '''import os, signal, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bootdisk
k, real, n = int(sys.argv[1]), bootdisk.Disk.write, [0]
def w(self, lba, data):
    real(self, lba, data)
    n[0] += 1
    if n[0] == k:
        print("killafter: killed after write %d" % k, flush=True)
        os.kill(os.getpid(), signal.SIGKILL)
bootdisk.Disk.write = w
sys.exit(bootdisk.main(sys.argv[2:]))
'''
results = []


def say(line):
    print(line, flush=True)


def result(name, problems):
    results.append(not problems)
    say("check: %s: %s" % (name, "ok" if not problems else "FAIL - " + "; ".join(str(p) for p in problems[:4])))
    return not problems


def devpath(name):
    return os.path.join(os.sep, "dev", name)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def owner_login(m):
    """The owner's typed line. This live image's text mode has no login on the first console; the second console's
    comes when it is shown. The live user has no password."""
    m.press(["ctrl", "alt", "f2"])
    time.sleep(8)
    m.type("ubuntu\n")
    time.sleep(8)
    m.type("\n")
    time.sleep(8)
    m.type(LOGIN + "\n")


def enter_until_off(m, limit=240):
    """casper asks for Enter at the shut-down (the live medium out); on this twin its console is the serial line."""
    end = time.time() + limit
    while time.time() < end and m.alive():
        try:
            s = socket.socket(socket.AF_UNIX)
            s.settimeout(2)
            s.connect(m.serial_path)
            s.sendall(b"\r")
            s.close()
        except OSError:
            pass
        try:
            m.press(["ret"])
        except (OSError, ValueError):
            pass
        m.wait_off(6)
    return not m.alive()


def boot_day(m, screen_path):
    """boot-day.py on a terminal against the trial machine's serial socket; the owner's part played."""
    pid, fd = pty.fork()
    if pid == 0:
        os.execv(sys.executable, [sys.executable, "-B", os.path.join(HERE, "boot-day.py"), "--twin", m.serial_path,
                                  "--from", "http://10.0.2.4:%d" % PORT, "--here", "http://127.0.0.1:%d" % PORT])
    buf, t0, typed, answered, tries = "", time.time(), 0.0, False, 0
    while time.time() - t0 < 2400:
        if select.select([fd], [], [], 0.5)[0]:
            try:
                b = os.read(fd, 65536)
            except OSError:
                b = b""
            if not b:
                break
            buf += b.decode("utf-8", "replace").replace("\r", "")
        answered = answered or "The HP answered" in buf
        if "Then type this line" in buf and not answered and time.time() - typed > 100 and tries < 4:
            tries += 1
            typed = time.time()
            owner_login(m)
        if "Shut the HP down now?" in buf and "(y sent)" not in buf:
            time.sleep(1)
            os.write(fd, b"y\n")
            buf += "(y sent)"
    else:
        os.kill(pid, signal.SIGKILL)
        buf += "\n(NO END IN 2400 s)\n"
    rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    os.close(fd)
    with open(screen_path, "w") as fh:
        fh.write(buf.replace("\a", "<BELL>"))
    return rc, buf


class Typist:
    """This rehearsal's own line to the live Ubuntu: the helper's takeover, then one command at a time with a marker."""

    def __init__(self, m):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(m.serial_path)
        self.log = open(os.path.join(WORK, "typist.log"), "ab")
        self.buf = b""

    def read(self, t):
        if select.select([self.s], [], [], t)[0]:
            b = self.s.recv(65536)
            if not b:
                raise OSError("the line closed")
            self.log.write(b)
            self.log.flush()
            self.buf += b
            return b
        return b""

    def quiet(self, t, limit=20):
        end, last = time.time() + limit, time.time()
        while time.time() < end and time.time() - last < t:
            if self.read(0.1):
                last = time.time()

    def send(self, b):
        self.log.write(b"\n>>> " + b + b"\n")
        for i in range(0, len(b), 32):
            self.s.sendall(b[i:i + 32])
            time.sleep(0.005)

    def wait_login(self, limit):
        end = time.time() + limit
        while time.time() < end:
            self.read(0.5)
            if b"automatic login" in self.buf or b"ubuntu@" in self.buf:
                self.quiet(2.0)
                return True
        return False

    def take(self):
        self.send(b"\x15\n")
        self.quiet(1.0)
        self.send(b"exec env TERM=dumb bash --norc --noprofile --noediting\n")
        self.quiet(1.0)
        self.send(b"stty -echo clocal -hupcl; PS1=; PS2=; unset PROMPT_COMMAND\n")
        self.quiet(1.0)

    def run(self, cmd, limit=300):
        self.buf = b""
        n = secrets.token_hex(4)
        self.send(("{ %s\n} <%s; printf '\\n@@%%s %%s\\n' END-%s $?\n" % (cmd, devpath("null"), n)).encode())
        end_re = re.compile(rb"@@END-" + n.encode() + rb" ([0-9]+)\r?\n")
        end = time.time() + limit
        while time.time() < end:
            self.read(0.3)
            m = end_re.search(self.buf)
            if m:
                out = self.buf[:m.start()].decode("utf-8", "replace").replace("\r", "")
                return int(m.group(1)), [x for x in out.split("\n") if x.strip()]
        return None, self.buf.decode("utf-8", "replace").replace("\r", "").split("\n")


def last(lines):
    return lines[-1] if lines else "(no output)"


def state_of(disk):
    d = bootdisk.Disk(disk, False)
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            state, _ = bootdisk.judge(d)
        except bootdisk.Stop as why:
            state = "wrong: %s" % why
    os.close(d.fd)
    return state


def germos_start(disk, vars_file, tag, note=None):
    """GermOS from the disk, no stick: OVMF by its own list. Returns the serial text."""
    m = ubuntu9a.Machine(WORK, disk, live=False, vars_file=vars_file, memory="1G", tag=tag, display=GERMOS_DISPLAY)
    try:
        ok = m.wait_serial(b"S7: keyboard ready", 300)
        if ok and note:
            time.sleep(2)
            for ch in note + "\n":
                m.type(ch)
                time.sleep(0.15)
            time.sleep(6)
    finally:
        m.stop()
    return m.serial_bytes().decode("latin-1").replace("\r", "")


def main():
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    os.makedirs(os.path.join(WORK, "twin"))
    busy = checkboot.ports_free()
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", PORT))
    except OSError:
        busy.append(PORT)
    s.close()
    if not result("ports 8088 and 9997 to 9999 free on 127.0.0.1", ["held: %r" % busy] if busy else []):
        return 1
    if not os.path.exists(ubuntu9a.ISO):
        result("the live image of the earlier rehearsals is where they left it", ["not there: " + ubuntu9a.ISO])
        return 1
    t0 = time.time()

    # 1. Seed 4 formats the blank disk of the HP's size; three notes.
    checkboot.OUT = WORK
    disk = os.path.join(WORK, "hp.img")
    stick = os.path.join(WORK, "twin", "stick.img")
    shutil.copyfile(checkboot.RELEASE_STICK, stick)
    checkboot.blank(disk, N_HP)
    t = checkboot.Twin("format", checkboot.firmware("format"), disk, stick=stick)
    ok = t.wait(checkboot.READY)
    if ok:
        time.sleep(2)
        for line in TYPED:
            t.type(line + "\n")
            time.sleep(checkboot.WORD_S)
    cap = t.stop()
    os.remove(stick)
    p = [] if ok and b"S7: notebook formatted" in cap and checkboot.notes_on(disk) == TYPED else ["the seed did not format it"]
    if not result("seed 4 formatted a sparse disk of 488,397,168 sectors on AHCI port 0; three notes typed", p):
        return 1
    before = checkboot.read(disk, 0, HEAD)

    # The served folder, with the day's own sums file.
    served = os.path.join(WORK, "served")
    os.makedirs(served)
    shutil.copyfile(os.path.join(HERE, "bootdisk.py"), os.path.join(served, "bootdisk.py"))
    shutil.copyfile(os.path.join(HERE, "bootentry.py"), os.path.join(served, "bootentry.py"))
    esp_sha = mkesp.make(os.path.join(served, "esp.img"))
    shutil.copyfile(os.path.join(HERE, "HP-9a-SHA256SUMS"), os.path.join(served, "SHA256SUMS"))
    with open(os.path.join(served, "killafter.py"), "w") as fh:
        fh.write(KILLAFTER)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=served))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    vars_file = os.path.join(WORK, "vars.fd")
    try:
        return rest(disk, before, esp_sha, served, vars_file, t0)
    finally:
        srv.shutdown()
        srv.server_close()


def rest(disk, before, esp_sha, served, vars_file, t0):
    image = open(os.path.join(served, "esp.img"), "rb").read()

    # 2. The live Ubuntu and the whole road by boot-day.py.
    m = ubuntu9a.Machine(WORK, disk, live=True, files_port=PORT, vars_file=vars_file, tag="u1")
    try:
        up = m.wait_serial(ubuntu9a.UP, 1200)
        result("the live Ubuntu 26.04.1 came up under TCG (%.0f s from the start)" % (time.time() - t0),
               [] if up else ["no multi-user target in 1200 s"])
        if not up:
            return 1
        time.sleep(20)
        rc, scr = boot_day(m, os.path.join(WORK, "screen-boot-day.txt"))
        off = enter_until_off(m) if "The HP shuts down in a few seconds" in scr else False
    finally:
        m.stop()
    want = ["This is the HP.", "The files on the HP are right.", "Checking the HP's disk.",
            "    the disk: /dev/sda, a block device", "    the disk: not removable, not on USB, not held, not mounted, not swap; "
            "opened for this tool alone", "    PASSED: no boot partition", "Writing the boot partition.",
            "    step 1: LBA 0-67,583 copied to LBA 1,048,576, synced and read back",
            "    step 2: the image written at LBA 69,632, synced and read back",
            "    step 5: LBA 0-7 written in one 4 KiB write, synced and read back",
            "    PASSED: the boot partition is in both tables", "Checking the HP's disk again.",
            "    the boot partition: sha256 " + esp_sha, "    the notes store against the copy: the copy holds 4 written sectors",
            "    PASSED: the boot partition is there", "Adding GermOS to the HP's own boot list.",
            "    the firmware's list before:", "    the entry made: Boot", "    the entry Boot", "    the firmware's list after:",
            "    PASSED: the GermOS entry", "PASSED: GermOS's boot partition is on the HP's disk, it is in the HP's boot list",
            "Shut the HP down now?", "The HP shuts down in a few seconds."]
    import checkday
    p = [] if rc == 0 else ["exit %d: %s" % (rc, scr.strip().split("\n")[-1])]
    p += [x for x in [checkday.in_order(scr, [w.replace("/dev/sda", devpath("sda")) for w in want])] if x]
    p += [] if off else ["the machine did not go off"]
    st = state_of(disk)
    p += [] if st == "new" else ["the disk is %s" % st]
    p += [] if checkboot.read(disk, 2048, HEAD - 2048) == before[2048 * SECTOR:] else ["the stores changed"]
    p += [] if checkboot.read(disk, 69632, 131072) == image else ["the partition is not the image"]
    p += [] if checkboot.read(disk, 1048576, HEAD) == before else ["the copy is not LBA 0-67,583 as it was"]
    order = checkboot.boot_order(vars_file)
    germ = [i for i, x in enumerate(order) if x.endswith(" GermOS")]
    usb = [i for i, x in enumerate(order) if "USB" in x.upper()]
    p += [] if len(germ) == 1 and (not usb or germ[0] == usb[-1] + 1) else ["OVMF's order: %r" % order]
    result("the whole road on the real Ubuntu: boot-day.py PASSED with the real efibootmgr; the disk new by exact bytes, "
           "the stores and the copy as before, the image in place; OVMF's order: %s" % "; ".join(order), p)
    for x in scr.split("\n"):
        if x.startswith(("    the entry", "    the boot order", "    PASSED", "    STOPPED", "PASSED", "    efibootmgr")):
            say("  " + x.strip())

    # 3. No stick: GermOS from the disk by the firmware's list.
    cap = germos_start(disk, vars_file, "g1", note=AFTER)
    starts = re.findall(r"BdsDxe: starting [^\n]*", cap)
    p = [] if "S7: keyboard ready" in cap else ["no S7: keyboard ready"]
    p += [] if "S7: disk port 0 488397168 notes 2048 home 34816" in cap else ["no disk line"]
    p += [] if "S7: notebook 3 notes" in cap else ["notebook: %r" % re.findall(r"S7: notebook[^\n]*", cap)]
    p += [] if starts and "GermOS" in starts[0] and "HD(3,GPT,4A1D9C52" in starts[0].upper() else ["OVMF started %r" % starts]
    p += [] if checkboot.notes_on(disk) == TYPED + [AFTER] else ["the notes after: %d" % len(checkboot.notes_on(disk))]
    result("no stick: OVMF started the GermOS entry, GermOS's own lines from the disk, a note typed and kept", p)
    for x in starts[:1] + re.findall(r"S7: (?:disk port|notebook|keyboard ready)[^\n]*", cap):
        say("  " + x)

    # 4. The live Ubuntu again: this rehearsal's own commands.
    m = ubuntu9a.Machine(WORK, disk, live=True, files_port=PORT, vars_file=vars_file, tag="u2")
    try:
        up = m.wait_serial(ubuntu9a.UP, 1200)
        time.sleep(20)
        ty = Typist(m)
        logged = False
        for _ in range(4):
            owner_login(m)
            if ty.wait_login(100):
                logged = True
                break
        if not result("the live Ubuntu again, the serial login taken over", [] if up and logged else ["up %s, login %s" % (up, logged)]):
            return 1
        ty.take()
        steps(ty, disk, esp_sha)
        rc, out = ty.run("sudo -n systemctl poweroff --check-inhibitors=no", 20)
        ty.s.close()            # the serial socket takes one client: casper's Enter goes through a new one
        off = enter_until_off(m)
    finally:
        m.stop()
    st = state_of(disk)
    result("after the second live session: the disk new (the read-only remove wrote nothing), the notes from before "
           "and the one typed in GermOS, the machine off", [] if st == "new" and checkboot.notes_on(disk) == TYPED + [AFTER]
           and off else ["the disk %s, off %s" % (st, off)])

    # 5. No stick again.
    cap = germos_start(disk, vars_file, "g2")
    p = [] if "S7: keyboard ready" in cap and "S7: notebook 4 notes" in cap else \
        ["%r" % re.findall(r"S7: (?:notebook|keyboard ready)[^\n]*", cap)]
    result("no stick again: GermOS from the disk, S7: keyboard ready, S7: notebook 4 notes", p)
    say("rehearse9a: %d of %d checks passed, %.0f s" % (results.count(True), len(results), time.time() - t0))
    return 0 if all(results) else 1


def steps(ty, disk, esp_sha):
    rc, out = ty.run("lsblk -d -b -n -P -o NAME,SIZE,RM,TRAN,TYPE", 30)
    names = [re.search(r'NAME="([a-z]+)"', x).group(1) for x in out if 'TRAN="sata"' in x and 'RM="0"' in x]
    if not result("the trial machine's one SATA disk: %s" % names, [] if rc == 0 and len(names) == 1 and
                  re.fullmatch(r"sd[a-z]", names[0]) else ["%r" % out[-3:]]):
        return
    dev, name = devpath(names[0]), names[0]
    rc, out = ty.run("mkdir -p ~/r && cd ~/r && for f in bootdisk.py esp.img SHA256SUMS killafter.py; do "
                     "wget -q -O $f http://10.0.2.4:%d/$f || exit 1; done && sha256sum -c --ignore-missing SHA256SUMS" % PORT, 300)
    result("the files fetched, checked by their sums", [] if rc == 0 and "bootdisk.py: OK" in out and "esp.img: OK" in out
           else [last(out)])

    def tool(word, *more):
        return ty.run("cd ~/r && sudo -n python3 bootdisk.py %s %s %s" % (word, dev, " ".join(more)), 600)

    rc, out = tool("check")
    result("check: new; the notes store against the copy counts the note typed in GermOS, and prints nothing of it - %s"
           % [x for x in out if x.startswith("the notes store")],
           [] if rc == 0 and any("every one reads the same today; 1 more written since" in x for x in out)
           and not any(AFTER in x for x in out) and last(out).startswith("PASSED") else [last(out)])
    rc, out = tool("remove")
    rc2, out2 = tool("check")
    result("remove: PASSED; check: old", [] if rc == 0 and last(out).startswith("PASSED") and rc2 == 0 and
           any("without the boot partition" in x for x in out2) else [last(out), last(out2)])
    rc, out = ty.run("cd ~/r && sudo -n python3 killafter.py 3 install %s --esp esp.img" % dev, 600)
    step1 = [x for x in out if x.startswith("step 1")]
    result("install killed after its third write (the copy over an earlier one that was not the same, the backup "
           "array, the backup header): %s" % (step1[0][:120] if step1 else "no step 1 line"),
           [] if rc == 137 and "killafter: killed after write 3" in out and step1 and "over an earlier copy" in step1[0]
           else ["exit %s: %s" % (rc, last(out))])
    rc, out = tool("check")
    result("check on the half-way disk: STOPPED, naming install and remove, the partition's sha256",
           [] if rc == 1 and last(out).startswith("STOPPED: the disk is half-way") and
           "the boot partition: sha256 " + esp_sha in out else [last(out)])
    rc, out = tool("install", "--esp", "esp.img")
    rc2, out2 = tool("check")
    result("install again, by its own rule: PASSED; check: new, every note sector of the copy the same",
           [] if rc == 0 and last(out).startswith("PASSED") and rc2 == 0 and any("every one reads the same today" in x for x in out2)
           else [last(out), last(out2)])
    for x in out:
        say("  " + x)
    rc, out = ty.run("sudo -n blockdev --setro %s && cat /sys/block/%s/ro" % (dev, name), 30)
    rc2, out2 = tool("remove")
    rc3, out3 = tool("install", "--esp", "esp.img")
    rc4, out4 = tool("check")
    rc5, out5 = ty.run("cat /sys/block/%s/ro" % name, 30)
    p = [] if rc == 0 and last(out) == "1" else ["the flag was not set: %r" % out[-2:]]
    p += [] if rc2 == 1 and "set read-only until a restart" in last(out2) and "start the live Ubuntu again, then the same word" \
        in last(out2) else ["remove: %s" % last(out2)]
    p += [] if rc3 == 1 and "set read-only" in last(out3) else ["install: %s" % last(out3)]
    p += [] if rc4 == 0 and last(out4).startswith("PASSED") else ["check: %s" % last(out4)]
    p += [] if rc5 == 0 and last(out5) == "1" else ["the flag afterwards: %r" % out5[-2:]]
    result("the disk set read-only: remove and install STOPPED with the way on (%s); check still reads; the flag still set"
           % last(out2)[9:], p)
    rc, out = ty.run("sudo -n efibootmgr", 30)
    for x in out:
        say("  efibootmgr: " + x)


if __name__ == "__main__":
    sys.exit(main())
