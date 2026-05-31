# termplot-mcp

Colored terminal plots for AI coding agents. An MCP server that gives AI tools (opencode, Claude Code, Codex, Gemini CLI) the ability to generate ANSI-colored and Unicode-braille plots directly in your terminal.

```
  ⠀⠀⠀⠀⠀⠀⠀sin(x)⠀⠀⠀⠀⠀     ┌──────────────────┐
  ┌─────────────────────────┐    A ┤■■■■■■ 5
1 │⠀⠤⠔⠒⠊⠉⠉⠉⠑⠒⠢⠤⡀⠀⠀│    B ┤■■■■■■■■■■■■■■ 13
  │⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠑⡄│    C ┤■■■■ 4
  │⠤⠤⠤⠤⠤⠤⠤⠤⠔⠒⠒⠉⠁│    └──────────────────┘
-1│⠀⠀⠀⠀⠀⠀⡠⠔⠊⠁⠀│
  └─────────────────────────┘     plotext (colored ANSI)
  ⠀0⠀⠀⠀⠀⠀⠀⠀⠀7⠀
  UnicodePlots.jl (braille)
```

## How it works

```
AI agent asks to "plot this data"
        │
        ▼
  termplot MCP server
        │
  ┌─────┴─────┐
  ▼           ▼
plotext    UnicodePlots.jl
(colored)  (braille canvas)
```

- **Primary**: Python `plotext` — colored ANSI output for line, scatter, bar, histogram
- **Fallback**: Julia `UnicodePlots.jl` — braille/block canvas for contour, polar, boxplot, heatmap, spy, density

## Install

```bash
git clone https://github.com/YOU/termplot-mcp.git
cd termplot-mcp
pip install mcp plotext
```

Optional — for richer plots (contour, polar, surface):
```bash
julia -e 'using Pkg; Pkg.add(["UnicodePlots", "JSON", "SparseArrays"])'
```

## Connect to your AI tool

### opencode

Add to `~/.config/opencode/opencode.jsonc`:

```json
{
  "mcp": {
    "termplot": {
      "type": "local",
      "command": ["python3", "/path/to/termplot-mcp/server.py"],
      "enabled": true
    }
  }
}
```

### Claude Code

```bash
claude mcp add --transport stdio --scope user termplot -- python3 /path/to/termplot-mcp/server.py
```

### Codex (OpenAI)

Add to `.codex.json` or `~/.codex.json`:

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

### Gemini CLI

```bash
gemini mcp add termplot -- python3 /path/to/termplot-mcp/server.py
```

## Using the skill

Copy `SKILL.md` to your skills directory so the AI knows when and how to use the tools:

```bash
# opencode
mkdir -p ~/.config/opencode/skills/termplot
cp SKILL.md ~/.config/opencode/skills/termplot/

# Claude Code + opencode (cross-tool)
mkdir -p ~/.claude/skills/termplot
cp SKILL.md ~/.claude/skills/termplot/
```

## Available tools

| Tool | Description | Backend |
|------|-------------|---------|
| `line_plot` | Line/path plots | plotext |
| `scatter_plot` | Scatter/dot plots | plotext |
| `bar_plot` | Bar charts | plotext |
| `histogram` | Distribution histograms | plotext |
| `box_plot` | Box-and-whisker | Julia |
| `heatmap` | 2D intensity maps | Julia |
| `spy_plot` | Sparse matrix spy | Julia |
| `density_2d` | 2D point density | Julia |
| `contour_plot` | Contour lines | Julia |
| `polar_plot` | Polar coordinates | Julia |

All tools take optional `title`, `xlabel`, `ylabel`, `width` (default 60), `height` (default 15).

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TERMPLOT_JULIA` | `julia` | Path to Julia binary |

## License

MIT
