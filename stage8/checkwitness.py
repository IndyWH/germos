"""stage8/checkwitness.py - ring 8c's acceptance checks (stage8/plan-8c.md).

Run as `python3 stage8/checkwitness.py <mode>`; it is not executable.

Modes:
  --ports          exit 1 if anything listens on 9999, 9998 or 9997 (the gate's first check)
  --records        print the SHA-256 of the two real records, which no gate run may change
  --document       test 1: WITNESS.md read cold, the record, the refusals and the budget
  --stub CAPTURE   stands in for the word `claude`: appends its argv to CAPTURE as one json
                   line and spends nothing (item 7 gives it its text and json answers)

Tests 2 to 4 are items 7 to 9. Mock and stub only: nothing here spends a token.
Every expected value comes from a run or from the frozen block, never from
arithmetic. Frozen at the ring's freeze (item 11).

What test 1 asks of broker/witness.py, besides WITNESS.md:
- the command `python3 broker/witness.py i8042 --model claude-opus-5-5` with the
  seams --tree-tar, --brewed, --provenance, --chart, --seed-record,
  --witness-record, --held-out-seed, --workdir (the run's folder, holding tree/,
  brewed/ and regrown/), --log, --backend-cmd and --budget-s (deviation 4);
- its last line of output is its verdict, and the log ends with the same line;
- every step it starts in a session of its own (A7) is logged, when it starts,
  as a line `step <name> session <sid>`, and the step's output follows;
- a refusal makes no step and no workspace, and calls no backend.

WITNESS_8C_DRAFT (deviation 5) names item 10's draft folder, which must be under
stage8/out/probe8c/draft/; the checker then runs its witness.py and logs it.
Test 4 fails while it is set.
"""

import hashlib
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
WORK = os.path.join(OUT, "gate8c")
DOC = os.path.join(HERE, "WITNESS.md")
WITNESS_RECORD = os.path.join(HERE, "witness-record.md")
SEED_RECORD = os.path.join(HERE, "seed-record.md")
HISTORY = os.path.join(REPO, "history")
BREWED = os.path.join(HISTORY, "2026-11-09-ring8b-molt-35d7499b36033b1b-part.bin")
PROVENANCE = os.path.join(HISTORY, "2026-11-09-ring8b-molt-35d7499b36033b1b-provenance.json")
CHART = os.path.join(HISTORY, "2026-11-09-ring8b-hp-serial.log")
DRAFT_ROOT = os.path.join(OUT, "probe8c", "draft")
PORTS = (9999, 9998, 9997)
SLOT = "i8042"
BUILD = "dd052b56e8cee593"
MODEL = "claude-opus-5-5"
API_NAMES = ("ANTHROPIC_API_KEY", "SOME_OTHER_API_KEY", "ANTHROPIC_AUTH_TOKEN")
PORT_FREE_S = 10                      # every witness run leaves the three ports free within this
CASE_TIMEOUT_S = 900                  # the checker's own ceiling on one witness run

# Item 3's draft generator and its two corpus hashes (A1; HANDOVER, ring 8c item 3).
DRAFT_SHA = "d8a81a1ed067a56b3e4d8edf8d527f232b9bebcce024d485f3e02450e20b03c7"
A1 = {1: "4836678b1f656fa43b4ebdf57d858878e8b8bfa3e5feb01231fa0a2f9c9a336d",
      2026112900: "891740ec0b649e7daf6397b21a3251b3e40d283dbab2a6e7132560ef796ab66c"}
SEED3_LINE = ("seed 3 0032884eeb0c5c86f110b673196f664a65eae24c734a9eac1387f8e1d108d651 "
              "65536 a6f78c3 2026-11-08 nasm 3.02")

# Test 1's budget case: a held-out seed the brewed part matches the generic on
# (item 3's sweep), and a budget that expires mid-rehearsal. PROVISIONAL until
# item 10's run sets BUDGET_S; the slack is how long past it the run may last.
HELD_OUT_SEED_T1 = 1
BUDGET_S = 60
BUDGET_SLACK_S = 30

