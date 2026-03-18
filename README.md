# 🗂️ LocalFileSystem MCP Server

A local filesystem [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server built with [FastMCP](https://github.com/jlowin/fastmcp). It exposes a set of sandboxed filesystem tools to any MCP-compatible AI client (e.g., Claude Desktop), allowing an LLM to read files, list directories, move files, run terminal commands, and more — all within a configurable allowed root path.

## Key Features

- **Path sandboxing** — all operations are restricted to a configurable `ALLOWED_ROOT` directory; requests outside this boundary (or targeting `.env`/`.git` files) are blocked and logged
- **Authentication middleware** — every tool call passes through a `SECRET_TOKEN` bearer-token check before execution
- **Structured logging** — all tool invocations, access denials, and errors are recorded via a dedicated `mcpLogger` with severity levels
- **Terminal command execution** — `runTerminalCommands` lets the LLM run shell commands (`.env` access is explicitly blocked)
- **Recursive directory tree** — `getDirectoryTree` returns a JSON tree with configurable exclude patterns
- **Deployed over HTTP** — runs as a standard HTTP MCP server (`fastmcp` HTTP transport on port 8000)

## Exposed Tools

| Tool | Description |
|---|---|
| `getFileContent` | Read the full text content of a file |
| `overwriteFile` | Replace a file's content with new text |
| `createDirectory` | Create a directory (no auto-creation of missing parents without permission) |
| `getFilesDirectory` | List all files and folders in a directory (`[FILE]`/`[DIR]` prefixes) |
| `getCountFileDirectory` | Count total items in a directory |
| `moveFile` | Move or rename a file or folder |
| `getDirectoryTree` | Recursively build a JSON directory tree with optional exclude patterns |
| `getMetadata` | Return file/directory metadata (size, timestamps, permissions) |
| `runTermrinalCommands` | Execute a shell command within the allowed root (`.env` access blocked) |

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| MCP Framework | FastMCP 3.x |
| MCP SDK | `mcp[cli]` |
| Config | pydantic-settings |
| HTTP Client | httpx |
| Packaging | uv + pyproject.toml |

## Project Structure

```
├── localFilesMcp.py           # All MCP tool definitions + safety checks
├── authenticationMiddleWare.py # FastMCP middleware: validates SECRET_TOKEN header
├── config.py                  # Pydantic settings (reads SECRET_TOKEN from .env)
├── Logs/logs.py               # Logger setup (mcpLogger)
└── pyproject.toml
```

## Setup & Installation

**Prerequisites**: Python 3.10+, [uv](https://docs.astral.sh/uv/).

1. **Clone the repository**
   ```bash
   git clone https://github.com/moksh555/LocalFileSystem-MCP-Server.git
   cd LocalFileSystem-MCP-Server
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Configure environment** — create a `.env` file:
   ```env
   SECRET_TOKEN=your_secret_token_here
   ```

4. **Set the allowed root path** — edit `localFilesMcp.py` and update:
   ```python
   ALLOWED_ROOT = Path("/path/to/your/allowed/directory/")
   ```

5. **Run the MCP server**
   ```bash
   uv run python localFilesMcp.py
   ```
   The server starts on `http://localhost:8000` using FastMCP's HTTP transport.

## Connecting to Claude Desktop

Add the server to your Claude Desktop MCP configuration (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "localFiles": {
      "url": "http://localhost:8000/mcp",
      "headers": {
        "Authorization": "Bearer your_secret_token_here"
      }
    }
  }
}
```

Once connected, Claude can read, write, and navigate your local filesystem within the sandboxed directory.

## Security Notes

- Operations are strictly sandboxed to `ALLOWED_ROOT` — any path traversal attempt is denied and logged
- `.env`, `.gitignore`, and `.git` files/directories are explicitly forbidden regardless of path
- Terminal commands that reference `.env` are blocked at the command string level
- All tool calls require a valid `SECRET_TOKEN` bearer token via the authentication middleware
