#!/usr/bin/env bash
#
# Stage 8 ring 8d acceptance tests - the gate for the disk.
#
# Implements acceptance tests 1 to 4 of stage8/spec-8d.md as stage8/plan-8d.md
# fixes them, with the owner's word of 10 December 2026 and amendments B1 to
# B7 at its top. Test 5 is the owner's, on the HP, in two sittings; it is not
# part of this gate.
#
# These tests are written BEFORE the code they judge and are frozen at the
# ring's freeze (plan item 16) - a PreToolUse hook then blocks the builder from
# editing this file, stage8/checkmolt8d.py, stage8/checkhp8d.py and
# stage8/parts8d.py. If a test here is genuinely wrong, that is a spec question
# for the owner, not an edit.
#
# Test 1 is red until items 19 (molt.py), 21 (hp-day.py's --sitting), 22
# (copy8d.py and hp-copy.sh) and 23 (hp-flash8d.sh), and until the freeze
# appends the two document sections. Test 2 (item 12) is red until item 19
# (molt.py --grow disk, the disk brief, --max-calls, --collect for the disk
# slot) and the freeze's PARTS.md section. Test 3 (item 13) is red until items
# 17 and 18 (the loader's opening: the disk slot, the gate, the turns, W7 (c)'s
# refusals), 21 (hp-day.py --slot disk) and 24 (dup8d.py), and the freeze's
# PARTS.md section. Test 4 (item 14) is red until item 20 (broker/witness.py
# disk) and the freeze (item 16: the cage), and its pair until the gate's two
# commands run on one clean commit; it then runs ring 8c's whole gate, which
# needs W4's opening of stage8/checkwitness.py.
#
# Mock, stub and fake roots only: this gate never spends a token and never
# needs the internet. Every molt.py run has a fake `claude` first on PATH and a
# scratch HOME. The HP-day tools run only through stage8/checkhp8d.py, on fake
# /sys, /dev and /proc roots under stage8/out/hp8d/, with every tool that
# touches a disk, a mount or the power a fake; no real system tool is ever run,
# and it refuses to run as root. It refuses to run at all while anything is
# listening on 9999, 9998 or 9997, and it runs alone. It never touches the
# serial port or 9995; hp-day.py is only ever started with --twin.
#
# The gate is two commands on one commit with nothing run between them (plan,
# "The acceptance tests"): ./stage8/test-8d.sh 1 2 3, then ./stage8/test-8d.sh 4.
# A run of tests 1, 2 and 3 alone records its HEAD, the tree's state, its
# verdict and its log header in stage8/out/gate-8d-first.json; test 4 checks
# that record first (stage8/checkmolt8d.py --pair).
#
# The real stage8/seed-record.md and stage8/witness-record.md, and the
# germline's listing, must be byte for byte unchanged by any run of it. A
# passing test removes its workspaces under stage8/out/; a failing one keeps
# them for diagnosis.
#
# DISK_8D_DRAFT (plan item 15) names a draft folder under
# stage8/out/probe8d/draft/; the checkers then read its copies of the files
# the gate judges, and say so. A draft run's pair record names the draft, and
# test 4's pair refuses it (ruling C, 11 December 2026).
#
# Every run appends its whole output to stage8/out/gate-8d.log under a dated
# header, with "8d test <n>: PASS|FAIL" lines and a last "8d gate: PASS|FAIL",
# which ends " on a draft" when DISK_8D_DRAFT is set.
#
# Usage:  ./stage8/test-8d.sh [1 2 3 4]    (from anywhere; no argument: all)
# Exit 0 only if every test asked for passed.

set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$REPO/stage8/out"
LOG="$OUT/gate-8d.log"
CHECK="$REPO/stage8/checkmolt8d.py"
CHECKHP="$REPO/stage8/checkhp8d.py"

mkdir -p "$OUT"
REV="$(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo none)"
if [ "$REV" != none ] && ! git --no-optional-locks -C "$REPO" diff --quiet HEAD 2>/dev/null; then
  REV="$REV+uncommitted"
fi
HEADER="=== ring 8d gate $(date -Is) commit $REV ==="
{
  echo
  echo "$HEADER"
} >> "$LOG"
exec > >(tee -a "$LOG") 2>&1

export GATE_8D=1
export GATE_8D_HEADER="$HEADER"
fails=0
want="${*:-1 2 3 4}"
ran=""

echo "Stage 8 ring 8d acceptance tests"
echo "repo: $REPO"
echo "log:  $LOG"
if [ -n "${DISK_8D_DRAFT:-}" ]; then
  echo "draft: DISK_8D_DRAFT=$DISK_8D_DRAFT"
fi
echo

if ! python3 "$CHECK" --ports; then
  echo "8d gate: FAIL"
  exit 1
fi
records_before="$(python3 "$CHECK" --records)"

built=""
build_once() {
  # Tests 2 and 3 boot the seed's stick: build it once, as ring 8b's gate does.
  if [ -z "$built" ]; then
    built=yes
    echo "Build: ./stage8/mkimage.sh, then python3 stage8/mkstick.py"
    "$REPO/stage8/mkimage.sh" 2>&1 | sed 's/^/    /'
    [ "${PIPESTATUS[0]}" -eq 0 ] || built=no
    python3 "$REPO/stage8/mkstick.py" 2>&1 | sed 's/^/    /'
    [ "${PIPESTATUS[0]}" -eq 0 ] || built=no
    [ "$built" = yes ] || echo "    the build failed"
  fi
  [ "$built" = yes ]
}