sys.path.insert(0, HERE)


def say(line):
    print("    " + line, flush=True)


def report(problems, ok_line):
    if problems:
        for p in problems:
            print("    - " + p, flush=True)
        return False
    say(ok_line)
    return True


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ------------------------------------------------- ports and sessions -----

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
    """[] once 9997-9999 are all free, else the ports still held after `seconds`."""
    end = time.time() + seconds
    while True:
        held = held_ports()
        if not held or time.time() >= end:
            return held
        time.sleep(0.25)


def processes():
    """[(pid, session, state, comm, cmdline)] for every process /proc shows."""
    out = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open("/proc/%s/stat" % d, encoding="utf-8", errors="replace") as fh:
                stat = fh.read()
            with open("/proc/%s/cmdline" % d, "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
        except OSError:
            continue
        comm = stat[stat.index("(") + 1:stat.rindex(")")]
        rest = stat[stat.rindex(")") + 2:].split()
        out.append((int(d), int(rest[3]), rest[0], comm, cmd))
    return out


def alive_in(sessions, needle=None):
    """Live (not zombie) processes in any of the sessions, or whose command line holds needle."""
    return [(pid, sid, comm) for pid, sid, state, comm, cmd in processes()
            if state != "Z" and pid != os.getpid()
            and (sid in sessions or (needle and needle in cmd))]


def alive_within(sessions, needle=None, seconds=PORT_FREE_S):
    end = time.time() + seconds
    while True:
        left = alive_in(sessions, needle)
        if not left or time.time() >= end:
            return left
        time.sleep(0.25)


def kill_sessions(sessions, needle=None):
    for pid, _, _ in alive_in(sessions, needle):
        try:
            os.kill(pid, 9)
        except OSError:
            pass


# ------------------------------------------------------- the witness ------

def witness_path():
    """(path, None) for broker/witness.py, or item 10's draft; (None, why) if the variable is wrong."""
    d = os.environ.get("WITNESS_8C_DRAFT")
    if not d:
        return os.path.join(REPO, "broker", "witness.py"), None
    real, root = os.path.realpath(d), os.path.realpath(DRAFT_ROOT)
    if not real.startswith(root + os.sep) and real != root:
        return None, "WITNESS_8C_DRAFT is %r, not a folder under stage8/out/probe8c/draft/" % d
    return os.path.join(real, "witness.py"), None


def clean_env(extra=None, path_first=None):
    env = {k: v for k, v in os.environ.items() if "API_KEY" not in k.upper() and k != "ANTHROPIC_AUTH_TOKEN"}
    if path_first:
        env["PATH"] = path_first + os.pathsep + env.get("PATH", "")
    env.update(extra or {})
    return env


def run_witness(witness, args, env, timeout=CASE_TIMEOUT_S):
    """Runs the witness in a session of its own; returns its exit, output and time."""
    cmd = [sys.executable, witness, SLOT, "--model", MODEL] + args
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, start_new_session=True)
    timed_out = False
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        kill_sessions({p.pid})
        out, _ = p.communicate()
    left = alive_in({p.pid})
    kill_sessions({p.pid})
    return {"rc": p.returncode, "out": out, "elapsed": time.time() - t0, "timed_out": timed_out,
            "left": left, "sid": p.pid}


def last_line(text):
    lines = [s for s in (text or "").splitlines() if s.strip()]
    return lines[-1].strip() if lines else ""


STEP_RE = re.compile(r"\bstep (\S+) session (\d+)\b")
BOOT_OK_RE = re.compile(r"rehearsal: boot (r-[a-z0-9]+), [0-9.]+ s, ok\b")


# ------------------------------------------------- test 1: the documents --

def load_block():
    import parts
    text = open(DOC, encoding="utf-8").read()
    py = [b for i, b in parts._fences(parts._section(text, "Parsing it cold")) if i == "python"]
    if len(py) != 1:
        raise ValueError("WITNESS.md's 'Parsing it cold' wants one python fence, it has %d" % len(py))
    ns = {}
    exec(compile(py[0], DOC, "exec"), ns)
    return text, py[0], ns


