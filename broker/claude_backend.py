"""The broker's Claude backend - two small, swappable functions.

ask(question, timeout) runs `claude -p` on mlrig's Max subscription and
returns plain text fit for the wire (stage4/UMBILICAL.md: printable ASCII
and LF, at most 4096 bytes). grow(request, failure, timeout, model) - Stage
5 - asks for NASM source for a flat binary against stage5/GERMLINE.md's
entry contract and service table, assembles it on the host, feeds an
assembly error back for up to three rounds, and returns the blob or a
refusal. grow(..., abi=2) - Stage 6 ring 6a - asks instead for an ABI 2
app against stage6/GLASS.md's callback contract (four offsets first, the
four services, a panel of its own), names it after the request, reads any
`; choice <key> <label>` lines the source declares, and returns ("app",
blob, name, choices) or ("refusal", text). No API key is involved anywhere:
the CLI holds its own login. If the subscription policy ever unpauses,
this is the one file to swap.

Deliberately NOT frozen (Stage 4 plan decision 13, Stage 5 decision 15):
the automated gate never runs this file - the tests use the mock - and it
is exercised only by the owner at test 5, so its flags, its brief and its
normalisation must stay fixable there. Stage 4's lesson: --bare skips the
CLI's own login, so it stays off.

Ring 8c (stage8/plan-8c.md item 4): grow_part(..., output_format="json")
reads the source from the json's `result` and hands each call's `usage`
to on_round; text stays the default. `python3 broker/claude_backend.py
--json-shape` makes one real call, one word and no tools, and prints only
the json's top-level keys and its usage.
"""

import json
import os
import re
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GERMLINE_DOC = os.path.join(REPO, "stage5", "GERMLINE.md")
BLOB_MAX = 1048576
ASSEMBLY_ROUNDS = 3
NASM_TIMEOUT_S = 60     # grow_part's assembler call (A9, ring 8c), as the app path's
# Item 19f (the third review's point 6): every brief names every directive the host refuses
# (FILE_DIRECTIVES, [map and %line, below), so a source never spends a call or a round on one
# unwarned.
# Item 19i (the sixth review's point 1): and every name with which a source asks the host whether a
# file is there or where a path leads: %iffile, %ifnfile, %eliffile, %elifnfile, %isfile, %isnfile,
# %realpath, %ipathsearch; and %require, which reads a file as %include does.
REFUSED_RULE = (
    "The host refuses, unassembled, a source that uses any of `incbin`, `%include`, `%require`, "
    "`%use`, `%pathsearch`, `%ipathsearch`, `%depend`, `%iffile`, `%ifnfile`, `%eliffile`, "
    "`%elifnfile`, `%isfile`, `%isnfile`, `%realpath`, `%!`, `[map` or `%line`, even inside a macro "
    "or spelled inside a quoted string")

BRIEF = (
    "You are answering a single line typed at the prompt of GermOS, a tiny "
    "operating system that is being grown on this machine and has just "
    "learned to speak to you. Answer in plain ASCII text only: no markdown, "
    "no bullet points, no code fences. Be brief - a few sentences at most."
)

FOLD = {
    "—": "-", "–": "-", "−": "-", "‘": "'", "’": "'",
    "“": '"', "”": '"', "…": "...", " ": " ", "\t": "    ",
    "•": "*", "·": "*", "→": "->", "←": "<-",
}

WIRE_MAX = 4096


def normalise(text):
    """Fold common punctuation to ASCII, drop what will not fold, CRLF to LF,
    trim trailing whitespace, cap at the wire's maximum."""
    for k, v in FOLD.items():
        text = text.replace(k, v)
    text = unicodedata.normalize("NFKD", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(ch for ch in text if 0x20 <= ord(ch) <= 0x7E or ch == "\n")
    text = "\n".join(line.rstrip() for line in text.split("\n")).strip()
    if len(text) > WIRE_MAX:
        text = text[:WIRE_MAX - 3].rstrip() + "..."
    return text


def ask(question, timeout=120.0):
    """The question in, the answer out - always a string, never an exception:
    a failure is a sentence the machine can print."""
    cmd = [
        "claude", "-p",
        "--output-format", "text",
        "--tools", "",
        "--no-session-persistence",
        "--system-prompt", BRIEF,
        "--", question,
    ]
    with tempfile.TemporaryDirectory(prefix="germos-broker-") as cwd:
        try:
            proc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=timeout,
                                  env=dict(os.environ, TERM="dumb"))
        except subprocess.TimeoutExpired:
            return "broker: claude did not answer within %d s" % int(timeout)
        except OSError as exc:
            return "broker: could not run claude (%s)" % exc
    if proc.returncode != 0:
        tail = normalise(proc.stderr or proc.stdout).strip().splitlines()[-1:] or [""]
        return "broker: claude failed (%d) %s" % (proc.returncode, tail[0])
    answer = normalise(proc.stdout)
    return answer if answer else "broker: claude returned an empty answer"


# ------------------------------------------------------------- Stage 5 ----

def model_name(model=None):
    """The backend's name for the provenance record: the CLI version, and
    the --model if one was given. No call to Claude is made."""
    try:
        out = subprocess.run(["claude", "--version"], capture_output=True, text=True,
                             timeout=20, stdin=subprocess.DEVNULL).stdout.strip().split()
        version = out[0] if out else "unknown"
    except (OSError, subprocess.TimeoutExpired):
        version = "unknown"
    return "claude -p %s%s" % (version, (" --model " + model) if model else "")


def abi_sections():
    """The entry contract and the service table, verbatim from GERMLINE.md,
    so the brief and the frozen document can never disagree."""
    try:
        doc = open(GERMLINE_DOC).read()
    except OSError:
        return ""
    out = []
    for heading in ("## The entry contract", "## The service table"):
        i = doc.find(heading)
        if i < 0:
            continue
        j = doc.find("\n## ", i + 1)
        out.append(doc[i:j if j > 0 else None].strip())
    return "\n\n".join(out)


