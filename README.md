# Publication Matplotlib — Claude Code Agent Skill

Create consistent, publication-quality scientific figures with native
Matplotlib style sheets and minimal per-figure formatting. The agent
instructions live in `SKILL.md`; detailed guidance is in `references/`.

## Install from GitHub

Clone directly into your Claude Code skills directory. The target folder must be
named `publication-matplotlib-skill` to match the skill `name` in `SKILL.md`
(a plain `git clone` already produces that name, so no renaming is needed):

```bash
# Personal (all projects)
git clone https://github.com/craabreu/publication-matplotlib-skill \
    ~/.claude/skills/publication-matplotlib-skill

# Project-scoped (this repo only)
git clone https://github.com/craabreu/publication-matplotlib-skill \
    .claude/skills/publication-matplotlib-skill
```

Then start a new Claude Code session and verify with `/skills`. See below for
copying from a local checkout instead.

## Install as a Claude Code skill

A skill is a folder containing `SKILL.md`. Install it for your user account
(available in every project) or for a single project.

**Personal (all projects):**

```bash
mkdir -p ~/.claude/skills/publication-matplotlib-skill
cp -R ./* ~/.claude/skills/publication-matplotlib-skill/
```

**Project-scoped (this repo only), checked in for your team:**

```bash
mkdir -p .claude/skills/publication-matplotlib-skill
cp -R ./* .claude/skills/publication-matplotlib-skill/
```

The folder name must match the skill `name` in `SKILL.md`
(`publication-matplotlib-skill`). Restart Claude Code (or start a new session) and it
will pick up the skill automatically; Claude reads `SKILL.md`'s `description` to
decide when to apply it. Verify with `/skills` or by asking Claude to list
available skills.

## Use it directly in a project (no skill install)

Copy the runnable pieces into a stable location such as `plotting/`:

```bash
cp -R styles helpers/publication_plotting.py your_project/plotting/
```

Then import from your plotting scripts:

```python
from plotting.publication_plotting import (
    use_publication_style, label_panels, save_publication_figure,
)
```

`publication_plotting.py` finds the `styles/` directory relative to itself, so
either the `helpers/` + `styles/` layout or a flattened `plotting/` package
works.

## Requirements

- Python 3.9+
- `matplotlib` (>= 3.8 for `Axes.ecdf`), `numpy`

## Run the example

```bash
python examples/example_plot.py
```

Writes `examples/example_output.pdf` and `.png` — a two-panel, double-column
figure demonstrating the styling, distinct color+marker encoding, an
uncertainty band, panel labels, and multi-format export.

## Contributing

Pull requests are welcome. When a figure change you ask for turns out to be a
general improvement — a new default, a standing rule, or a reusable recipe —
Claude will offer, once the figure is finished, to fold it into the skill and
open a PR on your behalf. Nothing is committed without your approval, and the
change lands on `main` only when you merge it. The full procedure is in
[`references/contributing.md`](references/contributing.md).

## License

MIT — see [`LICENSE`](LICENSE).
