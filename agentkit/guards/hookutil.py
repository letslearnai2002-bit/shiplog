"""Small helpers shared by agentkit's hook scripts."""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def read_payload() -> dict:
    try:
        return json.load(sys.stdin)
    except json.JSONDecodeError:
        return {}


def repo_root() -> Path:
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False
    )
    return Path(out.stdout.strip()) if out.returncode == 0 else Path.cwd()


def venv_tool(root: Path, name: str) -> str | None:
    """Prefer the project's .venv, then PATH."""
    for folder in ("bin", "Scripts"):
        for candidate in (name, f"{name}.exe"):
            path = root / ".venv" / folder / candidate
            if path.exists():
                return str(path)
    return shutil.which(name)


def edited_paths(payload: dict) -> list[str]:
    tool_input = payload.get("tool_input") or {}
    paths = [p for p in (tool_input.get("file_path"), payload.get("file_path")) if p]
    patch = tool_input.get("command") or tool_input.get("patch") or ""
    if isinstance(patch, str):
        paths += re.findall(r"^\*\*\* (?:Add|Update) File: (.+)$", patch, re.MULTILINE)
    return paths


def log(message: str) -> None:
    path = os.environ.get("AGENTKIT_HOOK_LOG")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(message + "\n")
