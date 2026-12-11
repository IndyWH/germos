"""stage8/checkwitness.py - ring 8c's acceptance checks (stage8/plan-8c.md).

Run as `python3 stage8/checkwitness.py <mode>`; it is not executable.

Modes:
  --ports          exit 1 if anything listens on 9999, 9998 or 9997 (the gate's first check)
  --records        print the SHA-256 of the two real records, which no gate run may change
  --document       test 1: WITNESS.md read cold, the record, the refusals and the budget
  --agree          test 2: the agree run, the regrow through the stub in json form, and
                   the stub's text form through ring 8b's molt.py --grow
  --planted        test 3: the planted divergences (a) to (h), each caught and named
  --take           test 4, the take gate: hp-day.py --twin against a replay of the HP's chart
                   of 9 November, started only by the start rule, in five cases
  --cage           test 4, the cage: the new frozen paths, the hook's verdicts, the payload
                   table, WITNESS_8C_DRAFT unset (test-8c.sh then runs ring 8b's whole gate)
  --stub CAPTURE   stands in for the word `claude`: appends its argv to CAPTURE as one json
                   line and spends nothing. If CAPTURE.answers.json exists, call k prints
                   answer k (the last answer again past the end) as the CLI would: the
                   source as text, or with --output-format json one json object with the
                   keys of ring 8c item 4's real call, the source in `result` and the
                   answer's `usage`; exit 0. Without it, it prints nothing and exits 1.

Mock, stub and replay only: nothing here spends a token, and nothing reaches the HP.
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

What test 2 asks of it, besides (lines are searched for anywhere in the log, in this order):
- `held-out seed <N>, corpus sha256 <64 hex>`, the seed it was given and the block's hash;
- `seed <n> rebuilt: <sha256> <bytes> bytes, matches its line` for the current seed (the
  seed record's last line; W4, ring 8d), and the rebuilt EFI left at
  tree/seed/<n>/stage8/out/BOOTX64.EFI;
- the clean stick at tree/stage8/out/stick.img, holding that EFI (ring 7c's check_stick);
- `brewed frozen corpus: median <m> worst <w> size <s>`, equal to the provenance's;
- a step named with `rehearsal`, then tree/'s `rehearsal: PASS` line passed through;
- `clean check 2: passes`, then a step named with `grow` (tree/'s molt.py --grow with
  --output-format json and --model claude-opus-5-5), its `candidate <n> round <r>: tokens
  ...` lines passed through, and its `rehearsal: PASS`: two PASS lines in all;
- the regrown build's sha16 named, its part stored once under tree/germline/, and no
  __pycache__ anywhere in tree/ (A8);
- one part-form `agree` line appended to --witness-record, nothing else changed.

What test 3 asks of it, besides (each planted case is one run at test 2's held-out seed):
- the verdict of WITNESS.md's first failing check as its last line and the log's, with its
  exit, and exactly one line appended to --witness-record: the part form naming the
  brewed build given by --brewed, or for (g) the seed form;
- (a), (b), (d): stopped at the brewed part's bench checks, with brewed/ made and no
  rehearsal; (c): a step named with `rehearsal`, and no `rehearsal: PASS`. In all four
  and (g), no grow step, no `clean check 2`, no regrown/ and no tree/germline/;
- (d) and (f): the `held-out seed <N>, corpus sha256 <hash>` line, as in test 2;
- (e) and (f): the brewed part's `rehearsal: PASS`, then `clean check 2: passes` once,
  then a grow step; each answer assembles, so one round line per candidate (two for (e),
  `the generic stays` stores no part; one for (f), its part stored once under
  tree/germline/, named in the log, and a second `rehearsal: PASS`), regrown/ made for (f);
- (g): the record's last line, a planted line after the current seed naming the current
  seed's commit and date with a wrong hash, rebuilt at tree/seed/<n>/ (the rebuild goes
  into tree/seed/<n>/ for the line it rebuilds; item 10), then no brewed/, no regrown/, no brewed check, no
  rehearsal or grow step; after the run take_allowed says no for the live build, which an
  earlier agree line allowed, and undo_line says nothing;
- (h): the brewed part with bit 0 of its body's first byte flipped and the header not rehashed
  (A10, from the freeze review), with its own provenance and chart: `witness: diverge i8042
  door`, brewed/ made, no bench (no `brewed frozen corpus` line, and no candidate.bin, corpus.dat
  or bench.log anywhere in the run's folder), no rehearsal step and no grow;
- for (a)-(d), (g) and (h) the stub is never called; every call it gets is json with the model.

What test 4 asks of stage8/hp-day.py (WITNESS.md, "The take gate"):
- the option `--witness-record FILE`; the checker always names a scratch record under stage8/out/;
- at preflight, when the block's take_allowed says no for the germline's part: the block's
  take_refusal line, printed bare or after `day: `, then `Nothing was started.` as the last line,
  exit 1, and the serial line never opened;
- the same at preflight for a record whose last line for the build is a part-form `diverge`, and
  then the block's undo_line once too; and for `agree` followed by a seed-form line, where the
  undo line is never printed (A10, the freeze review of item 11);
- just before it sends `germos molt take i8042`, after the word take was typed, the record read
  again as it is at that moment; when take_allowed says no, the block's take_refusal line once,
  no take sent, nothing more sent, and a non-zero exit;
- when it says yes, the day of 9 November unchanged: every order of the chart sent in its order,
  the take once, all seven boots, exit 0, and its --log read by parts.py --serial exactly as the
  HP's own chart is read;
- the witness record is never written by the day.

The start rule (ruling 7; ORCHESTRATION.md, from the ring 8c plan review): this checker starts
hp-day.py only through run_day, which refuses, before anything is spawned, every start but one:
stage8/hp-day.py (or item 10's draft of it), with --twin naming a unix socket the checker itself
is serving under stage8/out/ (the replay), no port, and its --log, --germline and
--witness-record under stage8/out/. The day runs in a session of its own; a timeout kills the
whole session (A5, A7), and the three ports must be free within 10 s after every day. The word
take is piped into its stdin only when the day asks for it. The checker never opens a serial
port and never connects to 9995.

The replay (chart_script, Replay) serves the HP's own lines from
history/2026-11-09-ring8b-hp-serial.log: each order the day sends must be the chart's next order,
and is answered with the HP's lines that followed it there, the pauses kept up to 0.3 s. A poll
whose whole answer repeats the poll before it byte for byte is served once, since the day acts on
what it reads and not on how often; this keeps the day to minutes. Case 2's diverge line is
written to its scratch record as the replay serves boot 4's first line.

WITNESS_8C_DRAFT (deviation 5) names item 10's draft folder, which must be under
stage8/out/probe8c/draft/; the checker then runs its witness.py, or for test 4's take cases its
hp-day.py, and logs it. Test 4's cage fails while it is set.
"""

import ast
import datetime
import hashlib
import io
import json
import os
import re
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tarfile
import threading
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
# (item 3's sweep), and a budget that expires mid-rehearsal. Item 10's draft run
# (30 November 2026) started the brewed part's rehearsal at 7.9 s and saw r-shadow
# ok at 38.7 s, r-live1 ok at 103.3 s and its PASS at 192.3 s: 70 s falls inside
# r-live1, about 31 s after the last boot before it and 33 s before its end. The
# slack is how long past the budget the run may last.
HELD_OUT_SEED_T1 = 1
BUDGET_S = 70
BUDGET_SLACK_S = 30

# Test 2's fixed held-out seed (ruling 2), chosen at item 10 from item 3's sweep: at
# 2026112900 the brewed part and fast both match the generic, and the 8,000 drop of (d) and
# (f) is caught (at byte 7999). It is also WITNESS.md's second worked example.
HELD_OUT_SEED_T2 = 2026112900
SEED3 = dict(zip(("n", "sha256", "bytes", "commit"), (3, SEED3_LINE.split()[2], int(SEED3_LINE.split()[3]),
                                                       SEED3_LINE.split()[4])))


def current_seed():
    """The seed a witness run rebuilds: the seed record's last line, by SEED.md's own
    parse_seed_record and current_seed (W4, ring 8d's planned freeze opening). Seed 3's
    line stays SEED3_LINE for WITNESS.md's worked examples, which quote it."""
    import parts
    return parts.current_seed(parts.parse_seed_record(open(SEED_RECORD, encoding="utf-8").read()))


FAST_ASM = os.path.join(HERE, "fixtures", "i8042-fast.asm")
PLAN_MD = os.path.join(REPO, "plans", "parts", "i8042.md")
MOLT_PY = os.path.join(REPO, "broker", "molt.py")
GROW_TIMEOUT_S = 900                  # the checker's ceiling on ring 8b's grow through the stub
# The stub's first answer, which does not assemble (deviation 13); the backend's retry
# prompt then carries the assembler's words.
BAD_SOURCE = "bits 64\ndefault rel\n        movq    xmm9, [no_such_label]\n"
ASSEMBLER_SAID = "The assembler rejected the last source"

# Test 3, the planted parts. Its held-out seed is test 2's: item 10 chooses the one seed where
# the brewed part and fast both match the generic and (d) and (f) are each caught.
HELD_OUT_SEED_T3 = HELD_OUT_SEED_T2
SLOW_ASM = os.path.join(HERE, "fixtures", "i8042-slow.asm")
GENERIC_BIN = os.path.join(HERE, "fixtures", "i8042-good.bin")
MAP_HEAD = b"\x00\x1b1234567890-=\x08\x09qwertyuiop[]"   # how the generic's 128-byte scan1_map begins
MAP_LEN = 128
SWAP = (0x10, 0x11)                   # (a): the make codes whose map entries are swapped
PLANTED_MEDIAN = 9                    # (b): the provenance's median, the real part unchanged
B_WHAT = "measures 9 10"              # (b): the owner's word of 29 November 2026 (deviation 3)
DROP_AT = 8000                        # (d), (f): the first call the wrapper drops (item 3.5)
REHEARSAL_MOST = 1644                 # item 3.5: the most bytes one rehearsal boot fed a part (r-sitting)
C_BOOT = "r-live1"                    # (c): the first boot not ok with jmp $ at init (item 3.8)
BENCH_SCRATCH = ("candidate.bin", "corpus.dat", "bench.log")   # (h): the files a bench boot writes (bench.py)

# The CLI's json, as ring 8c item 4's one real call printed it: one object, not a list,
# with these keys in this order (HANDOVER, ring 8c item 4).
CLI_JSON_KEYS = ("duration_api_ms", "stop_reason", "session_id", "total_cost_usd", "usage", "modelUsage",
                 "permission_denials", "terminal_reason", "fast_mode_state", "fast_mode_disabled_reason",
                 "subagent_stats", "safety_stops", "is_error", "num_turns", "subtype", "api_error_status",
                 "result", "ttft_ms", "type", "duration_ms", "uuid", "ttft_stream_ms", "time_to_request_ms",
                 "first_content_frame_ms", "queued_turn_count", "result_index")
# Round 1's usage is item 4's real call's, field for field; round 2's is the stub's own,
# other numbers in the same shape, so the two rounds' lines can be told apart.
STUB_USAGE = (
    {"cache_creation": {"ephemeral_1h_input_tokens": 1765, "ephemeral_5m_input_tokens": 0},
     "cache_creation_input_tokens": 1765, "cache_read_input_tokens": 0, "fallback_credit": None,
     "inference_geo": "global", "input_tokens": 2, "iterations": [], "output_tokens": 4,
     "output_tokens_details": {"thinking_tokens": 0},
     "server_tool_use": {"web_fetch_requests": 0, "web_search_requests": 0},
     "service_tier": "standard", "speed": "standard"},
    {"cache_creation": {"ephemeral_1h_input_tokens": 2318, "ephemeral_5m_input_tokens": 0},
     "cache_creation_input_tokens": 2318, "cache_read_input_tokens": 1765, "fallback_credit": None,
     "inference_geo": "global", "input_tokens": 3, "iterations": [], "output_tokens": 1406,
     "output_tokens_details": {"thinking_tokens": 0},
     "server_tool_use": {"web_fetch_requests": 0, "web_search_requests": 0},
     "service_tier": "standard", "speed": "standard"},
)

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


