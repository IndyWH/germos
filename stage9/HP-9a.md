# HP-9a.md: GermOS starts from the HP's own disk (ring 9a)

**The owner's page. Not frozen, not a criterion.** Part 1 is all the owner needs: on the day the orchestrator gives it in chat, one
step in each message, and waits for the owner's word before the next. Part 2 is the orchestrator's. Part 3 is for when something
goes otherwise.

---

# Part 1: the owner's steps

About 30 minutes. The HP is on now, with the GermOS stick in. On the table: the Ubuntu stick. No other stick or card near the HP.
The serial cable and the network cable stay in.

1. Hold the HP's power button in until it is off. Take the GermOS stick out and put it away.

2. Put the Ubuntu stick in the HP, and switch the HP on.

3. In the stick's own list, choose Ubuntu, then **normal mode**, then **Try or Install Ubuntu**.

4. Wait for the desktop. Leave the welcome window alone. **Tell Claude.**

5. When Claude says so, paste this on mlrig:

   ```
   bash ~/Projects/germos/stage9/day/boot
   ```

6. On the HP, press **Ctrl + Alt + T**. A black window opens. Type this line in it, and press Enter:

   ```
   sudo systemd-run agetty -a ubuntu ttyS0
   ```

   Now only mlrig's screen matters. Type nothing more on the HP.

7. mlrig says **PASSED** and asks to shut the HP down. Type **y** and press Enter.

8. When the HP asks, take the Ubuntu stick out, and press Enter on the HP.

9. When the HP is off, **tell Claude**. Press its power button only when Claude says so.

10. **GermOS is on the HP's screen, with no stick in.** Tell Claude.

11. Put the Ubuntu stick in. Tell Claude. Claude restarts the HP over the cable.
    The stick's own list comes. **Choose nothing in it.** Tell Claude.
    If GermOS comes in place of the stick's list, tell Claude that.

12. Take the Ubuntu stick out. Hold the power button in until the HP is off. **Tell Claude.**

13. When Claude says so, press the power button once. **GermOS is there again.** Tell Claude.
    Claude restarts the HP once more over the cable. Then the closing word is yours.

## If GermOS ever says "Remove the GermOS stick now"

From now on, pulling a stick does not keep GermOS away: it starts from the disk.

1. Hold the HP's power button in until it is off.
2. Take any GermOS stick out. Put the Ubuntu stick in.
3. Switch the HP on, and tap **F9**. Choose the USB stick.
   Do this with F9 **every time**, until Claude says the HP has shown that a stick comes first.
4. At the desktop, tell Claude. Leave the HP on.
   Claude first takes GermOS's start away from the disk, and only then makes the copy. Paste only what Claude gives you.

Never start the HP without the Ubuntu stick after those words, until Claude says so.

---

# Part 2: the orchestrator's list

## Before the day

- The owner's copy, `~/Projects/germos`, is at the commit that holds `stage9/HP-9a-SHA256SUMS`: boot-day.py refuses to start unless
  the repo's `bootdisk.py` and `bootentry.py` are the ones it lists. The three lines, in full:

  | File served | SHA-256 |
  |---|---|
  | `bootdisk.py` | `dd7f6192a109ad53b71f9416d5ba30c7580172a6aa0e7e63888775d61d9c618d` |
  | `bootentry.py` | `fbcda2c316c8e821fd6f520e94f2549e373b3ee7f5487966170461cc18bc2c7e` |
  | `esp.img` | `03b9799b74d4b7ea5002ac4a4c923c370ff2943ea69bd14e49f419db8598ae6c` |

- The image, `stage9/out/esp-9a.img` (git ignores it), is made beforehand, **as the owner's account, never with sudo**, by
  `stage9/mkesp.py` from seed 4's `stage8/out/release-8d/BOOTX64.EFI` (in the owner's copy since ring 8d). Its folder is made first
  if it is missing. This one line, as it is:

  ```
  mkdir -p ~/Projects/germos/stage9/out && python3 ~/Projects/germos/stage9/mkesp.py ~/Projects/germos/stage9/out/esp-9a.img
  ```

  Its last line ends `sha256 03b9799b74d4b7ea5002ac4a4c923c370ff2943ea69bd14e49f419db8598ae6c`, the `esp.img` line above; any other
  sum, or `mkesp: FAILED`, and the day waits. The same input gives the same bytes. The paste would make the image itself if it were
  missing, and it checks all three files against the sums before it serves anything.