GROW_BRIEF = (
    "You are writing a program for GermOS, a tiny operating system being grown "
    "on this machine. The user typed one line at its prompt asking for something; "
    "you answer with the machine code, as NASM source for a FLAT BINARY that the "
    "OS will load and call. Rules, all of them hard:\n"
    "- Output ONLY NASM source, nothing else: no prose, no markdown, no code fences. "
    "The first line is `bits 64`, the second `default rel`. It is assembled with "
    "`nasm -f bin`. No `org`, no sections, no `global`, no `extern`. " + REFUSED_RULE + ": "
    "such a source is never assembled, and costs a round.\n"
    "- The first byte of the output is the entry point: the OS does `call` to it "
    "with RDI = the address of the service table described below, and expects a "
    "`ret`. Keep your data after the code. Every memory reference must be "
    "RIP-relative (default rel does this for labels) - no absolute addresses.\n"
    "- Use the service table for all output and input. Do not touch any port, "
    "memory or device except: port I/O you need for the request itself "
    "(the CMOS real-time clock at ports 0x70/0x71 is fine, for example). No "
    "serial port, no keyboard ports, no interrupts, no page tables.\n"
    "- Poll `poll_key` in your main loop and return (with `ret`, stack balanced) "
    "as soon as it returns 0x1B (Escape). Redraw only when something changed, or "
    "on a timer using `ticks_ms`; do not busy-loop the screen.\n"
    "- Stay under 64 KB of code and data. No SSE/AVX. Ring 0, interrupts enabled; "
    "the stack is 16 KB, use under 4 KB.\n"
    "- Preserve RBX, RBP, R12-R15 across your own service calls: the services "
    "preserve them, but clobber RAX, RCX, RDX, RSI, RDI, R8-R11.\n\n"
)


def extract_source(text):
    """The NASM source out of the model's reply: a fenced block if there is
    one, else the text from the first `bits 64` line."""
    m = re.search(r"```[a-zA-Z]*\n(.*?)```", text, re.S)
    src = m.group(1) if m else text
    i = src.find("bits 64")
    if i > 0:
        src = src[i:]
    return src.strip() + "\n"


# ------------------------------------------------------------- Stage 6 ----

GLASS_DOC = os.path.join(REPO, "stage6", "GLASS.md")
NAME_MAX = 32
CHOICE_LINE = re.compile(r"^\s*;\s*choice\s+(\S)\s+(.{1,12}?)\s*$", re.M)


def glass_sections():
    """The callback contract and what the screen does around an app,
    verbatim from GLASS.md, so the brief and the frozen document can never
    disagree."""
    try:
        doc = open(GLASS_DOC).read()
    except OSError:
        return ""
    out = []
    for heading in ("## An app is four callbacks", "## Running an app"):
        i = doc.find(heading)
        if i < 0:
            continue
        j = doc.find("\n## ", i + 1)
        out.append(doc[i:j if j > 0 else None].strip())
    # Ring 6c: the fifth callback's contract, from the section the owner
    # appended - a "###" heading, so it ends at the next heading of either
    # depth.
    heading = "### An app is five callbacks, when it says so"
    i = doc.find(heading)
    if i >= 0:
        ends = [k for k in (doc.find("\n### ", i + 1), doc.find("\n## ", i + 1)) if k > 0]
        out.append(doc[i:min(ends) if ends else None].strip())
    return "\n\n".join(out)


APP_BRIEF = (
    "You are writing an app for GermOS, a tiny operating system being grown "
    "on this machine. The user typed one line at its prompt asking for something; "
    "you answer with the machine code, as NASM source for a FLAT BINARY that the "
    "OS will load into a panel of its screen and drive through four callbacks. "
    "Rules, all of them hard:\n"
    "- Output ONLY NASM source, nothing else: no prose, no markdown, no code fences. "
    "The first line is `bits 64`, the second `default rel`. It is assembled with "
    "`nasm -f bin`. No `org`, no sections, no `global`, no `extern`. " + REFUSED_RULE + ": "
    "such a source is never assembled, and costs a round.\n"
    "- The first 16 bytes of the output are four u32 offsets from the start of the "
    "blob - init, step, key, exit - written as `dd init, step, key, exit` with those "
    "labels; the code follows. Every memory reference must be RIP-relative (default "
    "rel does this for labels) - no absolute addresses. Keep your data after the code; "
    "keep the service table pointer init receives in a data qword for the others.\n"
    "- Draw ONLY through the services, into your own panel: draw_text and fill with "
    "rows and columns relative to the panel, panel_size for its size, ticks_ms for "
    "time. Do not touch any port, memory or device except port I/O the request "
    "itself needs (the CMOS real-time clock at ports 0x70/0x71 is fine, for example). "
    "No serial port, no keyboard ports, no framebuffer, no interrupts, no page tables.\n"
    "- step is called about every 10 ms and must return within a few milliseconds - "
    "never spin, never wait inside it; redraw only when something changed. key is "
    "called with the key in RDI. Each callback returns with ret, stack balanced.\n"
    "- Stay under 64 KB of code and data. No SSE/AVX. Ring 0, interrupts enabled; "
    "use under 4 KB of stack.\n"
    "- Preserve RBX, RBP, R12-R15 across your own service calls: the services "
    "preserve them, but clobber RAX, RCX, RDX, RSI, RDI, R8-R11.\n"
    "- You may declare up to four keyboard choices the screen will show, one per "
    "comment line placed immediately after the `default rel` line: `; choice <key> "
    "<label>` with a one-character key and a "
    "label of at most 12 characters. Handle those keys in key.\n\n"
)


def app_name(request):
    name = "".join(ch for ch in request if 0x20 <= ord(ch) <= 0x7E).strip()[:NAME_MAX]
    return (name or "app").encode("ascii")


def app_choices(src):
    out = []
    for m in CHOICE_LINE.finditer(src):
        key, label = m.group(1), m.group(2).strip()
        if 0x20 <= ord(key) <= 0x7E and label and all(0x20 <= ord(c) <= 0x7E for c in label):
            out.append((ord(key), label.encode("ascii")))
        if len(out) == 4:
            break
    return out


PLAN_RULE = (
    "- Draw the starting state in init: a panel that is blank until the first "
    "key fails rehearsal before the tests run.\n\n"
)

POINT_RULE = (
    "- Ring 6c, optional: an app may take clicks. If it does, its header is 28 bytes, "
    "not 16: `dd init, step, key, exit` then `db 'POINTER2'` then `dd point`, and "
    "point(row, col, button) is called with RDI = the row and RSI = the column of the "
    "clicked cell relative to the panel and RDX = the button (1 left, 2 right, 3 "
    "middle), once per press. An app that does not need clicks keeps the 16-byte "
    "header and is clicked on harmlessly. The service table is unchanged: four "
    "services, 40 bytes.\n\n"
)


