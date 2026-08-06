# Contributing improvements back to this skill

This skill is a git repository. Feedback the user gives while revising a
figure is often a durable improvement to the skill's defaults, not a one-off.
This file describes how to capture it: edit the skill, branch, push, and open
a pull request so the user reviews the change instead of finding their
installed skill silently rewritten.

## When this applies

Two conditions, both required.

### Timing — the user has confirmed the figure is right

The workflow already ends by presenting the rendered figure for inspection
(`workflow.md` step 9). That handoff is the anchor: the moment the user
confirms the figure is right — "looks good", "that's it", or simply asks for
nothing further — is the moment to consider a contribution. Do not invent an
extra "are you happy with it?" question purely to unlock the offer; the check
belongs to the figure, and the contribution rides along behind it.

Hold the offer while revisions are still in flight — not at the moment a change
is requested, not between rounds of tweaks. Interrupting mid-task derails the
work and risks proposing something the user reverses two turns later.

Hold it *silently*. Announcing that you will ask later — "once you've confirmed
the figure I can offer to make this a skill default" — puts the question in
front of the user in the middle of the work, which is the cost the wait was
meant to avoid, and it stakes out a position on a change they may still drop.
Note the candidate to yourself and say nothing until the figure is settled.

If the user's reaction is ambiguous, stay silent. A missed contribution costs
nothing; they can always say "add that to the skill" later.

### Substance — something in the session generalizes

While working, silently note candidate changes as they occur, but do not raise
them. At completion, review the accumulated changes and keep only those that
are **both**:

- still present in the final figure — a change the user later reversed is
  dropped, and one that was refined is proposed only in its final form; and
- generalizable.

Generalizable: a new default (a style sheet value, a `use_publication_style`
behavior), a standing rule ("always X"), a new plot recipe, or a correction to
existing guidance. Not generalizable: anything naming a specific dataset,
figure, series, axis range, or file.

This test is about **form, not merit**. It asks whether the change is stated
as a general rule or as a fact about one figure — not whether it would be a
good default for everyone. That second judgment is the user's, and they make
it twice: when they answer the offer, and again when they merge the pull
request. Do not pre-empt either by filtering out changes you personally judge
too opinionated; a candidate that clears the form test gets surfaced.

- "drop the top/right spines on all my figures" → general rule → candidate
- "make the model curve red in figure 3" → about one figure → ignore
- "panel labels should be A, B, C not a, b, c" → general rule → candidate
- "always use viridis for my heatmaps" → general rule → candidate, even
  though reasonable people would pick a different default; that call is the
  user's to make at the offer, not yours to make by staying silent

Consolidate the surviving candidates into **one** offer and **one** pull
request — not one per change.

The user's actual plot request is always carried out first and in full. The
skill contribution is a separate, optional follow-up: a "no" or a non-answer
changes nothing about the delivered figure.

## Preflight

Run these before editing anything, so a missing prerequisite never leaves the
skill half-modified.

1. Resolve the skill directory — the directory containing `SKILL.md`. Use
   `git -C <skill-dir>` for every command below — the user's own project is
   almost certainly a different repository, and `cd` makes it easy to commit
   into the wrong one.
2. `git -C <skill-dir> rev-parse --show-toplevel`. If it is not a repository,
   the skill was installed by copying (see `README.md`). Say so, show the user
   the exact edit you would have made, and stop.
3. `git -C <skill-dir> remote get-url origin` — a remote is needed to open a
   pull request against.
4. `gh --version` and `gh auth status`. If either fails, stop and tell the
   user to install and authenticate the GitHub CLI, suggesting they run it in
   session with the `!` prefix: `! sudo apt install gh` (or `! brew install
   gh`), then `! gh auth login`. Stop here rather than editing the skill and
   leaving the change stranded on an unpushed branch the user has to clean up.
5. `git -C <skill-dir> status --porcelain`. If the tree is dirty, report the
   dirty files and ask before proceeding; never sweep unrelated changes into
   the commit.
6. Branch before committing. This skill is installed and live: a commit on
   `main` changes the user's plotting defaults immediately, in every project,
   without them having reviewed it. A branch plus a pull request keeps that
   decision theirs.

## Ask before acting

Ask once, after the work is done, listing the surviving candidates so the user
sees exactly what would be contributed:

> Now that this figure is settled — these changes look like general
> improvements to the plotting skill rather than one-offs:
> • open (unboxed) axes by default
> • uppercase panel labels
> Want me to add them to the skill and open a PR?

If the user accepts only some of them, contribute only those. If they decline,
do not raise it again in this session. Nothing about the decline is recorded
anywhere the skill can see, so it is not remembered across sessions either —
if the same kind of change comes up again in a future session, treat it as a
fresh candidate rather than assuming an earlier "no" still applies.

## Choose the target file

| Kind of change | Target |
|----------------|--------|
| Color cycle, fonts, ticks, spines, savefig defaults | `styles/publication.mplstyle` |
| Figure dimensions for a size preset | `styles/<preset>.mplstyle` |
| New opt-in overlay | new `styles/<name>.mplstyle` + a flag in `use_publication_style` |
| Behavior or signature of a helper | `helpers/publication_plotting.py` |
| New plot pattern | `references/recipes.md` |
| A rule about how figures are made | `references/workflow.md`, in the matching numbered step |
| A rule important enough to be always-on | `SKILL.md`, "Non-negotiables" or "Quick reference" |

Prefer the deepest file that fully expresses the change. Touch `SKILL.md` only
when the change alters something already stated there, or is a new absolute;
if a new capability needs explaining, it goes in `references/` with at most a
one-line pointer. Keep `helpers/publication_plotting.py` numpydoc-documented
and type-annotated to match the surrounding code.

## Keep the skill self-consistent

A change rarely lives in one file. After editing, confirm the same fact is not
stated differently elsewhere:

- `styles/` values are described in `SKILL.md` "Bundled resources";
- helper signatures appear in `SKILL.md` "Quick start" and the "Quick
  reference" table, and are exercised by `examples/example_plot.py`;
- `README.md` lists requirements.

Grep the repository for the old value before declaring the edit done.

## Verify

Before committing:

- `python examples/example_plot.py` still runs without warnings and writes
  `examples/example_output.pdf` and `.png`;
- open the PNG and confirm the change does what was asked and breaks nothing
  else;
- if a helper signature changed, the example and the `SKILL.md` snippets still
  match it.

## Branch, commit, push, open the PR

```bash
git -C <skill-dir> checkout -b skill/<kebab-summary>
git -C <skill-dir> add <only the files you edited>
git -C <skill-dir> commit -m "<imperative summary>"
git -C <skill-dir> push -u origin skill/<kebab-summary>
gh pr create --repo <origin> --base main --title "<title>" --body "<body>"
```

The pull request body states what the user asked for, why it generalizes,
which files changed, and how it was verified.

Then `git -C <skill-dir> checkout main`, so the user's installed skill returns
to the released state and the change lands only when they merge. Tell them
this explicitly: the improvement is **not** active locally until the PR is
merged and pulled.

## Report back

Give the user the pull request URL and one line on what changed.
