#!/usr/bin/env python3
"""The GermOS broker for Stage 8 ring 8a - the molt.

Everything ring 7b's broker does, this one does, by IMPORT and never by
edit: the framing, the record, the listener, the install path and the
twin are the frozen wire.Wire's. What this file adds is stage8/PARTS.md's
request and part frame: a grow body beginning "molt " is claimed here (as
plans.Installer claims "install "), and everything else falls through to
wire.Wire, so "! test app", "! install echo" and the relay behave as at
ring 7c.

The frame and the key are never spelled here. They are PARTS.md's own
Python, read cold through stage8/parts.py: request_body, molt_key,
part_frame, check_part, and the fixture table's thresholds.

In --mock mode nothing outside the repository is ever called.
"! molt i8042" is answered with one of the five committed fixtures,
stage8/fixtures/i8042-<part>.bin, in a part frame with the fixture
table's threshold and source 0; nothing is rehearsed. A slot other than
i8042, or a body that is not PARTS.md's request, gets a refusal frame.
--part-file and --part-threshold serve any part the same way, for ring
8b's rehearsal.

Ring 8b, the first molt (stage8/plan-8b.md):

--grow SLOT is the pipeline, run on the host before the machine asks,
because it takes longer than the guest's 600 s wait: a candidate from the
real backend by the plan (or --canned, the gate's), the door, the bench,
the differential, the measures, the rehearsal, the verdict by the plan's
rule, all to stdout; on "beats" the part is stored in the germline under
the key the plan's identity builds.

--collect serves the germline and calls no backend at all: "! molt i8042"
is answered at once from it, with source 1, if the guest's own identity
builds a key that holds a part, and refused otherwise. A stray "? x" or
"! x" typed during the HP's free use spends nothing. The identity is still
read by the guest at the request, so a part reaches only the machine it
was grown for.

Ring 8c (stage8/plan-8c.md item 4): --grow --output-format json asks the
backend for claude -p's json, reads the source from its `result`, and
prints one line per call, assembled or not, apart from the verdict:
"candidate <n> round <r>: tokens in <a> out <b> cache-read <c> cache-write
<d>, <s> s". Text stays the default, so ring 8b's path is unchanged.

Neither --grow nor anything else in this file ever touches an API key:
refuse_api_keys ends the process first if one is in the environment.

Ring 8d, the disk (stage8/plan-8d.md item 19; PARTS.md's "Ring 8d: the
disk" is the contract, read cold through stage8/parts8d.py):

--grow disk is the disk slot's pipeline: plans/parts/disk.md read cold by
stage8/bench-disk.py; the Identity rule (a run that could reach the real
backend, judged by what it will run: could_reach_claude, refuses the
placeholder whatever it is given, names no other identity than the plan's
and no other plan than plans/parts/disk.md; a canned or stub run grows for
the twin's identity, TWIN_DISK_IDENTITY, alone, placeholder or not, so its
part never sits at the HP's key, whatever germline it writes to); the
door by the ring 8d block; the disk bench on both disks; the differential;
the measures by disk.md's verdict_both; the rehearsal by
stage8/rehearse8d.py --with-live; the germline entry, its provenance
carrying both disks' measures. A grow in which no candidate was judged
says "no verdict", writes nothing and exits 2. The disk brief is PARTS.md
verbatim: "A part" and "ABI 3's service table", ring 8d's opening and what
it supersedes, and its sections on a disk part, the bench and the disk's
table; disk.md verbatim and the key are in the prompt.

--max-calls N: at most N backend calls for the whole grow, and one call a
candidate (W5: a candidate that does not assemble on its one call is
spent). It is the disk slot's; its default is disk.md's "calls", and above
disk.md's candidates it is refused (W5's "at most 6" needs the owner's
word and code). The i8042 grow keeps ring 8b's path, three assembly rounds
a candidate.

--collect serves the disk slot from the germline as it serves i8042,
with disk.md's threshold (boots, sweeps, reads) in the frame; the record
keeps the slot and the identity the guest sent (sitting 1 takes the HP's
identity from it). --mock and --part-file serve i8042 alone.

--hold-s S holds the answer to one question, "? hold", for S seconds
before sending it (plan amendment A1). The checker never relies on it: it
measures the wait itself, from the guest's side.

This file is NOT frozen (ring 8a plan decision 14, deviation 5): ring
8b's real grow path lives here. The criterion stays frozen because the
checker never trusts the mock - it rebuilds every expected frame from
PARTS.md and the frozen .bin and compares it with this file's record,
byte for byte. Standard library only.

Usage:
    python3 broker/molt.py --mock                 # serves i8042-good
    python3 broker/molt.py --mock --part hang     # serves i8042-hang
    python3 broker/molt.py --mock --hold-s 60     # "? hold" answered after 60 s
    python3 broker/molt.py --collect              # the germline, i8042 and disk
    env -u CLAUDECODE python3 broker/molt.py --grow disk --model claude-opus-5-5 --max-calls 2

Prints "listening on 127.0.0.1:<port>" to stdout once bound.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "stage8"))
from broker import (DEFAULT_PORT, mock_answer, to_wire, log)  # noqa: E402
from germline import serve, refusal_frame  # noqa: E402
from glass import ABI as ABI2  # noqa: E402
import twin  # noqa: E402
from plans import PLANS_DIR  # noqa: E402
from pointer import mock_point  # noqa: E402
import wire  # noqa: E402
from wire import Wire, LINES  # noqa: E402
import bench  # noqa: E402  - stage8/bench.py, the plan read cold and the verdict
import parts  # noqa: E402  - PARTS.md's Python, checked against its prose at import

PARTS_DOC = os.path.join(REPO, "stage8", "PARTS.md")
DISK_PLAN = os.path.join(REPO, "plans", "parts", "disk.md")


def load_8d():
    """PARTS.md's frozen block and its ring 8d block in one namespace (parts8d.py's rule)."""
    import parts8d
    _, g, _ = parts8d.load8d(PARTS_DOC)
    return g


def bench_disk():
    """stage8/bench-disk.py, loaded by path (its name has a hyphen)."""
    spec = importlib.util.spec_from_file_location("bench_disk", os.path.join(REPO, "stage8", "bench-disk.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


try:
    G8 = load_8d()
    G8_WHY = None
except Exception as _exc:  # noqa: BLE001 - as disk_threshold: a block that will not run never stops i8042
    G8 = None                    # no ring 8d section that reads: the disk slot is unknown, i8042 unchanged
    G8_WHY = "%s: %s" % (type(_exc).__name__, _exc)
G8_NAMES = ("SLOTS", "molt_key", "check_part", "TWIN_DISK_IDENTITY")    # what this file takes from the block
if G8 is not None and any(n not in G8 for n in G8_NAMES):
    G8_WHY = "the block defines no %s" % ", ".join(n for n in G8_NAMES if n not in G8)
    G8 = None
SLOTS = list(G8["SLOTS"]) if G8 else list(parts.SLOTS)

# --------------------------------------------------------------- the molt --
# stage8/PARTS.md, "The request and the part frame".

STAGE8_OUT = os.path.join(REPO, "stage8", "out")
DEFAULT_IMAGE = os.path.join(STAGE8_OUT, "esp.img")
DEFAULT_WORKDIR = os.path.join(STAGE8_OUT, "molt", "rehearsal", "twin")
IDENT_RE = re.compile(r"cpu [0-9a-f]{8} pci [0-9a-f]{4}:[0-9a-f]{4}:[0-9a-f]{2}")
HOLD_QUESTION = b"hold"


def is_molt(body):
    return body == "molt" or body.startswith("molt ")


def molt_request(body):
    """(slot, identity) from a molt body, or (None, why) when it is not
    PARTS.md's request byte for byte."""
    words = body.split(" ", 2)
    if len(words) != 3 or not words[1]:
        return None, "molt request malformed: want molt <slot> cpu <8 hex> pci <vvvv:dddd:rr>"
    slot, ident = words[1], words[2]
    if not IDENT_RE.fullmatch(ident) or parts.request_body(slot, ident) != body:
        return None, "molt request malformed: want molt <slot> cpu <8 hex> pci <vvvv:dddd:rr>"
    return slot, ident


