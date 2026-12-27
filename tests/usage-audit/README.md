# Usage audit

Reads local usage logs (Claude Code, Codex, Pi, AGY). Writes only into OUT_DIR. The output is
private: it holds no prompt text, but it does hold session titles, workflow labels and local paths.

## Reads (under your home folder)
- Claude Code: `~/.claude/projects/*/*.jsonl` and `subagents/`
- Codex: `~/.codex/sessions/` and `~/.codex/session_index.jsonl`
- Pi: `~/.pi/agent/sessions/`, prices in `~/.pi/agent/models-store.json`
- AGY: `~/.gemini/antigravity-cli/brain/*/.system_generated/logs/transcript_full.jsonl`
- Other prices: `~/.cache/opencode/opencode-quota/modelsdev-pricing.runtime.min.json`

## Run
`python3 tests/usage-audit/index_usage.py OUT_DIR [START_YYYY-MM-DD]`
OUT_DIR is required and must be outside this repository. START defaults to 2026-10-05 (UTC).

## Writes (into OUT_DIR)
- `sessions.jsonl`: one row per session: tokens by kind, cost, title, labels, path and folder.
  `cache_write` is the total; `cache_write_1h` is the part of it written for one hour.
- `rollup.json`: totals by model, harness, workspace and day

## Claude prices
Source: https://platform.claude.com/docs/en/about-claude/pricing, read 2026-12-25.
USD/MTok in/out/write/read: Fable 5.2 8/40/10/0.20, Opus 5.6 4/20/5/0.20, Sonnet 5.6 2/10/2.50/0.10.
1-hour cache writes cost 2x input (16 for Fable), per the "Prompt caching" rule on that page.
Haiku 5.5 is priced at its rate for prompts up to 100,000 tokens only; the page charges 5x above
that, so Haiku cost is a floor.

## AGY
Input, cache-read, output tokens per planner step (model `gemini-helium-high`); cost 0, no price.
