# Plot recipes

Copy-paste starting points. All assume the publication style is already loaded
(`use_publication_style(...)`) and use the object-oriented API.

## Line with observations

`scatter` does not advance the color cycle, so give the two series distinct
colors *and* markers.

```python
colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
fig, ax = plt.subplots()
ax.plot(x_model, y_model, color=colors[0], label="Model")
ax.scatter(x_obs, y_obs, color=colors[1], marker="o", label="Experiment", zorder=3)
ax.set(xlabel="Time (ns)", ylabel="Observable")
ax.legend()
```

## Mean with interval

```python
fig, ax = plt.subplots()
ax.plot(x, mean, label="Mean")
ax.fill_between(x, lower, upper, alpha=0.25, linewidth=0, label="95% interval")
ax.set(xlabel="Epoch", ylabel="Validation loss")
ax.legend()
```

## Error bars (symmetric or asymmetric)

```python
fig, ax = plt.subplots()
ax.errorbar(x, y, yerr=sigma, fmt="o", capsize=2, label="Measurement")   # symmetric
# asymmetric: yerr = np.vstack([lower_err, upper_err])  # shape (2, N)
ax.set(xlabel="Concentration (mM)", ylabel="Rate (s$^{-1}$)")
ax.legend()
```

## Parity plot

```python
fig, ax = plt.subplots()
ax.scatter(reference, prediction, alpha=0.7)
low = min(reference.min(), prediction.min())
high = max(reference.max(), prediction.max())
ax.plot([low, high], [low, high], linestyle="--", color="0.4", label="Identity")
ax.set(
    xlim=(low, high), ylim=(low, high), aspect="equal",
    xlabel="Reference (kcal mol$^{-1}$)",
    ylabel="Prediction (kcal mol$^{-1}$)",
)
ax.legend()
```

## Distribution comparison (ECDF)

```python
fig, ax = plt.subplots()
ax.ecdf(values_a, label="Method A")
ax.ecdf(values_b, label="Method B")
ax.set(xlabel="Absolute error (kcal mol$^{-1}$)", ylabel="Cumulative fraction")
ax.legend()
```

If the installed Matplotlib lacks `Axes.ecdf` (added in 3.8), compute the ECDF
explicitly rather than adding a plotting dependency:

```python
xs = np.sort(values_a)
ys = np.arange(1, xs.size + 1) / xs.size
ax.step(xs, ys, where="post", label="Method A")
```

## Heatmap with labeled colorbar

```python
fig, ax = plt.subplots()
im = ax.imshow(matrix, aspect="auto", cmap="viridis")
cbar = fig.colorbar(im, ax=ax)
cbar.set_label("Correlation")
ax.set(xlabel="Feature", ylabel="Sample")
```

## Optional SciencePlots compatibility

Do not require SciencePlots by default. If the project already depends on it or
the user asks for a named journal preset, layer it *before* the project style so
local accessibility, typography, and export choices remain authoritative:

```python
import scienceplots  # noqa: F401
import matplotlib.pyplot as plt

plt.style.use([
    "science", "no-latex",                  # keep no-latex to avoid a LaTeX runtime
    STYLE_DIR / "publication.mplstyle",
    STYLE_DIR / "single-column.mplstyle",
])
```

Do not silently introduce a LaTeX runtime dependency.
