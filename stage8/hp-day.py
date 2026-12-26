#!/usr/bin/env python3
"""stage8/hp-day.py - the HP's day for ring 8b (stage8/plan-8b.md, A1).

The owner starts this once on mlrig, before the power button. It checks the
day can run, starts the chart with its way back in, the collect broker and the
relay, sends every order to the HP itself when the chart shows its condition,
and writes everything it sends and sees to stage8/out/hp-8b.log, which Cowork
reads. The owner presses the power button once, uses the keys and the mouse
freely, and types one word here, take, when this program asks.

    python3 stage8/hp-day.py <serial port>

The port is the adapter's, exactly as broker/chart.py names it; no path is
spelled here. --twin SOCK is the proof in the twin: the guest's serial on a
QEMU socket in place of the port. Unfrozen: a tool, not a criterion. It calls
no backend: broker/molt.py --collect only serves the germline.

Ring 8c's take gate (stage8/plan-8c.md, item 14; WITNESS.md, "The take
gate"): the take is refused unless the witness record says agree for the
build, at preflight and again just before every send of germos molt take,
a re-send after busy, a garbled answer or silence included (item 14b). The
rules are WITNESS.md's own Python block, executed here into a dict of this
program's own; broker/witness.py is never imported or run. A WITNESS.md
that is missing, or whose block does not load or run, stops the program in
one plain line. --witness-record names the record (by default the block's
WITNESS_RECORD, in this repo); another record is refused without --twin.

Ring 8d's disk slot (stage8/plan-8d.md, item 21, and its amendments): two
sittings at the HP, each its own run.

    python3 stage8/hp-day.py <serial port> --slot disk --sitting 1
    python3 stage8/hp-day.py <serial port> --slot disk --sitting 2

With neither --slot nor --sitting the day is ring 8b's and 8c's i8042 day,
unchanged. --sitting without --slot disk, and --slot disk without --sitting,
are refused. The disk slot refuses to run as root.

Sitting 1, one boot: germos molt disk, which the collect broker refuses (it
serves an empty germline of this program's own); the identity is taken from
the broker's record and checked (the plan's form, cpu 000306a9, not the LPC
bridge's 8086:1e47:04) with the boot's disk line, "S7: disk port 0 488397168
notes 2048 home 34816"; the health mark; germos disk reset, sent once, its
time recorded and L and M derived from it for the owner to copy; germos tco
hold; the owner pulls the stick and types pulled; germos restart; the day
stays until 25 s after "order: restart" (item 21d): an "order: reset failed"
or a new boot (the stick still in) then is told, and at the end it says what
was seen, asks for the stick out if it is in, and to tell the orchestrator of
any GermOS boot since (item 21h); the owner powers the HP off. Before
its end it says what the seed's "ahci:" link line read at the health mark:
as expected (nothing to do), not as expected, or not there (in both, sitting
2 waits for the orchestrator). It is never a stop: no disk part is loaded.

Sitting 2: the fetch boot, three shadow boots (each with its sweep line), the
take on the owner's word through the take gate, three live boots, and the
disk's table at probation 3/3. The identity is disk.md's Identity line, and
the day refuses while it is the placeholder (with --twin, --identity stands
in for it). On a port and with --rehearsal each live boot ends on a word the
owner types (item 21e): next, and finish on the last, asked for only once the
boot's health mark is read; a word typed sooner is told what is awaited and
not kept; the polls and L go on, no clock ends the wait, and every 60 s it
says that it waits and that there is no hurry. With --twin a live boot ends
150 s after its keyboard ready line, as before.

Sitting 2's end on a port and with --rehearsal (item 21f; plan-8d.md,
deviation 28, the owner's word of 25 December 2026): after finish the table
is read as before, the polls going on; then "Stop typing", the GermOS stick
pulled out, the word pulled typed here (polls and L going on, no clock, a
reminder every 60 s), and one more germos restart, so that the restart's
fingerprint check runs after the boot's last writes. Nothing is sent after
its "order: restart". The day is done only when both of the restart's count
lines ("molt: i8042 count", then "molt: disk count", which the seed writes
only when no finding demoted the part) came within R, no finding and no
unreadable line came before the last of them, and no new GermOS was heard
within 25 s of the order. Silence cannot show that the stick is out (the
chart's reader ends without a word if the adapter goes), so the done words
say what was heard and ask for the stick out if it is still in. Every other
ending is a stop, told by what was seen: a finding put back (the part set
aside); the remove line (the HP halted); no count line within R, or "order:
reset failed", or after both count lines an "order:" line not read whole;
GermOS starting again (the stick still in); a count line sooner than 2.9 s
after the order, which only a molt word typed on the HP in the seed's 3 s
notice writes (item 21h). From the word pulled's question
on, a stop also says what is known of the last check, and its last words are
to power the HP off whatever its screen shows, then the closing check (item
21g). With --twin sitting 2 ends as before: the frozen test 3 sends orders
to the twin after the day and wants its last line to say probation 3/3.

Item 21e's stand-ins for a line lost on the serial line, each from a line the
seed prints only there: molt: healthy <this boot> for S8: healthy, once its
count notes are over; the health mark or a count answer of 1 for S8: sweep
(the sweep's time is then said to be lost); an answer to one germos count,
sent 5 s after S8: part disk, for S7: keyboard ready; a count note while
germos restart waits, or the new boot, for order: restart; the molt: boot
note's disk state for S8: part disk. A wait for a line that may be lost says
after 3 minutes to tell the orchestrator, and never stops for it.

The silence limit L, 10 s: on a boot where the disk part is loaded, from its
"S8: part disk" line to the next "order: restart", polls go every 2 s and any
"order:" answer resets the clock; L seconds with no answer is a stop. An
order with no answer, or a garbled "order: count", is asked again after
3 s. The restart limit R, 12.4 s (item 21c): on such a boot, after "order:
restart", the restart's "molt: disk count" line, which follows the disk
part's last write, must come within R and before any "S7: alive". The boot
limit, 60 s (item 21c): in sitting 2, from that count line (or from "order:
restart" on a boot with no disk part) to the next boot's first line that
shows the disk part's state ("S8: part disk" or "molt: boot"). After an
ordered restart a lost or garbled "S7: alive" is no stop: the next line only
a boot's start prints stands for it (item 21d), after a stop too, and past a
boot's keyboard ready line such a line is a new boot (item 21e). "order:
reset failed" ends the restart limit (the seed prints it after the count
notes), and the wait that follows repeats the power-button request, only
until the new boot's first line, beginning "If you have not pressed it
yet:". A molt word answered "order: ?" three times running is a stop: the
stick may hold an older GermOS. The
fetch and the take are never sent again once sent and answered (a busy or a
"?" excepted, but a "?" to the germos count sent for a word's lost answer,
which counts as that count come back alone): a take answered with no "molt:
disk live" line, or whose answer and line are both lost, is a stop that
never says "refused", and any stop from the take's sending until that line
says the part may be live at the next boot; a fetch whose answer and line
are both lost is a stop. "! molt undo" is offered
after a stop only where one undo lands the disk slot in generic. Every stop
after the first byte from the HP begins with one line, set apart by blank
lines, "Remove the GermOS stick now. Do not restart GermOS. Power the HP
off, boot the live USB and run hp-copy.sh --closing first.", printed before
anything else is said, waited for or cleaned up, whatever the cause: a line
from the HP, silence, a closed serial line, a service that died, the take
gate, Ctrl-C, or an error in this program; a second signal is held until
the stop's lines are out. At "S7: alive" the next line is "The HP has
already started again. Power it off now." On a port a bell then rings every
second until Enter, the program goes on reading the HP, and at every later
"S7: alive" it says that line again and rings again. Nothing is sent after
the stop. Before the first byte from the HP and before any order, a failure
is a refusal to start, in its own words. The chart, the broker and the relay
ignore Ctrl-C, Ctrl-\\ and Ctrl-Z and are ended by this program at its end;
Ctrl-\\ is taken as Ctrl-C, Ctrl-Z is ignored, Ctrl-D on a terminal is
ignored, and Ctrl-S cannot freeze the terminal while the day runs.

    python3 stage8/hp-day.py <pseudo-terminal> --slot disk --sitting 1|2 --rehearsal PORT

is a rehearsal only, never the HP's day: the services as on the day, on
127.0.0.1 at PORT to PORT+2, the address checked on lo.
"""

import argparse
import hashlib
import importlib.util
import json
import math
import os
import queue
import re
import signal
import socket
import subprocess
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "broker"))
import parts  # noqa: E402
from chart import stamp  # noqa: E402
from claude_backend import refuse_api_keys  # noqa: E402
from molt import part_lookup  # noqa: E402

HP_IDENTITY = "cpu 000306a9 pci 8086:1e47:04"
SLOT = "i8042"
PROBE_PORT = 9995
SECOND_ADDRESS = "10.0.2.4"
POLL_S = 5.0            # between two germos count orders
ANSWER_S = 10.0         # an order's answer on the chart
REMIND_S = 60.0         # how often a wait says what it is waiting for
ORDER_TRIES = 3         # orders unanswered before the day stops
SHADOW_BOOTS = 3
LIVE_BOOTS = 3
MARK = re.compile(r"order: |S8: |S7: |molt: ")


WITNESS_MD = os.path.join(HERE, "WITNESS.md")
W_NAMES = ("parse_witness_record", "take_allowed", "take_refusal", "undo_line")
W = None                # WITNESS.md's block, loaded by main() before anything starts


class BlockError(Exception):
    """WITNESS.md's block is missing, does not load, or does not run: in plain words."""


def _why(exc):
    return "%s: %s" % (type(exc).__name__, exc) if str(exc) else type(exc).__name__


def _witness_block(path):
    """WITNESS.md's Python block, executed as this program's own definitions (ring 8c, ruling 5).
    Every way it can fail is a BlockError, never a traceback."""
    try:
        text = open(path, encoding="utf-8").read()
    except (OSError, ValueError) as exc:
        raise BlockError("%s does not read: %s" % (os.path.relpath(path, REPO), getattr(exc, "strerror", None) or _why(exc)))
    try:
        py = [b for i, b in parts._fences(parts._section(text, "Parsing it cold")) if i == "python"]
    except Exception as exc:
        raise BlockError("its section Parsing it cold does not read: %s" % _why(exc))
    if len(py) != 1:
        raise BlockError("its section Parsing it cold holds %d python fences, not one" % len(py))
    ns = {}
    try:
        exec(compile(py[0], path, "exec"), ns)
    except (Exception, SystemExit) as exc:
        raise BlockError("the block does not run: %s" % _why(exc))
    missing = [n for n in W_NAMES if not callable(ns.get(n))]
    if not isinstance(ns.get("WITNESS_RECORD"), str):
        missing.insert(0, "WITNESS_RECORD")
    if missing:
        raise BlockError("the block does not define %s" % ", ".join(missing))
    return ns


def witness(name, *args):
    """One of the block's functions; anything it raises, bar the record's ValueError, is a BlockError."""
    try:
        return W[name](*args)
    except Exception as exc:
        if name == "parse_witness_record" and isinstance(exc, ValueError):
            raise
        raise BlockError("%s does not run: %s" % (name, _why(exc)))


class Stop(Exception):
    """Something the day must not act past: it stops sending."""


