#!/usr/bin/env python3
"""
termplot — Colored terminal plots for AI coding agents.
Primary backend: Python plotext (colored ANSI output)
Fallback backend: Julia UnicodePlots.jl (rich braille/block canvas for complex plots)

MCP server that exposes 10 plotting tools to opencode, Claude Code, Codex, Gemini CLI.
"""

import json
import os
import subprocess
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

HERE = os.path.dirname(os.path.abspath(__file__))
JULIA_RENDERER = os.path.join(HERE, "julia-renderer.jl")
JULIA_BIN = os.environ.get("TERMPLOT_JULIA", "julia")

server = Server("termplot")

# ── backend: Julia / UnicodePlots.jl ────────────────────────────────

def _julia_render(kind: str, data: dict, options: dict) -> str | None:
    payload = {"kind": kind, "data": data, "options": options}
    try:
        proc = subprocess.run(
            [JULIA_BIN, JULIA_RENDERER],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
        return None
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return None

# ── backend: Python / plotext ───────────────────────────────────────

PLOTEXT_KINDS = {"line", "scatter", "bar", "histogram"}

def _plotext_render(kind: str, data: dict, options: dict) -> str | None:
    try:
        import plotext as plt
        plt.clf()
        title = options.get("title", "")
        xlabel = options.get("xlabel", "")
        ylabel = options.get("ylabel", "")
        width = options.get("width", 60)
        height = options.get("height", 15)
        plt.plotsize(width, height)
        if title:
            plt.title(title)
        if xlabel:
            plt.xlabel(xlabel)
        if ylabel:
            plt.ylabel(ylabel)

        if kind == "line":
            plt.plot(data["x"], data["y"])
        elif kind == "scatter":
            plt.scatter(data["x"], data["y"])
        elif kind == "bar":
            labels = data.get("labels")
            values = data["values"]
            if labels:
                plt.bar(labels, values)
            else:
                plt.bar(values)
        elif kind == "histogram":
            bins = data.get("bins", 10)
            plt.hist(data["values"], bins=bins)
        else:
            return None
        return plt.build()
    except ImportError:
        return None

# ── dispatch ────────────────────────────────────────────────────────

def render(kind: str, data: dict, options: dict) -> str:
    if kind in PLOTEXT_KINDS:
        result = _plotext_render(kind, data, options)
        if result:
            return result
        result = _julia_render(kind, data, options)
        if result:
            return result
        return f"Error: could not render {kind} plot."
    result = _julia_render(kind, data, options)
    if result:
        return result
    result = _plotext_render(kind, data, options)
    if result:
        return result
    return f"Error: could not render {kind} plot."

# ── tools ───────────────────────────────────────────────────────────

TOOL_DEFS = [
    Tool(
        name="line_plot",
        description="Create a colored ANSI line plot in the terminal. Provide x and y data arrays.",
        inputSchema={
            "type": "object",
            "properties": {
                "x": {"type": "array", "items": {"type": "number"}, "description": "X-axis values"},
                "y": {"type": "array", "items": {"type": "number"}, "description": "Y-axis values"},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer", "description": "Plot width in characters (default 60)"},
                "height": {"type": "integer", "description": "Plot height in characters (default 15)"},
            },
            "required": ["x", "y"],
        },
    ),
    Tool(
        name="scatter_plot",
        description="Create a colored ANSI scatter plot in the terminal. Provide x and y data arrays.",
        inputSchema={
            "type": "object",
            "properties": {
                "x": {"type": "array", "items": {"type": "number"}},
                "y": {"type": "array", "items": {"type": "number"}},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["x", "y"],
        },
    ),
    Tool(
        name="bar_plot",
        description="Create a colored ANSI bar chart in the terminal. Provide values and optional labels.",
        inputSchema={
            "type": "object",
            "properties": {
                "values": {"type": "array", "items": {"type": "number"}},
                "labels": {"type": "array", "items": {"type": "string"}},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["values"],
        },
    ),
    Tool(
        name="histogram",
        description="Create a colored ANSI histogram in the terminal from a list of values.",
        inputSchema={
            "type": "object",
            "properties": {
                "values": {"type": "array", "items": {"type": "number"}},
                "bins": {"type": "integer"},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["values"],
        },
    ),
    Tool(
        name="box_plot",
        description="Create a box-and-whisker plot. Uses Julia/UnicodePlots backend. groups: list of group names, values: list of lists of numbers.",
        inputSchema={
            "type": "object",
            "properties": {
                "groups": {"type": "array", "items": {"type": "string"}},
                "values": {
                    "type": "array",
                    "items": {"type": "array", "items": {"type": "number"}},
                    "description": "List of value arrays, one per group",
                },
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["groups", "values"],
        },
    ),
    Tool(
        name="heatmap",
        description="Create a 2D heatmap from a matrix (list of lists of numbers). Uses Julia/UnicodePlots backend for rich braille canvas.",
        inputSchema={
            "type": "object",
            "properties": {
                "matrix": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
                "colormap": {"type": "string", "description": "e.g. viridis, thermal, grays"},
            },
            "required": ["matrix"],
        },
    ),
    Tool(
        name="spy_plot",
        description="Create a spy plot (sparse matrix pattern) from I,J,V COO representation. Julia/UnicodePlots backend.",
        inputSchema={
            "type": "object",
            "properties": {
                "I": {"type": "array", "items": {"type": "integer"}, "description": "Row indices (1-based)"},
                "J": {"type": "array", "items": {"type": "integer"}, "description": "Column indices (1-based)"},
                "V": {"type": "array", "items": {"type": "number"}},
                "m": {"type": "integer", "description": "Number of rows"},
                "n": {"type": "integer", "description": "Number of columns"},
                "title": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["I", "J", "V"],
        },
    ),
    Tool(
        name="density_2d",
        description="Create a 2D density plot (heatmap of scattered x,y points). Julia/UnicodePlots backend.",
        inputSchema={
            "type": "object",
            "properties": {
                "x": {"type": "array", "items": {"type": "number"}},
                "y": {"type": "array", "items": {"type": "number"}},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["x", "y"],
        },
    ),
    Tool(
        name="contour_plot",
        description="Create a contour plot from x, y grids and z values matrix. Julia/UnicodePlots backend.",
        inputSchema={
            "type": "object",
            "properties": {
                "x": {"type": "array", "items": {"type": "number"}},
                "y": {"type": "array", "items": {"type": "number"}},
                "z": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}},
                "title": {"type": "string"},
                "xlabel": {"type": "string"},
                "ylabel": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["x", "y", "z"],
        },
    ),
    Tool(
        name="polar_plot",
        description="Create a polar plot from theta and r arrays. Julia/UnicodePlots backend.",
        inputSchema={
            "type": "object",
            "properties": {
                "theta": {"type": "array", "items": {"type": "number"}, "description": "Angles in radians"},
                "r": {"type": "array", "items": {"type": "number"}},
                "title": {"type": "string"},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
            },
            "required": ["theta", "r"],
        },
    ),
]

TOOL_KIND = {
    "line_plot": "line",
    "scatter_plot": "scatter",
    "bar_plot": "bar",
    "histogram": "histogram",
    "box_plot": "boxplot",
    "heatmap": "heatmap",
    "spy_plot": "spy",
    "density_2d": "density",
    "contour_plot": "contour",
    "polar_plot": "polar",
}

# ── handlers ────────────────────────────────────────────────────────

@server.list_tools()
async def list_tools() -> list[Tool]:
    return TOOL_DEFS

@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    kind = TOOL_KIND.get(name)
    if kind is None:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]

    data: dict[str, Any] = {}
    options: dict[str, Any] = {}
    for key, val in arguments.items():
        if key in ("title", "xlabel", "ylabel", "width", "height", "colormap"):
            options[key] = val
        elif key == "bins":
            data["bins"] = val
        else:
            data[key] = val

    result = render(kind, data, options)
    return [TextContent(type="text", text=result)]

# ── entrypoint ──────────────────────────────────────────────────────

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
