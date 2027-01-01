#!/usr/bin/env python3
"""stage9/bootentry.py - one firmware boot entry for GermOS's boot partition (stage9/spec-9a.md).

    python3 bootentry.py DISK

Run as root on the HP's live Ubuntu after bootdisk.py install has PASSED. It makes one entry named
GermOS for partition 3's \\EFI\\BOOT\\BOOTX64.EFI with efibootmgr --create-only (an entry of ours that is
there already is used, never made twice), then puts it in the boot order right after the last USB
entry (by its device path or its name); with no USB entry in the order, before the first network
entry, else at the end. Every number that was in the order stays, in its old sequence. The entry and
the order are read back: the entry's partition GUID must be ours, and an order that reads back
otherwise is written again as it was, and said so. efibootmgr writes nothing when asked for an order
naming an entry that does not exist: that is "the order is unchanged", said so. It deletes no entry,
ever, and prints the whole list before and after. It refuses unless the machine was started by UEFI.
A firmware that does not keep the entry, or the order, is a STOPPED of this step only: the install
stands, and the HP may find the boot partition by itself. Last line PASSED, or STOPPED and why.
Exit 0, 1 when stopped, 2 for usage. Python 3, standard library only.
"""

import os
import re
import subprocess
import sys

EFIBOOTMGR = "efibootmgr"
LABEL = "GermOS"
LOADER = "\\EFI\\BOOT\\BOOTX64.EFI"
PART = 3
PART_GUID = "4a1d9c52-7e3b-4f60-9d8e-5b2c0f9a6e17"     # bootdisk.py's entry 2
ENTRY = re.compile(r"Boot([0-9A-Fa-f]{4})(\*?)\s?(.*)")
USB = re.compile(r"USB\(|UsbClass\(|UsbWwid\(|\bUSB\b", re.I)
NETWORK = re.compile(r"MAC\(|IPv4\(|IPv6\(|Uri\(|\bPXE\b|\bNetwork\b|\bIPv[46]\b|\bHTTP\b", re.I)
STANDS = "The install still stands: the HP may find the boot partition by itself."


class Stop(Exception):
    pass


def say(line):
    print(line, flush=True)


