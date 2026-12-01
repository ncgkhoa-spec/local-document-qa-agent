"""SQLite FTS5 indexing and keyword retrieval for Markdown documents."""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCS_DIR = PROJECT_ROOT / "docs"
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "documents.sqlite3"


@dataclass(frozen=True)
class SearchResult:
    source: str
    title: str
    content: str
    rank: float


def _connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS documents USING fts5("
            "source UNINDEXED, title, content, tokenize='unicode61')"
        )
    except sqlite3.OperationalError as exc:
        connection.close()
        if "fts5" in str(exc).lower():
            raise RuntimeError(
                "SQLite FTS5 is unavailable in this Python installation. "
                "Install a standard Python build that includes SQLite FTS5."
            ) from exc
        raise
    return connection


def _title_from_markdown(text: str, fallback: str) -> str:
    for line in text.splitlines():
        heading = re.match(r"^#\s+(.+?)\s*#*\s*$", line)
        if heading:
            return heading.group(1).strip()
    return fallback


def _paragraphs(text: str) -> list[str]:
    """Split Markdown into searchable blocks while retaining useful context."""
    blocks: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,6}\s+", stripped):
            if current:
                blocks.append(" ".join(current))
                current = []
        elif stripped:
            current.append(stripped)
        elif current:
            blocks.append(" ".join(current))
            current = []
    if current:
        blocks.append(" ".join(current))
    return blocks


def index_markdown(docs_dir: Path = DEFAULT_DOCS_DIR,
                   db_path: Path = DEFAULT_DB_PATH) -> int:
    """Rebuild the index from Markdown files; repeated runs do not duplicate rows."""
    docs_dir = docs_dir.resolve()
    if not docs_dir.is_dir():
        raise FileNotFoundError(f"Documents folder does not exist: {docs_dir}")

    markdown_files = sorted(docs_dir.rglob("*.md"))
    connection = _connect(db_path)
    try:
        with connection:
            connection.execute("DELETE FROM documents")
            for file_path in markdown_files:
                text = file_path.read_text(encoding="utf-8")
                title = _title_from_markdown(text, file_path.stem)
                try:
                    source = file_path.relative_to(PROJECT_ROOT).as_posix()
                except ValueError:
                    source = f"{docs_dir.name}/{file_path.relative_to(docs_dir).as_posix()}"
                for block in _paragraphs(text):
                    # Avoid indexing a title as a standalone result when its text
                    # also appears as the first paragraph.
                    if block.startswith("# "):
                        continue
                    connection.execute(
                        "INSERT INTO documents(source, title, content) VALUES (?, ?, ?)",
                        (source, title, block),
                    )
        return len(markdown_files)
    finally:
        connection.close()


def _fts_query(query: str) -> str:
    terms = re.findall(r"[\w]+", query, flags=re.UNICODE)
    # Quote each token so punctuation cannot accidentally become FTS syntax.
    return " AND ".join(f'"{term.replace(chr(34), chr(34) * 2)}"' for term in terms)


def search(query: str, limit: int = 5,
           db_path: Path = DEFAULT_DB_PATH) -> list[SearchResult]:
    """Return matching blocks, requiring every query token to be present."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    match_expression = _fts_query(query)
    if not match_expression:
        return []

    connection = _connect(db_path)
    try:
        rows = connection.execute(
            "SELECT source, title, content, bm25(documents) AS rank "
            "FROM documents WHERE documents MATCH ? "
            "ORDER BY rank LIMIT ?",
            (match_expression, limit),
        ).fetchall()
        return [
            SearchResult(
                source=row["source"],
                title=row["title"],
                content=row["content"],
                rank=float(row["rank"]),
            )
            for row in rows
        ]
    finally:
        connection.close()


def indexed_block_count(db_path: Path = DEFAULT_DB_PATH) -> int:
    """Return the current number of indexed paragraph blocks."""
    connection = _connect(db_path)
    try:
        return int(connection.execute("SELECT count(*) FROM documents").fetchone()[0])
    finally:
        connection.close()