class Day:
    def __init__(self, args):
        self.a = args
        self.log_path = args.log
        self.q = queue.Queue()
        self.services = []
        self.sk = None
        self.new_boot()
        self.th = None
        self.taken = None
        self.installed = None
        self.tally = {}

    # -- what is said and what is sent
    def say(self, text):
        print("day: " + text, flush=True)
        with open(self.log_path, "a", encoding="utf-8") as fh:
            fh.write("%s day: %s\n" % (stamp(), text))

    def stop(self, why):
        raise Stop(why)

    def new_boot(self):
        self.ready = self.healthy = False
        self.part = self.owner_esc = None
        self.count = (0, 0, 0)
        self.answer = None

    # -- the chart
    def reader(self):
        buf = b""
        while True:
            try:
                data = self.sk.recv(4096)
            except OSError:
                data = b""
            if not data:
                self.q.put(None)
                return
            buf += data
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                line = raw.replace(b"\r", b"").decode("utf-8", "replace")
                if self.a.twin:
                    with open(self.log_path, "a", encoding="utf-8") as fh:
                        fh.write("%s %s\n" % (stamp(), line))
                self.q.put(line)

    def handle(self, line):
        # The guest's own lines can land after the echo of a half-typed line,
        # as in "the calculator liorder: count 244 0 0". The line is read from
        # its last marker, as parts.py reads the chart.
        if "ERR:" in line:
            self.stop("the HP said: " + line)
        marks = list(MARK.finditer(line))
        if marks:
            line = line[marks[-1].start():]
        if line == "S7: alive":
            self.new_boot()
        elif line == "S7: keyboard ready":
            self.ready = True
        elif line == "S8: recovery owner":
            self.owner_esc = True
        elif line.startswith("S8: recovery"):
            self.stop("the HP said: " + line)
        elif line.startswith("S8: healthy"):
            self.healthy = True
        elif line.startswith("molt: %s disagree" % SLOT):
            self.stop("a disagreement between the generic and the part: " + line)
        elif line == "order: reset failed":
            self.say("The restart did not take. Please press the HP's power button, once, to power it off, and once more to power it on.")
        elif line.startswith("order: count "):
            k, p, d = (int(x) for x in line.split()[2:5])
            self.count = (k, p, d)
            self.answer = "count"
            if d:
                self.stop("the count says %d disagreements" % d)
        elif line.startswith("order: "):
            self.answer = line[len("order: "):]
        else:
            m = re.fullmatch(r"S8: part %s (shadow|live) ([0-9a-f]{16})" % SLOT, line)
            if m:
                self.part = (m.group(1), m.group(2))
                return
            m = re.fullmatch(r"molt: %s shadow ([0-9a-f]{16}) (\d+) (\d+) (\d+)" % SLOT, line)
            if m:
                self.installed = m.group(1)
                self.th = tuple(int(x) for x in m.groups()[1:])
                return
            m = re.fullmatch(r"molt: %s live ([0-9a-f]{16})" % SLOT, line)
            if m:
                self.taken = m.group(1)

    def pump(self, seconds):
        end = time.time() + seconds
        while True:
            left = end - time.time()
            try:
                line = self.q.get(timeout=max(left, 0.0)) if left > 0 else self.q.get_nowait()
            except queue.Empty:
                return
            if line is None:
                self.stop("the serial line closed")
            self.handle(line)

    def until(self, cond, what):
        last = time.time()
        while not cond():
            self.pump(0.2)
            if time.time() - last > REMIND_S:
                self.say("Still waiting for " + what + ".")
                last = time.time()

    def send(self, text):
        self.sk.sendall((text + "\n").encode())
        if self.a.twin:
            with open(self.log_path, "a", encoding="utf-8") as fh:
                fh.write("%s > %s\n" % (stamp(), text))

    def ask(self, text, before=None):
        """One order and its first answer; retried while unanswered. before(), when given,
        runs just before every send of the order, the first and each retry (item 14b)."""
        for _ in range(ORDER_TRIES):
            self.answer = None
            if before is not None:
                before()
            self.send(text)
            end = time.time() + ANSWER_S
            while self.answer is None and time.time() < end:
                self.pump(0.1)
            if self.answer is not None:
                return self.answer
        self.stop("the HP did not answer %s" % text)

    def word(self, text, before=None):
        """A molt order: retried while the guest is busy or the line was garbled.
        before() is handed to ask(), so it runs just before every send."""
        while True:
            a = self.ask(text, before)
            if a == "done":
                return
            if a == "busy":
                self.say("The HP is busy, or a key was pressed in the last 5 s. Trying again.")
            elif a != "?":
                self.stop("%s was answered: order: %s" % (text, a))
            self.pump(POLL_S + 1)

    def poll(self, index):
        self.ask("germos count")
        self.tally[index] = self.count
        self.pump(POLL_S)

    def restart(self):
        """After a restart the next line of interest is the next boot's ready."""
        while True:
            a = self.ask("germos restart")
            if a == "restart":
                self.say("Restarting the HP.")
                self.ready = False
                return
            self.say("The restart was answered: order: %s. Trying again." % a)
            self.pump(POLL_S)

    def next_boot(self, name):
        self.say("Waiting for %s." % name)
        while True:
            self.until(lambda: self.ready, name + " to reach the keyboard ready line")
            if self.owner_esc:
                self.say("Esc was held at power-on. No part loaded and nothing is demoted. Restarting.")
                self.pump(2.0)
                self.restart()
                continue
            return

    # -- the seven boots
    def boots(self):
        expect = self.sha
        self.next_boot("boot 1, the fetch. Please press the HP's power button now")
        if self.part:
            self.stop("boot 1 loaded a part, %s %s. The plan expects none." % self.part)
        self.pump(2.0)
        self.say("Boot 1: asking the HP to fetch its part.")
        self.word("germos molt %s" % SLOT)
        self.pump(2.0)
        if self.installed != expect:
            self.stop("the fetch did not install the part: installed %r, wanted %s" % (self.installed, expect))
        self.say("Boot 1: installed in shadow, %s, threshold %d boots, %d keys, %d mouse packets." % ((expect,) + self.th))
        self.restart()

        for i in range(1, SHADOW_BOOTS + 1):
            self.next_boot("boot %d, shadow %d" % (i + 1, i))
            if self.part != ("shadow", expect):
                self.stop("boot %d loaded %r, not this part in shadow" % (i + 1, self.part))
            self.say("Boot %d: the part runs in shadow. Use the keys and mouse freely." % (i + 1))
            if i < SHADOW_BOOTS:
                while not self.healthy:
                    self.poll(i)
                self.poll(i)
                self.restart()
        last = SHADOW_BOOTS
        told = 0.0
        while True:
            self.poll(last)
            k = sum(c[0] for c in self.tally.values())
            p = sum(c[1] for c in self.tally.values())
            if self.healthy and k >= self.th[1] and p >= self.th[2]:
                self.say("Boot 4: the counts are met: %d keys and %d mouse packets." % (k, p))
                self.say("Please stop typing on the HP. Type the word take here and press Enter.")
                self.wait_take()
                self.pump(1.0)
                # The take gate runs just before every send of the take, re-sends included.
                self.word("germos molt take %s" % SLOT, before=self.take_gate)
                self.pump(2.0)
                if self.taken == expect:
                    break
                self.say("The HP refused the take. Keep using the keys and mouse; the counts are checked again.")
            elif time.time() - told > 30:
                self.say("Boot 4: %d of %d keys, %d of %d mouse packets%s." % (
                    k, self.th[1], p, self.th[2], "" if self.healthy else ", waiting for the health mark"))
                told = time.time()
        self.say("The part is taken. It runs live from the next boot.")
        self.restart()

        for i in range(1, LIVE_BOOTS + 1):
            self.next_boot("boot %d, live %d" % (i + 4, i))
            if self.part != ("live", expect):
                self.stop("boot %d loaded %r, not this part live" % (i + 4, self.part))
            self.say("Boot %d: the part is live. Use the keys and mouse freely." % (i + 4))
            told = 0.0
            while True:
                self.poll(1000 + i)
                k, p, _ = self.count
                if self.healthy and (i == LIVE_BOOTS or (k > 0 and p > 0)):
                    break
                if time.time() - told > 30:
                    self.say("Boot %d: %d keys, %d mouse packets so far%s." % (
                        i + 4, k, p, "" if self.healthy else ", waiting for the health mark"))
                    told = time.time()
            if i < LIVE_BOOTS:
                self.restart()

    def wait_take(self):
        while True:
            try:
                line = input()
            except EOFError:
                self.stop("the terminal closed before the word take")
            if line.strip() == "take":
                return
            print("Type the word take, or press Ctrl-C to stop.", flush=True)

    def witness_records(self):
        """(records, None) for the witness record as it is now, or (None, why)."""
        try:
            return witness("parse_witness_record", open(self.a.witness_record, encoding="utf-8").read()), None
        except (OSError, ValueError) as exc:
            return None, str(exc)

    def take_gate(self):
        """WITNESS.md's take gate, just before each send of the take: the record read again."""
        try:
            recs, err = self.witness_records()
            if err is not None:
                self.say("The witness record does not read (%s). The take is refused." % err)
                self.stop("the witness record does not read; no take is sent")
            if not witness("take_allowed", recs, SLOT, self.sha):
                self.say(witness("take_refusal", recs, SLOT, self.sha))
                self.stop("the witness has not agreed with %s %s; no take is sent" % (SLOT, self.sha))
        except BlockError as why:
            self.say("WITNESS.md's block does not run (%s). The take is refused." % why)
            self.stop("WITNESS.md's block does not run; no take is sent")

    def finish(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "parts.py"), "--serial", self.log_path],
                           capture_output=True, text=True)
        table = [ln for ln in r.stdout.splitlines() if ln.startswith((SLOT + " ", "boots ", "disagreements ", "DISAGREES"))]
        for ln in table:
            self.say(ln)
        if r.returncode or not [ln for ln in table if "probation %d/%d" % (LIVE_BOOTS, LIVE_BOOTS) in ln]:
            self.stop("the chart's table does not say probation %d/%d" % (LIVE_BOOTS, LIVE_BOOTS))
        self.say("All seven boots are done and the table says probation %d/%d. The services stop now." % (LIVE_BOOTS, LIVE_BOOTS))
        self.say("The ring's closing word is yours.")

    # -- the checks and the services
    def preflight(self):
        refuse_api_keys()
        problems = []
        if not self.a.twin:
            if not os.path.exists(self.a.port):
                problems.append("The serial adapter %s is not there." % self.a.port)
            elif not os.access(self.a.port, os.R_OK | os.W_OK):
                problems.append("This login may not open the serial adapter %s. Its group is the fix." % self.a.port)
            ip = subprocess.run(["ip", "-4", "addr", "show", self.a.iface], capture_output=True, text=True)
            if (SECOND_ADDRESS + "/") not in ip.stdout:
                problems.append("%s does not hold the second address %s." % (self.a.iface, SECOND_ADDRESS))
            have = hashlib.sha256(open(os.path.join(OUT, "BOOTX64.EFI"), "rb").read()).hexdigest()
            seeds = [ln.split() for ln in open(os.path.join(HERE, "seed-record.md"), encoding="utf-8") if ln.startswith("seed ")]
            if have != seeds[-1][2]:
                problems.append("The build is %s, not the record's last seed, %s." % (have[:16], seeds[-1][2][:16]))
        ports = [9999, 9998, 9997] + ([] if self.a.twin else [PROBE_PORT])
        for port in ports:
            with socket.socket() as s:
                s.settimeout(0.5)
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    problems.append("Something is already listening on port %d." % port)
        key = parts.molt_key(SLOT, self.a.identity)
        part, prov = part_lookup(self.a.germline, key)
        if part is None:
            problems.append("The germline holds no part for this machine%s." % (
                ": its finding was " + str(prov.get("verdict")) if prov else ""))
        else:
            self.sha = parts.sha16(hashlib.sha256(part).hexdigest())
            recs, err = self.witness_records()
            if err is not None:
                problems.append("The witness record does not read (%s). The take is refused." % err)
            elif not witness("take_allowed", recs, SLOT, self.sha):
                problems.append(witness("take_refusal", recs, SLOT, self.sha))
                undo = witness("undo_line", recs, SLOT, self.sha)
                if undo:
                    problems.append(undo)
        if problems:
            for p in problems:
                print(p, flush=True)
            print("Nothing was started.", flush=True)
            return False
        return True

    def start(self, name, argv):
        err = open(os.path.join(OUT, "hp-8b-%s.stderr.txt" % name), "ab")
        self.services.append(subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err, cwd=REPO))

    def wait_port(self, port, addr="127.0.0.1"):
        for _ in range(100):
            with socket.socket() as s:
                s.settimeout(0.2)
                if s.connect_ex((addr, port)) == 0:
                    return True
            time.sleep(0.1)
        return False

    def start_services(self):
        py = sys.executable
        b = os.path.join(REPO, "broker")
        if self.a.twin:
            bind = ["--bind", "127.0.0.1", "--port", "9997"]
            relay = ("127.0.0.1", 9997)
        else:
            bind, relay = [], (SECOND_ADDRESS, 9999)
            self.start("probe", [py, os.path.join(b, "probe.py"), self.a.port, self.log_path])
            if not self.wait_port(PROBE_PORT):
                self.stop("the chart did not start")
        self.start("broker", [py, os.path.join(b, "molt.py"), "--collect", "--germline", self.a.germline, "--image", os.path.join(OUT, "esp.img"),
                              "--workdir", os.path.join(OUT, "hp-8b-twin"), "--record", os.path.join(OUT, "hp-8b-broker.jsonl")])
        if not self.wait_port(9999):
            self.stop("the collect broker did not start")
        self.start("relay", [py, os.path.join(b, "relay.py")] + bind + ["--log", os.path.join(OUT, "hp-8b-relay.jsonl")])
        if not self.wait_port(relay[1], relay[0]):
            self.stop("the relay did not start")
        if self.a.twin:
            self.sk = socket.socket(socket.AF_UNIX)
            for _ in range(100):
                try:
                    self.sk.connect(self.a.twin)
                    break
                except OSError:
                    time.sleep(0.1)
            else:
                self.stop("the twin's serial socket is not there")
        else:
            self.sk = socket.create_connection(("127.0.0.1", PROBE_PORT))
        threading.Thread(target=self.reader, daemon=True).start()

    def stop_services(self):
        for p in reversed(self.services):
            p.terminate()
        for p in self.services:
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()


# ---------------------------------------------------------------------------
# Ring 8d: the disk slot (stage8/plan-8d.md, item 21, and item 21b's ruling).
# Everything below runs only with --slot disk; the i8042 day above is ring
# 8c's, line for line.

DISK = "disk"
HP_CPU = "000306a9"                     # i8042's identity on this HP: the same processor
LPC_TRIPLE = "8086:1e47:04"             # the LPC bridge's; seed 3 hard-codes LPC_BDF (stage8.asm:11596)
IDENT_RE = re.compile(r"cpu ([0-9a-f]{8}) pci ([0-9a-f]{4}:[0-9a-f]{4}:[0-9a-f]{2})")   # molt.py's, with groups
HP_DISK_LINE = "S7: disk port 0 488397168 notes 2048 home 34816"   # B7: the HP's disk, on the GermOS side
DISK_POLL_S = 2.0       # a poll every 2 s on the disk slot (the owner's word M1)
SILENCE_S = 10.0        # L: three times the longest legitimate gap between answers, at least 10 s (item 3, M1)
ASK_AGAIN_S = 3.0       # an order with no answer is asked again after 3 s (item 21b, ruling 5)
ANSWER_TOTAL_S = 30.0   # and the day stops after 30 s with none, ring 8c's three tries of 10 s; L comes first where it applies
RESTART_LIMIT_S = 12.4  # R: from "order: restart" to the restart's "molt: disk count" line (item 21c, ruling 6):
                        # at least 1.5 x the HP's reckoned 7.2 s and 2 x the twin's longest; after it at most about
                        # 15 s (28.4 - 1 - R), perhaps 14 (27.4 measured), are left before S7: alive (item 21d, B3)
BOOT_LIMIT_S = 60.0     # the boot limit (item 21c, ruling 2): the restart's count line (or the order) to the next
                        # boot's first line showing the disk part's state; the HP's normal is about 14 s
SETTLE_S = 5.0          # sitting 1 stays this long after the restart's last expected line (item 21c, ruling 7)
S1_STAY_S = 25.0        # and at least this long after order: restart (item 21d, C7): the HP's S7: alive came at most
                        # 13.4 s after the order on ring 8b's chart (its S8: part line at 17.1 s), so a GermOS that
                        # starts again is seen
Q_RUN = 3               # order: ? to the same order this many times running is a stop (item 21d, B2)
STATE_RE = re.compile(r"S8: part %s |molt: boot " % "disk")     # a boot's line that shows the disk part's state
# The lines only a boot's start prints, from S7: alive to the keyboard ready line (the HP's chart of 9 November and
# the twin's): after an ordered restart, the first of them stands for a lost or garbled S7: alive (item 21d, C5).
# Lines a running boot also prints (S7: mouse ready, the sweep, the health mark) are not among them. Item 21h
# (review 1): S7: link up is a boot's start line, printed once a boot just after the nic line while the network
# card is set up (stage8.asm:3817-3819, from loader.asm:660; the HP's chart of 9 November, at every boot).
BOOT_RE = re.compile(r"S7: (edid |gop |boot services exited|gdt and paging ours|idt ready|cores found |cores woken |"
                     r"console |disk port |notebook |home |nic |link up|component region |obs page |glass core |"
                     r"keyboard ready)|S8: (sha256 |part |watchdog tco |recovery )|molt: boot ")
STATE_CHANGE_RE = re.compile(r"molt: (%s|%s) (shadow|live|demoted|undo) " % ("i8042", "disk"))   # PARTS.md:363-370
AHCI_RE = re.compile(r"ahci: port 0x([0-9a-f]{2}) cap 0x([0-9a-f]{8}) cmd 0x([0-9a-f]{8}) sctl 0x([0-9a-f]{8}) "
                     r"ssts 0x([0-9a-f]{8})")                    # the seed's link line, found anywhere in a line
COUNT_RE = re.compile(r"order: count (\d+) (\d+) (\d+)")       # anything else is a garbled count: a lost answer
RESET_ANSWER_S = 30.0   # germos disk reset's answer: its own bounded waits are under about 8 s
HOLD_ANSWER_S = 75.0    # germos tco hold answers after its 45 s
RECORD_WAIT_S = 10.0    # the broker's record line after the refused fetch
HEALTH_MARK_S = 60.0    # the health mark, 60,000 ms after the keyboard ready line (PARTS.md): words only
LIVE_DWELL_S = 150.0    # with --twin a live boot runs this long from the keyboard ready line (the notes); on a port
                        # or a rehearsal it ends on the owner's word, and a word typed sooner than this after the
                        # ready line is told that the notes may be too few (item 21e)
NEXT_WORD, FINISH_WORD = "next", "finish"   # item 21e: the word that ends a live boot, and the last live boot
WORD_REMIND_S = 60.0    # the wait for that word says this often that it waits, and that there is no hurry
TELL_AFTER_S = 180.0    # a wait for a line that may have been lost says after 3 minutes to tell the orchestrator
READY_PROBE_S = 5.0     # item 21e (review 9): no keyboard ready line 5 s after S8: part disk: one germos count
MARK_COUNTS_S = 3.0     # item 21e (review 3): the health mark's count notes, printed in its note's own turn
                        # (stage8.asm:10880-10896), are over this long after that note
RESTART_STANDIN_S = 2.0  # item 21e (review 10): a count note stands for a lost order: restart only this long after
                        # germos restart was sent: the seed writes the restart's count notes after its 3 s notice
TABLE_LIMIT_S = 120.0   # item 21e (review 8): the end-of-day table's drawing
LEFT_EVERY_S = 30.0     # a live boot says how long is left this often
BOOT_REMIND_S = 60.0    # a wait for a boot says what it waits for this often
NOTES_PER_BOOT = 7      # at least 20 notes across the three live boots (spec-8d test 5): 7 on each
SWEEP_RANGE_S = (15.8, 30.9)   # item 3: the HP's sweep, the keyboard ready line to the sweep line
GAP_HP_S = 2.4          # the longest gap between answers on the HP (plan-8d.md:110-112)
WT_S = 28.4             # item 3: ring 8a's chart, the last pet to "S7: alive" at most
PET_S = 1.0             # the last pet at most 1 s before an answer
M_FLOOR_S = 15.0        # item 3's stop: the owner's margin under 15 s
BELL_S = 1.0            # after a stop, a bell this often until Enter
STOP_WORDS = "Remove the GermOS stick now"
STOP_LINE = ("Remove the GermOS stick now. Do not restart GermOS. Power the HP off, boot the live USB and run "
             "hp-copy.sh --closing first.")
ALIVE_LINE = "The HP has already started again. Power it off now."
BELL_LINE = "When the HP is off, press Enter here to stop the bell."
AFTER_LINE = ("Only after the closing check passes, and with the orchestrator: the disk part can be set aside by "
              "holding Esc at power-on, or with ! molt undo.")
# Item 21d, C6: where one undo would not land the disk slot in generic (PARTS.md:380-384; stage8.asm:11968-12017).
AFTER_LINES_NO_UNDO = ("Only after the closing check passes, and with the orchestrator: the disk part can be set aside "
                       "by holding Esc at power-on.",
                       "Not with ! molt undo: from here it would not give the disk back to the old driver alone.")
RESTART_FAILED_LINE = ("The restart did not take. Please press the HP's power button, once, to power it off, and once "
                       "more to power it on.")
# Item 21e (review 2): the reminder, only while the new boot has not begun: the owner may have pressed it already.
POWER_REMIND_LINE = ("If you have not pressed it yet: please press the HP's power button, once, to power it off, and "
                     "once more to power it on.")