def document_problems(text, block, ns):
    """WITNESS.md against its own block: every table, every worked example."""
    import parts
    problems = []

    def ok(cond, what):
        if not cond:
            problems.append(what)

    # A1: the generator is item 3's draft, and gives its two corpus hashes.
    ok(DRAFT_SHA in text, "WITNESS.md does not name the draft's SHA-256")
    ok("K, M = 0x15, 0x35" in block, "the block has no generator span")
    for seed, want in sorted(A1.items()):
        ok(ns["corpus_sha256"](seed) == want, "corpus_sha256(%d) is not A1's %s" % (seed, want))

    # The comparison table against TABLE, the outcomes against EXITS.
    rows = parts._rows(parts._section(text, "The comparison"), 0)
    got = [(parts._ticks(r[1])[0], parts._ticks(r[3])[0], parts._ticks(r[4])[0]) for r in rows]
    ok(got == list(ns["TABLE"]), "the comparison table is not TABLE, in order")
    ok([int(r[0]) for r in rows] == list(range(1, len(rows) + 1)), "the comparison table is not numbered from 1")
    orow = parts._rows(parts._section(text, "The outcomes"), 0)
    want = dict(ns["EXITS"], **{"diverge seed": ns["EXITS"]["diverge"]})
    ok({r[0]: int(r[2]) for r in orow} == want, "the outcomes table's exits are not EXITS")
    ok(ns["WHAT_RE"]["diverge"].fullmatch("lines held-out 7999") is None
       and ns["WHAT_RE"]["unwitnessed"].fullmatch("regrow differs held-out 7999") is not None,
       "the lines held-out row is not the owner's word on finding 9")

    ex = parts._section(text, "Worked examples")
    # The held-out corpus for two seeds.
    hrows = parts._rows(parts._section(ex, "The held-out corpus for two seeds", 3), 0)
    for r in hrows:
        seed = int(parts._ticks(r[0])[0])
        pairs = ns["held_out"](seed)
        kb = sum(1 for s, _ in pairs if s == ns["K"])
        ok([int(r[1]), int(r[2]), int(r[3])] == [len(pairs), kb, len(pairs) - kb], "the counts for seed %d" % seed)
        ok(parts._ticks(r[4])[0] == ns["corpus_sha256"](seed), "the corpus hash for seed %d" % seed)
        ok(parts._ticks(r[5])[0] == repr(pairs[:8]), "the first eight pairs for seed %d" % seed)
    ok(sorted(int(parts._ticks(r[0])[0]) for r in hrows) == sorted(A1), "the two seeds are not A1's")

    # A record parsed.
    s3 = {"n": 3, "sha256": SEED3_LINE.split()[2], "commit": "a6f78c3"}
    s4 = {"n": 4, "sha256": s3["sha256"][:-1] + "0", "commit": "a6f78c3"}
    ok(SEED3_LINE in open(SEED_RECORD, encoding="utf-8").read(), "seed 3's line is not in stage8/seed-record.md")
    ok(SEED3_LINE in parts._norm(ex), "the worked examples do not quote seed 3's line")
    D = "2026-11-29"
    agree = ns["part_line"](1, SLOT, BUILD, "agree", "-", s3, D)
    meas = ns["part_line"](2, SLOT, BUILD, "diverge", ns["measures_what"](
        {"median": 9, "worst": 17, "size": 1038}, {"median": 10, "worst": 17, "size": 1038}), s3, D)
    sf = ns["seed_form_line"](3, s4, s3["sha256"], 65536, D)
    fences = [b for i, b in parts._fences(parts._section(ex, "A record parsed", 3)) if i == ""]
    ok(len(fences) == 2 and fences[0] == "\n".join((agree, meas, sf)), "the record's three lines")
    if len(fences) == 2:
        recs = ns["parse_witness_record"]("```\n%s\n```\n" % fences[0])
        ok(fences[1] == "\n".join(repr(r) for r in recs), "the record parsed")
    ok(ns["parse_witness_record"]("```\n```\n") == [] and "An empty fence gives `[]`" in ex, "the empty fence")
    ok(ns["utc_day"](1795996799) == "2026-11-29" and ns["utc_day"](1795996800) == "2026-11-30"
       and "`utc_day(1795996799)` is `2026-11-29`" in ex and "`utc_day(1795996800)` is `2026-11-30`" in ex, "utc_day")

    # Five records refused, the fences, a history.
    bad = [agree.replace("agree -", "agree events 32"), agree.replace("witness 1", "witness 2"),
           agree.replace(D, "2026-11-31"), agree.replace(SLOT, "seed"),
           agree + "\n" + meas.replace(D, "2026-11-28")]
    rrows = parts._rows(parts._section(ex, "Five records refused", 3), 0)
    ok(len(rrows) == 5, "not five refusals")
    for b, r in zip(bad, rrows):
        try:
            ns["parse_witness_record"]("```\n%s\n```\n" % b)
            msg = None
        except ValueError as e:
            msg = str(e)
        ok(msg == parts._ticks(r[1])[0], "the refusal of %r" % r[0])
    for t in ("no fence\n", "```\n```\n```\n```\n", "```text\n```\n"):
        try:
            ns["parse_witness_record"](t)
            ok(False, "a record %r is not refused" % t)
        except ValueError as e:
            ok(str(e) == "the record must hold exactly one bare ``` fence", "the fence refusal of %r" % t)
    two, one = "```\n%s\n%s\n```\n" % (agree, meas), "```\n%s\n```\n" % agree
    try:
        ns["witness_append_only"]([two, one])
        ok(False, "a history with a line removed is not refused")
    except ValueError as e:
        ok(str(e) == "a witness line was changed or removed" and str(e) in ex, "the history refused")
    ok(ns["witness_append_only"]([one, two]) and ns["witness_append_only"]([one, one]), "the histories accepted")

    # take_allowed on eight records, and the two refusal lines.
    trows = parts._rows(parts._section(ex, "take_allowed on eight records", 3), 0)
    ok(len(trows) == 8, "not eight take cases")
    refusals = {}
    for r in trows:
        lines = parts._ticks(r[1]) if r[1] != "nothing" else []
        recs = ns["parse_witness_record"]("```\n%s```\n" % "".join(x + "\n" for x in lines))
        ok(parts._ticks(r[2])[0] == repr(ns["take_allowed"](recs, SLOT, BUILD)), "take_allowed: %s" % r[0])
        ok(parts._ticks(r[3])[0] == str(ns["undo_line"](recs, SLOT, BUILD)), "undo_line: %s" % r[0])
        refusals[r[0]] = ns["take_refusal"](recs, SLOT, BUILD)
        if ns["take_allowed"](recs, SLOT, BUILD):
            ok(refusals[r[0]] is None, "a refusal where the take is allowed: %s" % r[0])
    tf = [b for i, b in parts._fences(parts._section(ex, "take_allowed on eight records", 3)) if i == ""]
    ok(tf == [refusals.get("none"), refusals.get("agree then a seed-form line")], "the two take_refusal lines")

    # The verdict lines.
    vrows = parts._rows(parts._section(ex, "The verdict lines", 3), 0)
    ok(len(vrows) == 12, "not twelve verdict lines")
    for r in vrows:
        cell = parts._ticks(r[0])[0]
        if "<seed4's sha256>" in cell:
            args = ("diverge", "seed", s4["sha256"] + " " + s3["sha256"])
        else:
            args = tuple(q if q else None for q, _ in re.findall(r'"([^"]*)"|(None)', cell))
        line, code = ns["verdict_line"](*args)
        ok(parts._ticks(r[1])[0] == line and int(r[2]) == code, "the verdict line for %r" % (args,))
        ok(ns["parse_verdict"](line)[3] == code, "parse_verdict of %r" % line)
    for badv in ("witness: agree i8042 -", "witness: diverge i8042 lines held-out 7999",
                 "witness: agree seed dd052b56e8cee593", "witness: diverge i8042 events"):
        try:
            ns["parse_verdict"](badv)
            ok(False, "parse_verdict takes %r" % badv)
        except ValueError as e:
            ok(str(e) == "not a verdict line: %r" % badv, "parse_verdict's message for %r" % badv)
    ok(ns["what_for"]("events", byte=32) == "events 32" and ns["what_for"]("rehearsal", boot="r-live1")
       == "rehearsal r-live1" and ns["what_for"]("beats", n=2) == "no candidate beats in 2", "what_for")
    return problems


