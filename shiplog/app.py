import sqlite3
from collections.abc import Iterator
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.templating import Jinja2Templates

from . import changelog, repo
from .db import connect
from .models import Changelog, Entry, EntryIn, Project, ProjectIn, Release, ReleaseIn

app = FastAPI(title="ShipLog", version="0.1.0")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def get_conn() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


Conn = Depends(get_conn)


def _call(fn, *args):
    try:
        return fn(*args)
    except repo.NotFound as e:
        raise HTTPException(404, str(e)) from e
    except repo.Conflict as e:
        raise HTTPException(409, str(e)) from e


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/projects")
def list_projects(conn: sqlite3.Connection = Conn) -> list[Project]:
    return repo.list_projects(conn)


@app.post("/api/projects", status_code=201)
def create_project(data: ProjectIn, conn: sqlite3.Connection = Conn) -> Project:
    return _call(repo.create_project, conn, data)


@app.post("/api/projects/{slug}/releases", status_code=201)
def create_release(slug: str, data: ReleaseIn, conn: sqlite3.Connection = Conn) -> Release:
    return _call(repo.create_release, conn, slug, data)


@app.post("/api/projects/{slug}/releases/{version}/entries", status_code=201)
def add_entry(slug: str, version: str, data: EntryIn, conn: sqlite3.Connection = Conn) -> Entry:
    return _call(repo.add_entry, conn, slug, version, data)


@app.get("/api/projects/{slug}/changelog")
def get_changelog(slug: str, conn: sqlite3.Connection = Conn) -> Changelog:
    return _call(changelog.build, conn, slug)


@app.get("/api/projects/{slug}/search")
def search_entries(slug: str, q: str, conn: sqlite3.Connection = Conn) -> list[Entry]:
    return _call(repo.search_entries, conn, slug, q)


@app.get("/api/projects/{slug}/changelog.md", response_class=PlainTextResponse)
def get_changelog_markdown(slug: str, conn: sqlite3.Connection = Conn) -> PlainTextResponse:
    log = _call(changelog.build, conn, slug)
    return PlainTextResponse(changelog.to_markdown(log), media_type="text/markdown")


@app.get("/", response_class=HTMLResponse)
def home(request: Request, conn: sqlite3.Connection = Conn):
    context = {"projects": repo.list_projects(conn), "counts": repo.release_counts(conn)}
    return templates.TemplateResponse(request, "index.html", context)


@app.get("/p/{slug}", response_class=HTMLResponse)
def project_page(request: Request, slug: str, conn: sqlite3.Connection = Conn):
    log = _call(changelog.build, conn, slug)
    return templates.TemplateResponse(request, "changelog.html", {"log": log})
