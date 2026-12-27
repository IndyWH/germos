#!/bin/bash
# stage8/hp-flash8d.sh - ring 8d: writes GermOS's stick image to one USB stick, on the HP's live
# Ubuntu session (stage8/plan-8d.md, "The HP-day tools and their walls"; the contract is
# stage8/checkhp8d.py's docstring, frozen at item 16). Item 23. Its model is stage8/hp-copy.sh,
# frozen: the functions that do the same job are taken from it word for word (item 23's README
# lists each one taken unchanged, and each one changed and why).
#
# Run by the owner's hand on the HP's live Ubuntu session, from the folder fetched from mlrig,
# beside hp-copy.sh, copy8d.py, stick.img and SHA256SUMS, with the copy card's reader unplugged:
#
#   sudo bash hp-flash8d.sh stick.img
#
# The walls, before anything else is opened (hp-copy.sh's, unchanged):
#   - the HP's disk is the one disk that is non-removable, on an ata<k> port under the AHCI
#     function, with a logical block of 512 bytes and 488,397,168 sectors, and not the live USB;
#     none or more than one: refuse. No disk is ever named by the caller. A loop device is never
#     chosen for anything.
#   - the live USB is known from what is mounted at /cdrom (and the other live mount points),
#     traced through partitions, loop files and device-mapper to its disk (a Ventoy drive's
#     /cdrom comes from a mapper device); nothing traceable at /cdrom: refuse.
#   - the HP's disk, or one of its partitions, that is mounted, in use as swap, held by another
#     device, or under a loop device: refuse.
#   - blockdev --setro on that disk and on each of its partitions, read back from blockdev and
#     from sysfs; where it does not hold: refuse.
#   - the list of disks and partitions (loop devices aside) is taken then; before every later
#     step it must be the same (once the write has begun, the stick and its own partitions aside:
#     the new image brings its own, and a stick pulled out is a stop of its own), the read-only
#     flags must still hold and the HP's disk must still be unused, or the script stops.
# The image: stick.img beside this script, a regular file, listed in SHA256SUMS with this script,
# hp-copy.sh and copy8d.py, all four checked; a whole number of 512-byte sectors, more than 0, not
# larger than the stick. On the HP it must also be GermOS's stick image as stage8/mkstick.py
# builds it: 69,206,016 bytes (135,168 sectors); its first 34 sectors and its last 33 (the
# protective MBR and both GPT copies, made from mkstick.py's constants alone, the same for every
# build) byte for byte mkstick.build_table()'s, checked by their SHA-256; and its one partition,
# at LBA 2048, FAT32 labelled GERMOS. Under a fake root (HP8D_ROOT) that last check is made and
# reported but enforced only with HP8D_SHAPE=enforce, because the frozen checker's stand-in image
# is 1 MiB of a pattern (checkhp8d.py, Case.finish); on the HP it is always enforced.
# The stick: exactly one removable USB disk with a medium, neither the live USB nor the HP's disk,
# with 512-byte sectors, none of it mounted outside the media folder (/media/ or /run/media/), not
# locked against writing, not marked as a live USB (Ventoy, iso9660); it may hold anything else,
# and is shown by size, label, model, the serial's last four characters, its place and what is on
# it now, with a warning when that does not look like a boot stick. While any disk labelled
# GMCOPY8D (the copy card) is plugged in, mounted or not, it refuses. One key (a line y), after
# typed-ahead input is thrown away; then every wall and the stick's identity again.
# The write: one short read of the stick past the cache (iflag=direct, by GNU's dd where the live
# session has it as gnudd, else by dd) before the question; the stick unmounted and checked
# unmounted and unlocked just before the write; the image written to the whole stick (oflag=direct,
# conv=fsync), sync; udev let settle and the desktop given a moment: if it mounted the stick again
# it is unmounted; then the stick read back past the cache and its SHA-256 compared with
# SHA256SUMS's line for stick.img; mounted again after that read: unmounted and read once more (at
# most three reads); then powered off. The script stops at the first failed command, in a pipe too
# (set -Eeuo pipefail, an ERR trap, and an explicit check on every step), and every stop says what
# was and was not done, what became of the HP's disk and of the stick, and what to do next. It
# writes nothing but the one stick, and never the HP's disk. No force option is used anywhere. No
# serial number is printed: the stick's is shown by its last four characters. No colour, no
# progress bar, no carriage return.
#
# HP8D_ROOT (stage8/checkhp8d.py): a fake root under stage8/out/ for the checker; every system
# path is named below it. Unset on the HP, where the script must run as root; set, it refuses root.

if [ -z "${BASH_VERSION:-}" ]; then
  echo "hp-flash8d.sh STOPPED: it must run with bash. Nothing was done. Next: run it with this line:"
  echo "  sudo bash hp-flash8d.sh stick.img"
  exit 1
fi
set -Eeuo pipefail
shopt -s inherit_errexit nullglob
export LC_ALL=C
exec 2>&1   # one stream, in order: the last line printed is the last line however it is kept

ROOT="${HP8D_ROOT:-}"
SYS="$ROOT/sys"
DEV="$ROOT/dev"
MOUNTS="$ROOT/proc/mounts"
SWAPS="$ROOT/proc/swaps"
MEDIA="$ROOT/media/"           # where the desktop mounts sticks on Ubuntu 24.04 and 25.10
RUN_MEDIA="$ROOT/run/media/"   # and from udisks2 2.10.91, so on Ubuntu 26.04 and 26.10
HP_N=488397168
LABEL=GMCOPY8D
EFI_GUID=c12a7328-f81f-11d2-ba4b-00a0c93ec93b
# GermOS's stick image, as stage8/mkstick.py builds it (STICK_SECTORS, build_table(), ESP_FIRST,
# VOLUME); stage8/out/probe8d/item23/scripts/shape23.py prints these from mkstick.py itself.
G_BYTES=69206016
G_HEAD34=0362287359669544d55a319330dd0cf72fd68016b2d1288af8206d36044ad358
G_TAIL33=e044d3589a060fd817284e6aa7da501593fe098650c42ebd71a03db201bf67bd
G_ESP_LABEL_TYPE=4745524d4f5320202020204641543332202020   # bytes 71 to 89 of LBA 2048: "GERMOS     FAT32   "
RUN_LINE="  sudo bash hp-flash8d.sh stick.img"
MAIN_PID=$BASHPID
SELF="${BASH_SOURCE[0]}"

