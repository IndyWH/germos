#!/usr/bin/env python3
"""stage9/pretend_efibootmgr.py - a pretend efibootmgr for stage9/checkday.py, never for a real machine.

It keeps the firmware's list in the JSON file named by PRETEND_EFI and answers as efibootmgr 18 does, for the
calls bootentry.py makes: no arguments (the list), --create-only --disk D --part P --label L --loader F, and
--bootorder X. What the pretend firmware does otherwise is set in the same file:
  refuse_create   efibootmgr fails, and nothing is made
  drop_created    efibootmgr says nothing wrong, but the firmware does not keep the entry
  revert_order    an order is taken, but reads back as it was (the firmware changes it back)
An order naming an entry that does not exist is refused, and nothing is written, as efibootmgr does.
Every call is appended to the file's "calls".
"""

import json
import os
import sys

HD = "HD({part},GPT,{guid},0x11000,0x20000)/File({loader})"


def show(st):
    print("BootCurrent: %s" % st.get("current", "0001"))
    print("Timeout: 0 seconds")
    print("BootOrder: %s" % ",".join(st["order"]))
    for n in sorted(st["entries"]):
        name, path = st["entries"][n]
        print("Boot%s* %s\t%s" % (n, name, path))


def main(argv):
    path = os.environ["PRETEND_EFI"]
    with open(path) as fh:
        st = json.load(fh)
    st.setdefault("calls", []).append(argv)
    rc = 0
    if argv and argv[0] == "--create-only":
        a = dict(zip(argv[1::2], argv[2::2]))
        if st.get("refuse_create"):
            print("Could not prepare Boot variable: No space left on device", file=sys.stderr)
            rc = 5
        else:
            n = next("%04X" % i for i in range(0x10000) if "%04X" % i not in st["entries"])
            if not st.get("drop_created"):
                st["entries"][n] = [a["--label"], HD.format(part=a["--part"], guid=st["part_guid"], loader=a["--loader"])]
            show(st)
    elif argv and argv[0] == "--bootorder":
        want = [x.upper() for x in argv[1].split(",")]
        missing = [x for x in want if x not in st["entries"]]
        if missing:
            print("efibootmgr: Boot%s does not exist" % missing[0], file=sys.stderr)
            rc = 8
        else:
            if not st.get("revert_order"):
                st["order"] = want
            show(st)
    elif not argv:
        show(st)
    else:
        print("efibootmgr: the pretend does not know %r" % argv, file=sys.stderr)
        rc = 2
    with open(path + ".tmp", "w") as fh:
        json.dump(st, fh, indent=1)
    os.replace(path + ".tmp", path)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
