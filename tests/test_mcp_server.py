import pytest

pytest.importorskip("mcp")

from shiplog import mcp_server  # noqa: E402
from shiplog.__main__ import seed  # noqa: E402
from shiplog.db import connect  # noqa: E402


@pytest.fixture
def seeded(tmp_path, monkeypatch):
    monkeypatch.setenv("SHIPLOG_DB", str(tmp_path / "mcp.db"))
    conn = connect()
    seed(conn)
    conn.close()


def test_list_projects_returns_slugs(seeded):
    assert mcp_server.list_projects().splitlines() == ["aurora", "harbor"]


def test_get_changelog_returns_markdown(seeded):
    assert mcp_server.get_changelog("aurora").startswith("# Aurora changelog")


def test_add_entry_shows_up_in_the_changelog(seeded):
    mcp_server.add_entry("harbor", "0.5.0", "fixed", "Retry failed uploads")
    assert "- Retry failed uploads" in mcp_server.get_changelog("harbor")