STEPS=()
STEP=0
HP=""
HP_FAMILY=()
HP_RO=no
DEVS_AT_WALLS=""
FACTS=()
S=""
T=""
IMG=""
IMG_BYTES=""
IMG_SUM=""
DD=dd
LOCKED_DEV=""
LOCKED=no   # yes: the run stopped because the stick is locked against writing
LOCK_HOW="On an SD card, the small slider on its edge must be moved away from the word LOCK: take the card out, move the slider, put the card back, unplug the whole card reader and plug it in again, and run the same command again"
WRITING=no  # yes: the write to the stick began; mismatch: it was read back and differs; done: it matched
HINT=""     # what the owner does next, for a stop before the write; empty: tell the orchestrator

# ------------------------------------------------------------ stopping ----

say() { printf '%s\n' "$*"; }

next_run() {   # $1 the Next line's words: they end by saying to run the same command again, given below them
  say "Next: $1"
  say "$RUN_LINE"
}

next_words() {
  if [ "$HP_RO" = lost ]; then
    say "Next: stop here. Do not run this script again, and write nothing to the HP's disk. Tell the orchestrator these lines."
  elif [ "$LOCKED" = yes ]; then
    next_run "do what the lines above say about the lock. The same command is this line:"
  elif [ "$WRITING" = mismatch ]; then
    next_run "run the same command again. If the stick does not match a second time, it is failing: use another stick. The same command is this line:"
  elif [ "$WRITING" = yes ] || [ "$WRITING" = done ]; then
    next_run "run the same command again, with this line:"
  elif [ -n "$HINT" ]; then
    next_run "$HINT"
  else
    say "Next: nothing needs undoing. Stop here, and tell the orchestrator these lines."
  fi
}

hp_words() {   # what became of the HP's disk; its flags read again now, so the words are true at this moment
  local p gone=""
  case "$HP_RO" in
    yes)
      for p in "${HP_FAMILY[@]}"; do
        attr "$SYS/class/block/$p/ro"
        if [ "$ATTR" != 1 ]; then gone="$gone $p"; fi
      done
      if [ -z "$gone" ]; then
        say "This script wrote nothing to the HP's disk. It and its partitions are read-only now (read again just now); restarting the HP clears the flags."
      else
        say "This script wrote nothing to the HP's disk. But its read-only flag does not hold now on:$gone. Write nothing to the HP's disk by any means."
        HP_RO=lost   # so the Next line says to stop
      fi ;;
    setting) say "This script wrote nothing to the HP's disk. It stopped while setting the disk read-only; restarting the HP clears any flag it set." ;;
    lost) say "This script wrote nothing to the HP's disk. Its read-only protection can no longer be relied on (the reason is above): write nothing to the HP's disk by any means." ;;
    *) say "This script wrote nothing to the HP's disk, and did not open it." ;;
  esac
}

stick_words() {   # what became of the stick
  case "$WRITING" in
    no)
      if [ -n "$S" ]; then say "Nothing was written to the stick."; else say "Nothing was written to any stick."; fi ;;
    yes) say "The write to the stick $S began, so it may be half-written. Do not boot from it." ;;
    mismatch) say "The stick $S does not match the image. Do not boot from it." ;;
    done) say "The stick $S was read back and matched the image, but the steps after that did not finish. Do not boot from it yet." ;;
  esac
}

die() {
  local why="$1" i
  trap - ERR
  set +e   # a print that fails (a closed terminal or pipe) must not end the stop early
  trap '' INT TERM HUP PIPE   # the stop's own words are not cut short
  say ""
  say "=================================================================="
  say "hp-flash8d.sh STOPPED: $why"
  if [ "$STEP" -eq 0 ]; then
    say "Done: nothing."
  else
    say "Done:"
    for ((i = 0; i < STEP && i < ${#STEPS[@]}; i++)); do say "  - ${STEPS[i]}"; done
  fi
  if [ "$STEP" -lt "${#STEPS[@]}" ]; then
    say "Not done:"
    for ((i = STEP; i < ${#STEPS[@]}; i++)); do say "  - ${STEPS[i]}"; done
  fi
  hp_words
  stick_words
  for i in "${FACTS[@]}"; do say "$i"; done
  next_words
  exit 1
}

on_err() {
  local rc=$? line="$1"
  if [ "$BASHPID" != "$MAIN_PID" ]; then exit "$rc"; fi
  die "a command failed unexpectedly (line $line, exit $rc), so nothing more is done"
}
trap 'on_err $LINENO' ERR
trap 'die "interrupted (Ctrl-C or a signal)"' INT TERM HUP

# ---------------------------------------------------------- reading -----

attr() {   # $1 a sysfs file -> ATTR, its text, or empty
  ATTR=""
  if [ -f "$1" ] && [ -r "$1" ]; then ATTR="$(< "$1")"; fi
}

read_mounts() {   # MNT_SRC, MNT_DIR, MNT_FS, MNT_OPT from the mount table, as the kernel writes it
  local s t f o rest
  MNT_SRC=(); MNT_DIR=(); MNT_FS=(); MNT_OPT=()
  [ -r "$MOUNTS" ] || die "the mount table cannot be read"
  while read -r s t f o rest; do
    MNT_SRC+=("$s"); MNT_DIR+=("$t"); MNT_FS+=("$f"); MNT_OPT+=("$o")
  done < "$MOUNTS"
}

src_name() {   # $1 a mount source -> SRCN, a block device's name, or empty when it is no disk
  local b d
  SRCN=""
  case "$1" in /*) ;; *) return 0 ;; esac
  b="${1##*/}"
  if [ -n "$b" ] && [ -e "$SYS/class/block/$b" ]; then SRCN="$b"; return 0; fi
  for d in "$SYS/block"/dm-*; do
    attr "$d/dm/name"
    if [ -n "$ATTR" ] && [ "$ATTR" = "$b" ]; then SRCN="${d##*/}"; return 0; fi
  done
  return 0
}

parent_of() {   # $1 a block device's name -> PARENT, its whole disk
  local d
  d="$(readlink -f -- "$SYS/class/block/$1")"
  if [ -e "$d/partition" ]; then d="${d%/*}"; fi
  PARENT="${d##*/}"
}

mount_of_path() {   # $1 a path -> MOF (its mount's index, the longest target holding it), or -1
  local i t best=-1 len=-1
  for i in "${!MNT_DIR[@]}"; do
    t="${MNT_DIR[i]}"
    case "$1" in
      "$t" | "${t%/}"/*)
        if [ "${#t}" -gt "$len" ]; then best=$i; len=${#t}; fi ;;
    esac
  done
  MOF=$best
}

resolve() {   # $1 a block device's name, $2 the depth -> the disks under it, added to RES
  local n="$1" depth="$2" disk bf s
  local slaves=()
  if [ "$depth" -gt 6 ] || [ -z "$n" ] || [ ! -e "$SYS/class/block/$n" ]; then UNTRACED=yes; return 0; fi
  parent_of "$n"
  disk="$PARENT"
  if [ -e "$SYS/block/$disk/loop/backing_file" ]; then
    attr "$SYS/block/$disk/loop/backing_file"
    bf="${ATTR% (deleted)}"
    mount_of_path "$bf"
    if [ "$MOF" -ge 0 ]; then
      src_name "${MNT_SRC[MOF]}"
      if [ -n "$SRCN" ]; then resolve "$SRCN" $((depth + 1)); fi
    fi
    return 0
  fi
  slaves=("$SYS/block/$disk/slaves"/*)
  if [ "${#slaves[@]}" -gt 0 ]; then
    for s in "${slaves[@]}"; do resolve "${s##*/}" $((depth + 1)); done
    return 0
  fi
  RES="$RES $disk "
}

in_live() { case "$LIVE" in *" $1 "*) return 0 ;; esac; return 1; }

is_loop() { case "$1" in loop[0-9]*) return 0 ;; esac; return 1; }

is_usb() { case "$(readlink -f -- "$SYS/block/$1")" in */usb[0-9]*/*) return 0 ;; esac; return 1; }

is_ahci_ata() {   # $1 a disk: below an ata<k> folder under a PCI function of class 0x0106 bound to ahci
  local p fn
  p="$(readlink -f -- "$SYS/block/$1")"
  case "$p" in */ata[0-9]*/*) ;; *) return 1 ;; esac
  fn="${p%%/ata[0-9]*}"
  attr "$fn/class"
  case "$ATTR" in 0x0106*) ;; *) return 1 ;; esac
  [ -L "$fn/driver" ] || return 1
  p="$(readlink -f -- "$fn/driver")"
  [ "${p##*/}" = ahci ]
}

parts_of() {   # $1 a disk -> PARTS, its partitions' names
  local p q
  PARTS=()
  for p in "$SYS/block/$1"/*/partition; do q="${p%/partition}"; PARTS+=("${q##*/}"); done
}

