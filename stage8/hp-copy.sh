#!/bin/bash
# stage8/hp-copy.sh - ring 8d: the copy stick's preparation (W6), the opening copy of the HP's
# GermOS area, and the closing check (stage8/plan-8d.md, "The HP-day tools and their walls"; the
# contract is stage8/checkhp8d.py's docstring, frozen at item 16). Item 22b answered item 22's review,
# and item 22c item 22b's; item 22d refuses a stick locked against writing (the owner's SD card),
# and takes a stick mounted under /run/media as well as under /media.
#
# Run by the owner's hand on the HP's live Ubuntu session, from the folder fetched from mlrig,
# beside copy8d.py and SHA256SUMS:
#
#   sudo bash hp-copy.sh --prepare
#   sudo bash hp-copy.sh --opening /media/ubuntu/GMCOPY8D
#   sudo bash hp-copy.sh --closing /media/ubuntu/GMCOPY8D/opening-8d-<date>.gmc
#
# Those two folders are Ubuntu 24.04's and 25.10's. From udisks2 2.10.91, so on Ubuntu 26.04 and
# 26.10, the desktop mounts a stick under /run/media/<user>/ instead:
#
#   sudo bash hp-copy.sh --opening /run/media/ubuntu/GMCOPY8D
#   sudo bash hp-copy.sh --closing /run/media/ubuntu/GMCOPY8D/opening-8d-<date>.gmc
#
# The walls, in every mode, before anything else is opened:
#   - the HP's disk is the one disk that is non-removable, on an ata<k> port under the AHCI
#     function, with a logical block of 512 bytes and 488,397,168 sectors, and not the live USB;
#     none or more than one: refuse. No disk is ever named by the caller. A loop device is never
#     chosen for anything.
#   - the live USB is known from what is mounted at /cdrom (and the other live mount points),
#     traced through partitions, loop files and device-mapper to its disk; nothing traceable at
#     /cdrom: refuse.
#   - the HP's disk, or one of its partitions, that is mounted, in use as swap, held by another
#     device, or under a loop device: refuse.
#   - blockdev --setro on that disk and on each of its partitions, read back from blockdev and
#     from sysfs; where it does not hold: refuse.
#   - the list of disks and partitions (loop devices aside: snaps add and drop them) is taken
#     then; before every later step it must be the same, the read-only flags must still hold and
#     the disk must still be unused, or the script stops, saying the protection can no longer be
#     relied on.
# Every read of the HP's disk and the read-back on the stick go past the cache (iflag=direct), by
# GNU's dd where the live session has it as gnudd, else by dd; one short test read of the HP's
# disk comes before any file is made, and a read through the cache is never the fallback.
# The script stops at the first failed command, in a pipe too (set -Eeuo pipefail, an ERR trap,
# and an explicit check on every step), and every stop says what was and was not done, and what
# to do next; a copy that fails any check after it was made is renamed .bad (a whole copy that only
# cannot serve as the opening copy is renamed too, and said to be kept). --opening stops, the copy
# kept, when valid note records lie past the end of the notes. It never writes the
# HP's disk: --opening and --closing write only one regular file on the GMCOPY8D stick (and may
# rename it .bad); --prepare formats only the one stick, after one key. No force option is used
# anywhere. No serial number is printed or written: the stick's is shown by its last four
# characters, and the HP's is never read.
#
# HP8D_ROOT (stage8/checkhp8d.py): a fake root under stage8/out/ for the checker; every system
# path is named below it. Unset on the HP, where the script must run as root; set, it refuses root.

if [ -z "${BASH_VERSION:-}" ]; then
  echo "hp-copy.sh: run it with bash: sudo bash hp-copy.sh ..." >&2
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
HEAD=67584
TAIL=33
LABEL=GMCOPY8D
ONE=$(( (1 + HEAD + TAIL) * 512 ))   # one container's bytes
MIN_STICK=$(( 256 * 1048576 ))
EFI_GUID=c12a7328-f81f-11d2-ba4b-00a0c93ec93b
MAIN_PID=$BASHPID
SELF="${BASH_SOURCE[0]}"

MODE=""
STEPS=()
STEP=0
HP=""
HP_FAMILY=()
HP_RO=no
DEVS_AT_WALLS=""
FACTS=()
CREATED=""
COPY_WHOLE=""
PACKING=""
COMPARED=""
MP=""
PART=""
DISK=""
STICK_DEV=""
STICK_PATH=""
H_WARN=""
P_WARN=""
P_STRAY=""
P_SDIFF=""
FORMATTING=no
DD=dd
LOCKED_DEV=""
LOCKED=no   # yes: the run stopped because the stick is locked against writing
LOCK_HOW="On an SD card, the small slider on its edge must be moved away from the word LOCK: take the card out, move the slider, put the card back, unplug the whole card reader and plug it in again, and run the same command again"

# ------------------------------------------------------------ stopping ----

say() { printf '%s\n' "$*"; }

opening_lines() {   # the --opening command, with the stick's folder on each Ubuntu
  say "  sudo bash hp-copy.sh --opening /media/ubuntu/$LABEL        (on Ubuntu 24.04 or 25.10)"
  say "  sudo bash hp-copy.sh --opening /run/media/ubuntu/$LABEL    (on Ubuntu 26.04 or 26.10)"
}

