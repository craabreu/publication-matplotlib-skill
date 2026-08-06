---
name: publication-matplotlib-skill
description: Use when creating, revising, or reviewing scientific figures in Matplotlib for papers, journal manuscripts, reports, theses, posters, or presentations — whenever a plot must be publication-quality, reproducible, colorblind-safe, and consistently styled across figures. Keywords - matplotlib style sheet, mplstyle, single/double-column figure size, vector PDF/SVG export, multi-panel labels, error bars, uncertainty bands, parity plot, ECDF.
---

# Publication Matplotlib

## Overview

Produce clear, reproducible, publication-ready figures while keeping
figure-specific code focused on the data and scientific message rather than
cosmetic formatting. Use native Matplotlib: apply the bundled style sheets
before creating any figures, use the object-oriented API, and export vector
plus high-resolution raster formats.

## When to use

- Building any figure destined for a paper, report, thesis, poster, or slide.
- Revising a plot to meet journal specifications.
- Reviewing a figure for clarity, honesty, and accessibility.

Skip only for throwaway exploratory plots that will never leave your notebook —
if there is any chance the figure gets shared, saved, or shown to someone
else, apply the skill.

## Non-negotiables

1. **Style comes from the shared style sheets**, not per-figure rcParams. Load
   the base style + one size preset before creating a figure.
2. **Object-oriented API only** — `fig, ax = plt.subplots()`, then methods on
   `ax`/`fig`. No stateful `pyplot` call that draws, labels, or lays out on the
   current figure/axes (`plt.plot`, `plt.xlabel`, `plt.legend`, `plt.suptitle`,
   `plt.tight_layout`); use the `ax`/`fig` method instead. `pyplot` remains fine
   for what has no object equivalent: `plt.subplots`, `plt.style.use`,
   `plt.rcParams`, `plt.close`.
3. **Honest encoding** — never smooth, aggregate, normalize, or drop data
   silently, and treat axis limits that crop data as dropping it: mark what
   falls outside and say so. Never imply uncertainty from a single
   observation; never rely on color alone.
4. **Label everything** — every axis carries quantity and units; legends use
   meaningful names.
5. **Export vector** (PDF/SVG) for manuscripts; PNG for review. No `plt.show()`
   in batch scripts.
6. **Verify visually** at final physical size before claiming done.

## Quick start

```python
from publication_plotting import (
    use_publication_style, label_panels, save_publication_figure,
)
import matplotlib.pyplot as plt

use_publication_style(preset="double")        # "single" | "double" | "poster" | "slide" | None

fig, ax = plt.subplots()
ax.plot(x, y, label="Model")
ax.set(xlabel="Time (ns)", ylabel="Free energy (kcal mol$^{-1}$)")
ax.legend()

save_publication_figure(fig, "figures/figure_2", close=True)   # writes .pdf and .png
```

Run `python examples/example_plot.py` for a complete two-panel example.

## Quick reference

| Task | Do this |
|------|---------|
| Apply style | `use_publication_style(preset="single" \| "double" \| "poster" \| "slide")` |
| Poster / slide | `preset="poster"` or `"slide"` — enlarges type and strokes too |
| Open (unboxed) axes | `use_publication_style(..., box=False)` — removes top/right spines+ticks |
| Add a light grid | `use_publication_style(..., grid=True)` |
| Exact journal / region size | `use_publication_style(preset=None, figsize=(w, h))` |
| Panel labels (a, b, c) | `label_panels(axs)` (use `labels="upper"` for A, B, C) |
| Save figure | `save_publication_figure(fig, "figures/fig", close=True)` |
| Add editable SVG | `save_publication_figure(fig, stem, formats=("pdf", "svg", "png"))` |
| Distributions | box/violin/ECDF/histogram, not bars |
| Rasterize dense scatter | `ax.scatter(x, y, s=3, rasterized=True)` |
| Two series | distinct color **and** marker/linestyle |

## Bundled resources

- `styles/publication.mplstyle` — typography, strokes, ticks, legends, an
  Okabe–Ito colorblind-safe color cycle, editable-vector export, constrained
  layout.
- `styles/single-column.mplstyle`, `styles/double-column.mplstyle` — manuscript
  figure dimensions; applied after the base style to override its size.
- `styles/poster.mplstyle`, `styles/slide.mplstyle` — presets for posters and
  16:9 presentation slides; enlarge type, line widths, and markers for viewing
  at a distance in addition to setting a larger canvas.
- `styles/unboxed.mplstyle`, `styles/grid.mplstyle` — optional overlays applied
  by `box=False` / `grid=True`. Axes are **boxed on four sides with no grid by
  default**; these opt into an open frame or a light background grid.
- `helpers/publication_plotting.py` — `use_publication_style`, `label_panels`,
  `save_publication_figure`. Locates `styles/` relative to itself, so it works
  whether copied as `helpers/` + `styles/` or into a project package.
- `examples/example_plot.py` — minimal end-to-end example.

When adding this to a project, copy `styles/` and
`helpers/publication_plotting.py` into a stable location such as `plotting/`.
Do not duplicate rcParams inside every plotting script.

## Deeper guidance

- `references/workflow.md` — the full 9-step workflow: data inspection,
  encoding choices, semantic formatting, multi-panel layout, uncertainty,
  reproducible export, and the verification/completion checklist. **Read before
  building a non-trivial or multi-panel figure, or when reviewing a plot.**
- `references/recipes.md` — copy-paste patterns: line + observations, mean with
  interval, error bars, parity, ECDF, heatmap, and optional SciencePlots
  compatibility.

## Improving this skill

This skill lives in a git repo, so improvements can be contributed back.

While revising a figure, note candidate improvements but hold them silently —
not even a "I could ask about this later", which drags the question into the
middle of the work anyway. **Once the user has confirmed the finished
figure is right**, review what changed: if anything is a *general*
improvement — a new default, standing rule, or reusable recipe — rather than
specific to the figure at hand, ask once, in a single consolidated question,
whether to add it to the skill. This skill is installed and live, so edits to
it change every future project's defaults: make them only on an explicit yes,
and land them through a pull request rather than a commit on `main`.

**Read `references/contributing.md` before making any change to the skill
itself.**

## References

- Matplotlib style API: https://matplotlib.org/stable/api/style_api.html
- rcParams / customizing: https://matplotlib.org/stable/users/explain/customizing.html
- Constrained layout: https://matplotlib.org/stable/users/explain/axes/constrainedlayout_guide.html
- Okabe–Ito palette: https://jfly.uni-koeln.de/color/
- SciencePlots: https://github.com/garrettj403/SciencePlots
