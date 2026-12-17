"""agentkit after-edit hook: format every Python file the agent just edited with ruff."""

import subprocess
import sys
from pathlib import Path

from hookutil import edited_paths, log, read_payload, repo_root, venv_tool


def main() -> None:
    payload = read_payload()
    log(f"after_edit payload keys: {sorted(payload)}")
    root = repo_root()
    ruff = venv_tool(root, "ruff")
    for name in edited_paths(payload):
        path = Path(name) if Path(name).is_absolute() else root / name
        if path.suffix == ".py" and path.exists() and ruff:
            subprocess.run([ruff, "format", "--quiet", str(path)], check=False)
            log(f"after_edit: formatted {path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