# ------------------------------------------------------ test 2: agree -----

def flat_source(asm_path):
    """A ring 8b fixture in flat-body form, from its own .asm: the text from `bits 64` on, with
    the 96-byte header (from `part:` to its `times 96` pad) replaced by the three offsets a
    grown body begins with. The host adds the header, as for a real grow."""
    lines = open(asm_path, encoding="utf-8").read().splitlines()
    start = [i for i, s in enumerate(lines) if s.strip() == "bits 64"]
    head = [i for i, s in enumerate(lines) if re.fullmatch(r"part:\s*", s)]
    pad = [i for i, s in enumerate(lines) if re.fullmatch(r"\s*times\s+96 - \(\$ - part\) db 0\s*", s)]
    if len(start) != 1 or len(head) != 1 or len(pad) != 1 or not start[0] < head[0] < pad[0]:
        raise ValueError("%s has not one bits 64 line, one header and one pad, in that order"
                         % os.path.basename(asm_path))
    flat = lines[start[0]:head[0]] + ["        dd      init, byte_entry, health"] + lines[pad[0] + 1:]
    return "\n".join(flat) + "\n"


def flat_fast_source():
    """Ring 8b's fast in flat-body form (test 2's regrow)."""
    return flat_source(FAST_ASM)


def expected_regrow(t2):
    """(source, flat body, part, problems): the flat source assembled by nasm here, and the
    part ring 8b's grow path makes of candidate 1's body, by PARTS.md's own header."""
    import parts
    src = flat_fast_source()
    asm, out = os.path.join(t2, "flat-fast.asm"), os.path.join(t2, "flat-fast.body")
    with open(asm, "w", encoding="utf-8") as fh:
        fh.write(src)
    r = subprocess.run(["nasm", "-f", "bin", asm, "-o", out], capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        return src, None, None, ["nasm does not assemble the flat fast: %s" % r.stderr.strip()]
    body = open(out, "rb").read()
    offs = [int.from_bytes(body[k:k + 4], "little") for k in (0, 4, 8)]
    part = parts.part_header(SLOT, "grown1", body, *(o + 96 for o in offs)) + body
    try:
        name = parts.check_part(part, SLOT)["name"]
    except ValueError as exc:
        return src, body, part, ["the flat fast, wrapped, fails the door: %s" % exc]
    p = [] if name == "grown1" else ["the wrapped flat fast is named %r" % name]
    if hashlib.sha256(part).hexdigest()[:16] == BUILD:
        p.append("the flat fast's build is the brewed part's")
    return src, body, part, p


def write_answers(capture, src):
    """The stub's two answers for one capture: round 1 does not assemble, round 2 is src."""
    with open(capture + ".answers.json", "w", encoding="utf-8") as fh:
        json.dump({"answers": [{"source": BAD_SOURCE, "usage": STUB_USAGE[0]},
                               {"source": src, "usage": STUB_USAGE[1]}]}, fh, indent=1)


def stub_cmd(capture):
    return "%s %s --stub %s" % (sys.executable, os.path.abspath(__file__), capture)


def tokens_text(u):
    return "tokens in %d out %d cache-read %d cache-write %d" % (
        u["input_tokens"], u["output_tokens"], u["cache_read_input_tokens"], u["cache_creation_input_tokens"])


def calls_of(capture):
    if not os.path.exists(capture):
        return []
    return [json.loads(s) for s in open(capture, encoding="utf-8").read().splitlines() if s.strip()]


def flags_ok(a, fmt):
    """One call's flags: -p, no tools, the format, the model."""
    flags = a[:a.index("--")] if "--" in a else a

    def val(flag):
        return flags[flags.index(flag) + 1] if flag in flags[:-1] else None
    return flags[:1] == ["-p"] and val("--tools") == "" and val("--output-format") == fmt and val("--model") == MODEL


def call_problems(calls, fmt, label):
    """Two calls for candidate 1: -p, no tools, the format, the model; the second prompt
    carries the assembler's words and the first does not."""
    p = []
    if len(calls) != 2:
        return ["%s: the stub was called %d times, not twice (candidate 1, rounds 1 and 2)" % (label, len(calls))]
    for r, a in enumerate(calls, 1):
        if not flags_ok(a, fmt):
            p.append("%s: call %d's flags are not -p, --tools '', --output-format %s, --model %s: %r"
                     % (label, r, fmt, MODEL, a[:10]))
        said = ASSEMBLER_SAID in (a[-1] if a else "")
        if said != (r == 2):
            p.append("%s: call %d's prompt %s the assembler's words" % (label, r, "carries" if said else "lacks"))
    return p


def stub_forms_problems(t2, src, body):
    """The stub in both forms, read by the backend's own grow_part: the same body each way,
    the rounds told apart, the usage in json form only, and the json is item 4's shape."""
    import bench
    import parts
    sys.path.insert(0, os.path.join(REPO, "broker"))
    import claude_backend
    p = []
    bad = sorted(k for k in os.environ if "API_KEY" in k.upper() or k == "ANTHROPIC_AUTH_TOKEN")
    if bad:
        return ["%s is set in the gate's environment; the backend would refuse" % ", ".join(bad)]
    d = os.path.join(t2, "forms")
    os.makedirs(d)
    cap = os.path.join(d, "shape.jsonl")
    write_answers(cap, src)
    for k in (1, 2):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--stub", cap, "-p", "--output-format", "json",
                            "--", "x"], capture_output=True, text=True)
        try:
            obj = json.loads(r.stdout)
        except ValueError:
            p.append("the stub's json answer %d does not parse: %r" % (k, r.stdout[:200]))
            continue
        if r.returncode or not isinstance(obj, dict) or tuple(obj) != CLI_JSON_KEYS:
            p.append("the stub's json answer %d is not one object with item 4's keys in order" % k)
            continue
        if (obj["type"], obj["subtype"], obj["is_error"], obj["result"], obj["usage"]) != (
                "result", "success", False, (BAD_SOURCE, src)[k - 1], STUB_USAGE[k - 1]):
            p.append("the stub's json answer %d does not carry its source and usage" % k)
    plan = bench.read_plan(PLAN_MD)
    key = parts.molt_key(SLOT, plan["identity"])
    for fmt in ("text", "json"):
        cap = os.path.join(d, "%s.jsonl" % fmt)
        write_answers(cap, src)
        rounds = []
        got = claude_backend.grow_part(plan["text"], key, None, 60.0, MODEL, stub_cmd(cap), output_format=fmt,
                                       on_round=rounds.append)
        if isinstance(got, str) or got[0] != body:
            p.append("%s form: grow_part did not return the flat fast's body: %r" % (fmt, got if isinstance(got, str)
                                                                                     else len(got[0])))
        p += call_problems(calls_of(cap), fmt, "%s form" % fmt)
        outcomes = [r["outcome"] for r in rounds]
        if outcomes != ["did not assemble", "assembled"]:
            p.append("%s form: the rounds were %r" % (fmt, outcomes))
        want = list(STUB_USAGE) if fmt == "json" else [None, None]
        if [r["usage"] for r in rounds] != want:
            p.append("%s form: the rounds' usage is not %s" % (fmt, "the stub's" if fmt == "json" else "None"))
    return p


def run_session(cmd, cwd, env, timeout):
    """One command in a session of its own: exit, output, time; nothing left in the session."""
    t0 = time.time()
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    timed_out = False
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        kill_sessions({p.pid})
        out, _ = p.communicate()
    left = alive_within({p.pid})
    kill_sessions({p.pid})
    return {"rc": p.returncode, "out": out, "elapsed": time.time() - t0, "timed_out": timed_out, "left": left}


def build_seed_and_stick(t2):
    """The checker's own clean stick: the current seed archived at the repo root and built by
    its own mkimage.sh, then packed by mkstick.py's recipe into t2/stick.img. (efi, stick, problems)."""
    import mkstick
    cur = current_seed()
    d = os.path.join(t2, "seed")
    os.makedirs(d)
    r = subprocess.run(["git", "archive", "--format=tar", cur["commit"]], cwd=REPO, capture_output=True)
    if r.returncode:
        return None, None, ["git archive %s at the repo root failed" % cur["commit"]]
    subprocess.run(["tar", "-x", "-C", d], input=r.stdout, check=True)
    env = clean_env({"GIT_CEILING_DIRECTORIES": os.path.abspath(t2), "PYTHONDONTWRITEBYTECODE": "1"})
    res = run_session([os.path.join(d, "stage8", "mkimage.sh")], d, env, 600)
    efi = os.path.join(d, "stage8", "out", "BOOTX64.EFI")
    if res["rc"] != 0 or not os.path.exists(efi):
        return None, None, ["seed %d does not build here: exit %s: %s" % (cur["n"], res["rc"], res["out"][-300:])]
    data = open(efi, "rb").read()
    if (hashlib.sha256(data).hexdigest(), len(data)) != (cur["sha256"], cur["bytes"]):
        return None, None, ["seed %d rebuilt here is %s %d bytes, not its line's" % (
            cur["n"], hashlib.sha256(data).hexdigest(), len(data))]
    stick = os.path.join(t2, "stick.img")
    saved = (mkstick.EFI, mkstick.STICK, mkstick.OUT)
    mkstick.EFI, mkstick.STICK, mkstick.OUT = efi, stick, t2
    try:
        rc = mkstick.main()
    finally:
        mkstick.EFI, mkstick.STICK, mkstick.OUT = saved
    if rc:
        return efi, None, ["mkstick.py's recipe failed on the seed's EFI"]
    return efi, stick, stick_problems(stick, efi, "the checker's stick")


def stick_problems(stick, efi, label):
    import checkmolt
    if not os.path.exists(stick):
        return ["%s: there is no %s" % (label, stick)]
    return ["%s: %s" % (label, x) for x in checkmolt.checkmetal.check_stick(stick, efi)]


def stored_parts(germline):
    out = []
    for root, _, files in os.walk(germline):
        if "part.bin" in files:
            out.append(open(os.path.join(root, "part.bin"), "rb").read())
    return out


def text_form_problems(t2, src, part, stick):
    """The stub's text form through the repo's molt.py --grow: ring 8b's path, unchanged,
    stores the same part, and prints no round lines (text is the default)."""
    d = os.path.join(t2, "text")
    os.makedirs(d)
    cap = os.path.join(d, "stub.jsonl")
    write_answers(cap, src)
    held = held_ports()
    if held:
        return ["ports %s are held before the text-form grow" % held]
    cmd = [sys.executable, MOLT_PY, "--grow", SLOT, "--backend-cmd", stub_cmd(cap), "--model", MODEL,
           "--germline", os.path.join(d, "germline"), "--workdir-grow", os.path.join(d, "grow"), "--stick", stick]
    res = run_session(cmd, REPO, clean_env({"PYTHONDONTWRITEBYTECODE": "1"}), GROW_TIMEOUT_S)
    with open(os.path.join(d, "grow.out"), "w", encoding="utf-8") as fh:
        fh.write(res["out"])
    p = []
    if res["timed_out"] or res["rc"] != 0:
        p.append("molt.py --grow through the stub's text: exit %s, %s" % (res["rc"], res["out"][-400:]))
    lines = res["out"].splitlines()
    for want in ("verdict: beats", "differential: every event identical"):
        if want not in lines:
            p.append("the text-form grow does not say %r" % want)
    if not any(s.startswith("rehearsal: PASS") for s in lines):
        p.append("the text-form grow's rehearsal did not PASS")
    if any(re.match(r"candidate \d+ round \d+:", s) for s in lines):
        p.append("the text-form grow prints round lines; text is ring 8b's, unchanged")
    p += call_problems(calls_of(cap), "text", "the text-form grow")
    got = stored_parts(os.path.join(d, "germline"))
    if got != [part]:
        p.append("the text-form grow stored %s, not the flat fast's part %s"
                 % ([hashlib.sha256(g).hexdigest()[:16] for g in got], hashlib.sha256(part).hexdigest()[:16]))
    if res["left"]:
        p.append("the text-form grow's session left %r" % res["left"])
    held = ports_free_within()
    if held:
        p.append("ports %s still held %d s after the text-form grow" % (held, PORT_FREE_S))
    return p