def record_problems(ns):
    """stage8/witness-record.md by WITNESS.md's rules: it parses, and it is append-only
    against its own history, read at the repo root."""
    import parts
    rel = os.path.relpath(WITNESS_RECORD, REPO)
    problems = []
    work = open(WITNESS_RECORD, encoding="utf-8").read()
    try:
        recs = ns["parse_witness_record"](work)
    except ValueError as exc:
        return ["stage8/witness-record.md does not parse: %s" % exc], None
    versions = [parts.git("show", "%s:%s" % (c, rel))[1] + "\n"
                for c in parts.git("log", "--format=%H", "--reverse", "--", rel)[1].split()]
    if not versions or versions[-1].strip() != work.strip():
        versions.append(work)
    try:
        ns["witness_append_only"](versions)
    except ValueError as exc:
        problems.append("stage8/witness-record.md against its history: %s" % exc)
    return problems, recs


# --------------------------------------------------- test 1: the cases ----

def tracked_files():
    """The working copy as a commit would hold it: tracked files and untracked ones git does
    not ignore, without history/."""
    import parts
    rc, out = parts.git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if rc:
        raise ValueError("git ls-files failed at the repo root")
    return [p for p in out.split("\0") if p and not p.startswith("history/")]


def make_tree_tar(path, extra=None):
    """A tar of the working copy without history/ (the gate runs before commits), plus
    planted members: {name: bytes}, or None for a folder."""
    with tarfile.open(path, "w") as tf:
        for rel in sorted(set(tracked_files())):
            full = os.path.join(REPO, rel)
            if os.path.lexists(full):
                tf.add(full, arcname=rel, recursive=False)
        for name, data in sorted((extra or {}).items()):
            info = tarfile.TarInfo(name)
            info.mtime = int(time.time())
            if data is None:
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                tf.addfile(info)
            else:
                info.size, info.mode = len(data), 0o644
                tf.addfile(info, io.BytesIO(data))


