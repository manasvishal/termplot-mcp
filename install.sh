#!/usr/bin/env bash
set -e

echo "=== termplot-mcp installer ==="
echo ""

# Python deps
echo "[1/3] Installing Python dependencies (mcp, plotext)..."
pip install mcp plotext 2>&1 | tail -1

# Check for Julia (optional)
if command -v julia &>/dev/null; then
    echo "[2/3] Julia found — installing UnicodePlots.jl, JSON, SparseArrays..."
    julia -e 'using Pkg; Pkg.add(["UnicodePlots", "JSON", "SparseArrays"])' 2>&1 | tail -3
else
    echo "[2/3] Julia not found — skipping. Install Julia for contour/polar/boxplot support."
fi

# Skill
echo "[3/3] Installing skill to ~/.claude/skills/ (Claude Code + opencode)..."
mkdir -p ~/.claude/skills/termplot
cp "$(dirname "$0")/SKILL.md" ~/.claude/skills/termplot/

echo ""
echo "Done. Now configure your AI tool:"
echo ""
echo "  opencode:   add MCP entry to ~/.config/opencode/opencode.jsonc (see configs/opencode.json)"
echo "  Claude Code: claude mcp add --transport stdio --scope user termplot -- python3 $(dirname "$0")/server.py"
echo "  Codex:       add to .codex.json (see configs/codex.md)"
echo "  Gemini CLI:  gemini mcp add termplot -- python3 $(dirname "$0")/server.py"
echo ""
echo "Then restart your AI tool and ask it to plot something."