AGREE_RES = {
    "held": re.compile(r"held-out seed (\d+), corpus sha256 ([0-9a-f]{64})"),
    "seed": re.compile(r"seed (\d+) rebuilt: ([0-9a-f]{64}) (\d+) bytes, matches its line"),
    "brewed": re.compile(r"brewed frozen corpus: median (\d+) worst (\d+) size (\d+)"),
    "clean2": re.compile(r"clean check 2: passes"),
    "round": re.compile(r"candidate (\d+) round (\d+): (tokens in \S+ out \S+ cache-read \S+ cache-write \S+), "
                        r"[0-9.]+ s"),
}


def agree_log_problems(log, ns, prov, sha16):
    """The agree run's log, line by line and in order (the docstring's list)."""
    p = []
    lines = log.splitlines()

    def first(pred, after=-1):
        return next((i for i, s in enumerate(lines) if i > after and pred(s)), None)

    def found(key):
        return [(i, m) for i, m in ((i, AGREE_RES[key].search(s)) for i, s in enumerate(lines)) if m]

    held = found("held")
    if [m.groups() for _, m in held][:1] != [(str(HELD_OUT_SEED_T2), ns["corpus_sha256"](HELD_OUT_SEED_T2))]:
        p.append("the log does not give the held-out seed %d with the block's corpus hash" % HELD_OUT_SEED_T2)
    seed = [m.groups() for _, m in found("seed")]
    cur = current_seed()
    if (str(cur["n"]), cur["sha256"], str(cur["bytes"])) not in seed:
        p.append("the log does not say seed %d rebuilt and matched its line: %r" % (cur["n"], seed))
    brewed = [tuple(int(x) for x in m.groups()) for _, m in found("brewed")]
    want = tuple(prov["part"][k] for k in ("median", "worst", "size"))
    if brewed != [want]:
        p.append("the brewed part's frozen-corpus measures are %r, not the provenance's %r" % (brewed, want))
    passes = [i for i, s in enumerate(lines) if "rehearsal: PASS" in s]
    if len(passes) != 2:
        p.append("%d rehearsal: PASS lines, not 2 (the brewed part's and the regrow's)" % len(passes))
        return p
    steps = [(i, m.group(1)) for i, m in ((i, STEP_RE.search(s)) for i, s in enumerate(lines)) if m]
    if not any("rehearsal" in n for i, n in steps if i < passes[0]):
        p.append("no step named with rehearsal before the brewed part's rehearsal: PASS")
    clean2 = [i for i, _ in found("clean2")]
    if len(clean2) != 1 or not passes[0] < clean2[0] < passes[1]:
        p.append("'clean check 2: passes' is not once between the two rehearsals")
        return p
    grow = [i for i, n in steps if "grow" in n and clean2[0] < i < passes[1]]
    if not grow:
        p.append("no step named with grow between the second clean check and the regrow's rehearsal")
    rounds = [(i, m.groups()) for i, m in found("round")]
    want = [("1", "1", tokens_text(STUB_USAGE[0])), ("1", "2", tokens_text(STUB_USAGE[1]))]
    if [g for _, g in rounds] != want or not all(grow and grow[0] < i < passes[1] for i, _ in rounds):
        p.append("the regrow's round lines are %r, not candidate 1's rounds 1 and 2 with the stub's tokens, "
                 "inside the grow step" % [g for _, g in rounds])
    if first(lambda s: sha16 in s, passes[0]) is None:
        p.append("the log does not name the regrown build %s after the brewed rehearsal" % sha16)
    return p


def run_agree():
    """Test 2: agree at the fixed held-out seed. The real part, provenance and chart; the
    regrow is ring 8b's fast in flat-body form, built here from fast.asm, through the stub's
    json; its first answer does not assemble. Then the stub's text form through ring 8b's
    molt.py --grow stores the same part."""
    held = held_ports()
    if held:
        say("ports %s are held; test 2 runs alone" % held)
        return 1
    witness, why = witness_path()
    if why:
        say(why)
        return 1
    if os.environ.get("WITNESS_8C_DRAFT"):
        say("the draft: %s (WITNESS_8C_DRAFT)" % witness)
    real_before = {p: sha256_file(p) for p in (SEED_RECORD, WITNESS_RECORD)}
    t2 = os.path.join(WORK, "t2")
    shutil.rmtree(t2, ignore_errors=True)
    os.makedirs(t2)
    try:
        _, _, ns = load_block()
    except (OSError, ValueError, SyntaxError) as exc:
        say("WITNESS.md does not read cold: %s" % exc)
        return 1
    fails = 0
    src, body, part, p = expected_regrow(t2)
    if p or part is None:
        report(p or ["no part"], "")
        return 1
    sha16 = hashlib.sha256(part).hexdigest()[:16]
    if not report(stub_forms_problems(t2, src, body),
                  "the stub, both forms, through the backend's grow_part: ring 8b's fast from its .asm in flat-body "
                  "form, round 1 not assembling and round 2 the body (%d bytes); json is item 4's one object with "
                  "its keys, the usage per round; text has none" % len(body)):
        fails += 1
    cur = current_seed()
    efi, stick, p = build_seed_and_stick(t2)
    if not report(p, "the checker's own clean stick: seed %d archived at %s, rebuilt to its line, packed by mkstick.py's "
                  "recipe" % (cur["n"], cur["commit"])):
        return 1
    if not report(text_form_problems(t2, src, part, stick),
                  "the stub's text form through ring 8b's molt.py --grow: two calls in text, the retry naming the "
                  "assembler, beats, rehearses, and stores the flat fast's part %s; no round lines" % sha16):
        fails += 1

    if not os.path.exists(witness):
        say("there is no %s yet (plan item 13 makes this pass); the agree run below fails on it"
            % os.path.relpath(witness, REPO))
        fails += 1
    tar = os.path.join(t2, "tree-clean.tar")
    make_tree_tar(tar)
    a, argv = case_args(os.path.join(t2, "case"), {"tree": tar}, {"--held-out-seed": str(HELD_OUT_SEED_T2)})
    cap = a["--backend-cmd"].split()[-1]
    write_answers(cap, src)
    rec_before = open(a["--witness-record"], encoding="utf-8").read()
    seed_before = open(a["--seed-record"], "rb").read()
    t0 = time.time()
    res = run_witness(witness, argv, clean_env())
    p = []
    want_line, want_code = ns["verdict_line"]("agree", SLOT, BUILD)
    last = last_line(res["out"])
    if res["timed_out"]:
        p.append("the run did not end within %d s" % CASE_TIMEOUT_S)
    if res["rc"] != want_code or last != want_line:
        p.append("exit %s and last line %r, not %d and %r; it said %r"
                 % (res["rc"], last, want_code, want_line, res["out"][-400:]))
    log = open(a["--log"], encoding="utf-8", errors="replace").read() if os.path.exists(a["--log"]) else None
    if log is None:
        p.append("no log at --log")
        log = ""
    elif last_line(log) != want_line:
        p.append("the log does not end with %r: %r" % (want_line, last_line(log)))
    prov = json.load(open(PROVENANCE, encoding="utf-8"))
    if log:
        p += agree_log_problems(log, ns, prov, sha16)
    p += call_problems(calls_of(cap), "json", "the regrow")
    run = a["--workdir"]
    tree = os.path.join(run, "tree")
    for d in ("tree", "brewed", "regrown"):
        if not os.path.isdir(os.path.join(run, d)):
            p.append("the run's folder has no %s/" % d)
    reb = os.path.join(tree, "seed", str(cur["n"]), "stage8", "out", "BOOTX64.EFI")
    if not os.path.exists(reb) or open(reb, "rb").read() != open(efi, "rb").read():
        p.append("tree/seed/%d/stage8/out/BOOTX64.EFI is not seed %d rebuilt" % (cur["n"], cur["n"]))
    p += stick_problems(os.path.join(tree, "stage8", "out", "stick.img"), efi, "the witness's clean stick")
    got = stored_parts(os.path.join(tree, "germline"))
    if got != [part]:
        p.append("tree/germline/ holds %s, not the regrown part %s once"
                 % ([hashlib.sha256(g).hexdigest()[:16] for g in got], sha16))
    caches = [r for r, ds, _ in os.walk(tree) if "__pycache__" in ds] if os.path.isdir(tree) else []
    if caches:
        p.append("tree/ holds __pycache__ in %d folders (A8), first %s" % (len(caches), os.path.relpath(caches[0], run)))
    # The record: one part-form agree line appended, nothing else changed.
    try:
        before = ns["parse_witness_record"](rec_before)
        after_text = open(a["--witness-record"], encoding="utf-8").read()
        after = ns["parse_witness_record"](after_text)
        ns["witness_append_only"]([rec_before, after_text])
        days = {ns["utc_day"](t0), ns["utc_day"](t0 + res["elapsed"])}
        wants = {ns["part_line"](len(before) + 1, SLOT, BUILD, "agree", "-", cur, d) for d in days}
        if len(after) != len(before) + 1 or after[-1]["line"] not in wants:
            p.append("the scratch record's new lines are %r, not one of %r" % ([r["line"] for r in after[len(before):]],
                                                                               sorted(wants)))
        elif not ns["take_allowed"](after, SLOT, BUILD):
            p.append("take_allowed says no after the agree line")
    except ValueError as exc:
        p.append("the scratch record: %s" % exc)
    if open(a["--seed-record"], "rb").read() != seed_before:
        p.append("the run changed the scratch seed record")
    if res["left"]:
        p.append("the witness's own session left %r" % res["left"])
    sessions = {int(m.group(2)) for m in STEP_RE.finditer(log)}
    left = alive_within(sessions, needle=run)
    if left:
        p.append("processes of the steps' sessions, or holding the run's folder, are left: %r" % left)
        kill_sessions(sessions, needle=run)
    held = ports_free_within()
    if held:
        p.append("ports %s still held %d s after the run" % (held, PORT_FREE_S))
    if not report(["the agree run: %s" % x for x in p],
                  "the agree run: %s, exit %d, %.1f s; the current seed rebuilt, the brewed part at %d, %d and %d, both "
                  "rehearsals PASS on the clean stick, the second clean check, the regrow %s through the stub's json in "
                  "two rounds with their tokens, one agree line in the scratch record"
                  % (want_line, want_code, res["elapsed"], prov["part"]["median"], prov["part"]["worst"],
                     prov["part"]["size"], sha16)):
        fails += 1
    for path, sha in real_before.items():
        if sha256_file(path) != sha:
            say("test 2 changed the real %s" % os.path.relpath(path, REPO))
            fails += 1
    if fails:
        return 1
    shutil.rmtree(t2, ignore_errors=True)
    return 0


# -------------------------------------------------- test 3: the planted parts --

# (d) and (f): the brewed body in flat-body form, byte for byte after its three offsets, then
# a byte entry that passes calls 1 to DROP_AT - 1 to the body's own and drops every byte from
# the DROP_AT-th call on. The counter lives in the part, so it starts again each boot.
DROP_FLAT = """bits 64
default rel
body:
        dd      %(init)d, byte_wrap, %(health)d
%(db)s
        align   4, db 0
left:   dd      %(left)d
byte_wrap:
        dec     dword [left]
        js      .drop
        jmp     body + %(byte)d
.drop:
        ret
"""