next_words() {
  case "$MODE" in
    --prepare)
      if [ "$LOCKED" = yes ]; then
        say "Next: do what the lines above say about the lock, and run the same command again."
      elif [ "$FORMATTING" = yes ]; then
        say "Next: the stick may be half-formatted. Do not use it for the copy. Unplug it, and tell the orchestrator these lines."
      elif [ "$FORMATTING" = done ] && [ "$HP_RO" != lost ]; then
        say "Next: the stick was formatted and its label $LABEL was read back, so it is not half-formatted; only a later step failed. If it shows in the file manager, eject it there. Unplug it, plug it back in, wait until it shows as $LABEL, and run the one of these two lines that fits the live USB's Ubuntu:"
        opening_lines
      elif [ "$FORMATTING" = done ]; then
        say "Next: the stick was formatted and its label $LABEL was read back, so it is not half-formatted. But stop here and do not run the opening copy: unplug the stick, and tell the orchestrator these lines."
      elif [ "$HP_RO" = lost ]; then
        say "Next: stop here: nothing was formatted. Tell the orchestrator these lines."
      else
        say "Next: nothing needs undoing. If the reason above is about the sticks, unplug every USB stick but the live USB and the one to prepare, and run the same command again. Otherwise stop, and tell the orchestrator these lines. Never format a stick by typing a command."
      fi ;;
    --opening | --closing)
      if [ "$LOCKED" = yes ]; then
        say "Next: do what the lines above say about the lock, and run the same command again."
      elif [ "$MODE" = --closing ]; then
        say "Next: stop here. Leave the HP on the live USB, and tell the orchestrator these lines."
      else
        say "Next: stop here, as the day's plan says for any stop. Do not flash the GermOS stick and do not boot GermOS. Leave the HP on the live USB, and tell the orchestrator these lines."
      fi ;;
    *)
      say "Next: run it as one of:  sudo bash hp-copy.sh --prepare  |  --opening <the stick's folder>  |  --closing <the opening copy>" ;;
  esac
}

closing_last_line() {
  if [ "$COMPARED" = pass ]; then
    say "The closing check PASSED (the compare above): only a later step failed. Eject the stick in the file manager before you unplug it."
  elif [ "$LOCKED" = yes ]; then
    say "The closing check did NOT pass: it has not been done yet. Until it passes, do not boot GermOS on the HP again, do not write anything to its disk, and do not delete or change either copy on the stick."
  else
    say "The closing check did NOT pass: do not boot GermOS on the HP again, do not write anything to its disk, and do not delete or change either copy on the stick."
  fi
}

hp_words() {   # what became of the HP's disk, as far as it is known at the stop
  case "$HP_RO" in
    yes) say "This script wrote nothing to the HP's disk. It and its partitions were set read-only, and were still read-only at the last check; restarting the HP clears the flags." ;;
    setting) say "This script wrote nothing to the HP's disk. It stopped while setting the disk read-only; restarting the HP clears any flag it set." ;;
    lost) say "This script wrote nothing to the HP's disk. Its read-only protection can no longer be relied on (the reason is above): write nothing to the HP's disk by any means." ;;
    *) say "This script wrote nothing to the HP's disk, and did not open it." ;;
  esac
}

bad_copy() {   # a copy made in this run that is not known good: renamed .bad, and said whether it was
  local f="$CREATED" b
  if [ -z "$f" ] && [ -n "$PACKING" ]; then   # copy8d.py --pack did not finish: a file of that name is not known to be ours
    b="${PACKING##*/}"
    if [ -e "$PACKING" ] || [ -L "$PACKING" ]; then
      say "A file $b is on the stick, but this run's copy did not finish, so it is not known to be this run's: it was left as it is. Do not use it as a copy."
    else
      say "The copy $b was not made: no file of that name is on the stick."
    fi
    if [ -e "$PACKING.part" ] || [ -L "$PACKING.part" ]; then
      say "The part-written file $b.part on the stick is NOT a copy: do not use it."
    fi
    return 0
  fi
  [ -n "$f" ] || return 0
  b="${f##*/}"
  if [ "$COPY_WHOLE" = yes ]; then   # it passed every check of the copy; it only cannot serve as the opening copy
    if [ -e "$f" ] || [ -L "$f" ]; then
      if [ -e "$f.bad" ] || [ -L "$f.bad" ]; then
        say "The file $b on the stick is a whole copy of the HP's GermOS area: it passed every check of the copy, but it cannot serve as the opening copy (the reason is above). It could NOT be renamed $b.bad, because that name is taken. It must be kept: do not delete it, and do not use it as the opening copy."
      elif mv -- "$f" "$f.bad" && [ -e "$f.bad" ] && [ ! -e "$f" ] && [ ! -L "$f" ]; then
        say "The file $b on the stick is a whole copy of the HP's GermOS area: it passed every check of the copy, but it cannot serve as the opening copy (the reason is above). It was renamed $b.bad, so that it is not taken for one. It must be kept: do not delete it."
      else
        say "The file $b on the stick is a whole copy of the HP's GermOS area: it passed every check of the copy, but it cannot serve as the opening copy (the reason is above). Renaming it $b.bad FAILED (see the line above). It must be kept: do not delete it, and do not use it as the opening copy."
      fi
    else
      say "The copy $b, a whole copy that cannot serve as the opening copy, can no longer be found on the stick under that name (was the stick unplugged?): do not use any file of that name as the opening copy, and do not delete it."
    fi
    return 0
  fi
  if [ -e "$f" ] || [ -L "$f" ]; then
    if [ -e "$f.bad" ] || [ -L "$f.bad" ]; then
      say "The file $b on the stick is NOT a good copy. It could NOT be renamed $b.bad, because that name is taken: do not use it."
    elif mv -- "$f" "$f.bad" && [ -e "$f.bad" ] && [ ! -e "$f" ] && [ ! -L "$f" ]; then
      say "The file $b on the stick is NOT a good copy: it was renamed $b.bad, so it cannot be taken for one."
    else
      say "The file $b on the stick is NOT a good copy, and renaming it $b.bad FAILED (see the line above): do not use it."
    fi
  else
    say "The copy $b, NOT a good copy, can no longer be found on the stick under that name (was the stick unplugged?): do not use any file of that name."
  fi
}