def mock_part(fate):
    """The fixture the mock serves, checked by PARTS.md's own rules before
    the listener opens: its frame must parse back to the same part and
    the fixture table's threshold."""
    part = parts.fixture(fate)
    frame = parts.part_frame(part, parts.FIXTURES[fate], 0)
    kind, fields, back, threshold, source = parts.parse_frame(frame, "i8042")
    if kind != "part" or back != part or threshold != parts.FIXTURES[fate] or source != 0:
        raise ValueError("fixture %s does not round-trip through PARTS.md's frame" % fate)
    if fields["name"] != fate:
        raise ValueError("fixture %s carries the name field %r" % (fate, fields["name"]))
    return part, frame


# ------------------------------------------------------------ the germline -
# A part's entry: germline/molt-<16 hex of the key's SHA-256>/ holding
# part.bin and provenance.json, or provenance.json alone for "the generic
# stays". The key itself is in the record.

def part_dir(root, key):
    return os.path.join(root, "molt-" + hashlib.sha256(key.encode()).hexdigest()[:16])


def part_lookup(root, key):
    """(part, provenance), (None, provenance) for a recorded "generic stays",
    or (None, None). A record that does not match its part is a miss."""
    d = part_dir(root, key)
    try:
        prov = json.load(open(os.path.join(d, "provenance.json")))
    except (OSError, ValueError):
        return None, None
    if prov.get("key") != key:
        return None, None
    if prov.get("verdict") != "beats":
        return None, prov
    try:
        part = open(os.path.join(d, "part.bin"), "rb").read()
    except OSError:
        return None, None
    if hashlib.sha256(part).hexdigest() != prov.get("sha256"):
        log("germline entry %s does not match its record - treated as a miss" % key)
        return None, None
    return part, prov


def part_write(root, key, prov, part=None):
    d = part_dir(root, key)
    os.makedirs(d, exist_ok=True)
    if part is not None:
        with open(os.path.join(d, "part.bin"), "wb") as fh:
            fh.write(part)
    with open(os.path.join(d, "provenance.json"), "w", encoding="utf-8") as fh:
        json.dump(prov, fh, indent=2)
        fh.write("\n")


# ------------------------------------------------------------ the pipeline -