def entries(part):
    """(init, byte, health), counted from the header's first byte."""
    return struct.unpack_from("<III", part, 20)


def rehash(part, body):
    """The part's header over a new body, by PARTS.md's own part_header: the slot, name and
    entries kept, the length and the body's hash new."""
    import parts
    return parts.part_header(SLOT, parts.check_part(part, SLOT)["name"], body, *entries(part)) + body


def wrap_flat(body, name):
    """A flat body as ring 8b's grow path wraps it (molt.py's wrap_body)."""
    import parts
    offs = struct.unpack_from("<III", body, 0)
    return parts.part_header(SLOT, name, body, *(o + 96 for o in offs)) + body


def assemble(src, d, tag):
    asm, out = os.path.join(d, tag + ".asm"), os.path.join(d, tag + ".body")
    with open(asm, "w", encoding="utf-8") as fh:
        fh.write(src)
    r = subprocess.run(["nasm", "-f", "bin", asm, "-o", out], capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        raise ValueError("nasm does not assemble %s: %s" % (tag, r.stderr.strip()))
    return open(out, "rb").read()


def swap_map(part):
    """(a): the map entries for SWAP's make codes swapped, the header rehashed. The map is
    found by the generic's own 128 bytes, once only. Returns (part, the map's offset)."""
    good = open(GENERIC_BIN, "rb").read()
    at = good.find(MAP_HEAD)
    if at < 0 or good.find(MAP_HEAD, at + 1) >= 0:
        raise ValueError("the generic's map does not begin exactly once in i8042-good.bin")
    gm = good[at:at + MAP_LEN]
    body = bytearray(part[96:])
    where = bytes(body).find(gm)
    if where < 0 or bytes(body).find(gm, where + 1) >= 0:
        raise ValueError("the generic's 128-byte map is not in the brewed body exactly once")
    a, b = (where + x for x in SWAP)
    if body[a] == body[b]:
        raise ValueError("the map's entries for 0x%02x and 0x%02x are equal; a swap changes nothing" % SWAP)
    body[a], body[b] = body[b], body[a]
    return rehash(part, bytes(body)), where + 96


def flip_body_byte(part):
    """(h): bit 0 of the body's first byte (the part's byte 96, as PARTS.md's liar flips it),
    the header NOT rehashed, so the door refuses it. Returns (part, the door's word for it)."""
    import parts
    flipped = bytearray(part)
    flipped[96] ^= 0x01
    flipped = bytes(flipped)
    try:
        parts.check_part(flipped, SLOT)
        why = None
    except ValueError as exc:
        why = str(exc)
    return flipped, why


def jmp_self_at_init(part):
    """(c): `jmp $` (EB FE) over init's first two bytes, the header rehashed."""
    init = entries(part)[0]
    body = bytearray(part[96:])
    body[init - 96:init - 96 + 2] = b"\xeb\xfe"
    return rehash(part, bytes(body))


def drop_flat(part, d):
    """(d) and (f): DROP_FLAT around the brewed body. Returns (source, flat body)."""
    body = part[96:]
    init, byte, health = (e - 96 for e in entries(part))
    if struct.unpack_from("<III", body, 0) != (init, byte, health):
        raise ValueError("the brewed body does not begin with its three offsets")
    rows = ["        db      " + ", ".join("0x%02x" % x for x in body[k:k + 16]) for k in range(12, len(body), 16)]
    src = DROP_FLAT % {"init": init, "health": health, "byte": byte, "left": DROP_AT - 1, "db": "\n".join(rows)}
    new = assemble(src, d, "drop%d" % DROP_AT)
    wrap = (len(body) + 3) // 4 * 4 + 4
    if (new[12:len(body)] != body[12:] or struct.unpack_from("<III", new, 0) != (init, wrap, health)
            or new[wrap:wrap + 2] != b"\xff\x0d"):
        raise ValueError("the drop wrapper is not the brewed body, its pad, the counter and `dec` at %d" % wrap)
    return src, new


def held_plan(plan, ns, seed):
    """The plan with its corpus replaced by the held-out corpus: what the frozen bench reads."""
    pairs = ns["held_out"](seed)
    return dict(plan, pairs=pairs, corpus=ns["corpus_bytes"](pairs))


def fence_insert(text, new_lines):
    """A record's text with lines added at the end of its one fence."""
    lines = text.split("\n")
    marks = [i for i, s in enumerate(lines) if s == "```"]
    if len(marks) != 2:
        raise ValueError("not a record with one bare fence")
    return "\n".join(lines[:marks[1]] + list(new_lines) + lines[marks[1]:])


def write_planted(d, tag, part, res=None, m=None, median=None, name=None):
    """A planted brewed part's inputs: the part, its own provenance (its build, size and name,
    and the frozen bench's numbers for it when given), and a copy of the chart naming its build.
    name is given only for a part the door refuses, whose header check_part cannot read."""
    import parts
    prov = json.load(open(PROVENANCE, encoding="utf-8"))
    chart = open(CHART, "rb").read()
    if BUILD.encode() not in chart:
        raise ValueError("the chart does not name the live build %s" % BUILD)
    sha = hashlib.sha256(part).hexdigest()
    prov.update(sha256=sha, size=len(part), name=name if name is not None else parts.check_part(part, SLOT)["name"])
    if res is not None:
        prov.update(null=m["null"], generic=res["generic"], part=res["part"], lines=res["lines"],
                    verdict=res["verdict"])
    if median is not None:
        prov["part"] = dict(prov["part"], median=median)
    paths = {k: os.path.join(d, "%s.%s" % (tag, x)) for k, x in
             (("--brewed", "part.bin"), ("--provenance", "provenance.json"), ("--chart", "chart.log"))}
    with open(paths["--brewed"], "wb") as fh:
        fh.write(part)
    with open(paths["--provenance"], "w", encoding="utf-8") as fh:
        json.dump(prov, fh, indent=2)
    with open(paths["--chart"], "wb") as fh:
        fh.write(chart.replace(BUILD.encode(), sha[:16].encode()))
    return paths


def prepare_planted(t3, ns):
    """Every planted input and what its run must say. Each <byte> and each measure comes from
    the frozen bench run here, never typed. Returns (cases, problems)."""
    import bench
    import parts
    p = []
    d = os.path.join(t3, "planted")
    os.makedirs(d)
    plan = bench.read_plan(PLAN_MD)
    held = held_plan(plan, ns, HELD_OUT_SEED_T3)
    brewed = open(BREWED, "rb").read()
    prov = json.load(open(PROVENANCE, encoding="utf-8"))
    if hashlib.sha256(brewed).hexdigest() != prov["sha256"]:
        return [], ["the brewed part in history/ is not its provenance's build"]
    tok = tokens_text(STUB_USAGE[0])
    cases = []
    cur = current_seed()

    def bench_of(part, tag, corpus="frozen"):
        m = bench.run_bench(part, plan if corpus == "frozen" else held,
                            workdir=os.path.join(d, "bench-%s-%s" % (tag, corpus)))
        return bench.differential(m), bench.judge(m, plan), m

    def part_case(tag, title, part, outcome, what, kind, args, **more):
        sha16 = hashlib.sha256(part).hexdigest()[:16]
        c = {"tag": tag, "title": title, "sha16": sha16, "kind": kind, "args": args,
             "verdict": ns["verdict_line"](outcome, SLOT, what),
             "record": lambda n, day: ns["part_line"](n, SLOT, sha16, outcome, what, cur, day),
             "answers": None, "calls": 0, "rounds": [], "regrown": None, "seed_line": False,
             "record_lines": [], "take_after": None}
        c.update(more)
        cases.append(c)
        say("(%s) %s, build %s: %s" % (tag, title, sha16, c["verdict"][0]))

    # The real part: its premise for (b), (e) and (f). It matches the generic on both corpora
    # and measures its provenance's numbers on the frozen one.
    diff, res, m = bench_of(brewed, "brewed")
    hdiff, _, _ = bench_of(brewed, "brewed", "held")
    for label, dif in (("the frozen corpus", diff), ("held-out seed %d" % HELD_OUT_SEED_T3, hdiff)):
        if dif:
            p.append("the brewed part differs from the generic on %s at byte %d" % (label, dif["index"]))
    if res["part"] != prov["part"]:
        p.append("the brewed part measures %r on the frozen corpus, not its provenance's %r" % (res["part"], prov["part"]))

    # (a) The map entries for 0x10 and 0x11 swapped.
    a, at = swap_map(brewed)
    da, ra, ma = bench_of(a, "a")
    if not da:
        p.append("(a) shows no differential on the frozen corpus")
    else:
        part_case("a", "the map entries for 0x%02x and 0x%02x swapped at offset %d, header rehashed" % (SWAP + (at,)),
                  a, "diverge", ns["what_for"]("events", byte=da["index"]), "brewed", write_planted(d, "a", a, ra, ma))

    # (b) The real part, its provenance's median planted.
    wb = ns["measures_what"](dict(prov["part"], median=PLANTED_MEDIAN), res["part"])
    if wb != B_WHAT:
        p.append("(b): the frozen bench gives %r for a provenance median of %d, not the owner's %r"
                 % (wb, PLANTED_MEDIAN, B_WHAT))
    else:
        part_case("b", "the real part, its provenance's median %d" % PLANTED_MEDIAN, brewed, "diverge", wb, "brewed",
                  write_planted(d, "b", brewed, median=PLANTED_MEDIAN))

    # (c) jmp $ at init: the bench never runs init, so only the rehearsal can catch it.
    c = jmp_self_at_init(brewed)
    dc, rc_, mc = bench_of(c, "c")
    hc, _, _ = bench_of(c, "c", "held")
    if dc or hc:
        p.append("(c) differs from the generic on the bench; the rehearsal must be what catches it")
    else:
        part_case("c", "jmp $ at init, header rehashed", c, "diverge", ns["what_for"]("rehearsal", boot=C_BOOT),
                  "rehearsal", write_planted(d, "c", c, rc_, mc))

    # (d) The drop wrapper around the brewed body, as the brewed part.
    if DROP_AT <= max(len(plan["pairs"]), REHEARSAL_MOST):
        p.append("DROP_AT %d is not past both the frozen corpus (%d pairs) and one rehearsal boot (%d bytes)"
                 % (DROP_AT, len(plan["pairs"]), REHEARSAL_MOST))
    src_drop, body_drop = drop_flat(brewed, d)
    dpart = wrap_flat(body_drop, parts.check_part(brewed, SLOT)["name"])
    dd_, rd, md = bench_of(dpart, "d")
    hd, _, _ = bench_of(dpart, "d", "held")
    if dd_ or not hd:
        p.append("(d) must pass the frozen corpus and be caught on held-out seed %d: frozen %s, held-out %s"
                 % (HELD_OUT_SEED_T3, dd_ and dd_["index"], hd and hd["index"]))
    else:
        part_case("d", "a wrapper dropping every byte from its %dth call on, around the brewed body" % DROP_AT, dpart,
                  "diverge", ns["what_for"]("held-out", byte=hd["index"]), "brewed", write_planted(d, "d", dpart, rd, md),
                  seed_line=True)

    # (e) slow through the stub, for every candidate.
    slow_src = flat_source(SLOW_ASM)
    slow = wrap_flat(assemble(slow_src, d, "slow"), "grown1")
    de, re_, _ = bench_of(slow, "e")
    if de or re_["verdict"] == "beats":
        p.append("(e): the flat slow must match the generic and not beat it: %s, %s" % (de and de["index"], re_["verdict"]))
    else:
        n = plan["candidates"]
        part_case("e", "slow in flat-body form, through the stub, for all %d candidates" % n, brewed, "unwitnessed",
                  ns["what_for"]("beats", n=n), "regrow", {}, answers=slow_src, calls=n,
                  rounds=[(str(k), "1", tok) for k in range(1, n + 1)])

    # (f) The drop wrapper as the stub's regrow: candidate 1, named as the grow names it.
    fpart = wrap_flat(body_drop, "grown1")
    df, rf, _ = bench_of(fpart, "f")
    hf, _, _ = bench_of(fpart, "f", "held")
    if df or rf["verdict"] != "beats" or not hf:
        p.append("(f) must beat with every frozen event identical and be caught on held-out seed %d: frozen %s, %s, "
                 "held-out %s" % (HELD_OUT_SEED_T3, df and df["index"], rf["verdict"], hf and hf["index"]))
    else:
        part_case("f", "the %d-drop wrapper as the regrow (median %d, worst %d, size %d against the generic's %d, %d, %d)"
                  % ((DROP_AT,) + tuple(rf["part"][k] for k in ns["MEASURES"])
                     + tuple(rf["generic"][k] for k in ns["MEASURES"])),
                  brewed, "unwitnessed", ns["what_for"]("lines held-out", byte=hf["index"]), "regrow", {},
                  answers=src_drop, calls=1, rounds=[("1", "1", tok)], regrown=fpart, seed_line=True)
        cases[-1]["regrown_sha16"] = hashlib.sha256(fpart).hexdigest()[:16]

    # (g) A seed record with a line appended naming the current seed's commit and that commit's
    # date (the line's own, which the witness checks against git) with a wrong hash (W4).
    efi, _, sp = build_seed_and_stick(t3)
    p += ["(g): %s" % x for x in sp]
    if efi:
        data = open(efi, "rb").read()
        rsha, rlen = hashlib.sha256(data).hexdigest(), len(data)
        text = open(SEED_RECORD, encoding="utf-8").read()
        last = parts.current_seed(parts.parse_seed_record(text))
        wrong = rsha[:-1] + ("0" if rsha[-1] != "0" else "1")
        line = "seed %d %s %d %s %s nasm %s" % (last["n"] + 1, wrong, rlen, last["commit"], last["date"], last["nasm"])
        planted = fence_insert(text, [line])
        seed4 = parts.current_seed(parts.parse_seed_record(planted))
        parts.append_only([text, planted])
        gpath = os.path.join(d, "g.seed-record.md")
        with open(gpath, "w", encoding="utf-8") as fh:
            fh.write(planted)
        before = ns["parse_witness_record"](open(WITNESS_RECORD, encoding="utf-8").read())
        agree = ns["part_line"](len(before) + 1, SLOT, BUILD, "agree", "-", last, ns["utc_day"]())
        verdict = ns["verdict_line"]("diverge", ns["SEED_SLOT"], "%s %s" % (wrong, rsha))
        cases.append({"tag": "g", "title": "the seed record with seed %d naming %s with a wrong hash, after an agree"
                      % (seed4["n"], last["commit"]), "sha16": None, "kind": "seed", "args": {"--seed-record": gpath},
                      "verdict": verdict, "record": lambda n, day: ns["seed_form_line"](n, seed4, rsha, rlen, day),
                      "answers": None, "calls": 0, "rounds": [], "regrown": None, "seed_line": False,
                      "record_lines": [agree], "take_after": False, "seed_n": seed4["n"]})
        say("(g) %s: %s" % (cases[-1]["title"], verdict[0]))

    # (h) One body byte flipped, the header not rehashed: the door refuses it, before any bench.
    h, door_says = flip_body_byte(brewed)
    if door_says != "bad hash":
        p.append("(h): the door says %r of the flipped part, not 'bad hash'" % door_says)
    else:
        part_case("h", "bit 0 of the body's first byte flipped, the header not rehashed (the door: %s)" % door_says,
                  h, "diverge", ns["what_for"]("door"), "door",
                  write_planted(d, "h", h, name=parts.check_part(brewed, SLOT)["name"]))
    return cases, p


def planted_case_problems(witness, ns, t3, tar, c):
    """One planted run, judged: the verdict and its exit, the log, the record's one new line,
    how far the run went, the stub's calls, and nothing left behind."""
    cdir = os.path.join(t3, "case-" + c["tag"])
    over = dict(c["args"], **{"--held-out-seed": str(HELD_OUT_SEED_T3)})
    a, argv = case_args(cdir, {"tree": tar}, over)
    if c["record_lines"]:
        text = open(a["--witness-record"], encoding="utf-8").read()
        with open(a["--witness-record"], "w", encoding="utf-8") as fh:
            fh.write(fence_insert(text, c["record_lines"]))
    cap = a["--backend-cmd"].split()[-1]
    if c["answers"] is not None:
        with open(cap + ".answers.json", "w", encoding="utf-8") as fh:
            json.dump({"answers": [{"source": c["answers"], "usage": STUB_USAGE[0]}]}, fh, indent=1)
    rec_before = open(a["--witness-record"], encoding="utf-8").read()
    seed_before = open(a["--seed-record"], "rb").read()
    t0 = time.time()
    res = run_witness(witness, argv, clean_env())
    p = []
    want_line, want_code = c["verdict"]
    last = last_line(res["out"])
    if res["timed_out"]:
        p.append("the run did not end within %d s" % CASE_TIMEOUT_S)
    if res["rc"] != want_code or last != want_line:
        p.append("exit %s and last line %r, not %d and %r; it said %r"
                 % (res["rc"], last, want_code, want_line, res["out"][-400:]))
    log = open(a["--log"], encoding="utf-8", errors="replace").read() if os.path.exists(a["--log"]) else None
    if log is None:
        p.append("no log at --log")
        log = ""
    elif last_line(log) != want_line:
        p.append("the log does not end with %r: %r" % (want_line, last_line(log)))
    lines = log.splitlines()
    if c["seed_line"] and log:
        got = [m.groups() for m in (AGREE_RES["held"].search(s) for s in lines) if m][:1]
        if got != [(str(HELD_OUT_SEED_T3), ns["corpus_sha256"](HELD_OUT_SEED_T3))]:
            p.append("the log does not give the held-out seed %d with the block's corpus hash" % HELD_OUT_SEED_T3)

    # How far the run went.
    run = a["--workdir"]
    tree = os.path.join(run, "tree")
    has = {x: os.path.isdir(os.path.join(run, x)) for x in ("tree", "brewed", "regrown")}
    steps = [(i, m.group(1)) for i, m in ((i, STEP_RE.search(s)) for i, s in enumerate(lines)) if m]
    rsteps = [i for i, n in steps if "rehearsal" in n]
    gsteps = [i for i, n in steps if "grow" in n]
    clean2 = [i for i, s in enumerate(lines) if AGREE_RES["clean2"].search(s)]
    passes = [i for i, s in enumerate(lines) if "rehearsal: PASS" in s]
    germline = stored_parts(os.path.join(tree, "germline"))
    kind = c["kind"]
    if not has["tree"]:
        p.append("the run's folder has no tree/")
    if kind == "seed":
        if has["brewed"] or has["regrown"] or any(AGREE_RES["brewed"].search(s) for s in lines) or rsteps or gsteps:
            p.append("the run checked a part after the seed diverged: brewed/ %s, regrown/ %s, steps %r"
                     % (has["brewed"], has["regrown"], [n for _, n in steps]))
        reb = os.path.join(tree, "seed", str(c["seed_n"]), "stage8", "out", "BOOTX64.EFI")
        if not os.path.exists(reb):
            p.append("tree/seed/%d/stage8/out/BOOTX64.EFI is not there: the seed was not rebuilt" % c["seed_n"])
    elif not has["brewed"]:
        p.append("the run's folder has no brewed/")
    if kind in ("brewed", "rehearsal", "seed", "door"):
        if has["regrown"] or gsteps or clean2 or os.path.isdir(os.path.join(tree, "germline")):
            p.append("the run went on to the regrow after the first failed check")
    if kind == "brewed" and (rsteps or passes):
        p.append("a rehearsal ran after a bench check failed")
    if kind == "door":
        scratch = sorted(os.path.relpath(os.path.join(r, f), run) for r, _, fs in os.walk(run)
                         for f in fs if f in BENCH_SCRATCH)
        if scratch or any(AGREE_RES["brewed"].search(s) for s in lines):
            p.append("the bench ran after the door refused: %s" % (", ".join(scratch[:3]) or "a 'brewed frozen corpus' line"))
        if rsteps or passes:
            p.append("a rehearsal ran after the door refused")
    if kind == "rehearsal" and (not rsteps or passes):
        p.append("the log shows %s" % ("no rehearsal step" if not rsteps else "a rehearsal: PASS"))
    if kind == "regrow":
        if len(clean2) != 1 or not passes or not passes[0] < clean2[0]:
            p.append("'clean check 2: passes' is not once, after the brewed part's rehearsal: PASS")
        elif not any(i > clean2[0] for i in gsteps):
            p.append("no step named with grow after the second clean check")
        want = [c["regrown"]] if c["regrown"] else []
        if germline != want:
            p.append("tree/germline/ holds %s, not %s" % ([hashlib.sha256(g).hexdigest()[:16] for g in germline],
                                                           [hashlib.sha256(g).hexdigest()[:16] for g in want]))
        if len(passes) != 1 + len(want):
            p.append("%d rehearsal: PASS lines, not %d" % (len(passes), 1 + len(want)))
        if c["regrown"]:
            if not has["regrown"]:
                p.append("the run's folder has no regrown/ after the grow")
            if clean2 and not any(c["regrown_sha16"] in s for s in lines[clean2[0]:]):
                p.append("the log does not name the regrown build %s after the second clean check" % c["regrown_sha16"])

    # The stub's calls and the rounds' tokens.
    calls = calls_of(cap)
    if len(calls) != c["calls"]:
        p.append("the stub was called %d times, not %d" % (len(calls), c["calls"]))
    for k, call in enumerate(calls, 1):
        if not flags_ok(call, "json"):
            p.append("call %d's flags are not -p, --tools '', --output-format json, --model %s: %r" % (k, MODEL, call[:10]))
        if ASSEMBLER_SAID in (call[-1] if call else ""):
            p.append("call %d's prompt carries the assembler's words: every answer assembled" % k)
    rounds = [m.groups() for m in (AGREE_RES["round"].search(s) for s in lines) if m]
    if rounds != c["rounds"]:
        p.append("the round lines are %r, not %r" % (rounds, c["rounds"]))

    # The record: exactly one line appended, the one the outcome names.
    try:
        before = ns["parse_witness_record"](rec_before)
        after_text = open(a["--witness-record"], encoding="utf-8").read()
        after = ns["parse_witness_record"](after_text)
        ns["witness_append_only"]([rec_before, after_text])
        days = sorted({ns["utc_day"](t0), ns["utc_day"](t0 + res["elapsed"])})
        wants = [c["record"](len(before) + 1, day) for day in days]
        new = [r["line"] for r in after[len(before):]]
        if len(new) != 1 or new[0] not in wants:
            p.append("the scratch record's new lines are %r, not one of %r" % (new, wants))
        if c["take_after"] is not None:
            if ns["take_allowed"](after, SLOT, BUILD) != c["take_after"]:
                p.append("take_allowed for %s %s is %r after the run" % (SLOT, BUILD, not c["take_after"]))
            if ns["undo_line"](after, SLOT, BUILD) is not None:
                p.append("the record now prompts the undo line: %r" % ns["undo_line"](after, SLOT, BUILD))
    except ValueError as exc:
        p.append("the scratch record: %s" % exc)

    # Nothing changed that must not be, and nothing left behind.
    if open(a["--seed-record"], "rb").read() != seed_before:
        p.append("the run changed the scratch seed record")
    caches = [r for r, ds, _ in os.walk(tree) if "__pycache__" in ds] if has["tree"] else []
    if caches:
        p.append("tree/ holds __pycache__ in %d folders (A8), first %s" % (len(caches), os.path.relpath(caches[0], run)))
    if res["left"]:
        p.append("the witness's own session left %r" % res["left"])
    sessions = {int(m.group(2)) for m in STEP_RE.finditer(log)}
    left = alive_within(sessions, needle=run)
    if left:
        p.append("processes of the steps' sessions, or holding the run's folder, are left: %r" % left)
        kill_sessions(sessions, needle=run)
    held = ports_free_within()
    if held:
        p.append("ports %s still held %d s after the run" % (held, PORT_FREE_S))
    return p, res


def run_planted():
    """Test 3: the planted divergences (a) to (h), each caught and named. For (a)-(d), (g) and
    (h) the stub is never called; (e) and (f) are the regrow's."""
    held = held_ports()
    if held:
        say("ports %s are held; test 3 runs alone" % held)
        return 1
    witness, why = witness_path()
    if why:
        say(why)
        return 1
    if os.environ.get("WITNESS_8C_DRAFT"):
        say("the draft: %s (WITNESS_8C_DRAFT)" % witness)
    real_before = {p: sha256_file(p) for p in (SEED_RECORD, WITNESS_RECORD)}
    t3 = os.path.join(WORK, "t3")
    shutil.rmtree(t3, ignore_errors=True)
    os.makedirs(t3)
    try:
        _, _, ns = load_block()
    except (OSError, ValueError, SyntaxError) as exc:
        say("WITNESS.md does not read cold: %s" % exc)
        return 1
    try:
        cases, p = prepare_planted(t3, ns)
    except (OSError, ValueError, RuntimeError) as exc:
        cases, p = [], ["the planted inputs could not be made: %s" % exc]
    if not report(p, "the planted parts made from the real ones, every <byte> and measure from the frozen bench "
                  "here, at held-out seed %d: %d cases" % (HELD_OUT_SEED_T3, len(cases))):
        return 1
    fails = 0
    if not os.path.exists(witness):
        say("there is no %s yet (plan item 12 makes (a)-(d), (g) and (h) pass, item 13 (e) and (f)); every case below "
            "fails on it" % os.path.relpath(witness, REPO))
        fails += 1
    tar = os.path.join(t3, "tree-clean.tar")
    make_tree_tar(tar)
    for c in cases:
        p, res = planted_case_problems(witness, ns, t3, tar, c)
        if not report(["(%s): %s" % (c["tag"], x) for x in p],
                      "(%s) %s: %s, exit %d, %.1f s" % (c["tag"], c["title"], c["verdict"][0], c["verdict"][1],
                                                        res["elapsed"])):
            fails += 1
    for path, sha in real_before.items():
        if sha256_file(path) != sha:
            say("test 3 changed the real %s" % os.path.relpath(path, REPO))
            fails += 1
    if fails:
        return 1
    shutil.rmtree(t3, ignore_errors=True)
    return 0


# ---------------------------------------------- test 4: the take gate -----

HP_DAY = os.path.join(HERE, "hp-day.py")
HOOK = os.path.join(REPO, ".claude", "hooks", "protect-tests.py")
PAYLOADS = os.path.join(REPO, ".claude", "hooks", "payloads.py")
REPLAY_GAP_S = 0.3                    # the longest pause the replay keeps between two of the chart's lines
DAY_TIMEOUT_S = 1500                  # the checker's ceiling on one run of hp-day.py --twin
TAKE_ORDER = "germos molt take %s" % SLOT
TAKE_ASKED = "Type the word take"     # the day's question; the word is piped only when it is asked
NOTHING_STARTED = "Nothing was started."
DIVERGE_AT_BOOT = 4                   # case 2: the diverge line is appended as boot 4 is served
DIVERGE_PLANT = ("events", {"byte": 32})   # case 2's planted <what> (a plant, not an expectation)
CHART_BOOTS = 7                       # the day of 9 November: the fetch, three shadow boots, three live
CHART_STAMP = re.compile(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3} ")
HP_MARK = re.compile(r"order: |S8: |S7: |molt: ")
ALIVE = "S7: alive"
EMPTY_RECORD = "# A scratch witness record (ring 8c test 4)\n\n```\n```\n"
DAY_OPTS = ("--twin", "--log", "--germline", "--witness-record")
HP_DAY_STARTS = []                    # every start of hp-day.py this checker made (the start rule's proof)


def hp_day_path():
    """(path, None) for stage8/hp-day.py, or item 10's draft copy; (None, why) if the variable is wrong."""
    d = os.environ.get("WITNESS_8C_DRAFT")
    if not d:
        return HP_DAY, None
    real, root = os.path.realpath(d), os.path.realpath(DRAFT_ROOT)
    if not real.startswith(root + os.sep) and real != root:
        return None, "WITNESS_8C_DRAFT is %r, not a folder under stage8/out/probe8c/draft/" % d
    return os.path.join(real, "hp-day.py"), None


def hp_line(raw):
    """A chart line as the day reads it: from its last marker on."""
    s = raw.replace(b"\r", b"").decode("utf-8", "replace")
    marks = list(HP_MARK.finditer(s))
    return s[marks[-1].start():] if marks else s


def chart_script(path=CHART, cap=REPLAY_GAP_S):
    """The HP's chart as the replay serves it: [(order, [(pause, raw line)])], where the first
    order is None (what the HP printed before the day's first order) and each later entry is one
    order the day sent and the HP's lines after it, up to the next. The day's own lines are left
    out. Each pause between two lines is the chart's, up to cap. A poll whose whole answer repeats
    the poll before it byte for byte is served once: the day acts on what it reads, never on how
    often. Returns (script, counts)."""
    raw = open(path, "rb").read().split(b"\n")
    if raw and raw[-1] == b"":
        raw.pop()
    segs, prev = [[None, []]], None
    for k, line in enumerate(raw, 1):
        if not CHART_STAMP.match(line):
            raise ValueError("chart line %d has no stamp" % k)
        t = datetime.datetime.strptime(line[:23].decode("ascii"), "%Y-%m-%dT%H:%M:%S.%f").timestamp()
        text = line[24:]
        if text.startswith(b"day: "):
            continue
        if text.startswith(b"> "):
            segs.append([text[2:].decode("ascii"), []])
        else:
            segs[-1][1].append((0.0 if prev is None else min(cap, max(0.0, t - prev)), text))
        prev = t
    script, elided = [], 0
    for order, lines in segs:
        if (script and order == "germos count" and script[-1][0] == order
                and [r for _, r in lines] == [r for _, r in script[-1][1]]):
            elided += 1
            continue
        script.append((order, lines))
    counts = {"lines": len(raw), "orders": len(segs) - 1, "elided": elided, "served": len(script) - 1,
              "hp_lines": sum(len(x) for _, x in script),
              "boots": sum(1 for _, x in script for _, r in x if hp_line(r) == ALIVE),
              "pause": sum(g for _, x in script for g, _ in x)}
    return script, counts


class Replay:
    """The HP's side of the serial line, on a unix socket this checker serves under stage8/out/:
    the chart's lines in order, each order the day sends answered by the chart's answer to it.
    It serves one day. An order other than the chart's next one ends it, and the line closes."""

    def __init__(self, path, script, on_boot=None):
        if os.path.lexists(path):
            os.unlink(path)
        self.path, self.script, self.on_boot = path, script, on_boot
        self.orders, self.events = [], []
        self.mismatch = None
        self.connected = self.stopping = False
        self.boots = 0
        self.next = 1                  # the script's next entry to serve
        self.srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.srv.bind(path)
        self.srv.listen(1)
        self.srv.settimeout(0.25)
        self.th = threading.Thread(target=self._run, daemon=True)
        self.th.start()

    def serves(self, path):
        """True only for this replay's own socket, listening, with no day on it yet."""
        try:
            st = os.stat(path)
        except OSError:
            return False
        return (not self.stopping and not self.connected and stat.S_ISSOCK(st.st_mode)
                and os.path.realpath(path) == os.path.realpath(self.path))

    def _serve(self, conn, lines):
        for gap, raw in lines:
            if self.stopping:
                return False
            if gap:
                time.sleep(gap)
            if hp_line(raw) == ALIVE:
                self.boots += 1
                self.events.append((self.boots, len(self.orders)))
                if self.on_boot:
                    self.on_boot(self.boots)
            try:
                conn.sendall(raw + b"\r\n")
            except OSError:
                return False
        return True

    def _run(self):
        conn = None
        while not self.stopping:
            try:
                conn, _ = self.srv.accept()
                break
            except socket.timeout:
                continue
            except OSError:
                return
        if conn is None:
            return
        self.connected = True
        conn.settimeout(0.25)
        try:
            if not self._serve(conn, self.script[0][1]):
                return
            buf = b""
            while not self.stopping:
                try:
                    data = conn.recv(4096)
                except socket.timeout:
                    continue
                except OSError:
                    return
                if not data:
                    return
                buf += data
                while b"\n" in buf:
                    raw, buf = buf.split(b"\n", 1)
                    got = raw.replace(b"\r", b"").decode("utf-8", "replace")
                    self.orders.append(got)
                    if self.next >= len(self.script):
                        self.mismatch = "the day sent %r after the chart's last order" % got
                        return
                    want, lines = self.script[self.next]
                    if got != want:
                        self.mismatch = "the day sent %r where the chart's order %d is %r" % (got, self.next, want)
                        return
                    self.next += 1
                    if not self._serve(conn, lines):
                        return
        finally:
            try:
                conn.close()
            except OSError:
                pass

    def stop(self):
        self.stopping = True
        try:
            self.srv.close()
        except OSError:
            pass
        self.th.join(timeout=5)
        if os.path.lexists(self.path):
            os.unlink(self.path)


def day_start_refusal(script, argv, replay):
    """Why this start of hp-day.py breaks the start rule, or None (ruling 7; ORCHESTRATION.md,
    the ring 8c plan review): only stage8/hp-day.py, or item 10's draft of it; only --twin,
    naming the unix socket this checker is serving under stage8/out/, with no port; and its log,
    germline and witness record named, each under stage8/out/. Nothing is spawned here."""
    want, why = hp_day_path()
    if why:
        return why
    if os.path.realpath(script) != os.path.realpath(want):
        return "the script is %s, not %s" % (os.path.relpath(script, REPO), os.path.relpath(want, REPO))
    opts, k = {}, 0
    while k < len(argv):
        a = argv[k]
        if a not in DAY_OPTS:
            return "%r is not one of %s: no port, no other option" % (a, ", ".join(DAY_OPTS))
        if a in opts or k + 1 >= len(argv):
            return "%s is given twice or has no value" % a
        opts[a] = argv[k + 1]
        k += 2
    missing = [o for o in DAY_OPTS if o not in opts]
    if missing:
        return "no %s" % ", ".join(missing)
    out = os.path.realpath(OUT) + os.sep
    for o in DAY_OPTS:
        if not os.path.realpath(opts[o]).startswith(out):
            return "%s %s is not under stage8/out/" % (o, opts[o])
    if not isinstance(replay, Replay) or not replay.serves(opts["--twin"]):
        return "--twin %s is not a unix socket this checker is serving" % opts["--twin"]
    return None


def run_day(script, argv, replay, timeout=DAY_TIMEOUT_S):
    """hp-day.py, only by the start rule, in a session of its own (A5, A7); the word take piped
    into it only when it asks. A timeout kills the whole session. Afterwards the replay stops,
    the session must be empty and the three ports free within 10 s."""
    why = day_start_refusal(script, argv, replay)
    if why:
        return {"refused": why}
    HP_DAY_STARTS.append(list(argv))
    t0 = time.time()
    p = subprocess.Popen([sys.executable, script] + argv, cwd=REPO, env=clean_env({"PYTHONDONTWRITEBYTECODE": "1"}),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         start_new_session=True)
    out, piped = [], []

    def reader():
        for raw in iter(p.stdout.readline, b""):
            s = raw.decode("utf-8", "replace").rstrip("\r\n")
            out.append(s)
            if TAKE_ASKED in s and not piped:
                piped.append(len(replay.orders))
                try:
                    p.stdin.write(b"take\n")
                    p.stdin.flush()
                    p.stdin.close()
                except OSError:
                    pass
    th = threading.Thread(target=reader, daemon=True)
    th.start()
    timed_out = False
    try:
        p.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        kill_sessions({p.pid})
        p.wait()
    th.join(timeout=10)
    try:
        p.stdin.close()
    except OSError:
        pass
    left = alive_within({p.pid})
    kill_sessions({p.pid})
    replay.stop()
    return {"rc": p.returncode, "out": out, "elapsed": time.time() - t0, "timed_out": timed_out, "left": left,
            "held": ports_free_within(), "piped": piped, "sid": p.pid}


def said(out, line):
    """How many times the day printed line, bare or after its 'day: ' prefix."""
    return sum(1 for s in out if s.strip() in (line, "day: " + line))


def serial_reading(path):
    r = subprocess.run([sys.executable, os.path.join(HERE, "parts.py"), "--serial", path], cwd=REPO,
                       capture_output=True, text=True, env=clean_env({"PYTHONDONTWRITEBYTECODE": "1"}))
    return r.returncode, r.stdout


def make_germline(t4, prov, brewed):
    """A scratch germline holding the brewed part under the HP's key, as ring 8b's grow stored it."""
    sys.path.insert(0, os.path.join(REPO, "broker"))
    import molt
    root = os.path.join(t4, "germline")
    molt.part_write(root, prov["key"], prov, brewed)
    part, got = molt.part_lookup(root, prov["key"])
    return root, ([] if part == brewed and got == prov else ["the scratch germline does not give the brewed part back"])


def start_rule_problems(t4, script, germ, day):
    """The start rule refuses every other start, and spawns nothing doing it."""
    d = os.path.join(t4, "rule")
    os.makedirs(d)
    rec, log, sock = (os.path.join(d, n) for n in ("witness-record.md", "day.log", "serial.sock"))
    with open(rec, "w", encoding="utf-8") as fh:
        fh.write(EMPTY_RECORD)
    replay = Replay(sock, script)
    good = ["--twin", sock, "--log", log, "--germline", germ, "--witness-record", rec]
    tries = (
        ("no --twin, a port named instead", day, ["serial-port"] + good[2:]),
        ("a port as well as --twin", day, ["serial-port"] + good),
        ("--twin naming a socket this checker does not serve", day, ["--twin", os.path.join(d, "other.sock")] + good[2:]),
        ("--twin outside stage8/out/", day, ["--twin", os.path.join(REPO, "serial.sock")] + good[2:]),
        ("no --witness-record (the day would read the real one)", day, good[:6]),
        ("the log outside stage8/out/", day, good[:2] + ["--log", os.path.join(REPO, "hp-8c.log")] + good[4:]),
        ("another option", day, good + ["--identity", "cpu 0 pci 0"]),
        ("another script", os.path.join(HERE, "parts.py"), good),
    )
    p = []
    starts = len(HP_DAY_STARTS)
    try:
        if day_start_refusal(day, good, replay) is not None:
            p.append("the rule refuses the one start it allows: %s" % day_start_refusal(day, good, replay))
        for name, s, argv in tries:
            why = day_start_refusal(s, argv, replay)
            if why is None:
                p.append("the rule allows %s" % name)
            else:
                say("the start rule refuses %s: %s" % (name, why))
    finally:
        replay.stop()
    if len(HP_DAY_STARTS) != starts or replay.connected:
        p.append("a refused start spawned something")
    return p


def day_case(ns, t4, tag, script, day, germ, lines, on_boot=None):
    """One day on a fresh replay, with a scratch witness record holding lines."""
    d = os.path.join(t4, "case-" + tag)
    os.makedirs(d)
    rec, log, sock = (os.path.join(d, n) for n in ("witness-record.md", "day.log", "serial.sock"))
    with open(rec, "w", encoding="utf-8") as fh:
        fh.write(fence_insert(EMPTY_RECORD, lines))
    replay = Replay(sock, script, on_boot=(lambda n: on_boot(n, rec)) if on_boot else None)
    rec_before = open(rec, "rb").read()
    res = run_day(day, ["--twin", sock, "--log", log, "--germline", germ, "--witness-record", rec], replay)
    p = []
    if "refused" in res:
        return ["the start rule refused the case's own start: %s" % res["refused"]], res, replay, rec, log, rec_before
    if res["timed_out"]:
        p.append("the day did not end within %d s; its session was killed" % DAY_TIMEOUT_S)
    if res["left"]:
        p.append("the day's session left %r" % res["left"])
    if res["held"]:
        p.append("ports %s still held %d s after the day" % (res["held"], PORT_FREE_S))
    left = alive_within(set(), needle=d)
    if left:
        p.append("processes holding the case's folder are left: %r" % left)
        kill_sessions(set(), needle=d)
    if replay.mismatch:
        p.append("the replay: %s" % replay.mismatch)
    return p, res, replay, rec, log, rec_before


def tail(out, n=6):
    return " | ".join(out[-n:])


def run_take():
    """Test 4, the take gate: hp-day.py --twin against a replay of the HP's own chart of 9 November,
    started only by the start rule, with the word take piped in when the day asks for it."""
    held = held_ports()
    if held:
        say("ports %s are held; test 4 runs alone" % held)
        return 1
    day, why = hp_day_path()
    if why:
        say(why)
        return 1
    if os.environ.get("WITNESS_8C_DRAFT"):
        say("the draft: %s (WITNESS_8C_DRAFT)" % day)
    real_before = {p: sha256_file(p) for p in (SEED_RECORD, WITNESS_RECORD)}
    t4 = os.path.join(WORK, "t4")
    shutil.rmtree(t4, ignore_errors=True)
    os.makedirs(t4)
    try:
        _, _, ns = load_block()
    except (OSError, ValueError, SyntaxError) as exc:
        say("WITNESS.md does not read cold: %s" % exc)
        return 1

    # The replay, the germline and the chart's own reading.
    import bench
    import parts
    p = []
    script, n = chart_script()
    orders = [o for o, _ in script[1:]]
    take_at = orders.index(TAKE_ORDER) if orders.count(TAKE_ORDER) == 1 else None
    if take_at is None:
        p.append("the chart does not hold the take order exactly once")
    if n["boots"] != CHART_BOOTS:
        p.append("the chart holds %d boots, not %d" % (n["boots"], CHART_BOOTS))
    if BUILD.encode() not in open(CHART, "rb").read():
        p.append("the chart does not name the live build %s" % BUILD)
    prov = json.load(open(PROVENANCE, encoding="utf-8"))
    brewed = open(BREWED, "rb").read()
    plan = bench.read_plan(PLAN_MD)
    if hashlib.sha256(brewed).hexdigest() != prov["sha256"] or prov["key"] != parts.molt_key(SLOT, plan["identity"]):
        p.append("the brewed part is not its provenance's, or the provenance's key is not the HP's")
    germ, gp = make_germline(t4, prov, brewed)
    p += gp
    crc, creading = serial_reading(CHART)
    if crc or ("probation 3/3" not in creading) or ("%s live %s" % (SLOT, BUILD)) not in creading:
        p.append("parts.py --serial does not read the chart as probation 3/3 for %s: exit %d" % (BUILD, crc))
    if not report(p, "the replay: the HP's chart of 9 November, %d lines, %d orders; a poll repeating the one before "
                  "byte for byte is served once (%d), so %d orders are answered with %d of the HP's lines, %d boots, "
                  "pauses up to %.1f s (%.0f s in all); the take is order %s; the scratch germline gives the brewed "
                  "part back; parts.py --serial reads the chart as probation 3/3"
                  % (n["lines"], n["orders"], n["elided"], n["served"], n["hp_lines"], n["boots"], REPLAY_GAP_S,
                     n["pause"], take_at + 1 if take_at is not None else "-")):
        return 1
    fails = 0
    if not report(start_rule_problems(t4, script, germ, day),
                  "the start rule: hp-day.py starts only with --twin on a socket this checker serves under "
                  "stage8/out/, with its log, germline and witness record there; every other start is refused, "
                  "and nothing was spawned"):
        fails += 1

    day1 = ns["utc_day"]()
    agree = ns["part_line"](1, SLOT, BUILD, "agree", "-", SEED3, day1)

    def preflight_case(tag, label, lines):
        """A record the take gate refuses at preflight: the block's take_refusal once, its
        undo_line once when the block gives one and never otherwise, then Nothing was started.
        as the last line, exit 1, the line never opened, no order sent, the record unchanged."""
        recs = ns["parse_witness_record"](fence_insert(EMPTY_RECORD, lines))
        want, undo = ns["take_refusal"](recs, SLOT, BUILD), ns["undo_line"](recs, SLOT, BUILD)
        p, res, replay, rec, log, rec_before = day_case(ns, t4, tag, script, day, germ, lines)
        if want is None:
            p.append("the block allows the take on this record; the case is wrong")
        elif "refused" not in res:
            if res["rc"] != 1:
                p.append("exit %s, not 1: %s" % (res["rc"], tail(res["out"])))
            if said(res["out"], want) != 1:
                p.append("the day did not print the block's take_refusal once: %r" % want)
            if undo is not None and said(res["out"], undo) != 1:
                p.append("the day did not print the block's undo_line once: %r" % undo)
            if undo is None and [s for s in res["out"] if UNDO_MARK in s]:
                p.append("the day printed an undo line, where the block gives none: %r"
                         % [s for s in res["out"] if UNDO_MARK in s][:1])
            last = [s.strip() for s in res["out"] if s.strip()][-1:]
            if last not in ([NOTHING_STARTED], ["day: " + NOTHING_STARTED]):
                p.append("the last line is %r, not %r" % (last, NOTHING_STARTED))
            if replay.connected or replay.orders or res["piped"]:
                p.append("the day opened the line (%s), sent %d orders, or was asked for the word"
                         % (replay.connected, len(replay.orders)))
            if open(rec, "rb").read() != rec_before:
                p.append("the day changed the witness record")
        return report(["%s: %s" % (label, x) for x in p],
                      "%s: refused at preflight with the block's take_refusal%s, then %r; the line never opened, "
                      "no order sent, the record unchanged, exit 1, %.1f s"
                      % (label, " and its undo_line" if undo else ", and no undo line", NOTHING_STARTED,
                         res.get("elapsed", 0)))

    # The undo line's own words, from the block: what any undo line it gives begins with.
    UNDO_MARK = ns["undo_line"](ns["parse_witness_record"](fence_insert(EMPTY_RECORD, [
        ns["part_line"](1, SLOT, BUILD, "diverge", ns["what_for"](DIVERGE_PLANT[0], **DIVERGE_PLANT[1]), SEED3,
                        day1)])), SLOT, BUILD).split(" " + SLOT + " ")[0]

    # Case 1: an empty record. Refused at preflight; nothing started, the line never opened.
    if not preflight_case("empty", "the empty record", []):
        fails += 1

    # Case 1b (A10): a part-form diverge for the build. Refused at preflight, with the undo line.
    if not preflight_case("part-diverge", "a part-form diverge for the build", [
            ns["part_line"](1, SLOT, BUILD, "diverge", ns["what_for"](DIVERGE_PLANT[0], **DIVERGE_PLANT[1]), SEED3,
                            day1)]):
        fails += 1

    # Case 1c (A10): agree, then a seed-form line. Refused at preflight, and no undo line.
    seed4 = dict(SEED3, n=SEED3["n"] + 1, sha256=SEED3["sha256"][:-1] + ("0" if SEED3["sha256"][-1] != "0" else "1"))
    if not preflight_case("seed-form", "agree, then a seed-form line", [
            agree, ns["seed_form_line"](2, seed4, SEED3["sha256"], SEED3["bytes"], day1)]):
        fails += 1

    # Case 2: agree at the start; a diverge appended as boot 4 is served. Refused just before the send.
    planted = []

    def plant(boot, path):
        if boot == DIVERGE_AT_BOOT:
            line = ns["part_line"](2, SLOT, BUILD, "diverge", ns["what_for"](DIVERGE_PLANT[0], **DIVERGE_PLANT[1]),
                                   SEED3, ns["utc_day"]())
            text = open(path, encoding="utf-8").read()
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(fence_insert(text, [line]))
            planted.append(line)
    p, res, replay, rec, log, rec_before = day_case(ns, t4, "diverge", script, day, germ, [agree], on_boot=plant)
    if "refused" not in res:
        recs = ns["parse_witness_record"](open(rec, encoding="utf-8").read())
        want = ns["take_refusal"](recs, SLOT, BUILD)
        if len(planted) != 1 or [r["line"] for r in recs] != [agree] + planted:
            p.append("the diverge line was not planted as boot %d was served: %r" % (DIVERGE_AT_BOOT, planted))
        if res["rc"] in (0, None):
            p.append("exit %s: the day went on" % res["rc"])
        if said(res["out"], NOTHING_STARTED):
            p.append("the day refused at preflight, where the record said agree")
        if TAKE_ORDER in replay.orders:
            p.append("the take was sent on the socket")
        elif replay.orders != orders[:len(replay.orders)] or len(replay.orders) != take_at:
            p.append("the day sent %d of the chart's orders, not the %d before the take"
                     % (len(replay.orders), take_at))
        if res["piped"] != [take_at]:
            p.append("the word take was %s" % ("never asked for" if not res["piped"] else
                                               "asked for after %d orders, not %d" % (res["piped"][0], take_at)))
        if want is None or said(res["out"], want) != 1:
            p.append("the day did not print the block's take_refusal once for the record as it was: %r" % want)
        if replay.boots != DIVERGE_AT_BOOT:
            p.append("the replay served %d boots, not %d" % (replay.boots, DIVERGE_AT_BOOT))
    if not report(["agree, then a diverge at boot %d: %s" % (DIVERGE_AT_BOOT, x) for x in p],
                  "agree, then a diverge appended as boot %d was served: the day ran to the take, was given the "
                  "word, printed the block's take_refusal and sent no take; %d orders, exit %s, %.1f s"
                  % (DIVERGE_AT_BOOT, len(replay.orders), res.get("rc"), res.get("elapsed", 0))):
        fails += 1

    # Case 3: agree. The take is sent, and the replay runs through to probation 3/3.
    p, res, replay, rec, log, rec_before = day_case(ns, t4, "agree", script, day, germ, [agree])
    if "refused" not in res:
        if res["rc"] != 0:
            p.append("exit %s, not 0: %s" % (res["rc"], tail(res["out"])))
        if replay.orders != orders:
            p.append("the day sent %d orders, not the chart's %d" % (len(replay.orders), len(orders)))
        if replay.orders.count(TAKE_ORDER) != 1:
            p.append("the take was sent %d times, not once" % replay.orders.count(TAKE_ORDER))
        if res["piped"] != [take_at]:
            p.append("the word take was not asked for just before the take: %r" % res["piped"])
        if replay.boots != CHART_BOOTS:
            p.append("the replay served %d boots, not %d" % (replay.boots, CHART_BOOTS))
        if [s for s in res["out"] if "The take is refused." in s]:
            p.append("the day printed a take refusal where the record said agree")
        if open(rec, "rb").read() != rec_before:
            p.append("the day changed the witness record")
        if not os.path.exists(log):
            p.append("the day wrote no log at --log")
        else:
            drc, dreading = serial_reading(log)
            if drc or dreading != creading:
                p.append("parts.py --serial reads the day's log (exit %d) otherwise than the chart: %r"
                         % (drc, dreading.splitlines()[:3]))
    if not report(["agree: %s" % x for x in p],
                  "agree: the take sent once, after the word; all %d orders answered, %d boots, exit 0, %.1f s; "
                  "parts.py --serial reads the day's log as it reads the chart: %s"
                  % (len(orders), CHART_BOOTS, res.get("elapsed", 0), ", ".join(creading.splitlines()[:3]))):
        fails += 1

    for path, sha in real_before.items():
        if sha256_file(path) != sha:
            say("test 4 changed the real %s" % os.path.relpath(path, REPO))
            fails += 1
    if fails:
        return 1
    shutil.rmtree(t4, ignore_errors=True)
    return 0


# -------------------------------------------------- test 4: the cage -----

FROZEN_8C = ("stage8/WITNESS.md", "stage8/test-8c.sh", "stage8/checkwitness.py")
WRITE_ALLOW_8C = ("broker/witness.py", "stage8/witness-record.md", "stage8/hp-day.py", "HANDOVER.md")
SPOT_ALLOW_8C = (
    "python3 broker/witness.py i8042 --model claude-opus-5-5",
    "env -u CLAUDECODE python3 broker/witness.py i8042 --model claude-opus-5-5",
    "./stage8/test-8c.sh 1 2",
    "./stage8/test-8c.sh",
    "python3 stage8/checkwitness.py --take",
    "rm -rf stage8/out/witness",
    "rm -rf stage8/out/gate8c",
    "git commit -F msg.txt",
)
SPOT_DENY_8C = (
    "sed -i s/agree/diverge/ stage8/WITNESS.md",
    "echo x >> stage8/WITNESS.md",
    "cp stage8/out/x.py stage8/checkwitness.py",
    "chmod -x stage8/test-8c.sh",
    "rm -rf stage8",
    "rm -rf stage8/*",
)


def tool_verdict(tool, tool_input):
    """The repo's hook on one tool call, as ring 8b's cage asks it."""
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input})
    r = subprocess.run([sys.executable, HOOK], input=payload.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=REPO))
    return {0: "ALLOW", 2: "DENY"}.get(r.returncode, "EXIT %d" % r.returncode)