die() {
  local why="$1" i
  trap - ERR
  set +e   # a print that fails (a closed terminal or pipe) must not end the stop before its rename
  trap '' INT TERM HUP PIPE   # the stop's own words and its rename are not cut short
  say ""
  say "=================================================================="
  say "hp-copy.sh ${MODE:-} STOPPED: $why"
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
  bad_copy
  for i in "${FACTS[@]}"; do say "$i"; done
  next_words
  if [ "$MODE" = --closing ]; then closing_last_line; fi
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

recheck() {   # before every later step: no disk or partition has come or gone; the flags hold; unused
  local p
  list_devices
  if [ "$DEVLIST" != "$DEVS_AT_WALLS" ]; then
    HP_RO=lost
    die "a disk or partition appeared or vanished after the read-only flags were set (then:$DEVS_AT_WALLS; now:$DEVLIST), so nothing more is done"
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

check_files() {   # this script and copy8d.py are the reviewed ones listed in SHA256SUMS beside them
  local here f want line name got
  here="$(cd -- "$(dirname -- "$SELF")" && pwd -P)"
  HERE="$here"
  [ -f "$HERE/SHA256SUMS" ] || die "there is no SHA256SUMS beside hp-copy.sh: run it from the folder fetched from mlrig"
  for f in hp-copy.sh copy8d.py; do
    want=""
    while IFS= read -r line || [ -n "$line" ]; do
      name="${line#* }"; name="${name# }"; name="${name#\*}"
      if [ "$name" = "$f" ]; then want="${line%% *}"; fi
    done < "$HERE/SHA256SUMS"
    [ -n "$want" ] || die "SHA256SUMS has no line for $f"
    [ -f "$HERE/$f" ] || die "$f is not beside hp-copy.sh"
    got="$(sha256sum < "$HERE/$f")"
    [ "${got%% *}" = "$want" ] || die "$f does not match SHA256SUMS: it is not the reviewed file"
  done
  [ "$(cd -- "$(dirname -- "$SELF")" && pwd -P)/$(basename -- "$SELF")" = "$HERE/hp-copy.sh" ] \
    || die "this script is not the hp-copy.sh beside SHA256SUMS"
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

choose_stick() {   # S, S_PARTS, T: the one stick to prepare, checked, and the device to format
  local p t_size
  stick_candidates
  if [ "${#CANDS[@]}" -eq 0 ]; then
    if [ "${#FIXED[@]}" -eq 1 ]; then
      die "the only USB disk besides the live USB, ${FIXED[0]}, calls itself fixed, not removable (removable 0), as USB hard disks and some sticks do; this script never chooses such a disk. Use an ordinary USB stick"
    fi
    if [ "${#FIXED[@]}" -gt 1 ]; then
      die "the USB disks besides the live USB (${FIXED[*]}) call themselves fixed, not removable (removable 0); this script never chooses such a disk. Use an ordinary USB stick"
    fi
    die "there is no USB stick besides the live USB. Plug in the stick to prepare"
  fi
  if [ "${#CANDS[@]}" -ne 1 ]; then
    die "there are ${#CANDS[@]} USB sticks besides the live USB (${CANDS[*]}); it must be exactly one, so none is chosen"
  fi
  S="${CANDS[0]}"
  parts_of "$S"
  S_PARTS=("${PARTS[@]}")
  if stick_locked "$S" "${S_PARTS[@]}"; then   # before the key, and again after it (same_stick_again)
    LOCKED=yes
    die "the stick $S is locked against writing (the kernel shows $LOCKED_DEV as read-only), so it is not formatted. $LOCK_HOW"
  fi
  if [ "${#S_PARTS[@]}" -gt 1 ]; then
    die "the stick $S has ${#S_PARTS[@]} partitions; use a stick with one partition, or none"
  fi
  for p in "$S" "${S_PARTS[@]}"; do
    blk_tag "$p" LABEL
    if [ "$TAG" = "$LABEL" ]; then
      die "the stick $S is already labelled $LABEL: it may hold an earlier copy, and this script never formats it again"
    fi
    if [ "$TAG" = Ventoy ] || [ "$TAG" = VTOYEFI ]; then
      die "the stick $S looks like a live USB (a $TAG partition), so it is not formatted"
    fi
    blk_tag "$p" TYPE
    if [ "$TAG" = iso9660 ]; then
      die "the stick $S looks like a live USB (an iso9660 file system), so it is not formatted"
    fi
  done
  if [ -e "$DEV/disk/by-label/$LABEL" ] || [ -L "$DEV/disk/by-label/$LABEL" ]; then
    die "a disk labelled $LABEL is plugged in: unplug it first, so an earlier copy is never at risk"
  fi
  stick_mounts_ok "$S"
  stick_identity "$S"
  case "$ID_SIZE" in "" | *[!0-9]*) die "the stick $S's size cannot be read" ;; esac
  T="$S"
  if [ "${#S_PARTS[@]}" -eq 1 ]; then T="${S_PARTS[0]}"; fi
  attr "$SYS/class/block/$T/size"; t_size="$ATTR"
  case "$t_size" in "" | *[!0-9]*) die "the size of $T on the stick cannot be read" ;; esac
  if [ "$T" != "$S" ]; then
    blk_tag "$T" PART_ENTRY_TYPE
    if [ -z "$TAG" ] && [ -z "$ROOT" ]; then   # on the HP; a fake root's blkid gives no partition type
      die "blkid gives no partition type for the stick $S's one partition, $T, so it is not known whether it is an EFI system partition, and it is not formatted. Use another stick, one that holds nothing you need"
    fi
    case "${TAG,,}" in
      "$EFI_GUID" | 0xef)
        die "the stick $S's one partition, $T, is marked as an EFI system partition, as on a boot stick or a computer's own disk, so it is not formatted. Use another stick, one that holds nothing you need" ;;
    esac
    if [ "$t_size" -lt $((MIN_STICK / 512)) ]; then
      die "the stick $S's one partition, $T, is only $((t_size / 2048)) MiB; this script formats that partition, never the whole stick, and the copies need at least 256 MiB. Use another stick, one that holds nothing you need"
    fi
  elif [ "$t_size" -lt $((MIN_STICK / 512)) ]; then
    die "the stick $S is only $((t_size / 2048)) MiB; the copies need at least 256 MiB. Use a bigger stick"
  fi
  blk_tag "$T" LABEL
  ID_LABEL="$TAG"
}

