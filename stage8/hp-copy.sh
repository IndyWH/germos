#!/bin/bash
# stage8/hp-copy.sh - ring 8d: the copy stick's preparation (W6), the opening copy of the HP's
# GermOS area, and the closing check (stage8/plan-8d.md, "The HP-day tools and their walls"; the
# contract is stage8/checkhp8d.py's docstring, frozen at item 16).
#
# Run by the owner's hand on the HP's live Ubuntu session, from the folder fetched from mlrig,
# beside copy8d.py and SHA256SUMS:
#
#   sudo bash hp-copy.sh --prepare
#   sudo bash hp-copy.sh --opening /media/ubuntu/GMCOPY8D
#   sudo bash hp-copy.sh --closing /media/ubuntu/GMCOPY8D/opening-8d-<date>.gmc
#
# The walls, in every mode, before anything else is opened:
#   - the HP's disk is the one disk that is non-removable, on an ata<k> port under the AHCI
#     function, with a logical block of 512 bytes and 488,397,168 sectors, and not the live USB;
#     none or more than one: refuse. No disk is ever named by the caller.
#   - the live USB is known from what is mounted at /cdrom (and the other live mount points),
#     traced through partitions, loop files and device-mapper to its disk; nothing traceable at
#     /cdrom: refuse.
#   - blockdev --setro on that disk and on each of its partitions, read back from blockdev and
#     from sysfs; where it does not hold: refuse.
#   - the list of disks and partitions is taken then; before every later step it must be the
#     same, and the read-only flags must still hold, or the script stops.
# The script stops at the first failed command, in a pipe too (set -Eeuo pipefail, an ERR trap,
# and an explicit check on every step), and every stop says what was and was not done, and what
# to do next. It never writes the HP's disk: --opening and --closing write only one regular file
# on the GMCOPY8D stick; --prepare formats only the one stick, after one key. No force option is
# used anywhere. No serial number is printed or written: the stick's is shown by its last four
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
MEDIA="$ROOT/media/"
HP_N=488397168
HEAD=67584
TAIL=33
LABEL=GMCOPY8D
NEED=$(( (1 + HEAD + TAIL) * 512 + 16 * 1048576 ))   # one container and 16 MiB to spare
MIN_STICK=$(( 256 * 1048576 ))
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
COMPARED=""
FORMATTING=no

# ------------------------------------------------------------ stopping ----

say() { printf '%s\n' "$*"; }

next_words() {
  case "$MODE" in
    --prepare)
      if [ "$FORMATTING" = yes ]; then
        say "Next: the stick may be half-formatted. Do not use it for the copy. Unplug it, and tell the orchestrator these lines."
      else
        say "Next: nothing needs undoing. If the reason above is about the sticks, unplug every USB stick but the live USB and the one to prepare, and run the same command again. Otherwise stop, and tell the orchestrator these lines. Never format a stick by typing a command."
      fi ;;
    --opening)
      say "Next: stop here, as the day's plan says for any stop. Do not flash the GermOS stick and do not boot GermOS. Leave the HP on the live USB, and tell the orchestrator these lines." ;;
    --closing)
      say "Next: stop here. Leave the HP on the live USB, and tell the orchestrator these lines." ;;
    *)
      say "Next: run it as one of:  sudo bash hp-copy.sh --prepare  |  --opening <the stick's folder>  |  --closing <the opening copy>" ;;
  esac
}

closing_last_line() {
  if [ "$COMPARED" = pass ]; then
    say "The closing check PASSED (the compare above): only a later step failed. Eject the stick in the file manager before you unplug it."
  else
    say "The closing check did NOT pass: do not boot GermOS on the HP again, do not write anything to its disk, and do not delete or change either copy on the stick."
  fi
}

die() {
  local why="$1" i
  trap - ERR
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
  case "$HP_RO" in
    yes) say "The HP's disk was not written. It and its partitions stay read-only until the HP restarts." ;;
    setting) say "The HP's disk was not written. The script stopped while setting it read-only; restarting the HP clears any flag it set." ;;
    *) say "The HP's disk was not opened by this script." ;;
  esac
  if [ -n "$CREATED" ] && { [ -e "$CREATED" ] || [ -e "$CREATED.part" ]; }; then
    say "The file ${CREATED##*/} (or ${CREATED##*/}.part) on the stick is NOT a good copy: do not use it."
  fi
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

list_devices() {   # DEVLIST: every disk and partition the kernel shows
  local d
  DEVLIST=""
  for d in "$SYS/class/block"/*; do DEVLIST="$DEVLIST ${d##*/}"; done
}

