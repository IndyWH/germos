#!/usr/bin/env python3
"""stage9/standin9a.py - a stand-in HP for stage9/checkday.py: a local bash on a pty behind a unix socket,
as stage8's stand-in for hp-helper.py was (never the HP, never a serial port, never a device).

    python3 -B stage9/standin9a.py CONFIG.json

CONFIG: sock, case (a folder of its own), disk (a plain file that stands in for the HP's disk), product, and
optionally kill_install_after (K: the first install is killed after its K-th write, as a cut line and a hung-up
shell would, and the line is cut at the same moment), and busy_checks (B: after an install has started, the next B
checks answer as bootdisk.py does for a disk in use, exit 1, without running it). The HP's tools are on the session's PATH (CASE/hpbin):
the real bash, python3, wget, sha256sum and the rest; stand-ins for sudo (no password; the HP's disk's name
becomes the plain file), lsblk (the HP's one SATA disk and the live USB), findmnt (the live USB at /cdrom),
cat (the product name), pgrep (this session only), systemd-run (the shut-down: the session ends 5 s later) and
efibootmgr (stage9/pretend_efibootmgr.py, its list in CASE/efi.json).

Nothing runs on the line until "login" on the control socket SOCK.ctl (the owner's typed line): then the
login's banner and an interactive bash with a coloured prompt. When no client is connected the session's output
is dropped, as a serial port with no cable drops it. Control commands, one a line: login | cut | status.
"""

import json
import os
import select
import shutil
import signal
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HP_BYTES = 488397168 * 512
LINKS = ("bash", "env", "stty", "mkdir", "sha256sum", "timeout", "tail", "tee", "rm", "ls", "printf", "sleep",
         "true", "false", "head", "id", "wget", "python3", "sync")
BANNER = (b"\r\n\x1b[?2004l\r\nUbuntu 26.04.1 LTS ubuntu ttyS0\r\n\r\nubuntu login: ubuntu (automatic login)\r\n\r\n"
          b"Welcome to \x1b[1mUbuntu 26.04.1 LTS\x1b[0m (GNU/Linux 7.0.0-14-generic x86_64)\r\n\r\n")
PS1 = r"\[\e[01;32m\]ubuntu@ubuntu\[\e[00m\]:\[\e[01;34m\]\w\[\e[00m\]\$ "

TOOL = '''#!%(py)s -B
import json, os, subprocess, sys, time
cfg = json.load(open(%(cfgpath)r))
me, args = %(name)r, sys.argv[1:]
dev = os.path.join(os.sep, "dev", "")
if me == "sudo":
    if args[:1] == ["-n"]:
        args = args[1:]
    args = [cfg["disk"] if a == dev + "sda" else a for a in args]
    if args == ["id", "-u"]:        # root, as on the live Ubuntu (the stand-in itself runs as germos)
        print(0)
        sys.exit(0)
    if args[:3] == ["python3", "bootdisk.py", "install"]:
        open(os.path.join(cfg["case"], "installed"), "w").close()
    b, count = cfg.get("busy_checks", 0), os.path.join(cfg["case"], "busy-count")
    if b and args[:3] == ["python3", "bootdisk.py", "check"] and os.path.exists(os.path.join(cfg["case"], "installed")):
        n = int(open(count).read()) if os.path.exists(count) else 0
        if n < b:       # as bootdisk.py says it when the desktop has the new partition mounted for a moment
            open(count, "w").write("%%d" %% (n + 1))
            print("the disk: %%ssda, a block device 8:0, %%d sectors of 512 bytes" %% (dev, cfg.get("hp_bytes", %(hp)d) // 512))
            print("STOPPED: sda is in use: mounted at /media/ubuntu/GERMOS; sda3 is in use: held by dm-0")
            sys.exit(1)
    k = cfg.get("kill_install_after")
    used = os.path.join(cfg["case"], "killed-once")
    if k and args[:3] == ["python3", "bootdisk.py", "install"] and not os.path.exists(used):
        open(used, "w").close()
        patch = ("import os, signal, sys; sys.path.insert(0, os.getcwd()); import bootdisk\\n"
                 "real, n = bootdisk.Disk.write, [0]\\n"
                 "def w(self, lba, data):\\n"
                 "    real(self, lba, data); n[0] += 1\\n"
                 "    if n[0] == %%d:\\n"
                 "        open(%%r, 'w').close(); time_ = __import__('time'); time_.sleep(0.3); os.kill(os.getpid(), signal.SIGKILL)\\n"
                 "bootdisk.Disk.write = w\\n"
                 "sys.exit(bootdisk.main(sys.argv[1:]))\\n") %% (k, os.path.join(cfg["case"], "cut-now"))
        args = ["python3", "-c", patch] + args[2:]
    os.execvp(args[0], args)
elif me == "lsblk":
    print('NAME="sda" SIZE="%%d" RM="0" TRAN="sata" TYPE="disk"' %% cfg.get("hp_bytes", %(hp)d))
    print('NAME="sdb" SIZE="64023257088" RM="1" TRAN="usb" TYPE="disk"')
    print('NAME="loop0" SIZE="1621032960" RM="0" TRAN="" TYPE="loop"')
elif me == "findmnt":
    print(dev + "sdb1")
elif me == "cat":
    if args == ["/sys/class/dmi/id/product_name"]:
        print(cfg["product"])
    else:
        os.execv(%(cat)r, ["cat"] + args)
elif me == "pgrep":
    os.execv(%(pgrep)r, ["pgrep", "-s", "0"] + args)
elif me == "systemd-run":
    if "poweroff" in " ".join(args):
        print("Running timer as unit: run-u12.timer")
        print("Will run service as unit: run-u12.service")
        with open(os.path.join(cfg["case"], "poweroff"), "w") as fh:
            fh.write("%%f\\n" %% time.time())
    else:
        sys.exit(1)
elif me == "efibootmgr":
    os.execv(sys.executable, [sys.executable, "-B", %(pretend)r] + args)
'''


