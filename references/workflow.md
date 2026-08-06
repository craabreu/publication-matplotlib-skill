# Publication figure workflow

Detailed workflow behind the core rules in `SKILL.md`. Read this when a figure
is non-trivial, when reviewing someone else's plot, or when a decision below is
not obvious.

## 1. Inspect the data and intended use

Before plotting, determine:

- the scientific question the figure should answer;
- the variables, units, categories, and ordering;
- whether uncertainty represents standard deviation, standard error,
  confidence intervals, quantiles, or replicate variation;
- the target medium: single-column paper, double-column paper, poster, slide,
  or notebook;
- any journal-specific dimensions or font requirements.

Match the preset to the medium:

- `single` — one compact manuscript panel;
- `double` — multi-panel or label-heavy manuscript figure;
- `poster` — a panel on a printed poster (larger type and strokes);
- `slide` — a 16:9 presentation figure (type sized for projection).

For an exact journal width or slide region, pass `figsize=(w, h)` to
`use_publication_style` rather than editing a style sheet.

## 2. Use a project-local plotting style

Load the base publication style and (optionally) one size preset before
creating the figure. Prefer the helper:

```python
from publication_plotting import use_publication_style

use_publication_style(preset="double")                 # base + double-column
use_publication_style(preset="single")                 # base + single-column
use_publication_style(preset="poster")                 # base + poster (large type)
use_publication_style(preset="slide")                  # base + 16:9 slide
use_publication_style(preset=None, figsize=(3.4, 2.6)) # base + exact size
```

Axes are **boxed on four sides with mirrored ticks and no grid by default**.
Toggle those per call:

```python
use_publication_style(preset="single", box=False)  # open, L-shaped frame
use_publication_style(preset="single", grid=True)   # light major grid behind data
```

(`column=` still works as an alias for `preset=`.)

Or apply the style sheets directly. They are applied first to last, so the size
preset intentionally overrides the base figure dimensions:

```python
from pathlib import Path
import matplotlib.pyplot as plt

STYLE_DIR = Path(__file__).resolve().parents[1] / "plotting" / "styles"
plt.style.use([
    STYLE_DIR / "publication.mplstyle",
    STYLE_DIR / "double-column.mplstyle",
])
```

Never duplicate rcParams (fonts, line widths, DPI, color cycle) inside
individual plotting scripts. Keep styling in the shared style sheets.

## 3. Use Matplotlib's object-oriented API

Create and modify figures through `Figure` and `Axes` objects:

```python
fig, ax = plt.subplots()
ax.plot(x, y)
ax.set(xlabel="Time (ns)", ylabel="Free energy (kcal mol$^{-1}$)")
```

The rule is about what the call *does*, not which module it comes from: avoid
any `pyplot` function that draws, labels, or lays out on the implicit current
figure or axes — `plt.plot`, `plt.xlabel`, `plt.legend`, `plt.suptitle`,
`plt.tight_layout`, `plt.xlim` — because it silently depends on which figure
happens to be current. Reach for the `ax`/`fig` method instead
(`fig.suptitle`, `ax.set_xlim`). `pyplot` entry points with no object
equivalent stay fine: `plt.subplots`, `plt.style.use`, `plt.rcParams`,
`plt.close`.

Return the `Figure` from reusable plotting functions:

```python
def make_figure(data) -> matplotlib.figure.Figure:
    fig, ax = plt.subplots()
    # Plot data and add figure-specific labels or annotations.
    return fig
```

## 4. Choose an honest visual encoding

- Use line plots only when the x-axis has meaningful order or continuity.
- Use scatter plots for relationships and individual observations.
- Use bars for discrete comparisons, not continuous trends or distributions.
- Prefer dot plots, box plots, violin plots, ECDFs, or histograms over bars for
  distributions.
- Show raw observations when sample size permits.
- Use heatmaps for matrices, with a labeled colorbar and a perceptually uniform
  colormap (`viridis`, `cividis`, `magma`).
- Avoid pie charts, 3D effects, broken axes, and dual y-axes unless the user
  explicitly requires them and the choice is scientifically justified.
- Do not connect independent categories with lines.
- Do not smooth, interpolate, aggregate, normalize, or omit data without making
  the transformation explicit in code and figure documentation.

### Axis limits are a form of data selection

Cropping the axes to exclude outliers is frequently the right call — one
distant point can compress everything that matters into a thin band. But
limits that cut data are a silent omission unless the reader can tell it
happened, and a user asking for tighter limits is not the same as a user
asking to hide a point. They usually want the bulk of the data legible and
have not thought about what falls off the edge.