blk_tag() {   # $1 a device's name, $2 LABEL or TYPE -> TAG, read from the device itself, or empty
  local rc
  if TAG="$(blkid -p -o value -s "$2" "$DEV/$1")"; then
    :
  else
    rc=$?
    [ "$rc" -eq 2 ] || die "blkid could not read $1 (exit $rc)"
    TAG=""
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

walls() {
  local p got
  find_live
  find_hp
  parts_of "$HP"
  HP_FAMILY=("$HP" "${PARTS[@]}")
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

recheck() {   # before every later step: no disk or partition has come or gone; the flags hold
  local p
  list_devices
  if [ "$DEVLIST" != "$DEVS_AT_WALLS" ]; then
    die "a disk or partition appeared or vanished after the read-only flags were set (then:$DEVS_AT_WALLS; now:$DEVLIST), so nothing more is done"
  fi
  for p in "${HP_FAMILY[@]}"; do
    attr "$SYS/class/block/$p/ro"
    [ "$ATTR" = 1 ] || die "the HP's $p is no longer read-only"
  done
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

stick_candidates() {   # CANDS: removable USB disks with a medium, neither the live USB nor the HP's
  local d n
  CANDS=()
  for d in "$SYS/block"/*; do
    n="${d##*/}"
    attr "$d/removable"; [ "$ATTR" = 1 ] || continue
    is_usb "$n" || continue
    case "$n" in sr[0-9]*) continue ;; esac
    attr "$d/size"
    if [ -z "$ATTR" ] || [ "$ATTR" = 0 ]; then continue; fi
    if in_live "$n"; then continue; fi
    if [ "$n" = "$HP" ]; then continue; fi
    CANDS+=("$n")
  done
}

stick_identity() {   # $1 a stick -> ID_* (its full serial is kept here, never printed)
  local v
  attr "$SYS/block/$1/size"; ID_SIZE="$ATTR"
  attr "$SYS/block/$1/dev"; ID_DEV="$ATTR"
  ID_PATH="$(readlink -f -- "$SYS/block/$1")"
  if v="$(lsblk -d -n -o MODEL "$DEV/$1")"; then :; else v=""; fi
  v="${v#"${v%%[![:space:]]*}"}"; ID_MODEL="${v%"${v##*[![:space:]]}"}"
  if v="$(lsblk -d -n -o SERIAL "$DEV/$1")"; then :; else v=""; fi
  v="${v#"${v%%[![:space:]]*}"}"; ID_SERIAL="${v%"${v##*[![:space:]]}"}"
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
      "$MEDIA"*) ;;
      *) die "the stick $1 has $SRCN mounted at ${MNT_DIR[i]}, not in the media folder: it may be in use by the live system" ;;
    esac
  done
}

choose_stick() {   # S, S_PARTS, T: the one stick to prepare, checked, and the device to format
  local p
  stick_candidates
  if [ "${#CANDS[@]}" -eq 0 ]; then
    die "there is no USB stick besides the live USB. Plug in the stick to prepare"
  fi
  if [ "${#CANDS[@]}" -ne 1 ]; then
    die "there are ${#CANDS[@]} USB sticks besides the live USB (${CANDS[*]}); it must be exactly one, so none is chosen"
  fi
  S="${CANDS[0]}"
  parts_of "$S"
  S_PARTS=("${PARTS[@]}")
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
  if [ "$ID_SIZE" -lt $((MIN_STICK / 512)) ]; then
    die "the stick $S is smaller than 256 MiB"
  fi
  T="$S"
  if [ "${#S_PARTS[@]}" -eq 1 ]; then T="${S_PARTS[0]}"; fi
}

show_stick() {
  local bytes tail4
  bytes=$((ID_SIZE * 512))
  tail4="${ID_SERIAL: -4}"
  if [ "${#ID_SERIAL}" -lt 4 ]; then tail4=""; fi
  say ""
  say "The stick to prepare. Everything on it will be ERASED:"
  say "  size:    $((bytes / 1000000000)).$(( (bytes % 1000000000) / 100000000 )) GB ($bytes bytes)"
  say "  model:   ${ID_MODEL:-(not reported)}"
  if [ -n "$tail4" ]; then say "  serial:  ends in $tail4"; else say "  serial:  (not reported)"; fi
  say "  device:  $S (removable, USB); it will be formatted on $T"
  say "If this is not the stick you plugged in for the copy, type anything but y."
  say "Type y and press Enter to erase it and format it as FAT32 labelled $LABEL:"
}

identity_kept() {   # CHOSEN_*: the stick as shown before the key
  CHOSEN_S="$S"; CHOSEN_T="$T"; CHOSEN_SIZE="$ID_SIZE"; CHOSEN_DEV="$ID_DEV"; CHOSEN_PATH="$ID_PATH"
  CHOSEN_MODEL="$ID_MODEL"; CHOSEN_SERIAL="$ID_SERIAL"
}

identity_same() {   # the stick now is the one shown before the key, or stop
  if [ "$S" != "$CHOSEN_S" ] || [ "$T" != "$CHOSEN_T" ] || [ "$ID_SIZE" != "$CHOSEN_SIZE" ] \
      || [ "$ID_DEV" != "$CHOSEN_DEV" ] || [ "$ID_PATH" != "$CHOSEN_PATH" ] || [ "$ID_MODEL" != "$CHOSEN_MODEL" ] \
      || [ "$ID_SERIAL" != "$CHOSEN_SERIAL" ]; then
    die "the stick is not the same as the one shown before your key (its name, size, model, serial or place changed), so it is not formatted"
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

copy_stick_at() {   # $1 a mount's index: it is the GMCOPY8D stick -> MP, PART, DISK
  local i="$1"
  src_name "${MNT_SRC[i]}"
  [ -n "$SRCN" ] || die "${MNT_DIR[i]} is not mounted from a disk"
  PART="$SRCN"
  parent_of "$PART"
  DISK="$PARENT"
  [ "$DISK" != "$HP" ] || die "${MNT_DIR[i]} is on the HP's disk"
  if in_live "$DISK"; then die "${MNT_DIR[i]} is on the live USB"; fi
  attr "$SYS/block/$DISK/removable"
  [ "$ATTR" = 1 ] || die "${MNT_DIR[i]} is on a disk that is not removable"
  is_usb "$DISK" || die "${MNT_DIR[i]} is not on a USB stick"
  case "${MNT_FS[i]}" in vfat | exfat) ;; *) die "${MNT_DIR[i]} is not FAT32 or exFAT (${MNT_FS[i]})" ;; esac
  case ",${MNT_OPT[i]}," in *,rw,*) ;; *) die "${MNT_DIR[i]} is not mounted for writing" ;; esac
  case "${MNT_DIR[i]}/" in "$MEDIA"*) ;; *) die "${MNT_DIR[i]} is not in the media folder where the live session puts sticks" ;; esac
  blk_tag "$PART" LABEL
  [ "$TAG" = "$LABEL" ] || die "${MNT_DIR[i]} is not on a disk labelled $LABEL"
  MP="${MNT_DIR[i]}"
}

