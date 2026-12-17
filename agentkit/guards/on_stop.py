"""agentkit turn-end hook: run the tests once when the agent finishes; if they fail, send it back.

Usage: on_stop.py claude|codex|cursor  (each tool expects a slightly different reply)
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from hookutil import log, read_payload, repo_root, venv_tool

MAX_SEND_BACKS = 2


def reply(data: dict) -> None:
    print(json.dumps(data))
    sys.exit(0)


def send_backs(payload: dict) -> Path:
    session = payload.get("session_id") or payload.get("conversation_id") or "default"
    safe = "".join(c for c in str(session) if c.isalnum() or c in "-_")[:80]
    return Path(tempfile.gettempdir()) / f"agentkit-stop-{safe}"


def main() -> None:
    tool = sys.argv[1] if len(sys.argv) > 1 else "claude"
    payload = read_payload()
    log(f"on_stop ({tool}) payload keys: {sorted(payload)}")
    if "cursor_version" in payload and tool != "cursor":
        reply({})  # Cursor also loads Claude Code's hooks; its own stop hook does the work
    counter = send_backs(payload)
    count = int(counter.read_text()) if counter.exists() else 0
    if count >= MAX_SEND_BACKS:
        counter.unlink(missing_ok=True)
        reply({})

    root = repo_root()
    changed = subprocess.run(
        ["git", "status", "--porcelain", "--", "*.py"], capture_output=True, text=True, cwd=root
    ).stdout
    if not changed.strip():
        reply({})

    python = venv_tool(root, "python") or sys.executable
    result = subprocess.run(
        [python, "-m", "pytest", "-q", "-x", "--no-header"],
        capture_output=True,
        text=True,
        cwd=root,
    )
    log(f"on_stop ({tool}): pytest exit {result.returncode}, send-backs so far {count}")
    if result.returncode in (0, 5):
        counter.unlink(missing_ok=True)
        reply({})

    counter.write_text(str(count + 1))
    tail = "\n".join(result.stdout.strip().splitlines()[-15:])
    message = f"The tests fail. Fix them before you finish:\n{tail}"
    if tool == "cursor":
        reply({"followup_message": message})
    reply({"decision": "block", "reason": message})


if __name__ == "__main__":
    main()