class Molt(Wire):
    """wire.Wire with PARTS.md's molt request in front of its dispatch.
    fate is the fixture served in mock mode, or None when real. part_file
    serves a part from a file in mock mode (ring 8b's rehearsal). collect
    answers molt requests from the germline and everything else with a
    refusal: no backend at all."""

    def __init__(self, generate, model, root, image, workdir, rehearsal_port, tries,
                 plans_dir=PLANS_DIR, fate=None, part_file=None, part_threshold=None, collect=False):
        super().__init__(generate, model, root, image, workdir, rehearsal_port, tries, plans_dir)
        self.fate = fate
        self.part_file = part_file
        self.part_threshold = part_threshold
        self.collect = collect
        self.germline_root = root

    def grow(self, body):
        if not is_molt(body):
            if self.collect:
                text = "the broker is only collecting today; nothing is grown"
                response = refusal_frame(to_wire(text))
                log("collect: %r refused" % body)
                return response, {"text": body, "key": None, "source": "refused", "generation_calls": 0, "rehearsals": [],
                                  "answer_kind": "refusal", "answer_sha256": hashlib.sha256(response).hexdigest(), "answer": text}
            return super().grow(body)
        return self.molt(body)

    def molt(self, body):
        """Returns (response_frame, record_fields), GERMLINE.md's fields
        plus slot, identity, fixture, threshold, build and the frame."""
        slot, ident = molt_request(body)
        key = None
        part = response = None
        fate = threshold = None
        answer_text = None
        if slot is None:
            answer_text = ident
            ident = None
        else:
            key = parts.molt_key(slot, ident)
            if slot not in SLOTS:
                answer_text = "no part for slot %s: the slot table holds %s" % (slot, ", ".join(SLOTS))
            elif self.collect:
                part, prov = part_lookup(self.germline_root, key)
                if part is None:
                    if prov is not None:
                        answer_text = "the generic stays: this part did not beat it"
                    else:
                        answer_text = "no part grown for this machine"
                elif slot == "disk":
                    # Ring 8d: the frame's threshold is disk.md's, read cold now (PARTS.md's rule: the
                    # threshold comes from the plan). A plan that does not read serves nothing.
                    threshold, why = disk_threshold()
                    if threshold is None:
                        part = None
                        answer_text = "no part served: plans/parts/disk.md does not read (%s)" % why
                    else:
                        fate = prov.get("name")
                        response = parts.part_frame(part, threshold, 1)
                else:
                    t = prov["threshold"]
                    threshold = (t["boots"], t["keyboard bytes"], t["mouse packets"])
                    fate = prov.get("name")
                    response = parts.part_frame(part, threshold, 1)
            elif slot != "i8042":
                # --mock and --part-file serve i8042 alone; a disk part is grown with --grow disk and
                # served with --collect.
                answer_text = "no part for slot %s: the pipeline runs with --grow, the machine collects with --collect" % slot
            elif self.part_file:
                part = open(self.part_file, "rb").read()
                threshold = self.part_threshold
                fate = "file"
                response = parts.part_frame(part, threshold, 0)
            elif self.fate is None:
                answer_text = "no part for slot %s: the pipeline runs with --grow, the machine collects with --collect" % slot
            else:
                fate = self.fate
                threshold = parts.FIXTURES[fate]
                part, response = mock_part(fate)
        if response is None:
            response = refusal_frame(to_wire(answer_text))
            log("molt %r: refused: %s" % (body, answer_text))
        else:
            log("molt %r: %s, %d bytes, threshold %s, key %r" % (body, fate, len(part), threshold, key))
        fields = {
            "text": body,
            "key": key,
            "source": ("germline" if self.collect else "fixture") if part is not None else "refused",
            "generation_calls": self.calls,
            "rehearsals": [],
            "answer_kind": "part" if part is not None else "refusal",
            "answer_sha256": hashlib.sha256(response).hexdigest(),
            "answer": answer_text,
            "slot": slot,
            "identity": ident,
            "fixture": fate,
            "threshold": list(threshold) if threshold else None,
            "build": hashlib.sha256(part).hexdigest() if part is not None else None,
            "frame": response.hex(),
        }
        return response, fields


def disk_threshold():
    """((boots, sweeps, reads), None) from plans/parts/disk.md read cold, or (None, why)."""
    try:
        t = bench_disk().read_plan(DISK_PLAN)["threshold"]
        return (t["boots"], t["sweeps"], t["reads"]), None
    except Exception as exc:  # noqa: BLE001 - a plan that does not read is a refusal, never a dead listener
        return None, "%s: %s" % (type(exc).__name__, exc)


def held(answerer, seconds):
    """The answerer with "? hold" answered after the given wait (A1)."""
    def answer(question):
        if question != HOLD_QUESTION:
            return answerer(question)
        log("? hold: holding the answer for %.0f s" % seconds)
        time.sleep(seconds)
        return b"hold: the mock held this answer for %d s" % round(seconds)
    return answer


# --------------------------------------------------------------- the grow --

REHEARSE = os.path.join(REPO, "stage8", "rehearse8b.py")
DEFAULT_PLAN = os.path.join(REPO, "plans", "parts", "%s.md")


def say(line):
    print(line, flush=True)


def wrap_body(body, name, slot="i8042"):
    """A flat body from the model: its first 12 bytes are the offsets of
    its three entries (init, byte or xfer, health) from the body's start.
    The host adds the header."""
    if len(body) < 13:
        raise ValueError("the body is too short to hold its three offsets")
    offs = struct.unpack_from("<III", body, 0)
    if any(not 12 <= o < len(body) for o in offs):
        raise ValueError("the body's three offsets do not lie inside it: %r" % (offs,))
    return parts.part_header(slot, name, body, offs[0] + 96, offs[1] + 96, offs[2] + 96) + body


def candidate(n, plan, key, failure, args):
    """The n-th candidate: (part, source note) or (None, why)."""
    if args.canned:
        if n > len(args.canned):
            return None, "no canned candidate %d" % n
        return open(args.canned[n - 1], "rb").read(), "canned " + os.path.basename(args.canned[n - 1])
    from claude_backend import grow_part, usage_line

    def each_round(r):
        # Ring 8c: one line per call, in json form, apart from the verdict.
        # The plan's form exactly: candidate <n> round <r>: tokens in <a> out <b> cache-read <c> cache-write <d>, <s> s
        say("candidate %d round %d: %s, %.1f s" % (n, r["round"], usage_line(r["usage"]), r["seconds"]))

    result = grow_part(plan["text"], key, failure, args.timeout or 900.0, args.model, args.backend_cmd,
                       output_format=args.output_format,
                       on_round=each_round if args.output_format == "json" else None)
    if isinstance(result, str):
        return None, result
    body, src = result
    try:
        part = wrap_body(body, "grown%d" % n)
    except ValueError as exc:
        return None, str(exc)
    d = os.path.join(args.workdir_grow, "candidate-%d" % n)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "source.asm"), "w", encoding="utf-8") as fh:
        fh.write(src)
    return part, "the backend, %d bytes of source" % len(src)