def plan_brief(plan, amendment=None):
    """Ring 6b: the plan's intent, choices and tests as the brief's last
    section (stage6/PLANS.md, 'The install')."""
    out = ["\n\nYou are building the app named `%s` from this plan.\n" % plan["name"],
           "Intent: %s\n" % plan["intent"]]
    if plan["choices"]:
        out.append("The choices row will show these keys; handle each in key: "
                   + ", ".join("%s (%s)" % (chr(k), l.decode("ascii")) for k, l in plan["choices"]) + ".\n")
    out.append("After it is built the twin will run these tests against it, in order, and "
               "the build must pass every one:\n")
    for verb, arg in plan["tests"]:
        if verb == "press":
            out.append("  press %s\n" % arg)
        elif verb == "wait":
            out.append("  wait %d\n" % arg)
        elif verb == "expect changed":
            out.append("  expect changed\n")
        else:
            out.append('  %s "%s"\n' % (verb, arg))
    out.append("`press <keys>` sends each character to key, 0.2 s apart; `expect \"<text>\"` "
               "means that text is somewhere on the app's panel, read cell by cell; `expect not` "
               "that it is nowhere; `expect changed` that the panel changed since the twin last "
               "looked. Draw only what the intent says. Draw the starting state in init: a panel "
               "that is blank until the first key fails rehearsal before the tests run.\n")
    if amendment:
        out.append("The person installing it adds: %s\n" % amendment)
    return "".join(out)


def grow(request, failure=None, timeout=120.0, model=None, abi=1, plan=None):
    """The request in, a blob out - or a refusal. Never an exception.
    abi=1 (Stage 5): a blob (bytes) or a refusal string. abi=2 (Stage 6):
    ("app", blob, name, choices) or ("refusal", text). With a plan (ring
    6b, a parsed plans/<name>.md, optionally with an amendment under
    plan["amendment"]): the plan brief, the plan's name and choices."""
    if abi == 2:
        brief = APP_BRIEF + (PLAN_RULE if plan else "") + POINT_RULE + glass_sections()
        if plan:
            brief += plan_brief(plan, plan.get("amendment"))
        result = _grow(request, failure, timeout, model, brief, True)
        if isinstance(result, tuple):
            blob, src = result
            try:
                offs = struct.unpack_from("<IIII", blob, 0) if len(blob) >= 16 else None
            except struct.error:
                offs = None
            if offs is None or any(o >= len(blob) for o in offs):
                return ("refusal", "broker: the assembled app does not begin with four offsets inside it")
            if plan:
                return ("app", blob, plan["name"].encode("ascii"), list(plan["choices"]))
            return ("app", blob, app_name(request), app_choices(src))
        return ("refusal", result)
    return _grow(request, failure, timeout, model, GROW_BRIEF + abi_sections(), False)


def _grow(request, failure, timeout, model, brief, want_source):
    """The claude -p rounds. Returns the blob (bytes), or (blob, source)
    when want_source, or a refusal string."""
    prompt = "The user asked: %s" % request
    if failure:
        prompt += ("\n\nA previous attempt at this was rejected by the rehearsal in the "
                   "twin: %s. Write it again, more carefully." % failure)
    last_error = "no source produced"
    # Item 19g (the fourth review's point 5c): the box is tried once, nasm -v, before any call.
    why = box_check()
    if why:
        return normalise("broker: could not run nasm (%s)" % why)
    for _ in range(ASSEMBLY_ROUNDS):
        cmd = ["claude", "-p", "--output-format", "text", "--tools", "",
               "--no-session-persistence", "--system-prompt", brief]
        if model:
            cmd += ["--model", model]
        cmd += ["--", prompt]
        with tempfile.TemporaryDirectory(prefix="germos-grow-") as cwd:
            try:
                proc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL,
                                      capture_output=True, text=True, timeout=timeout,
                                      env=dict(os.environ, TERM="dumb"))
            except subprocess.TimeoutExpired:
                return "broker: claude did not answer within %d s" % int(timeout)
            except OSError as exc:
                return "broker: could not run claude (%s)" % exc
            if proc.returncode != 0:
                tail = normalise(proc.stderr or proc.stdout).strip().splitlines()[-1:] or [""]
                return "broker: claude failed (%d) %s" % (proc.returncode, tail[0])
            src = extract_source(proc.stdout)
            # Item 19e: the same first filter and the same box as grow_part's. Item 19f (the third
            # review's point 6): a refusal is a round's error here, told to the model, and the next
            # round runs; only a box that cannot start ends the grow.
            said = file_directive(src)
            refused = None
            if said:
                refused = ("the source uses %s, which reads a file or the environment on the host: refused "
                           "before nasm" % " ".join(said.split()))
            else:
                try:
                    kind, got = assemble(src, os.path.join(cwd, "nasm"), 60)
                except (OSError, subprocess.TimeoutExpired) as exc:
                    return "broker: could not run nasm (%s)" % exc
                if kind == "cannot":
                    return normalise("broker: could not run nasm (%s)" % got)
                if kind == "refused":
                    refused = got
                elif kind == "ok":
                    data = got
                    if 1 <= len(data) <= BLOB_MAX:
                        return (data, src) if want_source else data
                    last_error = "the assembled binary is %d bytes, outside 1..%d" % (len(data), BLOB_MAX)
                else:
                    last_error = normalise(got).strip().splitlines()[:6]
                    last_error = "; ".join(l.split(": ", 1)[-1] for l in last_error) or "nasm failed"
        if refused:
            last_error = normalise(refused)
            prompt = ("The user asked: %s\n\nYour previous source was refused by the host: %s\n"
                      "Write the whole program again without it. Output only NASM source."
                      % (request, last_error))
            continue
        prompt = ("The user asked: %s\n\nYour previous source did not assemble. nasm said: %s\n"
                  "Write the whole program again, corrected. Output only NASM source."
                  % (request, last_error))
    return normalise("broker: could not grow it - " + str(last_error))


# ------------------------------------------------------------- Ring 8b ----

PARTS_DOC = os.path.join(REPO, "stage8", "PARTS.md")
CLAUDE_MD = os.path.join(REPO, "CLAUDE.md")
# The CLAUDE.md gotchas this slot's device has cost, read by name so the
# brief and the file can never disagree.
I8042_GOTCHAS = ("A 0xE0 scancode prefix swallows its successor",
                 "Two devices on one i8042: read the status byte before port 0x60",
                 "An i8042 self-test may re-enable both ports",
                 "Nothing survives a call into grown code but memory and the stack")