list_devices() {   # DEVLIST: every disk and partition the kernel shows, loop devices aside
  local d n
  DEVLIST=""
  for d in "$SYS/class/block"/*; do
    n="${d##*/}"
    if is_loop "$n"; then continue; fi
    DEVLIST="$DEVLIST $n"
  done
}

readable() {   # $1 a device's name: its first 512 bytes can be read (only to tell blkid's two exits 2 apart)
  local n
  if n="$(head -c 512 -- "$DEV/$1" | wc -c)"; then :; else return 1; fi
  n="${n//[[:space:]]/}"
  [ "$n" = 512 ]
}

blk_tag() {   # $1 a device's name, $2 a tag -> TAG, read from the device itself; empty when it holds none
  local rc
  if TAG="$(blkid -p -o value -s "$2" "$DEV/$1")"; then
    :
  else
    rc=$?
    case "$rc" in
      2)
        # blkid's 2 is "nothing found" and also "could not open it": a read of the device tells them apart.
        if readable "$1"; then
          TAG=""
        else
          die "blkid found nothing on $1, and $1 cannot be read either, so what it holds is not known (it may have no medium, or a fault): this script will not use it"
        fi ;;
      8) die "blkid found more than one kind of signature on $1 (exit 8), so what it holds is not certain: this script will not use it" ;;
      *) die "blkid could not read $1 (exit $rc): this script will not use it" ;;
    esac
  fi
}

# ------------------------------------------------------------ the walls ----

find_live() {   # LIVE: the disks the running live system came from
  local i t d cdrom=no
  read_mounts
  LIVE=" "
  UNTRACED=no
  for i in "${!MNT_DIR[@]}"; do
    t="${MNT_DIR[i]}"
    case "$t" in
      /cdrom | /isodevice | /run/live/medium | /lib/live/mount/medium | /run/initramfs/live | /run/initramfs/isoscan)
        RES=""
        src_name "${MNT_SRC[i]}"
        if [ -n "$SRCN" ]; then resolve "$SRCN" 0; else UNTRACED=yes; fi
        if [ "$t" = /cdrom ] && [ -n "${RES// /}" ]; then cdrom=yes; fi
        LIVE="$LIVE$RES " ;;
    esac
  done
  # A loop device's file lies on the disk that holds it: that disk is in use by this system.
  for d in "$SYS/block"/*; do
    if [ -e "$d/loop/backing_file" ]; then
      RES=""
      resolve "${d##*/}" 0
      LIVE="$LIVE$RES "
    fi
  done
  if [ "$cdrom" != yes ]; then
    die "nothing that can be traced to a disk is mounted at /cdrom, so the live USB is not known. Start the HP from the live USB in the normal way (not 'toram'), and run the same command again"
  fi
  if [ "$UNTRACED" != no ]; then
    die "a live-system mount cannot be traced to its disk, so the live USB is not known for certain"
  fi
}

find_hp() {   # HP: the one disk of the HP's kind
  local d n hits=() busy=()
  for d in "$SYS/block"/*; do
    n="${d##*/}"
    if is_loop "$n"; then continue; fi
    attr "$d/removable"; [ "$ATTR" = 0 ] || continue
    attr "$d/size"; [ "$ATTR" = "$HP_N" ] || continue
    attr "$d/queue/logical_block_size"; [ "$ATTR" = 512 ] || continue
    is_ahci_ata "$n" || continue
    if in_live "$n"; then busy+=("$n"); continue; fi
    hits+=("$n")
  done
  if [ "${#busy[@]}" -gt 0 ]; then
    die "a disk of the HP's kind (${busy[*]}) is in use by the live system itself, so none is chosen"
  fi
  if [ "${#hits[@]}" -eq 0 ]; then
    die "no disk matches the HP's: a non-removable SATA disk on the AHCI controller with 488,397,168 sectors of 512 bytes. Is this the HP, with its SATA mode unchanged?"
  fi
  if [ "${#hits[@]}" -ne 1 ]; then
    die "${#hits[@]} disks match the HP's (${hits[*]}); it must be exactly one, so none is chosen"
  fi
  HP="${hits[0]}"
}