show_stick() {
  local bytes tail4
  bytes=$((ID_SIZE * 512))
  tail4="${ID_SERIAL: -4}"
  if [ "${#ID_SERIAL}" -lt 4 ]; then tail4=""; fi
  say ""
  say "The stick to prepare. Everything on it will be ERASED:"
  say "  size:    $((bytes / 1000000000)).$(( (bytes % 1000000000) / 100000000 )) GB ($bytes bytes)"
  say "  label:   ${ID_LABEL:-(none)}"
  say "  model:   ${ID_MODEL:-(not reported)}"
  if [ -n "$tail4" ]; then say "  serial:  ends in $tail4"; else say "  serial:  (not reported)"; fi
  say "  place:   USB port $ID_PLACE (the kernel's name for the computer's socket it is in, or that its hub is in)"
  say "  device:  $S (removable, USB); it will be formatted on $T"
  if [ -n "$ID_LSBLK" ]; then say "  ($ID_LSBLK)"; fi
  if [ -z "$ID_MODEL" ] && [ -z "$tail4" ]; then
    say "With no model and no serial number, this stick is known by its size and its place only."
  fi
  say "If this is not the stick you plugged in for the copy, type anything but y."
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
    die "the stick is not the same as the one shown before your key (its name, size, label, model, serial or place changed), so it is not formatted"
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

# ------------------------------------------------------------ the copy ----

pick_dd() {   # DD: GNU's dd where the live session has it as gnudd (Ubuntu 26.04's own dd is the Rust one)
  if command -v gnudd > /dev/null; then DD=gnudd; else DD=dd; fi
}

copy_stick_at() {   # $1 a mount's index: it is the GMCOPY8D stick -> MP, PART, DISK
  local i="$1"
  src_name "${MNT_SRC[i]}"
  [ -n "$SRCN" ] || die "${MNT_DIR[i]} is not mounted from a disk"
  PART="$SRCN"
  parent_of "$PART"
  DISK="$PARENT"
  if is_loop "$DISK"; then die "${MNT_DIR[i]} is on a loop device, not a USB stick"; fi
  [ "$DISK" != "$HP" ] || die "${MNT_DIR[i]} is on the HP's disk"
  if in_live "$DISK"; then die "${MNT_DIR[i]} is on the live USB"; fi
  attr "$SYS/block/$DISK/removable"
  [ "$ATTR" = 1 ] || die "${MNT_DIR[i]} is on a disk that calls itself fixed, not removable; the copy goes only on a removable USB stick"
  is_usb "$DISK" || die "${MNT_DIR[i]} is not on a USB stick"
  case "${MNT_FS[i]}" in vfat | exfat) ;; *) die "${MNT_DIR[i]} is not FAT32 or exFAT (${MNT_FS[i]})" ;; esac
  if stick_locked "$DISK" "$PART"; then
    LOCKED=yes
    die "${MNT_DIR[i]} is on a stick that is locked against writing (the kernel shows $LOCKED_DEV as read-only), so nothing is copied to it. $LOCK_HOW"
  fi
  case ",${MNT_OPT[i]}," in *,rw,*) ;; *) die "${MNT_DIR[i]} is not mounted for writing" ;; esac
  case "${MNT_DIR[i]}/" in "$MEDIA"* | "$RUN_MEDIA"*) ;; *) die "${MNT_DIR[i]} is not in the media folder where the live session puts sticks" ;; esac
  blk_tag "$PART" LABEL
  [ "$TAG" = "$LABEL" ] || die "${MNT_DIR[i]} is not on a disk labelled $LABEL"
  MP="${MNT_DIR[i]}"
  attr "$SYS/block/$DISK/dev"; STICK_DEV="$ATTR"   # kept, for finish_stick: still the one stick, still mounted
  STICK_PATH="$(readlink -f -- "$SYS/block/$DISK")" || die "the copy stick's place cannot be read"
}