for n in $want; do
  case "$n" in
    1)
      ran="$ran $n"
      echo "Test 1 - Documents and refusals: PARTS.md's and WITNESS.md's ring 8d sections read cold, their worked examples reproduced; plans/parts/disk.md parsed cold, its loads hashed, its Identity line the placeholder or the HP's; the disk fixtures through the door by their slot; parts8d.py reads disk notes and parts.py still reads i8042's; molt.py's refusals; then copy8d.py, hp-copy.sh (--prepare, --opening, --closing) and hp-flash8d.sh on fake roots, and hp-day.py's --sitting"
      t0=$(date +%s)
      t1=0
      echo "    --- checkmolt8d.py --document ---"
      python3 "$CHECK" --document || t1=1
      echo "    --- checkhp8d.py ---"
      python3 "$CHECKHP" || t1=1
      if [ "$t1" -eq 0 ]; then
        echo "8d test 1: PASS ($(( $(date +%s) - t0 )) s)"
      else
        echo "8d test 1: FAIL ($(( $(date +%s) - t0 )) s)"
        fails=$((fails + 1))
      fi
      echo
      ;;
    2)
      ran="$ran $n"
      echo "Test 2 - The pipeline, mocked, on ports 0 and 1: molt.py --grow disk with the canned fixtures on the twin's identity; fast beats on the twin's size (port 1) and the HP's (port 0), is rehearsed with dd052b56e8cee593 live on both ports and stored; slow gets the generic stays; wrong fails the differential; stray fails on the final images; hang fails the rehearsal; liar is refused at the door; two candidates and --max-calls; the disk brief; --collect for the disk slot"
      t0=$(date +%s)
      if build_once && python3 "$CHECK" --pipeline; then
        echo "8d test 2: PASS ($(( $(date +%s) - t0 )) s)"
      else
        echo "8d test 2: FAIL ($(( $(date +%s) - t0 )) s)"
        fails=$((fails + 1))
      fi
      echo
      ;;
    3)
      ran="$ran $n"
      echo "Test 3 - Shadow to live in the twin, with dd052b56e8cee593 live, under W7 (c): (a) disk-good through both sittings of hp-day.py --slot disk --twin; (b) shadowwrite, offbyone, zapnb and jam caught, repaired and demoted, and hangsweep's silence stop within L + 1 s (B1) and recovery; (c) zapnote and farwrite on the unrepairable path, and every hp-day.py stop's words; (d) fault, keyfault, homefault and zaphang by W7 (c), the TCO's halt read through the monitor (B2), data behind each zeroed header (B4); (e) misread; (f) continuity and the boot path; (g) dup8d.py"
      t0=$(date +%s)
      if build_once && python3 "$CHECK" --twin; then
        echo "8d test 3: PASS ($(( $(date +%s) - t0 )) s)"
      else
        echo "8d test 3: FAIL ($(( $(date +%s) - t0 )) s)"
        fails=$((fails + 1))
      fi
      echo
      ;;
    4)
      earlier="$ran"
      ran="$ran $n"
      echo "Test 4 - The witness, the bodyguard and the regressions: the pair (the gate's first command, ./stage8/test-8d.sh 1 2 3, passed on this commit, the tree clean, nothing run between); broker/witness.py disk refuses while disk.md's Identity is the placeholder, agrees on a canned disk part (disk-fast) with the regrow through the stub (W5), and catches three planted parts (the door, events at the final image, held-out); the new frozen paths and the payload table; then ring 8c's whole gate (8b, 8t, 8a, 7d, 7c, 7b and 7a inside it)"
      t0=$(date +%s)
      t4=0
      python3 "$CHECK" --pair "$earlier" "$fails" || t4=1
      if build_once; then
        python3 "$CHECK" --witness || t4=1
      else
        t4=1
      fi
      python3 "$CHECK" --cage || t4=1
      if [ "$t4" -eq 0 ]; then
        echo "    --- ./stage8/test-8c.sh ---"
        NASM_PRIVATE="$OUT/toolchain/nasm-3.02/bin"
        if [ -x "$NASM_PRIVATE/nasm" ]; then
          echo "    (the private NASM 3.02 first on PATH: $NASM_PRIVATE)"
          PATH="$NASM_PRIVATE:$PATH" "$REPO/stage8/test-8c.sh" || t4=1
        else
          "$REPO/stage8/test-8c.sh" || t4=1
        fi
      else
        echo "    ring 8c's gate is not run: the pair, the witness or the cage failed"
      fi
      if [ "$t4" -eq 0 ]; then
        echo "8d test 4: PASS ($(( $(date +%s) - t0 )) s)"
      else
        echo "8d test 4: FAIL ($(( $(date +%s) - t0 )) s)"
        fails=$((fails + 1))
      fi
      echo
      ;;
    *)
      ran="$ran $n"
      echo "8d test $n: FAIL (no such test)"
      echo
      fails=$((fails + 1))
      ;;
  esac
done

records_after="$(python3 "$CHECK" --records)"
if [ "$records_before" != "$records_after" ]; then
  echo "  the real records changed during this run:"
  echo "$records_before" | sed 's/^/    before /'
  echo "$records_after" | sed 's/^/    after  /'
  fails=$((fails + 1))
fi
python3 "$CHECK" --pair-record "$ran" "$fails"

# A draft never stands in for the closing gate (the orchestrator's ruling C,
# 11 December 2026): a run with DISK_8D_DRAFT set says so on its last line.
ondraft=""
if [ -n "${DISK_8D_DRAFT:-}" ]; then
  ondraft=" on a draft"
fi
if [ "$fails" -eq 0 ]; then
  echo "8d gate: PASS (tests$ran)$ondraft"
  exit 0
fi
echo "8d gate: FAIL ($fails of tests$ran)$ondraft"
exit 1
