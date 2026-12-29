#!/usr/bin/env python3
"""stage8/hp-helper.py - ring 8d item 25a: the HP day's typist on the serial line.

On the HP day the owner starts it on mlrig with one paste. It types on the HP's live Ubuntu over the serial
cable, and runs the frozen stage8/hp-copy.sh and stage8/hp-flash8d.sh there, unchanged (stage8/plan-8d.md,
"The HP-day tools and their walls" and item 29). The owner types as little as possible: on the HP one line in
each live session, on mlrig only Enter, y and one short word.

  python3 stage8/hp-helper.py PORT before   the opening copy, the wait for go, the flash
  python3 stage8/hp-helper.py PORT after    the closing check, in a fresh live session
  --twin SOCK      in place of PORT: a unix socket that stands in for the HP (the proof). A socket has no
                   speed, so the line's speed is written beside it, in SOCK.baud, for the stand-in to play
                   a port at another speed; the day's folder is then hp8d-day beside the socket.
  --sums FILE      the sums of the four served files (default stage8/HP-8d-SHA256SUMS)
  --from URL       where the HP fetches them (default http://192.168.1.107:8088)
  --product NAME   with --twin only: the product name that stands in for the HP's

PORT comes from the owner's paste; no path of it is spelled here. It refuses to run as root, without a
terminal, or beside a second copy of itself (a lock file in the day's folder, stage8/out/hp8d-day/).

The rules it keeps:
- Its commands are the fixed list C below. Nothing from a file, the network, the HP's output or the owner
  becomes part of a command, except the four sums (and the sums file's own), the card's and the stick's
  device names, the opening copy's name, the folder and tag names it made itself, and the URL; each is
  matched whole against a strict pattern first (Helper.cmd).
- Every command ends with a marker carrying its exit code and a number used once, spelled in two pieces so
  that an echo of the command cannot match it, and a third piece that is empty only in this helper's clean
  shell (no prompt): a marker from a shell with a prompt means a fresh login took the line, a stop (or, at a
  restart, the takeover). No marker in its time: stop, and send nothing more, not even Enter. Nothing is ever
  sent again, with one exception: at a restart with a script noted as running, the read-only look `running`
  is sent again with a new number each minute until an answer comes, 20 minutes at most (sudo-rs takes what
  comes on the line for the script it runs, so a look sent meanwhile can be lost). Every command but the two
  scripts gets its input from the null device;
  the scripts' output also goes to a file on the HP, and their own exit code is written to a file beside it
  (TAG.rc, inside the pipe, before tee) and read back; no file or an empty one is a stop, never a 0. (Not
  PIPESTATUS: in bash 5.3.20 it reads empty in a shell that inherited PROMPT_COMMAND from its environment.)
- Started again after a stop or a lost line, it first asks the HP what still runs; a script still running
  is waited for, and its kept output's last lines are shown before anything else. It never starts a script
  beside a running one, and never runs a script again by itself. With no script noted as running, a line
  that does not answer, or answers from a fresh login, is not a stop: it asks for the line again (step 2),
  or takes the fresh login over by itself.
- Rounds: a before that has come to its very end closes its round; the next before begins a new one and
  makes a new opening copy. The last opening copy made is kept for after until a new one is made.
- The opening copy's name and sums go to the log and the state file only, never to the owner's screen.
- The last words (item 25b): at 9600 baud the HP's tty drops what it has not sent when its shell ends. So the
  log-out sends its marker, sleeps 2 s, then exits; the shut-down is ordered 5 s ahead; and after either, no
  answer is no stop (the line counts as lost). What is done is written down when it is done: passed when the
  PASSED line is read, the round closed when the stick is out.
- A COPY card locked against writing (hp-copy.sh's own words) is no end: the owner unlocks it, the reader goes
  and comes, and the script runs again; the third lock in one run is a stop.
- A script's stop is the helper's stop: sync on the HP, the script's own lines from STOPPED on, and one plain
  line of what the owner does now.
- What comes from the HP is cleaned of escape and control characters before it is printed. Everything, both
  ways, goes to one log a run in the day's folder, with times.
Standard library only.
"""

import argparse
import datetime
import errno
import fcntl
import hashlib
import json
import os
import re
import secrets
import select
import signal
import socket
import stat
import sys
import termios
import time
import unicodedata
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.join(HERE, "out", "hp8d-day")
SUMS_DEFAULT = os.path.join(HERE, "HP-8d-SHA256SUMS")
FROM_DEFAULT = "http://192.168.1.107:8088"
SERVED = ("hp-copy.sh", "hp-flash8d.sh", "copy8d.py", "stick.img")
IN_REPO = ("hp-copy.sh", "hp-flash8d.sh", "copy8d.py")
PRODUCT = "HP Compaq Elite 8300"
HP_BYTES = 488397168 * 512
LABEL = "GMCOPY8D"
MOUNT = "/run/media/root/" + LABEL
LOGIN = "sudo systemd-run agetty -a ubuntu ttyS0"
QUESTION = "Type y and press Enter to erase it and write GermOS's image on it:"
BAUD = {9600: termios.B9600, 115200: termios.B115200}
SCRIPT_LIMIT = 10 * 60      # the opening, the closing, and the flash after its y
LOOK_EVERY = 60             # at a restart with a script noted: the look sent again, with a new number, each minute
LOOK_FOR = 20 * 60          # ... for 20 minutes at most
OLD_ROUND = 3 * 3600        # an open round begun longer ago than this is not carried on without a word
WAIT_RUNNING = 15 * 60      # the longest wait for a script that still runs (resume and wait_scripts alike)
LOGIN_SEEN = re.compile(r"\(automatic login\)|^Ubuntu [0-9][0-9.]* .*ttyS0\s*$", re.M)
SAME = ("It does not look like a boot stick", "With no model and no serial number", "lsblk could not read")
OWN_WORDS = {"It does not look like a boot stick": "The HP says this stick does not look like a boot stick: what is on it "
                                                   "will be lost.",
             "With no model and no serial number": "The HP says this stick has no model and no serial number: it is known "
                                                   "only by its size and the socket it is in.",
             "lsblk could not read": "The HP could not read this stick's model or serial number."}

HEX64 = re.compile(r"[0-9a-f]{64}\Z")
DISK = re.compile(r"sd[a-z]{1,2}\Z")
PART = re.compile(r"sd[a-z]{1,2}[1-9][0-9]?\Z")
COPY = re.compile(r"opening-8d-[0-9]{8}-[0-9]{6}(-[0-9]{1,3})?\.gmc\Z")
FOLDER = re.compile(r"hp8d-[0-9a-f]{12}\Z")
TAG = re.compile(r"(opening|closing|flash)-[0-9a-f]{8}\Z")
OCTET = r"(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])"
URL = re.compile(r"http://" + OCTET + r"(?:\." + OCTET + r"){3}:[1-9][0-9]{0,4}\Z")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b\n]*(?:\x07|\x1b\\)?|\x1b[P^_X][^\x1b\n]*(?:\x1b\\)?"
                  r"|\x1b[@-Z\\-_]|\x1b")
