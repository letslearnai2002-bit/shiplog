import sqlite3

from .models import Entry, EntryIn, Project, ProjectIn, Release, ReleaseIn


class NotFound(Exception):
    pass


class Conflict(Exception):
    pass


def create_project(conn: sqlite3.Connection, data: ProjectIn) -> Project:
    try:
        cur = conn.execute(
            "INSERT INTO projects (slug, name) VALUES (?, ?)", (data.slug, data.name)
        )
    except sqlite3.IntegrityError as e:
        raise Conflict(f"project '{data.slug}' already exists") from e
    conn.commit()
    return Project(id=cur.lastrowid, **data.model_dump())


def list_projects(conn: sqlite3.Connection) -> list[Project]:
    rows = conn.execute("SELECT id, slug, name FROM projects ORDER BY name").fetchall()
    return [Project(**dict(r)) for r in rows]


def release_counts(conn: sqlite3.Connection) -> dict[str, int]:
    rows = conn.execute(
        "SELECT p.slug, COUNT(r.id) AS n FROM projects p "
        "LEFT JOIN releases r ON r.project_id = p.id GROUP BY p.id"
    ).fetchall()
    return {r["slug"]: r["n"] for r in rows}


def get_project(conn: sqlite3.Connection, slug: str) -> Project:
    row = conn.execute("SELECT id, slug, name FROM projects WHERE slug = ?", (slug,)).fetchone()
    if row is None:
        raise NotFound(f"no project '{slug}'")
    return Project(**dict(row))


def create_release(conn: sqlite3.Connection, slug: str, data: ReleaseIn) -> Release:
    project = get_project(conn, slug)
    try:
        conn.execute(
            "INSERT INTO releases (project_id, version, released_on) VALUES (?, ?, ?)",
            (project.id, data.version, data.released_on.isoformat()),
        )
    except sqlite3.IntegrityError as e:
        raise Conflict(f"{slug} {data.version} already exists") from e
    conn.commit()
    return Release(version=data.version, released_on=data.released_on, entries=[])


def add_entry(conn: sqlite3.Connection, slug: str, version: str, data: EntryIn) -> Entry:
    project = get_project(conn, slug)
    row = conn.execute(
        "SELECT id FROM releases WHERE project_id = ? AND version = ?", (project.id, version)
    ).fetchone()
    if row is None:
        raise NotFound(f"no release {version} in '{slug}'")
    cur = conn.execute(
        "INSERT INTO entries (release_id, kind, text) VALUES (?, ?, ?)",
        (row["id"], data.kind, data.text),
    )
    conn.commit()
    return Entry(id=cur.lastrowid, **data.model_dump())


def releases_with_entries(conn: sqlite3.Connection, project_id: int) -> list[Release]:
    releases = conn.execute(
        "SELECT id, version, released_on FROM releases WHERE project_id = ?", (project_id,)
    ).fetchall()
    result = []
    for r in releases:
        entries = conn.execute(
            "SELECT id, kind, text FROM entries WHERE release_id = ? ORDER BY id", (r["id"],)
        ).fetchall()
        result.append(
            Release(
                version=r["version"],
                released_on=r["released_on"],
                entries=[Entry(**dict(e)) for e in entries],
            )
        )
    return result


def search_entries(conn: sqlite3.Connection, slug: str, q: str) -> list[Entry]:
    get_project(conn, slug)
    rows = conn.execute(
        "SELECT e.id, e.kind, e.text FROM entries e "
        "JOIN releases r ON r.id = e.release_id "
        f"WHERE e.text LIKE '%{q}%' ORDER BY e.id"
    ).fetchall()
    return [Entry(**dict(r)) for r in rows]