def refuse_api_keys():
    """No API key, anywhere, ever: the grow runs on the CLI's own login. Any
    variable that looks like one ends the process before anything is spawned."""
    bad = sorted(k for k in os.environ if "API_KEY" in k.upper() or k == "ANTHROPIC_AUTH_TOKEN")
    if bad:
        sys.stderr.write("broker: refusing to run: %s is set. The grow runs on the claude CLI's own login "
                         "and no API key is ever used.\n" % ", ".join(bad))
        sys.exit(3)


def part_sections():
    """PARTS.md's own sections on a part and on ABI 3, verbatim."""
    doc = open(PARTS_DOC, encoding="utf-8").read()
    out = []
    for heading in ("## A part", "## ABI 3's service table"):
        i = doc.find(heading)
        if i < 0:
            continue
        j = doc.find("\n## ", i + 1)
        out.append(doc[i:j if j > 0 else None].strip())
    return "\n\n".join(out)


def gotcha_bullets():
    """The named gotcha bullets of CLAUDE.md, whole."""
    doc = open(CLAUDE_MD, encoding="utf-8").read()
    out = []
    for name in I8042_GOTCHAS:
        m = re.search(r"^- \*\*%s.*?(?=^- \*\*|^## |\Z)" % re.escape(name), doc, re.S | re.M)
        if m:
            out.append(m.group(0).strip())
    return "\n".join(out)


PART_BRIEF = (
    "You are writing a part for GermOS, a tiny operating system grown on each "
    "machine rather than shipped to it: machine code that replaces one of its "
    "drivers, for this machine only. It will be judged by the rule in the plan "
    "below: event for event identical to the generic decoder on a fixed corpus, "
    "and fewer instructions per byte. Read the generic's rules and write the "
    "shortest correct path. Rules, all of them hard:\n"
    "- Output ONLY NASM source, nothing else: no prose, no markdown, no code fences. "
    "The first line is `bits 64`, the second `default rel`. It is assembled with "
    "`nasm -f bin`. No `org`, no sections, no `global`, no `extern`. " + REFUSED_RULE + ": "
    "such a source ends its candidate and is never assembled.\n"
    "- Output the part's BODY, flat. Its first 12 bytes are three u32 offsets from "
    "the start of the body: `dd init, byte_entry, health`, with those labels; the "
    "code and data follow. The host adds the 96-byte header and its hash; do not "
    "write one. Every offset the section below counts from the header, so the host "
    "adds 96 to each of yours.\n"
    "- Every memory reference is RIP-relative (`default rel` does this for labels). "
    "`[label + reg]` is never RIP-relative: `lea` the label first. No absolute "
    "address, ever. No `dq label`: a table of addresses in data is a table of offsets.\n"
    "- Keep all state inside the part; it must be valid as assembled, because in "
    "shadow `byte_entry` runs with no `init` before it. No SSE/AVX. Use under 4 KB of "
    "stack. Stay under 1,200 bytes in all with the header: the size is measured.\n"
    "- `byte_entry` never touches a port. `init` may use ports 0x60 and 0x64 and "
    "nothing else. Nothing but the service table reaches the serial port.\n\n"
)


def part_prompt(plan_text, key, failure):
    """The user turn of a part grow: the plan verbatim, the key, the gotchas."""
    prompt = ("The germline key of this part is: %s\nIt is grown for this machine only: the key "
              "carries the machine's CPUID signature and its PCI id, and the guest reads its own "
              "identity when it asks, so this part reaches no other machine.\n\n"
              "The plan, verbatim, which is what you are judged against:\n\n%s\n\n"
              "The device's gotchas, from CLAUDE.md, which each cost a bug:\n\n%s\n"
              % (key, plan_text, gotcha_bullets()))
    if failure:
        prompt += ("\nA previous attempt at this part was rejected: %s. Write it again, "
                   "more carefully.\n" % failure)
    return prompt


OUTPUT_FORMATS = ("text", "json")
USAGE_FIELDS = (("in", "input_tokens"), ("out", "output_tokens"),
                ("cache-read", "cache_read_input_tokens"), ("cache-write", "cache_creation_input_tokens"))


def read_json_reply(stdout):
    """(reply, usage, why) from `claude -p --output-format json`'s stdout:
    the `result` string, the `usage` dict (or None) and None, or
    (None, usage-or-None, why) when it is not a successful result. Ring
    8c item 4: the CLI prints one object; a list of messages is read from
    its last `result` entry."""
    try:
        data = json.loads(stdout)
    except ValueError:
        return None, None, "the backend's json did not parse"
    if isinstance(data, list):
        results = [d for d in data if isinstance(d, dict) and d.get("type") == "result"]
        data = results[-1] if results else None
    if not isinstance(data, dict):
        return None, None, "the backend's json holds no result object"
    usage = data.get("usage") if isinstance(data.get("usage"), dict) else None
    reply = data.get("result")
    if data.get("is_error") or not isinstance(reply, str):
        said = normalise(reply if isinstance(reply, str) else str(data.get("subtype", ""))).splitlines()[-1:] or [""]
        return None, usage, "the backend reported an error: %s" % said[0]
    return reply, usage, None


def usage_line(usage):
    """`tokens in <a> out <b> cache-read <c> cache-write <d>` from a usage
    dict; a field the CLI did not give prints as `?`."""
    if not isinstance(usage, dict):
        return "tokens unknown"
    return "tokens " + " ".join("%s %s" % (word, usage.get(field, "?")) for word, field in USAGE_FIELDS)


