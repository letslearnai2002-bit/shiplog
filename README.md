# ShipLog

Release notes and changelogs for your projects: a small FastAPI + SQLite app with an API,
web pages and a command line.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m shiplog seed             # demo projects
python -m shiplog serve            # http://127.0.0.1:8000
pytest
```

The database is `shiplog.db` in the current folder; set `SHIPLOG_DB` to use another file.

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/api/projects` | List projects |
| POST | `/api/projects` | Create a project (`slug`, `name`) |
| POST | `/api/projects/{slug}/releases` | Add a release (`version`, `released_on`) |
| POST | `/api/projects/{slug}/releases/{version}/entries` | Add an entry (`kind`, `text`) |
| GET | `/api/projects/{slug}/changelog` | The project's changelog, newest release first |
| GET | `/api/projects/{slug}/changelog.md` | The same changelog as Markdown |

Entry kinds: `added`, `changed`, `fixed`, `removed`, `security`.

## Web pages

- `/`: all projects
- `/p/{slug}`: a project's changelog

## MCP server

`shiplog/mcp_server.py` lets a coding agent list projects, read a changelog and add entries.
Install it with `pip install -e ".[dev,mcp]"`; Claude Code, Codex and Cursor start it from
`.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json` (Windows: use `.venv\Scripts\python`).
