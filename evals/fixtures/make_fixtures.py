"""Generate the small synthetic datasets the eval prompts refer to.

Standard library only, seeded, so the fixtures are reproducible and the eval
runs differ only in the agent's behavior. Run from anywhere:

    python evals/fixtures/make_fixtures.py
"""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent


def md_energies(rng: random.Random) -> None:
    """Equilibrating MD energy trace with a growing-then-shrinking error."""
    rows = []
    for i in range(200):
        t = i * 0.05
        energy = -1250.0 + 40.0 * math.exp(-t / 2.5) + rng.gauss(0, 1.5)
        err = 2.0 + 6.0 * math.exp(-t / 4.0)
        rows.append((f"{t:.3f}", f"{energy:.4f}", f"{err:.4f}"))
    _write("md_energies.csv", ["time_ns", "energy_kcal", "energy_err"], rows)


def binding_affinities(rng: random.Random) -> None:
    """Predicted vs experimental binding free energies, with one outlier."""
    rows = []
    for i in range(48):
        exp = rng.uniform(-11.5, -3.0)
        pred = exp + rng.gauss(0, 0.9)
        rows.append((f"ligand_{i + 1:02d}", f"{exp:.3f}", f"{pred:.3f}"))
    rows.append(("ligand_49", "-4.100", "-15.800"))  # outlier the user mentions
    _write(
        "binding_affinities.csv",
        ["ligand", "experimental_kcal", "predicted_kcal"],
        rows,
    )


def rdf_data(rng: random.Random) -> None:
    """Radial distribution function plus its running coordination number."""
    rows = []
    coordination = 0.0
    dr = 0.02
    rho = 0.033  # atoms per cubic angstrom, roughly liquid water
    for i in range(1, 401):
        r = i * dr
        g = (
            2.9 * math.exp(-((r - 2.8) ** 2) / 0.08)
            + 1.15 * math.exp(-((r - 4.5) ** 2) / 0.5)
            + (1.0 if r > 2.4 else 0.0)
        )
        g = max(0.0, g + rng.gauss(0, 0.02))
        coordination += 4 * math.pi * rho * r**2 * g * dr
        rows.append((f"{r:.3f}", f"{g:.4f}", f"{coordination:.4f}"))
    _write("rdf_data.csv", ["r_angstrom", "g_r", "coordination_number"], rows)


def _write(name: str, header: list[str], rows: list[tuple]) -> None:
    path = HERE / name
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


if __name__ == "__main__":
    md_energies(random.Random(0))
    binding_affinities(random.Random(1))
    rdf_data(random.Random(2))