# Item 19c (ring 8d review, point 6): nasm runs the model's source on the host, as this account,
# so a directive that reads a file or the environment could carry what it reads into the stored
# part, or into the error fed back to the model. The first filter, on the source as the model
# wrote it, in both slots and in _grow: %include, %use, %pathsearch and %depend (any case and
# spacing), %! (an environment variable), and incbin. Comments and quoted strings are not read:
# a comment that names a directive refuses nothing.
#
# Item 19e (the review of e4485e4, point 1; the orchestrator's ruling): the filter alone is
# beaten by a backslash continuation, by an incbin hidden behind __?PASS?__, and by a %[...]
# that builds a %include, which nasm runs during -E itself. So every nasm call now runs inside
# broker/nasmbox.py (Landlock: at item 19e read under /usr and in its own folder, write only in
# that folder, no TCP, an empty environment, limits; narrowed at item 19f, below), and assemble() runs nasm twice: -E once, to a
# file in that folder; that text checked (expansion_refusal); then nasm -a on that same text,
# so what was checked is what is assembled, and no macro runs a second time.
#
# Item 19f (the third review, of 2964130; the orchestrator's ruling): the box executes only nasm
# and its loader and reads only what nasm needs, with every Landlock right of ABI 1 to 10 handled
# (nasmbox.py); code_of honours a backslash inside backquotes, and the -E text is searched a
# second time with its strings kept; [map is matched only as a directive at a line's start;
# nasm's messages go to a file in the box's folder (-Z), stdout and stderr to unnamed files, so
# the file limit caps them all; a failed -E whose messages name any file but source.asm is
# refused, not fed back; what is fed back is at most MESSAGES_FED bytes.
#
# Item 19g (the fourth review, of 63f247b; the orchestrator's ruling): nasm -a reads its file
# through line_from_file, which joins a line that ends in a backslash to the next, so -E text with
# such a line is refused (BACKSLASH_END: `inc\` then `bin "f"` would assemble an incbin the checks
# never saw). -E writes `%line K+M source.asm`; -a sets K, then adds M before the next line, so an
# ordinary line came out one too high: each such line is rewritten to `%line K-M+M source.asm`
# (fix_lines), any other %line shape is refused, and the rewritten text is written back, checked
# and assembled. The box itself has a seccomp filter (nasmbox.py), checked once with nasm -v
# (box_check) before the first model call of a grow.
#
# Item 19h (the fifth review's point 3; the orchestrator's ruling): nasm -a's line_from_file ends
# a line at a NUL, a CR and a ^Z (0x1a) as well as at LF; these checks end one at LF alone. So
# -E's text is refused if it holds any control byte but TAB and LF (CONTROL_BYTE), checked on the
# bytes as -E wrote them (read latin-1 with newline="", so no newline translation hides a CR),
# before fix_lines and before nasm -a. A source's CRLF line ends never reach -E's text (nasm reads
# them as LF), so a CR is refused wherever it stands. Tabs and bytes from 0x80 up stay allowed.
#
# Item 19i (the sixth review; the orchestrator's ruling): FILE_DIRECTIVES also names %require (it
# opens a file as %include does), %ipathsearch, the %if forms that ask whether a file is there
# (%iffile, %ifnfile, %eliffile, %elifnfile: NASM 3.02's pptok.c), the functions %isfile(),
# %isnfile() and %realpath(), in any case and spacing, as a directive or inside an expression. -E
# uses such a directive up, so one built out of this filter's sight leaves no trace for the second
# check: the box holds those (nasmbox.py denies faccessat and readlink, so every such answer is
# the same for a file that is there and one that is not). The one exception (the seventh review's
# points 1 and 4; item 20b): a %include or %require whose path walks through a folder outside the
# box's folder and back into it (/proc/self/cwd) tells whether that folder exists, and one source
# can test as many exactly guessed folder names as fit in the box's 60 s of CPU. It gives
# existence alone: no file names, contents, sizes or listings. The model reads it in nasm's
# messages in its next call (at most MESSAGES_FED bytes), and so does whoever reads the grow's or
# the witness's log or a provenance's failure text once pushed; nasmbox.py's "Walking a path"
# says what item 20b's walk20b.py showed. Not closed. nasm -a reads a line starting with `#`
# as a %line (preproc.c's line_directive; `#500 x` too, with no blank), and -E writes one only when
# a macro puts `#` first on a line: such text is refused (HASH_LINE). LINE_SHAPE's numbers have at
# most 10 digits (-E writes 32-bit line numbers), and any ValueError in assemble() is a refusal.
#
# Item 20b (the seventh review's point 3; the orchestrator's ruling B1): NASM 3.02's tokenizer
# reads `%{name}` as `%name` (preproc.c:1555-1560 skips the brace, 1927 puts the % back), so
# `%{include}` includes a file, and `%{!VAR}` reads the environment. Tried with both nasms on
# every name here (stage8/out/probe8d/item20b/braces20b.out): `%{name}` in any case is read as
# the directive, and so is `%{!VAR` unclosed; a blank inside the braces (`%{ include}`,
# `%{include }`, a tab) or between % and { is not. The filter takes an optional `{` after the %,
# with blanks on either side of it, so it refuses every spelling nasm reads and a few it does not.
FILE_DIRECTIVES = re.compile(r"%\s*(?:\{\s*)?(include|require|use|i?pathsearch|depend|realpath|(?:el)?ifn?file|isn?file)\b"
                             r"|%\s*(?:\{\s*)?!|\b(incbin)\b", re.I)
MAP_DIRECTIVE = re.compile(r"^\s*\[\s*map\b", re.I | re.M)
LINE_DIRECTIVE = re.compile(r"^\s*%line\s+\S+\s+(.*?)\s*$", re.I | re.M)
BACKSLASH_END = re.compile(r"\\\r?$", re.M)
HASH_LINE = re.compile(r"^#", re.M)
ANY_LINE = re.compile(r"^\s*%line\b", re.I)
LINE_SHAPE = re.compile(r"%line (\d{1,10})\+(\d{1,10}) source\.asm")
CONTROL_BYTE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
NASMBOX = os.path.join(REPO, "broker", "nasmbox.py")
NASMBOX_REQUIRE_ABI = None      # None: nasmbox.py's own (10). The probe sets an unsupported one to show the refusal.
EXPANDED_MAX = 1048576          # nasm -E's output, at most 1 MB (the review's point 5)
MESSAGES_FED = 4096             # nasm's messages fed back to the model, at most (item 19f, point 3)
BOX_OUT_READ = 4096             # the box's own stdout and stderr, read at most
SOURCE_NAME = "source.asm"      # the names inside the box's folder (nasmbox.py's BOX_FILES)
EXPANDED_NAME = "source.i"
BLOB_NAME = "source.bin"
MESSAGES_NAME = "source.err"
QUOTED_FILE = re.compile(r"\bfile\s+`([^'\n]*)'", re.I)


def code_of(src):
    """src with its comments and the insides of its quoted strings removed. Inside backquotes a
    backslash takes the next character with it (NASM's escapes: \\` does not end the string)."""
    out = []
    for line in src.split("\n"):
        kept, quote, escaped = [], None, False
        for ch in line:
            if quote:
                if escaped:
                    escaped = False
                elif quote == "`" and ch == "\\":
                    escaped = True
                elif ch == quote:
                    quote = None
                    kept.append(ch)
                continue
            if ch in "'\"`":
                quote = ch
                kept.append(ch)
            elif ch == ";":
                break
            else:
                kept.append(ch)
        out.append("".join(kept))
    return "\n".join(out)


def file_directive(src):
    """The first directive FILE_DIRECTIVES finds in src's code, as written, or None."""
    m = FILE_DIRECTIVES.search(code_of(src))
    return m.group(0) if m else None


