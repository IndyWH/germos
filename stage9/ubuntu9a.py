#!/usr/bin/env python3
"""stage9/ubuntu9a.py - the trial machine for ring 9a's day: the real Ubuntu 26.04.1 live image in QEMU.

Used by stage9/checkday.py. Every disk is a plain file: the live image (read only) over USB, the HP's
disk as a sparse file of 488,397,168 sectors on the q35's AHCI port 0 (SATA, as on the HP), and OVMF
from its code file (read only) with its own variables file under out/, so boot entries made by the
real efibootmgr stay for the next start. No KVM in the builder's unit: TCG. The live image's own
kernel and initrd (taken from the image by bsdtar, never mounted) are started straight by OVMF with
the live image's own command line plus systemd.unit=multi-user.target, so the twin needs no desktop:
the owner's Ctrl+Alt+T window is tty1's text login here. The serial line is a unix socket (with its
log), the monitor a QMP socket. The network is slirp, restricted: the guest reaches one door,
10.0.2.4:PORT, forwarded to 127.0.0.1:PORT on mlrig, where the rehearsal serves the day's files.

    m = Machine(folder, disk, live=True, files_port=8088); m.wait_screen(...); m.type("..."); m.stop()
"""

import json
import os
import shutil
import socket
import stat
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ISO = os.path.join(REPO, "stage8", "out", "vmtrial25a", "ubuntu-26.04.1-desktop-amd64.iso")
CODE = "/usr/share/edk2-ovmf/x64/OVMF_CODE.4m.fd"
VARS = "/usr/share/edk2-ovmf/x64/OVMF_VARS.4m.fd"
N_HP = 488397168
# fsck.mode=skip: no md5 check of 6 GB under TCG. The boot's messages go to the serial line, so the rehearsal sees
# when the system is up, and systemd's own serial login there is masked: ttyS0 stays free for the owner's line.
CMDLINE = ("boot=casper fsck.mode=skip systemd.unit=multi-user.target console=tty1 console=ttyS0 loglevel=3 fbcon=nodefer "
           "systemd.mask=serial-getty@ttyS0.service ---")
UP = b"- Multi-User System."      # "Reached target multi-user.target - Multi-User System.", with colour codes inside
KEYS = {" ": "spc", "-": "minus", "/": "slash", ".": "dot", "\n": "ret", "=": "equal", ";": "semicolon",
        ",": "comma", "'": "apostrophe", "\\": "backslash", "[": "bracket_left", "]": "bracket_right", "`": "grave_accent"}
SHIFTED = {"_": "minus", ":": "semicolon", "@": "2", '"': "apostrophe", "|": "backslash", "&": "7", ">": "dot",
           "<": "comma", "*": "8", "(": "9", ")": "0", "$": "4", "{": "bracket_left", "}": "bracket_right", "?": "slash",
           "!": "1", "%": "5", "+": "equal", "~": "grave_accent", "#": "3", "^": "6"}


def plain(path):
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise RuntimeError("not a plain file: " + path)
    return path


