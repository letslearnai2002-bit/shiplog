def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_project(client):
    r = client.post("/api/projects", json={"slug": "aurora", "name": "Aurora"})
    assert r.status_code == 201
    assert client.get("/api/projects").json()[0]["slug"] == "aurora"


def test_duplicate_project_is_rejected(client, project):
    r = client.post("/api/projects", json={"slug": project, "name": "Again"})
    assert r.status_code == 409


def test_entry_appears_in_changelog(client, project):
    client.post(
        f"/api/projects/{project}/releases", json={"version": "1.0.0", "released_on": "2026-01-10"}
    )
    client.post(
        f"/api/projects/{project}/releases/1.0.0/entries",
        json={"kind": "added", "text": "First release"},
    )
    log = client.get(f"/api/projects/{project}/changelog").json()
    assert log["releases"][0]["entries"][0]["text"] == "First release"


def test_release_date_in_the_future_is_rejected(client, project):
    from datetime import date, timedelta

    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    r = client.post(
        f"/api/projects/{project}/releases", json={"version": "9.0.0", "released_on": tomorrow}
    )
    assert r.status_code == 422
    assert "future" in r.text


def test_releases_are_newest_first(client, project):
    for version, day in [
        ("1.2.0", "2026-03-02"),
        ("1.9.0", "2026-08-14"),
        ("1.10.0", "2026-11-20"),
    ]:
        client.post(
            f"/api/projects/{project}/releases", json={"version": version, "released_on": day}
        )
    log = client.get(f"/api/projects/{project}/changelog").json()
    assert [r["version"] for r in log["releases"]] == ["1.10.0", "1.9.0", "1.2.0"]


def test_search_finds_an_entry(client, project):
    client.post(
        f"/api/projects/{project}/releases", json={"version": "1.0.0", "released_on": "2026-01-10"}
    )
    client.post(
        f"/api/projects/{project}/releases/1.0.0/entries",
        json={"kind": "fixed", "text": "Login works on Safari"},
    )
    r = client.get(f"/api/projects/{project}/search", params={"q": "Safari"})
    assert r.json()[0]["text"] == "Login works on Safari"