in_family() {   # $1 a device's name: the HP's disk or one of its partitions
  local p
  for p in "${HP_FAMILY[@]}"; do
    if [ "$1" = "$p" ]; then return 0; fi
  done
  return 1
}

hp_in_use() {   # the HP's disk or a partition mounted, in use as swap, held by another device, or
                # under a loop device set up on it: stop
  local i p h f rest
  read_mounts
  for i in "${!MNT_SRC[@]}"; do
    src_name "${MNT_SRC[i]}"
    if [ -n "$SRCN" ] && in_family "$SRCN"; then
      die "the HP's $SRCN is mounted at ${MNT_DIR[i]}: it is in use, so this script does not go on (if you opened it in the file manager, say so to the orchestrator)"
    fi
  done
  # A swap file lies on a mounted file system, which the loop above has judged.
  if [ -r "$SWAPS" ]; then
    while read -r f rest; do
      src_name "$f"
      if [ -n "$SRCN" ] && in_family "$SRCN"; then
        die "the HP's $SRCN is in use as swap (the live session may have switched it on by itself), so this script does not go on"
      fi
    done < "$SWAPS"
  elif [ -z "$ROOT" ]; then
    die "the swap table ($SWAPS) cannot be read, so it is not known whether the HP's disk is in use as swap"
  fi
  for p in "${HP_FAMILY[@]}"; do
    for h in "$SYS/class/block/$p/holders"/*; do
      die "the HP's $p is held by another device (${h##*/}: a mapping, a RAID or a cache built on it), so this script does not go on"
    done
  done
  # A loop device set up on the disk itself names it as its backing file and shows no holder. Loop
  # devices are left out of the device list, so each one is judged here, at the walls and every recheck.
  for h in "$SYS/block"/loop*; do
    [ -e "$h/loop/backing_file" ] || continue
    attr "$h/loop/backing_file"
    f="${ATTR% (deleted)}"
    case "$f" in
      /dev/*)
        src_name "$f"
        if [ -n "$SRCN" ] && in_family "$SRCN"; then
          die "the HP's $SRCN is in use by the loop device ${h##*/}, which was set up on it, so this script does not go on"
        fi ;;
    esac
  done
}

walls() {
  local p got
  find_live
  find_hp
  parts_of "$HP"
  HP_FAMILY=("$HP" "${PARTS[@]}")
  hp_in_use
  HP_RO=setting
  for p in "${HP_FAMILY[@]}"; do
    blockdev --setro "$DEV/$p" || die "blockdev --setro on the HP's $p failed"
  done
  for p in "${HP_FAMILY[@]}"; do
    got="$(blockdev --getro "$DEV/$p")" || die "blockdev --getro on the HP's $p failed"
    [ "$got" = 1 ] || die "the read-only flag does not hold on the HP's $p"
    attr "$SYS/class/block/$p/ro"
    [ "$ATTR" = 1 ] || die "the kernel does not show the HP's $p as read-only"
  done
  HP_RO=yes
  list_devices
  DEVS_AT_WALLS="$DEVLIST"
  say "The HP's disk: $HP, with ${#PARTS[@]} partitions; all set read-only and read back as read-only."
}

but_stick() {   # $1 a device list -> KEPT, without the stick and its partitions once the write has begun
                # (the kernel reads the new image's table; a stick pulled out is same_disk's to say)
  local n
  KEPT=""
  for n in $1; do
    if [ "$WRITING" != no ] && [ -n "$S" ]; then
      case "$n" in "$S" | "$S"[0-9]* | "$S"p[0-9]*) continue ;; esac
    fi
    KEPT="$KEPT $n"
  done
}

recheck() {   # before every later step: no disk or partition has come or gone; the flags hold; unused
  local p was now
  list_devices
  but_stick "$DEVS_AT_WALLS"; was="$KEPT"
  but_stick "$DEVLIST"; now="$KEPT"
  if [ "$now" != "$was" ]; then
    HP_RO=lost
    die "a disk or partition appeared or vanished after the read-only flags were set (then:$was; now:$now), so nothing more is done"
  fi
  for p in "${HP_FAMILY[@]}"; do
    attr "$SYS/class/block/$p/ro"
    if [ "$ATTR" != 1 ]; then
      HP_RO=lost
      die "the HP's $p is no longer read-only, so nothing more is done"
    fi
  done
  hp_in_use
}

check_files() {   # this script, hp-copy.sh, copy8d.py and stick.img are the reviewed ones listed in SHA256SUMS
  local here f want line name got
  here="$(cd -- "$(dirname -- "$SELF")" && pwd -P)"
  HERE="$here"
  [ -f "$HERE/SHA256SUMS" ] || die "there is no SHA256SUMS beside hp-flash8d.sh: run it from the folder fetched from mlrig"
  for f in hp-flash8d.sh hp-copy.sh copy8d.py stick.img; do
    want=""
    while IFS= read -r line || [ -n "$line" ]; do
      name="${line#* }"; name="${name# }"; name="${name#\*}"
      if [ "$name" = "$f" ]; then want="${line%% *}"; fi
    done < "$HERE/SHA256SUMS"
    [ -n "$want" ] || die "SHA256SUMS has no line for $f"
    [ -f "$HERE/$f" ] && [ ! -L "$HERE/$f" ] || die "$f is not beside hp-flash8d.sh as a plain file"
    got="$(sha256sum < "$HERE/$f")"
    [ "${got%% *}" = "$want" ] || die "$f does not match SHA256SUMS: it is not the reviewed file"
    if [ "$f" = stick.img ]; then IMG_SUM="$want"; fi
  done
  [ "$(cd -- "$(dirname -- "$SELF")" && pwd -P)/$(basename -- "$SELF")" = "$HERE/hp-flash8d.sh" ] \
    || die "this script is not the hp-flash8d.sh beside SHA256SUMS"
  case "$IMG_SUM" in *[!0-9a-f]* | "") die "SHA256SUMS's line for stick.img is not a SHA-256" ;; esac
  [ "${#IMG_SUM}" -eq 64 ] || die "SHA256SUMS's line for stick.img is not a SHA-256"
}

# ---------------------------------------------------------- the image ----

hex_at() {   # $1 a file, $2 an offset, $3 a count -> HEX, the bytes as hexadecimal
  HEX="$(od -A n -v -t x1 -j "$2" -N "$3" -- "$1")" || die "the image cannot be read"
  HEX="${HEX//[[:space:]]/}"
}

