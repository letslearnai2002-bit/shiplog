import argparse
import sqlite3
from datetime import date

from . import repo
from .db import connect, db_path
from .models import EntryIn, ProjectIn, ReleaseIn

DEMO = {
    ("aurora", "Aurora"): [
        (
            "1.2.0",
            "2026-03-02",
            [
                ("added", "Dark mode for the dashboard"),
                ("fixed", "Login form forgot the email after a typo"),
            ],
        ),
        (
            "1.9.0",
            "2026-08-14",
            [("added", "CSV export of reports"), ("security", "Session cookies are now HttpOnly")],
        ),
        (
            "1.10.0",
            "2026-11-20",
            [
                ("changed", "Reports load twice as fast"),
                ("fixed", "Timezone shown wrong on invoices"),
                ("added", "Team invites by link"),
            ],
        ),
    ],
    ("harbor", "Harbor CLI"): [
        ("0.4.0", "2026-06-01", [("added", "harbor deploy --dry-run")]),
        (
            "0.5.0",
            "2026-09-09",
            [
                ("removed", "The old --legacy flag"),
                ("fixed", "Crash when the config file is empty"),
            ],
        ),
    ],
}


def seed(conn: sqlite3.Connection) -> None:
    for (slug, name), releases in DEMO.items():
        try:
            repo.create_project(conn, ProjectIn(slug=slug, name=name))
        except repo.Conflict:
            print(f"{slug}: already there, skipped")
            continue
        for version, released_on, entries in releases:
            repo.create_release(
                conn, slug, ReleaseIn(version=version, released_on=date.fromisoformat(released_on))
            )
            for kind, text in entries:
                repo.add_entry(conn, slug, version, EntryIn(kind=kind, text=text))
        print(f"{slug}: {len(releases)} releases added")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m shiplog")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("seed", help="add demo projects to the database")
    serve = sub.add_parser("serve", help="run the web app")
    serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.command == "seed":
        conn = connect()
        seed(conn)
        conn.close()
        print(f"database: {db_path().resolve()}")
    else:
        import uvicorn

        uvicorn.run("shiplog.app:app", port=args.port, reload=False)


if __name__ == "__main__":
    main()
