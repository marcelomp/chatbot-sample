# AGENTS.md

## Structure

```
chatbot/            MCP client (.venv, uv.lock)
  main.py           entry point: chatbot = main:main
  .env              ANTHROPIC_API_KEY, ANTHROPIC_API_URL
chatbot-mcp/        MCP server (.venv, uv.lock)
  main.py           entry point: chatbot-mcp = main:main
  papers/           cache written by search_papers (git-ignored)
.github/
  dependabot.yml    weekly dependency update pull requests
.gitignore
AGENTS.md
CLAUDE.md
LICENSE             MIT
README.md
```

The git repository and the single `.gitignore` are at the root.

- `chatbot/main.py`: `MCP_ChatBot` (`process_query`, `chat_loop`, `connect_to_server_and_run`) and `main`.
- `chatbot-mcp/main.py`: FastMCP server `research` with the tools `search_papers` and `extract_info`, and `main`.
- The client launches the server with `uv run --directory <sibling chatbot-mcp> chatbot-mcp`, resolved from the location of `chatbot/main.py`. Keep the folders side by side.
- Usage: see [chatbot/README.md](chatbot/README.md) and [chatbot-mcp/README.md](chatbot-mcp/README.md) for requirements, configuration and run commands.

## Dependencies

Direct dependencies from each `pyproject.toml`:

| Package | `chatbot` | `chatbot-mcp` | Used for |
|---|---|---|---|
| `mcp` | >=2.3.0 | | MCP client |
| `fastmcp` | | >=4.2.10 | MCP server |
| `anthropic` | >=2.22.0 | | LLM API client |
| `python-dotenv` | >=1.2.4 | | Loads `chatbot/.env` |
| `arxiv` | | >=4.1.1 | arXiv API |

- Python `>=3.15`, managed by uv (`.python-version` in each project).
- There is no uv workspace: run uv commands inside the project folder they target.
- Build backend: setuptools, single module (`py-modules = ["main"]`) so that `main.py` is importable by the entry point.
- Add and remove packages with `uv add` / `uv remove` in the project folder, so `uv.lock` stays in sync.

## Commits

Use Conventional Commits: `<type>(<scope>): <description>`, for example `feat(client): batch tool results` or `fix(server): reject topics outside papers/`.
