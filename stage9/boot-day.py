#!/usr/bin/env python3
"""stage9/boot-day.py - ring 9a's day: the typist on the serial line gives the HP's disk its boot partition.

On the day the owner starts it on mlrig with one paste (stage9/day/boot). It types on the HP's live Ubuntu over
the serial cable, as stage8/hp-helper.py does, and is built on that helper's own class, by import: its login and
takeover, its markers, its walls (this is the HP), its log, its look at what still runs after a lost line, and its
rules for a line that does not answer. hp-helper.py is not changed. What is new here: its own fixed list of
commands (C9) with its own patterns, its own mlrig checks and fetch (three files), its own state file, the road
below and the shut-down's last words. In the imported copy only, the helper's tables of long commands (SCRIPTS,
WHAT, ASK_WHAT) are given this day's keys, so that its run() treats them as it treats its own scripts.

  python3 stage9/boot-day.py PORT              check, install, check, bootentry.py, sync; PASSED; the shut-down
  python3 stage9/boot-day.py PORT --remove     check, remove, check; the firmware's list is left alone; it logs out
  --twin SOCK      in place of PORT: a unix socket that stands in for the HP (the proofs); the day's folder is then
                   day9a beside the socket
  --sums FILE      the three files' sums (default stage9/HP-9a-SHA256SUMS)
  --from URL       where the HP fetches them (default http://192.168.1.107:8088)
  --here URL       with --twin only: where mlrig itself reads the served SHA256SUMS (default the same as --from)
  --product NAME   with --twin only: the product name that stands in for the HP's

The road, in one go, with no question to the owner in the middle: the login line, the walls, the three files
fetched and checked by their full sums on the HP, `check`, `install`, `check` again, `bootentry.py`, sync; then
PASSED in one plain line, the shut-down (y), and the last two things to do. Started again after any stop or lost
line, it looks first (the helper's way) and goes on from where the HP's disk is, by check's own words: old, or
half-way (check's STOPPED that names install), is installed; new goes straight on to the entry. install may run
again by its own rule. What bootdisk.py and bootentry.py say is shown as it comes and kept whole in the log, in
stage9/out/day/. A STOPPED of bootentry.py is a stop of that step only: the install stands. The check after a
write that stops only because the disk is in use (a desktop looking at it for a moment) is run once more, 10 s later.

--remove is for an emergency, so a check that stops after its own line says the tables are GermOS's with the boot
partition, or half-way (an old note changed, the copy not whole), does not stop it: remove judges the tables itself
and writes no note, and one plain line says the notes or the copy are for Claude to look at. Its end is remove's
own PASSED and the last check's line that the tables are old. Tables that are not ours stay a stop.
Standard library only. It refuses to run as root, without a terminal, or beside a second copy of itself.
"""