def live_parts(folder):
    """The live image's kernel and initrd, taken out once by bsdtar into folder/casper/."""
    k, i = os.path.join(folder, "casper", "vmlinuz"), os.path.join(folder, "casper", "initrd")
    if not (os.path.exists(k) and os.path.exists(i)):
        os.makedirs(folder, exist_ok=True)
        r = subprocess.run(["bsdtar", "-xf", plain(ISO), "-C", folder, "casper/vmlinuz", "casper/initrd"],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("bsdtar could not take the kernel from the live image: " + r.stderr.strip()[-200:])
    return k, i


class Machine:
    def __init__(self, folder, disk, live=True, files_port=8088, vars_file=None, memory="6G", tag="m",
                 display=("-vga", "std")):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        self.qmp_path = os.path.join(folder, "qmp.%s" % tag)
        self.serial_path = os.path.join(folder, "serial.%s" % tag)
        self.serial_log = os.path.join(folder, "serial.%s.log" % tag)
        self.vars = vars_file or os.path.join(folder, "vars.fd")
        if not os.path.exists(self.vars):
            shutil.copyfile(VARS, self.vars)
        for p in (self.qmp_path, self.serial_path, self.serial_log):
            if os.path.exists(p):
                os.remove(p)
        if os.path.getsize(plain(disk)) != N_HP * 512:
            raise RuntimeError("the disk is not the HP's size")
        a = ["qemu-system-x86_64", "-machine", "q35", "-accel", "tcg,thread=multi", "-cpu", "IvyBridge",
             "-smp", "4", "-m", memory,
             "-drive", "if=pflash,format=raw,unit=0,readonly=on,file=" + CODE,
             "-drive", "if=pflash,format=raw,unit=1,file=" + plain(self.vars),
             "-display", "none"] + list(display) + [
             "-qmp", "unix:%s,server=on,wait=off" % self.qmp_path,
             "-chardev", "socket,id=s0,path=%s,server=on,wait=off,logfile=%s" % (self.serial_path, self.serial_log),
             "-serial", "chardev:s0",
             "-smbios", "type=1,manufacturer=Hewlett-Packard,product=HP Compaq Elite 8300 SFF",
             "-drive", "if=none,id=hp,format=raw,discard=ignore,file=" + plain(disk),
             "-device", "ide-hd,drive=hp,bus=ide.0,serial=HPTWIN-0009",     # no bootindex: OVMF follows its own list
             "-netdev", "user,id=n0,restrict=on,guestfwd=tcp:10.0.2.4:%d-cmd:nc -N 127.0.0.1 %d" % (files_port, files_port),
             "-device", "e1000e,netdev=n0"]
        if live:
            k, i = live_parts(os.path.join(HERE, "out", "ubuntu"))
            a += ["-device", "qemu-xhci,id=usb", "-kernel", k, "-initrd", i, "-append", CMDLINE,
                  "-drive", "if=none,id=live,format=raw,readonly=on,file=" + plain(ISO),
                  "-device", "usb-storage,bus=usb.0,drive=live,removable=on,serial=LIVE-TWIN-0001"]
        self.err = open(os.path.join(folder, "qemu.%s.err" % tag), "w")
        self.proc = subprocess.Popen(a, stdin=subprocess.DEVNULL, stdout=self.err, stderr=subprocess.STDOUT)
        end = time.time() + 20
        while not os.path.exists(self.qmp_path) and time.time() < end:
            time.sleep(0.2)

    # -- the monitor
    def qmp(self, *cmds):
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(30)
        s.connect(self.qmp_path)
        f = s.makefile("rw")
        json.loads(f.readline())
        out = []
        for c in ({"execute": "qmp_capabilities"},) + cmds:
            f.write(json.dumps(c) + "\n")
            f.flush()
            while True:
                r = json.loads(f.readline())
                if "event" not in r:
                    break
            out.append(r)
        s.close()
        return out[1:]

    def press(self, names):
        self.qmp({"execute": "send-key", "arguments": {"keys": [{"type": "qcode", "data": n} for n in names],
                                                       "hold-time": 60}})
        time.sleep(0.12)

    def type(self, text):
        for c in text:
            if c in SHIFTED:
                self.press(["shift", SHIFTED[c]])
            elif c.isupper():
                self.press(["shift", c.lower()])
            else:
                self.press([KEYS.get(c, c)])

    def shot(self, name):
        path = os.path.join(self.folder, name + ".png")
        self.qmp({"execute": "screendump", "arguments": {"filename": path, "format": "png"}})
        return path

    def reset(self):
        self.qmp({"execute": "system_reset"})

    def alive(self):
        return self.proc.poll() is None

    def serial_bytes(self):
        try:
            with open(self.serial_log, "rb") as fh:
                return fh.read()
        except OSError:
            return b""

    def wait_serial(self, pattern, limit):
        end = time.time() + limit
        while time.time() < end and self.alive():
            if pattern in self.serial_bytes():
                return True
            time.sleep(0.5)
        return pattern in self.serial_bytes()

    def wait_off(self, limit):
        try:
            self.proc.wait(timeout=limit)
            return True
        except subprocess.TimeoutExpired:
            return False

    def stop(self):
        if self.alive():
            try:
                self.qmp({"execute": "quit"})
            except OSError:
                pass
            if not self.wait_off(15):
                self.proc.kill()
                self.proc.wait()
        self.err.close()
