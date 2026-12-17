"""ShipLog's MCP server: lets a coding agent read changelogs and add entries.

Your agent starts it for you (see .mcp.json); to try it by hand: python -m shiplog.mcp_server
"""

from contextlib import closing

from mcp.server.mcpserver import MCPServer

from shiplog import changelog, repo
from shiplog.db import connect
from shiplog.models import EntryIn, Kind

server = MCPServer("shiplog", instructions="Read ShipLog changelogs and add entries to releases.")


@server.tool()
def list_projects() -> str:
    """List the slugs of all projects in ShipLog, one per line."""
    with closing(connect()) as conn:
        return "\n".join(p.slug for p in repo.list_projects(conn))


@server.tool()
def get_changelog(slug: str) -> str:
    """Return a project's changelog as Markdown, newest release first."""
    with closing(connect()) as conn:
        return changelog.to_markdown(changelog.build(conn, slug))


@server.tool()
def add_entry(slug: str, version: str, kind: Kind, text: str) -> str:
    """Add one entry to an existing release. kind: added, changed, fixed, removed or security."""
    with closing(connect()) as conn:
        entry = repo.add_entry(conn, slug, version, EntryIn(kind=kind, text=text))
    return f"added entry {entry.id} to {slug} {version}"


if __name__ == "__main__":
    server.run()
