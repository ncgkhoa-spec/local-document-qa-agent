# Local Document Q&A — Milestones 1, 2, and 3

A small, reviewable learning project that answers questions about local Markdown documents. Milestone 1 implements SQLite FTS5 retrieval; Milestone 2 exposes it as a read-only MCP tool over stdio; Milestone 3 connects an Agent using Gemini to that MCP tool.

## What is included

- Index Markdown files into a local SQLite FTS5 database.
- Search for keyword matches and display the matching text and source path.
- Rebuild the index without accumulating duplicate rows.
- Call retrieval through the MCP tool `search_docs`.
- Ask the Agent questions in the terminal and receive answers with source paths.
- Run retrieval and MCP locally without an API key; only Agent calls need `GEMINI_API_KEY`.

## Architecture

```mermaid
flowchart LR
    U[PowerShell user] --> CLI[Search CLI]
    U -->|question| A[OpenAI Agents SDK Agent using Gemini]
    A -->|starts local stdio process| MCP[MCP server]
    MCP -->|search_docs| R[Retrieval module]
    CLI --> R
    R --> DB[(SQLite FTS5 index)]
    IDX[Index command] --> R
    DOCS[Markdown documents] --> IDX
    A -->|answer with source| U
```

## Requirements

- Windows 10 or 11.
- Python 3.11 or newer, with the Python launcher (`py`) and SQLite FTS5 enabled.
- Python 3.11 or newer, with the Python launcher (`py`) and SQLite FTS5 enabled.
- The full `requirements.txt` installs the MCP Python SDK, OpenAI Agents SDK, and `python-dotenv`.
- Node.js/npm are optional; they are only needed for the graphical MCP Inspector. The included MCP demo client is Python-based.
- Retrieval and MCP do not need a key. The Agent uses Gemini's OpenAI-compatible Chat Completions endpoint and needs a Gemini API key in a local `.env` file. Check Gemini API quotas and pricing for your account and model.

## Get the project

### Clone from Git

Replace the example repository URL and folder name with the values provided by the project owner:

```powershell
$repoUrl = "https://github.com/ORG/REPOSITORY.git"
git clone $repoUrl
Set-Location REPOSITORY
```

### Or download and extract a ZIP

Replace the example ZIP and extracted folder names with the files on your computer:

```powershell
$zipPath = "$HOME\Downloads\local-document-qa-main.zip"
$destination = "$HOME\Downloads\local-document-qa"
Expand-Archive -LiteralPath $zipPath -DestinationPath $destination
Get-ChildItem $destination
Set-Location "$destination\local-document-qa-main"
```

If the extracted folder has a different name, use the folder shown by `Get-ChildItem`.

## Setup on Windows

From the project root in PowerShell:

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, either allow script activation for the current user according to your organization’s policy, or skip activation and call the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Retrieval uses no external dependencies; Python and the SQLite build it ships with provide its runtime. Installing the SDK dependencies does not require an API key.

## Index the sample documents

```powershell
python -m src.index_docs
```

