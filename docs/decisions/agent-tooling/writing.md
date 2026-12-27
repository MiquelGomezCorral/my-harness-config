# Writing

## Intent

One skill owns prose so any agent can find the writing register, the slop rules, and Miquel's
voice from a single entry point, without duplicating them across skills or leaving the
academic material stranded in a skill that nothing else references.

## Current decisions

- `writing` is the single skill for preparation, outlining, drafting, editing, and review.
  `SKILL.md` says who reads, what must never change, and which part to read for the kind of
  text: `chat.md` (replies to Miquel), `pages.md` (pages, plans, and reports he reads),
  `short-texts.md` (slides, labels, CV lines, email, handoffs), `paper.md` and
  `paper-figures.md` (a paper, thesis, or formal report), and `latex.md`. `ai-phrases.md`,
  `voice-profile.md`, and `voice-interview.md` serve every kind of text.
- The rules in `chat.md`, `pages.md`, `short-texts.md`, `paper.md`, and `paper-figures.md`
  come from Miquel's own corrections and approvals, and each carries a real example: a
  before-and-after pair where the original text exists, otherwise his own words. No example
  is invented. Generic style advice is not imported into them.
- `writing` also owns system prompts for autonomous or tool-using agents, subagents, MCP
  assistants, and orchestrators, through `references/agent-prompts.md` and its sources in
  `references/agent-prompt-sources.md`. One-shot classification or generation prompts are out of
  scope. The standalone `agent-prompt-writing` skill is removed, not aliased.
- An agent reads `SKILL.md` and the part for the kind of text at hand, not a fixed pair at
  every stage. `voice-profile.md` is read for text that goes out under Miquel's name. It is
  the compressed profile; `voice-interview.md` holds the full 100-question interview and is
  read only when the profile does not cover a format or the reason behind a preference is
  needed. `paper.md`, `paper-figures.md`, and `latex.md` are explicitly opt-in and are read
  only for a paper, thesis, or formal report.
- `ai-phrases.md` is the phrase checklist. It keeps the catalogue merged from two upstream
  rulesets with one owner per pattern: the pattern list of `petergyang/no-ai-slop` (MIT),
  and the rule identifiers, individual rule-reference impacts, and
  coverage/no-new-patterns/genre safeguards of the `natural-writing-humanizer` ruleset by
  richtabor, whose catalogue derives from Wikipedia's "Signs of AI writing" (WikiProject AI
  Cleanup, CC BY-SA). Both sources' anti-over-compression guards survive. The before/after
  score report is removed. The non-negotiables and the three editing principles that protect
  the writer's voice are kept in `SKILL.md`.
- Patterns are contextual heuristics. Truth and meaning, explicit requirements, the reader,
  genre, and the writer's established voice take precedence over generic style defaults.
  A precise term, meaningful contrast, useful recap, or house style is not a violation.
- Preparation and drafting do not require an existing draft. Editing uses the minimum
  effective change; detection returns findings without rewriting. Change reports accompany
  edits when useful or requested, and copy-only requests receive only the finished text.
- `miquel-voice` and `objective-scholar` are removed, not aliased. The voice profile lives
  in `writing/references/voice-profile.md`; the academic rules live in `paper.md`,
  `paper-figures.md`, and `latex.md`, with `academic.md` folded into the two paper parts and
  removed. `$miquel-voice` and `$objective-scholar` are no longer triggers; `$writing`
  replaces both.
- No evals are carried over from `miquel-voice`. Voice fidelity is judged by a human reading
  the draft, not by an eval file.
- Imported rule provenance is recorded in `README.md` only, never inside a skill file.
- `writing` is installed in all four tools (Claude, Codex, Pi, and AGY) and is not listed in
  `config/disabled-skills`. `config/AGENTS.md` instructs every agent to load it before
  writing or editing prose and to read the part for the kind of text.
- `core` is deleted. `config/codex.toml`'s `inherit = "core"` is a shell-environment-policy
  value and is unrelated to the removed skill.

