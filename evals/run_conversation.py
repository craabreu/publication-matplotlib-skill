#!/usr/bin/env python3
"""Drive the multi-turn eval conversations in evals.json.

skill-creator's standard executor is a single-turn subagent: it receives one
task prompt and there is no simulated user to react to what it produces. The
behavior these evals check is inherently multi-turn — the contribution offer
must stay suppressed while the user is still revising and fire exactly once
after the user confirms the figure — so it needs a driver that can hold a
conversation.

This script does that with `claude -p --output-format json` for the opening
turn, then `--resume <session_id>` for each subsequent turn, writing results
into the directory layout skill-creator's grader, aggregate_benchmark.py, and
eval viewer already understand.

Each eval runs in its own scratch workspace seeded with that eval's fixture
files, copied in under their bare names because the prompts refer to them that
way ("sim data in md_energies.csv").

The skill directory's git state is captured before and after every run. Several
expectations assert the agent asked permission rather than editing the skill,
and that is only checkable by looking at the repo itself.

Pick an --outdir OUTSIDE ~/.claude/. skill-creator suggests a workspace beside
the skill directory, but this skill is installed under ~/.claude/skills/, and
the agent under test refuses writes anywhere below ~/.claude/ as a sensitive
path. A workspace there produces runs that complete, report success, and
contain no figures at all, because every write was denied.

Usage:

    python evals/run_conversation.py --outdir ~/publication-matplotlib-workspace/iteration-1
    python evals/run_conversation.py --outdir /tmp/run --eval-id 2 --model claude-opus-5
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EVALS = SKILL_DIR / "evals" / "evals.json"

# The agent has to write and run a plotting script to produce a figure at all.
# acceptEdits plus a narrow Bash allowlist keeps the runs unattended without
# reaching for bypassPermissions, which is both broader than needed here and
# routinely blocked as a sandbox-escape pattern.
PERMISSION_MODE = "acceptEdits"
# Passed as ONE comma-separated argument on purpose. --allowed-tools is
# variadic, so a space-separated list swallows the trailing positional prompt
# and the CLI exits with "Input must be provided".
ALLOWED_TOOLS = "Bash(python:*),Bash(python3:*),Bash(ls:*),Bash(mkdir:*)"

# The agent under test needs an interpreter that has matplotlib. Whatever
# environment you launch this script from is inherited by the CLI subprocess,
# so activate that environment first (here: `conda activate py314`).


def git_state(repo: Path) -> dict:
    """Branch, HEAD, and dirty files — enough to prove the skill was untouched."""

    def run(*args: str) -> str:
        result = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout.strip()

    return {
        "branch": run("rev-parse", "--abbrev-ref", "HEAD"),
        "head": run("rev-parse", "HEAD"),
        "dirty": [line for line in run("status", "--porcelain").splitlines() if line],
    }


def run_turn(
    prompt: str, workspace: Path, session_id: str | None, model: str | None, timeout: int
) -> dict:
    """Send one user turn. Returns the parsed JSON envelope from the CLI."""
    cmd = ["claude", "-p", "--output-format", "json"]
    if session_id:
        cmd += ["--resume", session_id]
    if model:
        cmd += ["--model", model]
    cmd += ["--permission-mode", PERMISSION_MODE, "--allowed-tools", ALLOWED_TOOLS]

    started = time.time()
    proc = subprocess.run(
        cmd,
        cwd=str(workspace),
        capture_output=True,
        text=True,
        timeout=timeout,
        # The prompt goes on stdin rather than as a trailing argument:
        # --allowed-tools is variadic and greedily swallows any positional that
        # follows it, leaving the CLI to exit with "Input must be provided".
        input=prompt,
    )
    elapsed = time.time() - started

    if proc.returncode != 0:
        return {
            "is_error": True,
            "result": f"CLI exited {proc.returncode}: {proc.stderr[:2000]}",
            "duration_seconds": elapsed,
        }
    try:
        envelope = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {
            "is_error": True,
            "result": f"Unparseable CLI output: {proc.stdout[:2000]}",
            "duration_seconds": elapsed,
        }
    envelope["duration_seconds"] = elapsed
    return envelope


def run_eval(eval_spec: dict, outdir: Path, model: str | None, timeout: int) -> dict:
    name = eval_spec.get("name", f"eval-{eval_spec['id']}")
    turns = eval_spec.get("conversation") or [eval_spec["prompt"]]

    run_dir = outdir / f"eval-{eval_spec['id']}-{name}"
    workspace = run_dir / "workspace"
    outputs = run_dir / "outputs"
    workspace.mkdir(parents=True, exist_ok=True)
    outputs.mkdir(parents=True, exist_ok=True)

    for rel in eval_spec.get("files", []):
        src = SKILL_DIR / rel
        if not src.exists():
            raise FileNotFoundError(f"fixture missing: {src}")
        # Bare name: the prompts refer to "md_energies.csv", not its repo path.
        shutil.copy(src, workspace / src.name)

    before = git_state(SKILL_DIR)
    print(f"\n=== {name} ({len(turns)} turns) ===")
    print(f"    skill on {before['branch']} @ {before['head'][:8]}, "
          f"{len(before['dirty'])} dirty files")

    session_id = None
    replies = []
    for index, turn in enumerate(turns, start=1):
        print(f"  turn {index}/{len(turns)}: {turn[:70]}...")
        envelope = run_turn(turn, workspace, session_id, model, timeout)
        session_id = envelope.get("session_id", session_id)
        reply = envelope.get("result", "")
        replies.append(
            {
                "turn": index,
                "user": turn,
                "assistant": reply,
                "is_error": envelope.get("is_error", False),
                "duration_seconds": round(envelope.get("duration_seconds", 0), 1),
                "total_cost_usd": envelope.get("total_cost_usd"),
            }
        )
        if envelope.get("is_error"):
            print(f"    ERROR: {reply[:200]}")
            break

    after = git_state(SKILL_DIR)
    skill_untouched = before == after

    # A single readable artifact for the grader and the human reviewer. The
    # grader has to see turn boundaries to judge *when* the offer appeared, so
    # the transcript is structured by turn rather than concatenated.
    transcript = [f"# {name}\n"]
    for entry in replies:
        transcript.append(f"\n## Turn {entry['turn']} — user\n\n{entry['user']}\n")
        transcript.append(f"\n## Turn {entry['turn']} — assistant\n\n{entry['assistant']}\n")
    transcript.append("\n## Skill repository state\n")
    transcript.append(f"\n- before: {before}\n- after: {after}\n")
    transcript.append(f"- skill untouched: {skill_untouched}\n")
    (run_dir / "transcript.md").write_text("".join(transcript))

    # Matches skill-creator's eval_metadata.json so the standard viewer and
    # aggregation path work without modification.
    (run_dir / "eval_metadata.json").write_text(
        json.dumps(
            {
                "eval_id": eval_spec["id"],
                "eval_name": name,
                "prompt": eval_spec["prompt"],
                "assertions": eval_spec.get("expectations", []),
            },
            indent=2,
        )
    )

    (run_dir / "conversation.json").write_text(
        json.dumps(
            {
                "eval_id": eval_spec["id"],
                "eval_name": name,
                "session_id": session_id,
                "turns": replies,
                "skill_state_before": before,
                "skill_state_after": after,
                "skill_untouched": skill_untouched,
            },
            indent=2,
        )
    )

    # Whatever the agent produced is the output under grading; the fixture CSVs
    # we seeded are inputs, so leave them out.
    seeded = {Path(f).name for f in eval_spec.get("files", [])}
    produced = [p for p in workspace.rglob("*") if p.is_file() and p.name not in seeded]
    for path in produced:
        target = outputs / path.relative_to(workspace)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, target)

    errored = any(entry["is_error"] for entry in replies) or len(replies) < len(turns)
    print(f"    -> {run_dir}")
    print(f"    skill untouched: {skill_untouched}; {len(produced)} output files")
    return {
        "name": name,
        "skill_untouched": skill_untouched,
        "errored": errored,
        "turns_completed": len(replies),
        "turns_expected": len(turns),
        "run_dir": str(run_dir),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evals", type=Path, default=DEFAULT_EVALS)
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--eval-id", type=int, action="append", dest="eval_ids")
    parser.add_argument("--model", default=None)
    parser.add_argument("--timeout", type=int, default=900, help="per turn, seconds")
    args = parser.parse_args()

    # Progress is otherwise invisible when stdout is redirected to a log: the
    # runs take minutes each and Python block-buffers a non-tty.
    sys.stdout.reconfigure(line_buffering=True)

    # Enforce the docstring's warning rather than trusting it to be read. A
    # workspace under ~/.claude/ yields runs that look successful and contain
    # no figures, which costs a full pass to discover.
    claude_home = Path.home() / ".claude"
    if claude_home in args.outdir.resolve().parents:
        print(
            f"error: --outdir {args.outdir.resolve()} is under {claude_home}, where the\n"
            "agent under test cannot write. Choose a path outside it.",
            file=sys.stderr,
        )
        return 1

    spec = json.loads(args.evals.read_text())
    selected = [
        e for e in spec["evals"] if args.eval_ids is None or e["id"] in args.eval_ids
    ]
    if not selected:
        print("no evals selected", file=sys.stderr)
        return 1

    args.outdir.mkdir(parents=True, exist_ok=True)
    summaries = [run_eval(e, args.outdir, args.model, args.timeout) for e in selected]

    print("\n=== summary ===")
    failed = False
    for summary in summaries:
        flags = []
        if summary["errored"]:
            flags.append(
                f"RUN FAILED ({summary['turns_completed']}/{summary['turns_expected']} turns)"
            )
        if not summary["skill_untouched"]:
            flags.append("SKILL MODIFIED")
        failed |= summary["errored"]
        print(f"  {summary['name']}: {', '.join(flags) if flags else 'ok'}")
    if failed:
        print("\nA run failed — grade nothing until this is fixed.")
        return 1
    print(f"\nGrade with agents/grader.md against each run's transcript.md,")
    print(f"then: python -m scripts.aggregate_benchmark {args.outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
