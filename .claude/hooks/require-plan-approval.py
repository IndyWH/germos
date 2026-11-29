#!/usr/bin/env python3
"""PreToolUse hook: the plan-approval gate.

The build loop's rule: plan.md is committed and approved BEFORE any implementation
code is written (by the owner until 29 November 2026; since then by the
orchestrator after the reviewer, ORCHESTRATION.md). In full-auto permission mode, Claude Code
approves its own exit from plan mode, so the rule was a request, not a
guarantee. This hook makes it mechanical, in the project's own style.

Exiting plan mode is allowed only when an approval is on disk: a file named
PLAN_APPROVED at the repo root, created outside this session (by the owner
until 29 November 2026; since then by the orchestrator, after the reviewer).
This hook only fires in an interactive session; in headless runs the gate is
the orchestrator's order of runs (ORCHESTRATION.md):

    echo approved > PLAN_APPROVED

The hook consumes the marker as it lets the exit through - one approval opens
the gate exactly once. The implementer cannot forge it: protect-tests.py denies
every Write, Edit, or Bash mention of PLAN_APPROVED, so the only hand that can
create the file is one outside this session. That is the point.

Contract: exit 0 to allow, exit 2 to deny with the reason on stderr.
"""

import json
import os
import sys

REPO = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MARKER = os.path.join(os.path.abspath(REPO), "PLAN_APPROVED")


def main():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)  # never break the session on a malformed payload

    if event.get("tool_name", "") != "ExitPlanMode":
        sys.exit(0)

    if os.path.isfile(MARKER):
        try:
            os.remove(MARKER)  # one approval, one exit
        except OSError:
            pass
        sys.exit(0)

    sys.stderr.write(
        "BLOCKED by .claude/hooks/require-plan-approval.py - the plan gate.\n"
        "\n"
        "The plan is not yet approved. The build loop: commit plan.md, then\n"
        "STOP. The orchestrator (Kiln's operator session, ORCHESTRATION.md)\n"
        "has the reviewer read the plan and, on a clean verdict, places the\n"
        "marker from its own session, outside this one.\n"
        "\n"
        "Do not create PLAN_APPROVED yourself - the other hook denies it, and\n"
        "working around either hook is working around the owner. Say the plan\n"
        "is ready and stop.\n"
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