def rehearse(part, n, args, script=REHEARSE, extra=()):
    d = os.path.join(args.workdir_grow, "candidate-%d" % n)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "part.bin")
    with open(path, "wb") as fh:
        fh.write(part)
    say("rehearsal: starting (the twin; the spec's gates 1 and 3)")
    p = subprocess.run([sys.executable, script, path, "--workdir", os.path.join(d, "rehearsal"), "--stick", args.stick]
                       + list(extra), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout.splitlines():
        if line.startswith("rehearsal:"):
            say(line)
    last = [l for l in p.stdout.splitlines() if l.startswith("rehearsal: ")][-1:] or [""]
    return p.returncode == 0, last[0]


def refuse(why):
    say("grow: refusing to run: %s" % why)
    return 3


def box_ready():
    """None when nasm runs in its box (claude_backend.box_check: nasm -v), else the refusal's
    words. Item 19g (the fourth review's point 5c): checked once, after every other refusal and
    before the first backend call, in both slots; a canned run calls nothing and is not checked."""
    from claude_backend import box_check
    why = box_check()
    if why:
        return "nasm cannot run in its box, so no call is made: %s" % why
    return None


def run_grow(slot, args):
    """The pipeline. The i8042 slot (ring 8b's path, unchanged): exit 0
    "beats", 1 "the generic stays", whether or not any candidate was judged
    (the witness's grow_unfinished tells the two apart from the lines), and
    3 refused (an API key, or --max-calls or --live-part given, or, item
    19g, nasm's box will not start before the first call); it never exits
    2. The disk slot: run_grow_disk's codes, 2 among them."""
    from claude_backend import refuse_api_keys, model_name
    refuse_api_keys()
    if slot == "disk":
        return run_grow_disk(args)
    if args.max_calls is not None or args.live_part is not None:
        return refuse("--max-calls and --live-part are the disk slot's (W5; the rehearsal with i8042 live); "
                      "the %s grow keeps ring 8b's path" % slot)
    path = args.plan or (DEFAULT_PLAN % slot)
    plan = bench.read_plan(path)
    if not args.canned:
        why = box_ready()
        if why:
            return refuse(why)
    identity = args.identity or plan["identity"]
    key = parts.molt_key(slot, identity)
    t = plan["threshold"]
    model = "canned" if args.canned else (model_name(args.model) if not args.backend_cmd else "stub")
    tries = plan["candidates"] if not args.canned else min(plan["candidates"], len(args.canned))
    say("grow: slot %s, identity %r, key %r" % (slot, identity, key))
    say("grow: plan %s, sha256 %s, corpus %d bytes %s, at most %d candidates, model %s"
        % (os.path.relpath(path, REPO), hashlib.sha256(plan["text"].encode()).hexdigest(), len(plan["pairs"]),
           plan["sha256"], plan["candidates"], model))
    failure = None
    outcome = None
    for n in range(1, tries + 1):
        say("candidate %d: asking" % n)
        part, note = candidate(n, plan, key, failure, args)
        if part is None:
            failure = "no candidate: %s" % note
            say("candidate %d: %s" % (n, failure))
            continue
        say("candidate %d: %d bytes from %s, sha256 %s" % (n, len(part), note, hashlib.sha256(part).hexdigest()))
        try:
            fields = parts.check_part(part, slot)
        except ValueError as exc:
            failure = "the door refused it: %s" % exc
            say("candidate %d: %s" % (n, failure))
            continue
        say("candidate %d: the door passed it, name %s" % (n, fields["name"]))
        try:
            m = bench.run_bench(part, plan, workdir=os.path.join(args.workdir_grow, "candidate-%d" % n, "bench"))
        except RuntimeError as exc:
            failure = "the bench: %s" % exc
            say("candidate %d: %s" % (n, failure))
            continue
        say("bench: corpus %d bytes, null decoder %d instructions, %.1f s" % (m["n"], m["null"], m["wall"]))
        diff = bench.differential(m)
        if diff:
            failure = "the differential failed at corpus byte %d: the generic gave %r, the part gave %r" % (
                diff["index"], diff["generic"], diff["part"])
            say("differential: " + failure)
            outcome = {"verdict": "the generic stays", "reason": failure}
            continue
        say("differential: every event identical")
        res = bench.judge(m, plan)
        for line in res["lines"]:
            say("measure: " + line)
        if res["verdict"] != "beats":
            failure = "the measures: " + "; ".join(res["lines"])
            outcome = dict(res, reason="the measures")
            say("candidate %d: the generic stays by the measures" % n)
            continue
        ok, last = rehearse(part, n, args)
        if not ok:
            failure = "the rehearsal in the twin: %s" % last
            outcome = dict(res, verdict="the generic stays", reason=failure)
            say("candidate %d: %s" % (n, failure))
            continue
        prov = {"key": key, "slot": slot, "identity": identity, "plan": os.path.relpath(path, REPO),
                "plan_sha256": hashlib.sha256(plan["text"].encode()).hexdigest(), "corpus_sha256": plan["sha256"],
                "model": model, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "sha256": hashlib.sha256(part).hexdigest(), "size": len(part), "name": fields["name"],
                "threshold": t, "candidate": n, "null": m["null"],
                "generic": res["generic"], "part": res["part"], "lines": res["lines"], "verdict": "beats"}
        part_write(args.germline, key, prov, part)
        say("verdict: beats")
        say("grow: stored at %s" % os.path.relpath(part_dir(args.germline, key), REPO))
        return 0
    prov = {"key": key, "slot": slot, "identity": identity, "plan": os.path.relpath(path, REPO),
            "plan_sha256": hashlib.sha256(plan["text"].encode()).hexdigest(),
            "model": model, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "verdict": "the generic stays", "failure": failure, "detail": outcome}
    part_write(args.germline, key, prov)
    say("verdict: the generic stays")
    say("grow: the finding is recorded at %s" % os.path.relpath(part_dir(args.germline, key), REPO))
    return 1


# ------------------------------------------------------- the disk's grow ---
# stage8/plan-8d.md item 19. PARTS.md's ring 8d section is the contract, and
# plans/parts/disk.md the pre-registration; neither is spelled here.

REHEARSE_8D = os.path.join(REPO, "stage8", "rehearse8d.py")

# The disk slot's brief: the hard rules first, then PARTS.md verbatim: its
# base sections on a part and on ABI 3's table (BASE_SECTIONS, the header, the
# table's offsets and arguments, the kept registers and the calling
# convention), ring 8d's heading, opening paragraph and "What this section
# supersedes" (the disk's changes to them), then ring 8d's sections on a disk
# part, the bench and the disk's table (DISK_SECTIONS). The size line is
# disk.md's size margin over the generic's 879 bytes (disk.md, "Measures"):
# 879 * 1.05 = 922.95.
DISK_BRIEF = (
    "You are writing a part for GermOS, a tiny operating system grown on each "
    "machine rather than shipped to it: machine code that replaces one of its "
    "drivers, for this machine only. This part is the disk slot's: the AHCI port "
    "that disk_select chose for the notebook and the home (GermOS itself boots "
    "from a USB stick). It will be judged by the rule in the plan below: "
    "every code, every read and the final disk image identical to the old driver's "
    "on a fixed test load, on two disks, and fewer instructions per command. Rules, "
    "all of them hard:\n"
    "- Output ONLY NASM source, nothing else: no prose, no markdown, no code fences. "
    "The first line is `bits 64`, the second `default rel`. It is assembled with "
    "`nasm -f bin`. No `org`, no sections, no `global`, no `extern`. The host refuses, "
    "unassembled, a source that uses any of `incbin`, `%include`, `%require`, `%use`, "
    "`%pathsearch`, `%ipathsearch`, `%depend`, `%iffile`, `%ifnfile`, `%eliffile`, `%elifnfile`, "
    "`%isfile`, `%isnfile`, `%realpath`, `%!`, `[map` or `%line`, even inside a macro or spelled "
    "inside a quoted string: such a source spends its call and is never assembled.\n"
    "- Output the part's BODY, flat. Its first 12 bytes are three u32 offsets from "
    "the start of the body: `dd init, xfer, health`, with those labels; the code and "
    "data follow. The host adds the 96-byte header and its hash; do not write one. "
    "Every offset the sections below count from the header, so the host adds 96 to "
    "each of yours.\n"
    "- Every memory reference is RIP-relative (`default rel` does this for labels). "
    "`[label + reg]` is never RIP-relative: `lea` the label first. No absolute "
    "address, ever. No `dq label`.\n"
    "- Keep all state inside the part and the pages its first `init` takes from the "
    "pool. No SSE/AVX. Use under 4 KB of stack. Stay at or under 922 bytes in all, "
    "with the header: the size is measured.\n"
    "- Touch only the port `init` is given, and only through the service table's "
    "MMIO map. Never reset the controller, never turn on interrupts, never write a "
    "sector you were not asked to write.\n\n"
)
BASE_SECTIONS = ("## A part", "## ABI 3's service table")
RING_8D_HEADING = "## Ring 8d: the disk"
RING_8D_OPENING = "This section adds the **`disk`** slot"     # the opening paragraph's first words
SUPERSEDES = "### What this section supersedes"
DISK_SECTIONS = ("### A part for the disk slot", "### What the bench judges", "### ABI 3's service table, for the disk slot")


def heading_section(text, heading, depth):
    """The section of text under heading (a whole line), to the next heading of depth or less, or None."""
    m = re.search(r"^%s\n" % re.escape(heading), text, re.M)
    if not m:
        return None
    end = re.compile(r"^#{1,%d} " % depth, re.M).search(text, m.end())
    return text[m.start():end.start() if end else None].strip()


def disk_brief():
    """DISK_BRIEF, then PARTS.md verbatim: "## A part" and "## ABI 3's service table";
    ring 8d's heading, its opening paragraph and "What this section supersedes"; and ring
    8d's sections on a disk part, the bench and the disk's table. A missing one is a
    ValueError, never a shorter brief."""
    import parts8d
    with open(PARTS_DOC, encoding="utf-8") as fh:
        doc = fh.read()
    out = []
    for heading in BASE_SECTIONS:
        s = heading_section(doc, heading, 2)
        if s is None:
            raise ValueError("PARTS.md has no %r" % heading)
        out.append(s)
    sec = parts8d.section_of(doc)
    if not sec.startswith(RING_8D_HEADING + "\n"):
        raise ValueError("PARTS.md's ring 8d section does not open with %r" % RING_8D_HEADING)
    para = [p for p in sec.split("\n\n") if p.startswith(RING_8D_OPENING)]
    if len(para) != 1:
        raise ValueError("PARTS.md's ring 8d section has %d paragraphs opening %r, not one" % (len(para), RING_8D_OPENING))
    out.append(RING_8D_HEADING + "\n\n" + para[0].strip())
    for heading in (SUPERSEDES,) + DISK_SECTIONS:
        s = heading_section(sec, heading, 3)
        if s is None:
            raise ValueError("PARTS.md's ring 8d section has no %r" % heading)
        out.append(s)
    return DISK_BRIEF + "\n\n".join(out)


def disk_prompt(plan_text, key, failure):
    """The user turn of a disk grow: the key, disk.md verbatim, and the last failure."""
    prompt = ("The germline key of this part is: %s\nIt is grown for this machine only: the key "
              "carries the machine's CPUID signature and its AHCI function's PCI id, and the guest reads "
              "its own identity when it asks, so this part reaches no other machine.\n\n"
              "The plan, verbatim, which is what you are judged against:\n\n%s\n" % (key, plan_text))
    if failure:
        prompt += ("\nA previous attempt at this part was rejected: %s. Write it again, "
                   "more carefully.\n" % failure)
    return prompt


def disk_candidate(n, plan, key, failure, args, budget, brief):
    """The n-th disk candidate: (part, source note) or (None, why). With the
    backend, one call a candidate, and none once the budget is spent (W5)."""
    if args.canned:
        if n > len(args.canned):
            return None, "no canned candidate %d" % n
        return open(args.canned[n - 1], "rb").read(), "canned " + os.path.basename(args.canned[n - 1])
    if budget["left"] <= 0:
        return None, "the call budget is spent (--max-calls %d)" % budget["max"]
    from claude_backend import grow_part, usage_line

    def each_round(r):
        budget["left"] -= 1
        if args.output_format == "json":
            say("candidate %d round %d: %s, %.1f s" % (n, r["round"], usage_line(r["usage"]), r["seconds"]))

    result = grow_part(plan["text"], key, failure, args.timeout or 900.0, args.model, args.backend_cmd,
                       output_format=args.output_format, on_round=each_round,
                       brief=brief, prompt_of=disk_prompt, rounds=1)
    if isinstance(result, str):
        return None, result
    body, src = result
    try:
        part = wrap_body(body, "grown%d" % n, "disk")
    except ValueError as exc:
        return None, str(exc)
    d = os.path.join(args.workdir_grow, "candidate-%d" % n)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "source.asm"), "w", encoding="utf-8") as fh:
        fh.write(src)
    return part, "the backend, %d bytes of source" % len(src)