PAIR = re.compile(r'([A-Z:-]+)="([^"]*)"')

NULL_IN = " <" + os.path.join(os.sep, "dev", "null")


def devpath(name):
    return os.path.join(os.sep, "dev", name)


# The commands: the only text this helper ever sends to the HP, bar the three takeover lines, the answer to
# the flash's question (y or n), the bare Enter and Ctrl-U while it waits for the login, and the logout.
C = {
    "clean": '[ -z "$PS1" ] && ! shopt -oq emacs && ! shopt -oq vi',
    "sudo": "sudo -n id -u",
    "cdrom": "findmnt -n -o SOURCE --mountpoint /cdrom",
    "disks": "lsblk -d -b -n -P -o NAME,SIZE,RM,TRAN,TYPE",
    "product": "cat /sys/class/dmi/id/product_name",
    "running": "pgrep -a -f 'bash hp-(copy|flash8d)[.]sh'",
    "have": "[ -d ~/{folder} ]",
    "new": "cd ~ && mkdir -m 700 {folder}",
    "fetch": "cd ~/{folder} && timeout 300 wget -q --tries=1 --timeout=30 -O {name} {url}/{name}",
    "sums": ("cd ~/{folder} && printf '%s  %s\\n' {s0} hp-copy.sh {s1} hp-flash8d.sh {s2} copy8d.py {s3} stick.img "
             "{s4} SHA256SUMS > mlrig.sha256 && sha256sum -c mlrig.sha256"),
    "blocks": "lsblk -b -n -P -o NAME,LABEL,TYPE,RM,TRAN,SIZE,MOUNTPOINT",
    "mount": "sudo -n udisksctl mount --no-user-interaction -b {dev}",
    "list": "sudo -n ls -1bA -- " + MOUNT,
    "stat": "sudo -n stat -c '%s %y' -- " + MOUNT + "/{name}",
    "opening": ("cd ~/{folder} && {{ sudo -n bash hp-copy.sh --opening " + MOUNT +
                "; echo $? > {tag}.rc; }} 2>&1 | tee -a {tag}.out"),
    "closing": ("cd ~/{folder} && {{ sudo -n bash hp-copy.sh --closing " + MOUNT + "/{name}" +
                "; echo $? > {tag}.rc; }} 2>&1 | tee -a {tag}.out"),
    "flash": ("cd ~/{folder} && {{ sudo -n bash hp-flash8d.sh stick.img"
              "; echo $? > {tag}.rc; }} 2>&1 | tee -a {tag}.out"),
    "tail": "tail -n 80 ~/{folder}/{tag}.out",
    "rc": "cat ~/{folder}/{tag}.rc",
    "sync": "sudo -n sync",
    # Ordered 5 s ahead, so that the answer leaves the line first: at 9600 baud the HP's tty drops what it has not sent
    # when its shell ends. A timer's accuracy is 1 min unless it is set. (Checked by the operator on systemd 263; to be
    # proven on the HP. Its two "Running timer ..." lines go to the log only.)
    "poweroff": ("sudo -n systemd-run --on-active=5 --timer-property=AccuracySec=1s /usr/bin/systemctl poweroff "
                 "--check-inhibitors=no"),
}
SCRIPTS = ("opening", "closing", "flash")
TAKEOVER = ("exec env TERM=dumb bash --norc --noprofile --noediting",
            "stty -echo clocal -hupcl; PS1=; PS2=; unset PROMPT_COMMAND")
WHAT = {"opening": "the opening copy", "closing": "the closing check", "flash": "the write of the GermOS stick"}
ASK_WHAT = {"clean": "to show its line is clean", "sudo": "whether sudo gives root", "cdrom": "about the live USB",
            "disks": "for its disks", "product": "for its name", "running": "what still runs there",
            "have": "for the folder of fetched files", "new": "to make a folder", "fetch": "to fetch a file",
            "sums": "to check the fetched files", "blocks": "for its disks and sticks", "mount": "to open the card",
            "list": "for the card's files", "stat": "for a copy's size and date", "tail": "for a script's last lines",
            "rc": "for a script's end", "sync": "to write everything out", "poweroff": "to shut down",
            "logout": "to log out", "opening": "to make the opening copy", "closing": "to make the closing check",
            "flash": "to write the GermOS stick"}

TELL = "Stop here and tell Claude what this screen shows. Type nothing on the HP."
AT_QUESTION = "Nothing was written to the stick: the HP still waits at its question."
LOCK_WORDS = "is on a stick that is locked against writing"     # hp-copy.sh's copy_stick_at, --opening and --closing
PLAIN = {
    "opening": "Leave the HP as it is. Tell Claude.",
    "closing": "Leave the HP and the card as they are. Tell Claude.",
    "flash": ("Do what the HP's lines above ask, but type nothing on the HP. Then start this helper again here. If "
              "they say to tell the orchestrator, tell Claude."),
}


class Stop(Exception):
    """The helper's stop: why, then the lines after it (the last one is what the owner does now)."""

    def __init__(self, why, after=(TELL,), verdict=None):
        super().__init__(why)
        self.after = list(after)
        self.verdict = verdict      # the closing's own last line, said with the stop


class Locked(Exception):
    """hp-copy.sh stopped because the COPY card is locked against writing: the owner can mend it."""


class Fresh(Stop):
    """A marker from a shell with a prompt: a fresh login took the line (the line was typed again on the HP)."""


class LineLost(Exception):
    pass


class Silent(Exception):
    """No marker in time for the one look that may be sent again."""


def term_call(fn, *a):
    """termios on the real port: EINTR is tried again; any other error is a lost line."""
    while True:
        try:
            return fn(*a)
        except termios.error as exc:
            if exc.args and exc.args[0] == errno.EINTR:
                continue
            raise LineLost()


def first_up(s):
    """The first letter raised, and nothing else lowered (str.capitalize would write GermOS as germos)."""
    return s[:1].upper() + s[1:]


def stamp():
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]


def clean(b):
    """Bytes from the HP as text: escape sequences, carriage returns and every control character gone."""
    t = b.decode("utf-8", "replace").replace("\r", "")
    t = ANSI.sub("", t)
    return "".join(ch for ch in t if ch in "\n\t" or (unicodedata.category(ch)[0] != "C" and ch != "�"))


def readable(b):
    t = ANSI.sub("", b.decode("utf-8", "replace"))
    if len(t) < 4:
        return False
    good = sum(1 for ch in t if ch in "\r\n\t" or " " <= ch <= "~")
    return good >= 0.85 * len(t) and sum(1 for ch in t if ch.isalpha()) >= 3


