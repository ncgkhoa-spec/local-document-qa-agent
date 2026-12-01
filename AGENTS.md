# Repository Guidelines

## Project Structure

- `src/`: Python application modules and CLI entry points.
- `docs/`: non-sensitive Markdown source documents for retrieval.
- `data/`: generated local SQLite index; do not commit its contents.
- `README.md`: setup, architecture, run instructions, and manual review scenarios.

This project is being built in reviewable milestones. SQLite FTS5 retrieval, a read-only stdio MCP server, and an Agent integration are implemented.

## Build and Run

Use Python 3.11+ on Windows. From the repository root in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.index_docs
python -m src.search_docs --query "SQLite database"
python -m src.mcp_client_demo --query "SQLite database"
python -m src.agent_app --question "How do I rebuild the index?"
```

Milestone 1 uses only the Python standard library. Keep `README.md` synchronized with commands and expected output.

## Style

- Follow PEP 8 and use descriptive names and type hints for public functions.
- Keep retrieval logic separate from CLI entry points.
- Use `pathlib.Path` for filesystem operations and parameterized SQL statements.

## Verification

- Follow the manual verification checklist in `README.md` for retrieval and MCP changes.
- Do not claim a command or scenario passed unless it was actually run.
- Keep checks local and use only the sample Markdown documents unless the user explicitly supplies approved data.

## Security and Configuration

- Never commit `.env`, API keys, tokens, private documents, or generated SQLite databases.
- `.env.example` contains no secret. The Agent requires a user-provided `GEMINI_API_KEY`; retrieval and MCP do not.
- Keep the MCP tool read-only.