def planted_inputs(t1):
    """Each planted input, built from the real one; returns their paths."""
    p = {}
    p["tree"] = os.path.join(t1, "tree-clean.tar")
    make_tree_tar(p["tree"])
    p["tree-germline"] = os.path.join(t1, "tree-germline.tar")
    make_tree_tar(p["tree-germline"], {"germline": None, "germline/i8042": None})
    p["tree-part.bin"] = os.path.join(t1, "tree-part-bin.tar")
    make_tree_tar(p["tree-part.bin"], {"plans/parts/part.bin": open(BREWED, "rb").read()})
    fake = os.path.join(t1, "fakebin")
    os.makedirs(fake)
    with open(os.path.join(fake, "nasm"), "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\necho 'NASM version 3.01 compiled on Nov 29 2026'\n")
    os.chmod(os.path.join(fake, "nasm"), 0o755)
    p["fakebin"] = fake
    text = open(SEED_RECORD, encoding="utf-8").read()
    if SEED3_LINE not in text:
        raise ValueError("seed 3's line is not in the seed record")
    edited = SEED3_LINE.replace("d651 ", "d650 ")
    p["seed-edited"] = os.path.join(t1, "seed-record.edited.md")
    with open(p["seed-edited"], "w", encoding="utf-8") as fh:
        fh.write(text.replace(SEED3_LINE, edited))
    prov = json.load(open(PROVENANCE, encoding="utf-8"))
    prov["plan_sha256"] = hashlib.sha256(b"another plan").hexdigest()
    p["provenance-plan"] = os.path.join(t1, "provenance.plan.json")
    with open(p["provenance-plan"], "w", encoding="utf-8") as fh:
        json.dump(prov, fh, indent=2)
    part = bytearray(open(BREWED, "rb").read())
    part[-1] ^= 0x01
    p["brewed-other"] = os.path.join(t1, "part.other.bin")
    with open(p["brewed-other"], "wb") as fh:
        fh.write(bytes(part))
    return p


