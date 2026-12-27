# Harness check

Compares a base and candidate Claude Code config on small prompt cases and reports
whether the candidate is better, worse, same or unclear. It does not prove a config is
good, only whether these few facts held.

## Usage

    python3 tests/harness-check/check.py --base <commit> [--candidate <path>] [--runs 6] [--model <id>] [--case <name>]

`--base` is the git commit for the base side. `--candidate` is the candidate source
(default: the repository holding `check.py`). `--runs` is runs per side per case; `0`
renders both sides, prints both run folders and hook script paths, and stops without
running Claude. `--model` defaults to the Claude `low` model in the model catalog.
`--case` limits the run to one case file. Requires Python 3.11.4 or newer (`tarfile`
extraction `filter`).

## One run

The runner creates a run root under `${XDG_CACHE_HOME:-~/.cache}/harness-check/`, extracts
the base commit and renders each side's config from its own `config/bin/harness-assets.py`
with backups inside the run root. A side that cannot render, or whose hook command does not
point to an existing script inside its source, fails with its name and step.

It copies any case fixture into both sides, then alternates base and candidate `claude -p`
runs with an isolated environment, generated session ids, a 180 s timeout and a $0.25
budget, writing events under the run root. Claude's temp files stay under the run root.
The runner writes the run's model as the helper model into each run folder's settings copy
(`CLAUDE_CODE_SUBAGENT_MODEL`), so helpers stay on the test model, and a change to that one
setting cannot be judged by the check.

## Cases and verdict

Each `cases/<name>.json` has `prompt`, optional `fixture` (folder name inside `cases/`),
and `expect` with at least one of `contains` (strings in the final answer), `files_read`
(`min`/`max` distinct files read with successful `Read` calls in the event stream) or
`denial` (true/false for a `PreToolUse` deny event). Unknown keys anywhere are errors.

With 6 runs a side, candidate passes minus base passes >= 4 is "better", <= -4 is "worse",
within 1 is "same" ("same, both failing" if both pass half their runs or fewer), else "unclear"; other
counts are not judged. Median tokens, cost and time (ms) are shown, not judged. Errored runs
(non-zero exit, timeout, no result, error result) fail, record their error and per-side count
in the table and `result.json`; any error marks "not judged (errored runs)" and exits non-zero.

## Thin-path findings

- With `--no-session-persistence`, hook `transcript_path` does not exist, so hooks cannot
  read the transcript. Runs keep sessions with a generated `--session-id`; what the runner
  deletes outside the run root is listed under Results and limits.
- Several user messages in `stream-json` input must be sent one per `result` event
  (messages written at once merge into one turn). This runner stays single-message and
  does not use `--resume`.

## Results and limits

Results are written to `<run root>/result.json` and printed as a table. The run root is not
removed; delete it by literal path when you are done. Outside the run
root, a run writes Claude's session folders under `<claude config dir>`: `projects/<slug>`
for each run folder, plus `session-env/<session id>/` and `file-history/<session id>/` for
each run's generated session id. In `finally`, including on timeout, interrupt, SIGTERM or
SIGHUP, the runner deletes those folders and nothing else. It never runs a bootstrap
script or installs into a live tool home. It covers Claude only. The agent-model guard also
accepts agents from the live `~/.claude/agents`.
