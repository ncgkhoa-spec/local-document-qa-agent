# Sample Engineering Handbook

## Local development

The demo application keeps its document index in a local SQLite database. The database is generated from Markdown files and should not be committed to the repository.

To rebuild the index after changing documents, run `python -m src.index_docs` from the project root. Rebuilding replaces the existing index, so repeating the command does not duplicate document blocks.

## Support policy

When asking the engineering team for help, include the exact error message, the command that produced it, and the operating system version. Never include passwords, API keys, access tokens, or other secrets in support requests.

## Search behavior

The first milestone uses SQLite FTS5 keyword search. A query containing several words requires all of those words to occur in a matching block. Search results include the document path so a reviewer can verify the source. This MVP does not provide semantic or embedding-based search.
