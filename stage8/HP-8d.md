# HP-8d.md: the HP's two sittings for ring 8d, the disk

**The owner's document. Not frozen, not a criterion.** Part 1 is all the owner needs. Part 2 is the orchestrator's. Part 3 is for
when something goes otherwise. **On the day the orchestrator gives Part 1 in chat, one action in each message, a line or two, and
waits for the owner's word before the next.** The owner never has to read this page while working.

**What it proves.** The disk part grown for the HP drives the HP's own disk, in shadow and then live, and the closing check shows
that every old note and home entry is still there, byte for byte.

---

# Part 1: the owner's pages

Two sittings, on two days or one. **On the HP you type one line in each Ubuntu session. Everything else is a paste on mlrig, Enter,
y, or one short word that the screen asks for.** Never type anything before a question is on the screen.

**The four pastes** each have one word of their own: **copy**, **first**, **seven**, **check**. They come in that order.

**On the table:** the UBUNTU stick (mlrig calls it the LIVE USB STICK), the GERMOS stick, the COPY card in its reader (the tape on
its slider stays on, the reader's other slots empty). No other USB stick or disk near the HP. The serial cable and the network cable
stay in.

## Sitting 1: about 40 minutes

**A. Ubuntu on the HP**

1. Put the UBUNTU stick in the HP. Nothing else.
2. Press the power button, then tap **F9** until a list comes. Choose the USB stick.
3. In Ventoy's list choose Ubuntu, then **normal mode**, then **Try or Install Ubuntu**.
4. Wait for the desktop. Leave the welcome window alone. **Tell Claude, and go on when Claude says so.**

**B. The helper on mlrig**

5. Paste this on mlrig:

   ```
   bash ~/Projects/germos/stage8/day/copy
   ```

6. On the HP, press **Ctrl + Alt + T**. A black window opens.
7. mlrig shows one line. Type it in the black window, and press Enter:

   ```
   sudo systemd-run agetty -a ubuntu ttyS0
   ```

8. From here only mlrig's screen matters. It asks, one at a time:
   - put the COPY card in the HP; later, take the whole reader out again;
   - take the reader to mlrig. **Tell Claude.** When Claude says so, type `go` on mlrig;
   - put the GERMOS stick in the HP. mlrig then says what is on that stick. If it says **a GermOS stick**, type a small `y`.
     If it says anything else, tell Claude first;
   - take the GERMOS stick out again, and press Enter on mlrig;
   - type `y` to shut the HP down. After about a minute the HP asks for the stick out: take the UBUNTU stick out, and press
     **Enter** on the HP's keyboard.

**C. GermOS starts once**

9. Put the GERMOS stick in the HP. Nothing else. Paste this on mlrig:

   ```
   bash ~/Projects/germos/stage8/day/first
   ```

10. When it says so, press the HP's power button. If GermOS does not start, use **F9** and choose the USB stick, and tell Claude
    that you needed F9.
11. Do not type on the HP. When mlrig asks, **pull the GERMOS stick out** and type `pulled` on mlrig.
12. When it says so, switch the HP off with its button. **Sitting 1 is done.**

**Until sitting 2, do not start GermOS on the HP, and do not change its settings.**

## Sitting 2: about 60 minutes

1. The HP is off. Put the GERMOS stick in the HP. Nothing else. Paste this on mlrig:

   ```
   bash ~/Projects/germos/stage8/day/seven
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

5. Do part A again: Ubuntu on the HP, the desktop, and Claude's word to go on.
6. Paste this on mlrig:

   ```
   bash ~/Projects/germos/stage8/day/check
   ```

7. Do steps 6 and 7 of sitting 1 again: the black window, and the one line.
8. It asks for the COPY card. Its last line says **PASSED**, or what to do. Tell Claude. **The closing word is yours.**
9. Shut the HP down from its own menu, at the top right of its screen. Take the UBUNTU stick out when it asks.

## If mlrig rings and will not stop

A bell every second means the day has stopped. Read the first lines on mlrig.

- **"Remove the GermOS stick now":** pull the GERMOS stick out at once, then switch the HP off with its button. You have about 14
  seconds before the HP could start again by itself.
- **If it also says "The HP has already started again. Power it off now.":** the button first, at once, and hold it in until the HP
  is off. Then pull the GERMOS stick out. This line can also come later, with a new bell.

When the HP is off and the stick is out, press Enter on mlrig to stop the bell, and tell Claude. Nothing else is urgent. Leave the
HP off until Claude says what comes next.

---

# Part 2: the orchestrator's list

## Before either sitting

- `seed 4` is in `stage8/seed-record.md`, and item 26's release folder `stage8/out/release-8d/` and `stage8/HP-8d-SHA256SUMS` are
  there. The frozen files in the release folder were copied by the orchestrator (the builder's hook refuses a `cp` of them).
- The owner's copy, `~/Projects/germos`, is at the commit that holds `stage8/HP-8d-SHA256SUMS`: the helper refuses to start unless
  the repo's `hp-copy.sh`, `hp-flash8d.sh` and `copy8d.py` are the ones it lists.
- The release folder and `BOOTX64.EFI` are ignored by git, so they do not come with the commit. The orchestrator copies them from
  the builder's folder. The sums must read OK, and `BOOTX64.EFI`'s must be seed 4's in `stage8/seed-record.md` and the one in
  `stage8/HP-8d-mlrig.sha256`; hp-day.py refuses both sittings unless it is the record's last seed:

  ```
  cd ~/Projects/germos && sudo -u germos tar -C /home/germos/germos/stage8/out -cf - release-8d | tar -C stage8/out -xf -
  ```

  ```
  cd ~/Projects/germos/stage8/out/release-8d && cmp SHA256SUMS ../../HP-8d-SHA256SUMS && sha256sum -c SHA256SUMS
  ```

  ```
  cd ~/Projects/germos && cp stage8/out/release-8d/BOOTX64.EFI stage8/out/ && sha256sum stage8/out/BOOTX64.EFI
  ```

- `stage8/out/hp-8d-s1-germline/` in the owner's copy is missing or empty: sitting 1 serves that empty germline of its own.
- The owner's login may open the serial adapter. On Kiln that is the group `uucp`; both programs refuse without it. Once, with the
  owner's word, and then a restart of mlrig:

  ```
  sudo usermod -aG uucp $USER
  ```

- No variable with `API_KEY` in its name is set in the owner's terminal: hp-day.py refuses to start with one.
- The COPY card is the one labelled `GMCOPY8D` (the SD card of 26 December). With another card the helper waits without end.
- The seed 3 stick for the duplicate check is made, as germos, into a folder that does not exist yet:
  `python3 stage8/dup8d.py --make-seed3-stick stage8/out/seed3-stick`.
- The live USB's image is `ubuntu-26.04.1-desktop-amd64.iso`, never an amd64v3 one: the HP has no AVX2.
- Kiln's screen stays on: `systemd-inhibit --what=idle:sleep --why=GermOS-HP-day sleep 6h` in a window of its own. The owner hears
  the terminal's bell once, as a try.
- No kernel, driver or package update between this list and the end of the sitting. No builder run is on. Ports 9995 and 9997 to
  9999 are free: hp-day.py refuses to start otherwise.
- The practice's record is out of the way: `stage8/out/hp8d-day/` does not exist in the owner's copy. (The practice of 28 December
  passed; its folder is now `stage8/out/hp8d-day-practice-1228/`. Its copies stay on the card, beside those of 26 December: the HP's
  GermOS area was the same byte for byte on both days, and its backup header is valid.)
- An empty HP disk (if it was ever wiped) needs one note and one home entry first: `hp-copy.sh` refuses a copy with none.

## The five sums (item 26)

| File in `stage8/out/release-8d/` | SHA-256 |
|---|---|
| `copy8d.py` | `7e4f977bf605abc56ef8316eec5d9d7e3d6d7e5616ec36aad228776024df5a6a` |
| `hp-copy.sh` | `565732e8895ae3a24d01c70a596f3a0be78353402458f6391eb6627e310a01a9` |
| `hp-flash8d.sh` | `03650db72833b4d64c5b16b9c09d1c233abdc13854766cad41027d4d725b8561` |
| `stick.img` | `4d6d420126a14ba9b2fef1c951d2eafa7a870f89a2edf4faae9966954f9cc76f` |
| `BOOTX64.EFI` (seed 4) | `718f54c91a3418794d02f6aaba78d0c3df30c49f2c0eb1ef29ae24f3ad32fcee` |

## The served folder, for the two live sessions

- The release folder, copied and checked as above. The helper fetches five files from it: `hp-copy.sh`, `hp-flash8d.sh`,
  `copy8d.py`, `stick.img` and `SHA256SUMS` (`stage8/HP-8d-SHA256SUMS` under that name).
- Served read-only on mlrig's home address, 192.168.1.107 port 8088 (the helper's default `--from`), in a window of its own:

  ```
  python3 -m http.server 8088 --bind 192.168.1.107 --directory ~/Projects/germos/stage8/out/release-8d
  ```

- One firewall rule for the HP's address alone, **set when the owner says the desktop is there** (Part 1, step 4), before the owner
  goes on. HP_ADDR is the live session's address. This finds it by the HP's network card; no line means the HP is not on the
  network yet:

  ```
  for i in $(seq 1 254); do ping -c1 -W1 192.168.1.$i >/dev/null 2>&1 & done; wait; ip neigh show dev eno2 | grep -i 6c:3b:e5:3b:86:45
  ```

  ```
  sudo ufw allow in on eno2 from HP_ADDR to 192.168.1.107 port 8088 proto tcp comment germos-serve
  ```

- The server stays until the helper has ended, `before` or `after`: every start of the helper reads `SHA256SUMS` from the folder
  first, from mlrig itself, and stops with "the served folder does not answer" otherwise. The rule may come out once the helper says
  "The files on the HP are right."; a restart of the HP needs it again, with a fresh look at the address. At the end the server is
  ended with Ctrl-C, the rule is out, and both are read back (`sudo ufw status numbered`, and no listener on 8088 in `ss -ltn`):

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

Read back: `sudo ufw status numbered` shows no `germos-hp` rule, and `ip -4 addr show eno2` no 10.0.2.4.

## The duplicate check, in sitting 1

- The card is read on mlrig as the owner. Kiln's disk guard holds every card read-only. A click on `GMCOPY8D` in the file manager
  opens it read-only (shown on 28 December), and CARD below is the folder it opens as, `/run/media/$USER/GMCOPY8D`. The owner ejects it
  there before `go`; the card then stays on the table, not in the HP. The opening copy is the name in the helper's state file, with its
  file's SHA-256 (`file`) and its data's (`data`):

  ```
  cd ~/Projects/germos && python3 -c "import json; print(json.load(open('stage8/out/hp8d-day/state.json'))['opening'])"
  ```

- The owner's copy into `/srv/germos/inputs/hp-8d/`, NAME the `name` printed above and CARD the card's folder:

  ```
  mkdir -p /srv/germos/inputs/hp-8d && cp -n CARD/NAME /srv/germos/inputs/hp-8d/ && sha256sum /srv/germos/inputs/hp-8d/NAME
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
  says "the same"; both boots read `i8042 live dd052b56e8cee593`; the data SHA-256 it prints is the `data` printed above; its app
  count and part count add up to the copy's home entries; the counts are at least 26 December's, 1217 notes and 2 entries.
- **The backup header.** If it says "not valid", the owner is told before the flash that sectors 0 and 1 have no second copy to be
  put right from, and decides. A closing check that then lists only sectors from LBA 488,397,135 up fits the firmware's own repair.
- A WARNING line in the opening's screen goes to the orchestrator before the day goes on.

## Between the sittings

- **The `ahci:` line** in sitting 1's log, `stage8/out/hp-8d-sitting1.log`. Go on only if `ssts` ends in 3 and its third digit from
  the right is 1, 2 or 6, and `sctl` ends in 0; hp-day.py says the same at the end of sitting 1. Otherwise the loader's test needs
  a decision and a new flash.
- The identity goes from the log into `plans/parts/disk.md`: a one-line diff, the reviewer, the owner's hand. Test 1's plan read
  again. Then item 27 (the grow) and item 28 (the witness), each on the owner's word.
- The whole `germline/molt-HEX/` to the owner's copy (git ignores it), its files' sums then compared with
  `stage8/HP-8d-mlrig.sha256`; and the witness's agree line in the owner's `stage8/witness-record.md`: sitting 2 refuses the take
  without it.

  ```
  cd ~/Projects/germos && mkdir -p germline && sudo -u germos tar -C /home/germos/germos/germline -cf - molt-HEX | tar -C germline -xf - && sha256sum germline/molt-HEX/*
  ```

- L and M from the log. If L is above the program's 10 s or M under 15 s, stop and settle it first.
- If F9 was needed in sitting 1, settle the HP's start order first: sitting 2's restarts run by themselves, with 60 s each.
- If GermOS was started on the HP since sitting 1: a new opening copy and a new duplicate check first. A change of seed 4: a new seed
  line, a new opening copy, a new duplicate check and a new flash. In both cases `before` again, and the word is `new` (Part 3).
- **Whenever the ring has more than one opening copy,** the helper's PASSED speaks for the newest only: harm done before it was made
  would not show. So the **first** opening copy is also compared with the closing copy, both copied from the card as above, as
  germos. The ring passes only if this ends in `compare: SAME` too:

  ```
  python3 stage8/copy8d.py --compare stage8/out/hp8d-day/FIRST stage8/out/hp8d-day/CLOSING
  ```

- If the ring stops here, the HP keeps seed 4 with the old disk driver and i8042 live. That is safe to use.

## The figures

| | |
|---|---|
| L, the silence limit, while the disk part can act | 10 s in hp-day.py; sitting 1's reset shows whether that holds (three times the longest gap between answers, at least 10 s) |
| T, from a reset to `S7: alive` on the HP | about 10.3 s; with the watchdog's own delay at most 28.4 s from the last pet (ring 8a's chart) |
| M, the owner's margin to pull the stick after a silence stop | 28.4 - 1 - L: at most 17.4 s with L at 10 s (16.4 s from the 27.4 s measured); under 15 s is a stop (item 3) |
| R, from the restart order to its last count line | 12.4 s; a stop there leaves 14 to 15 s to pull the stick |
| B, from a restart to the next boot's part line | 60 s |