POWER_PRESSED_LINE = ("If you have already powered it off and on, do not press it again: the new boot usually shows "
                      "here within a minute. If the HP's screen has shown nothing new for 3 minutes since, tell the "
                      "orchestrator.")
TAKE_MAY_LIVE = ("The disk part may be live at the next boot.",
                 "The closing copy shows it: its last molt disk note says whether the part is live.")
AFTER_LINE_1 = "Then tell the orchestrator. HP-8d.md says what an early stop in sitting 1 means for the next boot."
# Item 21h (review 7): a GermOS boot between the sittings means a new opening copy and a new duplicate check
# before sitting 2 (plan-8d.md:73-74).
S1_AGAIN_LINE = ("If GermOS has started again on the HP since this sitting's boot, tell the orchestrator before "
                 "sitting 2: sitting 2 then starts with a new opening copy and a new duplicate check.")
S1_AGAIN_SEEN = ("Tell the orchestrator before sitting 2: GermOS started again after this sitting's boot, so sitting 2 "
                 "starts with a new opening copy and a new duplicate check.")
REFUSE_LINES = ("Nothing was started on the HP.", "If it is off, leave it off.",
                "If it is on, take the GermOS stick out and power it off.", "Then tell the orchestrator.")
# Item 21f (deviation 28): the end of sitting 2 on a port or a rehearsal: the stick out, then one more restart.
PULL_WORD = "pulled"
FINAL_COUNT_RE = re.compile(r"molt: (%s|%s) count (\d+) (\d+) (\d+) (\d+)" % ("i8042", "disk"))   # a count note, whole
FINAL_ORDER_RE = re.compile(r"order: (count \d+ \d+ \d+|restart|\?|busy|done|not healthy yet)")  # answers, whole
FINAL_STICK_IN = "The GermOS stick is still in the HP: take it out now."
FINAL_STICK_OUT = "If the GermOS stick is still in the HP, take it out now; if it is out, leave it out."
FINAL_POWER = "Power the HP off with its button now, whatever its screen shows."
FINAL_CLOSING = "Then the closing check on the live USB, by HP-8d.md, before anything else."
FINAL_NEW_BOOT = ("That new boot can have written to the disk: it writes its boot note before its keyboard ready line, "
                  "and its disk part is live from then on. The closing check judges what it wrote.")   # loader.asm:3870
# Item 21h (review 2): a boot that began by itself, in the wait for the word pulled. A watchdog's boot loads no
# part (loader.asm:3831-3833, 3974-4045), but a crash's or a power cut's may load the disk part live.
FINAL_SELF_BOOT = ("That new boot can have written to the disk, and its disk part may be live. The closing check "
                   "judges what it wrote.")
FINAL_NO_WORD = ("This program asks for no word now: the HP is restarting for its last check. What you typed was not "
                 "kept.")
# Item 21g (review 6): a running boot's own line, read whole, is never a finding: the mouse's first packet
# (stage8.asm:992-997, 10233-10238). Any other line not read whole stays unread. Item 21h (review 1): S7: link up
# is not one of them: it is a boot's start line (BOOT_RE).
FINAL_ORDINARY = ("S7: mouse ready",)
# Item 21h (review 3): the HP writes the last check's count lines only after its 3,000 ms notice (stage8.asm:11055,
# 11243-11250, 11366-11377). A molt word typed on the HP in that notice writes both count lines at once (molt_word's
# count_point, stage8.asm:11675-11677), so a count line sooner than this after the restart order is a stop. The
# true count lines in the logs came 3.004 s (the twin) and 3.007 s (the HP, 9 November) after the order at the
# soonest, 3.086 s at the latest (item 21h's README).
FINAL_SOONEST_S = 2.9
# Item 21h (review 4): after a finding in the last restart the disk part is already set aside for the next boot.
AFTER_LINE_FOUND = ("Only after the closing check passes, and with the orchestrator: if the disk part still loads at a "
                    "power-on, it can be set aside by holding Esc then.")
# Item 21g (review 6): a line typed with Enter on the HP reaches the serial line as its own text, no marker
# (the raw echo, stage8.asm:963-964, 12488-12489), as a finding line garbled out of its marker does: not told apart.
FINAL_UNREAD = ("A line came during the last check that this program could not read: %r. It may have been a finding "
                "garbled on the line, or a line typed on the HP.")
BENCH_DISK = os.path.join(HERE, "bench-disk.py")
DISK_PLAN = os.path.join(REPO, "plans", "parts", "disk.md")
QUIET = (signal.SIGINT, signal.SIGQUIT, signal.SIGTSTP)
# A rehearsal's chart: broker/probe.py's own main(), on the rehearsal's port (probe.py has no option for its port).
CHART_ON = ("import sys; sys.path.insert(0, sys.argv[1]); import probe; probe.PORT = int(sys.argv[2]); "
            "sys.exit(probe.main(sys.argv[3:]))")
PTY_MAJORS = range(136, 144)            # Linux's pseudo-terminal slaves (devices.txt, majors 136 to 143)


def mono():
    return time.monotonic()


def _quiet_child():
    """In each service, before it runs: Ctrl-C, Ctrl-\\ and Ctrl-Z typed at the owner's terminal do not reach it.
    This program ends the services itself, at its own end."""
    for sig in QUIET:
        signal.signal(sig, signal.SIG_IGN)


def is_pty(path):
    """True for a pseudo-terminal's slave: --rehearsal runs on nothing else."""
    import stat as stat_
    try:
        st = os.stat(path)
    except OSError:
        return False
    return stat_.S_ISCHR(st.st_mode) and os.major(st.st_rdev) in PTY_MAJORS


class DiskStop(Stop):
    """A stop of the disk slot's day; after holds lines said after the reason; alive marks a stop at S7: alive."""

    def __init__(self, why, after=(), alive=False):
        super().__init__(why)
        self.after = list(after)
        self.alive = alive


class Ended(BaseException):
    """A signal that ends the program (SIGTERM, SIGHUP): a stop like Ctrl-C."""


def margins(reset_ms):
    """L and M for sitting 2 from germos disk reset's time (the builder's reading of plan-8d.md:62-64):
    the longest gap between two answers is the larger of the HP's 2.4 s and one poll's 2 s plus a turn
    that holds a port reset; L is three times that, at least 10 s, rounded up to 0.1 s; M = 28.4 - 1 - L."""
    gap = max(GAP_HP_S, DISK_POLL_S + reset_ms / 1000.0)
    L = max(SILENCE_S, math.ceil(round(3 * gap * 10, 6)) / 10)
    return gap, L, round(WT_S - PET_S - L, 1)


def disk_identity_from_plan(path=DISK_PLAN):
    """(identity, None), or (None, why): disk.md's Identity line by bench-disk.py's own rule."""
    try:
        spec = importlib.util.spec_from_file_location("bench_disk_hpday", BENCH_DISK)
        bd = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bd)
        ident, placeholder = bd.identity_of(open(path, encoding="utf-8").read())
    except Exception as exc:
        return None, "plans/parts/disk.md's Identity does not read (%s)." % _why(exc)
    if placeholder:
        return None, ("plans/parts/disk.md's Identity is still the placeholder. Sitting 1 and the identity's "
                      "freeze opening come first.")
    return ident, None


