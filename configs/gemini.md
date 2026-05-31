# Gemini CLI setup

## Add MCP server

```bash
gemini mcp add termplot -- python3 /path/to/termplot-mcp/server.py
```

## Install skill

```bash
mkdir -p ~/.gemini/skills/termplot
cp SKILL.md ~/.gemini/skills/termplot/
```

## Verify

```bash
gemini mcp list
```