room_for_one() {   # $1 a folder on the stick: room for one container
  local fs a b
  fs="$(stat -f -c '%a %S' -- "$1")" || die "the free space on the stick cannot be read"
  a="${fs%% *}"; b="${fs##* }"
  case "$a$b" in *[!0-9]*| "") die "the free space on the stick cannot be read" ;; esac
  [ $((a * b)) -ge "$NEED" ] || die "the stick has $((a * b)) bytes free; the copy needs $NEED"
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

read_area() {   # the HP's GermOS area to standard output: LBA 0 to 67,583, then the last 33
  dd if="$DEV/$HP" bs=1M count=33 iflag=direct status=none \
    && dd if="$DEV/$HP" bs=512 skip=$((HP_N - TAIL)) count=$TAIL iflag=direct status=none
}

make_copy() {   # $1 the new file: copied, read a second time, written out, read back past the cache
  local out="$1" o line data="" file="" again rb
  recheck
  CREATED="$out"
  if o="$(read_area | python3 -I "$HERE/copy8d.py" --pack "$HP_N" "$out")"; then :; else
    die "the copy failed while the HP's disk was read or the file was written (see the lines above)"
  fi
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
  if again="$(read_area | sha256sum)"; then :; else die "the HP's disk could not be read a second time"; fi
  [ "${again%% *}" = "$data" ] || die "the HP's disk gave different bytes when read a second time, so the copy cannot be trusted"
  STEP=$((STEP + 1))
  sync || die "sync failed"
  if rb="$(dd if="$out" bs=1M iflag=direct status=none | sha256sum)"; then :; else
    die "the copy could not be read back past the cache"
  fi
  if [ "${rb%% *}" != "$file" ]; then
    if mv -- "$out" "$out.bad"; then
      FACTS+=("The file ${out##*/} was renamed ${out##*/}.bad: it is NOT a good copy.")
    fi
    die "the copy read back past the cache does not match what was written: the stick may be failing"
  fi
  python3 -I "$HERE/copy8d.py" --check "$out" || die "the copy on the stick is not whole"
  CREATED=""
  FACTS+=("The copy ${out##*/} on the stick was written and read back past the cache correctly (file SHA-256 $file).")
  STEP=$((STEP + 1))
  say "Copied and read back: ${out##*/}"
  say "  its data's SHA-256: $data"
  say "  the file's SHA-256: $file"
}