class DiskDay(Day):
    """The disk slot's day: both sittings, the silence limit, the restart limit, and the stop line."""

    def __init__(self, args):
        self.halted = False             # set at a stop: nothing is sent after it
        self.heard = False              # a byte from the guest has come
        self.sent = False               # an order has gone to the guest
        super().__init__(args)
        self.sitting = args.sitting
        self.rehearsal = args.rehearsal
        self.armed = False              # the silence limit is watched: a disk part is loaded on this boot
        self.last_answer = None         # when the clock last started: the part's line or any order: answer
        self.restarting = True          # the power-on boot is expected; afterwards only an ordered restart
        self.restart_at = self.restart_by = None   # the restart limit: order: restart, and its deadline
        self.restart_times = []         # order: restart to the restart's molt: disk count line, each boot
        self.boot_by = None             # the boot limit's deadline (item 21c, ruling 2), and what it runs from
        self.boot_from = None
        self.restart_t = None           # the last order: restart, and the count lines seen after it, by slot
        self.count_seen = {}
        self.reset_failed = False       # order: reset failed since the last order: restart: the owner is waited for
        self.s1_alive = False           # sitting 1: GermOS started again after its restart (the stick still in)
        self.ahci = None                # the seed's link line, (port, cap, cmd, sctl, ssts)
        self.disk_installs = 0          # "molt: disk shadow" lines seen (item 21d, C6: where an undo leads)
        self.other_change = False       # any other state change, disagreement or demotion seen
        self.take_sent = False          # a take has gone to the HP: whether it took is told by its line alone
        self.take_maybe = False         # item 21e: and the seed may have run it (its last send not answered busy or ?)
        self.boot_expected = False      # after a stop: an ordered restart's boot not yet seen (alive_in)
        self.word_mode = args.twin is None   # item 21e: on a port or a rehearsal a live boot ends on the owner's word
        self.asking = False             # a word is being asked for: what is typed is its answer
        self.word_phase = None          # the live boots before their word: what a word typed now is told
        self.live_n = None              # the live boot the day is in, or waits for
        self.live_started = False       # and whether that boot has reached its keyboard ready line
        self.restart_asked = None       # germos restart sent and not yet answered: since when (review 10)
        self.restart_standin = False    # and its answer taken from a stand-in
        # Item 21f (deviation 28): sitting 2's last restart, the stick out, on a port or a rehearsal.
        self.final = False              # from the word pulled's question on
        self.final_sent = False         # its germos restart has gone to the HP
        self.final_t = None             # its order: restart (or the first send, when that line was lost)
        self.final_counts = {}          # slot: (time, line), each restart count note seen whole
        self.final_findings = []        # (time, line): a finding, or a count note with disagreements
        self.final_odd = []             # (time, line): a line not read, before the last count note
        self.final_early = []           # item 21h: (time, line), a count line sooner than FINAL_SOONEST_S
        self.final_reset_seen = False   # item 21h: order: reset failed came in the last restart
        self.final_done = False         # ending (1): the last check found nothing wrong
        self.final_removed = False      # ending (3): the HP's remove line came
        self.stopping = False          # a stop (or a refusal) is being said: signals are held, not raised
        self.held = []
        self.said_stop = self.said_refusal = False
        self.names = []
        self.stdin_q = queue.Queue()
        self.stdin_closed = False
        self.out_lock = threading.Lock()
        self.bell_off = threading.Event()
        self.bell_lock = threading.Lock()
        self.bell_th = None
        self.key = "Ctrl-C"
        if args.rehearsal is not None:
            self.chart_port, self.broker_port, self.relay_port = args.rehearsal, args.rehearsal + 1, args.rehearsal + 2
            self.relay_addr, self.iface = "127.0.0.1", "lo"
        elif args.twin:
            self.chart_port, self.broker_port, self.relay_port = None, 9999, 9997
            self.relay_addr, self.iface = "127.0.0.1", None
        else:
            self.chart_port, self.broker_port, self.relay_port = PROBE_PORT, 9999, 9999
            self.relay_addr, self.iface = SECOND_ADDRESS, args.iface
        local = args.twin or args.rehearsal is not None
        self.side = os.path.dirname(os.path.abspath(args.log)) if local else OUT
        self.tag = "hp-8d-s%d" % args.sitting
        self.record = os.path.join(self.side, "%s-broker.jsonl" % self.tag)
        self.record_at = 0
        self.germline = (os.path.join(self.side, "%s-germline" % self.tag) if args.sitting == 1 else args.germline)
        self.sha = None
        self.reset_ms = None
        self.first_sweep_s = None

    # -- what is said and what is sent
    def say(self, text):
        """The owner's line first, then the log; neither may raise: a stop must still be said."""
        try:
            with self.out_lock:
                print("day: " + text, flush=True)
        except (OSError, ValueError):
            pass
        try:
            with open(self.log_path, "a", encoding="utf-8") as fh:
                fh.write("%s day: %s\n" % (stamp(), text))
        except (OSError, ValueError):
            pass

    def blank(self):
        """A blank line on the owner's screen, which sets a line apart; the log is not given it."""
        try:
            with self.out_lock:
                print("", flush=True)
        except (OSError, ValueError):
            pass

    def stop(self, why, after=(), alive=False):
        raise DiskStop(why, after, alive)

    def new_boot(self):
        super().new_boot()
        self.disk_part = None
        self.disk_line = None
        self.sweep = None
        self.ready_t = self.sweep_t = None
        self.slots = set()              # the slots this boot loaded: their count lines are due at a restart
        # Item 21e: the stand-ins for a lost line, each from a line the seed prints only there (README).
        self.boot_n = None              # this boot's number, from its molt: boot note
        self.part_t = None              # when S8: part disk (or its stand-in) came
        self.ready_probe = False        # review 9: the one germos count for a lost keyboard ready line is out
        self.ready_standin = False      # and its answer stood for the line
        self.mark_note_t = None         # review 3: molt: healthy <this boot> came then; its count notes follow
        self.mark_counts = set()
        self.mark_standin = False       # the health mark taken from that note
        self.s8_healthy = False         # S8: healthy itself seen
        self.part_standin = False       # review 11: the disk part's state taken from the molt: boot note

    def send(self, text):
        if self.halted:
            raise DiskStop("an order after the stop was refused: %s" % text)
        self.sent = True
        if text.startswith("germos molt take"):
            self.take_sent = self.take_maybe = True
        super().send(text)

    def undo_leads_back(self):
        """Item 21d, C6: one "! molt undo" lands the disk slot in generic, the old driver alone, only from
        shadow <X> when the state just before X's last install named no build (PARTS.md:384; stage8.asm:
        11983-12017), and only while the disk slot is the one whose state changed last (molt_undo's ms_last).
        In sitting 2 that is: exactly one install line seen, no take sent, and no other state change,
        disagreement or demotion seen. Before the install the undo would act on i8042; from live it lands in
        shadow of the same part; after a take whose line was not seen the state is not known here."""
        return self.sitting == 2 and self.disk_installs == 1 and not self.take_sent and not self.other_change

    # -- the chart
    def reader(self):
        buf = b""
        while True:
            try:
                data = self.sk.recv(4096)
            except OSError:
                data = b""
            if not data:
                self.q.put(None)
                return
            self.heard = True
            buf += data
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                line = raw.replace(b"\r", b"").decode("utf-8", "replace")
                t = mono()
                if self.a.twin:
                    try:
                        with open(self.log_path, "a", encoding="utf-8") as fh:
                            fh.write("%s %s\n" % (stamp(), line))
                    except OSError:
                        pass
                self.q.put((t, line))

    def handle(self, t, line):
        if "ERR:" in line:
            self.stop("the HP said: " + line[line.index("ERR:"):])
        if STOP_WORDS in line:
            # Item 21f, ending (3): in the last restart, the check found a change it could not put back.
            self.final_removed = self.final
            self.stop("the HP said: " + line.strip(), after=(
                ["The last check found a change it could not put back, and the HP halted there."]
                if self.final_t is not None or (self.final and self.final_sent) else []))
        m = AHCI_RE.search(line)                # anywhere in a line: it can land after half-typed text
        if m:
            self.ahci = m.groups()
            return
        marks = list(MARK.finditer(line))
        if marks:
            line = line[marks[-1].start():]
        if line.startswith("molt: "):
            sc = STATE_CHANGE_RE.match(line)
            if sc and sc.group(1) == DISK and sc.group(2) == "shadow":
                self.disk_installs += 1
            elif sc or " disagree " in line + " " or " demoted " in line:
                self.other_change = True
        # Item 21d, C5: after an ordered restart, the first line only a boot's start prints means the new boot
        # has begun, its S7: alive lost. Item 21e (review 12): the same while a boot runs past its keyboard ready
        # line: a boot-start line then is a new boot, ordered or not (each is printed once a boot, README).
        if (self.restarting or self.ready) and line != "S7: alive" and BOOT_RE.match(line):
            self.boot_begun(t, lost=line)
        # Item 21e (review 10): while germos restart waits for its answer, a count note stands for a lost
        # order: restart. The seed writes one only at the health mark (stage8.asm:10888, over before the day
        # sends the restart), in a molt word (11677, none in flight) and in the restart (11377), after its 3 s.
        # Item 21f: in the last restart a finding line does too (the check's, before the count notes).
        if self.restart_asked is not None and not self.restarting and t - self.restart_asked >= RESTART_STANDIN_S \
                and (re.match(r"molt: (%s|%s) count " % (SLOT, DISK), line)
                     or (self.final and line.startswith("molt: ") and (" disagree " in line + " " or " demoted " in line))):
            self.restart_taken(t, standin=True)
        if self.final_t is not None and self.final_line(t, line):
            return
        if self.boot_by is not None and not self.restarting and STATE_RE.match(line):
            self.boot_by = None                 # the next boot shows the disk part's state: the boot limit ends
        if line == "S7: alive":
            self.boot_begun(t)
        elif line.startswith("S7: disk port "):
            self.disk_line = line
        elif line == "S7: keyboard ready":
            self.ready = True
            self.ready_t = t
        elif line == "S8: recovery owner":
            self.owner_esc = True
        elif line.startswith("S8: recovery"):
            self.stop("the HP said: " + line)
        elif line.startswith("S8: healthy"):
            self.healthy = self.s8_healthy = True
        elif line.startswith("S8: sweep %s " % DISK):
            self.sweep = line
            self.sweep_t = t
        elif line.startswith("molt: ") and (" disagree " in line + " " or " demoted " in line):
            self.stop("the HP found a fault in a part: " + line)
        elif re.match(r"molt: (%s|%s) count " % (SLOT, DISK), line):
            slot = line.split()[1]
            if self.restart_t is not None and self.restarting:
                self.count_seen.setdefault(slot, t)     # a restart's count note (sitting 1 waits for them)
            if slot == DISK and self.restart_by is not None:   # the restart's count note, after the part's last turn
                self.restart_times.append(round(t - self.restart_at, 3))
                self.restart_by = None
                if self.sitting == 2 and not self.reset_failed and not self.final:     # item 21f: no boot is due
                    self.boot_by, self.boot_from = t + BOOT_LIMIT_S, "the restart's 'molt: disk count' line"
            if self.mark_note_t is not None and not self.healthy and not self.restarting:
                self.mark_counts.add(slot)              # review 3: the health mark's count notes
                if self.slots and self.mark_counts >= self.slots:
                    self.mark_done()
        elif re.fullmatch(r"molt: healthy \d+", line):
            # Item 21e (review 3): "molt healthy <n>" is written only by health_mark (stage8.asm:10880-10887),
            # just before the count notes and S8: healthy: with this boot's number it stands for the mark, once
            # the count notes are over.
            if self.boot_n is not None and int(line.split()[2]) == self.boot_n and not self.healthy:
                self.mark_note_t, self.mark_counts = t, set()
                if not self.slots:
                    self.mark_done()
        elif re.match(r"molt: boot \d+( |$)", line):
            self.boot_note(t, line)
        elif line == "order: reset failed":
            if self.final:              # item 21f: ending (4); never ask to power the HP on again here
                self.final_reset_seen = True
                self.final_reset_failed()
            self.last_answer = t
            self.reset_failed = True
            self.boot_by = None         # the owner is waited for now: no limit
            self.restart_by = None      # item 21d, C8: the seed says it only after the count notes (order_do_reset)
            if self.sitting == 1:
                self.say("The restart did not take. Power the HP off with its button now, and leave it off.")
            else:
                self.say(RESTART_FAILED_LINE)
        elif line.startswith("order: count"):
            m = COUNT_RE.fullmatch(line)
            if m is None:
                return                  # garbled: a lost answer, asked again under the same limits
            k, p, d = (int(x) for x in m.groups())
            self.count = (k, p, d)
            self.answer = "count"
            self.last_answer = t
            self.ready_answered(t)
            if d:
                self.stop("the count says %d disagreements" % d)
        elif line.startswith("order: "):
            self.answer = line[len("order: "):]
            self.last_answer = t        # any answer restarts the silence clock (the owner's option b)
            self.ready_answered(t)
            if self.answer == "restart" and not self.restarting:
                self.restart_taken(t)
        else:
            m = re.fullmatch(r"S8: part (%s|%s) (shadow|live) ([0-9a-f]{16})" % (SLOT, DISK), line)
            if m:
                self.slots.add(m.group(1))
                if m.group(1) == SLOT:
                    self.part = (m.group(2), m.group(3))
                else:
                    self.disk_part = (m.group(2), m.group(3))
                    self.armed = True   # the disk part can take turns from here
                    self.last_answer = self.part_t = t
                return
            m = re.fullmatch(r"molt: %s shadow ([0-9a-f]{16}) (\d+) (\d+) (\d+)" % DISK, line)
            if m:
                self.installed = m.group(1)
                self.th = tuple(int(x) for x in m.groups()[1:])
                return
            m = re.fullmatch(r"molt: %s live ([0-9a-f]{16})" % DISK, line)
            if m:
                self.taken = m.group(1)

    def restart_taken(self, t, standin=False):
        """The restart is taken: its order: restart, or (standin, review 10) with that line lost, a count note
        while germos restart waits for its answer, or the new boot's first line then. L ends; the restart limit
        runs from the order (from the first send of germos restart when its line was lost)."""
        self.restarting = True
        self.armed = False              # L does not apply from order: restart to S7: alive; the restart limit does
        self.restart_t, self.count_seen, self.reset_failed = t, {}, False
        at = self.restart_asked if standin and self.restart_asked is not None else t
        if self.final and self.final_t is None:
            self.final_t = at           # item 21f: the last restart's lines are judged from here (final_line)
        if self.disk_part is not None and self.restart_by is None:
            self.restart_at, self.restart_by = at, max(at + RESTART_LIMIT_S, t + 1.0)
        elif self.disk_part is None and self.sitting == 2 and not self.final:
            self.boot_by, self.boot_from = t + BOOT_LIMIT_S, "'order: restart' (no disk part on that boot)"
        if standin:
            self.answer = "restart"     # germos restart's ask() ends on it
            self.last_answer = t
            self.restart_standin = True

    def mark_done(self):
        """Review 3: the health mark from its note, its count notes over (or MARK_COUNTS_S after the note)."""
        if not self.healthy:
            self.healthy = self.mark_standin = True

    # -- item 21f (deviation 28): the last restart of sitting 2, the stick out
    def final_line(self, t, line):
        """A line after the last restart's order (or its stand-in), kept for final_judge. order_do_reset
        (stage8.asm:11366-11398) prints, in this order: the check's findings (with an unrepairable one, the
        remove line and a halt: handle's first lines), i8042's count note, the disk's only when no finding
        demoted the part (count_notes), then nothing but "order: reset failed". So each count note seen whole
        is kept; a finding, or a count note with disagreements, is a finding; and before the last count note
        any line not read whole is kept as one that may have been a finding, garbled. After both count notes
        any other line is the firmware's (the twin's OVMF writes to serial), or a new boot's (boot_begun);
        but an "order:" line not read whole there may be "order: reset failed" garbled: a stop (item 21g).
        A running boot's own lines, read whole (FINAL_ORDINARY), are never a finding (item 21g). A count line
        sooner than FINAL_SOONEST_S after the order is not the last check's: a stop (item 21h).
        True when the line is used up here."""
        if line == "" or line == "S7: alive" or BOOT_RE.match(line) or line == "order: reset failed":
            return False
        if line in FINAL_ORDINARY:
            return True
        over = SLOT in self.final_counts and DISK in self.final_counts
        if line.startswith("order: "):
            if not FINAL_ORDER_RE.fullmatch(line):
                if over:
                    self.stop("after the restart's count lines a line beginning 'order:' came that this program could "
                              "not read: %r. There the HP writes only 'order: reset failed', so it may have been that "
                              "line, garbled: then the restart did not take, and the HP runs on with the old driver "
                              "alone" % line)
                self.final_odd.append((t, line))
            return False                # an answer: ask() may still wait for it
        m = FINAL_COUNT_RE.fullmatch(line)
        if m:
            if t - self.final_t < FINAL_SOONEST_S:
                # Item 21h (review 3): the HP's notice is 3 s; a molt word typed on the HP writes count lines at once.
                self.final_early.append((t, line))
                self.stop("a count line came %.1f s after the restart order, sooner than the HP's 3 s notice lets its "
                          "last check begin, so it was not that check's: a molt word typed on the HP writes its count "
                          "lines at once. This program cannot call the last check clean" % (t - self.final_t))
            if int(m.group(5)):
                self.final_findings.append((t, line))
            elif self.boot_n is not None and int(m.group(2)) != self.boot_n:
                self.final_odd.append((t, line))
            else:
                self.final_counts.setdefault(m.group(1), (t, line))
            return True
        if line.startswith("molt: ") and (" disagree " in line + " " or " demoted " in line):
            self.final_findings.append((t, line))
            return True
        if not over:
            self.final_odd.append((t, line))
        return True

    def final_judge(self, now):
        """The last restart's endings, judged between lines (watch). A finding: ending (2) once a count note
        shows the check went on past it, else a stop at R. No count note within R: ending (4). Both count
        notes, no finding and no line unread before them: ending (1), once 25 s have passed since the order
        and 5 s since the last count note with no new GermOS (boot_begun stops on one: ending (5))."""
        i8, dk = self.final_counts.get(SLOT), self.final_counts.get(DISK)
        late = now > self.final_t + RESTART_LIMIT_S
        if self.final_findings:
            if i8 or dk:
                # Item 21h (review 4): a finding may come from the disk part's last turns, in the 3 s before the
                # check (stage8.asm:11366-11373); either way it demotes the part for the next boot.
                self.stop("the HP reported a fault after the restart order, and the restart went on to its count "
                          "lines after it: its last check puts back any change it finds on the disk, and the fault "
                          "set the disk part aside, so the next boot should not load it")
            if late:
                self.stop("the HP reported a fault during its last restart, and neither a count line nor the remove "
                          "line came within %.1f s of the restart order: whether the fault was put back, or the HP "
                          "halted on it, cannot be told from here" % RESTART_LIMIT_S)
            return
        if dk and not i8:
            self.stop("the restart's 'molt: i8042 count' line was lost on the line, so this program cannot call the "
                      "last restart clean")
        if not dk:
            if late and i8:
                # Item 21g (review 1): the HP writes its count lines after the check (stage8.asm:11372-11377).
                self.stop("the restart's 'molt: disk count' line did not come within %.1f s of 'order: restart', though "
                          "its 'molt: i8042 count' line did: the HP writes its count lines after the last check, so "
                          "that check had ended, but this program cannot say what it found" % RESTART_LIMIT_S)
            if late:
                self.stop("no count line came within %.1f s of 'order: restart', the restart limit: the HP may be hung "
                          "in its last check, and a watchdog restart may follow" % RESTART_LIMIT_S)
            return
        if dk[0] - self.final_t > RESTART_LIMIT_S:
            self.stop("the restart's count lines came %.1f s after 'order: restart', later than the restart limit of "
                      "%.1f s" % (dk[0] - self.final_t, RESTART_LIMIT_S))
        if self.final_odd:
            self.stop("a line came during the last check that this program could not read, so that check cannot be "
                      "called clean")
        if now >= max(self.final_t + S1_STAY_S, max(i8[0], dk[0]) + SETTLE_S):
            self.final_done = True

    def final_reset_failed(self):
        """Ending (4), "order: reset failed": the seed says it after the count notes and the flush, and runs on
        with the old driver alone. Never a request to power the HP on again."""
        i8, dk = self.final_counts.get(SLOT), self.final_counts.get(DISK)
        clean = i8 and dk and not self.final_findings and not self.final_odd
        if clean:
            after = "Only the reset failed: the last check ran first."
        elif self.final_findings:
            # Item 21h (review 4): what was found is reported below; the HP went on past it to the reset.
            after = ("The HP went on to its reset after the fault reported below, so it did not halt on it; what "
                     "else its last check found, this program cannot say.")
        else:
            after = "So this program cannot say what the last check found."
        self.stop("the restart did not take: the HP said 'order: reset failed', and runs on with the old driver "
                  "alone", after=[after])

    def final_summary(self):
        """For a stop from the word pulled's question on: what is known of the last check, by the lines seen."""
        if self.final_t is None:
            if not self.final_sent:
                return ["The restart for the last check had not been sent: that check did not run, and the closing "
                        "check judges everything written to the disk."]     # item 21g: a new boot may have written too
            return ["Neither the answer to the restart for the last check nor any of its count lines came: the last "
                    "check may not have run, or its lines were lost."]
        ft = self.final_t
        i8, dk = self.final_counts.get(SLOT), self.final_counts.get(DISK)
        # Item 21h (review 4): a finding may come from the disk part's last turns in the 3 s before the check.
        out = ["After the restart order the HP reported: '%s', %.1f s after it: from its last check, or from the disk "
               "part's last turns just before it." % (ln, t - ft) for t, ln in self.final_findings]
        if i8 and dk:
            out.append("Both of the restart's count lines came: '%s' %.1f s and '%s' %.1f s after the restart order."
                       % (i8[1], i8[0] - ft, dk[1], dk[0] - ft))
            if not self.final_findings and not self.final_odd:
                out.append("So the last check ran and found nothing wrong: the HP writes its disk count line only "
                           "after that check, and only when no finding set the disk part aside.")
        elif dk:
            out.append("The restart's 'molt: disk count' line came (%.1f s after the restart order), which the HP "
                       "writes only after its last check and only when no finding set the disk part aside; but its "
                       "'molt: i8042 count' line, just before it, was lost." % (dk[0] - ft))
        elif i8 and self.final_findings:
            # Item 21g (review 1): count_notes leaves the disk's line out on purpose after a finding (stage8.asm:
            # 10766-10771); nothing was lost.
            out.append("The restart's 'molt: i8042 count' line came (%.1f s after the restart order), and no 'molt: "
                       "disk count' line after it: the HP leaves that line out when a finding has set the disk part "
                       "aside, as the finding reported above did." % (i8[0] - ft))
        elif i8:
            out.append("The restart's 'molt: i8042 count' line came (%.1f s after the restart order), but its 'molt: "
                       "disk count' line did not: the HP leaves that line out when a finding set the disk part aside, "
                       "so a finding's line was lost, or that count line itself was, or the HP stopped between the "
                       "two count lines." % (i8[0] - ft))     # item 21h (review 4): the stop between them too
        elif self.final_early:
            # Item 21h (review 3): the stop came at a count line sooner than the HP's notice allows.
            out.append("The day stopped %.1f s after the restart order, before the HP's last check could write its own "
                       "lines: '%s' was not one of them, and what that check finds cannot be known here."
                       % (self.final_early[0][0] - ft, self.final_early[0][1]))
        elif self.final_removed:
            out.append("No count line came: the HP halted in its last check, as its remove line says.")
        elif self.final_findings and self.final_reset_seen:
            # Item 21h (review 4): 'order: reset failed' came, so the HP did not halt on the finding.
            out.append("No count line came after the finding, though the HP went on to its reset: its 'molt: i8042 "
                       "count' line was lost on the line (the HP leaves the disk's out after a finding).")
        elif self.final_findings:
            out.append("No count line came after the finding: the HP may have halted on it with its remove line lost, "
                       "or its lines were lost.")
        else:
            out.append("None of the restart's count lines came: the last check may not have run, or its lines were "
                       "lost.")
        out += [FINAL_UNREAD % ln for _, ln in self.final_odd]
        return out

    def boot_note(self, t, line):
        """The molt: boot note (loader.asm:3870-3888, written once a boot, after every S8: part line): this
        boot's number, and the slots it loaded with their states. Review 11: with S8: part disk lost, its pair
        "disk shadow" or "disk live" stands for that line; the note names no build, so the build stays unknown
        (None) and only the state is judged."""
        words = line.split()
        self.boot_n = int(words[2])
        pairs = dict(zip(words[3::2], words[4::2]))
        for slot in pairs:
            if slot in (SLOT, DISK):
                self.slots.add(slot)
        st = pairs.get(DISK)
        if self.disk_part is None and st in ("shadow", "live"):
            self.disk_part = (st, None)
            self.part_standin = True
            self.armed = True
            self.last_answer = self.part_t = t

    def ready_answered(self, t):
        """Review 9: an answer to the one germos count sent for a lost keyboard ready line stands for it: the
        seed reads orders only in its main loop, after that line (stage8.asm:963-985)."""
        if self.ready_probe and not self.ready and not self.restarting:
            self.ready = self.ready_standin = True
            self.ready_t = self.part_t        # the HP's ready line follows S8: part by about 0.4 s (its chart)

    def boot_begun(self, t, lost=None):
        """A new boot has begun: its S7: alive, or (lost: the line) the first line only a boot's start prints,
        after an ordered restart or past a boot's keyboard ready line, which stands for an S7: alive lost or
        garbled (item 21d, C5; item 21e, review 12). Before the restart's count line, or with no restart ordered,
        it is a stop at S7: alive, whose reason names that line (an S8: recovery line says why the HP restarted).
        While germos restart waits for its answer, the new boot is that restart, its order: restart lost."""
        seen = (" (its 'S7: alive' line was lost; a later line of the new boot came: %s)" % lost) if lost else ""
        standin = False
        if not self.restarting and self.restart_asked is not None:
            self.restart_taken(t, standin=True)
            standin = True
        if self.final_t is not None:
            # Item 21f, ending (5): GermOS started again after the last restart, so the stick is still in.
            self.stop("GermOS started again after the restart for the last check, %.1f s after the restart order: the "
                      "GermOS stick is still in the HP%s" % (t - self.final_t, seen), after=[FINAL_NEW_BOOT], alive=True)
        if self.restart_by is not None:
            self.stop("the HP started again %.1f s after the restart order, before its 'molt: disk count' line, "
                      "the line that follows the disk part's last write%s" % (t - self.restart_at, seen), alive=True)
        if not self.restarting:
            # Item 21g (review 4): in the wait for the word pulled the new boot is GermOS on the disk. Item 21h
            # (review 2): a watchdog's boot loads no part, a crash's or a power cut's may load it live.
            self.stop("the HP restarted by itself, with no restart order from this program: a watchdog reset, "
                      "a crash or a power cut%s" % seen, after=[FINAL_SELF_BOOT] if self.final else [], alive=True)
        if self.sitting == 1 and self.restart_t is not None and not self.s1_alive:
            self.s1_alive = True
            self.say("GermOS has started again: the GermOS stick is still in the HP.")
            self.say("Power the HP off with its button now. Then take the stick out.")
            self.say(S1_AGAIN_SEEN)     # item 21h (review 7): plan-8d.md:73-74
        self.restarting = False
        self.armed = False
        self.new_boot()
        if standin:
            self.answer = "restart"     # item 21f (review 7): new_boot() wiped it; ask() ends on it, sending no more

    def watch(self):
        """Between lines: the silence limit, the restart limit, and every service still running.
        The limits are judged only once every line already read is handled."""
        if self.q.empty():
            now = mono()
            if self.mark_note_t is not None and not self.healthy and now - self.mark_note_t > MARK_COUNTS_S:
                self.mark_done()                # review 3: a count note lost too; they were printed in one turn
            if self.armed and self.last_answer is not None and now - self.last_answer > SILENCE_S:
                self.stop("the HP gave no answer for %.0f s, the silence limit, while its disk part could take a turn: "
                          "it may be hung, and a watchdog restart may follow" % SILENCE_S)
            if self.final_t is not None:
                self.final_judge(now)           # item 21f: the last restart has its own endings, R among them
            elif self.restart_by is not None and now > self.restart_by:
                self.stop("the HP did not finish its restart: no 'molt: disk count' line within %.1f s of 'order: "
                          "restart', the restart limit: it may be hung, and a watchdog restart may follow"
                          % RESTART_LIMIT_S)
            if self.boot_by is not None and now > self.boot_by:
                self.stop("the HP's next boot did not show its disk part's state within %.0f s of %s, the boot "
                          "limit: the serial adapter may have dropped out, or the boot may be hung, and the disk part "
                          "may be running unwatched" % (BOOT_LIMIT_S, self.boot_from))
        for name, p in zip(self.names, self.services):
            if p.poll() is not None:
                self.stop("the %s stopped (exit %s)" % (name, p.returncode))

    def pump(self, seconds):
        end = mono() + seconds
        while True:
            self.watch()
            left = end - mono()
            try:
                item = self.q.get(timeout=min(left, 0.1)) if left > 0 else self.q.get_nowait()
            except queue.Empty:
                if mono() >= end:
                    return
                continue
            if item is None:
                self.stop("the serial line closed")
            self.handle(*item)
            if self.word_phase is not None and not self.asking:
                self.early_words()

    def early_words(self, said=None):
        """Item 21e: in the live boots, a line typed before its word is asked for is answered with what is
        still awaited, and is not kept for later. A closed terminal is kept: the question then stops on it.
        Item 21f: word_phase gives the whole answer; said, when given, is used instead (a word typed just
        before a question)."""
        while True:
            try:
                w = self.stdin_q.get_nowait()
            except queue.Empty:
                return
            if w is None:
                self.stdin_closed = True
                continue
            self.say(said or self.word_phase())

    def live_line(self):
        """Item 21e's answer to a word typed before a live boot's question."""
        return ("Not yet: this program is waiting for %s. It asks for the word %s after that; what you typed was not "
                "kept." % (self.live_awaits(), FINISH_WORD if self.live_n == LIVE_BOOTS + 4 else NEXT_WORD))

    @staticmethod
    def table_line():
        """Item 21f: the answer to a word typed while the table is read."""
        return ("Not yet: this program is reading the disk's table from the log. Then it asks you to pull the GermOS "
                "stick out and type the word %s; what you typed was not kept." % PULL_WORD)

    @staticmethod
    def final_word_line():
        """Item 21f: the answer to a word typed once the word pulled is taken."""
        return FINAL_NO_WORD

    def live_awaits(self):
        """What a live boot still waits for before its word is asked for, in the owner's words."""
        if not self.live_started or self.restarting or not self.ready:
            return "boot %d to start and reach its keyboard ready line" % self.live_n
        if not self.healthy:
            left = HEALTH_MARK_S - (mono() - (self.ready_t or mono()))
            return "boot %d's health mark, about %.0f s more" % (self.live_n, max(left, 0))
        return "boot %d's health mark to be read" % self.live_n

    def until(self, cond, what):
        """A wait for a boot. Its reminders are for the waits with no limit (the power-on, the owner's power
        button after order: reset failed); while the restart limit or the boot limit runs, the limit speaks.
        Review 9: on a boot whose S8: part disk came and whose keyboard ready line has not come 5 s later, one
        germos count; its answer stands for the line (ready_answered), and silence is L's."""
        start = last = mono()
        while not cond():
            self.pump(0.2)
            if self.disk_part is not None and not self.ready and not self.restarting and not self.ready_probe \
                    and self.part_t is not None and mono() - self.part_t >= READY_PROBE_S:
                self.ready_probe = True
                self.send("germos count")
            if self.restart_by is not None or self.boot_by is not None:
                last = mono()
            elif mono() - last > BOOT_REMIND_S and self.reset_failed and self.restarting:
                # Item 21d, C8, and item 21e (review 2): after order: reset failed every reminder asks for the
                # power button again, only while the new boot has not begun, and as one the owner may have
                # obeyed already: a boot can be on its way.
                self.say("Still waiting for %s: %.0f s so far." % (what, mono() - start))
                self.say(POWER_REMIND_LINE)
                self.say(POWER_PRESSED_LINE)
                last = mono()
            elif mono() - last > BOOT_REMIND_S:
                self.say("Still waiting for %s: %.0f s so far. It usually takes under a minute." % (what, mono() - start))
                self.say("If the HP's screen has shown nothing new for 3 minutes, tell the orchestrator.")
                last = mono()

    def ask(self, text, before=None, total=ANSWER_TOTAL_S, once=False, word=False, effect=None):
        """One order and its first answer. With no answer for 3 s it is asked again: the order sent again; for
        a molt word (word), germos count, which the HP answers only once any word it is running has ended.
        When the count comes back alone: "done" if effect() shows the word took; "unseen" if it does not (item
        21d, B1 and C6: the fetch and the take, which have an effect, are never sent a second time); with no
        effect (sitting 1's refused fetch, which changes nothing) the word is sent again. once: sent once,
        never asked again. before() runs just before every send of the order, the first and each again. An
        answer of an earlier poll ("count") is not the answer of another order. Item 21e (review 4): while
        that germos count is out, an "order: ?" is its answer, the count garbled on the line: it counts as
        the count come back alone, never as the word's answer (the word's own answer comes within 3 s)."""
        self.answer = None
        if before is not None:
            before()
        self.send(text)
        start = last = mono()
        probing = False
        while True:
            self.pump(0.1)
            a = self.answer
            if a is not None:
                if a == "count" and text != "germos count" and not probing:
                    self.answer = None              # a late answer of an earlier poll
                elif a in ("count", "?") and probing:
                    if effect is not None:
                        return "done" if effect() else "unseen"
                    self.answer = None
                    probing = False
                    if before is not None:
                        before()
                    self.send(text)
                    last = mono()
                else:
                    return a
            now = mono()
            if now - start >= total:
                break
            if not once and not probing and now - last >= ASK_AGAIN_S:
                if word:
                    self.send("germos count")
                    probing = True
                else:
                    if before is not None:
                        before()
                    self.send(text)
                last = now
        self.stop("the HP did not answer %s within %.0f s%s" % (text, total, "" if once else
                                                                 ", asked again every %.0f s" % ASK_AGAIN_S))

    def poll(self, index=None):
        """germos count, then 2 s: a poll every 2 s."""
        self.ask("germos count")
        if index is not None:
            self.tally[index] = self.count
        self.pump(DISK_POLL_S)

    def poll_for(self, seconds, index=None):
        end = mono() + seconds
        while mono() < end:
            self.poll(index)

    def poll_until(self, cond, index=None, what=None, usual=None, need="Nothing is needed from you."):
        """Polls until cond(). With what, every 60 s: what is still awaited, and what is needed from the owner
        (need: never "nothing" where the owner was asked to act on this boot): the HP answers meanwhile, and L
        stops the day if it falls silent while its disk part can act. Item 21e (review 3): from 3 minutes after
        the keyboard ready line on, each reminder says to tell the orchestrator; the day never stops for it."""
        start = last = mono()
        told = False
        while not cond():
            self.poll(index)
            since = mono() - (self.ready_t or start)
            late = since >= TELL_AFTER_S
            if what is not None and (mono() - last >= BOOT_REMIND_S or (late and not told)):
                self.say("Still waiting for %s: %.0f s since the keyboard ready line. %s" % (what, since, usual))
                if late:
                    told = True
                    self.say("That is more than 3 minutes: please tell the orchestrator. The day goes on meanwhile, "
                             "and the HP still answers every %.0f s." % DISK_POLL_S)
                else:
                    self.say("%s The HP still answers every %.0f s." % (need, DISK_POLL_S))
                last = mono()

    def word(self, text, before=None, index=None, effect=None):
        """A molt order: sent again while the guest answers busy or "?" (it ran nothing then), polling
        meanwhile; before() runs just before every send, re-sends included. Returns "done", or with effect
        given: "unseen" (its answer and its line both lost) or any other answer, for the caller to judge by
        the word's line. Item 21d, B2: "?" Q_RUN times running is a stop (this GermOS does not know the
        word); a busy that goes on is told every 60 s with what to do."""
        q_run, busy_since, busy_told = 0, None, None
        while True:
            a = self.ask(text, before, word=True, effect=effect)
            if a in ("done", "unseen"):
                return a
            if a in ("busy", "?") and text.startswith("germos molt take"):
                self.take_maybe = False         # the seed ran nothing (order_busy, order_unknown)
            if a == "busy":
                q_run = 0
                now = mono()
                if busy_since is None:
                    busy_since = busy_told = now
                self.say("The HP is busy, or a key was pressed on it in the last 5 s.")
                self.say("Please stop typing on the HP. This program tries again in %.0f s." % (DISK_POLL_S + 1))
                if now - busy_told >= BOOT_REMIND_S:
                    self.say("The HP has answered busy for %.0f s. If nobody is typing on it, tell the orchestrator."
                             % (now - busy_since))
                    busy_told = now
            elif a == "?":
                busy_since = None
                q_run += 1
                if q_run >= Q_RUN:
                    self.stop("the HP answered 'order: ?' to %s %d times running: this GermOS does not know the "
                              "word, so the GermOS stick may hold an older GermOS" % (text, q_run))
            elif effect is not None:
                return a
            else:
                self.stop("%s was answered: order: %s" % (text, a))
            self.poll_for(DISK_POLL_S + 1, index)
            if effect is not None and effect():
                return "done"

    def restart(self):
        """germos restart until it is answered "order: restart". Item 21d, B2: any other answer is told once,
        then every 60 s with what to do; "?" Q_RUN times running is a stop (every GermOS since ring 8b knows
        the word, so the order line is not read)."""
        q_run, first, told = 0, None, None
        self.restart_standin = False
        self.restart_asked = mono()     # review 10: from the first send, through the asks and the polls between
        try:
            while True:
                a = self.ask("germos restart")
                if a == "restart" or self.restart_standin:
                    break
                q_run = q_run + 1 if a == "?" else 0
                if q_run >= Q_RUN:
                    self.stop("the HP answered 'order: ?' to germos restart %d times running: every GermOS since ring "
                              "8b knows that order, so the HP is not reading the order line" % q_run)
                now = mono()
                if told is None:
                    first = told = now
                    self.say("The restart was answered: order: %s. This program asks again about every %.0f s." % (
                        a, DISK_POLL_S))
                elif now - told >= BOOT_REMIND_S:
                    self.say("Still asking the HP to restart: %.0f s so far; its last answer was order: %s." % (
                        now - first, a))
                    self.say("Nothing is needed from you. If this goes on for 3 minutes, tell the orchestrator.")
                    told = now
                self.poll(None)
                if self.restart_standin:    # the restart taken meanwhile, its order: restart garbled or lost
                    break
        finally:
            self.restart_asked = None
        self.say("Restarting the HP.")
        if self.restart_standin:
            self.say("(The HP's answer to the restart was lost on the line: the restart's own count note, or the new "
                     "boot, shows it was taken.)")
        if self.restarting:             # the new boot not yet begun: its keyboard ready line is still to come
            self.ready = False

    def next_boot(self, name, power_on=False):
        if power_on:
            self.say("Then press the HP's power button once.")
            self.say("Waiting for %s: GermOS usually reaches its keyboard ready line within a minute." % name)
        else:
            self.say("Waiting for %s: GermOS usually reaches its keyboard ready line within a minute." % name)
            self.say("Nothing is needed from you.")
        self.until(lambda: self.ready, name)
        if self.owner_esc:
            self.stop("Esc was held at power-on, which the disk slot's day does not expect")

    def standin_notes(self):
        """Item 21e: after a boot's own checks passed (a stop comes before anything else is said), what stood
        for a line of its start that was lost."""
        if self.ready_standin:
            self.say("(The boot's keyboard ready line was lost on the line: the HP answered germos count, which it "
                     "does only after that line.)")
        if self.part_standin:
            self.say("(The boot's line naming its disk part was lost on the line: its boot note shows the disk part "
                     "%s, without its build.)" % self.disk_part[0])

    def wait_health(self, index, doing, need="Nothing is needed from you."):
        if not self.healthy:
            left = HEALTH_MARK_S - (mono() - (self.ready_t or mono()))
            self.say("Waiting for the health mark, %.0f s after the keyboard ready line: about %.0f s more."
                     % (HEALTH_MARK_S, max(left, 0)))
            self.say(doing)
            self.poll_until(lambda: self.healthy, index, "the health mark",
                            "It usually comes %.0f s after it." % HEALTH_MARK_S, need)
        if self.mark_standin and not self.s8_healthy:
            # Item 21f (review 10): a poll can end between the last count note and S8: healthy, which the seed
            # prints straight after them; it is called lost only if it has not come 1 s later.
            end = mono() + 1.0
            while not self.s8_healthy and mono() < end:
                self.pump(0.1)
        if self.mark_standin and not self.s8_healthy:
            self.say("(The health mark's own line was lost on the line: its molt healthy note, with this boot's "
                     "number, stands for it.)")

    def live_dwell(self, n, index, last):
        """Polls until 150 s from this boot's keyboard ready line, saying every 30 s how long is left."""
        end = (self.ready_t or mono()) + LIVE_DWELL_S
        say_at = mono()
        while mono() < end:
            if mono() >= say_at:
                self.say("Boot %d: about %.0f s left on this boot%s. Keep typing notes."
                         % (n, end - mono(), "; then the day ends" if last else "; then the HP restarts"))
                say_at += LEFT_EVERY_S
            self.poll(index)

    # -- the owner's words, read beside the polls
    def stdin_reader(self):
        """The owner's lines, read from the descriptor. An empty read on a terminal that is still open is a
        Ctrl-D: ignored, and the reader goes on (item 21c, ruling 5). A closed terminal (its settings no longer
        read) or the end of a pipe is the end of input."""
        try:
            fd = sys.stdin.fileno()
            is_tty = os.isatty(fd)
        except (OSError, ValueError, AttributeError):
            self.stdin_q.put(None)
            return
        buf = b""
        while True:
            try:
                data = os.read(fd, 4096)
            except InterruptedError:
                continue
            except OSError:
                data = b""
            if not data:
                if is_tty and _tty_open(fd):
                    time.sleep(0.05)
                    continue
                if buf.strip():
                    self.stdin_q.put(buf.decode("utf-8", "replace").strip())
                self.stdin_q.put(None)
                return
            buf += data
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                self.stdin_q.put(raw.decode("utf-8", "replace").strip())

    def drain_words(self):
        """Words typed before the question are not its answer."""
        while True:
            try:
                w = self.stdin_q.get_nowait()
            except queue.Empty:
                return
            if w is None:
                self.stdin_closed = True

    def wait_word(self, wanted, index=None, polling=True):
        """The owner's word, typed here; polls go on meanwhile when polling. Item 21f (review 10): every 60 s
        it says that it waits, and that there is no hurry, as the live boots' word does."""
        start = said = mono()
        while True:
            if self.stdin_closed:
                self.stop("the terminal closed before the word %s" % wanted)
            try:
                w = self.stdin_q.get_nowait()
            except queue.Empty:
                if polling:
                    self.poll(index)
                else:
                    self.pump(0.2)
                if mono() - said >= WORD_REMIND_S:
                    self.say("Still waiting for the word %s: %.0f s since it was asked. There is no hurry; the HP still "
                             "answers every %.0f s." % (wanted, mono() - start, DISK_POLL_S))
                    said = mono()
                continue
            if w is None:
                self.stdin_closed = True
                continue
            if w == wanted:
                return
            with self.out_lock:
                print("Type the word %s, or press Ctrl-C to stop." % wanted, flush=True)

    # -- sitting 1
    def broker_identity(self):
        """The identity, answer and kind of this sitting's disk request in the broker's record."""
        end = mono() + RECORD_WAIT_S
        while True:
            try:
                with open(self.record, "rb") as fh:
                    fh.seek(self.record_at)
                    recs = [json.loads(x) for x in fh.read().decode("utf-8").splitlines() if x.strip()]
            except FileNotFoundError:
                recs = []
            except (OSError, ValueError) as exc:
                self.stop("the broker's record %s does not read: %s" % (self.record, _why(exc)))
            disk = [r for r in recs if isinstance(r, dict) and r.get("slot") == DISK]
            if disk:
                r = disk[-1]
                return r.get("identity"), r.get("answer"), r.get("answer_kind")
            if mono() > end:
                self.stop("the broker's record holds no disk request from this sitting")
            self.pump(0.5)

    def check_identity(self, ident):
        m = IDENT_RE.fullmatch(ident or "")
        if not m:
            self.stop("the identity in the broker's record, %r, is not of the form cpu <8 hex> pci "
                      "<vendor>:<device>:<rev>" % (ident,))
        if m.group(1) != HP_CPU:
            self.stop("the identity's cpu is %s, not %s, i8042's on this HP" % (m.group(1), HP_CPU))
        if m.group(2) == LPC_TRIPLE:
            self.stop("the identity's pci triple is the LPC bridge's, %s, not the disk controller's" % LPC_TRIPLE)
        if (self.a.twin or self.rehearsal is not None) and self.a.identity and ident != self.a.identity:
            self.stop("the identity in the broker's record, %s, is not the stand-in's, %s" % (ident, self.a.identity))

    def sitting1(self):
        self.say("Check that the GermOS stick is in the HP.")
        self.next_boot("the one boot of sitting 1", power_on=True)
        if self.disk_part:
            self.stop("the boot loaded a disk part, %s %s. Sitting 1 expects none" % self.disk_part)
        if self.disk_line != HP_DISK_LINE:
            self.stop("the boot's disk line is %r, not %r" % (self.disk_line, HP_DISK_LINE))
        self.standin_notes()
        self.say("The HP's disk is the expected one: %s." % HP_DISK_LINE)
        self.pump(2.0)
        self.say("Asking the HP for its disk part. The broker must refuse: nothing is grown yet.")
        self.say("Do not type on the HP. The answer usually comes within a few seconds.")
        self.word("germos molt disk")
        self.pump(2.0)
        if self.installed or self.disk_part:
            self.stop("a disk part installed, %s. Sitting 1 expects the broker to refuse" % (self.installed or self.disk_part[1]))
        ident, answer, kind = self.broker_identity()
        named = "The broker's record is %s." % self.record
        if kind != "refusal":
            self.stop("the broker did not refuse the disk request: it answered %r" % (kind,), after=[named])
        try:
            self.check_identity(ident)
        except DiskStop as exc:
            exc.after.append(named)
            raise
        self.say(named)
        self.say("The broker refused, as it should: %s." % answer)
        self.say("The HP asked as %s. That is this machine's identity." % ident)
        self.say("It goes into plans/parts/disk.md before the grow.")
        self.wait_health(None, "Nothing is needed from you.")
        link = self.ahci                # the seed prints its link line just before the health mark's own lines
        self.say("Sending germos disk reset, once: a flush, then a reset of the disk's port.")
        self.say("Do not type on the HP. The answer usually comes within a second.")
        a = self.ask("germos disk reset", total=RESET_ANSWER_S, once=True)
        m = re.fullmatch(r"disk reset ok (\d+)", a or "")
        if not m:
            self.stop("germos disk reset was answered order: %s, not disk reset ok" % a)
        self.reset_ms = int(m.group(1))
        self.say("The disk reset took %d ms." % self.reset_ms)
        self.pump(2.0)
        self.say("Asking the HP to hold its watchdog for 45 s. Nothing is sent meanwhile.")
        self.say("Do not touch the HP. Nothing is needed from you.")
        a = self.ask("germos tco hold", total=HOLD_ANSWER_S, once=True)
        if a != "tco hold ok":
            self.stop("germos tco hold was answered order: %s, not tco hold ok" % a)
        self.say("The watchdog held for 45 s: its halt is proven on this machine.")
        self.drain_words()
        self.say("Pull the GermOS stick out of the HP now.")
        self.say("Then type the word pulled here and press Enter.")
        self.wait_word("pulled")
        self.restart()
        gap, L, M = margins(self.reset_ms)
        self.say("For sitting 2, from the disk reset's %d ms: L = %.1f s and M = %.1f s." % (self.reset_ms, L, M))
        self.say("(The longest gap between answers is about %.1f s; M = 28.4 - 1 - L.) They are in the log; "
                 "there is nothing to copy." % gap)
        if L > SILENCE_S:
            self.say("That L is above this program's %.0f s. Tell the orchestrator before sitting 2." % SILENCE_S)
        if M < M_FLOOR_S:
            self.say("That M is under %.0f s, item 3's stop. Tell the orchestrator before sitting 2." % M_FLOOR_S)
        late = self.settle()
        if self.s1_alive:
            pass                        # what to do was said at the line itself
        elif self.reset_failed:
            self.say(FINAL_STICK_OUT)   # item 21h (review 7): the power-off was said at the line itself
        else:
            # Item 21d, C7, and item 21h (review 7): only what was seen, as at sitting 2's end; the stick asked out
            # if it is in; a GermOS boot after this sitting's means a new opening copy (plan-8d.md:73-74).
            if late:
                self.say("Its count note's line did not come within %.1f s of the restart order: the HP may not have "
                         "finished its restart, or that line was lost." % RESTART_LIMIT_S)
            else:
                self.say("The HP's restart began: its count note's line came.")
            self.say("No new GermOS was heard on the serial line within %.0f s of the restart order." % S1_STAY_S)
            self.say(self.silence_line("" if late else " after the count note's line"))
            self.say(FINAL_STICK_OUT)
            self.say("Power the HP off with its button now, whatever its screen shows.")
            self.say(S1_AGAIN_LINE)
        for line in self.link_verdict(link):
            self.say(line)
        self.say("Sitting 1 is done.")
        self.say("Next: the identity %s goes into plans/parts/disk.md before the grow." % ident)

    def settle(self):
        """Sitting 1 after order: restart (item 21c, ruling 7; item 21d, C7): the restart's count lines, one
        for each slot this boot loaded (the last expected line; order: restart itself when none is due),
        within R; then until 5 s after the last of them and at least 25 s after order: restart, so that an
        order: reset failed, or a GermOS that starts again (the stick still in), is heard and told at its
        line. True if a count line did not come."""
        self.say("Waiting %.0f s for the HP's restart: if GermOS starts again, the stick is still in. Nothing is "
                 "needed from you." % S1_STAY_S)
        due, late = sorted(self.slots), False
        last = self.restart_t if self.restart_t is not None else mono()
        while not self.s1_alive and not self.reset_failed:
            seen = [self.count_seen.get(s) for s in due]
            if all(x is not None for x in seen):
                last = max([last] + seen)
                break
            if mono() > last + RESTART_LIMIT_S:
                late, last = True, mono()
                break
            self.pump(0.1)
        end = max(max(last, self.restart_t or last) + SETTLE_S, (self.restart_t or last) + S1_STAY_S)
        while mono() < end:
            self.pump(min(0.1, max(end - mono(), 0.0)))
        return late

    def link_verdict(self, link):
        """Sitting 1's word on the seed's ahci: line, as it stood at the health mark (item 21c, ruling 10;
        loader.asm:5207-5218). Never a stop: no disk part is loaded."""
        if link is None:
            return ["The disk's link line (ahci:) did not come by the health mark.",
                    "Sitting 2 must not start before the orchestrator has read this sitting's log."]
        port, cap, cmd, sctl, ssts = link
        said = "port 0x%s, ssts 0x%s, sctl 0x%s" % (port, ssts, sctl)
        if ssts[-1] == "3" and ssts[-3] in "126" and sctl[-1] == "0":
            return ["The disk's link reads as expected (%s). Nothing to do." % said]
        return ["The disk's link does not read as expected (%s)." % said,
                "Sitting 2 must not start before the orchestrator has read it."]

    # -- sitting 2
    def sitting2(self):
        expect = self.sha
        self.say("The silence limit is %.0f s." % SILENCE_S)
        self.say("While the disk part can act, this program asks the HP every %.0f s." % DISK_POLL_S)
        self.say("%.0f s with no answer stops the day." % SILENCE_S)
        if self.word_mode:              # item 21e: which way the live boots end, said once
            self.say("Each live boot ends when you type a word here: %s after boots 5 and 6, %s after boot 7. This "
                     "program asks for it." % (NEXT_WORD, FINISH_WORD))
            self.say("After boot 7 you pull the GermOS stick out and type %s here; then the HP restarts once more, "
                     "for its last check." % PULL_WORD)
        else:
            self.say("In the twin each live boot ends by itself, %.0f s after its keyboard ready line: no word is "
                     "asked for it." % LIVE_DWELL_S)
        self.say("Put the GermOS stick back in the HP.")
        self.next_boot("boot 1, the fetch", power_on=True)
        if self.disk_part:
            self.stop("boot 1 loaded a disk part, %s %s. The plan expects none" % self.disk_part)
        self.standin_notes()
        self.pump(2.0)
        self.say("Boot 1: asking the HP to fetch its disk part.")
        self.say("Do not type on the HP. The answer usually comes within a few seconds.")
        a = self.word("germos molt disk", effect=lambda: self.installed == expect)
        self.pump(2.0)
        if self.installed != expect:
            # Item 21d, C6: the fetch is never sent a second time; from here a fetch that did not install and a
            # lost install line look the same.
            shows = "The closing copy shows whether the disk part was installed."
            if a == "unseen":
                self.stop("the fetch's answer and its 'molt: disk shadow' line were both lost: whether the disk part "
                          "was installed cannot be told from here, and a second fetch would install it twice",
                          after=[shows])
            if self.installed is not None:
                self.stop("the fetch installed %s, not %s" % (self.installed, expect), after=[shows])
            self.stop("the fetch was answered 'order: %s', and no 'molt: disk shadow %s' line came: from here a fetch "
                      "that did not install and a lost line look the same" % (a, expect),
                      after=["The disk part may be installed in shadow. " + shows])
        self.say("Boot 1: installed in shadow, %s, threshold %d boots, %d sweeps, %d reads." % ((expect,) + self.th))
        # The seed takes a restart only after the health mark on a boot that loaded a part (i8042 here).
        self.wait_health(None, "Nothing is needed from you.")
        self.restart()

        calc = "Launch the calculator once on this boot, if not yet done; nothing else is needed from you."
        for i in range(1, SHADOW_BOOTS + 1):
            n = i + 1
            self.next_boot("boot %d, shadow %d" % (n, i))
            if not self.part_is("shadow", expect):
                self.stop("boot %d loaded %r, not this disk part in shadow" % (n, self.disk_part))
            self.standin_notes()
            self.say("Boot %d: the disk part runs in shadow beside the old driver." % n)
            self.say("Please launch the calculator once on this boot.")
            if self.sweep is None:
                self.say("Waiting for the sweep line: usually 15 to 31 s after the keyboard ready line.")
            # Item 21e (review 3): the seed's health mark waits for the sweep's end (stage8.asm:10256-10277), and a
            # count answer's first number is 1 only once the sweep is whole (10832, 11189): either shows a lost
            # sweep line.
            self.poll_until(lambda: self.sweep is not None or self.healthy or self.count[0] >= 1, i, "the sweep line",
                            "It usually comes 15 to 31 s after it.", calc)
            if self.sweep is None:
                self.say("Boot %d: the sweep line was lost on the line. %s shows the sweep done." % (
                    n, "The health mark" if self.healthy else "A count answer"))
                self.say("Lost with it: this boot's sweep time%s. Nothing is made up for %s." % (
                    ", and item 3's range check on it" if i == 1 and not self.a.twin else "",
                    "them" if i == 1 and not self.a.twin else "it"))
                self.wait_health(i, "Please launch the calculator, if not yet done on this boot.", calc)
                self.say("Boot %d: the health mark is in." % n)
                self.poll(i)
                if i < SHADOW_BOOTS:
                    self.restart()
                continue
            took = self.sweep_t - self.ready_t if self.sweep_t and self.ready_t else None
            self.say("Boot %d: %s%s." % (n, self.sweep, "" if took is None else ", %.1f s after the keyboard ready line" % took))
            if i == 1:
                self.first_sweep_s = took
                if not self.a.twin and took is not None and took > SWEEP_RANGE_S[1]:
                    self.stop("the first shadow boot's sweep took %.1f s, above item 3's range of %.1f to %.1f s"
                              % ((took,) + SWEEP_RANGE_S))
                if not self.a.twin and took is not None and took < SWEEP_RANGE_S[0]:
                    self.say("That is quicker than item 3's range of %.1f to %.1f s. It is reported, and the day "
                             "goes on." % SWEEP_RANGE_S)
            self.wait_health(i, "Please launch the calculator, if not yet done on this boot.", calc)
            self.say("Boot %d: the health mark is in." % n)
            self.poll(i)
            if i < SHADOW_BOOTS:
                self.restart()
        told = None
        while True:
            self.poll(SHADOW_BOOTS)
            s = sum(c[0] for c in self.tally.values())
            r = sum(c[1] for c in self.tally.values())
            if s >= self.th[1] and r >= self.th[2]:
                self.say("Boot 4: the counts are met: %d sweeps and %d reads." % (s, r))
                self.drain_words()
                self.say("Please stop typing on the HP.")
                self.say("Then type the word take here and press Enter.")
                self.wait_word("take", SHADOW_BOOTS)
                # The take gate runs just before every send of the take, re-sends after busy or "?" included.
                a = self.word("germos molt take %s" % DISK, before=self.take_gate, index=SHADOW_BOOTS,
                              effect=lambda: self.taken == expect)
                self.pump(2.0)
                if self.taken == expect:
                    break
                # Item 21d, B1: the take is never sent a second time once answered. The seed refuses a take on its
                # console alone (stage8.asm:11897-11964, 11655-11659) and answers order: done all the same, so a
                # refusal and a lost or garbled 'molt: disk live' line look the same from here: a stop at once.
                after = list(TAKE_MAY_LIVE)
                if a == "unseen":
                    self.stop("the take's answer and its 'molt: disk live' line were both lost: whether the disk part "
                              "is live cannot be told from here", after=after)
                self.stop("the take was answered 'order: %s', but no 'molt: disk live %s' line came: from here a "
                          "refusal by the HP and a lost line look the same" % (a, expect), after=after)
            elif told is None or mono() - told > 30:
                self.say("Boot 4: waiting for the counts: %d of %d sweeps and %d of %d reads so far."
                         % (s, self.th[1], r, self.th[2]))
                if r < self.th[2]:
                    self.say("Please launch the calculator once more: it adds reads.")
                if s < self.th[1]:
                    self.say("The sweeps are short, and this boot adds none. Tell the orchestrator.")
                told = mono()
        self.say("The disk part is taken. It runs live from the next boot.")
        # Item 21e: from here a word typed before its question is told what is still awaited (early_words).
        self.live_n = 5
        if self.word_mode:
            self.word_phase = self.live_line
        self.restart()

        notes = "Keep typing notes, and launch the calculator once if not yet done; nothing else is needed from you."
        for i in range(1, LIVE_BOOTS + 1):
            n = i + 4
            last = i == LIVE_BOOTS
            self.live_n, self.live_started = n, False
            self.next_boot("boot %d, live %d" % (n, i))
            self.live_started = True
            if not self.part_is("live", expect):
                self.stop("boot %d loaded %r, not this disk part live" % (n, self.disk_part))
            self.standin_notes()
            self.say("Boot %d: the disk part is live; every write is read back at once." % n)
            self.say("Please type %d notes on this boot." % NOTES_PER_BOOT)
            self.say("Please launch the calculator once on this boot.")
            if self.word_mode:
                self.say("After the health mark this program asks for the word %s: the boot ends when you type it."
                         % (FINISH_WORD if last else NEXT_WORD))
            else:
                self.say("In the twin this boot ends by itself, %.0f s after its keyboard ready line." % LIVE_DWELL_S)
            self.wait_health(1000 + i, "Keep typing notes.", notes)
            self.say("Boot %d: the health mark is in." % n)
            if self.word_mode:
                self.live_word(n, 1000 + i, last)
                if last:
                    self.word_phase = self.table_line   # item 21f: the table, then the stick and pulled
                else:
                    self.live_n, self.live_started = n + 1, False
            else:
                self.live_dwell(n, 1000 + i, last)
            self.poll(1000 + i)
            if not last:
                self.restart()
        if not self.word_mode:
            self.word_phase = None

    def part_is(self, state, expect):
        """This boot's disk part is the expected one in state: by its S8: part line, or (review 11) by its molt
        boot note when that line was lost, which shows the state alone."""
        return self.disk_part is not None and self.disk_part[0] == state and self.disk_part[1] in (expect, None)

    def live_word(self, n, index, last):
        """Item 21e: a live boot on a port or a rehearsal ends when the owner types its word (next; finish on
        the last), asked only now that the health mark is read. The polls and L go on; no clock ends the wait;
        every 60 s it says that it waits and that there is no hurry. A word typed sooner than LIVE_DWELL_S after
        the ready line is told once that the notes may be too few, and taken all the same. Nothing is typed
        for the owner."""
        w, other = (FINISH_WORD, NEXT_WORD) if last else (NEXT_WORD, FINISH_WORD)
        # Item 21f (review 8): a word typed since the last line came, before this question, is not its answer.
        self.early_words("Not yet: that came before this program asked for the word %s, and was not kept." % w)
        self.say("When you have typed %d notes on this boot, type the word %s here and press Enter." % (NOTES_PER_BOOT, w))
        self.say("Then %s. There is no hurry: this program asks the HP every %.0f s meanwhile." % (
            "this program reads the disk's table, and asks you to pull the GermOS stick out for one more restart"
            if last else "the HP restarts", DISK_POLL_S))
        self.asking = True
        start = said = mono()
        try:
            while True:
                if self.stdin_closed:
                    self.stop("the terminal closed before the word %s" % w)
                try:
                    got = self.stdin_q.get_nowait()
                except queue.Empty:
                    self.poll(index)
                    if mono() - said >= WORD_REMIND_S:
                        self.say("Still waiting for the word %s: %.0f s since it was asked. There is no hurry; the HP "
                                 "still answers every %.0f s." % (w, mono() - start, DISK_POLL_S))
                        said = mono()
                    continue
                if got is None:
                    self.stdin_closed = True
                    continue
                if got == w:
                    ran = mono() - (self.ready_t or start)
                    if ran < LIVE_DWELL_S:
                        self.say("This boot ran %.0f s from its keyboard ready line, under the %.0f s the day gives a "
                                 "boot for its %d notes: you may have typed fewer than %d. The word is taken all the "
                                 "same; the closing check counts the notes." % (ran, LIVE_DWELL_S, NOTES_PER_BOOT,
                                                                                NOTES_PER_BOOT))
                    self.say("Boot %d: the word %s is taken." % (n, w))
                    return
                if got == other:
                    self.say("%s is the word for %s. On this boot the word is %s." % (
                        other, "boots 5 and 6" if last else "boot 7, the last", w))
                elif got == "":
                    self.say("Type the word %s and press Enter when the notes are typed, or press Ctrl-C to stop." % w)
                else:
                    self.say("That is not the word %s. Type the word %s and press Enter, or press Ctrl-C to stop."
                             % (w, w))
        finally:
            self.asking = False

    def finish_disk(self):
        """The planned end: the table from the log while the polls go on, then the owner's three acts."""
        self.say("Boot 7 is done. The disk's table is read from the log now; the HP is still asked every %.0f s."
                 % DISK_POLL_S)
        got = {}
        try:
            proc = subprocess.Popen([sys.executable, os.path.join(HERE, "parts8d.py"), "--serial", self.log_path],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    text=True, cwd=REPO)
        except Exception as exc:
            self.stop("the chart's table could not be drawn: %s" % _why(exc))

        def table():
            try:
                got["out"] = proc.communicate()[0]
            except Exception as exc:
                got["err"] = exc
        th = threading.Thread(target=table, daemon=True)
        th.start()
        end = mono() + TABLE_LIMIT_S
        while th.is_alive():
            if mono() > end:            # item 21e (review 8): the drawing has a limit
                try:
                    proc.kill()
                except OSError:
                    pass
                self.stop("the chart's table (stage8/parts8d.py --serial on the log) was not drawn within %.0f s"
                          % TABLE_LIMIT_S)
            self.poll(1000 + LIVE_BOOTS)
        if "err" in got:
            self.stop("the chart's table could not be drawn: %s" % _why(got["err"]))
        table = [ln for ln in got.get("out", "").splitlines()
                 if ln.startswith(("i8042 ", "disk ", "boots ", "sweeps ", "disagreements ", "DISAGREES"))]
        for ln in table:
            self.say(ln)
        di = [k for k, ln in enumerate(table) if ln.startswith("disk ")]
        ok = di and any("probation %d/%d" % (LIVE_BOOTS, LIVE_BOOTS) in ln for ln in table[di[-1]:])
        if proc.returncode or not ok:
            self.stop("the chart's table does not say probation %d/%d for the disk" % (LIVE_BOOTS, LIVE_BOOTS))
        if self.word_mode:
            self.final_end()            # item 21f: on a port or a rehearsal, the stick out and one more restart
            return
        self.halted = True
        self.say("Stop typing.")
        self.say("Power the HP off.")
        self.say("Take the GermOS stick out.")
        self.say("The services stop now.")
        self.say("Next, by HP-8d.md: the closing check on the live USB.")
        self.say("The ring's closing word comes after that check.")
        self.say("Sitting 2 is done: all seven boots, and the disk's table says probation %d/%d." % (LIVE_BOOTS, LIVE_BOOTS))

    def final_end(self):
        """Item 21f (deviation 28): sitting 2's end on a port or a rehearsal, as sitting 1's: stop typing, the
        stick out, the word pulled typed here (the polls and L going on, no clock), germos restart, and
        nothing sent after its order: restart. Then final_judge decides: ending (1) here, a stop otherwise."""
        self.say("Stop typing on the HP.")
        self.early_words(self.table_line())     # words typed while the table was read: answered, not kept
        self.word_phase = None
        self.final = True
        self.say("Pull the GermOS stick out of the HP now. Leave the HP on.")
        self.say("Then type the word %s here and press Enter." % PULL_WORD)
        self.wait_word(PULL_WORD, 1000 + LIVE_BOOTS)
        self.word_phase = self.final_word_line      # a word typed from here, pulled twice among them
        self.say("Asking the HP to restart once more, for its last check: it reads again every sector fingerprinted "
                 "on this boot. Do not touch the HP; nothing is needed from you.")
        self.final_sent = True
        self.restart()
        self.halted = True              # nothing is sent after the restart's order
        self.say("Waiting %.0f s for the restart: its last check, then the reset. If GermOS starts again, the stick "
                 "is still in." % S1_STAY_S)
        while not self.final_done:
            self.pump(0.1)
        ft = self.final_t
        i8, dk = self.final_counts[SLOT], self.final_counts[DISK]
        self.word_phase = None
        self.say("The last check found nothing wrong.")
        self.say("The restart's count lines came with no finding before them: '%s' %.1f s and '%s' %.1f s after the "
                 "restart order. The HP writes its disk count line only after that check, and only when no finding "
                 "set the disk part aside." % (i8[1], i8[0] - ft, dk[1], dk[0] - ft))
        self.say("That check read again every sector fingerprinted on this boot, after the disk part's last turn, "
                 "and each matched its fingerprint.")
        # Item 21g (review 2): only what was heard. broker/probe.py's reader ends silently if the adapter goes
        # (:60-76), so silence cannot show the stick is out; the owner's acts are the same either way.
        self.say("No new GermOS was heard on the serial line within %.0f s of the restart order." % S1_STAY_S)
        self.say(self.silence_line(" after the count lines"))
        self.say(FINAL_STICK_OUT)
        self.say("This check does not replace the closing check on the live USB, which still comes next.")
        self.say("Sitting 2 is done: all seven boots, the disk's table says probation %d/%d, and the last check found "
                 "nothing wrong." % (LIVE_BOOTS, LIVE_BOOTS))
        self.say("The services stop now.")
        self.say(FINAL_POWER)
        self.say("Next, by HP-8d.md: the closing check on the live USB. The ring's closing word comes after that "
                 "check.")

    def silence_line(self, after):
        """Item 21h (review 6): what the silence after a restart can show. With the serial adapter's path gone
        (as preflight reads it) the line has stopped working; with it there, the line may still have stopped."""
        if not self.a.twin and self.a.port and not os.path.exists(self.a.port):
            return ("The serial adapter %s is not there now, so the serial line stopped working at some time%s: this "
                    "silence cannot show that the GermOS stick is out." % (self.a.port, after))
        return ("That alone cannot show that the GermOS stick is out: a serial line that stopped working%s would look "
                "the same from here." % after)

    def take_gate(self):
        """WITNESS.md's take gate for the disk, just before each send of the take: the record read again.
        A refusal is a stop; its words are said after the stop line."""
        try:
            recs, err = self.witness_records()
            if err is not None:
                self.stop("the witness record does not read (%s); no take is sent" % err)
            if not witness("take_allowed", recs, DISK, self.sha):
                self.stop("the witness has not agreed with %s %s; no take is sent" % (DISK, self.sha),
                          after=[witness("take_refusal", recs, DISK, self.sha)])
        except BlockError as why:
            self.stop("WITNESS.md's block does not run (%s); no take is sent" % why)

    # -- the checks and the services
    def preflight(self):
        refuse_api_keys()
        problems = []
        if not self.a.twin:
            if not os.path.exists(self.a.port):
                problems.append("The serial adapter %s is not there." % self.a.port)
            elif not os.access(self.a.port, os.R_OK | os.W_OK):
                problems.append("This login may not open the serial adapter %s. Its group is missing from this "
                                "login." % self.a.port)
            ip = subprocess.run(["ip", "-4", "addr", "show", self.iface], capture_output=True, text=True)
            if (self.relay_addr + "/") not in ip.stdout:
                problems.append("%s does not hold the address %s." % (self.iface, self.relay_addr))
            try:
                have = hashlib.sha256(open(os.path.join(OUT, "BOOTX64.EFI"), "rb").read()).hexdigest()
                seeds = [ln.split() for ln in open(os.path.join(HERE, "seed-record.md"), encoding="utf-8")
                         if ln.startswith("seed ")]
                if have != seeds[-1][2]:
                    wrong = "The build is %s, not the record's last seed, %s." % (have[:16], seeds[-1][2][:16])
                    if self.rehearsal is None:
                        problems.append(wrong)
                    else:
                        print("Rehearsal only: %s A real day refuses here." % wrong, flush=True)
            except (OSError, IndexError) as exc:
                problems.append("The build stage8/out/BOOTX64.EFI or stage8/seed-record.md does not read: %s." % _why(exc))
        if self.rehearsal is not None:
            ports = [self.chart_port, self.broker_port, self.relay_port]
        else:
            ports = [9999, 9998, 9997] + ([] if self.a.twin else [PROBE_PORT])
        for port in ports:
            with socket.socket() as s:
                s.settimeout(0.5)
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    problems.append("Something is already listening on port %d." % port)
        try:
            with open(self.log_path, "a", encoding="utf-8"):
                pass
        except OSError as exc:
            problems.append("The log %s cannot be written: %s." % (self.log_path, _why(exc)))
        if self.sitting == 1:
            # No germline and no witness preflight: the broker serves an empty germline of this run's own.
            try:
                os.makedirs(self.germline, exist_ok=True)
                if os.listdir(self.germline):
                    problems.append("Sitting 1's own germline %s is not empty." % self.germline)
            except OSError as exc:
                problems.append("Sitting 1's own germline %s cannot be made: %s." % (self.germline, _why(exc)))
        else:
            if (self.a.twin or self.rehearsal is not None) and self.a.identity:
                ident, why = self.a.identity, None
            else:
                ident, why = disk_identity_from_plan()
            if why:
                problems.append(why)
            else:
                part, prov = part_lookup(self.germline, parts.molt_key(DISK, ident))
                if part is None:
                    problems.append("The germline holds no disk part for this machine%s." % (
                        ": its finding was " + str(prov.get("verdict")) if prov else ""))
                else:
                    self.sha = parts.sha16(hashlib.sha256(part).hexdigest())
                    recs, err = self.witness_records()
                    if err is not None:
                        problems.append("The witness record does not read (%s). The take is refused." % err)
                    elif not witness("take_allowed", recs, DISK, self.sha):
                        problems.append(witness("take_refusal", recs, DISK, self.sha))
                        undo = witness("undo_line", recs, DISK, self.sha)
                        if undo:
                            problems.append(undo)
        if problems:
            self.refusal_lines(problems, plain=True)
            return False
        return True

    def start(self, name, argv):
        err = open(os.path.join(self.side, "%s-%s.stderr.txt" % (self.tag, name)), "ab")
        self.services.append(subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err,
                                              cwd=REPO, preexec_fn=_quiet_child))
        self.names.append({"probe": "chart (broker/probe.py)", "broker": "collect broker", "relay": "relay"}[name])

    def start_services(self):
        py = sys.executable
        b = os.path.join(REPO, "broker")
        if self.a.twin:
            bind = ["--bind", "127.0.0.1", "--port", "9997"]
        else:
            if self.rehearsal is None:
                bind = []
                self.start("probe", [py, os.path.join(b, "probe.py"), self.a.port, self.log_path])
            else:
                bind = ["--bind", self.relay_addr, "--port", str(self.relay_port), "--broker-port", str(self.broker_port)]
                self.start("probe", [py, "-c", CHART_ON, b, str(self.chart_port), self.a.port, self.log_path])
            if not self.wait_port(self.chart_port):
                self.stop("the chart did not start")
        try:
            self.record_at = os.path.getsize(self.record)
        except OSError:
            self.record_at = 0
        self.start("broker", [py, os.path.join(b, "molt.py"), "--collect", "--germline", self.germline,
                              "--image", os.path.join(OUT, "esp.img"), "--workdir", os.path.join(self.side, "%s-twin" % self.tag),
                              "--record", self.record] + ([] if self.broker_port == 9999 else ["--port", str(self.broker_port)]))
        if not self.wait_port(self.broker_port):
            self.stop("the collect broker did not start")
        self.start("relay", [py, os.path.join(b, "relay.py")] + bind + ["--log", os.path.join(self.side, "%s-relay.jsonl" % self.tag)])
        if not self.wait_port(self.relay_port, self.relay_addr):
            self.stop("the relay did not start")
        if self.a.twin:
            self.sk = socket.socket(socket.AF_UNIX)
            for _ in range(100):
                try:
                    self.sk.connect(self.a.twin)
                    break
                except OSError:
                    time.sleep(0.1)
            else:
                self.stop("the twin's serial socket is not there")
        else:
            self.sk = socket.create_connection(("127.0.0.1", self.chart_port))
        threading.Thread(target=self.reader, daemon=True).start()
        threading.Thread(target=self.stdin_reader, daemon=True).start()

    # -- the end of a day that did not reach its planned end
    def reason(self, exc):
        if isinstance(exc, Stop):
            return str(exc)
        if isinstance(exc, KeyboardInterrupt):
            return "%s was pressed" % self.key
        if isinstance(exc, Ended):
            return "the program was told to end (%s)" % exc
        if isinstance(exc, SystemExit):
            return "the program was told to end (exit %s)" % exc.code
        return "an error in this program: %s" % _why(exc)

    def trace(self, exc):
        if not isinstance(exc, (Stop, KeyboardInterrupt, Ended, SystemExit)):
            try:
                with open(self.log_path, "a", encoding="utf-8") as fh:
                    fh.write("".join("%s trace: %s\n" % (stamp(), ln.rstrip("\n"))
                                     for ln in traceback.format_exception(type(exc), exc, exc.__traceback__)))
            except OSError:
                pass

    def refusal_lines(self, reasons, plain=False):
        """Before the first byte from the guest and before any order: a refusal to start, not a stop."""
        self.halted = True
        for line in list(REFUSE_LINES) + list(reasons):
            if plain:
                try:
                    print(line, flush=True)
                except (OSError, ValueError):
                    pass
            else:
                self.say(line)

    def refused(self, exc):
        self.said_refusal = True
        self.refusal_lines(["Why: %s." % self.reason(exc)])
        self.trace(exc)

    def bell(self):
        while True:
            with self.bell_lock:
                if self.bell_off.is_set():
                    self.bell_th = None
                    return
            try:
                with self.out_lock:
                    sys.stdout.write("\a")
                    sys.stdout.flush()
            except (OSError, ValueError):
                with self.bell_lock:
                    self.bell_th = None
                return
            self.bell_off.wait(BELL_S)

    def ring(self):
        """The bell, every second until Enter: started, or started again after Enter had stopped it."""
        with self.bell_lock:
            self.bell_off.clear()
            if self.bell_th is None:
                self.bell_th = threading.Thread(target=self.bell, daemon=True)
                self.bell_th.start()

    def stopped(self, exc):
        """The stop: its one line before anything else, set apart by blank lines; at S7: alive the power-off
        line next; the bell from then on (a real port); then why and what comes after. self.stopping is set
        before this runs, so a signal meanwhile is held (main_disk's handler), never raised."""
        self.halted = True
        # Item 21d, C5 after the stop: an ordered restart (or the power-on) whose boot has not yet been seen.
        self.boot_expected = self.restarting and not getattr(exc, "alive", False)
        if getattr(exc, "alive", False):
            self.ready = False          # the stop came at a new boot's first line: its later lines are that boot's
        self.blank()
        self.say(STOP_LINE)
        self.said_stop = True
        self.blank()
        if not self.a.twin and not isinstance(exc, Ended):
            self.drain_words()
            if not self.stdin_closed:
                self.ring()
        if getattr(exc, "alive", False):
            self.say(ALIVE_LINE)
            self.blank()
        self.say("Why the day stopped: %s." % self.reason(exc))
        after = [line for line in getattr(exc, "after", ()) if line]
        # Item 21e (review 5): from the take's sending until its molt: disk live line is seen, whatever the
        # stop (silence, Ctrl-C, a closed line), the part may be live at the next boot.
        if self.sitting == 2 and self.take_maybe and self.taken != self.sha and TAKE_MAY_LIVE[0] not in after:
            after += list(TAKE_MAY_LIVE)
        if self.final:                  # item 21f: what is known of the last check, and the stick
            try:
                after += self.final_summary()
            except Exception:           # the stop's lines must still come
                after.append("What is known of the last check could not be said: tell the orchestrator.")
            after.append(FINAL_STICK_IN if getattr(exc, "alive", False) and self.final_t is not None
                         else FINAL_STICK_OUT)
        for line in after:
            self.say(line)
        if self.sitting == 1:
            self.say(AFTER_LINE_1)
        elif self.undo_leads_back():
            self.say(AFTER_LINE)
        elif self.final and self.final_findings:
            # Item 21h (review 4): a fault reported in the last restart has set the disk part aside already.
            self.say(AFTER_LINE_FOUND)
            self.say(AFTER_LINES_NO_UNDO[1])
        else:
            for line in AFTER_LINES_NO_UNDO:
                self.say(line)
        if self.final:                  # item 21f: the last words, whatever the HP's screen shows
            self.say(FINAL_POWER)
            self.say(FINAL_CLOSING)
        self.trace(exc)

    def stop_now(self, exc):
        """The first act of every end but the planned one: the stop's lines (or, before the first byte from
        the HP and before any order, the refusal's). Signals are held from its first statement on; one that
        came before it is caught here and the lines are said all the same."""
        for _ in range(8):
            try:
                self.stopping = True
                if self.said_stop or self.said_refusal:
                    return None
                if not self.heard and not self.sent:
                    self.refused(exc)
                    return "refused"
                self.stopped(exc)
                return "stopped"
            except BaseException:       # a signal that came before self.stopping was set
                continue
        return None

    def end(self, exc):
        """Every end but the planned one: the stop's lines first. True when, on a port, the wait after the
        stop follows (main_disk runs it outside its except clause, where Ctrl-C ends the program again)."""
        kind = self.stop_now(exc)
        if kind != "stopped" or self.a.twin or isinstance(exc, Ended) or self.held:
            return False
        if self.stdin_closed:
            self.say("The terminal is closed, so the bell cannot be stopped. This program ends now, and its services.")
            return False
        self.say("Nothing more will be sent to the HP.")
        self.say(BELL_LINE)
        return True

    def alive_in(self, line):
        """An S7: alive in this line; or (item 21d, C5) while the boot of an ordered restart is still expected,
        the first line only a boot's start prints, which stands for a lost or garbled S7: alive."""
        marks = list(MARK.finditer(line))
        line = line[marks[-1].start():] if marks else line
        # Item 21e (review 12): past a boot's keyboard ready line, a boot-start line is a new boot whose S7:
        # alive was lost, ordered or not; self.ready follows the boot as the lines come.
        if line == "S7: alive" or ((self.boot_expected or self.ready) and BOOT_RE.match(line)):
            self.boot_expected = False
            self.ready = line == "S7: keyboard ready"
            return True
        if line == "S7: keyboard ready":
            self.ready = True
        return False

    def after_stop(self):
        """A real port, after a stop (item 21c, ruling 1): the HP is still read until the program ends, and
        nothing is sent. At every S7: alive the power-off line, set apart by blank lines, and the bell again,
        even if Enter had stopped it; when the stop came during an ordered restart, the new boot's first
        boot-start line stands for its S7: alive if that is lost (alive_in). Enter stops the bell; Ctrl-C ends
        the program; a closed terminal too."""
        told_closed = False
        self.stopping = False           # from here Ctrl-C ends the program
        if self.held:
            return
        try:
            while True:
                try:
                    w = self.stdin_q.get(timeout=0.1)
                except queue.Empty:
                    w = ""
                else:
                    if w is None:
                        self.stdin_closed = True
                        self.bell_off.set()
                        self.say("The terminal closed. This program ends now, and its services.")
                        return
                    if not self.bell_off.is_set():
                        self.bell_off.set()
                        self.say("The bell is off. The chart is still recording everything the HP says.")
                        self.say("Tell the orchestrator to read the log, %s." % os.path.relpath(self.log_path, REPO))
                        self.say("Press Ctrl-C here when the orchestrator says, to end this program and its services.")
                while True:
                    try:
                        item = self.q.get_nowait()
                    except queue.Empty:
                        break
                    if item is None:
                        if not told_closed:
                            told_closed = True
                            self.say("The serial line closed: this program no longer hears the HP.")
                        continue
                    if self.alive_in(item[1]):
                        self.blank()
                        self.say(ALIVE_LINE)
                        self.blank()
                        self.ring()
                        self.say(BELL_LINE)
        except BaseException:
            pass