def build(cfg, cfgpath):
    hb = os.path.join(cfg["case"], "hpbin")
    os.makedirs(hb, exist_ok=True)
    os.makedirs(os.path.join(cfg["case"], "home"), exist_ok=True)
    for t in LINKS:
        real = shutil.which(t)
        if real and not os.path.lexists(os.path.join(hb, t)):
            os.symlink(real, os.path.join(hb, t))
    for t in ("sudo", "lsblk", "findmnt", "cat", "pgrep", "systemd-run", "efibootmgr"):
        with open(os.path.join(hb, t), "w") as fh:
            fh.write(TOOL % {"py": sys.executable, "cfgpath": cfgpath, "name": t, "hp": HP_BYTES,
                             "cat": shutil.which("cat"), "pgrep": shutil.which("pgrep"),
                             "pretend": os.path.join(HERE, "pretend_efibootmgr.py")})
        os.chmod(os.path.join(hb, t), 0o755)


class Standin:
    def __init__(self, cfgpath):
        with open(cfgpath) as fh:
            self.cfg = json.load(fh)
        build(self.cfg, cfgpath)
        self.case = self.cfg["case"]
        self.sock = self.cfg["sock"]
        self.logf = open(os.path.join(self.case, "standin.log"), "a")
        self.master, self.slave = os.openpty()
        self.session = None
        self.client = None
        self.off = False
        for p in (self.sock, self.sock + ".ctl"):
            if os.path.exists(p):
                os.remove(p)
        self.ls = socket.socket(socket.AF_UNIX)
        self.ls.bind(self.sock)
        self.ls.listen(4)
        self.cs = socket.socket(socket.AF_UNIX)
        self.cs.bind(self.sock + ".ctl")
        self.cs.listen(4)

    def log(self, kind, b):
        self.logf.write("%.3f %s %s\n" % (time.time(), kind, repr(b)[2:-1] if isinstance(b, bytes) else b))
        self.logf.flush()

    def kill_session(self):
        if not self.session:
            return
        for sig in (signal.SIGHUP, signal.SIGKILL):
            try:
                os.killpg(self.session, sig)
            except OSError:
                pass
            time.sleep(0.2)
        try:
            os.waitpid(self.session, 0)
        except ChildProcessError:
            pass
        self.log("event", "session ended")
        self.session = None

    def login(self):
        self.kill_session()
        env = {"HOME": os.path.join(self.case, "home"), "PATH": os.path.join(self.case, "hpbin"),
               "TERM": "xterm-256color", "LANG": "C.UTF-8", "PS1": PS1, "USER": "ubuntu",
               "PRETEND_EFI": os.path.join(self.case, "efi.json")}
        pid = os.fork()
        if pid == 0:
            try:
                os.setsid()
                import fcntl
                import termios
                fcntl.ioctl(self.slave, termios.TIOCSCTTY, 0)
                for fd in (0, 1, 2):
                    os.dup2(self.slave, fd)
                os.closerange(3, 1024)
                os.write(1, BANNER)
                os.chdir(env["HOME"])
                os.execve(shutil.which("bash"), ["bash", "--norc", "--noprofile", "-i"], env)
            finally:
                os._exit(127)
        self.session = pid
        self.off = False
        self.log("event", "login")

    def cut(self):
        if self.client:
            self.client.close()
            self.client = None
            self.log("event", "the line cut")

    def control(self, c):
        line = b""
        c.settimeout(5)
        try:
            while not line.endswith(b"\n"):
                b = c.recv(256)
                if not b:
                    break
                line += b
            word = line.decode().strip()
            if word == "login":
                self.login()
            elif word == "cut":
                self.cut()
            c.sendall(json.dumps({"session": bool(self.session), "client": bool(self.client), "off": self.off}).encode() + b"\n")
        except OSError:
            pass
        c.close()

    def loop(self):
        while True:
            for flag, act in (("cut-now", self.cut),):
                p = os.path.join(self.case, flag)
                if os.path.exists(p):
                    os.remove(p)
                    act()
            p = os.path.join(self.case, "poweroff")
            if os.path.exists(p) and not self.off:
                try:
                    at = float(open(p).read())
                except ValueError:
                    at = 0
                if time.time() - at >= 5:
                    os.replace(p, p + ".done")
                    self.log("event", "poweroff")
                    self.kill_session()
                    self.cut()
                    self.off = True
            fds = [self.ls, self.cs, self.master] + ([self.client] if self.client else [])
            r = select.select(fds, [], [], 0.1)[0]
            if self.ls in r:
                c, _ = self.ls.accept()
                if self.client:
                    self.client.close()
                self.client = c
                self.log("event", "client")
            if self.cs in r:
                c, _ = self.cs.accept()
                self.control(c)
            if self.master in r:
                try:
                    b = os.read(self.master, 65536)
                except OSError:
                    b = b""
                if b and self.client:
                    self.log("hp", b)
                    try:
                        self.client.sendall(b)
                    except OSError:
                        self.cut()
            if self.client and self.client in r:
                try:
                    b = self.client.recv(65536)
                except OSError:
                    b = b""
                if not b:
                    self.client.close()
                    self.client = None
                    self.log("event", "client gone")
                elif self.session:
                    self.log("to", b)
                    os.write(self.master, b)


if __name__ == "__main__":
    s = Standin(sys.argv[1])
    signal.signal(signal.SIGTERM, lambda *a: (s.kill_session(), sys.exit(0)))
    try:
        s.loop()
    finally:
        s.kill_session()
