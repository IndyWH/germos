# HP-8d.md: the HP's two sittings for ring 8d, the disk

**The owner's document. Not frozen, not a criterion.** Part 1 is all the owner needs. Part 2 is the orchestrator's. Part 3 is for
when something goes otherwise. One step at a time is also given in chat, in the same order.

**What it proves.** The disk part grown for the HP drives the HP's own disk, in shadow and then live, and the closing check shows
that every old note and home entry is still there, byte for byte.

---

# Part 1: the owner's pages

Two sittings, on two days or one. **On the HP you type one line in each Ubuntu session. Everything else is a paste on mlrig, Enter,
y, or one short word that the screen asks for.** Never type anything before a question is on the screen.

**On the table:** the UBUNTU stick (mlrig calls it the LIVE USB STICK), the GERMOS stick, the COPY card in its reader (its slider
away from LOCK, the reader's other slots empty). No other USB stick or disk near the HP. The serial cable and the network cable
stay in.

## Sitting 1: about 40 minutes

**A. Ubuntu on the HP**

1. Put the UBUNTU stick in the HP. Nothing else.
2. Press the power button, then tap **F9** until a list comes. Choose the USB stick.
3. In Ventoy's list choose Ubuntu, then **normal mode**, then **Try or Install Ubuntu**.
4. Wait for the desktop. Leave the welcome window alone.

**B. The helper on mlrig**

5. Paste this on mlrig:

   ```
   cd ~/Projects/germos && python3 stage8/hp-helper.py /dev/ttyUSB0 before
   ```

6. On the HP, press **Ctrl + Alt + T**. A black window opens.
7. mlrig shows one line. Type it in the black window, and press Enter:

   ```
   sudo systemd-run agetty -a ubuntu ttyS0
   ```

8. From here only mlrig's screen matters. It asks, one at a time:
   - put the COPY card in the HP; later, take the whole reader out again;
   - take the reader to mlrig. **Tell Claude.** When Claude says so, type `go` on mlrig;
   - put the GERMOS stick in the HP. The HP shows the stick. If it is the GERMOS stick, type `y`;
   - take the GERMOS stick out again, and press Enter on mlrig;
   - type `y` to shut the HP down. After about a minute the HP asks for the stick out: take the UBUNTU stick out, and press
     **Enter** on the HP's keyboard.

**C. GermOS starts once**

9. Put the GERMOS stick in the HP. Nothing else. Paste this on mlrig:

   ```
   cd ~/Projects/germos && python3 stage8/hp-day.py /dev/ttyUSB0 --slot disk --sitting 1
   ```

10. When it says so, press the HP's power button. If GermOS does not start, use **F9** and choose the USB stick.
11. Do not type on the HP. When mlrig asks, **pull the GERMOS stick out** and type `pulled` on mlrig.
12. When it says so, switch the HP off with its button. **Sitting 1 is done.**

**Until sitting 2, do not start GermOS on the HP, and do not change its settings.**

## Sitting 2: about 60 minutes

1. The HP is off. Put the GERMOS stick in the HP. Nothing else. Paste this on mlrig:

   ```
   cd ~/Projects/germos && python3 stage8/hp-day.py /dev/ttyUSB0 --slot disk --sitting 2
   ```

2. When it says so, press the HP's power button once. GermOS starts seven times, by itself. mlrig says what each start needs:

   | Start | What you do on the HP | What you type on mlrig |
   |---|---|---|
   | 1 | Nothing | |
   | 2, 3, 4 | Open the calculator once | after 4, when asked: `take` |
   | 5, 6 | Write 7 short notes, open the calculator once | when asked: `next` |
   | 7 | The same | when asked: `finish` |

3. After `finish`: stop typing on the HP. When mlrig asks, pull the GERMOS stick out. **Leave the HP on.** Type `pulled` on mlrig.
4. Type nothing on the HP. Switch it off with its button only when mlrig says so.

**The last check**

5. Do part A again: Ubuntu on the HP, and the desktop.
6. Paste this on mlrig:

   ```
   cd ~/Projects/germos && python3 stage8/hp-helper.py /dev/ttyUSB0 after
   ```

   This line is for here only. The one that ends in `before` is for sitting 1 only.

7. Do steps 6 and 7 of sitting 1 again: the black window, and the one line.
8. It asks for the COPY card. Its last line says **PASSED**, or what to do. Tell Claude. **The closing word is yours.**

## If mlrig rings and will not stop

A bell every second means the day has stopped. Read the first lines. **They say to remove the GERMOS stick: do that first, at
once, then switch the HP off.** You have about 14 seconds before the HP could start again by itself. Then press Enter to stop the
bell, and tell Claude. Nothing else is urgent. Pressing the power button is always safe once the GERMOS stick is out.

---

# Part 2: the orchestrator's list

## Before either sitting

- `seed 4` is in `stage8/seed-record.md`, and item 26's release folder `stage8/out/release-8d/` and `stage8/HP-8d-SHA256SUMS` are
  there. The frozen files in the release folder were copied by the orchestrator (the builder's hook refuses a `cp` of them).
- The owner's copy, `~/Projects/germos`, is at the commit that holds `stage8/HP-8d-SHA256SUMS`: the helper refuses to start unless
  the repo's `hp-copy.sh`, `hp-flash8d.sh` and `copy8d.py` are the ones it lists.
- `BOOTX64.EFI` from the release folder is in the owner's `stage8/out/`, checked against `stage8/HP-8d-mlrig.sha256`. hp-day.py
  refuses both sittings unless it is the record's last seed.
- `stage8/out/hp-8d-s1-germline/` in the owner's copy is missing or empty: sitting 1 serves that empty germline of its own.
- The owner's login may open the serial adapter (group `uucp`, and a new login since).
- The seed 3 stick for the duplicate check is made, as germos, into a folder that does not exist yet:
  `python3 stage8/dup8d.py --make-seed3-stick stage8/out/seed3-stick`.
- The live USB's image is `ubuntu-26.04.1-desktop-amd64.iso`, never an amd64v3 one: the HP has no AVX2.
- Kiln's screen stays on: `systemd-inhibit --what=idle:sleep --why=GermOS-HP-day sleep 6h` in a window of its own. The owner hears
  the terminal's bell once, as a try.
- No kernel, driver or package update between this list and the end of the sitting. No builder run is on. Ports 9995 and 9997 to
  9999 are free: hp-day.py refuses to start otherwise.
- The practice with the helper is closed: its `after` said PASSED. If not, the orchestrator moves `stage8/out/hp8d-day/state.json`
  aside in the owner's copy.
- An empty HP disk (if it was ever wiped) needs one note and one home entry first: `hp-copy.sh` refuses a copy with none.

## The served folder, for the two live sessions

- The five files of the release folder, `SHA256SUMS` among them (`stage8/HP-8d-SHA256SUMS` under that name), checked there:

  ```
  cd ~/Projects/germos/stage8/out/release-8d && sha256sum -c SHA256SUMS
  ```

- Served read-only on mlrig's home address, 192.168.1.107 port 8088 (the helper's default `--from`), in a window of its own:

  ```
  python3 -m http.server 8088 --bind 192.168.1.107 --directory ~/Projects/germos/stage8/out/release-8d
  ```

- One firewall rule for the HP's address alone. HP_ADDR is the live session's address, the router's lease for the HP's
  6c:3b:e5:3b:86:45:

  ```
  sudo ufw allow in on eno2 from HP_ADDR to 192.168.1.107 port 8088 proto tcp comment germos-serve
  ```

- Both stay until the helper has ended, `before` or `after`: every start of it fetches `SHA256SUMS` from the folder first, and
  stops with "the served folder does not answer" otherwise. Then the server is ended with Ctrl-C and the rule taken out, and both
  are read back (`sudo ufw status numbered`, and no listener on 8088 in `ss -ltn`):

  ```
  sudo ufw delete allow in on eno2 from HP_ADDR to 192.168.1.107 port 8088 proto tcp
  ```

- The plan names 10.0.2.4 for this. It is not needed: the live Ubuntu gets a home address by itself, as on 26 December. The helper
  fetches the five files with one plain `wget` each and checks them on the HP with `sha256sum -c` against its own copy of the sums,
  not against what was served.

## The address GermOS reaches, for both sittings

GermOS is 10.0.2.15 and knows one peer, 10.0.2.4, where hp-day.py's relay listens on port 9999. hp-day.py refuses both sittings
unless `eno2` holds 10.0.2.4. Until the next restart of mlrig only:

```
sudo ip addr add 10.0.2.4/24 dev eno2
```

```
sudo ufw allow in on eno2 from 10.0.2.15 to 10.0.2.4 port 9999 proto tcp comment germos-hp
```

```
ip -4 addr show eno2
```

and afterwards:

```
sudo ufw delete allow in on eno2 from 10.0.2.15 to 10.0.2.4 port 9999 proto tcp
```

```
sudo ip addr del 10.0.2.4/24 dev eno2
```

## The duplicate check, in sitting 1

- The card is read on mlrig as the owner, mounted read-only. The opening copy is the name in the helper's state file, with its
  file's SHA-256:

  ```
  cd ~/Projects/germos && python3 -c "import json; print(json.load(open('stage8/out/hp8d-day/state.json'))['opening'])"
  ```

- The owner's copy into `/srv/germos/inputs/hp-8d/`, NAME the `name` printed above and CARD the card's mount point:

  ```
  cp -n CARD/NAME /srv/germos/inputs/hp-8d/ && sha256sum /srv/germos/inputs/hp-8d/NAME
  ```

  The sum must be the `file` printed above. Then, as germos, into `stage8/out/hp8d-day/` (never `stage8/out/hp8d/`, which a
  passing `checkhp8d.py` deletes whole), and the sum again:

  ```
  mkdir -p stage8/out/hp8d-day && cp -n /srv/germos/inputs/hp-8d/NAME stage8/out/hp8d-day/ && sha256sum stage8/out/hp8d-day/NAME
  ```

- The check, as germos, in a work folder that does not exist yet:

  ```
  python3 stage8/dup8d.py --container stage8/out/hp8d-day/NAME --seed3-stick stage8/out/seed3-stick/stick.img --stick stage8/out/release-8d/stick.img --workdir stage8/out/dup8d-work
  ```

- **Go on (`go`) only if all of this holds:** the last line says `dup8d: PASS` and names seed 3 and seed 4; the stick's sum line
  says "the same"; both boots read `i8042 live dd052b56e8cee593`; the container's sum is the opening copy's; its app count and
  part count add up to the copy's home entries; the counts are at least 26 December's, 1217 notes and 2 entries.
- **The backup header.** If it says "not valid", the owner is told before the flash that sectors 0 and 1 have no second copy to be
  put right from, and decides. A closing check that then lists only sectors from LBA 488,397,135 up fits the firmware's own repair.
- A WARNING line in the opening's screen goes to the orchestrator before the day goes on.

## Between the sittings

- **The `ahci:` line** in sitting 1's log, `stage8/out/hp-8d-sitting1.log`. Go on only if `ssts` ends in 3 and its third digit from
  the right is 1, 2 or 6, and `sctl` ends in 0; hp-day.py says the same at the end of sitting 1. Otherwise the loader's test needs
  a decision and a new flash.
- The identity goes from the log into `plans/parts/disk.md`: a one-line diff, the reviewer, the owner's hand. Test 1's plan read
  again. Then item 27 (the grow) and item 28 (the witness), each on the owner's word.
- The whole `germline/molt-<hex>/` to the owner's copy, checked against `stage8/HP-8d-mlrig.sha256`, and the witness's agree line
  in the owner's `stage8/witness-record.md`: sitting 2 refuses the take without it.
- L and M from the log. If L is above the program's 10 s or M under 15 s, stop and settle it first.
- If GermOS was started on the HP since sitting 1: a new opening copy and a new duplicate check first. A change of seed 4: a new seed
  line, a new opening copy and a new flash.
- If the ring stops here, the HP keeps seed 4 with the old disk driver and i8042 live. That is safe to use.

## The figures

| | |
|---|---|
| L, the silence limit, while the disk part can act | 10 s in hp-day.py; sitting 1's reset shows whether that holds (three times the longest gap between answers, at least 10 s) |
| T, from a reset to `S7: alive` on the HP | about 10.3 s; with the watchdog's own delay at most 28.4 s from the last pet (ring 8a's chart) |
| M, the owner's margin to pull the stick after a silence stop | 28.4 - 1 - L: 17.4 s with L at 10 s; under 15 s is a stop (item 3) |
| R, from the restart order to its last count line | 12.4 s; a stop there leaves 14 to 15 s to pull the stick |
| B, from a restart to the next boot's part line | 60 s |