def _tty_open(fd):
    """True while fd is a terminal whose settings still read: a hung-up terminal answers EIO."""
    try:
        import termios
        termios.tcgetattr(fd)
        return True
    except Exception:
        return False


def _ixon_off():
    """Output flow control off on the owner's terminal while the day runs (Ctrl-S must not freeze it)."""
    try:
        import termios
        fd = sys.stdin.fileno()
        if not os.isatty(fd):
            return None
        old = termios.tcgetattr(fd)
        new = list(old)
        new[0] &= ~termios.IXON
        termios.tcsetattr(fd, termios.TCSANOW, new)
        return fd, old
    except Exception:
        return None


def _tty_back(saved):
    if saved:
        try:
            import termios
            termios.tcsetattr(saved[0], termios.TCSANOW, saved[1])
        except Exception:
            pass


def main_disk(args, default_record):
    """The disk slot's day (ring 8d items 21 and 21b): refusals first, then one sitting."""
    if os.geteuid() == 0:
        print("hp-day.py: the disk slot's day does not run as root; nothing was started.", flush=True)
        return 2
    local = args.twin or args.rehearsal is not None
    if args.identity and not local:
        print("hp-day.py: --identity is for the twin or a rehearsal only in the disk slot (plans/parts/disk.md holds "
              "the HP's); nothing was started.", flush=True)
        return 2
    if not local and os.path.realpath(args.witness_record) != os.path.realpath(default_record):
        print("hp-day.py: --witness-record %s is not the witness record %s. Another record is for the twin or a "
              "rehearsal only; nothing was started." % (args.witness_record, os.path.relpath(default_record, REPO)), flush=True)
        return 1
    if args.port and args.twin:
        print("hp-day.py: a serial port and --twin together; nothing was started.", flush=True)
        return 2
    if args.rehearsal is not None:
        base = args.rehearsal
        if args.twin or not args.port:
            print("hp-day.py: --rehearsal needs a pseudo-terminal as its port, and no --twin; nothing was started.", flush=True)
            return 2
        if not 1024 <= base <= 65533 or set(range(base, base + 3)) & set(range(9995, 10000)):
            print("hp-day.py: --rehearsal's ports %d to %d must lie within 1024 to 65535 and avoid 9995 to 9999; "
                  "nothing was started." % (base, base + 2), flush=True)
            return 2
        if not is_pty(args.port):
            print("hp-day.py: --rehearsal runs only on a pseudo-terminal, and %s is not one; nothing was started."
                  % args.port, flush=True)
            return 2
    if not args.port and not args.twin:
        print("usage: python3 stage8/hp-day.py <serial port> --slot disk --sitting 1|2", flush=True)
        return 1
    if args.log is None:
        args.log = os.path.join(OUT, "hp-8d-sitting%d.log" % args.sitting)
    day = DiskDay(args)

    def on_signal(signum, _frame):
        """Ctrl-C, Ctrl-\\, SIGTERM and SIGHUP. While a stop (or a refusal) is being said, or its exception
        is being handled on the way there, a signal is held and acted on once the lines are out (item 21c,
        ruling 9): the stop line cannot be lost, nor its reason. The first one marks the stop begun."""
        if day.stopping or isinstance(sys.exc_info()[1], (Stop, KeyboardInterrupt, Ended)):
            day.stopping = True
            day.held.append(signum)
            return
        day.stopping = True
        if signum == signal.SIGQUIT:
            day.key = "Ctrl-\\"
        if signum in (signal.SIGINT, signal.SIGQUIT):
            raise KeyboardInterrupt
        raise Ended(signal.Signals(signum).name)
    for sig in (signal.SIGINT, signal.SIGQUIT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, on_signal)
    signal.signal(signal.SIGTSTP, signal.SIG_IGN)
    saved = _ixon_off()
    try:
        wait = False
        try:
            try:
                ready = day.preflight()
            except BlockError as why:
                day.refusal_lines(["WITNESS.md's block does not run (%s)." % why], plain=True)
                return 1
            if not ready:
                return 1
            try:
                day.start_services()
                day.say("The day has started: sitting %d of the disk slot." % args.sitting)
                day.say("This program sends every order to the HP. Log: %s" % os.path.relpath(args.log, REPO))
                if args.sitting == 1:
                    day.sitting1()
                else:
                    day.sitting2()
                    day.finish_disk()
                return 0
            except BaseException as exc:        # every end but the planned one: the stop line first
                wait = day.end(exc)
        except BaseException as exc:            # a signal before the line above, or in preflight
            wait = wait or day.end(exc)
        if wait:
            day.after_stop()                    # outside the except clauses: Ctrl-C ends it
        return 1
    finally:
        day.stopping = True
        day.halted = True
        day.bell_off.set()
        day.stop_services()
        _tty_back(saved)
        try:
            sys.stdout.flush()
        except (OSError, ValueError):   # the terminal is gone: nothing more can be shown, and the exit code stays
            sys.stdout = open(os.devnull, "w")


