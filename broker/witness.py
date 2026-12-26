"""broker/witness.py - ring 8c's witness (stage8/plan-8c.md, items 12 and 13; stage8/WITNESS.md).

Not executable; run as

    PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py i8042 --model claude-opus-5-5

It checks the live part with work that never touches it: seed 3 rebuilt from its commit in a
clean workspace, the brewed part through the clean bench and the clean twin, the part grown
again from the same frozen plan, and one verdict, by WITNESS.md's table and outcomes.

The seams (deviation 4), for the gate: --tree-tar, --brewed, --provenance, --chart,
--seed-record, --witness-record, --held-out-seed, --workdir, --log, --backend-cmd, --budget-s.
A run with no --tree-tar is a real run: it archives HEAD at the repo root and refuses a dirty
tracked tree.

The order (the plan's design, "One witness run, in order"):
 1. refusals, before anything is made; each `witness: no verdict <why>`, exit 3, nothing spawned
 2. the workspace: tree/ from the tar or from git archive HEAD (without history/), its out/
    folders, clean check 1 (no germline/, no part.bin)
 3. the seed: the record's last line, archived at the repo root into tree/seed/<n>/, built
    there by its own mkimage.sh; a mismatch gives `diverge seed` and the seed-form line
 4. the stick: the rebuilt EFI as tree/stage8/out/BOOTX64.EFI, packed by tree/'s mkstick.py
 5. the brewed part, in brewed/ (made before the door runs): the door, the frozen corpus, the
    held-out corpus, the measures from the frozen-corpus boot, the five-boot rehearsal on the
    clean stick; the first check that fails is the verdict
 6. clean check 2, then the regrow: tree/'s broker/molt.py --grow <slot> --output-format json
    --model <model>, with its germline, grow folder and stick all in tree/, at most the plan's
    candidates (2), each with up to 3 assembly rounds, 900 s a call, every round's tokens
    logged apart from the candidate's verdict; exit 1 is `the generic stays` only when the
    grow printed its own `verdict: the generic stays` line, and that is
    `unwitnessed <slot> no candidate beats in <n>` only when every candidate it asked for was
    really judged (by the model's answers, the size rule, the door, or the bench measured);
    any other exit 1, a grow that asked for none, or a candidate that ended for the backend's,
    the host's or the bench's reason, is `no verdict` with the reason, and nothing in the
    record (items 15b and 15c; Run.grow_unfinished)
 7. the lines: the regrown part, read from tree/germline/ and copied into regrown/, through
    the frozen corpus (step lines-frozen) and the held-out corpus (step lines-held-out); a
    differential on the held-out corpus is `unwitnessed <slot> regrow differs held-out <byte>`
    (the owner's word on finding 9); none on either is `agree <slot> <sha16>`
 8. the record: one line, or none for no verdict

Item 12 wrote steps 1 to 5, clean check 2 and the record; item 13 the regrow, the lines,
unwitnessed and the budget's reach into the grow. No step but the brewed part's rehearsal has
`rehearsal` in its name, and none but the grow has `grow`, so the regrown part's benches are
lines-frozen and lines-held-out (item 10's note).

The budget: 60 minutes a run, wall clock (--budget-s for the gate). Every step's timeout is
cut to the time left; the grow's is the time left itself, so a grow past the cap is killed
with its whole session and the run ends `witness: no verdict budget`.

How every step runs (ruling 4, A2, A7, A8):
- each subprocess starts in a session of its own, logged as `step <name> session <sid>` when it
  starts; a timeout, the budget, a failure or an interruption kills every process in that
  session (read from /proc/*/stat), and every process whose command line names the run's
  folder; then the ports 9997-9999 must be free within 10 s;
- steps run with GIT_CEILING_DIRECTORIES set to the run's folder, absolute, so a git call in
  tree/ finds no repository, and with PYTHONDONTWRITEBYTECODE=1, so tree/ holds no __pycache__;
- every git step runs at the repo root, through the repo's own stage8/parts.py helpers.

Nothing here writes any file outside the run's folder, --log and --witness-record. The repo's
stage8/parts.py and stage8/bench.py are imported read-only, with bytecode off, so nothing is
written beside them; WITNESS.md's block is executed into a dict of its own, never imported.

Ring 8d, the disk slot (stage8/plan-8d.md item 20; WITNESS.md's "Ring 8d: the disk"; the
contract above checkmolt8d.py's test 4 helpers):

    PATH=$PWD/stage8/out/toolchain/nasm-3.02/bin:$PATH python3 broker/witness.py disk --model claude-opus-5-5 --max-calls 2

- WITNESS.md's ring 8d block runs in a dict of its own (DD), beside the frozen block's (W). It
  gives the held-out load, its hashes and the positions; every verdict line and record line is
  still the frozen block's (verdict_line, part_line, what_for, measures_what).
- The refusals come first, before anything is made, as molt.py --grow disk's: a run is "real"
  by molt.py's own could_reach_claude; a real run refuses disk.md's placeholder whatever it is
  given, and names no other identity than disk.md's; a stub run takes the twin's identity
  alone (TWIN_DISK_IDENTITY). --max-calls defaults to disk.md's calls and is refused above its
  candidates (2) or below 1. No --chart: a disk part is witnessed before it is live anywhere.
  With no --brewed and --provenance, the brewed part is history/'s one *-molt-<hex>-part.bin
  for the key disk.md's identity builds (<hex> as the germline names its folder), beside its
  -provenance.json.
- The brewed part (brewed_checks_disk): the door (PARTS.md's ring 8d check_part), events (the
  disk bench, stage8/bench-disk.py, on disk.md's load), held-out (the same bench on the block's
  held-out load, both sizes), the measures from events' boots against the provenance's, twin
  first; then stage8/rehearse8d.py on the clean stick, without i8042 live (deviation 17).
- The regrow (regrow_disk): tree/'s molt.py --grow disk, json, with --max-calls, --identity
  exactly as given, the live i8042 part read from outside tree/ for its rehearsal, and its
  germline tree/germline. Exit 0 beats; exit 3 a refusal, no verdict; exit 1 (molt.py's `the
  generic stays`) and exit 2 (molt.py's own "no verdict": its door and bench judged none) are
  `unwitnessed disk no candidate beats in 2` only when molt.py printed its own ending lines and
  every one of the plan's candidates was judged or spent by the frozen documents' rules
  (grow_unfinished_disk's whitelist: disk.md's W5, a candidate that does not assemble on its
  call is spent), else no verdict. So an exit 2 is no verdict unless both candidates were
  spent before the door, both unassembled say (README, item 20).
- The budget: 90 minutes a run for the disk (plan item 28), 60 for i8042; --budget-s overrides
  both.

Item 20b (the review of item 20, 8b23897, and the orchestrator's ruling), the disk slot only:
- A1: the repo's own stage8/witness-record.md (its real path, links followed, or the same file)
  is refused, before anything is made, unless the run could reach the real backend and names
  none of --tree-tar, --seed-record, --backend-cmd or --held-out-seed. A real run with a
  scratch --witness-record is allowed.
- A2: a rehearsal, the brewed part's or a regrown candidate's, gives a verdict only with
  rehearse8d.py's own last line: PASS, or FAIL naming the first boot not ok (`start` if no boot
  ran). Neither line, a FAIL with every boot ok, or (the brewed step) an exit that does not
  match the line is no verdict (rehearsal_end_disk). molt.py's lines already carry what the
  regrow's reading needs; molt.py is unchanged.
- A3: every reason a disk run's verdict line carries is one line, cut at REASON_MAX (one_line).
- A4: a candidate the host refused for what its source holds is spent; one the host ended is
  not judged (SPENT_DISK_RE, a whitelist).
- A5: --model is compared with the provenance's model before anything is made
  (model_check_disk); a nasm that failed with no message spends nothing.

Item 20c (the review of item 20b, 86edaf2, points 1 to 5), the disk slot only, every refusal
before anything is made:
- The claude a real run's regrow would start (claude_for_regrow): found as the regrow would find
  it, through PATH, or through --backend-cmd's words as molt.py's could_reach_claude reads them,
  and never run here. Refused: a claude whose real path, links followed, lies inside the repo or
  inside the run's folder (tree/ and everything else the run makes); PATH entries ahead of it
  that are relative or empty (the regrow and its backend run in folders the run makes), or that
  lie inside the run's folder; and no claude at all. A run that passes names the claude in a
  line of its own: `disk: the regrow's claude: ...`.
- The repo's own record (A1's list, now as long as its comment): also refused with --brewed,
  --provenance, or --max-calls below disk.md's calls. Neither WITNESS.md nor stage8/plan-8d.md
  gives --brewed or --provenance a use with that record: item 28's command names neither.
- Another copy's own record (a file that is <root>/stage8/witness-record.md, links followed, of
  another tree holding broker/witness.py) is refused whatever the flags: a witness writes its
  own repo's record or a scratch one, never another copy's. A hard link under another name is
  not seen.
- The files of history/ a run writing the repo's record reads (the brewed part, its provenance,
  and the live i8042 part the regrow's rehearsal reads) must lie in the repo and be in HEAD:
  an untracked file, or one .gitignore's *.bin keeps out, is named and refused.
"""

import argparse
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import os
import random
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tarfile
import threading
import time

sys.dont_write_bytecode = True
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE8 = os.path.join(REPO, "stage8")
OUT = os.path.join(STAGE8, "out")
HISTORY = os.path.join(REPO, "history")
sys.path.insert(0, STAGE8)
import bench  # noqa: E402  - the repo's: the plan at HEAD, read cold
import parts  # noqa: E402  - the repo's: git at the repo root, SEED.md's and PARTS.md's blocks

PORTS = (9999, 9998, 9997)
PORT_FREE_S = 10
OUT_DIRS = ["stage%d/out" % i for i in range(9)] + ["trials/out", "stage7/out/metal"]
DEFAULTS = {
    "brewed": os.path.join(HISTORY, "2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin"),
    "provenance": os.path.join(HISTORY, "2026-11-09-ring8b-molt-35d7499b36033b1b-provenance.json"),
    "chart": os.path.join(HISTORY, "2026-11-09-ring8b-hp-serial.log"),
}
BUDGET_S = 3600                 # 60 minutes a run, wall clock
BUDGET_DISK_S = 5400            # the disk slot's: 90 minutes (stage8/plan-8d.md item 28)
CALL_S = 900                    # per claude -p call, passed to molt.py --grow --timeout
STEP_S = {"seed": 600, "stick": 120, "door": 60, "bench": 300, "rehearsal": 1200,
          "bench-disk": 900}    # the disk bench: ten blocks of 4,000 operations on each disk
