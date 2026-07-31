"""End-to-end example using the bundled publication style.

Produces a two-panel, double-column figure that exercises the whole toolkit:
``use_publication_style`` (styling + size), distinct color+marker encodings,
an uncertainty band, ``label_panels``, and ``save_publication_figure``.

Run from the skill directory:

    python examples/example_plot.py
"""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import numpy as np

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "helpers"))

from publication_plotting import (  # noqa: E402
    label_panels,
    save_publication_figure,
    use_publication_style,
)


def make_figure() -> Figure:
    rng = np.random.default_rng(20260731)

    # Panel A: a reference curve with independent observations.
    x = np.linspace(0.0, 10.0, 200)
    obs_x = np.linspace(0.4, 9.6, 24)
    obs_y = np.sin(obs_x) + rng.normal(scale=0.12, size=obs_x.size)

    # Panel B: a mean trajectory with a 95% interval from replicate runs.
    t = np.linspace(0.0, 10.0, 120)
    replicates = np.exp(-t / 4.0)[None, :] + rng.normal(scale=0.05, size=(40, t.size))
    mean = replicates.mean(axis=0)
    lo, hi = np.quantile(replicates, [0.025, 0.975], axis=0)

    fig, (ax_a, ax_b) = plt.subplots(1, 2)

    # ``scatter`` does not advance the color cycle, so set colors explicitly:
    # distinct color AND marker means the two series never rely on color alone.
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    ax_a.plot(x, np.sin(x), color=colors[0], label="Reference")
    ax_a.scatter(obs_x, obs_y, color=colors[1], marker="o", label="Observations", zorder=3)
    ax_a.set(xlabel="Time (ns)", ylabel="Observable")
    ax_a.legend()

    ax_b.plot(t, mean, label="Mean")
    ax_b.fill_between(t, lo, hi, alpha=0.25, linewidth=0, label="95% interval")
    ax_b.set(xlabel="Time (ns)", ylabel="Decay")
    ax_b.legend()

    label_panels((ax_a, ax_b))
    return fig


def main() -> None:
    use_publication_style(preset="double")
    fig = make_figure()
    outputs = save_publication_figure(
        fig, SKILL_DIR / "examples" / "example_output", close=True
    )
    print("Wrote:", ", ".join(str(p) for p in outputs))


if __name__ == "__main__":
    main()
