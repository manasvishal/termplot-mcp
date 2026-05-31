# Claude Code setup

## Add MCP server

```bash
claude mcp add --transport stdio --scope user termplot -- python3 /path/to/termplot-mcp/server.py
```

## Install skill

```bash
mkdir -p ~/.claude/skills/termplot
cp SKILL.md ~/.claude/skills/termplot/
```

## Verify

```bash
claude mcp get termplot
```
