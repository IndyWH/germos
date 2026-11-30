#!/usr/bin/env bash
#
# Stage 8 ring 8c acceptance tests - the gate for the witness.
#
# Implements acceptance tests 1 to 4 of stage8/spec-8c.md as stage8/plan-8c.md
# fixes them, with its amendments. Test 5 is the one real witness run (plan
# item 16), after the day's policy check; it is not part of this gate.
#
# These tests are written BEFORE broker/witness.py and are frozen at the
# ring's freeze (plan item 11) - a PreToolUse hook then blocks the builder
# from editing this file during implementation and fixes. If a test here is
# genuinely wrong, that is a spec question for the owner, not an edit.
#
# broker/witness.py, broker/molt.py, broker/claude_backend.py and
# stage8/hp-day.py are deliberately NOT frozen. This file,
# stage8/checkwitness.py and stage8/WITNESS.md hold the criteria.
#
# Mock and stub only: the regrow is `python3 stage8/checkwitness.py --stub`,
# which spends nothing. This gate never spends a token and never needs the
# internet. It refuses to run at all while anything is listening on 9999,
# 9998 or 9997, and it runs alone. Test 4 starts stage8/hp-day.py only with
# --twin, on a unix socket under stage8/out/ that the checker serves itself
# with a replay of the HP's chart; never a serial port, never 9995.
#
# The real stage8/witness-record.md and stage8/seed-record.md must be byte
# for byte unchanged by any run of it. A passing test removes its workspaces
# under stage8/out/gate8c/; a failing one keeps them for diagnosis.
#
# Every run appends its whole output to stage8/out/gate-8c.log under a dated
# header, with "8c test <n>: PASS|FAIL" lines and a last "8c gate: PASS|FAIL".
#
# Usage:  ./stage8/test-8c.sh [1 2 3 4]    (from anywhere; no argument: all)
# Exit 0 only if every test asked for passed.

set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$REPO/stage8/out"
LOG="$OUT/gate-8c.log"
CHECK="$REPO/stage8/checkwitness.py"

mkdir -p "$OUT"
REV="$(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo none)"
if [ "$REV" != none ] && ! git --no-optional-locks -C "$REPO" diff --quiet HEAD 2>/dev/null; then
  REV="$REV+uncommitted"
fi
{
  echo
  echo "=== ring 8c gate $(date -Is) commit $REV ==="
} >> "$LOG"
exec > >(tee -a "$LOG") 2>&1

export GATE_8C=1
fails=0
want="${*:-1 2 3 4}"
ran=""

echo "Stage 8 ring 8c acceptance tests"
echo "repo: $REPO"
echo "log:  $LOG"
if [ -n "${WITNESS_8C_DRAFT:-}" ]; then
  echo "draft: WITNESS_8C_DRAFT=$WITNESS_8C_DRAFT"
fi
echo

if ! python3 "$CHECK" --ports; then
  echo "8c gate: FAIL"
  exit 1
fi
records_before="$(python3 "$CHECK" --records)"

one() {
  # one <n> <title> <checker mode>
  ran="$ran $1"
  echo "Test $1 - $2"
  t0=$(date +%s)
  if python3 "$CHECK" "$3"; then
    echo "8c test $1: PASS ($(( $(date +%s) - t0 )) s)"
  else
    echo "8c test $1: FAIL ($(( $(date +%s) - t0 )) s)"
    fails=$((fails + 1))
  fi
  echo
}

for n in $want; do
  case "$n" in
    1) one 1 "Documents and refusals: WITNESS.md read cold, the record, ten refusals named with nothing made and no stub called, the budget mid-rehearsal" --document ;;
    2) one 2 "Agree: the real part at the fixed held-out seed, the regrow (fast, flat) through the stub's json, its first answer not assembling; the stub's text form through ring 8b's grow" --agree ;;
    3) one 3 "The planted divergences: (a) a map swap, (b) a planted median, (c) jmp \$ at init, (d) a late drop, (e) slow through the stub, (f) a late drop as the regrow, (g) a seed line with a wrong hash, (h) a body byte flipped, the header not rehashed" --planted ;;
    4)
      ran="$ran $n"
      echo "Test 4 - The take gate, the cage and the regressions: hp-day.py --twin on a replay of the HP's chart (an empty record, a diverge at boot 4, agree), started only by the start rule; the new frozen paths and the payload table; then ring 8b's whole gate (8t, 8a, 7d, 7c, 7b and 7a inside it)"
      t0=$(date +%s)
      t4=0
      python3 "$CHECK" --take || t4=1
      python3 "$CHECK" --cage || t4=1
      if [ "$t4" -eq 0 ]; then
        echo "    --- ./stage8/test-8b.sh ---"
        "$REPO/stage8/test-8b.sh" || t4=1
      else
        echo "    ring 8b's gate is not run: the take gate or the cage failed"
      fi
      if [ "$t4" -eq 0 ]; then
        echo "8c test 4: PASS ($(( $(date +%s) - t0 )) s)"
      else
        echo "8c test 4: FAIL ($(( $(date +%s) - t0 )) s)"
        fails=$((fails + 1))
      fi
      echo
      ;;
    *)
      ran="$ran $n"
      echo "8c test $n: FAIL (no such test)"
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

if [ "$fails" -eq 0 ]; then
  echo "8c gate: PASS (tests$ran)"
  exit 0
fi
echo "8c gate: FAIL ($fails of tests$ran)"
exit 1