def case_args(cdir, inputs, over):
    """The seams for one case: the real inputs, scratch records, a fresh run folder."""
    os.makedirs(cdir)
    seed_rec = os.path.join(cdir, "seed-record.md")
    shutil.copyfile(SEED_RECORD, seed_rec)
    rec = os.path.join(cdir, "witness-record.md")
    shutil.copyfile(WITNESS_RECORD, rec)
    a = {"--tree-tar": inputs["tree"], "--brewed": BREWED, "--provenance": PROVENANCE, "--chart": CHART,
         "--seed-record": seed_rec, "--witness-record": rec, "--held-out-seed": str(HELD_OUT_SEED_T1),
         "--workdir": os.path.join(cdir, "run"), "--log": os.path.join(cdir, "witness.log"),
         "--backend-cmd": "%s %s --stub %s" % (sys.executable, os.path.abspath(__file__),
                                               os.path.join(cdir, "stub.jsonl"))}
    a.update(over)
    return a, [x for k, v in a.items() for x in (k, v)]


def common_problems(res, a, ns, rec_before):
    """What every no-verdict run must show: exit 3, the verdict last, the log ending with
    it, no stub call, the scratch record unchanged, nothing left, the ports free."""
    p = []
    last = last_line(res["out"])
    if res["timed_out"]:
        p.append("the run did not end within %d s" % CASE_TIMEOUT_S)
    if res["rc"] != 3:
        p.append("exit %s, not 3; it said %r" % (res["rc"], res["out"][-300:]))
    try:
        if ns["parse_verdict"](last)[0] != "no verdict":
            p.append("the last line is not a no verdict: %r" % last)
    except ValueError:
        p.append("the last line is not a verdict line: %r" % last)
    log = open(a["--log"], encoding="utf-8", errors="replace").read() if os.path.exists(a["--log"]) else None
    if log is None:
        p.append("no log at --log")
    elif last_line(log) != last:
        p.append("the log does not end with the verdict line: %r" % last_line(log))
    stub = a["--backend-cmd"].split()[-1]
    if os.path.exists(stub):
        p.append("the backend was called %d times" % len(open(stub, encoding="utf-8").read().splitlines()))
    if open(a["--witness-record"], "rb").read() != rec_before:
        p.append("a no-verdict run changed the scratch witness record")
    if res["left"]:
        p.append("the witness's own session left %r" % res["left"])
    held = ports_free_within()
    if held:
        p.append("ports %s still held %d s after the run" % (held, PORT_FREE_S))
    return p, last, log or ""


REFUSALS = (
    # (name, the word(s) its <why> must hold, where it is refused, what is planted)
    ("ANTHROPIC_API_KEY set", ["ANTHROPIC_API_KEY"], "start", {"env": {"ANTHROPIC_API_KEY": "not-a-real-key"}}),
    ("SOME_OTHER_API_KEY set", ["SOME_OTHER_API_KEY"], "start", {"env": {"SOME_OTHER_API_KEY": "not-a-real-key"}}),
    ("ANTHROPIC_AUTH_TOKEN set", ["ANTHROPIC_AUTH_TOKEN"], "start", {"env": {"ANTHROPIC_AUTH_TOKEN": "not-a-real-key"}}),
    ("a nasm that says 3.01, first on PATH", ["nasm", "3.01", "3.02"], "start", {"path": "fakebin"}),
    ("the seed record's last line edited", ["seed record"], "start", {"args": {"--seed-record": "seed-edited"}}),
    ("port 9999 held", ["9999"], "start", {"hold": 9999}),
    ("a provenance with another plan hash", ["plan hash"], "start", {"args": {"--provenance": "provenance-plan"}}),
    ("a brewed part whose hash differs from its provenance", ["brewed part", "provenance"], "start",
     {"args": {"--brewed": "brewed-other"}}),
    ("a tree holding germline/", ["germline"], "clean", {"args": {"--tree-tar": "tree-germline"}}),
    ("a tree holding part.bin", ["part.bin"], "clean", {"args": {"--tree-tar": "tree-part.bin"}}),
)
NASM_LINE_WORDS = ("stage8/mknasm.sh",)       # the plain line names the private NASM's builder


