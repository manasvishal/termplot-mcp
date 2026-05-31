# Codex (OpenAI) setup

## Add MCP server

Add to `.codex.json` (project) or `~/.codex.json` (global):

```json
{
  "mcpServers": {
    "termplot": {
      "command": "python3",
      "args": ["/path/to/termplot-mcp/server.py"]
    }
  }
}
```

## Install skill

Copy the skill to any directory scanned by Codex for instructions.
