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
"""

import argparse
import contextlib
import datetime
import hashlib
import io
import json
import os
import random
import re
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
CALL_S = 900                    # per claude -p call, passed to molt.py --grow --timeout
STEP_S = {"seed": 600, "stick": 120, "door": 60, "bench": 300, "rehearsal": 1200}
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

    # -- 1: the refusals, before anything is made
    def refusals(self):
        a = self.a
        keys = sorted(k for k in os.environ if "API_KEY" in k.upper() or k == "ANTHROPIC_AUTH_TOKEN")
        if keys:
            raise NoVerdict("an API key is set: %s" % ", ".join(keys))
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
                self.log("held-out seed %d, corpus sha256 %s" % (self.seed_held, W["corpus_sha256"](self.seed_held)))
                self.log("budget: %d s; the run's folder %s" % (a.budget_s, os.path.relpath(self.run, REPO)))
                self.workspace()
                self.seed_and_stick()
                self.brewed_checks()
                self.lines(self.regrow())
                raise self.part_verdict("agree", None)
            except (NoVerdict, Verdict):
                raise
            except Exception as exc:          # anything unforeseen is no verdict, never a wrong one
                raise NoVerdict("the witness failed: %s: %s" % (type(exc).__name__, exc))
        except NoVerdict as nv:
            return self.finish("no verdict", None, str(nv), None)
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
    ap = argparse.ArgumentParser(description="Ring 8c's witness (stage8/WITNESS.md).")
    ap.add_argument("slot")
    ap.add_argument("--model", required=True)
    ap.add_argument("--tree-tar", default=None)
    ap.add_argument("--brewed", default=DEFAULTS["brewed"])
    ap.add_argument("--provenance", default=DEFAULTS["provenance"])
    ap.add_argument("--chart", default=DEFAULTS["chart"])
    ap.add_argument("--seed-record", default=os.path.join(STAGE8, "seed-record.md"))
    ap.add_argument("--witness-record", default=os.path.join(STAGE8, "witness-record.md"))
    ap.add_argument("--held-out-seed", type=int, default=None)
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--log", default=os.path.join(OUT, "witness.log"))
    ap.add_argument("--backend-cmd", default=None)     # the regrow's (item 13); the gate's stub
    ap.add_argument("--budget-s", type=float, default=BUDGET_S)
    a = ap.parse_args(argv)
    if a.workdir is None:
        a.workdir = next_workdir()
    return Run(a).main()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