## Protected invariants

- The natural-writing non-negotiables hold at every stage: preserve meaning, supported
  claims, and intent; preserve meaningful coverage, exclusions, qualifiers, attribution,
  quotations, and literal strings. Never invent evidence, and flag suspected factual errors.
  When research is part of the task, verified sources may support new material; an edit
  adds new factual claims only when that work is in scope. Keep genre and audience intact.
- An output must pass the same contextual checks it applies. The phrase checklist in
  `ai-phrases.md` preserves the rules' exceptions rather than turning them into
  surface-pattern bans.
- Voice guidance never overrides evidence: it never invents experience, results, or
  certainty, and Miquel reviews the final version before publication or delivery in his name.
  Returning drafts or assistant replies for his review does not require separate approval.
- A distinctive line is never flattened merely for consistency, and a rough draft keeps its
  own voice after editing.
- Imported rule provenance stays recorded in the README.
- The paper parts (`paper.md`, `paper-figures.md`) and `latex.md` stay opt-in. They are never
  added to what an agent reads for every text.
- No `evals/` directory exists under the `writing` skill.
- A rule about writing for Miquel enters the skill only from his own correction or approval.

## Rationale and tradeoffs

Two skills owned overlapping prose concerns: `miquel-voice` held the voice profile, and
`objective-scholar` held academic and LaTeX rules as a separate trigger. They were separate
owners of one concern, they duplicated tone and clarity advice, and neither owned the
general slop rules. Merging them gives each fact one owner, makes the always-read pair explicit
and explicit, and keeps the academic material available without loading it for every message.
The rejected alternative was keeping both skills and adding a third for the general rules,
which would have preserved the duplication and forced every agent to choose among three. The
cost paid is a slightly longer read for a paper request, since the academic register now
arrives as a second reference.

## Enforcement

- Static enforcement: [configuration tests](../../../tests/codex-config.test.mjs) assert the
  reference files by name, the instruction to read the part for the kind of text, the opt-in
  paper line, the three safeguards, one rule id per category prefix, the three tier labels,
  and the absence of an `evals` directory. The score check is removed with the score.
- Skill inventory and rendered skill lists: [bootstrap checks](../../../bootstrap_codex.sh) and
  [bootstrap tests](../../../tests/bootstrap.test.sh).
- Global instruction: [global agent rules](../../../config/AGENTS.md).
- Review-only: whether a draft actually sounds like Miquel, and whether an edit flattened a
  distinctive line, need a human judgement that no check can make.

## History

- 2026-12-25: Rebuilt the skill from Miquel's own corrections, because the generic rules
  misled agents more than they helped. `SKILL.md` now routes by kind of text to `chat.md`,
  `pages.md`, `short-texts.md`, `paper.md`, and `paper-figures.md`; `natural-writing.md`
  became `ai-phrases.md` without the score report; `academic.md` was folded into the two
  paper parts; the skill was switched back on in all four tools; and the invariant that a
  rule about writing for Miquel comes only from his own correction or approval was added.
- 2026-10-22: Folded the standalone `agent-prompt-writing` skill into `writing` as
  `references/agent-prompts.md` plus `references/agent-prompt-sources.md`, to give agent-prompt
  guidance one entry point beside the other writing rules instead of a second skill to choose.
- 2026-10-16: Recorded the fifth reference: the full interview split out of the profile on
  2026-09-28 (`voice-interview.md`), read only on demand.
- 2026-09-27: Replaced `miquel-voice` and `objective-scholar` with one `writing` skill holding
  four references, made `natural-writing` and `voice-profile` always-read and the academic
  references opt-in, merged the two upstream natural-writing rulesets under one owner per
  pattern, dropped the evals, and removed every remaining `core` reference.
- 2026-09-27: Applied the adversarial review findings, extended the skill to every writing
  stage, restored contextual source exceptions, aligned individual impacts, corrected score
  arithmetic, and scoped Miquel's review gate to publication or delivery under his name.