def run_refusal(witness, ns, t1, inputs, i, name, words, where, plant):
    cdir = os.path.join(t1, "case%02d" % i)
    over = {k: (inputs[v] if v in inputs else v) for k, v in plant.get("args", {}).items()}
    a, argv = case_args(cdir, inputs, over)
    rec_before = open(a["--witness-record"], "rb").read()
    env = clean_env(plant.get("env"), inputs[plant["path"]] if "path" in plant else None)
    holder = None
    if "hold" in plant:
        holder = socket.socket()
        holder.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        holder.bind(("127.0.0.1", plant["hold"]))
        holder.listen(1)
    try:
        res = run_witness(witness, argv, env)
    finally:
        if holder:
            holder.close()
    p, last, log = common_problems(res, a, ns, rec_before)
    why = last[len("witness: no verdict "):] if last.startswith("witness: no verdict ") else ""
    for w in words:
        if w not in why:
            p.append("the refusal does not name %r: %r" % (w, last))
    if "path" in plant:
        for w in NASM_LINE_WORDS:
            if w not in res["out"]:
                p.append("the output does not name %s" % w)
    if STEP_RE.search(log) or STEP_RE.search(res["out"]):
        p.append("a step was started before the refusal")
    run = a["--workdir"]
    made = [d for d in ("tree", "brewed", "regrown") if os.path.exists(os.path.join(run, d))]
    if where == "start" and made:
        p.append("a refusal before anything is made made %s" % made)
    if where == "clean":
        if [d for d in made if d != "tree"]:
            p.append("the clean check's refusal made %s" % made)
        if os.path.exists(os.path.join(run, "tree", "seed")):
            p.append("the seed was rebuilt before the clean check refused")
    ok = report(["%s: %s" % (name, x) for x in p], "%s: %s, exit 3, %.1f s" % (name, last, res["elapsed"]))
    return ok


def run_budget(witness, ns, t1, inputs):
    """--budget-s expires mid-rehearsal: no verdict budget, the step's session gone (A7),
    the ports free within 10 s (A5), the rehearsal seen started in the log (A6)."""
    cdir = os.path.join(t1, "budget")
    a, argv = case_args(cdir, inputs, {"--budget-s": str(BUDGET_S)})
    rec_before = open(a["--witness-record"], "rb").read()
    res = run_witness(witness, argv, clean_env())
    p, last, log = common_problems(res, a, ns, rec_before)
    if last != "witness: no verdict budget":
        p.append("the last line is %r, not 'witness: no verdict budget'" % last)
    if res["elapsed"] > BUDGET_S + BUDGET_SLACK_S:
        p.append("the run took %.1f s on a budget of %d s" % (res["elapsed"], BUDGET_S))
    lines = log.splitlines()
    at = max((i for i, s in enumerate(lines) if s.strip() == last), default=len(lines)) if last else len(lines)
    before = lines[:at]
    steps = [(m.group(1), int(m.group(2))) for m in (STEP_RE.search(s) for s in before) if m]
    rehearsal = [s for s in steps if "rehearsal" in s[0]]
    boots = [m.group(1) for m in (BOOT_OK_RE.search(s) for s in before) if m]
    if not rehearsal:
        p.append("the log names no rehearsal step before the verdict: steps %r" % steps)
    if not boots:
        p.append("the log shows no rehearsal boot ok before the verdict: the budget did not fall mid-rehearsal")
    if any("rehearsal: PASS" in s or "rehearsal: FAIL" in s for s in before):
        p.append("the rehearsal finished before the budget: it must expire mid-rehearsal")
    sessions = {sid for _, sid in steps}
    left = alive_within(sessions, needle=a["--workdir"])
    if left:
        p.append("processes of the steps' sessions, or holding the run's folder, are left: %r" % left)
        kill_sessions(sessions, needle=a["--workdir"])
    return report(["the budget: %s" % x for x in p],
                  "the budget, %d s: %s after %.1f s, the rehearsal killed after %s, steps %s, no process of "
                  "their sessions left, the ports free" % (BUDGET_S, last, res["elapsed"], ", ".join(boots),
                                                           ", ".join(n for n, _ in steps)))