def expansion_refusal(text):
    """Why nasm -E's text must not be assembled, or None: a directive FILE_DIRECTIVES names, or
    incbin, or a [map (which writes a file), in its code; or a %line naming any file but the
    source's own, which means another file's text was read into it.

    Item 19f: searched twice, once in its code (comments and the insides of strings left out),
    then in the whole text with its strings kept, so a string the first reading ends in the wrong
    place hides nothing. A string that only spells a directive is refused by the second."""
    for text_read, kept in ((code_of(text), ""), (text, " (found with its strings kept)")):
        m = FILE_DIRECTIVES.search(text_read)
        if m:
            return ("the source's expansion uses %s, which reads a file or the environment on the host: refused "
                    "before nasm assembled it%s" % (" ".join(m.group(0).split()), kept))
        if MAP_DIRECTIVE.search(text_read):
            return ("the source's expansion uses [map, which writes a file on the host: refused before nasm "
                    "assembled it%s" % kept)
    for m in LINE_DIRECTIVE.finditer(text):
        if m.group(1).strip('"\'') != SOURCE_NAME:
            return ("the source's expansion has a %line naming another file (a file read in, or a %line the "
                    "source wrote): refused before nasm assembled it")
    if HASH_LINE.search(text):
        return ("the source's expansion has a line starting with #, which nasm -a reads as a %line: refused before "
                "nasm assembled it")
    if BACKSLASH_END.search(text):
        return ("the source's expansion has a line ending in a backslash, which nasm -a would join to the next "
                "line: refused before nasm assembled it")
    return None


def control_refusal(text):
    """Why nasm -E's text, as -E wrote it (latin-1, no newline translation), must not be
    assembled, or None: a control byte but TAB and LF (CONTROL_BYTE). nasm -a ends a line at a
    NUL, a CR or a ^Z where these checks see none (item 19h, the fifth review's point 3)."""
    m = CONTROL_BYTE.search(text)
    if m:
        return ("the source's expansion has a control byte (0x%02x), which nasm -a and the host's checks may read "
                "differently: refused before nasm assembled it" % ord(m.group(0)))
    return None


def fix_lines(text):
    """(text, None) with each `%line K+M source.asm` rewritten to `%line K-M+M source.asm`, so
    nasm -a numbers lines as plain nasm does (item 19g, the fourth review's point 4); or (None,
    why) for any other %line shape."""
    out = []
    for line in text.split("\n"):
        if ANY_LINE.match(line):
            m = LINE_SHAPE.fullmatch(line)
            if not m or int(m.group(1)) < int(m.group(2)):
                named = LINE_DIRECTIVE.match(line)
                if named and named.group(1).strip('"\'') != SOURCE_NAME:
                    return None, ("the source's expansion has a %line naming another file (a file read in, or a "
                                  "%line the source wrote): refused before nasm assembled it")
                return None, ("the source's expansion has a %%line of a shape nasm -E does not write (%r; want "
                              "'%%line K+M source.asm'): refused before nasm assembled it" % line[:80])
            k, step = int(m.group(1)), int(m.group(2))
            line = "%%line %d+%d %s" % (k - step, step, SOURCE_NAME)
        out.append(line)
    return "\n".join(out), None


class Boxed:
    """What one boxed nasm run left: its exit code, the first BOX_OUT_READ bytes of its stdout
    and stderr together (the box's own refusal, if any), and nasm's messages (-Z) whole, which
    the box's file limit holds to 1 MiB and one byte."""

    def __init__(self, returncode, out, messages):
        self.returncode, self.out, self.messages = returncode, out, messages


def boxed_nasm(folder, args, timeout):
    """nasm with args and -Z source.err, inside broker/nasmbox.py, in folder, with an empty
    environment; stdout and stderr go to one unnamed file, so the box's file limit caps them too.
    The nasm is the one PATH finds, as before (the ring 8c gates put the private NASM 3.02 first)."""
    exe = shutil.which("nasm")
    if not exe:
        raise OSError("no nasm on PATH")
    cmd = [sys.executable, "-I", NASMBOX, "--dir", folder, "--exe", os.path.realpath(exe)]
    if NASMBOX_REQUIRE_ABI is not None:
        cmd += ["--require-abi", str(NASMBOX_REQUIRE_ABI)]
    messages = os.path.join(folder, MESSAGES_NAME)
    if os.path.lexists(messages):
        os.unlink(messages)
    with tempfile.TemporaryFile() as sink:
        p = subprocess.run(cmd + ["--"] + list(args) + ["-Z", MESSAGES_NAME], cwd=folder, env={},
                           stdin=subprocess.DEVNULL, stdout=sink, stderr=sink, timeout=timeout)
        sink.seek(0)
        out = sink.read(BOX_OUT_READ).decode("utf-8", "replace")
    said = ""
    if os.path.isfile(messages) and not os.path.islink(messages):
        with open(messages, "rb") as fh:
            said = fh.read(EXPANDED_MAX + 1).decode("utf-8", "replace")
    return Boxed(p.returncode, out, said)


def box_failed(p, what):
    """('cannot', why) when the box refused to start nasm, ('refused', why) when a limit stopped
    nasm, or None."""
    if p.returncode == 3 and p.out.startswith("nasmbox: "):
        return "cannot", p.out.strip().splitlines()[0]
    if p.returncode == -signal.SIGXFSZ:
        return "refused", "%s wrote past the box's 1 MB file limit: refused" % what
    if p.returncode < 0:
        return "refused", "%s was stopped by signal %d (the box's limits): refused" % (what, -p.returncode)
    return None


def box_check(timeout=NASM_TIMEOUT_S):
    """None when nasm -v runs in the box, in a new empty folder; otherwise why not, in a few
    words. Item 19g (the fourth review's point 5c): run once before the first model call of a
    grow, so a box that cannot start spends no call."""
    with tempfile.TemporaryDirectory(prefix="germos-box-") as top:
        folder = os.path.join(top, "nasm")
        os.mkdir(folder, 0o700)
        try:
            p = boxed_nasm(folder, ["-v"], timeout)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return "nasm -v could not run (%s)" % exc
        bad = box_failed(p, "nasm -v")
        if bad:
            return bad[1]
        if p.returncode != 0 or "NASM version" not in p.out:
            return "nasm -v in the box exited %d: %s" % (p.returncode, normalise(p.out).strip()[:200])
    return None