check_image() {   # IMG, IMG_BYTES: stick.img beside this script, checked; GermOS's shape on the HP
  local a h t why=""
  a="$(readlink -f -- "$ARG")" || die "$ARG cannot be found"
  IMG="$HERE/stick.img"
  [ "$a" = "$IMG" ] && [ ! -L "$ARG" ] || die "the image given is not stick.img beside this script; give it as stick.img, from the folder fetched from mlrig"
  [ -f "$IMG" ] && [ ! -L "$IMG" ] || die "stick.img is not a plain file"
  IMG_BYTES="$(stat -c %s -- "$IMG")" || die "the size of stick.img cannot be read"
  case "$IMG_BYTES" in "" | *[!0-9]*) die "the size of stick.img cannot be read" ;; esac
  [ "$IMG_BYTES" -gt 0 ] || die "stick.img is empty"
  [ $((IMG_BYTES % 512)) -eq 0 ] || die "stick.img is $IMG_BYTES bytes, not a whole number of 512-byte sectors, so it is no stick image"
  # GermOS's stick image (stage8/mkstick.py): its size, its tables at both ends, its EFI partition's FAT32 label.
  if [ "$IMG_BYTES" != "$G_BYTES" ]; then
    why="it is $IMG_BYTES bytes, not $G_BYTES"
  else
    h="$(head -c $((34 * 512)) -- "$IMG" | sha256sum)" || die "the image cannot be read"
    t="$(tail -c $((33 * 512)) -- "$IMG" | sha256sum)" || die "the image cannot be read"
    hex_at "$IMG" $((2048 * 512 + 71)) 19
    if [ "${h%% *}" != "$G_HEAD34" ]; then why="its first 34 sectors are not GermOS's partition tables"
    elif [ "${t%% *}" != "$G_TAIL33" ]; then why="its last 33 sectors are not GermOS's backup partition table"
    elif [ "$HEX" != "$G_ESP_LABEL_TYPE" ]; then why="its partition at LBA 2048 is not FAT32 labelled GERMOS"
    fi
  fi
  if [ -z "$why" ]; then
    say "The image: stick.img, $IMG_BYTES bytes, GermOS's stick image; its SHA-256 matches SHA256SUMS."
  elif [ -z "$ROOT" ] || [ "${HP8D_SHAPE:-}" = enforce ]; then
    die "stick.img is not GermOS's stick image ($why; stage8/mkstick.py builds it), so it is not written"
  else
    say "The image: stick.img, $IMG_BYTES bytes; not GermOS's stick image ($why). Under a fake root this is only said; on the HP it stops."
  fi
}

# ---------------------------------------------------------- the stick ----

stick_candidates() {   # CANDS: removable USB disks with a medium, neither the live USB nor the HP's;
                       # FIXED: USB disks that call themselves fixed, named in a stop, never chosen
  local d n
  CANDS=()
  FIXED=()
  for d in "$SYS/block"/*; do
    n="${d##*/}"
    if is_loop "$n"; then continue; fi
    case "$n" in sr[0-9]*) continue ;; esac
    is_usb "$n" || continue
    attr "$d/size"
    if [ -z "$ATTR" ] || [ "$ATTR" = 0 ]; then continue; fi
    if in_live "$n"; then continue; fi
    if [ "$n" = "$HP" ]; then continue; fi
    attr "$d/removable"
    if [ "$ATTR" = 1 ]; then CANDS+=("$n"); else FIXED+=("$n"); fi
  done
}

stick_identity() {   # $1 a stick -> ID_* (its full serial is kept here, never printed)
  local v rc p
  attr "$SYS/block/$1/size"; ID_SIZE="$ATTR"
  attr "$SYS/block/$1/dev"; ID_DEV="$ATTR"
  ID_PATH="$(readlink -f -- "$SYS/block/$1")"
  p="${ID_PATH#*/usb[0-9]*/}"; ID_PLACE="${p%%/*}"   # a port of the computer's own: the stick's, or its hub's
  ID_LSBLK=""
  if v="$(lsblk -d -n -o MODEL "$DEV/$1")"; then :; else
    rc=$?; v=""; ID_LSBLK="lsblk could not read the model (exit $rc)"
  fi
  v="${v#"${v%%[![:space:]]*}"}"; ID_MODEL="${v%"${v##*[![:space:]]}"}"
  if v="$(lsblk -d -n -o SERIAL "$DEV/$1")"; then :; else
    rc=$?; v=""; ID_LSBLK="${ID_LSBLK:+$ID_LSBLK; }lsblk could not read the serial number (exit $rc)"
  fi
  v="${v#"${v%%[![:space:]]*}"}"; ID_SERIAL="${v%"${v##*[![:space:]]}"}"
}

stick_locked() {   # $@ a stick and its partitions: true, LOCKED_DEV set, when the kernel shows one read-only
  local d
  for d in "$@"; do
    attr "$SYS/class/block/$d/ro"
    if [ "$ATTR" = 1 ]; then LOCKED_DEV="$d"; return 0; fi
  done
  return 1
}

stick_mounts_ok() {   # $1 a stick: none of it is mounted outside the media folder
  local i
  read_mounts
  for i in "${!MNT_SRC[@]}"; do
    src_name "${MNT_SRC[i]}"
    [ -n "$SRCN" ] || continue
    parent_of "$SRCN"
    [ "$PARENT" = "$1" ] || continue
    case "${MNT_DIR[i]}/" in
      "$MEDIA"* | "$RUN_MEDIA"*) ;;
      *) die "the stick $1 has $SRCN mounted at ${MNT_DIR[i]}, not in the media folder: it may be in use by the live system" ;;
    esac
  done
}