finish_stick() {   # write everything out, unmount the stick and power it off
  recheck
  sync || die "sync failed"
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
         "format it as FAT32 labelled $LABEL"
         "power the stick off")
  local ans
  check_files; STEP=1
  walls; STEP=2
  choose_stick
  identity_kept
  show_stick; STEP=3
  if IFS= read -r ans; then :; else ans=""; fi
  [ "$ans" = y ] || die "you did not type y, so nothing was written"
  STEP=4
  same_stick_again; STEP=5
  recheck
  unmount_stick "$S"; STEP=6
  recheck
  stick_identity "$S"
  identity_same
  FORMATTING=yes
  mkfs.vfat -F 32 -n "$LABEL" "$DEV/$T" || die "formatting the stick failed"
  sync || die "sync failed"
  blk_tag "$T" LABEL
  [ "$TAG" = "$LABEL" ] || die "the stick does not show the label $LABEL after the format"
  STEP=7
  recheck
  udisksctl power-off -b "$DEV/$S" || die "the stick could not be powered off"
  STEP=8
  say ""
  say "The stick is ready: FAT32, labelled $LABEL, and powered off. Nothing else was written."
  say "Next: unplug it, plug it back in, and wait until it shows as $LABEL. Then run, with its folder:"
  say "  sudo bash hp-copy.sh --opening /media/ubuntu/$LABEL"
}

do_opening() {
  STEPS=("check copy8d.py and this script against SHA256SUMS"
         "find the HP's disk, and set it and each of its partitions read-only"
         "check that the folder given is the $LABEL copy stick, with room for one copy"
         "copy the HP's GermOS area (sectors 0 to 67,583 and the last 33) into a new file on the stick"
         "read the HP's disk a second time and compare"
         "write the file out to the stick and read it back past the cache"
         "unmount the stick and power it off")
  local want i hits=0 at=-1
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
  room_for_one "$MP"
  new_name "$MP" opening-8d
  STEP=3
  make_copy "$OUT"
  finish_stick
  say ""
  say "The opening copy is done: ${OUT##*/} on the $LABEL stick, read back past the cache. The stick is powered off: unplug it now."
}

do_closing() {
  STEPS=("check copy8d.py and this script against SHA256SUMS"
         "find the HP's disk, and set it and each of its partitions read-only"
         "check the opening copy, and that it is on the $LABEL copy stick, with room for one more copy"
         "copy the HP's GermOS area into a new closing copy beside it"
         "read the HP's disk a second time and compare"
         "write the file out to the stick and read it back past the cache"
         "compare the closing copy with the opening copy"
         "unmount the stick and power it off")
  local open dir before after crc
  check_files; STEP=1
  walls; STEP=2
  [ -f "$ARG" ] && [ ! -L "$ARG" ] || die "$ARG is not the opening copy's file"
  open="$(readlink -f -- "$ARG")" || die "$ARG cannot be found"
  before="$(sha256sum < "$open")" || die "the opening copy cannot be read"
  python3 -I "$HERE/copy8d.py" --check "$ARG" || die "the opening copy is refused: it is not whole, or its hash does not match its header"
  read_mounts
  mount_of_path "$open"
  [ "$MOF" -ge 0 ] || die "the opening copy is on no mounted disk"
  copy_stick_at "$MOF"
  dir="${open%/*}"
  room_for_one "$dir"
  new_name "$dir" closing-8d
  STEP=3
  make_copy "$OUT"
  if python3 -I "$HERE/copy8d.py" --compare "$ARG" "$OUT"; then crc=0; else crc=$?; fi
  after="$(sha256sum < "$open")" || die "the opening copy cannot be read after the compare"
  [ "$after" = "$before" ] || die "the opening copy changed during the check"
  if [ "$crc" -eq 0 ]; then COMPARED=pass; else COMPARED=fail; fi
  STEP=7
  finish_stick
  say ""
  say "The closing copy ${OUT##*/} is beside the opening copy; the stick is powered off: unplug it now."
  if [ "$crc" -eq 0 ]; then
    say "The closing check PASSED: every note and home entry from before the ring is unchanged, and so are the tables at both ends of the disk."
    exit 0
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
