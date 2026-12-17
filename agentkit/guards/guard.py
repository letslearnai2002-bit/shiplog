"""agentkit guard: one script that Claude Code, Codex and Cursor all call before acting.

It reads the hook's JSON from stdin, and exits 2 with a reason on stderr to block the action.
All three tools treat exit code 2 as "block, and tell the agent why".
"""

import json
import re
import sys
from fnmatch import fnmatch
from pathlib import PurePath

# Shell commands the agent may never run: (pattern, reason shown to the agent).
SHELL_RULES = [
    (
        r"\brm\s+(-\w+\s+)*-\w*[rR]\w*\s+(/|~|\$HOME|\.\.?)/?(\s|$)",
        "deleting the whole disk, home folder or project is not allowed",
    ),
    (r"\bgit\s+push\b.*\s(--force|-f)(\s|$)", "force-pushing rewrites shared history"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard throws away uncommitted work; ask the user"),
    (
        r"\b(cat|less|more|head|tail|grep|rg|awk|sed|base64|xxd|od|strings|cp|scp|source"
        r"|curl|wget|nc|python\d*|node|ruby|perl)\b[^|;&]*\.env\b(?!\.example)",
        "reading .env files exposes secrets",
    ),
    (r"@\S*\.env\b(?!\.example)", "uploading a .env file sends your secrets away"),
    (r"^\s*(env|printenv)\s*$", "printing all environment variables exposes secrets"),
]

# Files the agent may not read or edit.
SECRET_FILES = [".env", ".env.*", "*.pem", "*.key", "id_rsa", "id_ed25519"]
ALLOWED_FILES = [".env.example"]

# Files the agent may not edit without asking you first (add your own, e.g. "shiplog/db.py").
PROTECTED_EDITS: list[str] = []

# Text that looks like a real secret, blocked from being written into any file.
SECRET_PATTERNS = [
    (r"sk-ant-[A-Za-z0-9_-]{20,}", "an Anthropic API key"),
    (r"sk-(proj-)?[A-Za-z0-9_-]{20,}", "an OpenAI API key"),
    (r"AKIA[0-9A-Z]{16}", "an AWS access key"),
    (r"gh[pousr]_[A-Za-z0-9]{36}", "a GitHub token"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "a private key"),
]

READ_TOOLS = {"Read", "read_file", "beforeReadFile"}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "apply_patch", "edit_file", "write"}


def _matches(path: str, patterns: list[str]) -> bool:
    name = PurePath(path).name
    return any(fnmatch(name, p) or fnmatch(path, p) for p in patterns)


def _patch_paths(patch: str) -> list[str]:
    return re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", patch, re.MULTILINE)


def parse(payload: dict) -> dict:
    """Normalise the three tools' hook payloads into tool, command, paths and content."""
    tool = payload.get("tool_name") or payload.get("hook_event_name") or ""
    tool_input = payload.get("tool_input") or {}
    command = tool_input.get("command") or payload.get("command") or ""
    paths = [p for p in (tool_input.get("file_path"), payload.get("file_path")) if p]
    content = "\n".join(
        str(tool_input.get(k, ""))
        for k in ("content", "new_string", "contents")
        if tool_input.get(k)
    )
    if tool == "apply_patch" or command.startswith("*** Begin Patch"):
        tool, paths, content, command = "apply_patch", _patch_paths(command), command, ""
    if payload.get("hook_event_name") == "beforeReadFile":
        tool = "beforeReadFile"
    return {"tool": tool, "command": command, "paths": paths, "content": content}


def check(payload: dict) -> str | None:
    """Return the reason to block, or None to allow."""
    action = parse(payload)
    for pattern, reason in SHELL_RULES:
        if action["command"] and re.search(pattern, action["command"]):
            return reason
    for path in action["paths"]:
        if _matches(path, SECRET_FILES) and not _matches(path, ALLOWED_FILES):
            return f"{path} holds secrets; the agent may not read or edit it"
        if action["tool"] in EDIT_TOOLS and _matches(path, PROTECTED_EDITS):
            return f"{path} is protected: ask the user before changing it"
    if action["tool"] in EDIT_TOOLS:
        for pattern, what in SECRET_PATTERNS:
            if re.search(pattern, action["content"]):
                return f"the edit contains what looks like {what}; use an environment variable"
    return None


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)
    reason = check(payload)
    if reason:
        print(f"agentkit guard blocked this: {reason}.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