def same_path(a, b, inside=False):
    """a is b (or, with inside, lies within b), after every symlink is resolved."""
    a, b = os.path.realpath(a), os.path.realpath(b)
    return a == b or (inside and os.path.commonpath([a, b]) == b)


def could_reach_claude(args):
    """Whether this grow's backend calls could reach the real model, judged by what will be
    run, not by the flags alone (item 19c). A canned run calls nothing. With no --backend-cmd
    the word claude runs. With one, the run counts as real when any word of the command is
    named claude, or is, resolved through PATH and every symlink as subprocess would find it,
    the same file as claude on PATH: --backend-cmd claude, a path to it or a symlink to it, env
    claude, node .../cli.js. A command that does not split counts as real. Not caught, so
    counted as a stub (README, items 19c and 19e): what a wrapper script runs inside itself;
    a shell given the command as a string, as sh -c 'claude ...'; a launcher that fetches
    or finds claude itself, as npx; a versioned claude binary under another name that is not
    the file PATH's claude resolves to. Such a run is still held by the twin-only rule."""
    if args.canned:
        return False
    if not args.backend_cmd:
        return True
    try:
        words = shlex.split(args.backend_cmd)
    except ValueError:
        return True
    found = shutil.which("claude")
    claude = os.path.realpath(found) if found else None
    for w in words:
        path = os.path.abspath(w) if os.sep in w else shutil.which(w)
        if os.path.basename(w) == "claude" or (path and os.path.basename(path) == "claude"):
            return True
        if path and claude and os.path.realpath(path) == claude:
            return True
    return False


