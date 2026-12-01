"""Command-line entry point for searching the local Markdown index."""

import argparse
from pathlib import Path

from src.search_store import DEFAULT_DB_PATH, indexed_block_count, search


def main() -> None:
    parser = argparse.ArgumentParser(description="Search indexed Markdown documents.")
    parser.add_argument("--query", required=True, help="Keywords to search for")
    parser.add_argument("--limit", type=int, default=5, help="Maximum results (default: 5)")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="SQLite database path")
    args = parser.parse_args()

    db_path = Path(args.db)
    if indexed_block_count(db_path=db_path) == 0:
        print("The index is empty. Run: python -m src.index_docs")
        return

    results = search(args.query, limit=args.limit, db_path=db_path)
    if not results:
        print("No matching document blocks found.")
        return

    for number, result in enumerate(results, start=1):
        print(f"[{number}] {result.title} — {result.source}")
        print(result.content)
        print()


if __name__ == "__main__":
    main()