---

# Part 3: if something goes otherwise

- **The helper asks for one word: `new` or `stick`, or `new` or `on`.** The orchestrator gives it, by this list:
  - GermOS has started on the HP since the opening copy was made, sitting 1 included, or seed 4 has changed: **`new`**. The card
    comes to mlrig again, the duplicate check runs again before `go`, and the first opening copy is kept and compared at the end
    (Part 2, "Between the sittings").
  - Only the stick is bad, the image is the same, and GermOS has not started since the opening copy: **`stick`**. No copy is made
    and there is no wait for `go`.
  - An earlier run of the same day goes on, and GermOS has not started since: **`on`**. In doubt: `new`.
- **The helper shows numbered opening copies** (it has no note of one, in `after`): the orchestrator names the number.
- **"A script still runs on the HP":** a write takes about a minute. The helper waits by itself, 15 minutes at most, then says to
  restart the HP. **First take the GERMOS stick and the card reader out**, so that GermOS cannot start with nobody listening. Then
  restart with **F9**, choose the UBUNTU stick, tell Claude at the desktop (the HP's address is looked up again), paste the same line
  on mlrig, and type the one line on the HP when it asks. It goes on in the same round.
- **hp-day.py is ended before the helper is started for the closing check:** two programs must not read the same line.
- **The helper stops.** It says what to do in one line. Nothing is sent again by itself.
  - After a lost line, a closed window or a pulled cable, pasting the same line again is safe: the helper first looks whether a
    script still runs on the HP. A pulled cable does not stop a write: it goes on by itself.
  - After a script on the HP said STOPPED, a new paste runs that script again. So paste again only if its own words say so, or
    Claude does. **"Do not run this script again" means just that:** tell Claude and leave the HP as it is.
- **The COPY card is locked:** the helper says what to do, waits for the reader to go out and come back, and goes on by itself. The
  slider slips back to LOCK as the card goes into the reader (twice on 28 December); tape over it holds it. After three times the
  helper stops: the card may be worn out.
- **"The HP did not answer"** after the shut-down: look at the HP. If its desktop is still there, it is shut down from its own menu.
  After the log-out the same words mean nothing: the helper is done with the HP.
- **The helper ends at "Shut the HP down now?"** (a closed window): nothing is missing, the stick is written. `copy` is not pasted
  again; the HP is shut down from its own menu.
- **The flash says the stick does not match the image:** once more. A second time: another stick.
- **The flash stops with "the stick could not be powered off":** the stick was written and read back if the line "Read back past
  the cache: it matches the image." is above. Tell the orchestrator.
- **"Still waiting":** nothing is needed, unless the line names a word to type or the power button. After 3 minutes, tell the
  orchestrator. The helper's "No answer yet" may take 20 minutes. Ctrl-C once only, and only when told.
- **To start GermOS once without its grown parts:** power on **without touching the keyboard**. When `hold Esc for the seed` is on
  the HP's screen (3 seconds), press Esc and hold it until `S8: recovery owner` shows. Never sooner: Esc at power-on opens the HP's
  own menu, and a key held from power-on does not count, so GermOS would start with the disk part, live if it was taken. It works
  for that one start only, and it stops the day. hp-day.py's words "holding Esc at power-on" mean this. Only with the orchestrator,
  and only after the closing check has passed.
- **An early stop in sitting 1.** No disk part is on the HP, so none can have written. But GermOS counts its starts: after two starts
  in a row that end before `S8: healthy` (a minute after the keyboard is ready), or after one restart by the watchdog, the next start
  sets the grown keyboard part, i8042, aside and uses the old driver. That start says `S8: recovery`, and hp-day.py stops on it.
  Nothing is lost, but i8042 is then no longer live, and the ring waits for the orchestrator.
- **To run sitting 1 again after a stop:** the closing check first. After its PASSED, sitting 1 from part A: `before` makes a new
  opening copy without a question, the duplicate check runs again, and the first copy is compared at the end. Not a third start in a
  row before the orchestrator has read how the last two ended.
- **A stop after the take:** the **closing copy** says whether the part is live, not the log: that line can be lost on the cable. The
  closing copy is brought to mlrig as the opening copy was, and this, as germos, prints the disk part's notes and no other note. The
  last one that says `shadow`, `live`, `demoted` or `undo` is the part's state:

  ```
  python3 -c "
  import sys; sys.path.insert(0, 'stage8'); import copy8d as c; g = c.read_container(sys.argv[1]); n = 1
  while n <= c.JOURNAL and c.valid_record(g.sector(c.NOTES + n), n):
      s = g.sector(c.NOTES + n); t = s[12:12 + s[8] + 256 * s[9]].decode()
      if t.startswith('molt disk '): print(n, t)
      n += 1
  print('notes read:', n - 1)
  " stage8/out/hp8d-day/CLOSING
  ```

  One `! molt undo` takes a live part back to shadow only, where it still reads the disk: it is not out of use then. So nobody sends
  it before the closing check has passed and this has been read.
- **Pulling the stick after GermOS's screen shows does not stop that boot. The power button does.**
- **After any stop of either sitting, whatever its reason:** GERMOS out, HP off, the closing check, before anything else. (If
  hp-day.py says "Nothing was started on the HP", there is nothing to check.)
- **The closing check finds a difference:** the ring stops. GermOS is not started on the HP again, nothing is written to its disk, both
  copies stay on the card. Whether to put the copy back is the owner's decision, by a second reviewed script. The HP's disk is
  expendable (the owner, 26 December): the copy is here as the proof.
- **What the closing check does not see:** it reads GermOS's own area, sectors 0 to 67,583, and the disk's last 33. A stray write
  anywhere else on the HP's disk would not show. New notes after the opening copy are allowed. A note's text is compared, never
  printed.