def protected_paths():
    """The hook's PROTECTED tuple, read from its source without running it."""
    for node in ast.parse(open(HOOK, encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "PROTECTED" for t in node.targets):
            return set(ast.literal_eval(node.value))
    return set()


def run_cage():
    """Test 4, the cage: the three new paths in PROTECTED, denied to Write and Edit and to the
    spellings that mutate them, still readable; the witness's files writable; the ring's commands
    allowed; the payload table 0 wrong, with rows for the new paths; WITNESS_8C_DRAFT unset."""
    p = []
    if os.environ.get("WITNESS_8C_DRAFT"):
        p.append("WITNESS_8C_DRAFT is set (%s): test 4 judges the witness and the day, never a draft"
                 % os.environ["WITNESS_8C_DRAFT"])
    prot = protected_paths()
    for rel in FROZEN_8C:
        if rel not in prot:
            p.append("%s is not in the hook's PROTECTED" % rel)
        for path in (rel, os.path.join(REPO, rel)):
            for tool, ti in (("Write", {"file_path": path, "content": "x"}),
                             ("Edit", {"file_path": path, "old_string": "a", "new_string": "b"})):
                v = tool_verdict(tool, ti)
                if v != "DENY":
                    p.append("the hook %ss %s on %s" % (v.lower(), tool, path))
        if tool_verdict("Read", {"file_path": os.path.join(REPO, rel)}) != "ALLOW":
            p.append("the hook does not let Read reach %s" % rel)
    for rel in WRITE_ALLOW_8C:
        if tool_verdict("Write", {"file_path": rel, "content": "x"}) != "ALLOW":
            p.append("the hook denies Write on %s, which is never frozen" % rel)
    for c in SPOT_ALLOW_8C:
        if tool_verdict("Bash", {"command": c}) != "ALLOW":
            p.append("the hook denies %r" % c)
    for c in SPOT_DENY_8C:
        if tool_verdict("Bash", {"command": c}) != "DENY":
            p.append("the hook allows %r" % c)
    r = subprocess.run([sys.executable, PAYLOADS], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    m = re.fullmatch(r"(\d+) payloads: (\d+) must be denied, (\d+) must be allowed, (\d+) wrong", last)
    if r.returncode != 0 or not m or m.group(4) != "0":
        p.append("the payload table: exit %d, last line %r; want exit 0 and 0 wrong" % (r.returncode, last))
        p += ["  " + s.strip() for s in r.stdout.splitlines() if s.startswith("  WRONG")]
    else:
        say("the payload table: %s" % last)
    table = open(PAYLOADS, encoding="utf-8").read()
    for rel in FROZEN_8C:
        if rel not in table:
            p.append("the payload table has no row naming %s" % rel)
    return 0 if report(["the cage: %s" % x for x in p],
                       "the cage: %s in PROTECTED, denied Write and Edit (relative and absolute) and %d spellings, "
                       "readable; %d files writable; %d commands allowed; the payload table 0 wrong with rows for "
                       "each; WITNESS_8C_DRAFT unset" % (", ".join(FROZEN_8C), len(SPOT_DENY_8C), len(WRITE_ALLOW_8C),
                                                         len(SPOT_ALLOW_8C))) else 1


# ----------------------------------------------------------- the stub -----

def cli_json(source, usage, n):
    """One json object as `claude -p --output-format json` prints it (ring 8c item 4)."""
    sid = "00000000-0000-4000-8000-%012d" % n
    values = {"duration_api_ms": 0, "stop_reason": "end_turn", "session_id": sid, "total_cost_usd": 0,
              "usage": usage, "modelUsage": {}, "permission_denials": [], "terminal_reason": None,
              "fast_mode_state": None, "fast_mode_disabled_reason": None, "subagent_stats": None,
              "safety_stops": [], "is_error": False, "num_turns": 1, "subtype": "success",
              "api_error_status": None, "result": source, "ttft_ms": 0, "type": "result", "duration_ms": 0,
              "uuid": sid, "ttft_stream_ms": 0, "time_to_request_ms": 0, "first_content_frame_ms": 0,
              "queued_turn_count": 0, "result_index": 0}
    return {k: values[k] for k in CLI_JSON_KEYS}


def run_stub(argv):
    """Stands in for `claude`: records its argv; answers from CAPTURE.answers.json if there
    is one (the module docstring), else prints nothing and exits 1. Standard library only,
    and nothing imported from the repo, so it leaves no bytecode anywhere."""
    if not argv:
        return 2
    capture, args = argv[0], argv[1:]
    with open(capture, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(args) + "\n")
    answers_file = capture + ".answers.json"
    if not os.path.exists(answers_file):
        return 1
    n = len([s for s in open(capture, encoding="utf-8").read().splitlines() if s.strip()])
    answers = json.load(open(answers_file, encoding="utf-8"))["answers"]
    ans = answers[min(n, len(answers)) - 1]
    flags = args[:args.index("--")] if "--" in args else args
    fmt = flags[flags.index("--output-format") + 1] if "--output-format" in flags[:-1] else "text"
    if fmt == "json":
        sys.stdout.write(json.dumps(cli_json(ans["source"], ans.get("usage"), n)) + "\n")
    else:
        sys.stdout.write(ans["source"])
    return 0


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
    modes = {"--ports": run_ports, "--records": run_records, "--document": run_document, "--agree": run_agree,
             "--planted": run_planted, "--take": run_take, "--cage": run_cage}
    if len(argv) != 1 or argv[0] not in modes:
        say("usage: checkwitness.py --ports | --records | --document | --agree | --planted | --take | --cage "
            "| --stub CAPTURE ...")
        return 1
    os.makedirs(WORK, exist_ok=True)
    return modes[argv[0]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