BOOT_RE = re.compile(r"rehearsal: boot (r-[a-z0-9]+)(?:, [0-9.]+ s,|:) (.*)$")
# molt.py --grow's per-candidate lines (`candidate <n>: ...`; not the `candidate <n> round <r>:` ones).
GROW_CAND_RE = re.compile(r"candidate ([0-9]+): (.*)$")
# Item 15c: the only `no candidate:` reasons that judge a candidate, by the model's answers:
# a source that did not assemble in its rounds (claude_backend.grow_part), and the body's
# size rule (molt.py's wrap_body). Every other reason (the backend's, the host's, one nobody
# foresaw) judges nothing. A whitelist, so an unknown reason is no verdict, never a wrong one.
JUDGED_NO_CANDIDATE_RE = re.compile(r"the source did not assemble in [0-9]+ rounds: "
                                    r"|the body is too short to hold its three offsets$"
                                    r"|the body's three offsets do not lie inside it: ")
GROW_STAYS = "verdict: the generic stays"           # molt.py's own line, before its finding line
GROW_FINDING = "grow: the finding is recorded at "

# The tree's own door and bench, loaded by path in a process of its own (a step).
DRIVER = r'''
import json, os, sys
sys.dont_write_bytecode = True
tree, mode, part_path, workdir, seed, slot = sys.argv[1:7]
sys.path.insert(0, os.path.join(tree, "stage8"))
import bench, parts
part = open(part_path, "rb").read()
if mode == "door":
    try:
        out = {"ok": True, "name": parts.check_part(part, slot)["name"]}
        print("door: %s passes, name %s" % (os.path.basename(part_path), out["name"]))
    except ValueError as exc:
        out = {"ok": False, "why": str(exc)}
        print("door: refused: %s" % exc)
else:
    plan = bench.read_plan(os.path.join(tree, "plans", "parts", slot + ".md"))
    label = "the frozen corpus"
    if mode == "held":
        text = open(os.path.join(tree, "stage8", "WITNESS.md"), encoding="utf-8").read()
        py = [b for i, b in parts._fences(parts._section(text, "Parsing it cold")) if i == "python"]
        ns = {}
        exec(compile(py[0], "WITNESS.md", "exec"), ns)
        pairs = ns["held_out"](int(seed))
        plan = dict(plan, pairs=pairs, corpus=ns["corpus_bytes"](pairs))
        label = "held-out seed %s" % seed
    try:
        m = bench.run_bench(part, plan, workdir=workdir)
    except RuntimeError as exc:
        out = {"ok": False, "why": str(exc)}
        print("bench: %s: %s" % (label, exc))
    else:
        d = bench.differential(m)
        j = bench.judge(m, plan)
        out = {"ok": True, "n": m["n"], "null": m["null"], "wall": round(m["wall"], 1), "differential": d,
               "generic": j["generic"], "part": j["part"], "verdict": j["verdict"]}
        print("bench: %s, %d pairs, null %d, generic %s, part %s, verdict %s, %s, %.1f s"
              % (label, m["n"], m["null"], json.dumps(j["generic"]), json.dumps(j["part"]), j["verdict"],
                 "differential at byte %d" % d["index"] if d else "differential none", m["wall"]))
print("RESULT " + json.dumps(out))
'''


class NoVerdict(Exception):
    pass


class Verdict(Exception):
    def __init__(self, outcome, slot, detail, record=None):
        super().__init__(outcome)
        self.outcome, self.slot, self.detail, self.record = outcome, slot, detail, record


def load_block():
    """WITNESS.md's one python block, executed into a dict of its own (ruling 5)."""
    text = open(os.path.join(STAGE8, "WITNESS.md"), encoding="utf-8").read()
    py = [b for i, b in parts._fences(parts._section(text, "Parsing it cold")) if i == "python"]
    if len(py) != 1:
        raise SystemExit("witness: no verdict WITNESS.md's 'Parsing it cold' does not hold one python fence")
    ns = {}
    exec(compile(py[0], os.path.join(STAGE8, "WITNESS.md"), "exec"), ns)
    return ns


W = load_block()


# ------------------------------------------------- ring 8d: the disk slot --
# Read only by a disk run, so a ring 8d section that does not load never touches i8042's.

LIVE_PART = os.path.join(HISTORY, "2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin")  # i8042's live part
DISK_PLAN = os.path.join(REPO, "plans", "parts", "disk.md")
GERMLINE = os.path.join(REPO, "germline")
IDENT_RE = re.compile(r"cpu [0-9a-f]{8} pci [0-9a-f]{4}:[0-9a-f]{4}:[0-9a-f]{2}")
DISK_BENCH_RE = re.compile(r"bench: (twin|hp) disk, ")      # molt.py: the disk bench measured the candidate
# The `no candidate:` reasons that SPEND a disk candidate, matched whole against the first line of
# molt.py's `candidate <n>: no candidate: <why>` (a whitelist: a reason not named here judges
# nothing, so a new reason is no verdict, never a wrong one). Each is claude_backend.py's or
# molt.py's own words, exactly.
# - disk.md's "Candidates" (W5): "a candidate that does not assemble on its call is spent"; and
#   "any failure of a gate ... spends one": the body's offsets are the door's rule (PARTS.md, "A
#   part": the three offsets lie in the body), applied by molt.py's wrap_body.
# - Item 20b, the orchestrator's ruling A4 on the review's finding 4: a candidate the host refused
#   for what its source holds is spent, as one that did not assemble (disk.md:286-287, and the
#   brief: "such a source spends its call and is never assembled"): a directive the host refuses,
#   in the source (the first filter) or in its expansion ([map included); a control byte; a `#`,
#   `%line` or backslash line; an expansion above 1 MB; the box's 1 MB file limit; nasm's
#   messages naming another file.
# - Not judged (no verdict): a candidate ended by the host: the box could not start or nasm is
#   missing ("could not run nasm (...)"), nasm's 60 s timeout, any other signal ("stopped by
#   signal"), the host's checks failing to read the expansion (a ValueError), the backend, the
#   call budget, a canned run's end; and (ruling A5, the review's finding 6) a nasm that failed
#   with no message, though molt.py words it "did not assemble".
SPENT_DISK_RE = re.compile("(?:%s)" % "|".join([
    r"the source did not assemble in [0-9]+ rounds: (?!nasm(?: -E)? failed \(exit -?[0-9]+\), no message$).+",
    r"the body is too short to hold its three offsets",
    r"the body's three offsets do not lie inside it: .+",
    r"the source uses .+, which reads a file or the environment on the host: refused before nasm",
    r"the source's expansion uses .+, which reads a file or the environment on the host: refused before nasm "
    r"assembled it(?: \(found with its strings kept\))?",
    r"the source's expansion uses \[map, which writes a file on the host: refused before nasm assembled it"
    r"(?: \(found with its strings kept\))?",
    r"the source's expansion has a %line naming another file \(a file read in, or a %line the source wrote\): "
    r"refused before nasm assembled it",
    r"the source's expansion has a line starting with #, which nasm -a reads as a %line: refused before nasm "
    r"assembled it",
    r"the source's expansion has a line ending in a backslash, which nasm -a would join to the next line: refused "
    r"before nasm assembled it",
    r"the source's expansion has a %line of a shape nasm -E does not write \(.*; want '%line K\+M source\.asm'\): "
    r"refused before nasm assembled it",
    r"the source's expansion has a control byte \(0x[0-9a-f]{2}\), which nasm -a and the host's checks may read "
    r"differently: refused before nasm assembled it",
    r"nasm -E's output is [0-9]+ bytes, above the 1 MB cap: refused",
    r"nasm(?: -E)? wrote past the box's 1 MB file limit: refused",
    r"nasm(?: -E)?'s messages name a file other than source\.asm(?: or source\.i)? \(a file read in, or one the "
    r"source named\): refused, and not fed back",
]))
GROW_NO_VERDICT = "no verdict: no candidate was judged; the last: "    # molt.py's exit 2, and its last line
GROW_NOTHING = "grow: nothing is recorded at the key"
SAID_MAX = 300                  # a regrow line quoted in a no verdict, at most
# Item 20b (ruling A3, the review's finding 3): every reason a disk run puts in its verdict line is
# one line, its line breaks and runs of blanks made single spaces, cut at REASON_MAX characters.
REASON_MAX = 1500
# Item 20b (ruling A2, the review's finding 2): a disk rehearsal's last `rehearsal: ` line
# (stage8/rehearse8d.py prints "rehearsal: PASS <s> s" or "rehearsal: FAIL <why>" last) and, in
# the regrow, molt.py's words around it.
REHEARSAL_PASS = "rehearsal: PASS "
REHEARSAL_FAIL = "rehearsal: FAIL "
GROW_REHEARSAL_START = "rehearsal: starting"           # molt.py's rehearse(), before the script's lines
GROW_REHEARSAL_END = "the rehearsal in the twin: "     # molt.py: `candidate <n>: the rehearsal in the twin: <last>`
# Item 20b (ruling A5): the model a real grow's provenance holds, molt.py's model_name(--model).
PROV_MODEL_RE = re.compile(r"claude -p \S+ --model (\S+)")
NO_MODEL = ("canned", "stub")   # what a canned grow's and a stub grow's provenance hold for "model"
RECORD = os.path.join(STAGE8, "witness-record.md")      # the repo's own record (WITNESS.md's rule 4)


def witness_section_8d(text):
    """WITNESS.md's "## Ring 8d:" section, as checkmolt8d.py's witness_section reads it."""
    m = re.search(r"^## Ring 8d:.*?(?=^## |\Z)", text, re.S | re.M)
    if not m:
        raise ValueError("WITNESS.md has no '## Ring 8d:' section")
    return m.group(0)


def witness_block_8d(section):
    """The one python fence under "### Parsing it cold, in Python (ring 8d)" (checkmolt8d.py's rule)."""
    m = re.search(r"^### Parsing it cold, in Python \(ring 8d\)\n.*?(?=^#{1,3} |\Z)", section, re.S | re.M)
    if not m:
        raise ValueError("WITNESS.md's ring 8d section has no 'Parsing it cold, in Python (ring 8d)'")
    py = [b for i, b in parts._fences(m.group(0)) if i == "python"]
    if len(py) != 1:
        raise ValueError("WITNESS.md's ring 8d section wants one python fence, has %d" % len(py))
    return py[0]


