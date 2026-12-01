"""Manual MCP client for exercising the local stdio search server."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def call_search_tool(query: str, limit: int) -> None:
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(PROJECT_ROOT / "mcp_server.py")],
        cwd=str(PROJECT_ROOT),
    )
    async with Client(server) as client:
        tool_list = await client.list_tools()
        tool_names = [tool.name for tool in tool_list.tools]
        print(f"Connected MCP tools: {', '.join(tool_names)}")

        result = await client.call_tool(
            "search_docs", {"query": query, "limit": limit}
        )
        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Call search_docs on the local stdio MCP server."
    )
    parser.add_argument("--query", required=True, help="Keywords to search for")
    parser.add_argument("--limit", type=int, default=5, help="Maximum results")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    asyncio.run(call_search_tool(args.query, args.limit))


if __name__ == "__main__":
    main()
