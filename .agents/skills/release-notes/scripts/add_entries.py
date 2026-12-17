"""Save approved release-note entries to ShipLog: add_entries.py SLUG VERSION DATE ENTRIES_JSON"""

import json
import sys
from datetime import date

from shiplog import repo
from shiplog.db import connect
from shiplog.models import EntryIn, ReleaseIn


def main() -> None:
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    slug, version, released_on, path = sys.argv[1:]
    with open(path, encoding="utf-8") as f:
        entries = [EntryIn(**e) for e in json.load(f)]
    conn = connect()
    try:
        repo.create_release(
            conn, slug, ReleaseIn(version=version, released_on=date.fromisoformat(released_on))
        )
        print(f"created release {slug} {version}")
    except repo.Conflict:
        print(f"release {slug} {version} exists; adding to it")
    for entry in entries:
        repo.add_entry(conn, slug, version, entry)
    conn.close()
    print(f"saved {len(entries)} entries; check /p/{slug}")


if __name__ == "__main__":
    main()