def load_block_8d():
    """WITNESS.md's ring 8d block, executed into a dict of its own, beside the frozen block's
    (WITNESS.md, "The block runs in a dict of its own")."""
    path = os.path.join(STAGE8, "WITNESS.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    ns = {}
    exec(compile(witness_block_8d(witness_section_8d(text)), path + " (ring 8d)", "exec"), ns)
    for name in ("held_out", "held_out_sha256", "DISKS", "position", "run_position"):
        if name not in ns:
            raise ValueError("WITNESS.md's ring 8d block defines no %s" % name)
    return ns


def load_by_path(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def said_line(s):
    s = s.strip().replace(REPO + os.sep, "")
    return s[:SAID_MAX] + ("..." if len(s) > SAID_MAX else "")


def one_line(s):
    """A disk run's reason as its verdict line carries it (ruling A3): whatever it held, its line
    breaks and runs of blanks become single spaces, and it is cut at REASON_MAX characters."""
    s = " ".join(str(s).split()) or "no reason given"
    return s[:REASON_MAX] + ("..." if len(s) > REASON_MAX else "")


def same_file(a, b):
    """a and b are one file: the same real path, links followed, or (both there) the same inode."""
    if os.path.realpath(a) == os.path.realpath(b):
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def inside(path, root):
    """path is root or lies within it, both by their real paths, links followed (item 20c)."""
    p, r = os.path.realpath(path), os.path.realpath(root)
    return p == r or os.path.commonpath([p, r]) == r


def tree_of_record(path):
    """The root of the tree whose own record the file at path is (<root>/stage8/witness-record.md,
    links followed, with <root>/broker/witness.py there), or None (item 20c)."""
    rp = os.path.realpath(path)
    d = os.path.dirname(rp)
    root = os.path.dirname(d)
    if (os.path.basename(rp) == "witness-record.md" and os.path.basename(d) == "stage8"
            and os.path.isfile(os.path.join(root, "broker", "witness.py"))):
        return root
    return None


# The tree's own door and disk bench, loaded by path in a process of its own (a step). The
# position is the block's run_position over the bench's first difference on each disk booted.
DRIVER_DISK = r'''
import importlib.util, json, os, re, sys
sys.dont_write_bytecode = True
tree, mode, part_path, workdir, seed, slot = sys.argv[1:7]
sys.path.insert(0, os.path.join(tree, "stage8"))
import parts, parts8d


def block():
    """The tree's WITNESS.md ring 8d block, in a dict of its own."""
    text = open(os.path.join(tree, "stage8", "WITNESS.md"), encoding="utf-8").read()
    sec = re.search(r"^## Ring 8d:.*?(?=^## |\Z)", text, re.S | re.M).group(0)
    blk = re.search(r"^### Parsing it cold, in Python \(ring 8d\)\n.*?(?=^#{1,3} |\Z)", sec, re.S | re.M).group(0)
    py = [b for i, b in parts._fences(blk) if i == "python"]
    if len(py) != 1:
        raise ValueError("WITNESS.md's ring 8d section wants one python fence, has %d" % len(py))
    dd = {}
    exec(compile(py[0], "WITNESS.md (ring 8d)", "exec"), dd)
    return dd


part = open(part_path, "rb").read()
_, g, _ = parts8d.load8d(os.path.join(tree, "stage8", "PARTS.md"))
if mode == "door":
    try:
        out = {"ok": True, "name": g["check_part"](part, slot)["name"]}
        print("door: %s passes, name %s" % (os.path.basename(part_path), out["name"]))
    except ValueError as exc:
        out = {"ok": False, "why": str(exc)}
        print("door: refused: %s" % exc)
else:
    spec = importlib.util.spec_from_file_location("bench_disk", os.path.join(tree, "stage8", "bench-disk.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    plan = bd.read_plan(os.path.join(tree, "plans", "parts", "disk.md"))
    dd = block()
    label = "the plan's test load"
    if mode == "held":
        label = "held-out seed %s" % seed
        plan = bd.with_loads(plan, {name: dd["held_out"](int(seed), n) for name, n, _ in bd.DISKS}, label)
    lengths = [len(plan["loads"][name]["cmds"]) for name, _, _ in bd.DISKS]
    try:
        m = bd.run_bench(part, plan, workdir=workdir)
    except bd.NoVerdict as exc:
        out = {"ok": False, "why": str(exc)}
        print("bench: %s: %s" % (label, exc))
    else:
        for x in m["disks"]:
            print("bench: %s, %s disk, %d commands, null %d, generic %d bytes, %.1f s"
                  % (label, x["disk"], x["commands"], x["null"], x["generic_size"], x["wall"]))
        firsts = [x["differential"]["index"] if x["differential"] else None for x in m["disks"]]
        pos = dd["run_position"](lengths, firsts)
        d = bd.differential(m)
        out = {"ok": True, "lengths": lengths, "firsts": firsts, "position": pos, "disks": []}
        if d:
            print("bench: %s: the differential: %s (position %d)" % (label, bd.describe(d), pos))
        else:
            print("bench: %s: every code, every read and both final images the old driver's" % label)
            if mode != "held":                  # no measure is taken from a held-out boot
                j = bd.judge(m, plan)
                out["disks"] = j["boots"]
                for b in j["boots"]:
                    print("bench: %s, %s disk: generic %s, part %s" % (label, b["disk"], json.dumps(b["generic"]),
                                                                      json.dumps(b["part"])))
print("RESULT " + json.dumps(out))
'''


# ------------------------------------------------------- processes -------

def processes():
    """(pid, session, state, command line) for every process /proc shows."""
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open("/proc/%s/stat" % d, encoding="utf-8", errors="replace") as fh:
                st = fh.read()
            with open("/proc/%s/cmdline" % d, "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ").decode("utf-8", "replace")
        except OSError:
            continue
        rest = st[st.rindex(")") + 2:].split()
        out.append((int(d), int(rest[3]), rest[0], cmd))
    return out


def kill_left(sid, needle=None, seconds=PORT_FREE_S):
    """SIGKILL every live process in the session sid, or whose command line holds needle,
    until none is left or the time is up (A7). Returns what is still alive."""
    me = os.getpid()
    end = time.time() + seconds
    while True:
        left = [pid for pid, s, state, cmd in processes()
                if state != "Z" and pid != me and (s == sid or (needle and needle in cmd))]
        if not left or time.time() >= end:
            return left
        for pid in left:
            try:
                os.kill(pid, 9)
            except OSError:
                pass
        time.sleep(0.2)


def port_held(port):
    s = socket.socket()
    s.settimeout(1.0)
    try:
        return s.connect_ex(("127.0.0.1", port)) == 0
    finally:
        s.close()


def held_ports():
    return [p for p in PORTS if port_held(p)]


def ports_free_within(seconds=PORT_FREE_S):
    end = time.time() + seconds
    while True:
        held = held_ports()
        if not held or time.time() >= end:
            return held
        time.sleep(0.25)


def record_history(rel):
    """[(commit, text)] for every committed version of the repo file rel, oldest first."""
    return [(c, parts.git("show", "%s:%s" % (c, rel))[1] + "\n")
            for c in parts.git("log", "--format=%H", "--reverse", "--", rel)[1].split()]


def record_versions(rel, now_text):
    """Every committed version of the repo file rel, oldest first, from the repo-root git
    history, then now_text when it differs from the last (append-only's input)."""
    versions = [t for _, t in record_history(rel)]
    if not versions or versions[-1].strip() != now_text.strip():
        versions.append(now_text)
    return versions


# ------------------------------------------------------------ the run -----

class Run:
    def __init__(self, a):
        self.a = a
        self.slot = a.slot
        self.t0 = time.time()
        self.deadline = self.t0 + a.budget_s
        self.lock = threading.Lock()
        os.makedirs(os.path.dirname(os.path.abspath(a.log)), exist_ok=True)
        self.fh = open(a.log, "a", encoding="utf-8")
        self.minutes = []
        self.run = os.path.abspath(a.workdir)
        self.tree = os.path.join(self.run, "tree")
        self.brewed_dir = os.path.join(self.run, "brewed")
        self.regrown_dir = os.path.join(self.run, "regrown")
        self.seed_held = None

    def log(self, line):
        with self.lock:
            print(line, flush=True)
            self.fh.write(line + "\n")
            self.fh.flush()

    def env(self):
        e = dict(os.environ)
        e["PYTHONDONTWRITEBYTECODE"] = "1"                 # A8
        e["GIT_CEILING_DIRECTORIES"] = self.run            # A2: absolute, the run's folder
        return e

    # -- one step, in a session of its own (A7)
    def step(self, name, argv, cwd, timeout):
        left = self.deadline - time.time()
        if left <= 0:
            raise NoVerdict("budget")
        t = min(timeout, left)
        t1 = time.time()
        p = subprocess.Popen(argv, cwd=cwd, env=self.env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, start_new_session=True)
        self.log("step %s session %d" % (name, p.pid))
        lines = []

        def reader():
            for raw in iter(p.stdout.readline, b""):
                s = raw.decode("utf-8", "replace").rstrip("\r\n")
                lines.append(s)
                self.log("  " + s.replace(REPO + os.sep, ""))
        th = threading.Thread(target=reader, daemon=True)
        th.start()
        expired = None
        try:
            try:
                p.wait(timeout=t)
            except subprocess.TimeoutExpired:
                expired = "budget" if t >= left else "timeout"
        finally:
            # Whatever ended the wait, the whole session goes, and whatever names the run's folder.
            left_procs = kill_left(p.pid, needle=self.run + os.sep)
            p.wait()
            th.join(timeout=10)
        secs = time.time() - t1
        self.minutes.append((name, secs))
        self.log("step %s: exit %s, %.2f min (%.1f s)%s" % (name, p.returncode, secs / 60, secs,
                                                         {"budget": ", killed: the budget",
                                                          "timeout": ", killed: its timeout"}.get(expired, "")))
        if left_procs:
            raise NoVerdict("processes of step %s are left: %r" % (name, left_procs))
        if ports_free_within():
            raise NoVerdict("ports held after %s" % name)
        if expired == "budget":
            raise NoVerdict("budget")
        if expired:
            raise NoVerdict("step %s took longer than %d s" % (name, timeout))
        return p.returncode, lines

    def driver(self, name, mode, part_path, workdir, timeout):
        rc, lines = self.step(name, [sys.executable, "-B", "-c", DRIVER, self.tree, mode, part_path, workdir,
                                     str(self.seed_held), self.slot], self.tree, timeout)
        res = [s for s in lines if s.startswith("RESULT ")]
        if rc != 0 or len(res) != 1:
            raise NoVerdict("step %s failed: exit %s" % (name, rc))
        return json.loads(res[0][len("RESULT "):])

    def driver_disk(self, name, mode, part_path, workdir, timeout):
        """driver(), for the disk slot: the tree's ring 8d door and its disk bench."""
        rc, lines = self.step(name, [sys.executable, "-B", "-c", DRIVER_DISK, self.tree, mode, part_path, workdir,
                                     str(self.seed_held), self.slot], self.tree, timeout)
        res = [s for s in lines if s.startswith("RESULT ")]
        if rc != 0 or len(res) != 1:
            raise NoVerdict("step %s failed: exit %s" % (name, rc))
        return json.loads(res[0][len("RESULT "):])

    # -- 1, the disk slot: molt.py --grow disk's rules, before anything else is read or made
    def refusals_disk(self):
        """disk.md's Identity rule, --max-calls (W5), no --chart, the brewed part's default; and
        the ring 8d blocks. Every refusal here comes before any file is made and any step runs."""
        a = self.a
        try:
            self.dd = load_block_8d()
        except Exception as exc:  # noqa: BLE001 - a block that will not run gives no verdict
            raise NoVerdict("WITNESS.md's ring 8d block does not load, so the disk slot cannot be witnessed: %s" % exc)
        try:
            self.molt = load_by_path("germos_molt", os.path.join(REPO, "broker", "molt.py"))
            self.bd = self.molt.bench_disk()
        except Exception as exc:  # noqa: BLE001 - a molt.py that does not load cannot regrow either
            raise NoVerdict("broker/molt.py does not load: %s: %s" % (type(exc).__name__, exc))
        if self.molt.G8 is None:
            raise NoVerdict("PARTS.md's ring 8d section does not read (%s), so the disk slot is unknown" % self.molt.G8_WHY)
        if [n for _, n in self.dd["DISKS"]] != [n for _, n, _ in self.bd.DISKS]:
            raise NoVerdict("WITNESS.md's ring 8d DISKS are not the disk bench's: %r against %r"
                            % (self.dd["DISKS"], self.bd.DISKS))
        try:
            self.plan = self.bd.read_plan(DISK_PLAN)
        except (OSError, ValueError, KeyError) as exc:
            raise NoVerdict("the plan does not read: %s" % exc)
        if a.chart is not None:
            raise NoVerdict("--chart is i8042's: a disk part is witnessed before it is live anywhere, so no chart names it")
        twin = self.molt.G8["TWIN_DISK_IDENTITY"]
        real = self.molt.could_reach_claude(argparse.Namespace(canned=[], backend_cmd=a.backend_cmd))
        # Item 20b, ruling A1 (the review's finding 1), and item 20c (the review of item 20b, point
        # 4): the repo's own record, by its real path with links followed (or the same file), is
        # written only by a real run that names none of the seams that change what is witnessed:
        # --tree-tar, --seed-record, --backend-cmd, --held-out-seed, --brewed, --provenance, and
        # --max-calls below disk.md's calls. WITNESS.md's rule 4: the gate writes only a scratch
        # record of its own. Neither WITNESS.md nor stage8/plan-8d.md gives --brewed or
        # --provenance a use with the repo's record (item 28's command names neither). A real run
        # with a scratch --witness-record stays allowed (item 28's rehearsal). Before anything is
        # made.
        self.writes_repo_record = same_file(a.witness_record, RECORD)
        if self.writes_repo_record:
            seams = [flag for flag, given in (
                ("--tree-tar", a.tree_tar is not None),
                ("--seed-record", getattr(a, "seed_record_given", True)),
                ("--backend-cmd", a.backend_cmd is not None),
                ("--held-out-seed", a.held_out_seed is not None),
                ("--brewed", a.brewed is not None),
                ("--provenance", a.provenance is not None),
                ("--max-calls %s, below disk.md's %d calls" % (a.max_calls, self.plan["calls"]),
                 a.max_calls is not None and a.max_calls < self.plan["calls"])) if given]
            if not real or seams:
                raise NoVerdict("the witness record %s is the repo's stage8/witness-record.md, which only a run that "
                                "could reach the real backend and names none of --tree-tar, --seed-record, "
                                "--backend-cmd, --held-out-seed, --brewed or --provenance, nor --max-calls below "
                                "disk.md's calls, writes (WITNESS.md's record rule 4); this run %s: give it a scratch "
                                "--witness-record"
                                % (a.witness_record, "; ".join((["is a stub run"] if not real else [])
                                                               + ["names %s" % f for f in seams])))
        else:
            # Item 20c (point 4): another copy's own record, given by path, whatever the flags.
            other = tree_of_record(a.witness_record)
            if other is not None:
                raise NoVerdict("the witness record %s is the own stage8/witness-record.md of another tree, %s: this "
                                "witness (%s) writes its own repo's record or a scratch one, never another copy's"
                                % (a.witness_record, other, REPO))
        if real and self.plan["placeholder"]:
            raise NoVerdict("plans/parts/disk.md's Identity is still the placeholder (%r): a run that could reach the "
                            "real backend needs the HP's identity, filled in after sitting 1; --identity does not "
                            "stand in for it" % self.bd.PLACEHOLDER)
        if not real:
            if a.identity != twin and not (a.identity is None and not self.plan["placeholder"]
                                           and self.plan["identity"] == twin):
                raise NoVerdict("a stub disk run takes the twin's identity alone, --identity %r, whether or not "
                                "plans/parts/disk.md's Identity is still the placeholder (given: %r)"
                                % (twin, a.identity))
        elif a.identity is not None:
            if not IDENT_RE.fullmatch(a.identity):
                raise NoVerdict("--identity %r is not an identity: want 'cpu <8 hex> pci <vvvv:dddd:rr>'" % a.identity)
            if a.identity != self.plan["identity"]:
                raise NoVerdict("--identity %r is not plans/parts/disk.md's identity %r: a run that could reach the "
                                "real backend witnesses the plan's identity alone" % (a.identity, self.plan["identity"]))
        self.real = real
        self.identity = a.identity or self.plan["identity"]
        self.max_calls = a.max_calls if a.max_calls is not None else self.plan["calls"]
        if self.max_calls < 1:
            raise NoVerdict("--max-calls %d: the regrow needs at least one call" % self.max_calls)
        if self.max_calls > self.plan["candidates"]:
            raise NoVerdict("--max-calls %d is above disk.md's %d candidates, one call a candidate: W5's \"at most 6\" "
                            "needs the owner's word and code" % (self.max_calls, self.plan["candidates"]))
        if not os.path.isfile(LIVE_PART):
            raise NoVerdict("the live i8042 part %s is not a file: the regrow's rehearsal runs with it live"
                            % os.path.relpath(LIVE_PART, REPO))
        if (a.brewed is None) != (a.provenance is None):
            raise NoVerdict("--brewed and --provenance go together for the disk slot")
        if a.brewed is None:
            a.brewed, a.provenance = self.history_entry()
        if self.writes_repo_record:
            self.history_committed([a.brewed, a.provenance, LIVE_PART])
        if real:
            self.claude_for_regrow()

    def history_committed(self, paths):
        """Item 20c (the review of item 20b, point 5): a run that writes the repo's record reads only
        committed files from history/. Each path must lie inside the repo and be in HEAD's tree; an
        untracked file, or one an ignore rule keeps out (history/*-part.bin matches .gitignore's
        *.bin, so it goes in with git add -f), is named and refused. Before anything is made."""
        bad = []
        for p in paths:
            rel = os.path.relpath(os.path.realpath(p), os.path.realpath(REPO))
            if rel == os.pardir or rel.startswith(os.pardir + os.sep):
                bad.append("%s (outside the repo)" % p)
                continue
            rc, out = parts.git("ls-tree", "--name-only", "HEAD", "--", rel)
            if rc or out.strip() != rel:
                ignored = parts.git("check-ignore", "-q", "--", rel)[0] == 0
                bad.append("%s (%s)" % (rel, "not in HEAD, and an ignore rule matches it: a .bin goes in with git add "
                                        "-f" if ignored else "not in HEAD: untracked, or added and not committed"))
        if bad:
            raise NoVerdict("a run that writes the repo's stage8/witness-record.md reads only files committed at HEAD, "
                            "and these are not: %s" % "; ".join(bad))

    def claude_for_regrow(self):
        """Item 20c (the review of item 20b, point 1): the claude a real run's regrow would start,
        found as the regrow finds it and never run here. With no --backend-cmd, the word claude
        through PATH; with one, each word molt.py's could_reach_claude would take for claude (named
        claude, or the same file as PATH's claude), a word with a slash as it stands. PATH is
        walked entry by entry up to the first that holds an executable of that name. Refused: an
        empty or relative entry on the way (the regrow runs in tree/ and its backend in a scratch
        folder of its own, both made by the run, where such an entry would point), an entry on the
        way inside the run's folder, a word with a slash that is relative, no claude at all, and a
        claude whose real path, links followed, lies inside the repo or the run's folder. The one
        that would run is logged in a line of its own, with its real path; its version is not asked
        (that would run it)."""
        a = self.a
        entries = os.environ.get("PATH", "").split(os.pathsep)

        def on_path(name):
            for e in entries:
                if not e or not os.path.isabs(e):
                    raise NoVerdict("PATH holds the relative entry %r ahead of any %s: the regrow and its backend run "
                                    "in folders the run makes, where it would point; a run that could reach the real "
                                    "backend takes absolute PATH entries only" % (e, name))
                if inside(e, self.run):
                    raise NoVerdict("PATH holds %s, inside the run's folder, ahead of any %s: the run makes that "
                                    "folder's files" % (e, name))
                c = os.path.join(e, name)
                if os.path.isfile(c) and os.access(c, os.X_OK):
                    return c
            return None

        if a.backend_cmd:
            try:
                words = shlex.split(a.backend_cmd)
            except ValueError:
                words = []
            claude = on_path("claude")
            found = []
            for w in words:
                if os.sep in w:
                    if not os.path.isabs(w):
                        raise NoVerdict("--backend-cmd names %r, a relative path: the backend runs in a scratch folder "
                                        "the run makes" % w)
                    p = w
                else:
                    p = on_path(w)
                if (os.path.basename(w) == "claude" or (p and os.path.basename(p) == "claude")
                        or (p and claude and os.path.realpath(p) == os.path.realpath(claude))):
                    found.append(p or w)
            if not found:
                found = [claude] if claude else []
        else:
            c = on_path("claude")
            found = [c] if c else []
        if not found or not all(f and os.path.isfile(f) for f in found):
            raise NoVerdict("no claude for the regrow: PATH holds none%s; a run that could reach the real backend needs "
                            "the real claude" % (" (--backend-cmd names %r)" % found if found else ""))
        for f in found:
            for root, what in ((REPO, "the repo"), (self.run, "the run's folder")):
                if inside(f, root):
                    raise NoVerdict("the regrow's claude %s (its real path %s) lies inside %s, %s: a run that could "
                                    "reach the real backend runs a claude from outside it"
                                    % (f, os.path.realpath(f), what, os.path.realpath(root)))
        self.log("disk: the regrow's claude: %s (its real path %s); not run here, so its version is not asked: compare "
                 "both with the real claude's, and with the regrow's `grow: plan ... model claude -p <version> --model "
                 "%s` line, before the record line is committed"
                 % (", ".join(found), ", ".join(os.path.realpath(f) for f in found), a.model))

    def model_check_disk(self):
        """Item 20b, ruling A5 (the review's finding 6): the regrow uses "the same model" as the
        brewed part (WITNESS.md's ring 8d comparison), so --model is compared with the provenance's,
        before anything is made. A real grow's provenance holds molt.py's model_name(--model),
        "claude -p <CLI version> --model <model>"; the model is the word after --model (the CLI's
        version may differ between the grow and the witness, and is not compared). A canned grow's
        provenance holds "canned" and a stub grow's "stub": no model. A run that could reach the
        real backend refuses those, and a provenance with no model at all, or one naming another
        model. A stub run regrows with its stub whatever --model says, so for it a "canned" or
        "stub" provenance is logged and allowed (test 4's agree run, which the frozen checker
        fixes, witnesses a canned disk-fast with --model claude-opus-5-5); a named model is
        compared for it too."""
        model = self.prov.get("model")
        if not isinstance(model, str) or not model.strip():
            raise NoVerdict("the provenance holds no model (%r): the regrow must use the brewed part's model, so the "
                            "witness cannot say which" % (model,))
        if model in NO_MODEL:
            if self.real:
                raise NoVerdict("the provenance's model is %r, which names no model (a canned grow's provenance holds "
                                "'canned', a stub grow's 'stub'): a run that could reach the real backend regrows with "
                                "--model %s, which the brewed part was not grown with" % (model, self.a.model))
            self.log("disk: the provenance's model is %r (a canned grow's holds 'canned', a stub grow's 'stub'): "
                     "a stub run's regrow is its stub's, so --model %s is not compared" % (model, self.a.model))
            return
        m = PROV_MODEL_RE.fullmatch(model)
        if not m:
            raise NoVerdict("the provenance's model %r names no --model: the witness cannot say which model to "
                            "regrow with" % model)
        if m.group(1) != self.a.model:
            raise NoVerdict("--model %s is not the provenance's model %s (%r): the regrow uses the brewed part's "
                            "model" % (self.a.model, m.group(1), model))
        self.log("disk: --model %s is the provenance's (%s)" % (self.a.model, model))

    def history_entry(self):
        """(part, provenance) in history/ for the key disk.md's identity builds: the one
        <date>-ring8d-molt-<hex>-part.bin and its -provenance.json, <hex> as the germline names it."""
        key = parts.molt_key("disk", self.identity)
        hexkey = hashlib.sha256(key.encode()).hexdigest()[:16]
        tail = "-molt-%s-part.bin" % hexkey
        found = sorted(f for f in os.listdir(HISTORY) if f.endswith(tail)) if os.path.isdir(HISTORY) else []
        if len(found) != 1:
            raise NoVerdict("history/ holds %d parts named *%s for the key %r, not one: name the brewed part and its "
                            "provenance with --brewed and --provenance" % (len(found), tail, key))
        part = os.path.join(HISTORY, found[0])
        return part, part[:-len("-part.bin")] + "-provenance.json"

    # -- 1: the refusals, before anything is made
    def refusals(self):
        a = self.a
        keys = sorted(k for k in os.environ if "API_KEY" in k.upper() or k == "ANTHROPIC_AUTH_TOKEN")
        if keys:
            raise NoVerdict("an API key is set: %s" % ", ".join(keys))
        if self.slot == "disk":
            self.refusals_disk()
        elif a.max_calls is not None or a.identity is not None:
            raise NoVerdict("--max-calls and --identity are the disk slot's (W5; disk.md's Identity rule): the %s "
                            "witness keeps ring 8c's path" % self.slot)
        held = held_ports()
        if held:
            raise NoVerdict("port %s is held" % " and ".join(str(p) for p in held))
        if not parts.seed_kat():
            raise NoVerdict("this host's SHA-256 fails SEED.md's known answers")
        # The seed record: its own rules, and append-only against the repo-root history.
        try:
            text = open(a.seed_record, encoding="utf-8").read()
            seeds = parts.parse_seed_record(text)
            parts.append_only(record_versions(parts.RECORD, text))
        except (OSError, ValueError) as exc:
            raise NoVerdict("the seed record: %s" % exc)
        self.seed = parts.current_seed(seeds)
        try:
            self.seed_full = parts.resolve_commit(self.seed["commit"])
        except ValueError as exc:
            raise NoVerdict("the seed record: seed %d: %s" % (self.seed["n"], exc))
        # Ancestry, as parts.py --seed checks it: the seed's commit is an ancestor of the commit
        # that adds its line (and not that commit), or of HEAD while the line is uncommitted.
        try:
            adder = next((c for c, t in record_history(parts.RECORD)
                          if any(x.startswith("seed %d " % self.seed["n"]) for x in parts.record_lines(t))), None)
        except ValueError as exc:
            raise NoVerdict("the seed record: %s" % exc)
        if not (parts.is_ancestor(self.seed_full, "HEAD") if adder is None
                else parts.is_ancestor(self.seed_full, adder) and self.seed_full != adder):
            raise NoVerdict("the seed record: seed %d: %s is not an ancestor of the commit that adds its line"
                            % (self.seed["n"], self.seed["commit"]))
        if parts.commit_date(self.seed_full) != self.seed["date"]:
            raise NoVerdict("the seed record: seed %d's commit is dated %s, the line says %s"
                            % (self.seed["n"], parts.commit_date(self.seed_full), self.seed["date"]))
        # nasm: the version the line names.
        try:
            r = subprocess.run(["nasm", "-v"], capture_output=True, text=True, timeout=30)
            have = parts.nasm_version(r.stdout)
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            have = "missing (%s)" % exc
        if have != self.seed["nasm"]:
            self.log("The seed line names nasm %s. Build it with stage8/mknasm.sh and put "
                     "stage8/out/toolchain/nasm-%s/bin first on PATH, then run the witness again."
                     % (self.seed["nasm"], self.seed["nasm"]))
            raise NoVerdict("nasm is %s, and seed %d's line names nasm %s" % (have, self.seed["n"], self.seed["nasm"]))
        # The brewed part, its provenance, the chart, the plan at HEAD.
        try:
            with open(a.brewed, "rb") as fh:
                self.brewed = fh.read()
            with open(a.provenance, encoding="utf-8") as fh:
                self.prov = json.load(fh)
        except (OSError, ValueError) as exc:
            raise NoVerdict("the brewed part or its provenance does not read: %s" % exc)
        self.brewed_sha = hashlib.sha256(self.brewed).hexdigest()
        self.sha16 = parts.sha16(self.brewed_sha)
        if self.brewed_sha != self.prov.get("sha256"):
            raise NoVerdict("the brewed part's SHA-256 is %s, not its provenance's %s"
                            % (self.brewed_sha[:16], str(self.prov.get("sha256"))[:16]))
        if self.slot == "disk":
            # No chart (above). The provenance is the disk grow's: its key by the run's identity, the
            # plan's hash, both loads' hashes, and both disks' measures.
            want = {"key": parts.molt_key("disk", self.identity),
                    "plan_sha256": hashlib.sha256(self.plan["text"].encode()).hexdigest(),
                    "load_sha256": {k: self.plan["loads"][k]["sha256"] for k in ("twin", "hp")}}
            for k, label in (("key", "key"), ("plan_sha256", "plan hash"), ("load_sha256", "load hashes")):
                if self.prov.get(k) != want[k]:
                    raise NoVerdict("the provenance's %s is not the plan's at HEAD" % label)
            disks = self.prov.get("disks")
            if (not isinstance(disks, dict) or set(disks) != {"twin", "hp"}
                    or not all(isinstance(disks[d], dict) and isinstance(disks[d].get("part"), dict) for d in disks)):
                raise NoVerdict("the provenance does not record both disks' measures")
            self.model_check_disk()
        else:
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    parts.run_serial(a.chart)
            except OSError as exc:
                raise NoVerdict("the chart does not read: %s" % exc)
            live = re.findall(r"^  S8: part %s live ([0-9a-f]{16})$" % re.escape(self.slot), buf.getvalue(), re.M)
            if not live or live[-1] != self.sha16:
                raise NoVerdict("the provenance's build %s is not the live build the chart names (%s)"
                                % (self.sha16, live[-1] if live else "none"))
            try:
                self.plan = bench.read_plan(os.path.join(REPO, "plans", "parts", "%s.md" % self.slot))
            except (OSError, ValueError) as exc:
                raise NoVerdict("the plan does not read: %s" % exc)
            want = {"key": parts.molt_key(self.slot, self.plan["identity"]),
                    "plan_sha256": hashlib.sha256(self.plan["text"].encode()).hexdigest(),
                    "corpus_sha256": self.plan["sha256"]}
            for k, label in (("key", "key"), ("plan_sha256", "plan hash"), ("corpus_sha256", "corpus hash")):
                if self.prov.get(k) != want[k]:
                    raise NoVerdict("the provenance's %s is not the plan's at HEAD" % label)
        # The witness record must read, and be append-only against its history.
        try:
            rtext = open(a.witness_record, encoding="utf-8").read()
            self.records = W["parse_witness_record"](rtext)
            W["witness_append_only"](record_versions(W["WITNESS_RECORD"], rtext))
        except (OSError, ValueError) as exc:
            raise NoVerdict("the witness record: %s" % exc)
        if a.tree_tar is None:
            rc, out = parts.git("status", "--porcelain", "--untracked-files=no")
            if rc or out:
                raise NoVerdict("the tracked tree has uncommitted changes; a real run witnesses a commit")

    # -- 2: the workspace, and the clean check
    def clean_check(self, n):
        bad = []
        for root, dirs, files in os.walk(self.tree):
            rel = os.path.relpath(root, self.tree)
            bad += [os.path.normpath(os.path.join(rel, d)) + "/" for d in dirs if d == "germline"]
            bad += [os.path.normpath(os.path.join(rel, f)) for f in files if f == "part.bin"]
        if bad:
            raise NoVerdict("the clean check %d: tree/ holds %s" % (n, ", ".join(sorted(bad))))
        self.log("clean check %d: passes" % n)

    def workspace(self):
        os.makedirs(self.run, exist_ok=True)
        shutil.rmtree(self.tree, ignore_errors=True)
        os.makedirs(self.tree)
        if self.a.tree_tar:
            with tarfile.open(self.a.tree_tar) as tf:
                tf.extractall(self.tree, filter="data")
            self.log("workspace: tree/ from %s" % os.path.relpath(self.a.tree_tar, REPO))
        else:
            r = subprocess.run(["git", "archive", "--format=tar", "HEAD", "--", ".", ":(exclude)history"],
                               cwd=REPO, capture_output=True, timeout=300)
            if r.returncode:
                raise NoVerdict("git archive HEAD failed at the repo root")
            with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
                tf.extractall(self.tree, filter="data")
            self.log("workspace: tree/ from git archive HEAD (%s), without history/"
                     % parts.git("rev-parse", "HEAD")[1][:12])
        for d in OUT_DIRS:
            os.makedirs(os.path.join(self.tree, d), exist_ok=True)
        self.clean_check(1)

    # -- 3 and 4: the seed and the stick
    def seed_and_stick(self):
        s = self.seed
        sd = os.path.join(self.tree, "seed", str(s["n"]))
        os.makedirs(sd)
        r = subprocess.run(["git", "archive", "--format=tar", self.seed_full], cwd=REPO, capture_output=True,
                           timeout=300)
        if r.returncode:
            raise NoVerdict("git archive %s failed at the repo root" % s["commit"])
        with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
            tf.extractall(sd, filter="data")
        rc, _ = self.step("seed-%d" % s["n"], [os.path.join(sd, parts.BUILDER)], sd, STEP_S["seed"])
        efi = os.path.join(sd, parts.SEED_EFI)
        if rc != 0 or not os.path.exists(efi):
            raise NoVerdict("seed rebuild failed")
        with open(efi, "rb") as fh:
            data = fh.read()
        sha, size = parts.build_id(data)
        if (sha, size) != (s["sha256"], s["bytes"]):
            self.log("seed %d rebuilt: %s %d bytes, differs from its line's %s %d bytes"
                     % (s["n"], sha, size, s["sha256"], s["bytes"]))
            n = len(self.records) + 1
            raise Verdict("diverge", W["SEED_SLOT"], "%s %s" % (s["sha256"], sha),
                          record=lambda day: W["seed_form_line"](n, s, sha, size, day))
        self.log("seed %d rebuilt: %s %d bytes, matches its line" % (s["n"], sha, size))
        shutil.copyfile(efi, os.path.join(self.tree, "stage8", "out", "BOOTX64.EFI"))
        rc, _ = self.step("stick", [sys.executable, os.path.join(self.tree, "stage8", "mkstick.py")], self.tree,
                          STEP_S["stick"])
        self.stick = os.path.join(self.tree, "stage8", "out", "stick.img")
        if rc != 0 or not os.path.exists(self.stick):
            raise NoVerdict("the stick was not made")
        self.log("stick: %s, %d bytes, holding seed %d" % (os.path.relpath(self.stick, self.run),
                                                           os.path.getsize(self.stick), s["n"]))

    def part_verdict(self, outcome, what):
        n = len(self.records) + 1
        return Verdict(outcome, self.slot, what if outcome != "agree" else self.sha16,
                       record=lambda day: W["part_line"](n, self.slot, self.sha16, outcome,
                                                         "-" if outcome == "agree" else what, self.seed, day))

    # -- 5: the brewed part, before the regrow (deviation 1)
    def brewed_checks(self):
        os.makedirs(self.brewed_dir)                       # brewed/ exists before the door runs
        part = os.path.join(self.brewed_dir, "part.bin")
        with open(part, "wb") as fh:
            fh.write(self.brewed)
        self.log("brewed: build %s, %d bytes, copied into brewed/" % (self.sha16, len(self.brewed)))
        door = self.driver("door", "door", part, self.brewed_dir, STEP_S["door"])
        if not door["ok"]:
            raise self.part_verdict("diverge", W["what_for"]("door"))
        ev = self.driver("events", "frozen", part, os.path.join(self.brewed_dir, "bench-events"), STEP_S["bench"])
        if not ev["ok"]:
            raise NoVerdict("the bench failed on the brewed part: %s" % ev["why"])
        if ev["differential"]:
            raise self.part_verdict("diverge", W["what_for"]("events", byte=ev["differential"]["index"]))
        self.log("brewed frozen corpus: median %d worst %d size %d" % tuple(ev["part"][k] for k in W["MEASURES"]))
        ho = self.driver("held-out", "held", part, os.path.join(self.brewed_dir, "bench-held-out"), STEP_S["bench"])
        if not ho["ok"]:
            raise NoVerdict("the bench failed on the brewed part's held-out corpus: %s" % ho["why"])
        if ho["differential"]:
            raise self.part_verdict("diverge", W["what_for"]("held-out", byte=ho["differential"]["index"]))
        self.log("brewed held-out corpus: every event identical")
        what = W["measures_what"](self.prov["part"], ev["part"])
        if what:
            raise self.part_verdict("diverge", what)
        self.log("brewed measures: the provenance's, exactly")
        rc, lines = self.step("rehearsal-brewed", [sys.executable, os.path.join(self.tree, "stage8", "rehearse8b.py"),
                                                   part, "--workdir", os.path.join(self.brewed_dir, "rehearsal"),
                                                   "--stick", self.stick], self.tree, STEP_S["rehearsal"])
        if rc != 0:
            raise self.part_verdict("diverge", W["what_for"]("rehearsal", boot=self.failed_boot(lines)))
        self.log("brewed rehearsal: every boot ok")

    @staticmethod
    def failed_boot(lines):
        boots = [m.groups() for m in (BOOT_RE.search(s) for s in lines) if m]
        for name, status in boots:
            if status != "ok":
                return name
        return boots[-1][0] if boots else "start"

    # -- 6: the clean check again, then the regrow
    def regrow(self):
        """tree/'s molt.py --grow, ring 8b's grow path, in json form. Returns the regrown
        part's path in regrown/."""
        self.clean_check(2)
        germline = os.path.join(self.tree, "germline")
        argv = [sys.executable, os.path.join(self.tree, "broker", "molt.py"), "--grow", self.slot,
                "--model", self.a.model, "--output-format", "json", "--germline", germline,
                "--workdir-grow", os.path.join(self.tree, "stage8", "out", "grow"),
                "--stick", self.stick, "--timeout", str(CALL_S)]
        if self.a.backend_cmd:
            argv += ["--backend-cmd", self.a.backend_cmd]
        # The grow's timeout is the time left: past it, the budget kills the grow's session.
        rc, lines = self.step("grow", argv, self.tree, self.deadline - time.time() + 1)
        if rc == 1:
            unfinished = self.grow_unfinished(lines)
            if unfinished:
                raise NoVerdict(unfinished)
            raise self.part_verdict("unwitnessed", W["what_for"]("beats", n=self.plan["candidates"]))
        if rc != 0:
            raise NoVerdict("the regrow gave no verdict (exit %s)" % rc)
        found = []
        for root, _, files in os.walk(germline):
            if "part.bin" in files:
                found.append(os.path.join(root, "part.bin"))
        if len(found) != 1:
            raise NoVerdict("the regrow said beats and stored %d parts" % len(found))
        with open(found[0], "rb") as fh:
            regrown = fh.read()
        os.makedirs(self.regrown_dir)
        part = os.path.join(self.regrown_dir, "part.bin")
        with open(part, "wb") as fh:
            fh.write(regrown)
        self.log("regrown build %s, %d bytes, stored at %s, copied into regrown/"
                 % (parts.sha16(hashlib.sha256(regrown).hexdigest()), len(regrown),
                    os.path.relpath(found[0], self.run)))
        return part

    @staticmethod
    def grow_unfinished(lines):
        """After molt.py --grow exits 1: None when its `the generic stays` is a verdict, else
        the no-verdict reason, in plain words (items 15b and 15c).

        1. Exit 1 is `the generic stays` only when the grow printed its own verdict line, with
           nothing after it but its finding line. Any other exit 1 (a traceback: a full disk,
           an mtools failure, part_write failing) gave no verdict: the reason is its last line.
        2. A grow that asked for no candidate gave no verdict.
        3. Every candidate it asked for must have been judged: by the model's answers (a source
           that did not assemble in its rounds), the body's size rule, the door, or the bench
           measured (its `bench: corpus` line). A candidate that ended for the backend's or the
           host's reason (could not run nasm, an unknown output format included), the bench
           failing (`candidate <n>: the bench: ...`, bench.py's own contract), or with no
           ending at all, judged nothing, and the run could not finish."""
        stays = [i for i, s in enumerate(lines) if s == GROW_STAYS]
        if not stays or not all(s.startswith(GROW_FINDING) for s in lines[stays[-1] + 1:]):
            said = [s.strip() for s in lines if s.strip()]
            last = said[-1].replace(REPO + os.sep, "") if said else "no output"
            return "the regrow gave no verdict (exit 1): %s" % (last[:200] + ("..." if len(last) > 200 else ""))
        asked = []
        judged = set()
        why = {}
        current = None
        for s in lines[:stays[-1]]:
            if s.startswith("bench: corpus ") and current is not None:
                judged.add(current)                    # the bench measured the current candidate
                continue
            m = GROW_CAND_RE.match(s)
            if not m:
                continue
            n, said = int(m.group(1)), m.group(2)
            if said == "asking":
                asked.append(n)
                current = n
            elif said.startswith("the door refused it: "):
                judged.add(n)
            elif said.startswith("no candidate: "):
                if JUDGED_NO_CANDIDATE_RE.match(said[len("no candidate: "):]):
                    judged.add(n)
                else:
                    why[n] = said
            elif said.startswith("the bench: "):
                why[n] = said
        if not asked:
            return "the regrow could not finish: it asked for no candidate"
        unjudged = [n for n in asked if n not in judged]
        if not unjudged:
            return None
        return "the regrow could not finish: %d of %d candidates not judged: %s" % (
            len(unjudged), len(asked),
            "; ".join("candidate %d: %s" % (n, why.get(n, "it ended without a judgement")) for n in unjudged))

    # -- 7: the lines, the regrown part against the generic on both corpora
    def lines(self, part):
        fr = self.driver("lines-frozen", "frozen", part, os.path.join(self.regrown_dir, "bench-frozen"),
                         STEP_S["bench"])
        if not fr["ok"]:
            raise NoVerdict("the bench failed on the regrown part: %s" % fr["why"])
        if fr["differential"]:
            raise self.part_verdict("diverge", W["what_for"]("lines frozen", byte=fr["differential"]["index"]))
        ho = self.driver("lines-held-out", "held", part, os.path.join(self.regrown_dir, "bench-held-out"),
                         STEP_S["bench"])
        if not ho["ok"]:
            raise NoVerdict("the bench failed on the regrown part's held-out corpus: %s" % ho["why"])
        if ho["differential"]:
            raise self.part_verdict("unwitnessed",
                                    W["what_for"]("lines held-out", byte=ho["differential"]["index"]))
        self.log("regrown lines: every event identical to the generic's on both corpora")

    # -- 5, the disk slot: the door, the plan's load, the held-out load, the measures on each
    #    disk, then the rehearsal without i8042 live (WITNESS.md's ring 8d table; deviation 17)
    def brewed_checks_disk(self):
        os.makedirs(self.brewed_dir)                       # brewed/ exists before the door runs
        part = os.path.join(self.brewed_dir, "part.bin")
        with open(part, "wb") as fh:
            fh.write(self.brewed)
        self.log("brewed: build %s, %d bytes, copied into brewed/" % (self.sha16, len(self.brewed)))
        door = self.driver_disk("door", "door", part, self.brewed_dir, STEP_S["door"])
        if not door["ok"]:
            raise self.part_verdict("diverge", W["what_for"]("door"))
        ev = self.driver_disk("events", "frozen", part, os.path.join(self.brewed_dir, "bench-events"),
                              STEP_S["bench-disk"])
        if not ev["ok"]:
            raise NoVerdict("the disk bench failed on the brewed part: %s" % ev["why"])
        if ev["position"] is not None:
            raise self.part_verdict("diverge", W["what_for"]("events", byte=ev["position"]))
        boots = {b["disk"]: b["part"] for b in ev["disks"]}
        if [b["disk"] for b in ev["disks"]] != ["twin", "hp"]:
            raise NoVerdict("the disk bench measured %r, not the twin's and the HP's boots" % sorted(boots))
        for b in ev["disks"]:
            self.log("brewed load %s: median %d worst %d size %d" % ((b["disk"],) + tuple(b["part"][k]
                                                                                       for k in W["MEASURES"])))
        ho = self.driver_disk("held-out", "held", part, os.path.join(self.brewed_dir, "bench-held-out"),
                              STEP_S["bench-disk"])
        if not ho["ok"]:
            raise NoVerdict("the disk bench failed on the brewed part's held-out load: %s" % ho["why"])
        if ho["position"] is not None:
            raise self.part_verdict("diverge", W["what_for"]("held-out", byte=ho["position"]))
        self.log("brewed held-out load: every code, every read and both final images the old driver's")
        for b in ev["disks"]:                              # the twin's boot first, then the HP's
            what = W["measures_what"](self.prov["disks"][b["disk"]]["part"], b["part"])
            if what:
                raise self.part_verdict("diverge", what)
        self.log("brewed measures: the provenance's, exactly, on both disks")
        rc, lines = self.step("rehearsal-brewed", [sys.executable, os.path.join(self.tree, "stage8", "rehearse8d.py"),
                                                   part, "--workdir", os.path.join(self.brewed_dir, "rehearsal"),
                                                   "--stick", self.stick], self.tree, STEP_S["rehearsal"])
        said = [s for s in lines if s.startswith("rehearsal: ")]
        boots = [m.groups() for m in (BOOT_RE.match(s) for s in said[:-1]) if m]
        kind, boot = self.rehearsal_end_disk(said[-1] if said else "", boots, rc)
        if kind == "none":
            raise NoVerdict("the brewed part's rehearsal gave no verdict: %s" % boot)
        if kind == "fail":
            raise self.part_verdict("diverge", W["what_for"]("rehearsal", boot=boot))
        self.log("brewed rehearsal: every boot ok")

    @staticmethod
    def rehearsal_end_disk(last, boots, rc=None):
        """What a disk rehearsal says, read from its last `rehearsal: ` line and the boots before
        it (WITNESS.md's ring 8d `<boot>`; item 20b, ruling A2): ("pass", None), ("fail", <boot>),
        or ("none", why). stage8/rehearse8d.py prints "rehearsal: PASS <s> s" and exits 0, or
        "rehearsal: FAIL <why>" and exits 1, last. A FAIL names the first boot not ok, or `start`
        if no boot ran; a FAIL with every boot ok, a PASS with a boot not ok, an exit that does not
        match the line (rc, when the witness ran the step itself), or neither line (a crash, a
        kill) is no verdict. boots: [(name, status)] by BOOT_RE, in order."""
        bad = [name for name, status in boots if status != "ok"]
        quoted = said_line(last) if last else "no rehearsal: line"
        if last.startswith(REHEARSAL_PASS) or last.startswith(REHEARSAL_FAIL):
            passed = last.startswith(REHEARSAL_PASS)
            if rc is not None and rc != (0 if passed else 1):
                return "none", "its last line does not match its exit %s: %s" % (rc, quoted)
            if passed:
                return ("none", "it said PASS with boot %s not ok" % bad[0]) if bad else ("pass", None)
            if bad:
                return "fail", bad[0]
            if boots:
                return "none", "it said FAIL with every boot ok: %s" % quoted
            return "fail", "start"
        return "none", "it printed neither PASS nor FAIL%s; its last line: %s" % (
            "" if rc is None else " (exit %s)" % rc, quoted)

    # -- 6, the disk slot: the clean check again, then tree/'s molt.py --grow disk
    def regrow_disk(self):
        """tree/'s molt.py --grow disk in json form, with --max-calls, --identity exactly as
        given, the live i8042 part from outside tree/ (read-only, for its rehearsal), and its
        germline tree/germline. Returns the regrown part's path in regrown/."""
        self.clean_check(2)
        germline = os.path.join(self.tree, "germline")
        if os.path.realpath(germline) == os.path.realpath(GERMLINE):
            raise NoVerdict("the regrow's germline would be the repo's germline/")
        argv = [sys.executable, os.path.join(self.tree, "broker", "molt.py"), "--grow", "disk",
                "--model", self.a.model, "--output-format", "json", "--germline", germline,
                "--workdir-grow", os.path.join(self.tree, "stage8", "out", "grow"),
                "--stick", self.stick, "--timeout", str(CALL_S),
                "--max-calls", str(self.max_calls), "--live-part", LIVE_PART]
        if self.a.backend_cmd:
            argv += ["--backend-cmd", self.a.backend_cmd]
        if self.a.identity is not None:
            argv += ["--identity", self.a.identity]
        # The grow's timeout is the time left: past it, the budget kills the grow's session.
        rc, lines = self.step("grow", argv, self.tree, self.deadline - time.time() + 1)
        return self.regrow_disk_outcome(rc, lines, germline)

    def regrow_disk_outcome(self, rc, lines, germline):
        """What molt.py --grow disk's exit and lines mean for the witness: the regrown part's
        path, or a Verdict (unwitnessed), or NoVerdict."""
        said = [s.strip() for s in lines if s.strip()]
        last = said_line(said[-1]) if said else "no output"
        if rc == 3:
            ref = [s for s in said if s.startswith("grow: refusing to run: ")]
            raise NoVerdict("the regrow refused to run (exit 3): %s" % (said_line(ref[-1]) if ref else last))
        if rc in (1, 2):
            # Exit 1: molt.py's `the generic stays`. Exit 2: molt.py's own no verdict, no candidate
            # reached its door or bench, nothing recorded at the key. Either is `unwitnessed` only
            # when every one of the plan's candidates was judged or spent by the frozen documents'
            # rules (grow_unfinished_disk); otherwise no verdict, and nothing in the record.
            unfinished = self.grow_unfinished_disk(lines, self.plan["candidates"], rc)
            if unfinished:
                raise NoVerdict(unfinished)
            raise self.part_verdict("unwitnessed", W["what_for"]("beats", n=self.plan["candidates"]))
        if rc != 0:
            raise NoVerdict("the regrow gave no verdict (exit %s): %s" % (rc, last))
        if not any(s == "verdict: beats" for s in said):
            raise NoVerdict("the regrow exited 0 without its verdict: beats line: %s" % last)
        found = []
        for root, _, files in os.walk(germline):
            if "part.bin" in files:
                found.append(os.path.join(root, "part.bin"))
        if len(found) != 1:
            raise NoVerdict("the regrow said beats and stored %d parts" % len(found))
        with open(found[0], "rb") as fh:
            regrown = fh.read()
        os.makedirs(self.regrown_dir)
        part = os.path.join(self.regrown_dir, "part.bin")
        with open(part, "wb") as fh:
            fh.write(regrown)
        self.log("regrown build %s, %d bytes, stored at %s, copied into regrown/"
                 % (parts.sha16(hashlib.sha256(regrown).hexdigest()), len(regrown),
                    os.path.relpath(found[0], self.run)))
        return part

    @staticmethod
    def grow_unfinished_disk(lines, candidates, rc=1):
        """After molt.py --grow disk exits 1 or 2: None when every one of the plan's candidates
        was judged or spent, so the regrow spent its candidates without a part that beats
        (WITNESS.md's ring 8d row 6); else the no-verdict reason, in plain words.

        1. Exit 1: molt.py's own `verdict: the generic stays`, with nothing after it but its
           finding line, as for i8042. Exit 2: molt.py's own `no verdict: no candidate was
           judged; the last: ...` line, and its last line `grow: nothing is recorded at the key`.
           Anything else (a traceback, a cut run) gave no verdict: the reason is its last line.
        2. It asked for every candidate the plan allows, 1 to `candidates`, each once.
        3. Each was judged: the door refused it (`candidate <n>: the door refused it: `), or the
           disk bench measured it (`bench: twin disk, ` or `bench: hp disk, ` while it is the
           current candidate; a differential, the measures or the rehearsal then spend it; item
           20b: a candidate whose rehearsal ended without its own FAIL line naming a boot not ok,
           or `start` with no boot run, judged nothing); or it was spent before the door, ending
           `no candidate: ` for a reason SPENT_DISK_RE names whole: disk.md's "Candidates" (W5), "a
           candidate that does not assemble on its call is spent"; the body's offsets, the door's
           rule; and (item 20b, ruling A4) a source the host refused for what it holds. Anything
           else (a candidate the host ended: the box, nasm missing, its timeout, a signal, a
           ValueError; a nasm that failed with no message; the backend's; the call budget's)
           judged nothing.
        4. Exit 2 means molt.py's door and bench judged none: one that did is not molt.py's exit 2,
           and gives no verdict. So an exit 2 is `unwitnessed` only when every candidate was spent
           before the door (both did not assemble, say); molt.py's no verdict covers that case
           too, and the frozen documents settle it (README, item 20)."""
        said_all = [s.strip() for s in lines if s.strip()]
        last = said_line(said_all[-1]) if said_all else "no output"
        if rc == 1:
            ends = [i for i, s in enumerate(lines) if s == GROW_STAYS]
            if not ends or not all(s.startswith(GROW_FINDING) for s in lines[ends[-1] + 1:]):
                return "the regrow gave no verdict (exit 1): %s" % last
        else:
            ends = [i for i, s in enumerate(lines) if s.startswith(GROW_NO_VERDICT)]
            if not ends or said_all[-1] != GROW_NOTHING:
                return "the regrow gave no verdict (exit %s): %s" % (rc, last)
            molt_said = said_line(lines[ends[-1]])
        asked = []
        judged, spent = set(), set()
        why = {}
        boots = {}                                     # candidate -> its rehearsal's boots, as molt.py echoed them
        crashed = {}                                   # candidate -> why its rehearsal gave no verdict (ruling A2)
        current = None
        for s in lines[:ends[-1]]:
            if DISK_BENCH_RE.match(s) and current is not None:
                judged.add(current)                    # the disk bench measured the current candidate
                continue
            if s.startswith(GROW_REHEARSAL_START) and current is not None:
                boots[current] = []
                continue
            mb = BOOT_RE.match(s)
            if mb and current in boots:
                boots[current].append(mb.groups())
                continue
            m = GROW_CAND_RE.match(s)
            if not m:
                continue
            n, said = int(m.group(1)), m.group(2)
            if said == "asking":
                asked.append(n)
                current = n
            elif said.startswith("the door refused it: "):
                judged.add(n)
            elif said.startswith("no candidate: "):
                if SPENT_DISK_RE.fullmatch(said[len("no candidate: "):]):
                    spent.add(n)
                else:
                    why[n] = said_line(said)
            elif said.startswith("the bench: "):
                why[n] = said_line(said)
            elif said.startswith(GROW_REHEARSAL_END):
                # Item 20b, ruling A2: the rehearsal spends the candidate only with its own FAIL line,
                # naming a boot not ok, or `start` with no boot run. molt.py prints every `rehearsal:`
                # line of stage8/rehearse8d.py, and its last one here, so the lines show it; its exit
                # is 1 exactly when that last line is a FAIL (rehearse8d.py's main), so molt.py needs
                # no line more.
                kind, x = Run.rehearsal_end_disk(said[len(GROW_REHEARSAL_END):], boots.get(n, []))
                if kind == "pass":                     # molt.py quotes a PASS here only when the exit was not 0
                    x = "it said PASS, yet molt.py read its exit as a failure: %s" % said_line(said)
                if kind != "fail":
                    crashed[n] = "its rehearsal in the twin gave no verdict: %s" % x
        head = "the regrow could not finish: " if rc == 1 else "the regrow gave no verdict (exit 2): %s; " % molt_said
        if rc == 2 and judged:
            return "%syet its door or bench judged candidate %s" % (head, ", ".join(str(n) for n in sorted(judged)))
        if asked != list(range(1, candidates + 1)):
            return "%sit asked for candidates %s, not 1 to %d" % (head, asked or "none", candidates)
        why.update(crashed)
        unjudged = [n for n in asked if n not in judged | spent or n in crashed]
        if not unjudged:
            return None
        return "%s%d of %d candidates not judged: %s" % (
            head, len(unjudged), len(asked),
            "; ".join("candidate %d: %s" % (n, why.get(n, "it ended without a judgement")) for n in unjudged))

    # -- 7, the disk slot: the regrown part through the disk bench on both loads
    def lines_disk(self, part):
        fr = self.driver_disk("lines-frozen", "frozen", part, os.path.join(self.regrown_dir, "bench-frozen"),
                              STEP_S["bench-disk"])
        if not fr["ok"]:
            raise NoVerdict("the disk bench failed on the regrown part: %s" % fr["why"])
        if fr["position"] is not None:
            raise self.part_verdict("diverge", W["what_for"]("lines frozen", byte=fr["position"]))
        ho = self.driver_disk("lines-held-out", "held", part, os.path.join(self.regrown_dir, "bench-held-out"),
                              STEP_S["bench-disk"])
        if not ho["ok"]:
            raise NoVerdict("the disk bench failed on the regrown part's held-out load: %s" % ho["why"])
        if ho["position"] is not None:
            raise self.part_verdict("unwitnessed", W["what_for"]("lines held-out", byte=ho["position"]))
        self.log("regrown lines: every code, every read and both final images the old driver's on both loads")

    def main(self):
        a = self.a
        self.log("")
        self.log("=== witness %s, %s, model %s ===" % (datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"), self.slot, a.model))
        try:
            try:
                self.refusals()
                self.seed_held = (a.held_out_seed if a.held_out_seed is not None
                                  else random.SystemRandom().getrandbits(32))
                if self.slot == "disk":
                    self.log("held-out seed %d, load sha256 %s" % (self.seed_held, " ".join(
                        self.dd["held_out_sha256"](self.seed_held, n) for _, n in self.dd["DISKS"])))
                else:
                    self.log("held-out seed %d, corpus sha256 %s" % (self.seed_held, W["corpus_sha256"](self.seed_held)))
                self.log("budget: %d s; the run's folder %s" % (a.budget_s, os.path.relpath(self.run, REPO)))
                if self.slot == "disk":
                    self.log("disk: identity %r (%s), the regrow's --max-calls %d, the brewed part %s"
                             % (self.identity, "a run that could reach the real backend" if self.real else "a stub run",
                                self.max_calls, os.path.relpath(os.path.abspath(a.brewed), REPO)))
                self.workspace()
                self.seed_and_stick()
                if self.slot == "disk":
                    self.brewed_checks_disk()
                    self.lines_disk(self.regrow_disk())
                else:
                    self.brewed_checks()
                    self.lines(self.regrow())
                raise self.part_verdict("agree", None)
            except (NoVerdict, Verdict):
                raise
            except Exception as exc:          # anything unforeseen is no verdict, never a wrong one
                raise NoVerdict("the witness failed: %s: %s" % (type(exc).__name__, exc))
        except NoVerdict as nv:
            # Item 20b, ruling A3: a disk run's reason is one line, cut at REASON_MAX; i8042's as before.
            return self.finish("no verdict", None, one_line(nv) if self.slot == "disk" else str(nv), None)
        except Verdict as v:
            return self.finish(v.outcome, v.slot, v.detail, v.record)

    # -- 8: the record, and the verdict last
    def finish(self, outcome, slot, detail, record):
        line, code = W["verdict_line"](outcome, slot, detail)
        if record is not None:
            with open(self.a.witness_record, encoding="utf-8") as fh:
                text = fh.read()
            new = record(W["utc_day"]())
            lines = text.split("\n")
            marks = [i for i, s in enumerate(lines) if s == W["WITNESS_FENCE"]]
            after = "\n".join(lines[:marks[1]] + [new] + lines[marks[1]:])
            W["parse_witness_record"](after)
            W["witness_append_only"]([text, after])
            with open(self.a.witness_record, "w", encoding="utf-8") as fh:
                fh.write(after)
            self.log("record: %s" % new)
        for name, secs in self.minutes:
            self.log("minutes: %s %.2f" % (name, secs / 60))
        self.log("minutes: the run %.2f" % ((time.time() - self.t0) / 60))
        self.log(line)
        return code


def next_workdir():
    root = os.path.join(OUT, "witness")
    os.makedirs(root, exist_ok=True)
    taken = [int(d) for d in os.listdir(root) if d.isdigit()]
    return os.path.join(root, str(max(taken, default=0) + 1))


def main(argv):
    ap = argparse.ArgumentParser(description="Ring 8c's witness, and ring 8d's disk slot (stage8/WITNESS.md).")
    ap.add_argument("slot")
    ap.add_argument("--model", required=True)
    ap.add_argument("--tree-tar", default=None)
    ap.add_argument("--brewed", default=None, help="default i8042's from history/; the disk's by its key")
    ap.add_argument("--provenance", default=None, help="default i8042's from history/; the disk's by its key")
    ap.add_argument("--chart", default=None, help="i8042's only (default ring 8b's HP chart)")
    ap.add_argument("--seed-record", default=None, help="default stage8/seed-record.md")
    ap.add_argument("--witness-record", default=None, help="default stage8/witness-record.md")
    ap.add_argument("--held-out-seed", type=int, default=None)
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--log", default=os.path.join(OUT, "witness.log"))
    ap.add_argument("--backend-cmd", default=None)     # the regrow's (item 13); the gate's stub
    ap.add_argument("--budget-s", type=float, default=None,
                    help="seconds a run, wall clock (default 3600 for i8042, 5400 for the disk)")
    ap.add_argument("--max-calls", type=int, default=None,
                    help="the disk slot's: the regrow's backend calls in all (W5; default disk.md's calls, at most "
                         "its candidates)")
    ap.add_argument("--identity", default=None,
                    help="the disk slot's, as molt.py --grow disk takes it: a stub run's is the twin's; a real run's, "
                         "disk.md's own, once filled")
    a = ap.parse_args(argv)
    # Item 20b: both records default as before, for every slot; whether --seed-record was given is
    # kept for the disk slot's record rule (ruling A1).
    a.seed_record_given = a.seed_record is not None
    a.seed_record = os.path.join(STAGE8, "seed-record.md") if a.seed_record is None else a.seed_record
    a.witness_record = RECORD if a.witness_record is None else a.witness_record
    if a.slot != "disk":                                # i8042's defaults, as ring 8c had them
        a.brewed = DEFAULTS["brewed"] if a.brewed is None else a.brewed
        a.provenance = DEFAULTS["provenance"] if a.provenance is None else a.provenance
        a.chart = DEFAULTS["chart"] if a.chart is None else a.chart
    if a.budget_s is None:
        a.budget_s = BUDGET_DISK_S if a.slot == "disk" else BUDGET_S
    if a.workdir is None:
        a.workdir = next_workdir()
    return Run(a).main()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