def main(argv):
    global W
    try:
        W = _witness_block(WITNESS_MD)
    except BlockError as why:
        print("hp-day.py: WITNESS.md's block does not load (%s); nothing was started." % why, flush=True)
        return 1
    default_record = os.path.join(REPO, W["WITNESS_RECORD"])
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("port", nargs="?", default=None, help="the serial adapter, as broker/chart.py names it")
    ap.add_argument("--twin", default=None, metavar="SOCK", help="the guest's serial on this QEMU socket instead of a port")
    ap.add_argument("--slot", choices=(SLOT, DISK), default=None,
                    help="the slot of the day: i8042 (the default, ring 8b's day) or disk (ring 8d; needs --sitting)")
    ap.add_argument("--sitting", type=int, choices=(1, 2), default=None,
                    help="with --slot disk only: 1, the identity, the reset and the hold; 2, shadow to live")
    ap.add_argument("--identity", default=None,
                    help="the machine the part must be keyed to (i8042: default %s; disk: with --twin or --rehearsal "
                         "only, in place of plans/parts/disk.md's Identity line)" % HP_IDENTITY)
    ap.add_argument("--germline", default=os.path.join(REPO, "germline"))
    ap.add_argument("--iface", default="eno2")
    ap.add_argument("--log", default=None,
                    help="default stage8/out/hp-8b.log, or stage8/out/hp-8d-sitting<N>.log for the disk slot")
    ap.add_argument("--witness-record", default=default_record,
                    help="the witness record the take gate reads (WITNESS.md); another than the default only with "
                         "--twin, or in the disk slot --rehearsal")
    ap.add_argument("--rehearsal", type=int, default=None, metavar="PORT",
                    help="with --slot disk only, never on the HP's day: the port is a pseudo-terminal standing in for "
                         "the serial port, and the chart, the collect broker and the relay listen on 127.0.0.1 at "
                         "PORT, PORT+1 and PORT+2")
    args = ap.parse_args(argv)
    if args.sitting is not None and args.slot != DISK:
        print("hp-day.py: --sitting is for --slot disk only; nothing was started.", flush=True)
        return 2
    if args.rehearsal is not None and args.slot != DISK:
        print("hp-day.py: --rehearsal is for --slot disk only; nothing was started.", flush=True)
        return 2
    if args.slot == DISK and args.sitting is None:
        print("hp-day.py: --slot disk needs --sitting 1 or --sitting 2; nothing was started.", flush=True)
        return 2
    if args.slot == DISK:
        return main_disk(args, default_record)
    if args.identity is None:
        args.identity = HP_IDENTITY
    if args.log is None:
        args.log = os.path.join(OUT, "hp-8b.log")
    if not args.twin and os.path.realpath(args.witness_record) != os.path.realpath(default_record):
        print("hp-day.py: --witness-record %s is not the witness record %s. Another record is for the twin only "
              "(--twin); nothing was started." % (args.witness_record, os.path.relpath(default_record, REPO)), flush=True)
        return 1
    if not args.port and not args.twin:
        print("usage: python3 stage8/hp-day.py <serial port>", flush=True)
        return 1
    day = Day(args)
    try:
        ready = day.preflight()
    except BlockError as why:
        print("hp-day.py: WITNESS.md's block does not run (%s); nothing was started." % why, flush=True)
        return 1
    if not ready:
        return 1
    try:
        day.start_services()
        day.say("The day has started. This program sends every order. Log: %s" % os.path.relpath(args.log, REPO))
        day.boots()
        day.finish()
        return 0
    except Stop as why:
        day.say("STOPPED: %s" % why)
        if args.twin:
            return 1
        day.say("Nothing more will be sent. The services stay up. Tell Cowork to read the log. Ctrl-C ends this program.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        return 1
    except KeyboardInterrupt:
        day.say("Ended by Ctrl-C.")
        return 1
    finally:
        day.stop_services()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
