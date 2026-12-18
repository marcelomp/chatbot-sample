# chatbot-mcp (MCP server)

MCP server exposing arXiv search tools over stdio, built with FastMCP. Used by the sibling `chatbot` client.

## Requirements

- Python 3.15+
- [uv](https://docs.astral.sh/uv/)

## Dependencies

| Package | Version | Used for |
|---|---|---|
| `fastmcp` | >=4.2.10 | MCP server framework |
| `arxiv` | >=4.1.1 | arXiv API client |

## How to run

```bash
uv sync
uv run chatbot-mcp
```

The server speaks MCP on stdin and stdout and is normally started by the client. To try it by hand:

```bash
npx @modelcontextprotocol/inspector@2.19.0 uv run chatbot-mcp
```

Run it from this folder: results are cached in `papers/<topic>/papers_info.json`, relative to the working directory.

## Tools

| Tool | Arguments | Returns |
|---|---|---|
| `search_papers` | `topic`, `max_results` (1 to 25, default 5) | IDs of the papers found on arXiv |
| `extract_info` | `paper_id` | JSON with the stored paper information |

## Structure

`main.py` holds the two tools and the `main` entry point. `papers/` is the cache written by `search_papers`.
