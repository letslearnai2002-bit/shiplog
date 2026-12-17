import sqlite3

from . import repo
from .models import Changelog, Release

KIND_ORDER = ["security", "added", "changed", "fixed", "removed"]


def newest_first(releases: list[Release]) -> list[Release]:
    return sorted(releases, key=lambda r: tuple(int(p) for p in r.version.split(".")), reverse=True)


def build(conn: sqlite3.Connection, slug: str) -> Changelog:
    project = repo.get_project(conn, slug)
    releases = newest_first(repo.releases_with_entries(conn, project.id))
    for release in releases:
        release.entries.sort(key=lambda e: KIND_ORDER.index(e.kind))
    return Changelog(project=project, releases=releases)


def to_markdown(log: Changelog) -> str:
    lines = [f"# {log.project.name} changelog", ""]
    for release in log.releases:
        lines += [f"## {release.version} ({release.released_on.isoformat()})", ""]
        for kind in KIND_ORDER:
            texts = [e.text for e in release.entries if e.kind == kind]
            if texts:
                lines += [f"### {kind.capitalize()}", *[f"- {t}" for t in texts], ""]
    return "\n".join(lines).rstrip() + "\n"
