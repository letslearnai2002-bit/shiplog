import sqlite3

from . import repo
from .models import Changelog, Release

KIND_ORDER = ["security", "added", "changed", "fixed", "removed"]


def newest_first(releases: list[Release]) -> list[Release]:
    return sorted(releases, key=lambda r: r.version, reverse=True)


def build(conn: sqlite3.Connection, slug: str) -> Changelog:
    project = repo.get_project(conn, slug)
    releases = newest_first(repo.releases_with_entries(conn, project.id))
    for release in releases:
        release.entries.sort(key=lambda e: KIND_ORDER.index(e.kind))
    return Changelog(project=project, releases=releases)
