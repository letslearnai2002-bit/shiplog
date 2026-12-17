def test_changelog_as_markdown(client, project):
    client.post(
        f"/api/projects/{project}/releases", json={"version": "1.0.0", "released_on": "2026-01-10"}
    )
    for kind, text in [("fixed", "Crash on start"), ("added", "Dark mode")]:
        client.post(
            f"/api/projects/{project}/releases/1.0.0/entries", json={"kind": kind, "text": text}
        )
    r = client.get(f"/api/projects/{project}/changelog.md")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/markdown")
    assert r.text == (
        "# Demo changelog\n\n"
        "## 1.0.0 (2026-01-10)\n\n"
        "### Added\n- Dark mode\n\n"
        "### Fixed\n- Crash on start\n"
    )


def test_markdown_for_unknown_project_is_404(client):
    assert client.get("/api/projects/nope/changelog.md").status_code == 404