stick_still_ours() {   # before the unmount and the power-off: MP is still mounted from PART on the same DISK
  local i hits=0 at=-1 p
  read_mounts
  for i in "${!MNT_DIR[@]}"; do
    if [ "${MNT_DIR[i]}" = "$MP" ]; then hits=$((hits + 1)); at=$i; fi
  done
  if [ "$hits" -ne 1 ]; then
    die "the copy stick is no longer mounted at $MP (was it unplugged or ejected?), so this script unmounts and powers off nothing"
  fi
  src_name "${MNT_SRC[at]}"
  attr "$SYS/block/$DISK/dev"
  if p="$(readlink -f -- "$SYS/block/$DISK")"; then :; else p=""; fi
  if [ "$SRCN" != "$PART" ] || [ -z "$STICK_DEV" ] || [ "$ATTR" != "$STICK_DEV" ] || [ "$p" != "$STICK_PATH" ]; then
    die "the disk now at $MP, or now named $DISK, is not the copy stick this script checked (its name, number or place changed), so this script unmounts and powers off nothing"
  fi
}

room_for() {   # $1 a folder on the stick, $2 how many containers, $3 their words: room, and 16 MiB more
  local fs a b need
  need=$(( $2 * ONE + 16 * 1048576 ))
  fs="$(stat -f -c '%a %S' -- "$1")" || die "the free space on the stick cannot be read"
  a="${fs%% *}"; b="${fs##* }"
  case "$a$b" in *[!0-9]*| "") die "the free space on the stick cannot be read" ;; esac
  [ $((a * b)) -ge "$need" ] || die "the stick has $((a * b)) bytes free; $3 need $need"
}

new_name() {   # $1 a folder, $2 a stem -> OUT, a name nothing on the stick has
  local stamp k=1
  stamp="$(date +%Y%m%d-%H%M%S)" || die "the date cannot be read"
  OUT="$1/$2-$stamp.gmc"
  while [ -e "$OUT" ] || [ -L "$OUT" ] || [ -e "$OUT.part" ] || [ -e "$OUT.bad" ]; do
    k=$((k + 1))
    OUT="$1/$2-$stamp-$k.gmc"
  done
}

direct_test() {   # one short read of the HP's disk past the cache, by the tool every later read uses
  local n
  recheck
  if n="$("$DD" if="$DEV/$HP" bs=1M count=1 iflag=direct status=none | wc -c)"; then :; else n=""; fi
  n="${n//[[:space:]]/}"
  if [ "$n" != 1048576 ]; then
    die "a test read of the HP's disk past the cache, by $DD, failed (its words, if any, are above). Nothing was read through the cache instead, and no file was made. If the words above say 'Input/output error', that points to the HP's disk, its cable or its controller; if they say 'Invalid input' or 'Invalid argument', that points to the copy tool, $DD. Do not run this script again before asking the orchestrator"
  fi
  say "A test read of the HP's disk past the cache, by $DD, worked."
}

read_area() {   # the HP's GermOS area to standard output: LBA 0 to 67,583, then the last 33
  "$DD" if="$DEV/$HP" bs=1M count=33 iflag=direct status=none \
    && "$DD" if="$DEV/$HP" bs=512 skip=$((HP_N - TAIL)) count=$TAIL iflag=direct status=none
}