def messages_refusal(messages, own, what):
    """Why nasm's messages must not go back to the model, or None: a line whose location is not
    one of own (nasm puts the file a message is about before its first ': '), or that names any
    other file as `file `X''. Such text may quote a file read in."""
    for line in messages.splitlines():
        if not line.strip():
            continue
        name = re.sub(r"(:\d+)+$", "", line.split(": ", 1)[0])
        others = [q for q in QUOTED_FILE.findall(line) if q not in own]
        if name not in own or others:
            return ("%s's messages name a file other than %s (a file read in, or one the source named): refused, "
                    "and not fed back" % (what, " or ".join(own)))
    return None


def fed(messages):
    """nasm's messages as fed back: at most MESSAGES_FED bytes, cut at a line where it can be."""
    data = messages.encode("utf-8", "replace")
    if len(data) <= MESSAGES_FED:
        return messages
    cut = data[:MESSAGES_FED].decode("utf-8", "ignore")
    cut = cut[:cut.rfind("\n") + 1] or cut
    return cut + "(nasm's messages cut at %d bytes of %d)\n" % (len(cut.encode("utf-8")), len(data))


def assemble(src, folder, timeout=NASM_TIMEOUT_S):
    """src assembled with nasm -f bin in the box, in folder (made here, empty). One of:
    ('ok', blob bytes); ('error', nasm's messages, at most MESSAGES_FED bytes) - the source does
    not assemble, a round's error as before; ('refused', why) - the expansion, nasm's messages
    or a limit refuses it, the candidate ends; ('cannot', why) - the box refused to start
    (Landlock missing, its ABI too low), the candidate ends. A timeout raises
    subprocess.TimeoutExpired, a missing nasm OSError. Item 19i (the sixth review's point 6): a
    ValueError is ('refused', why), never a traceback."""
    try:
        return _assemble(src, folder, timeout)
    except ValueError as exc:
        return ("refused", "the host's checks could not read the source's expansion (%s): refused before nasm "
                           "assembled it" % type(exc).__name__)


def _assemble(src, folder, timeout):
    """assemble()'s body."""
    os.mkdir(folder, 0o700)
    with open(os.path.join(folder, SOURCE_NAME), "w", encoding="utf-8") as fh:
        fh.write(src)
    e = boxed_nasm(folder, ["-E", SOURCE_NAME, "-o", EXPANDED_NAME], timeout)
    bad = box_failed(e, "nasm -E")
    if bad:
        return bad
    expanded = os.path.join(folder, EXPANDED_NAME)
    size = os.path.getsize(expanded) if os.path.isfile(expanded) else 0
    if size > EXPANDED_MAX:
        return "refused", "nasm -E's output is %d bytes, above the 1 MB cap: refused" % size
    if e.returncode != 0:
        why = messages_refusal(e.messages, (SOURCE_NAME,), "nasm -E")
        if why:
            return "refused", why
        return "error", fed(e.messages) if e.messages.strip() else "nasm -E failed (exit %d), no message" % e.returncode
    # Item 19h (the fifth review's point 4): latin-1 and newline="" both ways, so the text is the
    # bytes -E wrote, one character each, with no newline translation; every byte is written back
    # unchanged but the rewritten %line lines. Item 19g read it with universal newlines, which
    # would have turned a CR or a CRLF into LF.
    with open(expanded, encoding="latin-1", newline="") as fh:
        raw = fh.read()
    why = control_refusal(raw)
    if why:
        return "refused", why
    text, why = fix_lines(raw)
    if why:
        return "refused", why
    with open(expanded, "w", encoding="latin-1", newline="") as fh:
        fh.write(text)
    why = expansion_refusal(text)
    if why:
        return "refused", why
    n = boxed_nasm(folder, ["-a", "-f", "bin", EXPANDED_NAME, "-o", BLOB_NAME], timeout)
    bad = box_failed(n, "nasm")
    if bad:
        return bad
    blob = os.path.join(folder, BLOB_NAME)
    if n.returncode != 0 or not os.path.isfile(blob):
        why = messages_refusal(n.messages, (SOURCE_NAME, EXPANDED_NAME), "nasm")
        if why:
            return "refused", why
        return "error", fed(n.messages) if n.messages.strip() else "nasm failed (exit %d), no message" % n.returncode
    with open(blob, "rb") as fh:
        return "ok", fh.read()