copy_card_check() {   # no disk labelled GMCOPY8D (the copy card) is plugged in, mounted or not;
                      # an optical drive is never the copy card (an empty one cannot be read)
  local d n p rc
  if [ -e "$DEV/disk/by-label/$LABEL" ] || [ -L "$DEV/disk/by-label/$LABEL" ]; then
    HINT="unplug the card reader whole, with its card in it, and run the same command again, with this line:"
    die "a disk labelled $LABEL (the copy card) is plugged in, so nothing is written while it is there"
  fi
  for d in "$SYS/block"/*; do
    n="${d##*/}"
    if is_loop "$n"; then continue; fi
    case "$n" in sr[0-9]*) continue ;; esac
    case "$(readlink -f -- "$d")" in */devices/virtual/*) continue ;; esac
    if in_live "$n" || [ "$n" = "$HP" ]; then continue; fi
    attr "$d/size"
    if [ -z "$ATTR" ] || [ "$ATTR" = 0 ]; then continue; fi
    parts_of "$n"
    for p in "$n" "${PARTS[@]}"; do
      if TAG="$(blkid -p -o value -s LABEL "$DEV/$p")"; then :; else
        rc=$?
        if [ "$rc" = 2 ] && readable "$p"; then TAG=""; else
          HINT="unplug every USB disk but the live USB and the GermOS stick, and run the same command again, with this line:"
          die "the disk $p cannot be read by blkid (exit $rc), so it is not known whether it is the $LABEL copy card"
        fi
      fi
      if [ "$TAG" = "$LABEL" ]; then
        HINT="unplug the card reader whole, with its card in it, and run the same command again, with this line:"
        die "$p is labelled $LABEL (the copy card), so nothing is written while it is plugged in"
      fi
    done
  done
}

fs_word() {   # $1 blkid's TYPE -> FSW, plain words for it
  case "$1" in
    vfat) FSW="FAT" ;;
    exfat) FSW="exFAT" ;;
    ntfs) FSW="NTFS" ;;
    ext2 | ext3 | ext4 | btrfs | xfs) FSW="Linux ($1)" ;;
    "") FSW="" ;;
    *) FSW="$1" ;;
  esac
}

plain() { PLAIN="${1//[^[:print:]]/?}"; }   # a label or a model, with no control characters

describe_stick() {   # ID_NOW, one plain line of what is on the stick now; ID_LOOK yes: it holds something
                     # other than one EFI system partition or nothing, so the owner must look
  local p ty lb pe pt esp=0 one joined=""
  ID_LOOK=yes
  blk_tag "$S" PTTYPE; pt="$TAG"
  if [ "${#S_PARTS[@]}" -eq 0 ]; then
    blk_tag "$S" TYPE; ty="$TAG"
    blk_tag "$S" LABEL; plain "$TAG"; lb="$PLAIN"
    fs_word "$ty"
    if [ -n "$ty" ]; then
      ID_NOW="no partitions, but a file system on the whole stick: $FSW${lb:+, labelled $lb}"
    elif [ -n "$pt" ]; then
      ID_NOW="an empty partition table: nothing on it"; ID_LOOK=no
    else
      ID_NOW="no partition table and no file system: nothing on it"; ID_LOOK=no
    fi
    return 0
  fi
  for p in "${S_PARTS[@]}"; do
    blk_tag "$p" TYPE; ty="$TAG"
    blk_tag "$p" LABEL; plain "$TAG"; lb="$PLAIN"
    blk_tag "$p" PART_ENTRY_TYPE; pe="${TAG,,}"
    fs_word "$ty"
    case "$pe" in
      "$EFI_GUID" | 0xef)
        esp=$((esp + 1))
        one="EFI system partition"
        if [ -n "$FSW$lb" ]; then one="$one (${FSW:-no file system}${lb:+, labelled $lb})"; fi ;;
      *) one="${FSW:-no file system}${lb:+, labelled $lb}" ;;
    esac
    joined="${joined:+$joined; }$one"
  done
  if [ "${#S_PARTS[@]}" -eq 1 ] && [ "$esp" -eq 1 ]; then
    ID_LOOK=no
    if [ "$ty" = vfat ] && [ "$lb" = GERMOS ]; then
      ID_NOW="a GermOS stick: one EFI system partition labelled GERMOS"
    else
      ID_NOW="a boot stick: one $joined"
    fi
  elif [ "$esp" -gt 0 ]; then
    ID_NOW="a boot stick with ${#S_PARTS[@]} partitions: $joined"
  elif [ "${#S_PARTS[@]}" -eq 1 ]; then
    ID_NOW="a stick with 1 partition: $joined"
  else
    ID_NOW="a stick with ${#S_PARTS[@]} partitions: $joined"
  fi
}

choose_stick() {   # S, S_PARTS, T: the one stick to write, checked and described
  local p lbs
  copy_card_check
  stick_candidates
  if [ "${#CANDS[@]}" -eq 0 ]; then
    if [ "${#FIXED[@]}" -eq 1 ]; then
      HINT="use an ordinary USB stick, and run the same command again, with this line:"
      die "the only USB disk besides the live USB, ${FIXED[0]}, calls itself fixed, not removable (removable 0), as USB hard disks and some sticks do; this script never chooses such a disk"
    fi
    if [ "${#FIXED[@]}" -gt 1 ]; then
      HINT="use an ordinary USB stick, and run the same command again, with this line:"
      die "the USB disks besides the live USB (${FIXED[*]}) call themselves fixed, not removable (removable 0); this script never chooses such a disk"
    fi
    HINT="plug in the GermOS stick, and run the same command again, with this line:"
    die "there is no USB stick besides the live USB"
  fi
  if [ "${#CANDS[@]}" -ne 1 ]; then
    HINT="unplug every USB stick but the live USB and the GermOS stick, and run the same command again, with this line:"
    die "there are ${#CANDS[@]} USB sticks besides the live USB (${CANDS[*]}); it must be exactly one, so none is chosen"
  fi
  S="${CANDS[0]}"
  T="$S"
  parts_of "$S"
  S_PARTS=("${PARTS[@]}")
  if stick_locked "$S" "${S_PARTS[@]}"; then   # before the key, and again after it (same_stick_again)
    LOCKED=yes
    die "the stick $S is locked against writing (the kernel shows $LOCKED_DEV as read-only), so nothing is written. $LOCK_HOW"
  fi
  for p in "$S" "${S_PARTS[@]}"; do
    blk_tag "$p" LABEL
    if [ "$TAG" = Ventoy ] || [ "$TAG" = VTOYEFI ]; then
      HINT="unplug it, plug in the GermOS stick, and run the same command again, with this line:"
      die "the stick $S looks like a live USB (a $TAG partition), so it is not written"
    fi
    blk_tag "$p" TYPE
    if [ "$TAG" = iso9660 ]; then
      HINT="unplug it, plug in the GermOS stick, and run the same command again, with this line:"
      die "the stick $S looks like a live USB (an iso9660 file system), so it is not written"
    fi
  done
  stick_mounts_ok "$S"
  stick_identity "$S"
  case "$ID_SIZE" in "" | *[!0-9]*) die "the stick $S's size cannot be read" ;; esac
  attr "$SYS/block/$S/queue/logical_block_size"; lbs="$ATTR"
  if [ "$lbs" != 512 ]; then
    HINT="use another USB stick, and run the same command again, with this line:"
    die "the stick $S has sectors of ${lbs:-unknown} bytes, not 512; GermOS's image is made for 512-byte sectors, and its tables would not be found"
  fi
  if [ "$((IMG_BYTES / 512))" -gt "$ID_SIZE" ]; then
    HINT="use a bigger USB stick, and run the same command again, with this line:"
    die "the stick $S is $((ID_SIZE * 512)) bytes, smaller than the image ($IMG_BYTES bytes)"
  fi
  ID_LABEL=""
  for p in "$S" "${S_PARTS[@]}"; do
    blk_tag "$p" LABEL
    if [ -n "$TAG" ]; then plain "$TAG"; ID_LABEL="${ID_LABEL:+$ID_LABEL, }$PLAIN"; fi
  done
  describe_stick
}

show_stick() {
  local bytes tail4 model
  bytes=$((ID_SIZE * 512))
  tail4="${ID_SERIAL: -4}"
  if [ "${#ID_SERIAL}" -lt 4 ]; then tail4=""; fi
  plain "$tail4"; tail4="$PLAIN"
  plain "$ID_MODEL"; model="$PLAIN"
  say ""
  say "The stick to write. Everything on it will be ERASED:"
  say "  size:    $((bytes / 1000000000)).$(( (bytes % 1000000000) / 100000000 )) GB ($bytes bytes)"
  say "  label:   ${ID_LABEL:-(none)}"
  say "  model:   ${model:-(not reported)}"
  if [ -n "$tail4" ]; then say "  serial:  ends in $tail4"; else say "  serial:  (not reported)"; fi
  say "  place:   USB port $ID_PLACE (the kernel's name for the computer's socket it is in, or that its hub is in)"
  say "  on it:   $ID_NOW"
  say "  device:  $S (removable, USB)"
  if [ -n "$ID_LSBLK" ]; then say "  ($ID_LSBLK)"; fi
  if [ -z "$ID_MODEL" ] && [ -z "$tail4" ]; then
    say "With no model and no serial number, this stick is known by its size and its place only."
  fi
  if [ "$ID_LOOK" = yes ]; then
    say "It does not look like a boot stick. Look at it: what is on it will be lost."
  fi
  say "If this is not the stick you plugged in for GermOS, type anything but y."
}

flush_typed() {   # anything typed before the question is thrown away, when the answer comes from a terminal
  local junk k
  [ -t 0 ] || return 0
  for ((k = 0; k < 65536; k++)); do
    IFS= read -r -s -n 1 -t 0.05 junk || break
  done
}

identity_kept() {   # CHOSEN_*: the stick as shown before the key
  CHOSEN_S="$S"; CHOSEN_T="$T"; CHOSEN_SIZE="$ID_SIZE"; CHOSEN_DEV="$ID_DEV"; CHOSEN_PATH="$ID_PATH"
  CHOSEN_MODEL="$ID_MODEL"; CHOSEN_SERIAL="$ID_SERIAL"; CHOSEN_LABEL="$ID_LABEL"
}

identity_same() {   # the stick now is the one shown before the key, or stop
  if [ "$S" != "$CHOSEN_S" ] || [ "$T" != "$CHOSEN_T" ] || [ "$ID_SIZE" != "$CHOSEN_SIZE" ] \
      || [ "$ID_DEV" != "$CHOSEN_DEV" ] || [ "$ID_PATH" != "$CHOSEN_PATH" ] || [ "$ID_MODEL" != "$CHOSEN_MODEL" ] \
      || [ "$ID_SERIAL" != "$CHOSEN_SERIAL" ] || [ "$ID_LABEL" != "$CHOSEN_LABEL" ]; then
    die "the stick is not the same as the one shown before your key (its name, size, label, model, serial or place changed), so nothing is written"
  fi
}

same_disk() {   # after the write began: still the same stick by its name, number, place, size, model and serial
  attr "$SYS/block/$S/size"; ID_SIZE="$ATTR"
  attr "$SYS/block/$S/dev"; ID_DEV="$ATTR"
  if ID_PATH="$(readlink -f -- "$SYS/block/$S")"; then :; else ID_PATH=""; fi
  if [ ! -e "$SYS/block/$S" ] || [ "$ID_SIZE" != "$CHOSEN_SIZE" ] || [ "$ID_DEV" != "$CHOSEN_DEV" ] \
      || [ "$ID_PATH" != "$CHOSEN_PATH" ]; then
    die "the stick $S is gone, or is no longer the one this script wrote (its name, number, place or size changed), so nothing more is done to it"
  fi
  stick_identity "$S"
  if [ "$ID_MODEL" != "$CHOSEN_MODEL" ] || [ "$ID_SERIAL" != "$CHOSEN_SERIAL" ]; then
    die "the stick $S is no longer the one this script wrote (its model or serial changed), so nothing more is done to it"
  fi
}

same_stick_again() {   # after the key: still the one stick, every wall again, and unchanged
  recheck
  choose_stick
  identity_same
}

unmount_stick() {   # $1 a stick: every mounted part of it unmounted, and checked
  local i tries
  for tries in 1 2 3; do
    read_mounts
    local left=()
    for i in "${!MNT_SRC[@]}"; do
      src_name "${MNT_SRC[i]}"
      [ -n "$SRCN" ] || continue
      parent_of "$SRCN"
      if [ "$PARENT" = "$1" ]; then left+=("$SRCN"); fi
    done
    if [ "${#left[@]}" -eq 0 ]; then return 0; fi
    udisksctl unmount -b "$DEV/${left[0]}" || die "the stick's ${left[0]} could not be unmounted (close any window showing it)"
  done
  die "the stick $1 is still mounted after three unmounts"
}

stick_mounted() {   # $1 a stick: true, MOUNTED_AT set, when a part of it is mounted now
  local i
  read_mounts
  MOUNTED_AT=""
  for i in "${!MNT_SRC[@]}"; do
    src_name "${MNT_SRC[i]}"
    [ -n "$SRCN" ] || continue
    if [ "$SRCN" = "$1" ]; then MOUNTED_AT="${MNT_DIR[i]}"; return 0; fi
    parent_of "$SRCN"
    if [ "$PARENT" = "$1" ]; then MOUNTED_AT="${MNT_DIR[i]}"; return 0; fi
  done
  return 1
}

# ------------------------------------------------------------ the write ----

pick_dd() {   # DD: GNU's dd where the live session has it as gnudd (Ubuntu 26.04's own dd is the Rust one)
  if command -v gnudd > /dev/null; then DD=gnudd; else DD=dd; fi
}

direct_test() {   # one short read of the stick past the cache, by the tool every later read and the write use
  local n
  recheck
  if n="$("$DD" if="$DEV/$S" bs=1M count=1 iflag=direct status=none | wc -c)"; then :; else n=""; fi
  n="${n//[[:space:]]/}"
  if [ "$n" != 1048576 ]; then
    die "a test read of the stick past the cache, by $DD, failed (its words, if any, are above). Nothing was written. If the words above say 'Input/output error', that points to the stick; if they say 'Invalid input' or 'Invalid argument', that points to the copy tool, $DD. Do not run this script again before asking the orchestrator"
  fi
  say "A test read of the stick past the cache, by $DD, worked."
}

write_image() {   # the image to the whole stick, just after the last checks
  local mb est
  recheck
  stick_identity "$S"
  identity_same
  if stick_mounted "$S"; then
    die "the stick was mounted again at $MOUNTED_AT (by the desktop?) after it was unmounted, so nothing is written"
  fi
  if stick_locked "$S" "${S_PARTS[@]}"; then
    LOCKED=yes
    die "the stick $S is locked against writing (the kernel shows $LOCKED_DEV as read-only), so nothing is written. $LOCK_HOW"
  fi
  mb=$(( (IMG_BYTES + 500000) / 1000000 ))
  if [ "$mb" -lt 1 ]; then mb=1; fi
  est=$(( (IMG_BYTES + 1999999) / 2000000 ))   # seconds at 2 MB/s, a slow stick's speed
  say ""
  say "Writing the image to the stick ($mb MB)."
  if [ "$est" -gt 30 ]; then
    est=$(( (est + 59) / 60 ))
    if [ "$est" -eq 1 ]; then
      say "This can take up to about 1 minute. Nothing moves on the screen until it ends."
    else
      say "This can take up to about $est minutes. Nothing moves on the screen until it ends."
    fi
  fi
  WRITING=yes
  "$DD" if="$IMG" of="$DEV/$S" bs=1M oflag=direct conv=fsync status=none \
    || die "writing the image to the stick failed (the words, if any, are above)"
  sync || die "sync failed after the write"
  STEP=$((STEP + 1))
  say "Written."
}

read_back() {   # the stick unmounted if the desktop mounted it, read back past the cache, and compared
  local k rb
  udevadm settle --timeout=30 || say "(udev was still busy after 30 s; going on)"
  sleep 3   # the desktop's moment: a stick it mounts after the write is seen below
  for k in 1 2 3; do
    recheck
    same_disk
    if stick_mounted "$S"; then
      say "The desktop mounted the stick at $MOUNTED_AT after the write; it is unmounted again before the check."
      unmount_stick "$S"
      sync || die "sync failed"
    fi
    if rb="$("$DD" if="$DEV/$S" bs=1M count="$IMG_BYTES" iflag=direct,count_bytes status=none | sha256sum)"; then :; else
      die "the stick could not be read back past the cache by $DD (its words, if any, are above)"
    fi
    if [ "${rb%% *}" != "$IMG_SUM" ]; then
      WRITING=mismatch
      die "the stick, read back past the cache, does not match the image (its SHA-256 is ${rb%% *}, the image's $IMG_SUM)"
    fi
    if ! stick_mounted "$S"; then
      WRITING=done
      STEP=$((STEP + 1))
      say "Read back past the cache: it matches the image."
      return 0
    fi
    say "The desktop mounted the stick at $MOUNTED_AT during the check; it is unmounted and read back once more."
    unmount_stick "$S"
    sync || die "sync failed"
  done
  die "the desktop mounted the stick again after each of three checks, so the stick cannot be trusted to stay as it was read"
}

finish_stick() {   # nothing of it mounted, then powered off
  recheck
  same_disk
  if stick_mounted "$S"; then
    die "the stick was mounted again at $MOUNTED_AT after the check, so it is not powered off; it may have been changed after it was read back"
  fi
  udisksctl power-off -b "$DEV/$S" || die "the stick could not be powered off"
  STEP=$((STEP + 1))
}

# ------------------------------------------------------------- the flash ----

do_flash() {
  pick_dd
  STEPS=("check this script, hp-copy.sh, copy8d.py and stick.img against SHA256SUMS"
         "find the HP's disk, and set it and each of its partitions read-only"
         "check the image"
         "choose the one stick, test one read of it past the cache, and show it to you"
         "ask for your key"
         "check again that it is the same stick"
         "unmount the stick"
         "write the image to the whole stick"
         "read it back past the cache and compare it with SHA256SUMS"
         "power the stick off")
  local ans
  check_files; STEP=1
  walls; STEP=2
  check_image; STEP=3
  choose_stick
  identity_kept
  direct_test
  show_stick; STEP=4
  flush_typed
  say "Type y and press Enter to erase it and write GermOS's image on it:"
  if IFS= read -r ans; then :; else ans=""; fi
  if [ "$ans" != y ]; then
    HINT="if it was the right stick, run the same command again, with this line:"
    die "you did not type y, so nothing was written"
  fi
  STEP=5
  same_stick_again; STEP=6
  recheck
  HINT="close every window that shows the stick, and run the same command again, with this line:"
  unmount_stick "$S"; STEP=7
  HINT=""
  write_image
  read_back
  finish_stick
  say ""
  say "The image was written to the stick, read back past the cache, and matched: SHA-256 $IMG_SUM."
  say "The stick is powered off. Nothing else was written."
  say "The GermOS stick is ready: unplug it now. Next: tell the orchestrator, and do not boot from it until hp-day.py runs on mlrig."
}

# ---------------------------------------------------------------- start ----

if [ "$#" -ne 1 ]; then
  HINT="run it from the folder fetched from mlrig, with this line:"
  die "it takes one name, stick.img, and nothing more"
fi
ARG="$1"

if [ -n "${HP8D_ROOT+set}" ]; then
  case "$ROOT" in /?*) ;; *) die "HP8D_ROOT is set but is not a folder's full path" ;; esac
fi
uid="$(id -u)" || die "id -u failed"
if [ -z "${HP8D_ROOT+set}" ]; then
  if [ "$uid" != 0 ]; then
    HINT="run it as root, with this line:"
    die "it must run as root"
  fi
else
  [ "$uid" != 0 ] || die "HP8D_ROOT is set, and a fake root is never used as root"
fi

do_flash