make_copy() {   # $1 the new file: copied, read a second time, written out, read back past the cache.
                # CREATED stays set: the caller clears it once its own checks of the copy pass.
  local out="$1" o line data="" file="" again rb
  recheck
  PACKING="$out"
  if o="$(read_area | python3 -I "$HERE/copy8d.py" --pack "$HP_N" "$out")"; then :; else
    die "the copy failed while the HP's disk was read or the file was written (see the lines above)"
  fi
  CREATED="$out"   # copy8d.py made it, under a name nothing had: from here a stop renames it .bad
  PACKING=""
  while IFS= read -r line; do
    case "$line" in
      "data-sha256 "*) data="${line#data-sha256 }" ;;
      "file-sha256 "*) file="${line#file-sha256 }" ;;
    esac
  done <<< "$o"
  [ "${#data}" -eq 64 ] && [ "${#file}" -eq 64 ] || die "copy8d.py did not report the copy's hashes"
  [ -f "$out" ] && [ ! -L "$out" ] || die "the copy is not on the stick as a file"
  STEP=$((STEP + 1))
  recheck
  if again="$(read_area | sha256sum)"; then :; else
    die "the HP's disk could not be read a second time past the cache (see the lines above), so the copy cannot be trusted"
  fi
  [ "${again%% *}" = "$data" ] || die "the HP's disk gave different bytes when read a second time, so the copy cannot be trusted"
  STEP=$((STEP + 1))
  sync -d "$out" "${out%/*}" || die "sync reported an error (above) while the copy was written out to the stick, so the copy cannot be trusted to be on it"
  sync || die "sync failed"
  if rb="$("$DD" if="$out" bs=1M iflag=direct status=none | sha256sum)"; then :; else
    die "the copy could not be read back past the cache by $DD (its words, if any, are above). The cause may be the copy tool or the stick; which one is not known"
  fi
  if [ "${rb%% *}" != "$file" ]; then
    die "the copy read back past the cache does not match what was written, so it cannot be trusted (the stick may be failing)"
  fi
  python3 -I "$HERE/copy8d.py" --check "$out" || die "the copy on the stick is not whole"
  STEP=$((STEP + 1))
  COPY_WHOLE=yes   # every check of the copy passed: a later stop keeps it, as a whole copy
  COPY_DATA="$data"
  COPY_FILE="$file"
  say "Copied and read back: ${out##*/}"
  say "  its data's SHA-256: $data"
  say "  the file's SHA-256: $file"
}

parse_compare() {   # $1 copy8d.py --compare's output -> P_NOTES, P_ENTRIES, P_END, P_WARN, P_STRAY, P_SDIFF
  local line re='; ([0-9]+) notes from before; ([0-9]+) home entries from before$' re2='LBA ([0-9]+)'
  local re3='^past the end: ([0-9]+) valid records?, compared apart from the notes: ([0-9]+) of them differ'
  P_NOTES=""; P_ENTRIES=""; P_END=""; P_WARN=""; P_STRAY=""; P_SDIFF=""
  while IFS= read -r line; do
    case "$line" in
      "compared: "*)
        if [[ $line =~ $re ]]; then P_NOTES="${BASH_REMATCH[1]}"; P_ENTRIES="${BASH_REMATCH[2]}"; fi ;;
      "notes end: "*)
        if [[ $line =~ $re2 ]]; then P_END="${BASH_REMATCH[1]}"; fi ;;
      "WARNING: "*)
        P_WARN="$line" ;;
      "past the end: "*)
        if [[ $line =~ $re3 ]]; then P_STRAY="${BASH_REMATCH[1]}"; P_SDIFF="${BASH_REMATCH[2]}"; fi ;;
    esac
  done <<< "$1"
}

holds() {   # $1 a copy, $2 its words: its notes and home entries counted; 0 of either is a stop
  local o
  if o="$(python3 -I "$HERE/copy8d.py" --compare "$1" "$1")"; then :; else
    die "copy8d.py could not count the notes and home entries in ${2,} (its reason is above), so it cannot serve as the opening copy"
  fi
  parse_compare "$o"
  if [ -z "$P_NOTES" ] || [ -z "$P_ENTRIES" ] || [ -z "$P_END" ]; then
    die "copy8d.py did not report what ${2,} holds, so it cannot serve as the opening copy"
  fi
  H_NOTES="$P_NOTES"; H_ENTRIES="$P_ENTRIES"; H_END="$P_END"; H_WARN="$P_WARN"
  say "$2 holds $H_NOTES notes (they end at LBA $H_END) and $H_ENTRIES home entries."
  if [ -n "$H_WARN" ]; then say "$H_WARN"; fi
  if [ "$H_NOTES" -eq 0 ] || [ "$H_ENTRIES" -eq 0 ]; then
    die "$2 holds $H_NOTES notes and $H_ENTRIES home entries: this may not be a GermOS disk, and a closing check against it would compare nothing there, so it cannot serve as the opening copy"
  fi
}

finish_stick() {   # write everything out, unmount the stick and power it off
  recheck
  sync || die "sync failed"
  stick_still_ours
  unmount_stick "$DISK"
  udisksctl power-off -b "$DEV/$DISK" || die "the stick could not be powered off"
  STEP=$((STEP + 1))
}

# ------------------------------------------------------------- the modes ----

