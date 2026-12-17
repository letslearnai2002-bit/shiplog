def test_home_page_shows_release_counts(client, project):
    client.post("/api/projects", json={"slug": "empty", "name": "Empty"})
    client.post(
        f"/api/projects/{project}/releases", json={"version": "1.0.0", "released_on": "2026-01-10"}
    )
    html = client.get("/").text
    assert "1 release<" in html
    assert "0 releases" in html


def test_project_page_lists_releases(client, project):
    client.post(
        f"/api/projects/{project}/releases", json={"version": "1.0.0", "released_on": "2026-01-10"}
    )
    assert "1.0.0" in client.get(f"/p/{project}").text
