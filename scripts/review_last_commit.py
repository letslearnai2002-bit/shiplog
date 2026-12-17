"""Ask a coding agent, without a chat window, to review the last commit.

Usage: python scripts/review_last_commit.py claude|codex|cursor
The agent can only read; the review is saved to reviews/<tool>-<commit>.md.
"""

import shutil
import subprocess
import sys
from pathlib import Path

PROMPT = (
    "Review the last commit (run `git show HEAD`). List up to five problems, most serious first, "
    "each with file, line and a concrete fix. End with 'Looks good' or 'Needs changes'. "
    "Do not edit any files."
)

COMMANDS = {
    "claude": ["claude", "-p", "--allowedTools", "Read Grep Glob Bash(git show:*)", "--", PROMPT],
    "codex": ["codex", "exec", "--sandbox", "read-only", PROMPT],
    "cursor": ["agent", "-p", "--mode", "ask", "--trust", "--output-format", "text", PROMPT],
}


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    tool = sys.argv[1]
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    command = COMMANDS[tool]
    exe = shutil.which(command[0])
    if exe is None:
        sys.exit(f"{command[0]} is not installed or not on PATH")
    result = subprocess.run([exe, *command[1:]], capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        sys.exit(f"{tool} failed ({result.returncode}):\n{result.stderr[-2000:]}")
    out = Path("reviews") / f"{tool}-{commit}.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(result.stdout, encoding="utf-8")
    print(f"saved {out}")


if __name__ == "__main__":
    main()