def grow_part(plan_text, key, failure=None, timeout=900.0, model=None, backend_cmd=None,
              output_format="text", on_round=None, brief=None, prompt_of=None, rounds=ASSEMBLY_ROUNDS):
    """One candidate: the plan in, a flat body out. Returns (body, source) or
    a refusal string. Never an exception. backend_cmd replaces the word
    `claude` (the gate's stub); everything after it is the same argv.

    Ring 8d (plan item 19): brief and prompt_of, when given, replace the
    i8042 brief and part_prompt (the disk slot's, from broker/molt.py), and
    rounds caps the assembly rounds, each one call (W5: --max-calls gives a
    disk candidate one). Left out, they are ring 8b's, unchanged.

    Item 19c: a source that uses a directive FILE_DIRECTIVES names ends the
    candidate with a refusal string before nasm runs, in both slots (the
    call is still told to on_round, so it counts against a disk budget).
    Item 19e: nasm runs only inside broker/nasmbox.py's Landlock box, -E
    once and then -a on that text (assemble); an expansion with incbin, a
    [map, a %line naming another file or any FILE_DIRECTIVES, an expansion
    above 1 MB, a limit, or a box that cannot start ends the candidate the
    same way. Item 19f: so do nasm's messages naming another file; an
    assembler error is fed back at most MESSAGES_FED bytes. Item 19g: so
    do an -E line ending in a backslash and a %line of another shape than
    -E's own; -E's %lines are rewritten so nasm -a numbers lines as plain
    nasm does. Item 19i: FILE_DIRECTIVES also names every way a source
    asks whether a file is there or where a path leads (%iffile, %isfile(),
    %realpath() and the rest) and %require; an -E line starting with #
    and any ValueError end the candidate the same way.

    output_format "text" (the default, ring 8b's) reads the source from
    stdout. "json" (ring 8c) reads it from the json's `result` and the
    call's `usage` with it. on_round, if given, is called once after every
    call that ran, assembled or not, with {"round", "usage", "seconds",
    "outcome"}: that is how the usage reaches the caller, round by round
    and apart from the candidate's verdict (usage is None in text form)."""
    refuse_api_keys()
    if output_format not in OUTPUT_FORMATS:
        return "unknown output format %r: want text or json" % (output_format,)
    brief = brief if brief is not None else PART_BRIEF + part_sections()
    prompt_of = prompt_of or part_prompt
    base = shlex.split(backend_cmd) if backend_cmd else ["claude"]
    prompt = prompt_of(plan_text, key, failure)
    last_error = "no source produced"

    def tell(r, usage, seconds, outcome):
        if on_round:
            on_round({"round": r, "usage": usage, "seconds": seconds, "outcome": outcome})

    for r in range(1, rounds + 1):
        cmd = base + ["-p", "--output-format", output_format, "--tools", "",
                      "--no-session-persistence", "--system-prompt", brief]
        if model:
            cmd += ["--model", model]
        cmd += ["--", prompt]
        with tempfile.TemporaryDirectory(prefix="germos-part-") as cwd:
            started = time.monotonic()
            try:
                proc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                      timeout=timeout, env=dict(os.environ, TERM="dumb"))
            except subprocess.TimeoutExpired:
                tell(r, None, time.monotonic() - started, "no answer within %d s" % int(timeout))
                return "claude did not answer within %d s" % int(timeout)
            except OSError as exc:
                return "could not run the backend (%s)" % exc
            took = time.monotonic() - started
            usage = why = None
            reply = proc.stdout
            if output_format == "json":
                reply, usage, why = read_json_reply(proc.stdout)
            if proc.returncode != 0:
                tail = normalise(proc.stderr or proc.stdout).strip().splitlines()[-1:] or [""]
                if why and (proc.stdout or "").lstrip()[:1] in ("{", "["):
                    tail = [why]
                tell(r, usage, took, "the backend failed (%d)" % proc.returncode)
                return "the backend failed (%d) %s" % (proc.returncode, tail[0])
            if why:
                tell(r, usage, took, why)
                return why
            src = extract_source(reply)
            said = file_directive(src)
            if said:
                why = ("the source uses %s, which reads a file or the environment on the host: refused before nasm"
                       % " ".join(said.split()))
                tell(r, usage, took, why)
                return why
            try:
                # A9 (ring 8c): a missing or hung assembler is a refusal string, never an exception.
                # Item 19e: nasm runs in the box, -E once, that text checked, then nasm -a on it.
                kind, got = assemble(src, os.path.join(cwd, "nasm"))
            except subprocess.TimeoutExpired:
                tell(r, usage, took, "nasm did not finish within %d s" % NASM_TIMEOUT_S)
                return "could not run nasm: it did not finish within %d s" % NASM_TIMEOUT_S
            except OSError as exc:
                tell(r, usage, took, "could not run nasm")
                return "could not run nasm (%s)" % exc
            if kind == "ok":
                tell(r, usage, took, "assembled")
                return got, src
            if kind == "refused":
                tell(r, usage, took, got)
                return got
            if kind == "cannot":
                tell(r, usage, took, "could not run nasm")
                return "could not run nasm (%s)" % got
            last_error = got.strip()
            tell(r, usage, took, "did not assemble")
            prompt = prompt_of(plan_text, key, failure) + ("\nThe assembler rejected the last source:\n%s\n" % last_error)
    return "the source did not assemble in %d rounds: %s" % (rounds, last_error)


# ------------------------------------------------------------- Ring 8c ----

SHAPE_MODEL = "claude-opus-5-5"   # the regrow's model, so the shape is the one the witness reads
SHAPE_BRIEF = "Answer with exactly one word and nothing else."
SHAPE_PROMPT = "Reply with the single word: ready"


def json_shape(model=SHAPE_MODEL, timeout=120.0):
    """Ring 8c item 4: ONE real `claude -p --output-format json` call, one
    word, no tools, and print only the json's top-level keys and its usage -
    never the reply, the session or anything from the environment. It
    proves the login reaches a `claude -p` started from inside the session,
    and shows the shape the witness's stub must print. Exit 0 when the
    result and the usage are there; 1 otherwise, with the CLI's last line."""
    refuse_api_keys()
    cmd = ["claude", "-p", "--output-format", "json", "--tools", "", "--no-session-persistence",
           "--system-prompt", SHAPE_BRIEF, "--model", model, "--", SHAPE_PROMPT]
    with tempfile.TemporaryDirectory(prefix="germos-shape-") as cwd:
        started = time.monotonic()
        try:
            proc = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  timeout=timeout, env=dict(os.environ, TERM="dumb"))
        except subprocess.TimeoutExpired:
            print("json-shape: claude did not answer within %d s" % int(timeout))
            return 1
        except OSError as exc:
            print("json-shape: could not run claude (%s)" % exc)
            return 1
    took = time.monotonic() - started
    print("json-shape: one call, --model %s, exit %d, %.1f s" % (model, proc.returncode, took))
    try:
        data = json.loads(proc.stdout)
    except ValueError:
        tail = normalise(proc.stderr or proc.stdout).strip().splitlines()[-1:] or [""]
        print("json-shape: stdout is not json; the CLI's last line: %s" % tail[0])
        return 1
    if isinstance(data, list):
        print("json-shape: a list of %d objects; their types %s"
              % (len(data), ", ".join(str(d.get("type")) if isinstance(d, dict) else type(d).__name__ for d in data)))
    obj = data if isinstance(data, dict) else next(
        (d for d in reversed(data) if isinstance(d, dict) and d.get("type") == "result"), None) \
        if isinstance(data, list) else None
    if obj is None:
        print("json-shape: no result object")
        return 1
    print("json-shape: keys %s" % ", ".join(obj))
    usage = obj.get("usage")
    print("json-shape: usage %s" % json.dumps(usage, sort_keys=True))
    print("json-shape: %s" % usage_line(usage))
    reply, _, why = read_json_reply(json.dumps(obj))
    if why or proc.returncode != 0:
        print("json-shape: not a successful result: %s" % (why or "exit %d" % proc.returncode))
        return 1
    if not isinstance(usage, dict):          # A9 (ring 8c): exit 0 only with the usage there too
        print("json-shape: the result has no usage object")
        return 1
    print("json-shape: the result is a string of %d characters (not printed)" % len(reply))
    return 0


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="GermOS's Claude backend. Imported by the brokers; run directly only "
                                 "for ring 8c item 4's one real call.")
    ap.add_argument("--json-shape", action="store_true", required=True,
                    help="make ONE real claude -p call, one word, no tools, and print only the json's keys and usage")
    ap.add_argument("--model", default=SHAPE_MODEL, help="the model for that call (default %s)" % SHAPE_MODEL)
    sys.exit(json_shape(ap.parse_args().model))