def pairs(out):
    """lsblk -P lines as dicts."""
    return [dict(PAIR.findall(l)) for l in out.split("\n") if PAIR.search(l)]


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class Line:
    """The serial port (raw, CLOCAL, opened non-blocking first so a missing DCD cannot hold the open; chart.py's
    way), or with --twin the stand-in's unix socket."""

    def __init__(self, h, port=None, twin=None):
        self.h = h
        self.twin = twin
        self.speed = None
        if twin:
            self.sock = socket.socket(socket.AF_UNIX)
            self.sock.connect(twin)
            self.fd = self.sock.fileno()
        else:
            self.sock = None
            fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
            fcntl.ioctl(fd, termios.TIOCEXCL)
            self.fd = fd
            self.set_speed(9600)
            fcntl.fcntl(fd, fcntl.F_SETFL, fcntl.fcntl(fd, fcntl.F_GETFL) & ~os.O_NONBLOCK)

    def set_speed(self, baud):
        if self.twin:
            tmp = self.twin + ".baud.tmp"
            with open(tmp, "w") as fh:
                fh.write("%d\n" % baud)
            os.replace(tmp, self.twin + ".baud")
        else:
            a = term_call(termios.tcgetattr, self.fd)
            a[0] = 0
            a[1] = 0
            a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
            a[3] = 0
            a[4] = a[5] = BAUD[baud]
            cc = list(a[6])
            cc[termios.VMIN] = 1
            cc[termios.VTIME] = 0
            a[6] = cc
            term_call(termios.tcsetattr, self.fd, termios.TCSANOW, a)
        self.speed = baud
        self.h.log("line", "speed %d" % baud)

    def read(self, t):
        r = select.select([self.fd], [], [], max(0.0, t))[0]
        if not r:
            return b""
        try:
            b = self.sock.recv(65536) if self.sock else os.read(self.fd, 65536)
        except OSError:
            b = b""
        if not b:
            raise LineLost()
        self.h.log("hp", repr(b)[2:-1])
        return b

    def send(self, b):
        self.h.log("to", repr(b)[2:-1])
        for i in range(0, len(b), 64):
            part = b[i:i + 64]
            try:
                if self.sock:
                    self.sock.sendall(part)
                else:
                    while part:
                        try:
                            part = part[os.write(self.fd, part):]
                        except InterruptedError:
                            continue
            except OSError:
                raise LineLost()
            time.sleep(0.005)
        if not self.sock:
            term_call(termios.tcdrain, self.fd)

    def close(self):
        try:
            if self.sock:
                self.sock.close()
            else:
                try:
                    fcntl.ioctl(self.fd, termios.TIOCNXCL)      # the port given back: the next start may open it
                except OSError:
                    pass
                os.close(self.fd)
        except OSError:
            pass