def run_grow_disk(args):
    """The disk slot's pipeline. Exit 0 "beats", stored at the key; 1 "the generic stays",
    recorded at the key, when at least one candidate was judged (the door refused it, or the
    bench measured it: the differential, the measures, the rehearsal); 2 "no verdict" when
    none was, with nothing written at the key; 3 refused. Every refusal comes before any
    backend call and before the germline is touched."""
    from claude_backend import model_name
    if G8 is None:
        return refuse("PARTS.md's ring 8d section does not read (%s), so the disk slot is unknown" % G8_WHY)
    bd = bench_disk()
    path = os.path.abspath(args.plan or DISK_PLAN)
    try:
        plan = bd.read_plan(path)
    except (OSError, ValueError, KeyError) as exc:
        return refuse("the plan %s does not read: %s" % (os.path.relpath(path, REPO), exc))
    real = could_reach_claude(args)
    if real and not same_path(path, DISK_PLAN):
        return refuse("--plan %s is not plans/parts/disk.md: a run that could reach the real backend grows by the "
                      "pre-registered plan alone" % os.path.relpath(path, REPO))
    twin = G8["TWIN_DISK_IDENTITY"]
    if real and plan["placeholder"]:
        return refuse("plans/parts/disk.md's Identity is still the placeholder (%r): a run that could reach the "
                      "real backend needs the HP's identity, filled in after sitting 1; --identity does not "
                      "stand in for it" % bd.PLACEHOLDER)
    if not real:
        # Item 19e (the ruling on the review of e4485e4, point 2): a canned or stub disk grow grows for
        # the twin's identity alone, placeholder or not, so its part never sits at the HP's key, in
        # whatever germline it writes to. (Item 19c's refusal of this repo's germline/ is dropped:
        # item 20's frozen test 4 regrows into its tree's own germline/.)
        if args.identity != twin and not (args.identity is None and not plan["placeholder"]
                                          and plan["identity"] == twin):
            return refuse("a canned or stub disk grow takes the twin's identity alone, --identity %r, whether or "
                          "not plans/parts/disk.md's Identity is still the placeholder (given: %r)"
                          % (twin, args.identity))
    elif args.identity is not None:
        if not IDENT_RE.fullmatch(args.identity):
            return refuse("--identity %r is not an identity: want 'cpu <8 hex> pci <vvvv:dddd:rr>'" % args.identity)
        if args.identity != plan["identity"]:
            return refuse("--identity %r is not plans/parts/disk.md's identity %r: a run that could reach the real "
                          "backend grows for the plan's identity alone" % (args.identity, plan["identity"]))
    max_calls = args.max_calls if args.max_calls is not None else plan["calls"]
    if max_calls < 1:
        return refuse("--max-calls %d: a grow needs at least one call" % max_calls)
    if max_calls > plan["candidates"]:
        return refuse("--max-calls %d is above disk.md's %d candidates, one call a candidate: W5's \"at most 6\" "
                      "needs the owner's word and code" % (max_calls, plan["candidates"]))
    if args.live_part is not None and not os.path.isfile(args.live_part):
        return refuse("the live part %s is not a file: the rehearsal runs with i8042 live" % args.live_part)
    if not os.path.isfile(args.stick):
        return refuse("the stick %s is missing: build it first (./stage8/mkimage.sh, then python3 stage8/mkstick.py); "
                      "the rehearsal boots it" % args.stick)
    brief = None
    if not args.canned:
        try:
            brief = disk_brief()
        except (OSError, ValueError) as exc:
            return refuse("the disk brief cannot be built: %s" % exc)
        why = box_ready()
        if why:
            return refuse(why)
    identity = args.identity or plan["identity"]
    key = G8["molt_key"]("disk", identity)
    t = plan["threshold"]
    model = "canned" if args.canned else (model_name(args.model) if real else "stub")
    tries = plan["candidates"] if not args.canned else min(plan["candidates"], len(args.canned))
    budget = {"max": max_calls, "left": max_calls}
    judged = 0      # candidates the door refused or the bench measured: what a "the generic stays" rests on
    plan_sha = hashlib.sha256(plan["text"].encode()).hexdigest()
    say("grow: slot disk, identity %r, key %r" % (identity, key))
    say("grow: plan %s, sha256 %s, loads %s, at most %d candidates, at most %d calls, model %s"
        % (os.path.relpath(path, REPO), plan_sha,
           ", ".join("%s %s" % (k, plan["loads"][k]["sha256"]) for k in ("twin", "hp")),
           plan["candidates"], max_calls, model))
    failure = None
    outcome = None
    for n in range(1, tries + 1):
        say("candidate %d: asking" % n)
        part, note = disk_candidate(n, plan, key, failure, args, budget, brief)
        if part is None:
            failure = "no candidate: %s" % note
            say("candidate %d: %s" % (n, failure))
            continue
        say("candidate %d: %d bytes from %s, sha256 %s" % (n, len(part), note, hashlib.sha256(part).hexdigest()))
        try:
            fields = G8["check_part"](part, "disk")
        except ValueError as exc:
            failure = "the door refused it: %s" % exc
            judged += 1
            say("candidate %d: %s" % (n, failure))
            continue
        say("candidate %d: the door passed it, name %s" % (n, fields["name"]))
        try:
            m = bd.run_bench(part, plan, workdir=os.path.join(args.workdir_grow, "candidate-%d" % n, "bench"))
        except bd.NoVerdict as exc:
            failure = "the bench: %s" % exc
            say("candidate %d: %s" % (n, failure))
            continue
        judged += 1
        for d in m["disks"]:
            say("bench: %s disk, %d sectors on port %d, %d commands, load sha256 %s; null harness %d instructions; "
                "generic %d bytes; %.1f s" % (d["disk"], d["n"], d["port"], d["commands"], d["load_sha256"], d["null"],
                                              d["generic_size"], d["wall"]))
            if d["differential"] is None:
                say("wait (recorded, not judged): %s disk: generic median %d worst %d; part median %d worst %d"
                    % (d["disk"], d["generic_wait"]["median"], d["generic_wait"]["worst"],
                       d["part_wait"]["median"], d["part_wait"]["worst"]))
        diff = bd.differential(m)
        if diff:
            failure = "the differential failed: %s" % bd.describe(diff)
            say("differential: " + bd.describe(diff))
            outcome = {"verdict": "the generic stays", "reason": failure, "differential": diff}
            continue
        say("differential: every code, every read and both final images identical")
        res = bd.judge(m, plan)
        for line in res["lines"]:
            say("measure: " + line)
        if res["verdict"] != "beats":
            failure = "the measures: " + "; ".join(res["lines"])
            outcome = dict(res, reason="the measures")
            say("candidate %d: the generic stays by the measures" % n)
            continue
        live = ["--live-part", args.live_part] if args.live_part else []
        ok, last = rehearse(part, n, args, REHEARSE_8D, ["--with-live"] + live)
        if not ok:
            failure = "the rehearsal in the twin: %s" % last
            outcome = dict(res, verdict="the generic stays", reason=failure)
            say("candidate %d: %s" % (n, failure))
            continue
        disks = {b["disk"]: {"generic": b["generic"], "part": b["part"]} for b in res["boots"]}
        prov = {"key": key, "slot": "disk", "identity": identity, "plan": os.path.relpath(path, REPO),
                "plan_sha256": plan_sha, "load_sha256": {k: plan["loads"][k]["sha256"] for k in ("twin", "hp")},
                "model": model, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "sha256": hashlib.sha256(part).hexdigest(), "size": len(part), "name": fields["name"],
                "threshold": {"boots": t["boots"], "sweeps": t["sweeps"], "reads": t["reads"]}, "candidate": n,
                "calls": max_calls - budget["left"],
                "null": {d["disk"]: d["null"] for d in m["disks"]}, "disks": disks,
                "generic": disks["twin"]["generic"], "part": disks["twin"]["part"],
                "lines": res["lines"], "verdict": "beats"}
        part_write(args.germline, key, prov, part)
        say("verdict: beats")
        say("grow: stored at %s" % os.path.relpath(part_dir(args.germline, key), REPO))
        return 0
    if not judged:
        # Item 19c: no candidate reached the door's refusal, the differential or the measures (none
        # came, the budget was spent, none assembled or wrapped, the bench gave no verdict). That is
        # no finding about any part: nothing is written at the key, which may be the HP's.
        say("no verdict: no candidate was judged; the last: %s" % failure)
        say("grow: nothing is recorded at the key")
        return 2
    prov = {"key": key, "slot": "disk", "identity": identity, "plan": os.path.relpath(path, REPO),
            "plan_sha256": plan_sha, "model": model, "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "calls": max_calls - budget["left"],
            "verdict": "the generic stays", "failure": failure, "detail": outcome}
    part_write(args.germline, key, prov)
    say("verdict: the generic stays")
    say("grow: the finding is recorded at %s" % os.path.relpath(part_dir(args.germline, key), REPO))
    return 1