import argparse
import datetime
import fcntl
import hashlib
import importlib.util
import json
import os
import re
import secrets
import signal
import stat
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location("hp_helper_8d", os.path.join(REPO, "stage8", "hp-helper.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

DAY = os.path.join(HERE, "out", "day")
SUMS_DEFAULT = os.path.join(HERE, "HP-9a-SHA256SUMS")
FROM_DEFAULT = "http://192.168.1.107:8088"
SERVED = ("bootdisk.py", "bootentry.py", "esp.img")
IN_REPO = ("bootdisk.py", "bootentry.py")
FOLDER = re.compile(r"hp9a-[0-9a-f]{12}\Z")
NULL_IN = H.NULL_IN
LIMIT = 10 * 60             # install, remove and the entry; check reads about 100 MiB

C9 = {
    "clean": H.C["clean"], "sudo": H.C["sudo"], "cdrom": H.C["cdrom"], "disks": H.C["disks"],
    "product": H.C["product"], "sync": H.C["sync"], "poweroff": H.C["poweroff"],
    "running": "pgrep -a -f 'python3 boot(disk|entry)[.]py'",
    "have": "[ -d ~/{folder} ]",
    "new": "cd ~ && mkdir -m 700 {folder}",
    "fetch": "cd ~/{folder} && timeout 300 wget -q --tries=1 --timeout=30 -O {name} {url}/{name}",
    "sums": ("cd ~/{folder} && printf '%s  %s\\n' {s0} bootdisk.py {s1} bootentry.py {s2} esp.img > mlrig.sha256 && "
             "sha256sum -c mlrig.sha256"),
    "check": "cd ~/{folder} && sudo -n python3 bootdisk.py check {disk}",
    "install": "cd ~/{folder} && sudo -n python3 bootdisk.py install {disk} --esp esp.img" + NULL_IN,
    "remove": "cd ~/{folder} && sudo -n python3 bootdisk.py remove {disk}" + NULL_IN,
    "entry": "cd ~/{folder} && sudo -n python3 bootentry.py {disk}" + NULL_IN,
}
LONG = ("install", "remove", "entry")
H.SCRIPTS = H.SCRIPTS + LONG
H.WHAT.update({"install": "the install of the boot partition", "remove": "the removal of the boot partition",
               "entry": "the firmware's boot entry"})
H.ASK_WHAT.update({"check": "to check its disk", "fetch": "to fetch a file", "sums": "to check the fetched files"})

WAIT_TELL = "Leave the HP as it is. Tell Claude."
# check's own line on the tables (bootdisk.judge): printed before any stop that comes after the tables are read
ON_OLD = "the disk: GermOS's disk without the boot partition"
ON_NEW = "the disk: GermOS's disk with the boot partition"
ON_HALF = "the disk: half-way between the two"
# a stop only because the disk is in use (bootdisk.device_facts' reasons, or the exclusive open refused)
IN_USE = re.compile(r"[A-Za-z0-9]+ is in use: [^;]*|\S+ cannot be opened for this tool alone: Device or resource busy")
WAIT_USE = 10


def devpath(name):
    return os.path.join(os.sep, "dev", name)


class Day(H.Helper):
    def __init__(self, a):
        super().__init__(a)
        self.day = os.path.join(os.path.dirname(os.path.abspath(a.twin)), "day9a") if a.twin else DAY
        self.statef = os.path.join(self.day, "state.json")
        self.disk = None
        self.sums = None

    # -- the commands: this day's own list and patterns
    def cmd(self, key, **kw):
        for k, v in kw.items():
            v = str(v)
            ok = {"folder": FOLDER.fullmatch(v), "url": H.URL.fullmatch(v),
                  "name": key == "fetch" and v in SERVED,
                  "disk": v.startswith(devpath("")) and H.DISK.fullmatch(v[len(devpath("")):]),
                  }.get(k, H.HEX64.fullmatch(v) if k in ("s0", "s1", "s2") else None)
            if not ok:
                raise H.Stop("a value for a command did not match its pattern, so it was not sent")
        return C9[key].format(**kw)

    # -- the state kept for a restart
    def load(self):
        try:
            with open(self.statef, encoding="utf-8") as fh:
                st = json.load(fh)
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            raise H.Stop("the day's state file does not read", ["Tell Claude. Type nothing on the HP."])
        ok = isinstance(st, dict) and st.get("line") in (None, "taken", "free", "lost")
        ok = ok and st.get("speed") in (None, 9600, 115200)
        ok = ok and (st.get("folder") is None or bool(FOLDER.fullmatch(str(st.get("folder")))))
        r = st.get("running") if ok else None
        ok = ok and (r is None or (isinstance(r, dict) and r.get("what") in LONG))
        if not ok:
            raise H.Stop("the day's state file holds something this helper did not write", ["Tell Claude. Type nothing on the HP."])
        return st

    # -- mlrig's side, before a word to the owner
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
                return "the serial adapter is not there (is its cable plugged in?)"
            if not stat.S_ISCHR(st.st_mode):
                return "what the paste names is not a serial adapter"
            if not os.access(a.port, os.R_OK | os.W_OK):
                return "this login may not open the serial adapter"
        for url in (a.url, a.here):
            if not H.URL.fullmatch(url):
                return "the address to fetch from is not of the form http://A.B.C.D:PORT"
        try:
            with open(a.sums, "rb") as fh:
                raw = fh.read()
        except OSError:
            return "the sums file does not read"
        sums = {}
        for line in raw.decode("ascii", "replace").split("\n")[:-1] if raw.endswith(b"\n") else [None]:
            m = re.fullmatch(r"([0-9a-f]{64}) [ *]([A-Za-z0-9._-]+)", line or "")
            if not m or m.group(2) in sums:
                return "the sums file is not three plain lines of a sum and a name"
            sums[m.group(2)] = m.group(1)
        if sorted(sums) != sorted(SERVED):
            return "the sums file does not list exactly the three served files"
        for f in IN_REPO:
            try:
                got = H.sha_file(os.path.join(HERE, f))
            except OSError:
                return "the repo's %s does not read" % f
            if got != sums[f]:
                return "the repo's %s is not the one in the sums file" % f
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(a.here + "/SHA256SUMS", timeout=10) as r:
                served = r.read(65536)
        except (OSError, ValueError):
            return "the served folder does not answer"
        if served != raw:
            return "the served folder's SHA256SUMS is not the same as the sums file"
        self.sums = [sums[f] for f in SERVED]
        self.log("note", "the sums: " + ", ".join("%s %s" % (f, s) for f, s in zip(SERVED, self.sums)))
        try:
            self.line = H.Line(self, a.port, a.twin)
        except OSError:
            self.line = None
            return "the line to the HP could not be opened"
        return None

    # -- the HP's one disk, named as the walls found it
    def the_disk(self):
        rc, out = self.run("disks", 30)
        fixed = [d for d in H.pairs(out) if d.get("TYPE") == "disk" and d.get("TRAN") == "sata" and d.get("RM") == "0"]
        if rc != 0 or len(fixed) != 1 or fixed[0].get("SIZE") != str(H.HP_BYTES) or not H.DISK.fullmatch(fixed[0].get("NAME", "")):
            raise H.Stop("the HP's disk could not be named as the walls found it", ["Nothing was done on this computer. Tell Claude."])
        self.disk = devpath(fixed[0]["NAME"])
        self.log("note", "the HP's disk: " + self.disk)

    # -- the files: fetched, and checked by their full sums on the HP at every start
    def sums_ok(self, f):
        rc, out = self.run("sums", 180, folder=f, s0=self.sums[0], s1=self.sums[1], s2=self.sums[2])
        oks = [x.strip() for x in out.split("\n")]
        return rc == 0 and all(name + ": OK" in oks for name in SERVED)

    def files(self):
        st = self.state
        if st.get("folder"):
            rc, _ = self.run("have", 20, folder=st["folder"])
            if rc == 0 and self.sums_ok(st["folder"]):
                self.say("The files on the HP are still right.")
                return
            self.log("note", "the files fetched earlier are gone or do not all check: they are fetched again, into a new folder")
        f = "hp9a-" + secrets.token_hex(6)
        rc, _ = self.run("new", 20, folder=f)
        if rc != 0:
            raise H.Stop("the HP could not make a folder for the files")
        st["folder"] = f
        self.save()
        self.say("Fetching the files from mlrig.")
        for name in SERVED:
            rc, _ = self.run("fetch", 330, folder=f, name=name, url=self.a.url)
            if rc != 0:
                raise H.Stop("the HP could not fetch a file from mlrig",
                             ["Check the network cable, then start this helper again here. Type nothing on the HP."])
        if not self.sums_ok(f):
            raise H.Stop("a file on the HP does not match mlrig's copy, so nothing is run there")
        self.say("The files on the HP are right.")

    # -- the tools
    @staticmethod
    def verdict(out):
        ends = [x.strip() for x in out.split("\n") if x.strip().startswith(("PASSED:", "STOPPED:"))]
        return ends[-1] if ends else ""

    @staticmethod
    def in_use_only(last):
        """Whether check's STOPPED names nothing but the disk being in use."""
        why = last[len("STOPPED: "):] if last.startswith("STOPPED: ") else ""
        return bool(why) and all(IN_USE.fullmatch(p) for p in why.split("; "))

    @staticmethod
    def aside(last):
        """The one plain line on why the check before a removal stopped, when the tables are ours all the same."""
        if "of the notes store's sectors in the copy read otherwise today" in last:
            why = "The notes on the HP's disk differ from the copy the install made"
        elif "holds no whole copy of this disk" in last:
            why = "The copy the install made is not whole on the HP's disk"
        else:
            why = "The check stopped before its end (its words are above)"
        return why + "; that is for Claude to look at. The removal goes on: it touches no note."

    def check(self, again=False, mode="install"):
        """check on the HP's disk, its lines shown as they come: "old", "new" or "half-way" (by its words).
        The second check (again) meets a desktop that looks at a changed disk for a moment: a stop only because the
        disk is in use is checked once more, 10 s later. mode "remove": a stop after check's own line says the tables
        are ours with the boot partition, or half-way, is no stop (remove judges the tables itself), and the one
        plain line on why is said. mode "after": after remove's PASSED, only check's line on the tables counts."""
        self.say("Checking the HP's disk again." if again else "Checking the HP's disk.")
        rc, out = self.run("check", 300, stream=True, folder=self.state["folder"], disk=self.disk)
        last = self.verdict(out)
        if again and rc == 1 and self.in_use_only(last):
            self.log("note", "the check stopped only because the disk was in use: once more in %d s" % WAIT_USE)
            self.say("Something on the HP is looking at its disk for a moment. Checking once more in %d seconds." % WAIT_USE)
            time.sleep(WAIT_USE)
            rc, out = self.run("check", 300, stream=True, folder=self.state["folder"], disk=self.disk)
            last = self.verdict(out)
        if mode == "after" and ON_OLD in out:
            return "old"
        if rc == 0 and last.startswith("PASSED:"):
            if ON_OLD in out:
                return "old"
            if ON_NEW in out:
                return "new"
        if rc == 1 and last.startswith("STOPPED: the disk is half-way") and "install" in last and "remove" in last:
            return "half-way"
        if mode == "remove" and rc == 1 and last.startswith("STOPPED:") and (ON_NEW in out or ON_HALF in out):
            self.log("note", "check stopped after its line on the tables, which are ours: remove goes on (%s)" % last)
            self.say(self.aside(last))
            return "new" if ON_NEW in out else "half-way"
        self.run("sync", 300)
        raise H.Stop("the check of the HP's disk stopped (its words are above)", [WAIT_TELL])

    def tool(self, key):
        """install, remove or the entry, noted as running while it runs; its lines shown as they come."""
        self.state["running"] = {"what": key}
        self.save()
        rc, out = self.run(key, LIMIT, stream=True, folder=self.state["folder"], disk=self.disk)
        self.state["running"] = None
        self.save()
        return rc, self.verdict(out)

    # -- the road
    def install_road(self):
        state = self.check()
        if state == "new":
            self.say("The boot partition is on the disk already.")
        else:
            self.say("Writing the boot partition. This takes about a minute.")
            rc, last = self.tool("install")
            if rc != 0 or not last.startswith("PASSED:"):
                self.run("sync", 300)
                raise H.Stop("the install stopped on the HP (its words are above)", [WAIT_TELL])
            if self.check(again=True) != "new":
                self.run("sync", 300)
                raise H.Stop("the check after the install does not say the boot partition is there", [WAIT_TELL])
        self.say("Adding GermOS to the HP's own boot list.")
        rc, last = self.tool("entry")
        entry_ok = rc == 0 and last.startswith("PASSED:")
        if not entry_ok:
            self.log("note", "bootentry.py did not pass: " + last)
        self.run("sync", 300)
        if entry_ok:
            self.say("PASSED: GermOS's boot partition is on the HP's disk, it is in the HP's boot list, and every note "
                     "is still there.")
        else:
            self.say("PASSED: GermOS's boot partition is on the HP's disk, and every note is still there. The HP's own "
                     "boot list did not take GermOS (the words are above): the HP may find it by itself.")
        off = self.shut_down()
        nolist = "" if entry_ok else ", and that the boot list did not take GermOS"
        return ("Next: when the HP is off, tell Claude%s." if off else "Next: tell Claude the HP is still on%s.") % nolist

    def remove_road(self):
        state = self.check(mode="remove")
        if state == "old":
            self.say("The boot partition is not in the disk's tables; there is nothing to take away.")
        else:
            self.say("Taking the boot partition out of the disk's tables.")
            rc, last = self.tool("remove")
            if rc != 0 or not last.startswith("PASSED:"):
                self.run("sync", 300)
                raise H.Stop("the removal stopped on the HP (its words are above)", [WAIT_TELL])
            if self.check(again=True, mode="after") != "old":
                self.run("sync", 300)
                raise H.Stop("the check after the removal does not say the boot partition is gone", [WAIT_TELL])
        self.run("sync", 300)
        self.say("PASSED: the boot partition is out of the disk's tables, and no note was touched.")
        self.logout()
        return "Next: leave the HP on, as it is, and tell Claude."

    def shut_down(self):
        """The shut-down's question; y or Y is yes. True when the HP goes off (or was asked to), False when it stays on.
        The power button is Claude's word, never this helper's: Claude first makes sure the start's lines are kept."""
        self.say("Shut the HP down now? Type y and press Enter.", bell=True)
        self.flush_keys()
        if self.read_owner() not in ("y", "Y"):
            self.logout()
            self.say("The HP stays on.")
            return False
        try:
            rc, _ = self.run("poweroff", 30, silent=True)
        except (H.Silent, H.LineLost):
            self.line_gone("The HP did not answer. Look at the HP. If it asks, take the UBUNTU stick out and press "
                           "Enter on the HP. If its desktop is still there, shut it down from its own menu.")
            return True
        if rc != 0:
            raise H.Stop("the HP refused to shut down", ["Shut the HP down from its own menu. Then tell Claude."])
        self.state["line"] = "free"
        self.save()
        self.say("The HP shuts down in a few seconds. Two things are left:",
                 "1. When the HP asks, take the UBUNTU stick out, and press Enter on the HP.",
                 "2. When the HP is off, tell Claude. Press its power button only when Claude says so.")
        return True

    def main(self):
        self.say("Part: GermOS's boot partition on the HP's disk." if self.mode == "install" else
                 "Part: taking GermOS's boot partition away.")
        problem = self.mlrig_checks()
        if problem:
            self.say("The helper did not start: %s." % problem, "Nothing was sent to the HP. Tell Claude.")
            return 2
        self.state = self.load()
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
            self.wait_scripts()     # the helper's own wait: nothing is started beside a running tool
            self.log("note", "%s was running when the last run ended: the disk is looked at again" % self.state["running"]["what"])
            self.state["running"] = None
            self.save()
            self.say("The last run ended before the HP's answer came. Looking at the HP's disk again, from the start.")
        self.walls()
        self.the_disk()
        self.files()
        last = self.install_road() if self.mode == "install" else self.remove_road()
        self.say(last)
        return 0


def parse(argv):
    try:        # Python 3.14's argparse colours its messages: escape codes on the owner's screen
        p = argparse.ArgumentParser(prog="boot-day.py", description="Ring 9a's day on the serial line.", color=False)
    except TypeError:
        p = argparse.ArgumentParser(prog="boot-day.py", description="Ring 9a's day on the serial line.")
    p.add_argument("words", nargs="*", help="PORT (none with --twin)")
    p.add_argument("--remove", action="store_true")
    p.add_argument("--twin", metavar="SOCK")
    p.add_argument("--sums", default=SUMS_DEFAULT)
    p.add_argument("--from", dest="url", default=FROM_DEFAULT)
    p.add_argument("--here")
    p.add_argument("--product")
    a = p.parse_intermixed_args(argv)
    if a.twin:
        if a.words:
            p.error("with --twin, give no port")
        a.port = None
    else:
        if len(a.words) != 1:
            p.error("give the port")
        if a.product or a.here:
            p.error("--product and --here stand in for the HP's only with --twin")
        a.port = a.words[0]
    a.here = a.here or a.url
    a.mode = "remove" if a.remove else "install"
    return a


def main(argv):
    a = parse(argv)
    if os.geteuid() == 0:
        print("The helper does not run as root. Start it from the ordinary login on mlrig.")
        return 2
    if not (os.isatty(0) and os.isatty(1)):
        print("The helper runs only in a terminal, where it can throw away keys typed too early.")
        return 2
    h = Day(a)
    os.makedirs(h.day, exist_ok=True)
    lock = open(os.path.join(h.day, "helper.lock"), "a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Another copy of the helper is running. Use that one; this one ends.")
        return 2
    name = "boot-day-%s-%s-%d.log" % (a.mode, datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), os.getpid())
    h.logf = open(os.path.join(h.day, name), "a", encoding="utf-8")
    h.log("start", " ".join(argv))
    h.log("note", "boot-day.py sha256 %s, hp-helper.py sha256 %s" % (
        hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(),
        hashlib.sha256(open(_spec.origin, "rb").read()).hexdigest()))

    def on_signal(sig, frame):
        if h.sending:
            h.deferred = True
        else:
            raise KeyboardInterrupt()
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, on_signal)
    try:
        return h.main()
    except H.Stop as s:
        h.say("The helper stopped: %s." % s)
        h.say(*s.after)
        h.log("stop", str(s))
        return 1
    except H.LineLost:
        h.say("The helper stopped: the line to the HP was cut.")
        h.say("Check the SERIAL CABLE at both ends. Then start this helper again here.")
        h.log("stop", "the line was cut")
        return 1
    except KeyboardInterrupt:
        what = h.inflight if h.inflight in LONG else (h.state.get("running") or {}).get("what")
        if what in LONG:
            still = ("%s may go on by itself on the HP, to its own end. Start this helper again: it looks first."
                     % H.first_up(H.WHAT[what]))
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