def efi(*args):
    """efibootmgr with args: (exit code, its output lines)."""
    try:
        r = subprocess.run([EFIBOOTMGR] + list(args), capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Stop("efibootmgr could not be run: %s" % exc)
    return r.returncode, (r.stdout + r.stderr).splitlines()


def listing():
    """The firmware's list: (order as numbers, {number: (name, path)}, the raw lines)."""
    rc, lines = efi()
    if rc:
        raise Stop("efibootmgr could not read the firmware's list: %s" % " / ".join(lines[-2:]))
    order, entries = None, {}
    for line in lines:
        if line.startswith("BootOrder:"):
            order = [x.upper() for x in line.split(":", 1)[1].strip().split(",") if x.strip()]
        m = ENTRY.fullmatch(line.rstrip())
        if m and not line.startswith(("BootOrder", "BootCurrent", "BootNext")):
            name, _, path = m.group(3).partition("\t")
            entries[m.group(1).upper()] = (name.strip(), path.strip())
    return order or [], entries, lines


def show(title, lines):
    say(title)
    for line in lines:
        say("    " + line)


def ours(entries):
    return [n for n, (name, path) in sorted(entries.items())
            if PART_GUID in path.lower() and LOADER.lower() in path.lower().replace("/", "\\")]


def is_usb(entry):
    return bool(USB.search(entry[1]) or USB.search(entry[0]))


def is_network(entry):
    return bool(NETWORK.search(entry[1]) or NETWORK.search(entry[0]))


def wanted(order, entries, mine):
    """The order with ours right after the last USB entry; else before the first network entry; else
    at the end. Every other number stays, in its old sequence."""
    rest = [n for n in order if n != mine]
    usb = [i for i, n in enumerate(rest) if n in entries and is_usb(entries[n])]
    net = [i for i, n in enumerate(rest) if n in entries and is_network(entries[n])]
    at = usb[-1] + 1 if usb else net[0] if net else len(rest)
    return rest[:at] + [mine] + rest[at:]


def check_entry(entries, mine):
    name, path = entries[mine]
    m = re.search(r"HD\((\d+),GPT,([0-9A-Fa-f-]{36})", path)
    if not m or int(m.group(1)) != PART or m.group(2).lower() != PART_GUID:
        raise Stop("entry Boot%s does not name GermOS's boot partition (%s): it is left as it is. %s"
                   % (mine, path or "no device path", STANDS))
    say("the entry Boot%s reads back: %s, partition %d, GUID %s, %s" % (mine, name, PART, PART_GUID, LOADER))


def put_order(new, old, entries):
    """Writes new; reads it back. Returns a Stop's reason, or None when it reads back as written."""
    rc, lines = efi("--bootorder", ",".join(new))
    now, entries2, _ = listing()
    if now == new:
        say("the boot order written and read back: %s" % ",".join(now))
        return None
    if rc and now == old:
        missing = [n for n in new if n not in entries2]
        return ("efibootmgr wrote nothing%s (%s), so the order is unchanged: %s" %
                (" because the order names entries that do not exist: %s" % ",".join(missing) if missing else "",
                 " / ".join(lines[-2:]) or "exit %d" % rc, ",".join(now)))
    say("the boot order reads back %s, not %s: the old order is written again" % (",".join(now), ",".join(new)))
    rc, lines = efi("--bootorder", ",".join(old))
    back, entries3, _ = listing()
    if back == old:
        return "the firmware did not keep the new order; the old order is back: %s" % ",".join(back)
    if rc and back == now:
        missing = [n for n in old if n not in entries3]
        return ("the firmware did not keep the new order, and efibootmgr wrote nothing when the old order was asked "
                "for%s, so the order is unchanged since: %s" %
                (" (it names entries that do not exist: %s)" % ",".join(missing) if missing else "", ",".join(back)))
    return "the firmware did not keep the new order, and the old order reads back %s" % ",".join(back)


def run(disk):
    if not os.path.isdir(os.path.join(ROOT, "sys", "firmware", "efi")):
        raise Stop("this computer was not started by UEFI, so it has no firmware boot list to change. %s" % STANDS)
    old, entries, lines = listing()
    show("the firmware's list before:", lines)
    try:
        return change(disk, old, entries)
    except Stop:
        try:
            show("the firmware's list after:", listing()[2])
        except Stop as why:
            say("the firmware's list after could not be read: %s" % why)
        raise


def change(disk, old, entries):
    mine = ours(entries)
    if mine:
        mine = mine[0]
        say("an entry of ours is there already: Boot%s; it is used" % mine)
    else:
        rc, out = efi("--create-only", "--disk", disk, "--part", str(PART), "--label", LABEL, "--loader", LOADER)
        for line in out:
            if not ENTRY.fullmatch(line.rstrip()) and not line.startswith(("BootOrder", "BootCurrent", "Timeout")):
                say("efibootmgr: " + line)
        _, entries, _ = listing()
        made = ours(entries)
        if rc or not made:
            raise Stop("the firmware did not keep a new entry for GermOS (efibootmgr exit %d). %s" % (rc, STANDS))
        mine = made[0]
        say("the entry made: Boot%s, %s" % (mine, LABEL))
    check_entry(entries, mine)
    new = wanted(old, entries, mine)
    why = None
    if new == old:
        say("the boot order is already right: %s" % ",".join(old))
    else:
        say("the boot order was %s; it is to be %s" % (",".join(old) or "empty", ",".join(new)))
        why = put_order(new, old, entries)
    if why:
        raise Stop("%s. The GermOS entry stays in the list. %s" % (why, STANDS))
    _, _, lines = listing()
    show("the firmware's list after:", lines)
    return "the GermOS entry Boot%s is in the boot order right where it belongs" % mine


ROOT = "/"


def main(argv):
    if len(argv) != 1:
        say("usage: bootentry.py DISK")
        return 2
    try:
        done = run(argv[0])
    except Stop as why:
        say("STOPPED: %s" % why)
        return 1
    say("PASSED: %s" % done)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