do_prepare() {
  STEPS=("check copy8d.py and this script against SHA256SUMS"
         "find the HP's disk, and set it and each of its partitions read-only"
         "choose the one stick, and show it to you"
         "ask for your key"
         "check again that it is the same stick"
         "unmount the stick"
         "format it as FAT32 labelled $LABEL, and read the label back"
         "unmount it again if the desktop mounted it, and power the stick off")
  local ans
  check_files; STEP=1
  walls; STEP=2
  choose_stick
  identity_kept
  show_stick; STEP=3
  flush_typed
  say "Type y and press Enter to erase it and format it as FAT32 labelled $LABEL:"
  if IFS= read -r ans; then :; else ans=""; fi
  [ "$ans" = y ] || die "you did not type y, so nothing was formatted or written"
  STEP=4
  same_stick_again; STEP=5
  recheck
  unmount_stick "$S"; STEP=6
  recheck
  stick_identity "$S"
  identity_same
  FORMATTING=yes
  mkfs.vfat -F 32 -n "$LABEL" "$DEV/$T" || die "formatting the stick failed"
  sync -d "$DEV/$T" || die "sync reported an error (above) while the format was written out to the stick"
  sync || die "sync failed"
  blk_tag "$T" LABEL
  [ "$TAG" = "$LABEL" ] || die "the stick does not show the label $LABEL after the format"
  FORMATTING=done
  STEP=7
  recheck
  unmount_stick "$S"
  recheck
  udisksctl power-off -b "$DEV/$S" || die "the stick could not be powered off"
  STEP=8
  say ""
  say "The stick is ready: FAT32, labelled $LABEL, and powered off. Nothing else was written."
  say "Next: unplug it (a card reader is unplugged whole, with its card in it), plug it back in, and wait until it shows as $LABEL. Then run the one of these two lines that fits the live USB's Ubuntu:"
  opening_lines
}

do_opening() {
  pick_dd
  STEPS=("check copy8d.py and this script against SHA256SUMS"
         "find the HP's disk, and set it and each of its partitions read-only"
         "check that the folder given is the $LABEL copy stick, with room for two copies"
         "test one read of the HP's disk past the cache, by $DD"
         "copy the HP's GermOS area (sectors 0 to 67,583 and the last 33) into a new file on the stick"
         "read the HP's disk a second time and compare"
         "write the file out to the stick and read it back past the cache"
         "count the notes and home entries in the copy"
         "unmount the stick and power it off")
  local want i hits=0 at=-1 name
  check_files; STEP=1
  walls; STEP=2
  want="$(readlink -f -- "$ARG")" || die "$ARG cannot be found"
  [ -d "$want" ] || die "$ARG is not a folder"
  read_mounts
  for i in "${!MNT_DIR[@]}"; do
    if [ "${MNT_DIR[i]}" = "$want" ]; then hits=$((hits + 1)); at=$i; fi
  done
  [ "$hits" -eq 1 ] || die "$ARG is not the folder of a mounted stick (or more than one thing is mounted there)"
  copy_stick_at "$at"
  room_for "$MP" 2 "the opening copy and, later, the closing copy beside it"
  STEP=3
  direct_test; STEP=4
  new_name "$MP" opening-8d
  name="${OUT##*/}"
  make_copy "$OUT"
  holds "$OUT" "The copy"
  CREATED=""
  FACTS+=("The copy $name on the stick was written, read back past the cache and checked (its data's SHA-256 $COPY_DATA).")
  STEP=8
  finish_stick
  if [ -n "$H_WARN" ]; then
    FACTS+=("The stick is powered off: unplug it now (a card reader is unplugged whole, with its card in it). The copy $name on it must be kept: do not delete it or change it.")
    die "valid note records lie past the end of the notes on the HP's disk (the WARNING above): the notes break off at LBA $H_END. GermOS writes its next note on the first sector that is not a valid record, LBA $H_END, without looking further, so new notes would overwrite the older ones behind the break. GermOS must not be started on this disk. The copy $name is whole, and must be kept"
  fi
  say ""
  say "The opening copy is done: $name on the $LABEL stick, read back past the cache."
  say "  it holds $H_NOTES notes (they end at LBA $H_END) and $H_ENTRIES home entries"
  say "  its data's SHA-256: $COPY_DATA"
  say "The stick is powered off: unplug it now (a card reader is unplugged whole, with its card in it)."
}

