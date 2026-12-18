# chatbot-sample

![Python](https://img.shields.io/badge/python-3.15%2B-3670A0?style=for-the-badge&logo=python&logoColor=FFD43B)
![uv](https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)
![FastMCP](https://img.shields.io/badge/FastMCP-0EA5E9?style=for-the-badge)
![Anthropic](https://img.shields.io/badge/Anthropic-191919?style=for-the-badge&logo=anthropic&logoColor=white)
![arXiv](https://img.shields.io/badge/arXiv-B31B1B?style=for-the-badge&logo=arxiv&logoColor=white)

Terminal chatbot that answers questions about arXiv papers by calling tools on an MCP server over stdio.

| | |
|---|---|
| Language | Python 3.15+ |
| Package manager | [uv](https://docs.astral.sh/uv/) |
| Protocol | MCP (stdio transport) |
| LLM API | Anthropic-compatible Messages API |

## Structure

| Folder | Role | Documentation |
|---|---|---|
| `chatbot/` | MCP client: chat loop and LLM calls | [chatbot/README.md](chatbot/README.md) |
| `chatbot-mcp/` | MCP server: arXiv tools | [chatbot-mcp/README.md](chatbot-mcp/README.md) |

```mermaid
graph LR
    root(("repo root")) --> client["chatbot/<br/>MCP client"]
    root --> server["chatbot-mcp/<br/>MCP server"]
    root --> docs["README.md<br/>AGENTS.md<br/>CLAUDE.md<br/>LICENSE<br/>.github/dependabot.yml<br/>.gitignore"]

    client --> cmain["main.py<br/>entry point"]
    client --> cenv[".env<br/>API key and URL"]
    client --> clo[".venv/<br/>uv.lock"]

    server --> smain["main.py<br/>entry point"]
    server --> spapers["papers/<br/>&lt;topic&gt;/papers_info.json"]
    server --> slo[".venv/<br/>uv.lock"]
```

The client starts the server as a subprocess with `uv run --directory <sibling folder> chatbot-mcp`, so the two folders must stay side by side.

## Components

```mermaid
flowchart LR
    user([User]) -->|terminal| client
    client["chatbot<br/>MCP client"] -->|Messages API| llm[LLM API]
    client <-->|MCP over stdio<br/>subprocess| server["chatbot-mcp<br/>MCP server"]
    server -->|search_papers| arxiv[arXiv API]
    server -->|writes| cache[("papers/ cache")]
```

## Usage

Setup, configuration and run commands are described in each project's README:

- [chatbot/README.md](chatbot/README.md): client requirements, `.env` variables and how to run it.
- [chatbot-mcp/README.md](chatbot-mcp/README.md): server requirements, tools and how to run it.

## Dependencies

Direct dependencies from each `pyproject.toml`:

| Package | `chatbot` | `chatbot-mcp` | Used for |
|---|---|---|---|
| `mcp` | >=2.3.0 | | MCP client |
| `fastmcp` | | >=4.2.10 | MCP server |
| `anthropic` | >=2.22.0 | | LLM API client |
| `python-dotenv` | >=1.2.4 | | Loads `chatbot/.env` |
| `arxiv` | | >=4.1.1 | arXiv API |

```mermaid
graph LR
    anthropic["anthropic"] --> client["chatbot"]
    mcp["mcp"] --> client
    python-dotenv["python-dotenv"] --> client
    fastmcp["fastmcp"] --> server["chatbot-mcp"]
    arxiv["arxiv"] --> server
```
