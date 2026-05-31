---
name: termplot
description: Use when the user asks to plot, chart, graph, or visualize data in the terminal. Create line plots, scatter plots, bar charts, histograms, box plots, heatmaps, spy plots, density plots, contour plots, or polar plots as colored ANSI/Unicode art. Also use when data analysis benefits from a quick visual.
---

# Terminal Plots (termplot)

Generate rich terminal-based plots via the **termplot** MCP server.

- **Primary (colored ANSI):** Python `plotext` for line, scatter, bar, histogram
- **Secondary (braille canvas):** Julia `UnicodePlots.jl` for contour, polar, boxplot, heatmap, spy, density

## Available MCP Tools

| Tool | Use for | Backend |
|------|---------|---------|
| `line_plot` | Line/path plots | plotext (colored) |
| `scatter_plot` | Scatter/dot plots | plotext (colored) |
| `bar_plot` | Bar charts | plotext (colored) |
| `histogram` | Distribution histograms | plotext (colored) |
| `box_plot` | Box-and-whisker | Julia |
| `heatmap` | 2D intensity maps | Julia |
| `spy_plot` | Sparse matrix pattern | Julia |
| `density_2d` | 2D point density | Julia |
| `contour_plot` | Contour lines | Julia |
| `polar_plot` | Polar coordinates | Julia |

All tools accept optional: `title`, `xlabel`, `ylabel`, `width` (default 60), `height` (default 15).

## Best Practices

1. **Keep data small**: Terminal plots are best with <100 points. Downsample large datasets.
2. **Set width/height**: Adjust `width` and `height` for the terminal. Typical: width 40-80, height 8-20.
3. **Use descriptive titles/labels**: Always set `title`, `xlabel`, `ylabel` for clarity.
4. **Choose the right plot type**:
   - Trends over time → `line_plot`
   - Discrete categories → `bar_plot`
   - Distribution shape → `histogram`
   - Comparing distributions → `box_plot`
   - 2D relationship → `scatter_plot` or `density_2d`
   - 2D grid data → `heatmap` or `contour_plot`
5. **Display the output**: After calling the tool, present the plot text to the user as-is.

## Fallback (no MCP available)

If the termplot MCP server is not available, generate plots by writing scripts:

**Julia (UnicodePlots.jl):**
```julia
using UnicodePlots
p = lineplot(x, y; title="My Plot", xlabel="x", ylabel="y", width=50, height=12)
println(p)
```

**Python (plotext, colored ANSI):**
```python
import plotext as plt
plt.plot(x, y)
plt.title("My Plot")
plt.xlabel("x")
plt.ylabel("y")
plt.plotsize(50, 12)
plt.show()
```