The ordinary case is not either pole: it is a bare "crop the y-axis to -5 to
5" that happens to clip a point, with nothing said about the point at all.
Silence there is not permission to drop it. Carry out the crop as asked — it
is their figure and the request is usually right — and apply the steps below
anyway, then say what happened in one sentence. Ask first only when marking
the excluded data is itself in tension with the request (for example, the
user asked for a clean axis with no annotations); otherwise just do it and
report.

When the requested limits would exclude data:

- keep every reported statistic consistent with what is drawn, or label which
  set it refers to — an "n = 49" annotation beside 48 visible points is wrong
  either way;
- mark what is excluded instead of dropping it silently: a marker pinned at
  the axis edge with an arrow, an inset at full range, or a companion panel;
- tell the user, in one sentence, what fell outside and how it is indicated.

"Limits set to -12 to -2; one point at -15.8 is off-scale, marked with an
arrow at the lower edge, and excluded from the fit statistics" costs a line
and keeps the figure honest. Silently cropping costs the reader the ability
to know it happened.

## 5. Keep formatting semantic and minimal

The style sheets already configure fonts, ticks, spines, line widths, color
cycle, legends, and exports. Add manual formatting only when it conveys
information or solves a figure-specific issue.

Always:

- label every axis with the quantity and units;
- use meaningful legend labels rather than variable names;
- preserve meaningful category order;
- specify uncertainty in the caption or accompanying text;
- annotate thresholds or reference values only when they support the argument;
- use log scaling only when appropriate, handling zero/negative values
  explicitly.

Avoid:

- manually setting fonts, line widths, tick sizes, spine visibility, DPI, or
  color cycles in individual scripts;
- titles that repeat the manuscript caption;
- legends that cover data;
- excessive decimal places;
- rainbow/jet colormaps;
- relying on color alone to distinguish critical series.

For multiple important series, combine color with markers, line styles, direct
labels, or separate panels. Note that `ax.scatter` does not advance the color
cycle — set its color explicitly when combining it with `ax.plot`.

## 6. Handle multi-panel figures consistently

Use shared axes only when scales and quantities are genuinely comparable:

```python
fig, axs = plt.subplots(2, 2, sharex="col", sharey="row")
```

Add panel labels with the helper rather than repeating positioning code:

```python
from publication_plotting import label_panels

label_panels(axs)                 # a, b, c, ... (journal default)
label_panels(axs, labels="upper") # A, B, C, ...
```

Remove unused axes explicitly with `fig.delaxes(axs[-1, -1])`. Do not force all
panels to share limits when that hides meaningful variation; when limits differ,
make the difference obvious through ticks and labels.

## 7. Represent uncertainty correctly

Match the plot to the available uncertainty information:

- replicate observations: show individual points when practical;
- symmetric uncertainty: `ax.errorbar` or a translucent band;
- asymmetric intervals: pass a `2 × N` error array;
- model ensembles or trajectories: show a central statistic and a clearly
  defined interval (see the mean-with-interval recipe);
- paired observations: preserve pairing visually when it matters.

Never imply uncertainty from a single observation. Do not use standard error or
confidence intervals without knowing how they were calculated.

## 8. Export reproducibly

```python
from publication_plotting import save_publication_figure

save_publication_figure(fig, "figures/figure_2")            # pdf + png
save_publication_figure(fig, "figures/figure_2",
                        formats=("pdf", "svg", "png"))       # add editable svg
```

The helper creates parent directories and writes each requested format. Prefer
vector output (PDF/SVG) for lines, text, markers, and diagrams. Rasterize only
dense artists while keeping vector axes and text:

```python
ax.scatter(x, y, s=3, rasterized=True)
```

Do not call `plt.show()` in batch scripts. Pass `close=True` (or call
`plt.close(fig)`) when generating many figures.

## 9. Verify every figure

Before completion, inspect the rendered output at its final physical size and
check:

- labels, units, symbols, and legends are correct;
- no elements overlap or are clipped;
- font and marker sizes remain readable at manuscript scale;
- color distinctions survive grayscale and color-vision deficiencies;
- uncertainty is visible and described correctly;
- axis limits do not mislead, and any data they exclude is marked and
  reported rather than silently cropped;
- all panels follow the same visual conventions;
- PDF/SVG text remains selectable where practical;
- no warnings were emitted during plotting or saving.

When possible, open the generated PNG and inspect it rather than trusting code
alone.

## Completion criteria

A plotting task is complete only when:

- the script executes without warnings or errors;
- the figure answers the stated scientific question;
- labels and units are complete;
- styling comes primarily from the shared style sheets;
- output dimensions suit the target medium;
- vector and review formats are saved when appropriate;
- the rendered figure has been visually inspected;
- generated files and the command to reproduce them are reported clearly.
