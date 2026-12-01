"""Command-line entry point for rebuilding the Markdown search index."""

import argparse
from pathlib import Path

from src.search_store import DEFAULT_DB_PATH, DEFAULT_DOCS_DIR, index_markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Index Markdown files for keyword search.")
    parser.add_argument("--docs", default=str(DEFAULT_DOCS_DIR), help="Folder of .md files")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="SQLite database path")
    args = parser.parse_args()

    indexed_files = index_markdown(docs_dir=Path(args.docs), db_path=Path(args.db))
    print(f"Indexed {indexed_files} Markdown file(s) into {args.db}")


if __name__ == "__main__":
    main()
