# Plan review brief

Use this small file for the human-facing view of a complete Markdown plan. The brief
does not replace the plan, summarize it automatically, or change its approval boundary.

Start from [the example](../templates/plan-review.json). Get the page folder with `hub.py dir`,
render into it, and publish it, as steps 1 and 4 of [SKILL.md](../SKILL.md#steps) say. The
renderer works from any directory; give full paths for the plan, brief, and output:

`node <skill>/scripts/render-plan.mjs --input <plan.md> --review <review.json> --output <dir>/index.html`

The hub serves only `<dir>`. A brief with file `artifacts` needs those files inside `<dir>` too,
so keep a copy of the plan next to them and pass that copy as `--input`. Copy the plan there
again before each render, or the page shows the old plan.

The renderer turns the plan and brief into artifact data and draws it with this skill's
page engine, so the plan page has the same look, icons, versions, and change marks as
every artifact. Render a revision to the same output path, and publish again;
`--keep-baseline` works as in `fill.py`. The renderer keeps only supplied brief content. Agents
compare it with the full plan before presenting the page.

Plan pages follow the same parts as the result page
([present to human](../../workflow/references/present-to-human.md)). The brief adds no field:
each part goes in the field named for it below.

## Fields

- `title`, `summary` (opening): a short name, then the intended outcome and what waits for the
  human, in two or three lines.
- `requirements` (requirements table): optional `{ "id", "text" }` entries with unique IDs such
  as `R1`. The renderer draws the short requirement code first, then the requirement text; a
  plan has no status or proof yet. Leave `slices` out of requirements; the slices are the
  `actions`. Absent or empty hides the section; it renders first as a table. Skip retired IDs.
- `actions` (slices): one or more `{ "title", "description", "technical?", "icon?" }` entries;
  in a sliced plan, one per slice with a one-line description. Titles use 2–10 words.
- `success` (tests): expected outcomes in the same entry shape. These are not completed checks;
  the checks go in the folded `details` sections.
- `boundary` (next steps, housekeeping): Markdown. What this approval covers, then the human's
  steps, numbered (answer the open questions, then approve or say what to change), then a
  `Housekeeping:` line with what is left running and any links.
- `risks`, `questions` (review, decisions): optional arrays in the same entry shape; include
  material items only. `risks` holds open risks only; each question is one decision.
- `actionsIntro`, `risksIntro`: optional context before those lists. Explain how the actions fit
  together and what affects delivery or confidence. When a plan review ran, `actionsIntro` also
  says in one line what it found and fixed.
- `details`: optional `{ "intro", "groups" }` presentation metadata. When used, provide a non-empty intro and groups. Each group has a non-empty `title` and one or more `sections`; each section names one exact, unique Markdown H2 in `heading`, gives a non-empty `summary` preview, and may set a catalog `icon` or boolean `layered`.
- `artifacts`: optional related visuals or files. Each needs a `title` and a `caption` that
  says what the visual shows, then either a `steps` array of at least two
  `{ "title", "description", "icon?" }` entries, where `description` says what happens in that
  step, or a local `path`. A path may include an editable `sourcePath`; `placement` is `side`
  (beside the actions) by default or `wide` (its own section).

## Writing the explanations

- Use the [writing skill](../../writing/SKILL.md) for brief text and full-plan Markdown. Give explanatory bullets meaningful, self-contained labels.
- Give actions, expected outcomes, risks, and questions a clear description. A `technical` Markdown string is one plain line or left out; put mechanics in the page's folded `details` sections instead. The `technical` line stays visible in a neutral inset without a repeated label; do not pad entries that need no second explanation.
- Use actor, trigger, state change, stopping point, scenarios, reuse, and cost as lenses, not a checklist. Include supported details only when they help readers predict behavior; a simple static change may need one plain paragraph. Explain uncertainty when it affects the decision.
- Define unfamiliar project terms by saying what they refer to and what they do. Use backticks for named operations such as `restore reads` as well as code identifiers; the renderer gives them a pale blue accent in the surrounding typography. Do not mark ordinary prose indiscriminately or invent a definition the plan does not support.
- Use `*text*` for restrained emphasis and exact `<u>text</u>` syntax for a subtle underline. Keep meaning clear without color; other inline HTML stays literal.
- Inside a section marked `layered: true`, begin the Markdown body with a plain explanation. Put the mechanism, scenarios, evidence, or tradeoffs after it. The renderer keeps that first prose paragraph outside a subtle inset and renders the remaining Markdown inside it. Tables, lists, code, links, and other useful content stay in the full body.
- Use short labelled bullets or a table when behavior differs across scenarios. State material failure consequences and tradeoffs plainly; do not hide them in a closed section or imply a guarantee that the evidence does not support. Material risks, open decisions, and what the approval covers stay on the page.
- In full-plan sections and rich explanations, use a few labeled subpoints under one takeaway when they clarify distinct phases, results, or exceptions. Keep simple lists flat, do not nest every sentence or impose a length quota, and follow the linked writing skill.
- Read the visible page by itself before delivery. You should be able to explain the proposed change and material risk, then point to the closed section that answers a reader's next question.
- Cross-check both brief and full Markdown against supplied evidence and chat. Preserve exact thresholds, units and time windows, actor and state ownership, ordering and stopping conditions, scope, and unverified limits. If a trigger or transition is unspecified, label it unknown or omit it; never guess. Sync clarifications into the full plan, and repeat mechanics across sections or layers only when repetition adds distinct information.
- For a new brief, provide a useful `actionsIntro`, a `risksIntro` when risks exist, and a `details` overview, groups, and previews for relevant full-plan sections. These fields remain optional for older JSON; that compatibility is not a reason to omit useful context from a new brief.
- When using `details`, group sections by the reader's likely questions and preview what each section will teach. Provide a preview for every relevant section; each section stays a separate accordion with its own catalog icon. The renderer supplies a neutral document icon when one is omitted, places unmapped sections under **Additional details**, and never drops source content.

Artifact paths are relative to the Markdown plan, must point to existing files in that
directory, and may not escape it. Images, HTML files, and videos show as figures; other
files appear as descriptive links. HTML files load in a sandboxed frame.

The layout shows the actions with side visuals, risks, open questions, and the review
boundary in the initial view, keeps expected outcomes collapsed, and puts complete Markdown
sections in collapsible rows. Both explanation layers remain visible. Detail groups and
previews help readers choose a section; the full Markdown source stays available under
**Source document**. No button in the page grants approval.

## Icons

The agent-artifacts skill owns the icon catalog, `icons.json`; its keys are the icon names
(`workflow`, `shield-check`, `triangle-alert`, ...). In `review.json`, set `icon` to one of
them; never paste SVG markup. An unknown name stops the render and lists the valid ones.

Branching flows and larger diagrams: the `figures` skill picks the tool. Follow
[the workflow diagram guide](../../workflow/references/diagrams.md), keep labels readable, and include editable
sources where available.