---

# Part 3: if something goes otherwise

- **The helper asks for one word: `new` or `stick`, or `new` or `on`.** The orchestrator gives it. `new`: a new opening copy; only
  while GermOS has not run on the HP since the last one, or when the ring starts again. `stick`: only the stick is written again and
  the noted opening copy stays; the word for any new flash after sitting 1. `on`: an earlier run of the same day goes on.
- **The helper shows numbered opening copies** (it has no note of one, in `after`): the orchestrator names the number.
- **"A script still runs on the HP":** a write takes about a minute. The helper waits by itself, 15 minutes at most, then says to
  restart the HP. Then start Ubuntu again, paste the same line on mlrig, and type the one line on the HP when it asks. It goes on
  in the same round.
- **hp-day.py is ended before the helper is started for the closing check:** two programs must not read the same line.
- **The helper stops.** It says what to do in one line. Nothing is sent again by itself. Pasting the same line again is always safe:
  it first looks whether a script still runs on the HP. A pulled cable does not stop a write: it goes on by itself.
- **A stick is refused as locked:** the slider on the card, away from LOCK, the whole reader out and in again. A second time: call the
  orchestrator, the card may be worn out.
- **The flash says the stick does not match the image:** once more. A second time: another stick.
- **The flash stops with "the stick could not be powered off":** the stick was written and read back if the line "Read back past
  the cache: it matches the image." is above. Tell the orchestrator.
- **"Still waiting":** nothing is needed. After 3 minutes, tell the orchestrator. Ctrl-C once only, and only when told.
- **Esc at power-on** sets the disk part aside; outside shadow before the take it is the only way to. It stops the day.
- **A stop after the take:** the last `molt disk` note in the log says whether the part is live. After a silence stop in shadow, the log
  is read before anyone sends `! molt undo`, and `hp-copy.sh --closing` comes before either.
- **Pulling the stick after GermOS's screen shows does not stop that boot. The power button does.**
- **After any stop of sitting 2 that names the disk:** GERMOS out, HP off, the closing check, before anything else.
- **The closing check finds a difference:** the ring stops. GermOS is not started on the HP again, nothing is written to its disk, both
  copies stay on the card. Whether to put the copy back is the owner's decision, by a second reviewed script. The HP's disk is
  expendable (the owner, 26 December): the copy is here as the proof.
- **What the closing check does not see:** a note's text is compared, never printed; new notes after the opening copy are allowed.