do_closing() {
  pick_dd
  STEPS=("check copy8d.py and this script against SHA256SUMS"
         "find the HP's disk, and set it and each of its partitions read-only"
         "check the opening copy, and that it is on the $LABEL copy stick, with room for one more copy"
         "test one read of the HP's disk past the cache, by $DD"
         "copy the HP's GermOS area into a new closing copy beside it"
         "read the HP's disk a second time and compare"
         "write the file out to the stick and read it back past the cache"
         "compare the closing copy with the opening copy"
         "unmount the stick and power it off")
  local open dir before after crc o name line odata="" f others=() re='data SHA-256 ([0-9a-f]{64})'
  check_files; STEP=1
  walls; STEP=2
  [ -f "$ARG" ] && [ ! -L "$ARG" ] || die "$ARG is not the opening copy's file"
  open="$(readlink -f -- "$ARG")" || die "$ARG cannot be found"
  name="${open##*/}"
  case "$name" in
    opening-8d*.gmc) ;;
    *) die "$name is not an opening copy: its name must begin with opening-8d and end with .gmc, as --opening named it. A closing copy, or a file renamed .bad, is never compared as the opening copy" ;;
  esac
  before="$(sha256sum < "$open")" || die "the opening copy cannot be read"
  if o="$(python3 -I "$HERE/copy8d.py" --check "$ARG")"; then :; else
    die "the opening copy is refused: it is not whole, or its hash does not match its header (copy8d.py's reason is above)"
  fi
  say "$o"
  if [[ $o =~ $re ]]; then odata="${BASH_REMATCH[1]}"; fi
  [ -n "$odata" ] || die "copy8d.py did not report the opening copy's data SHA-256"
  read_mounts
  mount_of_path "$open"
  [ "$MOF" -ge 0 ] || die "the opening copy is on no mounted disk"
  copy_stick_at "$MOF"
  dir="${open%/*}"
  others=("$dir"/opening-8d*.gmc)
  if [ "${#others[@]}" -gt 1 ]; then
    say "The folder holds ${#others[@]} opening copies:"
    for f in "${others[@]}"; do say "  ${f##*/}"; done
    say "The one used is $name, the one you gave."
  fi
  holds "$open" "The opening copy"
  room_for "$dir" 1 "the closing copy"
  STEP=3
  direct_test; STEP=4
  new_name "$dir" closing-8d
  make_copy "$OUT"
  CREATED=""
  FACTS+=("The closing copy ${OUT##*/} on the stick was written, read back past the cache and checked (its data's SHA-256 $COPY_DATA).")
  if o="$(python3 -I "$HERE/copy8d.py" --compare "$ARG" "$OUT")"; then crc=0; else crc=$?; fi
  if [ -n "$o" ]; then say "$o"; fi
  parse_compare "$o"
  after="$(sha256sum < "$open")" || die "the opening copy cannot be read after the compare"
  [ "$after" = "$before" ] || die "the opening copy changed during the check"
  # Valid records past the end of the opening copy's notes are no notes to the compare, so its exit
  # can be 0 with them; the closing check never passes with them.
  if [ "$crc" -eq 0 ] && [ -z "$P_WARN" ] && [ -z "$H_WARN" ]; then COMPARED=pass; else COMPARED=fail; fi
  STEP=8
  finish_stick
  say ""
  say "The closing copy ${OUT##*/} is beside the opening copy; the stick is powered off: unplug it now (a card reader is unplugged whole, with its card in it)."
  say "The opening copy used: $name"
  say "  its data's SHA-256: $odata"
  if [ -n "$P_NOTES" ] && [ -n "$P_ENTRIES" ]; then
    say "Compared with it: $P_NOTES notes and $P_ENTRIES home entries from before the ring, and the tables at both ends of the disk."
  else
    say "Compared with it: nothing (the compare could not judge the two copies)."
  fi
  if [ -n "$P_WARN" ] || [ -n "$H_WARN" ]; then
    say "Valid note records past the end of the opening copy's notes (the WARNING above): ${P_STRAY:-not reported}; of them, changed in the closing copy: ${P_SDIFF:-not reported}."
  fi
  if [ "$COMPARED" = pass ]; then
    say "The closing check PASSED: every note and home entry from before the ring is unchanged, and so are the tables at both ends of the disk."
    exit 0
  fi
  if [ "$crc" -eq 0 ]; then
    say "The compare found no difference in the notes and home entries, but the opening copy holds valid note records past the end of its notes (the WARNING above), which GermOS would write over. The compare's verdict does not cover those records (it compares them apart, and their counts are in the line above), so the check cannot pass. Tell the orchestrator these lines."
    closing_last_line
    exit 1
  fi
  if [ "$crc" -eq 1 ]; then
    say "The compare found the differences listed above."
  else
    say "The compare could not judge the two copies (the reason is above)."
  fi
  say "The closing check FAILED: do not boot GermOS on the HP again, do not write anything to its disk, and do not delete or change either copy on the stick. Tell the orchestrator these lines."
  exit 1
}

# ---------------------------------------------------------------- start ----

MODE="${1:-}"
case "$MODE" in
  --prepare) [ "$#" -eq 1 ] || die "--prepare takes nothing more" ;;
  --opening) [ "$#" -eq 2 ] || die "--opening takes the copy stick's folder, and nothing more"; ARG="$2" ;;
  --closing) [ "$#" -eq 2 ] || die "--closing takes the opening copy's file, and nothing more"; ARG="$2" ;;
  *) MODE=""; die "no mode was given" ;;
esac

if [ -n "${HP8D_ROOT+set}" ]; then
  case "$ROOT" in /?*) ;; *) die "HP8D_ROOT is set but is not a folder's full path" ;; esac
fi
uid="$(id -u)" || die "id -u failed"
if [ -z "${HP8D_ROOT+set}" ]; then
  [ "$uid" = 0 ] || die "it must run as root: type  sudo bash hp-copy.sh $MODE ..."
else
  [ "$uid" != 0 ] || die "HP8D_ROOT is set, and a fake root is never used as root"
fi

case "$MODE" in
  --prepare) do_prepare ;;
  --opening) do_opening ;;
  --closing) do_closing ;;
esac