Expected output includes the number of Markdown files indexed and the database path. By default, the generated database is `data\documents.sqlite3`; it is ignored by Git and can be recreated from `docs\`.

To re-index after changing or adding Markdown files, run the same command again. It rebuilds the index from the current documents.

## Search

Search for words in the sample handbook:

```powershell
python -m src.search_docs --query "SQLite database"
```

Search for a word that does not occur in the documents:

```powershell
python -m src.search_docs --query "spaceship"
```

The first command should print matching text and a source path. The second should print `No matching document blocks found.` Search terms are matched as keywords; when a query has multiple words, all terms must occur in the matching block. Punctuation is ignored safely.

Add or edit `.md` files under `docs\`, then rebuild the index. Do not place secrets or private company documents in this sample repository.

## Call the MCP server

The MCP server exposes one read-only tool, `search_docs(query, limit)`. It uses the same SQLite index and retrieval function as the command-line search. It does not need an API key.

With the project virtual environment active and the dependencies installed, call the included MCP client:

```powershell
python -m src.mcp_client_demo --query "SQLite database"
python -m src.mcp_client_demo --query "spaceship"
```

The demo client starts the server as a local subprocess over stdio, lists its MCP tools, calls `search_docs`, and prints the result. It uses the same index as the command-line retrieval and needs no API key. Do not add `print()` debugging output to the MCP server because stdout carries protocol messages.

For a graphical interface, the optional MCP Inspector command is `npx -y @modelcontextprotocol/inspector python mcp_server.py`. The latest Inspector requires a supported patched Node.js release; check its current [official requirements](https://github.com/modelcontextprotocol/inspector) first. The demo client above does not require Node.js.

## Configure the Agent

Copy the example configuration and edit the local `.env` file:

```powershell
Copy-Item .env.example .env
notepad .env
```

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey), then set `GEMINI_API_KEY` in `.env`. `GEMINI_MODEL` defaults to `gemini-3.8-flash`; change it to a model available to your API project if needed. The Agent sends requests to Gemini's OpenAI-compatible endpoint using Chat Completions, and disables OpenAI tracing. Do not paste the key into Codex prompts or commit `.env`; it is listed in `.gitignore`. Retrieval and the MCP server ignore this setting.

## Ask the Agent

Make sure the sample documents have been indexed, then run one question:

```powershell
python -m src.agent_app --question "How do I rebuild the index?"
```

Or start an interactive session:

```powershell
python -m src.agent_app
```

Type questions about the sample handbook and enter `exit` to quit. The Agent starts the MCP server automatically. Its instructions require it to call `search_docs`, answer from the retrieved text, and cite the returned source. The current MVP uses keyword retrieval, so a question phrased only with synonyms may not find the relevant passage.

If the key is missing, the program explains how to configure it and exits without calling the API. If Gemini rejects the key, it shows a concise authentication message without printing the key.

### Troubleshooting HTTP 429

HTTP 429 can mean a temporary rate limit or an exhausted Gemini API quota. The Agent prints the API error code and message while redacting the configured key. Check the quota, model availability, and project shown in [Google AI Studio](https://aistudio.google.com/).

## Manual verification checklist

| Check | Steps | Expected result | Status |
|---|---|---|---|
| Local setup without an API key | Follow Setup; do not create `.env` | Indexing and searching run without `GEMINI_API_KEY` | Passed locally with Python 3.11.9 |
| Matching keyword | Index documents, search `SQLite database` | Matching paragraph and `docs/sample-handbook.md` appear | Passed locally |
| No matching keyword | Search `spaceship` | Clear no-results message | Passed locally |
| Idempotent rebuild | Run indexing twice, then search once | Results do not appear duplicated | Passed locally |
| Semantic search limitation | Read this README and ask a synonym-only query | README states MVP is keyword-only, without embeddings | Documented |
| MCP matching keyword | Run `python -m src.mcp_client_demo --query "SQLite database"` | Client discovers `search_docs`; tool returns matching text and source | Passed locally with MCP SDK client |
| MCP no-result query | Run `python -m src.mcp_client_demo --query "spaceship"` | Tool returns a clear no-results message | Passed locally with MCP SDK client |
| MCP and CLI consistency | Search the same keyword through CLI and MCP client | Matching content and source agree | Passed locally with MCP SDK client |
| Agent connects to MCP | Construct the Agent and connect its `MCPServerStdio` without running the model | Agent discovers `search_docs` | Passed locally without API call |
| Missing API key | Run `python -m src.agent_app --question "How do I rebuild the index?"` with the key unset | Clear setup message and exit code 2; no API call | To verify after provider change |
| Agent answer with source | Ask "How do I rebuild the index?" | Agent calls MCP search and answers with a source path | Pending valid Gemini API key |
| Agent no-result behavior | Ask a question absent from sample docs | Agent says documents do not contain the answer | Pending valid Gemini API key |
| Invalid API key | Use a deliberately invalid local key and ask one question | Authentication message appears without exposing key | Not run |

## Security and configuration

- Never commit `.env`, API keys, tokens, or private documents.
- `.env.example` contains a non-secret placeholder; `.env` is ignored by Git.
- The SQLite index is generated locally and excluded from Git.
- Retrieval and indexing are local and read only the Markdown files under `docs\`.

## Current limitations

- SQLite FTS5 keyword search only; no embeddings or semantic search.
- A multi-word query requires all query terms to match the same indexed block.
- Retrieval is keyword-based, so synonym-only questions can miss relevant passages.
- Each terminal question starts a fresh Agent run; conversational memory is not included yet.