def run_document():
    held = held_ports()
    if held:
        say("ports %s are held; test 1 runs alone" % held)
        return 1
    witness, why = witness_path()
    if why:
        say(why)
        return 1
    if os.environ.get("WITNESS_8C_DRAFT"):
        say("the draft: %s (WITNESS_8C_DRAFT)" % witness)
    real_before = {p: sha256_file(p) for p in (SEED_RECORD, WITNESS_RECORD)}
    t1 = os.path.join(WORK, "t1")
    shutil.rmtree(t1, ignore_errors=True)
    os.makedirs(t1)
    try:
        text, block, ns = load_block()
    except (OSError, ValueError, SyntaxError) as exc:
        say("WITNESS.md does not read cold: %s" % exc)
        return 1
    if not report(document_problems(text, block, ns),
                  "WITNESS.md read cold: the comparison table is TABLE, the outcomes EXITS, the generator gives A1's "
                  "two corpus hashes, and every worked example is reproduced from its own block"):
        return 1
    problems, recs = record_problems(ns)
    if not report(problems, "stage8/witness-record.md parses (%s) and is append-only against its history"
                  % ("%d lines" % len(recs) if recs is not None else "-")):
        return 1
    fails = 0
    if not os.path.exists(witness):
        say("there is no %s yet (plan item 12 writes it); every case below fails on it"
            % os.path.relpath(witness, REPO))
        fails += 1
    inputs = planted_inputs(t1)
    for i, (name, words, where, plant) in enumerate(REFUSALS, 1):
        if not run_refusal(witness, ns, t1, inputs, i, name, words, where, plant):
            fails += 1
    if not run_budget(witness, ns, t1, inputs):
        fails += 1
    for path, sha in real_before.items():
        if sha256_file(path) != sha:
            say("test 1 changed the real %s" % os.path.relpath(path, REPO))
            fails += 1
    if fails:
        return 1
    shutil.rmtree(t1, ignore_errors=True)
    return 0


# ----------------------------------------------------------- the stub -----

def run_stub(argv):
    """Stands in for `claude`: records its argv, and answers nothing yet (item 7)."""
    if not argv:
        return 2
    with open(argv[0], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(argv[1:]) + "\n")
    return 1


def run_ports():
    held = held_ports()
    for p in held:
        print("  something is already listening on 127.0.0.1:%d." % p)
    if held:
        print("  The gate talks only to its own mocks, stubs and twins. Stop it, then run this again.")
        return 1
    return 0


def run_records():
    for path in (SEED_RECORD, WITNESS_RECORD):
        print("%s %s" % (sha256_file(path), os.path.relpath(path, REPO)))
    return 0


def main(argv):
    if argv[:1] == ["--stub"]:
        return run_stub(argv[1:])
    modes = {"--ports": run_ports, "--records": run_records, "--document": run_document}
    if len(argv) != 1 or argv[0] not in modes:
        say("usage: checkwitness.py --ports | --records | --document | --stub CAPTURE ...")
        return 1
    os.makedirs(WORK, exist_ok=True)
    return modes[argv[0]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
