#!/usr/bin/env bash
#
# Stage 9 ring 9b's gate (stage9/plan-9b.md, sections 5 and 6), with its criterion stage9/HANDS.md.
#
# Part "hands" (plan item 2): stage9/checkhands.py, offline and in the twin, after
#   - python3 stage9/hands.py: the reference's self-test against HANDS.md's worked examples;
#   - the two fixtures reassembled under stage9/out/ and compared with the committed binaries byte for
#     byte: stage9/fixtures/standin9b.bin (the handoff stand-in until the chooser, item 6) and
#     stage9/fixtures/tworows.bin (ruling 37 (b)'s app).
# Part "seed" (plan item 5): stage9/checkseed.py, once it exists; red until then.
#
# The seed under test is built by ./stage8/mkimage.sh into stage8/out/BOOTX64.EFI, unless --efi names a
# file (seed 4's is stage8/out/release-8d/BOOTX64.EFI), which is then used as it is and nothing is built.
# --seed 5 (the default) or 6 says which seed the criterion expects; seed 6's cases run only with
# --seed 6. Every other option goes to the part's checker as it is.
#
# Written before the code it judges, and frozen with HANDS.md, hands.py, checkhands.py and the fixtures
# through the orchestrator (ORCHESTRATION.md, "Freezing a ring's tests"). If a case here is wrong, that is a
# question for the orchestrator, not an edit.
#
# No port is opened: serial and the stand-in broker are unix sockets under stage9/out/, so ring 9b's
# checkers run beside each other and beside checkboot.py, never beside ring 8d's chain. No model is
# called; nothing touches the serial port, 9995, the HP or any disk but image files under stage9/out/.
#
# Every run appends its whole output to stage9/out/gate-9b.log under a dated header naming HEAD and the
# tree's state, with a "9b part <name>: PASS|FAIL" line for each part and a last "9b gate: PASS|FAIL".
#
# Usage:  ./stage9/test-9b.sh [hands] [seed] [--seed 5|6] [--efi FILE] [checker options]
#         (from anywhere; no part named: both)
# Exit 0 only if every part asked for passed.

set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$REPO/stage9/out"
LOG="$OUT/gate-9b.log"
mkdir -p "$OUT"

parts=()
pass_on=()
efi=""
while [ $# -gt 0 ]; do
  case "$1" in
    hands|seed) parts+=("$1"); shift ;;
    --efi) efi="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; pass_on+=("--efi" "$efi"); shift 2 ;;
    *) pass_on+=("$1"); shift ;;
  esac
done
[ ${#parts[@]} -eq 0 ] && parts=(hands seed)

run() {
  local verdict=0
  echo "=== ring 9b gate, $(date -u +%Y-%m-%dT%H:%M:%SZ), HEAD $(git -C "$REPO" rev-parse --short HEAD)," \
       "tree $( [ -z "$(git -C "$REPO" status --porcelain)" ] && echo clean || echo changed), parts ${parts[*]}" \
       "${pass_on[*]:-}"
  if [ -z "$efi" ]; then
    echo "--- the seed: ./stage8/mkimage.sh"
    if ! "$REPO/stage8/mkimage.sh" > "$OUT/gate-9b-mkimage.txt" 2>&1; then
      tail -5 "$OUT/gate-9b-mkimage.txt"
      echo "9b gate: FAIL (the seed did not build)"
      return 1
    fi
  fi
  for part in "${parts[@]}"; do
    local ok=1
    case "$part" in
      hands)
        echo "--- hands.py's self-test"
        python3 "$REPO/stage9/hands.py" || ok=0
        echo "--- the fixtures reassembled"
        for f in standin9b tworows; do
          rm -f "$OUT/$f.check.bin"
          if nasm -f bin "$REPO/stage9/fixtures/$f.asm" -o "$OUT/$f.check.bin" &&
             cmp -s "$OUT/$f.check.bin" "$REPO/stage9/fixtures/$f.bin"; then
            echo "stage9/fixtures/$f.asm reassembles to stage9/fixtures/$f.bin byte for byte"
          else
            echo "stage9/fixtures/$f.asm does NOT reassemble to stage9/fixtures/$f.bin"
            ok=0
          fi
        done
        echo "--- stage9/checkhands.py"
        python3 "$REPO/stage9/checkhands.py" all "${pass_on[@]}" || ok=0
        ;;
      seed)
        if [ -f "$REPO/stage9/checkseed.py" ]; then
          echo "--- stage9/checkseed.py"
          python3 "$REPO/stage9/checkseed.py" all "${pass_on[@]}" || ok=0
        else
          echo "stage9/checkseed.py does not exist yet (plan item 5)"
          ok=0
        fi
        ;;
    esac
    if [ $ok -eq 1 ]; then echo "9b part $part: PASS"; else echo "9b part $part: FAIL"; verdict=1; fi
  done
  if [ $verdict -eq 0 ]; then echo "9b gate: PASS"; else echo "9b gate: FAIL"; fi
  return $verdict
}

set -o pipefail
run 2>&1 | tee -a "$LOG"
exit "${PIPESTATUS[0]}"
