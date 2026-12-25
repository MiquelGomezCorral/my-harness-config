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

The runner creates and resolves `${XDG_CACHE_HOME:-~/.cache}/harness-check/<timestamp>-<pid>/`,
extracts the base commit with `git archive`, and takes the candidate source as given. Each
side renders its own `config/bin/harness-assets.py` into `base/` or `candidate/`: skills,
policy, settings (with `CLAUDE.md` excluded), agents and commands, with backups inside the
run root. The `opus-guard.py` hook command gets `CLAUDE_CONFIG_DIR=<side>/.claude` (not the
Claude process); a side that cannot render fails with its name and step. Every hook command
must parse to an existing script inside that side's source.

A case's fixture folder is copied into both run folders before running. Each run calls
`claude -p` in its side's run folder with stream-json and hook events, project setting
sources, strict MCP config, a $0.25 budget, a 180 s timeout, a generated `--session-id` and
cleaned environment (`CLAUDE*` and `ORCA*` settings dropped except `CLAUDE_CONFIG_DIR`;
`XDG_STATE_HOME` in the side folder, `XDG_RUNTIME_DIR` in `rt-b/` or `rt-c/` under the run
root, `CLAUDE_CODE_TMPDIR` in `tmp/`; auto memory off; `PYTHONDONTWRITEBYTECODE=1`). Base
and candidate alternate; events go to `<run root>/events/`.

## Cases and verdict

Each `cases/<name>.json` has `prompt`, optional `fixture` (folder name inside `cases/`),
and `expect` with at least one of `contains` (strings in the final answer), `files_read`
(`min`/`max` distinct files read with successful `Read` calls in the event stream) or
`denial` (true/false for a `PreToolUse` deny event). Unknown keys anywhere are errors.

With 6 runs a side, candidate passes minus base passes >= 4 is "better", <= -4 is "worse",
within 1 is "same" ("same, both failing" if both pass at most once), else "unclear"; other
counts are not judged. Median tokens, cost and time (ms) are shown, not judged. Errored runs
(non-zero exit, timeout, no result, error result) fail, record their error and per-side count
in the table and `result.json`; any error marks "not judged (errored runs)" and exits non-zero.

## Thin-path findings

- With `--no-session-persistence`, hook `transcript_path` does not exist, so hooks cannot
  read the transcript. Runs keep sessions with a generated `--session-id`; the folders a
  run writes and what the runner deletes are listed under Results and limits.
- Several user messages in `stream-json` input must be sent one per `result` event
  (messages written at once merge into one turn). This runner stays single-message and
  does not use `--resume`.

## Results and limits

Results are written to `<run root>/result.json` and printed as a table. Inside the run root
a run writes rendered config, fixture copies, backups, guard state in `<side>/state`,
runtime files in `rt-b/` or `rt-c/`, Claude temp files in `tmp/`, and event logs; delete the
run root by literal path.

Outside the run root, a run writes Claude's session folders under `<claude config dir>`:
`projects/<slug>` for each run folder, plus `session-env/<session id>/` and
`file-history/<session id>/` for each run's generated session id, and any unredirected temp
folder `/tmp/claude-<uid>/<slug>`. In `finally`, including on timeout, interrupt, SIGTERM or
SIGHUP, the runner deletes all those folders and nothing else. It never
runs a bootstrap script or installs into a live tool home. It covers Claude only, counts
distinct files read with successful `Read` calls, needs 6 runs a side for a verdict, and
reports mixed results as "unclear". The agent-model guard also accepts agents from the live
`~/.claude/agents`.