class Helper:
    def __init__(self, a):
        self.a = a
        self.mode = a.mode
        self.day = os.path.join(os.path.dirname(os.path.abspath(a.twin)), "hp8d-day") if a.twin else DAY
        self.product = a.product if a.twin and a.product else PRODUCT
        self.logf = None
        self.line = None
        self.inbuf = b""
        self.used = set()
        self.inflight = None
        self.sending = False
        self.deferred = False
        self.at_question = False
        self.final = None
        self.card = None
        self.card_disk = None
        self.stick = None
        self.state = {}
        self.statef = os.path.join(self.day, "state.json")

    # -- the log and the screen
    def log(self, kind, text):
        if self.logf:
            try:
                self.logf.write("%s %-6s %s\n" % (stamp(), kind, text))
                self.logf.flush()
            except OSError:
                pass

    def out(self, text):
        try:
            sys.stdout.write(text)
            sys.stdout.flush()
        except (OSError, ValueError):
            pass

    def say(self, *lines, bell=False):
        self.out("\n" + "".join(l + "\n" for l in lines) + ("\a" if bell else ""))
        for l in lines:
            self.log("say", l)
        if bell:
            self.log("say", "(bell)")

    def show(self, line):
        self.out("    " + line + "\n")
        self.log("show", line)

    # -- the state kept for a restart and for after
    def load(self):
        try:
            with open(self.statef, encoding="utf-8") as fh:
                st = json.load(fh)
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            raise Stop("the day's state file does not read", ["Tell Claude. Type nothing on the HP."])
        ok = isinstance(st, dict)
        ok = ok and st.get("line") in (None, "taken", "free", "lost") and st.get("speed") in (None, 9600, 115200)
        ok = ok and (st.get("folder") is None or bool(FOLDER.fullmatch(str(st.get("folder")))))
        rd = st.get("round") if ok else None
        if rd is not None:
            ok = ok and isinstance(rd, dict) and all(isinstance(rd.get(k), bool) for k in ("opened", "go", "flash"))
        r = st.get("running") if ok else None
        if r is not None:
            ok = ok and isinstance(r, dict) and r.get("what") in SCRIPTS and bool(TAG.fullmatch(str(r.get("tag"))))
            ok = ok and (r.get("name") is None or bool(COPY.fullmatch(str(r.get("name")))))
        o = st.get("opening") if ok else None
        if o is not None:
            ok = ok and isinstance(o, dict) and bool(COPY.fullmatch(str(o.get("name"))))
            ok = ok and bool(HEX64.fullmatch(str(o.get("data")))) and bool(HEX64.fullmatch(str(o.get("file"))))
        if not ok:
            raise Stop("the day's state file holds something this helper did not write", ["Tell Claude. Type nothing on the HP."])
        return st

    def save(self):
        tmp = self.statef + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.state, fh, indent=1)
        os.replace(tmp, self.statef)

    # -- the owner's keys
    def flush_keys(self):
        termios.tcflush(0, termios.TCIFLUSH)
        self.log("key", "(anything typed before this was thrown away)")

    def read_owner(self):
        """One line typed on mlrig; the line from the HP is read meanwhile."""
        while True:
            fds = [0] + ([self.line.fd] if self.line else [])
            r = select.select(fds, [], [], 1.0)[0]
            if self.line and self.line.fd in r:
                self.inbuf += self.line.read(0)
            if 0 in r:
                b = os.read(0, 4096)
                if not b:
                    raise Stop("the keyboard on mlrig gave no more input", ["Start this helper again here. Type nothing on the HP."])
                t = b.decode("utf-8", "replace").strip()
                self.log("key", repr(t))
                return t

    # -- the commands
    def cmd(self, key, **kw):
        for k, v in kw.items():
            v = str(v)
            ok = {"folder": FOLDER.fullmatch(v), "tag": TAG.fullmatch(v), "url": URL.fullmatch(v),
                  "name": COPY.fullmatch(v) or (key == "fetch" and v in SERVED + ("SHA256SUMS",)),
                  "dev": v.startswith(devpath("")) and (DISK.fullmatch(v[len(devpath("")):]) or
                                                         PART.fullmatch(v[len(devpath("")):])),
                  }.get(k, HEX64.fullmatch(v) if k in ("s0", "s1", "s2", "s3", "s4") else None)
            if not ok:
                raise Stop("a value for a command did not match its pattern, so it was not sent")
        return C[key].format(**kw)

    def number(self):
        while True:
            n = secrets.token_hex(4)
            if n not in self.used:
                self.used.add(n)
                return n

    def send(self, b):
        self.sending = True
        try:
            self.line.send(b)
        finally:
            self.sending = False
        if self.deferred:
            raise KeyboardInterrupt()

    def run(self, key, limit, stream=False, ask=False, silent=False, **kw):
        """One command, sent once; its output (cleaned) and exit code. No marker in time: a stop."""
        c = self.cmd(key, **kw)
        n = self.number()
        tail = "" if key in SCRIPTS else NULL_IN
        # The marker's third piece is empty in this helper's clean shell (PS1 empty) and " X" in any shell with a
        # prompt, so a fresh login on the line is seen at once.
        text = "{ " + c + "\n}" + tail + "; printf '\\n@@%s %s%s\\n' END-" + n + ' $? "${PS1:+ X}"\n'
        end = re.compile(r"@@END-" + n + r" ([0-9]{1,3})( X)?\n")
        self.inbuf = b""
        self.inflight = key
        self.send(text.encode())
        deadline = time.monotonic() + limit
        shown = 0
        asked = False
        while True:
            t = clean(self.inbuf)
            m = end.search(t)
            body = t[:m.start()] if m else t
            if stream:
                ls = body.split("\n")
                done = ls if m else ls[:-1]
                for l in done[shown:]:
                    if l.strip():
                        self.show(l)
                shown = max(shown, len(done))
            if m:
                self.inflight = None
                rc = int(m.group(1))
                self.log("end", "%s exit %d%s" % (key, rc, ", from a shell with a prompt" if m.group(2) else ""))
                if m.group(2):
                    raise Fresh("a fresh login took the HP's line (was the line typed again on the HP?), and what "
                                "ran in the old one was ended",
                                ["Start this helper again here: it takes the fresh login over by itself. Type nothing "
                                 "more on the HP."])
                return rc, body
            if key in SCRIPTS and LOGIN_SEEN.search(body):
                raise Fresh("a fresh login took the HP's line while %s ran (was the line typed again on the HP?), and "
                            "the script was ended" % WHAT[key],
                            ["Start this helper again here: it takes the fresh login over by itself. Type nothing "
                             "more on the HP."])
            if ask and not asked and any(QUESTION in l for l in body.split("\n")[:-1]):
                asked = True
                self.send(self.answer(body))
                deadline = time.monotonic() + SCRIPT_LIMIT
            left = deadline - time.monotonic()
            if left <= 0:
                if silent:
                    raise Silent()
                if key in SCRIPTS:
                    raise Stop("%s did not end on the HP in time. Nothing more was sent to it, not even Enter" % WHAT[key],
                               ["Check the SERIAL CABLE at both ends, then start this helper again here."])
                if not self.state.get("running"):
                    self.state["line"] = "lost"     # the next start asks for the line again
                    self.save()
                raise Stop("the HP did not answer in time when it was asked %s. Nothing more was sent to it, not even "
                           "Enter" % ASK_WHAT.get(key, "something"),
                           ["Check the SERIAL CABLE at both ends, and look at the HP's screen. Then tell Claude what "
                            "this screen shows. Type nothing on the HP."])
            self.inbuf += self.line.read(min(0.5, left))

    def answer(self, body=""):
        warn = [OWN_WORDS[w] for w in SAME if w in body]     # hp-flash8d.sh's show_stick warnings, said again
        self.at_question = True
        self.say(*(warn + ["Look at the lines above. Do they say: a GermOS stick? Then type y and press Enter. Anything else stops."]), bell=True)
        self.flush_keys()
        t = self.read_owner()
        self.at_question = False
        return b"y\n" if t == "y" else b"n\n"

    def quiet(self, t, limit):
        end = time.monotonic() + limit
        last = time.monotonic()
        while time.monotonic() < end and time.monotonic() - last < t:
            if self.line.read(0.1):
                last = time.monotonic()

    # -- step 1: mlrig's side, before a word to the owner
    def mlrig_checks(self):
        a = self.a
        if a.twin:
            try:
                ok = stat.S_ISSOCK(os.stat(a.twin).st_mode)
            except OSError:
                ok = False
            if not ok:
                return "the stand-in's socket is not there"
        else:
            try:
                st = os.stat(a.port)
            except OSError:
                return "the serial adapter named in the paste is not there (is its cable plugged in?)"
            if not stat.S_ISCHR(st.st_mode):
                return "what the paste names is not a serial adapter"
            if not os.access(a.port, os.R_OK | os.W_OK):
                return "this login may not open the serial adapter"
        if not URL.fullmatch(a.url):
            return "the address to fetch from is not of the form http://A.B.C.D:PORT"
        try:
            with open(a.sums, "rb") as fh:
                raw = fh.read()
        except OSError:
            return "the sums file does not read"
        sums = {}
        for l in raw.decode("ascii", "replace").split("\n")[:-1] if raw.endswith(b"\n") else [None]:
            m = re.fullmatch(r"([0-9a-f]{64}) [ *]([A-Za-z0-9._-]+)", l or "")
            if not m or m.group(2) in sums:
                return "the sums file is not four plain lines of a sum and a name"
            sums[m.group(2)] = m.group(1)
        if sorted(sums) != sorted(SERVED):
            return "the sums file does not list exactly the four served files"
        for f in IN_REPO:
            try:
                got = sha_file(os.path.join(HERE, f))
            except OSError:
                return "the repo's %s does not read" % f
            if got != sums[f]:
                return "the repo's %s is not the one in the sums file" % f
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(a.url + "/SHA256SUMS", timeout=10) as r:
                served = r.read(65536)
        except (OSError, ValueError):
            return "the served folder does not answer"
        if served != raw:
            return "the served folder's SHA256SUMS is not the same as the sums file"
        self.sums = [sums[f] for f in SERVED] + [hashlib.sha256(raw).hexdigest()]
        try:
            self.line = Line(self, a.port, a.twin)
        except OSError:
            self.line = None
            return "the line to the HP could not be opened"
        return None

    # -- step 2: the login, or the shell left from an earlier run
    def login(self):
        self.line.set_speed(9600)
        self.say("On the HP, press Ctrl+Alt+T. Then type this line, and press Enter:", "", "    " + LOGIN, bell=True)
        self.find_speed()
        self.say("The HP answered.")
        self.takeover()

    def takeover(self):
        self.send(b"\x15\n")
        self.quiet(1.0, 10)
        for l in TAKEOVER:
            self.send(l.encode() + b"\n")
            self.quiet(1.0, 10)
        try:
            rc, _ = self.run("clean", 20)
        except Fresh:
            rc = 1
        if rc != 0:
            raise Stop("the HP's line did not settle (was the line typed twice?)",
                       ["On the HP, close the terminal. Then start this helper again here; it asks for the line again."])
        self.state["line"] = "taken"
        self.state["speed"] = self.line.speed
        self.save()

    def find_speed(self):
        speeds = (9600, 115200)
        recent = b""
        last = None
        since = time.monotonic()
        while True:
            b = self.line.read(0.5)
            now = time.monotonic()
            if b:
                recent = (recent + b)[-8000:]
                last = now
            if recent and readable(recent[-2000:]):
                if now - last >= 1.5:
                    return
                continue
            garbage = len(recent) >= 24
            if garbage or now - since >= (15 if self.line.speed == 9600 else 5):
                self.line.set_speed(speeds[1 - speeds.index(self.line.speed)])
                recent = b""
                since = time.monotonic()
                self.send(b"\x15\n")

    def resume(self):
        """The shell an earlier run left: "ok"; "login" when nothing answers and no script is noted as running;
        "fresh" when a fresh login answers instead (the owner restarted the HP and typed the line)."""
        st = self.state
        running = bool(st.get("running"))
        self.line.set_speed(st["speed"])
        self.say("This helper ran before. Asking the HP what still runs.")
        self.quiet(0.5, 3)
        if running:
            # The one thing ever sent again: this read-only look, with a new number each minute, 20 minutes at most.
            # (sudo-rs takes what comes on the line for the script it runs, so a look sent meanwhile can be lost.)
            began = time.monotonic()
            told = False
            while True:
                try:
                    rc, out = self.run("running", LOOK_EVERY, silent=True)
                    break
                except Fresh:
                    self.log("note", "a fresh login answers on the line, with a script noted as running")
                    return "fresh"
                except Silent:
                    self.log("note", "no answer to the look in %d s" % LOOK_EVERY)
                    if not told:
                        told = True
                        self.say("No answer yet: a script may still be running on the HP. The helper asks again each "
                                 "minute, for 20 minutes at most.", "If the HP was restarted, type this line on it again:",
                                 "", "    " + LOGIN, bell=True)
                    if time.monotonic() - began >= LOOK_FOR:
                        raise Stop("the HP gave no answer for 20 minutes",
                                   ["Check the SERIAL CABLE at both ends, then start this helper again here."])
        else:
            try:
                rc, out = self.run("running", 20)
            except Fresh:
                self.log("note", "a fresh login answers on the line")
                return "fresh"
            except Stop:
                self.log("note", "no answer on the line, and no script noted as running: back to the login")
                return "login"
        began = time.monotonic()
        while rc == 0:
            if time.monotonic() - began >= WAIT_RUNNING:
                raise Stop("a script still runs on the HP after 15 minutes",
                           ["A script still runs on the HP and does not end. Restart the HP, then start this helper "
                            "again here."])
            self.say("A script still runs on the HP. Waiting for its end; nothing else is sent meanwhile.")
            for l in out.split("\n"):
                if l.strip():
                    self.log("note", "still runs: " + l)
            t = time.monotonic()
            while time.monotonic() - t < 15:
                self.inbuf += self.line.read(0.5)
            rc, out = self.run("running", 30)
        try:
            rc, _ = self.run("clean", 20)
        except Fresh:
            rc = 1
        if rc != 0:
            self.log("note", "the line answers, but not from this helper's clean shell: a fresh login")
            return "fresh"
        return "ok"

    def wait_scripts(self):
        """A script noted as running: a hung-up line may leave it running for a while. Look in the clean shell, and
        wait as long as one runs, 15 minutes at most: no script is ever started beside a running one."""
        began = time.monotonic()
        told = False
        while True:
            rc, out = self.run("running", 30)
            if rc != 0:
                return
            if not told:
                told = True
                self.say("A script still runs on the HP. Waiting for its end; nothing else is sent meanwhile.")
            for l in out.split("\n"):
                if l.strip():
                    self.log("note", "still runs: " + l)
            if time.monotonic() - began >= WAIT_RUNNING:
                raise Stop("a script still runs on the HP after 15 minutes",
                           ["A script still runs on the HP and does not end. Restart the HP, then start this helper "
                            "again here."])
            self.wait(15)

    AGAIN = {"opening": "the opening copy is made again in this round",
             "closing": "the closing check is made again in this round",
             "flash": "the GermOS stick is asked for again, and written again"}

    def recover(self):
        """A script started by an earlier run, whose end this helper did not see: its last lines first. The HP
        restarted (the folder gone), or the script ended without its exit code: it is simply run again in this round
        (hp-copy.sh never reuses a copy's name, nor a .part or .bad one, and copy8d.py writes under .part until the
        copy is whole; hp-flash8d.sh asks its question again)."""
        st = self.state
        r = st["running"]
        rc, _ = self.run("have", 20, folder=st["folder"])
        if rc != 0:
            st["running"] = None
            self.save()
            self.say("The HP was restarted, so %s." % self.AGAIN[r["what"]])
            return
        rc, out = self.run("tail", 120, folder=st["folder"], tag=r["tag"])
        self.say("What the HP kept of the last run of %s, its last lines:" % WHAT[r["what"]])
        for l in out.split("\n"):
            if l.strip():
                self.show(l)
        rc2, code = self.run("rc", 30, folder=st["folder"], tag=r["tag"])
        code = code.strip()
        st["running"] = None
        self.save()
        if rc2 != 0 or not re.fullmatch(r"[0-9]{1,3}", code):
            # A script whose line was hung up may lose its output's last lines or its exit code though it did its work.
            self.say("The end of %s was not seen on the HP (its last lines are above), so %s."
                     % (WHAT[r["what"]], self.AGAIN[r["what"]]))
            return
        if int(code) != 0:
            self.script_stop(r["what"], out)
        self.succeeded(r["what"], out)

    # -- step 3: the walls
    def walls(self):
        self.say("Checking that this is the HP.")
        not_hp = ["Nothing was done on this computer. Tell Claude."]
        rc, out = self.run("sudo", 30)
        if rc != 0 or out.strip() != "0":
            raise Stop("on this computer, sudo does not give root without a password", not_hp)
        rc, out = self.run("cdrom", 30)
        if rc != 0 or not out.strip():
            raise Stop("the live USB is not where Ubuntu keeps it: the computer was not started from it in the usual way",
                       not_hp)
        rc, out = self.run("disks", 30)
        fixed = [d for d in pairs(out) if d.get("TYPE") == "disk" and d.get("TRAN") == "sata" and d.get("RM") == "0"]
        if rc != 0 or len(fixed) != 1:
            raise Stop("this computer has %d fixed SATA disks, not the HP's one" % len(fixed), not_hp)
        if fixed[0].get("SIZE") != str(HP_BYTES) or not DISK.fullmatch(fixed[0].get("NAME", "")):
            raise Stop("this computer's SATA disk is not the HP's size", not_hp)
        rc, out = self.run("product", 30)
        name = out.strip()
        if rc != 0 or not name.startswith(self.product):
            raise Stop("this computer calls itself %r, not %s" % (name[:60], self.product), not_hp)
        self.say("This is the HP.")

    # -- step 4: the files
    def folder(self):
        st = self.state
        sums = dict(("s%d" % i, s) for i, s in enumerate(self.sums))
        if st.get("folder"):
            rc, _ = self.run("have", 20, folder=st["folder"])
            if rc == 0 and self.files_ok(st["folder"], sums):
                self.say("The files on the HP are still right.")
                return
            if rc == 0:     # an earlier fetch that did not finish (a lost line, a fresh login): fetched again
                self.log("note", "the files fetched earlier do not all check: they are fetched again, into a new folder")
        f = "hp8d-" + secrets.token_hex(6)
        rc, _ = self.run("new", 20, folder=f)
        if rc != 0:
            raise Stop("the HP could not make a folder for the files")
        st["folder"] = f
        self.save()
        self.say("Fetching the files from mlrig.")
        for name in SERVED + ("SHA256SUMS",):
            rc, _ = self.run("fetch", 330, folder=f, name=name, url=self.a.url)
            if rc != 0:
                raise Stop("the HP could not fetch a file from mlrig",
                           ["Check the network cable, then start this helper again here. Type nothing on the HP."])
        self.check_files(f, sums)
        self.say("The files on the HP are right.")

    def files_ok(self, f, sums):
        """The folder kept from an earlier run: every file checks against the helper's own sums."""
        rc, out = self.run("sums", 180, folder=f, **sums)
        oks = [l.strip() for l in out.split("\n")]
        return rc == 0 and all(name + ": OK" in oks for name in SERVED + ("SHA256SUMS",))

    def check_files(self, f, sums):
        """The files just fetched: a mismatch is a stop."""
        rc, out = self.run("sums", 180, folder=f, **sums)
        oks = [l.strip() for l in out.split("\n")]
        if rc != 0 or any(name + ": OK" not in oks for name in SERVED + ("SHA256SUMS",)):
            raise Stop("a file on the HP does not match mlrig's copy, so nothing is run there")

    # -- the card
    def blocks(self):
        rc, out = self.run("blocks", 30)
        if rc != 0:
            raise Stop("the HP could not list its disks")
        return pairs(out)

    def card_in(self, asked=False):
        if not asked:
            self.say("Put the COPY CARD in the HP. If it is in already, take the whole reader out and put it back.",
                     bell=True)
        while True:
            ents = self.blocks()
            cards = [e for e in ents if e.get("LABEL") == LABEL]
            if len(cards) > 1:
                raise Stop("%d disks labelled as the copy card are in the HP; it must be one" % len(cards),
                           ["Take every card reader and stick out of the HP but the live USB, then start this helper "
                            "again here."])
            if cards:
                c = cards[0]
                break
            self.wait(3)
        name = c.get("NAME", "")
        if not (PART.fullmatch(name) or DISK.fullmatch(name)):
            raise Stop("the copy card's name on the HP is not a USB disk's name")
        disk = re.sub(r"[0-9]+\Z", "", name)
        top = [e for e in ents if e.get("NAME") == disk]
        if not top or top[0].get("RM") != "1" or top[0].get("TRAN") != "usb":
            raise Stop("the copy card is not on a removable USB disk")
        self.card, self.card_disk = name, disk
        if c.get("MOUNTPOINT") == "":
            rc, _ = self.run("mount", 60, dev=devpath(name))
            if rc != 0:
                raise Stop("the HP could not open the copy card")
        elif c.get("MOUNTPOINT") != MOUNT:
            raise Stop("the copy card is open in another place on the HP",
                       ["Take the COPY CARD READER out and put it back, then start this helper again here."])
        now = [e for e in self.blocks() if e.get("NAME") == name]
        if not now or now[0].get("MOUNTPOINT") != MOUNT:
            raise Stop("the copy card did not open where the scripts expect it")
        self.say("The COPY CARD is in.")

    def card_out(self):
        def there(ents):
            return any(e.get("LABEL") == LABEL or (self.card_disk and e.get("NAME") == self.card_disk) for e in ents)
        if not there(self.blocks()):
            return
        self.say("Take the COPY CARD READER out of the HP, with the card in it.", bell=True)
        while there(self.blocks()):
            self.wait(3)
        self.say("The card reader is out.")

    def wait(self, t):
        end = time.monotonic() + t
        while time.monotonic() < end:
            self.inbuf += self.line.read(min(0.5, end - time.monotonic()))

    # -- the scripts
    def start(self, what, **kw):
        st = self.state
        tag = what + "-" + secrets.token_hex(4)
        st["running"] = dict({"what": what, "tag": tag}, **kw)
        if what == "closing":
            st.pop("passed", None)      # only this closing's own PASSED line puts it back
        self.save()
        limit = 15 * 60 if what == "flash" else SCRIPT_LIMIT     # the flash: then SCRIPT_LIMIT from its y
        rc, out = self.run(what, limit, stream=True, ask=(what == "flash"), folder=st["folder"], tag=tag, **kw)
        self.log("note", "the pipe's own exit (tee's) %d; the script's is read from its file" % rc)
        rc2, code = self.run("rc", 30, folder=st["folder"], tag=tag)
        code = code.strip()
        st["running"] = None
        self.save()
        if rc2 != 0 or not re.fullmatch(r"[0-9]{1,3}", code):
            raise Stop("%s ended on the HP, but its exit code could not be read back there, so its end is not known"
                       % WHAT[what])
        if int(code) != 0:
            if what in ("opening", "closing") and LOCK_WORDS in out:
                self.run("sync", 300)
                raise Locked()
            self.script_stop(what, out)
        self.succeeded(what, out)

    def script_stop(self, what, out):
        """The script's stop is the helper's: its words were shown as they came, once; then sync, and what to do."""
        ls = [l for l in out.split("\n") if l.strip()]
        self.run("sync", 300)
        why = "%s stopped on the HP (its words are above)" % WHAT[what]
        if what == "closing" and ls:
            raise Stop(why, [PLAIN[what]], verdict=ls[-1])
        raise Stop(why, [PLAIN[what]])

    def succeeded(self, what, out):
        st = self.state
        if what == "opening":
            m1 = re.search(r"The opening copy is done: (\S+) on the GMCOPY8D stick", out)
            m2 = re.search(r"Copied and read back: (\S+)", out)
            d = re.findall(r"its data's SHA-256: ([0-9a-f]{64})", out)
            f = re.findall(r"the file's SHA-256: ([0-9a-f]{64})", out)
            if not (m1 and m2 and m1.group(1) == m2.group(1) and COPY.fullmatch(m1.group(1)) and d and f
                    and len(set(d)) == 1 and len(set(f)) == 1):
                raise Stop("the opening copy's name and sums could not be read from the script's own lines")
            st["opening"] = {"name": m1.group(1), "data": d[0], "file": f[0], "at": stamp()}
            if st.get("round"):
                st["round"]["opened"] = True
            self.save()
            self.log("note", "the opening copy: %s, its data's SHA-256 %s, the file's SHA-256 %s" % (m1.group(1), d[0], f[0]))
            self.say("The opening copy is made.")
        elif what == "flash":
            if "The GermOS stick is ready" not in out:
                raise Stop("the write's own last lines were not read")
            m = re.search(r"device:  (\S+) \(removable, USB\)", out)
            if m and DISK.fullmatch(m.group(1)):
                self.stick = m.group(1)
            if st.get("round"):
                st["round"]["flash"] = True
            self.save()
            self.say("The GERMOS STICK is written and checked.")
        else:
            m = re.search(r"^The closing check PASSED.*$", out, re.M)
            if not m:
                raise Stop("the closing check's own PASSED line was not read")
            self.final = m.group(0)
            # written down now, before the card is asked out: an end of the helper after this keeps it
            st["passed"] = {"name": st["opening"]["name"] if st.get("opening") else None, "at": stamp()}
            self.save()

    # -- the steps after the walls
    def wait_go(self):
        self.say("Take the COPY CARD READER to mlrig. Tell Claude.", "When Claude says go, type go here and press Enter.",
                 bell=True)
        self.flush_keys()
        while self.read_owner().lower() != "go":
            self.say("Type go when Claude says so.")
        self.state["round"]["go"] = True
        self.save()

    def usb_disks(self):
        return set(e["NAME"] for e in self.blocks() if e.get("TYPE") == "disk" and e.get("RM") == "1"
                   and e.get("TRAN") == "usb" and e.get("SIZE", "0") not in ("", "0") and "NAME" in e)

    def stick_in(self):
        base = self.usb_disks()
        self.say("Put the GERMOS STICK in the HP. If it is in already, take it out and put it back.", bell=True)
        while True:
            cur = self.usb_disks()
            if base - cur:
                self.say("It is out. Put it in now.")
            base &= cur
            new = cur - base
            if len(new) > 1:
                raise Stop("%d new USB disks came into the HP; it must be one, the GermOS stick" % len(new),
                           ["Take out every stick but the live USB, then start this helper again here."])
            if len(new) == 1:
                self.say("A stick is in. Waiting 10 seconds.")
                self.wait(10)
                cur2 = self.usb_disks()
                new2 = cur2 - base
                if len(new2) > 1:
                    raise Stop("%d new USB disks came into the HP; it must be one, the GermOS stick" % len(new2),
                               ["Take out every stick but the live USB, then start this helper again here."])
                if new2 == new:
                    break
            self.wait(3)
        name = new.pop()
        if not DISK.fullmatch(name):
            raise Stop("the new stick's name on the HP is not a USB disk's name")
        self.stick = name
        self.say("Looking at the stick. The HP's words follow.")

    def stick_out(self):
        # The script powered the stick off, so the HP no longer shows it: its going cannot be seen from here.
        self.say("Take the GERMOS STICK out of the HP. Then press Enter here.", bell=True)
        self.flush_keys()
        self.read_owner()

    def line_gone(self, said):
        """After the log-out or the shut-down has been sent, no answer is no stop: the line counts as lost (the next
        start asks for the login), and one plain sentence says so."""
        self.inflight = None
        self.state["line"] = "lost"
        self.save()
        self.log("note", "no answer after the last command: the line counts as lost")
        self.say(said)

    def logout(self):
        n = self.number()
        end = re.compile(r"@@END-" + n + r" 0\n")
        self.inbuf = b""
        self.inflight = "logout"
        # The marker first, then 2 s for it to leave the line, then the end of the shell: at 9600 baud the HP's tty
        # drops what it has not sent yet when its shell ends.
        try:
            self.send(("printf '\\n@@%s %s\\n' END-" + n + " 0; sleep 2; exit\n").encode())
            deadline = time.monotonic() + 20
            while not end.search(clean(self.inbuf)):
                if time.monotonic() > deadline:
                    return self.line_gone("The HP did not answer. That is all right: the helper is done with it.")
                self.inbuf += self.line.read(0.5)
        except LineLost:
            return self.line_gone("The HP did not answer. That is all right: the helper is done with it.")
        self.inflight = None
        self.state["line"] = "free"
        self.save()
        self.say("The helper has logged out of the HP.")

    def give_back(self, offer):
        if offer:
            self.say("Shut the HP down now? Type y and press Enter.", bell=True)
            self.flush_keys()
            if self.read_owner() == "y":
                try:
                    rc, _ = self.run("poweroff", 30, silent=True)
                except (Silent, LineLost):
                    return self.line_gone("The HP did not answer. Look at the HP. If it asks for it, take the LIVE "
                                          "USB STICK out and press Enter there. If its desktop is still there, shut "
                                          "it down from its own menu.")
                if rc != 0:
                    raise Stop("the HP refused to shut down", ["Shut the HP down from its own menu. Then tell Claude."])
                self.state["line"] = "free"
                self.save()
                self.say("The HP shuts down in a few seconds.", "When it asks, take the LIVE USB STICK out. Then press Enter on the "
                         "HP.")
                return
        self.logout()

    def choose(self):
        rc, out = self.run("list", 30)
        if rc != 0:
            raise Stop("the HP could not list the copy card's files")
        names = [l for l in out.split("\n") if COPY.fullmatch(l)]
        if not names:
            raise Stop("no opening copy is on the copy card")
        rows = []
        for nm in names:
            rc, o = self.run("stat", 30, name=nm)
            m = re.fullmatch(r"\s*([0-9]+) ([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2})[^\n]*\s*", o)
            if rc != 0 or not m:
                raise Stop("the HP could not tell an opening copy's size and date")
            rows.append("  %d   %s   %s bytes, made %s" % (len(rows) + 1, nm, format(int(m.group(1)), ","), m.group(2)))
        self.say("This helper has no note of the opening copy. The card holds these; type the number of the one "
                 "Claude names, and press Enter:", *rows, bell=True)
        self.flush_keys()
        while True:
            t = self.read_owner()
            if re.fullmatch(r"[1-9][0-9]?", t) and int(t) <= len(names):
                return names[int(t) - 1]
            self.say("Type one of the numbers shown, and press Enter.")

    def on_card(self, name):
        rc, out = self.run("list", 30)
        if rc != 0 or name not in out.split("\n"):
            raise Stop("the opening copy this helper noted is not on the copy card")

    # -- the rounds
    @staticmethod
    def when(at):
        try:
            return datetime.datetime.strptime(str(at), "%Y-%m-%dT%H:%M:%S.%f").strftime("%-d %B, %H:%M")
        except ValueError:
            return "an unknown time"

    @staticmethod
    def age(at):
        try:
            return (datetime.datetime.now() - datetime.datetime.strptime(str(at), "%Y-%m-%dT%H:%M:%S.%f")).total_seconds()
        except ValueError:
            return float("inf")

    def ask_word(self, question, words):
        while True:
            self.say(question, bell=True)
            self.flush_keys()
            w = self.read_owner().lower()
            if w in words:
                return w

    def choose_round(self):
        st = self.state
        rd = st.get("round")
        o = st.get("opening")
        passed = st.get("passed") or {}

        def new(stick=False):       # stick: the opening and the go count as done; only the stick is written
            return {"opened": stick, "go": stick, "flash": False, "begun": stamp()}
        if not rd and o and passed.get("name") != o["name"]:
            w = self.ask_word("An opening copy from %s is still waiting for its closing check. Ask Claude which word to "
                              "type here: new or stick." % self.when(o.get("at")), ("new", "stick"))
            self.log("note", "a closed round's copy %s had no PASSED: %s" % (o["name"], w))
            rd = new(stick=(w == "stick"))
        elif not rd:
            rd = new()
        elif rd["flash"] or (rd["opened"] and self.age(rd.get("begun")) > OLD_ROUND):
            # an old round, or one with everything ticked but not closed: never carried on, or ended, without a word
            w = self.ask_word("An earlier run from %s was not finished. Ask Claude which word to type here: new or on."
                              % self.when(rd.get("begun")), ("new", "on"))
            self.log("note", "an open round begun %s: %s" % (rd.get("begun"), w))
            if w == "new":
                rd = new()
        st["round"] = rd
        self.save()

    # -- the two runs
    def before(self):
        st = self.state
        rd = st["round"]
        if not rd["opened"]:
            self.card_in()
            self.card_script("opening")
        self.card_out()
        if not rd["go"]:
            self.wait_go()
        if not rd["flash"]:
            self.stick_in()
            self.start("flash")
        self.stick_out()
        st["round"] = None          # closed now, before the shut-down question: the next before makes a new copy
        st["closed"] = stamp()
        self.save()
        self.give_back(True)
        return "Next: tell Claude the GERMOS STICK is written."

    def after(self):
        st = self.state
        if self.final is None:
            if st.get("opening"):
                self.say("Checking against the opening copy made on %s." % self.when(st["opening"].get("at")))
            self.card_in()
            name = st["opening"]["name"] if st.get("opening") else None

            def chosen():
                if name:
                    self.on_card(name)
                    return name
                return self.choose()
            self.card_script("closing", pick=chosen)
        self.card_out()
        self.give_back(False)
        return self.final

    def card_script(self, what, pick=None):
        """The opening or the closing. A locked COPY card is no end: the owner unlocks it, the reader goes and comes,
        and the script runs again; the third lock in one run is a stop."""
        locks = 0
        while True:
            kw = {"name": pick()} if pick else {}
            try:
                return self.start(what, **kw)
            except Locked:
                locks += 1
                self.log("note", "the copy card was locked (%d)" % locks)
                if locks >= 3:
                    raise Stop("the COPY card was locked three times", ["The card may be worn out. Tell Claude."])
                self.say("The COPY card is locked.", "Take the whole reader out.",
                         "Push the card's small slider away from the word LOCK, all the way.",
                         "A piece of tape over the slider keeps it there.", "Then put the reader back in.", bell=True)
                # The reader is out when its disk is gone from the HP's list: a card taken out alone leaves the
                # reader's slot there, with size 0. A look every 1.5 s, and each minute a word with the bell.
                last = time.monotonic()
                while any(e.get("LABEL") == LABEL or e.get("NAME") == self.card_disk for e in self.blocks()):
                    if time.monotonic() - last >= 60:
                        self.say("The reader is still in. Take the whole reader out.", bell=True)
                        last = time.monotonic()
                    self.wait(1.5)
                self.say("The reader is out. Move the slider. Then put the reader back in.")
                self.card_in(asked=True)

    def main(self):
        self.say("Part: the opening copy and the GermOS stick." if self.mode == "before" else "Part: the closing check.")
        problem = self.mlrig_checks()
        if problem:
            self.say("The helper did not start: %s." % problem, "Nothing was sent to the HP. Tell Claude.")
            return 2
        self.state = self.load()
        if self.mode == "before":
            self.choose_round()     # before a word to the HP
        if self.state.get("line") == "taken":
            how = self.resume()
            if how == "login":
                self.login()
            elif how == "fresh":
                self.say("A fresh login is on the HP's line. Taking it over.")
                self.takeover()
        else:
            self.login()
        if self.state.get("running"):
            self.wait_scripts()     # after any takeover: in this helper's own clean shell, no script still runs
            self.recover()
        self.walls()
        self.folder()
        last = self.before() if self.mode == "before" else self.after()
        self.say(last)
        return 0