- The paste finds the serial adapter by itself (the one entry under the serial ports' by-id folder); the owner's login is in `uucp`
  since ring 8d. Port 8088 on 192.168.1.107 is free. No builder run is on.
- Kiln's screen stays on, as on every HP day: `systemd-inhibit --what=idle:sleep --why=GermOS-HP-day sleep 6h` in a window of its own.

## The opening in mlrig's firewall

The same as ring 8d's, and only for the live session's address. **Set it when the owner says the desktop is there** (step 4), HP_ADDR
found as in HP-8d.md Part 2 (the HP's network card `6c:3b:e5:3b:86:45` in `ip neigh show dev eno2`):

```
sudo ufw allow in on eno2 from HP_ADDR to 192.168.1.107 port 8088 proto tcp comment germos-serve
```

The paste serves the folder `stage9/out/serve-9a/` on 192.168.1.107:8088 for as long as it runs, and ends the server itself. The rule
may come out once mlrig says "The files on the HP are right."; at the end it must be out, read back with `sudo ufw status numbered`,
and no listener on 8088 in `ss -ltn`:

```
sudo ufw delete allow in on eno2 from HP_ADDR to 192.168.1.107 port 8088 proto tcp
```

## The serial line, step by step

- **Step 5:** `hp down` first, so that the paste has the serial line; only then "paste this".
- **Step 9:** the owner says the HP is off: `hp up`, and only then "press its power button once", so that the first start's lines are
  kept. Watched with `hp watch`.
- **Steps 11 and 13:** wait for `S8: healthy` before each `hp restart`.
- **Step 11:** `hp restart` with the Ubuntu stick in ends with "did not come back": that is expected here, since the stick's list
  comes in place of GermOS, and it proves a stick comes first. If the owner says GermOS came in place of the stick's list, a stick does
  not come first: F9 stays the rescue rule, and the owner is told so.
- **Step 12:** the owner says the HP is off: "press the power button once" (step 13) only when `hp watch` is on.
- **Step 13:** after GermOS is there again and `S8: healthy`, one `hp restart` with no stick in, before the owner's closing word.

## What the owner sees on mlrig, first to last

```
Part: GermOS's boot partition on the HP's disk.
On the HP, press Ctrl+Alt+T. Then type this line, and press Enter:
    sudo systemd-run agetty -a ubuntu ttyS0
The HP answered.
Checking that this is the HP.
This is the HP.
Fetching the files from mlrig.
The files on the HP are right.
Checking the HP's disk.
    (bootdisk.py check's lines, as they come)
Writing the boot partition. This takes about a minute.
    (bootdisk.py install's lines, as they come)
Checking the HP's disk again.
    (check's lines: the boot partition's sha256, the notes store against the copy, the home store)
Adding GermOS to the HP's own boot list.
    (bootentry.py's lines: the list before, the entry, the order, the list after)
PASSED: GermOS's boot partition is on the HP's disk, it is in the HP's boot list, and every note is still there.
Shut the HP down now? Type y and press Enter.
The HP shuts down in a few seconds. Two things are left:
1. When the HP asks, take the UBUNTU stick out, and press Enter on the HP.
2. When the HP is off, tell Claude. Press its power button only when Claude says so.
Next: when the HP is off, tell Claude.
The files are no longer served.
```

If the HP's firmware does not keep the entry, the PASSED line says so instead ("The HP's own boot list did not take GermOS"), and the
last line adds it: the install stands, and the power button shows whether the HP finds the disk by itself. y or Y is yes; any other
answer logs out, says "The HP stays on.", and the last line is "Next: tell Claude the HP is still on." If the check after the install
finds the disk in use (the desktop looking at the new partition for a moment), mlrig says "Something on the HP is looking at its disk
for a moment. Checking once more in 10 seconds." and checks once more; a second such stop is a stop.

## After the power button

boot-day.py does not watch the start. The orchestrator does, with Kiln's `hp watch`: `S7: keyboard ready`, the disk line with
`notes 2048 home 34816`, the notebook's count (1288 notes and 3 home entries at 1 January's closing, plus any since). Step 11's restart
is `hp restart` with the Ubuntu stick in: the stick's list proves a stick comes first. The spec's second start from cold is step 13.
Before the owner's closing word: two starts from the disk by the button (steps 10 and 13), and one by `hp restart` with no stick in
(after step 13), each to `S7: keyboard ready`, each with the count.

The next time the live Ubuntu runs, `bootdisk.py check` compares the notes store with the copy install made at LBA 1,048,576: every
written sector the copy holds must read the same; the new ones are counted. From this ring on, that copy is the new opening copy.

---

# Part 3: if something goes otherwise

- **mlrig says "The helper stopped"** with what to do in one line. After a lost line, a closed window or a pulled cable, pasting the
  same line again is safe: it looks first at what still runs on the HP, then at the disk, and goes on from there; install may run again
  by its own rule. After a STOPPED from the HP's tools, tell Claude and leave the HP as it is.
- **"the disk is set read-only until a restart"**: the copy tool ran in this live session. Restart the live Ubuntu, then the same paste.
- **The HP does not start GermOS from its disk** (step 10 or 13): nothing is lost, and the Ubuntu stick still works. The owner at the
  HP, as the spec says: F9 and the disk or the GermOS entry in the list; F9, **Run UEFI Application**, which shows whether the file
  itself starts from the disk; F10, whether a boot source is greyed out. Tell Claude what each shows.
- **To take the boot partition away** (the rescue rule above, or a later ring): the live Ubuntu as in the rescue steps, `hp down`, then
  steps 5 and 6 with this paste in step 5. It checks, takes the partition out of both tables, checks again, leaves the firmware's list
  alone, and leaves the HP on, at its desktop, for what comes next (the copy):

  ```
  bash ~/Projects/germos/stage9/day/take-away
  ```

  It is for an emergency, so it goes on when the check stops after saying the tables are GermOS's with the boot partition, or
  half-way: an old note that reads otherwise than the copy, or a copy that is not whole. mlrig then says so in one plain line ("...;
  that is for Claude to look at. The removal goes on: it touches no note."), remove judges the tables itself and writes no note, and
  the end is remove's PASSED and the last check's line that the tables are old. Tables that are not GermOS's stay a stop.
