"""Read-only MCP interface for the local Markdown retrieval index."""

from mcp.server import MCPServer

from src.search_store import DEFAULT_DB_PATH, indexed_block_count, search

mcp = MCPServer("Local Markdown Search")


@mcp.tool()
def search_docs(query: str, limit: int = 5) -> str:
    """Search indexed Markdown by keyword and return matching text with sources."""
    if not query.strip():
        return "Please provide one or more keywords to search for."

    if indexed_block_count(db_path=DEFAULT_DB_PATH) == 0:
        return "The document index is empty. Run `python -m src.index_docs` first."

    results = search(query, limit=limit, db_path=DEFAULT_DB_PATH)
    if not results:
        return "No matching document blocks found."

    formatted = []
    for number, result in enumerate(results, start=1):
        formatted.append(
            f"[{number}] {result.title} - {result.source}\n{result.content}"
        )
    return "\n\n".join(formatted)


if __name__ == "__main__":
    # MCP defaults to stdio; stdout is reserved for protocol messages.
    mcp.run()
