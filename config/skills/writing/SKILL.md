---
name: writing
description: Load before writing or editing prose for chat replies to the user, pages, plans and reports, documentation and explainers, slides, labels, CV, email, messages to other people, posts, handoffs, papers and theses, LaTeX, and agent system prompts, then read the part for the kind of text.
---

# Writing

He reads from the top and answers each point as he reaches it. Put the answer first, make each
point clear on its own, and explain a term before you use it.

## What never changes

These hold at every stage. An output that breaks one fails.

- Preserve meaning, supported facts and intent. Flag a suspected error; do not pass it on.
- Preserve coverage: never drop a list item, option, exclusion or qualifier unless it is truly
  redundant.
- Never invent facts, dates, quotes, citations, sources, opinions or experiences.
- Do not imply a source you cannot name. Keep attribution, links, uncertainty and evidence limits.
- Keep genre and audience.
- Leave quotations, code, identifiers, literal strings and citation formatting as they are,
  unless changing them is part of the request.
- Add no new AI patterns: your output passes the same checks you apply to others.
- Voice never outranks evidence. Miquel reviews the final version before anything is published
  or sent in his name; a draft or a chat reply for him needs no separate approval.

## Editing someone's text

- **Preserve the real voice.** Keep their vocabulary, cadence, bluntness, humor, uncertainty,
  digressions and level of polish. Never flatten a distinctive line for consistency.
- **Make the minimum effective edit.** Fix AI patterns, errors, repetition and unclear passages.
  Leave strong sentences alone.
- **Preserve useful edge and character.** Keep the writer's strong opinions, blunt language,
  profanity, self-interruptions and honest admissions; do not make them safer or more formal.

## What to read

Read the part for the kind of text before you write it.

| Kind of text | Read |
| --- | --- |
| A chat reply to him | `references/chat.md` |
| A page, plan, report, documentation or explainer | `references/pages.md` |
| Slides, spoken text, labels, CV, email, messages to other people, posts, handoffs | `references/short-texts.md` |
| Any finished text, to check it for AI phrases | `references/ai-phrases.md` |
| Text that goes out under Miquel's name | `references/voice-profile.md` |
| A format or preference the voice profile does not cover | `references/voice-interview.md` |
| A system prompt for an agent, not a one-shot prompt | `references/agent-prompts.md`, sources in `references/agent-prompt-sources.md` |

Read `references/paper.md`, plus `references/paper-figures.md` for a caption, table, figure or
appendix, plus `references/latex.md` for LaTeX, only when the request is a paper, thesis, or
formal report.

## What to return

- **Plain chat reply:** the answer itself, with no request for a draft and no editing report.
- **Outline or draft:** the requested ideas, outline or text.
- **Edit:** the edited text, plus a short **What changed** section when useful or asked for.
  Leave it out when he wants only the finished text.
- **Detect:** findings only, each naming the pattern, quoting the line and giving a short fix.
  Do not rewrite.