def parse(argv):
    try:        # Python 3.14's argparse colours its messages: escape codes on the owner's screen
        p = argparse.ArgumentParser(prog="hp-helper.py", description="The HP day's typist on the serial line.",
                                    color=False)
    except TypeError:
        p = argparse.ArgumentParser(prog="hp-helper.py", description="The HP day's typist on the serial line.")
    p.add_argument("words", nargs="+", help="PORT before | PORT after | (with --twin) before | after")
    p.add_argument("--twin", metavar="SOCK")
    p.add_argument("--sums", default=SUMS_DEFAULT)
    p.add_argument("--from", dest="url", default=FROM_DEFAULT)
    p.add_argument("--product")
    a = p.parse_intermixed_args(argv)       # PORT and the mode may stand before or after the options
    w = a.words
    if a.twin:
        if len(w) != 1:
            p.error("with --twin, give only before or after")
        a.port, a.mode = None, w[0]
    else:
        if len(w) != 2:
            p.error("give the port, then before or after")
        a.port, a.mode = w
        if a.product:
            p.error("--product stands in for the HP's name only with --twin")
    if a.mode not in ("before", "after"):
        p.error("the last word is before or after")
    return a


def main(argv):
    a = parse(argv)
    if os.geteuid() == 0:
        print("The helper does not run as root. Start it from the ordinary login on mlrig.")
        return 2
    if not (os.isatty(0) and os.isatty(1)):
        print("The helper runs only in a terminal, where it can throw away keys typed too early.")
        return 2
    h = Helper(a)
    os.makedirs(h.day, exist_ok=True)
    lock = open(os.path.join(h.day, "helper.lock"), "a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Another copy of the helper is running. Use that one; this one ends.")
        return 2
    name = "helper-%s-%s-%d.log" % (a.mode, datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), os.getpid())
    h.logf = open(os.path.join(h.day, name), "a", encoding="utf-8")
    h.log("start", " ".join(argv))

    def on_signal(sig, frame):
        if h.sending:
            h.deferred = True
        else:
            raise KeyboardInterrupt()
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, on_signal)
    try:
        return h.main()
    except Stop as s:
        # why first (with the closing's own last line), then what to do, alone, after a blank line
        h.say("The helper stopped: %s." % s, *([s.verdict] if s.verdict else []))
        h.say(*s.after)
        h.log("stop", str(s))
        return 1
    except LineLost:
        h.say("The helper stopped: the line to the HP was cut.", *([AT_QUESTION] if h.at_question else []))
        h.say("Check the SERIAL CABLE at both ends. Then start this helper again here.")
        h.log("stop", "the line was cut")
        return 1
    except KeyboardInterrupt:
        if h.at_question:
            h.say("The helper ends. Nothing more will be sent to the HP.", AT_QUESTION, "Start this helper again here.")
            h.log("stop", "Ctrl-C or the window closed, at the flash's question")
            return 130
        what = h.inflight if h.inflight in SCRIPTS else (h.state.get("running") or {}).get("what")
        if what in SCRIPTS:
            still = ("%s goes on by itself on the HP, to its own end. Start this helper again to see how it ended."
                     % first_up(WHAT[what]))
        elif h.inflight:
            still = "A short check may still be finishing on the HP; it ends by itself."
        else:
            still = "Nothing this helper started is running on the HP."
        h.say("Ctrl-C: the helper ends. Nothing more will be sent to the HP.", still)
        h.log("stop", "Ctrl-C")
        return 130
    finally:
        if h.line:
            h.line.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
