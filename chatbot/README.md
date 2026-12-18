# chatbot (MCP client)

Terminal chatbot that sends prompts to an LLM and lets it call the tools exposed by the sibling `chatbot-mcp` server.

## Requirements

- Python 3.15+
- [uv](https://docs.astral.sh/uv/)
- The `chatbot-mcp` folder next to this one (it is launched as a subprocess)

## Dependencies

| Package | Version | Used for |
|---|---|---|
| `anthropic` | >=2.22.0 | LLM API client |
| `mcp` | >=2.3.0 | MCP client over stdio |
| `python-dotenv` | >=1.2.4 | Loads `.env` |

## Configuration

Environment variables are read from `.env` in this folder:

| Variable | Value |
|---|---|
| `ANTHROPIC_API_KEY` | API key |
| `ANTHROPIC_API_URL` | Base URL of an Anthropic-compatible endpoint |

The model (`deepseek-flash`) is set in `main.py`.

## How to run

```bash
uv sync
uv run chatbot
```

Type a query, `quit` to leave, or press `Ctrl+C` / `Ctrl+D`.

## Structure

`main.py` holds the whole client: `MCP_ChatBot` (`process_query`, `chat_loop`, `connect_to_server_and_run`) and the `main` entry point. The server folder is resolved relative to this file.

A query that needs a tool runs like this; the last four steps repeat until the model answers with text only, or stop after `MAX_ITERATIONS` (10) rounds:

```mermaid
sequenceDiagram
    actor User
    participant C as chatbot (client)
    participant L as LLM API
    participant S as chatbot-mcp (server)
    participant A as arXiv API

    User->>C: query
    C->>L: messages.create(tools)
    L-->>C: tool_use
    C->>S: call_tool over stdio
    S->>A: search_papers
    A-->>S: results
    S-->>C: tool_result
    C->>L: messages.create(tool_result)
    L-->>C: text
    C-->>User: answer
```