# --------------------------------------------------------------- main ------

def main(argv):
    ap = argparse.ArgumentParser(description="The GermOS broker, Stage 8 rings 8a to 8d (stage8/PARTS.md, the molt).")
    ap.add_argument("--mock", action="store_true", help="canned answers, apps, installs and parts; call nothing")
    ap.add_argument("--part", choices=parts.FATES, default="good",
                    help="with --mock: the fixture '! molt i8042' is answered with (default good)")
    ap.add_argument("--part-file", default=None, help="with --mock: serve this part file instead of a fixture")
    ap.add_argument("--part-threshold", default=None, metavar="B,K,M", help="with --part-file: the frame's threshold")
    ap.add_argument("--grow", default=None, metavar="SLOT", help="run the pipeline for SLOT, then exit (ring 8b)")
    ap.add_argument("--collect", action="store_true", help="serve the germline; call no backend at all")
    ap.add_argument("--canned", action="append", default=[], metavar="PART", help="with --grow: a canned candidate (the gate's)")
    ap.add_argument("--backend-cmd", default=None, help="with --grow: this command in place of the word claude (the gate's stub)")
    ap.add_argument("--output-format", choices=("text", "json"), default="text",
                    help="with --grow: claude -p's output format (default text, ring 8b's); json reads the source from "
                         "the json's result and prints each call's tokens (ring 8c)")
    ap.add_argument("--max-calls", type=int, default=None, metavar="N",
                    help="with --grow disk: at most N backend calls for the whole grow, one a candidate "
                         "(W5; default disk.md's calls; at most disk.md's candidates)")
    ap.add_argument("--live-part", default=None, metavar="FILE",
                    help="with --grow disk: the live i8042 part the rehearsal runs beside (default rehearse8d.py's, "
                         "from history/)")
    ap.add_argument("--identity", default=None,
                    help="with --grow: this identity instead of the plan's (for the disk slot: a canned or stub "
                         "run takes the twin's alone, placeholder or not; a real run, disk.md's alone, once filled)")
    ap.add_argument("--plan", default=None, help="with --grow: the plan (default plans/parts/<slot>.md)")
    ap.add_argument("--stick", default=os.path.join(STAGE8_OUT, "stick.img"), help="with --grow: the stick the rehearsal boots")
    ap.add_argument("--workdir-grow", default=os.path.join(STAGE8_OUT, "grow"), help="with --grow: its scratch directory")
    ap.add_argument("--hold-s", type=float, default=None, metavar="S",
                    help="hold the answer to '? hold' for S seconds (plan amendment A1)")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT, help="TCP port on 127.0.0.1 (default 9999)")
    ap.add_argument("--record", default=None, help="append one JSON line per connection to this file")
    ap.add_argument("--timeout", type=float, default=None, help="seconds allowed for one claude -p call (default 120, 900 with --grow)")
    ap.add_argument("--germline", default=os.path.join(REPO, "germline"), help="the cache root (default germline/)")
    ap.add_argument("--image", default=DEFAULT_IMAGE,
                    help="the guest image the twin boots (default stage8/out/esp.img)")
    ap.add_argument("--workdir", default=DEFAULT_WORKDIR,
                    help="the twin's scratch directory (default stage8/out/molt/rehearsal/twin)")
    ap.add_argument("--rehearsal-port", type=int, default=twin.DEFAULT_PORT, help="the twin's listener port (default 9998)")
    ap.add_argument("--tries", type=int, default=2, help="candidates a request may cost (default 2)")
    ap.add_argument("--model", default=None, help="passed to claude -p --model (real mode only)")
    ap.add_argument("--plans", default=PLANS_DIR, help="the plans directory (default plans/)")
    args = ap.parse_args(argv)

    if args.grow:
        return run_grow(args.grow, args)
    timeout = args.timeout or 120.0
    if args.collect:
        def answerer(question):
            return b"the broker is only collecting today; nothing is asked"

        def generate(*_a, **_k):
            raise RuntimeError("--collect calls no backend")

        model = "collect"
        fate = None
        log("collect mode: the germline only; no calls of any kind")
    elif args.mock:
        answerer = mock_answer
        generate = mock_point
        model = "mock"
        fate = args.part
        mock_part(fate)
        log("mock mode: canned answers, apps and installs, and i8042-%s for '! molt i8042'; no calls of any kind" % fate)
    else:
        from claude_backend import ask, grow, model_name  # imported only here

        def answerer(question, _ask=ask, _timeout=timeout):
            return _ask(question.decode("ascii"), _timeout)

        def generate(body, failure, plan=None, _grow=grow, _timeout=timeout, _model=args.model):
            return _grow(body, failure, _timeout, _model, abi=ABI2, plan=plan)

        model = model_name(args.model)
        fate = None
        log("real mode: relaying to claude -p with a %.0f s limit per call; molt requests answered with --grow and --collect"
            % timeout)
    if args.hold_s is not None:
        answerer = held(answerer, args.hold_s)

    molt = Molt(generate, model, args.germline, args.image, args.workdir, args.rehearsal_port,
                args.tries, args.plans, fate, part_file=args.part_file, collect=args.collect,
                part_threshold=tuple(int(x) for x in args.part_threshold.split(",")) if args.part_threshold else None)
    log("germline at %s; plans in %s; the twin boots %s at 1920x1080 on IvyBridge with a 64 MB SATA disk and an e1000e "
        "(%s) on a second cage under %s; rehearsal on 127.0.0.1:%d, %d lines; %d tries"
        % (args.germline, args.plans, args.image, wire.MAC, args.workdir, args.rehearsal_port, LINES, molt.tries))
    return serve(args.port, answerer, molt, args.record, read_timeout=10.0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
